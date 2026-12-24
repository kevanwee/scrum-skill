# Shared Definition of Done

State: active.

A story is Done when all of these are true:

- Every acceptance criterion is met.
- Its test cases were written before the build and pass, including negative and boundary cases.
- Someone other than its builder checked it.
- It works together with everything already Done, and earlier Sprints' test cases still pass.
- It follows WORKING_RULES.md.
- The project's own checks pass: the app starts with `python app.py` from the project root, all pages load without errors in a browser.
- No client personal details (name, contact) are accessible without the coordinator passcode.
- For client-facing pages (home, booking form, confirmation): every interactive element has a touch target of at least 44 × 44 px and the page has no sideways scrolling at 320 px wide.
- For coordinator pages: every interactive element has a touch target of at least 44 × 44 px and the page has no sideways scrolling at 768 px wide.
- Made-up seed data only — no real people's data anywhere in the codebase.
- Evidence is recorded in EVIDENCE.md, including any check that could not run.
