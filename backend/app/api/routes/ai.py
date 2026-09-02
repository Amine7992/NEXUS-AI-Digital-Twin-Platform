from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.schemas.ai import AiAskRequest, AiAskResponse
from app.services import ai_intelligence_service

router = APIRouter(prefix="/ai", tags=["ai"])


@router.post("/ask", response_model=AiAskResponse)
async def ask(
    request: AiAskRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await ai_intelligence_service.ask(db, user.organization_id, request)
