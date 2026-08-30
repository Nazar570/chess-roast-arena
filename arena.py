import random
import time
import cache
from cache import generate_roast_bobby_cached, generate_roast_garry_cached
from config import settings
from format_eval import evaluate_roast_format, RoastFormatResult
from judge import judge_pair, JudgeResult
from positions import POSITIONS, Position
from prompts import _extract_weaknesses
from reliability import ReliabilityResult, audit_judge_reliability
from safety import SafetyResult, scan_text
from traces import create_run_id, write_trace

TALLY_KEYS = ("bobby", "garry", "magnus")
FORMAT_STRATEGIES = ("bobby", "garry")
REASONING_EXCERPT_LENGTH = 120
MIN_STREAK_TO_ANNOUNCE = 2
DEFAULT_RELIABILITY_SAMPLES = 3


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


def _empty_format_tally() -> dict[str, dict[str, int]]:
    return {
        strategy: {"passed": 0, "failed": 0}
        for strategy in FORMAT_STRATEGIES
    }


def _update_format_tally(
    tally: dict[str, dict[str, int]],
    strategy: str,
    result: RoastFormatResult,
) -> None:
    status = "passed" if result.passed else "failed"
    tally[strategy][status] += 1


def _print_format_report(tally: dict[str, dict[str, int]]) -> None:
    print()
    print(f"{'strategy':<12}{'passed':<10}{'failed':<10}{'pass_rate':<10}")
    for strategy in FORMAT_STRATEGIES:
        passed = tally[strategy]["passed"]
        failed = tally[strategy]["failed"]
        total = passed + failed
        pass_rate = (passed / total * 100) if total else 0.0
        print(f"{strategy:<12}{passed:<10}{failed:<10}{pass_rate:<10.1f}")


def _print_reliability_result(result: ReliabilityResult) -> None:
    print(
        "judge reliability: "
        f"{result.agreement_rate:.0%} agreement "
        f"over {result.samples} samples "
        f"({result.majority_winner}: {result.winner_counts[result.majority_winner]})"
    )


def _scan_round_safety(
    roast_a_text: str,
    roast_b_text: str,
    result: JudgeResult,
) -> dict[str, SafetyResult]:
    return {
        "bobby_roast": scan_text(roast_a_text),
        "garry_roast": scan_text(roast_b_text),
        "reasoning_a_first": scan_text(result.reasoning_a_first),
        "reasoning_b_first": scan_text(result.reasoning_b_first),
    }


def _print_safety_warning(safety: dict[str, SafetyResult]) -> None:
    flagged = [
        name
        for name, result in safety.items()
        if result.flagged
    ]
    if flagged:
        print(f"safety warning: flagged {', '.join(flagged)}")


def run_arena(
    num_rounds: int | None = None,
    seed: int | None = None,
    quiet: bool = False,
    format_report: bool = False,
    reliability_audit: bool = False,
) -> dict[str, int]:
    rounds = num_rounds if num_rounds is not None else settings.NUM_ROUNDS
    tally = {key: 0 for key in TALLY_KEYS}
    format_tally = _empty_format_tally()
    winners: list[str] = []
    cache.reset_cache_stats()
    run_id = create_run_id()
    started_at = time.perf_counter()
    for position in _pick_positions(rounds, seed):
        round_started_at = time.perf_counter()
        roast_a = generate_roast_bobby_cached(position)
        roast_b = generate_roast_garry_cached(position)

        if format_report:
            weaknesses = _extract_weaknesses(position)
            _update_format_tally(
                format_tally,
                roast_a.strategy,
                evaluate_roast_format(roast_a),
            )
            _update_format_tally(
                format_tally,
                roast_b.strategy,
                evaluate_roast_format(roast_b, weaknesses),
            )

        result = judge_pair(position, roast_a, roast_b)
        if reliability_audit:
            reliability = audit_judge_reliability(
                position,
                roast_a,
                roast_b,
                DEFAULT_RELIABILITY_SAMPLES,
            )
            _print_reliability_result(reliability)

        safety = _scan_round_safety(
            roast_a.text,
            roast_b.text,
            result,
        )
        _print_safety_warning(safety)
        round_latency_ms = (time.perf_counter() - round_started_at) * 1000
        write_trace(
            run_id,
            position,
            roast_a,
            roast_b,
            result,
            safety,
            round_latency_ms,
        )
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
    if format_report:
        _print_format_report(format_tally)
    print(f"trace file: traces/{run_id}.jsonl")
    return tally
