# Review US-5 (repair check)

| No. | Finding | Gone? File and line | Must fix? |
| --- | --- | --- | --- |
| 1 | Borrowed tools had no Remove button in the template, making criterion 6 unreachable via normal navigation | Yes — `templates/manage.html` line 23: form moved outside the `{% if tool.borrower_name %}` block; `tests/test_app.py` `test_manage_borrowed_tool_shows_remove_button` GETs /manage and asserts the Remove form URL and button text appear for a borrowed tool | Yes |

Verdict: pass
