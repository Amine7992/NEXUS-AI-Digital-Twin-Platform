# Database

## SQLite today, Postgres when available

This development machine has neither Docker nor a local PostgreSQL install.
The backend's SQLAlchemy layer (`app/core/database.py`) is written against
the async SQLAlchemy 2.0 API with no Postgres-specific types in the base
models, so `DATABASE_URL` is the only thing that changes:

- Local dev without Docker: `sqlite+aiosqlite:///./nexus.db` (default)
- Docker Compose / production: `postgresql+asyncpg://...` (see `docker-compose.yml`)

Both drivers (`aiosqlite`, `asyncpg`) are already in `backend/pyproject.toml`.

## Planned schema (spec section 25)

`Organization` is the multi-tenant root. Everything else hangs off it,
directly or through `Environment`:

```
Organization
└── User (role: admin/manager/engineer/analyst/viewer)
└── Environment (type: factory/hospital/university/... /custom)
    ├── EnvironmentObject (machine, room, sensor, vehicle, ...)
    │   └── ObjectMetric (time-series values per object)
    ├── Sensor
    ├── Event
    ├── Alert
    ├── Anomaly
    ├── AIInsight
    ├── Simulation
    │   └── SimulationResult
    └── DataSource
        └── Dataset
```

Migrations are managed with Alembic (`backend/alembic/`, added alongside the
first models). Foreign keys carry indexes on every column used to scope
queries by organization or environment, since that's the filter on nearly
every query in a multi-tenant app.

## Demo data

Where a real data source isn't available (no IoT feed, no uploaded dataset),
NEXUS ships synthetic demo datasets (Factory, Hospital, Smart Building) that
are labeled `DEMO DATA` in both the API response and the UI — never
presented as if they were live data from a real integration.
