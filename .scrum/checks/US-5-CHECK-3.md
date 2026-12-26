# US-5 check

Checked by: Claude Sonnet 4.6 agent (checker), at git HEAD of run2/site, 2026-12-26.

Server started with `python app.py` on port 5000 (found already running; restarted twice during test for US-5.1 and US-5.8 persistence checks). Database was cleared to a known empty state before tests, and restored from backup afterward. All browser steps ran via `.scrum/browse.py` with a real headless Chrome.

| Case | What I did | Observed result | Proof | Works? |
| --- | --- | --- | --- | --- |
| US-5.1 | Opened home page, clicked "Manage tools", confirmed link present. Added "Ladder" with description "Aluminium step ladder" via the add form. Verified "Ladder / Available" shows in manage list and on home page. Killed server and restarted; reloaded both pages. | Manage page shows "Ladder / Available / Aluminium step ladder". Home page shows "Ladder / Available / Borrow". After restart, both pages still show the tool. | evidence/US-5.1-manage-link.png, evidence/US-5.1-manage-after-add.png, evidence/US-5.1-home-after-add.png, evidence/US-5.1-after-restart.png | yes |
| US-5.2 | On manage page, clicked "Add tool" with name field empty. | Shows "Tool name is required". Ladder still present in list; no new tool added. | evidence/US-5.2-empty-name.png | yes |
| US-5.3 | On manage page, filled name with "X" (1 character), clicked "Add tool". | Tool "X" appears in list as "Available". | evidence/US-5.3-one-char.png | yes |
| US-5.4 | Filled name with 80 "A" characters, clicked "Add tool". | 80-char tool appears in list as "Available". No error shown. | evidence/US-5.4-80-char.png | yes |
| US-5.5 | On manage page, clicked "Edit" on "Ladder". Cleared name field, clicked "Save" — saw error. Filled name with "Step Ladder", clicked "Save". Loaded home page. | Empty-name save shows "Tool name is required" and saves nothing. After saving "Step Ladder", manage list shows "Step Ladder" (not "Ladder"). Home page shows "Step Ladder / Available". | evidence/US-5.5-edit-empty-name.png, evidence/US-5.5-manage-after-edit.png, evidence/US-5.5-home-after-edit.png | yes |
| US-5.6 | On manage page (showing "Step Ladder"), clicked "Remove". Confirmed inline section appeared with "Remove Step Ladder?" and "Yes, remove it" / "Cancel" buttons. Clicked "Yes, remove it". Loaded home page. | Inline confirmation section appeared (no browser dialog). After confirming, "Step Ladder" gone from manage page and home page. Home shows "No tools in the library yet". | evidence/US-5.6-confirm-section.png, evidence/US-5.6-after-remove.png, evidence/US-5.6-home-after-remove.png | yes |
| US-5.7 | Inserted "Ladder" directly into DB with status "On loan" and an active loan record. Loaded manage page. | No "Remove" button shown for "Ladder". Page shows "Ladder / On loan / Edit" only. | evidence/US-5.7-on-loan-no-remove.png | yes |
| US-5.8 | On manage page, added "Saw" (no description). Killed server, restarted it. Loaded manage page. | "Saw" appears in list before restart. After restart, "Saw" still present as "Available". | evidence/US-5.8-before-restart.png, evidence/US-5.8-after-restart.png | yes |
| US-5.9 | Filled name with 81 "B" characters, clicked "Add tool". | Shows "Tool name must be 80 characters or fewer". No new tool added. | evidence/US-5.9-81-char.png | yes |
| US-5.10 | On manage page with "Saw" available, clicked "Remove". Watched for a native browser `confirm()` dialog (browse.py reports these as "dialog accepted: ..."). | No browser dialog reported. Inline page section appeared containing "Remove Saw?" with "Yes, remove it" and "Cancel" buttons. | evidence/US-5.10-inline-confirm.png | yes |
| US-5.11 | On manage page, filled name "NewTool" and description with 201 "D" characters, clicked "Add tool". | Shows "Description must be 200 characters or fewer". No new tool "NewTool" added to list. | evidence/US-5.11-desc-too-long.png | yes |

Findings, with how to repeat each:
None. All criteria passed.

Verdict: pass
