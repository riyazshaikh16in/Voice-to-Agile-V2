"""
Pipeline Page — Execute pipeline and show progress.

Owner: Dhayananth (Team 2)
Version: 1.0.0
"""

import sys, os
_PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import streamlit as st


STAGE_LABELS = {
    "initialized": ("🔵", "Initialized"),
    "intake": ("🟡", "Agent 1: Extracting Problem Brief..."),
    "rag_retrieval": ("🟡", "Agent 2: Retrieving Knowledge Base Context..."),
    "elicitation": ("🟡", "Agent 3: Generating Clarification Questions..."),
    "waiting_gate_1": ("🟠", "Gate 1: Review Clarification Questions"),
    "skeleton": ("🟡", "Agent 4: Generating Backlog Skeleton..."),
    "waiting_gate_2": ("🟠", "Gate 2: Review Backlog Skeleton"),
    "expansion": ("🟡", "Agent 5: Expanding Stories with AC & Tests..."),
    "waiting_gate_3": ("🟠", "Gate 3: Review Expanded Stories"),
    "compliance": ("🟡", "Agent 6: Mapping Compliance Controls..."),
    "dependencies": ("🟡", "Agent 7: Building Dependency Graph..."),
    "completed": ("🟢", "Pipeline Complete!"),
}

STAGE_ORDER = list(STAGE_LABELS.keys())


def render_pipeline_page():
    st.header("⚙️ Pipeline Execution")

    runner = st.session_state.get("pipeline_runner")
    if not runner:
        st.warning("No pipeline initialized. Go to Input page first.")
        if st.button("← Go to Input"):
            st.session_state.current_page = "input"
            st.rerun()
        return

    state = runner.get_state()
    current_stage = state.get("current_stage", "initialized") if state else "initialized"

    # ============== PROGRESS BAR ==============
    try:
        stage_idx = STAGE_ORDER.index(current_stage)
        progress = stage_idx / (len(STAGE_ORDER) - 1)
    except ValueError:
        progress = 0

    st.progress(progress)

    # ============== STAGE TIMELINE ==============
    for stage_key, (icon, label) in STAGE_LABELS.items():
        try:
            idx = STAGE_ORDER.index(stage_key)
            current_idx = STAGE_ORDER.index(current_stage)
        except ValueError:
            continue

        if idx < current_idx:
            st.markdown(f"✅ ~~{label}~~")
        elif idx == current_idx:
            st.markdown(f"**{icon} {label}**")
        else:
            st.markdown(f"⬜ {label}")

    st.divider()

    # ============== ACTION BUTTONS ==============
    # Detect if we're at a gate — either via interrupt_before (stage is the
    # agent that just completed) or via the gate node (stage is waiting_gate_N)
    is_waiting = current_stage.startswith("waiting_gate_")
    is_at_interrupt_gate = (
        (current_stage == "elicitation" and state.get("clarification_questions"))
        or (current_stage == "skeleton" and state.get("backlog_skeleton"))
        or (current_stage == "expansion" and state.get("expanded_stories"))
    )

    if is_waiting or is_at_interrupt_gate:
        if is_waiting:
            gate_num = current_stage.split("_")[-1]
        elif current_stage == "elicitation":
            gate_num = "1"
        elif current_stage == "skeleton":
            gate_num = "2"
        else:
            gate_num = "3"
        st.info(f"Pipeline paused at Gate {gate_num}. Go to Gate Review to approve/reject.")
        if st.button("🔍 Go to Gate Review", type="primary"):
            st.session_state.current_page = "gate_review"
            st.rerun()

    elif current_stage == "completed":
        st.success("🎉 Pipeline completed successfully!")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("📊 View Results", type="primary"):
                st.session_state.current_page = "results"
                st.rerun()
        with col2:
            if st.button("📥 Export"):
                st.session_state.current_page = "export"
                st.rerun()

    elif current_stage in ("initialized",):
        if st.button("▶️ Start Pipeline", type="primary"):
            with st.spinner("Running pipeline..."):
                try:
                    new_state = runner.run_until_gate()
                    st.session_state.pipeline_state = new_state
                    st.rerun()
                except Exception as e:
                    st.error(f"Pipeline error: {e}")

    else:
        if st.button("▶️ Continue Pipeline"):
            with st.spinner("Running..."):
                try:
                    new_state = runner.run_until_gate()
                    st.session_state.pipeline_state = new_state
                    st.rerun()
                except Exception as e:
                    st.error(f"Pipeline error: {e}")

    # ============== ERRORS / WARNINGS ==============
    if state:
        errors = state.get("errors", [])
        warnings = state.get("warnings", [])

        if errors:
            with st.expander(f"❌ Errors ({len(errors)})", expanded=True):
                for err in errors:
                    st.error(err)

        if warnings:
            with st.expander(f"⚠️ Warnings ({len(warnings)})"):
                for warn in warnings:
                    st.warning(warn)

        # Timings
        timings = state.get("stage_timings", {})
        numeric_timings = {k: v for k, v in timings.items() if isinstance(v, (int, float))}
        if numeric_timings:
            with st.expander("⏱️ Stage Timings"):
                for stage_name, duration in numeric_timings.items():
                    st.text(f"{stage_name}: {duration:.2f}s")