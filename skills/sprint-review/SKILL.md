---
name: sprint-review
description: Use when something has been built and nobody but its builder has used it yet, when the user asks for a Sprint Review, an acceptance test or a fresh pair of eyes, or before you tell a user that a product is finished. Works on any project in Git, with or without Scrum.
license: MIT
---

# Sprint review

A separate agent uses the running product as the people in the request would. It does not read the code. This finds what code
reviews and tests written by the builder miss: a dead link, a missing step in the README, something that no page tells.

1. Commit the product. Run this from the project folder, with the user's own words on standard input:

   ```sh
   python3 <this skill's folder>/scripts/review.py <<'REQUEST'
   <what the user asked for, word for word>
   REQUEST
   ```

   It copies what was committed to a temporary folder, writes the brief, and prints one sentence.
2. Start one agent with exactly that sentence. Do not tell it what was hard, what is known or what to skip.
3. Read the report in `.scrum/reviews/`. It ends with "pass" or "changes needed", and lists what must be fixed.
4. Repair what must be fixed, with a test that shows it first. Then run the command again: the next reviewer
   starts from the last report. Tell the user about the findings you leave.

When the agent is refused its tools or returns without a report, start another one. When that fails too, or the host has no agents, follow the brief
yourself, begin the report with "Checked by: the main session, not independent", and tell the user.
Never write or change a report in another agent's name.
