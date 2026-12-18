import { useEffect, useMemo, useState } from "react";
import { api, type Graph, type Mastery, type TargetSummary } from "./api";
import Legend from "./components/Legend";
import StarPanel from "./components/StarPanel";
import TargetToggle from "./components/TargetToggle";
import StarMap from "./constellation/StarMap";

const USER_ID = 1;

export default function App() {
  const [graph, setGraph] = useState<Graph | null>(null);
  const [mastery, setMastery] = useState<Map<string, Mastery>>(new Map());
  const [targets, setTargets] = useState<TargetSummary[]>([]);
  const [targetId, setTargetId] = useState<number | null>(null);
  const [targetConcepts, setTargetConcepts] = useState<Set<string> | null>(null);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([api.graph(), api.mastery(USER_ID), api.targets()])
      .then(([g, m, t]) => {
        setGraph(g);
        setMastery(new Map(m.map((x) => [x.concept_id, x])));
        setTargets(t);
      })
      .catch((e: Error) => setError(e.message));
  }, []);

  useEffect(() => {
    if (targetId === null) {
      setTargetConcepts(null);
      return;
    }
    api
      .target(targetId)
      .then((t) => setTargetConcepts(new Set(t.concepts.map((c) => c.concept_id))))
      .catch((e: Error) => setError(e.message));
  }, [targetId]);

  const selected = useMemo(
    () => graph?.concepts.find((c) => c.id === selectedId) ?? null,
    [graph, selectedId],
  );

  if (error) return <div className="center-message">Could not load the sky: {error}</div>;
  if (!graph) return <div className="center-message">Gathering stars…</div>;

  return (
    <div className="app">
      <StarMap
        graph={graph}
        mastery={mastery}
        targetConcepts={targetConcepts}
        selectedId={selectedId}
        onSelect={setSelectedId}
      />
      <header className="brand">
        <h1>Synapstar</h1>
        <p>Your brain's constellation</p>
      </header>
      <TargetToggle targets={targets} selected={targetId} onChange={setTargetId} />
      <Legend />
      {selected && (
        <StarPanel
          concept={selected}
          graph={graph}
          mastery={mastery.get(selected.id)}
          onSelect={setSelectedId}
        />
      )}
    </div>
  );
}
