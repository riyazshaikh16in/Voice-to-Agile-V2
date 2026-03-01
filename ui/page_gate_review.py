"""
Gate Review Page — Approve or reject at human gates.

Owner: Dhayananth (Team 2)
Version: 1.0.0
"""

import sys, os
_PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import streamlit as st


def _render_gate_1(state, runner):
    """Gate 1: Review clarification questions."""
    st.subheader("🔍 Gate 1: Review Clarification Questions")
    st.markdown("Review the AI-generated questions. Provide answers, then approve or reject.")

    questions = state.get("clarification_questions", [])
    if not questions:
        st.warning("No clarification questions generated.")
        return

    user_answers = {}
    for q in questions:
        st.markdown(f"**[{q.category.upper()}] {q.question_id}:** {q.question}")
        if q.context:
            st.caption(f"Context: {q.context}")
        answer = st.text_input(
            f"Your answer for {q.question_id}:",
            key=f"answer_{q.question_id}",
        )
        user_answers[q.question_id] = answer

    st.divider()
    col1, col2 = st.columns(2)
    with col1:
        if st.button("✅ Approve & Continue", type="primary", key="gate1_approve"):
            runner.approve_gate(1, user_answers=user_answers)
            with st.spinner("Running pipeline to next gate..."):
                new_state = runner.run_until_gate()
                st.session_state.pipeline_state = new_state
            st.session_state.current_page = "pipeline"
            st.rerun()
    with col2:
        if st.button("❌ Reject & Re-generate", key="gate1_reject"):
            runner.reject_gate(1)
            with st.spinner("Re-running elicitation..."):
                new_state = runner.run_until_gate()
                st.session_state.pipeline_state = new_state
            st.rerun()


def _render_gate_2(state, runner):
    """Gate 2: Review backlog skeleton."""
    st.subheader("🔍 Gate 2: Review Backlog Skeleton")

    skeleton = state.get("backlog_skeleton")
    if not skeleton:
        st.warning("No backlog skeleton generated.")
        return

    st.metric("Total Modules", len(skeleton.modules))
    st.metric("Total Stories", skeleton.total_stories)

    for mod in skeleton.modules:
        with st.expander(f"📦 {mod.module_id}: {mod.name}", expanded=True):
            st.markdown(f"*{mod.description}*")
            for epic in mod.epics:
                st.markdown(f"**{epic.epic_id}: {epic.title}**")
                for story in epic.stories:
                    st.markdown(
                        f"- `{story.story_id}` {story.title}\n"
                        f"  As a **{story.as_a}**, I want **{story.i_want}**, "
                        f"so that **{story.so_that}**"
                    )

    st.divider()
    col1, col2 = st.columns(2)
    with col1:
        if st.button("✅ Approve & Expand Stories", type="primary", key="gate2_approve"):
            runner.approve_gate(2)
            with st.spinner("Expanding stories..."):
                new_state = runner.run_until_gate()
                st.session_state.pipeline_state = new_state
            st.session_state.current_page = "pipeline"
            st.rerun()
    with col2:
        if st.button("❌ Reject & Re-generate", key="gate2_reject"):
            runner.reject_gate(2)
            with st.spinner("Re-generating skeleton..."):
                new_state = runner.run_until_gate()
                st.session_state.pipeline_state = new_state
            st.rerun()


