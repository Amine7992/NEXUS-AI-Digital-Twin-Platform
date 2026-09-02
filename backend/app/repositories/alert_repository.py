import uuid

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

    async def list_unresolved_for_organization(self, organization_id: uuid.UUID) -> list[Alert]:
        result = await self.db.execute(
            select(Alert)
            .where(Alert.organization_id == organization_id, Alert.is_resolved.is_(False))
            .order_by(Alert.created_at.desc())
        )
        return list(result.scalars().all())

    async def list_for_object(self, object_id: uuid.UUID) -> list[Alert]:
        result = await self.db.execute(
            select(Alert).where(Alert.object_id == object_id).order_by(Alert.created_at.desc())
        )
        return list(result.scalars().all())
