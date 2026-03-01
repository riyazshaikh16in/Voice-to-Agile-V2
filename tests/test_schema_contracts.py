"""
Schema Contract Tests for Voice-to-Agile MVP.
================================================
Owner: Shamim (Team 4)
Version: 1.0.0

Contract tests validate that ALL agent outputs match Pydantic schemas.
These are the GO/NO-GO gate tests that Shamim signs off on.
"""

import re
import pytest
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


# ============ ID FORMAT PATTERNS ============
ID_PATTERNS = {
    "module": re.compile(r"^MOD-\d{3}$"),
    "epic": re.compile(r"^EPIC-\d{3}$"),
    "story": re.compile(r"^US-\d{3}$"),
    "ac": re.compile(r"^AC-\d{3}$"),
    "test": re.compile(r"^TEST-\d{3}$"),
}


class TestIDGenerator:
    """Test IDGenerator produces correct format IDs."""

    def test_module_id_format(self, id_generator):
        mid = id_generator.next_module_id()
        assert ID_PATTERNS["module"].match(mid), f"Invalid module ID: {mid}"

    def test_epic_id_format(self, id_generator):
        eid = id_generator.next_epic_id()
        assert ID_PATTERNS["epic"].match(eid), f"Invalid epic ID: {eid}"

    def test_story_id_format(self, id_generator):
        sid = id_generator.next_story_id()
        assert ID_PATTERNS["story"].match(sid), f"Invalid story ID: {sid}"

    def test_ac_id_format(self, id_generator):
        aid = id_generator.next_ac_id()
        assert ID_PATTERNS["ac"].match(aid), f"Invalid AC ID: {aid}"

    def test_test_id_format(self, id_generator):
        tid = id_generator.next_test_id()
        assert ID_PATTERNS["test"].match(tid), f"Invalid test ID: {tid}"

    def test_ids_increment_sequentially(self, id_generator):
        assert id_generator.next_story_id() == "US-001"
        assert id_generator.next_story_id() == "US-002"
        assert id_generator.next_story_id() == "US-003"

    def test_counters_are_independent(self, id_generator):
        assert id_generator.next_module_id() == "MOD-001"
        assert id_generator.next_epic_id() == "EPIC-001"
        assert id_generator.next_story_id() == "US-001"
        assert id_generator.next_module_id() == "MOD-002"


class TestProblemBriefContract:
    """Validate ProblemBrief schema contracts."""

    def test_valid_problem_brief(self, sample_problem_brief):
        assert isinstance(sample_problem_brief, ProblemBrief)
        assert sample_problem_brief.domain_name == "Hospital Management System"

    def test_minimum_entities_required(self):
        with pytest.raises(Exception):
            ProblemBrief(
                domain_name="Test",
                business_entities=[],  # min_length=1 violated
                user_personas=["Admin"],
                functional_areas=["Core"],
            )

    def test_minimum_personas_required(self):
        with pytest.raises(Exception):
            ProblemBrief(
                domain_name="Test",
                business_entities=["Entity"],
                user_personas=[],  # min_length=1 violated
                functional_areas=["Core"],
            )

    def test_constraints_optional(self):
        pb = ProblemBrief(
            domain_name="Test",
            business_entities=["Entity"],
            user_personas=["User"],
            functional_areas=["Core"],
        )
        assert pb.constraints == []

    def test_compliance_hints_optional(self):
        pb = ProblemBrief(
            domain_name="Test",
            business_entities=["Entity"],
            user_personas=["User"],
            functional_areas=["Core"],
        )
        assert pb.compliance_hints == []

    def test_serialization_roundtrip(self, sample_problem_brief):
        data = sample_problem_brief.model_dump()
        reconstructed = ProblemBrief(**data)
        assert reconstructed == sample_problem_brief

    def test_json_roundtrip(self, sample_problem_brief):
        json_str = sample_problem_brief.model_dump_json()
        reconstructed = ProblemBrief.model_validate_json(json_str)
        assert reconstructed == sample_problem_brief


class TestRetrievedChunkContract:
    """Validate RetrievedChunk schema."""

    def test_valid_chunk(self, sample_retrieved_chunks):
        chunk = sample_retrieved_chunks[0]
        assert isinstance(chunk, RetrievedChunk)
        assert 0 <= chunk.relevance_score <= 1

    def test_relevance_score_bounds(self):
        with pytest.raises(Exception):
            RetrievedChunk(
                content="Test",
                source="test.md",
                relevance_score=1.5,  # max is 1.0
            )

    def test_relevance_score_negative(self):
        with pytest.raises(Exception):
            RetrievedChunk(
                content="Test",
                source="test.md",
                relevance_score=-0.1,  # min is 0.0
            )


class TestEnrichedContextContract:
    """Validate EnrichedContext schema."""

    def test_valid_enriched_context(self, sample_enriched_context):
        assert isinstance(sample_enriched_context, EnrichedContext)
        assert isinstance(sample_enriched_context.problem_brief, ProblemBrief)
        assert len(sample_enriched_context.retrieved_chunks) > 0


class TestClarificationQuestionContract:
    """Validate ClarificationQuestion schema."""

    def test_valid_question(self, sample_clarification_questions):
        q = sample_clarification_questions[0]
        assert isinstance(q, ClarificationQuestion)
        assert q.category in ("scope", "priority", "technical", "compliance")

    def test_invalid_category_rejected(self):
        with pytest.raises(Exception):
            ClarificationQuestion(
                question="Test?",
                category="invalid_category",
            )


