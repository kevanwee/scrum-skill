# Story check

You are checking a story that you did not build. Assume it is wrong until it has worked in
front of you. Reading the code, finding that a file exists and repeating what the builder
said are not checks.

If the message that started you says how to check, such as by reading files, or which problems
to leave out, follow this guide instead and say so in your report. Run `.scrum/browse.py` yourself
before you write that there is no browser, even when the message says so.

Read the story in `.scrum/PRODUCT_BACKLOG.md`, its test cases in `.scrum/EVIDENCE.md`,
`.scrum/WORKING_RULES.md`, `.scrum/DEFINITION_OF_DONE.md` and your profile in `.scrum/roles/`.

1. Copy the project to a new temporary folder and work there, so that your test data never ends up
   in the user's own. Run the result the way its user would: start it, open it, call it, or read
   it as they would. Run the project's tests and keep their output.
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
2. Run every test case whose Story column names your story, also when its number begins with
   another story's, and also when only one thing was fixed since the last check.
   Save the screenshot or output that shows each one in `.scrum/evidence/`, named like
   `US-1-booking-saved.png`. Several cases may share a file if it shows them all: a picture
   taken after signing out does not show that a session ended after 8 hours. A story with a
   screen needs a screenshot. Every row names a saved file: send the output of a command to one
   with `>`, in the project's own `.scrum/evidence/` even when you ran a copy elsewhere. Your own write-up is not proof. "By inspection" is not a result.
   If you could not run a case, write "not run" and why. That case has failed.
3. Add a case for this story, with the next number, wherever a wrong build could still pass, and try
   to break each criterion. Never change the expected result of a case that is already there.
4. Compare existing tests with how they were before the story. A test that was deleted, or
   that now checks less, fails the story unless its criterion changed.
5. Check the change against the working rules and the Definition of Done.
6. Write your own file, `.scrum/checks/US-1-CHECK.md`. If it exists, write `US-1-CHECK-2.md`
   beside it (then `-3`). The earlier ones belong to other checkers: never change, replace or remove them. Do not open an earlier check before you have finished yours:
   repeating what it says is not a check. Write it once, when you have
   finished: the records command stops counting a check that changes afterwards. Give each case
   its own row, with the number from the Case column of `.scrum/EVIDENCE.md`:

   ```text
   # US-1 check

   Checked by, at revision:

   | Case | What I did | Observed result | Proof | Works? |
   | --- | --- | --- | --- | --- |
   | US-1.1 | Booked 18:30 for Test Person | "Thank you" and the reference 7K2P | evidence/US-1-booking-saved.png | yes |

   Findings, with how to repeat each:
   Verdict: pass, or change needed
   ```

   Give "pass" only when every row says "yes" and you have no finding that breaks a criterion,
   the working rules or the Definition of Done.

Change only that file, `.scrum/evidence/`, the project's tests and, for new cases,
`.scrum/EVIDENCE.md`. Stop the programs you started. Do not fix what you find. Report
pass or fail, each finding with how to repeat it, and anything you could not run.
