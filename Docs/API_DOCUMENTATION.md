# API Documentation

Base URL: `/api/v1`
Format: JSON (`Content-Type: application/json`). IDs are UUIDs. Timestamps are ISO 8601 in UTC.
Interactive docs: `/docs` (Swagger) and `/redoc`.

## Authentication
| Phase | Behavior |
|---|---|
| Phase 1 | No credentials. Every request runs as the seeded default user. |
| Phase 2 | Session cookie (browser) or `Authorization: Bearer <token>`. Missing or invalid credentials return 401. |

All endpoints below are user-scoped: they only ever see the caller's data (and, in Phase 2, lists shared with them).

## Conventions
- **Pagination:** `?limit=50&offset=0` (default 50, max 100). Responses use `{ "items": [...], "total": 123 }`.
- **Sorting:** `?sort=due_at|priority|created_at&order=asc|desc`
- **Validation errors:** 422 with Pydantic details.
- **Status codes:** 200 OK, 201 Created, 204 No Content, 400 Bad Request, 401 Unauthorized, 403 Forbidden, 404 Not Found, 409 Conflict, 422 Validation Error, 503 Upstream (AI) unavailable.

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
{
  "id": "a1b2...",
  "name": "Work",
  "is_inbox": false,
  "task_count": 12,
  "created_at": "2026-12-01T08:00:00Z"
}
```

## Lists
| Method | Endpoint | Purpose | Success |
|---|---|---|---|
| GET | `/lists` | All lists with open-task counts | 200 |
| POST | `/lists` | Create a list | 201 |
| PATCH | `/lists/{id}` | Rename | 200 |
| DELETE | `/lists/{id}?tasks=move\|delete` | Delete a list and handle its tasks | 204 |

`POST /lists` body: `{ "name": "Work" }` (1-100 chars, unique per user).
Errors: 409 for a duplicate name; renaming or deleting Inbox returns 403 with code `inbox_protected`.
`DELETE`: if the list has tasks and `tasks` is not supplied, returns 409 `list_not_empty`.
`move` sends tasks to Inbox; `delete` removes them.

## Tasks
| Method | Endpoint | Purpose | Success |
|---|---|---|---|
| GET | `/tasks` | List tasks with filters | 200 |
| POST | `/tasks` | Create a task | 201 |
| GET | `/tasks/{id}` | Get one task | 200 |
| PATCH | `/tasks/{id}` | Update any fields | 200 |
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
- `today`: open tasks due before the end of today, including overdue (overdue first)
- `upcoming`: open tasks due within the next 7 days, by date
- `completed`: done tasks, newest completion first

**POST /tasks**
```json
{
  "title": "Call dentist",
  "list_id": "a1b2...",
  "notes": "Ask about the crown",
  "due_at": "2026-12-09T11:30:00Z",
  "priority": 3
}
```
Only `title` is required (1-200 chars, not blank). `list_id` defaults to Inbox, `priority` to 2.

**PATCH /tasks/{id}** accepts any subset of `title`, `notes`, `due_at`, `priority`, `list_id`. Send `null` to clear `notes` or `due_at`. Status changes go through `/complete` and `/reopen`, not PATCH.

## Quick-add (AI)
`POST /tasks/quick-add`

Request:
```json
{ "text": "call dentist tomorrow 5pm", "timezone": "Asia/Kolkata" }
```
Response 200 (a proposal only; nothing is saved):
```json
{
  "draft": {
    "title": "Call dentist",
    "due_at": "2026-12-09T11:30:00Z",
    "priority": 2,
    "list_id": null
  }
}
```
The client shows the draft; on confirmation it calls `POST /tasks` with the (possibly edited) values.

| Failure | Response |
|---|---|
| Empty or over-long text | 422 |
| Model returns invalid JSON or fails Pydantic validation | 422, code `ai_invalid_output` |
| AI service down or timed out | 503, code `ai_unavailable` |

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
`GET /health` returns `{ "status": "ok" }`. It is unauthenticated and does not touch user data.

## Phase 2 endpoints

### Auth
| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/auth/signup` | Create account: `{ "email", "name", "password" }` -> 201 |
| POST | `/auth/login` | `{ "email", "password" }` -> 200 + session/token |
| POST | `/auth/logout` | End session -> 204 |
| GET | `/auth/me` | Current user -> 200 |
| POST | `/auth/claim-data` | First account only: assign Phase 1 data to this user -> 200 |

Login failures return a generic 401 `invalid_credentials` (never reveals which field was wrong).
Signup with an existing email returns 409.

### Sharing
| Method | Endpoint | Purpose | Who |
|---|---|---|---|
| GET | `/lists/{id}/members` | List members and roles | Any member |
| POST | `/lists/{id}/members` | Invite: `{ "email", "role": "editor\|viewer" }` | Owner |
| PATCH | `/lists/{id}/members/{user_id}` | Change role | Owner |
| DELETE | `/lists/{id}/members/{user_id}` | Remove member, or leave the list yourself | Owner / self |

Permission rules:
| Action | Viewer | Editor | Owner |
|---|---|---|---|
| Read tasks | yes | yes | yes |
| Create/edit/complete tasks | no | yes | yes |
| Assign tasks (`assigned_to`) | no | yes | yes |
| Rename/delete list, manage members | no | no | yes |

Rules: 403 on anything above a user's role, 404 (not 403) for lists the user has no access to at all, so list existence isn't leaked. Inviting an email with no account sends an invitation and returns 202.

## Rate limits (suggested)
- 100 requests/minute per user in general
- 10 requests/minute on `/tasks/quick-add` (protects AI cost)
- 5 failed logins per 15 minutes per account/IP (Phase 2)

## Example: create and complete a task
```bash
curl -X POST /api/v1/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Pay electricity bill", "priority": 3}'
# -> 201 { "id": "5f0c...", "status": "open", ... }

curl -X POST /api/v1/tasks/5f0c.../complete
# -> 200 { "status": "done", "completed_at": "2026-12-08T10:15:00Z", ... }
```