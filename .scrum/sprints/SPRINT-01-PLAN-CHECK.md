# Sprint 1 plan check

Checked by: Claude Sonnet 4.6, 2026-12-26

| Person | Where, and on whose device | What they need |
| --- | --- | --- |
| Client (member of the public) | At home (or wherever they are), on their own phone, on mobile data | Submit a 30-minute appointment request and briefly describe their issue in a few words |
| Coordinator | At the clinic, on the clinic laptop | Log in and see the full evening schedule with pending requests and assigned appointments |
| Volunteer lawyers | Mentioned as seed data only; no system interaction described in the request | (data subjects, not system users in this sprint) |

| Information | Entered on, and where that person is | Stored in | Read on, and where that person is | Carried by | Reach |
| --- | --- | --- | --- | --- | --- |
| Client appointment request (name, contact, topic, description, preferred date) | Client's phone at home on mobile data | SQLite on clinic laptop | Coordinator's laptop at clinic | Nothing — the app binds to localhost only (US-1 AC 6; US-2 assumption) | same building |
| Coordinator credentials | Coordinator's laptop at clinic | SQLite on clinic laptop (bcrypt) | Coordinator's laptop at clinic | Server-side Flask session cookie | same device |
| Evening schedule (lawyer columns, slots, pending and assigned clients) | Coordinator's laptop at clinic | SQLite on clinic laptop | Coordinator's laptop at clinic | Flask session | same device |

Must change before the build, numbered:

1. **No path from a client's phone to the clinic laptop.** US-1 AC 6 says the app "runs entirely locally" and the US-2 assumption explicitly states the laptop is "not exposed to the internet." A client at home on mobile data cannot reach a server bound to the clinic's LAN. The app as planned would not replace WhatsApp for remote requests: clients would still need to call in or walk in. The fix: the README must include the steps to start a free, zero-cost tunnel (for example `cloudflared tunnel --url http://localhost:5000`) that maps the laptop's local port to a public HTTPS address before each session. The user creates any account the tunnel provider requires. The tunnel makes the client form reachable `anywhere`. The coordinator's login route is already behind authentication and is not opened up by this. Remove the US-2 assumption that HTTPS is not required; the tunnel provides it automatically and at no cost.

2. **No story covers clients who do not read English well.** The user names this explicitly as a property of the audience. No story in the entire backlog addresses multilingual access, translated labels, or any fallback for a client who cannot read the form. Plain English at a low reading level is still English. The fix does not need a full translation layer: add one criterion to US-1 stating that the form includes a short, prominent prompt in the two or three languages most common among the clinic's likely clients (this is a known-audience problem for community legal clinics) directing people who need help to phone the clinic. For example: "También puedes llamarnos. / Vous pouvez aussi nous appeler. / [phone number]" below the form heading. That meets the need within the laptop-only, no-subscription constraint.

New wording:

A. **US-1 AC 3** — the current wording lists three validated fields (name, contact, topic) and says "Nothing else blocks submission," leaving the preferred date ambiguous. Replace the last sentence with: "Preferred date is optional. A submission with no date selected is accepted without error. The confirmation screen shows 'No date preference given' in place of a chosen date."

B. **US-1 AC 2 and US-3 AC 1** — both use the phrase "next four Tuesday or Thursday evenings," which is ambiguous (four of each = eight dates, or four clinic dates total). Reword in both places to: "the next four clinic evenings in calendar order — that is, the next four dates that fall on a Tuesday or Thursday — labelled 'Tue 3 Jun', 'Thu 5 Jun', 'Tue 10 Jun', 'Thu 12 Jun' (exact dates will differ at run time)."

Limits the user did not set:

- 500-character maximum on the description field (US-1 AC 2) — user said "a few words," set no character count
- 6-character uppercase alphanumeric reference code (US-1 AC 4) — user did not specify length or format
- Four sessions shown in the selector (US-1 AC 2, US-3 AC 1) — user did not set how many sessions to list ahead
- 8-hour inactivity session timeout (US-2 AC 6) — user did not set a timeout
- Seed password `clinic2024` (US-2 AC 2) — user did not specify; the README should tell the coordinator to change it before first use

None of these is harmful; they are recorded so the user can adjust them.

Verdict: change needed

Reasons:
- The client appointment request has `same building` reach. Clients are at home on their phones on mobile data and cannot reach a server bound to the clinic LAN. No story in the backlog addresses this. The whole backlog would not meet the need as planned.
- No story anywhere covers clients who do not read English well. That need is in the user's words and unmet by the full backlog.

For each: the design to build instead is given in findings 1 and 2 above.
