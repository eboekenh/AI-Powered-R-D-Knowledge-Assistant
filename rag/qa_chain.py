"""
Retrieval-augmented answer generation with mandatory source citation.

The prompt is deliberately strict: the model must answer only from the
retrieved context and must say so explicitly when the context does not
contain an answer, rather than inventing one.
"""

from __future__ import annotations

from dataclasses import dataclass

from rag.vector_store import similarity_search_with_score
from utils import config, llm_provider

SYSTEM_INSTRUCTIONS = """You are an internal R&D Knowledge Assistant for a global chemical \
company. You answer scientists' questions using ONLY the experiment report excerpts \
provided in the CONTEXT below.

Rules:
1. Never invent data, ingredients, or results that are not present in the context.
2. If the context does not contain enough information to answer, say so clearly \
instead of guessing.
3. Always cite the Report ID(s) your answer is based on, e.g. (Source: RD-2023-001).
4. Be concise and scientific in tone, suitable for a chemist reading quickly.
"""


@dataclass
class RetrievedSource:
    report_id: str
    project_name: str
    category: str
    text: str
    similarity: float


@dataclass
class AnswerResult:
    answer: str
    sources: list[RetrievedSource]
    confidence: float
    provider: str


def _build_prompt(question: str, sources: list[RetrievedSource]) -> str:
    context_blocks = "\n\n".join(
        f"[Report {s.report_id} — {s.project_name}]\n{s.text}" for s in sources
    )
    return (
        f"{SYSTEM_INSTRUCTIONS}\n\n"
        f"CONTEXT:\n{context_blocks}\n\n"
        f"QUESTION: {question}\n\n"
        f"ANSWER (cite Report IDs):"
    )


def answer_question(question: str, k: int = None) -> AnswerResult:
    k = k or config.TOP_K
    results = similarity_search_with_score(question, k=k)

    sources = [
        RetrievedSource(
            report_id=doc.metadata["report_id"],
            project_name=doc.metadata["project_name"],
            category=doc.metadata["category"],
            text=doc.page_content,
            similarity=similarity,
        )
        for doc, similarity in results
    ]

    if not sources:
        return AnswerResult(
            answer="No relevant reports were found in the knowledge base for this question.",
            sources=[],
            confidence=0.0,
            provider="none",
        )

    prompt = _build_prompt(question, sources)
    answer_text, provider = llm_provider.generate(prompt)

    confidence = sum(s.similarity for s in sources) / len(sources)

    return AnswerResult(
        answer=answer_text,
        sources=sources,
        confidence=round(confidence, 3),
        provider=provider,
    )
