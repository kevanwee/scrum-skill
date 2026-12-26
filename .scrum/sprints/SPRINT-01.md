# Sprint 1

State: closed
Sprint Goal: A working local site where a client can request a 30-minute appointment from their phone, and the coordinator can log in and see the full evening schedule.

| ID | Story | Points | Role | Owned files | Depends on | State | Failed attempts | Evidence or return reason |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| US-1 | Client requests an appointment | 5 | engineering | app.py, templates/index.html, templates/request.html, templates/confirmation.html, static/css/style.css, db.py, seed.py | none | done | 1 | PASS on recheck. All 7 ACs verified live. Evidence in .scrum/evidence/check-US-1-*.png |
| US-2 | Coordinator logs in to the protected dashboard | 3 | engineering | templates/login.html, auth.py, requirements.txt | US-1 | done | 0 | PASS. All 7 ACs verified. AC 6 (8h timeout) mechanism confirmed by code. Evidence in .scrum/evidence/US-2-*.png |
| US-3 | Coordinator sees the evening schedule at a glance | 5 | design + engineering | templates/dashboard.html, static/css/dashboard.css, static/js/dashboard.js | US-2 | done | 2 | PASS on SVG verification. All 6 ACs verified. Evidence in .scrum/evidence/US-3-*.png |

Story states: todo, building, verifying, done, returned.
