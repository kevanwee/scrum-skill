| Story | Priority | Points | Why |
| --- | --- | --- | --- |
| US-1 | 8 | 5 | No client can book anything without this; a stressed person on an old phone has nowhere to start. Several well-defined parts (form, validation, DB write, reference code, responsive layout, seeding) but the scope is clear. |
| US-2 | 8 | 3 | Without login, every client's name and contact is public — the whole clinic becomes unacceptable to use. Login + bcrypt + session expiry + redirects is a standard set with little uncertainty. |
| US-3 | 5 | 5 | The coordinator cannot see the evening at all without this; the double-booking problem stays live. Grid + session selector + pending panel + visual identity is several moving parts but well-specified. |
| US-4 | 5 | 8 | The coordinator cannot assign anyone and double-booking remains unsolved. Click-select flow + AJAX update + concurrency guard + topic-match rules is the most uncertain and multi-part story in the backlog. |
| US-5 | 3 | 5 | The coordinator can work around this by unassigning and re-assigning. Move mode + AJAX + same concurrency rules as US-4 is a similar size to US-3 but lower stakes. |
| US-6 | 5 | 5 | Tracking attendance and follow-ups is the second half of the stated problem; the coordinator is let down without it. Attendance icons with time-gating + note panel + date picker + AJAX saves has several parts. |
| US-7 | 3 | 3 | Can work around by scanning past sessions manually. A filtered list page with one AJAX action and overdue highlighting is small and low-risk. |
