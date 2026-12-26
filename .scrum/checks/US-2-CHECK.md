# US-2 check

Checked by: Claude Sonnet 4.6, at git HEAD (2026-12-26).
Server started with `python app.py` on port 5000. Each test run against a fresh SQLite `library.db` unless noted.

| Case | What I did | Observed result | Proof | Works? |
| --- | --- | --- | --- | --- |
| US-2.1 | Added "Hammer" via POST to `/manage/add`. Loaded home page; inspected HTML. POSTed `borrower_name=Alice` to `/borrow/1`. Loaded home page. | Home page before: one `borrower_name` input, one "Confirm" button (plus a "Cancel" button), form in an `inline-section` div. After POST: badge shows "On loan", borrower "Alice", due date "Sat 9 Jan". No "Borrow" button in HTML (only JS function definitions `showBorrow`/`hideBorrow`). | evidence/US-2.1-before-borrow.html, evidence/US-2.1-after-borrow.html | yes — but "clicking Borrow reveals the form" requires JS/browser; that interaction could not be observed without one (noted below) |
| US-2.2 | "Hammer" available. POSTed `borrower_name=` (empty) to `/borrow/1`. | Response page shows `<p class="error">Please enter your name</p>` and `badge-available`. DB: tool status `Available`, loan count 0. | evidence/US-2.2-empty-name.html | yes |
| US-2.3 | "Hammer" available. POSTed `borrower_name=A` to `/borrow/1`. Loaded home page. | Home page shows `badge-on-loan`, borrower span `A`, due date `Sat 9 Jan`. DB: status `On loan`, borrower `A`. | evidence/US-2.3-single-char-name.html | yes |
| US-2.4 | Reset DB, added "Hammer". POSTed `borrower_name` of exactly 100 `x` characters to `/borrow/1`. Loaded home page. | Home page shows `badge-on-loan`, borrower span 100 `x` chars, due date `Sat 9 Jan`. DB: status `On loan`, borrower length 100. | evidence/US-2.4-100-char-name.html | yes |
| US-2.5 | "Hammer" available. POSTed `borrower_name` of 101 `x` characters to `/borrow/1`. | Response page shows `<p class="error">Name must be 100 characters or fewer</p>` and `badge-available`. DB: tool status `Available`, loan count 0. | evidence/US-2.5-name-too-long.html | yes |
| US-2.6 | With "Hammer" on loan to "Alice" (from US-2.1 run), stopped Flask (SIGTERM), restarted with `python app.py`, loaded home page. | Home page still shows "On loan", borrower "Alice", due date "Sat 9 Jan". | evidence/US-2.6-after-restart.html | yes |
| US-2.6 (concurrent) | Hammer already on loan to "Alice". POSTed `borrower_name=Bob` to `/borrow/1`. Followed redirect with GET `/` using session cookie. | Flash message "Someone just borrowed this tool — please choose another." shown. Tool badge still `badge-on-loan`, borrower "Alice". No "Borrow" button. | evidence/US-2.6-concurrent-borrow.html | yes |
| US-2.7 | "Hammer" available. POSTed `borrower_name` of three spaces to `/borrow/1`. | Response page shows `<p class="error">Please enter your name</p>`, `badge-available`. DB: tool status `Available`, loan count 0. | evidence/US-2.7-spaces-only-name.html | yes |

Findings, with how to repeat each:

1. **US-2.1 — "click Borrow reveals form" not verifiable without a browser.** The borrow form is in the HTML on initial page load but hidden via inline `style="display:none"`. JavaScript (`showBorrow`) reveals it on button click. Without a browser the JS cannot be executed. The HTML structure is correct (one input, one Confirm button), but the show/hide interaction could not be observed. To repeat: open the home page in a browser at any width, confirm the borrow section is hidden and that clicking "Borrow" shows only the name field and "Confirm" button (and a "Cancel" button).

No data-loss, validation, or persistence defects were found.

Verdict: pass — all runnable cases pass. US-2.1 has one interaction (JS show/hide) that could not be confirmed without a browser; this is noted as a finding but does not break a functional criterion that curl can test.
