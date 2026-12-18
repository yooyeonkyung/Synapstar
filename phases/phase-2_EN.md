# Phase 2 — BKT/KST engine

**Status:** Done

## Goal
A pure-Python engine (no I/O, no LLM) for mastery tracing and knowledge-structure reasoning.

## Tasks
- [x] Concept hierarchy: `level` (`topic` | `subtopic`) and `parent` (the topic a subtopic belongs to) in the domain JSON, DB, and `/api/graph`
- [x] `backend/app/engine/bkt.py`: Bayesian update for correct/incorrect (brief §10), partial credit leans toward incorrect: `0.3 × P(L|correct) + 0.7 × P(L|wrong)` (weight configurable), learning transition (`p_learn` = 0 during diagnosis)
- [x] `kst.py`: propagation (low prerequisite → lower dependents; clearly known concept → raise prerequisites), configurable strength with depth decay; outer fringe; topological sort
- [x] Hierarchy propagation: a known topic raises its subtopics; known subtopics raise their topic only partially (knowing the parts ≠ knowing the whole)
- [x] `selector.py`: top-down. Ask the target's topics first (by importance, then uncertainty); a correct topic skips ahead, a wrong/partial topic drills down into its subtopics
- [x] `stopping.py`: stop when every target concept's uncertainty is below threshold or the question limit is reached (default 15)
- [x] `metacog.py`: confidence (1–5) × correctness → known / illusion / hidden / unknown; confident = 4–5, not confident = 1–3 (uncertain leans toward "don't know")
- [x] Engine config (thresholds, propagation strength, defaults) in one place
- [x] pytest scenario tests (e.g., failing `entropy` lowers `information_gain`; known `logistic_regression` raises `sigmoid`)

## Done when
Scenario tests pass.

## Decisions
- `p_guess` = 0.1 (free-text answers are hard to guess); a concept is resolved at p ≤ 0.2 or p ≥ 0.75, so one clear answer from the prior resolves it.
- Drill-down depth is capped at 2 (topic → its parts) so 15 questions cover every topic; already-asked concepts are not re-asked while drilling.
- Ties between topics go to the one that covers more of the graph (the "bigger" concept).
- Partial answers count as incorrect for the confidence × correctness classification.
- Concepts never asked directly become known/unknown only when propagation pushes them past the thresholds; otherwise they stay not assessed.
- Example session (oracle learner): all 11 topics checked within 13 questions, 33/43 concepts resolved, no wrong inferences.
