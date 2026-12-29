# Sprint 1

Goal: Browse the tool catalogue, borrow and return any tool, and spot overdue borrows

| Story | Title | Points | State | Note |
| --- | --- | --- | --- | --- |
| US-1 | View the tool catalogue | 5 | done | `python -m pytest tests/ -v`: ============================== 14 passed in 0.17s ============================== |
| US-2 | Borrow a tool | 5 | done | `python -m pytest tests/ -v`: ============================== 14 passed in 0.17s ============================== |
| US-3 | Return a tool | 2 | done | `python -m pytest tests/ -v`: ============================== 21 passed in 0.25s ============================== |
| US-4 | See what is overdue | 3 | done | `python -m pytest tests/ -v`: ============================== 21 passed in 0.25s ============================== |

## Review

What works now, as the check showed:
All four Must stories passed the independent check with no crashes or data loss. Neighbours can browse the full seed catalogue (5 tools), borrow a tool under their name, return any tool regardless of who borrowed it, and see an "Overdue" section and badge for tools out more than 7 days. Concurrent borrows are safe (one wins, the other sees the other borrower's name). All 21 automated tests pass in an isolated temp database — `library.db` is never created by the test suite. Data persists across server restarts.

What changed in the backlog because of it:
US-5 (Manage the tool catalogue) was promoted from priority 3 to priority 8 (Must for Sprint 2). The home page already shows a "Manage tools" footer link pointing to `/manage`, but that route does not exist — any visitor who clicks it gets a 404. F1 from the check confirms this must be fixed. US-5 is the fix; its Origin now records Sprint 1 check, F1.

## Retrospective

What went well, with evidence:
The injectable `TODAY_FN` clock in `app.config` was decided early and made every overdue test precise without sleeping or mocking the system clock — all 21 tests run in well under a second. Concurrent-borrow safety was handled with a conditional SQL UPDATE (`WHERE borrower_name IS NULL`), which the check confirmed works under real concurrent requests.

What cost time or went wrong, with evidence:
The builder added the "Manage tools" footer link before US-5 was built, anticipating the future story. The check found this produced a live 404 for any visitor who clicked it (F1). The link should not have been added until the route existed.

What changed in DEFINITION_OF_DONE.md because of it, or why nothing did:
Added one line: links to routes not yet built must not appear in the delivered UI.
