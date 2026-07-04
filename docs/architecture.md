# Architecture

## MVP components

```text
Production ticket
      ↓
Ticket parser / impact analyzer
      ↓
Code search + dependency graph
      ↓
Patch planner
      ↓
PR-style diff preview
      ↓
Human approvals
      ↓
Apply to sandbox branch/workdir
      ↓
Test runner
      ↓
Audit log
```

## Demo implementation

- `workbench/app.py`: Streamlit UI
- `workbench/engine.py`: deterministic analysis, diff, patch, test, audit logic
- `legacy_trading_system/`: realistic stand-in for a trading stack
- `proposed_changes/`: approved-change candidates shown as diffs

## Control boundaries

- The agent cannot edit files until the impact map is approved.
- The write scope is explicit and visible.
- Patches are shown before application.
- Changes apply only to `.workdir`, not the source repo.
- Tests must run before the change is considered ready.
- Every major step is written to an audit log.
