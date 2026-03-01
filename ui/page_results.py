"""
Results Page — Display pipeline results with metrics.

Owner: Dhayananth (Team 2)
Version: 1.0.0
"""

import sys, os
_PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import streamlit as st


def render_results_page():
    st.header("📊 Pipeline Results")

    runner = st.session_state.get("pipeline_runner")
    if not runner:
        st.warning("No pipeline data. Run the pipeline first.")
        return

    state = runner.get_state()
    if not state:
        st.warning("No results available.")
        return

    # ============== SUMMARY METRICS ==============
    col1, col2, col3, col4 = st.columns(4)

    skeleton = state.get("backlog_skeleton")
    stories = state.get("expanded_stories", [])
    mappings = state.get("compliance_mappings", [])
    dep_graph = state.get("dependency_graph")

    with col1:
        st.metric("Modules", len(skeleton.modules) if skeleton else 0)
    with col2:
        st.metric("Stories", skeleton.total_stories if skeleton else 0)
    with col3:
        st.metric("Compliance Mappings", len(mappings))
    with col4:
        st.metric("Dependencies", len(dep_graph.edges) if dep_graph else 0)

    st.divider()

    # ============== PROBLEM BRIEF ==============
    pb = state.get("problem_brief")
    if pb:
        with st.expander("📋 Problem Brief", expanded=False):
            st.markdown(f"**Domain:** {pb.domain_name}")
            st.markdown(f"**Entities:** {', '.join(pb.business_entities)}")
            st.markdown(f"**Personas:** {', '.join(pb.user_personas)}")
            st.markdown(f"**Functional Areas:** {', '.join(pb.functional_areas)}")
            if pb.compliance_hints:
                st.markdown(f"**Compliance:** {', '.join(pb.compliance_hints)}")

    # ============== BACKLOG TREE ==============
    if skeleton:
        with st.expander("🌳 Backlog Structure", expanded=True):
            for mod in skeleton.modules:
                st.markdown(f"### 📦 {mod.module_id}: {mod.name}")
                for epic in mod.epics:
                    st.markdown(f"**{epic.epic_id}: {epic.title}**")
                    for story in epic.stories:
                        st.markdown(f"- `{story.story_id}` {story.title}")

    # ============== EXPANDED STORIES ==============
    if stories:
        with st.expander(f"📖 Expanded Stories ({len(stories)})", expanded=False):
            for es in stories:
                stub = es.story_stub
                st.markdown(f"**{stub.story_id}: {stub.title}** [{es.priority}]")
                st.markdown(f"> {es.full_description}")
                ac_count = len(es.acceptance_criteria)
                test_count = len(es.test_scenarios)
                st.caption(f"{ac_count} AC | {test_count} Tests")

    # ============== COMPLIANCE ==============
    if mappings:
        with st.expander(f"🔒 Compliance ({len(mappings)} mappings)", expanded=False):
            frameworks = sorted(set(m.framework for m in mappings))
            for fw in frameworks:
                st.markdown(f"**{fw}**")
                fw_mappings = [m for m in mappings if m.framework == fw]
                for m in fw_mappings:
                    st.markdown(
                        f"- `{m.control_id}` {m.control_name} — "
                        f"**{m.coverage_level}** ({', '.join(m.linked_story_ids[:3])})"
                    )

    # ============== DEPENDENCIES ==============
    if dep_graph and dep_graph.edges:
        with st.expander(f"🔗 Dependencies ({len(dep_graph.edges)} edges)", expanded=False):
            if dep_graph.critical_path:
                st.markdown(f"**Critical Path:** {' → '.join(dep_graph.critical_path)}")
            for edge in dep_graph.edges:
                st.markdown(f"- {edge.from_id} —[{edge.dependency_type}]→ {edge.to_id}")

    # ============== LLM-AS-JUDGE EVALUATION ==============
    st.divider()
    if st.button("🏆 Run LLM-as-Judge Evaluation"):
        with st.spinner("Evaluating pipeline output..."):
            try:
                from evaluation.llm_judge import evaluate_pipeline_output, generate_eval_report_text
                report = evaluate_pipeline_output(state)
                st.markdown(f"**Overall Score: {report.overall_score:.1f} / 5.0**")
                for dim in report.dimensions:
                    bar_filled = int(dim.score)
                    bar_empty = 5 - bar_filled
                    st.markdown(
                        f"{'█' * bar_filled}{'░' * bar_empty} "
                        f"**{dim.name}**: {dim.score:.1f}/5.0"
                    )
                    st.caption(dim.reasoning)
                st.markdown(f"**Summary:** {report.summary}")
            except Exception as e:
                st.error(f"Evaluation failed: {e}")
