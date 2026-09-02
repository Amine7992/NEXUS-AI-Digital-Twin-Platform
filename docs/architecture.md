# Architecture

## Layering

The backend follows a conventional layered structure to keep business logic
out of HTTP concerns and out of the database layer:

```
api/          → HTTP request/response only, delegates to services
services/     → business logic, orchestrates repositories + ai + simulation
repositories/ → SQLAlchemy queries, one repository per aggregate
models/       → SQLAlchemy ORM models
schemas/      → Pydantic request/response contracts (never expose ORM models directly)
ai/           → AIProvider abstraction, isolated from every other module
simulation/   → deterministic SimulationEngine, no AI or HTTP dependencies
analytics/    → anomaly detection + trend/aggregation services
websocket/    → realtime channels (device telemetry, live demo data)
```

Routes never talk to the database directly, and services never import
FastAPI types — this keeps the business logic testable without spinning up
an HTTP server.

## Multi-tenancy

Every row that isn't global configuration belongs to an `Organization`.
Access control is enforced at the repository layer: repositories accept an
`organization_id` and scope every query to it, so a service can't
accidentally leak cross-tenant data by forgetting a `WHERE` clause in one
call site. See `docs/database.md`.

## Frontend

The frontend is a single Next.js App Router application. Routes map to the
product's main areas (landing, command center, digital twin, builder,
analytics, AI intelligence, simulation, timeline). 3D scenes are isolated in
client components under `features/*/components` so server components can
still own data fetching and layout. Cross-cutting UI state (selected object,
active environment, command palette) lives in Zustand stores under
`stores/`; server data is fetched per-route rather than duplicated into
global state.

## Why this split and not a bigger framework

The spec calls out avoiding architecture for architecture's sake. There is
no message queue, no separate microservice per domain, and no GraphQL layer
— a single FastAPI service and a single Next.js app cover the product's
actual needs today. Real-time delivery uses WebSocket directly instead of a
broker because the data volumes involved (a handful of environments per
organization, dashboard-scale updates) don't justify one yet. If that
changes, `websocket/` and `analytics/` are the seams where a broker would be
introduced without touching the rest of the app.
