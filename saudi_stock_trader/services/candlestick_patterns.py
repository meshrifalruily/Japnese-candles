from __future__ import annotations

import pandas as pd


BULLISH_PATTERNS = {
    "Bullish Engulfing",
    "Hammer",
    "Morning Star",
    "Doji",
    "Piercing Pattern",
    "Three White Soldiers",
}
BEARISH_PATTERNS = {"Bearish Engulfing", "Shooting Star"}


def detect_recent_patterns(df: pd.DataFrame, lookback: int = 3) -> list[str]:
    patterns: list[str] = []
    if len(df) < 4:
        return patterns

    start = max(2, len(df) - lookback)
    for idx in range(start, len(df)):
        found = detect_patterns_at(df, idx)
        for pattern in found:
            if pattern not in patterns:
                patterns.append(pattern)
    return patterns


def detect_patterns_at(df: pd.DataFrame, idx: int) -> list[str]:
    row = df.iloc[idx]
    prev = df.iloc[idx - 1] if idx >= 1 else None
    prev2 = df.iloc[idx - 2] if idx >= 2 else None
    found: list[str] = []

    if prev is not None and is_bullish_engulfing(prev, row):
        found.append("Bullish Engulfing")
    if is_hammer(row):
        found.append("Hammer")
    if prev is not None and prev2 is not None and is_morning_star(prev2, prev, row):
        found.append("Morning Star")
    if is_doji(row):
        found.append("Doji")
    if prev is not None and is_piercing(prev, row):
        found.append("Piercing Pattern")
    if prev is not None and prev2 is not None and is_three_white_soldiers(prev2, prev, row):
        found.append("Three White Soldiers")
    if prev is not None and is_bearish_engulfing(prev, row):
        found.append("Bearish Engulfing")
    if is_shooting_star(row):
        found.append("Shooting Star")

    return found


def body(candle: pd.Series) -> float:
    return abs(candle["Close"] - candle["Open"])


def candle_range(candle: pd.Series) -> float:
    return max(candle["High"] - candle["Low"], 0.0001)


def is_bullish(candle: pd.Series) -> bool:
    return candle["Close"] > candle["Open"]


def is_bearish(candle: pd.Series) -> bool:
    return candle["Close"] < candle["Open"]


def is_bullish_engulfing(prev: pd.Series, cur: pd.Series) -> bool:
    return (
        is_bearish(prev)
        and is_bullish(cur)
        and cur["Open"] <= prev["Close"]
        and cur["Close"] >= prev["Open"]
    )


def is_bearish_engulfing(prev: pd.Series, cur: pd.Series) -> bool:
    return (
        is_bullish(prev)
        and is_bearish(cur)
        and cur["Open"] >= prev["Close"]
        and cur["Close"] <= prev["Open"]
    )


def is_hammer(candle: pd.Series) -> bool:
    rng = candle_range(candle)
    lower_shadow = min(candle["Open"], candle["Close"]) - candle["Low"]
    upper_shadow = candle["High"] - max(candle["Open"], candle["Close"])
    return body(candle) / rng <= 0.35 and lower_shadow >= body(candle) * 2 and upper_shadow <= rng * 0.25


def is_shooting_star(candle: pd.Series) -> bool:
    rng = candle_range(candle)
    lower_shadow = min(candle["Open"], candle["Close"]) - candle["Low"]
    upper_shadow = candle["High"] - max(candle["Open"], candle["Close"])
    return body(candle) / rng <= 0.35 and upper_shadow >= body(candle) * 2 and lower_shadow <= rng * 0.25


def is_doji(candle: pd.Series) -> bool:
    return body(candle) / candle_range(candle) <= 0.10


def is_morning_star(first: pd.Series, second: pd.Series, third: pd.Series) -> bool:
    midpoint = (first["Open"] + first["Close"]) / 2
    return is_bearish(first) and body(second) < body(first) * 0.6 and is_bullish(third) and third["Close"] > midpoint


def is_piercing(prev: pd.Series, cur: pd.Series) -> bool:
    midpoint = (prev["Open"] + prev["Close"]) / 2
    return is_bearish(prev) and is_bullish(cur) and cur["Open"] < prev["Close"] and cur["Close"] > midpoint


def is_three_white_soldiers(first: pd.Series, second: pd.Series, third: pd.Series) -> bool:
    candles = [first, second, third]
    return all(is_bullish(candle) for candle in candles) and second["Close"] > first["Close"] and third["Close"] > second["Close"]
