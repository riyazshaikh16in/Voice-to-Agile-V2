"""
Graph Builder — LangGraph Pipeline
====================================
Wires ALL 7 agents + 3 human gates into a single executable LangGraph StateGraph.
This is the MOST CRITICAL file in Team 3's deliverables.

Pipeline:
  Agent1(Intake) → Agent2(RAG) → Agent3(Elicitation) → GATE1
  → Agent4(Skeleton) → GATE2 → Agent5(Expansion) → GATE3
  → Agent6(Compliance) → Agent7(Dependencies) → END

Owner: Dr. Michael (Team 3)
Version: 1.0.0
"""

from langgraph.graph import StateGraph, END

from models.state import AgentState
from agents import (
    intake,
    rag_retrieval,
    elicitation,
    skeleton,
    expansion,
    compliance,
    dependencies,
)
from orchestration.human_gates import (
    gate_1, gate_2, gate_3,
    route_after_gate_1, route_after_gate_2, route_after_gate_3,
)


def build_pipeline() -> StateGraph:
    """
    Build the complete 7-agent + 3-gate LangGraph pipeline.

    Returns:
        Compiled LangGraph StateGraph ready for invoke()

    Architecture:
        ┌─────────────┐
        │  Agent 1     │  Intake: Extract ProblemBrief
        │  (Team 1)    │
        └──────┬───────┘
               │
        ┌──────▼───────┐
        │  Agent 2     │  RAG: Enrich with knowledge base
        │  (Team 2)    │
        └──────┬───────┘
               │
        ┌──────▼───────┐
        │  Agent 3     │  Elicitation: Generate clarification questions
        │  (Team 3)    │
        └──────┬───────┘
               │
        ┌──────▼───────┐     ┌──────────────┐
        │   GATE 1     │────►│  Agent 4     │  Skeleton: Generate backlog
        │ (approve/    │     │  (Team 1)    │
        │  reject)     │     └──────┬───────┘
        └──────────────┘            │
               ▲ reject      ┌──────▼───────┐     ┌──────────────┐
               └─────────────│   GATE 2     │────►│  Agent 5     │  Expansion
                             │              │     │  (Team 3)    │
                             └──────────────┘     └──────┬───────┘
                                    ▲ reject             │
                                    └────────────┌───────▼──────┐
                                                 │   GATE 3     │
                                                 │              │
                                                 └───────┬──────┘
                                                         │ approve
                                                  ┌──────▼───────┐
                                                  │  Agent 6     │  Compliance
                                                  │  (Team 3)    │
                                                  └──────┬───────┘
                                                         │
                                                  ┌──────▼───────┐
                                                  │  Agent 7     │  Dependencies
                                                  │  (Team 3)    │
                                                  └──────┬───────┘
                                                         │
                                                       [END]
    """
    graph = StateGraph(AgentState)

    # ============ REGISTER ALL NODES ============
    graph.add_node("agent_1_intake", intake.run)
    graph.add_node("agent_2_rag", rag_retrieval.run)
    graph.add_node("agent_3_elicitation", elicitation.run)
    graph.add_node("gate_1", gate_1)
    graph.add_node("agent_4_skeleton", skeleton.run)
    graph.add_node("gate_2", gate_2)
    graph.add_node("agent_5_expansion", expansion.run)
    graph.add_node("gate_3", gate_3)
    graph.add_node("agent_6_compliance", compliance.run)
    graph.add_node("agent_7_dependencies", dependencies.run)

    # ============ SET ENTRY POINT ============
    graph.set_entry_point("agent_1_intake")

    # ============ SEQUENTIAL EDGES ============
    graph.add_edge("agent_1_intake", "agent_2_rag")
    graph.add_edge("agent_2_rag", "agent_3_elicitation")
    graph.add_edge("agent_3_elicitation", "gate_1")

    # ============ GATE 1: After Elicitation ============
    # Approve → Agent 4 (Skeleton)
    # Reject  → Re-run Agent 3
    # Wait    → Stay at Gate 1
    graph.add_conditional_edges(
        "gate_1",
        route_after_gate_1,
        {
            "agent_4_skeleton": "agent_4_skeleton",
            "agent_3_elicitation": "agent_3_elicitation",
            "gate_1": "gate_1",
        },
    )

    graph.add_edge("agent_4_skeleton", "gate_2")

    # ============ GATE 2: After Skeleton ============
    # Approve → Agent 5 (Expansion)
    # Reject  → Re-run Agent 4
    # Wait    → Stay at Gate 2
    graph.add_conditional_edges(
        "gate_2",
        route_after_gate_2,
        {
            "agent_5_expansion": "agent_5_expansion",
            "agent_4_skeleton": "agent_4_skeleton",
            "gate_2": "gate_2",
        },
    )

    graph.add_edge("agent_5_expansion", "gate_3")

    # ============ GATE 3: After Expansion ============
    # Approve → Agent 6 (Compliance)
    # Reject  → Re-run Agent 5
    # Wait    → Stay at Gate 3
    graph.add_conditional_edges(
        "gate_3",
        route_after_gate_3,
        {
            "agent_6_compliance": "agent_6_compliance",
            "agent_5_expansion": "agent_5_expansion",
            "gate_3": "gate_3",
        },
    )

    graph.add_edge("agent_6_compliance", "agent_7_dependencies")
    graph.add_edge("agent_7_dependencies", END)

    # ============ COMPILE ============
    compiled = graph.compile()
    print("GraphBuilder: Pipeline compiled successfully (7 agents + 3 gates)")
    return compiled


