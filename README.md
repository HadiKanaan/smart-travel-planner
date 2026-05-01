# Smart Travel Planner

Smart Travel Planner is a full-stack AI travel agent system for trip recommendations using:

- FastAPI async backend with dependency injection and lifespan singletons
- React + Vite + Tailwind frontend
- PostgreSQL + pgvector for app data and embeddings
- LangGraph tool-calling agent with two-model strategy
- scikit-learn classifier with tracked experiments

## Project Structure

```
smart-travel-planner/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── dependencies.py
│   │   ├── routers/
│   │   ├── services/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── tools/
│   │   ├── ml/
│   │   └── alembic/
│   └── tests/
├── frontend/
├── docker-compose.yml
├── .env.example
└── README.md
```

## Quick Start

1. Copy .env.example to .env and add real keys.
2. Run docker compose up --build.
3. Backend: http://localhost:8000/docs
4. Frontend: http://localhost:5173

## Engineering Notes

- Singleton resources are loaded once in lifespan: DB engine, model, vector store, HTTP client, LLM clients.
- All request-path I/O is async.
- Tool failures are returned as structured results instead of uncaught exceptions.
- Webhook delivery uses timeout and retries and does not break user response path.

## TODO During Implementation Phases

- Fill ML training pipeline and evaluation results with real dataset.
- Ingest and evaluate RAG corpus with chunking rationale.
- Wire real external APIs and token usage cost accounting.
- Add screenshot of LangSmith multi-tool trace.

## LLM routing, token accounting, and cost example

- This scaffold routes mechanical work (argument extraction, RAG query rewriting) to a "cheap"
	model and routes final synthesis to a "strong" model. The routing is implemented in
	`backend/app/services/agent_service.py`.
- Token usage is estimated and logged per run in the `AgentRun.token_usage` field. The
	estimation uses a simple heuristic (4 characters per token) when a real client isn't
	provided. Replace with a tokenizer (e.g., `tiktoken`) for precise accounting.
- Cost configuration: set `CHEAP_LLM_COST_PER_1K` and `STRONG_LLM_COST_PER_1K` in `.env`.

Example: one full planner query (honest estimate)

- Assumptions (defaults in `backend/app/config.py`):
	- `CHEAP_LLM_COST_PER_1K = $0.003`
	- `STRONG_LLM_COST_PER_1K = $0.03`
- Typical token estimate used by the scaffold for a single run:
	- Cheap model calls (3 mechanical steps) ≈ 3 * 150 tokens = 450 tokens
	- Strong model final synthesis ≈ 400 tokens
	- Total tokens ≈ 850 tokens
- Cost calculation (using the defaults above):
	- Cheap cost = 450 / 1000 * $0.003 = $0.00135
	- Strong cost = 400 / 1000 * $0.03 = $0.012
	- Total ≈ $0.01335 per full query

This is an estimate. For real billing numbers, enable a real Azure/OpenAI client and
use returned `usage` metadata (the scaffold tries to read `usage` when calling a real client).
