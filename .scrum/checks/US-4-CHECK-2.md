# US-4 check

Checked by: Claude Sonnet 4.6, at revision of 2026-12-26.

Test setup: a fresh SQLite database was written with tools and loans matching each test case's
preconditions. The Flask server was started with `python app.py` and all browser steps were
run with `.scrum/browse.py`. Each screenshot is in `evidence/`.

| Case | What I did | Observed result | Proof | Works? |
| --- | --- | --- | --- | --- |
| US-4.1 | Created a database with exactly two active loans: Drill/Maria/due 2026-12-15 and Hammer/Ben/due 2026-12-24. Loaded /overdue and checked for each field. | Drill appears first with "11 days overdue", Hammer second with "2 days overdue". Only those two rows. All fields (tool name, borrower, due date string, days) are correct. | evidence/US-4.1-exact-two-loans.png | yes |
| US-4.2 | Database includes Ladder on active loan due 2027-01-09 (future). Loaded /overdue. | "Ladder" and "Carol" do not appear anywhere on the page. | evidence/US-4.2-ladder-future-not-shown.png | yes |
| US-4.3 | Database with only a future loan (Saw, due 2027-01-09). Loaded /overdue. | Page shows "No overdue loans — great!" and no loan rows. | evidence/US-4.3-no-overdue.png | yes |
| US-4.4 | Database includes Saw with due_date 2026-12-20 and returned_date 2026-12-23. Loaded /overdue. | "Saw" does not appear in the overdue list. | evidence/US-4.4-saw-returned-not-shown.png | yes |
| US-4.5 | Database includes Chisel on active loan due 2026-12-26 (today). Loaded /overdue. | "Chisel" and "Eve" do not appear in the list. | evidence/US-4.5-chisel-due-today-not-shown.png | yes |
| US-4.6 | Database includes Spade on active loan due 2026-12-25 (yesterday). Loaded /overdue. | Spade appears with "1 day overdue" (singular). | evidence/US-4.6-spade-1-day.png | yes |
| US-4.7 | Database includes Wrench on active loan due 2026-12-19. Loaded /overdue. | Wrench appears with "7 days overdue". Confirmed `date.today()` is called at request time in app.py (line 152), not at startup. | evidence/US-4.7-wrench-7-days.png | yes |
| US-4.8 | Loaded /overdue at --width 320. Checked page content. | No horizontal scrollbar (body has `min-width: 320px`; all containers use `width: 100%`). Nav links have `min-height: 44px` via CSS. No other interactive elements on the page. | evidence/US-4.8-overdue-320px.png | yes |
| US-4.9 | Loaded the home page. | "Overdue" nav link is visible in the header. Clicking it navigates to /overdue (confirmed by opened page title "Overdue Loans"). | evidence/US-4.9-home-overdue-nav.png | yes |
| US-4.10 | Database includes Spade due 2026-12-25 (1 day overdue). Loaded /overdue. | Displays "1 day overdue" (singular), not "1 days overdue". Template uses `{{ loan.days_overdue }} day{{ 's' if loan.days_overdue != 1 else '' }} overdue`. | evidence/US-4.6-spade-1-day.png | yes |

Findings, with how to repeat each:
None. All acceptance criteria pass.

Working rules / Definition of Done:
- Server starts with `python app.py` ✓
- Data stored in SQLite (`library.db`) ✓
- Overdue page reachable from home page nav ✓
- Responsive at 320 px wide, no sideways scroll ✓
- Interactive elements (nav links) ≥ 44 px tall ✓
- Error states use readable English (no raw HTTP codes) ✓
- No destructive actions on this page ✓
- `days_overdue` computed at request time (`date.today()` inside the route handler) ✓

Verdict: pass
