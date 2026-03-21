# 🌙 LetterLune

Cold email drafting service powered by LangGraph streaming pipeline.

## ⚙️ Setup

### 1. Clone and install

```bash
git clone <repo-url>
cd letterlune
uv sync
```

### 2. Configure environment

```bash
cp .env.dist .env
```

Edit `.env` and add your [Groq API key](https://console.groq.com):

```
GROQ_API_KEY=gsk_your_key_here
DB_PATH=./letterlune.db
```

### 3. Run locally

```bash
make run
# or
uv run uvicorn letterlune.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Run with Docker

```bash
docker compose up --build
```

## 📡 API

### `GET /health`
```bash
curl http://localhost:8000/health
```

### `POST /draft` — synchronous JSON
```bash
curl -X POST http://localhost:8000/draft \
  -H "Content-Type: application/json" \
  -d '{"company": "Acme Corp", "role": "CTO", "pain_point": "slow deploys"}'
```

### `POST /draft/stream` — SSE streaming
```bash
curl -X POST http://localhost:8000/draft/stream \
  -H "Content-Type: application/json" \
  -d '{"company": "Acme Corp", "role": "CTO", "pain_point": "slow deploys"}'
```

## 🧪 Tests

```bash
uv run pytest -v
```

## 🏗️ Tech Stack

| Component | Technology |
|---|---|
| Web framework | FastAPI + uvicorn |
| LLM | Groq API (`llama-3.3-70b-versatile`) via `langchain-groq` |
| Graph | LangGraph `StateGraph` |
| Streaming | `graph.astream_events()` → `StreamingResponse` |
| Database | `aiosqlite` |
| Config | `pydantic-settings` + `.env` |
