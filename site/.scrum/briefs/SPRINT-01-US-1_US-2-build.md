# Build US-1, US-2

Build this yourself, test first, in `/home/user/runs/c/site`. Start no other agent. Someone else reviews it afterwards.

## The request, word for word

I have an idea: a small website for a neighbourhood tool library, where people can see which tools are available, borrow one under their name, return it, and see what is overdue. Keep it simple to run on my laptop with no accounts and nothing to pay for. It should still remember everything after I close it. Use scrum with a team of agents. Take it from this idea to a finished, tested website in this folder. I am going out, so decide anything open yourself and do not wait for me.

## How it is built

Who uses it, where, and on what device:
Neighbours sharing tools in a small community. They open a browser on any device connected to the same laptop (phone, tablet, another laptop on the same Wi-Fi). No accounts, no login.

What is built, and with what:
A Python Flask web application backed by an SQLite database file. No npm, no build step. HTML pages rendered with Jinja2 templates, styled with plain CSS. The SQLite file (library.db) lives in the project folder and persists all data between restarts.

How it starts on a clean computer:
1. `pip install flask` (only dependency)
2. `python app.py`
3. Open http://localhost:5000 in a browser

Test command:
`python -m pytest tests/ -v`

Assumed, because the request does not say:
- Loan period is 7 days; a tool overdue after 7 days.
- Any neighbour can return any tool — no name check (trust system, no accounts).
- Seed data: a small set of common tools is added on first run so the page is not blank.
- A /manage page (linked from the footer, no password) lets anyone add or remove tools.
- Tool names are unique (case-insensitive).

Likely failures: the five things real use will bring that the request does not mention, most likely
first. Each line names the failure and the story with the criterion that prevents it.

1. Two neighbours borrow the same tool at the same moment — one should win and the other see a clear message. US-2, criterion 4.
2. A neighbour clicks Borrow then submits the form with an empty name — the app should reject it without breaking. US-2, criterion 3.
3. The server is stopped and restarted — all borrows must still be there. US-1, criterion 6.
4. A tool has been out for ten days with no visual sign — neighbours cannot tell it is overdue. US-4, criteria 1-2.
5. Someone tries to remove a tool from the catalogue while it is borrowed — the tool must not disappear. US-5, criteria 5-6.

## Your stories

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
   `python3 /home/user/runs/c/site/.scrum/browse.py --width 375 open <address> fill "<label>" "<value>" click "<button>" see "<text>" shot /tmp/screen.png`
5. Run the whole suite. Stop what you started, remove what you left behind, and commit only your own files.
6. Write `/home/user/runs/c/site/.scrum/stories/SPRINT-01-US-1_US-2-report.md`:

   | Criterion | Test | How it failed first |
   | --- | --- | --- |

   Test command, and its last lines:
   Assumptions, and anything unfinished:

Answer with one line: "built" or "blocked", the number of tests, and what worries you.

## Findings

When you are sent a review, take each must-fix finding: write a test that shows it, see it fail, repair it.
Run the suite, commit, and add what you did and the test output to the end of your report.
