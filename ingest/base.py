from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class DataFetcher(ABC):
    source_name: str

    @abstractmethod
    def fetch(self, topic_tag: str, limit: int = 20) -> list[dict[str, Any]]:
        raise NotImplementedError
