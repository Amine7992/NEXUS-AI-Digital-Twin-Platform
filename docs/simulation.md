# Simulation

## What this is (and isn't)

The Simulation Lab runs a **deterministic, rule-based** model, not a trained
ML model and not a physics engine. Given a scenario's parameter changes, the
engine applies documented rules (e.g. "production speed -10% → throughput
scales linearly, energy consumption scales by a configured coefficient") to
produce a comparable before/after state. This is accurate to what it claims
to be: a first-pass estimate for exploring trade-offs, not a scientific
simulation. The UI must not imply more precision than the model provides.

## Architecture

```
SimulationEngine
├── Scenario     — named set of parameter deltas against a baseline
├── Parameters   — typed, validated inputs (speed, energy coefficient, ...)
├── Model        — the rule set that maps parameters → predicted metrics
├── Runner       — applies the model to a scenario, deterministic given the same inputs
└── Result       — baseline vs. simulated metrics, ready for the comparison UI
```

`Model` is the seam for future work: a simplified rule set today, replaceable
with a calibrated statistical or ML model later without changing `Scenario`,
`Runner`, or the API contract `Result` exposes to the frontend.

## Determinism

Given the same baseline state and the same scenario parameters, a run always
produces the same result. This matters for the comparison UI (re-running a
scenario shouldn't silently change the numbers) and for testing (`Runner` is
covered by unit tests asserting exact outputs for known inputs).
