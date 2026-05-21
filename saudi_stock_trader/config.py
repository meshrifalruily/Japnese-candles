"""Application settings for the Saudi swing-trading scanner.

This tool is educational and analytical. It does not provide direct buy or
sell recommendations.
"""

from dataclasses import dataclass
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent


@dataclass(frozen=True)
class Settings:
    market: str = "TASI"
    data_period: str = "1y"
    interval: str = "1d"
    intraday_period: str = "5d"
    intraday_interval: str = "15m"
    intraday_refresh_seconds: int = 120

    initial_capital: float = 100_000.0
    risk_per_trade: float = 0.01

    min_avg_volume_20: float = 50_000
    min_volume_to_average: float = 0.70
    min_risk_reward: float = 1.5
    intraday_min_risk_reward: float = 1.2

    rsi_min: float = 45.0
    rsi_max: float = 70.0
    rsi_overbought: float = 75.0
    intraday_rsi_min: float = 45.0
    intraday_rsi_max: float = 68.0

    commission_rate: float = 0.00155
    slippage_rate: float = 0.0005

    lookback_support_resistance: int = 50
    atr_stop_multiplier: float = 1.2

    results_path: str = str(BASE_DIR / "reports" / "results.csv")
    unavailable_symbols_path: str = str(BASE_DIR / "data" / "unavailable_symbols.json")
    unavailable_symbol_ttl_days: int = 7


settings = Settings()
