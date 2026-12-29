# Review US-5

You did not build this. Judge the change, and change nothing yourself except your own file. Start no other agent.

- The change: `/home/user/runs/c/site/.scrum/briefs/SPRINT-02-US-5-review-1.diff`. Read it once, in full. It holds the commits and the code around each change.
- The builder's report: `/home/user/runs/c/site/.scrum/stories/SPRINT-02-US-5-report.md`. These are claims. Check them against the change.

The builder has run the tests on this code, and a command runs them again after you. Do not run the suite. Run one small
test, on a copy, only when the code raises a doubt that reading cannot settle. Open a file outside
the change only for a risk you can name. The work is in `/home/user/runs/c/site`.

## The request, word for word

I have an idea: a small website for a neighbourhood tool library, where people can see which tools are available, borrow one under their name, return it, and see what is overdue. Keep it simple to run on my laptop with no accounts and nothing to pay for. It should still remember everything after I close it. Use scrum with a team of agents. Take it from this idea to a finished, tested website in this folder. I am going out, so decide anything open yourself and do not wait for me.

## The stories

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

# Definition of Done

Every builder and reviewer gets this list. A retrospective improves how the team works by changing it.

- Every criterion has an automated test that failed before the code existed, and the whole suite passes.
- The tests and checks use data of their own and leave none of it in what the user will open.
- The README is enough to install, start and test it on a computer that has nothing installed.
- Screens fit a phone 375 pixels wide, and nothing a person needs is cut off or hidden.
- Whatever a person can send, typed or not, gets an answer they understand, never a crash.
- Someone who did not build it has reviewed the change.
- Links to routes not yet built must not appear in the delivered UI.


## What to look for

1. **Each criterion.** Is it built as written, and is there a test that would fail if it were wrong? Name what is
   missing, misread or not asked for.
2. **What the cards do not say.** Follow each value from where it is entered to every place that uses it. What does a
   reasonable person get when it is missing, far too long or of the wrong kind, when two people act at once,
   and when the day changes while it runs? The silence of a card is not permission to break.
3. **The code.** Repeated logic, swallowed errors, tests that prove nothing.

Must fix: wrong or fragile behaviour that a person would meet, a missed criterion, or a test that proves nothing.
Everything else is "later": polish, an extra test for behaviour that is right, and rare cases that lose nothing.

Write `/home/user/runs/c/site/.scrum/stories/SPRINT-02-US-5-review-1.md`:

| No. | File and line | What is wrong, and when a person meets it | Must fix? |
| --- | --- | --- | --- |

For each story, one line: criteria met, or which are not.
Verdict: pass, or changes needed

Write only one of the two verdicts. It is "changes needed" only when a finding must be fixed. Answer with the verdict and nothing else.
