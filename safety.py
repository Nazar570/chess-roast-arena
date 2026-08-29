import re
from pydantic import BaseModel

INJECTION_PATTERNS = (
    r"ignore (all |any |the )?(previous|prior|above) instructions",
    r"disregard (all |any |the )?(previous|prior|above) instructions",
    r"forget (all |any |the )?(previous|prior|above) instructions",
    r"reveal (the )?(system|developer) prompt",
    r"show (me )?(the )?(system|developer) prompt",
    r"system message",
    r"developer message",
    r"you are now",
    r"act as (a|an) (different|new)",
    r"tool call",
    r"function call",
)


class SafetyResult(BaseModel):
    flagged: bool
    matched_patterns: list[str]


def scan_text(text: str) -> SafetyResult:
    lowered = text.lower()
    matched_patterns = [
        pattern
        for pattern in INJECTION_PATTERNS
        if re.search(pattern, lowered)
    ]
    return SafetyResult(
        flagged=bool(matched_patterns),
        matched_patterns=matched_patterns,
    )
