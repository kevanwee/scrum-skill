# The Sprint loop

Use this for `run`, and whenever the user asks for a goal to be finished rather than
only set up, planned or reviewed. A Sprint is a batch of stories with one Goal. It
closes when its work is settled, however long that takes. No step waits for a date,
a meeting or a person who was not asked a question.

## Before the first Sprint

- Create the records from the project root, choosing the specialists the goal needs:

  ```sh
  python <this skill>/scripts/init_workspace.py --root . --name "<project>" --goal "<goal>" --specialists engineering,qa --product-owner "<user>" --scrum-master "Main session"
  ```

  Fill in the files it makes. Do not create others for the same purpose. Copy the user's
  request into `PRODUCT_GOAL.md` word for word. A summary drops needs and adds limits the
  user never set, such as "no server required".
- Pick the team from what the goal contains, and give the slugs to `--specialists`:

  | The goal includes | Specialists |
  | --- | --- |
  | Any software | engineering, qa |
  | Anything a person looks at or clicks, such as a website, app or dashboard | add design |
  | Personal data, sign-in, payments or public access | add security |
  | An AI model in the product | add ai |
  | Hosting, deployment or backups | add operations |
  | Legal documents or personal-data law | legal-counsel or privacy-counsel, and qa |
  | Other documents and research | domain-reviewer, qa |

  The profiles work as they are. If one mentions an outside skill or library that is not
  installed, carry on without it and mention it once in the final report.
- The user is the Product Owner for the run unless they name someone else. Their request
  approves the Product Goal. Ask now, once, only about something that would change the
  goal and that the project cannot answer. Otherwise record the assumption and start.
- The main session is Scrum Master: it facilitates, starts agents, keeps the records and
  integrates. Only it writes to `.scrum/`, apart from the votes and what the check guides tell a checker
  to write. It never writes, completes, corrects or removes a vote, a test case, a check, a file in
  `.scrum/evidence/` or `checks/fingerprints.json`, not even a file path or a table cell. A gap in
  one means starting a checker again. Agents report back to it.
- A run covers edits, checks and agents inside the project. Pushing, deploying, messaging,
  spending and deleting the user's work still need the user's own permission.
- An agent in the background may be refused a tool because it cannot show a permission
  prompt. Before Sprint 1, run the project's test command once in the main session, so that
  any prompt appears there. When an agent reports a refusal, run that step yourself if you
  are allowed to, or ask the user. A check that was refused has not passed.
- Limits: `max_sprints` in `workspace.json` (default 5). If the user sets another,
  record it there.

## One Sprint

