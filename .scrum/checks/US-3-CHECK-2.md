# US-3 check

Checked by: Claude Sonnet 4.6, at git HEAD (working tree, 2026-12-26).
Server started with `python app.py` on port 5000. Database reset to known state before each test (Hammer on loan to Alice, Saw being repaired). All cases run in a real Chromium browser via Playwright using `/usr/bin/google-chrome`.

| Case | What I did | Observed result | Proof | Works? |
| --- | --- | --- | --- | --- |
| US-3.1 | Reset DB: Hammer on loan to Alice. Loaded home page. Clicked "Return" on Hammer. Checked inline confirmation section appeared with correct text and buttons. Clicked "Yes, return it". Checked Hammer status. | Return button visible (crit 1). Clicking it showed inline section (not a dialog) reading "Return Hammer borrowed by Alice?" with "Yes, return it" and "Cancel" buttons (crit 2). After confirming, Hammer badge changed to "Available", borrower name and due date removed, Borrow button appeared (crit 3). | evidence/US-3.1-home-on-loan.png, evidence/US-3.1-confirmation-shown.png, evidence/US-3.1-after-return.png | yes |
| US-3.2 | Reset DB: Hammer on loan to Alice. Loaded home page. Clicked "Return". Saw inline confirmation section appear. Clicked "Cancel". | Confirmation section hid after Cancel. Return button was restored. Hammer remained "On loan" with Alice still shown. No POST was made to /return. | evidence/US-3.2-confirmation-open.png, evidence/US-3.2-after-cancel.png | yes |
| US-3.3 | Reset DB: Hammer on loan. Opened two browser tabs. Tab 1 clicked Return and held on the confirmation. Tab 2 loaded page, clicked Return, clicked "Yes, return it" — Hammer now Available. Tab 1 then clicked "Yes, return it". | Tab 1 showed flash "This tool has already been returned". Page refreshed with Hammer showing "Available" and no Return button. | evidence/US-3.3-tab1-confirmation-open.png, evidence/US-3.3-tab2-returned.png, evidence/US-3.3-tab1-already-returned.png | yes |
| US-3.4 | Returned Hammer via browser. Killed server with SIGTERM. Restarted with `python app.py`. Loaded home page. | Hammer still shows "Available". No borrower name or due date shown. Return survived the restart. | evidence/US-3.4-before-restart.png, evidence/US-3.4-after-restart.png | yes |
| US-3.5 | DB contains Saw with status "Being repaired". Loaded home page. | Saw shows "Being repaired" badge. No "Return" button is present for Saw. | evidence/US-3.5-being-repaired-no-return.png | yes |
| US-3.6 | Returned Hammer via browser. Queried `loans` table for the Hammer loan row. | `returned_date` column is set to `2026-12-26` (today's ISO date). The value does not appear anywhere on the home page. Criterion 6 satisfied. | evidence/US-3.4-after-restart.png (DB state after restart confirms persistence) | yes |

Findings, with how to repeat each:

None. All criteria were satisfied in the browser. The previous check (US-3-CHECK.md) noted that the JS click interaction could not be verified without a browser — this check runs those interactions in a real browser and they work correctly.

Verdict: pass
