"""Central configuration for paths, model names, and environment variables."""

import os

from dotenv import load_dotenv

load_dotenv()

# --- Paths -------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
REPORTS_DIR = os.path.join(DATA_DIR, "reports")
INDEX_DIR = os.path.join(DATA_DIR, "faiss_index")

# --- LLM provider --------------------------------------------------------
# "openai", "gemini", or "mock" (no API key needed, deterministic offline demo).
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "mock").lower()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")

# --- Embeddings ----------------------------------------------------------
# Local, free, no API key required — keeps retrieval fully functional even
# in demo/offline mode. Only text *generation* depends on a cloud LLM.
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")

# --- RAG parameters --------------------------------------------------------
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "800"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "120"))
TOP_K = int(os.getenv("TOP_K", "4"))


def resolved_provider() -> str:
    """Return the LLM provider that will actually be used, downgrading to
    'mock' if the configured provider is missing its API key."""
    if LLM_PROVIDER == "openai" and OPENAI_API_KEY:
        return "openai"
    if LLM_PROVIDER == "gemini" and GOOGLE_API_KEY:
        return "gemini"
    return "mock"
