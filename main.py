import argparse
from arena import run_arena
from config import settings


def _build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser()
    parser.add_argument("--rounds", type=int, default=None)
    return parser


def _print_scoreboard(tally: dict[str, int]) -> None:
    total = sum(tally.values())
    print()
    print(f"{'strategy':<12}{'wins':<8}{'win_rate':<10}")
    for strategy in ("bobby", "garry", "magnus"):
        wins = tally.get(strategy, 0)
        win_rate = (wins / total * 100) if total else 0.0
        print(f"{strategy:<12}{wins:<8}{win_rate:<10.1f}")


def main() -> None:
    args = _build_arg_parser().parse_args()
    rounds = args.rounds if args.rounds is not None else settings.NUM_ROUNDS
    tally = run_arena(rounds)
    _print_scoreboard(tally)


if __name__ == "__main__":
    main()
