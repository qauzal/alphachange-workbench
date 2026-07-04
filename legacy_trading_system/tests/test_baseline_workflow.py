from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config_loader import load_yaml
from src.portfolio import Portfolio
from src.order_generator import generate_orders
from src.risk_checks import validate_order


def test_baseline_order_generation_runs_with_external_scores():
    limits = load_yaml(ROOT / "config" / "risk_limits.yaml")
    portfolio = Portfolio(positions={"AAPL": 10}, prices={"AAPL": 585.0})
    scores = {"AAPL": 1.0}
    orders = generate_orders(scores, portfolio, limits)
    assert isinstance(orders, list)


def test_blocks_order_notional_limit():
    portfolio = Portfolio(positions={"AAPL": 10}, prices={"AAPL": 585.0})
    ok, reason = validate_order({"ticker": "AAPL", "side": "BUY", "shares": 100000, "notional": 9999999}, portfolio, {"max_order_notional": 100000})
    assert ok is False
    assert "exceeds" in reason
