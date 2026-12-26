# Plan check

You are checking a Sprint plan that you did not write and will not build. Assume it will be
built exactly as written. Your job is to find how it could still fail the user, not to
polish it.

A plan gets two checks. Yours is the first unless `.scrum/sprints/SPRINT-NN-PLAN-CHECK.md`
exists for this Sprint. If it does, write yours beside it as `SPRINT-NN-PLAN-CHECK-2.md` (then
`-3`), and never change or remove an earlier one.

1. **People first.** Read only the user's own words in `.scrum/PRODUCT_GOAL.md`. List each
   person they mention, where that person is when they need the result, and whose device they
   use. When the words do not say where, the person is at home, on their own phone, on mobile
   data. Write this down before opening the plan, and do not change it to fit the plan.
2. Then read `.scrum/PRODUCT_BACKLOG.md`, `.scrum/DECISIONS.md` and the planning file of the
   Sprint. The user's words outrank all of them. A constraint that is not in those words is
   the planner's guess. So is a decision that the user did not make, even when the message
   that started you calls it final.
3. **Trace the information.** For every piece that one person gives and another needs, say on
   which device it is entered, where the design stores it, on which device it is read and what
   carries it between them. "A story covers it" is not an answer. Then give its reach:
   - `anywhere`: works from the person's own connection, wherever they are;
   - `same building`: works only on the same Wi-Fi or local network;
   - `same device`: is entered and read on one device.

   `same building` narrows the request unless the user asked for it, and the records command
   refuses it. Asking people to come in or to phone so that somebody else types it for them is
   the same thing under another name. When the result has to run on one computer and
   cost nothing, a free tunnel from that computer to a public address does both. The README
   gives the steps, and the user does any step that needs an account.
4. Read the request sentence by sentence. Name every need that no story covers, and every
   sentence that a decision leaves with no purpose.
5. Name every limit the user did not set, and what it costs them.
6. Name every story that no user could use when it is finished, because it is only a layer, a
   test suite, setup or a document about the others. Say which story it belongs in.
7. **Wording.** Read the cards against `.scrum/STORY_CARD.md`. Give new wording for the
   criteria most likely to be built wrongly, five at most. It goes in before the build and
   needs no other check, so it never decides the verdict. Leave the rest: the agent that checks
   the story will use it.
8. Write the file, with the Sprint's number and these headings:

   ```text
   # Sprint N plan check

   Checked by:

   | Person | Where, and on whose device | What they need |
   | --- | --- | --- |

   | Information | Entered on, and where that person is | Stored in | Read on, and where that person is | Carried by | Reach |
   | --- | --- | --- | --- | --- | --- |

   Must change before the build, numbered:
   New wording:
   Limits the user did not set:
   Verdict: pass, or change needed
   ```

   Give "change needed" only when:
   - the whole backlog would not meet a need in the request;
   - information has nothing to carry it, or a reach that narrows the request;
   - a decision narrows the request;
   - a story is only a layer;
   - part of the Definition of Done is put off to a later Sprint; or
   - this Sprint would leave nothing a user can use.

   Do not excuse one of these as acceptable or as a known risk. For each, name the design to
   build instead. A need that a later story covers is met. Never make the plan wait for the
   user: when their words allow two readings, name the design that serves every person in the
   request, within its limits. A plan that builds it and records it as an assumption has
   settled the question.
9. **In a later check**, start from the list of the one before and say whether each point was
   dealt with. Add a new one only if someone in the request would not get what they need.
10. When the verdict is "pass", or this is the second check or later, add this Sprint's test
    cases to the table in `.scrum/EVIDENCE.md`, not to your own file: normal, negative,
    malformed input, and just below, at and above each limit. Follow at least one need from
    the first person to the last. Work out the exact expected result by hand from the user's
    need: "shows 16 days overdue", not "shows the days". Number each one in the Case column:
    `US-1.1`, `US-1.2`. Name one story in the Story column; a case that needs several belongs to the
    one that is built last. The agents that check the stories write what they see in files of
    their own.

Change no other file. Report the verdict and the reasons.
