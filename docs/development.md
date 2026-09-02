# Development

## Phase plan

NEXUS is being built incrementally rather than in one pass, verifying that
each phase compiles/tests/lints before moving to the next:

1. ~~Repository analysis~~
2. ~~Monorepo + infrastructure baseline~~
3. ~~Design system~~
4. ~~Landing page~~
5. ~~Authentication~~
6. ~~Command Center~~
7. ~~Digital Twin 3D engine~~
8. ~~NEXUS Builder~~
9. ~~Analytics~~
10. ~~AI Intelligence~~
11. ~~Anomaly detection~~ — folded into Analytics/Command Center's scoring
    (`scoring.py`, the analytics summary's anomaly timeline) rather than a
    separate module; there was no distinct rule set left to justify one.
12. ~~Simulation Lab~~
13. ~~Timeline~~
14. ~~Data import~~
15. ~~WebSocket / realtime~~
16. ~~Security, permissions, multi-tenancy~~ — role checks and
    organization-scoped repositories are in place across every route; see the
    Simulation Lab RBAC fix for the kind of gap this phase watches for.
17. ~~Tests~~ — 77 backend tests (`uv run pytest`), frontend gate is
    tsc + lint + build (no frontend unit-test framework is set up; see
    `docs/development.md`'s verification checklist for why that's the bar
    here rather than component tests).
18. **Performance** — ongoing. Addressed so far: capped unbounded Timeline
    queries (500 rows/kind) so a long-running org's history can't grow the
    response without bound. No profiling against real load has been done —
    there's no real load yet.
19. **UI/UX polish** — ongoing, informed by actual usage rather than done as
    a one-shot pass.
20. **Documentation + Docker + final QA** — docs are kept current per phase
    (this file, `README.md`, module docs under `docs/`); the backend Docker
    image now runs `alembic upgrade head` on start so a fresh Postgres
    volume gets its schema automatically. Final QA is continuous, not a
    single end-of-project step.

## Verification checklist per phase

- Frontend: `npx tsc --noEmit`, `npm run lint`, `npm run build`
- Backend: `uv run pytest`, `uv run ruff check .`
- Manual smoke test of the feature in the browser / via the API, not just
  type checks

`npm run lint` catches things `tsc`/`build` don't — e.g. React's
`set-state-in-effect` rule flagging a `useEffect` that calls a `useCallback`
which itself sets state, a pattern `next build` doesn't lint by default.

## Local workflow

Two independent dev servers, no monorepo task runner needed yet:

```bash
# terminal 1
cd backend && uv run uvicorn app.main:app --reload

# terminal 2
cd frontend && npm run dev
```
