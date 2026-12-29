# Sprint 2

Goal: Add and remove tools from the catalogue through a working /manage page

| Story | Title | Points | State | Note |
| --- | --- | --- | --- | --- |
| US-5 | Manage the tool catalogue | 5 | done | `python -m pytest tests/ -v`: ============================== 30 passed in 0.31s ============================== |

## Review

What works now, as the check showed:
The /manage page is live and working. Anyone can add a new tool (1–60 characters); duplicate names (case-insensitive) and blank names are rejected with the correct messages. Every tool in the catalogue has a Remove button. Clicking Remove on an available tool removes it immediately; clicking Remove on a borrowed tool shows "Cannot remove a borrowed tool" and leaves the tool in place. All five stories across both sprints — catalogue view, borrow, return, overdue, and manage — work end-to-end. 30 tests pass in 0.31 s. Data persists across server restarts. No must-fix findings.

What changed in the backlog because of it:
Nothing. The backlog is now empty; the product goal is fully met.

## Retrospective

What went well, with evidence:
The backend belt-and-suspenders guard on the remove route (`WHERE id=? AND borrower_name IS NULL`) correctly blocked a crafted direct POST to remove a borrowed tool, independent of the template, as confirmed by the check's direct-POST test.

What cost time or went wrong, with evidence:
The first review of US-5 caught that the Remove button was hidden for borrowed tools, requiring one repair cycle. The root cause was a template condition that prioritised showing borrow status over always showing the Remove button — a UI assumption that the criteria did not support.

What changed in DEFINITION_OF_DONE.md because of it, or why nothing did:
Nothing changed. The existing DoD rule about links to unbuilt routes (added after Sprint 1) already points builders toward shipping only what is complete; the review process caught this finding before the check. No new rule is needed.
