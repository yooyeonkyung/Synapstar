import type { Concept, Graph, Mastery } from "../api";
import { STATUS_INFO, rgba } from "../constellation/style";

type Props = {
  concept: Concept;
  graph: Graph;
  mastery?: Mastery;
  onSelect: (id: string | null) => void;
};

export default function StarPanel({ concept, graph, mastery, onSelect }: Props) {
  const byId = new Map(graph.concepts.map((c) => [c.id, c]));
  const cluster = graph.clusters.find((c) => c.id === concept.cluster);
  const subtopics = graph.concepts.filter((c) => c.parent === concept.id).map((c) => c.id);
  const unlocks = graph.edges.filter((e) => e.source === concept.id).map((e) => e.target);
  const status = mastery?.status ?? "not_assessed";
  const info = STATUS_INFO[status];
  const p = mastery?.p_known ?? 0;

  const chips = (ids: string[]) =>
    ids.length ? (
      <div className="chips">
        {ids.map((id) => (
          <button key={id} className="chip" onClick={() => onSelect(id)}>
            {byId.get(id)?.name ?? id}
          </button>
        ))}
      </div>
    ) : (
      <p className="muted">None</p>
    );

  return (
    <aside className="star-panel">
      <button className="close" onClick={() => onSelect(null)} aria-label="Close">
        ×
      </button>
      <p className="eyebrow">
        {cluster?.name} · {concept.level === "topic" ? "Topic" : "Subtopic"}
      </p>
      <h2>{concept.name}</h2>
      <span className="status-badge" style={{ color: rgba(info.color, 1), borderColor: rgba(info.color, 0.5) }}>
        {info.label}
      </span>

      <section>
        <h3>Mastery</h3>
        {status === "not_assessed" ? (
          <p className="muted">Not diagnosed yet</p>
        ) : (
          <div className="mastery">
            <div className="bar">
              <div style={{ width: `${p * 100}%`, background: rgba(info.color, 0.9) }} />
            </div>
            <span>{Math.round(p * 100)}%</span>
          </div>
        )}
      </section>

      <section>
        <h3>Definition</h3>
        <p>{concept.definition}</p>
      </section>

      {concept.parent ? (
        <section>
          <h3>Part of</h3>
          {chips([concept.parent])}
        </section>
      ) : (
        subtopics.length > 0 && (
          <section>
            <h3>Subtopics</h3>
            {chips(subtopics)}
          </section>
        )
      )}

      <section>
        <h3>Prerequisites</h3>
        {chips(concept.prerequisites)}
      </section>

      <section>
        <h3>Unlocks</h3>
        {chips(unlocks)}
      </section>

      <section>
        <h3>Diagnosis history</h3>
        <p className="muted">Available after the diagnostic agent (Phase 3)</p>
      </section>

      <section>
        <h3>Learning materials</h3>
        <p className="muted">Available with the learning path (Phase 5)</p>
      </section>
    </aside>
  );
}
