from __future__ import annotations

from typing import Mapping


def summarize_run(signal_scores: Mapping[str, float], orders: list[dict[str, object]], rejected_orders: list[dict[str, object]] | None = None) -> dict[str, object]:
    """Monitoring summary with new risk-control observability."""
    rejected_orders = rejected_orders or []
    return {
        "signals_scored": len(signal_scores),
        "orders_generated": len(orders),
        "risk_rejections": len(rejected_orders),
        "max_abs_signal": max((abs(v) for v in signal_scores.values()), default=0.0),
    }
