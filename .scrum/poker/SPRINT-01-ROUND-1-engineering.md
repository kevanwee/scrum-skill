| Story | Priority | Points | Why |
| --- | --- | --- | --- |
| US-1 | 8 | 8 | The whole system depends on this story; it sets up the database, the public form, mobile layout, seeding, confirmation flow, and reference code generation — the most distinct pieces of any card here |
| US-2 | 8 | 3 | Exposing client data publicly would violate the product goal outright; Flask-Login makes the session plumbing moderate, but the precise rules (bcrypt, 8-hour expiry, redirect on every protected route) add up |
| US-3 | 5 | 5 | The coordinator's primary workspace; without it the dashboard is empty, but the public site still exists; grid, session selector, and pending panel are several pieces and the visual identity requirement adds uncertainty |
| US-4 | 5 | 8 | Directly solves the stated double-booking problem; needs AJAX, topic-match disable logic, concurrency guard, toast, and unassign — the most moving parts after US-1 and the highest risk |
| US-5 | 2 | 3 | A coordinator can unassign and re-assign manually, so the workaround is easy; most of the logic is already built in US-4, making the incremental effort moderate |
| US-6 | 5 | 5 | Directly solves the lost-follow-up problem; attendance icon states, date-conditional visibility, notes, date picker, and detail panel are several pieces with a small timing dependency on the laptop clock |
| US-7 | 3 | 3 | Completes the follow-up workflow with one consolidated view; the query ordering and "Done" AJAX call are straightforward, though the overdue highlighting and empty-state handling add small touches |
