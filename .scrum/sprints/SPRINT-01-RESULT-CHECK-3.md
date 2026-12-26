# Sprint 1 result check

Checked by: result-check agent (third run)
How it was started: `python app.py` from the project directory (Flask, port 5000). Flask was already installed. The README says `pip install flask` and `python app.py`; no other dependency was needed.

| Person | What I did, step by step | What I saw | Proof | Works? |
| --- | --- | --- | --- | --- |
| Neighbour | Opened http://localhost:5000 at 375 px | List of tools with name and status badge (Available / On loan), borrower name and due date for on-loan tools, Borrow button only on available tools | evidence/sprint-1-home-375.png | yes |
| Neighbour | Opened http://localhost:5000 at 1280 px | Same content, wider layout | evidence/sprint-1-home-1280.png | yes |
| Neighbour | Opened http://localhost:5000 at 320 px | All content visible, no sideways scroll | evidence/sprint-1-home-320.png | yes |
| Neighbour | Clicked Borrow on an available tool at 375 px | Inline form appeared with "Your name" field and Confirm/Cancel buttons | evidence/sprint-1-borrow-form-375.png | yes |
| Neighbour | Entered name "Alice Neighbour", clicked Confirm | Tool changed to On loan, showed "Alice Neighbour / Due: Sat 9 Jan" | evidence/sprint-1-after-borrow-375.png | yes |
| Any visitor | Clicked Return on X/TestBorrower, saw confirmation "Return X borrowed by TestBorrower?", clicked "Yes, return it" | Tool became Available, borrower name and due date removed | evidence/sprint-1-after-return-375.png | yes |
| Any visitor | Tried to return tool 4 which was already Available | "This tool has already been returned" flash message | evidence/sprint-1-return-not-on-loan.html | yes |
| Organiser | Opened /manage via "Manage tools" link at 375 px | Add-tool form plus list of tools, each with Edit and Remove (if available) | evidence/sprint-1-manage-375.png | yes |
| Organiser | Opened /manage at 1280 px | Same content, wider layout | evidence/sprint-1-manage-1280.png | yes |
| Organiser | Added tool "Drill" with description "Cordless drill" | Tool appeared in list as Available with description | evidence/sprint-1-after-add-tool.png | yes |
| Organiser | Clicked Remove on an available tool, saw "Remove X?", clicked "Yes, remove it" | Tool removed from list | evidence/sprint-1-after-remove.png | yes |
| Organiser | Clicked Edit on first tool | Inline edit form appeared pre-filled with current name | evidence/sprint-1-edit-form.png | yes |
| Organiser | Clicked Remove on AAAA... (on loan to Alice) | "Cannot remove — currently on loan" error shown | evidence/sprint-1-remove-on-loan.html | yes |
| Stranger / next visit | Restarted server, opened http://localhost:5000 | All loans and tools persisted exactly as before restart | evidence/sprint-1-after-all-tests-home.png | yes |

| Information | Given by | Needed by | Read on screen | Complete and usable? | Proof | Works? |
| --- | --- | --- | --- | --- | --- | --- |
| Borrower name and due date | Neighbour at borrow time | Any visitor, organiser | Home page, in loan-info under each on-loan tool: "Alice Neighbour / Due: Sat 9 Jan" | yes | evidence/sprint-1-after-borrow-375.png | yes |
| Return confirmation (borrower name, tool name) | System | Visitor before confirming return | Home page return section: "Return X borrowed by TestBorrower?" | yes | evidence/sprint-1-return-confirm-375.png | yes |
| Return date | System | Internal future reporting | Stored in loans.returned_date column; not displayed (per US-3 AC 6) | yes — stored | verified with sqlite3 query | yes |

