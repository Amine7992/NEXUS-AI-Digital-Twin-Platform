import uuid
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.alert import Alert


class AlertRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, alert: Alert) -> Alert:
        self.db.add(alert)
        await self.db.flush()
        return alert

    async def get(self, alert_id: uuid.UUID, organization_id: uuid.UUID) -> Alert | None:
        result = await self.db.execute(
            select(Alert).where(Alert.id == alert_id, Alert.organization_id == organization_id)
        )
        return result.scalar_one_or_none()

    async def resolve(self, alert: Alert) -> Alert:
        alert.is_resolved = True
        await self.db.flush()
        return alert

    async def list_unresolved_for_organization(self, organization_id: uuid.UUID) -> list[Alert]:
        result = await self.db.execute(
            select(Alert)
            .where(Alert.organization_id == organization_id, Alert.is_resolved.is_(False))
            .order_by(Alert.created_at.desc())
        )
        return list(result.scalars().all())

    async def list_for_timeline(
        self,
        organization_id: uuid.UUID,
        environment_id: uuid.UUID | None = None,
        since: datetime | None = None,
        limit: int = 500,
    ) -> list[Alert]:
        stmt = select(Alert).where(Alert.organization_id == organization_id)
        if environment_id is not None:
            stmt = stmt.where(Alert.environment_id == environment_id)
        if since is not None:
            stmt = stmt.where(Alert.created_at >= since)
        stmt = stmt.order_by(Alert.created_at.desc()).limit(limit)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def list_for_object(self, object_id: uuid.UUID) -> list[Alert]:
        result = await self.db.execute(
            select(Alert).where(Alert.object_id == object_id).order_by(Alert.created_at.desc())
        )
        return list(result.scalars().all())
