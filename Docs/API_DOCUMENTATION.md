# API Documentation

Base URL: `/api/v1`
Format: JSON (`Content-Type: application/json`). IDs are UUIDs. Timestamps are ISO 8601 in UTC.
Interactive docs: `/docs` (Swagger) and `/redoc`.

## Authentication
| Phase | Behavior |
|---|---|
| Phase 1 | No credentials. Every request runs as the seeded default user. |
| Phase 2 | Supabase Auth issues the session. The API accepts `Authorization: Bearer <Supabase access token>` (or the HTTP-only session cookie set by the web login pages). Missing or invalid tokens return 401. |

Signup, login, logout, password reset and Google sign-in are handled by Supabase Auth, not by
this API. All endpoints below are user-scoped: they only see the caller's data (and, in
Phase 2, lists shared with them).

## Conventions
- **Pagination:** `?limit=50&offset=0` (default 50, max 100). Responses: `{ "items": [...], "total": 123 }`
- **Sorting:** `?sort=due_at|priority|created_at&order=asc|desc`
- **Validation errors:** 422 with Pydantic details
- **Status codes:** 200, 201, 204, 400, 401, 403, 404, 409, 422, 429 (rate limited), 503 (AI unavailable)

### Error format
```json
{
  "error": {
    "code": "validation_error",
    "message": "Title is required",
    "details": [{ "field": "title", "issue": "must not be blank" }]
  }
}
```

## Objects

**Task**
```json
{
  "id": "5f0c...",
  "list_id": "a1b2...",
  "title": "Call dentist",
  "notes": null,
  "due_at": "2026-12-09T11:30:00Z",
  "priority": 2,
  "status": "open",
  "completed_at": null,
  "assigned_to": null,
  "created_at": "2026-12-08T09:00:00Z",
  "updated_at": "2026-12-08T09:00:00Z"
}
```
`priority`: 1 = Low, 2 = Medium, 3 = High. `status`: `open` or `done`. `assigned_to` is Phase 2.

**List**
```json
{ "id": "a1b2...", "name": "Work", "is_inbox": false, "task_count": 12, "created_at": "2026-12-01T08:00:00Z" }
```

## Lists
| Method | Endpoint | Purpose | Success |
|---|---|---|---|
| GET | `/lists` | All lists with open-task counts | 200 |
| POST | `/lists` | Create a list | 201 |
| PATCH | `/lists/{id}` | Rename | 200 |
| DELETE | `/lists/{id}?tasks=move\|delete` | Delete a list and handle its tasks | 204 |

`POST /lists` body: `{ "name": "Work" }` (1-100 chars, unique per user).
Errors: 409 duplicate name; renaming or deleting Inbox returns 403 `inbox_protected`.
`DELETE`: if the list has tasks and `tasks` is not supplied, returns 409 `list_not_empty`.
`move` sends tasks to Inbox; `delete` removes them.

## Tasks
| Method | Endpoint | Purpose | Success |
|---|---|---|---|
| GET | `/tasks` | List tasks with filters | 200 |
| POST | `/tasks` | Create a task | 201 |
| GET | `/tasks/{id}` | Get one task | 200 |
| PATCH | `/tasks/{id}` | Update fields | 200 |
| DELETE | `/tasks/{id}` | Delete | 204 |
| POST | `/tasks/{id}/complete` | Mark done (sets `completed_at`) | 200 |
| POST | `/tasks/{id}/reopen` | Reopen (clears `completed_at`) | 200 |

**GET /tasks query parameters**
| Param | Values |
|---|---|
| `list_id` | Filter to one list |
| `view` | `today`, `upcoming`, `completed` |
| `status` | `open`, `done` |
| `q` | Search text (title and notes, case-insensitive) |
| `sort`, `order`, `limit`, `offset` | As in Conventions |

