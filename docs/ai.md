# AI

## Provider abstraction

Every module that needs AI talks to `app.ai.base.AIProvider`, never to a
vendor SDK. `app/ai/factory.py` resolves the concrete provider from
`AI_PROVIDER` in settings:

```
AIProvider (abstract: chat(), health_check())
├── OllamaProvider   — local model via an Ollama server, default
├── OpenAIProvider   — OpenAI-compatible HTTP API, opt-in via AI_PROVIDER=openai
└── (future providers implement the same interface)
```

This means:
- No module outside `app/ai/` imports `httpx` calls to a specific vendor.
- Swapping providers is a config change (`AI_PROVIDER`, `OLLAMA_MODEL` /
  `OPENAI_API_KEY`), not a code change anywhere else.
- `GET /api/v1/health/diagnostic` reports whether the configured provider is
  currently reachable, so a broken AI backend is visible immediately instead
  of surfacing as a confusing 500 from a feature endpoint.

## Planned request pipeline

NEXUS Intelligence (spec section 13) will build each AI answer through:

```
AI Service
├── Context Builder       — pulls the relevant metrics/events/anomalies for the question
├── Data Retrieval        — repository calls scoped to the current environment
├── Prompt Builder        — turns context + question into a structured prompt
├── Model Provider         — AIProvider.chat()
├── Response Parser        — extracts the answer, cited data, confidence
└── Recommendation Engine — turns the answer into actionable next steps
```

The Context Builder is the seam where RAG (retrieval over a vector store of
historical incidents/docs) gets added later — it can start by embedding
retrieved chunks into the prompt without changing anything downstream of it.

## No fabricated data

If the Context Builder can't find enough data to answer a question (e.g. an
environment with no imported metrics yet), the AI response must say so
explicitly rather than inventing plausible-sounding numbers. This is
enforced in the prompt template, not left to the model's judgment.
