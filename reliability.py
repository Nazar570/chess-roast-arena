from collections import Counter
from typing import Literal
from pydantic import BaseModel
from judge import JudgeResult, judge_pair
from positions import Position
from prompts import Roast

WINNERS = ("bobby", "garry", "magnus")


class ReliabilityResult(BaseModel):
    samples: int
    winner_counts: dict[str, int]
    majority_winner: Literal["bobby", "garry", "magnus"]
    agreement_rate: float


def _majority_winner(winner_counts: dict[str, int]) -> Literal["bobby", "garry", "magnus"]:
    best_winner = "magnus"
    best_count = -1
    for winner in WINNERS:
        count = winner_counts[winner]
        if count > best_count:
            best_winner = winner
            best_count = count
    return best_winner


def audit_judge_reliability(
    position: Position,
    roast_a: Roast,
    roast_b: Roast,
    samples: int,
) -> ReliabilityResult:
    results: list[JudgeResult] = [
        judge_pair(position, roast_a, roast_b)
        for _ in range(samples)
    ]
    counts = Counter(result.winner for result in results)
    winner_counts = {
        winner: counts[winner]
        for winner in WINNERS
    }
    majority_winner = _majority_winner(winner_counts)
    agreement_rate = winner_counts[majority_winner] / samples
    return ReliabilityResult(
        samples=samples,
        winner_counts=winner_counts,
        majority_winner=majority_winner,
        agreement_rate=agreement_rate,
    )
