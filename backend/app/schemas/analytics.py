import uuid
from datetime import datetime

from pydantic import BaseModel

from app.schemas.command_center import CategoryScoresResponse


class TimeSeriesPoint(BaseModel):
    recorded_at: datetime
    value: float


class ObjectTimeSeries(BaseModel):
    object_id: uuid.UUID
    object_name: str
    key: str
    unit: str | None
    points: list[TimeSeriesPoint]


class DistributionBucket(BaseModel):
    name: str
    value: float


class CorrelationPoint(BaseModel):
    name: str
    x: float
    y: float


class AnomalyTimelineEntry(BaseModel):
    id: uuid.UUID
    kind: str  # "alert" | "event"
    severity: str | None
    title: str
    object_name: str | None
    created_at: datetime


class AnalyticsSummary(BaseModel):
    kpis: CategoryScoresResponse
    machine_efficiency_distribution: list[DistributionBucket]
    temperature_vs_efficiency: list[CorrelationPoint]
    anomaly_timeline: list[AnomalyTimelineEntry]