def build_pipeline_with_mocks() -> StateGraph:
    """
    Build pipeline with mock agent functions for testing.
    Each mock just passes state through with a marker.

    Returns:
        Compiled graph with mock functions
    """
    def mock_agent(name: str):
        def _run(state: AgentState) -> AgentState:
            state["current_stage"] = name
            if "mock_trace" not in state:
                state["mock_trace"] = []
            state["mock_trace"].append(name)
            return state
        return _run

    graph = StateGraph(AgentState)

    for node_name in [
        "agent_1_intake", "agent_2_rag", "agent_3_elicitation",
        "agent_4_skeleton", "agent_5_expansion",
        "agent_6_compliance", "agent_7_dependencies",
    ]:
        graph.add_node(node_name, mock_agent(node_name))

    graph.add_node("gate_1", gate_1)
    graph.add_node("gate_2", gate_2)
    graph.add_node("gate_3", gate_3)

    graph.set_entry_point("agent_1_intake")
    graph.add_edge("agent_1_intake", "agent_2_rag")
    graph.add_edge("agent_2_rag", "agent_3_elicitation")
    graph.add_edge("agent_3_elicitation", "gate_1")

    graph.add_conditional_edges("gate_1", route_after_gate_1, {
        "agent_4_skeleton": "agent_4_skeleton",
        "agent_3_elicitation": "agent_3_elicitation",
        "gate_1": "gate_1",
    })
    graph.add_edge("agent_4_skeleton", "gate_2")

    graph.add_conditional_edges("gate_2", route_after_gate_2, {
        "agent_5_expansion": "agent_5_expansion",
        "agent_4_skeleton": "agent_4_skeleton",
        "gate_2": "gate_2",
    })
    graph.add_edge("agent_5_expansion", "gate_3")

    graph.add_conditional_edges("gate_3", route_after_gate_3, {
        "agent_6_compliance": "agent_6_compliance",
        "agent_5_expansion": "agent_5_expansion",
        "gate_3": "gate_3",
    })
    graph.add_edge("agent_6_compliance", "agent_7_dependencies")
    graph.add_edge("agent_7_dependencies", END)

    return graph.compile()


__all__ = ["build_pipeline", "build_pipeline_with_mocks"]