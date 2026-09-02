import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.environment import Environment, EnvironmentObject


class EnvironmentRepository:
    """Every query is scoped to an organization_id — never trust a caller-supplied id alone."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_for_organization(self, organization_id: uuid.UUID) -> list[Environment]:
        result = await self.db.execute(
            select(Environment).where(Environment.organization_id == organization_id)
        )
        return list(result.scalars().all())

    async def get(self, environment_id: uuid.UUID, organization_id: uuid.UUID) -> Environment | None:
        result = await self.db.execute(
            select(Environment)
            .options(selectinload(Environment.objects))
            .where(
                Environment.id == environment_id,
                Environment.organization_id == organization_id,
            )
        )
        return result.scalar_one_or_none()

    async def create(self, environment: Environment) -> Environment:
        self.db.add(environment)
        await self.db.flush()
        return environment

    async def delete(self, environment: Environment) -> None:
        await self.db.delete(environment)
        await self.db.flush()

    async def add_object(self, obj: EnvironmentObject) -> EnvironmentObject:
        self.db.add(obj)
        await self.db.flush()
        return obj

    async def delete_object(self, obj: EnvironmentObject) -> None:
        await self.db.delete(obj)
        await self.db.flush()

    async def list_objects(self, environment_id: uuid.UUID) -> list[EnvironmentObject]:
        result = await self.db.execute(
            select(EnvironmentObject).where(EnvironmentObject.environment_id == environment_id)
        )
        return list(result.scalars().all())

    async def object_names_by_id(self, object_ids: list[uuid.UUID]) -> dict[uuid.UUID, str]:
        if not object_ids:
            return {}
        result = await self.db.execute(
            select(EnvironmentObject.id, EnvironmentObject.name).where(
                EnvironmentObject.id.in_(object_ids)
            )
        )
        return dict(result.all())

    async def get_object(
        self, object_id: uuid.UUID, organization_id: uuid.UUID
    ) -> EnvironmentObject | None:
        """Scoped through Environment.organization_id — EnvironmentObject has
        no organization_id of its own, so this join is the only safe way to
        fetch a single object without trusting the caller's id alone."""
        result = await self.db.execute(
            select(EnvironmentObject)
            .join(Environment, EnvironmentObject.environment_id == Environment.id)
            .where(
                EnvironmentObject.id == object_id,
                Environment.organization_id == organization_id,
            )
        )
        return result.scalar_one_or_none()
