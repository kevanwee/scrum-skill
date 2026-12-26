# US-4 check

Checked by: checker agent, at revision HEAD (2026-12-26)

Test data was inserted directly into library.db before each run, then the original database was restored from backup afterwards. Today's date is 2026-12-26.

| Case | What I did | Observed result | Proof | Works? |
| --- | --- | --- | --- | --- |
| US-4.1 | Inserted Drill (Maria, due 2026-12-15) and Hammer (Ben, due 2026-12-24) as active loans. Loaded /overdue at 1280px. | Drill appears first (Tue 15 Dec, 11 days overdue), Hammer appears (Thu 24 Dec, 2 days overdue). Both rows show tool name, borrower name, due date and days overdue. | evidence/US-4.1-overdue-recheck.png | yes |
| US-4.2 | Ladder on active loan due 2027-01-09. Loaded /overdue. | Ladder does not appear in the list. | evidence/US-4.2-no-ladder.png | yes |
| US-4.3 | Removed all active overdue loans from DB. Loaded /overdue. | Page shows "No overdue loans — everything is back on time!" — the acceptance criterion requires "No overdue loans — great!" | evidence/US-4.3-empty-overdue.png | no |
| US-4.4 | Saw on loan with due_date 2026-12-20 and returned_date 2026-12-23 in DB. Loaded /overdue. | Saw does not appear in the overdue list. | evidence/US-4.1-overdue-recheck.png (Saw absent) | yes |
| US-4.5 | Chisel on active loan due 2026-12-26 (today). Loaded /overdue. | Chisel does not appear in the list. | evidence/US-4.1-overdue-recheck.png (Chisel absent) | yes |
| US-4.6 | Spade on active loan due 2026-12-25 (yesterday). Loaded /overdue. | Spade appears with "1 day overdue" (singular). | evidence/US-4.1-overdue-recheck.png | yes |
| US-4.7 | Wrench on active loan due 2026-12-19. Loaded /overdue. Confirmed code uses date.today() in the route handler (app.py line 152). | Wrench shows 7 days overdue. Code calculates (today - due).days at request time, not at server start. | evidence/US-4.1-overdue-recheck.png | yes |
| US-4.8 | Loaded /overdue in a 320px wide viewport with active overdue loans. | Page renders without visible overflow in the visible-text output. No interactive elements on this page (read-only list). | evidence/US-4.8-overdue-320px.png | yes |
| US-4.9 | Loaded the home page and read the navigation. | "Overdue" link is present in the home page nav and navigates to /overdue. | evidence/US-4.1-home-nav.png | yes |

Findings, with how to repeat each:

1. Wrong empty-state message (criterion 4). To repeat: set up a database with no loans whose due_date is before today and no unreturned past-due loans. Load /overdue. The page shows "No overdue loans — everything is back on time!" The acceptance criterion and test case US-4.3 require "No overdue loans — great!" The fix is in templates/overdue.html line 35: change the text to "No overdue loans — great!"

Verdict: change needed
