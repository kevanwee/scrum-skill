# Review US-3, US-4

You did not build this. Judge the change, and change nothing yourself except your own file. Start no other agent.

- The change: `/home/user/runs/c/site/.scrum/briefs/SPRINT-01-US-3_US-4-review-1.diff`. Read it once, in full. It holds the commits and the code around each change.
- The builder's report: `/home/user/runs/c/site/.scrum/stories/SPRINT-01-US-3_US-4-report.md`. These are claims. Check them against the change.

The builder has run the tests on this code, and a command runs them again after you. Do not run the suite. Run one small
test, on a copy, only when the code raises a doubt that reading cannot settle. Open a file outside
the change only for a risk you can name. The work is in `/home/user/runs/c/site`.

## The request, word for word

I have an idea: a small website for a neighbourhood tool library, where people can see which tools are available, borrow one under their name, return it, and see what is overdue. Keep it simple to run on my laptop with no accounts and nothing to pay for. It should still remember everything after I close it. Use scrum with a team of agents. Take it from this idea to a finished, tested website in this folder. I am going out, so decide anything open yourself and do not wait for me.

## The stories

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

Write `/home/user/runs/c/site/.scrum/stories/SPRINT-01-US-3_US-4-review-1.md`:

| No. | File and line | What is wrong, and when a person meets it | Must fix? |
| --- | --- | --- | --- |

For each story, one line: criteria met, or which are not.
Verdict: pass, or changes needed

Write only one of the two verdicts. It is "changes needed" only when a finding must be fixed. Answer with the verdict and nothing else.
