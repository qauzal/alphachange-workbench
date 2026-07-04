from __future__ import annotations


def send_orders(orders: list[dict[str, object]]) -> list[dict[str, object]]:
    """Mock execution gateway.

    In real life this would be latency-sensitive C++/Java/q infrastructure.
    This demo never sends real orders; it only records what would have happened.
    """
    return [{**order, "status": "ACCEPTED_FOR_DEMO"} for order in orders]