| Kind of input | Where, and what I sent | What came back | Other people's screens afterwards | Proof | Works? |
| --- | --- | --- | --- | --- | --- |
| missing | POST /borrow/4 borrower_name="" (empty, via browser click Confirm with no name) | "Please enter your name" error inline; tool still Available | Home still correct, other tools unaffected | evidence/sprint-1-missing-name.png | yes |
| missing | POST /manage/add name="" description="test" | "Tool name is required" error; nothing added | Manage page unchanged | evidence/sprint-1-missing-tool-name.html | yes |
| missing | POST /manage/edit/3 name="" (edit with empty name) | "Tool name is required" error; tool unchanged | Manage page unchanged | evidence/sprint-1-edit-missing-name.html | yes |
| too long | POST /borrow/4 borrower_name=5000×"A" | "Name must be 100 characters or fewer"; tool still Available | Home unchanged | evidence/sprint-1-too-long-response.html | yes |
| too long | POST /manage/add name=5000×"A" | "Tool name must be 80 characters or fewer"; nothing added | Manage unchanged | evidence/sprint-1-toolname-too-long.html | yes |
| too long | POST /manage/add name="X" description=5000×"A" | "Description must be 200 characters or fewer"; nothing added | Manage unchanged | evidence/sprint-1-desc-too-long.html | yes |
| malformed | GET /borrow/abc (non-integer id) | 404 Not Found | Home/manage unchanged | evidence/sprint-1-malformed-id-abc.html | yes |
| malformed | POST /borrow/99999 (integer id, no such tool) | Redirect to / with flash "Someone just borrowed this tool — please choose another." | Home correct | evidence/sprint-1-nonexistent-id.html | yes |
| malformed | GET /manage/edit/abc | 404 Not Found | Manage unchanged | evidence/sprint-1-edit-abc.html | yes |
| malformed | POST /manage/remove/abc | 404 Not Found | Manage unchanged | evidence/sprint-1-remove-abc.html | yes |
| malformed | POST /borrow/4 borrower_name="<b>x</b>'\"%%00" | Accepted; stored and displayed HTML-escaped as "&lt;b&gt;x&lt;/b&gt;&#39;&#34;%%00" — no XSS | Home correct; manage correct | evidence/sprint-1-odd-chars-name.html | yes |
| malformed | POST /manage/add name="<b>Test</b>'\"" | Accepted; displayed as "&lt;b&gt;Test&lt;/b&gt;&#39;&#34;" — no XSS | Home and manage correct | evidence/sprint-1-manage-odd-chars.html | yes |
| not offered | POST /borrow/3 (tool already on loan) | Redirect to / with flash "Someone just borrowed this tool — please choose another." | Home shows tool still on loan | evidence/sprint-1-borrow-on-loan.html | yes |
| not offered | POST /return/4 (tool already Available) | Redirect to / with flash "This tool has already been returned" | Home correct | evidence/sprint-1-return-not-on-loan.html | yes |
| not offered | POST /manage/remove/3 (tool on loan) | "Cannot remove — currently on loan" error; tool unchanged | Manage correct | evidence/sprint-1-remove-on-loan.html | yes |

Choices that depend on the day: `date.today()` determines borrowed_date and due_date at borrow time. In TZ=Pacific/Kiritimati (UTC+14) on Dec 27 local, borrowing showed "Due: Sun 10 Jan" (correct: Dec 27 + 14 = Jan 10). In TZ=Pacific/Pago_Pago (UTC-11) on Dec 26 local, borrowing showed "Due: Sat 9 Jan" (correct: Dec 26 + 14 = Jan 9). Both are correct for their respective local dates.

Passwords, keys and sample accounts that every copy shares: `app.secret_key = 'ntl-s3cr3t-k3y'` is hardcoded in app.py. Every installation shares this key. Since the app has no authentication, this is used only for Flask session flash messages — an attacker could forge flash messages but cannot impersonate a user (there are no users). The risk is low for a neighbourhood laptop app but should be noted.

Sentences in the request that do not work yet:
- "see what is overdue" — US-4 is in the product backlog and not delivered in Sprint 1. The home page does show each tool's due date inline, so a person can compare dates manually, but there is no dedicated overdue section, no "OVERDUE" label, and no count of days overdue. The data (due dates) is collected and readable on the home page.

Problems found, most serious first, with how to repeat each:
1. No dedicated overdue view: open the site and try to identify which loans are past due — there is no overdue indicator or section. (US-4, in backlog.)
2. Hardcoded secret key `ntl-s3cr3t-k3y` shared across all installations — low risk in this no-auth app.

Verdict: pass
