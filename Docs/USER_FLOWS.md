# User Flows

## Screen Map

```mermaid
flowchart LR
    Home["Main screen<br/>(sidebar + task list)"]
    Home --> Today
    Home --> Upcoming
    Home --> Completed
    Home --> ListView["List view"]
    Home --> Search["Search results"]
    Home --> Insights
    Home --> Modal["Task detail / edit"]
    Home --> QuickAdd["Quick add (AI)"]
    Home -.Phase 2.-> Auth["Login / Sign up"]
    Home -.Phase 2.-> Members["List members"]
```

Layout: left sidebar (Inbox, Today, Upcoming, Completed, user lists, Insights),
main task list, task detail as a side panel on desktop and a full screen on mobile.

## Phase 1: Single-user

### F1. First visit
1. Open the app -> lands on **Today** (no login in Phase 1)
2. Inbox already exists (seeded) -> empty state: "Nothing due today. Add your first task."
3. Prominent "Add task" input is focused

### F2. Add a task
```mermaid
flowchart TD
    A["Type title in Add task bar"] --> B{"Title blank?"}
    B -- Yes --> C["Inline error: Title is required"]
    C --> A
    B -- No --> D["Press Enter or Add"]
    D --> E["Task appears in current list immediately"]
    E --> F["Optional: open detail to add notes, due date, priority"]
```
- In a list view, the task goes into that list; in Today/Upcoming, it goes to Inbox
  (with today's date pre-filled in Today)
- Title over 200 characters is blocked with a character counter

### F3. Complete / reopen a task
1. Tap the checkbox -> task shows as done (strikethrough) and moves out of the open view
2. A toast appears: "Task completed. Undo" (about 5 seconds)
3. In **Completed**, tap the checkbox again to reopen it -> it returns to its list

### F4. Edit a task
1. Click a task -> detail panel opens
2. Change title, notes, due date, priority or list
3. Changes save when the field loses focus; a small "Saved" confirmation appears
4. Clearing the title is rejected and the previous title is restored

### F5. Delete a task
1. Open task -> Delete
2. Confirmation: "Delete this task? This can't be undone." -> Cancel / Delete
3. Task is removed from the list; a toast confirms

### F6. Manage lists
- **Create:** sidebar "+ New list" -> enter name -> list appears and opens
- **Rename:** list menu -> Rename -> inline edit (duplicate names are rejected)
- **Delete:**
```mermaid
flowchart TD
    A["List menu -> Delete"] --> B{"List has tasks?"}
    B -- No --> C["Confirm -> deleted"]
    B -- Yes --> D["Dialog: Move tasks to Inbox / Delete tasks too / Cancel"]
    D --> E["Apply choice -> list deleted"]
```
- Inbox cannot be renamed or deleted (menu options hidden)

### F7. Views, search and sort
- **Today:** overdue open tasks (highlighted) first, then those due today
- **Upcoming:** open tasks due in the next 7 days, grouped by day
- **Completed:** newest first
- **Search:** type in the search box -> results update as you type (title and notes);
  no matches shows "No tasks match 'xyz'"
- **Sort:** menu with Due date / Priority / Created date, applies to the current view

### F8. View Insights
1. Sidebar -> Insights
2. Sees completion rate, tasks completed per week, overdue count
3. No tasks yet -> empty state: "Complete a few tasks to see your stats"

## Phase 1.5: AI Quick-add

```mermaid
flowchart TD
    A["Type 'call dentist tomorrow 5pm' in Quick add"] --> B["Submit"]
    B --> C{"AI response valid?"}
    C -- Yes --> D["Proposed task shown: title, due date, list"]
    D --> E{"Confirm?"}
    E -- Confirm --> F["Task saved"]
    E -- Edit --> G["Adjust fields, then save"]
    E -- Cancel --> H["Nothing saved"]
    C -- "No / timeout / error" --> I["Message: Couldn't understand that. Opens manual form with the text pre-filled"]
```
- Nothing is saved until the user confirms

## Phase 2: Multi-user

### F9. Sign up and first login
1. Visit app -> redirected to Login
2. "Create account" -> email, name, password -> submit
3. Validation errors show inline (invalid email, weak password, email already used)
4. On success, logged in -> lands on Today
5. First account only: prompt "Import your existing tasks?" (assigns Phase 1 data to this account)

### F10. Log in / out
- **Login:** email + password -> Today. Wrong credentials show a generic
  "Email or password is incorrect"
- **Logout:** user menu -> Log out -> returns to Login
- Expired session -> redirected to Login, then back to the page they were on

### F11. Share a list
```mermaid
flowchart TD
    A["List menu -> Share"] --> B["Enter email, choose Editor or Viewer"]
    B --> C{"User exists?"}
    C -- Yes --> D["Added to list; list appears in their sidebar under Shared"]
    C -- No --> E["Invitation email sent; joins after signing up"]
```

### F12. Work in a shared list
- **Editor:** add, edit, complete, assign tasks
- **Viewer:** read-only (add/edit controls hidden or disabled)
- **Owner:** all of the above, plus manage members and delete the list
- **Remove member / Leave list:** access ends immediately and the list disappears
  from their sidebar

## Error and Edge States (all phases)
| Situation | Behavior |
|---|---|
| Network lost while saving | Banner: "Offline. Changes not saved" with retry |
| Server error (5xx) | Toast: "Something went wrong. Try again" and entered data is kept |
| Task or list not found (deleted elsewhere) | Message with a link back to Today |
| Unauthorized (Phase 2) | 401 -> Login; 403 -> "You don't have access to this list" |
| Very long task list | Paginate or lazy-load after 50 items |

## Mobile Notes
- Sidebar collapses into a menu; the Add task bar sticks to the bottom
- Task detail opens full-screen with a Back button
- Swipe gestures (complete/delete) are optional and can wait until after the MVP