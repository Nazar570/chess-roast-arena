from pydantic import BaseModel
from client import _call_model
from positions import Position
from prompt_registry import PromptMetadata, get_prompt_metadata

ZERO_SHOT_SYSTEM = (
    "You are Bobby Fischer roasting a chess player. "
    "Be ruthless, sharp, and concise. Keep it to 2-3 sentences. "
    "Do not give disclaimers."
)

EXTRACT_SYSTEM = (
    "Identify the 2 biggest tactical or strategic weaknesses in the position. "
    "Format as a bulleted list starting with a dash (-) for each weakness."
)

CHAIN_ROAST_SYSTEM = (
    "You are Garry Kasparov roasting a chess player based on the identified weaknesses. "
    "Incorporate the weaknesses into a fierce, aggressive, 2-3 sentence roast. "
    "Do not give disclaimers."
)

ZERO_SHOT_PROMPT = get_prompt_metadata("zero_shot_roast", ZERO_SHOT_SYSTEM)
EXTRACT_PROMPT = get_prompt_metadata("weakness_extraction", EXTRACT_SYSTEM)
CHAIN_ROAST_PROMPT = get_prompt_metadata("chain_roast", CHAIN_ROAST_SYSTEM)


class Weakness(BaseModel):
    description: str


class Roast(BaseModel):
    text: str
    strategy: str


def _extract_weaknesses(position: Position) -> list[Weakness]:
    prompt = f"Position: {position.fen}\nTheme: {position.theme}"
    raw = _call_model(prompt, system=EXTRACT_SYSTEM)
    lines = [line.strip().lstrip("-*• ").strip() for line in raw.split("\n") if line.strip()]
    return [Weakness(description=line) for line in lines[:2]]


def generate_roast_zero_shot(position: Position) -> Roast:
    prompt = f"Roast this position: {position.fen}\nTheme: {position.theme}"
    text = _call_model(prompt, system=ZERO_SHOT_SYSTEM)
    return Roast(text=text, strategy="bobby")


def generate_roast_chain(position: Position) -> Roast:
    weaknesses = _extract_weaknesses(position)
    weaknesses_text = "\n".join(f"- {w.description}" for w in weaknesses)
    prompt = (
        f"Position: {position.fen}\nTheme: {position.theme}\n"
        f"Identified weaknesses:\n{weaknesses_text}\n"
        "Now roast them."
    )
    text = _call_model(prompt, system=CHAIN_ROAST_SYSTEM)
    return Roast(text=text, strategy="garry")