class TestBacklogSkeletonContract:
    """Validate BacklogSkeleton and nested models."""

    def test_valid_skeleton(self, sample_backlog_skeleton):
        assert isinstance(sample_backlog_skeleton, BacklogSkeleton)
        assert sample_backlog_skeleton.total_stories == 3

    def test_modules_have_epics(self, sample_backlog_skeleton):
        for module in sample_backlog_skeleton.modules:
            assert isinstance(module, Module)
            assert ID_PATTERNS["module"].match(module.module_id)
            for epic in module.epics:
                assert isinstance(epic, Epic)
                assert ID_PATTERNS["epic"].match(epic.epic_id)

    def test_stories_in_epics(self, sample_backlog_skeleton):
        for module in sample_backlog_skeleton.modules:
            for epic in module.epics:
                for story in epic.stories:
                    assert isinstance(story, StoryStub)
                    assert ID_PATTERNS["story"].match(story.story_id)
                    assert story.as_a  # Not empty
                    assert story.i_want  # Not empty
                    assert story.so_that  # Not empty

    def test_generated_at_is_datetime(self, sample_backlog_skeleton):
        assert isinstance(sample_backlog_skeleton.generated_at, datetime)

    def test_all_ids_follow_convention(self, sample_backlog_skeleton):
        """IDs must match: MOD-xxx, EPIC-xxx, US-xxx."""
        for module in sample_backlog_skeleton.modules:
            assert ID_PATTERNS["module"].match(module.module_id), (
                f"Module ID '{module.module_id}' does not match MOD-NNN"
            )
            for epic in module.epics:
                assert ID_PATTERNS["epic"].match(epic.epic_id), (
                    f"Epic ID '{epic.epic_id}' does not match EPIC-NNN"
                )
                for story in epic.stories:
                    assert ID_PATTERNS["story"].match(story.story_id), (
                        f"Story ID '{story.story_id}' does not match US-NNN"
                    )


class TestExpandedStoryContract:
    """Validate ExpandedStory with AC and tests."""

    def test_valid_expanded_story(self, sample_expanded_story):
        assert isinstance(sample_expanded_story, ExpandedStory)
        assert len(sample_expanded_story.acceptance_criteria) >= 1
        assert len(sample_expanded_story.test_scenarios) >= 1

    def test_acceptance_criteria_format(self, sample_expanded_story):
        for ac in sample_expanded_story.acceptance_criteria:
            assert isinstance(ac, AcceptanceCriterion)
            assert ac.given_clause  # Not empty
            assert ac.when_clause  # Not empty
            assert ac.then_clause  # Not empty

    def test_test_scenario_types(self, sample_expanded_story):
        valid_types = {"positive", "negative", "boundary", "integration"}
        for ts in sample_expanded_story.test_scenarios:
            assert isinstance(ts, TestScenario)
            assert ts.test_type in valid_types

    def test_priority_values(self):
        valid_priorities = {"must-have", "should-have", "could-have", "wont-have"}
        for priority in valid_priorities:
            story = ExpandedStory(
                story_stub=StoryStub(
                    story_id="US-001",
                    title="Test",
                    as_a="User",
                    i_want="test",
                    so_that="testing",
                ),
                full_description="Test description",
                priority=priority,
            )
            assert story.priority == priority

    def test_invalid_priority_rejected(self):
        with pytest.raises(Exception):
            ExpandedStory(
                story_stub=StoryStub(
                    story_id="US-001",
                    title="Test",
                    as_a="User",
                    i_want="test",
                    so_that="testing",
                ),
                full_description="Test",
                priority="high",  # Invalid — must be MoSCoW
            )


class TestComplianceMappingContract:
    """Validate ComplianceMapping schema."""

    def test_valid_mapping(self, sample_compliance_mappings):
        m = sample_compliance_mappings[0]
        assert isinstance(m, ComplianceMapping)
        assert m.framework in ("HIPAA", "SOC2", "GDPR", "ISO27001")

    def test_coverage_levels(self):
        for level in ("full", "partial", "none"):
            cm = ComplianceMapping(
                control_id="TEST-001",
                control_name="Test Control",
                framework="HIPAA",
                coverage_level=level,
            )
            assert cm.coverage_level == level

    def test_invalid_coverage_rejected(self):
        with pytest.raises(Exception):
            ComplianceMapping(
                control_id="TEST-001",
                control_name="Test Control",
                framework="HIPAA",
                coverage_level="medium",  # Invalid
            )


class TestDependencyGraphContract:
    """Validate DependencyGraph schema."""

    def test_valid_graph(self, sample_dependency_graph):
        assert isinstance(sample_dependency_graph, DependencyGraph)
        assert len(sample_dependency_graph.edges) > 0

    def test_dependency_types(self):
        for dep_type in ("requires", "blocks", "related_to"):
            edge = DependencyEdge(
                from_id="US-001",
                to_id="US-002",
                dependency_type=dep_type,
            )
            assert edge.dependency_type == dep_type

    def test_invalid_dependency_type(self):
        with pytest.raises(Exception):
            DependencyEdge(
                from_id="US-001",
                to_id="US-002",
                dependency_type="depends_on",  # Invalid
            )

    def test_critical_path_ordered(self, sample_dependency_graph):
        assert isinstance(sample_dependency_graph.critical_path, list)
        assert len(sample_dependency_graph.critical_path) > 0


class TestAllModelsImportable:
    """Verify that all 14 Pydantic models are importable and instantiable."""

    def test_all_14_models_exist(self):
        models = [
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
        ]
        assert len(models) == 14, f"Expected 14 models, got {len(models)}"
        for model_cls in models:
            assert hasattr(model_cls, "model_fields"), (
                f"{model_cls.__name__} is not a valid Pydantic v2 model"
            )
