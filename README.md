# OpenClaw Lab

A local developer assistant that reviews source code with a model running in [Ollama](https://ollama.com), stores each review, and shows the results in a small web app.

You paste a file name and source text. The API asks the model for a structured review, saves the assessment and findings, and keeps the original source on disk. The web app lists past reviews, opens the stored source, and compares two reviews by finding id.

## How a review is produced

`reviewer/llm_reviewer.py` sends the source to a model provider. The default provider is `llm/ollama.py`, which calls Ollama's chat API and expects JSON matching `ReviewResult` in `reviewer/schemas.py`.

A review has a file name, an overall assessment, and a list of findings. Each finding has an id, a category (`correctness`, `performance`, `security`, or `code_quality`), a severity (`low`, `medium`, `high`, or `critical`), a claim, an explanation, and evidence from the source.

The default model is `qwen2.5:3b-16k` at `http://localhost:11434`.

## What the API stores

The FastAPI app in `api/` writes reviews to a local SQLite database, `developer_assistant.db`. Original source text is stored as files under `review_sources/`. Both stay on your machine and are not part of this repository.

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/health` | Health check |
| `POST` | `/review` | Review source text and save the result |
| `GET` | `/reviews` | List saved reviews, newest first |
| `GET` | `/reviews/{id}/source` | Return the stored source for one review |
| `GET` | `/reviews/{newer_id}/compare/{older_id}` | Mark findings as new, resolved, or unchanged |

## Repository layout

- `api/` — HTTP API, SQLite models, and source-file storage
- `reviewer/` — prompt, schema validation, and benchmark runner
- `llm/` — model provider interface and the Ollama client
- `evaluation/` — finding matching, quality checks, and semantic evaluation
- `benchmarks/` — review cases and saved evaluation results
- `frontend/` — React app (Vite) for submitting code, history, and comparisons
- `tests/` — unit tests for the reviewer, provider, and evaluation code

## Run it locally

Python 3.11, Node.js, and a running Ollama server are required. Pull the model once:

```bash
ollama pull qwen2.5:3b-16k
```

Install the Python packages and start the API from the repository root:

```bash
pip install fastapi uvicorn pydantic sqlalchemy
uvicorn api.main:app --reload
```

The API listens on `http://127.0.0.1:8000`.

Start the web app in another terminal:

```bash
cd frontend
npm install
npm run dev
```

The app runs at `http://localhost:5173` and talks to the API on port 8000.

## Tests

Provider tests fake the Ollama HTTP call, so the suite does not need a running model:

```bash
python -m pytest
```
