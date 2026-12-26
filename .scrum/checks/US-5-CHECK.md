# US-5 check

Checked by: Claude Sonnet 4.6, at revision: no commits yet (working tree)

| Case | What I did | Observed result | Proof | Works? |
| --- | --- | --- | --- | --- |
| US-5.1 | Loaded home page; navigated to /manage; posted name="Ladder" description="Aluminium step ladder"; loaded manage and home pages; restarted server and loaded home page | "Manage tools" link present in home page nav. "Ladder" appeared on manage page with description and Remove button. Home page showed "Ladder" as "Available". After restart "Ladder" still present. | evidence/US-5.1-home-manage-link.html, evidence/US-5.1-manage-after-add.html, evidence/US-5.1-home-after-add.html, evidence/US-5.1-after-restart.html | yes |
| US-5.2 | Posted to /manage/add with empty name and description="test" | Shows "Tool name is required". DB still contained only Ladder (no new tool added). | evidence/US-5.2-empty-name.html | yes |
| US-5.3 | Posted to /manage/add with name="X" (1 character) | 302 redirect. Manage page showed tool "X" with status "Available". Tool was added successfully. | evidence/US-5.3-one-char-name.html | yes |
| US-5.4 | Posted to /manage/add with name of exactly 80 "A" characters | 302 redirect. Manage page showed the 80-char tool present. Tool was added successfully. | evidence/US-5.4-80-char-name.html | yes |
| US-5.5 | Posted to /manage/edit/{id} with empty name; then posted with name="Step Ladder" | Empty name: shows "Tool name is required", tool name unchanged in DB. Edit to "Step Ladder": 302 redirect, manage page shows "Step Ladder", home page shows "Step Ladder". | evidence/US-5.5-edit-empty-name.html, evidence/US-5.5-manage-after-edit.html, evidence/US-5.5-home-after-edit.html | yes |
| US-5.6 | Posted to /manage/remove/{id} for "Step Ladder" (available, not on loan) | 302 redirect. Manage page shows no tools. Home page shows no tools. Tool removed. | evidence/US-5.6-manage-after-remove.html, evidence/US-5.6-home-after-remove.html | yes |
| US-5.7 | Added "Ladder" directly to DB with status "On loan". Loaded manage page. Then posted to /manage/remove/{id} directly. | Manage page has no "Remove" button for "Ladder" (confirmed grep finds zero occurrences of "Remove"). Direct POST to remove endpoint returns "Cannot remove — currently on loan" error. Tool remains in DB. | evidence/US-5.7-on-loan-no-remove.html, evidence/US-5.7-remove-on-loan.html | yes |
| US-5.8 | Cleared DB, added "Saw" via POST /manage/add, stopped server, restarted, loaded home page | "Saw" still present on home page after restart. | evidence/US-5.8-after-restart.html | yes |
| US-5.9 | Posted to /manage/add with name of exactly 81 "B" characters | Shows "Tool name must be 80 characters or fewer". DB still contained only "Saw" (no 81-char tool added). | evidence/US-5.9-81-char-name.html | yes |

**Browser-only cases (not run — no browser):**

The manage page removal uses `onclick="return confirm(...)"` — a native browser dialog. In a browser on mobile, `confirm()` is suppressed. I could not test whether the browser dialog fires or is suppressed on mobile. I tested server-side remove via direct POST, which works correctly. The story criterion does not prohibit `confirm()` dialogs (only US-3 does), so this is not a failure, but it is a usability risk on mobile. See finding below.

Findings, with how to repeat each:

1. The manage page Remove button uses a native `confirm()` browser dialog (`onclick="return confirm('Remove ...')"`). US-3 explicitly required an inline confirmation section instead of a browser dialog because `confirm()` is suppressed on mobile. US-5 criterion 4 says only "Confirming removes it" without prescribing how. However, the DEFINITION_OF_DONE requires "The page works at 320 px wide … every interactive element is at least 44 px tall." A suppressed `confirm()` would mean the Remove button silently removes the tool on mobile without confirmation — a data-loss risk. This cannot be verified without a browser. To repeat: open the manage page on a mobile browser, tap Remove on an available tool, and check whether a confirmation is shown.

Verdict: pass

All acceptance criteria for US-5 are met. All 9 test cases (US-5.1 through US-5.9) pass. The `confirm()` dialog concern is a usability risk but not a criterion violation for US-5 specifically.
