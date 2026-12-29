# Planning Poker

You are one of three voters. The message that started you names whom you speak for: the people in the
request (`user`), whoever builds it (`builder`) or whoever tries to break it (`tester`).

The request, word for word:

I have an idea: a small website for a neighbourhood tool library, where people can see which tools are available, borrow one under their name, return it, and see what is overdue. Keep it simple to run on my laptop with no accounts and nothing to pay for. It should still remember everything after I close it. Use scrum with a team of agents. Take it from this idea to a finished, tested website in this folder. I am going out, so decide anything open yourself and do not wait for me.

### US-3

| Title | Priority | Points |
| --- | --- | --- |
| Return a tool | Must | - |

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
| See what is overdue | Must | - |

As a neighbour, I want to see at a glance which tools are overdue, so that the community can follow up with borrowers.

1. A tool is overdue when it has been borrowed for more than 7 days (borrowed on day 1, overdue from day 8).
2. The home page shows an "Overdue" section at the top listing every overdue tool with the borrower's name and how many days overdue (e.g. "Hammer — borrowed by Ana — 3 days overdue").
3. If nothing is overdue, the "Overdue" section does not appear.
4. Each overdue tool also appears in the main catalogue list with an "(overdue)" badge so its status is clear even when scrolling past the section.
5. Tests cover: a tool borrowed 8 days ago appears in the overdue section; a tool borrowed today does not.

Origin: request

---

### US-5

| Title | Priority | Points |
| --- | --- | --- |
| Manage the tool catalogue | Should | - |

As someone maintaining the library, I want to add new tools and remove tools that are no longer available, so that the catalogue stays accurate.

1. A "Manage tools" link in the page footer leads to /manage.
2. On /manage, a form with a "Tool name" field (1–60 characters) and an "Add tool" button adds the tool to the catalogue.
3. If the name is blank or over 60 characters, "Enter a tool name of up to 60 characters" appears and nothing is added.
4. If a tool with that name already exists (case-insensitive), "A tool called '<name>' already exists" appears and nothing is added.
5. Each tool on /manage has a "Remove" button; clicking it removes the tool only if it is currently available (not borrowed).
6. If the tool is currently borrowed, "Cannot remove a borrowed tool" appears and the tool stays in the catalogue.
7. Tests cover: add a new tool, add a duplicate (case-insensitive), remove an available tool, attempt to remove a borrowed tool.

Origin: request

## Round 1 votes and reasons

| Story | Voter | Priority | Points | Why |
| --- | --- | --- | --- | --- |
| US-3 | user | 3 | 2 | Without returns people can still tell each other by hand, a workaround. The logic is small. |
| US-3 | builder | 8 | 2 | Without returns tools stay borrowed forever, and the action is a small, idempotent change. |
| US-3 | tester | 5 | 2 | Without return, tools stay locked forever and someone is let down; the logic is a small state change with an idempotent double-click case. |
| US-4 | user | 2 | 3 | A small improvement: people can check dates themselves. Date logic and a section need some care. |
| US-4 | builder | 5 | 3 | Community follow-up depends on it, but it is date arithmetic plus a template section and badge. |
| US-4 | tester | 5 | 3 | The community loses its follow-up view; date boundaries (7 vs 8 days) and badge/section consistency need careful tests. |
| US-5 | user | 1 | 3 | Seed tools cover the first run; people would hardly notice. Add and remove with duplicate checks is a modest job. |
| US-5 | builder | 3 | 5 | People can work around it by editing the seed list, but it has several parts: form, duplicate check, remove guard, footer link and tests. |
| US-5 | tester | 3 | 5 | People can work around it by editing the seed data; duplicate and borrowed-removal rules add several test cases. |

Give each story above two numbers. Decide the order first, so that the numbers differ.

| Number | Priority: what people lose without it | Points: effort and risk |
| --- | --- | --- |
| 1 | They would hardly notice | The smallest story here |
| 2 | A small improvement | A little more |
| 3 | They can work around it | An ordinary story |
| 5 | Someone in the request is let down | Several parts, or something uncertain |
| 8 | The result is no use without it | The most one agent should take on |
| 13 | Not used | Too large, has to be split |

Read nothing else, and do not open other votes. Where round 1 votes are shown above, change your number only if a
reason persuades you. Write one file, `/home/user/runs/c/site/.scrum/votes/SPRINT-01-ROUND-2-<user, builder or tester>.md`:

| Story | Priority | Points | Why |
| --- | --- | --- | --- |
| US-1 | 8 | 3 | one short reason |

Then answer only "voted".
