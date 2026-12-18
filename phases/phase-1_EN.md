# Phase 1 — Domain graph + constellation view

**Status:** Done

## Goal
The star map renders mastery (mock data) and target constellations correctly.

## Tasks
- [x] `data/domain/traditional_ml.json`: concepts from brief Appendix A (`id`, `name`, `definition`, `cluster`, `prerequisites`)
- [x] Graph validation: unique IDs, every prerequisite exists, no cycles (DAG)
- [x] Alembic + tables: `concepts`, `concept_edges`, `targets`, `target_concepts`, `users`, `learner_mastery`, `bkt_params`
- [x] Seed script: JSON → DB, course target (all concepts, weight 1), default user
- [x] Mock mastery generator covering every status (`known`, `hidden`, `unknown`, `misconception`, `not_assessed`)
- [x] API: `GET /api/graph`, `GET /api/targets`, `GET /api/targets/{id}`, `GET /api/users/{id}/mastery`
- [x] Constellation view: d3-force layout + Canvas 2D, cluster forces, background stars, glow
- [x] Star rendering per brief §7.2: `p_known` maps continuously to size, brightness, twinkle speed; illusion stars use a distinct color + flicker; not assessed = outline only
- [x] Target toggle (constellation lines = prerequisite edges among the target's concepts), legend
- [x] Star detail panel: definition, mastery, status (history and materials are placeholders)

## Done when
Size/brightness mapping and the constellation toggle work on screen with mock data.

## Decisions
- Rendering: d3-force + Canvas 2D (full control over glow/twinkle; enough for 50–200 stars).
- Only illusion stars get a distinct color (pink). All other stars share one color; mastery shows through size and brightness only.
- Mock data (`seed --mock`) adds a temporary sample target "Sample: Classification basics" to check the toggle before JDs exist; removed in Phase 6.
