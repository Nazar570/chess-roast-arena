from pydantic import BaseModel
from client import _call_model
from positions import Position

ZERO_SHOT_SYSTEM = (
    "You are a savage, chess-literate trash talker. Given a FEN, roast whoever is "
    "in the worse position in 2-3 sentences. Be specific about the chess, be funny, "
    "no hedging, no disclaimers, output only the roast text."
)

EXTRACT_SYSTEM = (
    "You are a chess analyst. Given a FEN, list the concrete weaknesses, hanging "
    "pieces, and threats for whoever is worse off. Output one weakness per line, "
    "no numbering, no extra commentary."
)

CHAIN_ROAST_SYSTEM = (
    "You are a savage, chess-literate trash talker. Given a FEN and a list of "
    "concrete weaknesses, write one 2-3 sentence roast of whoever is worse off. "
    "You must reference at least one weakness from the list explicitly. Output "
    "only the roast text."
)


class Roast(BaseModel):
    text: str
    strategy: str


class Weakness(BaseModel):
    description: str


def generate_roast_zero_shot(position: Position) -> Roast:
    prompt = f"FEN: {position.fen}\nTheme hint: {position.theme}"
    text = _call_model(prompt, system=ZERO_SHOT_SYSTEM)
    return Roast(text=text, strategy="bobby")


def _extract_weaknesses(position: Position) -> list[Weakness]:
    prompt = f"FEN: {position.fen}\nTheme hint: {position.theme}"
    raw = _call_model(prompt, system=EXTRACT_SYSTEM)
    lines = [line.strip("- ").strip() for line in raw.splitlines() if line.strip()]
    return [Weakness(description=line) for line in lines]


def generate_roast_chain(position: Position) -> Roast:
    weaknesses = _extract_weaknesses(position)
    weakness_block = "\n".join(f"- {w.description}" for w in weaknesses)
    prompt = f"FEN: {position.fen}\nConcrete weaknesses:\n{weakness_block}"
    text = _call_model(prompt, system=CHAIN_ROAST_SYSTEM)
    return Roast(text=text, strategy="garry")
