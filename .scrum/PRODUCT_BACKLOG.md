# Product Backlog

## Harbour Street Legal Clinic — full first backlog

---

### US-1

| Title | Priority | Points |
| --- | --- | --- |
| Client submits an appointment request | High | 7 |

**User story**

As a client on my own phone (at home, in transit, or at the clinic), I want to pick a free 30-minute slot for a Tuesday or Thursday evening and briefly describe my issue, so that the clinic knows I am coming and what help I need.

**Acceptance criteria**

1. The home page shows a plain-language introduction to the clinic in no more than three sentences covering: its name, that it offers free legal help, and when it opens. No personal details of anyone are shown.
2. A "Request an appointment" button leads to a one-page form. The form asks for: first name (required), a contact number (required, any format), which topic area best fits the issue (required; options: Tenancy, Employment, Family, Debt), and a brief description of the issue (required, max 200 characters, character countdown shown).
3. The slot list is not displayed until a topic is chosen. When the client selects a topic from the dropdown, the slot list appears (or updates) to show available 30-minute slots (6:30 pm, 7:00 pm, 7:30 pm, 8:00 pm, 8:30 pm) across the next 4 upcoming Tuesday and Thursday evenings where at least one lawyer covering that topic is free. A slot is shown as "Full" and cannot be selected if no lawyer covering the topic is free at that time. If the client changes the topic, the slot list updates and any previously selected slot is cleared. If every slot for the chosen topic is Full, the slot list shows all slots as "Full" and a note below reads: "No slots are available right now — please call the clinic to be added to a waiting list."
4. When the form is submitted with all required fields filled and a slot selected, the booking is saved and the page shows a confirmation: the client's first name, the date and time, and a unique 6-character reference code using uppercase letters and digits only (e.g. "HB3K9Z"). No other page shows this code.
5. If a required field is missing, the form highlights it and shows the message "Please fill in this field" next to it. The page does not scroll away from the error.
6. If the same slot is taken by someone else between the client loading the page and submitting, the form shows "That slot was just taken — please choose another" and re-displays the available slots for the topic the client selected. The topic, name, contact number and description the client had entered are kept.
7. The form page works without sideways scrolling at 320 px wide. Every button and input is at least 44 × 44 px. Labels sit above their inputs, not beside them.
8. The page title and all labels are in plain English. Each topic option has a one-line plain-English description (e.g. "Tenancy — renting a home or being evicted").
9. The server binds to `0.0.0.0` so it is reachable from other devices on the clinic's local Wi-Fi. Running `python app.py` from the project root prints "Harbour Street Legal Clinic is running at http://localhost:5000 — on the local network use http://[LAN IP]:5000". If port 5000 is already in use, it prints "Port 5000 is already in use — try: python app.py --port 5001" and exits cleanly. The app accepts an optional `--port N` argument; when given, it binds to port N instead of 5000. The README documents an optional zero-cost public tunnel for off-site advance booking: `ssh -R 80:localhost:5000 localhost.run` (requires only SSH, no account). The README advises the coordinator to leave the tunnel running between clinic days so that clients can book in advance, and to close it after the final clinic evening of the week.
10. On first run, the database file is created automatically with seed data: 4 made-up lawyers, their topic coverages, and 6 made-up past appointments (some with follow-up notes). No manual setup step is needed. No real people's data is used anywhere.
11. The project README.md contains a "How to start" section with the single `python app.py` command, the LAN-access note, and a statement that Python 3.9 or later and Flask (installed with `pip install flask`) are required.

Origin: initial
Depends on: none
Assumptions: five slots per evening (6:30–9:00 pm) as stated; "a few" lawyers interpreted as 4 made-up lawyers seeded in the database; booking window is next 4 upcoming Tues/Thu evenings (assumption — user did not state a window); US-8 absorbed here per STORY_CARD.md rules.

---

### US-2

| Title | Priority | Points |
| --- | --- | --- |
| Coordinator logs in and sees the evening at a glance | High | 5 |

**User story**

As the clinic coordinator, I want to open the coordinator view with a passcode, choose an evening, and see every appointment for that night with the lawyer assigned, so that I can run the evening without digging through a spreadsheet.

**Acceptance criteria**

