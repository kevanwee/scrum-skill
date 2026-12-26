# Sprint 1 review

State: completed
Run by: agents

## Working result checked, and how

The app was run with `python app.py` and exercised live in a browser via `.scrum/browse.py` at 320px and 1024px. All three stories were checked by independent agents who had not built them.

**What now works:**
- Public homepage at `/` shows the clinic name, session times (Tue/Thu 6:30–9 pm), four topic areas, and multilingual language notice (EN/ES/FR).
- `/request` form accepts a client's name, contact, topic (tap-friendly buttons), issue description (500-char limit with live counter), and optional preferred session date. Submits to SQLite, returns a 6-character reference code.
- `/login` requires coordinator credentials (username: coordinator, password: clinic2024). Bcrypt-hashed, sliding 8-hour session, session expires on inactivity.
- `/dashboard` (behind login) shows the full evening schedule: session selector for the next 4 Tue/Thu dates, a grid with 3 lawyer columns × 5 time slots, assigned appointments shown in teal cells, 5 pending requests in the side panel.
- Design: deep teal (#1E4E5F) header with Lora-serif clinic name and SVG balance beam mark; warm off-white (#F6F3EE) background; amber (#C97A30) focus rings. No Bootstrap anywhere.
- Security: client contact details and descriptions are absent from the HTML of any page not behind login.
- Mobile: 320px wide with no sideways scroll, 44px minimum touch targets, 17px body text.

## Progress toward the Product Goal

Sprint 1 delivered the entire public-facing form and the coordinator's view of the evening. The clinic can now accept appointment requests without WhatsApp and the coordinator has one screen instead of a spreadsheet. What is not yet built: assigning requests to lawyers (double-booking prevention), attendance tracking, and follow-up notes.

## Done

| ID | Story | Points |
| --- | --- | --- |
| US-1 | Client requests an appointment | 5 |
| US-2 | Coordinator logs in to the protected dashboard | 3 |
| US-3 | Coordinator sees the evening schedule at a glance | 5 |

**Total: 13 points. 19 points remaining.**

## Returned, with reasons

None.

## Backlog changes

No stories added or removed. Order unchanged.

## Product Owner feedback

Not obtained (no human in session). The Product Goal review is agent-run; product acceptance is a separate state.
