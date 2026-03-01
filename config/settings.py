"""
Voice-to-Agile MVP — Shared Configuration
==========================================
Central config module used by ALL teams. Loads environment variables
from .env file and provides typed accessors.

Owner: Vijay (Team 1) + Kaustubh (oversight)
Version: 1.0.0
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from project root
PROJECT_ROOT = Path(__file__).parent.parent
load_dotenv(PROJECT_ROOT / ".env")

# ============== API KEYS ==============
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
HF_TOKEN = os.getenv("HF_TOKEN", "")

# ============== MODEL CONFIG ==============
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")

# ============== PATHS ==============
DATABASE_PATH = str(PROJECT_ROOT / "data" / "voice_to_agile.db")
CHROMA_DB_PATH = str(PROJECT_ROOT / "data" / "chroma_db")
CHROMA_PATH = CHROMA_DB_PATH  # Alias for Team 2
KNOWLEDGE_BASE_PATH = str(PROJECT_ROOT / "data" / "knowledge_base")
EVAL_REPORTS_PATH = str(PROJECT_ROOT / "data" / "eval_reports")
PROMPTS_PATH = str(PROJECT_ROOT / "config" / "prompts")

# ============== PIPELINE CONFIG ==============
RAG_TOP_K = int(os.getenv("RAG_TOP_K", "5"))
TOP_K_RESULTS = RAG_TOP_K  # Alias for Team 2
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "500"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "50"))
MAX_INPUT_LENGTH = int(os.getenv("MAX_INPUT_LENGTH", "10000"))
MIN_INPUT_LENGTH = int(os.getenv("MIN_INPUT_LENGTH", "50"))

# ============== LLM TEMPERATURES ==============
RAG_RETRIEVAL_TEMPERATURE = 0.1 # Agent 2: low for factual retrieval
INTAKE_TEMPERATURE = 0.1      # Agent 1: low for consistency
ELICITATION_TEMPERATURE = 0.3 # Agent 3: moderate for variety
SKELETON_TEMPERATURE = 0.3    # Agent 4: moderate for creativity
EXPANSION_TEMPERATURE = 0.3   # Agent 5: moderate for detail
COMPLIANCE_TEMPERATURE = 0.2  # Agent 6: low for accuracy
DEPENDENCIES_TEMPERATURE = 0.2 # Agent 7: low for accuracy
JUDGE_TEMPERATURE = 0.0       # LLM-as-Judge: deterministic

# ============== UI CONFIG ==============
PAGE_TITLE = "Voice-to-Agile"
PAGE_ICON = "🎯"
LAYOUT = "wide"

# ============== AUDIO CONFIG ==============
MAX_AUDIO_SIZE_MB = 25
SUPPORTED_AUDIO_FORMATS = [".mp3", ".wav", ".m4a", ".webm", ".ogg"]


def get_secret(key: str) -> str:
    """Get a secret value, raising error if not set."""
    value = os.getenv(key, "")
    if not value:
        # Try Streamlit secrets as fallback
        try:
            import streamlit as st
            if key in st.secrets:
                return st.secrets[key]
        except Exception:
            pass
        raise ValueError(
            f"Environment variable '{key}' is not set. "
            f"Add it to your .env file or set it in your environment."
        )
    return value


def validate_config() -> dict:
    """Validate configuration and return status report."""
    checks = {
        "OPENAI_API_KEY": bool(OPENAI_API_KEY),
        "HF_TOKEN": bool(HF_TOKEN),
        "LLM_MODEL": LLM_MODEL == "gpt-4o-mini",
        "EMBEDDING_MODEL": EMBEDDING_MODEL == "all-MiniLM-L6-v2",
        "DATABASE_PATH_EXISTS": Path(DATABASE_PATH).parent.exists(),
        "KNOWLEDGE_BASE_EXISTS": Path(KNOWLEDGE_BASE_PATH).exists(),
    }
    return checks


# ============== EXPORTS ==============
__all__ = [
    "OPENAI_API_KEY", "HF_TOKEN", "LLM_MODEL", "EMBEDDING_MODEL",
    "DATABASE_PATH", "CHROMA_DB_PATH", "CHROMA_PATH",
    "KNOWLEDGE_BASE_PATH", "EVAL_REPORTS_PATH", "PROMPTS_PATH",
    "RAG_TOP_K", "TOP_K_RESULTS", "CHUNK_SIZE", "CHUNK_OVERLAP",
    "MAX_INPUT_LENGTH", "MIN_INPUT_LENGTH",
    "INTAKE_TEMPERATURE", "ELICITATION_TEMPERATURE",
    "SKELETON_TEMPERATURE", "EXPANSION_TEMPERATURE",
    "COMPLIANCE_TEMPERATURE", "DEPENDENCIES_TEMPERATURE",
    "JUDGE_TEMPERATURE",
    "PAGE_TITLE", "PAGE_ICON", "LAYOUT",
    "MAX_AUDIO_SIZE_MB", "SUPPORTED_AUDIO_FORMATS",
    "get_secret", "validate_config",
]
