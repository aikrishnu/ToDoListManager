# Tech Stack

## Backend (Python 3.12)
- FastAPI: REST API under /api/v1, auto-generated docs at /docs
- Pydantic v2: request/response models and settings (reads .env)
- Uvicorn: ASGI server

## Database
- PostgreSQL (Supabase or Neon free tier)
- SQLAlchemy 2.0 (ORM) + Alembic (migrations)

## Frontend
- Jinja2 templates + HTMX + Tailwind CSS (server-rendered, stays in Python)
- Responsive, mobile-first layout

## Data and Analytics
- pandas: load tasks into DataFrames for Insights (completion rate,
  overdue trends, tasks per week)
- NumPy: numeric work behind the stats (rolling averages, percentiles)
- Jupyter: prototype queries and charts before they become API endpoints

## AI Features (later)
- Claude API for "quick add" (e.g. "call dentist tomorrow 5pm" becomes a task)
- Pydantic validates the JSON the model returns before saving anything

## Authentication
- Phase 1: none (seeded default user via get_current_user())
- Phase 2: FastAPI dependency with JWT sessions or Auth provider

## Tooling
- uv or pip + venv, Ruff (lint/format), pytest + httpx (tests)
- GitHub Actions for CI, Render/Railway/Fly.io for hosting