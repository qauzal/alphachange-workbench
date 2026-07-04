# 90-second Demo Flow

## 0-15 Seconds: Problem

"In quant trading, alpha has a shelf life. Researchers can find new signals quickly, but productionising them means changing legacy trading systems across data, risk, execution, monitoring, and tests. That change process can take days or weeks."

## 15-30 Seconds: Ticket And Real Data

Paste or show the demo ticket:

> Productionise a new level-1 order book imbalance signal using public LOBSTER sample data. The signal should buy when bid-side depth exceeds ask-side depth by more than 20%, sell when ask-side depth exceeds bid-side depth by more than 20%, and hold otherwise. Update order generation, add pre-trade risk checks, and generate regression tests.

In the first tab, show the LOBSTER preview:

- AAPL orderbook/message file names,
- rows loaded,
- BUY / SELL / HOLD counts,
- bid/ask/mid/spread/imbalance sample rows,
- mid-price and imbalance charts.

## 30-50 Seconds: Impact Map

Click `Analyze ticket`, then show the impacted files and dependency graph:

- LOBSTER market data loader,
- imbalance signal,
- order generator,
- risk checks,
- portfolio state,
- risk config,
- strategy config,
- monitoring,
- regression tests.

## 50-70 Seconds: Human-Controlled Patch

Approve the impact map, then show the patch plan and PR-style diffs. Emphasize:

- the user approves the impact map,
- the agent is constrained to the approved write scope,
- the user can approve or reject the patch,
- changes are applied only to the sandbox workspace.

## 70-85 Seconds: Tests And Audit

Apply the approved patch to `.workdir`, run tests, show the passing result, and open the audit log tab.

## 85-90 Seconds: Close

"We are not generating alpha. We are reducing the time it takes to safely productionise alpha inside legacy systems."
