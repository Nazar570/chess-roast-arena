import json
from datetime import UTC, datetime
from pathlib import Path
from pydantic import BaseModel
from redaction import redact_text

DEFAULT_TELEMETRY_DIR = "telemetry"
DEFAULT_TELEMETRY_FILE = "genai_calls.jsonl"


class GenAiCallEvent(BaseModel):
    created_at: str
    operation_name: str
    provider_name: str
    request_model: str
    response_model: str
    duration_seconds: float
    input_tokens_estimate: int
    output_tokens_estimate: int
    status: str
    error_type: str | None = None
    redaction_categories: list[str]


def estimate_tokens(text: str) -> int:
    return max(1, len(text) // 4)


def write_call_event(event: GenAiCallEvent) -> None:
    telemetry_dir = Path(DEFAULT_TELEMETRY_DIR)
    telemetry_dir.mkdir(exist_ok=True)
    path = telemetry_dir / DEFAULT_TELEMETRY_FILE
    payload = {
        "created_at": event.created_at,
        "gen_ai.operation.name": event.operation_name,
        "gen_ai.provider.name": event.provider_name,
        "gen_ai.request.model": event.request_model,
        "gen_ai.response.model": event.response_model,
        "gen_ai.client.operation.duration": event.duration_seconds,
        "gen_ai.usage.input_tokens": event.input_tokens_estimate,
        "gen_ai.usage.output_tokens": event.output_tokens_estimate,
        "gen_ai.response.status": event.status,
        "error.type": event.error_type,
        "redaction.categories": event.redaction_categories,
    }
    with path.open("a", encoding="utf-8") as file:
        file.write(json.dumps(payload) + "\n")


def build_call_event(
    provider_name: str,
    request_model: str,
    prompt: str,
    response: str,
    duration_seconds: float,
    status: str,
    error_type: str | None = None,
) -> GenAiCallEvent:
    redacted_prompt = redact_text(prompt)
    redacted_response = redact_text(response)
    categories = sorted(
        set(redacted_prompt.categories + redacted_response.categories)
    )
    return GenAiCallEvent(
        created_at=datetime.now(UTC).isoformat(),
        operation_name="chat",
        provider_name=provider_name,
        request_model=request_model,
        response_model=request_model,
        duration_seconds=duration_seconds,
        input_tokens_estimate=estimate_tokens(redacted_prompt.text),
        output_tokens_estimate=estimate_tokens(redacted_response.text),
        status=status,
        error_type=error_type,
        redaction_categories=categories,
    )
