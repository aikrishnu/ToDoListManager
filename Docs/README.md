# To Do List Manager

A fast, simple web app for capturing and organizing tasks. It starts as a single-user app and
is designed to grow into a multi-user app with shared lists.

> **Status:** Planning complete; Phase 1 (single-user) in development. See [docs/TASKS.md](docs/TASKS.md).

## Features

**Phase 1: Single-user**
- Create, edit, complete and delete tasks (title, notes, due date, priority)
- Lists, with a protected Inbox
- Today, Upcoming and Completed views, plus search and sorting

**Phase 1.5**
- Insights: completion rate, weekly completions, overdue count (pandas + NumPy)
- AI quick-add: type "call dentist tomorrow 5pm" and confirm the proposed task

**Phase 2: Multi-user**
- Accounts and login (Supabase Auth: email + Google)
- Shared lists with Owner / Editor / Viewer roles and task assignment

## Tech Stack

| Area | Choice |
|---|---|
| Backend | Python 3.12, FastAPI, Pydantic v2 |
| Database | Supabase (PostgreSQL), SQLAlchemy 2.0, Alembic |
| Frontend | Jinja2, HTMX, Tailwind CSS |
| Analytics | pandas, NumPy, Jupyter |
| AI | Claude API (quick-add) |
| Auth (Phase 2) | Supabase Auth |
| Hosting | Vercel (serverless Python) |
| Tooling | Ruff, pytest, Playwright, GitHub Actions |

Details: [docs/TECH_STACK.md](docs/TECH_STACK.md)

## Getting Started

### Prerequisites
- Python 3.12+
- A free [Supabase](https://supabase.com) project (or a local PostgreSQL 16+ for development)
- Node.js or the Tailwind standalone CLI (to build CSS)
- A [Vercel](https://vercel.com) account for deployment

### Setup

```bash
# 1. Clone
git clone https://github.com/<your-username>/<repo-name>.git
cd <repo-name>

# 2. Create a virtual environment and install dependencies
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 3. Configure environment variables
cp .env.example .env
# Edit .env: set DATABASE_URL (pooled) and DIRECT_URL (direct) from Supabase
# (Project Settings -> Database -> Connection string), plus ANTHROPIC_API_KEY for quick-add

# 4. Create tables and seed the default user + Inbox (uses DIRECT_URL)
alembic upgrade head
python scripts/seed.py

# 5. Build CSS into public/ (leave running in a second terminal while developing)
npx tailwindcss -i app/static/src.css -o public/app.css --watch

# 6. Run the app
uvicorn app.main:app --reload
```

Then open:
- App: http://localhost:8000
- API docs: http://localhost:8000/docs

### Local PostgreSQL alternative (Docker)
```bash
docker run --name todo-db -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=todo \
  -p 5432:5432 -d postgres:16
```
Use `postgresql+psycopg://postgres:postgres@localhost:5432/todo` for both `DATABASE_URL` and `DIRECT_URL`.

## Usage
- Type a task in the **Add a task** bar and press Enter
- Click a task to edit its details; changes save automatically
- Use the sidebar to switch between Inbox, Today, Upcoming, Completed and your lists
- Try **Quick add** (Phase 1.5) with natural text like "pay rent friday"
- Keyboard: `n` or `/` focuses the Add bar, `Esc` closes panels, `Space` toggles the focused task

## Development

```bash
pytest                          # run tests
pytest --cov=app                # with coverage (target: 80%+)
ruff check . && ruff format .   # lint and format
alembic revision --autogenerate -m "describe change"   # new migration
alembic upgrade head            # apply migrations (uses DIRECT_URL)
jupyter lab                     # explore data in notebooks/
playwright install && pytest tests/e2e   # end-to-end tests
```

## Project Structure

```
app/
  main.py          # FastAPI app instance
  config.py        # settings (environment variables)
  db.py            # engine (NullPool) and session
  models/          # SQLAlchemy models
  schemas/         # Pydantic models
  repositories/    # all database access (always user-scoped)
  services/        # business logic
  routers/         # api/v1 (JSON) and web (HTML/HTMX)
  auth/            # get_current_user and (Phase 2) Supabase JWT verification
  templates/       # Jinja2 templates
public/            # compiled CSS and static assets
migrations/        # Alembic
notebooks/         # Jupyter experiments (not deployed)
scripts/           # seed and utility scripts
tests/             # unit, api, e2e
docs/              # project documentation
```

## Documentation

| Document | Purpose |
|---|---|
| [PRD](docs/PRD.md) | Problem, audience, features, scope |
| [DESIGN](docs/DESIGN.md) | UI/UX guidelines and accessibility |
| [TECH_STACK](docs/TECH_STACK.md) | Languages, frameworks, services |
| [ARCHITECTURE](docs/ARCHITECTURE.md) | Components, data flow, serverless notes |
| [DATABASE_SCHEMA](docs/DATABASE_SCHEMA.md) | Tables, keys, relationships, RLS |
| [API_DOCUMENTATION](docs/API_DOCUMENTATION.md) | Endpoints and formats |
| [USER_FLOWS](docs/USER_FLOWS.md) | Key user journeys |
| [ACCEPTANCE_CRITERIA](docs/ACCEPTANCE_CRITERIA.md) | Definition of done per feature |
| [TASKS](docs/TASKS.md) | Build plan and progress |

## Deployment (Vercel + Supabase)

1. Create a Supabase project; copy the **pooled** (transaction mode) and **direct** connection strings.
2. Apply migrations from your machine or a GitHub Action, using the direct connection:
   `DATABASE_URL=$DIRECT_URL alembic upgrade head`
3. Import the GitHub repo into Vercel (it detects FastAPI). Confirm the entry file exposing `app`
   (for example `app/main.py`) against Vercel's current FastAPI docs.
4. Add the environment variables from `.env.example` in Vercel (Project Settings -> Environment Variables).
   Never commit real values.
5. Build Tailwind into `public/` as part of the Vercel build step.
6. Exclude `notebooks/`, `tests/` and `docs/` from the function bundle (`vercel.json`).
7. Deploy and check `/api/v1/health`.

Migrations never run inside Vercel; they are a separate step against Supabase.

## Roadmap
- [x] Planning and documentation
- [ ] Phase 1: single-user app
- [ ] Phase 1.5: Insights and AI quick-add
- [ ] Phase 2: Supabase Auth and shared lists

## Contributing
1. Create a branch: `git checkout -b feature/short-description`
2. Reference the task ID in commits, e.g. `T-044: add task bar validation`
3. Make sure `ruff` and `pytest` pass, then open a pull request

## License
Choose a license (for example MIT) and add a `LICENSE` file, or keep the repo private.
