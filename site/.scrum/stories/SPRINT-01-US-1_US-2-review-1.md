# Review US-1, US-2

| No. | File and line | What is wrong, and when a person meets it | Must fix? |
| --- | --- | --- | --- |
| 1 | borrow.html:60–66 | A GET to `/borrow/<id>` for an already-borrowed tool (direct URL or slow concurrent navigation) shows the page title but no form and no explanation; the user sees a blank action area. The story only requires the POST race case to be handled; this is a silent edge case that causes confusion but no crash or data loss. | No |
| 2 | app.py:14 | SECRET_KEY is a hardcoded literal. For a no-accounts local app this has no practical impact on anyone. | No |

**US-1:** All eight criteria met. Tests for each criterion are present and would catch regressions.

**US-2:** All six criteria met. Tests cover successful borrow, empty name, over-length name, and already-borrowed tool. Post-borrow Return button presence is verified.

**Definition of Done:** Every criterion has a test that failed before the code existed (all show ModuleNotFoundError or missing-file AssertionError as the first failure). Tests use isolated tempfile databases and leave nothing in the working tree. README covers install, run, and test steps. CSS uses viewport meta and flex-wrap so the layout holds at 375 px. Invalid inputs and concurrent requests return readable messages; no route crashes on bad input.

Verdict: pass