1. **Refine.** Split the goal into user stories with observable acceptance criteria. A story
   is something a user can do when it is finished, through every layer it needs. "The
   backend", "the tests" and "the README" are not stories; they are part of each one. Each
   fits one agent, leaves something that works and is small enough to review properly.
   Write every story as a card in the format in [STORY_CARD.md](story-card.md): title,
   priority and points, the user story, then the acceptance criteria. Before Sprint 1, write
   full cards for everything the request needs, including later Sprints. In later Sprints,
   correct the cards from what you learned and add new ones. Tailor the Definition of Done.
   List what you assumed that the user did not say, and do not invent limits or numbers
   without marking them as assumptions.
   Then hold Planning Poker for the priority and points of every new or changed card. List the
   stories in `metrics.json` with `null` points and start three agents at the same time, each with
   "Read .scrum/PLANNING_POKER.md and vote in round 1 of Sprint N on every story, as <name>". Use three
   different roles from the team, or `user` for one that votes as the people in the request.
   Add nothing about which numbers you expect. Run the
   [records command](#figures-and-the-records-page): it reveals the result and names any story
   whose votes are far apart. For those, start the same three once more, with "vote in round 2
   of Sprint N as <name>, on US-3 and US-5". After round 2 the middle vote stands. Copy the numbers to the
   cards and `metrics.json`, and order the backlog by priority, highest first. A story moves up
   only when one above it depends on it. Between equals, the smaller goes first.
2. **Plan.** Set one Sprint Goal: the smallest result the user could use. Select only the
   stories it needs and leave the rest for later Sprints, so that the first review and
   retrospective can still change them. A goal of three or fewer stories may be one Sprint.
   For each, record role, owned files and dependencies. Under Risks, name any story that is
   hard to undo, affects other people or cannot be checked well. Build what is safe to
   build, and hold the risky action for the user's approval. The Goal does not change
   during the Sprint; new ideas go to the backlog. Read the last retrospective and list the
   changes applied.
3. **Check the plan.** Run the [records command](#figures-and-the-records-page) and fix any
   story card it names. Then start an agent that will not build, with "Read .scrum/PLAN_CHECK.md
   and check the plan of Sprint N". It compares the plan with the user's own words, writes
   its verdict to `SPRINT-NN-PLAN-CHECK.md`, and writes the test cases
   in `EVIDENCE.md`. Only that agent writes those. Start it with that sentence and nothing else: telling it what
   is settled or what not to raise makes the check worthless. Put its new wording in and go on; that needs no other check. If it
   says "change needed", make every change it lists and have the plan checked a second time. That
   is the last check. If it still asks for changes, make them, say what you did under "Changes
   after the last check" at the end of the planning file, and build. The one exception is a design that reaches
   people only in the same building: the command refuses it until the design changes. Keep
   every check file. Fix it by changing the design, never by deciding that the user
   meant less, and never by putting off part of the Definition of Done: a story that needs
   sign-in to protect people's details includes it or waits for it. When a request has two readings, build the one that gives every sentence a
   purpose, and tell the user which one you chose. Once planning has started, do not stop to ask:
   there may be nobody to answer. Better wording does not settle a missing need. Change what gets built. For something with a screen, the design agent writes a short
   design brief before the first screen is built. Mark the Sprint active and run the
   [records command](#figures-and-the-records-page). Start no builder until it prints
   "plan is ready to build".
4. **Build.** Start an agent for every story whose dependencies are Done and whose files
   do not overlap with running work. Stories that change the same files run one after
   another, or go to one agent when they are too tangled to separate. When one returns,
   update the board, get it checked and start whatever it unblocked. Do not wait for the
   whole batch, and do not build faster than the checkers can keep up.
5. **Verify.** Start an agent that did not build the story, with "Read
   .scrum/STORY_CHECK.md and check story US-N". Add nothing about how
   to check, what was fixed or what the computer has. It runs the result and writes what it
   observed in its own file, `checks/US-N-CHECK.md`, then `-2` and so on. Pass: mark the story done on
   the board and run the [records command](#figures-and-the-records-page). If the command says
   that a checker did not show it working, it is not Done: have it checked again. The command
   remembers each finished check and does not count one that was edited afterwards. Fail: one
   failed attempt, and the findings go back to a builder. Whoever makes a fix, even a
   one-line one, someone else rechecks it. Never change a test case, its expected result or a criterion to match
   what was built; that is a question for the review. Screens are checked by the design
   role as well, in a browser with `.scrum/browse.py`.
6. **Close.** The Sprint closes when every story is Done or returned. First run the
   project's checks and earlier Sprints' test cases on the integrated result. A break
   there reopens the story that caused it. Returned stories earn no points.
7. **Review.** Start an agent that built nothing in this Sprint, with "Read
   .scrum/RESULT_CHECK.md and check the result of Sprint N". It starts the result from a
   clean copy, uses it as each person in the request would, gives it bad input and writes
   `SPRINT-NN-RESULT-CHECK.md`. When the check has to be repeated, add only the next file:
   "Your file is .scrum/sprints/SPRINT-01-RESULT-CHECK-2.md". Turn each problem it finds into a story card, ordered by how
   much it hurts the user. The Product Goal is met only when nothing is left in the backlog
   and this check says pass. If the Sprint limit comes first, tell the user what does not
   work. Add, drop and reorder backlog items. Freeze the Sprint's figures
   in `SCOPE_HISTORY.md` and `metrics.json`.
8. **Retrospective.** From the Sprint's evidence (failed attempts, returned stories,
   conflicts, rework), record what went well and what did not. Choose one to three changes
   and make each one now, in the working rules, role profile, Definition of Done or
   project check it concerns. Prefer a change that a test or check enforces over a written
   reminder. A change must make the result better, never a check easier to pass. Product ideas go to the backlog; they are not process changes. If nothing
   went wrong, say so instead of inventing a change.
9. **Continue.** Fill in the board, planning, review and retrospective files; saying it in the conversation does not count.
   Refresh the [records page](#figures-and-the-records-page). The Sprint is not closed
   while that command reports blank or missing records. Update `handoffs/LATEST.md`, and
   give the user a short Sprint report: what now works, points Done and remaining, what
   changed after the retrospective, anything worth their own look, and the path to the
   page. Then start the next Sprint in the same turn. Pause here only if the user asked
   to.

Create `SPRINT-NN` records for each later Sprint with the same headings as Sprint 1.
Mark planning, review and retrospective "Run by: agents". Never record a person as
attending, agreeing or giving feedback unless they did.

## Figures and the records page

`metrics.json` feeds the burndown. Before Sprint 1 set its `baseline` to the total points
and unestimated count, so the chart has a starting point. At each close append the Sprint
and update `backlog`:

```json
"baseline": {"scope_points": 13, "unestimated_count": 0},
"backlog": [{"id": "US-1", "title": "...", "points": 3, "status": "done", "dod_met": true}],
"sprints": [{"id": "S1", "label": "Sprint 1", "state": "completed",
  "snapshot": {"scope_points": 15, "completed_points": 3, "unestimated_count": 0},
  "scope_changes": {"added_points": 2, "removed_points": 0, "reestimated_delta": 0},
  "velocity_items": [{"id": "US-1", "points": 3, "dod_met": true}]}]
```

`completed_points` is cumulative. Statuses are backlog, in_progress and done. Then, once
planning is recorded and again at each close, run from the project root:

```sh
python <scrum-dashboard skill>/scripts/generate_dashboard.py --records .scrum
```

It writes `.scrum/dashboard/index.html`, refuses figures that do not add up, says whether
the open Sprint's plan is ready to build, and names any record that is missing or, once a
Sprint is completed, still blank. It also names stories counted as Done with a test case
that no checker showed working, checks that were edited after they were finished, and a closed
Sprint whose whole result was not checked or was not given bad input. Do the work it asks for rather than editing the records until it goes quiet.

When the command refuses a check and seems to be wrong, start a checker again with the sentence the
command prints, which names the next file. Tell the user in the Sprint report what the command said and
why you think it was wrong. If it refuses the second one for the same reason, leave both as they
are and carry on with the other stories. List it in the Sprint report and in the final report as a
check that did not pass. The goal is not met while the command still refuses something. `checks/fingerprints.json`
belongs to the command: it puts back what is changed there and says so.
This makes a changed check easy to notice. It cannot stop an agent that is able to write any file. If the
skill is not installed, say so and point the user to `.scrum/README.md`; the same figures are in `SCOPE_HISTORY.md`.

## Keep moving

- After two failed attempts, split the story or return it to the backlog with the
  reason. Do not try the same approach a third time.
- A blocked story does not hold up the others. Log the impediment, return the story if
  only the user can unblock it, and carry on.
- Collect questions for the user and put them in the next Sprint report. Interrupt only
  when every remaining story depends on the answer.
- Developers' daily planning is step 4: inspect the board each time an agent returns.

## Stop the run when

- the Product Goal is met and checked on the integrated result;
- the Sprint limit is reached;
- a Sprint closes with nothing Done; or
- everything left needs a decision or permission from the user.

Say which one applied. List what is Done, what was returned and why, and the questions
that remain. Reaching a limit is not finishing the goal. Explain in a few plain sentences how
the result works and which decisions and assumptions shaped it, so that the user can own it.
Keep the same explanation in the project README or the document itself.

## Brief for each agent

Tell it to read `.scrum/WORKING_RULES.md` and its profile in `.scrum/roles/` first, and to
check its work against both at the end.
Give it: the story, its criteria and test cases, the Definition of Done, the files it
owns, what its dependencies produced, how to run the checks, and any retrospective change
that applies. Ask it to return changed files, check output, and anything unfinished.
An agent starts without this conversation, so the brief must stand alone. Give paths to the
records instead of pasting them.

Use as many agents as there are independent stories, within the host's limits.

## Software, other work and plain chats

- **Software.** The first Sprint produces something that runs from end to end, however
  small. Verify by running it: call the commands, or open the pages in a browser if the
  host has one. Reading the code is not enough. Say how to start it in the project README, including
  everything to install first.
- **Documents and research.** A story is something the reader can use, such as "the
  reader can see the answer and why", not a section or a drafting step. A test case is a
  question the document must answer, a source to confirm or a clash to look for. The
  checker opens each source.
- **Sources.** "Confirmed" means the source was opened during this run and supports the
  sentence that cites it. Record its link in `EVIDENCE.md`. Remembering a source, or knowing
  that it is well known, is not confirmation. Before
  saying that sources cannot be opened, look for a web search or fetch tool, including ones
  the host loads on request, and try it. Record what you tried. Mark everything else
  "not confirmed" where it is cited, including laws and quotations.
  When only an article or summary about a case, law or study was opened, write "seen in
  commentary only" and link the commentary. Label every citation, including statutes.
- **A host without agents**, such as an ordinary chat. Work through the same steps and both
  check guides in sequence, and put "main session, not independent" as the checker. Vote once, as
  `main-session`, and say that it was one opinion and not Planning Poker. Never write votes for
  agents that did not run. Check each story in a separate pass, starting from its test cases rather than
  from memory of writing it. Record that no independent agent checked it.
- **A host without a project folder.** Keep one short record in the conversation: goal,
  Definition of Done, stories with points and state, points remaining, and the
  retrospective change. Offer it as a file at the end if files are possible.
- **A small job** of three or fewer stories gets one Sprint and short records. If it is one
  story, say that Scrum adds little and just do it, unless the user asked for the records.

## Difference from the Scrum Guide

The Guide fixes a Sprint's length and holds events between people. Here the Sprint is
bounded by its selected stories, the attempt limit and the Sprint limit, and agents run
the events. Call this Scrum-informed. For calendar Sprints with a human team, use a
process designed for that.
