import argparse
import sys
from arena import run_arena
from config import settings


def _positive_int(value: str) -> int:
    number = int(value)
    if number <= 0:
        raise argparse.ArgumentTypeError("must be greater than zero")
    return number


def _build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Pit two chess roast prompting strategies against each other and store local JSONL traces."
    )
    parser.add_argument(
        "--rounds",
        type=_positive_int,
        default=None,
        help="number of arena rounds to play",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="seed for reproducible position selection",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="hide per-round output and print only the final summary",
    )
    parser.add_argument(
        "--format-report",
        action="store_true",
        help="report automated format-adherence results for both strategies",
    )
    parser.add_argument(
        "--reliability-audit",
        action="store_true",
        help="rerun the judge per round and report verdict self-consistency",
    )
    parser.add_argument(
        "--regression-check",
        action="store_true",
        help="run the golden-set format and safety regression gate",
    )
    return parser


def _print_scoreboard(tally: dict[str, int]) -> None:
    total = sum(tally.values())
    print()
    print(f"{'strategy':<12}{'wins':<8}{'win_rate':<10}")
    for strategy in ("bobby", "garry", "magnus"):
        wins = tally.get(strategy, 0)
        win_rate = (wins / total * 100) if total else 0.0
        print(f"{strategy:<12}{wins:<8}{win_rate:<10.1f}")


def _margin_line(tally: dict[str, int]) -> str:
    bobby = tally.get("bobby", 0)
    garry = tally.get("garry", 0)
    if bobby == garry:
        return "dead heat between bobby and garry"
    if bobby > garry:
        return f"bobby edges out garry by {bobby - garry}"
    return f"garry edges out bobby by {garry - bobby}"


def main() -> None:
    args = _build_arg_parser().parse_args()
    if args.regression_check:
        from regression import print_regression_result, run_regression_check

        result = run_regression_check()
        print_regression_result(result)
        if not result.passed:
            sys.exit(1)
        return

    rounds = args.rounds if args.rounds is not None else settings.NUM_ROUNDS
    tally = run_arena(
        rounds,
        seed=args.seed,
        quiet=args.quiet,
        format_report=args.format_report,
        reliability_audit=args.reliability_audit,
    )
    _print_scoreboard(tally)
    print(_margin_line(tally))


if __name__ == "__main__":
    main()
