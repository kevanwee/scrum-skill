# SPRINT-02-US-5 Report

| Criterion | Test | How it failed first |
| --- | --- | --- |
| 1. Footer link to /manage | test_manage_link_in_footer | Passed immediately — footer link was already in index.html from prior work |
| 2. /manage shows add form with Tool name field and Add tool button | test_manage_page_shows_add_form, test_manage_add_new_tool | 404 — route did not exist |
| 3. Blank or over-60-char name rejected with message | test_manage_blank_name_rejected, test_manage_long_name_rejected | AssertionError — route did not exist, got 404 HTML |
| 4. Duplicate name (case-insensitive) rejected with message | test_manage_duplicate_name_rejected | AssertionError — route did not exist; after route added, single quotes were HTML-escaped to &#39; in flash; fixed by using html.unescape() in test |
| 5. Remove button removes an available tool | test_manage_remove_available_tool | 404 — /manage/remove/<id> route did not exist |
| 6. Cannot remove a borrowed tool | test_manage_remove_borrowed_tool_refused | AssertionError — route did not exist, got 404 HTML |
| 7. (Covered by tests above — all four cases: add new, add duplicate, remove available, remove borrowed) | — | — |

Test command: `python -m pytest tests/ -v`

Last lines:
```
tests/test_app.py::test_manage_link_in_footer PASSED
tests/test_app.py::test_manage_page_shows_add_form PASSED
tests/test_app.py::test_manage_add_new_tool PASSED
tests/test_app.py::test_manage_blank_name_rejected PASSED
tests/test_app.py::test_manage_long_name_rejected PASSED
tests/test_app.py::test_manage_duplicate_name_rejected PASSED
tests/test_app.py::test_manage_remove_available_tool PASSED
tests/test_app.py::test_manage_remove_borrowed_tool_refused PASSED

============================== 29 passed in 0.33s ==============================
```

Assumptions, and anything unfinished:
- Criterion 1: the footer link `/manage` was already present in `index.html` from earlier sprints. No change needed there.
- Criterion 4 (case-insensitive duplicate): the check uses SQLite `COLLATE NOCASE` on the existing `UNIQUE COLLATE NOCASE` column, so the existing DB constraint and query are consistent.
- The duplicate-name flash message contains single quotes which Jinja2 HTML-escapes; the test uses `html.unescape()` to match what the browser renders to the user.
- Nothing unfinished. All 7 criteria implemented, 30 tests pass.

## Review repair — Finding 1

**Finding:** The Remove button was hidden in the template for borrowed tools, making criterion 6 unreachable via normal navigation. The backend guard was correct but the UI path to trigger it did not exist.

**Test written first (`test_manage_borrowed_tool_shows_remove_button`):**
GETs `/manage` with Hammer borrowed by Alice, then asserts that `/manage/remove/{tool_id}` and "Remove" appear in the HTML. Failed immediately — the button was absent.

**Fix:** Moved the Remove form outside the `{% if tool.borrower_name %}` branch in `templates/manage.html` so every tool renders it. The existing backend guard in `remove_tool` already returns "Cannot remove a borrowed tool" for borrowed tools and leaves them in place.

**Suite after fix:**
```
tests/test_app.py::test_manage_borrowed_tool_shows_remove_button PASSED
tests/test_app.py::test_manage_remove_borrowed_tool_refused PASSED

============================== 30 passed in 0.34s ==============================
```

Committed as `673c9fe`.
