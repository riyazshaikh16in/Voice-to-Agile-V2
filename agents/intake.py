"""
Agent 1: Intake
================
This agent extracts a structured ProblemBrief from raw user input.
It's the first agent in the pipeline.

Owner: Vijay (Team 1)
Version: 1.0.0
"""

import time
import hashlib
from typing import Optional
from pathlib import Path

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

from config.settings import OPENAI_API_KEY, LLM_MODEL, INTAKE_TEMPERATURE, PROMPTS_PATH
from models.schemas import ProblemBrief
from models.state import AgentState, update_stage, log_error, log_warning


# Default system prompt (used if prompt file not found)
INTAKE_SYSTEM_PROMPT = """You are an expert requirements analyst specializing in Agile methodologies.

TASK: Analyze the user's requirements description and extract:
1. Domain Name: What is the system about? (e.g., "Hospital Management", "E-Commerce")
2. Business Entities: Key objects/entities mentioned (e.g., Patient, Order, Product)
3. User Personas: Types of users mentioned (e.g., Admin, Customer, Doctor)
4. Functional Areas: Main feature areas (e.g., Registration, Checkout, Reports)
5. Constraints: Technical or business limitations mentioned
6. Compliance Hints: Regulatory requirements mentioned (HIPAA, SOC2, GDPR, etc.)

GUIDELINES:
- Extract what is explicitly stated, don't invent requirements
- If something is unclear, make reasonable inferences but stay conservative
- Compliance hints should only include recognized frameworks
- Functional areas should be high-level (not individual features)

Return a structured ProblemBrief with all extracted information."""


def load_prompt(filename: str) -> tuple:
    """Load prompt from file with SHA-256 hash tracking."""
    prompt_path = Path(PROMPTS_PATH) / filename
    if prompt_path.exists():
        content = prompt_path.read_text(encoding="utf-8")
        # Strip YAML header for LLM, hash full content for tracing
        parts = content.split("---", 2)
        prompt_body = parts[-1].strip() if len(parts) >= 3 else content
        prompt_hash = hashlib.sha256(content.encode()).hexdigest()[:12]
        return prompt_body, prompt_hash
    return INTAKE_SYSTEM_PROMPT, "default"


def create_intake_chain():
    """Create the LangChain for intake processing."""
    llm = ChatOpenAI(
        model=LLM_MODEL,
        api_key=OPENAI_API_KEY,
        temperature=INTAKE_TEMPERATURE,
    )
    structured_llm = llm.with_structured_output(ProblemBrief)
    prompt_text, _ = load_prompt("intake.txt")

    prompt = ChatPromptTemplate.from_messages([
        ("system", prompt_text.replace("{", "{{").replace("}", "}}")),
        ("human", "Extract requirements from this input:\n\n{input}"),
    ])
    return prompt | structured_llm


def run(state: AgentState) -> AgentState:
    """
    Execute Agent 1: Intake.
    Extracts ProblemBrief from raw user input.

    Args:
        state: Current pipeline state with raw_input

    Returns:
        Updated state with problem_brief
    """
    start_time = time.time()
    state = update_stage(state, "intake")

    try:
        # Validate input
        raw_input = state.get("raw_input", "")
        if not raw_input.strip():
            state = log_error(state, "Intake: No raw input provided")
            return state

        if len(raw_input) < 50:
            state = log_warning(
                state,
                f"Intake: Input is very short ({len(raw_input)} chars). Results may be limited.",
            )

        # Load prompt and track hash
        _, prompt_hash = load_prompt("intake.txt")

        # Create and run chain
        chain = create_intake_chain()
        problem_brief = chain.invoke({"input": raw_input})

        # Validate extraction
        if not problem_brief.domain_name:
            state = log_warning(state, "Intake: Could not determine domain name")
            problem_brief.domain_name = "Unknown Domain"

        if not problem_brief.business_entities:
            state = log_warning(state, "Intake: No business entities extracted")

        if not problem_brief.user_personas:
            state = log_warning(state, "Intake: No user personas extracted")

        # Store in state
        state["problem_brief"] = problem_brief

        # Log success
        print(f"Intake: Extracted domain '{problem_brief.domain_name}'")
        print(
            f"Intake: {len(problem_brief.business_entities)} entities, "
            f"{len(problem_brief.user_personas)} personas, "
            f"{len(problem_brief.functional_areas)} areas"
        )
        print(f"Intake: Compliance hints: {problem_brief.compliance_hints}")

    except Exception as e:
        state = log_error(state, f"Intake failed: {str(e)}")
        print(f"Intake ERROR: {e}")

    # Record timing
    if "stage_timings" not in state:
        state["stage_timings"] = {}
    state["stage_timings"]["intake"] = time.time() - start_time
    state["stage_timings"]["intake_prompt_hash"] = prompt_hash if "prompt_hash" in dir() else "error"
    return state


def extract_problem_brief(raw_input: str) -> Optional[ProblemBrief]:
    """
    Standalone function to extract ProblemBrief.
    Useful for testing without full state.

    Args:
        raw_input: User's requirements text

    Returns:
        ProblemBrief or None if extraction fails
    """
    try:
        chain = create_intake_chain()
        return chain.invoke({"input": raw_input})
    except Exception as e:
        print(f"Extraction failed: {e}")
        return None


# Export
__all__ = ["run", "extract_problem_brief", "create_intake_chain"]