import pandas as pd


def generate_imbalance_signal(
    market_data: pd.DataFrame,
    threshold: float = 0.20,
) -> pd.DataFrame:
    """
    Generate a level-1 order book imbalance signal.

    BUY when bid-side depth is much larger than ask-side depth.
    SELL when ask-side depth is much larger than bid-side depth.
    HOLD otherwise.
    """

    data = market_data.copy()

    data["signal"] = 0
    data.loc[data["order_book_imbalance"] > threshold, "signal"] = 1
    data.loc[data["order_book_imbalance"] < -threshold, "signal"] = -1

    return data
