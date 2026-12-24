# Sprint 1 plan check

Checked by: Claude Sonnet 4.6, 2026-12-24

---

## People

| Person | Where, and on whose device | What they need |
| --- | --- | --- |
| Client | Wherever they are — home, in transit, or at the clinic — on their own phone (old phone possible, may not read English well, may be stressed) | To find a free 30-minute slot for their topic, fill in a short form, and receive a confirmation reference code |
| Coordinator | At the clinic, on the clinic laptop | To log in with a passcode and see every appointment for the chosen evening in time order, with lawyer assignment, attendance status, and each client's contact number |

---

## Information flow

| Information | Entered on, and where that person is | Stored in | Read on, and where that person is | Carried by | Works from there? |
| --- | --- | --- | --- | --- | --- |
| Client first name, contact number, topic, description, chosen slot | Client's phone, wherever the client is (home, in transit, or at the clinic) | SQLite database on the clinic laptop | Coordinator's browser on the clinic laptop | HTTP over LAN (server binds to `0.0.0.0`); or over public internet via the optional SSH tunnel documented in US-1 criterion 9 | On the clinic's LAN: yes. From home or in transit: only while the SSH tunnel is running. US-1 criterion 9 advises the coordinator to leave the tunnel running between clinic days so advance off-site booking is possible. |
| Confirmation reference code | Generated on the server at booking submission | SQLite on the clinic laptop | Client's phone, in the HTTP response after submission | Same HTTP path as above | Yes — the client receives it immediately in the response, before the page is closed. |
| Client contact number | Client's phone at time of booking | SQLite on the clinic laptop | Coordinator's browser on the clinic laptop | Local HTTP (same machine for LAN use) | Yes — US-2 criterion 3 lists "client contact number" as a field shown in each appointment row. |
| Coordinator passcode | Typed on the clinic laptop | Compared in memory against a constant in `app.py` | Coordinator's browser on the clinic laptop | Local HTTP (same machine) | Yes |
| Evening appointment list (time slot, client first name, contact number, topic, lawyer assigned, attendance, description) | Aggregated from prior bookings | SQLite on the clinic laptop | Coordinator's browser on the clinic laptop | Local HTTP (same machine) | Yes |

---

## Needs the plan misses

None. Every sentence in the user's request is covered by the Sprint 1 stories or by stories in the full backlog.

The user said "people can request a 30-minute appointment and say in a few words what it is about" — US-1 covers this fully. The user said "the coordinator sees the evening at a glance" — US-2 covers this. "assigns or moves appointments" and "marks who turned up and notes who needs a follow-up by when" are deferred to US-3, US-4, US-5 in later Sprints; the whole backlog covers them and the sprint goal is a valid first slice. The contact number is collected (US-1) and displayed to the coordinator (US-2 criterion 3).

---

## Criteria that are vague, missing or contradictory

**US-1 criterion 7 — "44 px tall" is weaker than the Definition of Done's "44 × 44 px".**

Criterion 7 reads: "Every button and input is at least 44 px tall." The Definition of Done states: "every interactive element has a touch target of at least 44 × 44 px." A button that is 44 px tall but only 20 px wide satisfies criterion 7 but fails the DoD. Two builders would produce different implementations; two testers would reach opposite conclusions on the same button.

Exact new wording: replace "Every button and input is at least 44 px tall" with "Every button and input is at least 44 × 44 px."

---

## Limits the user did not set

| Limit | Set by | Cost to the user |
| --- | --- | --- |
| Booking window is next 4 upcoming Tuesday/Thursday evenings | Agents (US-1 assumptions) | A client trying to book five or more weeks ahead sees no slots and may assume the clinic is fully booked. |
| "A few volunteer lawyers" interpreted as exactly 4 | Agents (US-1 assumptions) | If the clinic has 3 or 5 lawyers, the seed data misrepresents availability from day one. |
| Default passcode "clinic2025" | Agents (US-2 criterion 1) | The passcode is in the codebase and the README. Anyone who reads the source can open the coordinator view. The README recommendation to change it before first use (US-2 assumptions) is not an acceptance criterion and will not be verified as Done. |
| SSH tunnel advised to run between clinic days (not permanently) | Agents (US-1 criterion 9) | Clients can only book while the tunnel is active. If the coordinator forgets to start it, off-site booking is unavailable. The constraint is noted in the README. |
| Python 3.9 or later and Flask required | Agents (US-1 criterion 11) | If the clinic laptop runs Windows without Python installed, or the volunteer lacks permission to run `pip`, the site cannot start. The user said "one laptop at the clinic" but did not confirm Python is available. |

---

## Stories that are only a layer

None. US-1 delivers a working client booking form with a confirmation reference code — directly usable by a client. US-2 delivers a working coordinator login screen and evening dashboard — directly usable by the coordinator. Both stories together satisfy the Sprint Goal end to end.

---

## Verdict: pass

The only item requiring a change is an unclear wording in US-1 criterion 7. The exact new wording is given above and can be applied to the backlog before the build starts; no further check pass is needed.

All three issues that required "change needed" in an earlier draft of this check have been resolved in the current backlog and Definition of Done:

- The client contact number now appears in US-2 criterion 3.
- US-1 criterion 9 now advises leaving the SSH tunnel running between clinic days so advance off-site booking is possible.
- The Definition of Done now explicitly distinguishes the 320 px rule (client-facing pages) from the 768 px rule (coordinator pages), removing the contradiction with US-2 criterion 7.
