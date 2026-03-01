"""
Shared Test Fixtures and Configuration for Voice-to-Agile MVP.
================================================================
Owner: Shamim (Team 4)
Version: 1.0.0

Provides:
  - Standard test input (Hospital Management System)
  - Sample Pydantic model instances
  - Mock LLM fixture
  - State fixtures
  - Pytest markers configuration
"""

import pytest
import uuid
from unittest.mock import MagicMock, patch
from datetime import datetime

from models.schemas import (
    ProblemBrief,
    RetrievedChunk,
    EnrichedContext,
    ClarificationQuestion,
    StoryStub,
    Epic,
    Module,
    BacklogSkeleton,
    AcceptanceCriterion,
    TestScenario,
    ExpandedStory,
    ComplianceMapping,
    DependencyEdge,
    DependencyGraph,
    IDGenerator,
)
from models.state import create_initial_state, AgentState


# ============ STANDARD TEST INPUT ============
# Used across all test files as the canonical test case.

STANDARD_TEST_INPUT = """
Build a hospital management system for patient care.
Features: Patient registration, appointment scheduling,
medical records, prescriptions, billing.
Users: Admins, doctors, nurses, patients.
Requirements: HIPAA compliant, SOC2 certified, 24/7 uptime.
"""

ECOMMERCE_TEST_INPUT = """
Create an e-commerce platform for selling books online.
Core features:
- Book catalog with search and filters
- Shopping cart and checkout
- User accounts and order history
- Inventory management
- Payment processing (Stripe)
Users: Customers, store admins, warehouse staff.
Requirements: PCI DSS compliant, GDPR compliant for EU customers.
"""

MINIMAL_TEST_INPUT = "Build a simple todo app."

EMPTY_TEST_INPUT = ""


# ============ PYTEST MARKERS ============
# @pytest.mark.slow    -> requires real LLM calls (skipped in CI)
# @pytest.mark.e2e     -> end-to-end pipeline test
# @pytest.mark.unit    -> fast, no LLM, no network


# ============ STATE FIXTURES ============

@pytest.fixture
def sample_state() -> AgentState:
    """Create a sample pipeline state with standard test input."""
    state = create_initial_state("test-session-001")
    state["raw_input"] = STANDARD_TEST_INPUT
    state["input_type"] = "text"
    return state


@pytest.fixture
def empty_state() -> AgentState:
    """Create a state with no input."""
    state = create_initial_state("test-session-empty")
    return state


@pytest.fixture
def state_after_intake(sample_state, sample_problem_brief) -> AgentState:
    """State after Agent 1 (Intake) has run."""
    sample_state["problem_brief"] = sample_problem_brief
    sample_state["current_stage"] = "intake"
    sample_state["stage_timings"]["intake"] = 1.5
    return sample_state


@pytest.fixture
def state_after_rag(state_after_intake, sample_enriched_context) -> AgentState:
    """State after Agent 2 (RAG Retrieval) has run."""
    state_after_intake["enriched_context"] = sample_enriched_context
    state_after_intake["current_stage"] = "rag_retrieval"
    state_after_intake["stage_timings"]["rag_retrieval"] = 2.0
    return state_after_intake


@pytest.fixture
def state_after_skeleton(state_after_rag, sample_backlog_skeleton) -> AgentState:
    """State after Agent 4 (Skeleton) has run."""
    state_after_rag["backlog_skeleton"] = sample_backlog_skeleton
    state_after_rag["current_stage"] = "skeleton"
    state_after_rag["gate_1_approved"] = True
    state_after_rag["stage_timings"]["skeleton"] = 3.0
    return state_after_rag


# ============ MODEL FIXTURES ============

@pytest.fixture
def sample_problem_brief() -> ProblemBrief:
    """Standard Hospital Management ProblemBrief."""
    return ProblemBrief(
        domain_name="Hospital Management System",
        business_entities=["Patient", "Doctor", "Appointment", "Medical Record", "Prescription"],
        user_personas=["Hospital Admin", "Doctor", "Nurse", "Patient"],
        functional_areas=["Patient Registration", "Appointment Scheduling", "Medical Records",
                          "Prescriptions", "Billing"],
        constraints=["24/7 uptime", "Integration with existing EMR"],
        compliance_hints=["HIPAA", "SOC2"],
    )


