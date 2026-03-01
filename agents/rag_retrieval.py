"""
Agent 2: RAG Retrieval
=======================
Enriches ProblemBrief with knowledge base context using ChromaDB.

Owner: Raushan (Team 2)
Version: 1.0.0
"""

import time
import hashlib
from pathlib import Path

from config.settings import (
    OPENAI_API_KEY, LLM_MODEL, RAG_RETRIEVAL_TEMPERATURE, PROMPTS_PATH,
    CHROMA_DB_PATH, RAG_TOP_K,
)
from models.schemas import RetrievedChunk, EnrichedContext
from models.state import AgentState, update_stage, log_error, log_warning


RAG_SYSTEM_PROMPT = """You are a knowledge retrieval assistant. Given a problem brief and 
retrieved context chunks from the knowledge base, synthesize them into an enriched context.
Identify domain patterns and best practices that are relevant to the user's requirements."""


def load_prompt(filename: str) -> tuple:
    """Load prompt from file with SHA-256 hash tracking."""
    prompt_path = Path(PROMPTS_PATH) / filename
    if prompt_path.exists():
        content = prompt_path.read_text(encoding="utf-8")
        parts = content.split("---", 2)
        prompt_body = parts[-1].strip() if len(parts) >= 3 else content
        prompt_hash = hashlib.sha256(content.encode()).hexdigest()[:12]
        return prompt_body, prompt_hash
    return RAG_SYSTEM_PROMPT, "default"


def _query_chroma(query_texts: list, n_results: int = None) -> list:
    """
    Query ChromaDB for relevant chunks.

    Args:
        query_texts: List of query strings
        n_results: Number of results per query

    Returns:
        List of RetrievedChunk objects
    """
    if n_results is None:
        n_results = RAG_TOP_K

    try:
        import chromadb
        from chromadb.config import Settings as ChromaSettings

        client = chromadb.PersistentClient(
            path=CHROMA_DB_PATH,
            settings=ChromaSettings(anonymized_telemetry=False),
        )

        # Get or create collection
        try:
            collection = client.get_collection("knowledge_base")
        except Exception:
            # Collection doesn't exist yet — return empty
            print("RAG: ChromaDB collection 'knowledge_base' not found. Returning empty context.")
            return []

        results = collection.query(
            query_texts=query_texts,
            n_results=n_results,
            include=["documents", "metadatas", "distances"],
        )

        chunks = []
        seen_contents = set()

        for i, docs in enumerate(results.get("documents", [])):
            metadatas = results.get("metadatas", [[]])[i]
            distances = results.get("distances", [[]])[i]

            for j, doc in enumerate(docs):
                # Deduplicate
                doc_hash = hashlib.md5(doc.encode()).hexdigest()
                if doc_hash in seen_contents:
                    continue
                seen_contents.add(doc_hash)

                metadata = metadatas[j] if j < len(metadatas) else {}
                distance = distances[j] if j < len(distances) else 1.0
                relevance = max(0.0, 1.0 - distance)

                chunk = RetrievedChunk(
                    content=doc,
                    source=metadata.get("source", "knowledge_base"),
                    relevance_score=round(relevance, 4),
                    metadata=metadata,
                )
                chunks.append(chunk)

        # Sort by relevance
        chunks.sort(key=lambda c: c.relevance_score, reverse=True)
        return chunks[:n_results]

    except ImportError:
        print("RAG: chromadb not installed. Returning empty context.")
        return []
    except Exception as e:
        print(f"RAG: ChromaDB query failed: {e}")
        return []


def run(state: AgentState) -> AgentState:
    """
    Execute Agent 2: RAG Retrieval.
    Enriches ProblemBrief with knowledge base context.

    Args:
        state: Current state with problem_brief

    Returns:
        Updated state with enriched_context
    """
    start_time = time.time()
    state = update_stage(state, "rag_retrieval")

    try:
        problem_brief = state.get("problem_brief")
        if not problem_brief:
            state = log_error(state, "RAG: No problem brief found")
            return state

        # Build queries from problem brief
        queries = [
            f"{problem_brief.domain_name} best practices",
            f"user stories for {' '.join(problem_brief.functional_areas[:3])}",
        ]

        # Add compliance-specific queries
        for hint in problem_brief.compliance_hints:
            queries.append(f"{hint} compliance requirements")

        # Add domain entity queries
        if problem_brief.business_entities:
            queries.append(
                f"data model for {' '.join(problem_brief.business_entities[:3])}"
            )

        # Query ChromaDB
        chunks = _query_chroma(queries, n_results=RAG_TOP_K)

        # Build domain patterns from chunks
        domain_patterns = []
        for chunk in chunks[:3]:
            if chunk.relevance_score > 0.5:
                domain_patterns.append(
                    f"[{chunk.source}] {chunk.content[:150]}..."
                )

        # Create enriched context
        enriched = EnrichedContext(
            problem_brief=problem_brief,
            retrieved_chunks=chunks,
            domain_patterns=domain_patterns,
        )

        state["enriched_context"] = enriched

        print(f"RAG: Retrieved {len(chunks)} chunks from knowledge base")
        for chunk in chunks[:3]:
            print(f"  - [{chunk.source}] relevance={chunk.relevance_score:.3f}: {chunk.content[:80]}...")

        if not chunks:
            state = log_warning(
                state,
                "RAG: No relevant chunks found. Pipeline will continue with problem brief only.",
            )

    except Exception as e:
        state = log_error(state, f"RAG retrieval failed: {str(e)}")
        # Create minimal enriched context so pipeline can continue
        problem_brief = state.get("problem_brief")
        if problem_brief:
            state["enriched_context"] = EnrichedContext(
                problem_brief=problem_brief,
                retrieved_chunks=[],
                domain_patterns=[],
            )
        print(f"RAG ERROR: {e}")

    if "stage_timings" not in state:
        state["stage_timings"] = {}
    state["stage_timings"]["rag_retrieval"] = time.time() - start_time
    return state


__all__ = ["run"]