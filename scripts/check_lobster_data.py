import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from proposed_changes.market_data_loader import load_lobster_level1
from proposed_changes.imbalance_signal import generate_imbalance_signal


ORDERBOOK = (
    "data/lobster/"
    "AAPL_2012-06-21_34200000_57600000_orderbook_10.csv"
)

MESSAGE = (
    "data/lobster/"
    "AAPL_2012-06-21_34200000_57600000_message_10.csv"
)


def main() -> None:
    market_data = load_lobster_level1(
        orderbook_path=ORDERBOOK,
        message_path=MESSAGE,
    )

    signal_data = generate_imbalance_signal(market_data, threshold=0.20)

    print(signal_data.head())
    print()
    print("Rows loaded:", len(signal_data))
    print("Signal counts:")
    print(signal_data["signal"].value_counts())


if __name__ == "__main__":
    main()
