---
name: sprint-plan
description: Use when a goal is too large for one session and has to be cut into user stories, when the user asks for a backlog, story cards, estimates, Planning Poker or a Sprint plan, or when an existing backlog has to be put in order. Not for a small product that one session can build.
license: MIT
---

# Sprint plan

Turn a goal into story cards in order of value, and choose the first Sprint. The script `scrum.py` of `scrum-skill` keeps the records in
`.scrum/` and ends every answer with the next step. Run it from the project folder. When it answers "Not done", do what it names.

1. Start, with the user's own message unchanged on standard input:

   ```sh
   python3 <the scrum-skill folder>/scripts/scrum.py start --name "Garden plots" <<'REQUEST'
   <the user's message, word for word>
   REQUEST
   ```

2. Fill in `.scrum/PRODUCT_GOAL.md`. Walk through what each person does from beginning to end, and what they need to know a day or a
   week later. Then write every card the request needs in `.scrum/PRODUCT_BACKLOG.md`. Read both once against the request,
   sentence by sentence. Nobody else checks the plan.
3. `poker` checks the cards and puts them in order. You put the numbers on the cards. Only when the user wants
   Planning Poker, or the order is really in doubt, `poker --vote` lets three cheap agents vote.
4. `sprint US-1 US-2 --goal "..."`. Choose the smallest set that gives a user something complete to use.

If the user wanted only a plan, stop after step 3 and show it. Otherwise go on with `sprint-build`.

## Cards

A story is something a person can do when it is finished, through every layer it needs. Setup, tests, sample data and the
README belong to the first story that needs them.

```text
### US-1

| Title | Priority | Points |
| --- | --- | --- |
| Reserve a plot | 8 | 3 |

As a gardener on my phone, I want to reserve a free plot, so that nobody else plants there.

1. Each plot shows "Free" or "Reserved by <name> until <date>". Only a free plot has a "Reserve" button.
2. A name of 1 to 60 characters is needed. Otherwise "Enter a name of up to 60 characters" appears and nothing changes.
3. The plot is reserved for 30 days: on 3 March it says "until 2 April".
4. When someone else was faster, "Plot 7 was just reserved by Ana" appears and Ana keeps it.

Origin: request
```

- **Priority** is what people lose without it: 8, the result is no use; 5, someone is let down; 3, they can work around it; 1, they would hardly notice.
  **Points** compare effort and risk: 1, 2, 3, 5, 8. Split anything larger.
- Write three to seven criteria that two people testing apart would judge the same: exact words, limits, dates and results. What is on no
  card is probably neither built nor tested.
- `Origin` is `request`, or `Sprint 1 check, F2` for something a review found.
- When the request has two readings, choose the one that serves every person in it and write it under "Assumed".
