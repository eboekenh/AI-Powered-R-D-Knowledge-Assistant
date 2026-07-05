import _bootstrap  # noqa: F401  (must run before rag/utils imports)

import streamlit as st

from rag.qa_chain import answer_question
from rag.vector_store import get_embeddings_backend, get_report_count, get_vector_store
from utils import config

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
    st.markdown("## 🧪 R&D Knowledge Assistant")
    st.caption("Internal Innovation Tool — Chemical Formulations R&D")

    st.divider()
    st.subheader("Knowledge Base Status")

    try:
        _load_index()
        report_count = get_report_count()
        st.metric("Indexed Reports", report_count)
        st.success("Vector database: **Online** (FAISS)")
        st.caption(f"Embeddings backend: {get_embeddings_backend()}")
    except Exception as exc:  # noqa: BLE001
        st.error(f"Vector database failed to initialize: {exc}")
        report_count = 0

    provider = config.resolved_provider()
    provider_labels = {
        "openai": "🟢 OpenAI (live)",
        "gemini": "🟢 Gemini (live)",
        "mock": "🟡 Demo mode (no API key)",
    }
    st.info(f"LLM backend: {provider_labels.get(provider, provider)}")

    st.divider()
    st.subheader("💡 Sample Questions")
    for q in SAMPLE_QUESTIONS:
        if st.button(q, use_container_width=True, key=f"sample_{q}"):
            st.session_state.pending_question = q

    st.divider()
    with st.expander("⚙️ System Architecture Overview"):
        st.markdown(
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
        )

    st.divider()
    st.caption("Pages: Knowledge Assistant · AI Opportunity Explorer · Formulation Recommendation")

# --- Main: Chat interface -------------------------------------------------
st.title("AI-Powered R&D Knowledge Assistant")
st.caption(
    "Ask natural-language questions about past chemical formulation experiments. "
    "Answers are grounded in your company's historical R&D reports, with sources cited."
)

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message["role"] == "assistant" and message.get("result"):
            result = message["result"]
            conf_pct = int(result.confidence * 100)
            conf_label = "High" if conf_pct >= 70 else "Medium" if conf_pct >= 40 else "Low"
            st.progress(min(conf_pct, 100), text=f"Retrieval confidence: {conf_label} ({conf_pct}%)")

            if result.sources:
                with st.expander(f"📄 Source Documents ({len(result.sources)})"):
                    for src in result.sources:
                        st.markdown(
                            f"**{src.report_id}** — {src.project_name}  \n"
                            f"*Category:* {src.category} · *Similarity:* {src.similarity:.2f}"
                        )
                        st.code(src.text, language="markdown")

question = st.chat_input("Ask about past experiments, ingredients, or results...")
if st.session_state.pending_question:
    question = st.session_state.pending_question
    st.session_state.pending_question = None

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Retrieving relevant experiments and generating answer..."):
            result = answer_question(question)
        st.markdown(result.answer)
        conf_pct = int(result.confidence * 100)
        conf_label = "High" if conf_pct >= 70 else "Medium" if conf_pct >= 40 else "Low"
        st.progress(min(conf_pct, 100), text=f"Retrieval confidence: {conf_label} ({conf_pct}%)")

        if result.sources:
            with st.expander(f"📄 Source Documents ({len(result.sources)})"):
                for src in result.sources:
                    st.markdown(
                        f"**{src.report_id}** — {src.project_name}  \n"
                        f"*Category:* {src.category} · *Similarity:* {src.similarity:.2f}"
                    )
                    st.code(src.text, language="markdown")

    st.session_state.messages.append(
        {"role": "assistant", "content": result.answer, "result": result}
    )
