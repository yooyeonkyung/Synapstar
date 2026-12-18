export type Cluster = { id: string; name: string };
export type Concept = {
  id: string;
  name: string;
  definition: string;
  cluster: string;
  level: "topic" | "subtopic";
  parent: string | null;
  prerequisites: string[];
};
export type Edge = { source: string; target: string };
export type Graph = { clusters: Cluster[]; concepts: Concept[]; edges: Edge[] };

export type TargetSummary = { id: number; type: string; title: string; concept_count: number };
export type TargetDetail = {
  id: number;
  type: string;
  title: string;
  concepts: { concept_id: string; importance_weight: number }[];
};

export type MasteryStatus = "known" | "hidden" | "unknown" | "misconception" | "not_assessed";
export type Mastery = {
  concept_id: string;
  p_known: number;
  status: MasteryStatus;
  last_updated: string;
};

async function get<T>(path: string): Promise<T> {
  const res = await fetch(`/api${path}`);
  if (!res.ok) throw new Error(`${path}: ${res.status}`);
  return res.json();
}

export const api = {
  graph: () => get<Graph>("/graph"),
  targets: () => get<TargetSummary[]>("/targets"),
  target: (id: number) => get<TargetDetail>(`/targets/${id}`),
  mastery: (userId: number) => get<Mastery[]>(`/users/${userId}/mastery`),
};
