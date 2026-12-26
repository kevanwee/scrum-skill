# US-6 check

Checked by: Claude Sonnet 4.6, at revision: no git history (checked 2026-12-26)

| Case | What I did | Observed result | Proof | Works? |
| --- | --- | --- | --- | --- |
| US-6.1 | Loaded manage page. Clicked `#remove-btn-4` (Ladder, Available). Checked for "Remove Ladder?" in page text. | Inline section appeared with "Remove Ladder?" and buttons "Yes, remove it" and "Cancel". No browser dialog. | evidence/US-6-check2-US6.1-inline-confirm.png | yes |
| US-6.2 | Loaded manage page. Clicked `#remove-btn-10` (Bob's Hammer, Available). Checked for "Remove Bob's Hammer?". | Inline confirmation showed "Remove Bob's Hammer?" with apostrophe rendered correctly. No JS error. browse.py succeeded. | evidence/US-6-check2-US6.2-apostrophe-confirm.png | yes |
| US-6.3 | Loaded manage page. Clicked `#remove-btn-4` (Ladder). Clicked "Cancel". Checked "Remove Ladder?" was no longer visible. | Confirmation section hidden after Cancel. Ladder remained in the list with its Remove button visible. `unseen` check passed. | evidence/US-6-check2-US6.3-cancel-hides.png | yes |
| US-6.4 | Loaded manage page. Clicked `#remove-btn-6` (Drill, Available). Clicked "Yes, remove it". Checked "Drill" was no longer visible. | Drill removed from the manage page. `unseen Drill` check passed. | evidence/US-6-check2-US6.4-removed.png | yes |
| US-6.4b | Added tool US6TestTool (ID 12) via POST. Borrowed it via POST /borrow/12. Then POSTed to /manage/remove/12. | Response was 200 with the manage page containing "Cannot remove — currently on loan". US6TestTool remained in the catalogue. | evidence/US-6-check2-US6.4b-on-loan-error.html | yes |
| US-6.5 | Loaded manage page. Clicked "Edit" on the first tool (80-char tool, ID 3). Observed both add form and edit form visible. | Add form has `aria-label="Add a tool"` (also wrapped in section with `<h2>Add a tool</h2>`). Edit form has `aria-label="Edit [tool name]"`. Both forms have distinct labels. | evidence/US-6-check2-US6.5-both-forms.png | yes |
| US-6.6 | Added tool named `<script>alert(1)</script>` (ID 13) via POST. Loaded manage page. Clicked `#remove-btn-13`. | Confirmation showed "Remove <script>alert(1)</script>?" as literal escaped text. No script executed. No JS error. | evidence/US-6-check2-US6.6-xss-name-confirm.png | yes |

Findings, with how to repeat each:

None. All criteria passed.

Note: The race-condition test (US-6.4b) was reproduced by borrowing the tool via the Python API after the manage page would have shown the Remove button, then directly POSTing the remove form. The server correctly checks the tool's current status at request time and returns the error.

The special-character tool test (US-6.6) used `<script>alert(1)</script>` as the tool name. Jinja2 auto-escaping in the `{{ tool.name }}` template expression rendered it as literal text. The `showRemove(id)` JS function uses only the numeric tool ID, not the name, so there was no injection vector in the onclick handler.

Both forms visible simultaneously (US-6.5): the add form has `aria-label="Add a tool"` on the `<form>` element and is in a `<section>` with `<h2>Add a tool</h2>`; the edit form has `aria-label="Edit [tool name]"`. These are distinct and readable by screen readers/keyboard users.

Verdict: pass
