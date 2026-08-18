# Enterprise AI Document Intelligence Platform

### *Hybrid RAG, Machine Learning, Deep Learning, Transformer-based Retrieval, Reranking, Explainable AI and LLM Evaluation*

---

## 📌 Project Overview
The **Enterprise AI Document Intelligence Platform** is a production-grade, end-to-end B.Tech Capstone / Final-Year AI/ML system designed to ingest, classify, analyze, index, search, and answer complex questions across heterogeneous enterprise documents (PDF, DOCX, TXT, CSV, XLSX, and scanned images).

Unlike basic "chat with PDF" wrappers, this platform combines:
1. **Core Machine Learning & Deep Learning**: Multi-model document classification comparing Logistic Regression, Random Forest, XGBoost, LightGBM, and DistilBERT with Optuna hyperparameter optimization.
2. **Explainable AI (XAI)**: SHAP and LIME feature attribution providing transparent token-level weights for model decisions.
3. **Multi-Strategy Intelligent Chunking**: Recursive character, sentence-based, semantic paragraph cohesion, and fixed-size chunking.
4. **Hybrid Retrieval**: BM25 Okapi lexical search blended with 384-dimensional Sentence Transformer dense vector embeddings via configurable reciprocal rank/linear alpha score fusion ($\alpha \cdot \text{Dense} + (1 - \alpha) \cdot \text{BM25}$).
5. **Cross-Encoder Neural Reranking**: Fine-grained pairwise cross-attention re-scoring top hybrid candidates.
6. **Query Processing Layer**: Intent classification (Factual, Summarization, Comparison, Definition, Analytical) and multi-turn query rewriting.
7. **Strict Grounding & Source Citations**: Zero-hallucination guardrails with exact source citations (`[Doc: Title, Page: N, Chunk: ID]`) and token-overlap faithfulness verification.
8. **Automated RAG Evaluation**: Comprehensive evaluation suite calculating **Context Precision**, **Context Recall**, **Faithfulness**, and **Answer Relevancy** (Ragas & DeepEval).
9. **Enterprise Backend & Frontend**: FastAPI REST + SSE streaming backend with JWT authentication and Role-Based Access Control (`ADMIN` vs `USER`), paired with a rich Streamlit enterprise dashboard.
10. **MLOps & Docker Orchestration**: MLflow experiment tracking, model registry, PostgreSQL, Qdrant vector database, Redis, and multi-container Docker deployment.

---

## 🏗️ High-Level Architecture

```
User / Analyst
      │
Streamlit Enterprise Frontend (Role-Based: Admin & User)
      │
FastAPI Production Backend (JWT Auth & RBAC)
      │
┌────────────────────────── Query Processing Layer ──────────────────────────┐
│  1. Query Intent Classifier (Factual, Summary, Compare, Analytical)         │
│  2. Context-Aware Query Rewriter (Multi-Turn Disambiguation)                │
└─────────────────────────────────────┬───────────────────────────────────────┘
                                      │
┌─────────────────────────── Hybrid Retrieval ───────────────────────────────┐
│     Dense Semantic Retrieval (Qdrant)  +  Sparse Keyword Retrieval (BM25)  │
│                                     │                                      │
│               Linear Score Fusion: α·Dense + (1-α)·BM25                    │
└─────────────────────────────────────┬───────────────────────────────────────┘
                                      │ Top 20 Candidates
┌───────────────────────── Cross-Encoder Reranker ───────────────────────────┐
│               Pairwise Cross-Attention Relevance Scoring                   │
└─────────────────────────────────────┬───────────────────────────────────────┘
                                      │ Top K Grounded Passages
┌────────────────────────── Grounded Generation ─────────────────────────────┐
│  1. Grounded Prompt Assembly (Zero-Hallucination Constraint)               │
│  2. LLM Engine (Gemini 1.5 Flash / OpenAI GPT-4o / Ollama / Local Engine)  │
│  3. Source Citation Generator (Doc Title, Page Number, Chunk ID, Quote)    │
│  4. Faithfulness & Entailment Verification Check                           │
└─────────────────────────────────────┬───────────────────────────────────────┘
                                      │
                            Streamed Final Answer
```

