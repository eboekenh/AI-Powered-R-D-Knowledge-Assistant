"""
LLM provider abstraction.

Supports OpenAI and Google Gemini as generation backends, selected via the
LLM_PROVIDER environment variable. If no API key is configured for the
selected provider, the app transparently falls back to a deterministic
"mock" generator so the demo always runs end-to-end without any keys.

Embeddings are handled separately (see rag/vector_store.py) using a local
sentence-transformers model, so retrieval works identically regardless of
which generation backend is active.
"""

from __future__ import annotations

from utils import config


class LLMUnavailableError(RuntimeError):
    """Raised when a cloud provider is configured but the call fails."""


def _call_openai(prompt: str) -> str:
    from openai import OpenAI

    client = OpenAI(api_key=config.OPENAI_API_KEY)
    response = client.chat.completions.create(
        model=config.OPENAI_MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
    )
    return response.choices[0].message.content.strip()


def _call_gemini(prompt: str) -> str:
    import google.generativeai as genai

    genai.configure(api_key=config.GOOGLE_API_KEY)
    model = genai.GenerativeModel(config.GEMINI_MODEL)
    response = model.generate_content(prompt)
    return response.text.strip()


def _mock_completion(prompt: str) -> str:
    """
    Deterministic, extractive fallback used when no API key is configured.

    It does not call any external service. Instead it lightly restructures
    the context that was already retrieved by FAISS (passed inside the
    prompt) so the demo remains fully functional and honest about the fact
    that it is running without a live LLM.
    """
    marker = "CONTEXT:"
    if marker in prompt:
        context = prompt.split(marker, 1)[1]
    else:
        context = prompt

    snippets = []
    for raw_line in context.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("|") or set(line) <= {"-", " "}:
            continue
        line = line.lstrip("#").strip().lstrip("-").strip()
        snippets.append(line)
    bullet_lines = [s for s in snippets if len(s) > 20][:5]

    if not bullet_lines:
        return (
            "No relevant information was found in the retrieved reports for this "
            "question. (Demo mode: no LLM API key configured — showing extractive "
            "fallback response.)"
        )

    summary = "\n".join(f"- {b}" for b in bullet_lines)
    return (
        "**[Demo mode — no LLM API key configured, showing extractive summary "
        "of retrieved passages]**\n\n"
        f"{summary}\n\n"
        "Set OPENAI_API_KEY or GOOGLE_API_KEY and LLM_PROVIDER in your .env file "
        "for a fully synthesized, natural-language answer."
    )


def generate(prompt: str) -> tuple[str, str]:
    """
    Generate a completion for the given prompt.

    Returns a tuple of (answer_text, provider_used) so the UI can display
    which backend actually produced the answer.
    """
    provider = config.resolved_provider()

    try:
        if provider == "openai":
            return _call_openai(prompt), "openai"
        if provider == "gemini":
            return _call_gemini(prompt), "gemini"
    except Exception as exc:  # noqa: BLE001 - surface any provider failure as a fallback
        fallback = _mock_completion(prompt)
        return (
            f"{fallback}\n\n_(Provider '{provider}' raised an error and was "
            f"bypassed: {exc})_",
            "mock",
        )

    return _mock_completion(prompt), "mock"
