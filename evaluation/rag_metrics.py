"""
RAG Evaluation Metrics for Voice-to-Agile MVP.
=================================================
Owner: Mahendra (Team 4)
Version: 1.0.0

Additional metrics beyond LLM-as-Judge.
Uses embedding similarity for semantic comparison.
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass

import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

from config.settings import EMBEDDING_MODEL


@dataclass
class RAGMetrics:
    """RAG system evaluation metrics."""

    retrieval_precision: float   # Relevant chunks / Retrieved chunks
    retrieval_recall: float      # Retrieved relevant / All relevant
    answer_similarity: float     # Similarity to expected answer
    context_utilization: float   # How much context is used in answer
    chunk_relevance_scores: List[float]


class RAGEvaluator:
    """
    Evaluator for RAG system performance.
    Uses embedding similarity for semantic comparison.
    """

    def __init__(self, model_name: str = EMBEDDING_MODEL):
        """
        Initialize evaluator with embedding model.

        Args:
            model_name: SentenceTransformer model name
        """
        self.model = SentenceTransformer(model_name)

    def calculate_similarity(self, text1: str, text2: str) -> float:
        """
        Calculate semantic similarity between two texts.

        Args:
            text1: First text
            text2: Second text

        Returns:
            Cosine similarity score (0 to 1)
        """
        embeddings = self.model.encode([text1, text2])
        similarity = cosine_similarity([embeddings[0]], [embeddings[1]])[0][0]
        return float(similarity)

    def evaluate_retrieval(
        self,
        query: str,
        retrieved_chunks: List[str],
        relevance_threshold: float = 0.5,
    ) -> Dict[str, Any]:
        """
        Evaluate retrieval quality.

        Args:
            query: Original query
            retrieved_chunks: List of retrieved text chunks
            relevance_threshold: Similarity threshold for "relevant"

        Returns:
            Dict with retrieval metrics
        """
        if not retrieved_chunks:
            return {
                "num_chunks": 0,
                "relevant_chunks": 0,
                "avg_relevance": 0.0,
                "max_relevance": 0.0,
                "min_relevance": 0.0,
                "chunk_scores": [],
            }

        # Calculate relevance score for each chunk
        query_embedding = self.model.encode([query])[0]
        chunk_embeddings = self.model.encode(retrieved_chunks)

        scores = []
        for chunk_emb in chunk_embeddings:
            similarity = cosine_similarity(
                [query_embedding], [chunk_emb]
            )[0][0]
            scores.append(float(similarity))

        relevant_count = sum(1 for s in scores if s >= relevance_threshold)

        return {
            "num_chunks": len(retrieved_chunks),
            "relevant_chunks": relevant_count,
            "avg_relevance": float(np.mean(scores)),
            "max_relevance": float(max(scores)),
            "min_relevance": float(min(scores)),
            "chunk_scores": scores,
        }

    def evaluate_answer(
        self,
        answer: str,
        context: str,
        expected_answer: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Evaluate answer quality.

        Args:
            answer: Generated answer
            context: Retrieved context
            expected_answer: Optional expected answer for comparison

        Returns:
            Dict with answer metrics
        """
        metrics = {}

        # Context utilization: how similar is answer to context?
        metrics["context_similarity"] = self.calculate_similarity(answer, context)

        # Answer length ratio to context
        metrics["length_ratio"] = len(answer) / max(len(context), 1)

        # If expected answer provided, compare
        if expected_answer:
            metrics["answer_similarity"] = self.calculate_similarity(
                answer, expected_answer
            )

        # Check for common quality indicators
        metrics["has_structure"] = any(
            marker in answer
            for marker in ["1.", "2.", "-", "•", "First", "Second"]
        )

        return metrics

    def full_evaluation(
        self,
        query: str,
        retrieved_chunks: List[str],
        answer: str,
        expected_answer: Optional[str] = None,
    ) -> RAGMetrics:
        """
        Run full RAG evaluation.

        Args:
            query: Original query
            retrieved_chunks: Retrieved context chunks
            answer: Generated answer
            expected_answer: Optional expected answer

        Returns:
            RAGMetrics object
        """
        # Evaluate retrieval
        retrieval_metrics = self.evaluate_retrieval(query, retrieved_chunks)

        # Evaluate answer
        context = " ".join(retrieved_chunks)
        answer_metrics = self.evaluate_answer(answer, context, expected_answer)

        # Calculate precision (simplified)
        precision = retrieval_metrics["relevant_chunks"] / max(
            retrieval_metrics["num_chunks"], 1
        )

        return RAGMetrics(
            retrieval_precision=precision,
            retrieval_recall=0.0,  # Would need ground truth
            answer_similarity=answer_metrics.get("answer_similarity", 0.0),
            context_utilization=answer_metrics["context_similarity"],
            chunk_relevance_scores=retrieval_metrics["chunk_scores"],
        )


# Export
__all__ = ["RAGMetrics", "RAGEvaluator"]
