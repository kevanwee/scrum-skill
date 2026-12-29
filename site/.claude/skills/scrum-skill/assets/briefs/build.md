# Build $stories

Build this yourself, test first, in `$root`. Start no other agent. Someone else reviews it afterwards.

## The request, word for word

$request

## How it is built

$plan

## Your stories

$cards

$done

$roles
## How to work

1. Read the README and the code you will change. When a card can be read in two ways, take the one that serves
   the people in the request, and say so in your report.
2. For each criterion: write a test with the exact values on the card, run it and see it fail because the
   behaviour is missing, then write the least code that passes. A test that passes at once proves nothing:
   correct it. Test through the way in that people use, such as the request or command, with real storage.
   Give the code a clock you can set wherever a result depends on the date.
3. Build what the cards ask and no more. Let names explain the code; write no comments or docstrings. Repair causes: no sleeps,
   swallowed errors or weaker tests.
4. Open each screen you changed once, at phone width, and look at the picture:
   `python3 $browser --width 375 open <address> fill "<label>" "<value>" click "<button>" see "<text>" shot /tmp/screen.png`
5. Run the whole suite. Stop what you started, remove what you left behind, and commit only your own files.
6. Write `$report`:

   | Criterion | Test | How it failed first |
   | --- | --- | --- |

   Test command, and its last lines:
   Assumptions, and anything unfinished:

Answer with one line: "built" or "blocked", the number of tests, and what worries you.

## Findings

When you are sent a review, take each must-fix finding: write a test that shows it, see it fail, repair it.
Run the suite, commit, and add what you did and the test output to the end of your report.
