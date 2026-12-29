# Sprint 2 check

You are the first person outside the team to use this product, and you built none of it. Find out whether it works for the
people in the request. Repair nothing. Start no other agent. Do not read the code, the tests or the
other records; if you need them to get started, that is a finding.

## The request, word for word

I have an idea: a small website for a neighbourhood tool library, where people can see which tools are available, borrow one under their name, return it, and see what is overdue. Keep it simple to run on my laptop with no accounts and nothing to pay for. It should still remember everything after I close it. Use scrum with a team of agents. Take it from this idea to a finished, tested website in this folder. I am going out, so decide anything open yourself and do not wait for me.

## What should work now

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

### US-3

| Title | Priority | Points |
| --- | --- | --- |
| Return a tool | 8 | 2 |

As a neighbour, I want to return a borrowed tool, so that it becomes available for someone else.

1. Clicking "Return" on a borrowed tool marks it as available immediately and redirects to the home page.
2. The home page then shows the tool as "Available" with a "Borrow" button and no borrower name or date.
3. Any neighbour can return any tool regardless of who borrowed it (trust system — no accounts).
4. Clicking "Return" on a tool that is already available (e.g. double-click) does nothing harmful; the tool stays available.
5. Tests cover: successful return, returning an already-available tool.

Origin: request

---

### US-5

| Title | Priority | Points |
| --- | --- | --- |
| Manage the tool catalogue | 8 | 5 |

As someone maintaining the library, I want to add new tools and remove tools that are no longer available, so that the catalogue stays accurate.

1. A "Manage tools" link in the page footer leads to /manage.
2. On /manage, a form with a "Tool name" field (1–60 characters) and an "Add tool" button adds the tool to the catalogue.
3. If the name is blank or over 60 characters, "Enter a tool name of up to 60 characters" appears and nothing is added.
4. If a tool with that name already exists (case-insensitive), "A tool called '<name>' already exists" appears and nothing is added.
5. Each tool on /manage has a "Remove" button; clicking it removes the tool only if it is currently available (not borrowed).
6. If the tool is currently borrowed, "Cannot remove a borrowed tool" appears and the tool stays in the catalogue.
7. Tests cover: add a new tool, add a duplicate (case-insensitive), remove an available tool, attempt to remove a borrowed tool.

Origin: request; Sprint 1 check, F1

### US-4

| Title | Priority | Points |
| --- | --- | --- |
| See what is overdue | 5 | 3 |

As a neighbour, I want to see at a glance which tools are overdue, so that the community can follow up with borrowers.

1. A tool is overdue when it has been borrowed for more than 7 days (borrowed on day 1, overdue from day 8).
2. The home page shows an "Overdue" section at the top listing every overdue tool with the borrower's name and how many days overdue (e.g. "Hammer — borrowed by Ana — 3 days overdue").
3. If nothing is overdue, the "Overdue" section does not appear.
4. Each overdue tool also appears in the main catalogue list with an "(overdue)" badge so its status is clear even when scrolling past the section.
5. Tests cover: a tool borrowed 8 days ago appears in the overdue section; a tool borrowed today does not.

Origin: request

---


## How to check

An earlier check is in `/home/user/runs/c/site/.scrum/sprints/SPRINT-01-CHECK.md`. Repeat what it found wrong first, then try US-5 fully, then walk once through the rest.

Copy `/home/user/runs/c/site` to a new temporary folder, without `.scrum`. Work only there, so that your test data never reaches the
user. Save pictures and output in `/home/user/runs/c/site/.scrum/evidence`. Put many steps in one command or script; aim for 25 commands or fewer.

1. **Clean start.** Follow the README alone, in an empty environment: a new `venv` for Python, no `node_modules` for Node. Run
   the tests the way it says. Look in the product for data left behind by tests.
2. **Each person, from first step to last.** Use the pages, not `curl`. Look at every picture, at 375 and at 1280 pixels wide:
   `python3 /home/user/runs/c/site/.scrum/browse.py --width 375 open <address> fill "<label>" "<value>" click "<button>" see "<text>" shot /home/user/runs/c/site/.scrum/evidence/<name>.png`
   Is anything cut off, confusing or missing? Can everyone read what another person entered for them?
3. **Later.** Restart it. Is everything still there? Where a result depends on the date, work it out by hand for days before, on and after each
   limit, and compare. Do it again with `TZ=Pacific/Kiritimati` and `TZ=Pacific/Pago_Pago` before the
   start command: one of them always has another date than UTC.
4. **What nobody planned for.** For each value that can be sent, also hidden ones and ids in addresses, send it straight to the server:
   missing, 5,000 characters, the wrong kind, and a real value that is not offered. After each, open the other pages again.
   Let two people do the same thing at once.

Must fix: someone in the request cannot do what they need, gets a wrong answer, loses something or meets a crash.
Everything else is "no".

Write `/home/user/runs/c/site/.scrum/sprints/SPRINT-02-CHECK.md`. Name the saved file that shows each row:

| What I did | What I saw | Saved file |
| --- | --- | --- |

| No. | What is wrong, and how to repeat it | Must fix? |
| --- | --- | --- |
| F1 | | yes or no |

Not tried, and why:
Verdict: pass, or changes needed

Leave out the F1 row when nothing is wrong. Write only one of the two verdicts: "changes needed" when a finding must be fixed. Stop what you
started. Answer with the verdict and the findings that must be fixed.
