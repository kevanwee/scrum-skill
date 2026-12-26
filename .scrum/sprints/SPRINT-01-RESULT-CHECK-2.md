# Sprint 1 result check

Checked by: result-checker agent (independent of the team that built this sprint; first check is SPRINT-01-RESULT-CHECK.md)
How it was started: copied app.py, templates/, and static/ to a fresh /tmp/toollib-check2/ folder with no library.db; created a new Python virtualenv; ran `pip install flask` then `venv/bin/python app.py`. Flask installed without any unlisted dependencies. Database created automatically on first run.

This check re-walks the full journey after the team updated the manage page Remove button to use an inline confirmation section instead of a `confirm()` dialog.

---

## Persons and journeys

| Person | What I did, step by step | What I saw | Proof | Works? |
| --- | --- | --- | --- | --- |
| Any visitor | Opened http://localhost:5000/ at 375 px wide from a fresh empty database | "No tools in the library yet" message; "Manage tools" link; page does not scroll sideways | evidence/check2-home-empty-375.png | yes |
| Any visitor | Opened the same URL at 1280 px | Same empty-state page; correct layout | evidence/check2-home-empty-1280.png | yes |
| Organiser | Navigated to /manage; filled "Tool name" with "Hand drill" and "Description" with "Cordless 18V drill with bits"; clicked "Add tool" | Tool appeared in the list with status "Available"; redirected back to /manage | evidence/check2-manage-after-add.png | yes |
| Neighbour | Returned to home page at 375 px; saw "Hand drill — Available"; clicked "Borrow"; typed "Alice Smith"; clicked "Confirm" | Page reloaded showing "Hand drill — On loan", borrower name "Alice Smith", due date "Sat 9 Jan" | evidence/check2-after-borrow-375.png | yes |
| Neighbour | Reloaded home page; clicked "Return" button next to "Hand drill" | Inline confirmation "Return Hand drill borrowed by Alice Smith?" appeared; clicked "Yes, return it"; status changed to "Available" | evidence/check2-after-return-375.png | yes |
| Organiser | On /manage; clicked "Remove" next to "Hand drill" | Inline confirmation section appeared: "Remove Hand drill?" with "Yes, remove it" and "Cancel" buttons | evidence/check2-manage-remove-confirm.png | yes |
| Organiser | Clicked "Yes, remove it" to confirm removal | Tool deleted; page shows "No tools yet. Add one above." | evidence/check2-manage-after-remove.png | yes |
| Organiser | Added a tool named "O'Brien's Drill" (with apostrophes); clicked "Remove" | Inline confirmation showed "Remove O'Brien's Drill?" — no JavaScript error, no silent deletion | evidence/check2-manage-apostrophe-confirm.png | yes |
| Organiser | Clicked "Yes, remove it" for "O'Brien's Drill" | Tool removed correctly | evidence/check2-manage-apostrophe-removed.png | yes |
| Organiser | Clicked "Remove" then clicked "Cancel" on the inline confirmation | Confirmation section hidden; Remove button restored; tool (Hammer) still present | evidence/check2-manage-cancel-remove.png | yes |
| Anyone | Stopped server with pkill; restarted with `venv/bin/python app.py`; opened home page | Hammer (On loan / David) and Spirit level (Available) both present with correct statuses; no data lost | evidence/check2-after-restart.png | yes |

---

## Information flow

| Information | Given by | Needed by | Read on screen | Complete and usable? | Proof | Works? |
| --- | --- | --- | --- | --- | --- | --- |
| Tool name and description | Organiser on /manage Add form | Neighbour on home page | Home page shows tool name as heading; description shown on manage only | Name visible on home; description on manage — usable for identifying tools | evidence/check2-after-borrow-375.png | yes |
| Borrower name | Neighbour at borrow time | Anyone on home page | Shown in loan-info row beneath tool card ("Alice Smith") | Complete and usable | evidence/check2-after-borrow-375.png | yes |
| Due date | Computed server-side (today + 14 days) at borrow time | Anyone on home page | Shown as "Due: Sat 9 Jan" in loan-info row | Readable | evidence/check2-after-borrow-375.png | yes |
| Overdue loans | Stored in loans table (due_date column) | Neighbour or organiser | No dedicated overdue badge or summary list; due date per tool is visible | Data collected; dedicated view deferred to Sprint 2 (US-4) | evidence/check2-after-restart.png | n/a |

---

## Bad inputs