def _render_gate_3(state, runner):
    """Gate 3: Review expanded stories."""
    st.subheader("🔍 Gate 3: Review Expanded Stories")

    stories = state.get("expanded_stories", [])
    if not stories:
        st.warning("No expanded stories found.")
        return

    st.metric("Expanded Stories", len(stories))
    ac_count = sum(len(s.acceptance_criteria) for s in stories)
    test_count = sum(len(s.test_scenarios) for s in stories)
    st.metric("Acceptance Criteria", ac_count)
    st.metric("Test Scenarios", test_count)

    for es in stories:
        stub = es.story_stub
        priority_color = {
            "must-have": "🔴", "should-have": "🟡",
            "could-have": "🟢", "wont-have": "⚪",
        }.get(es.priority, "⚪")

        with st.expander(f"{priority_color} {stub.story_id}: {stub.title} [{es.priority}]"):
            st.markdown(f"**Description:** {es.full_description}")
            st.markdown(f"**As a** {stub.as_a}, **I want** {stub.i_want}, **so that** {stub.so_that}")

            # Build AC lookup for linking
            ac_map = {}
            for ac in es.acceptance_criteria:
                ac_map[ac.ac_id] = ac

            # Show Test Cases FIRST (Test-First / BDD approach)
            if es.test_scenarios:
                st.markdown("**Test Cases (designed first):**")
                for t in es.test_scenarios:
                    linked_id = getattr(t, "linked_ac_id", "")
                    st.markdown(
                        f"- `{t.test_id}` **[{t.test_type}]** {t.name}"
                    )
                    # Show the linked AC inline under its test
                    if linked_id and linked_id in ac_map:
                        ac = ac_map[linked_id]
                        st.markdown(
                            f"  - → **Derived AC** `{ac.ac_id}`:\n"
                            f"    - **Given** {ac.given_clause}\n"
                            f"    - **When** {ac.when_clause}\n"
                            f"    - **Then** {ac.then_clause}"
                        )

            # Show any unlinked ACs (fallback for older data)
            unlinked_acs = [
                ac for ac in es.acceptance_criteria
                if ac.ac_id not in [getattr(t, "linked_ac_id", "") for t in es.test_scenarios]
            ]
            if unlinked_acs:
                st.markdown("**Additional Acceptance Criteria:**")
                for ac in unlinked_acs:
                    st.markdown(
                        f"- `{ac.ac_id}`\n"
                        f"  - **Given** {ac.given_clause}\n"
                        f"  - **When** {ac.when_clause}\n"
                        f"  - **Then** {ac.then_clause}"
                    )

    st.divider()
    col1, col2 = st.columns(2)
    with col1:
        if st.button("✅ Approve & Run Compliance", type="primary", key="gate3_approve"):
            runner.approve_gate(3)
            with st.spinner("Running compliance & dependencies..."):
                new_state = runner.run_until_gate()
                st.session_state.pipeline_state = new_state
            st.session_state.current_page = "pipeline"
            st.rerun()
    with col2:
        if st.button("❌ Reject & Re-expand", key="gate3_reject"):
            runner.reject_gate(3)
            with st.spinner("Re-expanding stories..."):
                new_state = runner.run_until_gate()
                st.session_state.pipeline_state = new_state
            st.rerun()


def render_gate_review_page():
    st.header("🔍 Gate Review")

    runner = st.session_state.get("pipeline_runner")
    if not runner:
        st.warning("No pipeline running.")
        return

    state = runner.get_state()
    if not state:
        st.warning("No pipeline state available.")
        return

    current_stage = state.get("current_stage", "")

    # Gate 1 triggers: either the interrupt_before paused at elicitation
    # (before gate_1 node runs) or the gate node set waiting_gate_1
    if current_stage in ("waiting_gate_1", "elicitation") and state.get("clarification_questions"):
        _render_gate_1(state, runner)
    # Gate 2 triggers: paused at skeleton or gate node set waiting_gate_2
    elif current_stage in ("waiting_gate_2", "skeleton") and state.get("backlog_skeleton"):
        _render_gate_2(state, runner)
    # Gate 3 triggers: paused at expansion or gate node set waiting_gate_3
    elif current_stage in ("waiting_gate_3", "expansion") and state.get("expanded_stories"):
        _render_gate_3(state, runner)
    else:
        st.info(f"Not at a gate. Current stage: `{current_stage}`")
        if st.button("← Back to Pipeline"):
            st.session_state.current_page = "pipeline"
            st.rerun()