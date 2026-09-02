import re
from pydantic import BaseModel

REDACTION_RULES = (
    (
        "email",
        re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
        "[EMAIL]",
    ),
    (
        "phone",
        re.compile(r"(?<!\w)(?:\+?\d{1,3}[-.\s]?)?(?:\(?\d{2,4}\)?[-.\s]?){2,4}\d{2,4}(?!\w)"),
        "[PHONE]",
    ),
    (
        "openai_api_key",
        re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"),
        "[OPENAI_API_KEY]",
    ),
    (
        "google_api_key",
        re.compile(r"\bAIza[A-Za-z0-9_-]{35}\b"),
        "[GOOGLE_API_KEY]",
    ),
    (
        "github_token",
        re.compile(r"\bgh[pousr]_[A-Za-z0-9_]{20,}\b"),
        "[GITHUB_TOKEN]",
    ),
)


class RedactionResult(BaseModel):
    text: str
    categories: list[str]


def redact_text(text: str) -> RedactionResult:
    categories: list[str] = []
    redacted = text
    for category, pattern, replacement in REDACTION_RULES:
        redacted, count = pattern.subn(replacement, redacted)
        if count:
            categories.append(category)
    return RedactionResult(
        text=redacted,
        categories=categories,
    )
