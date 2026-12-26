# Latest handoff — after Sprint 1 close

Date: 2026-12-26
Sprint: 1 → 2

## What is Done

Sprint 1 delivered the full core of the neighbourhood tool library:

| File | Purpose |
|---|---|
| `app.py` | Flask server, all routes, SQLite init |
| `templates/index.html` | Home page: tool list, inline borrow form, inline return confirmation |
| `templates/manage.html` | Manage page: add, edit, remove tools |
| `static/style.css` | Responsive CSS, 320 px min-width, 44 px min button height |
| `README.md` | Install and start instructions |
| `library.db` | Created automatically on first run; not committed |

Start: `pip install flask && python app.py` — server on http://localhost:5000, also reachable from other devices on the same network.

## Open issues

1. **US-6 (Sprint 2)**: The Remove button on the manage page uses `onclick="confirm()"`, which is suppressed on mobile and silently skips for tool names with apostrophes. Fix: replace with inline confirmation section.
2. **US-4 (Sprint 2)**: Overdue loans list not yet built.

## Decisions

- 14-day loan period: assumed, not stated by the user.
- No login: any visitor can borrow, return, or manage tools.
- SQLite `library.db` in the project root for persistence; Flask only package required.
- Server binds to `0.0.0.0` for LAN access; `npx localtunnel --port 5000` for wider reach.

## Next action

Sprint 2 planning in progress. Stories: US-6 (safe remove confirmation) and US-4 (overdue loans view).
