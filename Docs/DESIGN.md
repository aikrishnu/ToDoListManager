# Design Guidelines

## Principles
1. **Capture fast.** Adding a task takes one input and one keypress.
2. **Calm, not cluttered.** Show what matters now (Today); keep everything else one click away.
3. **Obvious state.** Open, done, overdue and high priority are visible at a glance, and never by color alone.
4. **Forgiving.** Undo over confirm for common actions; confirm only for destructive ones.
5. **Mobile-first.** Design for 360px, then enhance for larger screens.

## Layout

**Desktop (>= 1024px)**
```
+------------+----------------------------+-----------------+
| Sidebar    | Task list                  | Task detail     |
| (240px)    | (flexible, max 720px)      | panel (360px)   |
|            |                            | opens on select |
| Inbox      | [ + Add a task...        ] |                 |
| Today      | [ ] Task title      Dec 9  | Title           |
| Upcoming   | [ ] Task title      Dec 10 | Notes           |
| Completed  |                            | Due / Priority  |
| ---------- |                            | List            |
| Lists      |                            | [Delete]        |
| Insights   |                            |                 |
+------------+----------------------------+-----------------+
```

**Tablet (640-1023px):** sidebar collapses to icons; detail panel overlays the list.
**Mobile (< 640px):** sidebar becomes a slide-in menu (hamburger); the Add bar is fixed at the bottom; task detail opens full screen with a Back button.

## Visual Style

### Color tokens
| Token | Light | Dark | Use |
|---|---|---|---|
| `bg` | #FFFFFF | #0F172A | Page background |
| `surface` | #F8FAFC | #1E293B | Sidebar, cards, panels |
| `border` | #E2E8F0 | #334155 | Dividers, inputs |
| `text` | #0F172A | #F1F5F9 | Body text |
| `text-muted` | #475569 | #94A3B8 | Secondary text, metadata |
| `primary` | #2563EB | #60A5FA | Buttons, links, focus, selection |
| `success` | #15803D | #4ADE80 | Completed |
| `warning` | #B45309 | #FBBF24 | Due today |
| `danger` | #B91C1C | #F87171 | Overdue, delete |

Priority colors: Low = slate, Medium = blue, High = red. Always paired with a text label or icon.
Implement as CSS variables / Tailwind theme tokens; support light and dark via `prefers-color-scheme`, with a manual toggle later.

### Typography
- Font: system stack (`Inter`, `system-ui`, `-apple-system`, `Segoe UI`, `sans-serif`)
- Sizes: 14px metadata, 16px body and task titles (inputs must be 16px to stop iOS zoom), 20px section headings, 24px page titles
- Weights: 400 body, 500 task titles and labels, 600 headings
- Line height 1.5 for body text

### Spacing and shape
- 4px base unit (Tailwind scale): 8 / 12 / 16 / 24 spacing
- Radius: 8px for cards and inputs, 6px for buttons, full for checkboxes and badges
- Task row height at least 44px (touch target)
- Subtle shadows only on overlays (panel, modal, toast)

### Icons
- One set (Lucide or Heroicons), 20px, stroke style
- Icon-only buttons always have an `aria-label` and a tooltip

## Components

| Component | Spec |
|---|---|
| **Add task bar** | Single text input, placeholder "Add a task...", Enter submits, inline error "Title is required". Character counter near 200. |
| **Task row** | Checkbox, title, then metadata (due date, list name, priority badge). Overdue date in danger color with "Overdue" text. Whole row opens detail; checkbox toggles completion without opening it. |
| **Completed task** | Strikethrough, muted text, checkbox filled with a checkmark icon |
| **Priority badge** | Pill: "High" / "Medium" / "Low" with a leading dot; Medium may be hidden in dense lists |
| **Sidebar item** | Icon + label + open-task count; active item has a filled background and a left accent bar |
| **Detail panel** | Auto-saves on blur with a small "Saved" indicator; Delete at the bottom in danger style |
| **Toast** | Bottom-center, about 5 seconds, optional Undo action, `role="status"` |
| **Dialog** | Used only for destructive confirms (delete task, delete non-empty list). Focus trapped, Esc closes, primary action on the right. |
| **Empty state** | Short icon, one-line message, and a single clear action (see below) |
| **Skeleton** | Gray placeholder rows while lists load |

