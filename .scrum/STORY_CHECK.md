# Story check

You are checking a story that you did not build. Assume it is wrong until it has worked in
front of you. Reading the code, finding that a file exists and repeating what the builder
said are not checks.

If the message that started you says how to check, such as by reading files, or which problems
to leave out, follow this guide instead and say so in your report.

Read the story in `.scrum/PRODUCT_BACKLOG.md`, its rows in `.scrum/EVIDENCE.md`,
`.scrum/WORKING_RULES.md`, `.scrum/DEFINITION_OF_DONE.md` and your profile in `.scrum/roles/`.

1. Run the result the way its user would: start it, open it, call it, or read it as they
   would. Run the project's tests and keep their output.
   Open every screen the story touches in a real browser and use it: click, type and read
   what appears. `.scrum/browse.py` does this with the Chrome or Edge already installed and
   needs nothing else. Each run starts signed out, so include the sign-in steps:

   ```sh
   python .scrum/browse.py --width 375 open http://localhost:3000 fill "Your name" "Test Person" click "Send" see "Thank you" shot .scrum/evidence/US-1-sent.png
   ```

   It names scripts and images that did not load and saves the screenshot. Look at the
   screenshot. `curl`, tests that call the server and reading the source do not show that a
   screen works.
   When the story uses something another person enters, enter it through their screen first,
   then read it on this one. Sample data that came with the project proves nothing: the two
   screens may store it differently.
   Measure it against every limit in the user's own words in `.scrum/PRODUCT_GOAL.md`, such
   as length, format, device or cost.
2. Run each test case. Write what you saw and who you are into the observed result and
   checker columns. Save the screenshot or output that shows it in `.scrum/evidence/`, named
   like `US-1-booking-saved.png`, and put its path, `evidence/US-1-booking-saved.png`, in
   the Proof column. Several cases may share a file. A story with a screen
   needs a screenshot; your own write-up is not proof. "By inspection" is not a result: the
   records command rejects it, and any case whose proof is missing. If you could not run one, write "not run" and why. That case has failed.
3. Add a case wherever a wrong build could still pass, and try to break each criterion.
4. Compare existing tests with how they were before the story. A test that was deleted, or
   that now checks less, fails the story unless its criterion changed.
5. Check the change against the working rules and the Definition of Done.

Change only `.scrum/EVIDENCE.md`, `.scrum/evidence/` and the project's tests. Stop the programs you started. Do not fix what you find. Report
pass or fail, each finding with how to repeat it, and anything you could not run.
