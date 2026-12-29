import _bootstrap  # noqa: F401  (must run before rag/utils imports)

import streamlit as st

from rag.qa_chain import answer_question
from rag.vector_store import get_embeddings_backend, get_report_count, get_vector_store
from utils import config
from utils.language import choose_language, is_german, t

st.set_page_config(
    page_title="AI-Powered R&D Knowledge Assistant",
    page_icon="🧪",
    layout="wide",
)

SAMPLE_QUESTIONS = [
    "Have we previously tested formulations with high foam stability?",
    "Which ingredients improved viscosity?",
    "Show experiments related to scratch resistance.",
    "What formulations achieved low pH and high stability?",
]

if "messages" not in st.session_state:
    st.session_state.messages = []
if "pending_question" not in st.session_state:
    st.session_state.pending_question = None


@st.cache_resource(show_spinner="Building knowledge base index (first run only)...")
def _load_index():
    get_vector_store()
    return True


# --- Sidebar -----------------------------------------------------------
with st.sidebar:
    choose_language()
    st.markdown(t("## 🧪 R&D Knowledge Assistant"))
    st.caption(t("Prototype for chemical formulations R&D"))
    if is_german():
        st.caption("Die Berichte und die Antworten sind auf Englisch.")

    st.divider()
    st.subheader(t("Knowledge Base Status"))

    try:
        _load_index()
        report_count = get_report_count()
        st.metric(t("Indexed Reports"), report_count)
        st.success(t("Vector database: **Online** (FAISS)"))
        st.caption(t("Embeddings: {name}", name=get_embeddings_backend()))
    except Exception as exc:  # noqa: BLE001
        st.error(t("Vector database failed to initialize: {error}", error=exc))
        report_count = 0

    provider = config.resolved_provider()
    provider_labels = {
        "openai": t("🟢 OpenAI (live)"),
        "gemini": t("🟢 Gemini (live)"),
        "mock": t("🟡 Demo mode (no API key)"),
    }
    st.info(t("Language model: {name}", name=provider_labels.get(provider, provider)))

    st.divider()
    st.subheader(t("💡 Sample Questions"))
    for q in SAMPLE_QUESTIONS:
        if st.button(q, use_container_width=True, key=f"sample_{q}"):
            st.session_state.pending_question = q

    st.divider()
    with st.expander(t("⚙️ System Architecture Overview")):
        st.markdown(t(
            """
**Retrieval-Augmented Generation (RAG) Pipeline**

1. **Document Loading** — 20 R&D reports (Markdown) loaded from `data/reports/`
2. **Chunking** — `RecursiveCharacterTextSplitter` (LangChain)
3. **Embeddings** — local `sentence-transformers/all-MiniLM-L6-v2`
4. **Indexing** — FAISS similarity search index
5. **Retrieval** — top-k semantically similar chunks per query
6. **Generation** — OpenAI / Gemini LLM (or offline demo fallback)
7. **Citation** — every answer references source Report IDs

The assistant answers **only** from retrieved company documents and never
fabricates data outside the retrieved context.
            """
        ))

    st.divider()
    st.caption(t("Pages: Knowledge Assistant · AI Opportunity Explorer · Formulation Recommendation"))

# --- Main: Chat interface -------------------------------------------------
st.title(t("AI-Powered R&D Knowledge Assistant"))
st.caption(t(
    "Ask natural-language questions about past chemical formulation experiments. "
    "Answers are grounded in your company's historical R&D reports, with sources cited."
))

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message["role"] == "assistant" and message.get("result"):
            result = message["result"]
            conf_pct = int(result.confidence * 100)
            conf_label = t("High" if conf_pct >= 70 else "Medium" if conf_pct >= 40 else "Low")
            st.progress(min(conf_pct, 100), text=t("Retrieval confidence: {label} ({percent}%)", label=conf_label, percent=conf_pct))

            if result.sources:
                with st.expander(t("📄 Source Documents ({n})", n=len(result.sources))):
                    for src in result.sources:
                        st.markdown(
                            f"**{src.report_id}** — {src.project_name}  \n"
                            f"*{t('Category')}:* {src.category} · *{t('Similarity')}:* {src.similarity:.2f}"
                        )
                        st.code(src.text, language="markdown")

question = st.chat_input(t("Ask about past experiments, ingredients, or results..."))
if st.session_state.pending_question:
    question = st.session_state.pending_question
    st.session_state.pending_question = None

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner(t("Retrieving relevant experiments and generating answer...")):
            result = answer_question(question)
        st.markdown(result.answer)
        conf_pct = int(result.confidence * 100)
        conf_label = t("High" if conf_pct >= 70 else "Medium" if conf_pct >= 40 else "Low")
        st.progress(min(conf_pct, 100), text=t("Retrieval confidence: {label} ({percent}%)", label=conf_label, percent=conf_pct))

        if result.sources:
            with st.expander(t("📄 Source Documents ({n})", n=len(result.sources))):
                for src in result.sources:
                    st.markdown(
                        f"**{src.report_id}** — {src.project_name}  \n"
                        f"*{t('Category')}:* {src.category} · *{t('Similarity')}:* {src.similarity:.2f}"
                    )
                    st.code(src.text, language="markdown")

    st.session_state.messages.append(
        {"role": "assistant", "content": result.answer, "result": result}
    )
