"""
Agent 4: Skeleton
==================
This agent generates the initial backlog skeleton with:
- Modules (3-5): High-level functional areas
- Epics (2-3 per module): Groups of related stories
- Stories (3-5 per epic): User stories in As a/I want/So that format

Owner: Vijay (Team 1)
Version: 1.0.0
"""

import time
import json
import hashlib
from typing import List
from pathlib import Path

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

from config.settings import OPENAI_API_KEY, LLM_MODEL, SKELETON_TEMPERATURE, PROMPTS_PATH
from models.schemas import (
    IDGenerator, Module, Epic, StoryStub, BacklogSkeleton,
)
from models.state import AgentState, update_stage, log_error, log_warning


SKELETON_SYSTEM_PROMPT = """You are an expert Agile product owner and backlog creator.

TASK: Generate a complete backlog skeleton based on the problem brief and context.

STRUCTURE REQUIREMENTS:
1. Create 3-5 MODULES (high-level functional areas)
2. Each module has 2-3 EPICS (groups of related stories)
3. Each epic has 3-5 USER STORIES

USER STORY FORMAT:
- Title: Short descriptive title (5-10 words)
- As a: [user persona from the problem brief]
- I want: [specific goal/action - be concrete]
- So that: [business value/benefit]

GUIDELINES:
- Cover all functional areas from the problem brief
- Include stories for each user persona
- Consider compliance requirements (add security/audit stories if HIPAA/SOC2 mentioned)
- Balance stories across modules
- Make stories independent where possible
- Stories should be estimable (not too large)

OUTPUT: Return a valid JSON structure with modules, epics, and stories."""


def load_prompt(filename: str) -> tuple:
    """Load prompt from file with SHA-256 hash tracking."""
    prompt_path = Path(PROMPTS_PATH) / filename
    if prompt_path.exists():
        content = prompt_path.read_text(encoding="utf-8")
        parts = content.split("---", 2)
        prompt_body = parts[-1].strip() if len(parts) >= 3 else content
        prompt_hash = hashlib.sha256(content.encode()).hexdigest()[:12]
        return prompt_body, prompt_hash
    return SKELETON_SYSTEM_PROMPT, "default"


def create_skeleton_chain():
    """Create the LangChain for skeleton generation."""
    llm = ChatOpenAI(
        model=LLM_MODEL,
        api_key=OPENAI_API_KEY,
        temperature=SKELETON_TEMPERATURE,
    ).bind(response_format={"type": "json_object"})

    prompt_text, _ = load_prompt("skeleton.txt")

    prompt = ChatPromptTemplate.from_messages([
        ("system", prompt_text.replace("{", "{{").replace("}", "}}")),
        ("human", """Generate a backlog skeleton for:

DOMAIN: {domain_name}
BUSINESS ENTITIES: {entities}
USER PERSONAS: {personas}
FUNCTIONAL AREAS: {areas}
CONSTRAINTS: {constraints}
COMPLIANCE REQUIREMENTS: {compliance}
ADDITIONAL CONTEXT FROM KNOWLEDGE BASE: {rag_context}
USER CLARIFICATIONS: {user_answers}

Generate JSON with this structure:
{{
  "modules": [
    {{
      "name": "Module Name",
      "description": "Module description",
      "epics": [
        {{
          "title": "Epic Title",
          "description": "Epic description",
          "stories": [
            {{
              "title": "Story Title",
              "as_a": "user persona",
              "i_want": "goal",
              "so_that": "benefit"
            }}
          ]
        }}
      ]
    }}
  ]
}}"""),
    ])
    return prompt | llm


