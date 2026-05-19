# 🤖 AI-Powered Compiler Suite

> A monorepo of production-grade AI engineering systems — spanning code analysis, LLM fine-tuning, agentic job-search automation, and a multi-strategy RAG + Agents API.

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11+-blue?logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi&logoColor=white" />
  <img src="https://img.shields.io/badge/LangChain-0.3+-1C3C3C?logo=langchain&logoColor=white" />
  <img src="https://img.shields.io/badge/LangGraph-1.1+-orange" />
  <img src="https://img.shields.io/badge/ChromaDB-Vector%20Store-blueviolet" />
  <img src="https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white" />
  <img src="https://img.shields.io/badge/License-MIT-green" />
</p>

---

## 📦 Repository Structure

```
AI-Powered-Compiler/
├── AI-Powered Compiler/          # LLM code analysis platform (bug, quality, security, docs)
├── llm-finetuning-pipeline/      # Mistral-7B QLoRA fine-tuning + evaluation framework
├── multiagent-application-copilot/  # Autonomous job-search pipeline (LangGraph + CrewAI)
└── rag-agent-system/             # Production RAG strategies + agent patterns API
```

---

## 🗂️ Projects at a Glance

| Project | Stack | What it does |
|---|---|---|
| [AI-Powered Compiler](#-ai-powered-compiler) | FastAPI · LangChain · ChromaDB · React | LLM-assisted bug, quality, security analysis & doc generation with anti-hallucination guardrails |
| [LLM Fine-Tuning Pipeline](#-llm-fine-tuning-pipeline) | Mistral-7B · QLoRA · PEFT · W&B | End-to-end fine-tuning + RAGAS/MMLU evaluation targeting 30% improvement over base model |
| [Multiagent Copilot](#-multiagent-application-copilot) | LangGraph · CrewAI · LangSmith | Autonomous job-search: fetch → match → review → cover letter generation |
| [RAG Agent System](#-rag-agent-system) | FastAPI · Azure OpenAI · ChromaDB · LangGraph | 7 RAG strategies + 6 agent patterns exposed via a unified REST API |

---

## 🔍 AI-Powered Compiler

An LLM-assisted **code analysis platform** that runs four parallel analysis chains — bug detection, code quality, security scanning, and documentation generation — each grounded in RAG-retrieved context with structured output enforcement and anti-hallucination guardrails.

### Architecture

```
┌─────────────────────────────────────────────────────────┐
│                   React Frontend                        │
│   CodeEditor · UploadZone · AnalysisPanel · RAGSearch   │
└────────────────────┬────────────────────────────────────┘
                     │ REST
┌────────────────────▼────────────────────────────────────┐
│                  FastAPI Backend                         │
│                                                         │
│   POST /analyse ──► AnalysisOrchestrator                │
│                          │                              │
│                    retrieve_context()                   │
│                    (RAG · ChromaDB)                     │
│                          │                              │
│           ┌──────────────┼──────────────┐               │
│           ▼              ▼              ▼      ▼        │
│       BugChain    QualityChain   SecurityChain DocChain │
│   (LLM + PydanticParser + Guardrails)                  │
└─────────────────────────────────────────────────────────┘
```

### Analysis Chains

| Chain | What it detects | Guardrail |
|---|---|---|
| **Bug Analysis** | Runtime errors, null dereferences, off-by-one, resource leaks | Source chunk citation required per finding |
| **Quality Analysis** | Cyclomatic complexity, DRY, SOLID, naming conventions | Issues scored 0–10; confidence gate |
| **Security Analysis** | OWASP Top 10, injection, XSS, CSRF, secrets exposure | Pre-LLM regex secret scan + OWASP category assignment |
| **Doc Generation** | Docstrings + README section | Confidence gate; chunk citation required |

### Quick Start

```bash
# 1. Clone and configure
cp "AI-Powered Compiler/.env.example" "AI-Powered Compiler/.env"
# Fill in OPENAI_API_KEY, CHROMA_* settings

# 2. Run with Docker Compose
cd "AI-Powered Compiler"
docker-compose up --build

# Frontend → http://localhost:5173
# Backend API docs → http://localhost:8000/docs
```

### Tech Stack

```
Backend:   FastAPI · LangChain · OpenAI function calling · ChromaDB
Frontend:  React · Vite
Ingest:    Unstructured · PyGithub · BeautifulSoup4
Guardrails: Pydantic structured output · esprima (JS AST) · confidence gating
```

---

## 🧠 LLM Fine-Tuning Pipeline

End-to-end framework for fine-tuning **Mistral-7B** on domain-specific document corpora using **QLoRA** (4-bit quantization + LoRA adapters), with embedding benchmarking and a comprehensive evaluation suite targeting a **30% improvement** over the base model.

### Pipeline Flow

```
Raw Docs (PDF/TXT)
       │
       ▼
 DocumentProcessor          chunk_size=512, overlap=50
       │
       ▼
 DatasetBuilder             Synthetic Q&A via base model
       │                    → 80/10/10 train/val/test split
       ▼
 QLoRA Training             Mistral-7B + 4-bit BnB + LoRA r=64
 (SFTTrainer + PEFT)        Trains on completions only ([/INST] mask)
       │
       ├──────────────────────────┐
       ▼                          ▼
 Embedding Benchmark        Evaluation Suite
 BGE-M3 · BGE-large-en      RAGAS (faithfulness, relevancy,
 text-embedding-3-*/large    precision, recall, correctness)
 NDCG@10 · MRR@10            MMLU (5-shot)
 Logged to W&B Table         Task Eval (EM / F1)
                             Win Rate (GPT-4 judge)
```

### Quick Start

```bash
pip install -r requirements.txt

export WANDB_API_KEY="your_wandb_key"
export OPENAI_API_KEY="your_openai_key"

# Full pipeline
python scripts/run_full_pipeline.py \
    --data-dir ./data/raw_docs \
    --train-config config/train_config.yaml \
    --lora-config config/lora_config.yaml \
    --eval-config config/eval_config.yaml

# Dry-run (validate setup, 1 step)
python scripts/run_training.py --data-dir ./data/raw_docs --dry-run

# Evaluate fine-tuned model vs baseline
python scripts/run_evaluation.py \
    --model finetuned \
    --adapter-path ./outputs/mistral-qlora/final_adapter \
    --baseline-scores-file ./outputs/eval_results_base/baseline_scores.json
```

### GPU Configuration

| Platform | Recommended settings |
|---|---|
| Runpod A10G (24 GB) | `fp16=true`, batch=4, grad_accum=4 |
| Colab T4 (16 GB) | batch=2, grad_accum=8, max_seq_length=1024 |
| A100 (80 GB) | `bf16=true`, batch=8, grad_accum=2 |

### Key Config Files

| File | What to tune |
|---|---|
| `config/train_config.yaml` | Learning rate, batch size, epochs, W&B project |
| `config/lora_config.yaml` | LoRA rank (r), alpha, target modules, 4-bit quant |
| `config/eval_config.yaml` | RAGAS metrics, MMLU tasks, embedding models |

---

## 🤝 Multiagent Application Copilot

An autonomous **job-search pipeline** built with **LangGraph** + **CrewAI** + **LangSmith** tracing. Given a resume and search queries, it fetches listings, scores job-description fit, reviews resume gaps, and auto-generates tailored cover letters.

### Agent Pipeline

```
                        ┌─────────────────┐
                        │   Orchestrator  │  (LangGraph state machine)
                        └────────┬────────┘
                                 │
          ┌──────────────────────┼──────────────────────┐
          ▼                      ▼                      ▼
   ┌─────────────┐      ┌────────────────┐      ┌──────────────┐
   │ JobFetcher  │      │  JDMatcher     │      │ResumeAnalytics│
   │(scraper +   │      │(fit scoring +  │      │(gap analysis +│
   │ dedup guard)│      │ qualification) │      │ skill audit)  │
   └─────────────┘      └────────────────┘      └──────────────┘
          │                      │                      │
          └──────────────────────┼──────────────────────┘
                                 ▼
                        ┌─────────────────┐
                        │  CoverAgent     │  (tailored letter generation)
                        └─────────────────┘
                                 │
                        ┌─────────────────┐
                        │  Memory Store   │  (dedup + persistence)
                        └─────────────────┘
```

### Agents

| Agent | Responsibility |
|---|---|
| `JobFetcher` | Scrapes listings, deduplicates via memory store |
| `JDMatcher` | Scores job-description fit against parsed resume |
| `ResumeAnalytics` | Identifies skill gaps, generates improvement suggestions |
| `CoverAgent` | Writes tailored cover letters per qualified listing |
| `Orchestrator` | Routes between agents, manages LangGraph state transitions |

### Quick Start

```bash
pip install -r requirements.txt

python main.py \
    --resume data/sample_resume.txt \
    --queries "Senior Python Engineer" "Backend Engineer Remote" \
    --max-jobs 15
```

### Observability

LangSmith tracing is auto-enabled when `LANGCHAIN_API_KEY` is set — set `LANGCHAIN_PROJECT` to group runs.

---

## 🔗 RAG Agent System

A production-grade **RAG + Agents REST API** powered by **FastAPI** + **Azure OpenAI** + **ChromaDB**, exposing 7 RAG strategies and 6 agent patterns through a unified interface with streaming SSE support.

### RAG Strategies

```
Naive RAG ──────────► embed → top-k → generate
Advanced RAG ────────► hybrid search + RRF fusion + cross-encoder reranking
Corrective RAG (CRAG)► grade relevance → rewrite query if irrelevant → supplement
Self-RAG ────────────► LLM emits RETRIEVE / ISREL / ISSUP critique tokens
HyDE ────────────────► generate hypothetical answer doc → embed for retrieval
Multi-Query RAG ─────► generate N query rephrasings → merge deduplicated results
GraphRAG ────────────► extract entity graph → traverse for multi-hop reasoning
```

### Agent Patterns

| Agent | Strategy |
|---|---|
| **ReAct** | Thought → Action → Observation loop |
| **Plan-and-Execute** | Step-by-step plan → execute each step + optional replan |
| **Reflection** | Generate → critique → refine (N rounds) |
| **Supervisor** | LLM routes task to best sub-agent |
| **RAG Agent** | ReAct where primary tool is semantic document retrieval |
| **Multi-Agent** | Decompose → parallel specialists → synthesize |

### Chunking Strategies

| Strategy | Description |
|---|---|
| `recursive` | Paragraph → sentence → word recursive splitting with overlap |
| `semantic` | Cosine-distance breakpoints between sentence embeddings |
| `parent_child` | Large parent chunks indexed; small child chunks retrieved |
| `sentence_window` | Single-sentence retrieval unit with ±N sentence window |

### Quick Start

```bash
# Configure
cp .env.example .env
# Fill in AZURE_OPENAI_API_KEY, AZURE_OPENAI_ENDPOINT

# Install & run
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# Swagger UI → http://localhost:8000/docs

# Or via Docker
cd docker && docker-compose up --build
```

### API Reference

```bash
# Ingest a document
curl -X POST http://localhost:8000/api/v1/documents/ingest \
  -F "file=@report.pdf" \
  -F "collection_name=mydata" \
  -F "chunk_strategy=sentence_window"

# RAG query with corrective strategy
curl -X POST http://localhost:8000/api/v1/rag/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Key findings?", "strategy": "corrective", "collection_name": "mydata", "top_k": 5}'

# Run a RAG agent
curl -X POST http://localhost:8000/api/v1/agents/run \
  -H "Content-Type: application/json" \
  -d '{"task": "Summarize themes and calculate word count.", "agent_type": "rag_agent", "max_iterations": 8}'

# Streaming chat (SSE)
curl -N -X POST http://localhost:8000/api/v1/chat/stream \
  -H "Content-Type: application/json" \
  -d '{"messages": [{"role": "user", "content": "What is RAG?"}], "rag_strategy": "advanced"}'
```

---

## 🛠️ Environment Variables

Each sub-project ships an `.env.example`. Common keys across projects:

| Variable | Used by | Purpose |
|---|---|---|
| `OPENAI_API_KEY` | Compiler · Fine-tuning · Copilot | OpenAI / LLM access |
| `AZURE_OPENAI_API_KEY` | RAG Agent System | Azure OpenAI endpoint |
| `AZURE_OPENAI_ENDPOINT` | RAG Agent System | Azure resource URL |
| `WANDB_API_KEY` | Fine-tuning | Experiment tracking |
| `LANGCHAIN_API_KEY` | Copilot | LangSmith tracing |
| `LANGCHAIN_PROJECT` | Copilot | LangSmith project name |
| `CHROMA_*` | Compiler · RAG System | ChromaDB connection |

---

## 🧩 Shared Dependencies

```
LangChain / LangGraph    Orchestration and agent primitives
ChromaDB / FAISS         Vector store backends
FastAPI + Uvicorn        Async REST API framework
Pydantic v2              Data validation and structured output
OpenAI SDK               LLM and embedding access
Weights & Biases         Experiment tracking (fine-tuning)
Docker Compose           Container orchestration
```

---

## 🚀 Getting Started (All Projects)

```bash
git clone https://github.com/your-org/ai-powered-compiler.git
cd ai-powered-compiler

# Pick a sub-project and follow its Quick Start section above
# Each project is self-contained with its own requirements.txt and .env.example
```

---

## 📄 License

MIT — see [LICENSE](LICENSE) for details.
