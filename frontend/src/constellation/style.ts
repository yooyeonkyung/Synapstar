import type { MasteryStatus } from "../api";

export type RGB = [number, number, number];

// One star color for every diagnosed status except illusion; mastery shows through size and brightness only.
export const STAR_COLOR: RGB = [255, 238, 205];

export const STATUS_INFO: Record<MasteryStatus, { label: string; color: RGB; hint: string }> = {
  known: { label: "Known star", color: STAR_COLOR, hint: "Confident and correct" },
  hidden: { label: "Hidden star", color: STAR_COLOR, hint: "Correct but not confident" },
  unknown: { label: "Unknown star", color: STAR_COLOR, hint: "Not confident and incorrect" },
  misconception: {
    label: "Illusion star",
    color: [255, 84, 138],
    hint: "Confident but wrong",
  },
  not_assessed: { label: "Not yet diagnosed", color: [170, 180, 215], hint: "No evidence yet" },
};

export const CLUSTER_HUES: RGB[] = [
  [96, 120, 255],
  [170, 90, 255],
  [60, 190, 220],
  [255, 120, 200],
  [90, 220, 160],
  [255, 180, 90],
];

export const rgba = ([r, g, b]: RGB, a: number) => `rgba(${r},${g},${b},${a})`;

/** Continuous mapping from mastery to star appearance (brief §7.2). */
export function starAppearance(p: number, status: MasteryStatus, time: number, phase: number) {
  const color = STATUS_INFO[status].color;
  if (status === "not_assessed") {
    return { radius: 4, alpha: 0.35, color, outline: true };
  }
  const radius = status === "misconception" ? Math.max(5, 3 + 7 * p) : 3 + 7 * p;
  const brightness = 0.25 + 0.75 * p;
  let twinkle: number;
  if (status === "misconception") {
    // Irregular flicker so illusion stars stand out from calm twinkling.
    const fast = Math.abs(Math.sin(time * 7.3 + phase));
    const gate = Math.sin(time * 1.7 + phase * 2) > 0.3 ? 1 : 0.45;
    twinkle = (0.55 + 0.45 * fast) * gate;
  } else {
    const speed = 0.6 + 3.4 * p;
    const amp = 0.08 + 0.25 * p;
    twinkle = 1 - amp * (0.5 + 0.5 * Math.sin(time * speed + phase));
  }
  return {
    radius,
    alpha: status === "misconception" ? twinkle : brightness * twinkle,
    color,
    outline: false,
  };
}
