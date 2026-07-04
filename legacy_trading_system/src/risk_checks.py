from __future__ import annotations

from typing import Mapping, Tuple

from .portfolio import Portfolio


def validate_order(order: Mapping[str, object], portfolio: Portfolio, limits: Mapping[str, float]) -> Tuple[bool, str]:
    """Legacy pre-trade risk check.

    This old version blocks very large orders and checks current single-name
    exposure, but it does *not* check post-trade exposure or sector exposure.
    That gap is exactly what the demo ticket asks us to change.
    """
    max_order_notional = float(limits.get("max_order_notional", 1_000_000))
    notional = abs(float(order.get("notional", 0.0)))
    if notional > max_order_notional:
        return False, f"Order notional {notional:,.0f} exceeds max order limit {max_order_notional:,.0f}."

    ticker = str(order["ticker"])
    max_single_name = float(limits.get("max_single_name_exposure", 0.15))
    current_exposure = portfolio.exposure_by_ticker().get(ticker, 0.0)
    if current_exposure > max_single_name:
        return False, f"Current exposure to {ticker} is already above limit."

    return True, "OK"
