"""
Document Chunker for RAG Knowledge Base.
==========================================
Splits markdown documents into overlapping chunks for embedding.

Owner: Raushan (Team 2)
Version: 1.0.0
"""

import os
import hashlib
from typing import List, Dict
from pathlib import Path

from config.settings import KNOWLEDGE_BASE_PATH, CHUNK_SIZE, CHUNK_OVERLAP


class Chunk:
    """Represents a text chunk from a document."""

    def __init__(self, content: str, source: str, chunk_index: int, metadata: Dict = None):
        self.content = content
        self.source = source
        self.chunk_index = chunk_index
        self.metadata = metadata or {}
        self.chunk_id = hashlib.md5(
            f"{source}:{chunk_index}:{content[:50]}".encode()
        ).hexdigest()

    def to_dict(self) -> Dict:
        return {
            "content": self.content,
            "source": self.source,
            "chunk_index": self.chunk_index,
            "chunk_id": self.chunk_id,
            "metadata": self.metadata,
        }


def chunk_text(
    text: str,
    chunk_size: int = None,
    chunk_overlap: int = None,
) -> List[str]:
    """
    Split text into overlapping chunks.

    Args:
        text: Input text
        chunk_size: Maximum characters per chunk (default from config)
        chunk_overlap: Overlap between chunks (default from config)

    Returns:
        List of text chunks
    """
    chunk_size = chunk_size or CHUNK_SIZE
    chunk_overlap = chunk_overlap or CHUNK_OVERLAP

    if len(text) <= chunk_size:
        return [text.strip()] if text.strip() else []

    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size

        # Try to break at paragraph boundary
        if end < len(text):
            para_break = text.rfind("\n\n", start, end)
            if para_break > start + chunk_size // 2:
                end = para_break + 2

            # Otherwise try sentence boundary
            elif end < len(text):
                for sep in [". ", ".\n", "! ", "? "]:
                    sent_break = text.rfind(sep, start, end)
                    if sent_break > start + chunk_size // 2:
                        end = sent_break + len(sep)
                        break

        chunk_text_str = text[start:end].strip()
        if chunk_text_str:
            chunks.append(chunk_text_str)

        start = end - chunk_overlap
        if start >= len(text):
            break

    return chunks


def chunk_markdown_file(file_path: str) -> List[Chunk]:
    """
    Chunk a markdown file preserving section context.

    Args:
        file_path: Path to markdown file

    Returns:
        List of Chunk objects
    """
    path = Path(file_path)
    if not path.exists():
        return []

    text = path.read_text(encoding="utf-8")
    source = path.stem  # filename without extension

    # Split by top-level headers first
    sections = []
    current_section = ""
    current_header = source

    for line in text.split("\n"):
        if line.startswith("# ") or line.startswith("## "):
            if current_section.strip():
                sections.append((current_header, current_section.strip()))
            current_header = line.lstrip("#").strip()
            current_section = line + "\n"
        else:
            current_section += line + "\n"

    if current_section.strip():
        sections.append((current_header, current_section.strip()))

    # Chunk each section
    chunks = []
    chunk_index = 0
    for header, section_text in sections:
        text_chunks = chunk_text(section_text)
        for tc in text_chunks:
            chunk = Chunk(
                content=tc,
                source=source,
                chunk_index=chunk_index,
                metadata={"section": header, "file": path.name},
            )
            chunks.append(chunk)
            chunk_index += 1

    return chunks


def load_all_documents(knowledge_base_path: str = None) -> List[Chunk]:
    """
    Load and chunk all markdown files from knowledge base directory.

    Args:
        knowledge_base_path: Path to knowledge base directory

    Returns:
        List of all Chunk objects
    """
    kb_path = knowledge_base_path or KNOWLEDGE_BASE_PATH
    if not os.path.exists(kb_path):
        print(f"Chunker: Knowledge base path not found: {kb_path}")
        return []

    all_chunks = []
    for filename in sorted(os.listdir(kb_path)):
        if filename.endswith(".md"):
            file_path = os.path.join(kb_path, filename)
            chunks = chunk_markdown_file(file_path)
            all_chunks.extend(chunks)
            print(f"Chunker: {filename} → {len(chunks)} chunks")

    print(f"Chunker: Total {len(all_chunks)} chunks from {kb_path}")
    return all_chunks


__all__ = ["Chunk", "chunk_text", "chunk_markdown_file", "load_all_documents"]
