from __future__ import annotations

import logging
from dataclasses import asdict, dataclass

import pandas as pd

from saudi_stock_trader.config import settings
from saudi_stock_trader.data.symbols import get_tasi_symbols
from saudi_stock_trader.services.candlestick_patterns import (
    BEARISH_PATTERNS,
    BULLISH_PATTERNS,
    detect_recent_patterns,
)
from saudi_stock_trader.services.data_fetcher import UNAVAILABLE_SYMBOLS, YahooFinanceDataFetcher
from saudi_stock_trader.services.indicators import add_indicators
from saudi_stock_trader.services.risk_manager import build_risk_plan

logger = logging.getLogger(__name__)


@dataclass
class ScanResult:
    symbol: str
    company: str
    current_price: float
    pattern: str
    rsi: float
    trend: str
    volume_ratio: float
    entry: float
    stop_loss: float
    target: float
    target_2: float | None
    risk_reward: float
    position_size: int
    score: int
    rating: str
    status: str


class SaudiStockScanner:
    def __init__(self, fetcher: YahooFinanceDataFetcher | None = None) -> None:
        self.fetcher = fetcher or YahooFinanceDataFetcher()

    def scan(self, limit: int | None = None, include_rejected: bool = False) -> pd.DataFrame:
        rows: list[dict] = []
        for symbol, company in get_tasi_symbols(limit).items():
            try:
                result = self.scan_symbol(symbol, company)
            except Exception as exc:
                logger.warning("Skipping %s after scanner error: %s", symbol, exc)
                continue
            if result and (include_rejected or result.status != "Rejected"):
                rows.append(asdict(result))

        results = pd.DataFrame(rows)
        if not results.empty:
            results = results.sort_values(["score", "risk_reward"], ascending=False)
        return results

    @staticmethod
    def skipped_symbols_count() -> int:
        return len(UNAVAILABLE_SYMBOLS)

    def scan_symbol(self, symbol: str, company: str) -> ScanResult | None:
        raw = self.fetcher.fetch(symbol)
        if len(raw) < 220:
            return None

        df = add_indicators(raw).dropna().copy()
        if len(df) < 5:
            return None

        last = df.iloc[-1]
        patterns = detect_recent_patterns(df, lookback=3)
        support, resistance, target_2 = support_resistance(df)
        risk_plan = build_risk_plan(
            price=float(last["Close"]),
            support=support,
            resistance=resistance,
            next_resistance=target_2,
            atr=float(last["ATR_14"]),
            capital=settings.initial_capital,
        )

        score = score_symbol(last, patterns, support, risk_plan.risk_reward)
        rating = classify(score)
        rejected = should_reject(last, patterns, risk_plan.risk_reward)
        status = "Rejected" if rejected or score < 65 else "Accepted"
        trend = describe_trend(last)
        volume_ratio = float(last["Volume"] / last["AVG_VOLUME_20"]) if last["AVG_VOLUME_20"] else 0.0

        return ScanResult(
            symbol=symbol,
            company=company,
            current_price=round(float(last["Close"]), 2),
            pattern=", ".join(patterns) if patterns else "None",
            rsi=round(float(last["RSI_14"]), 2),
            trend=trend,
            volume_ratio=round(volume_ratio, 2),
            entry=risk_plan.entry,
            stop_loss=risk_plan.stop_loss,
            target=risk_plan.target_1,
            target_2=risk_plan.target_2,
            risk_reward=risk_plan.risk_reward,
            position_size=risk_plan.position_size,
            score=score,
            rating=rating,
            status=status,
        )


def support_resistance(df: pd.DataFrame) -> tuple[float, float, float | None]:
    recent = df.tail(settings.lookback_support_resistance)
    price = float(df.iloc[-1]["Close"])

    support_candidates = [
        float(df.iloc[-1]["LOW_20"]),
        float(df.iloc[-1]["LOW_50"]),
        float(recent["Low"].quantile(0.20)),
        float(recent["Low"].min()),
    ]
    resistance_candidates = [
        float(df.iloc[-1]["HIGH_20"]),
        float(df.iloc[-1]["HIGH_50"]),
        float(recent["High"].quantile(0.80)),
        float(recent["High"].max()),
    ]

    supports = sorted({level for level in support_candidates if level < price})
    resistances = sorted({level for level in resistance_candidates if level > price * 1.005})

    support = supports[-1] if supports else float(recent["Low"].min())
    resistance = resistances[0] if resistances else float(recent["High"].max())
    higher_resistances = [level for level in resistances if level > resistance * 1.03]
    target_2 = higher_resistances[0] if higher_resistances else None
    return support, resistance, target_2


def score_symbol(last: pd.Series, patterns: list[str], support: float, risk_reward: float) -> int:
    score = 0
    price = float(last["Close"])

    if price > last["SMA_50"]:
        score += 12
    if last["SMA_20"] > last["SMA_50"]:
        score += 7
    if price > last["SMA_200"]:
        score += 6

    bullish_count = len([pattern for pattern in patterns if pattern in BULLISH_PATTERNS])
    bearish_count = len([pattern for pattern in patterns if pattern in BEARISH_PATTERNS])
    score += min(20, bullish_count * 8)
    score -= min(10, bearish_count * 5)

    volume_ratio = float(last["Volume"] / last["AVG_VOLUME_20"]) if last["AVG_VOLUME_20"] else 0.0
    if volume_ratio >= 1.0:
        score += 15
    elif volume_ratio >= settings.min_volume_to_average:
        score += 10
    if last["AVG_VOLUME_20"] < settings.min_avg_volume_20:
        score -= 10

    if settings.rsi_min <= last["RSI_14"] <= settings.rsi_max:
        score += 8
    elif last["RSI_14"] <= settings.rsi_overbought:
        score += 4
    if last["MACD"] > 0 or last["MACD_HIST"] > 0:
        score += 7

    distance_to_support = (price - support) / price if price else 1
    if 0 <= distance_to_support <= 0.03:
        score += 10
    elif distance_to_support <= 0.06:
        score += 6

    if risk_reward >= 2:
        score += 15
    elif risk_reward >= settings.min_risk_reward:
        score += 10

    return max(0, min(100, int(score)))


def should_reject(last: pd.Series, patterns: list[str], risk_reward: float) -> bool:
    price = float(last["Close"])
    volume_ratio = float(last["Volume"] / last["AVG_VOLUME_20"]) if last["AVG_VOLUME_20"] else 0.0
    has_bullish_pattern = any(pattern in BULLISH_PATTERNS for pattern in patterns)
    strong_reversal = has_bullish_pattern and risk_reward >= 2 and last["RSI_14"] >= 40

    if price < last["SMA_200"] and not strong_reversal:
        return True
    if price < last["SMA_50"]:
        return True
    if volume_ratio < settings.min_volume_to_average:
        return True
    if last["AVG_VOLUME_20"] < settings.min_avg_volume_20:
        return True
    if not (settings.rsi_min <= last["RSI_14"] <= settings.rsi_overbought):
        return True
    if not has_bullish_pattern:
        return True
    if risk_reward < settings.min_risk_reward:
        return True
    return False


def classify(score: int) -> str:
    if score >= 80:
        return "Strong analytical opportunity"
    if score >= 65:
        return "Medium analytical opportunity"
    return "Rejected"


def describe_trend(last: pd.Series) -> str:
    if last["Close"] > last["SMA_50"] and last["SMA_20"] > last["SMA_50"] and last["Close"] > last["SMA_200"]:
        return "Bullish"
    if last["Close"] > last["SMA_50"]:
        return "Improving"
    return "Weak"
