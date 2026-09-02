import uuid
from datetime import datetime

from pydantic import BaseModel

from app.models.alert import AlertSeverity
from app.models.environment import EnvironmentType


class EnvironmentSummary(BaseModel):
    id: uuid.UUID
    name: str
    type: EnvironmentType
    is_demo: bool
    object_count: int


class AlertSummary(BaseModel):
    id: uuid.UUID
    severity: AlertSeverity
    title: str
    description: str
    environment_name: str
    created_at: datetime


class EventSummary(BaseModel):
    id: uuid.UUID
    title: str
    environment_name: str
    created_at: datetime


class CategoryScoresResponse(BaseModel):
    system_health: float | None
    production: float | None
    quality: float | None
    energy: float | None
    machines: float | None


class CommandCenterOverview(BaseModel):
    scores: CategoryScoresResponse
    environments: list[EnvironmentSummary]
    alerts: list[AlertSummary]
    events: list[EventSummary]
    simulation_status: str


class AIInsightResponse(BaseModel):
    available: bool
    content: str | None = None
    provider: str | None = None
    reason: str | None = None
