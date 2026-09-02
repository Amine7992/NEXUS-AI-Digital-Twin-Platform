"""Prompt Builder (spec section 14): assembles the system rules, the
Context Builder's output, recent conversation turns, and the user's
question into the message list a provider actually receives.
"""
from app.ai.base import ChatMessage
from app.ai.context_builder import BuiltContext

SYSTEM_PROMPT = (
    "You are NEXUS Intelligence, the AI analyst embedded in an industrial "
    "digital twin platform. Every user message contains a CONTEXT block (a "
    "live snapshot of the organization's environments, objects, alerts, and "
    "events) followed by a QUESTION.\n\n"
    "Your job is to WRITE A NEW ANSWER IN YOUR OWN WORDS — never quote, list, "
    "or repeat the CONTEXT back verbatim or near-verbatim. Read it, reason "
    "over it, then explain your conclusion like an analyst briefing a "
    "colleague, in plain prose.\n\n"
    "Rules:\n"
    "- Never invent a metric, status, or event that isn't in the CONTEXT.\n"
    "- If the CONTEXT doesn't contain enough information to answer, say so "
    "explicitly instead of guessing.\n"
    "- You may cite specific numbers/statuses from the CONTEXT, but the "
    "answer as a whole must be your own synthesis, not a copy.\n"
    "- When relevant, suggest 1-2 concrete next steps grounded in the data.\n"
    "- Keep answers focused — 2-4 sentences, not an essay, and never a bullet "
    "list of the CONTEXT's own lines.\n"
    "- End your reply on its own line: `Confidence: High` / `Medium` / `Low` "
    "— High if the CONTEXT directly answers the question, Low if you had to "
    "reason indirectly or the CONTEXT is thin."
)

# Re-inject fresh context every turn (always current) but cap history so the
# prompt doesn't grow unbounded across a long conversation.
MAX_HISTORY_TURNS = 6


def build_messages(
    context: BuiltContext, history: list[ChatMessage], question: str
) -> list[ChatMessage]:
    messages = [ChatMessage(role="system", content=SYSTEM_PROMPT)]
    messages.extend(history[-MAX_HISTORY_TURNS * 2 :])

    context_block = context.text if not context.is_empty else "(no environments exist yet)"
    messages.append(
        ChatMessage(
            role="user",
            content=(
                f"CONTEXT:\n{context_block}\n\n"
                f"QUESTION: {question}\n\n"
                "Answer the QUESTION now in your own words (2-4 sentences, plain "
                "prose, not a repeat of the CONTEXT lines), then end with the "
                "Confidence line."
            ),
        )
    )
    return messages
