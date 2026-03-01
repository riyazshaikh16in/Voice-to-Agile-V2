"""
Export Page — Download pipeline results as Excel.

Owner: Dhayananth (Team 2)
Version: 1.0.0
"""

import sys, os
_PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import os
import streamlit as st
from export.xlsx_export import export_to_xlsx


def render_export_page():
    st.header("📥 Export Results")

    runner = st.session_state.get("pipeline_runner")
    if not runner:
        st.warning("No pipeline data to export.")
        return

    state = runner.get_state()
    if not state:
        st.warning("No results to export.")
        return

    current_stage = state.get("current_stage", "")
    if current_stage != "completed" and current_stage != "dependencies":
        st.warning(
            f"Pipeline is at stage '{current_stage}'. "
            "Export works best after the pipeline completes."
        )

    st.markdown(
        "Export your complete backlog to Excel with the following sheets:\n"
        "- **Summary** — Pipeline overview and metrics\n"
        "- **Backlog** — All stories with module/epic structure\n"
        "- **Acceptance Criteria** — Given-When-Then format\n"
        "- **Test Scenarios** — All test cases\n"
        "- **Compliance** — Regulatory control mappings\n"
        "- **Dependencies** — Edge list and critical path"
    )

    st.divider()

    if st.button("📥 Generate Excel Export", type="primary"):
        with st.spinner("Generating Excel file..."):
            try:
                session_id = state.get("session_id", "export")[:8]
                output_path = f"/tmp/backlog_{session_id}.xlsx"
                export_to_xlsx(state, output_path)

                with open(output_path, "rb") as f:
                    st.download_button(
                        label="⬇️ Download Excel File",
                        data=f.read(),
                        file_name=f"backlog_{session_id}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    )

                st.success("Export ready for download!")

                # Cleanup
                if os.path.exists(output_path):
                    os.unlink(output_path)

            except Exception as e:
                st.error(f"Export failed: {e}")

    # ============== JSON EXPORT ==============
    st.divider()
    st.subheader("🔧 Raw State (JSON)")

    if st.button("Show Raw State"):
        import json

        # Convert state to serializable format
        display_state = {}
        for key, value in state.items():
            try:
                if hasattr(value, "model_dump"):
                    display_state[key] = value.model_dump()
                elif hasattr(value, "__dict__"):
                    display_state[key] = str(value)
                elif isinstance(value, list):
                    display_state[key] = [
                        item.model_dump() if hasattr(item, "model_dump") else str(item)
                        for item in value
                    ]
                else:
                    display_state[key] = value
            except Exception:
                display_state[key] = str(value)

        st.json(display_state)
