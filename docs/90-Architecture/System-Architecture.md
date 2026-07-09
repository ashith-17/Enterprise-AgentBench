# System Architecture

## Overview

Enterprise-AgentBench is a multi-tenant SaaS platform for creating, executing, evaluating, and benchmarking autonomous AI agents in realistic enterprise environments.

---

# High Level Modules

## 1. Authentication

Responsibilities

- Login
- Registration
- Authorization
- User Sessions

---

## 2. Organization Management

Responsibilities

- Organizations
- Members
- Roles
- Workspaces

---

## 3. Enterprise Environment Engine

Responsibilities

- Software Engineering Environment
- Finance Environment
- Healthcare Environment
- HR Environment
- Customer Support Environment

---

## 4. Agent Engine

Responsibilities

- Planner Agent
- Executor Agent
- Critic Agent
- Reflection Agent
- Memory Agent

---

## 5. Tool Engine

Responsibilities

- Git
- Terminal
- SQL
- REST APIs
- Email
- Knowledge Base

---

## 6. Benchmark Engine

Responsibilities

- Task Creation
- Benchmark Execution
- Leaderboards

---

## 7. Evaluation Engine

Responsibilities

- Metrics
- Reward Function
- Reports
- AI Judge

---

## 8. Dataset Engine

Responsibilities

- Upload
- Synthetic Generation
- Versioning

---

## 9. Dashboard

Responsibilities

- Analytics
- Monitoring
- Visualizations

---

## 10. Administration

Responsibilities

- User Management
- Platform Settings
- Logs

# System Layers

## Layer 1 — Presentation Layer

Responsible for interacting with users.

Components

- Next.js Frontend
- Dashboard
- Authentication UI
- Admin Portal

---

## Layer 2 — API Layer

Responsible for exposing REST APIs.

Components

- FastAPI
- API Versioning
- Authentication Middleware
- Request Validation

---

## Layer 3 — Business Layer

Contains the core business logic.

Modules

- Authentication
- Organizations
- Agents
- Environments
- Benchmarks
- Evaluation
- Dataset Management

---

## Layer 4 — Infrastructure Layer

Responsible for communicating with external systems.

Components

- PostgreSQL
- Redis
- Qdrant
- MinIO
- LLM Providers
- External APIs

---

# Data Flow

User

↓

Frontend

↓

FastAPI

↓

Business Modules

↓

Infrastructure

↓

Database / AI Models

↓

Response