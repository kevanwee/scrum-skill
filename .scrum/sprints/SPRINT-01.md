# Sprint 1

State: closed
Sprint Goal: A running website where any neighbour can see all tools, borrow one by name, return it, and add/remove tools from the catalogue — with everything saved to disk and the site reachable from any device.

| ID | Story | Points | Role | Owned files | Depends on | State | Failed attempts | Evidence or return reason |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| US-1 | View the tool catalogue | 3 | engineering + design | app.py, templates/index.html, static/style.css, library.db schema, README.md | none | done | 1 | checks/US-1-CHECK.md (no browser), checks/US-1-CHECK-2.md (browser pass, 320px verified) |
| US-2 | Borrow a tool | 5 | engineering | app.py (borrow route), templates/index.html (borrow form) | US-1 | done | 0 | checks/US-2-CHECK.md |
| US-3 | Return a tool | 3 | engineering | app.py (return route), templates/index.html (return confirmation) | US-2 | done | 0 | checks/US-3-CHECK.md |
| US-5 | Manage the tool catalogue | 5 | engineering + design | app.py (manage routes), templates/manage.html | US-1 | done | 0 | checks/US-5-CHECK.md |

Story states: todo, building, verifying, done, returned.
