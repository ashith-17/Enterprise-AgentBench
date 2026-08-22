# Enterprise-AgentBench Frontend

Professional React/Vite frontend for the existing FastAPI Enterprise-AgentBench backend.

## Integration contract

The UI includes real organization, project, agent, conversation, document, and chat flows. A project must have an agent because the backend conversation contract requires `agent_id`; when a new project has no agents, the sidebar offers a Create default assistant action.

This frontend is built against the current backend OpenAPI contract:

- `POST /auth/register`
- `POST /auth/login`
- `GET /auth/me`
- `GET/POST /organizations`
- `GET/POST /projects`
- `GET/POST/PUT/DELETE /agents`
- `GET/POST/PUT/DELETE /conversations`
- `GET/POST/PUT/DELETE /messages`
- `GET /documents`
- `POST /documents/upload`
- `GET /documents/{id}/download`
- `DELETE /documents/{id}`
- `POST /ai/chat`
- `POST /ai/chat/stream`

Authentication uses the backend's OAuth2 password flow and bearer access tokens. No Supabase, Lovable Cloud auth, Google OAuth, or second user database is used.

## Run

```bash
npm install
npm run dev
```

Create `.env` from `.env.example` if needed:

```text
VITE_API_BASE_URL=http://127.0.0.1:8000
```

## Build

```bash
npm run build
```

The frontend intentionally does not fabricate live RAG diagnostics that are not exposed by the backend OpenAPI response. The Evaluation page is a labeled benchmark snapshot, while the chat page renders the backend's real response and returned sources.
