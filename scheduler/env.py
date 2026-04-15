"""Load `.env` from the repository root so `os.getenv` works without manual export."""

from __future__ import annotations

from pathlib import Path

from dotenv import load_dotenv


def load_env() -> None:
    # scheduler/env.py -> repo root is parent of scheduler/
    root = Path(__file__).resolve().parent.parent
    load_dotenv(root / ".env")
