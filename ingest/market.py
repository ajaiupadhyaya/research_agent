from __future__ import annotations

import json
import logging
import os
from datetime import datetime, timezone
from typing import Any

import yfinance as yf
from fredapi import Fred

from ingest.base import DataFetcher

logger = logging.getLogger(__name__)

FINTECH_TICKERS = ["SQ", "PYPL", "COIN", "NU", "SOFI"]
MACRO_TICKERS = ["SPY", "TLT", "GLD", "DX-Y.NYB", "^VIX"]
FRED_MACRO_SERIES = ["GDP", "UNRATE", "CPIAUCSL", "FEDFUNDS", "T10YIE", "DGS10"]


class MarketDataFetcher(DataFetcher):
    """Yahoo Finance OHLC summaries + FRED macro series (sources vary per row)."""

    source_name = "market"

    def _yf_summary(self, ticker: str) -> dict[str, Any]:
        hist = yf.Ticker(ticker).history(period="30d")
        if hist.empty:
            return {}
        last_close = float(hist["Close"].iloc[-1])
        first_close = float(hist["Close"].iloc[0])
        ret = (last_close / first_close - 1.0) if first_close else 0.0
        vol = float(hist["Close"].pct_change().std() or 0.0)
        return {
            "ticker": ticker,
            "last_close": last_close,
            "return_30d": ret,
            "volatility_daily": vol,
        }

    def _fred_series(self, series_id: str, fred: Fred) -> dict[str, Any]:
        s = fred.get_series(series_id)
        tail = s.dropna().tail(24)
        obs = [{"date": str(i.date()), "value": float(v)} for i, v in tail.items()]
        return {"series_id": series_id, "observations": obs}

    def fetch(self, topic: str, limit: int) -> list[dict[str, Any]]:
        rows: list[dict[str, Any]] = []
        now = datetime.now(timezone.utc).isoformat()

        tickers: list[str] = []
        if topic == "fintech":
            tickers = FINTECH_TICKERS
        elif topic == "macro":
            tickers = MACRO_TICKERS

        for ticker in tickers[: max(1, limit)]:
            try:
                summary = self._yf_summary(ticker)
                if not summary:
                    continue
                rows.append(
                    {
                        "source": "yfinance",
                        "topic_tag": topic,
                        "title": f"{ticker} 30-day market summary",
                        "url": f"https://finance.yahoo.com/quote/{ticker}",
                        "content": json.dumps(summary),
                        "fetched_at": now,
                    }
                )
            except Exception as exc:  # noqa: BLE001
                logger.warning("yfinance fetch failed for %s: %s", ticker, exc)

        if topic == "macro":
            key = os.getenv("FRED_API_KEY")
            if not key:
                logger.warning("FRED_API_KEY missing; skipping FRED ingestion.")
            else:
                fred = Fred(api_key=key)
                for series_id in FRED_MACRO_SERIES:
                    try:
                        payload = self._fred_series(series_id, fred)
                        rows.append(
                            {
                                "source": "fred",
                                "topic_tag": topic,
                                "title": f"{series_id} — FRED economic series",
                                "url": f"https://fred.stlouisfed.org/series/{series_id}",
                                "content": json.dumps(payload),
                                "fetched_at": now,
                            }
                        )
                    except Exception as exc:  # noqa: BLE001
                        logger.warning("FRED fetch failed for %s: %s", series_id, exc)

        return rows[:limit]
