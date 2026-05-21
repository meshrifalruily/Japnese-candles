from __future__ import annotations

from dataclasses import dataclass

from saudi_stock_trader.config import settings


@dataclass
class RiskPlan:
    entry: float
    stop_loss: float
    target_1: float
    target_2: float | None
    risk_reward: float
    position_size: int


def build_risk_plan(
    price: float,
    support: float,
    resistance: float,
    atr: float,
    next_resistance: float | None = None,
    capital: float = settings.initial_capital,
) -> RiskPlan:
    entry = price
    atr_stop = price - (atr * settings.atr_stop_multiplier)
    support_stop = support * 0.995
    stop_loss = min(atr_stop, support_stop)
    per_share_risk = max(entry - stop_loss, 0.01)
    target_1 = resistance
    target_2 = next_resistance
    reward = max(target_1 - entry, 0.0)
    risk_reward = reward / per_share_risk if per_share_risk else 0.0
    risk_amount = capital * settings.risk_per_trade
    position_size = max(int(risk_amount / per_share_risk), 0)

    return RiskPlan(
        entry=round(entry, 2),
        stop_loss=round(stop_loss, 2),
        target_1=round(target_1, 2),
        target_2=round(target_2, 2) if target_2 else None,
        risk_reward=round(risk_reward, 2),
        position_size=position_size,
    )
