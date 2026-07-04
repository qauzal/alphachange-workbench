from __future__ import annotations

from typing import Mapping, Tuple

import pandas as pd

from .portfolio import Portfolio


def validate_order(
    order: Mapping[str, object],
    portfolio: Portfolio,
    limits: Mapping[str, float],
    security_master: pd.DataFrame | None = None,
) -> Tuple[bool, str]:
    """Pre-trade risk check with post-trade exposure controls.

    Human-approved change from ticket:
    - block if post-trade single-name exposure exceeds 8%
    - block if post-trade sector exposure exceeds 25%
    - preserve old max-order-notional control
    """
    max_order_notional = float(limits.get("max_order_notional", 1_000_000))
    notional = abs(float(order.get("notional", 0.0)))
    if notional > max_order_notional:
        return False, f"Order notional {notional:,.0f} exceeds max order limit {max_order_notional:,.0f}."

    post_trade = portfolio.with_order(order)
    ticker = str(order["ticker"])

    max_single_name = float(limits.get("max_single_name_exposure", 0.08))
    post_trade_single = post_trade.exposure_by_ticker().get(ticker, 0.0)
    if post_trade_single > max_single_name:
        return False, f"Post-trade exposure to {ticker} would be {post_trade_single:.1%}, above {max_single_name:.1%}."

    max_sector = float(limits.get("max_sector_exposure", 0.25))
    if security_master is not None:
        ticker_to_sector = dict(zip(security_master["ticker"], security_master["sector"]))
        sector = ticker_to_sector.get(ticker, "UNKNOWN")
        sector_exposure = post_trade.exposure_by_sector(security_master).get(sector, 0.0)
        if sector_exposure > max_sector:
            return False, f"Post-trade {sector} exposure would be {sector_exposure:.1%}, above {max_sector:.1%}."

    return True, "OK"
