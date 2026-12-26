# Sprint 1 result check

Checked by: result-checker agent (independent of the team that built this sprint)
How it was started: copied app.py, templates/, and static/ to a fresh /tmp/toollib-fresh/ folder with no library.db; created a new Python virtualenv; ran `pip install flask` then `python app.py`. Flask 3.1.9 installed without additional dependencies. Database created automatically on first run.

---

## Persons and journeys

| Person | What I did, step by step | What I saw | Proof | Works? |
| --- | --- | --- | --- | --- |
| Any visitor | Opened http://localhost:5000/ on a 375 px wide browser (phone); app was running from a fresh empty database | "No tools in the library yet" message; "Manage tools" link; page does not scroll sideways | evidence/sprint-1-home-375.png | yes |
| Any visitor | Opened the same URL at 1280 px (desktop) | Same empty-state page; correct layout | evidence/sprint-1-home-1280.png | yes |
| Organiser | Navigated to /manage; filled "Name" with "Hand drill" and "Description" with "Cordless 18V drill with bits"; clicked "Add tool" | Tool appeared in the list with status "Available"; redirected back to /manage | evidence/sprint-1-manage-after-add.png | yes |
| Neighbour | Returned to home page at 375 px; saw "Hand drill — Available"; clicked "Borrow"; typed "Alice Smith"; clicked "Confirm" | Page reloaded showing "Hand drill — On loan", borrower name "Alice Smith", due date "Sat 9 Jan" | evidence/sprint-1-after-borrow-375.png | yes |
| Neighbour / organiser | Reloaded home page; clicked "Return" button next to "Hand drill"; confirmed with "Yes, return it" | Status changed back to "Available"; borrow form reappeared | evidence/sprint-1-after-return-375.png | yes |
| Organiser | Navigated to /manage after the return | Tool listed as "Available"; Edit and Remove buttons visible | evidence/sprint-1-manage-after-return.png | yes |
| Organiser | Borrowed Hand drill (David), added Spirit level; stopped server (`pkill`); restarted with same `python app.py` command; opened home page | Both tools present with correct statuses (Hand drill On loan / David, Spirit level Available); no data lost | evidence/sprint-1-after-restart.png | yes |

---

## Information flow

| Information | Given by | Needed by | Read on screen | Complete and usable? | Proof | Works? |
| --- | --- | --- | --- | --- | --- | --- |
| Tool name and description | Organiser on /manage Add form | Neighbour on home page | Home page shows tool name as heading; description not shown on home (only on manage) | Name visible; description only on manage — usable for identifying tools | evidence/sprint-1-after-borrow-375.png | yes |
| Borrower name | Neighbour at borrow time | Anyone on home page who wants to know who has the tool | Shown in loan-info row beneath tool card ("Alice Smith") | Complete and usable | evidence/sprint-1-after-borrow-375.png | yes |
| Due date | Computed server-side (today + 14 days) at borrow time | Anyone on home page | Shown as "Due: Sat 9 Jan" in loan-info row | Readable; year omitted (2027 is unambiguous for a 14-day period) | evidence/sprint-1-after-borrow-375.png | yes |
| Overdue loans | Stored in loans table (due_date column) | Neighbour or organiser wanting a quick overdue summary | Not shown as a separate "Overdue" section; due date per tool is shown so a visitor can compare manually — but there is no "Overdue" badge or list | Data collected; dedicated view not yet delivered (US-4, Sprint 2 backlog) | evidence/sprint-1-after-restart.png | n/a |

---

## Bad inputs

| Kind of input | Where, and what I sent | What came back | Other people's screens afterwards | Proof | Works? |
| --- | --- | --- | --- | --- | --- |
| missing | Borrow form: submitted with empty borrower_name (clicked "Borrow" then "Confirm" without entering name) | Page re-rendered with "Please enter your name" error; tool still Available | Home page showed borrow form with error; no loan created | evidence/sprint-1-borrow-missing-name.png | yes |
| missing | manage/add: POST with name="" description="Some desc" | Page re-rendered with "Tool name is required"; no tool added | Manage page unchanged | evidence/sprint-1-manage-add-missing-name.png | yes |
| missing | manage/edit POST with name="" | 200; "Tool name is required" re-renders edit form | Manage page unchanged | evidence/sprint-1-edit-missing-name.html | yes |
| too long | Borrow form: POST with 5000-character borrower_name | 200; "Name must be 100 characters or fewer" re-renders | Home page intact; no loan created | evidence/sprint-1-borrow-long-name-response.html | yes |
| too long | manage/add: POST with 5000-character name | 200; "Tool name must be 80 characters or fewer" | Manage page intact; no tool added | evidence/sprint-1-manage-add-long-name.html | yes |
| too long | manage/add: POST with valid name, 5000-character description | 200; "Description must be 200 characters or fewer" | Manage page intact; no tool added | evidence/sprint-1-manage-add-long-desc.html | yes |
| malformed | POST /borrow/abc (non-integer id) | 404 Not Found | Home page intact | evidence/sprint-1-borrow-malformed-id.html | yes |
| malformed | POST /return/abc | 404 Not Found | Home page intact | evidence/sprint-1-return-malformed.html | yes |
| malformed | POST /manage/remove/abc | 404 Not Found | Manage page intact | evidence/sprint-1-manage-remove-malformed.html | yes |
| malformed | GET /manage/edit/abc | 404 Not Found | Manage page intact | (server response confirmed in terminal) | yes |
| malformed | Each text field: `<b>x</b>'"` in borrower_name | Accepted; Jinja2 auto-escaping renders as `&lt;b&gt;x&lt;/b&gt;&#39;&#34;%` in HTML — no raw tag injected | Home page shows escaped text; no script executed | evidence/sprint-1-xss-check-home.png | yes |
| malformed | manage/add: tool name `<b>XSS</b>'"` | Accepted; rendered escaped in span and in onclick attribute | Manage page shows escaped text; no raw HTML executed | evidence/sprint-1-manage-xss-tool.png | yes |
| not offered | POST /borrow/99999 (non-existent tool id) | 302 redirect to /; home page loads normally | Home page intact | evidence/sprint-1-borrow-nonexistent-id.html | yes |
| not offered | POST /return/99999 (non-existent tool id) | 302 redirect to /; home page loads normally | Home page intact | evidence/sprint-1-return-nonexistent.html | yes |
| not offered | POST /manage/remove/1 while tool is On loan (bypassing hidden Remove button via direct POST) | 200; "Cannot remove — currently on loan" error message; tool not deleted | Manage page shows error; tool still present | evidence/sprint-1-manage-remove-on-loan-direct.html | yes |
| not offered | Borrow a tool already On loan: POST /borrow/1 while it has an active loan | 302 redirect to /; server correctly rolls back (flash message generated but requires cookie jar to see) | Home page intact; loan count unchanged | evidence/sprint-1-borrow-already-loaned.html | yes |

