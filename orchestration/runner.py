"""
Pipeline Runner — Clean Interface for UI
==========================================
Runs agents PHASE by PHASE so Streamlit can pause at human gates.

Phase 1: Agent 1 (Intake) → Agent 2 (RAG) → Agent 3 (Elicitation) → Gate 1
Phase 2: Agent 4 (Skeleton) → Gate 2
Phase 3: Agent 5 (Expansion) → Gate 3
Phase 4: Agent 6 (Compliance) → Agent 7 (Dependencies) → Complete

Usage by Team 2 UI:
    runner = PipelineRunner()
    session_id = runner.start("Build a hospital management system")
    state = runner.run_until_gate()  # Runs Phase 1, stops at Gate 1
    runner.approve_gate(1, user_answers={...})
    state = runner.run_until_gate()  # Runs Phase 2, stops at Gate 2
    ...

Owner: Dr. Michael (Team 3)
Version: 2.0.0
"""

import uuid
import time
from typing import Dict, Optional, Any

from models.state import AgentState, create_initial_state, update_stage, log_error
from agents import (
    intake,
    rag_retrieval,
    elicitation,
    skeleton,
    expansion,
    compliance,
    dependencies,
)


class PipelineError(Exception):
    """Custom exception for pipeline errors."""
    pass


# Phases: each has a list of (agent_module, stage_name) and a gate number (or None)
PHASES = [
    {
        "agents": [(intake, "intake"), (rag_retrieval, "rag_retrieval"), (elicitation, "elicitation")],
        "gate": 1,
    },
    {
        "agents": [(skeleton, "skeleton")],
        "gate": 2,
    },
    {
        "agents": [(expansion, "expansion")],
        "gate": 3,
    },
    {
        "agents": [(compliance, "compliance"), (dependencies, "dependencies")],
        "gate": None,
    },
]


class PipelineRunner:
    """
    Runs agents directly, phase by phase, so Streamlit can
    pause at human gates and resume from where it left off.
    """

    def __init__(self):
        self.state: Optional[AgentState] = None
        self.session_id: Optional[str] = None
        self._start_time: Optional[float] = None
        self._current_phase: int = 0

    def start(self, raw_input: str, input_type: str = "text") -> str:
        self.session_id = str(uuid.uuid4())
        self.state = create_initial_state(self.session_id)
        self.state["raw_input"] = raw_input
        self.state["input_type"] = input_type
        self._start_time = time.time()
        self._current_phase = 0

        print(f"Pipeline: Session {self.session_id[:8]}... started")
        print(f"Pipeline: Input type='{input_type}', length={len(raw_input)} chars")
        return self.session_id

    def run_until_gate(self) -> AgentState:
        """Run next phase of agents until a gate is reached."""
        if self.state is None:
            raise PipelineError("No session started. Call start() first.")

        if self._current_phase >= len(PHASES):
            return self.state

        phase = PHASES[self._current_phase]

        for agent_module, stage_name in phase["agents"]:
            try:
                self.state = agent_module.run(self.state)
            except Exception as e:
                self.state = log_error(self.state, f"Pipeline error in {stage_name}: {str(e)}")
                raise PipelineError(f"Pipeline execution failed at {stage_name}: {e}")

        gate_num = phase["gate"]
        if gate_num is not None:
            self.state = update_stage(self.state, f"waiting_gate_{gate_num}")
            print(f"Pipeline: Paused at Gate {gate_num}")
        else:
            self.state = update_stage(self.state, "completed")
            if self._start_time:
                total = time.time() - self._start_time
                print(f"Pipeline: Completed in {total:.1f}s")

        return self.state

    def approve_gate(self, gate_num: int, user_answers: Dict[str, str] = None):
        if self.state is None:
            raise PipelineError("No session started.")
        if gate_num not in (1, 2, 3):
            raise PipelineError(f"Invalid gate number: {gate_num}")

        self.state[f"gate{gate_num}_approved"] = True
        if user_answers and gate_num == 1:
            self.state["user_answers"] = user_answers

        self._current_phase += 1
        print(f"Pipeline: Gate {gate_num} APPROVED → moving to phase {self._current_phase + 1}")

    def reject_gate(self, gate_num: int, feedback: str = ""):
        if self.state is None:
            raise PipelineError("No session started.")
        if gate_num not in (1, 2, 3):
            raise PipelineError(f"Invalid gate number: {gate_num}")

        self.state[f"gate{gate_num}_approved"] = False
        if feedback:
            if "gate_feedback" not in self.state:
                self.state["gate_feedback"] = {}
            self.state["gate_feedback"][f"gate_{gate_num}"] = feedback

        print(f"Pipeline: Gate {gate_num} REJECTED → will re-run current phase")

    def run_full(self, auto_approve: bool = True) -> AgentState:
        """Run entire pipeline end-to-end (for CLI / testing)."""
        if self.state is None:
            raise PipelineError("No session started. Call start() first.")

        for phase_idx, phase in enumerate(PHASES):
            self._current_phase = phase_idx

            for agent_module, stage_name in phase["agents"]:
                try:
                    self.state = agent_module.run(self.state)
                except Exception as e:
                    self.state = log_error(self.state, f"Full run failed at {stage_name}: {str(e)}")
                    raise PipelineError(f"Full pipeline run failed: {e}")

            gate_num = phase["gate"]
            if gate_num is not None and auto_approve:
                self.state[f"gate{gate_num}_approved"] = True
                print(f"Pipeline: Gate {gate_num} auto-approved")

        self.state = update_stage(self.state, "completed")
        if self._start_time:
            total_time = time.time() - self._start_time
            print(f"Pipeline: Full run completed in {total_time:.1f}s")
        return self.state

    def get_state(self) -> Optional[AgentState]:
        return self.state

    def get_current_stage(self) -> str:
        if self.state is None:
            return "not_started"
        return self.state.get("current_stage", "unknown")

    def is_at_gate(self) -> bool:
        return self.get_current_stage().startswith("waiting_gate_")

    def get_gate_number(self) -> Optional[int]:
        stage = self.get_current_stage()
        if stage.startswith("waiting_gate_"):
            try:
                return int(stage.split("_")[-1])
            except ValueError:
                return None
        return None

    def get_progress_summary(self) -> Dict[str, Any]:
        if self.state is None:
            return {"stage": "not_started", "progress": 0}

        stage = self.get_current_stage()
        stage_order = [
            "initialized", "intake", "rag_retrieval", "elicitation",
            "waiting_gate_1", "skeleton", "waiting_gate_2",
            "expansion", "waiting_gate_3", "compliance", "dependencies", "completed",
        ]
        try:
            idx = stage_order.index(stage)
            progress = int((idx / (len(stage_order) - 1)) * 100)
        except ValueError:
            progress = 0

        timings = self.state.get("stage_timings", {})
        return {
            "session_id": self.session_id,
            "stage": stage,
            "progress": progress,
            "is_at_gate": self.is_at_gate(),
            "gate_number": self.get_gate_number(),
            "errors": self.state.get("errors", []),
            "warnings": self.state.get("warnings", []),
            "timings": {k: v for k, v in timings.items() if isinstance(v, (int, float))},
        }


__all__ = ["PipelineRunner", "PipelineError"]