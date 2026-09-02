import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.base import AIProviderError, ChatMessage
from app.ai.factory import get_ai_provider
from app.core.templates import starter_layout
from app.models.environment import Environment, EnvironmentObject
from app.repositories.alert_repository import AlertRepository
from app.repositories.environment_repository import EnvironmentRepository
from app.repositories.event_repository import EventRepository
from app.repositories.metric_repository import MetricRepository
from app.schemas.environment import (
    EnvironmentCreate,
    EnvironmentDetail,
    EnvironmentObjectCreate,
    EnvironmentObjectNode,
    EnvironmentObjectUpdate,
    ObjectAIAnalysis,
    ObjectAlertSummary,
    ObjectDetail,
    ObjectEventSummary,
    ObjectMetricValue,
)
from app.services.exceptions import InvalidOperation, NotFound


async def get_environment_detail(
    db: AsyncSession, environment_id: uuid.UUID, organization_id: uuid.UUID
) -> EnvironmentDetail:
    env = await EnvironmentRepository(db).get(environment_id, organization_id)
    if env is None:
        raise NotFound("Environment not found")

    return EnvironmentDetail(
        id=env.id,
        name=env.name,
        type=env.type,
        is_demo=env.is_demo,
        objects=[EnvironmentObjectNode.model_validate(o) for o in env.objects],
    )


async def get_object_detail(
    db: AsyncSession, object_id: uuid.UUID, organization_id: uuid.UUID
) -> ObjectDetail:
    obj = await EnvironmentRepository(db).get_object(object_id, organization_id)
    if obj is None:
        raise NotFound("Object not found")

    metrics = await MetricRepository(db).latest_for_object(object_id)
    alerts = await AlertRepository(db).list_for_object(object_id)
    events = await EventRepository(db).list_for_object(object_id)

    return ObjectDetail(
        id=obj.id,
        name=obj.name,
        type=obj.type,
        status=obj.status,
        parent_id=obj.parent_id,
        metrics=[
            ObjectMetricValue(key=m.key, value=m.value, unit=m.unit, recorded_at=m.recorded_at)
            for m in metrics
        ],
        alerts=[
            ObjectAlertSummary(
                id=a.id,
                severity=a.severity,
                title=a.title,
                description=a.description,
                created_at=a.created_at,
            )
            for a in alerts
        ],
        events=[
            ObjectEventSummary(id=e.id, title=e.title, created_at=e.created_at) for e in events
        ],
    )


async def generate_object_ai_analysis(
    db: AsyncSession, object_id: uuid.UUID, organization_id: uuid.UUID
) -> ObjectAIAnalysis:
    detail = await get_object_detail(db, object_id, organization_id)

    provider = get_ai_provider()
    if not await provider.health_check():
        return ObjectAIAnalysis(
            available=False, provider=provider.name, reason=f"{provider.name} is unreachable"
        )

    metric_lines = "\n".join(f"- {m.key}: {m.value}{m.unit or ''}" for m in detail.metrics) or "none"
    alert_lines = "\n".join(f"- [{a.severity}] {a.title}: {a.description}" for a in detail.alerts) or "none"

    prompt = (
        f"You are analyzing a {detail.type} called '{detail.name}' in a DEMO industrial "
        f"digital twin (status: {detail.status}). In 2-3 short sentences: explain what the "
        "data suggests is happening, and what to check first. Be specific, reference the "
        "numbers, and do not add disclaimers about being an AI.\n\n"
        f"Current metrics:\n{metric_lines}\n\nActive alerts:\n{alert_lines}"
    )

    try:
        response = await provider.chat(
            [
                ChatMessage(role="system", content="You are a concise industrial operations analyst."),
                ChatMessage(role="user", content=prompt),
            ],
            temperature=0.2,
        )
    except AIProviderError:
        return ObjectAIAnalysis(available=False, provider=provider.name, reason="AI request failed")

    return ObjectAIAnalysis(available=True, content=response.content.strip(), provider=provider.name)


