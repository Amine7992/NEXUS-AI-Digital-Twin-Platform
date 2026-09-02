"""Category-score computation shared by Command Center and Analytics — one
place that defines what "system health" means, so the two pages can never
silently disagree."""
import uuid
from dataclasses import dataclass

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.environment import ObjectType
from app.repositories.metric_repository import MetricRepository


@dataclass
class CategoryScores:
    production: float | None
    quality: float | None
    energy: float | None
    machines: float | None

    @property
    def system_health(self) -> float | None:
        values = [v for v in (self.production, self.quality, self.energy, self.machines) if v is not None]
        return sum(values) / len(values) if values else None


async def category_scores(db: AsyncSession, environment_id: uuid.UUID) -> CategoryScores:
    metrics = MetricRepository(db)
    return CategoryScores(
        production=await metrics.latest_by_object_name(environment_id, "Production Line", "score"),
        quality=await metrics.latest_by_object_name(environment_id, "Quality Control", "score"),
        energy=await metrics.latest_by_object_name(environment_id, "Energy Grid", "score"),
        machines=await metrics.average_latest_by_type(environment_id, ObjectType.machine.value, "efficiency"),
    )


def average(values: list[float | None]) -> float | None:
    present = [v for v in values if v is not None]
    return sum(present) / len(present) if present else None
