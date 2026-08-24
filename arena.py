import random
import time
import cache
from cache import generate_roast_bobby_cached, generate_roast_garry_cached
from config import settings
from judge import judge_pair, JudgeResult
from positions import POSITIONS, Position

TALLY_KEYS = ("bobby", "garry", "magnus")
REASONING_EXCERPT_LENGTH = 120
MIN_STREAK_TO_ANNOUNCE = 2


def _pick_positions(num_rounds: int, seed: int | None = None) -> list[Position]:
    generator = random.Random(seed)
    if num_rounds <= len(POSITIONS):
        return generator.sample(POSITIONS, num_rounds)
    return [generator.choice(POSITIONS) for _ in range(num_rounds)]


def _excerpt(text: str) -> str:
    stripped = text.strip().replace("\n", " ")
    if len(stripped) <= REASONING_EXCERPT_LENGTH:
        return stripped
    return stripped[:REASONING_EXCERPT_LENGTH].rstrip() + "..."


def _print_round(position: Position, result: JudgeResult) -> None:
    print(f"{position.theme}: winner={result.winner} | {_excerpt(result.reasoning_a_first)}")


def _longest_streak(winners: list[str]) -> tuple[str, int]:
    best_strategy = ""
    best_length = 0
    current_strategy = ""
    current_length = 0
    for winner in winners:
        if winner == current_strategy:
            current_length += 1
        else:
            current_strategy = winner
            current_length = 1
        if current_length > best_length:
            best_length = current_length
            best_strategy = current_strategy
    return best_strategy, best_length


def _print_streak(strategy: str, length: int) -> None:
    if strategy in ("bobby", "garry") and length >= MIN_STREAK_TO_ANNOUNCE:
        print(f"\nhot streak: {strategy} won {length} rounds in a row")


def _format_duration(seconds: float) -> str:
    if seconds < 60:
        return f"{seconds:.1f}s"
    minutes = int(seconds // 60)
    remaining = seconds - minutes * 60
    return f"{minutes}m {remaining:04.1f}s"


def run_arena(
    num_rounds: int | None = None,
    seed: int | None = None,
    quiet: bool = False,
) -> dict[str, int]:
    rounds = num_rounds if num_rounds is not None else settings.NUM_ROUNDS
    tally = {key: 0 for key in TALLY_KEYS}
    winners: list[str] = []
    cache.reset_cache_stats()
    started_at = time.perf_counter()
    for position in _pick_positions(rounds, seed):
        roast_a = generate_roast_bobby_cached(position)
        roast_b = generate_roast_garry_cached(position)
        result = judge_pair(position, roast_a, roast_b)
        tally[result.winner] += 1
        winners.append(result.winner)
        if not quiet:
            _print_round(position, result)
    elapsed = time.perf_counter() - started_at
    streak_strategy, streak_length = _longest_streak(winners)
    _print_streak(streak_strategy, streak_length)
    hits, misses = cache.get_cache_stats()
    print(f"cache: {hits} hits, {misses} misses")
    print(f"arena finished in {_format_duration(elapsed)}")
    return tally
