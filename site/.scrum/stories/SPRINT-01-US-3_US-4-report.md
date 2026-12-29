# SPRINT-01 US-3 / US-4 Build Report

| Criterion | Test | How it failed first |
| --- | --- | --- |
| US-3 cr.1,2: return marks tool available, redirects | `test_return_borrowed_tool_marks_available_and_redirects` | Did not fail — the `/return/<id>` route was already implemented by previous sprint work. Test confirms correct behaviour. |
| US-3 cr.3,4: returning available tool does nothing harmful | `test_return_already_available_tool_does_nothing_harmful` | Did not fail — same pre-existing route handles this idempotently. |
| US-4 cr.1,2,5: tool borrowed 8 days ago appears in overdue section with 1 day overdue | `test_overdue_tool_appears_in_overdue_section` | AssertionError: "Overdue" not in page — no overdue section existed in index.html |
| US-4 cr.2: overdue section shows borrower name and days overdue (3 days) | `test_overdue_section_shows_borrower_and_days` | AssertionError: "3 days overdue" not in page |
| US-4 cr.3,5: tool borrowed today does not appear in overdue section | `test_tool_borrowed_today_not_overdue` | Passed before implementation (absence test; nothing overdue was shown) |
| US-4 cr.3: overdue section absent when nothing overdue | `test_overdue_section_absent_when_nothing_overdue` | Passed before implementation (section simply did not exist yet) |
| US-4 cr.4: overdue tool has (overdue) badge in catalogue | `test_overdue_badge_in_catalogue` | AssertionError: "(overdue)" not in page |

Test command: `python -m pytest tests/ -v`

Last lines:
```
tests/test_app.py::test_overdue_badge_in_catalogue PASSED                [100%]

============================== 21 passed in 0.24s ==============================
```

Assumptions, and anything unfinished:

- US-3 return route was already present from prior sprint work (US-1/US-2 builder included it). Tests confirm the behaviour satisfies all US-3 criteria.
- "Days overdue" is calculated as `(today - borrowed_at).days - 7`. A tool borrowed exactly 7 days ago has 0 days overdue and is not shown; at 8 days it shows "1 day overdue". The singular/plural "day"/"days" is handled in the template.
- The overdue section uses an em-dash (—) separator matching the story example format.
- Each overdue tool's `<li>` in the main catalogue gets class `overdue` (instead of `borrowed`) so CSS can style it distinctly.
- Phone-width (375 px) screenshot confirmed the overdue section and badge render correctly without clipping.
- Live `library.db` was returned to its pre-screenshot state (all tools available) before commit.
