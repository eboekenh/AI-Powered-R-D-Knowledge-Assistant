"""
AI Opportunity Explorer — simulates the analytical output of an AI
Innovation Consultant reviewing an R&D pain point.

In live mode (OpenAI/Gemini configured) the LLM produces the structured
analysis directly. In demo/mock mode, a rule-based template keyed on
challenge keywords produces an equally structured, realistic result so the
page is always fully functional without API keys.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from utils import config, llm_provider

SECTIONS = [
    "PROBLEM_STATEMENT",
    "AI_USE_CASES",
    "BUSINESS_BENEFITS",
    "IMPLEMENTATION_COMPLEXITY",
    "RECOMMENDED_PRIORITY",
    "ESTIMATED_BUSINESS_IMPACT",
]

PROMPT_TEMPLATE = """You are an AI Innovation Consultant specializing in R&D and chemicals. \
A scientist has described the following challenge:

"{challenge}"

Produce a structured innovation opportunity analysis. Respond using EXACTLY these \
section headers, each on its own line as "## HEADER_NAME", followed by the content:

## PROBLEM_STATEMENT
(1-2 sentences reframing the challenge as a clear business problem)

## AI_USE_CASES
(3-4 bullet points, concrete AI/GenAI use cases addressing this challenge in a chemical R&D context)

## BUSINESS_BENEFITS
(3-4 bullet points of tangible business benefits)

## IMPLEMENTATION_COMPLEXITY
(One word: Low, Medium, or High, plus a one-sentence justification)

## RECOMMENDED_PRIORITY
(One word: Low, Medium, or High, plus a one-sentence justification)

