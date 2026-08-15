import time
import requests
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


def _call_gemini(prompt: str, system: str | None = None, model: str | None = None) -> str:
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


def _call_ollama(prompt: str, system: str | None = None, model: str | None = None) -> str:
    messages: list[dict[str, str]] = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    response = requests.post(
        f"{settings.OLLAMA_BASE_URL}/api/chat",
        json={
            "model": model or settings.OLLAMA_MODEL_NAME,
            "messages": messages,
            "stream": False,
        },
    )
    response.raise_for_status()
    return response.json()["message"]["content"].strip()


def _call_model(prompt: str, system: str | None = None, model: str | None = None) -> str:
    if settings.REQUEST_DELAY > 0:
        time.sleep(settings.REQUEST_DELAY)
    if settings.PROVIDER == "ollama":
        return _call_ollama(prompt, system, model)
    return _call_gemini(prompt, system, model)
