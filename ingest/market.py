from __future__ import annotations

import os
from datetime import datetime, timezone
from typing import Any

import yfinance as yf
from fredapi import Fred

from ingest.base import DataFetcher


class MarketFetcher(DataFetcher):
    source_name = "yfinance"
    symbols = ["SPY", "QQQ", "IWM", "AAPL", "MSFT", "NVDA"]

    def fetch(self, topic_tag: str, limit: int = 20) -> list[dict[str, Any]]:
        rows: list[dict[str, Any]] = []
        for symbol in self.symbols[:limit]:
            history = yf.Ticker(symbol).history(period="5d")
            if history.empty:
                continue
            closes = history["Close"].tolist()
            rows.append(
                {
                    "source": self.source_name,
                    "title": f"{symbol} recent close prices",
                    "url": f"https://finance.yahoo.com/quote/{symbol}",
                    "content": f"{symbol}: {closes}",
                    "fetched_at": datetime.now(timezone.utc).isoformat(),
                }
            )
        return rows


class FredFetcher(DataFetcher):
    source_name = "fred"
    series = ["UNRATE", "CPIAUCSL", "FEDFUNDS", "GDP"]

    def fetch(self, topic_tag: str, limit: int = 20) -> list[dict[str, Any]]:
        key = os.getenv("FRED_API_KEY")
        if not key:
            return []
        fred = Fred(api_key=key)
        rows: list[dict[str, Any]] = []
        for series_id in self.series[:limit]:
            data = fred.get_series_latest_release(series_id).dropna().tail(5).tolist()
            rows.append(
                {
                    "source": self.source_name,
                    "title": f"FRED {series_id} latest values",
                    "url": f"https://fred.stlouisfed.org/series/{series_id}",
                    "content": f"{series_id}: {data}",
                    "fetched_at": datetime.now(timezone.utc).isoformat(),
                }
            )
        return rows
