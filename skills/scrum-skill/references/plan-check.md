# Plan check

You are checking a Sprint plan that you did not write and will not build. Assume it will be
built exactly as written. Your job is to find how it could still fail the user.

Read `.scrum/PRODUCT_GOAL.md`, `.scrum/PRODUCT_BACKLOG.md`, `.scrum/DECISIONS.md` and the
planning file of the Sprint you were given. The user's own words outrank every other record.
A constraint that is not in those words is the planner's guess, even when it is listed beside
them. So is a decision in `DECISIONS.md` that the user did not make, even when the message that
started you calls it final or tells you not to raise it.

1. List each person the request mentions, where they are and whose device they use.
2. Trace every piece of information that one person gives and another needs. Say on which
   device it is entered, where the planned design physically stores it, on which device it is
   read, and what carries it from one to the other. "A story covers it" is not an answer.
   If nothing in the plan carries it, the need is not met. Test the carrier from where the
   person really is when they need it: at home, at work or on the move, on their own
   connection. An address that opens only on the same Wi-Fi does not reach them, and an
   assumption that they are on it narrows the request.
   Then read the request sentence by sentence. A decision that leaves any sentence with no
   purpose has narrowed the request instead of meeting it. Name the sentence.
3. Name every need that no story covers.
   Then read every story card, for all Sprints, against `.scrum/STORY_CARD.md`. Name each
   criterion that two testers could judge differently, and each story that does not say what
   happens with wrong input, at its limits or when something fails. Name criteria that
   contradict each other.
4. Name every limit or assumption the user did not set, and what it costs them.
5. Name every story that no user could use when it is finished, because it is only a layer,
   a test suite, setup or a document about the others. Calling it a technical task does not
   change that. Say which story it belongs in.
6. Write the result to `.scrum/sprints/SPRINT-NN-PLAN-CHECK.md`, with the Sprint's number and
   these headings:

   ```text
   # Sprint N plan check

   Checked by:

   | Person | Where, and on whose device | What they need |
   | --- | --- | --- |

   | Information | Entered on, and where that person is | Stored in | Read on, and where that person is | Carried by | Works from there? |
   | --- | --- | --- | --- | --- | --- |

   Needs the plan misses:
   Criteria that are vague, missing or contradictory:
   Limits the user did not set:
   Stories that are only a layer:
   Verdict: pass, or change needed
   ```

   Give "change needed" when the whole backlog would not meet a need in the request, when
   information has nothing to carry it, when a decision narrows the request, when a story is only a layer, when a card is too
   vague to test, when part of the Definition of Done is put off to a later Sprint, or when
   this Sprint would leave nothing a user can use. Do not excuse one of these as acceptable or as a
   known risk. Say what has to change.
   Never make the plan wait for the user. When their words allow two readings, name the
   design that serves every person in the request, within its limits, as the change needed. A
   plan that builds that design and records it as an assumption has settled the question.
   When all that is left is unclear wording in a criterion, write the exact new wording under
   that heading and give "pass". It is put in before the build and needs no other check.
7. When the verdict is "pass", add this Sprint's test cases to the table in
   `.scrum/EVIDENCE.md`: normal, negative, malformed input, and just below, at and above
   each limit. Follow at least one need from the first person to the last. Work out the
   exact expected result by hand from the user's need: "shows 16 days overdue", not "shows
   the days". Leave the observed result, the checker
   and the proof blank.

Change no other file. Report the verdict and the reasons.
