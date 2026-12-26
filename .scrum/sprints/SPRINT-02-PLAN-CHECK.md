# Sprint 2 plan check

Checked by: Plan checker, 2026-12-26

## People

| Person | Where, and on whose device | What they need |
| --- | --- | --- |
| Coordinator | At the clinic, on the clinic laptop | To click a pending request and assign it to a lawyer and time slot; to mark who attended or did not show up; to record a follow-up note with an optional due date for any appointment |

Members of the public do not interact with Sprint 2 stories. All Sprint 2 actions are coordinator-only on the clinic laptop.

## Information flow

| Information | Entered on, and where that person is | Stored in | Read on, and where that person is | Carried by | Reach |
| --- | --- | --- | --- | --- | --- |
| Assignment (lawyer, slot, date for a pending request) | Clinic laptop; coordinator is at the clinic | SQLite database on the clinic laptop | Clinic laptop; coordinator is at the clinic | Local SQLite | same device |
| Unassignment (reverting an appointment to pending) | Clinic laptop; coordinator is at the clinic | SQLite database on the clinic laptop | Clinic laptop; coordinator is at the clinic | Local SQLite | same device |
| Attendance state (attended / no-show / cleared) | Clinic laptop; coordinator is at the clinic | `attendance` column in `appointments` table on the clinic laptop | Clinic laptop; coordinator is at the clinic | Local SQLite | same device |
| Follow-up note and due date | Clinic laptop; coordinator is at the clinic | `followup_note`, `followup_date` columns in `appointments` table on the clinic laptop | Clinic laptop; coordinator is at the clinic | Local SQLite | same device |
| Client name, contact, topic, description (shown in detail panel) | Entered by client on Sprint 1 form; client is at home | SQLite database on the clinic laptop | Clinic laptop; coordinator is at the clinic | Local SQLite | same device |

Same-device reach is what the user asked for ("It has to run on one laptop at the clinic"). No narrowing.

## Coverage

The user's request says: "assigns or moves appointments, marks who turned up and notes who needs a follow-up by when."

- Assigns: US-4, this Sprint. ✓
- Moves: US-5, deferred to Sprint 3 — in the backlog and will be met. ✓
- Marks who turned up: US-6, this Sprint. ✓
- Notes who needs a follow-up by when: US-6, this Sprint. ✓

The consolidated follow-up list (US-7, Sprint 3) is a convenience view. The coordinator can still find each follow-up by opening the detail panel for a past appointment, so the core need is met in Sprint 2.

## Must change before the build, numbered

1. **HTTP method conflict in US-6.** The backend plan specifies `POST /attendance`; the frontend plan says "sends PATCH to `/attendance`". As written, the builder must guess which to implement. If the backend registers a POST route and the frontend sends PATCH, every attendance click returns HTTP 405 and attendance marking is entirely broken. Resolution: use `POST /attendance` throughout. Update the frontend plan to read "sends POST to `/attendance`" to match.

## New wording

1. **US-6, backend `/attendance` route guard — time condition missing.** The plan says the route is "Only valid when session date ≤ today." Story card AC 1 says "visible from 18:00 on the session evening." As written, a POST on a session day before 18:00 succeeds at the backend even though the UI does not show the buttons until 18:00. Replace with: "Returns `{ok: false, reason: 'too_early'}` when `session_date == today` and server time is before 18:00. The server-rendered `show_attendance` flag is `True` when `session_date < today`, or when `session_date == today` and `datetime.now().time() >= time(18, 0)`."

2. **US-6, detail panel trigger area.** The plan says "Clicking the cell body opens a detail panel." Each assigned cell already has three interactive elements: Attended button, No show button, and Unassign button. "Cell body" is ambiguous — a builder may implement a tiny or invisible hit target, or may make every click on the cell open the panel (conflicting with the icon buttons). Replace with: "Clicking anywhere on the assigned cell that is not the Attended button, the No show button, or the Unassign button opens the detail panel."

## Limits the user did not set

None introduced by this Sprint. Topic matching (lawyer covers certain topics) is stated in the user's words. The overlap rule (back-to-back allowed, same-slot forbidden) is also stated in the user's words. The 18:00 visibility restriction originates from the story card, not the user; it is a reasonable interpretation and does not narrow the request.

## Stories that are only layers

None. US-4 gives the coordinator a working assign action; US-6 gives a working attendance and follow-up tool. Neither is setup, infrastructure, or documentation.

## Verdict: pass

No item in the must-change list meets the criteria for "change needed": the PATCH/POST inconsistency is a build risk, not a missing information carrier, a narrowing reach, a decision that narrows the request, a layer story, a deferred DoD item, or a Sprint that leaves nothing usable (US-4 is unaffected; US-6 follow-up notes use a separate `/followup` route and would still work). The inconsistency must be resolved before the build begins (item 1 above).
