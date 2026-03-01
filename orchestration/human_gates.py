"""
Human Gates — Pause & Route Logic
===================================
Implements 3 human approval gates that pause the pipeline
and route based on user decisions via Streamlit UI.

Gate 1: After Elicitation  → reviews clarification questions
Gate 2: After Skeleton     → reviews backlog structure
Gate 3: After Expansion    → reviews expanded stories with AC + tests

Owner: Riyaz (Team 3)
Version: 1.0.0
"""

from models.state import AgentState, update_stage


# ============== GATE 1: After Elicitation ==============

def gate_1(state: AgentState) -> AgentState:
    """
    Gate after Agent 3 (Elicitation).
    Reviews clarification questions before generating backlog.

    The UI will:
    1. Display clarification_questions to user
    2. Collect user answers in state['user_answers']
    3. Set state['gate1_approved'] = True/False
    4. Resume pipeline
    """
    state = update_stage(state, "waiting_gate_1")
    print("Gate 1: Waiting for user review of clarification questions")
    print(f"  Questions: {len(state.get('clarification_questions', []))}")
    return state


def route_after_gate_1(state: AgentState) -> str:
    """
    Route after Gate 1.

    Returns:
        'agent_4_skeleton' if approved
        'agent_3_elicitation' if rejected (re-generate questions)
        'gate_1' if still waiting
    """
    approved = state.get("gate1_approved")

    if approved is True:
        print("Gate 1: APPROVED → proceeding to Skeleton (Agent 4)")
        return "agent_4_skeleton"
    elif approved is False:
        print("Gate 1: REJECTED → re-running Elicitation (Agent 3)")
        # Reset for re-run
        state["gate1_approved"] = None
        state["clarification_questions"] = []
        return "agent_3_elicitation"
    else:
        print("Gate 1: Still waiting for user decision...")
        return "gate_1"


# ============== GATE 2: After Skeleton ==============

def gate_2(state: AgentState) -> AgentState:
    """
    Gate after Agent 4 (Skeleton).
    Reviews backlog skeleton (modules, epics, stories) before expansion.

    The UI will:
    1. Display backlog_skeleton tree view
    2. Allow user to approve or request changes
    3. Set state['gate2_approved'] = True/False
    4. Resume pipeline
    """
    state = update_stage(state, "waiting_gate_2")
    skeleton = state.get("backlog_skeleton")
    if skeleton:
        print(f"Gate 2: Waiting for review of {len(skeleton.modules)} modules, {skeleton.total_stories} stories")
    else:
        print("Gate 2: WARNING — no backlog skeleton found")
    return state


def route_after_gate_2(state: AgentState) -> str:
    """
    Route after Gate 2.

    Returns:
        'agent_5_expansion' if approved
        'agent_4_skeleton' if rejected (re-generate skeleton)
        'gate_2' if still waiting
    """
    approved = state.get("gate2_approved")

    if approved is True:
        print("Gate 2: APPROVED → proceeding to Expansion (Agent 5)")
        return "agent_5_expansion"
    elif approved is False:
        print("Gate 2: REJECTED → re-running Skeleton (Agent 4)")
        state["gate2_approved"] = None
        state["backlog_skeleton"] = None
        return "agent_4_skeleton"
    else:
        print("Gate 2: Still waiting for user decision...")
        return "gate_2"


# ============== GATE 3: After Expansion ==============

def gate_3(state: AgentState) -> AgentState:
    """
    Gate after Agent 5 (Expansion).
    Reviews expanded stories with acceptance criteria and tests.

    The UI will:
    1. Display expanded_stories with AC (Given-When-Then) and tests
    2. Allow user to approve or request re-expansion
    3. Set state['gate3_approved'] = True/False
    4. Resume pipeline
    """
    state = update_stage(state, "waiting_gate_3")
    stories = state.get("expanded_stories", [])
    print(f"Gate 3: Waiting for review of {len(stories)} expanded stories")
    return state


def route_after_gate_3(state: AgentState) -> str:
    """
    Route after Gate 3.

    Returns:
        'agent_6_compliance' if approved
        'agent_5_expansion' if rejected (re-expand stories)
        'gate_3' if still waiting
    """
    approved = state.get("gate3_approved")

    if approved is True:
        print("Gate 3: APPROVED → proceeding to Compliance (Agent 6)")
        return "agent_6_compliance"
    elif approved is False:
        print("Gate 3: REJECTED → re-running Expansion (Agent 5)")
        state["gate3_approved"] = None
        state["expanded_stories"] = []
        return "agent_5_expansion"
    else:
        print("Gate 3: Still waiting for user decision...")
        return "gate_3"


__all__ = [
    "gate_1", "gate_2", "gate_3",
    "route_after_gate_1", "route_after_gate_2", "route_after_gate_3",
]
