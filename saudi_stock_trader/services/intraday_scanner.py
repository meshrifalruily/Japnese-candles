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
class IntradayScanResult:
    symbol: str
    company: str
    interval: str
    last_update: str
    current_price: float
    pattern: str
    rsi: float
    intraday_trend: str
    volume_ratio: float
    breakout: bool
    entry: float
    stop_loss: float
    target: float
    target_2: float | None
    risk_reward: float
    position_size: int
    score: int
    rating: str
    status: str


class IntradayScanner:
    def scan(
        self,
        interval: str = settings.intraday_interval,
        limit: int | None = 80,
        include_rejected: bool = False,
    ) -> pd.DataFrame:
        interval = normalize_interval(interval)
        fetcher = YahooFinanceDataFetcher(period=period_for_interval(interval), interval=interval)
        rows: list[dict] = []

        for symbol, company in get_tasi_symbols(limit).items():
            try:
                result = self.scan_symbol(symbol, company, fetcher, interval)
            except Exception as exc:
                logger.warning("Skipping %s after intraday scanner error: %s", symbol, exc)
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

    def scan_symbol(
        self,
        symbol: str,
        company: str,
        fetcher: YahooFinanceDataFetcher,
        interval: str,
    ) -> IntradayScanResult | None:
        raw = fetcher.fetch(symbol)
        if len(raw) < 60:
            return None

        df = add_indicators(raw).copy()
        required = [
            "SMA_20",
            "SMA_50",
            "EMA_20",
            "RSI_14",
            "MACD",
            "MACD_HIST",
            "ATR_14",
            "AVG_VOLUME_20",
            "HIGH_20",
            "LOW_20",
            "HIGH_50",
            "LOW_50",
        ]
        df = df.dropna(subset=required)
        if len(df) < 5:
            return None

        last = df.iloc[-1]
        patterns = detect_recent_patterns(df, lookback=2)
        support, resistance, target_2 = intraday_support_resistance(df)
        risk_plan = build_risk_plan(
            price=float(last["Close"]),
            support=support,
            resistance=resistance,
            next_resistance=target_2,
            atr=float(last["ATR_14"]),
            capital=settings.initial_capital,
        )
        breakout = bool(last["Close"] >= df["High"].tail(21).iloc[:-1].max())
        score = score_intraday(last, patterns, support, risk_plan.risk_reward, breakout)
        status = decide_intraday_status(last, patterns, risk_plan.risk_reward, score)

        return IntradayScanResult(
            symbol=symbol,
            company=company,
            interval=interval,
            last_update=str(df.index[-1]),
            current_price=round(float(last["Close"]), 2),
            pattern=", ".join(patterns) if patterns else "None",
            rsi=round(float(last["RSI_14"]), 2),
            intraday_trend=describe_intraday_trend(last),
            volume_ratio=round(float(last["Volume"] / last["AVG_VOLUME_20"]), 2),
            breakout=breakout,
            entry=round(float(last["Close"]), 2),
            stop_loss=risk_plan.stop_loss,
            target=risk_plan.target_1,
            target_2=risk_plan.target_2,
            risk_reward=risk_plan.risk_reward,
            position_size=risk_plan.position_size,
            score=score,
            rating=rating_for_status(status, score),
            status=status,
        )


def normalize_interval(interval: str) -> str:
    allowed = {"15m", "30m", "60m"}
    interval = str(interval or settings.intraday_interval).strip()
    return interval if interval in allowed else settings.intraday_interval


def period_for_interval(interval: str) -> str:
    if interval == "60m":
        return "1mo"
    return settings.intraday_period


