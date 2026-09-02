import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.schemas.analytics import AnalyticsSummary, ObjectTimeSeries
from app.services import analytics_service
from app.services.exceptions import NotFound

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/environments/{environment_id}/summary", response_model=AnalyticsSummary)
async def get_summary(
    environment_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        return await analytics_service.get_environment_analytics(db, environment_id, user.organization_id)
    except NotFound as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.get("/objects/{object_id}/series/{key}", response_model=ObjectTimeSeries)
async def get_series(
    object_id: uuid.UUID,
    key: str,
    hours: int | None = Query(default=None, ge=1, le=24 * 30),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        return await analytics_service.get_object_series(db, object_id, key, user.organization_id, hours)
    except NotFound as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
