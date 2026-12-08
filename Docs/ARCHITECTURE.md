# Architecture

## Overview
A server-rendered web app. One FastAPI service handles HTML pages (Jinja2 + HTMX)
and a JSON API. Business logic sits in a service layer, and all database access
goes through repositories that are always scoped to a user.

## System Diagram

```
Browser (HTMX + Tailwind)
        |  HTTPS
        v
+-------------------------------------------+
| FastAPI app                               |
|                                           |
|  Routers                                  |
|   |- web/   (HTML pages, HTMX fragments)  |
|   `- api/v1 (JSON endpoints)              |
|        |                                  |
|  Dependencies: get_current_user, get_db   |
|        |                                  |
|  Services (business rules)                |
|   |- TaskService   |- ListService         |
|   |- InsightsService (pandas / NumPy)     |
|   `- QuickAddService (Claude + Pydantic)  |
|        |                                  |
|  Repositories (SQLAlchemy, user-scoped)   |
+--------|----------------------------------+
         v                          v
   PostgreSQL                 Claude API
```

## Layers and Responsibilities
| Layer | Responsibility | Rule |
|---|---|---|
| Routers | Parse request, call a service, return HTML or JSON | No business logic or SQL |
| Schemas (Pydantic) | Validate input and shape output | One set shared by web and API |
| Services | Business rules (default Inbox, list deletion, completion) | No HTTP objects |
| Repositories | All SQL; every method takes `user_id` | Never query without a user filter |
| Models | SQLAlchemy tables matching DATABASE_SCHEMA.md | |
| Dependencies | `get_db`, `get_current_user` | The only place auth lives |

## Folder Structure
```
app/
  main.py              # app factory, router registration
  config.py            # Pydantic Settings (reads .env)
  db.py                # engine, session
  models/              # SQLAlchemy models
  schemas/             # Pydantic models
  repositories/        # task_repo.py, list_repo.py
  services/            # task_service.py, list_service.py,
                       # insights_service.py, quick_add_service.py
  routers/
    api/v1/            # tasks.py, lists.py, insights.py
    web/               # pages.py (full pages + HTMX fragments)
  auth/                # deps.py (get_current_user), later: security.py
  templates/           # Jinja2 (base.html, partials/)
  static/              # compiled Tailwind CSS, htmx.min.js
migrations/            # Alembic
notebooks/             # Jupyter experiments (not deployed)
tests/                 # unit/, api/
docs/
```

## Key Data Flows

**Create a task (HTMX)**
1. Form posts to `/tasks` -> router validates with a Pydantic schema
2. `TaskService.create()` applies defaults (Inbox list, priority 2)
3. `TaskRepo.add(user_id, ...)` inserts the row
4. Router returns the new task row as an HTML fragment; HTMX inserts it

**Today view**
1. HTMX GET `/views/today` -> `TaskService.today(user)`
2. Repo query: open tasks with `due_at` before end of today (user's timezone)
3. Rendered as a partial and swapped into the page

**Insights**
1. `GET /api/v1/insights` -> `InsightsService`
2. Repo returns lightweight rows -> `pandas.read_sql` DataFrame
3. pandas/NumPy compute completion rate, weekly counts, overdue, rolling average
4. A Pydantic response model serializes the result

**AI quick-add**
1. User types "call dentist tomorrow 5pm" -> `POST /api/v1/tasks/quick-add`
2. `QuickAddService` sends text + current date and timezone to the Claude API
3. The reply is parsed as JSON and validated by a Pydantic `TaskDraft` model
4. Valid -> returned as a proposed task for the user to confirm
   Invalid or API error -> 422/503 and the UI falls back to the manual form
5. Nothing is saved until the user confirms

## Authentication Strategy
```python
# auth/deps.py
def get_current_user(db = Depends(get_db)) -> User:
    return user_repo.get_default(db)          # Phase 1
    # Phase 2: read session cookie / JWT, load that user, else raise 401
```
Everything else depends on `get_current_user`, so moving to multi-user changes
this function, adds login/signup routes, and adds permission checks for shared lists.

## Cross-cutting Concerns
- **Config:** Pydantic `Settings` loads env vars; `.env.example` lists them
- **Errors:** one exception handler maps domain errors to 4xx and logs 5xx
- **Timezones:** store UTC, convert using the user's timezone at the edge
- **Logging:** structured JSON logs with a request id
- **Secrets:** the Claude API key is server-side only, never sent to the browser
- **Testing:** repositories tested against a real Postgres (test database),
  services with fakes, API with `httpx` + FastAPI `TestClient`

## Deployment
```
GitHub -> GitHub Actions (ruff, pytest) -> Render / Railway / Fly.io
                                               |
                                   Neon / Supabase Postgres
```
- Run Alembic migrations on deploy
- One container, one process type to start; scale later if needed

## Phase 2 Changes (multi-user)
| Area | Change |
|---|---|
| Auth | Real `get_current_user`, signup/login/logout, password hashing |
| Repositories | Access check becomes "owner OR member via list_members" |
| Services | Invite, role, and remove-member operations |
| Schema | Enable `list_members`, `tasks.assigned_to`, `users.password_hash` |
| Optional | Websockets or polling for live updates on shared lists |

## Decisions and Trade-offs
- **HTMX over a React SPA:** keeps everything in Python and avoids a second
  build pipeline. The trade-off is less client-side interactivity. The JSON API
  stays available if you add a SPA later.
- **Repositories over calling SQLAlchemy from routes:** one place to enforce
  `user_id` filtering, which is the main safeguard for multi-user.
- **Monolith:** one deployable is plenty at this scale.