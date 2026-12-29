# Scrum on superpowers' working method: design for 0.9.0

**Why.** Two full 0.8.0 runs of a small tool library website cost $21 to $22 and took 105 to 120
minutes. Neither site passed cleanly, and the second had no automated tests. An early 0.6.0 took 16
minutes and $2.18. The owner wants to know whether the skill helps at all, and wants it rebuilt on
the way [superpowers](https://github.com/obra/superpowers) 7.1.0 (`522986d`) works.

**Assumptions.** The owner chose the direction and is away, so nothing waits for approval. The
unchosen details below are this design's calls. The comparison runs were still going when it was written.

## Approaches

| | For | Against |
| --- | --- | --- |
| 1. Needs superpowers installed, adds Scrum | Least text to keep; gains from its updates | Useless alone and in a host without it. Its flow stops for approval of a design and a plan, which a run without waiting must override. A new version could break ours |
| **2. Self-contained, rebuilt with its method, credited** | Works alone, in Claude Code and Codex. We choose which steps cost what | We maintain our own copy of the ideas |
| 3. Keep trimming 0.8.0 | Smallest change | The cost is the structure: three voters, two plan checks and a hands-on check with repeats per story, each building its context again. Shorter text does not remove agents |

**Choice: 2.** Checked against the files: superpowers does give a task one builder and one reviewer who
reads a prepared diff, tells the reviewer not to run the suite again, scopes re-reviews to the fix and
caps the rounds at five. We cap them at two.

## How a run works

One script, `scrum.py`, holds the state. Each command does the bookkeeping, writes the brief for the next
agent into a file, and prints the one sentence that starts it and the next command. The main session
does not need to remember the process, and an agent reads one file.

`start` → write goal, five likely failures and cards → `poker` → `sprint` → for each group of stories
`brief` → builder → `review` → reviewer → `done` → then `check` → checker → review and retrospective →
`close` → next Sprint, until `close` says that the goal is met.

- **Light path.** With three stories or fewer there is no vote and no builder agent. The main session
  builds, test first. One reviewer and one hands-on check remain.
- **Grouping.** One builder takes the stories of a Sprint that share files, up to 13 points. The reviewer
  gives a verdict for each story.
- **Models.** Voters use the cheapest model, the others a middle one.
- **With superpowers installed.** The skill says that it is the process for the run, so its planning and
  execution skills are not started as well. Records stay in `.scrum/`, never in `.superpowers/`.

## Every existing step

| Step in 0.8.0 | Now | Failure it prevents, and what the evidence says it costs |
| --- | --- | --- |
| User's words copied unchanged | Keep, by script | Guesses added to the request narrowed the clinic plans |
| Whole first backlog as cards | Shrink: 3 to 7 criteria | Builders and checkers need exact expected results. The clinic's cards took 18 minutes and $2.35 |
| Planning Poker, 3 voters, all stories | Shrink: cheapest model, one file, second vote only where far apart | No observed failure. Kept because the owner asked for it; its value is put to them in the pull request |
| Plan check, up to 2 | Replace: the planner names five likely failures and pins each to a criterion | It caught a design limited to one Wi-Fi network, but took 68 minutes in one run |
| Test cases by the plan checker | Replace: criteria, turned into failing tests by the builder | No automated tests in the last site |
| Builder per story, in parallel | Shrink: one builder per group, in turn | Parallel builders need separate files, which a small site lacks |
| Story check by hand, new check after each fix | Replace: one review of a prepared diff for each story, then re-review of the fix alone, twice at most | Most agents and time went here. It did catch a dead form, so using the product moves to the Sprint check |
| Fingerprints, proof per case, row checks | Drop | They guarded other guards. They produced wrong refusals and repeat checks in both runs |
| `done` | Replace: the command runs the tests and refuses without an approving review of that exact code | Main sessions marked work done and repaired it themselves |
| Result check of each Sprint | Keep as the one hands-on check, with a shorter guide | It is what diff reviews cannot see: a dead screen, missing install steps, wrong days |
| Review changes the backlog | Keep: `close` refuses open findings without a card | Findings were reported and then lost |
| Retrospective | Keep: the change goes in the Definition of Done, which the script puts into every later brief | One described change was never written down |
| Burndown figures by hand | Replace: the script calculates them | Main sessions spent turns on reconciling figures |
| Records page | Keep, without its checks | The owner reads it |
| Nine role profiles, working rules, accountabilities | Shrink to one file; the brief includes only the chosen parts | No run shows that a profile changed a result |
| Argument parser, import and dependency guides | Drop | Never used in a recorded run |
| `browse.py` | Keep | Without it, checkers missed a dead screen |

**Reading.** An agent running a goal should meet well under 5,000 words in total instead of about 15,000.
`EVALUATION.md` reports the measured numbers.

## What would prove this wrong

Run C gets the same request and answer key as plain Claude and superpowers. The aim is at least as many
checks passed as the better of them, for less than $10 and 52 minutes. If plain Claude does as well for
less, Scrum adds records, not quality, and the pull request will say that.
