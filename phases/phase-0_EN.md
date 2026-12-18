# Phase 0 — Project skeleton

**Status:** Done

## Goal
Every service starts with one command.

## Tasks
- [x] Repo layout: `backend/`, `frontend/`, `data/`, `eval/`, `phases/`
- [x] `docker-compose.yml`: `db` (PostgreSQL 16), `backend` (FastAPI, :8000), `frontend` (Vite, :5173)
- [x] Backend: uv project (Python 3.12), FastAPI, settings from `.env` (pydantic-settings), SQLAlchemy 2 + psycopg
- [x] `GET /api/health` returns app status and DB connectivity
- [x] Frontend: Vite + React + TypeScript, calls `/api/health` through the dev proxy and shows the result
- [x] `.env.example`, `.gitignore` (excludes `*_KO.md`), `README.md`
- [x] Backend test for the health endpoint
- [x] `docker compose up` verified

## Done when
`docker compose up` → http://localhost:5173 shows backend OK and DB OK.

## Decisions
- Sync SQLAlchemy (async is unnecessary at this scale).
- Chroma, Langfuse, and Alembic are added in the phase that first needs them (5, 3, 1).
