---
name: sprint-build
description: Use when a Sprint has been planned with sprint-plan and its stories have to be built by separate agents, or when a project with a .scrum/metrics.json has to be resumed.
license: MIT
---

# Sprint build

You are the Scrum Master: you run the commands of `scrum.py` in the `scrum-skill` folder, start the agents it names, and do not build or
repair stories yourself. It writes each agent's instructions into a file. Give an agent exactly the sentence it prints. `status` says where
things stand, also in a new session. Do not write reviews, checks, votes or `metrics.json` yourself.

1. `brief US-1 US-2 --roles design`. One builder gets the stories that change the same files. Groups are built one after another.
   Roles, only where the work needs them: `design`, `security`, `ai`, `operations`, `domain`, `legal`, `privacy`.
2. `review US-1 US-2`, then `done US-1 US-2 -- <test command>`. One separate agent reads the change. `done` runs the tests and refuses
   without an approving review of the code as it is now. Findings go back to the builder. After two repairs, `return` the stories.
3. `check`, when every story is done or returned. This is the `sprint-review` of the running product.
4. In the Sprint's file, write what the check showed. Every finding that must be fixed becomes a card. Then follow
   `sprint-retro`; its change goes in `.scrum/DEFINITION_OF_DONE.md`, which every later agent gets.
5. `close`. It freezes the figures, refreshes `.scrum/dashboard/index.html` and says whether the goal is met. If not, start the
   next Sprint in the same turn with `sprint-plan`, step 3.

When an agent is refused its tools, start another one. If that fails too, do the work from the same file, write "Checked by: the main
session, not independent" where it asks who checked, and tell the user.

For legal or privacy work, read [legal workflows](references/legal-workflows.md).
