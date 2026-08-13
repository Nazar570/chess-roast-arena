import random
from cache import generate_roast_bobby_cached, generate_roast_garry_cached
from config import settings
from judge import judge_pair, JudgeResult
from positions import POSITIONS, Position

TALLY_KEYS = ("bobby", "garry", "magnus")
REASONING_EXCERPT_LENGTH = 120


def _pick_positions(num_rounds: int) -> list[Position]:
    if num_rounds <= len(POSITIONS):
        return random.sample(POSITIONS, num_rounds)
    return [random.choice(POSITIONS) for _ in range(num_rounds)]


def _excerpt(text: str) -> str:
    stripped = text.strip().replace("\n", " ")
    if len(stripped) <= REASONING_EXCERPT_LENGTH:
        return stripped
    return stripped[:REASONING_EXCERPT_LENGTH].rstrip() + "..."


def _print_round(position: Position, result: JudgeResult) -> None:
    print(f"{position.theme}: winner={result.winner} | {_excerpt(result.reasoning_a_first)}")


def run_arena(num_rounds: int | None = None) -> dict[str, int]:
    rounds = num_rounds if num_rounds is not None else settings.NUM_ROUNDS
    tally = {key: 0 for key in TALLY_KEYS}
    for position in _pick_positions(rounds):
        roast_a = generate_roast_bobby_cached(position)
        roast_b = generate_roast_garry_cached(position)
        result = judge_pair(position, roast_a, roast_b)
        tally[result.winner] += 1
        _print_round(position, result)
    return tally
