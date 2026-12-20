"""A thin wrapper around any OpenAI-compatible chat API.

Every LLM call in this project goes through `chat()`. Keeping it in one place means
that later we can log cost/latency, cache answers or swap providers in one line.
"""
from __future__ import annotations

import time

from tutor import config

_client = None

# Level 3: one small record per LLM call (model, latency, token counts)
LOG: list[dict] = []


def get_client():
    """Create the API client once and reuse it."""
    global _client
    if _client is None:
        from openai import OpenAI

        if not config.LLM_API_KEY and "localhost" not in config.LLM_BASE_URL:
            raise RuntimeError(
                "LLM_API_KEY is not set. Copy .env.example to .env and fill it in "
                "(see setup/setup_guide.md)."
            )
        _client = OpenAI(base_url=config.LLM_BASE_URL, api_key=config.LLM_API_KEY or "ollama")
    return _client


def chat(messages: list[dict], model: str | None = None, temperature: float = 0.0,
         max_tokens: int = 800, retries: int = 3) -> str:
    """Send a list of chat messages and return the assistant's reply as a string.

    messages: e.g. [{"role": "system", "content": "..."}, {"role": "user", "content": "..."}]
    """
    model = model or config.LLM_MODEL
    if not model:
        raise RuntimeError("LLM_MODEL is not set in your .env")
    client = get_client()
    retries = max(1, retries)
    for attempt in range(retries):
        try:
            start = time.perf_counter()
            response = client.chat.completions.create(
                model=model, messages=messages, temperature=temperature, max_tokens=max_tokens)
            elapsed = time.perf_counter() - start
            usage = getattr(response, "usage", None)
            LOG.append({
                "model": model,
                "latency_s": elapsed,
                "prompt_tokens": getattr(usage, "prompt_tokens", 0) or 0,
                "completion_tokens": getattr(usage, "completion_tokens", 0) or 0,
            })
            return response.choices[0].message.content or ""
        except Exception:
            if attempt == retries - 1:
                raise
            time.sleep(5 * 2 ** attempt)  # exponential backoff: 5s, 10s, 20s, ...


def ask(question: str, system: str = "You are a helpful tutor for data structures and algorithms.") -> str:
    """Convenience: one question in, one answer out."""
    return chat([{"role": "system", "content": system}, {"role": "user", "content": question}])


def summary() -> dict:
    """Level 3: print and return number of calls, average latency and total tokens."""
    n = len(LOG)
    avg = sum(r["latency_s"] for r in LOG) / n if n else 0.0
    pt = sum(r["prompt_tokens"] for r in LOG)
    ct = sum(r["completion_tokens"] for r in LOG)
    print(f"calls={n}  avg_latency={avg:.2f}s  prompt_tokens={pt}  completion_tokens={ct}  total={pt + ct}")
    return {"calls": n, "avg_latency_s": avg, "prompt_tokens": pt, "completion_tokens": ct}
