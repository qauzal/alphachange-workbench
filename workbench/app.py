from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

THIS_DIR = Path(__file__).resolve().parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0, str(THIS_DIR))

import engine


@st.cache_data(show_spinner=False)
def load_lobster_preview() -> dict[str, object]:
    return engine.lobster_signal_preview()

st.set_page_config(page_title="AlphaChange Workbench", page_icon="📈", layout="wide")

st.title("AlphaChange Workbench")
st.caption("A human-controlled AI workbench for moving quant research changes into legacy trading systems faster and safer.")

with st.sidebar:
    st.header("Control model")
    st.success("Agent suggests. Human approves.")
    st.write("The demo agent cannot trade, deploy, or edit files until the user approves the plan and patch.")
    st.write("**Write scope:**")
    for file in engine.APPROVED_WRITE_SCOPE:
        st.code(file, language=None)
    if st.button("Reset demo workspace"):
        engine.reset_workspace()
        st.session_state.clear()
        st.rerun()

if "workspace_ready" not in st.session_state:
    engine.ensure_workspace()
    st.session_state.workspace_ready = True

if "ticket" not in st.session_state:
    st.session_state.ticket = engine.DEFAULT_TICKET

if "analysis" not in st.session_state:
    st.session_state.analysis = None

if "plan_approved" not in st.session_state:
    st.session_state.plan_approved = False

if "patch_approved" not in st.session_state:
    st.session_state.patch_approved = False

if "patch_applied" not in st.session_state:
    st.session_state.patch_applied = False

if "tests" not in st.session_state:
    st.session_state.tests = None

step1, step2, step3, step4, step5 = st.tabs(["1. Ticket", "2. Impact map", "3. Plan + diff", "4. Tests", "5. Audit log"])

with step1:
    st.subheader("Research idea becomes a production ticket")
    st.write("The quant researcher has an idea. The bottleneck is safely changing the production system around it.")
    ticket = st.text_area("Production ticket", value=st.session_state.ticket, height=140)
    col_a, col_b = st.columns([1, 3])
    with col_a:
        if st.button("Analyze ticket", type="primary"):
            st.session_state.ticket = ticket
            st.session_state.analysis = engine.analyze_ticket(ticket)
            st.success("Impact analysis generated.")
    with col_b:
        st.info("Demo ticket: LOBSTER level-1 order book imbalance signal + pre-trade single-name and sector exposure limits.")

    st.subheader("Real LOBSTER sample behind the change")
    try:
        preview = load_lobster_preview()
        st.caption(f"{preview['orderbook_file']} + {preview['message_file']}")

        counts = preview["counts"]
        metric_a, metric_b, metric_c, metric_d = st.columns(4)
        metric_a.metric("Rows loaded", f"{preview['rows_loaded']:,}")
        metric_b.metric("BUY", f"{int(counts['BUY']):,}")
        metric_c.metric("SELL", f"{int(counts['SELL']):,}")
        metric_d.metric("HOLD", f"{int(counts['HOLD']):,}")

        sample = preview["sample"].copy()
        sample["signal"] = sample["signal"].map({1: "BUY", 0: "HOLD", -1: "SELL"})
        st.dataframe(sample, use_container_width=True, hide_index=True)

        chart_data = preview["chart_data"].copy()
        chart_data["time"] = chart_data["time"].round(2)
        chart_col_a, chart_col_b = st.columns(2)
        with chart_col_a:
            st.write("Mid price")
            st.line_chart(chart_data.set_index("time")["mid_price"])
        with chart_col_b:
            st.write("Order book imbalance")
            st.line_chart(chart_data.set_index("time")["order_book_imbalance"])
    except Exception as exc:
        st.error(f"Could not load LOBSTER preview: {exc}")

with step2:
    st.subheader("Impact map and dependency chain")
    if not st.session_state.analysis:
        st.warning("Analyze the ticket first.")
    else:
        impacted = st.session_state.analysis["impacted_files"]
        table = pd.DataFrame([{"File": x["file"], "Why it matters": x["reason"]} for x in impacted])
        st.dataframe(table, use_container_width=True, hide_index=True)
        st.write("Dependency graph")
        st.graphviz_chart(engine.dependency_graph_dot())
        with st.expander("Evidence from code search"):
            for item in impacted:
                st.markdown(f"**{item['file']}**")
                evidence = item.get("evidence") or []
                if not evidence:
                    st.caption("New or test file; no existing evidence lines.")
                for hit in evidence:
                    st.code(f"line {hit['line']}: {hit['text']}", language=None)
        if st.button("Approve impact map"):
            st.session_state.plan_approved = True
            engine.audit("impact_map_approved", {"user": "demo_user"})
            st.success("Impact map approved. Agent is now allowed to produce a patch preview only within the approved write scope.")

with step3:
    st.subheader("Controlled plan and PR-style patch preview")
    if not st.session_state.plan_approved:
        st.warning("Approve the impact map first. The agent cannot propose file changes until then.")
    else:
        st.write("Patch plan")
        st.dataframe(pd.DataFrame(engine.patch_plan()), use_container_width=True, hide_index=True)
        diffs = engine.proposed_diffs()
        for rel, diff in diffs.items():
            with st.expander(rel, expanded=False):
                st.code(diff or "No diff generated.", language="diff")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Approve patch", type="primary"):
                st.session_state.patch_approved = True
                engine.audit("patch_approved", {"user": "demo_user"})
                st.success("Patch approved. It can now be applied to the demo workspace.")
        with col2:
            if st.button("Reject patch"):
                st.session_state.patch_approved = False
                engine.audit("patch_rejected", {"user": "demo_user"})
                st.error("Patch rejected. In a real workflow, the user would adjust instructions or remove files from scope.")

with step4:
    st.subheader("Apply only after approval, then run regression tests")
    if not st.session_state.patch_approved:
        st.warning("Approve the patch before applying it.")
    else:
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Apply approved patch"):
                files = engine.apply_proposed_changes()
                st.session_state.patch_applied = True
                st.success(f"Applied {len(files)} approved file changes to the demo workspace.")
        with col2:
            if st.button("Run tests"):
                st.session_state.tests = engine.run_tests()
        if st.session_state.tests:
            result = st.session_state.tests
            if result["returncode"] == 0:
                st.success("Tests passed.")
            else:
                st.error("Tests failed.")
            st.code(result["stdout"] + "\n" + result["stderr"], language="bash")

with step5:
    st.subheader("Audit trail")
    st.write("Every major decision is recorded: analysis, approvals, patch application, and tests.")
    rows = engine.read_audit()
    if rows:
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    else:
        st.info("No audit events yet.")

st.divider()
st.markdown("""
**Demo claim:** this is not an autonomous trading agent. It is a controlled change workbench for legacy trading infrastructure. The user sees every step, approves each change, and gets tests plus an audit trail before anything moves toward production.
""")
