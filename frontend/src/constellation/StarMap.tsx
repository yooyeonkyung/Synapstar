import { useEffect, useRef } from "react";
import {
  forceCollide,
  forceLink,
  forceManyBody,
  forceSimulation,
  forceX,
  forceY,
  type SimulationLinkDatum,
  type SimulationNodeDatum,
} from "d3-force";
import { select } from "d3-selection";
import { zoom, zoomIdentity, type ZoomTransform } from "d3-zoom";
import type { Graph, Mastery } from "../api";
import { CLUSTER_HUES, rgba, starAppearance } from "./style";

type Node = SimulationNodeDatum & { id: string; name: string; cluster: number; phase: number };
type Link = SimulationLinkDatum<Node>;

type Props = {
  graph: Graph;
  mastery: Map<string, Mastery>;
  targetConcepts: Set<string> | null;
  selectedId: string | null;
  onSelect: (id: string | null) => void;
};

/** Deterministic PRNG so the sky looks the same on every load. */
function mulberry32(seed: number) {
  return () => {
    seed |= 0;
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const CLUSTER_SPREAD = 420;

export default function StarMap({ graph, mastery, targetConcepts, selectedId, onSelect }: Props) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const live = useRef({ mastery, targetConcepts, selectedId, onSelect });
  live.current = { mastery, targetConcepts, selectedId, onSelect };

  useEffect(() => {
    const canvas = canvasRef.current!;
    const ctx = canvas.getContext("2d")!;
    const rand = mulberry32(42);
    const clusterIndex = new Map(graph.clusters.map((c, i) => [c.id, i]));
    const anchors = graph.clusters.map((_, i) => {
      const a = (i / graph.clusters.length) * Math.PI * 2 - Math.PI / 2;
      return { x: Math.cos(a) * CLUSTER_SPREAD * 1.3, y: Math.sin(a) * CLUSTER_SPREAD };
    });

    const nodes: Node[] = graph.concepts.map((c) => {
      const ci = clusterIndex.get(c.cluster) ?? 0;
      return {
        id: c.id,
        name: c.name,
        cluster: ci,
        phase: rand() * Math.PI * 2,
        x: anchors[ci].x + (rand() - 0.5) * 80,
        y: anchors[ci].y + (rand() - 0.5) * 80,
      };
    });
    const byId = new Map(nodes.map((n) => [n.id, n]));
    const links: Link[] = graph.edges.map((e) => ({ source: e.source, target: e.target }));
    const clusterOf = new Map(nodes.map((n) => [n.id, n.cluster]));
    const endId = (end: Link["source"]) => (typeof end === "object" ? end.id : String(end));
    const sameCluster = (l: Link) =>
      clusterOf.get(endId(l.source)) === clusterOf.get(endId(l.target));

    const sim = forceSimulation(nodes)
      .force(
        "link",
        forceLink<Node, Link>(links)
          .id((d) => d.id)
          // Strong links inside a cluster, weak links across clusters so constellations stay apart.
          .distance((l) => (sameCluster(l) ? 60 : 240))
          .strength((l) => (sameCluster(l) ? 0.35 : 0.015)),
      )
      .force("charge", forceManyBody().strength(-320).distanceMax(320))
      .force("x", forceX<Node>((d) => anchors[d.cluster].x).strength(0.16))
      .force("y", forceY<Node>((d) => anchors[d.cluster].y).strength(0.16))
      .force("collide", forceCollide(36))
      .stop();
    // Settle the layout up front, then let it drift gently while rendering.
    sim.tick(300);
    sim.alpha(0.05).restart();

    // Background star field in screen space with slight parallax.
    const bgStars = Array.from({ length: 450 }, () => ({
      x: rand(),
      y: rand(),
      r: rand() * 1.1 + 0.2,
      a: rand() * 0.5 + 0.1,
      phase: rand() * Math.PI * 2,
    }));

    let width = 0;
    let height = 0;
    let transform: ZoomTransform = zoomIdentity;
    let hoverId: string | null = null;
    const dpr = window.devicePixelRatio || 1;

    const resize = () => {
      const rect = canvas.getBoundingClientRect();
      width = rect.width;
      height = rect.height;
      canvas.width = width * dpr;
      canvas.height = height * dpr;
    };
    resize();
    const ro = new ResizeObserver(resize);
    ro.observe(canvas);

    const zoomer = zoom<HTMLCanvasElement, unknown>()
      .scaleExtent([0.3, 4])
      .on("zoom", (ev) => {
        transform = ev.transform;
      });
    const sel = select(canvas);
    sel.call(zoomer).on("dblclick.zoom", null);
    // Fit the settled sky to the viewport.
    const xs = nodes.map((n) => n.x!);
    const ys = nodes.map((n) => n.y!);
    const [minX, maxX, minY, maxY] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
    const pad = 110;
    const k = Math.min((width - pad * 2) / (maxX - minX), (height - pad * 2) / (maxY - minY), 1.4);
    sel.call(
      zoomer.transform,
      zoomIdentity
        .translate(width / 2, height / 2 + 20)
        .scale(k)
        .translate(-(minX + maxX) / 2, -(minY + maxY) / 2),
    );

    const radiusOf = (id: string) => {
      const m = live.current.mastery.get(id);
      return m ? starAppearance(m.p_known, m.status, 0, 0).radius : 4;
    };
    const hitTest = (ev: MouseEvent): string | null => {
      const rect = canvas.getBoundingClientRect();
      const [wx, wy] = transform.invert([ev.clientX - rect.left, ev.clientY - rect.top]);
      let best: string | null = null;
      let bestD = Infinity;
      for (const n of nodes) {
        const d = Math.hypot(n.x! - wx, n.y! - wy);
        if (d < radiusOf(n.id) + 8 / transform.k && d < bestD) {
          best = n.id;
          bestD = d;
        }
      }
      return best;
    };
    const onMove = (ev: MouseEvent) => {
      hoverId = hitTest(ev);
      canvas.style.cursor = hoverId ? "pointer" : "grab";
    };
    const onClick = (ev: MouseEvent) => live.current.onSelect(hitTest(ev));
    canvas.addEventListener("mousemove", onMove);
    canvas.addEventListener("click", onClick);

    let frame = 0;
    const draw = (ms: number) => {
      const t = ms / 1000;
      const { mastery: m, targetConcepts: target, selectedId: selected } = live.current;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.fillStyle = "#03050d";
      ctx.fillRect(0, 0, width, height);

      for (const s of bgStars) {
        const x = (((s.x * width + transform.x * 0.05) % width) + width) % width;
        const y = (((s.y * height + transform.y * 0.05) % height) + height) % height;
        const a = s.a * (0.75 + 0.25 * Math.sin(t * 0.8 + s.phase));
        ctx.fillStyle = `rgba(200,210,255,${a})`;
        ctx.fillRect(x, y, s.r, s.r);
      }

      ctx.save();
      ctx.translate(transform.x, transform.y);
      ctx.scale(transform.k, transform.k);

      // Cluster nebulae + labels at each cluster's centroid.
      graph.clusters.forEach((c, i) => {
        const members = nodes.filter((n) => n.cluster === i);
        if (!members.length) return;
        const cx = members.reduce((s, n) => s + n.x!, 0) / members.length;
        const cy = members.reduce((s, n) => s + n.y!, 0) / members.length;
        const hue = CLUSTER_HUES[i % CLUSTER_HUES.length];
        const g = ctx.createRadialGradient(cx, cy, 0, cx, cy, 170);
        g.addColorStop(0, rgba(hue, 0.09));
        g.addColorStop(1, rgba(hue, 0));
        ctx.fillStyle = g;
        ctx.beginPath();
        ctx.arc(cx, cy, 170, 0, Math.PI * 2);
        ctx.fill();
        ctx.font = `600 ${12 / transform.k}px system-ui, sans-serif`;
        ctx.textAlign = "center";
        ctx.fillStyle = rgba(hue, 0.45);
        const top = Math.min(...members.map((n) => n.y!));
        ctx.fillText(c.name.toUpperCase(), cx, top - 26);
      });

      // Prerequisite edges (faint) and target constellation lines (bright).
      for (const l of links) {
        const s = l.source as Node;
        const d = l.target as Node;
        const inTarget = target && target.has(s.id) && target.has(d.id);
        ctx.strokeStyle = inTarget ? "rgba(190,210,255,0.55)" : "rgba(120,140,200,0.1)";
        ctx.lineWidth = (inTarget ? 1.2 : 0.7) / transform.k;
        ctx.beginPath();
        ctx.moveTo(s.x!, s.y!);
        ctx.lineTo(d.x!, d.y!);
        ctx.stroke();
      }

      const starScale = 1 / Math.sqrt(transform.k);
      ctx.globalCompositeOperation = "lighter";
      for (const n of nodes) {
        const ms_ = m.get(n.id);
        const st = starAppearance(ms_?.p_known ?? 0.3, ms_?.status ?? "not_assessed", t, n.phase);
        st.radius *= starScale;
        const dim = target && !target.has(n.id) ? 0.25 : 1;
        const a = st.alpha * dim;
        if (st.outline) {
          ctx.strokeStyle = rgba(st.color, a);
          ctx.lineWidth = 1 / transform.k;
          ctx.beginPath();
          ctx.arc(n.x!, n.y!, st.radius, 0, Math.PI * 2);
          ctx.stroke();
          continue;
        }
        const glowR = st.radius * 4.5;
        const g = ctx.createRadialGradient(n.x!, n.y!, 0, n.x!, n.y!, glowR);
        g.addColorStop(0, rgba(st.color, a * 0.55));
        g.addColorStop(0.25, rgba(st.color, a * 0.18));
        g.addColorStop(1, rgba(st.color, 0));
        ctx.fillStyle = g;
        ctx.beginPath();
        ctx.arc(n.x!, n.y!, glowR, 0, Math.PI * 2);
        ctx.fill();
        ctx.fillStyle = rgba(st.color, Math.min(1, a + 0.15));
        ctx.beginPath();
        ctx.arc(n.x!, n.y!, st.radius * 0.6, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.globalCompositeOperation = "source-over";

      // Selection ring.
      const selNode = selected ? byId.get(selected) : undefined;
      if (selNode) {
        ctx.strokeStyle = "rgba(255,255,255,0.8)";
        ctx.lineWidth = 1.2 / transform.k;
        ctx.beginPath();
        ctx.arc(selNode.x!, selNode.y!, radiusOf(selNode.id) * starScale + 6 / transform.k, 0, Math.PI * 2);
        ctx.stroke();
      }

      // Labels: highest priority first; skip any label that would overlap one already drawn.
      // Zooming in frees space, so more labels appear.
      const fontPx = 11 / transform.k;
      ctx.font = `${fontPx}px system-ui, sans-serif`;
      ctx.textAlign = "center";
      const priority = (n: Node) =>
        (n.id === selected ? 100 : 0) +
        (n.id === hoverId ? 50 : 0) +
        (!target || target.has(n.id) ? 10 : 0) +
        (m.get(n.id)?.p_known ?? 0);
      const placed: { x0: number; x1: number; y0: number; y1: number }[] = [];
      for (const n of [...nodes].sort((a, b) => priority(b) - priority(a))) {
        const emphasized = n.id === hoverId || n.id === selected;
        const inTarget = !target || target.has(n.id);
        const w = ctx.measureText(n.name).width;
        const y = n.y! + radiusOf(n.id) * starScale + 14 / transform.k;
        const box = { x0: n.x! - w / 2, x1: n.x! + w / 2, y0: y - fontPx, y1: y + 2 / transform.k };
        const hit = placed.some((b) => box.x0 < b.x1 && box.x1 > b.x0 && box.y0 < b.y1 && box.y1 > b.y0);
        if (hit && !emphasized) continue;
        placed.push(box);
        const a = emphasized ? 0.95 : inTarget ? 0.55 : 0.12;
        ctx.fillStyle = `rgba(215,225,255,${a})`;
        ctx.fillText(n.name, n.x!, y);
      }

      ctx.restore();
      frame = requestAnimationFrame(draw);
    };
    frame = requestAnimationFrame(draw);

    return () => {
      cancelAnimationFrame(frame);
      sim.stop();
      ro.disconnect();
      sel.on(".zoom", null);
      canvas.removeEventListener("mousemove", onMove);
      canvas.removeEventListener("click", onClick);
    };
  }, [graph]);

  return <canvas ref={canvasRef} className="star-map" />;
}
