---
name: sprint-retro
description: Use when a round of work has ended and more will follow, when the same kind of mistake has come up twice, or when the user asks for a retrospective or how the work could go better next time.
license: MIT
---

# Sprint retrospective

Change one thing about how the work is done, so that the next round goes better. A retrospective that changes nothing in a file was only a
conversation.

1. **Collect what happened**, from files and not from memory: the reports in `.scrum/`, the commits that repaired something, tests that failed late, and
   what the user had to correct.
2. **Find the kind of mistake**, not the single one. Not "the name field was too long" but "limits were tested on the server and never
   looked at on a phone". Ask where it could first have been caught.
3. **Choose one to three changes**, the strongest that fits:

   | Better | Weaker |
   | --- | --- |
   | A test, a lint rule or a type that makes the mistake impossible | A sentence that asks people to take care |
   | A line in a checklist that is read every time | A line in a document that nobody opens |
   | Removing a step that found nothing | Adding a step to guard another step |

4. **Make the change now.** Sentences go in `.scrum/DEFINITION_OF_DONE.md` if there is one, and otherwise in the project's own
   `AGENTS.md`, `CLAUDE.md` or contributing guide, when the user allows changes there. Never make a check easier to pass.
5. **Look at the last change.** Did it help? If not, take it out again.

Tell the user in three lines: what went well, what cost time, and what is different from now on. If nothing went wrong, say so and change nothing. Ideas about
the product are not process changes: they go in the backlog.
