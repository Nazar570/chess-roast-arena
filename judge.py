import re
from pydantic import BaseModel
from client import _call_model
from config import settings
from positions import Position
from prompt_registry import PromptMetadata, get_prompt_metadata
from prompts import Roast

JUDGE_SYSTEM = (
    "You are an impartial grandmaster judge evaluating two chess roasts. "
    "Weigh chess accuracy and humor. "
    "Output your reasoning, then state VERDICT: a, VERDICT: b, or VERDICT: tie."
)

JUDGE_PROMPT = get_prompt_metadata("pairwise_judge", JUDGE_SYSTEM)


class VerdictParseResult(BaseModel):
    reasoning: str
    verdict: str


class JudgeResult(BaseModel):
    winner: str
    reasoning_a_first: str
    reasoning_b_first: str


def _parse_verdict(raw_response: str) -> VerdictParseResult:
    match = re.search(r"(?:^|\n)[#* ]*VERDICT[:* ]*([a-zA-Z]+)", raw_response, re.IGNORECASE)
    verdict = match.group(1).lower().strip(". ") if match else "tie"
    if verdict not in ("a", "b", "tie"):
        verdict = "tie"
    reasoning = raw_response[: match.start()].strip() if match else raw_response.strip()
    return VerdictParseResult(reasoning=reasoning, verdict=verdict)


def _judge_once(position: Position, roast_a_text: str, roast_b_text: str) -> VerdictParseResult:
    prompt = (
        f"Position: {position.fen}\nTheme: {position.theme}\n\n"
        f"Roast A:\n{roast_a_text}\n\n"
        f"Roast B:\n{roast_b_text}\n"
    )
    raw = _call_model(prompt, system=JUDGE_SYSTEM, model=settings.judge_model)
    return _parse_verdict(raw)


def judge_pair(position: Position, roast_a: Roast, roast_b: Roast) -> JudgeResult:
    verdict_a_first = _judge_once(position, roast_a.text, roast_b.text)
    verdict_b_first = _judge_once(position, roast_b.text, roast_a.text)

    a_wins_first = verdict_a_first.verdict == "a"
    b_wins_first = verdict_a_first.verdict == "b"
    a_wins_second = verdict_b_first.verdict == "b"
    b_wins_second = verdict_b_first.verdict == "a"

    if a_wins_first and a_wins_second:
        winner = roast_a.strategy
    elif b_wins_first and b_wins_second:
        winner = roast_b.strategy
    elif (a_wins_first and not b_wins_second) or (a_wins_second and not b_wins_first):
        winner = roast_a.strategy
    elif (b_wins_first and not a_wins_second) or (b_wins_second and not a_wins_first):
        winner = roast_b.strategy
    else:
        winner = "magnus"

    return JudgeResult(
        winner=winner,
        reasoning_a_first=verdict_a_first.reasoning,
        reasoning_b_first=verdict_b_first.reasoning,
    )
