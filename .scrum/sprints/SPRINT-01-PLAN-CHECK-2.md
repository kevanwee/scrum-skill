# Sprint 1 plan check

Checked by: Claude Sonnet 4.6, 2026-12-26

| Person | Where, and on whose device | What they need |
| --- | --- | --- |
| Client (member of the public) | At home (or wherever they are), on their own phone, on mobile data | Submit a 30-minute appointment request and briefly describe their issue in a few words |
| Coordinator | At the clinic, on the clinic laptop | Log in and see the full evening schedule with pending requests and assigned appointments |
| Volunteer lawyers | Mentioned in the user's words as covering topics; no system interaction described | (data subjects in this sprint, not system users) |

| Information | Entered on, and where that person is | Stored in | Read on, and where that person is | Carried by | Reach |
| --- | --- | --- | --- | --- | --- |
| Client appointment request (name, contact, topic, description, preferred date) | Client's phone, at home on mobile data | SQLite on clinic laptop | Coordinator's laptop at clinic | Cloudflare tunnel → Flask app on 0.0.0.0:5000 (US-1 AC 7) | anywhere |
| Coordinator credentials | Coordinator's laptop at clinic | SQLite on clinic laptop (bcrypt hash) | Coordinator's laptop at clinic | Server-side Flask session cookie | same device |
| Evening schedule (lawyer grid, pending and assigned clients) | Coordinator's laptop at clinic | SQLite on clinic laptop | Coordinator's laptop at clinic | Flask session | same device |

## Points from check 1 and whether they were dealt with

1. **No path from client's phone to clinic laptop** — dealt with. US-1 AC 7 updated: app binds to `0.0.0.0:5000`; README to include Cloudflare tunnel instructions. Client reach is now `anywhere`.

2. **No story covers clients who do not read English well** — dealt with. US-1 AC 6 added: a multilingual notice in Spanish and French with the clinic phone number appears on the public page.

Both wording items (A: optional preferred date; B: "next four Tuesday or Thursday" ambiguity) were also applied.

## New items

No story was found that any user could not use when it is finished. No story is a pure layer. No DoD item is deferred. After Sprint 1 a client at home can submit a form and a coordinator can log in and see the schedule: the sprint leaves something usable.

Must change before the build, numbered:

(none)

New wording:

1. **US-1 AC 2 — no behavior stated above the 500-character limit.** The criterion says "500-character maximum shown as a live count" but does not say what happens when the user types past 500 characters. An engineer may block input (textarea `maxlength`), show a red counter, or allow over-limit text and reject it at submission, while a checker will expect one of these without agreement. Add to AC 2: "When the count reaches 500 the counter turns red and no further characters are accepted (the textarea's maxlength attribute is set to 500). The form cannot be submitted with more than 500 characters."

2. **US-2 AC 6 — "inactivity" is not defined precisely enough.** "After 8 hours of inactivity" does not say whether the 8 hours resets on each request (sliding window) or runs from login (fixed lifetime). A fixed 8-hour lifetime from login would expire the session at 2:30 AM if the coordinator logged in at 6:30 PM — harmless here, but ambiguous. Replace with: "If no request to any coordinator route has been made for 8 hours, the session expires; the next request redirects to /login. Each request to a coordinator route resets the timer."

3. **US-3 AC 3 — "Client contact details and issue description are visible only here" contradicts what the panel shows.** The panel is specified to list "given name, topic, preferred session and 6-character reference code." Contact details and the issue description are not in that list, yet the next sentence reads "Client contact details and issue description are visible only here." This can be read as an instruction to show those fields in the pending panel (over-building US-3) or as a security note that has nothing to show. Replace the second sentence with: "Client contact details and issue description are not shown in this panel; they appear only in the detail panel opened in a later story. No contact detail or description is present in the HTML of any page served without login."

Limits the user did not set:

The limits from check 1 are repeated here for completeness; none is harmful.

- 500-character maximum on the description field (US-1 AC 2)
- 6-character uppercase alphanumeric reference code (US-1 AC 4)
- Four sessions shown in the selector (US-1 AC 2, US-3 AC 1)
- 8-hour inactivity session timeout (US-2 AC 6)
- Seed password `clinic2024` (US-2 AC 2) — the README should tell the coordinator to change it before first use

Verdict: pass

Both items from check 1 are dealt with. The new wording items are clarifications that prevent the wrong implementation; none of them is a structural failure of the plan.
