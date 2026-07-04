# 3-minute first-round pitch script

## 0:00-0:30 — Problem

We are building AlphaChange Workbench. In systematic trading, alpha has a shelf life. Research teams may discover a useful new signal, but getting that idea into production is slow because trading systems are legacy, interconnected, and risky to change.

## 0:30-1:00 — Current workflow

A researcher creates a production ticket. A quant developer then has to find affected data pipelines, signal code, pre-trade risk checks, order generation, monitoring, configs, and tests. This scoping and safe-change process can take days or weeks.

## 1:00-1:45 — Product

AlphaChange Workbench turns that production ticket into an impact map, dependency graph, controlled patch plan, PR-style diffs, tests, and an audit log. The agent does not trade or deploy. The user approves each step.

## 1:45-2:30 — Demo

Our demo request is: productionise a level-1 order-book imbalance signal using public LOBSTER AAPL sample data. The signal buys when bid-side depth exceeds ask-side depth by more than 20%, sells when ask-side depth exceeds bid-side depth by more than 20%, and holds otherwise. The workbench shows real LOBSTER rows and signal counts, identifies impacted files, explains why each matters, proposes changes, and runs regression tests.

## 2:30-3:00 — Conduct fit

Conduct is about making legacy systems move as quickly as the business changes. Our version is for quant and risk teams: accelerate safe changes to legacy trading infrastructure while preserving human control, auditability, and engineering confidence.

## Q&A line

We are not generating alpha. We are reducing the time it takes to safely productionise alpha inside legacy systems.
