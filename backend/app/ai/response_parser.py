"""Response Parser (spec section 14): pulls the structured pieces (the
self-reported confidence line) out of the model's free-text reply. If the
model doesn't follow the format, confidence is left `None` — never guessed.
"""
import re
from dataclasses import dataclass

_CONFIDENCE_RE = re.compile(r"\n?confidence:\s*(high|medium|low)\s*$", re.IGNORECASE)


@dataclass
class ParsedResponse:
    answer: str
    confidence: str | None


def parse_response(raw_content: str) -> ParsedResponse:
    match = _CONFIDENCE_RE.search(raw_content.strip())
    if not match:
        return ParsedResponse(answer=raw_content.strip(), confidence=None)

    confidence = match.group(1).lower()
    answer = raw_content[: match.start()].strip()
    return ParsedResponse(answer=answer, confidence=confidence)
