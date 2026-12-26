# US-6 check

Checked by: Claude Sonnet 4.6, at revision HEAD (2026-12-26)

| Case | What I did | Observed result | Proof | Works? |
| --- | --- | --- | --- | --- |
| US-6.1 | Loaded manage page with "Ladder" available, clicked "Remove" | Inline section appeared with "Remove Ladder?" text and "Yes, remove it" / "Cancel" buttons; no browser dialog was detected (browse.py would report "dialog accepted:" in Also seen if one fired) | evidence/US-6.1-inline-confirm.png | yes |
| US-6.2 | Loaded manage page; tool "Bob's Hammer" (ID 10) was available; clicked its Remove button via CSS selector #remove-btn-10 | Inline confirmation showed "Remove Bob's Hammer?" with apostrophe rendered correctly; no Problems section in browse.py output (no JS errors); separately tested tool "<b>Test</b>'\"" — angle brackets and quotes rendered as literal characters with no JS error | evidence/US-6.2-apostrophe-confirm.png, evidence/US-6.2-special-chars.png | yes |
| US-6.3 | On manage page, clicked #remove-btn-10 to open confirmation for "Bob's Hammer", then clicked "Cancel" | "Remove Bob's Hammer?" text became unseen; Remove button reappeared for the tool; tool remained in the list | evidence/US-6.3-cancel-hides.png | yes |
| US-6.4 | On manage page, clicked #remove-btn-8 to confirm removal of "TestLadder" (ID 8), then clicked "Yes, remove it" | Page refreshed and "TestLadder" (ID 8) no longer appeared in the list; remaining TestLadder (ID 9) still present | evidence/US-6.4-confirm-removes.png | yes |
| US-6.4b | Used Playwright to borrow tool 9 (TestLadder), then submitted POST /manage/remove/9 — simulating a borrower taking the tool after the confirmation section was shown | Response body contained "Cannot remove" and "currently on loan"; tool remained in the catalogue; manage page showed TestLadder "On loan" with no Remove button | evidence/US-6.4b-on-loan-no-remove-btn.png | yes |
| US-6.5 | Loaded manage page and clicked "Edit" on the first available tool, so both the add form (top of page) and the edit form (inline in the list) were visible simultaneously | Add form field labels: "Tool name" and "Description". Edit form field labels: "Name" and "Description". Neither form has an aria-label, aria-labelledby or fieldset/legend. Both forms have an identically worded "Description" label. A screen reader user tabbing through the page encounters two "Description" inputs with no programmatic form-level context to distinguish them. The add form's h2 "Add a tool" is a sibling element, not inside the form and not referenced via aria-labelledby, so it is not announced as the form's label by screen readers. | evidence/US-6.5-both-forms.png | no |

Findings, with how to repeat each:

**F1 — Edit form has no programmatic label (criterion 5 fails)**
Repeat: on /manage, click any "Edit" button so the edit form appears inline. Inspect the DOM. Neither `<form>` has an `aria-label` or `aria-labelledby`. The edit form has no `<fieldset>`/`<legend>`. The description field in the edit form uses the same label text "Description" as the add form at the top. A screen reader user navigating by Tab encounters two unlabelled forms, each containing a field called "Description", with no programmatic way to tell them apart. The add form's h2 "Add a tool" is not wired to the form element. Fix: add `aria-label="Add a tool"` to the add `<form>` and `aria-label="Edit tool"` (or include the tool name) to the edit `<form>`, or wrap each form in a `<fieldset>` with a `<legend>`.

No other findings — criteria 1, 2, 3 and 4 all behaved correctly in the browser.

Verdict: change needed (criterion 5 fails — both forms lack programmatic labels; identical "Description" field label in both forms is not distinguishable for keyboard/screen-reader users)
