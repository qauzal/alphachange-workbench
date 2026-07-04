from __future__ import annotations

from typing import Mapping


def summarize_run(signal_scores: Mapping[str, float], orders: list[dict[str, object]]) -> dict[str, object]:
    """Legacy monitoring summary."""
    return {
        "signals_scored": len(signal_scores),
        "orders_generated": len(orders),
        "max_abs_signal": max((abs(v) for v in signal_scores.values()), default=0.0),
    }
