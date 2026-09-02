import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.simulation import Simulation, SimulationResult
from app.repositories.environment_repository import EnvironmentRepository
from app.repositories.simulation_repository import SimulationRepository
from app.schemas.simulation import (
    CategoryOutcomeResponse,
    ScenarioParametersSchema,
    SimulationCreate,
    SimulationDetail,
    SimulationResultResponse,
    SimulationSummary,
)
from app.services.exceptions import NotFound
from app.services.scoring import category_scores
from app.simulation.engine import CategoryBaseline, Runner, ScenarioParameters, SimulationResultData


def _to_outcome_response(outcome) -> CategoryOutcomeResponse:
    return CategoryOutcomeResponse(
        production=outcome.production,
        quality=outcome.quality,
        energy=outcome.energy,
        machines=outcome.machines,
        system_health=outcome.system_health,
    )


def _summarize(data: SimulationResultData) -> str:
    health_delta = (data.simulated.system_health or 0) - (data.baseline.system_health or 0)
    direction = "improves" if health_delta > 0.5 else "declines" if health_delta < -0.5 else "holds steady"
    return (
        f"System health {direction} ({health_delta:+.1f} pts). "
        f"Throughput x{data.throughput_multiplier:.2f}, "
        f"est. energy cost {data.estimated_cost_delta_pct:+.1f}%."
    )


def _result_to_response(result: SimulationResult) -> SimulationResultResponse:
    return SimulationResultResponse(
        id=result.id,
        baseline=CategoryOutcomeResponse(**result.baseline),
        simulated=CategoryOutcomeResponse(**result.simulated),
        throughput_multiplier=result.throughput_multiplier,
        energy_multiplier=result.energy_multiplier,
        estimated_cost_delta_pct=result.estimated_cost_delta_pct,
        summary=result.summary,
        created_at=result.created_at,
    )


async def create_simulation(
    db: AsyncSession,
    environment_id: uuid.UUID,
    organization_id: uuid.UUID,
    user_id: uuid.UUID,
    data: SimulationCreate,
) -> SimulationSummary:
    env = await EnvironmentRepository(db).get(environment_id, organization_id)
    if env is None:
        raise NotFound("Environment not found")

    simulation = Simulation(
        environment_id=environment_id,
        created_by_id=user_id,
        name=data.name,
        description=data.description,
        parameters=data.parameters.model_dump(),
    )
    simulation = await SimulationRepository(db).create(simulation)
    await db.commit()

    return SimulationSummary(
        id=simulation.id,
        name=simulation.name,
        description=simulation.description,
        parameters=ScenarioParametersSchema(**simulation.parameters),
        environment_id=simulation.environment_id,
        created_at=simulation.created_at,
        latest_result=None,
    )


async def list_simulations(
    db: AsyncSession, environment_id: uuid.UUID, organization_id: uuid.UUID
) -> list[SimulationSummary]:
    repo = SimulationRepository(db)
    simulations = await repo.list_for_environment(environment_id, organization_id)

    summaries = []
    for sim in simulations:
        results = await repo.list_results(sim.id)
        summaries.append(
            SimulationSummary(
                id=sim.id,
                name=sim.name,
                description=sim.description,
                parameters=ScenarioParametersSchema(**sim.parameters),
                environment_id=sim.environment_id,
                created_at=sim.created_at,
                latest_result=_result_to_response(results[0]) if results else None,
            )
        )
    return summaries


async def get_simulation_detail(
    db: AsyncSession, simulation_id: uuid.UUID, organization_id: uuid.UUID
) -> SimulationDetail:
    sim = await SimulationRepository(db).get_with_results(simulation_id, organization_id)
    if sim is None:
        raise NotFound("Simulation not found")

    results = [_result_to_response(r) for r in sim.results]
    return SimulationDetail(
        id=sim.id,
        name=sim.name,
        description=sim.description,
        parameters=ScenarioParametersSchema(**sim.parameters),
        environment_id=sim.environment_id,
        created_at=sim.created_at,
        latest_result=results[0] if results else None,
        results=results,
    )


async def run_simulation(
    db: AsyncSession, simulation_id: uuid.UUID, organization_id: uuid.UUID
) -> SimulationResultResponse:
    repo = SimulationRepository(db)
    sim = await repo.get(simulation_id, organization_id)
    if sim is None:
        raise NotFound("Simulation not found")

    baseline_scores = await category_scores(db, sim.environment_id)
    baseline = CategoryBaseline(
        production=baseline_scores.production,
        quality=baseline_scores.quality,
        energy=baseline_scores.energy,
        machines=baseline_scores.machines,
    )
    params = ScenarioParameters(**sim.parameters)
    data = Runner.run(baseline, params)

    result = SimulationResult(
        simulation_id=sim.id,
        baseline=_to_outcome_response(data.baseline).model_dump(),
        simulated=_to_outcome_response(data.simulated).model_dump(),
        throughput_multiplier=data.throughput_multiplier,
        energy_multiplier=data.energy_multiplier,
        estimated_cost_delta_pct=data.estimated_cost_delta_pct,
        summary=_summarize(data),
    )
    result = await repo.add_result(result)
    await db.commit()

    return _result_to_response(result)


async def delete_simulation(db: AsyncSession, simulation_id: uuid.UUID, organization_id: uuid.UUID) -> None:
    repo = SimulationRepository(db)
    sim = await repo.get(simulation_id, organization_id)
    if sim is None:
        raise NotFound("Simulation not found")
    await repo.delete(sim)
    await db.commit()


async def count_simulations(db: AsyncSession, organization_id: uuid.UUID) -> int:
    return await SimulationRepository(db).count_for_organization(organization_id)
