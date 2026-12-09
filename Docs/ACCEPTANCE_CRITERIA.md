# Acceptance Criteria

A feature is done only when every item below for it passes.

## Phase 1: Single-user

### AC-1 Tasks
- [ ] I can create a task with a title (required, max 200 chars), plus optional notes, due date and priority (Low/Medium/High)
- [ ] Creating a task with an empty title is rejected with a clear error message
- [ ] I can edit any field of an existing task and the change persists after refresh
- [ ] I can delete a task after a confirmation step
- [ ] I can mark a task complete and reopen it; completed_at is set and cleared accordingly

### AC-2 Lists
- [ ] I can create, rename and delete lists
- [ ] Every task belongs to exactly one list; new tasks default to "Inbox"
- [ ] Deleting a list asks what to do with its tasks (move or delete)
- [ ] Inbox cannot be renamed or deleted

### AC-3 Views, search and sort
- [ ] Today shows tasks due today plus overdue incomplete tasks (overdue first)
- [ ] Upcoming shows incomplete tasks due in the next 7 days, ordered by date
- [ ] Completed shows finished tasks, newest first
- [ ] Search matches title and notes, case-insensitive
- [ ] I can sort by due date, priority or created date
- [ ] "Today" boundaries use the user's timezone, not UTC

### AC-4 Data and API
- [ ] Every table has a user_id; all queries are filtered by it
- [ ] Without login, all data belongs to the seeded default user via get_current_user()
- [ ] API lives under /api/v1; invalid input returns 422 with Pydantic error details
- [ ] Interactive API docs are available at /docs

### AC-10 Platform (Supabase + Vercel)
- [ ] The deployed app connects through the Supabase pooled connection string
- [ ] No database connection errors under a burst of 20 quick requests
- [ ] Migrations run from local/CI using the direct connection, never at request time
- [ ] RLS is enabled on every table; the public (anon) API can read or write nothing
- [ ] All secrets are Vercel environment variables; none are in the repo or client code
- [ ] `GET /api/v1/health` returns ok in production
- [ ] The function bundle deploys within Vercel's size limit

## Phase 1.5: Insights and AI quick-add

### AC-5 Insights
- [ ] Insights shows completion rate, tasks completed per week and overdue count
- [ ] Stats are computed with pandas/NumPy and match a manual check on test data
- [ ] With no tasks, the page shows an empty state instead of an error

### AC-6 AI quick-add
- [ ] Typing "call dentist tomorrow 5pm" proposes a task with title and due date for me to confirm
- [ ] The model's JSON is validated with Pydantic; invalid output is never saved
- [ ] If the AI call fails or times out, I can still add the task manually
- [ ] The API key is read from environment variables and never appears in the repo or client code
- [ ] Quick-add is rate limited (10/min per user) and returns 429 beyond that

## Phase 2: Multi-user

### AC-7 Accounts (Supabase Auth)
- [ ] I can sign up (email or Google), log in and log out
- [ ] Password reset works by email
- [ ] The app stores no passwords; credentials are handled only by Supabase Auth
- [ ] The first account can claim the existing Phase 1 data
- [ ] Requests with a missing, expired or invalid token return 401

### AC-8 Data isolation
- [ ] A user can never read, edit or delete another user's tasks or lists (verified by automated tests)
- [ ] Inaccessible lists and tasks return 404, not 403
- [ ] The Supabase service-role key is never exposed to the browser

### AC-9 Sharing
- [ ] An owner can invite a user to a list as editor or viewer
- [ ] Viewers cannot modify tasks; editors can; only owners can delete the list or manage members
- [ ] Removing a member revokes access immediately
- [ ] Inviting an email without an account creates a pending invitation

## Non-functional (all phases)
- [ ] Core pages load in under 2 seconds on a typical broadband connection (after warm-up)
- [ ] Layout works from 360px (phone) to desktop widths without horizontal scrolling
- [ ] Keyboard navigation works for all core actions; text contrast meets WCAG AA
- [ ] Unit and API test coverage of at least 80% on backend logic
- [ ] CI (lint + tests) passes on every pull request
- [ ] .env.example lists every required variable with placeholder values only
