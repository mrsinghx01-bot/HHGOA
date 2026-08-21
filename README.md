# 🎙️ VoxRAG — Voice-Enabled Retrieval-Augmented Generation

> **Ask your knowledge base. Just speak.**

VoxRAG is a production-grade voice-enabled RAG system that lets users ask questions using their voice (or text) and receive grounded, source-backed answers from the MSMARCO-XI dataset.

---

## 🎯 Problem

Information retrieval from large document collections requires typing specific queries and reading through multiple results. This creates friction, especially for non-technical users or on-the-go scenarios.

## 💡 Solution

VoxRAG combines **speech-to-text**, **semantic retrieval**, **LLM generation**, and **guardrails** into a single voice-first interface. Users simply speak a question and receive a grounded answer with full source attribution and latency transparency.

---

## 🏗️ Architecture

```
Voice Input / Text Input
        ↓
  Speech-to-Text (Sarvam AI)
        ↓
  Safety Guardrail
        ↓
  Query Embedding (all-MiniLM-L6-v2)
        ↓
  FAISS Vector Search (Top-K)
        ↓
  Relevance Check
        ↓
  LLM Generation (Groq / OpenAI / Gemini)
        ↓
  Grounding Verification
        ↓
  Structured Response + Sources + Latency
```

Each pipeline stage has **structured I/O**, **timing**, **error handling**, and **logging**.

---

## ✨ Features

- 🎙️ **Voice Input** — Speak your question with live recording visualization
- ⌨️ **Text Fallback** — Type queries when mic is unavailable
- 🔍 **Smart Retrieval** — FAISS vector search on MSMARCO-XI embeddings
- 🧠 **Grounded Generation** — LLM answers strictly from retrieved context
- 🛡️ **Triple Guardrails** — Safety, relevance, and grounding checks
- 📊 **Real Analytics** — P50/P70/P100 latency, query logs, charts
- ⚡ **Optimized Latency** — Precomputed embeddings, persistent index, async APIs
- 🎨 **Premium UI** — Dark glassmorphism design with micro-animations
- 🔄 **Demo Mode** — Works without API keys using extractive fallback

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18 + Vite + Tailwind CSS |
| Backend | Python 3.10+ / FastAPI |
| Embeddings | Sentence Transformers (all-MiniLM-L6-v2) |
| Vector DB | FAISS (IndexFlatIP) |
| LLM | Groq / OpenAI / Gemini (configurable) |
| Speech | Sarvam AI STT |
| Charts | Recharts |
| Icons | Lucide React |

---

## 📚 Dataset

