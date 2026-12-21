# OpenClaw Lab — Local AI Code Review Assistant

A locally running AI-powered code review assistant built with **Python, FastAPI, React, and Ollama**.

OpenClaw Lab accepts source code, generates structured code-review findings using a locally hosted language model, stores review history, and provides a web interface to inspect and compare reviews.

The project also includes a benchmark and evaluation pipeline to assess review quality and the reliability of generated findings.

## Features

- **AI-powered code reviews:** Analyze submitted source code and generate structured findings.
- **Local model inference:** Uses Ollama, so review requests can be processed locally without relying on a hosted LLM API.
- **Structured output validation:** Uses Pydantic schemas to validate model-generated review results.
- **Review history:** Stores review assessments and findings in SQLite.
- **Source retention:** Saves submitted source files locally for later retrieval.
- **Review comparison:** Compare two reviews and identify new, resolved, and unchanged findings.
- **Evaluation pipeline:** Evaluate generated findings against expected findings.
- **Semantic evaluation:** Assess the correctness and verifiability of review findings.
- **Automated tests:** Test reviewer logic, model-provider behavior, schemas, and evaluation components.

## Architecture

```text
              React Frontend
                    |
                    | HTTP / REST
                    v
              FastAPI Backend
                    |
          +---------+---------+
          |                   |
          v                   v
     Review Pipeline      SQLite Database
          |
          v
     LLM Reviewer
          |
          v
     Ollama Provider
          |
          v
     Local Ollama Model
          |
          v
   Structured Review Output
          |
          v
   Pydantic Validation
          |
          v
   Store Review + Findings
```

## Technology Stack

| Layer | Technologies |
| --- | --- |
| Frontend | React, Vite, JavaScript |
| Backend | Python, FastAPI |
| AI / LLM | Ollama, Qwen 2.5 |
| Validation | Pydantic |
| Database | SQLite, SQLAlchemy |
| Testing | Pytest |
| Evaluation | Custom benchmark and semantic evaluation pipeline |

## How Code Review Works

1. The user submits a file name and source code through the React application.
2. The frontend sends the request to the FastAPI backend.
3. The reviewer constructs a prompt and sends it to the configured Ollama model.
4. The model returns a structured review containing an overall assessment and findings.
5. Pydantic validates the response against the expected review schema.
6. The backend stores the review in SQLite and saves the original source locally.
7. The frontend can display previous reviews and compare review results.

Each finding includes information such as:

- Finding ID
- Category: correctness, performance, security, or code quality
- Severity: low, medium, high, or critical
- Claim
- Explanation
- Source-code evidence

## Project Structure

```text
openclaw-lab/
├── api/                 # FastAPI application, database and source storage
├── benchmarks/          # Benchmark datasets and evaluation results
├── evaluation/          # Finding matching and evaluation logic
├── frontend/            # React application built with Vite
├── llm/                 # LLM provider interface and Ollama integration
├── reviewer/            # Review prompts, schemas and review pipeline
├── tests/               # Automated tests
├── requirements.txt     # Python dependencies
├── README.md
└── .gitignore
```

## Getting Started

### Prerequisites

- Python 3.11 or later
- Node.js and npm
- Ollama installed and running

### 1. Clone the repository

```bash
git clone <repository-url>
cd openclaw-lab
```

### 2. Set up Ollama

Pull the default model:

```bash
ollama pull qwen2.5:3b-16k
```

Make sure the Ollama service is running and accessible at:

```text
http://localhost:11434
```

### 3. Set up the Python backend

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the FastAPI server from the repository root:

```bash
uvicorn api.main:app --reload
```

The backend will be available at:

```text
http://127.0.0.1:8000
```

FastAPI interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

### 4. Set up the frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

The frontend will be available at:

```text
http://localhost:5173
```

## API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/health` | Check API health |
| POST | `/review` | Submit source code for review |
| GET | `/reviews` | Retrieve review history |
| GET | `/reviews/{id}/source` | Retrieve source code associated with a review |
| GET | `/reviews/{newer_id}/compare/{older_id}` | Compare two reviews |

## Benchmarking and Evaluation

The project includes a custom benchmark dataset containing code-review scenarios and expected findings.

The evaluation components cover:

- Matching generated findings against expected findings.
- Checking review quality and identifying potential issues.
- Evaluating semantic correctness and evidence.
- Classifying findings by assessment verdict.
- Running judge-calibration experiments.

Benchmark datasets and result files are maintained under `benchmarks/` to make evaluation experiments and prompt-version comparisons reproducible.

The results are experimental measurements, not a guarantee that every generated review is correct. Local model performance can vary depending on the model and prompt configuration.

## Running Tests

From the repository root, with the virtual environment activated:

```bash
python -m pytest
```

The provider tests mock the Ollama HTTP interaction, so the complete test suite does not require a running model.

## Local Data and Privacy

The application stores its SQLite database and submitted source files locally.

The following are intentionally excluded from version control:

- Local SQLite databases
- Original submitted source files
- Personal development notes and documentation
- Environment files and secrets
- Python and frontend build artifacts

The default model runs through Ollama on the local machine. Review data is stored locally by this application.

## Current Scope

OpenClaw Lab is an evolving project focused on exploring local LLM integration, structured AI output, backend API development, and systematic evaluation of AI-generated code reviews.

The project is intended as a practical exploration of building and evaluating AI-assisted developer tools.
