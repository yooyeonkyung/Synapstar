# Synapstar

Synapstar maps what you know as **your brain's constellation** and what you need to learn (a course or a job posting) as **target constellations**, overlays them on one night sky, and uses an LLM agent that asks diagnostic questions to uncover what you don't know you don't know.

**KST-based knowledge structure + BKT-style mastery tracing + LLM agent**

- Project brief: [Synapstar_PROJECT_BRIEF_EN.md](Synapstar_PROJECT_BRIEF_EN.md)
- Development phases: [phases/](phases/)

## Quick start

```bash
cp .env.example .env
docker compose up --build
```

- Frontend: http://localhost:5173
- Backend API: http://localhost:8000/api/health (docs at `/docs`)

The backend applies migrations and seeds the domain graph on startup. To load mock mastery data for the constellation view:

```bash
docker compose exec backend python -m app.scripts.seed --mock
```

## Backend development (without Docker)

```bash
cd backend
uv sync
uv run pytest
uv run uvicorn app.main:app --reload
```

## Progress

| Phase | Scope | Status |
|---|---|---|
| 0 | Project skeleton | Done |
| 1 | Domain graph + constellation view | Done |
| 2 | BKT/KST engine | Done |
| 3 | Diagnostic agent + chat UI | Not started |
| 4 | Simulated learner evaluation | Not started |
| 5 | Learning path + RAG sources | Not started |
| 6 | JD constellation | Not started |
| 7 | Animation and future features | Not started |
