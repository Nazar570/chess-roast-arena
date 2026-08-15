from typing import Literal, cast
from pydantic import BaseModel
from client import _call_model
from config import settings
from positions import Position
from prompts import Roast

MAX_LENGTH_RATIO = 1.4

JUDGE_SYSTEM = (
    "You are a strict, chess-literate judge comparing two trash-talk roasts of "
    "the same chess position. Evaluate chess accuracy and humor separately, then "
    "decide which roast is better overall. Write a short REASONING block covering "
    "both dimensions, then end with exactly one line in the format "
    "'VERDICT: a', 'VERDICT: b', or 'VERDICT: tie'. Use tie whenever the roasts "
    "are genuinely close in quality."
)


class Verdict(BaseModel):
    reasoning: str
    verdict: Literal["a", "b", "tie"]


class JudgeResult(BaseModel):
    winner: Literal["bobby", "garry", "magnus"]
    reasoning_a_first: str
    reasoning_b_first: str


def _truncate_for_length_bias(text_a: str, text_b: str) -> tuple[str, str]:
    len_a = len(text_a)
    len_b = len(text_b)
    if len_a == 0 or len_b == 0:
        return text_a, text_b
    if len_a >= len_b:
        longer, shorter = text_a, text_b
    else:
        longer, shorter = text_b, text_a
    if len(longer) <= len(shorter) * MAX_LENGTH_RATIO:
        return text_a, text_b
    target_length = int(len(shorter) * MAX_LENGTH_RATIO)
    truncated = longer[:target_length]
    if len_a >= len_b:
        return truncated, text_b
    return text_a, truncated


def _parse_verdict(raw: str) -> Verdict:
    reasoning_lines: list[str] = []
    verdict_value: Literal["a", "b", "tie"] = "tie"
    for line in raw.splitlines():
        stripped = line.strip()
        cleaned = stripped.replace("*", "").replace("#", "").replace("`", "").strip()
        if cleaned.upper().startswith("VERDICT:"):
            candidate = cleaned.split(":", 1)[1].strip().rstrip(".").lower()
            if candidate in ("a", "b", "tie"):
                verdict_value = cast(Literal["a", "b", "tie"], candidate)
        elif stripped:
            reasoning_lines.append(stripped)
    return Verdict(reasoning="\n".join(reasoning_lines), verdict=verdict_value)


def _judge_once(position: Position, first: str, second: str) -> Verdict:
    first_text, second_text = _truncate_for_length_bias(first, second)
    prompt = (
        f"FEN: {position.fen}\n"
        f"Theme: {position.theme}\n\n"
        f"Roast A:\n{first_text}\n\n"
        f"Roast B:\n{second_text}\n"
    )
    raw = _call_model(prompt, system=JUDGE_SYSTEM, model=settings.judge_model)
    return _parse_verdict(raw)


def judge_pair(position: Position, roast_a: Roast, roast_b: Roast) -> JudgeResult:
    verdict_a_first = _judge_once(position, roast_a.text, roast_b.text)
    verdict_b_first = _judge_once(position, roast_b.text, roast_a.text)

    label_to_strategy_a_first = {
        "a": roast_a.strategy,
        "b": roast_b.strategy,
        "tie": "magnus",
    }
    label_to_strategy_b_first = {
        "a": roast_b.strategy,
        "b": roast_a.strategy,
        "tie": "magnus",
    }

    winner_a_first = label_to_strategy_a_first[verdict_a_first.verdict]
    winner_b_first = label_to_strategy_b_first[verdict_b_first.verdict]

    if winner_a_first == winner_b_first:
        winner = cast(Literal["bobby", "garry", "magnus"], winner_a_first)
    else:
        winner = "magnus"

    return JudgeResult(
        winner=winner,
        reasoning_a_first=verdict_a_first.reasoning,
        reasoning_b_first=verdict_b_first.reasoning,
    )
