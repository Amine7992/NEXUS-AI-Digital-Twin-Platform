import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.alert import AlertSeverity
from app.models.environment import EnvironmentType, ObjectStatus, ObjectType


class EnvironmentObjectNode(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    parent_id: uuid.UUID | None
    name: str
    type: ObjectType
    status: ObjectStatus
    position_x: float
    position_y: float
    position_z: float


class EnvironmentDetail(BaseModel):
    id: uuid.UUID
    name: str
    type: EnvironmentType
    is_demo: bool
    objects: list[EnvironmentObjectNode]


class EnvironmentCreate(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    type: EnvironmentType


class EnvironmentObjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    type: ObjectType
    status: ObjectStatus = ObjectStatus.operational
    position_x: float = 0.0
    position_y: float = 0.0
    position_z: float = 0.0
    parent_id: uuid.UUID | None = None


class EnvironmentObjectUpdate(BaseModel):
    """PATCH semantics: the service applies only fields present in the
    request body (`model_dump(exclude_unset=True)`), so sending
    `{"parent_id": null}` explicitly clears the parent while omitting the
    field entirely leaves it untouched."""

    name: str | None = Field(default=None, min_length=1, max_length=200)
    type: ObjectType | None = None
    status: ObjectStatus | None = None
    position_x: float | None = None
    position_y: float | None = None
    position_z: float | None = None
    parent_id: uuid.UUID | None = None


class ObjectMetricValue(BaseModel):
    key: str
    value: float
    unit: str | None
    recorded_at: datetime


class ObjectAlertSummary(BaseModel):
    id: uuid.UUID
    severity: AlertSeverity
    title: str
    description: str
    created_at: datetime


class ObjectEventSummary(BaseModel):
    id: uuid.UUID
    title: str
    created_at: datetime


class ObjectDetail(BaseModel):
    id: uuid.UUID
    name: str
    type: ObjectType
    status: ObjectStatus
    parent_id: uuid.UUID | None
    metrics: list[ObjectMetricValue]
    alerts: list[ObjectAlertSummary]
    events: list[ObjectEventSummary]


class ObjectAIAnalysis(BaseModel):
    available: bool
    content: str | None = None
    provider: str | None = None
    reason: str | None = None