1. A link to "/coordinator" is not visible on the client-facing pages. Visiting "/coordinator" shows a passcode entry screen. The default passcode is "clinic2025". Entering the wrong passcode shows "Incorrect passcode" and clears the field. Correct entry shows the coordinator dashboard.
2. The coordinator dashboard shows a date picker defaulting to today's date if today is a Tuesday or Thursday and the current time is before 9 pm, otherwise to the next Tuesday or Thursday. It lists all appointments for that evening in ascending time order (earliest slot first).
3. Each appointment row shows: time slot, client first name, client contact number, topic, lawyer assigned (or "Unassigned"), and attendance status ("Not yet" / "Arrived" / "Did not attend").
4. The row also shows the brief description the client entered — this is only visible here, not on any public page.
5. A count at the top of the page shows: total appointments, how many are assigned, how many arrived.
6. If there are no appointments for the chosen evening, the page shows "No appointments booked for this evening."
7. The coordinator view works at 768 px wide without sideways scrolling. Each row has a visible border or background contrast separating it from adjacent rows. The time slot is displayed in a font size at least 2 px larger than the client name, or in bold, so it can be read first without scanning the row.
8. The coordinator session expires after 4 hours since the last page request to a coordinator route (the timer resets on each such request), or when the browser is fully closed, whichever comes first. After expiry, navigating to "/coordinator" shows the passcode screen again, not the dashboard.

Origin: initial
Depends on: US-1
Assumptions: session persistence via Flask server-side session cookie with a 4-hour lifetime; passcode stored in a config constant (not in the database) and noted in README with a recommendation to change it before first use.

---

### US-3

| Title | Priority | Points |
| --- | --- | --- |
| Double-booking is prevented for the same lawyer | High | 3 |

**User story**

As a coordinator who assigns lawyers to appointments, I want the system to refuse any assignment that would put the same lawyer in two appointments at the same time, so that I never accidentally double-book.

**Acceptance criteria**

1. When the coordinator assigns a lawyer to an appointment, if that lawyer is already assigned to another appointment in the same slot on the same evening, the assignment is refused. The page shows "Dr [Name] is already booked at that time" and leaves the original assignment unchanged.
2. When the coordinator moves an appointment to a different slot, the same check runs for the lawyer currently assigned. If a conflict results, the move is refused with "Moving this appointment would double-book [Name] — please reassign first."
3. When a client books a slot, the system only shows the slot as available if at least one lawyer covering that topic is free at that time (US-1 criterion 3 must continue to pass).
4. Two coordinators making conflicting changes at the same second: the first change is accepted, the second sees the conflict message and their screen refreshes.

Origin: initial
Depends on: US-1, US-2
Assumptions: "same time" means the same 30-minute slot on the same date.

---

### US-4

| Title | Priority | Points |
| --- | --- | --- |
| Coordinator assigns a lawyer and moves an appointment | High | 5 |

**User story**

As the coordinator, I want to assign a lawyer to each unassigned appointment and move an appointment to a different free slot, so that the evening runs smoothly and nothing overlaps.

**Acceptance criteria**

1. Each unassigned appointment row has an "Assign lawyer" dropdown showing only lawyers who cover the appointment's topic and are free in that slot. If no such lawyer exists, the dropdown shows "No lawyer available for this slot."
2. Selecting a lawyer and clicking "Save" updates the row to show the lawyer's name. The assignment is immediately reflected in the slot availability that clients see.
3. An assigned appointment has a "Change lawyer" button that opens the same dropdown, pre-selected on the current lawyer.
4. Each appointment row has a "Move" button. Clicking it shows a list of other free slots on the same evening (a slot is free if at least one lawyer covering that topic is available). Slots on other evenings are not offered.
5. After moving, the row appears in its new time position in the evening's list. The old slot becomes free.
6. All changes (assign, move) are saved immediately; refreshing the page shows the same state.
7. If the coordinator clicks "Save" or "Move" and the data has changed on the server since the page loaded (another change happened in between), the page refreshes and shows "The schedule changed — please check and try again."

Origin: initial
Depends on: US-2, US-3
Assumptions: "move" only within the same evening; moving to a future evening is out of scope.

---