View definitions (match AC-3):
- `today`: open tasks due before the end of today in the user's timezone, overdue first
- `upcoming`: open tasks due within the next 7 days, by date
- `completed`: done tasks, newest completion first

**POST /tasks**
```json
{ "title": "Call dentist", "list_id": "a1b2...", "notes": "Ask about the crown",
  "due_at": "2026-12-09T11:30:00Z", "priority": 3 }
```
Only `title` is required (1-200 chars, not blank). `list_id` defaults to Inbox, `priority` to 2.

**PATCH /tasks/{id}** accepts any subset of `title`, `notes`, `due_at`, `priority`, `list_id`.
Send `null` to clear `notes` or `due_at`. Status changes go through `/complete` and `/reopen`.

## Quick-add (AI)
`POST /tasks/quick-add`

Request: `{ "text": "call dentist tomorrow 5pm", "timezone": "Asia/Kolkata" }`

Response 200 (a proposal only; nothing is saved):
```json
{ "draft": { "title": "Call dentist", "due_at": "2026-12-09T11:30:00Z", "priority": 2, "list_id": null } }
```
The client shows the draft; on confirmation it calls `POST /tasks` with the (possibly edited) values.

| Failure | Response |
|---|---|
| Empty or over-long text | 422 |
| Model returns invalid JSON or fails Pydantic validation | 422, code `ai_invalid_output` |
| AI service down or timed out | 503, code `ai_unavailable` |
| Rate limit exceeded | 429 |

## Insights
`GET /insights?weeks=8`
```json
{
  "completion_rate": 0.72,
  "overdue_count": 3,
  "completed_per_week": [
    { "week_start": "2026-11-09", "completed": 9 },
    { "week_start": "2026-11-16", "completed": 12 }
  ],
  "rolling_avg_completed": 10.5
}
```
`weeks` is 1-26 (default 8). With no data, returns zeros and empty arrays (not an error).

## Health
`GET /health` returns `{ "status": "ok" }`. Unauthenticated; does not touch user data.

## Phase 2 endpoints

### Account
| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/auth/me` | Current user (creates the app user row on first login) -> 200 |
| POST | `/auth/claim-data` | First account only: links the default user's Phase 1 data to this account -> 200 |

Signup and login happen through Supabase Auth. Signup with an existing email, wrong
credentials and password rules are handled and reported by Supabase.

### Sharing
| Method | Endpoint | Purpose | Who |
|---|---|---|---|
| GET | `/lists/{id}/members` | List members and roles | Any member |
| POST | `/lists/{id}/members` | Invite: `{ "email", "role": "editor\|viewer" }` | Owner |
| PATCH | `/lists/{id}/members/{user_id}` | Change role | Owner |
| DELETE | `/lists/{id}/members/{user_id}` | Remove member, or leave the list yourself | Owner / self |

| Action | Viewer | Editor | Owner |
|---|---|---|---|
| Read tasks | yes | yes | yes |
| Create/edit/complete tasks | no | yes | yes |
| Assign tasks | no | yes | yes |
| Rename/delete list, manage members | no | no | yes |

Rules: 403 for actions above a user's role; 404 (not 403) for lists the user cannot access at
all, so list existence isn't leaked. Inviting an email with no account creates an invitation
and returns 202.

## Rate limits (suggested)
- 100 requests/minute per user in general
- 10 requests/minute on `/tasks/quick-add` (protects AI cost)
- Login throttling is provided by Supabase Auth

Note: on serverless, in-memory counters don't persist between instances. Store rate-limit
counters in the database (or a small key-value store) rather than in process memory.

## Example: create and complete a task
```bash
curl -X POST /api/v1/tasks -H "Content-Type: application/json" \
  -d '{"title": "Pay electricity bill", "priority": 3}'
# -> 201 { "id": "5f0c...", "status": "open", ... }

curl -X POST /api/v1/tasks/5f0c.../complete
# -> 200 { "status": "done", "completed_at": "2026-12-08T10:15:00Z", ... }
```
