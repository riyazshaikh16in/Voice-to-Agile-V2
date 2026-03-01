"""
Voice-to-Agile MVP — Streamlit Application
=============================================
Main entry point for the Streamlit UI.

Run: streamlit run ui/app.py

Owner: Dhayananth (Team 2)
Version: 1.0.0
"""

import sys
import os

# ── Ensure project root is on sys.path ──
# This is needed because Streamlit resolves imports relative to the
# script's directory (ui/), not the project root. Without this,
# 'from config.settings import ...' fails with ModuleNotFoundError.
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import streamlit as st
from config.settings import PAGE_TITLE, PAGE_ICON, LAYOUT

# Page configuration (must be first Streamlit call)
st.set_page_config(
    page_title=PAGE_TITLE,
    page_icon=PAGE_ICON,
    layout=LAYOUT,
    initial_sidebar_state="expanded",
)

# ============== SESSION STATE INIT ==============
if "pipeline_runner" not in st.session_state:
    st.session_state.pipeline_runner = None
if "pipeline_state" not in st.session_state:
    st.session_state.pipeline_state = None
if "current_page" not in st.session_state:
    st.session_state.current_page = "input"
if "session_id" not in st.session_state:
    st.session_state.session_id = None


# ============== SIDEBAR ==============
with st.sidebar:
    st.title(f"{PAGE_ICON} Voice-to-Agile")
    st.markdown("**AI-Powered Agile Backlog Generator**")
    st.divider()

    # Navigation
    pages = {
        "input": "📝 Input",
        "pipeline": "⚙️ Pipeline",
        "gate_review": "🔍 Gate Review",
        "results": "📊 Results",
        "export": "📥 Export",
    }

    for key, label in pages.items():
        if st.button(label, key=f"nav_{key}", use_container_width=True):
            st.session_state.current_page = key

    st.divider()

    # Pipeline status
    if st.session_state.pipeline_state:
        state = st.session_state.pipeline_state
        stage = state.get("current_stage", "not_started")
        st.markdown(f"**Stage:** `{stage}`")

        errors = state.get("errors", [])
        warnings = state.get("warnings", [])
        if errors:
            st.error(f"{len(errors)} error(s)")
        if warnings:
            st.warning(f"{len(warnings)} warning(s)")
    else:
        st.info("No pipeline running")

    st.divider()
    st.caption("Voice-to-Agile MVP v2.1.0")
    st.caption("Outskill AI Fellowship — Cohort 3")


# ============== PAGE ROUTER ==============
page = st.session_state.current_page

if page == "input":
    from ui.page_input import render_input_page
    render_input_page()
elif page == "pipeline":
    from ui.page_pipeline import render_pipeline_page
    render_pipeline_page()
elif page == "gate_review":
    from ui.page_gate_review import render_gate_review_page
    render_gate_review_page()
elif page == "results":
    from ui.page_results import render_results_page
    render_results_page()
elif page == "export":
    from ui.page_export import render_export_page
    render_export_page()
else:
    st.error(f"Unknown page: {page}")
