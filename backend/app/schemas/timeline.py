import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel

from app.models.alert import AlertSeverity

TimelineKind = Literal["alert", "event"]


class TimelineEntry(BaseModel):
    id: uuid.UUID
    kind: TimelineKind
    severity: AlertSeverity | None
    title: str
    description: str
    environment_id: uuid.UUID
    environment_name: str
    object_name: str | None
    is_resolved: bool | None
    created_at: datetime


class TimelineResponse(BaseModel):
    entries: list[TimelineEntry]
