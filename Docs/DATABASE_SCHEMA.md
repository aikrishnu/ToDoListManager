Core schema sketch

Table	Key fields
users	id, email (nullable in Phase 1), name, created_at
lists	id, user_id, name, created_at
tasks	id, user_id, list_id, title, notes, due_date, priority, status, completed_at
list_members (Phase 2)	list_id, user_id, role
