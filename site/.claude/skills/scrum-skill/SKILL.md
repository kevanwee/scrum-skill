---
name: scrum-skill
description: Use when the user wants a goal delivered with Scrum, Sprints, user stories, a backlog, Planning Poker or a team of agents, or wants to resume, plan, review or retrospect such a project. Not for a single small task. Call it with no arguments unless the user typed some; it works from the user's own message, so do not restate or extend the request.
license: MIT
---

# Scrum Skill

Take the user's goal to a finished product through Sprints that close when their work is finished,
never on a date. The user is the Product Owner. You are the Scrum Master: you write the cards, run
one command after another and start the agents. You do not wait for a person, a meeting or a date.

**One script holds the process.** `scripts/scrum.py` in this skill's folder keeps the records in `.scrum/`, writes
each agent's instructions into a file, and ends every answer with the next step. Do that step.
Run it from the project folder:

```sh
python3 <this skill's folder>/scripts/scrum.py status
```

When it answers "Not done", do what it names. Give an agent exactly the sentence it prints: the file holds the
rest, and your hints make a check worthless. Do not write reviews, checks, votes or `metrics.json` yourself.
This skill is the whole process for the run, so start no other planning or execution skill beside it.

## The run

1. `start --name "<project>"`, with the user's own message on standard input, unchanged:

   ```sh
   python3 <this skill's folder>/scripts/scrum.py start --name "Tool library" <<'REQUEST'
   <the user's message, word for word>
   REQUEST
   ```

2. **Backlog.** Fill in `.scrum/PRODUCT_GOAL.md` and write every card the request needs in
   `.scrum/PRODUCT_BACKLOG.md` (see below). Read both once against the request, sentence by sentence, and correct them. Nobody else
   checks the plan.
3. `poker`. Three cheap agents vote once on all cards. The command takes the middle vote and asks again only where they are
   far apart. With three cards or fewer there is no vote; you put the numbers on the cards.
4. `sprint US-1 US-2 --goal "..."`. Choose the smallest set that gives a user something complete to use, highest
   priority first.
5. `brief US-1 US-2 --roles design`. One builder gets the stories that change the same files, because each new agent has to learn
   the project first. Groups are built one after another. Roles, only where the work needs them:
   `design` for screens, `security` for sign-in, private data or public access, `ai`, `operations`, and for
   documents `domain`, `legal`, `privacy`.
6. `review US-1 US-2`, then `done US-1 US-2 -- <test command>`. One independent reviewer reads the change.
   `done` runs the tests and refuses without an approving review of the code as it is now. Findings go back to the builder that made
   it; do not repair them yourself. After two repairs, `return` the stories.
7. `check`. One agent that built nothing uses the running product. What it finds decides the next backlog.
8. **Review and retrospective.** In the Sprint's file, write what the check showed. Turn every finding that must be fixed into a card with its
   `Origin`, and correct, add or remove other cards. Then look at what failed a review or was found late, and change
   one to three lines in `.scrum/DEFINITION_OF_DONE.md`, which every later agent gets. Change nothing when nothing went wrong.
9. `close`. It freezes the figures, refreshes the records page and says whether the goal is met. If it
   is not, start the next Sprint in the same turn.

`status` shows where things stand, for example in a new session.

## Cards

A story is something a person can do when it is finished, through every layer it needs. Setup, tests, sample data and the
README belong to the first story that needs them. Most small products need three to six stories.

```text
### US-1

| Title | Priority | Points |
| --- | --- | --- |
| Reserve a plot | - | - |

As a gardener on my phone, I want to reserve a free plot, so that nobody else plants there.

1. Each plot shows "Free" or "Reserved by <name> until <date>". Only a free plot has a "Reserve" button.
2. A name of 1 to 60 characters is needed. Otherwise "Enter a name of up to 60 characters" appears and nothing changes.
3. The plot is reserved for 30 days: on 3 March it says "until 2 April".
4. When someone else was faster, "Plot 7 was just reserved by Ana" appears and Ana keeps it.

Origin: request
```

- Write three to seven criteria that two people testing apart would judge the same: exact words, limits, dates and results.
- Think through one ordinary week of use before you fill in the five likely failures. Each becomes a criterion on the card named
  beside it. The builder turns criteria into tests, so what is on no card is probably not tested.
- `Origin` is `request`, or `Sprint 1 check, F2` for something the check found.
- When the request has two readings, choose the one that serves every person in it and write it under "Assumed".

## Boundaries

- A run may edit files, commit on its own branch and run programs in the project. Pushing, deploying, messages, spending and
  deleting the user's work need the user's permission. Never record a person as attending or approving something.
- Ask only before `start`, and only what would change the goal and what the project cannot answer.
- Finish with a short report in plain words: how to start it, what works, what was assumed, what the last check found and
  did not get repaired, the retrospective's changes, and the path of `.scrum/dashboard/index.html`.

## Other requests

- **Resume:** run `status` and carry on. **Plan only:** stop after `poker`. **Review or retrospective only:** steps 7 and 8.
- **One step or one story:** say that Scrum adds little and just do it, unless the user wants the records.
- **Documents, an ordinary chat, or a host without agents, Git or Python:** read [other work](references/other-work.md).
- **Questions about Scrum itself:** read [Scrum here](references/scrum.md).
- **Legal or privacy work:** read [legal workflows](references/legal-workflows.md).
