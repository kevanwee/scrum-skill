# Review: SPRINT-01 US-3 / US-4

| No. | File and line | What is wrong, and when a person meets it | Must fix? |
| --- | --- | --- | --- |

**US-3:** All five criteria met. The return route (app.py:76–84) clears `borrower_name` and `borrowed_at` unconditionally and redirects — any neighbour can return any tool, and returning an already-available tool is a harmless no-op. Tests cover successful return (cr.1,2) and returning an available tool (cr.3,4). Criterion 5 test coverage present for both required cases.

**US-4:** All five criteria met. The overdue threshold (`days > 7`) correctly places the boundary at 8+ days. The overdue section renders at the top of the page, is absent when the list is empty, and each overdue tool carries an `(overdue)` badge in the catalogue. Singular/plural "day"/"days" is handled. Tests cover the 8-days-overdue case (cr.1,2,5), the today-not-overdue case (cr.3,5), the absent-section case (cr.3), and the badge case (cr.4).

Verdict: pass
