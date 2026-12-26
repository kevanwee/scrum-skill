# Ordered Product Backlog

State: refined; ordered by priority then size (dependency overrides). Priority and points from Planning Poker rounds 1–2.

| Order | ID | Title | Priority | Points | State | Sprint |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | US-1 | Client requests an appointment | 8 | 5 | backlog | - |
| 2 | US-2 | Coordinator logs in to the protected dashboard | 8 | 3 | backlog | - |
| 3 | US-3 | Coordinator sees the evening schedule at a glance | 5 | 5 | backlog | - |
| 4 | US-6 | Coordinator marks attendance and records follow-up notes | 5 | 5 | selected | Sprint 2 |
| 5 | US-4 | Coordinator assigns a pending request to a lawyer and time slot | 5 | 8 | selected | Sprint 2 |
| 6 | US-7 | Coordinator views the follow-up list | 3 | 3 | backlog | - |
| 7 | US-5 | Coordinator moves an existing appointment | 3 | 3 | backlog | - |

States: backlog, selected, done. Priority and points are voted: see PLANNING_POKER.md and the votes in `poker/`.

## Story cards

---

### US-1

| Title | Priority | Points |
| --- | --- | --- |
| Client requests an appointment | 8 | 5 |

**User story**

As a member of the public visiting the clinic website on my phone, I want to submit a request for a 30-minute appointment and briefly describe my issue in plain words, so that the clinic can arrange a time for me without my details being visible to anyone who is not the coordinator.

**Acceptance criteria**

