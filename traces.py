from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4
from pydantic import BaseModel
from config import settings
from judge import JUDGE_PROMPT, JudgeResult
from positions import Position
from prompt_registry import PromptMetadata
from prompts import CHAIN_ROAST_PROMPT, EXTRACT_PROMPT, ZERO_SHOT_PROMPT, Roast
from redaction import redact_text
from safety import SafetyResult

DEFAULT_TRACE_DIR = "traces"


class ArenaTrace(BaseModel):
    run_id: str
    created_at: str
    provider: str
    answer_model: str
    judge_model: str
    prompt_metadata: list[PromptMetadata]
    position: Position
    bobby_roast: Roast
    garry_roast: Roast
    judge_result: JudgeResult
    safety: dict[str, SafetyResult]
    redaction_categories: list[str]
    latency_ms: float


def create_run_id() -> str:
    return uuid4().hex[:12]


def _redact_roast(roast: Roast) -> tuple[Roast, list[str]]:
    result = redact_text(roast.text)
    return Roast(text=result.text, strategy=roast.strategy), result.categories


def _redact_judge_result(result: JudgeResult) -> tuple[JudgeResult, list[str]]:
    reasoning_a_first = redact_text(result.reasoning_a_first)
    reasoning_b_first = redact_text(result.reasoning_b_first)
    categories = reasoning_a_first.categories + reasoning_b_first.categories
    return (
        JudgeResult(
            winner=result.winner,
            reasoning_a_first=reasoning_a_first.text,
            reasoning_b_first=reasoning_b_first.text,
        ),
        categories,
    )


def _redact_trace_content(
    bobby_roast: Roast,
    garry_roast: Roast,
    judge_result: JudgeResult,
) -> tuple[Roast, Roast, JudgeResult, list[str]]:
    redacted_bobby, bobby_categories = _redact_roast(bobby_roast)
    redacted_garry, garry_categories = _redact_roast(garry_roast)
    redacted_judge, judge_categories = _redact_judge_result(judge_result)
    categories = sorted(set(bobby_categories + garry_categories + judge_categories))
    return redacted_bobby, redacted_garry, redacted_judge, categories


def _prompt_metadata() -> list[PromptMetadata]:
    return [
        ZERO_SHOT_PROMPT,
        EXTRACT_PROMPT,
        CHAIN_ROAST_PROMPT,
        JUDGE_PROMPT,
    ]


def write_trace(
    run_id: str,
    position: Position,
    bobby_roast: Roast,
    garry_roast: Roast,
    judge_result: JudgeResult,
    safety: dict[str, SafetyResult],
    latency_ms: float,
) -> None:
    trace_dir = Path(DEFAULT_TRACE_DIR)
    trace_dir.mkdir(exist_ok=True)
    redacted_bobby, redacted_garry, redacted_judge, categories = _redact_trace_content(
        bobby_roast,
        garry_roast,
        judge_result,
    )
    trace = ArenaTrace(
        run_id=run_id,
        created_at=datetime.now(UTC).isoformat(),
        provider=settings.PROVIDER,
        answer_model=settings.answer_model,
        judge_model=settings.judge_model,
        prompt_metadata=_prompt_metadata(),
        position=position,
        bobby_roast=redacted_bobby,
        garry_roast=redacted_garry,
        judge_result=redacted_judge,
        safety=safety,
        redaction_categories=categories,
        latency_ms=latency_ms,
    )
    path = trace_dir / f"{run_id}.jsonl"
    with path.open("a", encoding="utf-8") as file:
        file.write(trace.model_dump_json() + "\n")
