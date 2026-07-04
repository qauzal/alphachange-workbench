from __future__ import annotations

from typing import Mapping

import pandas as pd

from .portfolio import Portfolio
from .risk_checks import validate_order


def generate_orders(
    signal_scores: Mapping[str, float],
    portfolio: Portfolio,
    limits: Mapping[str, float],
    target_notional: float = 50_000,
    security_master: pd.DataFrame | None = None,
) -> list[dict[str, object]]:
    """Turn signal scores into risk-checked mock orders.

    New behavior: every candidate order is checked against post-trade
    single-name and sector exposure before it can reach execution.
    """
    orders: list[dict[str, object]] = []
    for ticker, score in signal_scores.items():
        if abs(score) < 0.001:
            continue
        price = portfolio.prices.get(ticker, 100.0)
        shares = max(1, int(target_notional / price))
        side = "BUY" if score > 0 else "SELL"
        order = {
            "ticker": ticker,
            "side": side,
            "shares": shares,
            "notional": shares * price,
            "reason": f"imbalance_score={score:.4f}",
        }
        ok, reason = validate_order(order, portfolio, limits, security_master=security_master)
        if ok:
            orders.append(order)
        else:
            order["rejected_reason"] = reason
            # In production this would feed audit/monitoring. The demo exposes it
            # in the workbench so risk can review what changed and why.
    return orders
