# Sprint 2 plan check

Checked by: agent (plan check 1)

| Person | Where, and on whose device | What they need |
| --- | --- | --- |
| Organiser (the user) | At home, on their own laptop | To run the server; to see which loans are overdue |
| Neighbour | At home, on their own phone, on mobile data (not stated in request; default applied) | To see which tools are available; to borrow a tool; to return a tool; to see what is overdue |

| Information | Entered on, and where that person is | Stored in | Read on, and where that person is | Carried by | Reach |
| --- | --- | --- | --- | --- | --- |
| Overdue loan list (tool name, borrower name, due date, days overdue) | Loan data already in library.db (entered via borrow form, Sprint 1); days overdue computed server-side at request time | library.db on organiser's laptop | Neighbour's phone at home / organiser's laptop | HTTP from Flask server via localtunnel public URL (established Sprint 1) | anywhere |
| Navigation link to /overdue | No new entry — static HTML added to index.html and manage.html | Served as part of Flask templates | Neighbour's phone at home / organiser's laptop | HTTP from Flask server via localtunnel | anywhere |

## Must change before the build, numbered

None.

The plan maps directly to every acceptance criterion in US-4. Reach is `anywhere`, established in Sprint 1 (Flask bound to `0.0.0.0`, localtunnel step in README). No acceptance criterion is deferred. No story is a layer only. After this Sprint the full user journey — add tool, borrow, return, see overdue — is complete and usable.

## New wording

**US-4 AC-2 — boundary at "today".**

Current: "every loan whose due date is in the past"

"In the past" is ambiguous when the due date is today. The plan resolves it as `due_date < today` (a loan due today is not overdue) and records this as an assumption. Without a tighter criterion, a builder could implement `due_date <= today` and pass the existing wording. Suggested replacement: "every loan whose due date is strictly before today's date (a loan due today is not overdue and must not appear)".

## Limits the user did not set

No new limits are introduced by this Sprint. The existing limits (14-day loan period, Python 3.8+, Flask, localtunnel for remote access) were recorded in Sprint 1 and remain unchanged.

## Verdict: pass

US-4 covers the user's stated need "see what is overdue". Reach is `anywhere`. No criterion is deferred. Sprint 2 completes the full journey the user described.