**[MSMARCO-XI](https://huggingface.co/datasets/ai4bharat/MSMARCO-XI)** — A multilingual information retrieval dataset by AI4Bharat based on MS MARCO. We use the English subset as the knowledge base.

---

## ✂️ Chunking Strategies

VoxRAG implements **three configurable chunking strategies**:

| Strategy | Description |
|----------|------------|
| **Semantic** | Splits at sentence boundaries, groups semantically coherent sentences |
| **Recursive** | Paragraph → sentence → character splits with configurable overlap |
| **Adaptive** | Dynamically adjusts chunk size based on content density |

Configure via `CHUNKING_STRATEGY` env var. Each chunk preserves `chunk_id`, `document_id`, `text`, `metadata`, and `source`.

---

## ⚡ Latency Optimization

- Embeddings precomputed at index time
- FAISS index persisted to disk, loaded once at startup
- Singleton embedding model (no reload per query)
- Normalized vectors → dot product = cosine similarity
- Compact RAG prompts
- Query result caching potential
- Async API calls

---

## 📈 Benchmarking

Run the benchmark suite to measure real P50/P70/P100 latencies:

```bash
cd backend
python scripts/benchmark.py
```

This runs 50 representative queries and outputs:
- Retrieval / Generation / Guardrail / Total latency
- P50, P70, P100, Average, Min, Max
- Results saved to `data/benchmark_results.json` and `data/benchmark_results.csv`

View benchmark results in the Analytics dashboard or via `GET /api/analytics`.

---

## 🚀 Installation

### Prerequisites
- Python 3.10+
- Node.js 18+
- Git

### Backend Setup

```bash
cd backend
python -m venv .venv

# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt

# Copy and configure environment
cp .env.example .env
# Edit .env with your API keys
```

### Dataset & Index

```bash
python scripts/download_dataset.py
python scripts/build_index.py
```

### Start Backend

```bash
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173**

---

## 🔑 Environment Variables

Create `backend/.env`:

```env
# LLM (Required for generated answers; extractive fallback without)
LLM_PROVIDER=groq
LLM_MODEL=llama-3.1-8b-instant
LLM_API_KEY=your_groq_api_key

# Speech-to-Text (Optional — text input works without)
SARVAM_API_KEY=your_sarvam_api_key

# Retrieval
TOP_K=5
CHUNKING_STRATEGY=semantic
MIN_RETRIEVAL_SCORE=0.25
DATASET_LIMIT=5000
```

### Getting API Keys
- **Groq** (free): [console.groq.com](https://console.groq.com)
- **Sarvam AI**: [dashboard.sarvam.ai](https://dashboard.sarvam.ai)
- **OpenAI**: [platform.openai.com](https://platform.openai.com)

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check |
| GET | `/api/config/status` | System configuration status |
| POST | `/api/query` | Text query → RAG pipeline |
| POST | `/api/voice-query` | Voice-transcribed query → RAG |
| POST | `/api/transcribe` | Audio file → text transcription |
| POST | `/api/voice-pipeline` | Audio → transcribe → RAG (full) |
| GET | `/api/analytics` | Query analytics + benchmark data |

Interactive docs: **http://localhost:8000/docs**

---

## 📂 Project Structure

```
HHGOA/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI entry point
│   │   ├── config.py            # All configuration
│   │   ├── api/                 # API route handlers
│   │   │   ├── routes_health.py
│   │   │   ├── routes_query.py
│   │   │   ├── routes_voice.py
│   │   │   └── routes_analytics.py
│   │   ├── rag/                 # RAG pipeline
│   │   │   ├── loader.py        # Dataset loading
│   │   │   ├── chunker.py       # Multi-strategy chunking
│   │   │   ├── embeddings.py    # Sentence Transformers
│   │   │   ├── vector_store.py  # FAISS index
│   │   │   ├── retriever.py     # Top-K retrieval
│   │   │   └── generator.py     # LLM generation
│   │   ├── speech/
│   │   │   └── speech_to_text.py # Sarvam AI STT
│   │   ├── guardrails/
│   │   │   ├── safety.py        # Input safety
│   │   │   ├── relevance.py     # Retrieval relevance
│   │   │   └── grounding.py     # Answer grounding
│   │   ├── orchestration/
│   │   │   └── pipeline.py      # End-to-end pipeline
│   │   └── analytics/
│   │       └── latency.py       # Latency tracking
│   ├── scripts/
│   │   ├── download_dataset.py
│   │   ├── build_index.py
│   │   └── benchmark.py
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/          # React UI components
│   │   ├── hooks/               # Custom hooks
│   │   ├── services/            # API client
│   │   ├── App.jsx
│   │   └── main.jsx
│   └── package.json
├── tests/
│   └── test_voxrag.py
├── README.md
└── .gitignore
```

---

## 🛡️ Guardrails

| Guard | Description |
|-------|------------|
| **Safety** | Blocks unsafe content, prompt injection, harmful queries |
| **Relevance** | Rejects queries with low retrieval scores (off-topic) |
| **Grounding** | Verifies answer is supported by retrieved context |
| **Hallucination Protection** | Falls back when retrieval quality is below threshold |

---

## 🎬 Demo Flow

1. Open VoxRAG at `localhost:5173`
2. Observe system status indicators (Index, LLM, STT)
3. Click the microphone button → speak a question
4. Watch: recording → transcription → retrieval → generation
5. See the grounded answer with source attribution
6. Review latency breakdown and guardrail status
7. Ask an off-topic question → see guardrail rejection
8. Open Analytics → view real P50/P70/P100 metrics
9. Run `python scripts/benchmark.py` → refresh analytics

---

## 👥 Team

| Name | Role | Contribution |
|------|------|-------------|
| | | |
| | | |
| | | |

---

## 📄 License

Built for hackathon demonstration purposes.
