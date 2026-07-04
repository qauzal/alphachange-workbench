# AlphaChange Workbench

AlphaChange Workbench is a Conduct-track hackathon prototype for helping quant, risk, and platform teams move research ideas into legacy trading systems faster without removing human control.

The demo takes a production ticket for a real level-1 order-book imbalance signal using public LOBSTER AAPL sample data, maps the files that would be affected, shows a dependency graph, proposes a PR-style patch, requires explicit approval, applies the patch only to a sandbox workdir, runs regression tests, and records an audit trail.

It is not an autonomous trading bot. It does not trade, deploy, or edit production code. It is a controlled change workbench for safely productionising alpha inside legacy infrastructure.

## Demo Wow Moment

Paste one production ticket:

```text
Productionise a new level-1 order book imbalance signal using public LOBSTER sample data. The signal should buy when bid-side depth exceeds ask-side depth by more than 20%, sell when ask-side depth exceeds bid-side depth by more than 20%, and hold otherwise. Update order generation, add pre-trade risk checks, and generate regression tests.
```

AlphaChange then shows:

- real LOBSTER rows loaded from AAPL orderbook/message files,
- BUY / SELL / HOLD counts from the imbalance signal,
- bid/ask/mid/spread/imbalance sample rows,
- impacted files and dependency graph,
- constrained write scope,
- PR-style diffs for the proposed change,
- human approval gates,
- tests passing,
- audit log entries for every major step.

## Why This Fits Conduct

Conduct asks for AI that helps legacy enterprise systems move faster while preserving trust and control. This project targets a slow, high-value enterprise workflow: turning a quant research idea or risk-control request into safe changes across legacy trading infrastructure.

In a real firm, a single signal change can touch market data ingestion, signal logic, order generation, pre-trade risk, configs, monitoring, tests, and release controls. The bottleneck is not just writing code; it is understanding blast radius, proving safety, and leaving evidence for reviewers.

AlphaChange keeps the human in control through:

- explicit impact map before file changes,
- visible dependency graph,
- approved write scope,
- approve/reject gates,
- PR-style diff preview,
- sandbox-only patch application,
- regression tests,
- JSONL audit log.

## What The Demo Uses

The demo now uses real public LOBSTER sample data:

```text
data/lobster/
  AAPL_2012-06-21_34200000_57600000_message_10.csv
  AAPL_2012-06-21_34200000_57600000_orderbook_10.csv
```

The proposed patch adds:

- `market_data_loader.py`: loads LOBSTER orderbook/message data and derives level-1 market data,
- `imbalance_signal.py`: creates BUY / SELL / HOLD signals from bid/ask depth imbalance,
- risk-check updates for post-trade single-name and sector exposure,
- order-generation wiring,
- monitoring updates,
- regression tests.

The LOBSTER files are included so the demo runs immediately after cloning. They are large sample files, so the repository clone is intentionally heavier than a code-only demo.

## Quickstart

### 1. Clone The Repo

```bash
git clone <repo-url>
cd alphachange-workbench
```

### 2. Create A Python Environment

On macOS/Linux:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. Run The Streamlit Demo

```bash
streamlit run workbench/app.py
```

Then open:

```text
http://localhost:8501
```

## Recommended Demo Flow

1. Open the Streamlit app.
2. In tab 1, show the production ticket and the LOBSTER preview:
   rows loaded, BUY / SELL / HOLD counts, bid/ask sample, mid-price chart, imbalance chart.
3. Click `Analyze ticket`.
4. In tab 2, show the impact map and dependency graph.
5. Click `Approve impact map`.
6. In tab 3, show the patch plan and PR-style diffs.
7. Click `Approve patch`.
8. In tab 4, apply the approved patch and run tests.
9. In tab 5, show the audit log.

The line to emphasize:

```text
We are not generating alpha. We are reducing the time it takes to safely productionise alpha inside legacy systems.
```

## CLI Demo

For a deterministic terminal-only run:

```bash
python workbench/cli_demo.py
```

Expected result:

```text
Applied: market_data_loader.py, imbalance_signal.py, src/order_generator.py, ...
6 passed
```

## Data Smoke Test

To verify the LOBSTER data loader and imbalance signal directly:

```bash
python scripts/check_lobster_data.py
```

Expected output includes:

```text
Rows loaded: 400391
Signal counts:
 1    ...
-1    ...
 0    ...
```

## Test Commands

Run baseline tests before applying the proposed patch:

```bash
python -m pytest legacy_trading_system -q
```

Run the full controlled patch workflow and tests:

```bash
python workbench/cli_demo.py
```

## Repository Structure

```text
data/lobster/              Real LOBSTER AAPL sample files used by the demo
legacy_trading_system/     Baseline legacy-style trading system
proposed_changes/          Human-reviewable proposed patch files
scripts/                   Utility scripts for checking LOBSTER data
workbench/                 Streamlit app and deterministic demo engine
docs/                      Architecture, scale story, pitch script, demo flow
deck/                      Pitch deck artifact
assets/                    Supporting images
```

## How The Workbench Is Controlled

The workbench has deliberately narrow permissions:

- it starts from a baseline legacy system,
- it analyzes a ticket and shows impacted files,
- it cannot apply proposed changes until the user approves,
- it applies changes only to `.workdir/legacy_trading_system`,
- it copies only files inside the approved write scope,
- it runs tests in the sandbox workspace,
- it records actions in `.workdir/audit_log.jsonl`.

The source baseline and `proposed_changes/` remain visible for review.

## Current Prototype Limits

This is a hackathon MVP. The current engine is deterministic so the demo is reliable. A production version would add:

- GitHub/GitLab PR creation instead of local file copying,
- codebase indexing with AST/tree-sitter,
- repo-scale dependency graphs,
- retrieval over code, configs, schemas, and tests,
- CI-based test selection,
- policy-based write restrictions,
- reviewer workflows for quant dev and risk owners,
- durable audit storage.

## Submission Assets

- Code and app: this repository
- Pitch deck: `deck/alphachange_3min_pitch_deck.pptx`
- Demo flow: `docs/demo_flow.md`
- Architecture: `docs/architecture.md`
- Scale story: `docs/scale_story.md`
- 3-minute script: `docs/pitch_script_3min.md`

## Troubleshooting

If imports fail when running tests, run commands from the repository root.

If Streamlit starts but the browser does not open automatically, visit:

```text
http://localhost:8501
```

If the app has stale state, use `Reset demo workspace` in the sidebar.

If `.workdir/` exists from an old run, it is safe to delete. The workbench recreates it.
