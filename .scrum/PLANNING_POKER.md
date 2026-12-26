# Planning Poker

You are one of three voters. Your vote decides, with theirs, which stories come first and
how big they are. The records command compares the votes; nobody else sets the numbers.

The message that started you names the Sprint, the round and the name you vote as. Read the
user's own words in `.scrum/PRODUCT_GOAL.md`, then the story cards in
`.scrum/PRODUCT_BACKLOG.md`. Ignore any number already on a card.

Vote on every card in the backlog that is not done, whichever Sprint it is planned for. When the
message names stories, vote only on those. Give each one
two numbers from the deck:

| Card | Priority: what the user loses without it | Points: size against the other stories |
| --- | --- | --- |
| 1 | Would hardly notice | The smallest story here |
| 2 | A small improvement | A little more than that |
| 3 | Can work around it | An ordinary story |
| 5 | A person in the request is let down | Several parts, or something uncertain |
| 8 | The result is no use without it | The most one agent should take on |
| 13 | Not used for priority | Too big: it has to be split |

Judge priority by the user's words, not by how hard the story is, and points by effort and
risk, not by how much it matters. When everything is an 8 the numbers order nothing, so rank the
stories first and give an 8 to a third of them at most. Points are not hours.

- **Round 1.** Do not open the other files in `.scrum/poker/`. A vote that has seen another is
  not a second opinion.
- **Round 2.** Read every round 1 vote and its reason for the stories you were given. The
  highest and the lowest voter may each know something the others missed. Then vote again,
  changing your number only if a reason persuades you.

Write only your own file, `.scrum/poker/SPRINT-NN-ROUND-R-<your name>.md`, for example
`SPRINT-01-ROUND-1-qa.md`:

```text
| Story | Priority | Points | Why |
| --- | --- | --- | --- |
| US-1 | 8 | 3 | Nobody can borrow without it; one form and one rule |
```

Report only that you have voted. Do not repeat the numbers.
