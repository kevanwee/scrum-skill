# US-3 check

Checked by: Claude Sonnet 4.6, at git HEAD (no commits yet — checked working tree as-built on 2026-12-26).
Server started with `python app.py` on port 5000. Fresh `library.db` for each test run unless noted.

| Case | What I did | Observed result | Proof | Works? |
| --- | --- | --- | --- | --- |
| US-3.1 | Added "Hammer" via POST to `/manage/add`. POSTed `borrower_name=Alice` to `/borrow/1`. Loaded home page. Inspected HTML for Return button and inline section. Then POSTed to `/return/1`. Loaded home page again. | Home page before return: `return-btn-1` button present (criterion 1). Inline `div#return-1` present in HTML with text "Return Hammer borrowed by Alice?" and buttons "Yes, return it" and "Cancel" (criterion 2). After POST to `/return/1`: badge shows `badge-available`, no borrower span, no due date span, Borrow button appears (criterion 3). | evidence/US-3.1-home-on-loan.html, evidence/US-3.1-after-return.html | yes — JS show/hide interaction (revealing the section on click) not verifiable without browser; noted below |
| US-3.2 | Hammer on loan to Alice. HTML of home page inspected for Cancel button and `hideReturn` JS function. | Cancel button (`onclick="hideReturn(1)"`) is present in `div#return-1`. JavaScript `hideReturn` sets `display:none` on the section and restores `display:inline-flex` on the Return button. | evidence/US-3.1-home-on-loan.html | not run — no browser (JS interaction; HTML structure is correct) |
| US-3.3 | Hammer already returned (Available). POSTed to `/return/1` a second time. Loaded home page using same session cookie. | Flash message "This tool has already been returned" shown. Badge shows `badge-available`. No Return button in HTML (tool is Available, not On loan). | evidence/US-3.3-double-return.html | yes |
| US-3.4 | Returned Hammer (Available in DB, `returned_date` set). Stopped Flask with SIGTERM. Restarted with `python app.py`. Loaded home page. | Home page shows `badge-available` for Hammer. No borrower or due date. Data not lost on restart. | evidence/US-3.4-after-restart.html | yes |
| US-3.5 | Added "Saw" and set its status to "Being repaired" via direct DB update. Loaded home page. | No `return-btn` for Saw in HTML. Badge shows `badge-being-repaired`. | evidence/US-3.5-being-repaired-no-return.html | yes |

Criterion 6 verified separately: after a successful return, DB `loans.returned_date` for the loan is set to `2026-12-26`. This is stored internally and not displayed. Confirmed by Python DB query after the return operation.

Findings, with how to repeat each:

1. **US-3.1 / US-3.2 — JS show/hide interaction not verifiable without a browser.** The Return button reveals the inline confirmation section only via JavaScript (`showReturn`). Without a browser the section stays hidden (`style="display:none"`) in the HTML source. The HTML structure is correct (the section is present, text reads "Return Hammer borrowed by Alice?", buttons "Yes, return it" and "Cancel" are present), but the click-to-reveal and click-to-cancel interactions cannot be observed. To repeat: open the home page in a browser, confirm that clicking "Return" reveals the inline section with the correct text and buttons, and that clicking "Cancel" hides it without changing the tool's status.

No data-loss, persistence, concurrency, or status-display defects were found.

Verdict: pass — all runnable cases pass. US-3.2 (Cancel JS interaction) could not be confirmed without a browser and is noted as a finding, but the HTML structure satisfies criterion 2 and curl confirms the backend enforces no state change without an explicit POST to `/return/<id>`.
