from __future__ import annotations

import logging
import json
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import yfinance as yf

from saudi_stock_trader.config import settings

logger = logging.getLogger(__name__)
_CACHE_DIR = Path(__file__).resolve().parents[1] / ".cache" / "yfinance"
_CACHE_DIR.mkdir(parents=True, exist_ok=True)
yf.set_tz_cache_location(str(_CACHE_DIR))
logging.getLogger("yfinance").setLevel(logging.CRITICAL)


def _load_unavailable_symbols() -> dict[str, str]:
    path = Path(settings.unavailable_symbols_path)
    if not path.exists():
        return {}
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}
    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(days=settings.unavailable_symbol_ttl_days)
    if isinstance(payload, list):
        return {str(symbol): now.isoformat() for symbol in payload}
    if not isinstance(payload, dict):
        return {}

    fresh: dict[str, str] = {}
    for symbol, timestamp in payload.items():
        try:
            cached_at = datetime.fromisoformat(str(timestamp))
        except ValueError:
            cached_at = now
        if cached_at.tzinfo is None:
            cached_at = cached_at.replace(tzinfo=timezone.utc)
        if cached_at >= cutoff:
            fresh[str(symbol)] = cached_at.isoformat()
    return fresh


def _save_unavailable_symbols(symbols: dict[str, str]) -> None:
    path = Path(settings.unavailable_symbols_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(dict(sorted(symbols.items())), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


UNAVAILABLE_SYMBOLS = _load_unavailable_symbols()


@dataclass
class YahooFinanceDataFetcher:
    period: str = settings.data_period
    interval: str = settings.interval

    def fetch(self, symbol: str) -> pd.DataFrame:
        if symbol in UNAVAILABLE_SYMBOLS:
            logger.info("Skipping cached unavailable symbol %s", symbol)
            return pd.DataFrame()

        try:
            df = yf.download(
                symbol,
                period=self.period,
                interval=self.interval,
                auto_adjust=False,
                progress=False,
                threads=False,
            )
        except Exception as exc:
            logger.warning("Failed to fetch %s: %s", symbol, exc)
            return pd.DataFrame()

        if df.empty:
            UNAVAILABLE_SYMBOLS[symbol] = datetime.now(timezone.utc).isoformat()
            _save_unavailable_symbols(UNAVAILABLE_SYMBOLS)
            logger.info("No data returned for %s; cached as unavailable", symbol)
            return pd.DataFrame()

        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        df = df.rename(columns=str.title)
        required = ["Open", "High", "Low", "Close", "Volume"]
        missing = [column for column in required if column not in df.columns]
        if missing:
            logger.warning("%s missing required columns: %s", symbol, missing)
            return pd.DataFrame()

        return df[required].dropna().copy()
