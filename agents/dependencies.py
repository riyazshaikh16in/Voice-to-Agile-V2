"""
Agent 7: Dependencies
======================
Builds dependency graph between modules/stories and identifies critical path.

Owner: Riyaz (Team 3)
Version: 1.0.0
"""

import time
import json
import hashlib
from pathlib import Path

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

from config.settings import OPENAI_API_KEY, LLM_MODEL, DEPENDENCIES_TEMPERATURE, PROMPTS_PATH
from models.schemas import DependencyEdge, DependencyGraph
from models.state import AgentState, update_stage, log_error, log_warning


DEPENDENCIES_SYSTEM_PROMPT = """You are an expert system architect. Analyze user stories and identify dependencies.

DEPENDENCY TYPES:
- requires: A needs B to be completed first (build order)
- blocks: A prevents B from starting until A is done
- related_to: logical connection but no strict ordering

Focus on:
1. Module-level dependencies (which modules must be built first)
2. Story-level dependencies (which stories depend on others)
3. Critical path: the longest chain of "requires" dependencies

Return JSON:
{
  "edges": [
    {"from_id": "MOD-001", "to_id": "MOD-002", "dependency_type": "requires", "description": "User management needed before..."},
    {"from_id": "US-001", "to_id": "US-005", "dependency_type": "blocks", "description": "Login must exist before..."}
  ],
  "critical_path": ["MOD-001", "MOD-003", "MOD-002"]
}"""


def load_prompt(filename: str) -> tuple:
    prompt_path = Path(PROMPTS_PATH) / filename
    if prompt_path.exists():
        content = prompt_path.read_text(encoding="utf-8")
        parts = content.split("---", 2)
        prompt_body = parts[-1].strip() if len(parts) >= 3 else content
        prompt_hash = hashlib.sha256(content.encode()).hexdigest()[:12]
        return prompt_body, prompt_hash
    return DEPENDENCIES_SYSTEM_PROMPT, "default"


def run(state: AgentState) -> AgentState:
    """Execute Agent 7: Dependency Analysis."""
    start_time = time.time()
    state = update_stage(state, "dependencies")

    try:
        skeleton = state.get("backlog_skeleton")
        expanded_stories = state.get("expanded_stories", [])

        if not skeleton:
            state = log_error(state, "Dependencies: No backlog skeleton found")
            return state

        # Build module/story summary
        summary_lines = []
        for mod in skeleton.modules:
            summary_lines.append(f"\nMODULE {mod.module_id}: {mod.name} - {mod.description}")
            for epic in mod.epics:
                summary_lines.append(f"  EPIC {epic.epic_id}: {epic.title}")
                for story in epic.stories:
                    summary_lines.append(
                        f"    {story.story_id}: {story.title} (As a {story.as_a}, I want {story.i_want})"
                    )
        structure_text = "\n".join(summary_lines)

        prompt_text, _ = load_prompt("dependencies.txt")

        llm = ChatOpenAI(
            model=LLM_MODEL,
            api_key=OPENAI_API_KEY,
            temperature=DEPENDENCIES_TEMPERATURE,
        ).bind(response_format={"type": "json_object"})

        prompt = ChatPromptTemplate.from_messages([
            ("system", prompt_text.replace("{", "{{").replace("}", "}}")),
            ("human", """Analyze dependencies in this backlog:

{structure}

Identify:
1. Module-level dependencies (which modules must be built first)
2. Key story-level dependencies
3. Critical path (longest requires chain)

Return JSON with edges and critical_path."""),
        ])

        chain = prompt | llm
        response = chain.invoke({"structure": structure_text})
        data = json.loads(response.content)

        # Parse edges
        edges = []
        for e_data in data.get("edges", []):
            dep_type = e_data.get("dependency_type", "related_to")
            if dep_type not in ("requires", "blocks", "related_to"):
                dep_type = "related_to"
            edge = DependencyEdge(
                from_id=e_data.get("from_id", ""),
                to_id=e_data.get("to_id", ""),
                dependency_type=dep_type,
                description=e_data.get("description", ""),
            )
            edges.append(edge)

        critical_path = data.get("critical_path", [])

        graph = DependencyGraph(
            edges=edges,
            critical_path=critical_path,
        )

        state["dependency_graph"] = graph
        print(f"Dependencies: {len(edges)} edges, critical path: {' -> '.join(critical_path[:5])}")

    except Exception as e:
        state = log_error(state, f"Dependencies failed: {str(e)}")
        state["dependency_graph"] = DependencyGraph(edges=[], critical_path=[])
        print(f"Dependencies ERROR: {e}")

    if "stage_timings" not in state:
        state["stage_timings"] = {}
    state["stage_timings"]["dependencies"] = time.time() - start_time
    return state


__all__ = ["run"]