from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.schemas.command_center import AIInsightResponse, CommandCenterOverview
from app.services import command_center_service

router = APIRouter(prefix="/command-center", tags=["command-center"])


@router.get("/overview", response_model=CommandCenterOverview)
async def overview(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await command_center_service.get_overview(db, user.organization_id)


@router.get("/ai-insight", response_model=AIInsightResponse)
async def ai_insight(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await command_center_service.generate_ai_insight(db, user.organization_id)
