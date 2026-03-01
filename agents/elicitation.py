"""
Agent 3: Elicitation
=====================
This agent generates clarification questions from ProblemBrief + RAG context.
Questions are categorized as scope, priority, technical, or compliance.

Owner: Dr. Michael (Team 3)
Version: 1.0.0
"""

import time
import json
import hashlib
from typing import List
from pathlib import Path

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

from config.settings import OPENAI_API_KEY, LLM_MODEL, ELICITATION_TEMPERATURE, PROMPTS_PATH
from models.schemas import ClarificationQuestion
from models.state import AgentState, update_stage, log_error, log_warning


ELICITATION_SYSTEM_PROMPT = """You are an expert business analyst. Generate 3-5 clarification questions
for the given requirements to ensure complete understanding before building user stories.

QUESTION CATEGORIES:
- scope: Questions about system boundaries and feature scope
- priority: Questions about what's most important to build first
- technical: Questions about technical constraints and integrations
- compliance: Questions about regulatory and security requirements

OUTPUT: Return a JSON array of questions, each with: question_id (Q-001 format),
question, category, and context (why you're asking).

Example:
[
  {"question_id": "Q-001", "question": "Should the patient portal include...", "category": "scope", "context": "The brief mentions patients but..."},
  {"question_id": "Q-002", "question": "What is the expected number of...", "category": "technical", "context": "Performance requirements depend on..."}
]"""


def load_prompt(filename: str) -> tuple:
    """Load prompt from file with SHA-256 hash tracking."""
    prompt_path = Path(PROMPTS_PATH) / filename
    if prompt_path.exists():
        content = prompt_path.read_text(encoding="utf-8")
        parts = content.split("---", 2)
        prompt_body = parts[-1].strip() if len(parts) >= 3 else content
        prompt_hash = hashlib.sha256(content.encode()).hexdigest()[:12]
        return prompt_body, prompt_hash
    return ELICITATION_SYSTEM_PROMPT, "default"


def run(state: AgentState) -> AgentState:
    """
    Execute Agent 3: Elicitation.
    Generates clarification questions from problem brief and RAG context.

    Args:
        state: Current state with problem_brief and enriched_context

    Returns:
        Updated state with clarification_questions
    """
    start_time = time.time()
    state = update_stage(state, "elicitation")

    try:
        problem_brief = state.get("problem_brief")
        if not problem_brief:
            state = log_error(state, "Elicitation: No problem brief found")
            return state

        enriched_context = state.get("enriched_context")
        rag_context = ""
        if enriched_context and enriched_context.retrieved_chunks:
            rag_context = "\n".join([
                f"[{c.source}]: {c.content[:200]}"
                for c in enriched_context.retrieved_chunks[:3]
            ])

        prompt_text, prompt_hash = load_prompt("elicitation.txt")

        llm = ChatOpenAI(
            model=LLM_MODEL,
            api_key=OPENAI_API_KEY,
            temperature=ELICITATION_TEMPERATURE,
        ).bind(response_format={"type": "json_object"})

        prompt = ChatPromptTemplate.from_messages([
            ("system", prompt_text.replace("{", "{{").replace("}", "}}")),
            ("human", """Generate clarification questions for:

DOMAIN: {domain}
ENTITIES: {entities}
PERSONAS: {personas}
FUNCTIONAL AREAS: {areas}
CONSTRAINTS: {constraints}
COMPLIANCE: {compliance}
RAG CONTEXT: {rag_context}

Return JSON: {{"questions": [...]}}"""),
        ])

        chain = prompt | llm
        response = chain.invoke({
            "domain": problem_brief.domain_name,
            "entities": ", ".join(problem_brief.business_entities),
            "personas": ", ".join(problem_brief.user_personas),
            "areas": ", ".join(problem_brief.functional_areas),
            "constraints": ", ".join(problem_brief.constraints) or "None",
            "compliance": ", ".join(problem_brief.compliance_hints) or "None",
            "rag_context": rag_context or "No additional context.",
        })

        data = json.loads(response.content)
        questions_data = data.get("questions", data if isinstance(data, list) else [])

        questions = []
        for i, q_data in enumerate(questions_data[:5]):
            q = ClarificationQuestion(
                question_id=q_data.get("question_id", f"Q-{i+1:03d}"),
                question=q_data.get("question", ""),
                category=q_data.get("category", "scope"),
                context=q_data.get("context", ""),
            )
            questions.append(q)

        state["clarification_questions"] = questions
        print(f"Elicitation: Generated {len(questions)} questions")
        for q in questions:
            print(f"  [{q.category}] {q.question_id}: {q.question[:80]}...")

    except Exception as e:
        state = log_error(state, f"Elicitation failed: {str(e)}")
        state["clarification_questions"] = []
        print(f"Elicitation ERROR: {e}")

    if "stage_timings" not in state:
        state["stage_timings"] = {}
    state["stage_timings"]["elicitation"] = time.time() - start_time
    return state


__all__ = ["run"]