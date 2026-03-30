# Meridian — AI-Powered Study Planner

> Smart academic assistant for personalized study schedules, AI flashcard generation, and progress tracking.

![Next.js](https://img.shields.io/badge/Next.js-14-black?logo=next.js)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109-009688?logo=fastapi)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-336791?logo=postgresql)
![TypeScript](https://img.shields.io/badge/TypeScript-5.3-3178C6?logo=typescript)
![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python)
![License](https://img.shields.io/badge/license-MIT-green)

## Features

- [x] **JWT Authentication** — secure register/login with HTTP Bearer tokens
- [x] **Course & Topic Management** — color-coded courses, difficulty ratings, exam countdowns
- [x] **AI Study Schedule** — GPT-4o generates personalized weekly plans based on exams and availability
- [x] **AI Flashcard Generator** — extract key concepts from notes automatically
- [x] **Spaced Repetition** — SM-2 algorithm schedules cards for optimal retention
- [x] **Study Session Tracker** — start/stop timer with mood logging
- [x] **Progress Dashboard** — study streak, weekly hours chart, per-course distribution
- [x] **Email Reminders** — daily digest of due cards and upcoming exams (SendGrid)
- [x] **Dark mode first** — clean, professional UI inspired by Linear and Notion

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js 14 (App Router), TypeScript, Tailwind CSS |
| UI Components | shadcn/ui, Radix UI, Recharts |
| Data Fetching | TanStack Query v5 |
| Form Validation | React Hook Form + Zod |
| Backend | Python 3.11, FastAPI, SQLAlchemy (async) |
| Database | PostgreSQL 15 via asyncpg |
| Migrations | Alembic |
| Auth | JWT (python-jose + passlib/bcrypt) |
| AI | OpenAI GPT-4o |
| Email | SendGrid |
| Infrastructure | Docker Compose, GitHub Actions CI/CD |
| Deployment | Vercel (frontend) + Railway (backend) + Supabase (DB) |

## Project Structure

```
meridian/
├── backend/          # FastAPI application
│   ├── app/
│   │   ├── models/   # SQLAlchemy ORM models
│   │   ├── schemas/  # Pydantic request/response models
│   │   ├── routers/  # API route handlers
│   │   ├── services/ # Business logic (AI, SM-2, email)
│   │   └── core/     # Auth, deps, exceptions
│   ├── alembic/      # Database migrations
│   └── tests/        # pytest test suite
└── frontend/         # Next.js application
    └── src/
        ├── app/      # App Router pages
        ├── components/
        ├── hooks/    # TanStack Query hooks
        ├── lib/      # API client, auth, utils
        └── types/    # Shared TypeScript types
```

## Local Setup

### Prerequisites
- Docker & Docker Compose
- Node.js 20+ (for frontend dev)
- Python 3.11+ (for backend dev)
- OpenAI API key

### Docker (recommended)

```bash
# Clone the repo
git clone https://github.com/yourusername/meridian.git
cd meridian

# Set environment variables
cp backend/.env.example backend/.env
# Edit backend/.env and add your OPENAI_API_KEY

# Start everything
make dev

# In a second terminal, run migrations and seed
make migrate
make seed
```

Visit:
- Frontend: http://localhost:3000
- Backend API docs: http://localhost:8000/docs
- Demo login: `demo@meridian.app` / `demo123456`

### Manual setup

```bash
# Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # edit with your values
alembic upgrade head
uvicorn app.main:app --reload

# Frontend (separate terminal)
cd frontend
npm install
cp .env.local.example .env.local
npm run dev
```

## Environment Variables

### Backend (`backend/.env`)

| Variable | Required | Description |
|---|---|---|
| `DATABASE_URL` | Yes | Async PostgreSQL connection string |
| `SECRET_KEY` | Yes | JWT signing secret (generate with `openssl rand -hex 32`) |
| `ALGORITHM` | No | JWT algorithm (default: `HS256`) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | No | Token TTL (default: `30`) |
| `OPENAI_API_KEY` | Yes | OpenAI API key for AI features |
| `SENDGRID_API_KEY` | No | SendGrid key for email reminders |
| `FROM_EMAIL` | No | Sender address (default: `noreply@meridian.app`) |
| `DEBUG` | No | Enable SQL echo (default: `false`) |

### Frontend (`frontend/.env.local`)

| Variable | Description |
|---|---|
| `NEXT_PUBLIC_API_URL` | Backend URL (default: `http://localhost:8000`) |

## API Documentation

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Running Tests

```bash
make test
# or
cd backend && pytest -v
```

## Contributing

1. Fork the repo
2. Create a feature branch: `git checkout -b feat/your-feature`
3. Commit your changes: `git commit -m "feat: add your feature"`
4. Push: `git push origin feat/your-feature`
5. Open a pull request

## License

MIT © 2024
