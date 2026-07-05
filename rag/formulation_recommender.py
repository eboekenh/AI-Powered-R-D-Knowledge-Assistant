"""
Formulation Recommendation Prototype.

Given a desired target property, retrieves the most relevant historical
experiments from the FAISS index and asks the LLM to reason over them to
propose a starting-point formulation, always grounded in — and citing —
the retrieved reports.
"""

from __future__ import annotations

from dataclasses import dataclass

from rag.vector_store import similarity_search_with_score
from utils import config, llm_provider

PROPERTY_QUERIES = {
    "High foam stability": "high foam stability foam height foam half-life surfactant",
    "Low viscosity": "low viscosity reduced viscosity viscosity modifier thickener",
    "High scratch resistance": "scratch resistance mar resistance gloss retention coating",
    "High thermal stability": "high thermal stability heat resistance bond strength retention at elevated temperature",
}

PROMPT_TEMPLATE = """You are an AI R&D formulation assistant for a global chemical company. \
A scientist wants a starting-point formulation that achieves: "{target_property}".

Below are excerpts from the most relevant historical experiment reports. Use ONLY \
this information — do not invent ingredients or data not present below.

CONTEXT:
{context}

Propose a starting formulation recommendation with:
1. A short rationale (2-3 sentences) explaining the approach, grounded in the context.
2. A recommended starting ingredient list with approximate concentrations and their role, \
drawn from or adapted from the context.
3. Key risks or trade-offs to validate experimentally.
4. Source Report ID citations for every ingredient choice.
"""


@dataclass
class FormulationRecommendation:
    target_property: str
    recommendation: str
    sources: list
    confidence: float
    provider: str


def _clean_excerpt(text: str) -> str:
    lines = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("|") or set(line) <= {"-", " "}:
            continue
        line = line.lstrip("#").strip().lstrip("-").strip()
        if line.startswith("**Report ID:**") or line.startswith("**Category:**") or line.startswith("**Keywords:**"):
            continue
        lines.append(line)
    return " ".join(lines)


def _mock_recommendation(target_property: str, sources: list) -> str:
    if not sources:
        return "No relevant historical experiments were found for this target property."

    top = sources[0]
    lines = [
        f"**Rationale:** Based on the most similar historical experiment, "
        f"*{top[0].metadata['project_name']}* (Report {top[0].metadata['report_id']}), "
        f"the approach below adapts that formulation as a starting point for "
        f"'{target_property.lower()}'.",
        "",
        "**Suggested starting formulation (adapted from retrieved reports):**",
    ]

    seen_reports = set()
    for doc, _ in sources:
        report_id = doc.metadata["report_id"]
        if report_id in seen_reports:
            continue
        seen_reports.add(report_id)
        project = doc.metadata["project_name"]
        excerpt = _clean_excerpt(doc.page_content)
        lines.append(f"- From **{report_id}** ({project}): {excerpt[:220]}...")

    lines += [
        "",
        "**Key risks / trade-offs to validate experimentally:**",
        "- Confirm compatibility of combined ingredients at pilot scale before full trial.",
        "- Re-verify target property performance, since this recommendation is adapted "
        "from related but not identical formulations.",
        "",
        "**Sources:** " + ", ".join(sorted(seen_reports)),
        "",
        "_(Demo mode: no LLM API key configured — showing retrieval-grounded template "
        "recommendation instead of a fully synthesized one.)_",
    ]
    return "\n".join(lines)


def recommend_formulation(target_property: str, k: int = 4) -> FormulationRecommendation:
    query = PROPERTY_QUERIES.get(target_property, target_property)
    sources = similarity_search_with_score(query, k=k)

    if not sources:
        return FormulationRecommendation(
            target_property=target_property,
            recommendation="No relevant historical experiments were found in the knowledge base.",
            sources=[],
            confidence=0.0,
            provider="none",
        )

    provider = config.resolved_provider()
    confidence = round(sum(s for _, s in sources) / len(sources), 3)

    if provider == "mock":
        return FormulationRecommendation(
            target_property=target_property,
            recommendation=_mock_recommendation(target_property, sources),
            sources=sources,
            confidence=confidence,
            provider="mock",
        )

    context = "\n\n".join(
        f"[Report {doc.metadata['report_id']} — {doc.metadata['project_name']}]\n{doc.page_content}"
        for doc, _ in sources
    )
    prompt = PROMPT_TEMPLATE.format(target_property=target_property, context=context)
    text, used_provider = llm_provider.generate(prompt)

    if used_provider == "mock":
        text = _mock_recommendation(target_property, sources)

    return FormulationRecommendation(
        target_property=target_property,
        recommendation=text,
        sources=sources,
        confidence=confidence,
        provider=used_provider,
    )
