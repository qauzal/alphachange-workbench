from pathlib import Path

import pandas as pd

from imbalance_signal import generate_imbalance_signal
from market_data_loader import load_lobster_level1
from src.config_loader import load_yaml
from src.order_generator import generate_orders
from src.portfolio import Portfolio
from src.risk_checks import validate_order

ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = ROOT.parent
ORDERBOOK = REPO_ROOT / "data" / "lobster" / "AAPL_2012-06-21_34200000_57600000_orderbook_10.csv"
MESSAGE = REPO_ROOT / "data" / "lobster" / "AAPL_2012-06-21_34200000_57600000_message_10.csv"


def _lobster_signal_data():
    market_data = load_lobster_level1(ORDERBOOK, MESSAGE)
    return generate_imbalance_signal(market_data, threshold=0.20)


def test_lobster_imbalance_signal_returns_buy_sell_and_hold():
    signal_data = _lobster_signal_data()
    assert {"ask_price_1", "bid_price_1", "order_book_imbalance", "signal"}.issubset(signal_data.columns)
    assert {-1, 0, 1}.issubset(set(signal_data["signal"]))


def test_post_trade_single_name_exposure_blocks_order():
    limits = load_yaml(ROOT / "config" / "risk_limits.yaml")
    portfolio = Portfolio(positions={"AAPL": 100}, prices={"AAPL": 585.0})
    order = {"ticker": "AAPL", "side": "BUY", "shares": 1, "notional": 585.0}
    ok, reason = validate_order(order, portfolio, limits)
    assert ok is False
    assert "exposure" in reason


def test_post_trade_sector_exposure_blocks_order_when_single_name_allows_it():
    security_master = pd.DataFrame(
        [
            {"ticker": "AAPL", "sector": "Technology"},
            {"ticker": "MSFT", "sector": "Technology"},
            {"ticker": "JPM", "sector": "Financials"},
            {"ticker": "XOM", "sector": "Energy"},
            {"ticker": "PFE", "sector": "Healthcare"},
        ]
    )
    portfolio = Portfolio(
        positions={"AAPL": 5, "MSFT": 5, "JPM": 1000, "XOM": 1000, "PFE": 1000},
        prices={"AAPL": 170, "MSFT": 320, "JPM": 145, "XOM": 105, "PFE": 40},
    )
    custom_limits = {
        "max_order_notional": 100000,
        "max_single_name_exposure": 0.20,
        "max_sector_exposure": 0.08,
        "post_trade_exposure_check": True,
    }
    order = {"ticker": "AAPL", "side": "BUY", "shares": 300, "notional": 300 * 170}
    ok, reason = validate_order(order, portfolio, custom_limits, security_master=security_master)
    assert ok is False
    assert "Technology exposure" in reason


def test_order_generation_runs_from_lobster_signal():
    limits = load_yaml(ROOT / "config" / "risk_limits.yaml")
    signal_data = _lobster_signal_data()
    latest = signal_data.iloc[-1]
    portfolio = Portfolio(positions={"AAPL": 10}, prices={"AAPL": float(latest["mid_price"])})
    orders = generate_orders({"AAPL": float(latest["signal"])}, portfolio, limits)
    assert isinstance(orders, list)
