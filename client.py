import time
import requests
from google import genai
from google.genai import types
from config import settings
from telemetry import build_call_event, write_call_event

OLLAMA_URL = "http://localhost:11434/api/chat"
_gemini_client: genai.Client | None = None


def _build_gemini_client() -> genai.Client:
    global _gemini_client
    if _gemini_client is None:
        _gemini_client = genai.Client(api_key=settings.GEMINI_API_KEY)
    return _gemini_client


def _write_telemetry(
    provider: str,
    model: str,
    prompt: str,
    response: str,
    started_at: float,
    status: str,
    error_type: str | None = None,
) -> None:
    if not settings.TELEMETRY_ENABLED:
        return
    event = build_call_event(
        provider,
        model,
        prompt,
        response,
        time.perf_counter() - started_at,
        status,
        error_type,
    )
    write_call_event(event)


def _call_gemini(prompt: str, system: str | None = None, model: str | None = None) -> str:
    client = _build_gemini_client()
    selected_model = model or settings.answer_model
    config = types.GenerateContentConfig(
        system_instruction=system or None,
    )
    delays = [4, 10, 25, 45]
    started_at = time.perf_counter()
    for attempt in range(len(delays) + 1):
        try:
            time.sleep(1.2)
            response = client.models.generate_content(
                model=selected_model,
                contents=prompt,
                config=config,
            )
            text = (response.text or "").strip()
            _write_telemetry("gemini", selected_model, prompt, text, started_at, "ok")
            return text
        except Exception as error:
            err_msg = str(error)
            is_transient = any(
                code in err_msg
                for code in ("429", "RESOURCE_EXHAUSTED", "503", "UNAVAILABLE", "high demand")
            )
            if is_transient and attempt < len(delays):
                time.sleep(delays[attempt])
                continue
            _write_telemetry(
                "gemini",
                selected_model,
                prompt,
                "",
                started_at,
                "error",
                type(error).__name__,
            )
            raise
    return ""


def _call_ollama(prompt: str, system: str | None = None, model: str | None = None) -> str:
    selected_model = model or settings.answer_model
    messages: list[dict[str, str]] = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    payload = {
        "model": selected_model,
        "messages": messages,
        "stream": False,
    }
    started_at = time.perf_counter()
    try:
        response = requests.post(OLLAMA_URL, json=payload)
        response.raise_for_status()
        text = response.json().get("message", {}).get("content", "").strip()
        _write_telemetry("ollama", selected_model, prompt, text, started_at, "ok")
        return text
    except requests.RequestException as error:
        _write_telemetry(
            "ollama",
            selected_model,
            prompt,
            "",
            started_at,
            "error",
            type(error).__name__,
        )
        raise


def _call_model(prompt: str, system: str | None = None, model: str | None = None) -> str:
    if settings.PROVIDER == "ollama":
        return _call_ollama(prompt, system, model)
    return _call_gemini(prompt, system, model)
