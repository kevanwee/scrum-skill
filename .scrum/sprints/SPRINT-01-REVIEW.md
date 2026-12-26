# Sprint 1 Review

Run by: agents
Date: 2026-12-26

## What was delivered

The neighbourhood tool library website is running. Any visitor can:
- Open the home page and see every tool with its current status (Available / On loan / Being repaired)
- Borrow an available tool by typing their name; the tool shows "On loan" with their name and a due date 14 days away
- Return any on-loan tool via an inline confirmation that works on mobile
- Open the Manage page to add, edit or remove tools; removals of on-loan tools are blocked

Data is stored in `library.db` (SQLite) in the project folder and survives server restarts. The server starts with `python app.py` and is reachable from other devices on the same network.

**Points delivered: 16 of 16 (US-1, US-2, US-3, US-5)**

## Feedback from result check

The integrated result check (agent, not a human) walked through the full add → borrow → return journey, tried bad inputs, special characters, concurrent borrowing, and a server restart.

Pass: all core journeys work. Data is not lost.

Two issues found:
1. Tool names containing an apostrophe (e.g. "O'Brien's Drill") cause the Remove button's browser `confirm()` dialog to fail silently — Chrome submits without asking. The organiser loses the confirmation step. Data is not corrupted. → New story US-6.
2. The Manage page has two inputs both labelled "Name" (the add form and the edit form), which confuses keyboard-only users. → Part of US-6 or a quick fix in Sprint 2.

One deferred item correctly absent:
- Overdue loans list (US-4) — still in the backlog, Sprint 2.

## Backlog changes

New stories added from findings:
- US-6: Safe remove confirmation (replace `confirm()` with inline section; fix apostrophe problem) — priority and points to be voted in Sprint 2 planning

US-4 remains as-is for Sprint 2.

## Actual feedback

No human reviewer attended. Review run by agents.