| Kind of input | Where, and what I sent | What came back | Other people's screens afterwards | Proof | Works? |
| --- | --- | --- | --- | --- | --- |
| missing | Borrow form: submitted with empty borrower_name (clicked "Borrow" then "Confirm" without entering name) | 200; "Please enter your name" error; tool still Available | Home page showed borrow form with error; no loan created | evidence/check2-borrow-missing-name.png | yes |
| missing | POST /manage/add with name="" and a description | 200; "Tool name is required" re-renders manage page; no tool added | Manage page unchanged | evidence/check2-manage-add-missing-name.html | yes |
| too long | Borrow form: POST with 5000-character borrower_name | 200; "Name must be 100 characters or fewer" re-renders | Home page intact; no loan created | evidence/check2-borrow-long-name.html | yes |
| too long | POST /manage/add with 5000-character name | 200; "Tool name must be 80 characters or fewer" | Manage page intact; no tool added | evidence/check2-manage-add-long-name.html | yes |
| too long | POST /manage/add with valid name, 5000-character description | 200; "Description must be 200 characters or fewer" | Manage page intact; no tool added | evidence/check2-manage-add-long-desc.html | yes |
| malformed | POST /borrow/abc (non-integer id) | 404 Not Found | Home page intact | evidence/check2-borrow-malformed-id.html | yes |
| malformed | POST /return/abc | 404 Not Found | Home page intact | evidence/check2-return-malformed.html | yes |
| malformed | POST /manage/remove/abc | 404 Not Found | Manage page intact | evidence/check2-manage-remove-malformed.html | yes |
| malformed | text field: `<b>x</b>'"%` in borrower_name via direct POST | 302 redirect; Jinja2 auto-escaping renders as `&lt;b&gt;x&lt;/b&gt;` on home page — no raw HTML injected | Home page shows escaped text; no script executed | evidence/check2-xss-borrower-home.png | yes |
| malformed | manage/add: tool name `<b>XSS</b>'"%00` via direct POST | 302 redirect; tool stored and rendered escaped in manage and home — no raw HTML executed | Both pages show escaped text | evidence/check2-manage-xss-visual.png | yes |
| not offered | POST /borrow/99999 (non-existent tool id) | 302 redirect to /; home page loads normally | Home page intact | evidence/check2-borrow-nonexistent.html | yes |
| not offered | POST /return/99999 (non-existent tool id) | 302 redirect to /; home page loads normally | Home page intact | evidence/check2-return-nonexistent.html | yes |
| not offered | POST /manage/remove/3 while Hammer is On loan (bypassing hidden Remove button via direct POST) | 200; "Cannot remove — currently on loan" error message; tool not deleted | Manage page shows error; tool still present | evidence/check2-manage-remove-on-loan.html | yes |
| not offered | POST /borrow/3 while Hammer already On loan to David | 302 redirect to /; Hammer still shows On loan to David (Eve's borrow not recorded) | Home page intact; original loan unchanged | evidence/check2-borrow-already-loaned.html | yes |

---

## Choices that depend on the day

The app has no date or time inputs in the UI. Due dates are computed server-side as `date.today() + timedelta(days=14)` at borrow time. No date inputs are shown in the forms, so there are no "offered / not offered" date choices to verify.

Timezone behaviour was verified in SPRINT-01-RESULT-CHECK.md and has not changed.

## Passwords, keys and sample accounts that every copy shares

`app.secret_key = 'ntl-s3cr3t-k3y'` is hardcoded in app.py (line 7). Same finding as first check: used only for flash messages; no login; practical risk minimal. No default accounts or passwords. No API keys.

## Sentences in the request that do not work yet

> "see what is overdue"

Due dates are shown per tool so a visitor can manually identify overdue loans, but there is no dedicated "Overdue" badge, section or sorted list. This is US-4, correctly deferred to Sprint 2.

All other sentences in the request work: tools are visible, can be borrowed by name, can be returned, the organiser can manage the catalogue, there are no accounts, no payment, and data survives a server restart.

## Problems found, most serious first, with how to repeat each

1. **Apostrophe-in-name confirm-bypass: FIXED.** The first check found that the old `onclick="return confirm('Remove {{ tool.name }}?')"` pattern silently skipped the confirmation prompt for tool names containing apostrophes. The team replaced the JavaScript `confirm()` with an inline HTML confirmation section. Steps to repeat: add a tool named `O'Brien's Drill`, go to /manage, click Remove — the inline "Remove O'Brien's Drill?" section now appears correctly and requires an explicit click on "Yes, remove it". The fix works.

2. **Edit page label issue: IMPROVED but minor gap remains.** The first check found both the add-section input and the edit-form input were labelled "Name". The add section now correctly labels its input "Tool name" (distinct from the edit form's "Name" label). Screen-reader users navigating by label text will now land on the correct input. The edit form's label "Name" is still terse but unambiguous in context. This is no longer a material problem.

3. **Overdue view not yet delivered.** US-4 is in the backlog. Not a defect in what was delivered.

## Verdict: pass

The fix for the apostrophe-in-name confirm-bypass is complete and verified in the browser. The full add → borrow → return → remove journey works end-to-end, including tool names with apostrophes and other special characters. All bad inputs are handled safely. Data persists across restarts. The sprint goal is fully met.
