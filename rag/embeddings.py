"""
Embedding Manager for RAG Pipeline.
=====================================
Generates embeddings using sentence-transformers and indexes into ChromaDB.

Owner: Raushan (Team 2)
Version: 1.0.0
"""

import os
from typing import List, Optional

from config.settings import CHROMA_DB_PATH, EMBEDDING_MODEL, KNOWLEDGE_BASE_PATH
from rag.chunker import Chunk, load_all_documents


class EmbeddingManager:
    """
    Manages embedding generation and ChromaDB indexing.

    Usage:
        manager = EmbeddingManager()
        manager.build_index()  # Index all knowledge base docs
    """

    def __init__(
        self,
        chroma_path: str = None,
        model_name: str = None,
        collection_name: str = "knowledge_base",
    ):
        self.chroma_path = chroma_path or CHROMA_DB_PATH
        self.model_name = model_name or EMBEDDING_MODEL
        self.collection_name = collection_name
        self._model = None
        self._client = None
        self._collection = None

    @property
    def model(self):
        """Lazy-load the embedding model."""
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer
                self._model = SentenceTransformer(self.model_name)
                print(f"Embeddings: Loaded model '{self.model_name}'")
            except ImportError:
                raise ImportError(
                    "sentence-transformers not installed. "
                    "Run: pip install sentence-transformers==2.2.0"
                )
        return self._model

    @property
    def client(self):
        """Lazy-load ChromaDB client."""
        if self._client is None:
            try:
                import chromadb
                from chromadb.config import Settings as ChromaSettings

                os.makedirs(self.chroma_path, exist_ok=True)
                self._client = chromadb.PersistentClient(
                    path=self.chroma_path,
                    settings=ChromaSettings(anonymized_telemetry=False),
                )
                print(f"Embeddings: ChromaDB client at '{self.chroma_path}'")
            except ImportError:
                raise ImportError(
                    "chromadb not installed. Run: pip install chromadb==0.5.0"
                )
        return self._client

    @property
    def collection(self):
        """Get or create ChromaDB collection."""
        if self._collection is None:
            self._collection = self.client.get_or_create_collection(
                name=self.collection_name,
                metadata={"hnsw:space": "cosine"},
            )
        return self._collection

    def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for a list of texts.

        Args:
            texts: List of text strings

        Returns:
            List of embedding vectors
        """
        embeddings = self.model.encode(texts, show_progress_bar=True)
        return embeddings.tolist()

    def index_chunks(self, chunks: List[Chunk]) -> int:
        """
        Index chunks into ChromaDB.

        Args:
            chunks: List of Chunk objects

        Returns:
            Number of chunks indexed
        """
        if not chunks:
            return 0

        # Prepare batch data
        ids = [chunk.chunk_id for chunk in chunks]
        documents = [chunk.content for chunk in chunks]
        metadatas = [
            {
                "source": chunk.source,
                "chunk_index": chunk.chunk_index,
                **{k: str(v) for k, v in chunk.metadata.items()},
            }
            for chunk in chunks
        ]

        # Generate embeddings
        print(f"Embeddings: Generating embeddings for {len(chunks)} chunks...")
        embeddings = self.generate_embeddings(documents)

        # Upsert into ChromaDB (handles duplicates)
        batch_size = 100
        indexed = 0
        for i in range(0, len(chunks), batch_size):
            end = min(i + batch_size, len(chunks))
            self.collection.upsert(
                ids=ids[i:end],
                documents=documents[i:end],
                embeddings=embeddings[i:end],
                metadatas=metadatas[i:end],
            )
            indexed += end - i
            print(f"Embeddings: Indexed {indexed}/{len(chunks)} chunks")

        return indexed

    def build_index(self, knowledge_base_path: str = None) -> int:
        """
        Build complete index from knowledge base directory.

        Args:
            knowledge_base_path: Path to knowledge base markdown files

        Returns:
            Number of chunks indexed
        """
        kb_path = knowledge_base_path or KNOWLEDGE_BASE_PATH
        print(f"Embeddings: Building index from '{kb_path}'")

        chunks = load_all_documents(kb_path)
        if not chunks:
            print("Embeddings: No documents found to index")
            return 0

        count = self.index_chunks(chunks)
        print(f"Embeddings: Index built with {count} chunks")
        return count

    def query(self, query_text: str, n_results: int = 5) -> List[dict]:
        """
        Query the index for relevant chunks.

        Args:
            query_text: Search query
            n_results: Number of results

        Returns:
            List of result dicts with content, source, score
        """
        query_embedding = self.generate_embeddings([query_text])

        results = self.collection.query(
            query_embeddings=query_embedding,
            n_results=n_results,
            include=["documents", "metadatas", "distances"],
        )

        output = []
        if results["documents"]:
            for i, doc in enumerate(results["documents"][0]):
                metadata = results["metadatas"][0][i] if results["metadatas"] else {}
                distance = results["distances"][0][i] if results["distances"] else 1.0
                output.append({
                    "content": doc,
                    "source": metadata.get("source", "unknown"),
                    "relevance_score": round(max(0.0, 1.0 - distance), 4),
                    "metadata": metadata,
                })
        return output

    def get_collection_stats(self) -> dict:
        """Get statistics about the current collection."""
        return {
            "name": self.collection_name,
            "count": self.collection.count(),
            "path": self.chroma_path,
        }

    def reset_index(self):
        """Delete and recreate the collection."""
        self.client.delete_collection(self.collection_name)
        self._collection = None
        print(f"Embeddings: Collection '{self.collection_name}' reset")


def build_knowledge_base():
    """Convenience function to build the knowledge base index."""
    manager = EmbeddingManager()
    return manager.build_index()


__all__ = ["EmbeddingManager", "build_knowledge_base"]
