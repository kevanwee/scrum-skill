# Sprint 2 Planning

State: active
Run by: agents
Date: 2026-12-26

## Retrospective changes applied from Sprint 1

1. **Copy design spec verbatim** (WORKING_RULES.md §5): When implementing SVG markup, color hex values, font names or layout measurements from DESIGN_BRIEF.md, copy the code or values verbatim from the brief.
2. **CSS architecture** (roles/engineering.md): All CSS custom properties live in `static/css/style.css` on `:root`. Do not create a parallel palette in a new CSS file.

## Product Goal

Build a website for Harbour Street Legal Clinic, a volunteer-run community legal clinic, to replace a shared spreadsheet and WhatsApp.

## Sprint Goal

Coordinator can assign any pending request to an available lawyer slot with conflict and topic-match enforcement, and can mark attendance and record follow-up notes on assigned appointments.

## Why this Sprint

Sprint 1 delivered: public request form, coordinator login, and the schedule-at-a-glance dashboard. The board still shows static data — the coordinator cannot act on it. Sprint 2 turns the schedule grid into a working tool: the coordinator can click a pending request, see which slots are available for that client's topic, assign it, then — during and after the session — mark who showed up and note who needs a follow-up.

## What (selected stories)

Baseline scope this Sprint: 13 points (matches Sprint 1 velocity).

| ID | Title | Points | Depends on |
| --- | --- | --- | --- |
| US-4 | Coordinator assigns a pending request to a lawyer and time slot | 8 | US-3 (done) |
| US-6 | Coordinator marks attendance and records follow-up notes | 5 | US-4 |

US-7 (follow-up list, 3 pts) and US-5 (move appointment, 3 pts) are deferred to Sprint 3.

US-4 is built first; US-6 follows. Both touch the same files (dashboard.html, app.py, db.py, static/js/dashboard.js), so they run sequentially.

## How (Developer plan)

### US-4 — Assign request to slot

**Builder owns:** `app.py`, `db.py`, `templates/dashboard.html`, `static/js/dashboard.js`

New backend routes (JSON responses, session-required):
- `POST /assign` — body: `{ref_code, lawyer_id, slot_time, session_date}`. Checks: (a) topic match between request and lawyer; (b) no overlap for that lawyer on that date/time. On success writes to `appointments` table and returns `{ok: true, cell: ...}`. On conflict returns `{ok: false, reason: "taken"|"topic"|"conflict"}`.
- `POST /unassign` — body: `{appointment_id}`. Moves the appointment back to pending (clears lawyer_id/slot_time).

Frontend (extends `static/js/dashboard.js`):
- Clicking a pending-panel row enters "ready-to-assign" mode: row highlighted, summary bar shown.
- While in assign mode: for each empty grid cell, fetch topic and lawyer coverage to disable mismatched cells (tooltip on hover); for each cell that would overlap an existing slot, disable it.
- Clicking an enabled empty cell POSTs to `/assign`; on success updates the cell and removes the pending row; on `taken` conflict shows "That slot was just taken – please choose another" and refreshes grid; on `topic` or `conflict` shows reason.
- Assigned cell gets an "Unassign" button that POSTs to `/unassign`.
- Toast: "Assigned to [Lawyer], [time]" appears for 3 s on success.
- Clicking the highlighted pending row again deselects.

**Seed data note:** The existing seeded appointments (Reza Tehrani, Fatima Al-Hassan) are on upcoming sessions. No change needed to seed for US-4.

### US-6 — Attendance and follow-up notes

**Builder owns (extends US-4 files):** same files plus `seed.py`

Schema additions to `appointments` table:
- `attendance TEXT` — NULL | 'attended' | 'noshow'
- `followup_note TEXT`
- `followup_date TEXT` (ISO date or NULL)
- `followup_done INTEGER DEFAULT 0`

New backend routes (JSON):
- `POST /attendance` — body: `{appointment_id, state}` where state is 'attended', 'noshow', or '' (clear). Saves immediately. `show_attendance = True` only when `session_date < today` or (`session_date == today` and server time >= 18:00); return `{ok: false, reason: 'too_early'}` otherwise.
- `POST /followup` — body: `{appointment_id, note, date}`. Validates: note required if date set. Returns `{ok: true}` or `{ok: false, reason: "note_required"}`.

Frontend:
- Each assigned grid cell shows "✓ Attended" and "✗ No show" icon buttons only when session_date ≤ today (server renders this flag). Past sessions always show them. Future sessions do not.
- Clicking tick/cross sends POST to `/attendance`; cell gains green (attended) or grey (no-show) indicator. Clicking active state again clears.
- Clicking anywhere on an assigned cell that is not the "Attended" button, the "No show" button, or the "Unassign" button opens a detail panel showing: client name, contact, topic, original description (sensitive — coordinator only), plus follow-up note textarea and "Follow-up by" date input. "Save" POSTs to `/followup`.
- Validation: if date set but note is empty, show inline "Please add a note before setting a follow-up date."

**Seed data:** Add two past clinic sessions (Tue 2026-12-23 and Thu 2026-12-25) with assigned appointments so the checker can verify attendance buttons appear. These are guarded by the existing COUNT(*) == 0 check.

## Risks

| Story | Risk | Mitigation |
| --- | --- | --- |
| US-4 | Stale-read concurrency (two coordinators click same slot) | Use SQLite UNIQUE constraint on (session_date, slot_time, lawyer_id) + catch IntegrityError → return `{ok: false, reason: "taken"}` |
| US-4, US-6 | JS and Flask session auth — AJAX routes must check session | All new routes decorated with `@login_required` |
| US-6 | Attendance buttons shown for wrong session date | Server renders `show_attendance` flag: `session_date <= date.today()` |
| US-6 | Detail panel exposes contact data — must be login-protected | Routes are `@login_required`; data never rendered in unauthenticated HTML |

## Deferred scope

- US-5 (move appointment, 3 pts) — Sprint 3
- US-7 (follow-up list, 3 pts) — Sprint 3
