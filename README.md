# scrum-skill: an agentic loop that works in Sprints

[![Package checks](https://github.com/kevanwee/scrum-skill/actions/workflows/ci.yml/badge.svg)](https://github.com/kevanwee/scrum-skill/actions/workflows/ci.yml)
[![MIT license](https://img.shields.io/github/license/kevanwee/scrum-skill)](LICENSE)

Give Claude Code or Codex a goal. The skill splits it into user stories, hands them to
agents, has different agents check the work, then reviews, improves how it works and starts
the next Sprint. It carries on until the goal is met. Sprints end when their work is
finished, so nothing waits for a date.

**[See it work](https://kevanwee.github.io/scrum-skill/)**: step through an example Sprint on the website.

You stay the Product Owner. You can read every Scrum artefact, from the Definition of Done
to the burndown chart, on one page.

## Who does what

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/orchestration-dark.svg">
  <img src="assets/orchestration.svg" alt="Three layers. You, the Product Owner, give a goal to the orchestration layer: scrum-skill gives the main session its steps, scrum-dashboard checks the records before work may go on, and the .scrum records hold the stories and proof you can read. The main session starts four kinds of agent, each with its own brief: a plan checker, builders, a story checker and a result checker. Underneath, Claude Code or Codex supplies the model, agent loop, tools and permissions.">
</picture>

scrum-skill is an orchestration layer. Claude Code or Codex still supplies the model, runs the
agents and asks for your permission. The skill decides what happens on top of that: which
agent starts next, what it is told, and what must be on record before work goes on.

| Part | What it does |
| --- | --- |
| `scrum-skill` | Turns your goal into story cards and runs the Sprints |
| `scrum-dashboard` | Checks the records for gaps and makes the page you read |
| Voters | Three agents vote separately on the priority and size of every story |
| Plan checker | Compares the plan with your words before anything is built |
| Builders | Build one story each, with the role profiles it needs |
| Story checker | Uses a finished story it did not build, and saves proof |
| Result checker | Uses the whole result from a clean copy at the end of each Sprint |

The main session acts as Scrum Master. It plans, starts agents and keeps the records, but does
not build the stories itself. The agents are one team of Developers and follow the
same [working rules](skills/scrum-skill/references/working-rules.md), so that separate
agents don't drift: settle the problem first, keep the work small and self-explanatory, fix
causes rather than symptoms, and count nothing as done until its checks pass.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/team-dark.svg">
  <img src="assets/team.svg" alt="The main session reads what your goal contains, picks from nine role profiles and gives each builder a story and its role. The profiles are engineering, QA, design, security, AI and data, operations, domain review, legal counsel and privacy counsel.">
</picture>

The nine [role profiles](skills/scrum-skill/assets/profiles) come with the skill. A website with
sign-in, for example, gets engineering, QA, design and security.

Before anything is built, an agent that will not build it compares the plan with your exact
words and looks for ways it could be followed and still let you down. Building starts only
when that check is on record. A plan gets two checks at most, so it can't be polished forever.

Priorities and sizes come from Planning Poker. Three agents vote on every story before seeing
each other's numbers. Where they are far apart, they read each other's reasons and vote once
more, and the middle vote stands. The backlog follows those numbers, and you can overrule any of
them.

No story counts as done until a different agent has used it and saved a screenshot or output
that shows it working. The records command checks this as soon as a story is marked done. At the end of each Sprint, an agent that built nothing starts the whole
result from a clean copy and uses it as each person in your request would. Whatever doesn't
work becomes a story for the next Sprint.

## How the loop improves itself

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/sprint-loop-dark.svg">
  <img src="assets/sprint-loop.svg" alt="Story cards go from the backlog to Sprint Planning, then to a plan check by another agent. The records command sends gaps back to planning and otherwise lets the build start. Each finished story is used by another agent, which saves proof; a failed story goes back to Build. When all stories are settled, the whole result is checked from a clean copy, then reviewed. New and returned stories go to the backlog, and the retrospective makes one to three changes to how the team works for the next Sprint. The run ends when the goal is met or a limit is reached.">
</picture>

Each retrospective looks at what failed, came back or caused rework. It then changes the
rules, role profiles, Definition of Done or checks that the next Sprint uses. The next
retrospective asks whether the change helped.

The run stops when the goal is met, after 5 Sprints (you can change this), when
a Sprint finishes nothing, or when everything left needs your decision.

## The life of one story

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/story-life-dark.svg">
  <img src="assets/story-life.svg" alt="A story card with acceptance criteria gets test cases from the plan checker once the plan passes. One agent builds it and another checks it. If it fails once, it goes back to Build. If it fails twice, it is returned to the backlog with no points and is split or rewritten. If it passes, the records command looks for saved proof before the story counts as Done, and its points reach the burndown when the Sprint closes. Its test cases are run again at every later close.">
</picture>

The test cases come from the acceptance criteria before anything is built, so a builder can't
shape them to fit the result. A story that fails twice goes back to the backlog, so it can't
block the others. Later Sprints rerun the test cases of finished stories, and a break reopens
the story that caused it.

## Install

Choose one route, so that you don't end up with two copies of the skill.

**Claude Code**

```sh
claude plugin marketplace add kevanwee/scrum-skill
claude plugin install scrum-skill@scrum-skills
```

**Codex**

```sh
codex plugin marketplace add kevanwee/scrum-skill
codex plugin add scrum-skill@scrum-skills
```

**Skill folders only:** copy `skills/scrum-skill/` and `skills/scrum-dashboard/` into your
project's `.claude/skills/` or `.agents/skills/`.

You need Python 3.10 or later for the helper scripts. There is nothing else to install.
Checking a website also needs Chrome, Edge or Chromium on the computer.
Start a new session afterwards.

## Use it

Describe what you want in plain words:

```text
Use scrum to build a website for our neighbourhood tool library, from idea to finished.
Use scrum to finish this feature. Stop after two Sprints so I can look.
Resume the scrum project and carry on.
```

Or name a mode, with `/scrum-skill:scrum-skill` in the Claude Code plugin and `$scrum-skill`
in Codex:

```text
$scrum-skill run --goal "Staff can inspect stock changes" --max-sprints 3
$scrum-skill plan
$scrum-skill role qa review --target .github/workflows/ci.yml
```

The [invocation guide](skills/scrum-skill/references/invocation.md) lists every mode and role.

### What it suits

- **Software, from idea to working result.** This is the main use. Claude Code and Codex can
  start agents, run the tests and open what they built.
- **Documents and research.** Stories become things the reader needs, and test cases become
  questions to answer and sources to confirm. Legal and other professional work still needs
  a qualified person to review it.
- **Ordinary chats.** Without agents the same steps run one after another, and the records
  say that nobody independent checked the work.
- **Not for one-step tasks.** Scrum adds little there, and the skill will say so.

A run may edit files and run checks inside your project. It still asks before it pushes,
deploys, sends messages, spends money or deletes your work.

## What you can read

Everything is in a `.scrum/` folder in your project, which Git ignores by default. Open
`.scrum/dashboard/index.html` for the single page, or start from `.scrum/README.md`.

| Artefact | What it tells you |
| --- | --- |
| Product Goal and Product Backlog | What you are aiming for, and a card for each user story: title, voted priority and points, the story, then its acceptance criteria. The whole first backlog is written before Sprint 1 |
| Planning Poker votes | What each agent voted for every story, and why |
| Definition of Done | What must be true before any story counts as finished |
| Sprint Planning | The Sprint Goal, the stories chosen and the changes carried over from the last retrospective |
| Sprint board | Who is doing what, and which stories are to do, being built, being checked, done or returned |
| Test cases | How each acceptance criterion will be tested, and the result to expect, written before the story is built |
| Story checks | What a separate agent saw when it ran each test case, with a screenshot or saved output. A check that is edited afterwards stops counting |
| Sprint Review | What works now, what came back and what changed in the backlog |
| Result check | What happened when an agent that built nothing used the whole result, followed one person's details through to whoever needs them, and gave it bad input |
| Sprint Retrospective | What went well, what didn't and what was changed because of it |
| Burndown and velocity | Points left after each Sprint, and points finished in it |

![Example records page with an invented project: burndown, velocity and backlog](assets/dashboard-demo.png)

The page works offline. It contains all the records it shows, so sharing the file shares
them. Agents' estimates and events are labelled as theirs; the skill never records a person
as attending or approving something unless they did.

To see the page with invented data:

```sh
python skills/scrum-dashboard/scripts/generate_dashboard.py --demo --output demo.html
```

## Roles

The skill picks the specialists a goal needs: engineering, QA, design, security, AI,
operations, domain review, and optional legal and privacy counsel. Each has a
[short profile](skills/scrum-skill/references/roles.md) that you can edit in
`.scrum/roles/`. Anything with a screen gets a designer, who writes a short design brief
before the first screen is built and checks the screens afterwards. The profiles work as they
are. Some can also use [other skills or libraries](skills/scrum-skill/references/first-run-imports.md)
if you choose to add them.

## How this differs from the Scrum Guide

The Scrum Guide gives Sprints a fixed length and holds events between people. Here a Sprint
ends when its stories are done or returned, and agents run the events. The goals, artefacts,
commitments and the inspect-and-adapt cycle stay the same. We call this Scrum-informed; see
[sources](SOURCES.md).

## Limits

- Agents checking agents catches many mistakes, but not all. Look at the result yourself.
- More agents use more of your plan or budget than a single session does.
- For an unattended run with `claude -p`, set `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0`.
  Otherwise Claude Code stops agents that are still working 10 minutes after the main
  session's last turn.
- [What was tested, and what was not](EVALUATION.md).

## Contribute

```sh
python scripts/validate_package.py
python -m unittest discover -s tests -v
```

See [contributing](CONTRIBUTING.md). The diagrams are made with
[archify](https://github.com/tt-a1i/archify) from the files in `docs/diagrams/`.

Created by Kevan Wee and contributors. MIT licence.
