# TrustNews-AI Backend

Agentic AI-based Verified News Intelligence System

## Quick Start

### Prerequisites
- Python 3.11 - 3.14
- PostgreSQL database
- Redis server
- Poetry (Python package manager)
- supabase for cloud postgree
- upstash for redis cloud

### Installation

1. **Install Poetry** (if not already installed):
   ```bash
   curl -sSL https://install.python-poetry.org | python3 -
   ```

2. **Install dependencies**:
   ```bash
   cd backend
   poetry install
   ```

3. **Activate virtual environment**:
   ```bash
   poetry shell
   ```

4. **Configure environment variables**:
   Copy `.env.example` to `.env` and fill in your configuration:
   ```bash
   cp .env.example .env
   ```

### Running the Application

**Development server**:
```bash
uvicorn app.main:app --reload
```
**if the poetry shell not runed then use this command to start the server
```
poetry run uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`


### Database Commands

**Run migrations**:
```bash
poetry run alembic upgrade head
```

**Create new migration**:
```bash
poetry run alembic revision --autogenerate -m "description"
```



### Code Quality

**Format code**:
```bash
black .
isort .
```

**Type checking**:
```bash
mypy .
```

## Project Structure

```
backend/
|
├── app/
│   ├── agents/          # AI agent implementations
│   ├── api/             # FastAPI routes
│   ├── core/            # Core configuration
│   ├── events/          # Event handlers
│   ├── models/          # SQLAlchemy models
│   ├── schemas/         # Pydantic schemas
│   ├── services/        # Business logic
│   └── utils/           # Utilities
├── alembic/             # Database migrations
└── pyproject.toml       # Poetry configuration
```

## Dependencies

Main dependencies include:
- **FastAPI** - Web framework
- **SQLAlchemy** - ORM
- **Alembic** - Database migrations
- **spaCy** - NLP processing
- **sentence-transformers** - Text embeddings
- **Redis** - Caching and queues
- **httpx** - HTTP client

See `pyproject.toml` for complete dependency list.

### testing

## redis connection test

```
poetry run python -c "from app.core.redis import RedisClient; r = RedisClient.get_client(); print(r.ping())"
```

## supabase connection test

```
poetry run python check_supabase.py
```

## Ensure psycopg2 is installed

```
poetry add psycopg2-binary
```


## 🧪 How You Run It

```bash
# Emergency feeds
poetry run python run_scheduler.py emergency

# High priority
poetry run python run_scheduler.py high

# Normal feeds
poetry run python run_scheduler.py normal



