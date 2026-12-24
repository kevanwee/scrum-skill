# Sprint 1 planning

State: active
Run by: agents

Retro changes applied from the previous Sprint: none (first Sprint)

## Sprint Goal

A client can request a 30-minute appointment from an available slot and receive a confirmation reference, and the coordinator can log in with a passcode to see that evening's full booking list.

Why this Goal: These two stories together give a runnable end-to-end slice — a booking goes in and the coordinator can see it. All later stories depend on this foundation. US-8 is included because it sets up the single start command and seeded data that every other story relies on.

## Stories selected

| ID | Title | Points | Role |
| --- | --- | --- | --- |
| US-1 | Client submits an appointment request (incl. server foundation, seed data, start command) | 7 | engineering + design |
| US-2 | Coordinator logs in and sees the evening at a glance | 5 | engineering + security |

Total: 12 points

## Order and parallel work

1. US-1 starts first: builds the server, database, seed data, client form, and start-command UX (criteria 1–11).
2. US-2 starts after US-1 is Done: adds coordinator login and evening view on top of the established foundation.

## Owned files

| Story | Owned files |
| --- | --- |
| US-1 | app.py, db.py, templates/index.html, templates/book.html, templates/confirm.html, static/style.css, static/app.js, README.md |
| US-2 | templates/coordinator.html, templates/coordinator_login.html, app.py (coordinator routes only) |

## Dependencies

- US-1: none
- US-8: none (same agent as US-1)
- US-2: US-1 Done (needs the database and app.py base)

## Risks

- **US-1**: slot conflict on simultaneous submit — criterion 6 requires a race-condition check; build with a database transaction and re-test with a manual rapid double-submit.
- **US-2**: session persistence — using Flask's server-side session (secret key in app.py); if cookie is blocked by browser the login will not persist; noted as a known limitation.
- No irreversible or externally visible actions in this Sprint.
