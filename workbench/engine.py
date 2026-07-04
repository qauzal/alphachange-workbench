from __future__ import annotations

import difflib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parents[1]
LEGACY_ROOT = ROOT / "legacy_trading_system"
PROPOSED_ROOT = ROOT / "proposed_changes"
LOBSTER_DATA_ROOT = ROOT / "data" / "lobster"
LOBSTER_ORDERBOOK = LOBSTER_DATA_ROOT / "AAPL_2012-06-21_34200000_57600000_orderbook_10.csv"
LOBSTER_MESSAGE = LOBSTER_DATA_ROOT / "AAPL_2012-06-21_34200000_57600000_message_10.csv"
WORKDIR = ROOT / ".workdir"
WORKSPACE_ROOT = WORKDIR / "legacy_trading_system"
WORKSPACE_DATA_ROOT = WORKDIR / "data" / "lobster"
AUDIT_LOG = WORKDIR / "audit_log.jsonl"

DEFAULT_TICKET = """Productionise a new level-1 order book imbalance signal using public LOBSTER sample data. The signal should buy when bid-side depth exceeds ask-side depth by more than 20%, sell when ask-side depth exceeds bid-side depth by more than 20%, and hold otherwise. Update order generation, add pre-trade risk checks, and generate regression tests."""

IMPACT_RULES = [
    ("market_data_loader.py", "LOBSTER orderbook and message files must be converted into level-1 market data."),
    ("imbalance_signal.py", "New research feature generates buy/sell/hold signals from bid/ask depth imbalance."),
    ("src/order_generator.py", "Orders are created from signal scores; imbalance signals and risk checks must be wired before execution."),
    ("src/risk_checks.py", "Pre-trade controls must enforce post-trade single-name and sector exposure."),
    ("src/portfolio.py", "Portfolio state is needed to calculate post-trade exposures."),
    ("config/risk_limits.yaml", "Risk limits need new thresholds and a post-trade exposure flag."),
    ("config/strategy_config.yaml", "Strategy config must point to the order-book imbalance model and required controls."),
    ("src/monitoring.py", "Monitoring should surface risk rejections and imbalance signal changes."),
    ("tests/test_new_signal_and_risk.py", "Regression tests prove the change is safe."),
]

DEPENDENCY_EDGES = [
    ("Research ticket", "market_data_loader.py"),
    ("market_data_loader.py", "imbalance_signal.py"),
    ("imbalance_signal.py", "order_generator.py"),
    ("order_generator.py", "risk_checks.py"),
    ("risk_checks.py", "portfolio.py"),
    ("risk_checks.py", "sector mapping"),
    ("risk_limits.yaml", "risk_checks.py"),
    ("order_generator.py", "execution_gateway.py"),
    ("order_generator.py", "monitoring.py"),
    ("tests", "imbalance_signal.py"),
    ("tests", "risk_checks.py"),
]

APPROVED_WRITE_SCOPE = [
    "market_data_loader.py",
    "imbalance_signal.py",
    "src/order_generator.py",
    "src/risk_checks.py",
    "src/monitoring.py",
    "config/risk_limits.yaml",
    "config/strategy_config.yaml",
    "tests/test_new_signal_and_risk.py",
]


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def audit(event: str, detail: dict | None = None) -> None:
    WORKDIR.mkdir(exist_ok=True)
    with AUDIT_LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"timestamp": now_iso(), "event": event, "detail": detail or {}}, sort_keys=True) + "\n")


def read_audit() -> list[dict]:
    if not AUDIT_LOG.exists():
        return []
    return [json.loads(line) for line in AUDIT_LOG.read_text(encoding="utf-8").splitlines() if line.strip()]


def reset_workspace() -> Path:
    if WORKDIR.exists():
        shutil.rmtree(WORKDIR)
    WORKDIR.mkdir(parents=True, exist_ok=True)
    shutil.copytree(LEGACY_ROOT, WORKSPACE_ROOT)
    if LOBSTER_DATA_ROOT.exists():
        shutil.copytree(LOBSTER_DATA_ROOT, WORKSPACE_DATA_ROOT)
    audit("workspace_reset", {"workspace": str(WORKSPACE_ROOT)})
    return WORKSPACE_ROOT


def ensure_workspace() -> Path:
    if not WORKSPACE_ROOT.exists():
        reset_workspace()
    return WORKSPACE_ROOT


def grep_hits(relative_path: str, keywords: Iterable[str]) -> list[dict[str, object]]:
    path = LEGACY_ROOT / relative_path
    if not path.exists():
        return []
    text = path.read_text(encoding="utf-8", errors="ignore").splitlines()
    hits = []
    for i, line in enumerate(text, start=1):
        lowered = line.lower()
        if any(k.lower() in lowered for k in keywords):
            hits.append({"line": i, "text": line.strip()[:120]})
    return hits[:5]


def analyze_ticket(ticket: str) -> dict[str, object]:
    keywords = ["signal", "order", "risk", "exposure", "sector", "portfolio", "limit", "monitor", "test", "lobster", "imbalance", "orderbook", "depth"]
    impacted = []
    for rel, reason in IMPACT_RULES:
        hit_words = grep_hits(rel, keywords) if not rel.startswith("tests/") else []
        impacted.append({"file": rel, "reason": reason, "evidence": hit_words})
    result = {"ticket": ticket, "impacted_files": impacted, "dependency_edges": DEPENDENCY_EDGES, "write_scope": APPROVED_WRITE_SCOPE}
    audit("impact_analysis_generated", {"impacted_file_count": len(impacted)})
    return result