@pytest.fixture
def sample_retrieved_chunks() -> list:
    """Sample RAG retrieval results."""
    return [
        RetrievedChunk(
            content="HIPAA 164.312(a)(1) requires access controls for ePHI systems.",
            source="hipaa_controls.md",
            relevance_score=0.92,
            metadata={"chunk_index": 0},
        ),
        RetrievedChunk(
            content="SOC2 CC6.1 requires logical access security for information assets.",
            source="soc2_controls.md",
            relevance_score=0.87,
            metadata={"chunk_index": 0},
        ),
        RetrievedChunk(
            content="INVEST criteria: Independent, Negotiable, Valuable, Estimable, Small, Testable.",
            source="agile_practices.md",
            relevance_score=0.85,
            metadata={"chunk_index": 0},
        ),
    ]


@pytest.fixture
def sample_enriched_context(sample_problem_brief, sample_retrieved_chunks) -> EnrichedContext:
    """Sample enriched context after RAG."""
    return EnrichedContext(
        problem_brief=sample_problem_brief,
        retrieved_chunks=sample_retrieved_chunks,
        domain_patterns=["healthcare-compliance", "INVEST-criteria", "role-based-access"],
    )


@pytest.fixture
def sample_clarification_questions() -> list:
    """Sample clarification questions from Agent 3."""
    return [
        ClarificationQuestion(
            question_id="Q-001",
            question="Should the system support telemedicine/video consultations?",
            category="scope",
            context="No mention of remote patient interaction in requirements.",
        ),
        ClarificationQuestion(
            question_id="Q-002",
            question="What existing EMR system should we integrate with?",
            category="technical",
            context="Constraint mentions EMR integration but no specific system.",
        ),
        ClarificationQuestion(
            question_id="Q-003",
            question="Which specific HIPAA safeguards are highest priority?",
            category="compliance",
            context="HIPAA mentioned but scope of compliance unclear.",
        ),
    ]


@pytest.fixture
def sample_story_stubs() -> list:
    """Sample user story stubs."""
    return [
        StoryStub(
            story_id="US-001",
            title="Patient Registration",
            as_a="Hospital Administrator",
            i_want="register new patients with their demographic information",
            so_that="patients can be uniquely identified in the system",
        ),
        StoryStub(
            story_id="US-002",
            title="Appointment Scheduling",
            as_a="Doctor",
            i_want="view and manage my appointment schedule",
            so_that="I can plan my patient consultations efficiently",
        ),
        StoryStub(
            story_id="US-003",
            title="View Medical Records",
            as_a="Doctor",
            i_want="view a patient's medical history",
            so_that="I can make informed treatment decisions",
        ),
    ]


@pytest.fixture
def sample_backlog_skeleton(sample_story_stubs) -> BacklogSkeleton:
    """Sample backlog skeleton with modules, epics, stories."""
    return BacklogSkeleton(
        modules=[
            Module(
                module_id="MOD-001",
                name="Patient Management",
                description="Core patient lifecycle management",
                epics=[
                    Epic(
                        epic_id="EPIC-001",
                        title="Patient Registration",
                        description="Register and manage patient records",
                        stories=[sample_story_stubs[0]],
                    ),
                ],
            ),
            Module(
                module_id="MOD-002",
                name="Clinical Operations",
                description="Doctor and appointment workflows",
                epics=[
                    Epic(
                        epic_id="EPIC-002",
                        title="Appointment Scheduling",
                        description="Schedule and manage appointments",
                        stories=[sample_story_stubs[1], sample_story_stubs[2]],
                    ),
                ],
            ),
        ],
        total_stories=3,
    )


