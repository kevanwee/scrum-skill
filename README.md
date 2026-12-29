# scrum-skill: an agentic loop that works in Sprints

[![Package checks](https://github.com/kevanwee/scrum-skill/actions/workflows/ci.yml/badge.svg)](https://github.com/kevanwee/scrum-skill/actions/workflows/ci.yml)
[![MIT license](https://img.shields.io/github/license/kevanwee/scrum-skill)](LICENSE)

Give Claude Code or Codex a goal. It builds a first version, then an agent that did not build it uses the
product and says what is wrong. What that agent finds decides the next round. Sprints end when their work is finished, so nothing
waits for a date.

**[See it work](https://kevanwee.github.io/scrum-skill/)**: step through an example Sprint on the website.

You stay the Product Owner.

## Six skills

Each works on its own. Most products only need the first two.

| Skill | What it does | Use it |
| --- | --- | --- |
| [`scrum-skill`](skills/scrum-skill/SKILL.md) | The short loop: build it, have it reviewed, repair it | For anything one session can build. This is the default |
| [`sprint-review`](skills/sprint-review/SKILL.md) | A separate agent uses a clean copy of your product and reports what does not work | On any project, also one that was not made with Scrum |
| [`sprint-retro`](skills/sprint-retro/SKILL.md) | Finds the kind of mistake that keeps coming back and changes one thing about how you work | When a project goes on |
| [`sprint-plan`](skills/sprint-plan/SKILL.md) | Turns a large goal into story cards in order of value. Planning Poker is optional | When a goal is too large for one session |
| [`sprint-build`](skills/sprint-build/SKILL.md) | Has separate agents build and review the planned stories | After `sprint-plan` |
| [`scrum-dashboard`](skills/scrum-dashboard/SKILL.md) | Draws the burndown and all records on one page | With `sprint-plan` |

The rest of this page describes the large route, with planning and separate builders.

## Who does what

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/orchestration-dark.svg">
  <img src="assets/orchestration.svg" alt="Three layers. You, the Product Owner, give a goal to the main session, which is the Scrum Master. It follows scrum-skill, whose script keeps the .scrum records and names each next step, and scrum-dashboard draws the page you read. The main session starts four kinds of agent, each with its own file of instructions: voters, a builder, a reviewer and a checker. Underneath, Claude Code or Codex supplies the model, agent loop, tools and permissions.">
</picture>

scrum-skill is an orchestration layer. Claude Code or Codex still supplies the model, runs the
agents and asks for your permission. One script holds the process: it keeps the records, writes each agent's
instructions into a file, refuses to go on when something is missing, and names the next step.

| Part | What it does |
| --- | --- |
| `scrum-skill` | Turns your goal into story cards and runs the Sprints |
| `scrum-dashboard` | Makes the page you read |
| Voters, if you want them | Three cheap agents vote on the priority and size of every story |
| Builder | Builds the stories that belong together, writing a failing test before the code |
| Reviewer | Reads the finished change once, against the cards and your words |
| Checker | Starts the running product from its README at the end of each Sprint and uses it as you would |

The main session acts as Scrum Master. It writes the cards, starts the agents and keeps the backlog in order.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/team-dark.svg">
  <img src="assets/team.svg" alt="The main session reads what your goal contains and adds only the roles the work needs to an agent's instructions. The roles are design, security, AI, operations, domain, legal and privacy.">
</picture>

An agent gets only the [roles](skills/scrum-skill/assets/roles.md) its work needs, a few lines each: design, security, AI,
operations, and domain, legal or privacy work for documents.

Before anything is built, the main session names the five likeliest failures that your request does not mention, and
ties each one to a criterion on a story card. The builder turns the criteria into tests.

## How the loop improves itself

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/sprint-loop-dark.svg">
  <img src="assets/sprint-loop.svg" alt="Story cards are voted on and a Sprint takes the most valuable ones. A builder builds them test first, and a reviewer reads the change; findings go back to the builder. When every story is done or returned, a checker uses the running product. In the Sprint Review its findings become story cards in the backlog, and the retrospective changes the Definition of Done for the next Sprint. The run ends when the goal is met or a limit is reached.">
</picture>

What the checker finds decides the next backlog: a Sprint cannot close until every serious finding has a story
card. Each retrospective then changes the Definition of Done, which every later agent is given.

The run stops when the goal is met, after 5 Sprints (you can change this), when
a Sprint finishes nothing, or when everything left needs your decision.

## The life of one story

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/story-life-dark.svg">
  <img src="assets/story-life.svg" alt="A story card with acceptance criteria goes to a builder, who writes failing tests and then the code. A reviewer reads the change. Findings go back to the builder, twice at most; after that the story returns to the backlog without points, to be split or rewritten. When the review passes, the script runs the tests, and the story is done. Its points reach the burndown when the Sprint closes.">
</picture>

A story counts as done only when a reviewer has approved exactly the code that is there now and the script has seen the
tests pass. After two repairs that did not work, the story goes back to the backlog to be split or rewritten.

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

**Skill folders only:** copy the folders in `skills/` into your
project's `.claude/skills/` or `.agents/skills/`.

You need Git, and Python 3.10 or later for the scripts. There is nothing else to install.
Checking a website also needs Chrome, Edge or Chromium on the computer.
Start a new session afterwards.

## Use it

Describe what you want in plain words:

```text
Use scrum to build a website for our neighbourhood tool library, from idea to finished.
Let someone who did not build this website use it and tell me what does not work.
Use scrum to plan this and show me the story cards before you build.
Resume the scrum project and carry on.
```

You can also name the skill: `/scrum-skill:scrum-skill` in the Claude Code plugin, `$scrum-skill` in Codex.

It works on its own. If you also have [superpowers](https://github.com/obra/superpowers), only one of the two runs the work at a time.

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
deploys, sends messages, spends money or deletes your work. In a project that already has commits, it works on a
branch of its own.

## What you can read

The reviews from the short loop are in `.scrum/reviews/`, with pictures. The large route keeps everything in `.scrum/`, which Git
ignores. Open `.scrum/dashboard/index.html` for the single page:

| Artefact | What it tells you |
| --- | --- |
| Product Goal | Your request as you wrote it, what was assumed, and the five likely failures |
| Product Backlog | A card for each user story: priority, points, the story and its acceptance criteria |
| Planning Poker votes | What each agent voted for every story, and why, if you asked for a vote |
| Definition of Done | What must be true before any story counts as finished |
| Sprint page | The Sprint Goal, the board, the review and the retrospective |
| Reports and reviews | What the builder tested, and what the reviewer found |
| Check | What happened when an agent that built nothing used the product, with pictures |
| Burndown and velocity | Points left after each Sprint, and points finished in it |

![Example records page with an invented project: burndown, velocity and backlog](assets/dashboard-demo.png)

The page works offline. It contains all the records it shows, so sharing the file shares
them. Agents' estimates and events are labelled as theirs; the skill never records a person
as attending or approving something unless they did.

To see the page with invented data:

```sh
python skills/scrum-dashboard/scripts/generate_dashboard.py --demo --output demo.html
```

## How this differs from the Scrum Guide

The Scrum Guide gives Sprints a fixed length and holds events between people. Here a Sprint
ends when its stories are done or returned, and agents run the events. The goals, artefacts,
commitments and the inspect-and-adapt cycle stay the same. We call this [Scrum-informed](skills/scrum-skill/references/scrum.md).

## Limits

- **For a small website it was not worth it.** In one comparison the skill passed 14 of 18 checks for $6.14 in 30 minutes,
  superpowers 14 for $0.77 and plain Claude 10 for $0.58. Larger work has not been compared.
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

The way agents build and review here is adapted from [superpowers](https://github.com/obra/superpowers) by Jesse Vincent, used
under its [MIT licence](skills/scrum-skill/LICENSE-superpowers.txt). See [sources](SOURCES.md).

Created by Kevan Wee and contributors. MIT licence.
