# AI Support Ticket Triage Service

A FastAPI-based backend service that automates the triage of incoming support events using an AI pipeline powered by Google Gemini.

## What It Does

Raw support text arrives via a webhook. A background worker processes it asynchronously, calls Gemini to classify and summarize the issue, and stores the result as a structured support ticket — without ever blocking the API.

```
Webhook → Redis Queue → Worker → Gemini → Ticket Created
```

## Architecture

```
┌─────────────┐     ┌───────┐     ┌────────┐     ┌─────────┐
│  POST       │     │       │     │        │     │         │
│  /webhook   │────▶│ Redis │────▶│ Worker │────▶│ Gemini  │
│             │     │ Queue │     │        │     │  API    │
└─────────────┘     └───────┘     └────────┘     └────┬────┘
                                                       │
┌─────────────┐                              ┌─────────▼────┐
│  GET /runs  │◀─────────────────────────────│   SQLite DB  │
│  GET /tickets│                             │  Run/Ticket  │
└─────────────┘                              └──────────────┘
```

**Components:**
- **FastAPI** — webhook ingestion and REST query endpoints
- **Redis** — message queue between API and worker
- **Worker** — standalone process that polls Redis and processes jobs
- **Gemini** — classifies and summarizes raw support text
- **SQLite** — persists runs and tickets (Postgres-ready via SQLAlchemy)

## Data Model

Each webhook call creates a **Run** (the processing job) and, upon completion, a **Ticket** (the structured output).

**Run lifecycle:** `pending → running → completed / failed`

**Ticket output fields:**
- `type` — `bug`, `crash`, `feature`, or `other`
- `severity_level` — `0` (CRITICAL) to `3` (LOW)
- `llm_summary` — neutral, professional summary of the issue
- `raw_text` — original user input, preserved as-is

## Tech Stack

| Layer | Technology |
|---|---|
| API Framework | FastAPI |
| ORM | SQLAlchemy 2.0 |
| Validation | Pydantic v2 |
| Database | SQLite (dev) / PostgreSQL-ready |
| Queue | Redis |
| AI | Google Gemini (gemini-2.5-flash) |
| Package Manager | uv |

## Getting Started

### Prerequisites

- Python 3.13+
- Redis running locally (`brew install redis && redis-server`)
- A Google Gemini API key (https://aistudio.google.com/app/apikey)

### Setup

```bash
# Clone the repo
git clone https://github.com/MazenYasser/fastapi-ai-triage.git
cd fastapi-ai-triage

# Install dependencies
uv sync

# Create .env file
echo "GEMINI_API_KEY=your_key_here" > .env

# Seed test data (creates a User with id=1)
python init_db.py
```

### Running

```bash
# Terminal 1 — API server
uvicorn main:app --reload

# Terminal 2 — Background worker
python worker.py
```

### Try It

```bash
# Submit a support event
curl -X POST http://localhost:8000/webhook \
  -H "Content-Type: application/json" \
  -d '{"user_id": 1, "raw_text": "The entire platform is down. None of our users can log in."}'

# Check the run status (use the run_id from the response above)
curl http://localhost:8000/runs/1

# View generated tickets
curl http://localhost:8000/tickets/
```

## API Endpoints

| Method | Path | Description |
|---|---|---|
| `POST` | `/webhook` | Submit a support event for processing |
| `GET` | `/runs` | List all processing runs |
| `GET` | `/runs/{id}` | Get status and details of a specific run |
| `GET` | `/tickets/` | List all generated tickets |
| `GET` | `/tickets/{id}` | Get a specific ticket |

## Project Structure

```
├── main.py               # FastAPI app and REST endpoints
├── worker.py             # Background job processor
├── database.py           # SQLAlchemy engine, session, Base
├── init_db.py            # Test data seeding
├── audit/
│   └── models.py         # Run ORM model + Pydantic schemas
├── iam/
│   └── models.py         # User ORM model
├── tickets/
│   └── models.py         # Ticket ORM model + Pydantic schemas
└── ingestion/
    ├── hook.py           # Webhook endpoint (APIRouter)
    └── llm_utils.py      # Gemini API integration
```

## Learning Context

This project was built as a learning exercise in FastAPI backend architecture, covering:

- Event-driven design with webhook ingestion
- Async processing via Redis queues
- SQLAlchemy ORM with relationships and foreign key constraints
- AI output validation with Pydantic schemas
- Session management and transaction lifecycle
- Separation of API, processing, and persistence layers
