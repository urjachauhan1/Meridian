# Meridian Backend

FastAPI + PostgreSQL backend for the Meridian AI Study Planner.

## Tech Stack

- Python 3.11 + FastAPI
- PostgreSQL via SQLAlchemy (async)
- Alembic migrations
- OpenAI GPT-4o for AI features
- JWT authentication (python-jose + passlib)
- APScheduler for background email jobs

## Local Setup

### Prerequisites
- Python 3.11+
- PostgreSQL 15+

### Install dependencies
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Configure environment
```bash
cp .env.example .env
# Edit .env with your values
```

### Run migrations
```bash
alembic upgrade head
```

### Start server
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## API Documentation

Visit `http://localhost:8000/docs` for interactive Swagger UI.
Visit `http://localhost:8000/redoc` for ReDoc documentation.

## Running Tests

```bash
pytest -v
```

## Running Migrations

```bash
# Create new migration after model changes
alembic revision --autogenerate -m "describe your change"

# Apply migrations
alembic upgrade head

# Rollback one migration
alembic downgrade -1
```

## Environment Variables

| Variable | Description | Default |
|---|---|---|
| `DATABASE_URL` | Async PostgreSQL connection string | `postgresql+asyncpg://...` |
| `SECRET_KEY` | JWT signing secret | — |
| `ALGORITHM` | JWT algorithm | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token TTL in minutes | `30` |
| `OPENAI_API_KEY` | OpenAI API key for AI features | — |
| `SENDGRID_API_KEY` | SendGrid key for email reminders | — |
| `FROM_EMAIL` | Sender email for notifications | `noreply@meridian.app` |
