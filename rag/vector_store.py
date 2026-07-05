"""
Builds and loads the FAISS vector index used for semantic retrieval.

Embeddings are generated locally so the knowledge base can be indexed and
searched with zero API keys and zero per-query cost. Only the final
answer-generation step (see rag/qa_chain.py) calls out to a cloud LLM (or
falls back to a mock generator).

Two local embedding backends are supported:
  1. sentence-transformers (semantic, preferred) — requires downloading a
     small model from Hugging Face on first run.
  2. TF-IDF (lexical fallback) — pure local computation via scikit-learn,
     used automatically when the sentence-transformers model can't be
     downloaded (e.g. on a locked-down corporate network with no
     Hugging Face access). This mirrors a realistic constraint for many
     enterprise R&D networks and keeps the app fully functional offline.
"""

from __future__ import annotations

import os

from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings

from rag.document_loader import chunk_reports, load_reports
from utils import config

_embeddings = None
_embeddings_backend = None
_vector_store = None
_report_count = 0


class TfidfEmbeddings(Embeddings):
    """Local, dependency-light lexical embedding fallback (no network calls)."""

    def __init__(self, corpus_texts: list[str]):
        from sklearn.feature_extraction.text import TfidfVectorizer

        self.vectorizer = TfidfVectorizer(max_features=2048, stop_words="english")
        self.vectorizer.fit(corpus_texts or [""])

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return self.vectorizer.transform(texts).toarray().tolist()

    def embed_query(self, text: str) -> list[float]:
        return self.vectorizer.transform([text]).toarray()[0].tolist()


def _load_all_chunk_texts() -> list[str]:
    reports = load_reports()
    return [c.text for c in chunk_reports(reports)]


def get_embeddings(corpus_texts: list[str] | None = None) -> Embeddings:
    """Return the active embeddings backend, preferring semantic embeddings
    and transparently falling back to TF-IDF if the model can't be reached."""
    global _embeddings, _embeddings_backend
    if _embeddings is not None:
        return _embeddings

    corpus_texts = corpus_texts if corpus_texts is not None else _load_all_chunk_texts()

    try:
        from langchain_community.embeddings import HuggingFaceEmbeddings

        candidate = HuggingFaceEmbeddings(model_name=config.EMBEDDING_MODEL)
        candidate.embed_query("connectivity check")  # forces download/load now
        _embeddings = candidate
        _embeddings_backend = "sentence-transformers (semantic)"
    except Exception:
        _embeddings = TfidfEmbeddings(corpus_texts)
        _embeddings_backend = "TF-IDF (offline fallback — no model registry access)"

    return _embeddings


def get_embeddings_backend() -> str:
    return _embeddings_backend or "not initialized"


def _build_index() -> FAISS:
    reports = load_reports()
    global _report_count
    _report_count = len(reports)

    chunks = chunk_reports(reports)
    documents = [
        Document(
            page_content=chunk.text,
            metadata={
                "report_id": chunk.report_id,
                "project_name": chunk.project_name,
                "category": chunk.category,
                "source_file": chunk.source_file,
            },
        )
        for chunk in chunks
    ]

    embeddings = get_embeddings([c.text for c in chunks])
    store = FAISS.from_documents(documents, embeddings)
    os.makedirs(config.INDEX_DIR, exist_ok=True)
    store.save_local(config.INDEX_DIR)
    return store


def get_vector_store(force_rebuild: bool = False) -> FAISS:
    """Load the FAISS index from disk, building it on first run."""
    global _vector_store, _report_count

    if _vector_store is not None and not force_rebuild:
        return _vector_store

    index_file = os.path.join(config.INDEX_DIR, "index.faiss")
    if not force_rebuild and os.path.exists(index_file):
        _vector_store = FAISS.load_local(
            config.INDEX_DIR,
            get_embeddings(),
            allow_dangerous_deserialization=True,
        )
        _report_count = len(load_reports())
    else:
        _vector_store = _build_index()

    return _vector_store


def get_report_count() -> int:
    global _report_count
    if _report_count == 0:
        _report_count = len(load_reports())
    return _report_count


def similarity_search_with_score(query: str, k: int = None):
    """Return (Document, similarity_score) tuples, higher score = more relevant."""
    k = k or config.TOP_K
    store = get_vector_store()
    # FAISS returns L2 distance; convert to a 0-1 similarity-like score for display.
    results = store.similarity_search_with_score(query, k=k)
    converted = []
    for doc, distance in results:
        similarity = 1 / (1 + distance)
        converted.append((doc, similarity))
    return converted
