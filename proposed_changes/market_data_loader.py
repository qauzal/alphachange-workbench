from pathlib import Path

import pandas as pd


def load_lobster_level1(
    orderbook_path: str | Path,
    message_path: str | Path | None = None,
) -> pd.DataFrame:
    """
    Load LOBSTER orderbook data and return level-1 market data.

    LOBSTER orderbook columns are repeated as:
    ask_price_1, ask_size_1, bid_price_1, bid_size_1, ...

    Prices are stored as integers and divided by 10,000.
    """

    orderbook_path = Path(orderbook_path)
    orderbook = pd.read_csv(orderbook_path, header=None)

    if orderbook.shape[1] < 4:
        raise ValueError("Orderbook file must contain at least 4 columns.")

    columns = [
        "ask_price_1",
        "ask_size_1",
        "bid_price_1",
        "bid_size_1",
    ]

    extra_columns = [
        f"unused_{i}" for i in range(orderbook.shape[1] - len(columns))
    ]

    orderbook.columns = columns + extra_columns

    data = orderbook[
        ["ask_price_1", "ask_size_1", "bid_price_1", "bid_size_1"]
    ].copy()

    data["ask_price_1"] = data["ask_price_1"] / 10000
    data["bid_price_1"] = data["bid_price_1"] / 10000

    if message_path is not None:
        message = pd.read_csv(message_path, header=None)

        message.columns = [
            "time",
            "event_type",
            "order_id",
            "size",
            "price",
            "direction",
        ]

        data["time"] = message["time"]
        data["event_type"] = message["event_type"]

    data["mid_price"] = (
        data["ask_price_1"] + data["bid_price_1"]
    ) / 2

    data["spread"] = data["ask_price_1"] - data["bid_price_1"]

    denominator = data["bid_size_1"] + data["ask_size_1"]

    data["order_book_imbalance"] = (
        data["bid_size_1"] - data["ask_size_1"]
    ) / denominator.replace(0, pd.NA)

    return data.dropna()
