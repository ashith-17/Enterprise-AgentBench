# ADR-101: AI Runtime Domain Model

## Status

Accepted

---

## Context

The initial implementation stored AI configuration directly inside the Agent entity.

As the platform evolved, new requirements emerged:

- Multiple LLM providers
- Prompt versioning
- A/B testing
- Runtime observability
- Cost tracking
- Evaluation
- Future RAG
- Future tool calling

Keeping all runtime configuration inside Agent would tightly couple identity with execution behavior.

---

## Decision

Split the AI domain into independent entities.

Organization
↓
Project
↓
Agent
↓
AgentConfig
↓
Conversation
↓
AgentRun
↓
Message

Responsibilities

Agent
- Identity
- Ownership
- Metadata

AgentConfig
- Provider
- Model
- Prompt
- Temperature
- Runtime configuration
- Versioning

Conversation
- Persistent chat history

AgentRun
- One LLM execution
- Tokens
- Cost
- Latency
- Status
- Errors

Message
- User/Assistant messages

---

## Consequences

Advantages

- Prompt versioning
- Rollback
- Multiple providers
- Better observability
- Runtime analytics
- Future streaming
- Future RAG
- Cleaner architecture

Tradeoffs

- More tables
- Slightly more joins
- Additional repositories

The benefits outweigh the complexity.

---

## Decision Date

2026-07-10