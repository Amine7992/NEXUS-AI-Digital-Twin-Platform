"""Context Builder (spec section 14): turns the organization's current
Environment/Object/Alert/Event/Metric rows into the compact text block the
AI actually reasons over. Nothing here is invented — every line traces back
to a real row the caller can also see through the regular API.
"""
import uuid
from dataclasses import dataclass, field

from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.alert_repository import AlertRepository
from app.repositories.environment_repository import EnvironmentRepository
from app.repositories.event_repository import EventRepository
from app.repositories.metric_repository import MetricRepository


@dataclass
class BuiltContext:
    text: str
    """Deterministic, human-readable summary of what was included — shown to
    the user as `data_used` so they can verify the answer against real data
    without trusting the model's own account of its inputs."""
    data_used: list[str] = field(default_factory=list)
    is_empty: bool = False


async def build_context(db: AsyncSession, organization_id: uuid.UUID) -> BuiltContext:
    env_repo = EnvironmentRepository(db)
    alert_repo = AlertRepository(db)
    event_repo = EventRepository(db)
    metrics = MetricRepository(db)

    environments = await env_repo.list_for_organization(organization_id)
    if not environments:
        return BuiltContext(text="", data_used=[], is_empty=True)

    sections: list[str] = []
    data_used: list[str] = []
    total_objects = 0

    for env in environments:
        objects = await env_repo.list_objects(env.id)
        total_objects += len(objects)
        lines = [f"## Environment: {env.name} ({env.type.value}){' [DEMO DATA]' if env.is_demo else ''}"]

        for obj in objects:
            metric_rows = await metrics.latest_for_object(obj.id)
            metric_str = ", ".join(f"{m.key}={m.value}{m.unit or ''}" for m in metric_rows)
            parent_note = " (component)" if obj.parent_id else ""
            lines.append(
                f"- {obj.name}{parent_note}: type={obj.type.value}, status={obj.status.value}"
                + (f", {metric_str}" if metric_str else "")
            )
        sections.append("\n".join(lines))

    alerts = await alert_repo.list_unresolved_for_organization(organization_id)
    if alerts:
        alert_lines = ["## Unresolved alerts"]
        for a in alerts:
            alert_lines.append(f"- [{a.severity.value}] {a.title}: {a.description}")
        sections.append("\n".join(alert_lines))
        data_used.append(f"{len(alerts)} unresolved alert(s)")

    events = await event_repo.list_recent_for_organization(organization_id, limit=15)
    if events:
        event_lines = ["## Recent events"]
        for e in events:
            event_lines.append(f"- {e.created_at.isoformat()}: {e.title}")
        sections.append("\n".join(event_lines))
        data_used.append(f"{len(events)} recent event(s)")

    data_used.insert(
        0,
        f"{len(environments)} environment(s), {total_objects} object(s)"
        + (" (demo data)" if any(e.is_demo for e in environments) else ""),
    )

    return BuiltContext(text="\n\n".join(sections), data_used=data_used, is_empty=False)
