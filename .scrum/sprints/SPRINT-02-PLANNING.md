# Sprint 2 Planning

Run by: agents
Date: 2026-12-26

## Sprint Goal

Any visitor can open a dedicated "Overdue" page and immediately see which loans are past their due date, sorted by most overdue first.

## Sprint Backlog

| Story | Title | Points | Role | Owned files | Depends on |
| --- | --- | --- | --- | --- | --- |
| US-4 | See overdue loans | 2 | engineering + design | app.py (overdue route), templates/overdue.html, templates/index.html (nav link) | US-2 |

**Total: 2 points**

## Plan

**US-4 — See overdue loans**

Add a `/overdue` route to `app.py` that queries all active (not returned) loans where `due_date < today`. Pass them to a new `templates/overdue.html` template that shows: tool name, borrower name, due date, and days overdue (computed as today − due_date).

- Link to `/overdue` added to the navigation in `templates/index.html` and `templates/manage.html`.
- List sorted by most overdue first (largest days-overdue at the top).
- Empty state: "No overdue loans — great!"
- Days overdue calculated from `date.today()` at request time, not server start.
- A returned tool (returned_date IS NOT NULL) never appears even if it was returned late.
- Responsive: works at 320 px wide with no horizontal scrolling.

No changes to `app.py` schema (the `loans` table already has `due_date` and `returned_date`).

## Retrospective changes applied from Sprint 1

- All destructive actions use inline confirmation sections (DoD updated; manage page remove button already fixed).

## Assumptions

- "Days overdue" is calculated as today − due_date in days. A loan due today (due_date = today) is not overdue.
