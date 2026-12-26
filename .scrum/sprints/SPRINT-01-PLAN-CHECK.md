# Sprint 1 plan check

Checked by: agent (plan check 1)

| Person | Where, and on whose device | What they need |
| --- | --- | --- |
| Organiser (the user) | At home, on their own laptop | To run the server; to add, edit and remove tools; to see which loans are overdue |
| Neighbour | At home, on their own phone, on mobile data (not stated in request; default applied) | To see which tools are available; to borrow an available tool by typing their name; to return a borrowed tool; to see what is overdue |

| Information | Entered on, and where that person is | Stored in | Read on, and where that person is | Carried by | Reach |
| --- | --- | --- | --- | --- | --- |
| Tool catalogue (names, status) | Organiser's laptop at home — but no entry UI exists in Sprint 1 (US-5 is deferred) | library.db on organiser's laptop | Neighbour's phone at home | HTTP from Flask server on organiser's laptop | same building |
| Borrower name and due date | Neighbour's phone at home | library.db on organiser's laptop | Neighbour's phone at home; other neighbours' phones | HTTP from Flask server on organiser's laptop | same building |
| Return action | Neighbour's phone at home | library.db on organiser's laptop | All visitors' phones and the organiser's laptop | HTTP from Flask server on organiser's laptop | same building |
| Overdue loans | Computed from library.db at page-load time | library.db on organiser's laptop | Neighbour's phone or organiser's laptop | HTTP from Flask server on organiser's laptop | same building |

---

## Must change before the build, numbered

**1. Reach is "same building" — neighbours on mobile data cannot access the site.**

Flask binds to localhost or the LAN. A neighbour at home on mobile data cannot reach it. The user asked for "a website where people can see which tools are available" and that need requires the site to be accessible from outside the organiser's home network.

Design to build instead: the README (owned by US-1) must include the exact command to start a free public tunnel that requires no account, for example:

```
npx localtunnel --port 5000
```

The command prints a public URL that any neighbour can open on mobile data. The user does any step that requires an account; localtunnel needs none. The README must state: share the printed URL with neighbours; the tunnel stays open while the terminal is running.

**2. Sprint 1 leaves nothing a user can use.**

US-5 (Manage the tool catalogue — add, edit, remove tools) is deferred to Sprint 2. After Sprint 1, the organiser has no way to put any tools into the library. Every visitor sees "No tools in the library yet" and the borrow and return flows, though built, cannot be exercised. The user's stated need — a library where people can borrow tools — is unmet until Sprint 2.

Design to build instead: include US-5 in Sprint 1 so that the organiser can add at least one tool and the borrow/return loop can be demonstrated end-to-end. If 16 points (11 + 5) is too many, add a minimal "add tool" form as an additional acceptance criterion of US-1 — covering US-5 criteria 2 and 5 only (required name 1–80 characters, saved to disk) — and move the edit and remove actions to US-5 in Sprint 2. Either path leaves a usable system after Sprint 1.

---

## New wording

**US-1 AC-2 and US-2 AC-4 — date format.**

Current: "written as 'Mon 1 Jan'"

Likely to be built as "Mon 01 Jan", "Monday 1 January", or with the wrong separator. New wording: "shown as the weekday abbreviated to three letters, a space, the day number with no leading zero, a space, and the month abbreviated to three letters — for example, Saturday 2 January 2027 is shown as 'Sat 2 Jan'."

**US-3 AC-2 — confirmation prompt.**

Current: "shows a confirmation prompt: 'Return [tool name] borrowed by [name]? Yes / Cancel.'"

Browser `confirm()` dialogs are suppressed on many mobile browsers. "Prompt" and "page" are ambiguous. New wording: "shows an inline confirmation section on the same page (not a browser alert, confirm() dialog, or separate page), containing exactly the text 'Return [tool name] borrowed by [name]?' and two buttons labelled 'Yes, return it' and 'Cancel'. Clicking Cancel closes the section and shows the tool as still on loan."

**US-2 AC-6 — what the second person sees after the race.**

Current: "the first request wins and the second sees 'Someone just borrowed this tool — please choose another.'"

Does not say whether the page refreshes or what state the form is in. New wording: "the first request wins, the tool's status is set to 'On loan', and the second request returns the page with the message 'Someone just borrowed this tool — please choose another' shown above the tool list; the list reflects the tool's current status as 'On loan' and shows no Borrow button for it."

---

## Limits the user did not set

- **14-day loan period**: the user did not set a loan period. The plan records this as an assumption, which is correct. The due date shown to the borrower makes the period visible without requiring the user to decide it in advance.
- **Python 3.8+ required**: the user did not specify a Python version. The README (US-1) must state the minimum version so the organiser knows what to install.
- **Flask the only package**: the user said "nothing to pay for"; Flask is free. The user did not choose the framework, but it fits the constraint. The assumption is recorded in the plan.

---

## Verdict: change needed

**Reason 1 — reach.** The site's reach is "same building." Neighbours at home on mobile data, which the request requires, cannot access a local Flask server. The README in US-1 must include the localtunnel step (or equivalent no-account free tunnel) so the site is reachable from anywhere.

**Reason 2 — Sprint 1 leaves nothing a user can use.** The organiser cannot add tools without directly editing SQLite, which is not a user story and is not simple. Without any tools in the library the borrow and return flows are built but dead. Include US-5 in Sprint 1, or add a minimal add-tool form to US-1, so that at least one complete journey (add → borrow → return) is possible when this Sprint ends.