## ESTIMATED_BUSINESS_IMPACT
(A concrete, plausible quantitative estimate, e.g. time saved, cost avoided, or cycle-time reduction)
"""


@dataclass
class OpportunityAnalysis:
    problem_statement: str = ""
    ai_use_cases: str = ""
    business_benefits: str = ""
    implementation_complexity: str = ""
    recommended_priority: str = ""
    estimated_business_impact: str = ""
    provider: str = "mock"


# Keyword -> tailored use cases / benefits for the offline template generator.
KEYWORD_LIBRARY: list[tuple[list[str], dict]] = [
    (
        ["duplicat", "repeat", "redo", "same experiment"],
        {
            "use_cases": [
                "Semantic search (RAG) over historical lab reports to surface prior experiments before new work is planned",
                "Automated duplicate-experiment detection that flags high-similarity past trials during project kickoff",
                "AI-generated 'prior art' briefings summarizing everything already tried for a given formulation goal",
            ],
            "benefits": [
                "Reduced redundant lab work and reagent consumption",
                "Faster project kickoff with automatic literature/history briefings",
                "Better institutional memory retention as scientists rotate or leave",
            ],
            "impact": "Estimated 20-30% reduction in duplicated experiments, translating to 400-600 saved lab-hours per year for a mid-sized R&D team.",
            "complexity": "Low",
            "priority": "High",
        },
    ),
    (
        ["search", "find", "locat", "time-consuming", "time consuming", "look for"],
        {
            "use_cases": [
                "Natural-language RAG assistant over all lab reports, SOPs, and technical notes",
                "Auto-tagging and metadata extraction pipeline to make legacy PDF/Word reports searchable",
                "Conversational search with source citation so scientists can trust and verify answers",
            ],
            "benefits": [
                "Dramatic reduction in time spent manually searching shared drives and archives",
                "More consistent reuse of institutional knowledge across sites and teams",
                "Faster onboarding for new scientists unfamiliar with historical projects",
            ],
            "impact": "Estimated 5-8 hours saved per scientist per month on information retrieval tasks.",
            "complexity": "Low",
            "priority": "High",
        },
    ),
    (
        ["formulat", "recipe", "ingredient", "recommend"],
        {
            "use_cases": [
                "Generative formulation recommender that proposes starting-point recipes from similar historical experiments",
                "AI-assisted ingredient substitution suggestions based on desired property targets",
                "Retrieval-augmented reasoning over past formulations to explain why an ingredient was chosen",
            ],
            "benefits": [
                "Faster formulation development cycles with data-backed starting points",
                "Reduced trial-and-error in early-stage formulation work",
                "Better knowledge transfer between senior and junior formulation chemists",
            ],
            "impact": "Estimated 15-25% reduction in formulation development cycle time for new product variants.",
            "complexity": "Medium",
            "priority": "High",
        },
    ),
    (
        ["complian", "regulat", "safety data", "sds", "reach", "fda"],
        {
            "use_cases": [
                "AI compliance assistant that cross-references formulations against regulatory ingredient restrictions",
                "Automated extraction of hazard and regulatory data from safety data sheets",
                "LLM-based drafting support for regulatory submission documentation",
            ],
            "benefits": [
                "Reduced regulatory review cycle time",
                "Lower risk of non-compliant ingredient use reaching later development stages",
                "Freed-up specialist time from manual document cross-referencing",
            ],
            "impact": "Estimated 30-40% reduction in manual regulatory cross-check effort per submission.",
            "complexity": "High",
            "priority": "Medium",
        },
    ),
    (
        ["qualit", "defect", "batch failure", "deviation"],
        {
            "use_cases": [
                "Predictive quality analytics correlating process parameters with defect/deviation history",
                "Anomaly detection on process data to flag at-risk batches before completion",
                "RAG-based root-cause assistant referencing historical deviation reports",
            ],
            "benefits": [
                "Earlier detection of quality risk in production batches",
                "Faster root-cause investigation using historical deviation knowledge",
                "Reduced scrap/rework costs",
            ],
            "impact": "Estimated 10-20% reduction in batch deviation investigation time.",
            "complexity": "High",
            "priority": "Medium",
        },
    ),
    (
        ["supplier", "raw material", "sourcing", "shortage"],
        {
            "use_cases": [
                "AI-assisted raw material substitution engine referencing prior successful substitutions",
                "Supplier risk monitoring combined with formulation impact analysis",
                "Retrieval-augmented assistant to quickly assess formulation impact of a material shortage",
            ],
            "benefits": [
                "Faster response to supply disruptions",
                "Reduced formulation downtime during raw material shortages",
                "Better-informed sourcing decisions grounded in historical performance data",
            ],
            "impact": "Estimated 25% faster response time when qualifying alternative raw materials.",
            "complexity": "Medium",
            "priority": "Medium",
        },
    ),
    (
        ["sustainab", "green", "eco", "carbon", "voc"],
        {
            "use_cases": [
                "AI-assisted green chemistry formulation optimization (e.g. VOC/carbon footprint reduction)",
                "Retrieval-augmented assistant surfacing past low-VOC / sustainable formulation successes",
                "Generative suggestions for sustainable ingredient alternatives with property trade-off analysis",
            ],
            "benefits": [
                "Faster development of sustainability-compliant product lines",
                "Reduced R&D iterations to hit environmental targets",
                "Stronger ESG positioning backed by data-driven formulation choices",
            ],
            "impact": "Estimated 15-20% faster time-to-market for sustainability-driven reformulations.",
            "complexity": "Medium",
            "priority": "Medium",
        },
    ),
]

DEFAULT_ANALYSIS = {
    "use_cases": [
        "Retrieval-augmented generation (RAG) assistant over historical R&D reports with source citation",
        "AI Opportunity scoring to prioritize where generative AI adds the most R&D value",
        "Generative formulation recommendation prototype grounded in prior experiment data",
    ],
    "benefits": [
        "Faster access to institutional knowledge across the R&D organization",
        "Reduced duplicated effort and accelerated formulation development",
        "Improved knowledge transfer between experienced and new scientists",
    ],
    "impact": "Estimated 10-20% improvement in R&D cycle-time efficiency based on comparable industry RAG deployments.",
    "complexity": "Medium",
    "priority": "Medium",
}


def _match_template(challenge: str) -> dict:
    lowered = challenge.lower()
    for keywords, payload in KEYWORD_LIBRARY:
        if any(kw in lowered for kw in keywords):
            return payload
    return DEFAULT_ANALYSIS


def _mock_analysis(challenge: str) -> OpportunityAnalysis:
    payload = _match_template(challenge)
    use_cases_md = "\n".join(f"- {u}" for u in payload["use_cases"])
    benefits_md = "\n".join(f"- {b}" for b in payload["benefits"])

    return OpportunityAnalysis(
        problem_statement=(
            f"Scientists report: \"{challenge.strip()}\" — this reduces R&D throughput and "
            "increases time-to-market while under-utilizing decades of accumulated "
            "experimental knowledge."
        ),
        ai_use_cases=use_cases_md,
        business_benefits=benefits_md,
        implementation_complexity=(
            f"{payload['complexity']} — leverages retrieval-augmented generation over existing "
            "document repositories with limited need for new infrastructure."
        ),
        recommended_priority=(
            f"{payload['priority']} — addresses a recurring, high-frequency pain point with a "
            "well-understood generative AI pattern (RAG)."
        ),
        estimated_business_impact=payload["impact"],
        provider="mock",
    )


def _parse_llm_response(text: str) -> OpportunityAnalysis:
    parsed = {}
    pattern = r"##\s*(" + "|".join(SECTIONS) + r")\s*\n(.*?)(?=\n##\s*(?:" + "|".join(SECTIONS) + r")|\Z)"
    for match in re.finditer(pattern, text, re.DOTALL):
        key = match.group(1).strip()
        parsed[key] = match.group(2).strip()

    return OpportunityAnalysis(
        problem_statement=parsed.get("PROBLEM_STATEMENT", text),
        ai_use_cases=parsed.get("AI_USE_CASES", ""),
        business_benefits=parsed.get("BUSINESS_BENEFITS", ""),
        implementation_complexity=parsed.get("IMPLEMENTATION_COMPLEXITY", ""),
        recommended_priority=parsed.get("RECOMMENDED_PRIORITY", ""),
        estimated_business_impact=parsed.get("ESTIMATED_BUSINESS_IMPACT", ""),
        provider="llm",
    )


def generate_opportunity_analysis(challenge: str) -> OpportunityAnalysis:
    provider = config.resolved_provider()

    if provider == "mock":
        return _mock_analysis(challenge)

    prompt = PROMPT_TEMPLATE.format(challenge=challenge.strip())
    text, used_provider = llm_provider.generate(prompt)

    if used_provider == "mock":
        # The live provider failed and generate() already fell back —
        # prefer our polished template over the generic extractive fallback.
        return _mock_analysis(challenge)

    result = _parse_llm_response(text)
    result.provider = used_provider
    return result
