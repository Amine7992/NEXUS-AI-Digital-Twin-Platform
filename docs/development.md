# Development

## Phase plan

NEXUS is being built incrementally rather than in one pass, verifying that
each phase compiles/tests/lints before moving to the next:

1. ~~Repository analysis~~
2. **Monorepo + infrastructure baseline** — this phase
3. Design system
4. Landing page
5. Authentication
6. Command Center
7. Digital Twin 3D engine
8. NEXUS Builder
9. Analytics
10. AI Intelligence
11. Anomaly detection
12. Simulation Lab
13. Timeline
14. Data import
15. WebSocket / realtime
16. Security, permissions, multi-tenancy
17. Tests
18. Performance
19. UI/UX polish
20. Documentation + Docker + final QA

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
