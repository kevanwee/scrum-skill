# US-2 check

Checked by: Claude Sonnet 4.6, at revision: (no commits yet — initial build)

| Case | What I did | Observed result | Proof | Works? |
| --- | --- | --- | --- | --- |
| US-2.1 | Added Hammer as Available. Loaded home page. Clicked "Borrow". Form showed one name field and "Confirm"/"Cancel" buttons. Filled name "Alice". Clicked "Confirm". | Hammer status changed to "On loan", borrower "Alice", due date "Sat 9 Jan". No "Borrow" button shown. | evidence/US-2.1-check2-borrow-form.png, evidence/US-2.1-check2-after-borrow.png | yes |
| US-2.2 | Hammer Available. Clicked "Borrow". Left name empty. Clicked "Confirm". | Shows "Please enter your name". Hammer remains "Available". Borrow form still visible. | evidence/US-2.2-check2-empty-name.png | yes |
| US-2.3 | Hammer Available. Clicked "Borrow". Entered "A" (1 char). Clicked "Confirm". | Borrow succeeded. Hammer shows "On loan" with borrower "A", due "Sat 9 Jan". | evidence/US-2.3-check2-single-char.png | yes |
| US-2.4 | Hammer Available. Clicked "Borrow". Entered exactly 100 × "x". Clicked "Confirm". Verified DB stored 100 chars. | Borrow succeeded. Hammer shows "On loan" with the 100-character name. DB confirmed length = 100. | evidence/US-2.4-check2-100-char.png | yes |
| US-2.5 | Hammer Available. Clicked "Borrow". Entered 101 × "x". Clicked "Confirm". | Shows "Name must be 100 characters or fewer". Hammer remains "Available". No loan created. | evidence/US-2.5-check2-101-char.png | yes |
| US-2.6 | Borrowed Hammer as "Alice". Stopped server. Restarted with `python app.py`. Loaded home page. | Hammer still shows "On loan", borrower "Alice", due "Sat 9 Jan". Borrow record not lost. | evidence/US-2.6-check2-before-restart.png, evidence/US-2.6-check2-after-restart.png | yes |
| US-2.7 | Hammer Available. Clicked "Borrow". Entered three spaces as name. Clicked "Confirm". | Shows "Please enter your name". Hammer remains "Available". No loan created. | evidence/US-2.7-check2-spaces-name.png | yes |
| US-2.8 | Hammer Available. Person A (Bob) posted borrow via curl. Immediately Person B (Charlie) posted borrow for same tool. Followed Charlie's redirect to home page. Verified DB for active loan count. | Charlie's page shows "Someone just borrowed this tool — please choose another." Hammer shows "On loan" with no "Borrow" button. Exactly 1 active loan exists (Bob's). | evidence/US-2.6-check2-concurrent-borrow.png, evidence/US-2.6-check2-concurrent-flash.html | yes |

Findings, with how to repeat each:
- None. All criteria passed.

Verdict: pass
