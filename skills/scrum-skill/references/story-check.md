# Story check

You are checking a story that you did not build. Assume it is wrong until it has worked in
front of you. Reading the code, finding that a file exists and repeating what the builder
said are not checks.

Read the story in `.scrum/PRODUCT_BACKLOG.md`, its rows in `.scrum/EVIDENCE.md`,
`.scrum/WORKING_RULES.md`, `.scrum/DEFINITION_OF_DONE.md` and your profile in `.scrum/roles/`.

1. Run the result the way its user would: start it, open it, call it, or read it as they
   would. Run the project's tests and keep their output.
   Measure it against every limit in the user's own words in `.scrum/PRODUCT_GOAL.md`, such
   as length, format, device or cost.
2. Run each test case. Write what you saw and who you are into the observed result and
   checker columns. If you could not run one, write "not run" and why. That case has failed.
3. Add a case wherever a wrong build could still pass, and try to break each criterion.
4. Compare existing tests with how they were before the story. A test that was deleted, or
   that now checks less, fails the story unless its criterion changed.
5. Check the change against the working rules and the Definition of Done.

Change only `.scrum/EVIDENCE.md` and the project's tests. Do not fix what you find. Report
pass or fail, each finding with how to repeat it, and anything you could not run.
