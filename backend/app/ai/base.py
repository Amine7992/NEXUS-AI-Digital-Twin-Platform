"""Provider-agnostic AI interface.

The rest of the application (context builder, prompt builder, recommendation
engine) talks to `AIProvider` only. No module outside `app/ai` should import
a concrete provider or a vendor SDK directly — that keeps NEXUS from being
coupled to any single AI vendor.
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class ChatMessage:
    role: str  # "system" | "user" | "assistant"
    content: str


@dataclass
class AIResponse:
    content: str
    model: str
    provider: str
    confidence: float | None = None
    raw: dict = field(default_factory=dict)


class AIProviderError(RuntimeError):
    """Raised when a provider is unreachable or returns an unusable response."""


class AIProvider(ABC):
    name: str

    @abstractmethod
    async def chat(self, messages: list[ChatMessage], *, temperature: float = 0.3) -> AIResponse:
        """Send a conversation to the model and return its reply."""

    @abstractmethod
    async def health_check(self) -> bool:
        """Return True if the provider is reachable and ready to serve requests."""
