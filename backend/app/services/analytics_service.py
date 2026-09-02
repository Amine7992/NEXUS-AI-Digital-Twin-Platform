import uuid
from datetime import UTC, datetime, timedelta

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.environment import ObjectType
from app.repositories.alert_repository import AlertRepository
from app.repositories.environment_repository import EnvironmentRepository
from app.repositories.event_repository import EventRepository
from app.repositories.metric_repository import MetricRepository
from app.schemas.analytics import (
    AnalyticsSummary,
    AnomalyTimelineEntry,
    CorrelationPoint,
    DistributionBucket,
    ObjectTimeSeries,
    TimeSeriesPoint,
)
from app.schemas.command_center import CategoryScoresResponse
from app.services.exceptions import NotFound
from app.services.scoring import category_scores


async def get_object_series(
    db: AsyncSession, object_id: uuid.UUID, key: str, organization_id: uuid.UUID, hours: int | None
) -> ObjectTimeSeries:
    obj = await EnvironmentRepository(db).get_object(object_id, organization_id)
    if obj is None:
        raise NotFound("Object not found")

    since = datetime.now(UTC) - timedelta(hours=hours) if hours else None
    rows = await MetricRepository(db).series_for_object(object_id, key, since=since)

    return ObjectTimeSeries(
        object_id=obj.id,
        object_name=obj.name,
        key=key,
        unit=rows[0].unit if rows else None,
        points=[TimeSeriesPoint(recorded_at=r.recorded_at, value=r.value) for r in rows],
    )


async def get_environment_analytics(
    db: AsyncSession, environment_id: uuid.UUID, organization_id: uuid.UUID
) -> AnalyticsSummary:
    env_repo = EnvironmentRepository(db)
    env = await env_repo.get(environment_id, organization_id)
    if env is None:
        raise NotFound("Environment not found")

    metrics = MetricRepository(db)
    scores = await category_scores(db, environment_id)
    kpis = CategoryScoresResponse(
        system_health=scores.system_health,
        production=scores.production,
        quality=scores.quality,
        energy=scores.energy,
        machines=scores.machines,
    )

    machines = [o for o in env.objects if o.type == ObjectType.machine]
    distribution = []
    correlation = []
    for machine in machines:
        efficiency = await metrics.latest_value(machine.id, "efficiency")
        temperature = await metrics.latest_value(machine.id, "temperature")
        if efficiency is not None:
            distribution.append(DistributionBucket(name=machine.name, value=efficiency))
        if efficiency is not None and temperature is not None:
            correlation.append(CorrelationPoint(name=machine.name, x=temperature, y=efficiency))

    object_name_by_id = {o.id: o.name for o in env.objects}
    alerts = await AlertRepository(db).list_unresolved_for_organization(organization_id)
    events = await EventRepository(db).list_recent_for_organization(organization_id, limit=20)

    timeline = [
        AnomalyTimelineEntry(
            id=a.id,
            kind="alert",
            severity=a.severity.value,
            title=a.title,
            object_name=object_name_by_id.get(a.object_id) if a.object_id else None,
            created_at=a.created_at,
        )
        for a in alerts
        if a.environment_id == environment_id
    ] + [
        AnomalyTimelineEntry(
            id=e.id,
            kind="event",
            severity=None,
            title=e.title,
            object_name=object_name_by_id.get(e.object_id) if e.object_id else None,
            created_at=e.created_at,
        )
        for e in events
        if e.environment_id == environment_id
    ]
    timeline.sort(key=lambda entry: entry.created_at, reverse=True)

    return AnalyticsSummary(
        kpis=kpis,
        machine_efficiency_distribution=distribution,
        temperature_vs_efficiency=correlation,
        anomaly_timeline=timeline,
    )
