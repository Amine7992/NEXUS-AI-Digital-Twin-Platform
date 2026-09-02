import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.schemas.timeline import TimelineEntry, TimelineKind, TimelineResponse
from app.services import timeline_service
from app.services.exceptions import NotFound

router = APIRouter(prefix="/timeline", tags=["timeline"])


@router.get("", response_model=TimelineResponse)
async def get_timeline(
    environment_id: uuid.UUID | None = None,
    hours: int | None = Query(default=None, ge=1),
    kind: TimelineKind | None = None,
    severity: str | None = None,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        return await timeline_service.get_timeline(
            db, user.organization_id, environment_id, hours, kind, severity
        )
    except NotFound as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.patch("/alerts/{alert_id}/resolve", response_model=TimelineEntry)
async def resolve_alert(
    alert_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        return await timeline_service.resolve_alert(db, alert_id, user.organization_id)
    except NotFound as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
