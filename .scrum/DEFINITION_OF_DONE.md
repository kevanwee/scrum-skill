# Shared Definition of Done

Tailored for: Neighbourhood Tool Library — Python Flask + SQLite, runs locally.

A story is Done when all of these are true:

- Every acceptance criterion is met.
- Its test cases were written before the build and pass, including negative and boundary cases.
- Someone other than its builder checked it.
- It works together with everything already Done, and earlier Sprints' test cases still pass.
- It follows WORKING_RULES.md.
- The server starts with `python app.py` from the project root and all pages load in a browser.
- Persistent storage: data survives a server restart (SQLite file `library.db` in the project root).
- The page works at 320 px wide with no sideways scrolling; every interactive element is at least 44 px tall.
- Error states shown to the user are readable English sentences, not raw exceptions or HTTP codes.
- All destructive actions (remove, delete) use an inline page confirmation section, not a browser `confirm()` dialog. (Added Sprint 1 retrospective.)
- README.md lists the install command (`pip install flask`) and start command (`python app.py`).
- Its checker wrote what happened in `checks/`, with proof for every test case.
- Documentation affected by the change is up to date, and explains how it works in plain words.

Source merge, stakeholder acceptance, deployment and release are separate states.