---

## 🛠️ Technology Stack

| Domain | Technologies Used |
| :--- | :--- |
| **Core ML** | Scikit-learn (TF-IDF, Logistic Regression, Random Forest), XGBoost, LightGBM, Optuna |
| **Deep Learning & Transformers** | PyTorch, Hugging Face Transformers (`distilbert-base-uncased`), Sentence-Transformers (`all-MiniLM-L6-v2`) |
| **NLP & Ingestion** | spaCy (`en_core_web_sm`), PyMuPDF (`fitz`), python-docx, pandas, openpyxl, Pillow, Tesseract OCR |
| **Retrieval & Reranking** | `rank-bm25` (BM25Okapi), Qdrant Vector DB, Cross-Encoder (`ms-marco-MiniLM-L-6-v2`) |
| **Explainable AI** | SHAP (Kernel/Tree Explainer), LIME text explainer |
| **RAG Evaluation** | Ragas framework, DeepEval metrics, MRR, NDCG@K, Precision@K, Recall@K |
| **Backend Framework** | FastAPI, Uvicorn, Pydantic v2, SQLAlchemy ORM, python-jose (JWT), Passlib (Bcrypt) |
| **Database & Cache** | PostgreSQL 16, SQLite (instant local fallback), Qdrant Vector DB, Redis |
| **MLOps & Tracking** | MLflow Experiment Tracking & Model Registry, Prometheus Telemetry |
| **Frontend UI** | Streamlit, Plotly Express / Graph Objects, Custom Glassmorphism CSS |
| **Containerization** | Docker, Docker Compose |

---

## 📁 Repository Folder Structure

```
enterprise-rag-ai/
├── backend/
│   ├── app/
│   │   ├── main.py                     # FastAPI application entry point
│   │   ├── api/                        # REST API routers
│   │   │   ├── auth.py                 # JWT login, register, me
│   │   │   ├── documents.py            # Upload, extraction, chunking, summarize, compare
│   │   │   ├── search.py               # Dense, BM25, and Hybrid search endpoints
│   │   │   ├── chat.py                 # Grounded RAG and SSE streaming endpoints
│   │   │   ├── models.py               # ML model registry, prediction, and SHAP XAI
│   │   │   ├── evaluation.py           # Ragas & DeepEval evaluation endpoints
│   │   │   └── admin.py                # Admin analytics, users, and audit logs
│   │   ├── core/                       # Config, security, and structured logging
│   │   ├── db/                         # SQLAlchemy database models and repositories
│   │   ├── schemas/                    # Pydantic request and response schemas
│   │   ├── services/                   # Business logic services (OCR, Chunking, Hybrid, etc.)
│   │   ├── ml/                         # ML training, inference, and metrics
│   │   ├── rag/                        # Prompt builder, generator, and citation extractor
│   │   └── evaluation/                 # Ragas and DeepEval benchmark suites
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── app.py                          # Streamlit main entry point & auth state
│   ├── pages/
│   │   ├── 1_📊_Dashboard.py           # Enterprise KPIs, charts & latency breakdown
│   │   ├── 2_📁_Documents.py           # Multi-format upload, filter & management
│   │   ├── 3_🔍_Document_Analysis.py   # spaCy NER, PII masking & chunk inspection
│   │   ├── 4_💬_Hybrid_RAG_Chat.py     # Grounded QA, citation cards & latency telemetry
│   │   ├── 5_🔎_Semantic_&_Hybrid_Search.py # Hybrid search playground with alpha tuning
│   │   ├── 6_📝_Summarization_&_Comparison.py # Document summarizer & cross-doc diff
│   │   ├── 7_🧠_Model_Analytics_&_XAI.py # ML benchmark leaderboard & SHAP visualizer
│   │   ├── 8_📈_RAG_Evaluation.py      # Automated evaluation benchmarks & radar charts
│   │   └── 9_🛡️_Admin_&_Security.py    # User access control, audit logs & system health
│   ├── components/                     # Reusable UI styles and headers
│   ├── utils/                          # Frontend API HTTP client
│   └── Dockerfile
├── ml/
│   ├── datasets/                       # Synthetic enterprise datasets & generator
│   └── models/                         # Trained model artifacts (.joblib, .pt)
├── data/
│   ├── raw/                            # Ingested raw files (PDF, DOCX, TXT, CSV)
│   ├── processed/                      # Normalized extracted text
│   └── evaluation/                     # Ground-truth QA benchmark datasets
├── scripts/
│   ├── setup_database.py               # Initialize DB & seed default accounts
│   ├── ingest_documents.py             # Batch ingest & dual-index documents
│   ├── train_models.py                 # Train ML models & register best classifier
│   └── run_evaluation.py               # Run automated Ragas/DeepEval benchmarks
├── tests/                              # Comprehensive unit and integration test suite
├── docker-compose.yml                  # Full stack multi-container orchestration
├── .env.example
└── README.md
```

