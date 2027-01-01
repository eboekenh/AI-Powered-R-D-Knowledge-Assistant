# AI-Powered R&D Knowledge Assistant for Chemical Formulations

A proof-of-concept internal innovation tool showing how generative AI (RAG)
can help chemical R&D scientists retrieve historical experiments, avoid
duplicated work, and accelerate formulation development.

**Live demo:** [ecems-rd-knowledge-assistant.streamlit.app](https://ecems-rd-knowledge-assistant.streamlit.app). It runs without a language model and shows passages from the reports it found.

> **Demo asleep?** Streamlit puts the app to sleep after 12 hours without visitors. Click **"Yes, get this app back up!"** and it opens after a short wait.

## 1. Business Problem

A global chemical company has accumulated years of laboratory reports,
formulation documents, experiment summaries, and technical notes. Scientists
routinely re-run experiments that were already performed years earlier
simply because prior results are buried in shared drives, PDFs, and
individual memory — not searchable in natural language.

This costs:
- Wasted lab hours and reagents on duplicated experiments
- Slower formulation development cycles
- Loss of institutional knowledge as scientists rotate or leave
- Inconsistent reuse of past learnings across sites/teams

This assistant lets a scientist ask questions like *"Have we previously
tested formulations with high foam stability?"* in plain language and get an
answer grounded in, and cited from, the company's own historical reports —
never a hallucinated answer.

## 2. Architecture

                       ┌─────────────────────────┐
                       │   data/reports/*.md      │
                       │  (20 R&D experiment      │
                       │   reports, generated)    │
                       └────────────┬─────────────┘
                                    │  1. Load
                                    ▼
                       ┌─────────────────────────┐
                       │  RecursiveCharacterText  │
                       │  Splitter (chunking)     │
                       └────────────┬─────────────┘
                                    │  2. Chunk
                                    ▼
                       ┌─────────────────────────┐
                       │ sentence-transformers    │
                       │ all-MiniLM-L6-v2         │
                       │ (local embeddings)       │
                       └────────────┬─────────────┘
                                    │  3. Embed
                                    ▼
                       ┌─────────────────────────┐
                       │      FAISS Index         │
                       │  (semantic vector store) │
                       └────────────┬─────────────┘
                                    │  4. Retrieve top-k
                                    ▼
   User question ──▶  Retrieval  ──▶  Prompt with grounded context
                                    │  5. Generate (strict, cite sources)
                                    ▼
                       ┌─────────────────────────┐
                       │  OpenAI / Gemini LLM     │
                       │  (or offline mock mode)  │
                       └────────────┬─────────────┘
                                    │  6. Answer + Report ID citations
                                    ▼
                       ┌─────────────────────────┐
                       │   Streamlit UI (chat,    │
                       │   sources, confidence)   │
                       └─────────────────────────┘

**Design decision — hybrid embeddings/generation split:** embeddings use a
local `sentence-transformers` model (free, no API key, deterministic),
while only the final answer-generation step calls a cloud LLM. This keeps
the retrieval layer fully functional and demoable even without any API
keys, which also mirrors a realistic cost-conscious enterprise RAG design.

**Offline demo mode:** if no `OPENAI_API_KEY` / `GOOGLE_API_KEY` is set (or a
provider call fails), the app automatically falls back to a deterministic,
retrieval-grounded template response instead of crashing — so the whole
app, including the Opportunity Explorer and Formulation Recommender, is
always fully demoable.


## 3. Features

### 💬 Knowledge Assistant (`app/Home.py`)
- Natural-language chat over 20 historical R&D reports
- Retrieval-augmented generation — answers **only** from retrieved reports
- Every answer cites source Report IDs
- Expandable source document viewer with retrieved chunks
- Retrieval confidence indicator
- Sidebar: report count, vector DB status, sample questions, architecture overview

### 🚀 AI Opportunity Explorer (`app/pages/1_🚀_AI_Opportunity_Explorer.py`)
Enter an R&D pain point (e.g. *"We spend too much time repeating
experiments"*) and receive a consultant-style structured analysis:
- Problem Statement
- Potential AI Use Cases
- Business Benefits
- Implementation Complexity
- Recommended Priority
- Estimated Business Impact

### 🧬 Formulation Recommendation Prototype (`app/pages/2_🧬_Formulation_Recommendation.py`)
Select a target property (High foam stability, Low viscosity, High scratch
resistance, High thermal stability). The system retrieves the most similar
historical experiments and proposes a starting formulation with rationale,
risks/trade-offs, and source citations.

---

## 4. Project Structure

```
app/
  Home.py                      # Main chat entry point (streamlit run app/Home.py)
  _bootstrap.py                # Ensures project root is importable
  pages/
    1_🚀_AI_Opportunity_Explorer.py
    2_🧬_Formulation_Recommendation.py
data/
  generate_reports.py          # Generates the 20 fictional R&D reports
  reports/                     # 20 generated Markdown experiment reports
rag/
  document_loader.py           # Load + chunk reports
  vector_store.py              # FAISS index build/load + similarity search
  qa_chain.py                  # Retrieval + grounded generation + citations
  opportunity_explorer.py      # AI Opportunity Explorer logic
  formulation_recommender.py   # Formulation Recommendation logic
utils/
  config.py                    # Paths, env vars, RAG parameters
  llm_provider.py               # OpenAI/Gemini/mock LLM abstraction
requirements.txt
README.md
.env.example
```

## 5. Installation

```bash
# 1. Clone and enter the project
cd AI-Powered--R-D-Knowledge-Assistant

# 2. Create a virtual environment
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. (Optional) generate the report corpus — already included in data/reports/
python data/generate_reports.py

# 5. (Optional) configure a live LLM backend
cp .env.example .env
# then edit .env and set LLM_PROVIDER=openai (or gemini) plus the matching API key
# leave LLM_PROVIDER=mock to run fully offline in demo mode

# 6. Run the app
streamlit run app/Home.py
```

The first run builds the FAISS index locally (downloads the small
`all-MiniLM-L6-v2` embedding model) and caches it to `data/faiss_index/`.

---

## 6. Future Improvements

- Ingest real lab report formats (PDF, Word, ELN exports) via OCR/parsing
- Add authentication and per-team knowledge base scoping
- Add a feedback loop (thumbs up/down) to improve retrieval ranking over time
- Hybrid search (keyword + semantic) for exact ingredient/CAS number lookups
- Structured metadata filters (category, date range, project) in the UI
- Multi-turn conversational memory with follow-up question handling
- Deploy behind SSO with an enterprise vector DB (e.g. pgvector, Pinecone) at scale

---

## 7. Screenshots

_Add screenshots here after running the app locally:_

- `docs/screenshot-chat.png` — Knowledge Assistant chat view
- `docs/screenshot-opportunity.png` — AI Opportunity Explorer output
- `docs/screenshot-formulation.png` — Formulation Recommendation Prototype

---

## Disclaimer

All experiment reports in `data/reports/` are entirely fictional and
generated for demonstration purposes only. No real company data is used.
