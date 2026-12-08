Core schema sketch

Table	Key fields
users	id, email (nullable in Phase 1), name, created_at
lists	id, user_id, name, created_at
tasks	id, user_id, list_id, title, notes, due_date, priority, status, completed_at
list_members (Phase 2)	list_id, user_id, role


# Database Schema

PostgreSQL 16. Managed with SQLAlchemy 2.0 models and Alembic migrations.
All primary keys are UUIDs. All timestamps are `timestamptz` (UTC).

## Relationships

users 1 ──< lists 1 ──< tasks
users 1 ──< tasks            (creator)
users >──< lists             (via list_members, Phase 2)
users 1 ──< tasks            (assignee, Phase 2)

## users
| Field | Type | Notes |
|---|---|---|
| id | uuid PK | default gen_random_uuid() |
| email | citext UNIQUE, null | null for the Phase 1 default user |
| name | varchar(100) | not null |
| password_hash | text, null | Phase 2 |
| is_default | boolean | true for the seeded Phase 1 user |
| created_at, updated_at | timestamptz | |

## lists
| Field | Type | Notes |
|---|---|---|
| id | uuid PK | |
| user_id | uuid FK -> users | owner; ON DELETE CASCADE |
| name | varchar(100) | not null; UNIQUE (user_id, name) |
| is_inbox | boolean | one Inbox per user; cannot be deleted |
| created_at, updated_at | timestamptz | |

## tasks
| Field | Type | Notes |
|---|---|---|
| id | uuid PK | |
| user_id | uuid FK -> users | creator; ON DELETE CASCADE |
| list_id | uuid FK -> lists | ON DELETE RESTRICT (app moves or deletes tasks first) |
| title | varchar(200) | not null, must not be blank |
| notes | text, null | |
| due_at | timestamptz, null | date-only due dates stored as midnight local time |
| priority | smallint | 1=Low, 2=Medium, 3=High; default 2 |
| status | varchar(10) | 'open' or 'done'; default 'open' |
| completed_at | timestamptz, null | set when done, cleared on reopen |
| assigned_to | uuid FK -> users, null | Phase 2 |
| created_at, updated_at | timestamptz | |

Check constraints:
- priority BETWEEN 1 AND 3
- status IN ('open','done')
- (status = 'done') = (completed_at IS NOT NULL)

## list_members (Phase 2)
| Field | Type | Notes |
|---|---|---|
| list_id | uuid FK -> lists | ON DELETE CASCADE |
| user_id | uuid FK -> users | ON DELETE CASCADE |
| role | varchar(10) | 'editor' or 'viewer' (the owner is lists.user_id) |
| invited_at | timestamptz | |
| PRIMARY KEY | (list_id, user_id) | |

## Indexes
```sql
CREATE INDEX idx_tasks_user_status_due ON tasks (user_id, status, due_at);
CREATE INDEX idx_tasks_list ON tasks (list_id);
CREATE INDEX idx_tasks_completed ON tasks (user_id, completed_at) WHERE status = 'done';
CREATE INDEX idx_tasks_search ON tasks
  USING GIN (to_tsvector('english', title || ' ' || coalesce(notes, '')));
CREATE INDEX idx_list_members_user ON list_members (user_id);
```

## Access rules
- Phase 1: every query filters by user_id = get_current_user().id
- Phase 2: a user can access a list if lists.user_id = them OR they
  appear in list_members; tasks inherit access from their list

## Seed data
- One default user (is_default = true) and one "Inbox" list for that user

## Views used by the app
- Today: status = 'open' AND due_at < end of today
- Upcoming: status = 'open' AND due_at within the next 7 days
- Completed: status = 'done', ordered by completed_at DESC
- Insights: SELECT id, status, due_at, created_at, completed_at FROM tasks
  WHERE user_id = :uid, loaded with pandas.read_sql