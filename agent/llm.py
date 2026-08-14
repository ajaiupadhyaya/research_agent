from __future__ import annotations

import logging
import os
import time

import ollama

logger = logging.getLogger(__name__)


def _estimate_tokens(text: str) -> int:
    return max(1, len(text) // 4)


def ollama_chat(prompt: str, *, system: str | None = None) -> str:
    model = os.getenv("OLLAMA_MODEL", "qwen2.5:14b-instruct-q4_K_M")
    host = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    client = ollama.Client(host=host)
    messages: list[dict[str, str]] = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    t0 = time.perf_counter()
    response = client.chat(model=model, messages=messages)
    text = response["message"]["content"]
    elapsed = time.perf_counter() - t0
    logger.info(
        "Ollama chat: model=%s est_tokens=%d elapsed=%.2fs",
        model,
        _estimate_tokens(prompt) + _estimate_tokens(text),
        elapsed,
    )
    return text


def anthropic_chat(prompt: str, *, system: str | None = None) -> str:
    from anthropic import Anthropic

    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError("ANTHROPIC_API_KEY not set")
    client = Anthropic(api_key=api_key)
    model = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-20250514")
    t0 = time.perf_counter()
    msg = client.messages.create(
        model=model,
        max_tokens=8192,
        system=system or "",
        messages=[{"role": "user", "content": prompt}],
    )
    text = ""
    for block in msg.content:
        if hasattr(block, "text"):
            text += block.text
    elapsed = time.perf_counter() - t0
    logger.info("Anthropic chat: model=%s elapsed=%.2fs", model, elapsed)
    return text


def research_llm(prompt: str, *, system: str | None = None) -> str:
    if os.getenv("USE_API_FOR_RESEARCH", "").lower() in ("1", "true", "yes") and os.getenv("ANTHROPIC_API_KEY"):
        return anthropic_chat(prompt, system=system)
    return ollama_chat(prompt, system=system)
