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
- A React/TypeScript frontend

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
