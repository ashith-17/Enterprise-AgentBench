# Enterprise-AgentBench

<p align="center">
  <b>Enterprise AI Agent Platform for Multi-Agent Orchestration, Tool Calling, RAG, Evaluation and Benchmarking.</b>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.13-blue">
  <img src="https://img.shields.io/badge/FastAPI-Latest-green">
  <img src="https://img.shields.io/badge/PostgreSQL-17-blue">
  <img src="https://img.shields.io/badge/SQLAlchemy-2.x-red">
  <img src="https://img.shields.io/badge/Status-Active-success">
</p>

---

## Overview

Enterprise-AgentBench is a production-oriented AI agent platform designed to build, orchestrate and evaluate enterprise-grade AI agents.

Unlike simple chatbots, the platform focuses on:

- Multi-agent architecture
- Tool execution
- Planning & reasoning
- Retrieval-Augmented Generation (RAG)
- Enterprise document management
- Agent benchmarking
- Evaluation pipelines
- Observability
- Extensible LLM providers

The goal is to build a complete enterprise AI operating system.

---

# Current Features

### Authentication

- JWT Authentication
- User Management

### Organization Management

- Organizations
- Memberships
- Projects

### AI Runtime

- Conversation Engine
- Planning Engine
- Agent Runtime
- Observation System
- Prompt Builder
- Runtime State
- Tool Execution Loop

### LLM Providers

- OpenAI
- Groq
- Google Gemini

### Built-in Tools

- Calculator
- SQL Tool
- Web Search (Tavily)

### Document Management

- Upload Documents
- Download Documents
- Soft Delete
- SHA-256 Duplicate Detection
- Local Storage
- File Validation

---

# Technology Stack

## Backend

- FastAPI
- SQLAlchemy 2.0
- PostgreSQL
- Alembic
- Pydantic v2

## AI

- OpenAI API
- Groq API
- Google Gemini
- Tavily Search

## Storage

- Local Storage
- SHA-256 Hashing

---

# Project Structure

```
backend/
│
├── app/
│   ├── ai/
│   ├── agents/
│   ├── auth/
│   ├── conversations/
│   ├── documents/
│   ├── organizations/
│   ├── projects/
│   ├── repositories/
│   ├── storage/
│   └── database/
│
├── alembic/
│
└── uploads/
```

---

# Development Roadmap

## Phase 0 ✅

- Backend Foundation
- Authentication
- Organizations
- Projects
- Agents

## Phase 1 ✅

- AI Runtime
- Planner
- Tool Calling
- SQL Tool
- Calculator Tool
- Web Search Tool
- Document Management

## Phase 2 🚧

- PDF Processing
- DOCX Processing
- Text Chunking
- Embedding Pipeline
- ChromaDB
- RAG Retrieval

## Phase 3

- Multi-Agent Collaboration
- Agent Memory
- Reflection
- Planning Improvements

## Phase 4

- Agent Evaluation
- Benchmark Suite
- Metrics
- Leaderboards

## Phase 5

- Dashboard
- Monitoring
- Analytics
- Admin Panel

---

# Installation

Clone the repository

```bash
git clone https://github.com/ashith-17/Enterprise-AgentBench.git
```

Go into backend

```bash
cd backend
```

Install dependencies

```bash
uv sync
```

Run database migrations

```bash
uv run alembic upgrade head
```

Start FastAPI

```bash
uv run uvicorn main:app --reload
```

---

# Current Status

Current Version

```
v0.1.0
```

Completed

- AI Runtime
- Tool Calling
- SQL Agent
- Web Search
- Document Management

In Progress

- Retrieval-Augmented Generation (RAG)

---

# License

This project is currently under active development.
