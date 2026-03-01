"""
Agent State for Voice-to-Agile MVP.
====================================
This module defines the shared state that flows through the LangGraph pipeline.
All agents read from and write to this state.

Owner: Vijay (Team 1)
Version: 1.0.0
"""

from typing import TypedDict, List, Dict, Optional, Any
from datetime import datetime

# Import schema types for type hints
from models.schemas import (
    ProblemBrief, EnrichedContext, ClarificationQuestion,
    BacklogSkeleton, ExpandedStory, ComplianceMapping, DependencyGraph
)


class AgentState(TypedDict, total=False):
    """
    Shared state for the Voice-to-Agile pipeline.
    This TypedDict flows through all agents in the LangGraph.
    Each agent can read any field and write to specific fields.
    total=False means all fields are optional (can be added progressively).
    """
    # ===== SESSION INFO =====
    session_id: str
    created_at: str
    schema_version: str  # "1.0" — increment on breaking changes

    # ===== INPUT =====
    raw_input: str
    input_type: str  # "text", "voice", "document"

    # ===== AGENT 1 OUTPUT =====
    problem_brief: Optional[ProblemBrief]

    # ===== AGENT 2 OUTPUT =====
    enriched_context: Optional[EnrichedContext]

    # ===== AGENT 3 OUTPUT =====
    clarification_questions: List[ClarificationQuestion]

    # ===== HUMAN GATE 1 =====
    gate_elicitation_approved: Optional[bool]
    user_answers: Dict[str, str]  # question_id -> answer

    # ===== AGENT 4 OUTPUT =====
    backlog_skeleton: Optional[BacklogSkeleton]

    # ===== HUMAN GATE 2 =====
    gate_skeleton_approved: Optional[bool]
    skeleton_feedback: str

    # ===== AGENT 5 OUTPUT =====
    expanded_stories: List[ExpandedStory]
    total_stories_to_expand: int
    expansion_progress: int

    # ===== HUMAN GATE 3 =====
    gate_expansion_approved: Optional[bool]

    # ===== AGENT 6 OUTPUT =====
    compliance_mappings: List[ComplianceMapping]

    # ===== AGENT 7 OUTPUT =====
    dependency_graph: Optional[DependencyGraph]

    # ===== PIPELINE TRACKING =====
    current_stage: str
    stage_timings: Dict[str, float]  # stage_name -> seconds

    # ===== ERRORS & WARNINGS =====
    errors: List[str]
    warnings: List[str]


def create_initial_state(session_id: str) -> AgentState:
    """
    Create a new AgentState with default values.

    Args:
        session_id: Unique session identifier

    Returns:
        Initialized AgentState
    """
    return AgentState(
        # Session info
        session_id=session_id,
        created_at=datetime.now().isoformat(),
        schema_version="1.0",

        # Input (to be filled)
        raw_input="",
        input_type="text",

        # Agent outputs (None until populated)
        problem_brief=None,
        enriched_context=None,
        clarification_questions=[],
        backlog_skeleton=None,
        expanded_stories=[],
        compliance_mappings=[],
        dependency_graph=None,

        # Human gates
        gate_elicitation_approved=None,
        user_answers={},
        gate_skeleton_approved=None,
        skeleton_feedback="",
        gate_expansion_approved=None,

        # Progress tracking
        total_stories_to_expand=0,
        expansion_progress=0,

        # Pipeline tracking
        current_stage="initialized",
        stage_timings={},

        # Errors
        errors=[],
        warnings=[],
    )


def update_stage(state: AgentState, stage: str) -> AgentState:
    """
    Update the current stage in state.

    Args:
        state: Current state
        stage: New stage name

    Returns:
        Updated state
    """
    state["current_stage"] = stage
    return state


def log_error(state: AgentState, error: str) -> AgentState:
    """
    Add an error to the state.

    Args:
        state: Current state
        error: Error message

    Returns:
        Updated state
    """
    if "errors" not in state:
        state["errors"] = []
    state["errors"].append(f"[{datetime.now().isoformat()}] {error}")
    return state


def log_warning(state: AgentState, warning: str) -> AgentState:
    """
    Add a warning to the state.

    Args:
        state: Current state
        warning: Warning message

    Returns:
        Updated state
    """
    if "warnings" not in state:
        state["warnings"] = []
    state["warnings"].append(f"[{datetime.now().isoformat()}] {warning}")
    return state


def get_stage_duration(state: AgentState, stage: str) -> float:
    """
    Get the duration of a specific stage.

    Args:
        state: Current state
        stage: Stage name

    Returns:
        Duration in seconds, or 0 if not found
    """
    return state.get("stage_timings", {}).get(stage, 0.0)


def get_total_duration(state: AgentState) -> float:
    """
    Get total pipeline duration.

    Args:
        state: Current state

    Returns:
        Total duration in seconds
    """
    return sum(state.get("stage_timings", {}).values())


def is_stage_complete(state: AgentState, stage: str) -> bool:
    """
    Check if a stage has completed.

    Args:
        state: Current state
        stage: Stage name

    Returns:
        True if stage has timing recorded
    """
    return stage in state.get("stage_timings", {})


def get_state_summary(state: AgentState) -> Dict[str, Any]:
    """
    Get a summary of the current state.

    Args:
        state: Current state

    Returns:
        Summary dictionary
    """
    return {
        "session_id": state.get("session_id", ""),
        "current_stage": state.get("current_stage", "unknown"),
        "has_problem_brief": state.get("problem_brief") is not None,
        "has_enriched_context": state.get("enriched_context") is not None,
        "num_questions": len(state.get("clarification_questions", [])),
        "has_skeleton": state.get("backlog_skeleton") is not None,
        "num_expanded_stories": len(state.get("expanded_stories", [])),
        "num_compliance_mappings": len(state.get("compliance_mappings", [])),
        "has_dependency_graph": state.get("dependency_graph") is not None,
        "total_duration": get_total_duration(state),
        "num_errors": len(state.get("errors", [])),
        "num_warnings": len(state.get("warnings", [])),
    }


# ============== EXPORTS ==============
__all__ = [
    "AgentState",
    "create_initial_state", "update_stage",
    "log_error", "log_warning",
    "get_stage_duration", "get_total_duration",
    "is_stage_complete", "get_state_summary",
]
