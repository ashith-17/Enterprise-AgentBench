# Backend Architecture

## Architecture Style

- Modular Monolith
- Layered Architecture
- Feature-Based Organization

---

# Request Flow

Browser

↓

Next.js

↓

FastAPI

↓

Router

↓

Service

↓

Repository

↓

Database

↓

Response

---

# Layers

## Presentation Layer

Responsibilities

- HTTP Requests
- HTTP Responses
- Request Validation

Components

- Routers
- Schemas

---

## Business Layer

Responsibilities

- Business Rules
- Agent Logic
- Evaluation Logic

Components

- Services

---

## Data Access Layer

Responsibilities

- Database Queries
- Transactions

Components

- Repositories

---

## Infrastructure Layer

Responsibilities

- PostgreSQL
- Redis
- Qdrant
- MinIO
- External APIs