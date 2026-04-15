from __future__ import annotations

import os

import ollama


def ollama_chat(prompt: str) -> str:
    model = os.getenv("OLLAMA_MODEL", "qwen2.5:14b-instruct-q4_K_M")
    host = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    client = ollama.Client(host=host)
    response = client.chat(
        model=model,
        messages=[{"role": "user", "content": prompt}],
    )
    return response["message"]["content"]