def dependency_graph_dot() -> str:
    lines = ["digraph G {", "  rankdir=LR;", "  node [shape=box, style=rounded];"]
    for src, dst in DEPENDENCY_EDGES:
        safe_src = src.replace('"', "'")
        safe_dst = dst.replace('"', "'")
        lines.append(f'  "{safe_src}" -> "{safe_dst}";')
    lines.append("}")
    return "\n".join(lines)


def _read(path: Path) -> list[str]:
    if not path.exists():
        return []
    return path.read_text(encoding="utf-8", errors="ignore").splitlines(keepends=True)


def diff_for(relative_path: str) -> str:
    old_path = LEGACY_ROOT / relative_path
    new_path = PROPOSED_ROOT / relative_path
    if not new_path.exists():
        return ""
    old_lines = _read(old_path)
    new_lines = _read(new_path)
    return "".join(
        difflib.unified_diff(
            old_lines,
            new_lines,
            fromfile=f"legacy/{relative_path}",
            tofile=f"proposed/{relative_path}",
            lineterm="",
        )
    )


def proposed_diffs() -> dict[str, str]:
    diffs = {rel: diff_for(rel) for rel in APPROVED_WRITE_SCOPE}
    audit("patch_preview_generated", {"files": list(diffs)})
    return diffs


def _load_proposed_module(module_name: str, relative_path: str):
    path = PROPOSED_ROOT / relative_path
    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load proposed module from {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def lobster_signal_preview(max_chart_rows: int = 800) -> dict[str, object]:
    loader = _load_proposed_module("proposed_market_data_loader", "market_data_loader.py")
    signal = _load_proposed_module("proposed_imbalance_signal", "imbalance_signal.py")

    market_data = loader.load_lobster_level1(
        orderbook_path=LOBSTER_ORDERBOOK,
        message_path=LOBSTER_MESSAGE,
    )
    signal_data = signal.generate_imbalance_signal(market_data, threshold=0.20)
    signal_labels = signal_data["signal"].map({1: "BUY", 0: "HOLD", -1: "SELL"})
    counts = signal_labels.value_counts().reindex(["BUY", "SELL", "HOLD"], fill_value=0)
    chart_step = max(1, len(signal_data) // max_chart_rows)
    chart_data = signal_data.iloc[::chart_step][
        ["time", "mid_price", "order_book_imbalance", "signal"]
    ].copy()
    sample = signal_data[
        [
            "time",
            "ask_price_1",
            "ask_size_1",
            "bid_price_1",
            "bid_size_1",
            "mid_price",
            "spread",
            "order_book_imbalance",
            "signal",
        ]
    ].head(10)
    return {
        "orderbook_file": str(LOBSTER_ORDERBOOK.relative_to(ROOT)),
        "message_file": str(LOBSTER_MESSAGE.relative_to(ROOT)),
        "rows_loaded": len(signal_data),
        "counts": counts,
        "sample": sample,
        "chart_data": chart_data,
    }


def patch_plan() -> list[dict[str, str]]:
    return [
        {"step": "1", "file": "market_data_loader.py", "change": "Load LOBSTER message/orderbook files and derive level-1 market data."},
        {"step": "2", "file": "imbalance_signal.py", "change": "Generate buy/sell/hold signals from bid/ask depth imbalance."},
        {"step": "3", "file": "src/order_generator.py", "change": "Turn imbalance scores into buy/sell orders before execution."},
        {"step": "4", "file": "src/risk_checks.py", "change": "Add deterministic post-trade single-name and sector exposure controls."},
        {"step": "5", "file": "config/*.yaml", "change": "Update risk limits and strategy config."},
        {"step": "6", "file": "tests/test_new_signal_and_risk.py", "change": "Add regression tests for imbalance signal output, single-name breach, sector breach, and order generation."},
        {"step": "7", "file": "src/monitoring.py", "change": "Expose risk rejections in monitoring summary."},
    ]


def apply_proposed_changes() -> list[str]:
    ensure_workspace()
    applied = []
    for rel in APPROVED_WRITE_SCOPE:
        src = PROPOSED_ROOT / rel
        dst = WORKSPACE_ROOT / rel
        if not src.exists():
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        applied.append(rel)
    audit("approved_patch_applied", {"files": applied})
    return applied


def run_tests() -> dict[str, object]:
    ensure_workspace()
    env = os.environ.copy()
    env["PYTHONPATH"] = str(WORKSPACE_ROOT)
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "-q"],
        cwd=WORKSPACE_ROOT,
        env=env,
        capture_output=True,
        text=True,
        timeout=45,
    )
    result = {"returncode": proc.returncode, "stdout": proc.stdout, "stderr": proc.stderr}
    audit("tests_run", {"returncode": proc.returncode})
    return result


def run_cli_demo() -> None:
    reset_workspace()
    print("Ticket:\n", DEFAULT_TICKET)
    analysis = analyze_ticket(DEFAULT_TICKET)
    print("\nImpacted files:")
    for item in analysis["impacted_files"]:
        print(f"- {item['file']}: {item['reason']}")
    print("\nApproved write scope:")
    for file in APPROVED_WRITE_SCOPE:
        print(f"- {file}")
    print("\nPatch plan:")
    for row in patch_plan():
        print(f"{row['step']}. {row['file']}: {row['change']}")
    print("\nApplying approved patch...")
    applied = apply_proposed_changes()
    print("Applied:", ", ".join(applied))
    print("\nRunning tests...")
    test_result = run_tests()
    print(test_result["stdout"])
    if test_result["returncode"] != 0:
        print(test_result["stderr"])
        raise SystemExit(test_result["returncode"])
    print("\nAudit log:", AUDIT_LOG)


if __name__ == "__main__":
    run_cli_demo()
