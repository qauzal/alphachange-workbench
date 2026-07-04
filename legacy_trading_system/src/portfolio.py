from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Mapping

import pandas as pd


@dataclass
class Portfolio:
    """Small legacy-ish portfolio object used by the demo.

    In a real trading stack this would likely sit behind several services and
    feed both pre-trade risk and post-trade PnL. Here we keep it small so the
    demo is understandable.
    """

    positions: Dict[str, float]
    prices: Dict[str, float]

    @classmethod
    def from_frames(cls, positions: pd.DataFrame, prices: pd.DataFrame) -> "Portfolio":
        latest_prices = prices.sort_values("date").groupby("ticker").tail(1)
        price_map = dict(zip(latest_prices["ticker"], latest_prices["close"]))
        pos_map = dict(zip(positions["ticker"], positions["shares"]))
        return cls(positions=pos_map, prices=price_map)

    def nav(self) -> float:
        return sum(self.positions.get(t, 0.0) * self.prices.get(t, 0.0) for t in self.positions)

    def position_value(self, ticker: str) -> float:
        return self.positions.get(ticker, 0.0) * self.prices.get(ticker, 0.0)

    def exposure_by_ticker(self) -> Dict[str, float]:
        nav = self.nav()
        if nav <= 0:
            return {ticker: 0.0 for ticker in self.positions}
        return {ticker: self.position_value(ticker) / nav for ticker in self.positions}

    def exposure_by_sector(self, security_master: pd.DataFrame) -> Dict[str, float]:
        # Legacy implementation is deliberately simple and assumes the security
        # master has clean ticker -> sector mapping.
        ticker_to_sector = dict(zip(security_master["ticker"], security_master["sector"]))
        sector_values: Dict[str, float] = {}
        for ticker in self.positions:
            sector = ticker_to_sector.get(ticker, "UNKNOWN")
            sector_values[sector] = sector_values.get(sector, 0.0) + self.position_value(ticker)
        nav = self.nav()
        if nav <= 0:
            return {sector: 0.0 for sector in sector_values}
        return {sector: value / nav for sector, value in sector_values.items()}

    def with_order(self, order: Mapping[str, object]) -> "Portfolio":
        ticker = str(order["ticker"])
        side = str(order.get("side", "BUY")).upper()
        shares = float(order.get("shares", 0.0))
        updated = dict(self.positions)
        signed_shares = shares if side == "BUY" else -shares
        updated[ticker] = updated.get(ticker, 0.0) + signed_shares
        return Portfolio(positions=updated, prices=dict(self.prices))
