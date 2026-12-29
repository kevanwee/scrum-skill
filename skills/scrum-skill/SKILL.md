---
name: scrum-skill
description: Use when the user asks for Scrum, Sprints or an agile way of working, or wants an idea taken to a finished, checked product in rounds. Call it with no arguments unless the user typed some; it works from the user's own message, so do not restate or extend the request.
license: MIT
---

# Scrum Skill

Build something that works, let someone who did not build it use it, and let what they find decide what happens next. That is a
Sprint. The user is the Product Owner. Do not wait for a date, a meeting or an answer.

## Choose the size first

| What you see | Do this |
| --- | --- |
| One small change | Just do it. Say that Scrum adds nothing here |
| You can hold the whole product in this session, which covers most small sites, tools and documents | **The short loop** below. No stories, points or extra builders |
| The user asks for a backlog, stories or a team; or the work has several separate areas, such as sign-in, scheduling and reporting for different people; or it goes on over several sessions | Use `sprint-plan`, then `sprint-build` |

When in doubt, take the short loop. More agents cost more and lose more in the handover.

## The short loop

1. **Think it through as the people in it.** For each person: what they come to do, and what they need to know a day or a week
   later, such as who has something, until when, and what to do next. Then name five things real use will bring that the
   request does not mention. Write both down in a few lines and build for all of them.
2. **Build it yourself**, a failing test before the code for each rule that could be wrong. Write a README that starts, uses and
   tests it on a computer with nothing installed. Open each screen once and look at it at phone width. Commit.
3. **Use `sprint-review`.** A separate agent uses a clean copy of what you committed.
4. **Repair** what must be fixed: a test that shows it, then the repair, then commit. Look for the same mistake elsewhere.
5. Review again only when something had to be fixed. Stop after three reviews in all, and tell the user what is still open.

Use `sprint-retro` when the same kind of mistake came up twice, or when the project goes on after this.

If a skill named here is not installed, read its `SKILL.md` in the folder beside this one. This is the whole process for the
run, so start no other planning or execution skill beside it.

## Finish

- Before the report, look in the project folder for data that testing left behind, and stop every program you started.
- A run may edit files, commit in the project and run programs. Pushing, deploying, messages, spending and deleting the
  user's work need the user's permission. In a project with commits on `main`, work on a new branch.
- Report in plain words: how to start it, what works, what you assumed, what the last review found and is still open, and whether
  that review was made by a separate agent. The reviews are in `.scrum/reviews/`.

For questions about Scrum itself, or a host without agents, Git or Python, read [Scrum here](references/scrum.md) or
[other work](references/other-work.md).