@pytest.fixture
def sample_expanded_story() -> ExpandedStory:
    """Sample fully expanded story with AC and tests."""
    return ExpandedStory(
        story_stub=StoryStub(
            story_id="US-001",
            title="Patient Registration",
            as_a="Hospital Administrator",
            i_want="register new patients with their demographic information",
            so_that="patients can be uniquely identified in the system",
        ),
        full_description=(
            "The hospital administrator should be able to register new patients "
            "by entering demographic information including name, date of birth, "
            "contact details, and insurance information. The system should "
            "generate a unique Medical Record Number (MRN) for each patient."
        ),
        acceptance_criteria=[
            AcceptanceCriterion(
                ac_id="AC-001",
                given_clause="the admin is logged in and on the registration page",
                when_clause="they enter valid patient details and click Register",
                then_clause="a new patient record is created with a unique MRN",
            ),
            AcceptanceCriterion(
                ac_id="AC-002",
                given_clause="the admin is on the registration page",
                when_clause="they submit the form with a missing required field",
                then_clause="an error message indicates the missing field",
            ),
        ],
        test_scenarios=[
            TestScenario(
                test_id="TEST-001",
                name="Successful patient registration",
                test_type="positive",
                steps="1. Login as admin. 2. Navigate to registration. 3. Fill all fields. 4. Click Register.",
                expected_result="Patient created, MRN displayed, confirmation shown.",
            ),
            TestScenario(
                test_id="TEST-002",
                name="Registration with missing name",
                test_type="negative",
                steps="1. Login as admin. 2. Navigate to registration. 3. Leave name blank. 4. Click Register.",
                expected_result="Error: 'Patient name is required' displayed. No record created.",
            ),
        ],
        priority="must-have",
    )


@pytest.fixture
def sample_compliance_mappings() -> list:
    """Sample compliance mappings."""
    return [
        ComplianceMapping(
            control_id="164.312(a)(1)",
            control_name="Access Control",
            framework="HIPAA",
            coverage_level="full",
            linked_story_ids=["US-001", "US-002"],
            rationale="Patient registration and appointment access require RBAC.",
        ),
        ComplianceMapping(
            control_id="CC6.1",
            control_name="Logical Access Security",
            framework="SOC2",
            coverage_level="partial",
            linked_story_ids=["US-001"],
            rationale="Registration implements access controls for patient data.",
        ),
    ]


@pytest.fixture
def sample_dependency_graph() -> DependencyGraph:
    """Sample dependency graph."""
    return DependencyGraph(
        edges=[
            DependencyEdge(
                from_id="US-002",
                to_id="US-001",
                dependency_type="requires",
                description="Appointment scheduling requires patient to be registered.",
            ),
            DependencyEdge(
                from_id="US-003",
                to_id="US-001",
                dependency_type="requires",
                description="Viewing medical records requires patient record to exist.",
            ),
        ],
        critical_path=["US-001", "US-002", "US-003"],
    )


@pytest.fixture
def id_generator() -> IDGenerator:
    """Fresh IDGenerator instance."""
    return IDGenerator()


# ============ MOCK FIXTURES ============

@pytest.fixture
def mock_llm():
    """Mock ChatOpenAI to avoid real API calls."""
    with patch("langchain_openai.ChatOpenAI") as mock:
        yield mock


@pytest.fixture
def mock_embeddings():
    """Mock SentenceTransformer to avoid model loading."""
    with patch("sentence_transformers.SentenceTransformer") as mock:
        instance = MagicMock()
        instance.encode.return_value = [[0.1] * 384]
        mock.return_value = instance
        yield mock


@pytest.fixture
def mock_chroma():
    """Mock ChromaDB client."""
    with patch("chromadb.Client") as mock:
        collection = MagicMock()
        collection.query.return_value = {
            "documents": [["Sample HIPAA control text."]],
            "metadatas": [[{"source": "hipaa_controls.md"}]],
            "distances": [[0.15]],
        }
        instance = MagicMock()
        instance.get_or_create_collection.return_value = collection
        mock.return_value = instance
        yield mock


# ============ HELPER FUNCTIONS ============

def assert_valid_id(entity_id: str, prefix: str):
    """Assert that an ID follows the expected format (e.g., 'MOD-001')."""
    assert entity_id.startswith(prefix), f"ID '{entity_id}' should start with '{prefix}'"
    parts = entity_id.split("-")
    assert len(parts) == 2, f"ID '{entity_id}' should have format '{prefix}-NNN'"
    assert parts[1].isdigit(), f"ID '{entity_id}' suffix should be numeric"
    assert len(parts[1]) == 3, f"ID '{entity_id}' suffix should be 3 digits"


def assert_state_has_stage(state: AgentState, stage: str):
    """Assert that the state has been through a specific stage."""
    assert state.get("current_stage") == stage, (
        f"Expected stage '{stage}', got '{state.get('current_stage')}'"
    )


def assert_no_errors(state: AgentState):
    """Assert that no errors were logged in the state."""
    errors = state.get("errors", [])
    assert len(errors) == 0, f"State has errors: {errors}"