### US-5

| Title | Priority | Points |
| --- | --- | --- |
| Coordinator marks attendance and adds a follow-up note | Medium | 3 |

**User story**

As the coordinator running the evening, I want to mark each client as arrived or not, and note which ones need a follow-up call or action by a specific date, so that nothing falls through the cracks.

**Acceptance criteria**

1. Each appointment row has an attendance control with three states: "Not yet" (default), "Arrived", "Did not attend". Tapping cycles through or shows a dropdown. The row's background changes: neutral for "Not yet", green-tinted for "Arrived", grey-tinted for "Did not attend".
2. Each row has a "Follow-up" button. Tapping it opens an inline form with a free-text note (max 300 characters, required) and a date field (required, must be today or later). "Save follow-up" stores it; "Cancel" closes the form with no change.
3. Once a follow-up is saved, the row shows a flag icon and the follow-up date. The note text is visible in the row (truncated to 60 characters with a "more" toggle).
4. A saved follow-up can be edited (same inline form, pre-filled) or marked resolved ("Remove follow-up"). Resolved follow-ups lose the flag and date.
5. All changes save immediately without a full page reload. Refreshing shows the same state.

Origin: initial
Depends on: US-2
Assumptions: follow-up dates are only visible to the coordinator; they are never shown on client-facing pages.

---

### US-6

| Title | Priority | Points |
| --- | --- | --- |
| Coordinator sees a follow-up summary | Medium | 3 |

**User story**

As the coordinator, I want a single page showing all appointments with open follow-ups in date order, so that I can work through them without opening each evening one by one.

**Acceptance criteria**

1. A "Follow-ups" link appears in the coordinator navigation. The page lists all open (unresolved) follow-ups, sorted by follow-up date ascending (earliest first).
2. Each row shows: follow-up date (written as "Tue 3 Jun 2025"), client first name, topic, the lawyer who saw them, and the follow-up note (full text, no truncation).
3. Each row has a "Mark resolved" button that removes it from the list immediately.
4. If there are no open follow-ups, the page shows "No follow-ups outstanding."
5. Follow-ups whose date has passed are shown at the top and marked "Overdue" in red.

Origin: initial
Depends on: US-5
Assumptions: "resolved" is a soft delete visible to the coordinator only; underlying record is kept.

---

### US-7

| Title | Priority | Points |
| --- | --- | --- |
| Clinic brand, accessible design, and multilingual hint | Medium | 5 |

**User story**

As a client on an old phone or someone who does not read English well, I want the site to feel clear, calm and trustworthy, with a distinctive identity that is not a generic bootstrap template, so that I am not put off by confusing design or jargon.

**Acceptance criteria**

1. The site uses a custom colour palette (not Bootstrap defaults): a deep teal primary, an off-white background, and a warm amber accent. No page uses a blue-on-white Bootstrap card or a grey navbar from a standard theme.
2. The clinic name "Harbour Street Legal Clinic" appears as a styled wordmark in the site header, not as plain text in a default font. The header is present on every page.
3. All body text is set at 18 px or larger. Line height is at least 1.6. Paragraphs are no wider than 65 characters.
4. Every page passes the 320 px and 44 px rules in the Definition of Done.
5. The home page carries a one-sentence note in at least four languages (English, simplified Chinese, Arabic, Spanish) saying "Legal help is available here — tap to find out more." The note is visible without scrolling on a 320 px screen.
6. All form error messages use plain language with no legal or technical jargon (e.g., "Please enter a phone number" not "Invalid input").
7. The site works in a browser with JavaScript disabled: it falls back to a plain HTML form submission path for the client booking form (a POST to the server), so the booking still works without JS.
8. A `<html lang="en">` attribute and a `<meta name="viewport" content="width=device-width, initial-scale=1">` tag are present on every page.

Origin: initial
Depends on: US-1
Assumptions: translation of the four-language note is seeded as hardcoded strings (not a live translation API); Arabic text is right-to-left in its own element with dir="rtl".

---

### US-8

_Absorbed into US-1 (criteria 9–11) per STORY_CARD.md: setup, seed data and start-command work are tasks inside the first story that needs them. Points moved to US-1. This card is kept for traceability only._