def parse_skeleton_response(response_text: str, id_gen: IDGenerator) -> BacklogSkeleton:
    """
    Parse LLM JSON response into BacklogSkeleton.

    Args:
        response_text: JSON string from LLM
        id_gen: IDGenerator instance

    Returns:
        BacklogSkeleton with proper IDs
    """
    data = json.loads(response_text)
    modules = []
    total_stories = 0

    for mod_data in data.get("modules", []):
        epics = []
        for epic_data in mod_data.get("epics", []):
            stories = []
            for story_data in epic_data.get("stories", []):
                story = StoryStub(
                    story_id=id_gen.next_story_id(),
                    title=story_data.get("title", "Untitled Story"),
                    as_a=story_data.get("as_a", "User"),
                    i_want=story_data.get("i_want", "accomplish a task"),
                    so_that=story_data.get("so_that", "I can achieve value"),
                )
                stories.append(story)
                total_stories += 1

            epic = Epic(
                epic_id=id_gen.next_epic_id(),
                title=epic_data.get("title", "Untitled Epic"),
                description=epic_data.get("description", ""),
                stories=stories,
            )
            epics.append(epic)

        module = Module(
            module_id=id_gen.next_module_id(),
            name=mod_data.get("name", "Untitled Module"),
            description=mod_data.get("description", ""),
            epics=epics,
        )
        modules.append(module)

    return BacklogSkeleton(modules=modules, total_stories=total_stories)


def run(state: AgentState) -> AgentState:
    """
    Execute Agent 4: Skeleton Generation.

    Args:
        state: Current state with enriched_context

    Returns:
        Updated state with backlog_skeleton
    """
    start_time = time.time()
    state = update_stage(state, "skeleton")

    try:
        # Get context
        enriched_context = state.get("enriched_context")
        problem_brief = state.get("problem_brief")

        if not problem_brief:
            if enriched_context and enriched_context.problem_brief:
                problem_brief = enriched_context.problem_brief
            else:
                state = log_error(state, "Skeleton: No problem brief found")
                return state

        # Prepare RAG context
        rag_context = ""
        if enriched_context and enriched_context.retrieved_chunks:
            rag_context = "\n\n".join([
                f"[{chunk.source}]: {chunk.content}"
                for chunk in enriched_context.retrieved_chunks[:5]
            ])

        # Prepare user answers
        user_answers = state.get("user_answers", {})
        answers_text = "\n".join([
            f"Q: {qid} A: {answer}"
            for qid, answer in user_answers.items()
        ]) if user_answers else "No additional clarifications provided."

        # Load prompt hash
        _, prompt_hash = load_prompt("skeleton.txt")

        # Create chain and invoke
        chain = create_skeleton_chain()
        response = chain.invoke({
            "domain_name": problem_brief.domain_name,
            "entities": ", ".join(problem_brief.business_entities),
            "personas": ", ".join(problem_brief.user_personas),
            "areas": ", ".join(problem_brief.functional_areas),
            "constraints": ", ".join(problem_brief.constraints) or "None specified",
            "compliance": ", ".join(problem_brief.compliance_hints) or "None specified",
            "rag_context": rag_context or "No additional context available.",
            "user_answers": answers_text,
        })

        # Parse response
        id_gen = IDGenerator()
        skeleton = parse_skeleton_response(response.content, id_gen)

        # Validate skeleton
        if not skeleton.modules:
            state = log_error(state, "Skeleton: No modules generated")
            return state

        if skeleton.total_stories < 5:
            state = log_warning(
                state, f"Skeleton: Only {skeleton.total_stories} stories generated"
            )

        # Store in state
        state["backlog_skeleton"] = skeleton

        # Log success
        print(f"Skeleton: Generated {len(skeleton.modules)} modules")
        print(f"Skeleton: Total {skeleton.total_stories} stories")
        for mod in skeleton.modules:
            print(f"  - {mod.module_id}: {mod.name} ({sum(len(e.stories) for e in mod.epics)} stories)")

    except json.JSONDecodeError as e:
        state = log_error(state, f"Skeleton: Failed to parse JSON: {e}")
    except Exception as e:
        state = log_error(state, f"Skeleton failed: {str(e)}")
        print(f"Skeleton ERROR: {e}")

    # Record timing
    if "stage_timings" not in state:
        state["stage_timings"] = {}
    state["stage_timings"]["skeleton"] = time.time() - start_time
    return state


# Export
__all__ = ["run", "create_skeleton_chain", "parse_skeleton_response"]