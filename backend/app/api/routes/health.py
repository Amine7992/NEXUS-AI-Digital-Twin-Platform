from fastapi import APIRouter
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.ai.factory import get_ai_provider
from app.core.database import engine

router = APIRouter(tags=["health"])


@router.get("/health")
async def health():
    return {"status": "ok"}


@router.get("/health/diagnostic")
async def diagnostic():
    db_ok = True
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
    except SQLAlchemyError:
        db_ok = False

    ai_provider = get_ai_provider()
    ai_ok = await ai_provider.health_check()

    return {
        "status": "ok" if db_ok else "degraded",
        "database": {"connected": db_ok},
        "ai": {"provider": ai_provider.name, "connected": ai_ok},
    }
