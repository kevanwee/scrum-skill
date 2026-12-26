# Sprint 1 planning

State: active
Run by: agents

Retro changes applied from the previous Sprint: none (this is Sprint 1)

## Why this Goal

**Sprint Goal:** A working local site where a client can request a 30-minute appointment from their phone, and the coordinator can log in and see the full evening schedule.

This is the smallest result the clinic could actually use: clients stop using WhatsApp to ask for appointments, and the coordinator has one screen to look at instead of a spreadsheet. Assignment and follow-up tracking come in Sprint 2 and 3. Building this slice first also establishes the Flask + SQLite foundation that every later story depends on.

## Stories selected

| ID | Title | Points | Role | Owned files |
| --- | --- | --- | --- | --- |
| US-1 | Client requests an appointment | 5 | engineering | app.py, templates/index.html, templates/request.html, templates/confirmation.html, static/css/style.css, db.py, seed.py |
| US-2 | Coordinator logs in to the protected dashboard | 3 | engineering | templates/login.html, auth.py (login route + session), requirements.txt |
| US-3 | Coordinator sees the evening schedule at a glance | 5 | design + engineering | templates/dashboard.html, static/css/dashboard.css, static/js/dashboard.js (session selector only) |

Total selected: 13 points. Total remaining: 32 points.

## Depends on

US-1 → none. US-2 → US-1 (needs app.py and db.py). US-3 → US-2 (needs login session).

## Order and parallel work

1. US-1 (engineering) starts first — builds the app scaffold, database, public form, seed data, and runs the server.
2. While US-1 is being verified, the design agent writes the design brief (visual identity: colors, typography, layout direction) so US-3 has something to build toward.
3. US-2 (engineering) starts after US-1 is Done.
4. US-3 (design + engineering) starts after US-2 is Done. The design agent writes the visual identity brief in parallel with US-1 verification so that US-3 has a brief to build toward.

## Risks

- **US-1 is large (5 points) and sets up the whole stack.** If it is returned, US-2 and US-3 cannot start. Mitigation: keep the form simple; the app only needs to run locally.
- **US-3 visual identity requirement.** The design brief must be written before US-3 is built; without it the engineer will produce a generic layout. Mitigation: start the design brief in parallel with US-1 verification.
- **bcrypt install** (US-2): `pip install flask bcrypt flask-login` needed; if pip is unavailable the README must note it. Not a blocker if the laptop already has Python and pip.

## Changes after the last check

After plan check 1 (verdict: change needed), the following were applied:

1. **Tunnel for remote access (must fix):** US-1 AC 7 updated to require `python app.py` to bind to `0.0.0.0:5000`, and the README must include Cloudflare tunnel instructions so clients at home can reach the form. US-2 assumption updated: HTTPS is provided by the tunnel, not by the LAN assumption.

2. **Language accessibility (must fix):** US-1 AC 6 added: the public page shows a multilingual notice in Spanish and French directing people who need language help to phone the clinic.

3. **Optional preferred date (wording):** US-1 AC 2 and 3 updated: the preferred date is now explicitly optional, with a "No date preference" option selected by default. Submission with no date is accepted without error; confirmation shows "No date preference given."

4. **Date ambiguity (wording):** US-1 AC 2 and US-3 AC 1 updated: "next four Tuesday or Thursday evenings" reworded to "the next four clinic evenings in calendar order — the next four dates that fall on a Tuesday or Thursday."

5. **Wording fixes after plan check 2 (verdict: pass):**
   - US-1 AC 2: 500-char behaviour clarified — `maxlength` blocks further input, counter turns red at 50 remaining.
   - US-2 AC 6: "inactivity" clarified — sliding window, reset by each coordinator request.
   - US-3 AC 3: security note separated from display instruction; contact/description reserved for a later detail panel.
