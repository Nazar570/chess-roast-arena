import time
from google import genai
from google.genai import types
from google.genai.errors import APIError
from config import settings

_client: genai.Client | None = None


def _build_client() -> genai.Client:
    global _client
    if _client is None:
        _client = genai.Client(api_key=settings.GEMINI_API_KEY)
    return _client


def _call_model(prompt: str, system: str | None = None, model: str | None = None) -> str:
    client = _build_client()
    config = types.GenerateContentConfig(
        system_instruction=system or None,
    )
    
    for attempt in range(5):
        try:
            response = client.models.generate_content(
                model=model or settings.MODEL_NAME,
                contents=prompt,
                config=config,
            )
            return (response.text or "").strip()
        except APIError as e:
            if e.code == 429 and attempt < 4:
                time.sleep(12)
                continue
            raise
    return ""
