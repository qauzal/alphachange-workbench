from __future__ import annotations

from typing import Iterable, Mapping

from .portfolio import Portfolio
from .risk_checks import validate_order


def generate_orders(
    signal_scores: Mapping[str, float],
    portfolio: Portfolio,
    limits: Mapping[str, float],
    target_notional: float = 50_000,
) -> list[dict[str, object]]:
    """Turn signal scores into mock orders.

    Legacy behavior: positive score -> buy, negative score -> sell. Risk is
    checked before the order is released to the execution gateway.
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
            "reason": f"signal_score={score:.4f}",
        }
        ok, reason = validate_order(order, portfolio, limits)
        if ok:
            orders.append(order)
        else:
            # Legacy monitoring is weak; rejected reason is only returned here.
            order["rejected_reason"] = reason
    return orders