1. The public page shows the clinic name (Harbour Street Legal Clinic), opening sessions (Tuesday and Thursday evenings, 6:30 pm to 9:00 pm), and the four topic areas the lawyers cover: tenancy, employment, family, and debt. The text is at a reading level no harder than plain English.
2. A request form collects: given name, a contact phone or email (one is required), choice of topic (tenancy / employment / family / debt, presented as large tap-friendly buttons), a brief description of the issue (plain-text area, no minimum, 500-character maximum enforced by `maxlength`; a counter below the field turns red when 50 characters remain and updates on every keystroke), and an optional preferred session date chosen from the next four clinic evenings in calendar order — the next four dates that fall on a Tuesday or Thursday — shown as labelled buttons ("Tue 3 Jun", not raw dates). A "No date preference" option is also shown and is selected by default.
3. Every required field is validated before submission. A missing name shows "Please enter your name." A missing contact shows "Please enter a phone number or email address." A missing topic shows "Please choose a topic." The preferred date is optional; leaving it on "No date preference" does not block submission.
4. On submission the app writes the request to a local SQLite database and shows a confirmation screen with a unique 6-character reference code (letters and digits, uppercase, e.g. "K7M2PQ"), the chosen topic, and either the chosen date or the text "No date preference given". The screen also shows the message "We will be in touch to confirm your time." No other page shows this client's name, contact or description to anyone who is not logged in as coordinator.
5. The page works without sideways scrolling at 320 pixels wide. Every button and form control is at least 44 pixels high. Text is at least 16 pixels. No background image or decorative image is required to read the page.
6. The public request page shows a short prominent notice in Spanish and French (the two most common additional languages among the clinic's likely clients) telling people who need language assistance to call the clinic. The English text reads: "Need help in another language? Call us: 020 7000 0000." The Spanish and French translations appear directly below, each in its own language.
7. The app starts from the project root with `python app.py` and runs on `http://0.0.0.0:5000`. To make the form reachable by clients at home, the README includes instructions for running a free Cloudflare tunnel (`cloudflared tunnel --url http://localhost:5000`) before each clinic session, which provides a public HTTPS address at no cost. No subscription is needed for the tunnel; a free Cloudflare account is required and must be noted.
8. The database is seeded with five made-up pending requests (varied topics, varied preferred dates, one with no date preference) so the coordinator view has data to display from the first run.

Origin: initial; updated after plan check (tunnel access, language notice, optional date)
Depends on: none
Assumptions: SQLite and Flask are available; `pip install flask flask-login bcrypt` is the only install needed. The tunnel is optional for local testing but required for clients at home to reach the form.

---

### US-2

| Title | Priority | Points |
| --- | --- | --- |
| Coordinator logs in to the protected dashboard | 8 | 3 |

**User story**

As the clinic coordinator, I want to log in with a username and password so that client names, contact details, and descriptions are hidden from anyone visiting the public site.

**Acceptance criteria**

1. A `/login` page shows a username field, a password field, and a "Sign in" button. It is not linked from the public appointment-request page.
2. The seeded coordinator account is username `coordinator`, password `clinic2024`. Correct credentials create a server-side session and redirect to `/dashboard`. The password is stored as a bcrypt hash, not in plaintext.
3. Wrong credentials show "Username or password is incorrect" and do not reveal which one was wrong. The form clears the password field but keeps the username.
4. Any `/dashboard` or `/admin/*` route that is visited without a valid session redirects to `/login` and shows "Please sign in to continue."
5. A "Sign out" link in the dashboard header ends the session and redirects to the public homepage.
6. The session uses a sliding 8-hour window: each request to a coordinator route resets the timer. A session that has had no coordinator request for 8 hours expires; the next request redirects to `/login`.
7. The login form is usable at 320 pixels wide with buttons at least 44 pixels high.

Origin: initial
Depends on: US-1 (app and database must exist)
Assumptions: Flask-Login or equivalent session management is acceptable. The Cloudflare tunnel (US-1 AC 7) provides HTTPS automatically when clients connect from home; coordinator login within the same building is over the tunnel or localhost.

---

### US-3

| Title | Priority | Points |
| --- | --- | --- |
| Coordinator sees the evening schedule at a glance | 5 | 5 |

**User story**

As the coordinator, I want to see one screen showing every volunteer lawyer's column and every 30-minute slot from 6:30 pm to 9:00 pm for a chosen session evening, so that I can tell at a glance what is taken, what is free, and which requests are still unassigned.

**Acceptance criteria**

1. The dashboard shows a session selector: the next four clinic evenings in calendar order — the next four dates that fall on a Tuesday or Thursday — listed by date ("Tue 3 Jun", "Thu 5 Jun", …). Selecting one shows that evening's schedule.
2. The schedule is a grid: columns are the volunteer lawyers (seeded: Maya Patel – tenancy/employment, Sam Okafor – family/debt, Lena Brandt – tenancy/family), rows are the five 30-minute slots (18:30, 19:00, 19:30, 20:00, 20:30). Each cell shows the client's given name and topic if an appointment has been assigned there, or is visually empty if free. Cells are large enough to tap on a 1024-pixel screen.
3. A "Pending requests" panel beside or below the grid lists every submitted request that has not yet been assigned to a slot. Each row shows: given name, topic, preferred session and 6-character reference code. Contact details and the client's issue description are not shown in this panel; they appear in a detail view in a later story. As a security note: none of this data — not even the name — may appear in the HTML source of any page that does not require coordinator login.
4. The grid and pending panel fit on a 1024-pixel-wide screen without horizontal scrolling. On a 768-pixel screen the pending panel may stack below the grid.
5. The design uses the clinic's visual identity (distinctive color and typographic choices set by the design agent), not a generic Bootstrap default appearance.
6. All client contact details and descriptions are absent from the HTML source of any page that does not require login.

Origin: initial
Depends on: US-2 (coordinator must be authenticated)
Assumptions: Seeded with two assigned appointments and five pending requests so the view is non-empty on first run.

---

### US-4

| Title | Priority | Points |
| --- | --- | --- |
| Coordinator assigns a pending request to a lawyer and time slot | 5 | 8 |

**User story**

As the coordinator, I want to click a pending request and then click an empty slot in the schedule grid to assign that client to a specific lawyer and time, so that the same lawyer can never be double-booked.

**Acceptance criteria**

1. Clicking a pending request in the panel highlights it and shows a brief summary (name, topic, preferred date) in a "ready to assign" state. Clicking it again deselects it.
2. While a request is selected, every empty cell in the grid that would result in an overlap for that lawyer is visually disabled (greyed out, not clickable). An overlap is any slot that starts before an existing appointment for that lawyer ends, or ends after one starts. Back-to-back (e.g. 18:30 and 19:00) is allowed.
3. Clicking an enabled empty cell saves the assignment to the database and immediately updates the grid: the cell shows the client's name and topic, and the request disappears from the pending panel. No page reload is required (AJAX or fetch).
4. If two coordinators click the same slot simultaneously (simulated by a stale-read scenario), only one succeeds; the other sees "That slot was just taken – please choose another" and the grid refreshes.
5. A lawyer can only be assigned a request whose topic matches one of their covered topics. Slots for a mismatched lawyer are shown as disabled with a tooltip "Maya Patel covers tenancy and employment" (or similar).
6. Assigning a request to a slot shows a brief confirmation toast ("Assigned to Maya Patel, 18:30") that disappears after 3 seconds.
7. The assignment can be undone with an "Unassign" button on the assigned cell, which moves the request back to pending.

Origin: initial
Depends on: US-3 (schedule grid must exist and show pending requests)
Assumptions: Topic matching uses an exact-match rule against the lawyer's seeded topic list; the coordinator cannot override it in this story.

---

### US-5

| Title | Priority | Points |
| --- | --- | --- |
| Coordinator moves an existing appointment | 3 | 3 |

**User story**

As the coordinator, I want to move an already-assigned appointment to a different time slot or a different lawyer, so that I can reorganize the evening without losing the client's details or creating a conflict.

**Acceptance criteria**

1. Clicking an assigned cell in the grid opens a small action panel showing the client's name, topic, assigned slot, and a "Move" button alongside the existing "Unassign" button.
2. Pressing "Move" enters a move mode: the original slot is highlighted as "moving", the other grid cells follow the same availability and topic-match rules as assignment (US-4 criteria 2 and 5).
3. Clicking an available cell moves the appointment there: the original cell becomes empty, the new cell shows the client's name and topic, and the move is saved to the database without a page reload.
4. Pressing "Cancel move" or pressing Escape exits move mode and leaves the appointment where it was.
5. If the slot chosen during a move has been taken by another coordinator in the meantime, the same concurrency message from US-4 appears and move mode remains active.
6. After a successful move a toast ("Moved to Thu 5 Jun, 19:00 – Sam Okafor") appears for 3 seconds.

Origin: initial
Depends on: US-4 (appointments must be assignable before they can be moved)
Assumptions: Moving to a different evening is not in scope; moves are within the currently displayed session.

---

### US-6

| Title | Priority | Points |
| --- | --- | --- |
| Coordinator marks attendance and records follow-up notes | 5 | 5 |

**User story**

As the coordinator, I want to mark each appointment as attended or no-show and optionally add a follow-up note with a due date, so that nothing falls through the cracks after the session ends.

**Acceptance criteria**

1. Each assigned cell in the grid shows two icon buttons: "Attended" (tick) and "No show" (cross). These are visible from 18:00 on the session evening and always visible on past sessions. They are not shown for future sessions.
2. Clicking "Attended" or "No show" saves the state immediately (no page reload) and visually marks the cell: attended cells gain a green indicator, no-show cells gain a grey indicator. Clicking the active state again clears it back to unmarked.
3. Opening the detail panel for an assigned cell shows a "Follow-up note" text area and a "Follow-up by" date picker. Saving these writes them to the database immediately.
4. If a follow-up date is set but no note is entered, saving shows "Please add a note before setting a follow-up date." If a note is set without a date the note is saved with no date (optional date).
5. The detail panel also shows the client's given name, contact details, topic, and their original description of their issue—visible only to the logged-in coordinator.
6. All attendance and note data are stored in the local SQLite database; nothing is sent to any external service.

Origin: initial
Depends on: US-3 (schedule grid must show assigned appointments)
Assumptions: "Session evening" begins at 18:00 on the relevant date; the app uses the laptop's local clock.

---

### US-7

| Title | Priority | Points |
| --- | --- | --- |
| Coordinator views the follow-up list | 3 | 3 |

**User story**

As the coordinator, I want to see a consolidated list of every client who has an outstanding follow-up note, ordered by due date, so that I can quickly find who I need to contact next and mark them done without searching through past schedules.

**Acceptance criteria**

1. A "Follow-ups" link in the coordinator navigation leads to a dedicated `/dashboard/followups` page.
2. The page lists every appointment that has a follow-up note and whose follow-up has not been marked done, ordered by follow-up date ascending; entries with no due date appear last.
3. Each row shows: client given name, topic, session date of the original appointment, follow-up note text, follow-up due date (formatted "Tue 3 Jun" or "No date set"), and a "Done" button.
4. Clicking "Done" marks the follow-up as completed and removes the row from the list immediately (no page reload). A brief toast confirms "Follow-up for [name] marked done."
5. Rows whose due date is today or in the past are highlighted with a distinct background (e.g. amber) so they stand out.
6. If there are no outstanding follow-ups the page shows "No follow-ups outstanding" rather than an empty table.
7. The page is inaccessible without login (same session requirement as all coordinator pages).

Origin: initial
Depends on: US-6 (follow-up notes must be recordable before they can be listed)
Assumptions: "Done" only marks the follow-up complete; it does not delete the original appointment record.
