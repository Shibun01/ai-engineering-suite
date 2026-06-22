# 🤖 AI-Powered Compiler

> Production-grade AI-powered code analysis platform for intelligent bug detection, code quality assessment, security scanning, and automated documentation generation.

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11+-blue?logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi&logoColor=white" />
  <img src="https://img.shields.io/badge/LangChain-LLM%20Orchestration-1C3C3C?logo=langchain&logoColor=white" />
  <img src="https://img.shields.io/badge/ChromaDB-Vector%20Store-blueviolet" />
  <img src="https://img.shields.io/badge/React-Frontend-61DAFB?logo=react&logoColor=black" />
  <img src="https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white" />
  <img src="https://img.shields.io/badge/License-MIT-green" />
</p>

---

# 🚀 Overview

AI-Powered Compiler is an intelligent code analysis platform that combines **LLMs**, **RAG**, and **static analysis** to deliver production-grade code insights.

The platform performs:

- 🐞 Bug Detection  
- 📊 Code Quality Analysis  
- 🔒 Security Scanning  
- 📄 Documentation Generation  

Each analysis pipeline is grounded using **RAG-retrieved context**, reducing hallucinations and improving response reliability.

Built for:
- Software Engineers  
- QA Teams  
- Security Teams  
- Developer Productivity Platforms  

---

# 🏗️ System Architecture

```bash
AI-Powered-Compiler/
├── backend/
│   ├── app/
│   ├── chains/
│   ├── services/
│   ├── models/
│   └── utils/
│
├── frontend/
│   ├── src/
│   ├── components/
│   └── pages/
│
├── docker/
└── requirements.txt
```

---

# ⚙️ Request Lifecycle

```text
                 ┌────────────────────┐
                 │   User Uploads Code │
                 └──────────┬─────────┘
                            │
                            ▼
                 ┌────────────────────┐
                 │  Context Retrieval │
                 │ (RAG + ChromaDB)   │
                 └──────────┬─────────┘
                            │
         ┌──────────────────┼──────────────────┐
         ▼                  ▼                  ▼
   Bug Analysis      Quality Analysis    Security Analysis
         │                  │                  │
         └──────────────────┼──────────────────┘
                            ▼
                 Documentation Generation
                            │
                            ▼
                    Final Consolidated Report
```

---

# 🔍 Analysis Pipelines

## 1. Bug Detection Engine

Detects:
- Runtime errors  
- Null pointer exceptions  
- Resource leaks  
- Edge case failures  
- Logic issues  

---

## 2. Code Quality Engine

Evaluates:
- Cyclomatic complexity  
- DRY violations  
- SOLID principles  
- Naming conventions  
- Maintainability  

---

## 3. Security Analysis Engine

Scans for:
- SQL Injection  
- XSS  
- CSRF  
- Hardcoded secrets  
- OWASP Top 10 vulnerabilities  

---

## 4. Documentation Engine

Generates:
- Function docstrings  
- API documentation  
- README sections  
- Code explanations  

---

# 🛡️ Guardrails & Reliability

To reduce hallucination and improve trust:

- Source chunk citations for findings  
- Confidence scoring  
- Structured output validation  
- Static analysis validation  
- LLM guardrails  

---

# 🛠️ Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | FastAPI |
| Frontend | React + Vite |
| LLM | OpenAI |
| Orchestration | LangChain |
| Vector DB | ChromaDB |
| Parsing | Unstructured |
| Static Analysis | Esprima |
| Deployment | Docker |

---

# 📡 Core APIs

| Endpoint | Purpose |
|----------|---------|
| `/analyse` | Analyze uploaded code |
| `/search` | RAG context search |
| `/report` | Fetch generated reports |

---

# 🚀 Quick Start

## Clone Repository

```bash
git clone https://github.com/your-org/ai-powered-compiler.git
cd ai-powered-compiler
```

---

## Setup Environment

```bash
cp .env.example .env
```

Add:

```env
OPENAI_API_KEY=
CHROMA_DB_PATH=
```

---

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Run Backend

```bash
uvicorn app.main:app --reload --port 8000
```

---

## Run Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend:
```bash
http://localhost:5173
```

Backend Docs:
```bash
http://localhost:8000/docs
```

---

# Example API Usage

```bash
curl -X POST http://localhost:8000/analyse \
-H "Content-Type: application/json" \
-d '{
  "language":"javascript",
  "code":"function test() { return x; }"
}'
```

---

# 🔥 Key Features

- AI-powered code analysis  
- Multi-chain parallel execution  
- RAG-powered contextual retrieval  
- Security vulnerability detection  
- Auto documentation generation  
- Production-ready deployment  

---

# 🎯 Use Cases

- Developer Productivity Tools  
- AI Coding Assistants  
- Code Review Automation  
- Enterprise Engineering Platforms  
- Security Audit Tools  

---

# 📄 License

MIT License
