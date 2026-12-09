# Tasks

Legend: `[ ]` to do, `[~]` in progress, `[x]` done. Tags show acceptance criteria covered (AC-n).
Work top to bottom within a milestone; each milestone ends with a demo-able result.

## Definition of Done (every task)
- Code merged via pull request with CI green (ruff + pytest)
- Tests written for new logic
- Related doc updated if behavior changed (API, schema, flows)
- Meets the matching acceptance criteria

---

## Phase 1: Single-user

### M0. Project setup
Result: the app runs locally and /health is served by FastAPI.
- [ ] T-001 Create repo structure from ARCHITECTURE.md (app/, public/, tests/, migrations/, notebooks/, docs/)
- [ ] T-002 Set up Python 3.12, virtual env (uv or venv), `requirements.txt` / `pyproject.toml`
- [ ] T-003 Add FastAPI + Uvicorn; `app/main.py` exposes `app` with `GET /api/v1/health`
- [ ] T-004 Pydantic Settings in `config.py`; read `DATABASE_URL`, `DIRECT_URL`, `APP_ENV` from env
- [ ] T-005 Add `.env.example` and `.gitignore` (`.env`, `__pycache__`, `.venv`, notebook checkpoints)
- [ ] T-006 Add Ruff and pytest; one passing smoke test for `/health`
- [ ] T-007 GitHub Actions workflow: install, ruff, pytest on every PR
- [ ] T-008 Write the first README (what it is, how to run locally)
- [ ] T-009 Create the Vercel project from the GitHub repo; confirm a first "hello" deploy works (AC-10)

### M1. Database (Supabase)
Result: tables exist in Supabase, seeded with the default user and Inbox. (AC-4, AC-10)
- [ ] T-010 Create a Supabase project; copy the pooled and direct connection strings into `.env`
- [ ] T-011 SQLAlchemy engine/session in `db.py` with `NullPool` and prepared statements disabled; `get_db` dependency
- [ ] T-012 Models: `User`, `List`, `Task` per DATABASE_SCHEMA.md (including check constraints)
- [ ] T-013 Set up Alembic (using `DIRECT_URL`); generate and apply the initial migration
- [ ] T-014 Seed script: default user (`is_default = true`) and its Inbox list
- [ ] T-015 Indexes migration (tasks by user/status/due, completed, full-text search)
- [ ] T-016 Enable RLS on every table with no public policies; verify the anon API returns nothing
- [ ] T-017 Test database fixture (separate Supabase project or local Postgres, rollback per test)

### M2. Core API: auth stub, lists, tasks
Result: everything in the API doc for lists and tasks works via `/docs`. (AC-1, AC-2, AC-4)
- [ ] T-020 `get_current_user()` dependency returning the default user (`auth/deps.py`)
- [ ] T-021 Pydantic schemas: `TaskCreate`, `TaskUpdate`, `TaskOut`, `ListCreate`, `ListOut`
- [ ] T-022 Standard error format + exception handlers (validation, not found, conflict)
- [ ] T-023 `ListRepo` (all methods take `user_id`) + tests
- [ ] T-024 `ListService`: create, rename, Inbox protection, duplicate-name check
- [ ] T-025 List endpoints: `GET/POST /lists`, `PATCH /lists/{id}`
- [ ] T-026 `DELETE /lists/{id}?tasks=move|delete` with the `list_not_empty` 409 rule
- [ ] T-027 `TaskRepo` (user-scoped) + tests
- [ ] T-028 `TaskService`: defaults (Inbox, priority 2), title validation, complete/reopen rules
- [ ] T-029 Task endpoints: `POST /tasks`, `GET /tasks/{id}`, `PATCH`, `DELETE`
- [ ] T-030 `POST /tasks/{id}/complete` and `/reopen` (sets/clears `completed_at`)
- [ ] T-031 `GET /tasks` with `list_id`, `status`, pagination
- [ ] T-032 API tests covering every AC-1 and AC-2 bullet