def intraday_support_resistance(df: pd.DataFrame) -> tuple[float, float, float | None]:
    recent = df.tail(50)
    price = float(df.iloc[-1]["Close"])
    atr = float(df.iloc[-1]["ATR_14"])
    support_candidates = [
        float(df.iloc[-1]["LOW_20"]),
        float(df.iloc[-1]["LOW_50"]),
        float(recent["Low"].quantile(0.25)),
        float(recent["Low"].min()),
    ]
    resistance_candidates = [
        float(df.iloc[-1]["HIGH_20"]),
        float(df.iloc[-1]["HIGH_50"]),
        float(recent["High"].quantile(0.80)),
        float(recent["High"].max()),
    ]
    supports = sorted({level for level in support_candidates if level < price})
    resistances = sorted({level for level in resistance_candidates if level > price * 1.002})
    support = supports[-1] if supports else float(recent["Low"].min())
    if resistances:
        resistance = resistances[0]
        higher_resistances = [level for level in resistances if level > resistance * 1.015]
        target_2 = higher_resistances[0] if higher_resistances else None
    else:
        resistance = price + max(atr * 1.5, price * 0.005)
        target_2 = price + max(atr * 2.5, price * 0.01)
    return support, resistance, target_2


def score_intraday(
    last: pd.Series,
    patterns: list[str],
    support: float,
    risk_reward: float,
    breakout: bool,
) -> int:
    score = 0
    price = float(last["Close"])

    if price > last["EMA_20"]:
        score += 20
    if price > last["SMA_50"]:
        score += 10
    if last["EMA_20"] > last["SMA_20"]:
        score += 5

    if settings.intraday_rsi_min <= last["RSI_14"] <= settings.intraday_rsi_max:
        score += 15
    elif last["RSI_14"] <= 75:
        score += 6

    if last["MACD_HIST"] > 0:
        score += 12
    elif last["MACD"] > 0:
        score += 7

    volume_ratio = float(last["Volume"] / last["AVG_VOLUME_20"]) if last["AVG_VOLUME_20"] else 0.0
    if volume_ratio >= 1.5:
        score += 15
    elif volume_ratio >= 1.0:
        score += 10
    elif volume_ratio >= 0.7:
        score += 5

    bullish_count = len([pattern for pattern in patterns if pattern in BULLISH_PATTERNS])
    bearish_count = len([pattern for pattern in patterns if pattern in BEARISH_PATTERNS])
    score += min(12, bullish_count * 6)
    score -= min(12, bearish_count * 6)

    if breakout:
        score += 10

    distance_to_support = (price - support) / price if price else 1
    if 0 <= distance_to_support <= 0.015:
        score += 6
    elif distance_to_support <= 0.03:
        score += 3

    if risk_reward >= 1.8:
        score += 10
    elif risk_reward >= settings.intraday_min_risk_reward:
        score += 6

    return max(0, min(100, int(score)))


def decide_intraday_status(
    last: pd.Series,
    patterns: list[str],
    risk_reward: float,
    score: int,
) -> str:
    volume_ratio = float(last["Volume"] / last["AVG_VOLUME_20"]) if last["AVG_VOLUME_20"] else 0.0
    bearish_count = len([pattern for pattern in patterns if pattern in BEARISH_PATTERNS])

    if score < 65:
        return "Rejected"

    if (
        volume_ratio >= 0.5
        and risk_reward >= settings.intraday_min_risk_reward
        and not (bearish_count and last["MACD_HIST"] <= 0)
    ):
        return "Accepted"

    return "Watchlist"


def classify_intraday(score: int) -> str:
    if score >= 80:
        return "Strong intraday analytical opportunity"
    if score >= 65:
        return "Medium intraday analytical opportunity"
    if score >= 50:
        return "Watchlist"
    return "Rejected"


def rating_for_status(status: str, score: int) -> str:
    if status == "Accepted":
        return classify_intraday(score)
    if status == "Watchlist":
        return "Watchlist"
    return "Rejected"


def describe_intraday_trend(last: pd.Series) -> str:
    if last["Close"] > last["EMA_20"] and last["EMA_20"] > last["SMA_20"]:
        return "Bullish intraday"
    if last["Close"] > last["EMA_20"]:
        return "Improving intraday"
    return "Weak intraday"
