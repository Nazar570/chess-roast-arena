import sys
import tempfile
import cache
import client
import judge
import prompts
import arena
from config import settings
from positions import POSITIONS
from prompts import Roast

_call_counter = [0]


def _extract_section(prompt: str, start_marker: str, end_marker: str | None) -> str:
    start_index = prompt.find(start_marker)
    if start_index == -1:
        return ""
    start_index += len(start_marker)
    if end_marker is None:
        return prompt[start_index:].strip()
    end_index = prompt.find(end_marker, start_index)
    if end_index == -1:
        return prompt[start_index:].strip()
    return prompt[start_index:end_index].strip()


def _fake_call_model(prompt: str, system: str | None = None, model: str | None = None) -> str:
    system_lower = (system or "").lower()
    if "judge" in system_lower:
        roast_a_text = _extract_section(prompt, "Roast A:", "Roast B:")
        roast_b_text = _extract_section(prompt, "Roast B:", None)
        if "sharp" in roast_a_text.lower() and "sharp" not in roast_b_text.lower():
            verdict = "a"
        elif "sharp" in roast_b_text.lower() and "sharp" not in roast_a_text.lower():
            verdict = "b"
        else:
            verdict = "tie"
        return f"REASONING: chess accuracy and humor were both weighed here.\nVERDICT: {verdict}"
    if "weaknesses" in system_lower:
        return "- king is exposed\n- queen is undefended"
    return "Your position is a disaster, the pieces are actively fleeing the board."


def _counting_fake_call_model(prompt: str, system: str | None = None, model: str | None = None) -> str:
    _call_counter[0] += 1
    return _fake_call_model(prompt, system, model)


def check_cache_hit() -> bool:
    position = POSITIONS[0]
    before = _call_counter[0]
    cache.generate_roast_bobby_cached(position)
    after_first = _call_counter[0]
    cache.generate_roast_bobby_cached(position)
    after_second = _call_counter[0]
    return (after_first - before) == 1 and (after_second - after_first) == 0


def check_winner_domain() -> bool:
    position = POSITIONS[0]
    roast_a = Roast(text="a fairly plain roast", strategy="bobby")
    roast_b = Roast(text="a fairly plain roast too", strategy="garry")
    result = judge.judge_pair(position, roast_a, roast_b)
    return result.winner in ("bobby", "garry", "magnus")


def check_order_independence() -> bool:
    position = POSITIONS[0]
    dumb = Roast(text="idk lol you are bad", strategy="bobby")
    sharp = Roast(text="this is a sharp, devastating, concrete chess roast", strategy="garry")
    result_1 = judge.judge_pair(position, dumb, sharp)
    result_2 = judge.judge_pair(position, sharp, dumb)
    return result_1.winner == "garry" and result_2.winner == "garry"


def _is_plausible_fen(fen: str) -> bool:
    fields = fen.split(" ")
    if len(fields) < 2:
        return False
    ranks = fields[0].split("/")
    return len(ranks) == 8 and fields[1] in ("w", "b")


def check_fen_shapes() -> bool:
    return all(_is_plausible_fen(position.fen) for position in POSITIONS)


def check_arena_tally_sum() -> bool:
    tally = arena.run_arena(num_rounds=3)
    return sum(tally.values()) == 3


def main() -> None:
    settings.CACHE_DIR = tempfile.mkdtemp()
    client._call_model = _counting_fake_call_model
    prompts._call_model = _counting_fake_call_model
    judge._call_model = _counting_fake_call_model

    checks = [
        ("cache hit avoids a second model call", check_cache_hit),
        ("judge_pair winner is always bobby/garry/magnus", check_winner_domain),
        ("clear-cut roast wins regardless of argument order", check_order_independence),
        ("all positions have a plausible FEN shape", check_fen_shapes),
        ("run_arena(num_rounds=3) tally sums to 3", check_arena_tally_sum),
    ]

    passed = 0
    for label, check_fn in checks:
        try:
            result = check_fn()
        except AssertionError:
            result = False
        status = "PASS" if result else "FAIL"
        print(f"[{status}] {label}")
        if result:
            passed += 1

    print(f"{passed}/{len(checks)} passed")
    if passed != len(checks):
        sys.exit(1)


if __name__ == "__main__":
    main()
