"""
Output Guardrails.
===================
Validates all pipeline outputs before they reach the user.
Checks schema conformance, completeness, and quality thresholds.

Owner: Shamim (Team 4)
Version: 1.0.0
"""

from typing import List, Dict
from dataclasses import dataclass, field

from models.state import AgentState


@dataclass
class OutputGuardrailResult:
    """Result of output validation."""
    passed: bool
    score: float = 0.0  # 0.0 to 1.0
    violations: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    metrics: Dict[str, float] = field(default_factory=dict)


def check_problem_brief(state: AgentState) -> OutputGuardrailResult:
    """Validate Agent 1 output."""
    result = OutputGuardrailResult(passed=True, score=1.0)
    pb = state.get("problem_brief")

    if not pb:
        result.passed = False
        result.score = 0.0
        result.violations.append("No problem brief generated")
        return result

    checks = {
        "domain_name": bool(pb.domain_name),
        "business_entities": len(pb.business_entities) >= 1,
        "user_personas": len(pb.user_personas) >= 1,
        "functional_areas": len(pb.functional_areas) >= 1,
    }

    passed_checks = sum(1 for v in checks.values() if v)
    result.score = passed_checks / len(checks)

    for field_name, ok in checks.items():
        if not ok:
            result.warnings.append(f"ProblemBrief.{field_name} is empty or missing")

    if result.score < 0.5:
        result.passed = False
        result.violations.append("Problem brief is critically incomplete")

    result.metrics = {
        "entities_count": len(pb.business_entities),
        "personas_count": len(pb.user_personas),
        "areas_count": len(pb.functional_areas),
    }
    return result


def check_backlog_skeleton(state: AgentState) -> OutputGuardrailResult:
    """Validate Agent 4 output."""
    result = OutputGuardrailResult(passed=True, score=1.0)
    skeleton = state.get("backlog_skeleton")

    if not skeleton:
        result.passed = False
        result.score = 0.0
        result.violations.append("No backlog skeleton generated")
        return result

    checks = []

    # Module count: 3-5 expected
    mod_count = len(skeleton.modules)
    checks.append(3 <= mod_count <= 7)
    if mod_count < 3:
        result.warnings.append(f"Only {mod_count} modules (expected 3-5)")
    elif mod_count > 7:
        result.warnings.append(f"{mod_count} modules seems excessive (expected 3-5)")

    # Story count: at least 15
    checks.append(skeleton.total_stories >= 10)
    if skeleton.total_stories < 10:
        result.warnings.append(f"Only {skeleton.total_stories} stories (expected 15+)")

    # Each module has epics
    for mod in skeleton.modules:
        has_epics = len(mod.epics) >= 1
        checks.append(has_epics)
        if not has_epics:
            result.violations.append(f"Module {mod.module_id} has no epics")

        for epic in mod.epics:
            has_stories = len(epic.stories) >= 1
            checks.append(has_stories)
            if not has_stories:
                result.warnings.append(f"Epic {epic.epic_id} has no stories")

    result.score = sum(1 for c in checks if c) / max(len(checks), 1)
    if result.score < 0.6:
        result.passed = False
        result.violations.append("Backlog skeleton quality below threshold")

    result.metrics = {
        "modules": mod_count,
        "total_stories": skeleton.total_stories,
    }
    return result


def check_expanded_stories(state: AgentState) -> OutputGuardrailResult:
    """Validate Agent 5 output."""
    result = OutputGuardrailResult(passed=True, score=1.0)
    stories = state.get("expanded_stories", [])

    if not stories:
        result.passed = False
        result.score = 0.0
        result.violations.append("No expanded stories")
        return result

    stories_with_ac = sum(1 for s in stories if s.acceptance_criteria)
    stories_with_tests = sum(1 for s in stories if s.test_scenarios)
    stories_with_desc = sum(1 for s in stories if s.full_description)

    ac_coverage = stories_with_ac / len(stories)
    test_coverage = stories_with_tests / len(stories)
    desc_coverage = stories_with_desc / len(stories)

    result.score = (ac_coverage + test_coverage + desc_coverage) / 3

    if ac_coverage < 0.8:
        result.warnings.append(f"Only {ac_coverage:.0%} stories have acceptance criteria")
    if test_coverage < 0.7:
        result.warnings.append(f"Only {test_coverage:.0%} stories have test scenarios")

    if result.score < 0.5:
        result.passed = False
        result.violations.append("Expanded stories quality below threshold")

    result.metrics = {
        "total_stories": len(stories),
        "ac_coverage": round(ac_coverage, 3),
        "test_coverage": round(test_coverage, 3),
        "desc_coverage": round(desc_coverage, 3),
    }
    return result


def check_compliance(state: AgentState) -> OutputGuardrailResult:
    """Validate Agent 6 output."""
    result = OutputGuardrailResult(passed=True, score=1.0)
    mappings = state.get("compliance_mappings", [])

    pb = state.get("problem_brief")
    hints = pb.compliance_hints if pb else []

    if hints and not mappings:
        result.passed = False
        result.score = 0.0
        result.violations.append("Compliance hints provided but no mappings generated")
        return result

    if not hints:
        result.score = 1.0  # No compliance required
        return result

    full_count = sum(1 for m in mappings if m.coverage_level == "full")
    partial_count = sum(1 for m in mappings if m.coverage_level == "partial")

    result.score = min(1.0, (full_count * 1.0 + partial_count * 0.5) / max(len(mappings), 1))

    result.metrics = {
        "total_mappings": len(mappings),
        "full_coverage": full_count,
        "partial_coverage": partial_count,
        "frameworks": list(set(m.framework for m in mappings)),
    }
    return result


def validate_final_output(state: AgentState) -> OutputGuardrailResult:
    """
    Run all output guardrail checks on final pipeline state.

    Args:
        state: Final AgentState

    Returns:
        Aggregate OutputGuardrailResult
    """
    results = {
        "problem_brief": check_problem_brief(state),
        "backlog": check_backlog_skeleton(state),
        "expansion": check_expanded_stories(state),
        "compliance": check_compliance(state),
    }

    aggregate = OutputGuardrailResult(passed=True)
    scores = []

    for name, r in results.items():
        if not r.passed:
            aggregate.passed = False
        aggregate.violations.extend([f"[{name}] {v}" for v in r.violations])
        aggregate.warnings.extend([f"[{name}] {w}" for w in r.warnings])
        aggregate.metrics[f"{name}_score"] = r.score
        scores.append(r.score)

    aggregate.score = sum(scores) / max(len(scores), 1)
    aggregate.metrics["overall_score"] = round(aggregate.score, 3)
    return aggregate


__all__ = [
    "validate_final_output", "check_problem_brief",
    "check_backlog_skeleton", "check_expanded_stories",
    "check_compliance", "OutputGuardrailResult",
]
