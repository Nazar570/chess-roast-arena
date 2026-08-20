import time
import requests
from google import genai
from google.genai import types
from config import settings

OLLAMA_URL = "http://localhost:11434/api/chat"
_gemini_client: genai.Client | None = None


def _build_gemini_client() -> genai.Client:
    global _gemini_client
    if _gemini_client is None:
        _gemini_client = genai.Client(api_key=settings.GEMINI_API_KEY)
    return _gemini_client


def _call_gemini(prompt: str, system: str | None = None, model: str | None = None) -> str:
    client = _build_gemini_client()
    config = types.GenerateContentConfig(
        system_instruction=system or None,
    )
    delays = [4, 10, 25, 45]
    for attempt in range(len(delays) + 1):
        try:
            time.sleep(1.2)
            response = client.models.generate_content(
                model=model or settings.answer_model,
                contents=prompt,
                config=config,
            )
            return (response.text or "").strip()
        except Exception as e:
            err_msg = str(e)
            is_transient = any(
                code in err_msg
                for code in ("429", "RESOURCE_EXHAUSTED", "503", "UNAVAILABLE", "high demand")
            )
            if is_transient and attempt < len(delays):
                time.sleep(delays[attempt])
                continue
            raise
    return ""


def _call_ollama(prompt: str, system: str | None = None, model: str | None = None) -> str:
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    payload = {
        "model": model or settings.answer_model,
        "messages": messages,
        "stream": False,
    }
    response = requests.post(OLLAMA_URL, json=payload)
    response.raise_for_status()
    data = response.json()
    return data.get("message", {}).get("content", "").strip()


def _call_model(prompt: str, system: str | None = None, model: str | None = None) -> str:
    if settings.PROVIDER == "ollama":
        return _call_ollama(prompt, system, model)
    return _call_gemini(prompt, system, model)
