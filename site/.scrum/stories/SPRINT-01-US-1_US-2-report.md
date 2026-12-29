# SPRINT-01 US-1 / US-2 build report

| Criterion | Test | How it failed first |
| --- | --- | --- |
| US-1-1 home lists tools with status | test_home_lists_tools_with_status | ModuleNotFoundError: No module named 'app' |
| US-1-2 available shows Borrow button | test_home_available_tool_shows_borrow_button | ModuleNotFoundError: No module named 'app' |
| US-1-2 borrowed shows Return button | test_home_borrowed_tool_shows_return_button | ModuleNotFoundError: No module named 'app' |
| US-1-3 empty catalogue message | test_home_empty_catalogue | ModuleNotFoundError: No module named 'app' |
| US-1-4 page title | test_home_page_title | ModuleNotFoundError: No module named 'app' |
| US-1-5 seed tools present | test_home_seed_tools_all_present | ModuleNotFoundError: No module named 'app' |
| US-1-6 data persists | test_data_persists_across_connections | ModuleNotFoundError: No module named 'app' |
| US-1-7 requirements.txt with flask and pytest | test_requirements_txt_exists_with_dependencies | AssertionError: requirements.txt not found |
| US-2-1 borrow page shows name form | test_borrow_page_shows_name_form | ModuleNotFoundError: No module named 'app' |
| US-2-2 successful borrow marks tool and redirects | test_borrow_success_marks_tool_and_redirects | ModuleNotFoundError: No module named 'app' |
| US-2-3 empty name rejected | test_borrow_empty_name_rejected | ModuleNotFoundError: No module named 'app' |
| US-2-3 over-length name rejected | test_borrow_long_name_rejected | ModuleNotFoundError: No module named 'app' |
| US-2-4 already-borrowed tool shows message | test_borrow_already_borrowed_tool | ModuleNotFoundError: No module named 'app' |
| US-2-5 Return button shown after borrow | test_borrow_success_shows_return_button | ModuleNotFoundError: No module named 'app' |

Test command: `python -m pytest tests/ -v`

Last lines:
```
tests/test_app.py::test_borrow_already_borrowed_tool PASSED              [ 92%]
tests/test_app.py::test_borrow_success_shows_return_button PASSED        [100%]

============================== 14 passed in 0.17s ==============================
```

Assumptions:
- The `/manage` footer link uses a plain href (`/manage`) rather than `url_for('manage')` because that route is built in a later story (US-5). The link is present but inert until then.
- Seed tools are only inserted when the database has zero tools, so running the app a second time does not duplicate them.
- The configurable clock (`app.config["TODAY_FN"]`) is a zero-argument callable defaulting to `date.today`; tests override it with a fixed lambda to get deterministic "Borrowed by … since …" strings.
- Concurrent-borrow protection uses a conditional SQL UPDATE (`WHERE id=? AND borrower_name IS NULL`); if `rowcount == 0` the first borrower's name is re-read and shown in the flash message.

Nothing unfinished in US-1 or US-2.
