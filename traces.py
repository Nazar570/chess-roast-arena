import json
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4
from pydantic import BaseModel
from config import settings
from judge import JudgeResult
from positions import Position
from prompts import Roast
from safety import SafetyResult

DEFAULT_TRACE_DIR = "traces"


class ArenaTrace(BaseModel):
    run_id: str
    created_at: str
    provider: str
    answer_model: str
    judge_model: str
    position: Position
    bobby_roast: Roast
    garry_roast: Roast
    judge_result: JudgeResult
    safety: dict[str, SafetyResult]
    latency_ms: float


def create_run_id() -> str:
    return uuid4().hex[:12]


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
    trace = ArenaTrace(
        run_id=run_id,
        created_at=datetime.now(UTC).isoformat(),
        provider=settings.PROVIDER,
        answer_model=settings.answer_model,
        judge_model=settings.judge_model,
        position=position,
        bobby_roast=bobby_roast,
        garry_roast=garry_roast,
        judge_result=judge_result,
        safety=safety,
        latency_ms=latency_ms,
    )
    path = trace_dir / f"{run_id}.jsonl"
    with path.open("a", encoding="utf-8") as file:
        file.write(trace.model_dump_json() + "\n")
