"""Cloud-model provider backed by an OpenAI-compatible API.

Implemented against the plain HTTP API (no SDK dependency) so it stays
optional: NEXUS runs fully on `OllamaProvider` without this module ever
being imported.
"""
import httpx

from app.ai.base import AIProvider, AIProviderError, AIResponse, ChatMessage


class OpenAIProvider(AIProvider):
    name = "openai"

    def __init__(self, api_key: str, model: str, base_url: str = "https://api.openai.com/v1"):
        if not api_key:
            raise AIProviderError("OPENAI_API_KEY is not configured")
        self.api_key = api_key
        self.model = model
        self.base_url = base_url.rstrip("/")

    async def chat(self, messages: list[ChatMessage], *, temperature: float = 0.3) -> AIResponse:
        payload = {
            "model": self.model,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
            "temperature": temperature,
        }
        headers = {"Authorization": f"Bearer {self.api_key}"}
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                resp = await client.post(
                    f"{self.base_url}/chat/completions", json=payload, headers=headers
                )
                resp.raise_for_status()
                data = resp.json()
        except httpx.HTTPError as exc:
            raise AIProviderError(f"OpenAI request failed: {exc}") from exc

        content = data["choices"][0]["message"]["content"]
        return AIResponse(content=content, model=self.model, provider=self.name, raw=data)

    async def health_check(self) -> bool:
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                resp = await client.get(
                    f"{self.base_url}/models", headers={"Authorization": f"Bearer {self.api_key}"}
                )
                return resp.status_code == 200
        except httpx.HTTPError:
            return False
