"""
Pydantic Schemas for Voice-to-Agile MVP.
=========================================
This module defines all data structures used throughout the pipeline.
All models use Pydantic v2 for validation and serialization.

Owner: Vijay (Team 1)
Version: 1.0.0
SCHEMA FREEZE: February 28, 2026
"""

from datetime import datetime
from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field, model_validator


class IDGenerator:
    """
    Generates consistent IDs for all entities.
    Format:
        - Modules: MOD-001, MOD-002, ...
        - Epics: EPIC-001, EPIC-002, ...
        - Stories: US-001, US-002, ...
        - Acceptance Criteria: AC-001, AC-002, ...
        - Test Scenarios: TEST-001, TEST-002, ...
    """

    def __init__(self):
        self._counters = {
            "module": 0,
            "epic": 0,
            "story": 0,
            "ac": 0,
            "test": 0,
        }

    def next_module_id(self) -> str:
        self._counters["module"] += 1
        return f"MOD-{self._counters['module']:03d}"

    def next_epic_id(self) -> str:
        self._counters["epic"] += 1
        return f"EPIC-{self._counters['epic']:03d}"

    def next_story_id(self) -> str:
        self._counters["story"] += 1
        return f"US-{self._counters['story']:03d}"

    def next_ac_id(self) -> str:
        self._counters["ac"] += 1
        return f"AC-{self._counters['ac']:03d}"

    def next_test_id(self) -> str:
        self._counters["test"] += 1
        return f"TEST-{self._counters['test']:03d}"


# ============== INPUT MODELS ==============

class ProblemBrief(BaseModel):
    """
    Extracted requirements from raw user input.
    Created by Agent 1 (Intake).
    """
    domain_name: str = Field(
        description="Name of the business domain (e.g., 'Hospital Management', 'E-Commerce')"
    )
    business_entities: List[str] = Field(
        description="Key business entities/objects (e.g., ['Patient', 'Doctor', 'Appointment'])",
        min_length=1
    )
    user_personas: List[str] = Field(
        description="Types of users (e.g., ['Admin', 'Doctor', 'Patient'])",
        min_length=1
    )
    functional_areas: List[str] = Field(
        description="Main functional areas (e.g., ['Registration', 'Scheduling', 'Records'])",
        min_length=1
    )
    constraints: List[str] = Field(
        default_factory=list,
        description="Technical or business constraints"
    )
    compliance_hints: List[str] = Field(
        default_factory=list,
        description="Compliance requirements (e.g., ['HIPAA', 'SOC2', 'GDPR'])"
    )

    model_config = {
        "json_schema_extra": {
            "example": {
                "domain_name": "Hospital Management System",
                "business_entities": ["Patient", "Doctor", "Appointment", "Medical Record"],
                "user_personas": ["Hospital Admin", "Doctor", "Nurse", "Patient"],
                "functional_areas": ["Patient Registration", "Appointment Scheduling", "Medical Records"],
                "constraints": ["Must integrate with existing EMR", "24/7 availability"],
                "compliance_hints": ["HIPAA", "SOC2"]
            }
        }
    }


class RetrievedChunk(BaseModel):
    """
    A chunk of text retrieved from the RAG knowledge base.
    Created by Agent 2 (RAG Retrieval).
    """
    content: str = Field(description="The text content of the chunk")
    source: str = Field(description="Source document name (e.g., 'hipaa_controls.md')")
    relevance_score: float = Field(description="Similarity score 0-1", ge=0, le=1)
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Additional metadata (chunk_index, etc.)"
    )


class EnrichedContext(BaseModel):
    """
    Problem brief enriched with RAG-retrieved context.
    Created by Agent 2 (RAG Retrieval).
    """
    problem_brief: ProblemBrief = Field(description="Original problem brief")
    retrieved_chunks: List[RetrievedChunk] = Field(
        default_factory=list,
        description="Relevant chunks from knowledge base"
    )
    domain_patterns: List[str] = Field(
        default_factory=list,
        description="Identified patterns (e.g., 'INVEST-criteria', 'healthcare-compliance')"
    )


class ClarificationQuestion(BaseModel):
    """
    A clarifying question for the user.
    Created by Agent 3 (Elicitation).
    """
    question_id: str = Field(default="", description="Unique ID (Q-001)")
    question: str = Field(description="The question text")
    category: str = Field(
        description="Question category",
        pattern="^(scope|priority|technical|compliance)$"
    )
    context: str = Field(
        default="",
        description="Why this question is being asked"
    )


# ============== BACKLOG MODELS ==============

class StoryStub(BaseModel):
    """
    A basic user story in standard format.
    Created by Agent 4 (Skeleton).
    """
    story_id: str = Field(description="Unique ID (US-001)")
    title: str = Field(description="Short descriptive title")
    as_a: str = Field(description="User persona (As a...)")
    i_want: str = Field(description="Goal/desire (I want...)")
    so_that: str = Field(description="Benefit/value (So that...)")

    model_config = {
        "json_schema_extra": {
            "example": {
                "story_id": "US-001",
                "title": "Patient Registration",
                "as_a": "Hospital Administrator",
                "i_want": "register new patients in the system",
                "so_that": "they can receive medical care"
            }
        }
    }


