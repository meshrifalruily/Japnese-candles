from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from saudi_stock_trader.config import settings
from saudi_stock_trader.data.symbols import get_tasi_symbols
from saudi_stock_trader.services.candlestick_patterns import BULLISH_PATTERNS, detect_recent_patterns
from saudi_stock_trader.services.data_fetcher import YahooFinanceDataFetcher
from saudi_stock_trader.services.indicators import add_indicators
from saudi_stock_trader.services.risk_manager import build_risk_plan
from saudi_stock_trader.services.scanner import score_symbol, support_resistance


@dataclass
class BacktestSummary:
    initial_capital: float
    final_capital: float
    total_return_pct: float
    trades: int
    win_rate_pct: float
    average_profit: float
    average_loss: float
    max_drawdown_pct: float
    commission_rate: float
    slippage_rate: float


class Backtester:
    def __init__(self, fetcher: YahooFinanceDataFetcher | None = None) -> None:
        self.fetcher = fetcher or YahooFinanceDataFetcher(period="1y")

    def run(self, limit: int | None = 40, holding_days: int = 10) -> BacktestSummary:
        capital = settings.initial_capital
        equity_curve = [capital]
        trade_returns: list[float] = []

        for symbol in get_tasi_symbols(limit):
            raw = self.fetcher.fetch(symbol)
            if len(raw) < 220:
                continue
            df = add_indicators(raw).dropna().copy()
            for idx in range(3, len(df) - holding_days):
                window = df.iloc[: idx + 1]
                last = window.iloc[-1]
                patterns = detect_recent_patterns(window, lookback=3)
                if not any(pattern in BULLISH_PATTERNS for pattern in patterns):
                    continue
                support, resistance, target_2 = support_resistance(window)
                risk_plan = build_risk_plan(
                    price=float(last["Close"]),
                    support=support,
                    resistance=resistance,
                    next_resistance=target_2,
                    atr=float(last["ATR_14"]),
                    capital=capital,
                )
                score = score_symbol(last, patterns, support, risk_plan.risk_reward)
                if score < 65 or risk_plan.risk_reward < settings.min_risk_reward:
                    continue

                exit_slice = df.iloc[idx + 1 : idx + holding_days + 1]
                entry = float(last["Close"]) * (1 + settings.slippage_rate)
                stop = risk_plan.stop_loss
                target = risk_plan.target_1
                exit_price = float(exit_slice.iloc[-1]["Close"]) * (1 - settings.slippage_rate)

                for _, candle in exit_slice.iterrows():
                    if candle["Low"] <= stop:
                        exit_price = stop * (1 - settings.slippage_rate)
                        break
                    if candle["High"] >= target:
                        exit_price = target * (1 - settings.slippage_rate)
                        break

                gross_return = (exit_price - entry) / entry
                net_return = gross_return - (settings.commission_rate * 2)
                trade_value = capital * settings.risk_per_trade
                pnl = trade_value * net_return
                capital += pnl
                equity_curve.append(capital)
                trade_returns.append(pnl)

        return summarize_backtest(settings.initial_capital, capital, equity_curve, trade_returns)


def summarize_backtest(
    initial_capital: float,
    final_capital: float,
    equity_curve: list[float],
    trade_returns: list[float],
) -> BacktestSummary:
    trades = len(trade_returns)
    wins = [value for value in trade_returns if value > 0]
    losses = [value for value in trade_returns if value < 0]
    equity = pd.Series(equity_curve, dtype=float)
    running_max = equity.cummax()
    drawdowns = (equity - running_max) / running_max

    return BacktestSummary(
        initial_capital=round(initial_capital, 2),
        final_capital=round(final_capital, 2),
        total_return_pct=round(((final_capital / initial_capital) - 1) * 100, 2),
        trades=trades,
        win_rate_pct=round((len(wins) / trades) * 100, 2) if trades else 0.0,
        average_profit=round(float(np.mean(wins)), 2) if wins else 0.0,
        average_loss=round(float(np.mean(losses)), 2) if losses else 0.0,
        max_drawdown_pct=round(float(drawdowns.min() * 100), 2) if not drawdowns.empty else 0.0,
        commission_rate=settings.commission_rate,
        slippage_rate=settings.slippage_rate,
    )