### Empty-state copy
| Screen | Message |
|---|---|
| Today | "Nothing due today. Add your first task." |
| Upcoming | "Nothing coming up this week." |
| Completed | "Finished tasks will show up here." |
| Search | "No tasks match 'xyz'." |
| Insights | "Complete a few tasks to see your stats." |

## Interaction Principles
- **Optimistic UI:** checking a task updates instantly; HTMX syncs in the background and rolls back with an error toast if the request fails.
- **Undo over confirm** for completing and moving tasks; **confirm** for deleting.
- **Autosave** in the detail panel; no Save button.
- **Search** updates as you type, debounced about 300 ms.
- **Transitions:** 150-200 ms fades/slides for panels and row changes; respect `prefers-reduced-motion` by disabling non-essential animation.
- **Keyboard shortcuts:** `n` or `/` focuses Add task, `Enter` submits, `Esc` closes panel/dialog, arrow keys move between tasks, `Space` toggles completion on the focused task. A `?` key opens a shortcut cheat sheet.
- **Loading:** skeleton rows for first load; inline spinner only for actions over about 400 ms.
- **Errors:** inline for validation (next to the field), toast for network/server errors, with entered data preserved.

## Accessibility (WCAG 2.1 AA)
- **Contrast:** text at least 4.5:1, large text and UI components at least 3:1. Check every color token above in both themes before finalizing the palette.
- **Not by color alone:** overdue, priority and status always include text or an icon.
- **Keyboard:** every action reachable by keyboard in a logical order; visible focus ring (2px `primary` outline with offset) on all interactive elements; no keyboard traps outside dialogs.
- **Semantics:** use real `<button>`, `<a>`, `<label>`, `<ul>`/`<li>`, `<nav>`, `<main>` elements; one `<h1>` per page.
- **Screen readers:**
  - Checkbox label includes the task title ("Mark 'Call dentist' complete")
  - Toasts and "Saved" use `aria-live="polite"`; errors use `role="alert"`
  - Dialogs use `role="dialog"`, `aria-modal`, and return focus to the trigger on close
  - HTMX swaps keep focus sensible (after adding a task, focus returns to the Add bar)
- **Touch:** targets at least 44x44px with adequate spacing.
- **Zoom/reflow:** usable at 200% zoom and 320px width without horizontal scrolling.
- **Forms:** labels always present (placeholder is not a label); error text linked with `aria-describedby`.
- **Motion:** honor `prefers-reduced-motion`.

## Responsive Behavior Summary
| Element | Mobile | Tablet | Desktop |
|---|---|---|---|
| Sidebar | Slide-in menu | Icon rail | Full, always visible |
| Add task | Fixed bottom bar | Top of list | Top of list |
| Task detail | Full screen | Overlay panel | Side panel |
| Metadata on rows | Date + badge only | + list name | All |

## Insights Screen
- Summary cards at the top: Completion rate, Overdue, Completed this week
- Bar chart: tasks completed per week (rolling average as a line overlay)
- Every chart has a text summary and a data table alternative for screen readers
- Charts are rendered as SVG/HTML (for example via a small JS library or server-rendered SVG), using the same color tokens

## Phase 2 UI Additions
- **Login / Sign up:** centered card, single column, inline validation, "Show password" toggle
- **Sidebar:** new "Shared with me" section; shared lists show a small people icon
- **Share dialog:** email field, Editor/Viewer selector, member list with role dropdowns and Remove
- **Role-aware UI:** viewers see read-only rows, with add/edit controls hidden rather than disabled
- **Assignee:** small avatar or initials on task rows in shared lists

## Do and Don't
- Do keep one primary action per screen; don't use more than one filled button in view.
- Do use plain language ("Task completed"); don't use technical terms in user-facing text.
- Do keep consistent placement (Add bar, sidebar, panel); don't move controls between views.
- Don't rely on hover for anything important; it doesn't exist on touch screens.