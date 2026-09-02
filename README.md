# NEXUS — AI Digital Twin Platform

NEXUS turns a real environment (factory, hospital, campus, smart building, data
center, logistics site, or a custom environment) into an interactive digital
twin: a 3D model wired to live and imported data, an AI layer that explains
what's happening and why, a rule-based simulation engine for testing "what
if" scenarios, and analytics/timeline views for investigating incidents.

The core loop the product is built around:

```
OBSERVE → UNDERSTAND → ASK AI → PREDICT → SIMULATE → DECIDE
```

## Status

Early scaffold. Landing page, auth, Command Center, the 3D Digital Twin
engine, Builder, Analytics, AI Intelligence, Simulation Lab and Timeline are
being built incrementally (see `docs/development.md` for the phase plan).
What exists today: the monorepo skeleton, the design-system baseline
(shadcn/ui + Tailwind v4), and a FastAPI backend with health/diagnostic
endpoints, an async SQLAlchemy layer, and a provider-agnostic AI abstraction
wired to a local Ollama model.

## Architecture

```
nexus/
├── frontend/          Next.js 16 (App Router) + TypeScript + Tailwind v4 + shadcn/ui
│                       React Three Fiber / Drei / Three.js, GSAP, Motion, Recharts, Zustand
├── backend/            FastAPI + Pydantic v2 + SQLAlchemy 2.0 (async) + Alembic
│   └── app/
│       ├── api/        HTTP routes
│       ├── core/       config, database, security
│       ├── models/     SQLAlchemy models
│       ├── schemas/     Pydantic schemas
│       ├── services/    business logic
│       ├── repositories/ data access
│       ├── ai/          AIProvider abstraction (Ollama, OpenAI, ...)
│       ├── simulation/  deterministic simulation engine
│       ├── analytics/   analytics/anomaly services
│       └── websocket/   realtime channels
├── infrastructure/
│   ├── docker/          Dockerfiles
│   └── scripts/
├── docs/
└── docker-compose.yml
```

See `docs/architecture.md` for the reasoning behind these boundaries.

## Why no Docker/Postgres requirement yet

This environment doesn't have Docker Desktop or a local PostgreSQL install.
Rather than block on that, the backend defaults to a local **SQLite** file
(`backend/nexus.db`) via the same async SQLAlchemy layer that talks to
Postgres — switching is a `DATABASE_URL` change, nothing else. Docker Compose
is included and ready for the moment Postgres/Docker are available; it is not
required for local development today. Anything backed by SQLite/demo data
instead of a real integration is labeled as such in the UI and code — see
`docs/database.md`.

## Getting started

### Backend

```bash
cd backend
uv sync                      # installs into backend/.venv (pinned to Python 3.12)
cp ../.env.example .env      # edit as needed; defaults to SQLite + local Ollama
uv run uvicorn app.main:app --reload
```

- `GET /health` — liveness check
- `GET /api/v1/health/diagnostic` — DB + AI provider connectivity

Run tests: `uv run pytest`. Lint: `uv run ruff check .`

### Frontend

```bash
cd frontend
npm install
cp ../.env.example .env.local   # only NEXT_PUBLIC_API_URL is used here
npm run dev
```

Open http://localhost:3000.

### AI provider (Ollama)

NEXUS defaults to a local Ollama model so the AI features work with zero
external accounts. Install [Ollama](https://ollama.com), then:

```bash
ollama pull llama3.2
```

The backend's `AIProvider` interface (`backend/app/ai/`) is provider-agnostic
— swapping to OpenAI or another vendor is a config change (`AI_PROVIDER`),
not a code change to the rest of the app. See `docs/ai.md`.

### Full stack with Docker (once Docker Desktop is installed)

```bash
cp .env.example .env
docker compose up --build
```

This runs Postgres, the backend, and the frontend together.

## Documentation

- `docs/architecture.md` — system architecture and module boundaries
- `docs/ai.md` — AI provider abstraction, context building, RAG readiness
- `docs/3d.md` — Digital Twin 3D engine (React Three Fiber)
- `docs/simulation.md` — deterministic Simulation Engine
- `docs/database.md` — data model, SQLite/Postgres portability
- `docs/development.md` — phase plan and contribution workflow

## Environment variables

See `.env.example` at the repo root for the full list (database, secrets,
CORS, AI provider). Never commit a real `.env` file.
