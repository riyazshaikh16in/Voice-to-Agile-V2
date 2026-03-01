"""
LLM-as-Judge Evaluation Module.
=================================
Uses GPT-4o-mini to evaluate pipeline output quality across
multiple dimensions: completeness, consistency, clarity, compliance.

Owner: Mahendra (Team 4)
Version: 1.0.0
"""

import json
import time
from typing import Dict, List, Optional
from dataclasses import dataclass, field

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

from config.settings import OPENAI_API_KEY, LLM_MODEL
from models.state import AgentState


@dataclass
class EvalDimension:
    """Single evaluation dimension result."""
    name: str
    score: float       # 0.0 to 5.0
    reasoning: str
    suggestions: List[str] = field(default_factory=list)


@dataclass
class EvalReport:
    """Complete evaluation report."""
    session_id: str
    overall_score: float
    dimensions: List[EvalDimension]
    summary: str
    timestamp: float = field(default_factory=time.time)

    def to_dict(self) -> Dict:
        return {
            "session_id": self.session_id,
            "overall_score": round(self.overall_score, 2),
            "dimensions": [
                {
                    "name": d.name,
                    "score": d.score,
                    "reasoning": d.reasoning,
                    "suggestions": d.suggestions,
                }
                for d in self.dimensions
            ],
            "summary": self.summary,
            "timestamp": self.timestamp,
        }


JUDGE_SYSTEM_PROMPT = """You are an expert Agile quality evaluator. Score the pipeline output on these dimensions:

1. COMPLETENESS (0-5): Are all required elements present?
   - Problem brief has all fields
   - Backlog covers all functional areas
   - Stories have AC and tests
   - Compliance mappings exist (if applicable)

2. CONSISTENCY (0-5): Is the output internally consistent?
   - Story personas match problem brief personas
   - Compliance stories align with compliance hints
   - Dependencies are logical
   - No contradictions between stories

3. CLARITY (0-5): Is the output clear and well-structured?
   - Story titles are descriptive
   - AC follows Given-When-Then correctly
   - Descriptions are understandable
   - Module/epic organization is logical

4. COMPLIANCE (0-5): Are regulatory requirements properly addressed?
   - Real control IDs used
   - Coverage levels are reasonable
   - Rationale is meaningful
   - All hinted frameworks are covered

5. TESTABILITY (0-5): Can the stories be effectively tested?
   - Test scenarios are specific
   - Expected results are measurable
   - Positive and negative cases covered
   - Test types are appropriate

Return JSON:
{
  "dimensions": [
    {"name": "completeness", "score": 4.0, "reasoning": "...", "suggestions": ["..."]},
    {"name": "consistency", "score": 3.5, "reasoning": "...", "suggestions": ["..."]},
    {"name": "clarity", "score": 4.5, "reasoning": "...", "suggestions": ["..."]},
    {"name": "compliance", "score": 4.0, "reasoning": "...", "suggestions": ["..."]},
    {"name": "testability", "score": 3.0, "reasoning": "...", "suggestions": ["..."]}
  ],
  "summary": "Overall assessment..."
}"""


