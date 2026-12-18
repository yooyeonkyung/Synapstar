import { STAR_COLOR, STATUS_INFO, rgba } from "../constellation/style";

export default function Legend() {
  const illusion = STATUS_INFO.misconception.color;
  const pending = STATUS_INFO.not_assessed.color;
  return (
    <aside className="legend">
      <div className="legend-row">
        <span className="legend-scale">
          {[4, 6, 9].map((size, i) => (
            <span
              key={size}
              className="legend-dot"
              style={{
                width: size,
                height: size,
                background: rgba(STAR_COLOR, 0.4 + i * 0.3),
                boxShadow: `0 0 ${size}px ${rgba(STAR_COLOR, 0.3 + i * 0.25)}`,
              }}
            />
          ))}
        </span>
        <span className="legend-label">Star</span>
        <span className="legend-hint">Bigger and brighter = better known</span>
      </div>
      <div className="legend-row">
        <span className="legend-scale">
          <span
            className="legend-dot flicker"
            style={{ background: rgba(illusion, 1), boxShadow: `0 0 8px ${rgba(illusion, 0.8)}` }}
          />
        </span>
        <span className="legend-label">{STATUS_INFO.misconception.label}</span>
        <span className="legend-hint">{STATUS_INFO.misconception.hint}</span>
      </div>
      <div className="legend-row">
        <span className="legend-scale">
          <span className="legend-dot" style={{ border: `1px solid ${rgba(pending, 0.6)}` }} />
        </span>
        <span className="legend-label">{STATUS_INFO.not_assessed.label}</span>
        <span className="legend-hint">{STATUS_INFO.not_assessed.hint}</span>
      </div>
    </aside>
  );
}
