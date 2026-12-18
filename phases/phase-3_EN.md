# Phase 3 — Diagnostic agent + chat UI

**Status:** Not started

## Goal
A full diagnosis session runs in the UI and updates the constellation.

## Tasks
- [ ] LangGraph flow: select concept → choose question type → generate question → ask confidence 1–5 (interrupt) → wait for answer (interrupt) → grade → BKT/KST update → follow-up? → stop?
- [ ] Deterministic steps call the Phase 2 engine; LLM steps are limited to the right column of brief §6
- [ ] Pydantic schemas for every LLM output (e.g., `GradeResult{verdict, misconception_tags, rationale}`)
- [ ] LLM provider abstraction chosen via config; default: AWS Bedrock (Claude), credentials from env
- [ ] Rubrics `data/rubrics/<concept_id>.json`: key points, acceptable variations, tagged misconceptions, example questions per type. Claude drafts, the user reviews (topics first). 11 topic drafts done; 32 subtopics remaining
- [ ] Grading by LLM-as-judge: marks each key point covered / missing / wrong and tags misconceptions; the verdict is computed in code from coverage
- [ ] Ideal-behaviour rubric for every step (select, generate question, grade, follow-up, update, stop), applied per step, not only to the final result
- [ ] Tables `items`, `sessions`, `responses` (Alembic migration)
- [ ] PostgreSQL checkpointer for pause/resume
- [ ] API: start session, submit confidence, submit answer, get session state, resume
- [ ] Chat UI: question, confidence (1–5), answer, feedback; constellation refreshes after each update
- [ ] Langfuse tracing: one trace per session, one span per step with inputs/outputs, mastery before/after, prompt version, model, latency, tokens; step scores attached to spans

## Done when
Running a full diagnosis updates the constellation.
