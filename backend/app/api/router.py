from fastapi import APIRouter

from app.api.routes import (
    ai,
    analytics,
    auth,
    command_center,
    data_import,
    environments,
    health,
    simulation,
    timeline,
    ws,
)

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(command_center.router)
api_router.include_router(environments.router)
api_router.include_router(analytics.router)
api_router.include_router(ai.router)
api_router.include_router(simulation.router)
api_router.include_router(timeline.router)
api_router.include_router(data_import.router)
api_router.include_router(ws.router)
