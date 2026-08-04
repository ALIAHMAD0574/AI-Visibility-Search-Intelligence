# AI Visibility API

**AI Visibility Intelligence API** – a Flask‑based service that discovers search queries, scores their visibility, and generates content recommendations using LLM agents.

## Architecture Overview

- **Framework**: Flask with an application‑factory pattern for clean separation and testability.
- **Database**: SQLAlchemy with PostgreSQL as the production default (`DATABASE_URL` env var). SQLite is retained for quick local testing.
- **Agents**: Three independent agents (`QueryDiscoveryAgent`, `VisibilityScoringAgent`, `ContentRecommendationAgent`) share a common `BaseAgent` that abstracts LLM calls.
- **LLM Integration**:
  - Supports **Google Gemini** and **OpenAI** models.
  - Model names are **configurable via environment variables** (`GEMINI_MODEL_NAME`, `OPENAI_MODEL_NAME`).
  - If no API key is provided, agents fall back to deterministic mock responses for reliable testing.
- **Swagger UI**: Full OpenAPI documentation available at `/apidocs`.

## Key Improvements

- **PostgreSQL migration** – `docker-compose.yml` now spins up a PostgreSQL container and the app reads `DATABASE_URL`.
- **Environment‑driven model selection** – no hard‑coded model names; set them in `.env`.
- **Prompt engineering** – refined prompts to reduce redundancy and enforce strict JSON schemas.
- **Docker‑ready** – `docker compose up --build` builds and runs the API and DB in one command.

## Setup Instructions

### 1️⃣ Clone & Install
```bash
git clone <repo‑url>
cd ai_visibility_api
```

### 2️⃣ Environment Variables
```bash
cp .env.example .env
# Edit .env and set your API keys and optional model names
# Example:
# GEMINI_API_KEY=your_gemini_key
# OPENAI_API_KEY=your_openai_key
# GEMINI_MODEL_NAME=gemini-2.5-flash   # (default)
# OPENAI_MODEL_NAME=gpt-4o            # (default)
# DATABASE_URL=postgresql://postgres:postgres@db:5432/ai_visibility
```

### 3️⃣ Local Development (virtualenv)
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Initialise the database (SQLite for quick dev)
export FLASK_APP=run.py
flask db upgrade

flask run  # http://localhost:5000
```

### 4️⃣ Docker (Production‑ready)
```bash
docker compose up --build
```
The API will be reachable at `http://localhost:5000` and the PostgreSQL DB runs on port **5433** (host) to avoid conflicts.

## Usage Example
```bash
curl -X POST "http://localhost:5000/api/v1/profiles/<profile_uuid>/run" -H "accept: application/json" -d ""
```
The response includes:
- `queries_discovered`
- `queries_scored`
- `top_opportunity_queries`
- `recommendations` (now with concise, non‑redundant titles).

## Testing & Swagger
- Visit `http://localhost:5000/apidocs` to explore all endpoints.
- Run `pytest` (if tests are added) for CI.

## Trade‑offs & Future Work
- **Mocked search data** – real SEO APIs can be plugged in.
- **Synchronous pipeline** – migrate to Celery/Redis for async processing.
- **Prompt tuning** – further reduce token usage and improve relevance.

---
*Happy hacking!*

## Setup Instructions

### 1. Environment Setup

Copy the environment example and add your OpenAI API key:
```bash
cp .env.example .env
# Edit .env and set OPENAI_API_KEY
```

### 2. Local Setup (Virtual Environment)
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Initialize the database
export FLASK_APP=run.py
flask db init
flask db migrate -m "Initial migration"
flask db upgrade

# Run the app
flask run
```

### 3. Docker Setup (Alternative)
```bash
docker-compose up --build
```
This will automatically expose the API on `http://localhost:5000`.

## Tradeoffs

- **Mocked Search APIs**: I did not implement direct third-party data calls (DataForSEO, Ahrefs) because I lack a subscription, so random realistic values are generated for volume and difficulty.
- **Synchronous Execution**: The pipeline runs synchronously. For production, I would use Celery to offload this process to a background worker to avoid HTTP timeout errors.
