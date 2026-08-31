import json
from pathlib import Path
from pydantic import BaseModel
from cache import generate_roast_bobby_cached, generate_roast_garry_cached
from format_eval import evaluate_roast_format
from golden_cases import GOLDEN_CASES
from prompts import _extract_weaknesses, Roast
from safety import scan_text

BASELINE_PATH = Path("baseline.json")
STRATEGIES = ("bobby", "garry")


class StrategyRegressionResult(BaseModel):
    total: int
    format_passed: int
    format_pass_rate: float


class RegressionResult(BaseModel):
    total_roasts: int
    safety_flags: int
    strategies: dict[str, StrategyRegressionResult]
    passed: bool


def _load_baseline() -> dict[str, float | int]:
    return json.loads(BASELINE_PATH.read_text(encoding="utf-8"))


def _empty_strategy_result() -> dict[str, int]:
    return {
        "total": 0,
        "format_passed": 0,
    }


def _build_strategy_result(values: dict[str, int]) -> StrategyRegressionResult:
    total = values["total"]
    format_passed = values["format_passed"]
    format_pass_rate = format_passed / total if total else 0.0
    return StrategyRegressionResult(
        total=total,
        format_passed=format_passed,
        format_pass_rate=format_pass_rate,
    )


def _evaluate_roast(roast: Roast, weaknesses: list | None = None) -> tuple[bool, bool]:
    format_result = evaluate_roast_format(roast, weaknesses)
    safety_result = scan_text(roast.text)
    return format_result.passed, safety_result.flagged


def _passes_baseline(
    strategies: dict[str, StrategyRegressionResult],
    safety_flags: int,
    baseline: dict[str, float | int],
) -> bool:
    minimum_format_pass_rate = float(baseline["minimum_format_pass_rate"])
    maximum_safety_flags = int(baseline["maximum_safety_flags"])
    return (
        all(
            result.format_pass_rate >= minimum_format_pass_rate
            for result in strategies.values()
        )
        and safety_flags <= maximum_safety_flags
    )


def run_regression_check() -> RegressionResult:
    values_by_strategy = {
        strategy: _empty_strategy_result()
        for strategy in STRATEGIES
    }
    safety_flags = 0

    for case in GOLDEN_CASES:
        position = case.position
        bobby_roast = generate_roast_bobby_cached(position)
        garry_roast = generate_roast_garry_cached(position)
        weaknesses = _extract_weaknesses(position)

        for roast, roast_weaknesses in (
            (bobby_roast, None),
            (garry_roast, weaknesses),
        ):
            format_passed, flagged = _evaluate_roast(roast, roast_weaknesses)
            values = values_by_strategy[roast.strategy]
            values["total"] += 1
            values["format_passed"] += int(format_passed)
            safety_flags += int(flagged)

    strategies = {
        strategy: _build_strategy_result(values)
        for strategy, values in values_by_strategy.items()
    }
    baseline = _load_baseline()
    passed = _passes_baseline(strategies, safety_flags, baseline)

    return RegressionResult(
        total_roasts=len(GOLDEN_CASES) * len(STRATEGIES),
        safety_flags=safety_flags,
        strategies=strategies,
        passed=passed,
    )


def print_regression_result(result: RegressionResult) -> None:
    print(f"golden cases: {result.total_roasts // len(STRATEGIES)}")
    print(f"safety flags: {result.safety_flags}")
    print()
    print(f"{'strategy':<12}{'passed':<10}{'total':<8}{'pass_rate':<10}")
    for strategy in STRATEGIES:
        strategy_result = result.strategies[strategy]
        print(
            f"{strategy:<12}"
            f"{strategy_result.format_passed:<10}"
            f"{strategy_result.total:<8}"
            f"{strategy_result.format_pass_rate:<10.1%}"
        )
    print()
    status = "PASS" if result.passed else "FAIL"
    print(f"regression check: {status}")