### M3. Web UI foundation
Result: you can add, view and complete tasks in the browser. (AC-1, design basics)
- [ ] T-040 Set up Jinja2 templates, Tailwind build (CLI) writing to `public/`, and HTMX
- [ ] T-041 `base.html`: layout shell, sidebar, main area; color tokens as CSS variables (light + dark)
- [ ] T-042 Sidebar partial with Inbox, Today, Upcoming, Completed, lists, Insights (placeholder link)
- [ ] T-043 Task list partial + task row component (checkbox, title, due date, priority badge)
- [ ] T-044 Add-task bar (HTMX post, inline "Title is required" error, 200-char counter)
- [ ] T-045 Complete/reopen from the checkbox (optimistic update) + Undo toast
- [ ] T-046 Empty states for each screen (copy from DESIGN.md)
- [ ] T-047 Loading skeletons for list views

### M4. Task detail, lists UI, delete flows
Result: full edit and organize experience. (AC-1, AC-2)
- [ ] T-050 Task detail panel (desktop side panel, mobile full screen)
- [ ] T-051 Autosave on blur + "Saved" indicator; reject blank title and restore old value
- [ ] T-052 Edit due date, priority, notes, move to another list
- [ ] T-053 Delete task with confirmation dialog + toast
- [ ] T-054 Create list from sidebar; rename inline (duplicate rejected)
- [ ] T-055 Delete list dialog: move to Inbox / delete tasks / cancel
- [ ] T-056 Hide rename/delete for Inbox

### M5. Views, search, sort
Result: Today, Upcoming, Completed, search and sort behave per spec. (AC-3)
- [ ] T-060 `GET /tasks?view=today` (overdue first) + page
- [ ] T-061 `view=upcoming` (next 7 days, grouped by day) + page
- [ ] T-062 `view=completed` (newest first) + page
- [ ] T-063 Search (`q`) using the full-text index; debounced search box; "No tasks match" state
- [ ] T-064 Sort menu: due date / priority / created date
- [ ] T-065 Timezone handling: store UTC, convert at the edge using the user's timezone
- [ ] T-066 Tests for each view definition, including boundary cases (just before/after midnight)

### M6. Quality pass and first release
Result: Phase 1 live on Vercel. (Non-functional criteria, AC-10)
- [ ] T-070 Accessibility pass: focus rings, labels, ARIA live regions, keyboard shortcuts
- [ ] T-071 Contrast check of every color token in light and dark themes
- [ ] T-072 Responsive pass at 360px, 768px, 1280px; no horizontal scrolling
- [ ] T-073 Error handling: offline banner, 5xx toast that preserves entered data
- [ ] T-074 Raise backend test coverage to 80%+
- [ ] T-075 Playwright end-to-end test: add -> edit -> complete -> delete
- [ ] T-076 Configure Vercel: environment variables, Tailwind build step, exclude notebooks/tests/docs from the function
- [ ] T-077 GitHub Action to run Alembic migrations against Supabase (`DIRECT_URL`) before production deploys; verify `/health` in production
- [ ] T-078 Load check: 20 quick requests with no connection errors (pooler settings verified)
- [ ] T-079 Update README (setup, run, test, deploy); tag release `v0.1.0`

---

## Phase 1.5: Insights and AI quick-add

### M7. Insights
Result: Insights page works and matches manual calculations. (AC-5)
- [ ] T-080 Jupyter notebook: load tasks with `pandas.read_sql`, explore, prototype each stat
- [ ] T-081 Sample-data script producing a few weeks of realistic tasks
- [ ] T-082 `InsightsService`: completion rate, overdue count, completed per week (pandas), imported lazily
- [ ] T-083 Add rolling average (NumPy) to the weekly series
- [ ] T-084 `GET /insights?weeks=` with Pydantic response model; empty data returns zeros
- [ ] T-085 Tests comparing results to hand-calculated values on a small fixed dataset
- [ ] T-086 Insights page: summary cards, weekly bar chart, text/table alternative

