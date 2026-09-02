import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.base import AIProviderError, ChatMessage
from app.ai.factory import get_ai_provider
from app.repositories.alert_repository import AlertRepository
from app.repositories.environment_repository import EnvironmentRepository
from app.repositories.event_repository import EventRepository
from app.schemas.command_center import (
    AIInsightResponse,
    AlertSummary,
    CategoryScoresResponse,
    CommandCenterOverview,
    EnvironmentSummary,
    EventSummary,
)
from app.services.scoring import average, category_scores
from app.services.simulation_service import count_simulations


async def get_overview(db: AsyncSession, organization_id: uuid.UUID) -> CommandCenterOverview:
    env_repo = EnvironmentRepository(db)
    alert_repo = AlertRepository(db)
    event_repo = EventRepository(db)

    environments = await env_repo.list_for_organization(organization_id)
    env_name_by_id = {e.id: e.name for e in environments}

    per_env_scores = [await category_scores(db, e.id) for e in environments]
    scores = CategoryScoresResponse(
        production=average([s.production for s in per_env_scores]),
        quality=average([s.quality for s in per_env_scores]),
        energy=average([s.energy for s in per_env_scores]),
        machines=average([s.machines for s in per_env_scores]),
        system_health=average([s.system_health for s in per_env_scores]),
    )

    environment_summaries = []
    for env in environments:
        objects = await env_repo.list_objects(env.id)
        environment_summaries.append(
            EnvironmentSummary(
                id=env.id, name=env.name, type=env.type, is_demo=env.is_demo, object_count=len(objects)
            )
        )

    alerts = await alert_repo.list_unresolved_for_organization(organization_id)
    alert_summaries = [
        AlertSummary(
            id=a.id,
            severity=a.severity,
            title=a.title,
            description=a.description,
            environment_name=env_name_by_id.get(a.environment_id, "Unknown"),
            created_at=a.created_at,
        )
        for a in alerts
    ]

    events = await event_repo.list_recent_for_organization(organization_id)
    event_summaries = [
        EventSummary(
            id=e.id,
            title=e.title,
            environment_name=env_name_by_id.get(e.environment_id, "Unknown"),
            created_at=e.created_at,
        )
        for e in events
    ]

    simulation_count = await count_simulations(db, organization_id)
    simulation_status = (
        f"{simulation_count} scenario{'s' if simulation_count != 1 else ''} run"
        if simulation_count
        else "No simulations run yet"
    )

    return CommandCenterOverview(
        scores=scores,
        environments=environment_summaries,
        alerts=alert_summaries,
        events=event_summaries,
        simulation_status=simulation_status,
    )


async def generate_ai_insight(db: AsyncSession, organization_id: uuid.UUID) -> AIInsightResponse:
    """A genuine (if simple) AI call over the current overview — not a canned
    string. Degrades to an explicit unavailable state rather than pretending,
    per spec: never fabricate an AI response when the provider can't answer.
    """
    overview = await get_overview(db, organization_id)
    if not overview.environments:
        return AIInsightResponse(available=False, reason="No environment data yet")

    provider = get_ai_provider()
    if not await provider.health_check():
        return AIInsightResponse(
            available=False, provider=provider.name, reason=f"{provider.name} is unreachable"
        )

    alert_lines = "\n".join(f"- [{a.severity}] {a.title}: {a.description}" for a in overview.alerts) or "none"
    health = overview.scores.system_health
    prompt = (
        "You are the AI Insights panel of an industrial digital twin dashboard. "
        "Given this DEMO data snapshot, write ONE short sentence (max 30 words) "
        "highlighting the single most important thing to investigate. Be specific "
        "and reference numbers where useful. Do not add disclaimers.\n\n"
        f"System health: {f'{health:.1f}%' if health is not None else 'unknown'}\n"
        f"Production: {overview.scores.production}, Quality: {overview.scores.quality}, "
        f"Energy: {overview.scores.energy}, Machines: {overview.scores.machines}\n"
        f"Active alerts:\n{alert_lines}"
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
        return AIInsightResponse(
            available=False, provider=provider.name, reason="AI request failed"
        )

    return AIInsightResponse(available=True, content=response.content.strip(), provider=provider.name)
