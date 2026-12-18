# Phase 5 — Learning path + RAG sources

**Status:** Not started

## Goal
Each gap concept shows its recommended study order and textbook sources.

## Tasks
- [ ] Learning path: gap concepts of the selected target, topological order, outer fringe first (engine + API)
- [ ] Add Chroma to Docker Compose
- [ ] Store ISLR PDF + scikit-learn User Guide in S3
- [ ] Ingest from S3 → chunks + Bedrock Titan embeddings, tagged with concept IDs
- [ ] Flag topics that are weak even though their subtopics are known ("knows the parts, not the whole") and recommend studying them
- [ ] Per-concept source retrieval API
- [ ] Learning path screen; sources in the star detail panel; re-diagnose a single concept

## Done when
Each gap concept shows recommended order and sources.

## Notes
- Source documents live in S3 and are never committed.
