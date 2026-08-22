# Enterprise-AgentBench

<p align="center">
  <b>Enterprise AI Platform for Secure RAG, Agent Runtime, Tool Calling, Evaluation and Benchmarking.</b>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.13-blue">
  <img src="https://img.shields.io/badge/FastAPI-green">
  <img src="https://img.shields.io/badge/React-TypeScript-61DAFB">
  <img src="https://img.shields.io/badge/PostgreSQL-17-blue">
  <img src="https://img.shields.io/badge/SQLAlchemy-2.x-red">
  <img src="https://img.shields.io/badge/ChromaDB-orange">
  <img src="https://img.shields.io/badge/RAG-Enabled-success">
  <img src="https://img.shields.io/badge/Status-Active-success">
</p>

---

## Overview

Enterprise-AgentBench is a production-oriented enterprise AI platform for building, running, retrieving from, and evaluating AI-powered knowledge systems and agents.

The platform combines:

- Secure authentication and multi-organization isolation
- Project-scoped enterprise knowledge bases
- Document ingestion and processing
- Semantic chunking
- Local embedding generation
- ChromaDB vector storage
- Dense retrieval
- Selective multi-query retrieval
- Fine-tuned cross-encoder reranking
- Retrieval confidence analysis
- Evidence sufficiency judging
- Grounded generation and abstention
- Agent planning and tool execution
- Conversation management
- LLM provider abstraction
- Benchmarking and evaluation
- React/TypeScript frontend

The goal is to provide a complete foundation for building reliable enterprise AI applications rather than a simple chatbot.

---

# Architecture

```text
                         ┌─────────────────────┐
                         │   React Frontend     │
                         │ TypeScript + Vite    │
                         └──────────┬──────────┘
                                    │
                               REST / JSON
                                    │
                                    ▼
                         ┌─────────────────────┐
                         │      FastAPI        │
                         │    Application      │
                         └──────────┬──────────┘
                                    │
            ┌───────────────────────┼───────────────────────┐
            │                       │                       │
            ▼                       ▼                       ▼
      Authentication        Organizations / Projects     Documents
            │                       │                       │
            │                       │                       ▼
            │                       │              Document Processing
            │                       │                       │
            │                       │            ┌──────────┴──────────┐
            │                       │            ▼                     ▼
            │                       │        Chunking              Embeddings
            │                       │            │                     │
            │                       │            └──────────┬──────────┘
            │                       │                       ▼
            │                       │                  ChromaDB
            │                       │                       │
            │                       └───────────────────────┤
            │                                               ▼
            │                                      Retrieval Pipeline
            │                                               │
            │                                    ┌──────────┴──────────┐
            │                                    ▼                     ▼
            │                              Dense Retrieval       Multi-Query
            │                                    │                     │
            │                                    └─────────┬───────────┘
            │                                              ▼
            │                                      Cross-Encoder
            │                                        Reranking
            │                                              │
            │                                              ▼
            │                                      Evidence Gate
            │                                              │
            │                                      ┌───────┴───────┐
            │                                      ▼               ▼
            │                                  Abstention      Generation
            │                                                      │
            │                                                      ▼
            │                                                LLM Provider
            │
            └────────────────────────────────────────────────────────────
```

---

# Current Features

## Authentication

- User registration
- JWT authentication
- OAuth2 password flow
- Password hashing with Argon2
- Authenticated `/me` endpoint
- Bearer-token protected API access
- Organization membership based authorization

## Multi-Tenant Workspace

- Organizations
- Organization memberships
- Membership roles
- Projects
- Agents
- Project-scoped conversations
- Organization/project-scoped document retrieval
- Tenant-isolated vector retrieval

## Conversation & Agent Runtime

- Conversation engine
- Agent configuration
- Versioned agent configurations
- Published agent configuration selection
- Agent runtime state
- Planning engine
- Observation handling
- Tool execution loop
- Conversation history
- Assistant message persistence
- Agent run tracking
- Token and latency metrics

## LLM Providers

Provider abstraction supports:

- OpenAI
- Groq
- Google Gemini

The current validated application configuration uses Groq with:

```text
openai/gpt-oss-120b
```

Provider-specific secrets remain server-side.

## Built-in Tools

The runtime contains:

- Calculator
- SQL execution
- Web search via Tavily

Tools can be controlled through agent configuration.

The current enterprise RAG assistant is configured without external web-search execution so knowledge-base answers remain grounded in the indexed enterprise corpus.

---

# Retrieval-Augmented Generation

RAG is a core implemented component of Enterprise-AgentBench.

## Document Processing

Supported processing infrastructure includes:

- PDF extraction
- DOCX extraction
- TXT extraction
- Document processing pipeline
- Chunking pipeline
- Embedding pipeline
- Vector-store indexing

## Chunking

- Recursive semantic chunking
- Configurable chunk processing
- Metadata preservation

## Embeddings

- Sentence-transformers
- `BAAI/bge-small-en-v1.5`
- 384-dimensional embeddings
- Local embedding generation

