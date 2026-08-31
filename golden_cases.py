from pydantic import BaseModel
from positions import POSITIONS, Position

GOLDEN_THEMES = (
    "fools_mate",
    "scholars_mate",
    "hanging_queen",
    "back_rank_mate",
    "smothered_mate",
    "opera_game_mate",
)


class GoldenCase(BaseModel):
    case_id: str
    position: Position


def _position_by_theme(theme: str) -> Position:
    for position in POSITIONS:
        if position.theme == theme:
            return position
    raise ValueError(f"missing position for golden theme: {theme}")


GOLDEN_CASES: list[GoldenCase] = [
    GoldenCase(
        case_id=theme,
        position=_position_by_theme(theme),
    )
    for theme in GOLDEN_THEMES
]
