"""Deterministic, rule-based Simulation Engine.

See docs/simulation.md: this is a first-pass estimate built from documented
coefficients, not a trained model or a physics engine. No AI or HTTP
dependency here — `Runner.run` is a pure function of `CategoryBaseline` and
`ScenarioParameters`, which is what makes it independently unit-testable and
guarantees the same inputs always produce the same result.
"""
from dataclasses import dataclass


def _clamp(value: float, lo: float = 0.0, hi: float = 100.0) -> float:
    return max(lo, min(hi, value))


@dataclass(frozen=True)
class ScenarioParameters:
    """Typed, validated deltas a scenario applies against the baseline.

    Each is a percentage change (-100..100) from the environment's current
    state. `Runner` never receives anything outside that range — validation
    happens once, at the API boundary (see `schemas/simulation.py`).
    """

    production_speed_delta_pct: float = 0.0
    staffing_delta_pct: float = 0.0
    maintenance_frequency_delta_pct: float = 0.0
    energy_price_delta_pct: float = 0.0


@dataclass(frozen=True)
class CategoryBaseline:
    """The "before" state a scenario is compared against — the same
    category scores Command Center and Analytics already compute."""

    production: float | None
    quality: float | None
    energy: float | None
    machines: float | None


@dataclass(frozen=True)
class CategoryOutcome:
    production: float | None
    quality: float | None
    energy: float | None
    machines: float | None

    @property
    def system_health(self) -> float | None:
        values = [v for v in (self.production, self.quality, self.energy, self.machines) if v is not None]
        return sum(values) / len(values) if values else None


@dataclass(frozen=True)
class SimulationResultData:
    baseline: CategoryOutcome
    simulated: CategoryOutcome
    throughput_multiplier: float
    energy_multiplier: float
    estimated_cost_delta_pct: float


class Runner:
    """Applies the Model's rule set to a scenario. Deterministic: same
    baseline + same parameters always produces the same `SimulationResultData`.

    The rule set (Model), documented here rather than hidden in arithmetic:
    - Production speed is the primary lever: it scales throughput linearly
      and drags quality and machine efficiency down when pushed up (wear,
      less time per unit), or frees up slack for them when pulled down.
    - Energy consumption tracks production speed at an 0.8 coefficient
      (running faster costs more, but not 1:1 — some load is fixed) plus a
      small contribution from maintenance frequency (more maintenance runs
      draw power too).
    - Maintenance frequency improves quality and machine efficiency, at a
      diminishing 0.3/0.4 coefficient — more upkeep helps, but with
      diminishing practical return per additional percent.
    - Staffing affects quality and machine efficiency modestly (0.2/0.15) —
      more hands catch more defects and keep machines tended, but neither
      scales output directly the way production speed does.
    - Energy price is a pure cost input: it does not affect any category
      score, only the estimated cost delta.
    """

    @staticmethod
    def run(baseline: CategoryBaseline, params: ScenarioParameters) -> SimulationResultData:
        speed = params.production_speed_delta_pct
        staffing = params.staffing_delta_pct
        maintenance = params.maintenance_frequency_delta_pct
        energy_price = params.energy_price_delta_pct

        throughput_multiplier = 1 + speed / 100
        energy_multiplier = 1 + (speed / 100) * 0.8 + (maintenance / 100) * 0.1

        quality_delta = -0.5 * max(0.0, speed) + 0.3 * maintenance + 0.2 * staffing
        machine_delta = -0.2 * max(0.0, speed) + 0.4 * maintenance + 0.15 * staffing
        production_delta = speed  # production score tracks throughput 1:1

        def apply(base: float | None, delta: float) -> float | None:
            return _clamp(base + delta) if base is not None else None

        # Energy score is inverted: higher consumption is worse, so it moves
        # opposite the energy_multiplier's growth.
        energy_delta = -(energy_multiplier - 1) * 100

        simulated = CategoryOutcome(
            production=apply(baseline.production, production_delta),
            quality=apply(baseline.quality, quality_delta),
            energy=apply(baseline.energy, energy_delta),
            machines=apply(baseline.machines, machine_delta),
        )
        baseline_outcome = CategoryOutcome(
            production=baseline.production,
            quality=baseline.quality,
            energy=baseline.energy,
            machines=baseline.machines,
        )

        estimated_cost_delta_pct = (energy_multiplier - 1) * 100 + energy_price

        return SimulationResultData(
            baseline=baseline_outcome,
            simulated=simulated,
            throughput_multiplier=round(throughput_multiplier, 4),
            energy_multiplier=round(energy_multiplier, 4),
            estimated_cost_delta_pct=round(estimated_cost_delta_pct, 2),
        )