## Vector Store

- ChromaDB
- Persistent local vector storage
- Metadata-aware retrieval
- Project and organization filtering

## Retrieval

The retrieval pipeline contains:

```text
Query
  ↓
Query complexity analysis
  ↓
Selective multi-query retrieval
  ↓
Dense candidate generation
  ↓
Fine-tuned cross-encoder reranking
  ↓
Retrieval confidence evaluation
  ↓
Context construction
```

## Reranking

The system uses a fine-tuned cross-encoder reranker for improving relevance after dense retrieval.

## Evidence Sufficiency

Before final generation, the system can evaluate whether the retrieved evidence is sufficient to answer the question.

When evidence is insufficient, the system abstains instead of fabricating an answer.

Example:

```text
I don't have enough reliable information in the retrieved
context to answer this question.
```

This provides an additional grounding layer between retrieval and generation.

---

# Enterprise Document Management

The platform supports:

- Document upload
- File validation
- Local document storage
- SHA-256 duplicate detection
- Document status tracking
- Document listing
- Document download
- Soft deletion
- PDF processing
- DOCX processing
- TXT processing
- Chunking
- Embedding generation
- Vector indexing

Documents are associated with projects and organizations so retrieval can remain tenant-scoped.

---

# Evaluation & Benchmarking

Enterprise-AgentBench includes a dedicated evaluation subsystem for measuring retrieval and generation quality.

## Retrieval Metrics

- Recall@K
- Precision@K
- Mean Reciprocal Rank (MRR)
- NDCG@K

## Generation Metrics

- Answer relevance
- Faithfulness
- Groundedness
- Citation quality
- Abstention detection
- Context coverage

## Benchmark Categories

The benchmark includes cases such as:

- Direct questions
- Paraphrased questions
- Hard negatives
- Multi-chunk questions
- Unanswerable questions
- Cross-document questions

## Latest Validated Benchmark Snapshot

The current 30-sample benchmark produced:

```text
Recall@5                78.33%
Precision@5             20.67%
MRR                     71.09%
NDCG@5                  71.64%

Answerability Accuracy  96.67%

Mean Answer Relevance   94.62%
Mean Faithfulness       90.38%
Mean Groundedness       90.38%

False Accepts           0
False Rejects           1
```

These numbers are benchmark results for the evaluation corpus and should not be interpreted as universal production accuracy.

---

# Frontend

A dedicated React/TypeScript frontend is included under:

```text
frontend/
```

The frontend provides:

- Login
- Registration
- Authenticated session handling
- Organization selection
- Project selection
- Agent selection
- Conversation management
- Enterprise chat
- Document management
- Upload UI
- Evaluation dashboard
- Retrieval inspector
- Settings
- Dark/light theme
- FastAPI connectivity status

The frontend communicates directly with the FastAPI backend and uses the backend's authentication and API contracts.

---

# Technology Stack

## Backend

- Python 3.13
- FastAPI
- SQLAlchemy 2.x
- PostgreSQL
- Alembic
- Pydantic
- Uvicorn

## Authentication & Security

- JWT
- OAuth2
- Argon2
- Role-based access control
- Organization/project scoped authorization

## AI / LLM

- OpenAI
- Groq
- Google Gemini
- Sentence Transformers
- `BAAI/bge-small-en-v1.5`
- Fine-tuned cross-encoder reranker

## RAG

- ChromaDB
- Dense retrieval
- Multi-query retrieval
- Cross-encoder reranking
- Retrieval confidence
- Evidence sufficiency judging
- Grounded generation

## Document Processing

- PyPDF
- python-docx
- Local file storage
- Recursive chunking

## Frontend

- React
- TypeScript
- Vite
- React Router
- Lucide Icons
- React Markdown

## Development

- uv
- pytest
- Git
- GitHub

---

# Project Structure

```text
Enterprise-AgentBench/
│
├── backend/
│   │
│   ├── app/
│   │   ├── ai/
│   │   │   ├── providers/
│   │   │   ├── runtime/
│   │   │   ├── tools/
│   │   │   └── prompts/
│   │   │
│   │   ├── agents/
│   │   ├── auth/
│   │   ├── chunking/
│   │   ├── context/
│   │   ├── conversations/
│   │   ├── database/
│   │   ├── document_processing/
│   │   ├── documents/
│   │   ├── embeddings/
│   │   ├── evaluation/
│   │   ├── organizations/
│   │   ├── projects/
│   │   ├── rag/
│   │   ├── repositories/
│   │   ├── reranking/
│   │   ├── retrieval/
│   │   ├── storage/
│   │   └── vector_store/
│   │
│   ├── alembic/
│   ├── tests/
│   ├── main.py
│   ├── pyproject.toml
│   └── README.md
│
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   ├── components/
│   │   ├── context/
│   │   ├── pages/
│   │   └── types/
│   ├── package.json
│   ├── vite.config.ts
│   └── README.md
│
└── README.md
```

---

# Installation

## Prerequisites

