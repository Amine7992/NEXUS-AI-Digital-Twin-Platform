import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.environment import Environment
from app.models.simulation import Simulation, SimulationResult


class SimulationRepository:
    """Scoped through Environment.organization_id — Simulation has no
    organization_id of its own, same pattern as EnvironmentRepository.get_object."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_for_environment(
        self, environment_id: uuid.UUID, organization_id: uuid.UUID
    ) -> list[Simulation]:
        result = await self.db.execute(
            select(Simulation)
            .join(Environment, Simulation.environment_id == Environment.id)
            .where(
                Simulation.environment_id == environment_id,
                Environment.organization_id == organization_id,
            )
            .order_by(Simulation.created_at.desc())
        )
        return list(result.scalars().all())

    async def get(self, simulation_id: uuid.UUID, organization_id: uuid.UUID) -> Simulation | None:
        result = await self.db.execute(
            select(Simulation)
            .join(Environment, Simulation.environment_id == Environment.id)
            .where(
                Simulation.id == simulation_id,
                Environment.organization_id == organization_id,
            )
        )
        return result.scalar_one_or_none()

    async def create(self, simulation: Simulation) -> Simulation:
        self.db.add(simulation)
        await self.db.flush()
        return simulation

    async def delete(self, simulation: Simulation) -> None:
        await self.db.delete(simulation)
        await self.db.flush()

    async def add_result(self, result: SimulationResult) -> SimulationResult:
        self.db.add(result)
        await self.db.flush()
        return result

    async def list_results(self, simulation_id: uuid.UUID) -> list[SimulationResult]:
        result = await self.db.execute(
            select(SimulationResult)
            .where(SimulationResult.simulation_id == simulation_id)
            .order_by(SimulationResult.created_at.desc())
        )
        return list(result.scalars().all())

    async def count_for_organization(self, organization_id: uuid.UUID) -> int:
        result = await self.db.execute(
            select(func.count(Simulation.id))
            .join(Environment, Simulation.environment_id == Environment.id)
            .where(Environment.organization_id == organization_id)
        )
        return result.scalar_one()

    async def get_with_results(
        self, simulation_id: uuid.UUID, organization_id: uuid.UUID
    ) -> Simulation | None:
        result = await self.db.execute(
            select(Simulation)
            .options(selectinload(Simulation.results))
            .join(Environment, Simulation.environment_id == Environment.id)
            .where(
                Simulation.id == simulation_id,
                Environment.organization_id == organization_id,
            )
        )
        return result.scalar_one_or_none()
