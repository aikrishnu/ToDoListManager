# Architecture

## Overview
A server-rendered web app. One FastAPI application serves HTML pages (Jinja2 + HTMX) and a
JSON API. Business logic lives in a service layer; all database access goes through
repositories that are always scoped to a user. It runs on Vercel as serverless functions
and stores data in Supabase PostgreSQL.

## System Diagram

```
Browser (HTMX + Tailwind)
        |  HTTPS
        v
+---------------------- Vercel (serverless) ----------------------+
| FastAPI app                                                      |
|  Routers:  web/ (HTML + HTMX fragments)   api/v1 (JSON)          |
|  Dependencies: get_db, get_current_user                          |
|  Services:  TaskService  ListService  InsightsService            |
|             QuickAddService (Claude + Pydantic)                  |
|  Repositories (SQLAlchemy, user-scoped)                          |
+--------------|-----------------------------------|---------------+
               v                                   v
   Supabase PostgreSQL (pooler)             Claude API
   Supabase Auth (Phase 2)
   Supabase Realtime (Phase 2, optional)
```

## Layers and Responsibilities
| Layer | Responsibility | Rule |
|---|---|---|
| Routers | Parse request, call a service, return HTML or JSON | No business logic or SQL |
| Schemas (Pydantic) | Validate input, shape output | One set shared by web and API |
| Services | Business rules (default Inbox, list deletion, completion) | No HTTP objects |
| Repositories | All SQL; every method takes `user_id` | Never query without a user filter |
| Models | SQLAlchemy tables matching DATABASE_SCHEMA.md | |
| Dependencies | `get_db`, `get_current_user` | The only place auth lives |

## Folder Structure
```
app/
  main.py              # FastAPI app instance (`app`), router registration
  config.py            # Pydantic Settings (environment variables)
  db.py                # engine (NullPool), session
  models/              # SQLAlchemy models
  schemas/             # Pydantic models
  repositories/        # task_repo.py, list_repo.py, user_repo.py
  services/            # task_service.py, list_service.py,
                       # insights_service.py, quick_add_service.py
  routers/
    api/v1/            # tasks.py, lists.py, insights.py
    web/               # pages.py (full pages + HTMX fragments)
  auth/                # deps.py (get_current_user), later: supabase_jwt.py
  templates/           # Jinja2 (base.html, partials/)
public/                # compiled Tailwind CSS, htmx.min.js (served statically by Vercel)
migrations/            # Alembic (run from local/CI, not on Vercel)
notebooks/             # Jupyter experiments (not deployed)
scripts/               # seed.py
tests/                 # unit/, api/, e2e/
docs/
```

## Serverless Considerations
- **Connections:** use the Supabase pooled connection string, `NullPool`, and disable prepared
  statements. Otherwise bursts of requests exhaust database connections.
- **No local state:** no files, in-memory caches or background threads that must survive
  between requests; durable data lives in Supabase.
- **Cold starts:** import heavy libraries (pandas/NumPy) lazily inside the Insights service so
  ordinary task requests stay fast.
- **Migrations:** run `alembic upgrade head` from your machine or GitHub Actions using
  `DIRECT_URL`, never from the Vercel runtime.
- **Static files:** Tailwind is compiled before deploy and served from `public/`.
- **Limits:** Hobby plan functions allow up to 300 s; Python bundles up to 500 MB.

## Key Data Flows

**Create a task (HTMX)**
1. Form posts to `/tasks`; router validates with a Pydantic schema
2. `TaskService.create()` applies defaults (Inbox list, priority 2)
3. `TaskRepo.add(user_id, ...)` inserts the row
4. Router returns the new task row as an HTML fragment; HTMX inserts it

**Today view**
1. HTMX GET `/views/today` -> `TaskService.today(user)`
2. Repo query: open tasks due before the end of today in the user's timezone (overdue first)
3. Rendered as a partial and swapped into the page

**Insights**
1. `GET /api/v1/insights` -> `InsightsService`
2. Repo returns lightweight rows -> `pandas.read_sql` DataFrame
3. pandas/NumPy compute completion rate, weekly counts, overdue count, rolling average
4. Pydantic response model serializes the result

**AI quick-add**
1. `POST /api/v1/tasks/quick-add` with text + timezone
2. `QuickAddService` sends text, current date and timezone to the Claude API
3. Reply parsed as JSON and validated by Pydantic `TaskDraft`
4. Valid -> returned as a proposal; invalid/error -> 422/503 and UI falls back to the manual form
5. Nothing is saved until the user confirms

## Authentication Strategy
```python
# auth/deps.py
def get_current_user(db = Depends(get_db)) -> User:
    return user_repo.get_default(db)          # Phase 1
    # Phase 2: verify Supabase JWT (Authorization header or session cookie),
    # map its `sub` to users.auth_user_id (create the row on first login), else 401
```
Everything depends on `get_current_user`, so Phase 2 changes this function, adds login pages
that call Supabase Auth, and adds permission checks for shared lists.

## Cross-cutting Concerns
- **Config:** Pydantic `Settings` loads env vars; `.env.example` lists them; Vercel holds production values
- **Errors:** one exception handler maps domain errors to 4xx and logs 5xx
- **Timezones:** store UTC; convert using the user's timezone at the edge
- **Logging:** structured logs with a request id (Vercel collects stdout)
- **Secrets:** Claude API key and Supabase service key are server-side only
- **Testing:** repositories tested against a real Postgres test database; services with fakes; API via `httpx`/`TestClient`

## Deployment
```
GitHub PR -> GitHub Actions (ruff, pytest) -> Vercel preview deploy
merge to main -> Vercel production deploy
migrations: GitHub Action / local -> Supabase (DIRECT_URL)
```

## Phase 2 Changes (multi-user)
| Area | Change |
|---|---|
| Auth | Supabase Auth; real `get_current_user`; first account claims the default user's data |
| Repositories | Access check becomes "owner OR member via list_members" |
| Services | Invite, role and remove-member operations |
| Schema | Enable `list_members`, `tasks.assigned_to`, `users.auth_user_id` |
| Optional | Supabase Realtime for live updates on shared lists |

## Decisions and Trade-offs
- **HTMX over a React SPA:** keeps everything in Python with one build pipeline. Less client-side
  interactivity; the JSON API stays available for a future SPA.
- **Repositories over ad-hoc queries:** one place to enforce `user_id` filtering, the main
  safeguard for multi-user.
- **App-level authorization plus RLS as backup:** the backend connects with a privileged role
  that bypasses RLS, so the app enforces access; RLS blocks accidental exposure through
  Supabase's auto-generated REST API.
- **Monolith:** one deployable is plenty at this scale.