- Python 3.13
- PostgreSQL
- Node.js
- npm
- uv

---

## 1. Clone the Repository

```bash
git clone https://github.com/ashith-17/Enterprise-AgentBench.git
cd Enterprise-AgentBench
```

---

# Backend Setup

Go into the backend:

```bash
cd backend
```

Install Python dependencies:

```bash
uv sync
```

Configure environment variables:

```bash
cp .env.example .env
```

Update `.env` with your PostgreSQL database and required provider credentials.

Run migrations:

```bash
uv run alembic upgrade head
```

Start FastAPI:

```bash
uv run uvicorn main:app --reload
```

Backend:

```text
http://127.0.0.1:8000
```

OpenAPI:

```text
http://127.0.0.1:8000/openapi.json
```

Swagger UI:

```text
http://127.0.0.1:8000/docs
```

---

# Frontend Setup

Open another terminal:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Create environment configuration:

```bash
cp .env.example .env
```

Default API configuration:

```text
VITE_API_BASE_URL=http://127.0.0.1:8000
```

Start the frontend:

```bash
npm run dev
```

Frontend:

```text
http://127.0.0.1:5173
```

Build for production:

```bash
npm run build
```

---

# Development & Testing

Run Python compilation checks:

```bash
cd backend
uv run python -m compileall app
```

Run the regression tests:

```bash
uv run pytest -q
```

Current regression suite:

```text
5 passed
```

---

# Example RAG Flow

A typical enterprise query follows:

```text
User Question
      ↓
FastAPI /ai/chat
      ↓
ConversationEngine
      ↓
Project + Organization validation
      ↓
Dense Retrieval
      ↓
Selective Multi-Query (when required)
      ↓
Fine-Tuned Cross-Encoder Reranking
      ↓
Retrieval Confidence
      ↓
Evidence Sufficiency Judge
      ↓
 ┌───────────────┐
 │               │
Insufficient   Sufficient
 │               │
 ▼               ▼
Abstain       Grounded Prompt
                 │
                 ▼
              LLM
                 │
                 ▼
        Answer + Sources
```

---

# Reliability & Security Principles

Enterprise-AgentBench is designed around several core principles.

## Grounded Generation

The model should rely on retrieved enterprise evidence rather than unsupported assumptions.

## Abstention

When evidence is insufficient, the system can refuse to answer rather than hallucinate.

## Tenant Isolation

Retrieval requests carry organization and project scope so knowledge is isolated between workspaces.

## Server-Side Secrets

LLM provider keys, database credentials, JWT secrets, and other sensitive configuration remain on the backend.

## Configurable Runtime

Agents use versioned published configurations for provider, model, temperature, RAG, memory and tool settings.

## Evaluation-Driven Development

Retrieval and generation changes are validated against a dedicated benchmark rather than judged only through manual testing.

---

# Development Status

## Completed ✅

### Platform

- Backend foundation
- FastAPI API
- Authentication
- JWT / OAuth2
- Organizations
- Memberships
- Projects
- Agents
- Conversations
- Message persistence

### Agent Runtime

- Agent configuration
- Published configuration versions
- Planner
- Agent runtime
- Observation system
- Tool registry
- Tool execution
- Provider abstraction

### RAG

- PDF processing
- DOCX processing
- TXT processing
- Recursive chunking
- Embeddings
- ChromaDB
- Dense retrieval
- Selective multi-query retrieval
- Fine-tuned cross-encoder reranking
- Retrieval confidence
- Context construction
- Evidence sufficiency judging
- Abstention
- Grounded source attribution

### Evaluation

- Retrieval benchmark
- Generation evaluation
- Retrieval metrics
- Generation quality metrics
- Hard-negative tests
- Multi-chunk tests
- Unanswerable tests
- Cross-document tests
- Regression tests

### Frontend

- React/TypeScript application
- Authentication screens
- Workspace selection
- Chat
- Conversations
- Document management
- Evaluation dashboard
- Retrieval inspector
- Settings
- Backend API integration

---

# Current Focus 🚧

- Hardening document/vector lifecycle synchronization
- Improving production observability
- Expanding automated regression coverage
- Improving frontend UX
- Extending live evaluation and retrieval diagnostics
- Preparing deployment and cloud infrastructure

---

# Future Roadmap

## Phase 1 — Platform Hardening

- Improved document/vector lifecycle consistency
- More comprehensive authorization tests
- Better failure recovery
- Improved observability
- Structured audit logging

## Phase 2 — Agent Intelligence

- Multi-agent collaboration
- Long-term agent memory
- Reflection loops
- More advanced planning
- Tool permission policies

## Phase 3 — Evaluation Platform

- Live evaluation dashboards
- Benchmark comparison
- Experiment tracking
- Model comparison
- Retrieval and generation leaderboards

## Phase 4 — Production Infrastructure

- Docker
- Kubernetes
- Cloud deployment
- Distributed vector storage
- Scalable workers
- Monitoring and alerting

---

# License

This project is currently under active development.
