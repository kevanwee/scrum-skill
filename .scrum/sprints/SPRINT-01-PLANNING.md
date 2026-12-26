# Sprint 1 Planning

Run by: agents
Date: 2026-12-26

## Sprint Goal

A running website where any neighbour can open the page, see every tool with its current status, borrow an available tool by typing their name, return a borrowed tool, and add or remove tools from the catalogue — with every change saved to disk so nothing is lost when the server restarts, and with the site reachable from any device on the same network or over a free public tunnel.

## Sprint Backlog

| Story | Title | Points | Role | Owned files | Depends on |
| --- | --- | --- | --- | --- | --- |
| US-1 | View the tool catalogue | 3 | engineering + design | app.py, templates/index.html, static/style.css, library.db schema, README.md | none |
| US-2 | Borrow a tool | 5 | engineering | app.py (borrow route), templates/index.html (borrow form) | US-1 |
| US-3 | Return a tool | 3 | engineering | app.py (return route), templates/index.html (return confirmation) | US-2 |
| US-5 | Manage the tool catalogue | 5 | engineering + design | app.py (manage routes), templates/manage.html | US-1 |

**Total: 16 points**

Remaining for Sprint 2: US-4 (2 pts — overdue loans view)

## Plan

**Technology**: Python 3 + Flask + SQLite (stdlib `sqlite3`). Single file `app.py`. One template folder. One `library.db` file created automatically on first run. No third-party packages beyond Flask.

**Reach**: The server binds to `0.0.0.0` so it is reachable from any device on the same local network at `http://<laptop-ip>:5000`. README also documents `npx localtunnel --port 5000` (no signup required) for sharing with neighbours over the internet when needed.

**US-1 — View the tool catalogue**
- Engineer creates the full project skeleton: `app.py` (Flask app, SQLite init, home route), `templates/index.html` (tool list), `static/style.css` (responsive, 320 px min-width), `library.db` created on startup if absent, `README.md` with install (`pip install flask`) and start (`python app.py`) instructions and optional tunnel command.
- Home route queries all tools and passes them to the template.
- Template shows name, status badge, borrower/due-date when on loan, "Borrow" button for available tools only, empty-state message.
- Due date format: 3-letter weekday, space, day number without leading zero, space, 3-letter month — e.g. "Sat 2 Jan".
- Design reviews layout and responsive behaviour.

**US-2 — Borrow a tool**
- Extends `app.py` with `/borrow/<id>` POST route.
- Validates name (1–100 chars); returns error on empty or too long.
- Uses a SQLite transaction with optimistic locking (`SELECT … WHERE status='available'`) to prevent double-borrow; on race, second caller sees "Someone just borrowed this tool — please choose another" and the page refreshes showing the tool as "On loan" with no Borrow button.
- Sets status to `on_loan`, records borrower name and due date (today + 14 days).
- Redirects back to home with the tool now showing "On loan".

**US-3 — Return a tool**
- Extends `app.py` with `/return/<id>` GET + POST routes.
- GET renders an inline confirmation section (no `confirm()` dialog) showing "Return [tool name] borrowed by [name]?" with "Yes, return it" and "Cancel" buttons.
- POST checks the tool is still on loan before committing; shows "This tool has already been returned" and refreshes if not.
- Sets status to `available`, clears borrower, records return timestamp internally.
- Redirects back to home.

**US-5 — Manage the tool catalogue**
- Extends `app.py` with `/manage` route and add/edit/remove sub-routes.
- `/manage` lists all tools with Edit and Remove buttons; link from the home page nav.
- Add form: name (required, 1–80 chars), description (optional, up to 200 chars); empty name shows "Tool name is required".
- Edit: pre-fills current values, same validation.
- Remove: only shown when tool is not on loan; on loan shows "Cannot remove — currently on loan".
- All changes persist to SQLite immediately.
- Design reviews the manage page layout.

## Risks

- Double-borrow race condition (US-2 criterion 6): mitigated by SQLite row-level locking in a transaction. Needs explicit concurrent-request test in the checker.
- No login means anyone can return or manage any tool — this is the stated intent but the checker must confirm it is deliberate.
- Sprint 1 includes 16 points; if US-5 falls behind, the engineer may simplify the edit flow (name only) to keep the Sprint Goal achievable.

## Retrospective changes applied

None — this is Sprint 1.

## Changes after the first plan check

1. Added US-5 to Sprint 1 so there are tools in the library after this Sprint closes.
2. Added tunnel instructions to US-1 / README so the site is reachable from neighbours' devices.
3. Clarified date format in US-1 AC-2 and US-2 AC-4: 3-letter weekday, day without leading zero, 3-letter month.
4. Changed US-3 AC-2 from `confirm()` dialog to an inline confirmation section with named buttons.
5. Updated US-2 AC-6 to specify the page refresh showing the tool as "On loan" after a race loss.

## Assumptions

- Flask is the only required package (`pip install flask`). Python 3.8+ standard library covers everything else.
- SQLite is the right persistence layer for a single-laptop deployment with no concurrent writes from multiple machines.
- The loan period is 14 days (not stated by the user; recorded as an assumption).
- localtunnel (`npx`) requires Node.js; this is optional and only for remote access — the site works without it over LAN.
