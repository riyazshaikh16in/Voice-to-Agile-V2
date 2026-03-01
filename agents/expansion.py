"""
Agent 5: Expansion
===================
Expands StoryStubs into full ExpandedStories with acceptance criteria
(Given-When-Then) and test scenarios.

Owner: Dr. Michael (Team 3)
Version: 1.0.0
"""

import time
import json
import hashlib
from pathlib import Path

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

from config.settings import OPENAI_API_KEY, LLM_MODEL, EXPANSION_TEMPERATURE, PROMPTS_PATH
from models.schemas import (
    IDGenerator, AcceptanceCriterion, TestScenario, ExpandedStory,
)
from models.state import AgentState, update_stage, log_error, log_warning


EXPANSION_SYSTEM_PROMPT = """You are an expert Agile business analyst. Expand each user story with:

1. FULL DESCRIPTION: 2-3 sentence detailed description
2. ACCEPTANCE CRITERIA (2-3 per story): Use Given-When-Then format:
   - Given: precondition/context
   - When: action performed
   - Then: expected outcome
3. TEST SCENARIOS (1-2 per story):
   - name: descriptive test name
   - test_type: positive|negative|boundary|integration
   - steps: numbered test steps
   - expected_result: what should happen
4. PRIORITY: must-have|should-have|could-have|wont-have (MoSCoW)

Return JSON:
{
  "full_description": "...",
  "acceptance_criteria": [{"given_clause": "...", "when_clause": "...", "then_clause": "..."}],
  "test_scenarios": [{"name": "...", "test_type": "positive", "steps": "...", "expected_result": "..."}],
  "priority": "must-have"
}"""


def load_prompt(filename: str) -> tuple:
    prompt_path = Path(PROMPTS_PATH) / filename
    if prompt_path.exists():
        content = prompt_path.read_text(encoding="utf-8")
        parts = content.split("---", 2)
        prompt_body = parts[-1].strip() if len(parts) >= 3 else content
        prompt_hash = hashlib.sha256(content.encode()).hexdigest()[:12]
        return prompt_body, prompt_hash
    return EXPANSION_SYSTEM_PROMPT, "default"


def run(state: AgentState) -> AgentState:
    """
    Execute Agent 5: Expansion.
    Expands all story stubs into full stories with AC and tests.
    """
    start_time = time.time()
    state = update_stage(state, "expansion")

    try:
        skeleton = state.get("backlog_skeleton")
        if not skeleton:
            state = log_error(state, "Expansion: No backlog skeleton found")
            return state

        # Collect all story stubs
        all_stubs = []
        for mod in skeleton.modules:
            for epic in mod.epics:
                for story in epic.stories:
                    all_stubs.append(story)

        state["total_stories_to_expand"] = len(all_stubs)
        state["expansion_progress"] = 0

        prompt_text, _ = load_prompt("expansion.txt")

        llm = ChatOpenAI(
            model=LLM_MODEL,
            api_key=OPENAI_API_KEY,
            temperature=EXPANSION_TEMPERATURE,
        ).bind(response_format={"type": "json_object"})

        # Escape curly braces in the system prompt so LangChain
        # doesn't interpret JSON examples as template variables
        safe_prompt = prompt_text.replace("{", "{{").replace("}", "}}")

        prompt = ChatPromptTemplate.from_messages([
            ("system", safe_prompt),
            ("human", """Expand this user story:

STORY ID: {story_id}
TITLE: {title}
AS A: {as_a}
I WANT: {i_want}
SO THAT: {so_that}
DOMAIN CONTEXT: {domain}
COMPLIANCE: {compliance}

Return JSON with full_description, acceptance_criteria, test_scenarios, priority."""),
        ])

        chain = prompt | llm
        id_gen = IDGenerator()
        expanded_stories = []
        problem_brief = state.get("problem_brief")
        domain = problem_brief.domain_name if problem_brief else "Unknown"
        compliance = ", ".join(problem_brief.compliance_hints) if problem_brief else "None"

        for i, stub in enumerate(all_stubs):
            try:
                response = chain.invoke({
                    "story_id": stub.story_id,
                    "title": stub.title,
                    "as_a": stub.as_a,
                    "i_want": stub.i_want,
                    "so_that": stub.so_that,
                    "domain": domain,
                    "compliance": compliance,
                })

                data = json.loads(response.content)

                # Build acceptance criteria
                ac_list = []
                for ac_data in data.get("acceptance_criteria", [])[:3]:
                    # Handle multiple key formats from LLM
                    given = (
                        ac_data.get("given_clause")
                        or ac_data.get("given")
                        or ac_data.get("Given")
                        or ""
                    )
                    when = (
                        ac_data.get("when_clause")
                        or ac_data.get("when")
                        or ac_data.get("When")
                        or ""
                    )
                    then = (
                        ac_data.get("then_clause")
                        or ac_data.get("then")
                        or ac_data.get("Then")
                        or ""
                    )
                    ac_id = ac_data.get("ac_id") or id_gen.next_ac_id()
                    ac_list.append(AcceptanceCriterion(
                        ac_id=ac_id,
                        given_clause=given,
                        when_clause=when,
                        then_clause=then,
                    ))

                # Build test scenarios (1 per AC = 3 tests)
                test_list = []
                for t_data in data.get("test_scenarios", [])[:3]:
                    test_type = t_data.get("test_type", "positive")
                    if test_type not in ("positive", "negative", "boundary", "integration"):
                        test_type = "positive"
                    test_list.append(TestScenario(
                        test_id=id_gen.next_test_id(),
                        linked_ac_id=t_data.get("linked_ac_id", ""),
                        name=t_data.get("name", "Test"),
                        test_type=test_type,
                        steps=t_data.get("steps", ""),
                        expected_result=t_data.get("expected_result", ""),
                    ))

                priority = data.get("priority", "should-have")
                if priority not in ("must-have", "should-have", "could-have", "wont-have"):
                    priority = "should-have"

                expanded = ExpandedStory(
                    story_stub=stub,
                    full_description=data.get("full_description", ""),
                    acceptance_criteria=ac_list,
                    test_scenarios=test_list,
                    priority=priority,
                )
                expanded_stories.append(expanded)
                state["expansion_progress"] = i + 1
                print(f"  Expanded {stub.story_id}: {stub.title} ({len(ac_list)} AC, {len(test_list)} tests)")

            except Exception as e:
                state = log_warning(state, f"Expansion: Failed to expand {stub.story_id}: {e}")
                # Create minimal expanded story on error
                expanded_stories.append(ExpandedStory(
                    story_stub=stub,
                    full_description=f"{stub.as_a} wants to {stub.i_want} so that {stub.so_that}",
                    acceptance_criteria=[],
                    test_scenarios=[],
                    priority="should-have",
                ))

        state["expanded_stories"] = expanded_stories
        print(f"Expansion: Expanded {len(expanded_stories)} stories")

    except Exception as e:
        state = log_error(state, f"Expansion failed: {str(e)}")
        print(f"Expansion ERROR: {e}")

    if "stage_timings" not in state:
        state["stage_timings"] = {}
    state["stage_timings"]["expansion"] = time.time() - start_time
    return state


__all__ = ["run"]