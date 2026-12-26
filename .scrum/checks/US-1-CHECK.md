# US-1 check

Checked by: Claude Sonnet 4.6, at git HEAD (2026-12-26).
Server started with `python app.py` on port 5000. Each test run against a fresh SQLite `library.db`.

| Case | What I did | Observed result | Proof | Works? |
| --- | --- | --- | --- | --- |
| US-1.3 | Started server with empty DB, loaded the home page via `curl http://localhost:5000/` | Page shows "No tools in the library yet"; no `tool-card` elements in the HTML | evidence/US-1.3-empty-library.html | yes |
| US-1.1 | Added one tool named "Ladder" via POST to `/manage/add`, loaded the home page | Exactly one tool card: name "Ladder", badge `badge-available` with text "Available", one "Borrow" button (id `borrow-btn-1`); no other tool cards | evidence/US-1.1-available-tool.html | yes |
| US-1.2 | Added tool "Drill", borrowed it as "Bob" via POST to `/borrow/2`, loaded the home page | "Drill" card shows badge `badge-on-loan` / "On loan", borrower "Bob", due date "Sat 9 Jan"; no "Borrow" button in the HTML (only JS function names `showBorrow`/`hideBorrow`) | evidence/US-1.2-on-loan.html | yes |
| US-1.4 | Cannot be run without a browser — no browser available in this environment | not run — no browser | — | no |
| US-1.5 | With "Drill" on loan to "Bob", sent SIGTERM to Flask, restarted with `python app.py`, loaded the home page | "Drill" still shows "On loan", borrower "Bob", due date "Sat 9 Jan" — identical to before restart | evidence/US-1.5-after-restart.html | yes |
| US-1.6 | Inserted tool "Saw" with status "Being repaired" directly into `library.db` via Python `sqlite3`, loaded the home page | "Saw" card shows badge `badge-being-repaired` / "Being repaired"; no "Borrow" button in the HTML | evidence/US-1.6-being-repaired.html | yes |

Findings, with how to repeat each:

1. **US-1.4 not verifiable without a browser.** The CSS sets `body { min-width: 320px; }` and `.btn { min-height: 44px; }`, and the layout uses `flex-wrap` throughout, which is consistent with the requirement. However, actual scrollbar presence and rendered button pixel height cannot be confirmed with `curl` alone. To repeat: load the page in a browser at 320 px viewport width and measure.

No functional defects were found in the criteria that could be tested (AC1, AC2, AC3, AC4, AC6).

Verdict: change needed — US-1.4 could not be run (no browser); that case is failed per the check protocol. All other cases pass.