### M8. AI quick-add
Result: natural-language task entry with safe fallbacks. (AC-6)
- [ ] T-090 Add the Anthropic SDK; `ANTHROPIC_API_KEY` and `ANTHROPIC_MODEL` in settings and `.env.example`
- [ ] T-091 Pydantic `TaskDraft` model (title, due_at, priority, list)
- [ ] T-092 `QuickAddService`: prompt with current date + timezone, ask for JSON only
- [ ] T-093 Parse and validate the reply; map failures to `ai_invalid_output` (422)
- [ ] T-094 Handle timeout/outage -> `ai_unavailable` (503); keep the timeout well below the function limit
- [ ] T-095 `POST /tasks/quick-add` (proposal only) + database-backed rate limit (10/min per user)
- [ ] T-096 UI: quick-add input -> confirm/edit/cancel card -> save via `POST /tasks`
- [ ] T-097 Fallback: on error open the manual form with the text pre-filled
- [ ] T-098 Tests with a mocked AI client: valid, invalid JSON, wrong types, timeout
- [ ] T-099 Verify the API key never appears in client code, logs or the repo

---

## Phase 2: Multi-user (Supabase Auth)

### M9. Accounts
Result: real login replaces the default user. (AC-7)
- [ ] T-100 Configure Supabase Auth: email provider, Google provider, redirect URLs, email confirmation
- [ ] T-101 Migration: add `users.auth_user_id` (unique) and `users.email` if not already present
- [ ] T-102 `auth/supabase_jwt.py`: verify the Supabase access token (signature, expiry, audience)
- [ ] T-103 Replace `get_current_user()`: map token `sub` to `users.auth_user_id`, create the user row on first login; no token -> 401
- [ ] T-104 Login / signup pages calling Supabase Auth; store the session in an HTTP-only cookie; redirect back after login
- [ ] T-105 Logout and expired-session handling
- [ ] T-106 Forgot-password flow (Supabase reset email) and its pages
- [ ] T-107 `GET /auth/me` and `POST /auth/claim-data` (first account takes over the default user's data)
- [ ] T-108 Confirm no service-role key or secret reaches the browser (AC-8)

### M10. Data isolation
Result: provably no cross-user access. (AC-8)
- [ ] T-110 Automated tests: user A cannot read/edit/delete user B's tasks or lists (all endpoints)
- [ ] T-111 Return 404 (not 403) for inaccessible resources
- [ ] T-112 Audit every repository method for the `user_id` / membership filter

### M11. Sharing
Result: shared lists with roles. (AC-9)
- [ ] T-120 Migration: `list_members`, `invitations`, `tasks.assigned_to`
- [ ] T-121 Update repositories: access = owner OR member
- [ ] T-122 Member endpoints: list, invite, change role, remove/leave
- [ ] T-123 Permission checks (viewer read-only, editor can modify, owner manages)
- [ ] T-124 Invitations for emails without accounts (invitation row + email, accepted on signup)
- [ ] T-125 UI: Share dialog, "Shared with me" sidebar section, role-aware controls
- [ ] T-126 Assign tasks to members; show assignee on rows
- [ ] T-127 Tests for every cell of the permission table in API_DOCUMENTATION.md
- [ ] T-128 Optional: Supabase Realtime for live updates on shared lists
- [ ] T-129 Tag release `v1.0.0`

---

## Backlog (not scheduled)
- [ ] B-001 Recurring tasks
- [ ] B-002 Reminders and notifications (email / web push)
- [ ] B-003 Tags and subtasks
- [ ] B-004 Drag-and-drop ordering
- [ ] B-005 Manual dark/light theme toggle
- [ ] B-006 Keyboard shortcut cheat sheet (`?`)
- [ ] B-007 PWA install support
- [ ] B-008 Export tasks to CSV
