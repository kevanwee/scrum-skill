# Sprint 1 plan check

Checked by: agent (plan check 2)

| Person | Where, and on whose device | What they need |
| --- | --- | --- |
| Organiser (the user) | At home, on their own laptop | To run the server; to add, edit and remove tools; to see which loans are overdue |
| Neighbour | At home, on their own phone, on mobile data (not stated in request; default applied) | To see which tools are available; to borrow an available tool by typing their name; to return a borrowed tool; to see what is overdue |

| Information | Entered on, and where that person is | Stored in | Read on, and where that person is | Carried by | Reach |
| --- | --- | --- | --- | --- | --- |
| Tool catalogue (names, status) | Organiser's laptop at home — US-5 is now in Sprint 1 | library.db on organiser's laptop | Neighbour's phone at home | HTTP from Flask on organiser's laptop; localtunnel public URL in README | anywhere |
| Borrower name and due date | Neighbour's phone at home | library.db on organiser's laptop | Neighbour's phone at home; other neighbours' phones | HTTP from Flask; localtunnel | anywhere |
| Return action | Neighbour's phone at home | library.db on organiser's laptop | All visitors' phones and the organiser's laptop | HTTP from Flask; localtunnel | anywhere |
| Overdue loans | Computed from library.db at page-load time | library.db on organiser's laptop | Neighbour's phone or organiser's laptop — deferred to Sprint 2 (US-4) | HTTP from Flask; localtunnel | anywhere (Sprint 2) |

## Points from the first check

**1. Reach is "same building" — dealt with.**

The plan now binds Flask to `0.0.0.0` and the README (owned by US-1) documents `npx localtunnel --port 5000` with no account required. The Sprint Goal explicitly states "reachable from any device on the same network or over a free public tunnel". Reach is now `anywhere`.

**2. Sprint 1 leaves nothing a user can use — dealt with.**

US-5 (Manage the tool catalogue) is included in Sprint 1 (16 points total). After this Sprint, the organiser can add tools and any neighbour can run the full add → borrow → return journey.

**New wording from the first check — all dealt with.**

- AC-2 / AC-4 date format: now reads "3-letter weekday, space, day number with no leading zero, space, 3-letter month".
- US-3 AC-2: now specifies an inline section, not a `confirm()` dialog, with named buttons.
- US-2 AC-6: now specifies the page refresh and "On loan" state after a race loss.

## Must change before the build, numbered

None. All points from the first check are dealt with. No new issue prevents any person in the request from getting what they need.

## New wording

None required.

## Limits the user did not set

- **14-day loan period**: recorded as an assumption in both the plan and the backlog. Visible to borrowers via the due date shown after borrowing.
- **"Being repaired" status**: US-1 AC-1 and US-2 AC-7 name this status, but no story in Sprint 1 or 2 adds a way to set it. A tool can never reach this state through the UI. It is dead UI copy that adds no risk to any user journey; removing it would be a simplification, not a correctness fix.
- **Python 3.8+ and Flask only**: the user did not choose the framework. Flask is free and fits the stated constraints. The README must state the minimum Python version.
- **localtunnel requires Node.js**: this is optional and only for remote access. The LAN path works without it.

## Verdict: pass
