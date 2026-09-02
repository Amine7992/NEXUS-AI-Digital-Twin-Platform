import uuid
from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.environment import EnvironmentObject
from app.models.metric import ObjectMetric


class MetricRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def record(self, metric: ObjectMetric) -> ObjectMetric:
        self.db.add(metric)
        await self.db.flush()
        return metric

    async def latest_value(self, object_id: uuid.UUID, key: str) -> float | None:
        result = await self.db.execute(
            select(ObjectMetric.value)
            .where(ObjectMetric.object_id == object_id, ObjectMetric.key == key)
            .order_by(ObjectMetric.recorded_at.desc())
            .limit(1)
        )
        return result.scalar_one_or_none()

    async def latest_for_object(self, object_id: uuid.UUID) -> list[ObjectMetric]:
        """The most recent row per distinct metric key for one object."""
        latest_per_key = (
            select(ObjectMetric.key, func.max(ObjectMetric.recorded_at).label("latest"))
            .where(ObjectMetric.object_id == object_id)
            .group_by(ObjectMetric.key)
            .subquery()
        )
        result = await self.db.execute(
            select(ObjectMetric)
            .join(
                latest_per_key,
                (ObjectMetric.key == latest_per_key.c.key)
                & (ObjectMetric.recorded_at == latest_per_key.c.latest),
            )
            .where(ObjectMetric.object_id == object_id)
        )
        return list(result.scalars().all())

    async def series_for_object(
        self, object_id: uuid.UUID, key: str, since: datetime | None = None
    ) -> list[ObjectMetric]:
        """Full ordered history for one object+key — the actual time series a
        trend chart plots, as opposed to `latest_value`'s single point."""
        stmt = select(ObjectMetric).where(ObjectMetric.object_id == object_id, ObjectMetric.key == key)
        if since is not None:
            stmt = stmt.where(ObjectMetric.recorded_at >= since)
        stmt = stmt.order_by(ObjectMetric.recorded_at.asc())
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def latest_by_object_name(
        self, environment_id: uuid.UUID, object_name: str, key: str
    ) -> float | None:
        result = await self.db.execute(
            select(ObjectMetric.value)
            .join(EnvironmentObject, ObjectMetric.object_id == EnvironmentObject.id)
            .where(
                EnvironmentObject.environment_id == environment_id,
                EnvironmentObject.name == object_name,
                ObjectMetric.key == key,
            )
            .order_by(ObjectMetric.recorded_at.desc())
            .limit(1)
        )
        return result.scalar_one_or_none()

    async def average_latest_by_type(
        self, environment_id: uuid.UUID, object_type: str, key: str
    ) -> float | None:
        """Average of each matching object's most recent value for `key`.

        SQLite/Postgres-portable: takes the latest metric row per object via a
        correlated MAX(recorded_at), then averages those values in Python
        rather than relying on dialect-specific DISTINCT ON syntax.
        """
        latest_per_object = (
            select(ObjectMetric.object_id, func.max(ObjectMetric.recorded_at).label("latest"))
            .join(EnvironmentObject, ObjectMetric.object_id == EnvironmentObject.id)
            .where(
                EnvironmentObject.environment_id == environment_id,
                EnvironmentObject.type == object_type,
                ObjectMetric.key == key,
            )
            .group_by(ObjectMetric.object_id)
            .subquery()
        )
        result = await self.db.execute(
            select(ObjectMetric.value)
            .join(
                latest_per_object,
                (ObjectMetric.object_id == latest_per_object.c.object_id)
                & (ObjectMetric.recorded_at == latest_per_object.c.latest),
            )
            .where(ObjectMetric.key == key)
        )
        values = [row for row in result.scalars().all()]
        return sum(values) / len(values) if values else None
