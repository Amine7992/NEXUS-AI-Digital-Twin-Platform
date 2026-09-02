from fastapi import APIRouter

from app.api.routes import ai, analytics, auth, command_center, environments, health

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(command_center.router)
api_router.include_router(environments.router)
api_router.include_router(analytics.router)
api_router.include_router(ai.router)