---

## ⚡ Quickstart Guide (Running Locally)

### 1. Clone & Setup Python Environment
```bash
git clone <repo-url>
cd enterprise-rag-ai

# Create and activate virtual environment
python -m venv venv
# On Windows:
.\venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r backend/requirements.txt
```

### 2. Configure Environment Variables
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```
*(Optional: add `GEMINI_API_KEY` or `OPENAI_API_KEY` in `.env` if desired; otherwise the platform automatically runs on its local grounded engine without requiring paid API keys!)*

### 3. Initialize Database & Seed Demo Users
```bash
python scripts/setup_database.py
```
> **Default Demo Accounts:**
> - **Administrator**: `admin@enterprise.ai` / `Admin@123`
> - **Employee**: `user@enterprise.ai` / `User@123`

### 4. Train ML Models & Log to Registry
```bash
python scripts/train_models.py
```

### 5. Ingest & Index Sample Enterprise Knowledge Documents
```bash
python scripts/ingest_documents.py
```

### 6. Run Automated Benchmark Evaluation
```bash
python scripts/run_evaluation.py
```

### 7. Launch the Backend API & Frontend Dashboard
Open two terminal windows:

**Terminal 1 (FastAPI Backend):**
```bash
cd backend
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
*API documentation available at `http://localhost:8000/docs`*

**Terminal 2 (Streamlit Frontend):**
```bash
streamlit run frontend/app.py --server.port 8501
```
*Frontend application available at `http://localhost:8501`*

---

## 🐳 Docker Multi-Container Deployment

To spin up the entire enterprise infrastructure (FastAPI backend, Streamlit frontend, PostgreSQL, Qdrant vector database, Redis, and MLflow):

```bash
docker compose up --build
```

Services exposed:
- **Streamlit Frontend**: `http://localhost:8501`
- **FastAPI Backend Swagger**: `http://localhost:8000/docs`
- **MLflow Tracking UI**: `http://localhost:5000`
- **Qdrant Vector DB REST**: `http://localhost:6333`
- **PostgreSQL Database**: `localhost:5432`

---

## 🧪 Running Automated Tests

Execute the complete test suite:
```bash
pytest tests/ -v
```

Tests cover:
- `test_auth.py`: Password hashing and JWT generation/decoding.
- `test_chunking.py`: Fixed, recursive, and sentence-based chunking with metadata preservation.
- `test_classification.py`: Inference pipeline, XAI attributions, and multiclass evaluation metrics.
- `test_hybrid_search.py`: BM25 Okapi, Qdrant dense vector search, and Cross-Encoder reranking.
- `test_rag_pipeline.py`: Query classification, query rewriting, prompt building, citation extraction, and grounded generation.
- `test_api_endpoints.py`: Integration testing of all protected FastAPI routes.

---

## 📜 License
This project is licensed under the MIT License - see the `LICENSE` file for details.
