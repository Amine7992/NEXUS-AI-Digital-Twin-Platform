from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.command_center import AlertSummary


class AiChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class AiAskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    history: list[AiChatMessage] = Field(default_factory=list, max_length=20)


class AiAskResponse(BaseModel):
    available: bool
    answer: str | None = None
    confidence: Literal["high", "medium", "low"] | None = None
    provider: str | None = None
    reason: str | None = None
    data_used: list[str] = Field(default_factory=list)
    related_alerts: list[AlertSummary] = Field(default_factory=list)
    insufficient_data: bool = False