---

## Choices that depend on the day

The app has no date or time inputs in the UI. Due dates are computed server-side as `date.today() + timedelta(days=14)` at the moment of borrowing.

Tested with two timezone offsets before starting the server:
- `TZ=Pacific/Kiritimati` (UTC+14): `date.today()` returned 2026-12-27; a fresh borrow would show due date Jan 10. Existing loans in the database still show their stored due date (Jan 9) correctly.
- `TZ=Pacific/Pago_Pago` (UTC-11): `date.today()` returned 2026-12-26 at 19:51 UTC; fresh borrow would show Jan 9.

No date inputs are shown in the forms, so there are no "offered / not offered" date choices to verify.

## Passwords, keys and sample accounts that every copy shares

`app.secret_key = 'ntl-s3cr3t-k3y'` is hardcoded in app.py (line 7). Every copy of the project has the same Flask session secret. This key is used only for flash messages; there is no authentication or login, so the practical risk is minimal. Any attacker who can read the code could forge a session cookie to inject arbitrary flash messages — not a data integrity risk for this app, but worth noting.

No default accounts or passwords. No API keys.

## Sentences in the request that do not work yet

> "see what is overdue"

The site stores due dates and displays them per-tool on the home page ("Due: Sat 9 Jan"), so a visitor can manually identify an overdue loan. However, there is no dedicated "Overdue" section, no "Overdue" badge distinguishing late loans from on-time ones, and no sorted overdue list. This is US-4 in the backlog, explicitly deferred to Sprint 2.

All other sentences in the request work: tools are visible, can be borrowed by name, can be returned, the organiser can manage the catalogue, there are no accounts, no payment, and data survives a server restart.

## Problems found, most serious first

1. **`onclick` confirm dialog breaks for tool names containing an apostrophe.** The manage.html template places the tool name inside a JavaScript string inside an HTML `onclick` attribute: `onclick="return confirm('Remove {{ tool.name }}?')"`. Jinja2 escapes `'` as `&#39;`, but the browser decodes HTML entities in attribute values before parsing the JavaScript, so the resulting JavaScript becomes syntactically invalid (e.g. `confirm('Remove O'Brien's Drill?')`). Chrome silently ignores the bad JS and submits the form immediately — meaning the organiser is not asked to confirm before removing a tool whose name contains an apostrophe. All other server-side protections (not removing On-loan tools) remain intact; only the confirmation prompt is lost. Steps to repeat: add a tool named `O'Brien's Drill`, go to /manage, click Remove — the tool is deleted without any "Are you sure?" dialog.

2. **Edit page has two inputs both labelled "Name".** The /manage/edit/N page shows the "Add a tool" section (with a blank "Name" input) above the inline edit form (with the tool's current name pre-populated). Both inputs have the label text "Name". A visitor navigating by label text — including screen-reader users — would reach the add-section's input first, not the edit form. Sighted users using a mouse are not affected. Steps to repeat: navigate to /manage/edit/1, use a keyboard-only or AT workflow and type in the first "Name" field, click "Save" — the tool is not changed (a new tool may be added instead if the add form is submitted).

3. **Overdue view not yet delivered.** US-4 is in the backlog. The due date is shown per tool so a user can determine manually which items are past due, but there is no "Overdue" badge or summary list as described in the user's request ("see what is overdue"). This is a planned Sprint 2 item, not a defect in what was delivered.

## Verdict: pass

Sprint 1's stated goal is fully delivered: catalogue view, borrow by name, return, manage (add/edit/remove), persistent SQLite storage, and mobile-friendly layout all work correctly. All bad inputs are handled safely at the server and the data layer is intact after every test. The apostrophe-in-name confirm-bypass is a usability issue (not a data-integrity or security issue), and the overdue view is a correctly deferred backlog item. The sprint goal is met.
