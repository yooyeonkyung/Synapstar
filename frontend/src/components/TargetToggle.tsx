import type { TargetSummary } from "../api";

type Props = {
  targets: TargetSummary[];
  selected: number | null;
  onChange: (id: number | null) => void;
};

export default function TargetToggle({ targets, selected, onChange }: Props) {
  return (
    <nav className="target-toggle" aria-label="Target constellation">
      <button className={selected === null ? "active" : ""} onClick={() => onChange(null)}>
        All stars
      </button>
      {targets.map((t) => (
        <button
          key={t.id}
          className={selected === t.id ? "active" : ""}
          onClick={() => onChange(t.id)}
          title={`${t.concept_count} concepts`}
        >
          {t.title}
        </button>
      ))}
    </nav>
  );
}
