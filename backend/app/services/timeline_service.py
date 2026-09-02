import uuid
from datetime import UTC, datetime, timedelta

from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.alert_repository import AlertRepository
from app.repositories.environment_repository import EnvironmentRepository
from app.repositories.event_repository import EventRepository
from app.schemas.timeline import TimelineEntry, TimelineKind, TimelineResponse
from app.services.exceptions import NotFound


async def get_timeline(
    db: AsyncSession,
    organization_id: uuid.UUID,
    environment_id: uuid.UUID | None,
    hours: int | None,
    kind: TimelineKind | None,
    severity: str | None,
) -> TimelineResponse:
    """Alerts and events are each capped at 500 rows (most recent first) in
    the repository query — "full incident history" without a cap would grow
    unbounded on a long-running organization. A real "load more" / cursor
    pagination is the natural next step once an organization's history
    actually exceeds that in practice; not built ahead of that need."""
    env_repo = EnvironmentRepository(db)
    environments = await env_repo.list_for_organization(organization_id)
    env_name_by_id = {e.id: e.name for e in environments}

    if environment_id is not None and environment_id not in env_name_by_id:
        raise NotFound("Environment not found")

    since = datetime.now(UTC) - timedelta(hours=hours) if hours else None

    alerts = (
        []
        if kind == "event"
        else await AlertRepository(db).list_for_timeline(organization_id, environment_id, since)
    )
    # Severity only applies to alerts — events have none, so filtering by
    # severity implicitly narrows to alerts even without an explicit kind filter.
    events = (
        []
        if kind == "alert" or severity is not None
        else await EventRepository(db).list_for_timeline(organization_id, environment_id, since)
    )
    if severity is not None:
        alerts = [a for a in alerts if a.severity.value == severity]

    object_ids = [a.object_id for a in alerts if a.object_id] + [e.object_id for e in events if e.object_id]
    object_name_by_id = await env_repo.object_names_by_id(list({*object_ids}))

    entries = [
        TimelineEntry(
            id=a.id,
            kind="alert",
            severity=a.severity,
            title=a.title,
            description=a.description,
            environment_id=a.environment_id,
            environment_name=env_name_by_id.get(a.environment_id, "Unknown"),
            object_name=object_name_by_id.get(a.object_id) if a.object_id else None,
            is_resolved=a.is_resolved,
            created_at=a.created_at,
        )
        for a in alerts
    ] + [
        TimelineEntry(
            id=e.id,
            kind="event",
            severity=None,
            title=e.title,
            description=e.description,
            environment_id=e.environment_id,
            environment_name=env_name_by_id.get(e.environment_id, "Unknown"),
            object_name=object_name_by_id.get(e.object_id) if e.object_id else None,
            is_resolved=None,
            created_at=e.created_at,
        )
        for e in events
    ]
    entries.sort(key=lambda entry: entry.created_at, reverse=True)

    return TimelineResponse(entries=entries)


async def resolve_alert(db: AsyncSession, alert_id: uuid.UUID, organization_id: uuid.UUID) -> TimelineEntry:
    repo = AlertRepository(db)
    alert = await repo.get(alert_id, organization_id)
    if alert is None:
        raise NotFound("Alert not found")

    alert = await repo.resolve(alert)
    await db.commit()

    env = await EnvironmentRepository(db).get(alert.environment_id, organization_id)
    object_name = None
    if alert.object_id:
        names = await EnvironmentRepository(db).object_names_by_id([alert.object_id])
        object_name = names.get(alert.object_id)

    return TimelineEntry(
        id=alert.id,
        kind="alert",
        severity=alert.severity,
        title=alert.title,
        description=alert.description,
        environment_id=alert.environment_id,
        environment_name=env.name if env else "Unknown",
        object_name=object_name,
        is_resolved=alert.is_resolved,
        created_at=alert.created_at,
    )
