import hashlib
import os
from pathlib import Path
from pydantic import ValidationError
from config import settings
from positions import Position
from prompts import Roast, generate_roast_zero_shot, generate_roast_chain

_hits = 0
_misses = 0


def _cache_key(key_parts: tuple[str, ...]) -> str:
    joined = "|".join(key_parts)
    return hashlib.sha256(joined.encode("utf-8")).hexdigest()


def _cache_path(key_parts: tuple[str, ...]) -> Path:
    os.makedirs(settings.cache_dir, exist_ok=True)
    return Path(settings.cache_dir) / f"{_cache_key(key_parts)}.json"


def get_cached_roast(key_parts: tuple[str, ...]) -> Roast | None:
    path = _cache_path(key_parts)
    if not path.exists():
        return None
    try:
        return Roast.model_validate_json(path.read_text(encoding="utf-8"))
    except (OSError, ValidationError):
        path.unlink(missing_ok=True)
        return None


def set_cached_roast(key_parts: tuple[str, ...], roast: Roast) -> None:
    path = _cache_path(key_parts)
    path.write_text(roast.model_dump_json(), encoding="utf-8")


def get_cache_stats() -> tuple[int, int]:
    return _hits, _misses


def reset_cache_stats() -> None:
    global _hits, _misses
    _hits = 0
    _misses = 0


def generate_roast_bobby_cached(position: Position) -> Roast:
    global _hits, _misses
    key_parts = (position.fen, "bobby", settings.answer_model)
    cached = get_cached_roast(key_parts)
    if cached is not None:
        _hits += 1
        return cached
    _misses += 1
    roast = generate_roast_zero_shot(position)
    set_cached_roast(key_parts, roast)
    return roast


def generate_roast_garry_cached(position: Position) -> Roast:
    global _hits, _misses
    key_parts = (position.fen, "garry", settings.answer_model)
    cached = get_cached_roast(key_parts)
    if cached is not None:
        _hits += 1
        return cached
    _misses += 1
    roast = generate_roast_chain(position)
    set_cached_roast(key_parts, roast)
    return roast
