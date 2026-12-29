# Review US-1, US-2

You did not build this. Judge the change, and change nothing yourself except your own file. Start no other agent.

- The change: `/home/user/runs/c/site/.scrum/briefs/SPRINT-01-US-1_US-2-review-1.diff`. Read it once, in full. It holds the commits and the code around each change.
- The builder's report: `/home/user/runs/c/site/.scrum/stories/SPRINT-01-US-1_US-2-report.md`. These are claims. Check them against the change.

The builder has run the tests on this code, and a command runs them again after you. Do not run the suite. Run one small
test, on a copy, only when the code raises a doubt that reading cannot settle. Open a file outside
the change only for a risk you can name. The work is in `/home/user/runs/c/site`.

## The request, word for word

I have an idea: a small website for a neighbourhood tool library, where people can see which tools are available, borrow one under their name, return it, and see what is overdue. Keep it simple to run on my laptop with no accounts and nothing to pay for. It should still remember everything after I close it. Use scrum with a team of agents. Take it from this idea to a finished, tested website in this folder. I am going out, so decide anything open yourself and do not wait for me.

## The stories

### US-1

| Title | Priority | Points |
| --- | --- | --- |
| View the tool catalogue | 8 | 5 |

As a neighbour visiting the website, I want to see every tool and whether it is available or borrowed, so that I know at a glance what I can borrow today.

1. The home page lists every tool with its name and status: "Available" or "Borrowed by <name> since <date>".
2. Available tools show a "Borrow" button; borrowed tools show a "Return" button instead.
3. If no tools exist, the page shows "No tools in the library yet."
4. The page title is "Neighbourhood Tool Library".
5. The app starts with a small set of seed tools already in the catalogue (e.g. hammer, drill, ladder, lawnmower, wheelbarrow) so the page is never blank on first run.
6. Data persists: stopping and restarting the server (`python app.py`) shows the same borrows as before.
7. The project includes a requirements.txt listing `flask` and pytest. Running `pip install -r requirements.txt` then `python app.py` is the only setup needed.
8. Running `python -m pytest tests/ -v` passes with at least one test for the home page route.

Origin: request

---

### US-2

| Title | Priority | Points |
| --- | --- | --- |
| Borrow a tool | 8 | 5 |

As a neighbour, I want to borrow an available tool by entering my name, so that it is marked as mine and others know not to take it.

1. Clicking "Borrow" on an available tool opens a form (same page or new page) asking for a borrower name.
2. Submitting a valid name (1–60 characters) marks the tool as "Borrowed by <name> since <today's date>" and redirects to the home page showing the updated status.
3. If the name is blank or longer than 60 characters, the message "Enter a name of up to 60 characters" appears and nothing changes.
4. If the tool was already borrowed (by a concurrent request) when the form is submitted, "That tool was just borrowed by <other name>" appears and the other borrow stands.
5. After a successful borrow, the tool's "Borrow" button is gone and only a "Return" button is shown.
6. Tests cover: successful borrow, empty name rejection, over-length name rejection, borrowing an already-borrowed tool.

Origin: request

---

# Definition of Done

Every builder and reviewer gets this list. A retrospective improves how the team works by changing it.

- Every criterion has an automated test that failed before the code existed, and the whole suite passes.
- The tests and checks use data of their own and leave none of it in what the user will open.
- The README is enough to install, start and test it on a computer that has nothing installed.
- Screens fit a phone 375 pixels wide, and nothing a person needs is cut off or hidden.
- Whatever a person can send, typed or not, gets an answer they understand, never a crash.
- Someone who did not build it has reviewed the change.


## What to look for

1. **Each criterion.** Is it built as written, and is there a test that would fail if it were wrong? Name what is
   missing, misread or not asked for.
2. **What the cards do not say.** Follow each value from where it is entered to every place that uses it. What does a
   reasonable person get when it is missing, far too long or of the wrong kind, when two people act at once,
   and when the day changes while it runs? The silence of a card is not permission to break.
3. **The code.** Repeated logic, swallowed errors, tests that prove nothing.

Must fix: wrong or fragile behaviour that a person would meet, a missed criterion, or a test that proves nothing.
Everything else is "later": polish, an extra test for behaviour that is right, and rare cases that lose nothing.

Write `/home/user/runs/c/site/.scrum/stories/SPRINT-01-US-1_US-2-review-1.md`:

| No. | File and line | What is wrong, and when a person meets it | Must fix? |
| --- | --- | --- | --- |

For each story, one line: criteria met, or which are not.
Verdict: pass, or changes needed

Write only one of the two verdicts. It is "changes needed" only when a finding must be fixed. Answer with the verdict and nothing else.