class Epic(BaseModel):
    """A collection of related user stories."""
    epic_id: str = Field(description="Unique ID (EPIC-001)")
    title: str = Field(description="Epic title")
    description: str = Field(default="", description="Epic description")
    stories: List[StoryStub] = Field(
        default_factory=list,
        description="Stories in this epic"
    )


class Module(BaseModel):
    """A high-level functional module containing epics."""
    module_id: str = Field(description="Unique ID (MOD-001)")
    name: str = Field(description="Module name (e.g., 'Patient Management')")
    description: str = Field(default="", description="Module description")
    epics: List[Epic] = Field(
        default_factory=list,
        description="Epics in this module"
    )


class BacklogSkeleton(BaseModel):
    """
    Complete backlog structure with modules, epics, and stories.
    Created by Agent 4 (Skeleton).
    """
    modules: List[Module] = Field(description="All modules")
    total_stories: int = Field(description="Total story count")
    generated_at: datetime = Field(
        default_factory=datetime.now,
        description="Generation timestamp"
    )


# ============== EXPANSION MODELS ==============

class AcceptanceCriterion(BaseModel):
    """
    Acceptance criterion in Given-When-Then format.
    Created by Agent 5 (Expansion).
    """
    ac_id: str = Field(default="", description="Unique ID (AC-001)")
    given_clause: str = Field(description="Given... (precondition)")
    when_clause: str = Field(description="When... (action)")
    then_clause: str = Field(description="Then... (expected result)")


class TestScenario(BaseModel):
    """
    A test scenario for a user story.
    Created by Agent 5 (Expansion).
    """
    test_id: str = Field(default="", description="Unique ID (TEST-001)")
    name: str = Field(description="Test scenario name")
    test_type: str = Field(
        description="Type of test",
        pattern="^(positive|negative|boundary|integration)$"
    )
    steps: Any = Field(description="Test steps")
    expected_result: str = Field(description="Expected outcome")

    @model_validator(mode="before")
    @classmethod
    def coerce_steps(cls, values):
        """LLM sometimes returns steps as a list — join into string."""
        s = values.get("steps") if isinstance(values, dict) else None
        if isinstance(s, list):
            values["steps"] = "\n".join(str(item) for item in s)
        elif s is not None:
            values["steps"] = str(s)
        return values


class ExpandedStory(BaseModel):
    """
    A fully expanded user story with AC and tests.
    Created by Agent 5 (Expansion).
    """
    story_stub: StoryStub = Field(description="Original story")
    full_description: str = Field(description="Detailed description")
    acceptance_criteria: List[AcceptanceCriterion] = Field(
        default_factory=list,
        description="Acceptance criteria"
    )
    test_scenarios: List[TestScenario] = Field(
        default_factory=list,
        description="Test scenarios"
    )
    priority: str = Field(
        default="should-have",
        description="MoSCoW priority",
        pattern="^(must-have|should-have|could-have|wont-have)$"
    )


# ============== COMPLIANCE MODELS ==============

class ComplianceMapping(BaseModel):
    """
    Maps a story to regulatory compliance controls.
    Created by Agent 6 (Compliance).
    """
    control_id: str = Field(description="Control ID (e.g., '164.312(a)(1)')")
    control_name: str = Field(description="Control name")
    framework: str = Field(description="Framework (HIPAA, SOC2, GDPR, ISO27001)")
    coverage_level: str = Field(
        description="Coverage level",
        pattern="^(full|partial|none)$"
    )
    linked_story_ids: List[str] = Field(
        default_factory=list,
        description="Stories that address this control"
    )
    rationale: str = Field(default="", description="Why this mapping exists")


# ============== DEPENDENCY MODELS ==============

class DependencyEdge(BaseModel):
    """
    A dependency between two entities.
    Created by Agent 7 (Dependencies).
    """
    from_id: str = Field(description="Source entity ID")
    to_id: str = Field(description="Target entity ID")
    dependency_type: str = Field(
        description="Type of dependency",
        pattern="^(requires|blocks|related_to)$"
    )
    description: str = Field(default="", description="Dependency description")


class DependencyGraph(BaseModel):
    """
    Complete dependency graph.
    Created by Agent 7 (Dependencies).
    """
    edges: List[DependencyEdge] = Field(
        default_factory=list,
        description="All dependency edges"
    )
    critical_path: List[str] = Field(
        default_factory=list,
        description="IDs in critical path order"
    )
    generated_at: datetime = Field(
        default_factory=datetime.now,
        description="Generation timestamp"
    )


# ============== EXPORTS ==============
__all__ = [
    "IDGenerator",
    "ProblemBrief", "RetrievedChunk", "EnrichedContext", "ClarificationQuestion",
    "StoryStub", "Epic", "Module", "BacklogSkeleton",
    "AcceptanceCriterion", "TestScenario", "ExpandedStory",
    "ComplianceMapping",
    "DependencyEdge", "DependencyGraph",
]