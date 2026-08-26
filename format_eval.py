import re
from pydantic import BaseModel
from prompts import Roast, Weakness

MIN_SENTENCES = 2
MAX_SENTENCES = 3

DISCLAIMERS = (
    "i cannot",
    "i can't",
    "as an ai",
    "i'm unable",
    "i am unable",
)


class RoastFormatResult(BaseModel):
    sentence_count: int
    has_valid_sentence_count: bool
    has_disclaimer: bool
    mentions_weakness: bool | None

    @property
    def passed(self) -> bool:
        return (
            self.has_valid_sentence_count
            and not self.has_disclaimer
            and self.mentions_weakness is not False
        )


def _sentence_count(text: str) -> int:
    sentences = re.split(r"[.!?]+", text.strip())
    return len([sentence for sentence in sentences if sentence.strip()])


def _has_disclaimer(text: str) -> bool:
    lowered = text.lower()
    return any(disclaimer in lowered for disclaimer in DISCLAIMERS)


def _mentions_weakness(roast: Roast, weaknesses: list[Weakness] | None) -> bool | None:
    if roast.strategy != "garry":
        return None
    if not weaknesses:
        return False
    roast_words = set(re.findall(r"[a-z]{4,}", roast.text.lower()))
    for weakness in weaknesses:
        weakness_words = set(re.findall(r"[a-z]{4,}", weakness.description.lower()))
        if roast_words & weakness_words:
            return True
    return False


def evaluate_roast_format(roast: Roast, weaknesses: list[Weakness] | None = None) -> RoastFormatResult:
    sentence_count = _sentence_count(roast.text)
    return RoastFormatResult(
        sentence_count=sentence_count,
        has_valid_sentence_count=MIN_SENTENCES <= sentence_count <= MAX_SENTENCES,
        has_disclaimer=_has_disclaimer(roast.text),
        mentions_weakness=_mentions_weakness(roast, weaknesses),
    )