async def create_environment(
    db: AsyncSession, organization_id: uuid.UUID, data: EnvironmentCreate
) -> EnvironmentDetail:
    repo = EnvironmentRepository(db)
    environment = await repo.create(
        Environment(organization_id=organization_id, name=data.name, type=data.type, is_demo=False)
    )

    for starter, (x, y, z) in starter_layout(data.type):
        await repo.add_object(
            EnvironmentObject(
                environment_id=environment.id,
                name=starter.name,
                type=starter.type,
                position_x=x,
                position_y=y,
                position_z=z,
            )
        )

    await db.commit()
    return await get_environment_detail(db, environment.id, organization_id)


async def delete_environment(db: AsyncSession, environment_id: uuid.UUID, organization_id: uuid.UUID) -> None:
    repo = EnvironmentRepository(db)
    env = await repo.get(environment_id, organization_id)
    if env is None:
        raise NotFound("Environment not found")
    await repo.delete(env)
    await db.commit()


async def create_object(
    db: AsyncSession, environment_id: uuid.UUID, organization_id: uuid.UUID, data: EnvironmentObjectCreate
) -> EnvironmentObjectNode:
    repo = EnvironmentRepository(db)
    env = await repo.get(environment_id, organization_id)
    if env is None:
        raise NotFound("Environment not found")

    if data.parent_id is not None and not any(o.id == data.parent_id for o in env.objects):
        raise InvalidOperation("parent_id does not belong to this environment")

    obj = await repo.add_object(
        EnvironmentObject(
            environment_id=environment_id,
            parent_id=data.parent_id,
            name=data.name,
            type=data.type,
            status=data.status,
            position_x=data.position_x,
            position_y=data.position_y,
            position_z=data.position_z,
        )
    )
    await db.commit()
    return EnvironmentObjectNode.model_validate(obj)


async def _would_create_cycle(
    repo: EnvironmentRepository, object_id: uuid.UUID, new_parent_id: uuid.UUID, organization_id: uuid.UUID
) -> bool:
    """True if `new_parent_id` is `object_id` itself or one of its descendants."""
    if new_parent_id == object_id:
        return True
    current = await repo.get_object(new_parent_id, organization_id)
    seen = {new_parent_id}
    while current is not None and current.parent_id is not None:
        if current.parent_id == object_id or current.parent_id in seen:
            return True
        seen.add(current.parent_id)
        current = await repo.get_object(current.parent_id, organization_id)
    return False


async def update_object(
    db: AsyncSession,
    object_id: uuid.UUID,
    organization_id: uuid.UUID,
    data: EnvironmentObjectUpdate,
) -> EnvironmentObjectNode:
    repo = EnvironmentRepository(db)
    obj = await repo.get_object(object_id, organization_id)
    if obj is None:
        raise NotFound("Object not found")

    fields = data.model_dump(exclude_unset=True)

    if "parent_id" in fields:
        new_parent_id = fields["parent_id"]
        if new_parent_id is not None:
            parent = await repo.get_object(new_parent_id, organization_id)
            if parent is None or parent.environment_id != obj.environment_id:
                raise InvalidOperation("parent_id does not belong to this environment")
            if await _would_create_cycle(repo, object_id, new_parent_id, organization_id):
                raise InvalidOperation("cannot set an object's own descendant as its parent")

    for field, value in fields.items():
        setattr(obj, field, value)

    await db.commit()
    return EnvironmentObjectNode.model_validate(obj)


async def delete_object(db: AsyncSession, object_id: uuid.UUID, organization_id: uuid.UUID) -> None:
    repo = EnvironmentRepository(db)
    obj = await repo.get_object(object_id, organization_id)
    if obj is None:
        raise NotFound("Object not found")
    await repo.delete_object(obj)
    await db.commit()
