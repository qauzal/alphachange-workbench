from pathlib import Path
from typing import Any
import yaml


def load_yaml(path: str | Path) -> dict[str, Any]:
    """Load a YAML config file.

    Legacy note: this helper intentionally does not validate schemas. In the
    demo, AlphaChange flags that risk config changes should be tested.
    """
    path = Path(path)
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}
