# User story cards

Every story is a card in `.scrum/PRODUCT_BACKLOG.md`, in this format and order. Keep the
headings and labels as they are: the records command reads them.

```text
### US-1

| Title | Priority | Points |
| --- | --- | --- |
| Borrow a tool | 8 | 3 |

**User story**

As a member standing at the tool shelf, I want to borrow a tool from my phone, so that I
can take it home without waiting for a volunteer.

**Acceptance criteria**

1. The page lists each tool with its name, photo and state: "Available", "On loan" or
   "Being repaired". Only an available tool has a "Borrow" button.
2. Borrowing asks for a membership number of exactly six digits. Anything else shows
   "Enter the six digits on your membership card" and lends nothing.
3. After borrowing, the tool shows "On loan", and the member sees the return date, 14 days
   from today, written like "Tue 12 May".
4. If two members borrow the same tool at once, the first gets it. The second sees "Someone
   has just borrowed this" and the list refreshes.
5. If the connection drops, the page says "Not borrowed. Check your connection and try
   again" and keeps the number that was typed.

Origin: initial
Depends on: none
Assumptions: 14 days is our guess; the user did not set a loan period
```

## Write the whole first backlog before Sprint 1

This is the most demanding part of the work, and everyone who builds or checks relies on it.

1. For each person the request mentions, walk through what they do from beginning to end:
   how they arrive, what they enter, what they see, what they wait for, what they do when
   something changes, and what another person does with the result.
2. Turn each thing a person can do into a story. Cover every need in the request, including
   the ones planned for later Sprints. Do not leave a later story as a title or one line. Setup, sample data
   and database work are not cards: they are tasks inside the first story that needs them,
   and that story's points include them.
3. Write the acceptance criteria so that two people testing separately would agree on pass or
   fail. Between them, cover what applies:
   - what is entered, its exact format, and which parts are required;
   - what appears afterwards: exact states, wording, order and calculations;
   - limits, and what happens just below, at and above them;
   - wrong, missing or duplicate input, and the message shown;
   - failure part-way, two people acting at once, and nothing to show yet;
   - who may see or do it, and who may not.
4. Most stories need four to eight criteria. A story that needs many more is usually two.
   Do not pad: leave out a criterion that could not fail or that repeats the Definition of
   Done.
5. Replace vague words. "Works well on phones" becomes "no sideways scrolling at 320 pixels
   wide, and every button is at least 44 pixels high".
6. Read all the cards together. Fix criteria that contradict each other, states with two
   names, and information that one story needs and no story collects.

For a document, the reader is the person and the criteria say what the document must answer,
from which source and in what form: "gives the notice period in days and cites the section".

## Fields

- **Priority** and **Points**: numbers from [Planning Poker](planning-poker.md), never your own.
  Leave a dash until the votes are in, then copy what the records command prints. Priority runs
  from 1 to 8, where 8 means the result is no use without it. Points run from 1 to 8; split
  anything larger. Use the same points in `metrics.json`.
- **Origin**: `initial`, or `added in refinement, Sprint N` with what led to it.

## Later changes

At each refinement, re-read the cards for the next Sprint against what the last one showed
and correct them. New needs become new cards in the same format. Do not reuse an ID, and do
not weaken a criterion of a story that is being built or checked.