def _prepare_state_summary(state: AgentState) -> str:
    """Convert state to a text summary for the judge."""
    lines = []

    pb = state.get("problem_brief")
    if pb:
        lines.append(f"DOMAIN: {pb.domain_name}")
        lines.append(f"ENTITIES: {', '.join(pb.business_entities)}")
        lines.append(f"PERSONAS: {', '.join(pb.user_personas)}")
        lines.append(f"AREAS: {', '.join(pb.functional_areas)}")
        lines.append(f"COMPLIANCE: {', '.join(pb.compliance_hints) or 'None'}")

    skeleton = state.get("backlog_skeleton")
    if skeleton:
        lines.append(f"\nMODULES: {len(skeleton.modules)}, STORIES: {skeleton.total_stories}")
        for mod in skeleton.modules:
            lines.append(f"  {mod.module_id}: {mod.name}")
            for epic in mod.epics:
                lines.append(f"    {epic.epic_id}: {epic.title}")
                for story in epic.stories:
                    lines.append(f"      {story.story_id}: {story.title}")

    stories = state.get("expanded_stories", [])
    if stories:
        lines.append(f"\nEXPANDED STORIES: {len(stories)}")
        for es in stories[:5]:  # Limit for context window
            stub = es.story_stub
            lines.append(f"  {stub.story_id}: {stub.title} [{es.priority}]")
            for ac in es.acceptance_criteria:
                lines.append(f"    AC {ac.ac_id}: Given {ac.given_clause[:50]}... When {ac.when_clause[:50]}...")
            for t in es.test_scenarios:
                lines.append(f"    TEST {t.test_id}: {t.name} [{t.test_type}]")

    mappings = state.get("compliance_mappings", [])
    if mappings:
        lines.append(f"\nCOMPLIANCE MAPPINGS: {len(mappings)}")
        for m in mappings[:10]:
            lines.append(f"  [{m.framework}] {m.control_id}: {m.coverage_level}")

    return "\n".join(lines)


def evaluate_pipeline_output(state: AgentState) -> EvalReport:
    """
    Run LLM-as-Judge evaluation on pipeline output.

    Args:
        state: Final AgentState

    Returns:
        EvalReport with scores and suggestions
    """
    session_id = state.get("session_id", "unknown")

    try:
        llm = ChatOpenAI(
            model=LLM_MODEL,
            api_key=OPENAI_API_KEY,
            temperature=0.1,
        ).bind(response_format={"type": "json_object"})

        prompt = ChatPromptTemplate.from_messages([
            ("system", JUDGE_SYSTEM_PROMPT.replace("{", "{{").replace("}", "}}")),
            ("human", "Evaluate this pipeline output:\n\n{summary}"),
        ])

        chain = prompt | llm
        state_summary = _prepare_state_summary(state)
        response = chain.invoke({"summary": state_summary})
        data = json.loads(response.content)

        dimensions = []
        for d_data in data.get("dimensions", []):
            dim = EvalDimension(
                name=d_data.get("name", "unknown"),
                score=min(5.0, max(0.0, float(d_data.get("score", 0)))),
                reasoning=d_data.get("reasoning", ""),
                suggestions=d_data.get("suggestions", []),
            )
            dimensions.append(dim)

        overall = sum(d.score for d in dimensions) / max(len(dimensions), 1)

        return EvalReport(
            session_id=session_id,
            overall_score=overall,
            dimensions=dimensions,
            summary=data.get("summary", "Evaluation complete."),
        )

    except Exception as e:
        return EvalReport(
            session_id=session_id,
            overall_score=0.0,
            dimensions=[],
            summary=f"Evaluation failed: {str(e)}",
        )


def generate_eval_report_text(report: EvalReport) -> str:
    """Generate human-readable evaluation report."""
    lines = [
        "=" * 60,
        "VOICE-TO-AGILE PIPELINE EVALUATION REPORT",
        "=" * 60,
        f"Session: {report.session_id}",
        f"Overall Score: {report.overall_score:.1f} / 5.0",
        "",
    ]

    for dim in report.dimensions:
        bar = "█" * int(dim.score) + "░" * (5 - int(dim.score))
        lines.append(f"{dim.name.upper():15s} {bar} {dim.score:.1f}/5.0")
        lines.append(f"  {dim.reasoning}")
        if dim.suggestions:
            for s in dim.suggestions:
                lines.append(f"  → {s}")
        lines.append("")

    lines.append(f"SUMMARY: {report.summary}")
    lines.append("=" * 60)
    return "\n".join(lines)


__all__ = [
    "evaluate_pipeline_output", "generate_eval_report_text",
    "EvalReport", "EvalDimension",
]