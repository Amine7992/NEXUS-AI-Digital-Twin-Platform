import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.base import AIProviderError, ChatMessage
from app.ai.context_builder import build_context
from app.ai.factory import get_ai_provider
from app.ai.prompt_builder import build_messages
from app.ai.response_parser import parse_response
from app.repositories.alert_repository import AlertRepository
from app.repositories.environment_repository import EnvironmentRepository
from app.schemas.ai import AiAskRequest, AiAskResponse
from app.schemas.command_center import AlertSummary


async def _related_alerts(db: AsyncSession, organization_id: uuid.UUID, question: str) -> list[AlertSummary]:
    """Alerts whose title/object the question seems to be about; falls back
    to the current unresolved alerts (capped) since those are relevant
    context for almost any operational question."""
    env_repo = EnvironmentRepository(db)
    environments = await env_repo.list_for_organization(organization_id)
    env_name_by_id = {e.id: e.name for e in environments}

    alerts = await AlertRepository(db).list_unresolved_for_organization(organization_id)
    question_lower = question.lower()

    matched = [a for a in alerts if a.title.lower() in question_lower or _mentions_words(question_lower, a.title)]
    chosen = matched if matched else alerts[:5]

    return [
        AlertSummary(
            id=a.id,
            severity=a.severity,
            title=a.title,
            description=a.description,
            environment_name=env_name_by_id.get(a.environment_id, "Unknown"),
            created_at=a.created_at,
        )
        for a in chosen
    ]


def _mentions_words(question_lower: str, title: str) -> bool:
    significant = [w for w in title.lower().split() if len(w) > 3]
    return any(w in question_lower for w in significant)


async def ask(db: AsyncSession, organization_id: uuid.UUID, request: AiAskRequest) -> AiAskResponse:
    context = await build_context(db, organization_id)
    if context.is_empty:
        return AiAskResponse(
            available=False,
            insufficient_data=True,
            reason="No environments exist yet — create one in the Builder first.",
        )

    provider = get_ai_provider()
    if not await provider.health_check():
        return AiAskResponse(
            available=False, provider=provider.name, reason=f"{provider.name} is unreachable"
        )

    history = [ChatMessage(role=m.role, content=m.content) for m in request.history]
    messages = build_messages(context, history, request.question)

    try:
        response = await provider.chat(messages, temperature=0.2)
    except AIProviderError:
        return AiAskResponse(available=False, provider=provider.name, reason="AI request failed")

    parsed = parse_response(response.content)
    related = await _related_alerts(db, organization_id, request.question)

    return AiAskResponse(
        available=True,
        answer=parsed.answer,
        confidence=parsed.confidence,
        provider=provider.name,
        data_used=context.data_used,
        related_alerts=related,
    )
