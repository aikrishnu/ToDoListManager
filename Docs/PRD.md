# PRD: To Do List Manager

**Status:** Draft v1 | **Platform:** Web app | **Stack:** Python, Supabase, Vercel

## 1. Summary
A fast, simple web app to capture, organize and finish tasks. It ships first as a
single-user app and is designed to grow into a multi-user app with shared lists.

## 2. Problem
People track tasks across notes, chats and memory, so things get missed and priorities
are unclear. They need one simple place to capture, organize and complete tasks, and a
clear view of what matters today.

## 3. Audience
- **Primary:** individuals managing personal and work tasks
- **Secondary (Phase 2):** small groups (family, teammates) sharing lists

## 4. Goals
- Capture a task in under 5 seconds
- See what matters today at a glance
- Work well on phone and desktop browsers
- Keep the codebase ready for multi-user from day one (user_id on every row)
- Serve as a hands-on project for FastAPI, Pydantic, pandas, NumPy, Jupyter and AI features

## 5. Non-goals
- Native iOS/Android apps
- File attachments, team permissions beyond list roles, calendar sync (see Backlog)

## 6. Features and Phases

### Phase 1: Single-user (MVP)
1. Create, edit, delete tasks (title, notes, due date, priority)
2. Mark tasks complete / reopen
3. Lists, with a protected Inbox
4. Views: Today, Upcoming, Completed
5. Search and sort
6. No login: one seeded default user

### Phase 1.5: Insights and AI quick-add
7. **Insights:** completion rate, tasks completed per week, overdue count (pandas + NumPy)
8. **AI quick-add:** type "call dentist tomorrow 5pm"; the app proposes a task; user confirms

### Phase 2: Multi-user
9. Accounts and login (Supabase Auth: email + Google)
10. Data isolation: each user sees only their own data
11. Shared lists with Owner / Editor / Viewer roles
12. Task assignment and invitations
13. Live updates on shared lists (Supabase Realtime, optional)

### Backlog
Recurring tasks, reminders/notifications, tags, subtasks, drag-and-drop ordering,
manual theme toggle, PWA install, CSV export.

## 7. Technical Constraints
- Code in Python (FastAPI); database on Supabase (PostgreSQL); deployed on Vercel
- Runs as serverless functions: no reliance on long-lived processes or local disk
- Free tiers should be enough for Phase 1

## 8. Success Metrics
- Tasks created per active user per week
- Share of tasks completed on time
- 7-day and 30-day retention (Phase 2)
- Median time to add a task

## 9. Assumptions and Open Questions
- Phase 2 login uses Supabase Auth (assumption; can be replaced)
- Timezones: stored in UTC, displayed in the user's timezone
- AI quick-add uses the Claude API; cost is controlled by a per-user rate limit

## 10. Related Documents
See README.md for the full documentation index.
