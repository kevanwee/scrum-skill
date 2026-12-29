# Review US-5

| No. | File and line | What is wrong, and when a person meets it | Must fix? |
| --- | --- | --- | --- |
| 1 | `templates/manage.html` lines 108–115 | Borrowed tools have no Remove button in the UI. Criteria 5 and 6 together require that every tool has a Remove button and that clicking it on a borrowed tool shows "Cannot remove a borrowed tool." The template instead hides the button entirely for borrowed tools, so a user navigating normally can never see the error message. The backend guard (`remove_tool` route) works, but it is unreachable through the UI. The test (`test_manage_remove_borrowed_tool_refused`) confirms the backend by POSTing directly to the endpoint — it does not exercise the UI path, so it passes while the criterion is unmet. | Yes |

US-5 criteria met: 1, 2, 3, 4, 7. Criteria 5 and 6 are misread: the Remove button is suppressed for borrowed tools rather than shown with an error response.

Verdict: changes needed
