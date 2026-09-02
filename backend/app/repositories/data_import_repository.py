import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.data_import import DataImport
from app.models.environment import Environment


class DataImportRepository:
    """Scoped through Environment.organization_id, same pattern as SimulationRepository."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, data_import: DataImport) -> DataImport:
        self.db.add(data_import)
        await self.db.flush()
        return data_import

    async def list_for_environment(
        self, environment_id: uuid.UUID, organization_id: uuid.UUID
    ) -> list[DataImport]:
        result = await self.db.execute(
            select(DataImport)
            .join(Environment, DataImport.environment_id == Environment.id)
            .where(
                DataImport.environment_id == environment_id,
                Environment.organization_id == organization_id,
            )
            .order_by(DataImport.created_at.desc())
        )
        return list(result.scalars().all())
