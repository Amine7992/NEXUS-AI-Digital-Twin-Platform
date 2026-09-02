import asyncio
import logging
from contextlib import asynccontextmanager, suppress

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.config import get_settings
from app.websocket.telemetry import run_demo_telemetry_loop

settings = get_settings()

logging.basicConfig(
    level=logging.INFO if not settings.debug else logging.DEBUG,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    telemetry_task = asyncio.create_task(run_demo_telemetry_loop())
    yield
    telemetry_task.cancel()
    with suppress(asyncio.CancelledError):
        await telemetry_task


app = FastAPI(title=settings.app_name, debug=settings.debug, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")


@app.get("/")
async def root():
    return {"name": settings.app_name, "environment": settings.environment}


@app.get("/health")
async def health():
    """Unversioned liveness check for load balancers / container orchestrators."""
    return {"status": "ok"}
