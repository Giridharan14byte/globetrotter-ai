import asyncio
import json
import os
import time
from typing import Any, Dict, List, Tuple

import httpx
from google import genai


def est_tokens(text: str) -> int:
    return max(1, len(text or "") // 4)


def _clean_env(env_name: str) -> str:
    return (os.getenv(env_name) or "").strip().strip('"').strip("'")


def _valid_key(env_name: str) -> bool:
    val = _clean_env(env_name)
    if not val:
        return False
    lower = val.lower()
    if lower.startswith("your_") or lower.startswith("my_") or lower.startswith("<"):
        return False
    return True


def available_providers() -> Dict[str, bool]:
    return {
        "gemini": _valid_key("GEMINI_API_KEY"),
        "groq": _valid_key("GROQ_API_KEY"),
        "openrouter": _valid_key("OPENROUTER_API_KEY"),
    }


def _clean_json(raw: str) -> str:
    text = (raw or "").strip()
    if text.startswith("```"):
        lines = text.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines).strip()
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        return text[start : end + 1]
    return text


def _is_retryable(err_text: str) -> bool:
    lower = err_text.lower()
    if any(code in lower for code in ["401", "403", "404", "model_not_found", "invalid_api_key"]):
        return False
    return any(code in lower for code in ["429", "500", "502", "503", "504", "timeout", "rate limit"])


def _call_gemini_sync(system_prompt: str, user_prompt: str) -> Tuple[str, str]:
    api_key = _clean_env("GEMINI_API_KEY")
    model = _clean_env("GEMINI_MODEL") or "gemini-3.5-flash-lite"
    client = genai.Client(api_key=api_key)

    # Use modern Interactions API as recommended by Gemini API
    interaction = client.interactions.create(
        model=model,
        input=user_prompt,
        system_instruction=f"{system_prompt}\nRespond with valid JSON only.",
        response_format={"type": "text", "mime_type": "application/json"},
        store=False,
    )
    text = (getattr(interaction, "output_text", None) or "").strip()
    if not text:
        raise RuntimeError("Gemini returned an empty response.")
    return text, model


async def call_gemini(system_prompt: str, user_prompt: str) -> Tuple[str, str]:
    return await asyncio.to_thread(_call_gemini_sync, system_prompt, user_prompt)


async def _pick_groq_model(client: httpx.AsyncClient, key: str) -> str:
    custom = _clean_env("GROQ_MODEL")
    if custom:
        return custom
    r = await client.get(
        "https://api.groq.com/openai/v1/models",
        headers={"Authorization": f"Bearer {key}"},
    )
    if r.status_code >= 400:
        raise RuntimeError(f"Groq models HTTP {r.status_code}: {r.text[:200]}")
    models = [m.get("id", "") for m in r.json().get("data", [])]
    chat_models = [m for m in models if m and not any(x in m.lower() for x in ["whisper", "guard", "tts", "embed"])]
    if not chat_models:
        raise RuntimeError("No active chat models available on Groq key.")
    return chat_models[0]


async def call_openai_compat(provider: str, system_prompt: str, user_prompt: str) -> Tuple[str, str]:
    is_groq = provider == "groq"
    url = (
        "https://api.groq.com/openai/v1/chat/completions"
        if is_groq
        else "https://openrouter.ai/api/v1/chat/completions"
    )
    key = _clean_env("GROQ_API_KEY" if is_groq else "OPENROUTER_API_KEY")
    if not key:
        raise RuntimeError(f"{provider} API key is empty.")

    async with httpx.AsyncClient(timeout=45.0) as client:
        model = (
            await _pick_groq_model(client, key)
            if is_groq
            else (_clean_env("OPENROUTER_MODEL") or "openrouter/free")
        )
        headers = {
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
        }
        response = await client.post(
            url,
            headers=headers,
            json={
                "model": model,
                "response_format": {"type": "json_object"},
                "messages": [
                    {"role": "system", "content": f"{system_prompt}\nRespond with valid JSON only."},
                    {"role": "user", "content": user_prompt},
                ],
                "temperature": 0.3,
            },
        )
        if response.status_code >= 400:
            raise RuntimeError(f"HTTP {response.status_code}: {response.text[:250]}")
        payload = response.json()
        content = payload["choices"][0]["message"]["content"]
        return content, model


async def run_failover_json(
    system_prompt: str,
    user_prompt: str,
    provider_order: List[str],
    max_retries: int = 2,
    tokens_used: int = 0,
    token_budget: int = 16000,
) -> Dict[str, Any]:
    prompt_tokens = est_tokens(system_prompt + user_prompt)
    if tokens_used + prompt_tokens > token_budget:
        raise RuntimeError(
            f"Token budget exceeded ({tokens_used + prompt_tokens} > {token_budget})."
        )

    avail = available_providers()
    candidates = [p for p in provider_order if avail.get(p)]
    if not candidates:
        raise RuntimeError(
            "No valid API keys found in backend/.env. Add a real GEMINI_API_KEY, GROQ_API_KEY, or OPENROUTER_API_KEY."
        )

    started = time.time()
    retries = 0
    failovers: List[str] = []
    errors: List[str] = []

    for idx, provider in enumerate(candidates):
        for attempt in range(max_retries + 1):
            try:
                if provider == "gemini":
                    raw, model = await call_gemini(system_prompt, user_prompt)
                else:
                    raw, model = await call_openai_compat(provider, system_prompt, user_prompt)

                data = json.loads(_clean_json(raw))
                output_tokens = est_tokens(raw)
                return {
                    "data": data,
                    "provider": provider,
                    "model": model,
                    "retries": retries,
                    "failovers": failovers,
                    "tokens": prompt_tokens + output_tokens,
                    "latency_ms": round((time.time() - started) * 1000),
                }
            except Exception as exc:
                err_msg = f"{provider} (attempt {attempt + 1}): {exc}"
                print(f"[FAIL] {err_msg}")
                errors.append(err_msg)
                if attempt < max_retries and _is_retryable(str(exc)):
                    retries += 1
                    await asyncio.sleep(0.5 * (2 ** attempt))
                else:
                    break

        if idx < len(candidates) - 1:
            failovers.append(provider)

    raise RuntimeError("All providers failed -> " + " | ".join(errors))