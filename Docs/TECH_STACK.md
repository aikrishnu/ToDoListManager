# Tech Stack

## Backend (Python 3.12)
- **FastAPI**: REST API under /api/v1, auto-generated docs at /docs
- **Pydantic v2**: request/response models and settings (reads environment variables)
- **SQLAlchemy 2.0 + Alembic**: ORM and migrations
- **psycopg 3**: PostgreSQL driver

## Database: Supabase (managed PostgreSQL)
- App connects through Supabase's **pooled connection string** (transaction mode) because
  serverless functions open many short-lived connections
- SQLAlchemy configured with `NullPool` and prepared statements disabled
- Alembic migrations run from local/CI using the **direct connection string**
- Row Level Security (RLS) enabled on all tables as defense in depth (see DATABASE_SCHEMA.md)

## Frontend
- Jinja2 templates + HTMX + Tailwind CSS (server-rendered, stays in Python)
- Responsive, mobile-first layout; compiled CSS and static assets live in `public/`

## Data and Analytics
- **pandas**: DataFrames for Insights (completion rate, overdue, weekly counts)
- **NumPy**: numeric work behind the stats (rolling averages, percentiles)
- **Jupyter**: prototype queries and charts in `notebooks/` before building endpoints

## AI Features (Phase 1.5)
- Claude API for quick-add (natural language to task draft)
- Pydantic validates the model's JSON before anything is saved

## Authentication
- Phase 1: none (seeded default user via `get_current_user()`)
- Phase 2: **Supabase Auth** (email + Google); FastAPI verifies the Supabase JWT in `get_current_user()`

## Hosting: Vercel
- FastAPI deployed as Python serverless functions (GitHub integration, preview deploys per PR)
- Environment variables set in the Vercel dashboard
- Keep the bundle lean: exclude `notebooks/`, `tests/`, `docs/` from the function (vercel.json)
- Python functions have a 500 MB uncompressed size limit; pandas + NumPy fit comfortably

## Tooling
- uv or venv + pip, Ruff (lint/format), pytest + httpx, Playwright (end-to-end)
- GitHub Actions: lint, test, and run migrations against Supabase

## Later (Phase 2+)
- Supabase Realtime for shared lists, email provider for invitations (e.g. Resend)
