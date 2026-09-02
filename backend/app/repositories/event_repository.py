import uuid
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.event import Event


class EventRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, event: Event) -> Event:
        self.db.add(event)
        await self.db.flush()
        return event

    async def list_recent_for_organization(
        self, organization_id: uuid.UUID, limit: int = 10
    ) -> list[Event]:
        result = await self.db.execute(
            select(Event)
            .where(Event.organization_id == organization_id)
            .order_by(Event.created_at.desc())
            .limit(limit)
        )
        return list(result.scalars().all())

    async def list_for_timeline(
        self,
        organization_id: uuid.UUID,
        environment_id: uuid.UUID | None = None,
        since: datetime | None = None,
        limit: int = 500,
    ) -> list[Event]:
        stmt = select(Event).where(Event.organization_id == organization_id)
        if environment_id is not None:
            stmt = stmt.where(Event.environment_id == environment_id)
        if since is not None:
            stmt = stmt.where(Event.created_at >= since)
        stmt = stmt.order_by(Event.created_at.desc()).limit(limit)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def list_for_object(self, object_id: uuid.UUID, limit: int = 20) -> list[Event]:
        result = await self.db.execute(
            select(Event)
            .where(Event.object_id == object_id)
            .order_by(Event.created_at.desc())
            .limit(limit)
        )
        return list(result.scalars().all())
