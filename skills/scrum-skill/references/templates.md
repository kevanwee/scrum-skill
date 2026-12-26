# Adaptable artifact templates

Read/copy only records needed by the current operation. Persist them in the project's
chosen record directory. Fields labelled proposed/pending are not approvals.

## Product and Sprint backlog

Product Goal: future outcome, user and boundary. State and decision provenance.
Ordered items, each with a card in the [story card format](story-card.md): title, voted priority and
points, user story, acceptance criteria, origin, dependencies and assumptions. Preserve existing item IDs.
Sprint backlog: one Goal (why), selected items (what), delivery tasks (how),
owned files, dependencies, failed attempts, current plan and next integration action.

## Story

Use the [story card format](story-card.md). Also keep, where they help:
Conversation: actual clarification, assumptions and responsible decision-maker.
Confirmation: observable happy/negative/boundary scenarios, evidence and scope.
Estimate/uncertainty: Developers' forecast, labelled agent-estimated when agents made it.
Story points: number/null; unestimated/agent-estimated/agreed state; method, actual
participants/votes, reference item, decision/source/date and estimate-change history.
Use [estimation guidance](estimation.md); never invent Planning Poker or treat null as zero.

## Shared Definition of Done

Product/organization quality requirements, acceptance evidence, integrated behavior,
required reviews/checks, documentation and recovery appropriate to scope. Record the
version, accountable reviewers and evidence source; source merge/acceptance/release
are separate. Tailor rather than transplant a legal or frontend project's safeguards.

## Sprint Planning

Run by (agents, or the people who took part); retrospective changes applied; Product
Goal; one Sprint Goal; why/what/how; parallel work and assumptions; selected slices/dependencies/estimates; DoD version; deferred scope and
open decisions. Developers own their plan; PO owns backlog ordering and value.
Capture original scope baseline, selected story IDs/point snapshots and capacity
assumptions; preserve revisions when items are added, removed, split or reestimated.

## Daily adaptation

Goal progress and evidence, plan changes/next action, impediments/owners, decisions
needed. Update the board when an agent returns; no separate meeting or status report.

## Sprint Review

Run by; actual feedback, if any; Goal; integrated revision/DoD; Done outcomes and
demonstration evidence; changed circumstances; backlog adaptation. Unfinished items
are status/return-to-backlog, not an Increment demo. Include applicable release state.
Freeze completed-Sprint DoD-only velocity and explicit scope/completion snapshot;
keep carryover IDs and scope deltas, unknown history and actual feedback distinct.

## Retrospective

Run by; what helped/hindered, from the Sprint's evidence; disproved assumptions; quality/collaboration/DoD;
what went well; one to three changes, the file each one changed and how to tell if it helped; inspect previous changes.
Keep this separate from product feedback in Review.

## Evidence, impediments and decisions

Test cases, in EVIDENCE.md: case number, story, criterion, test case written before the build, kind
(normal/negative/boundary), expected result. What was observed, by whom and with what proof is in
the checker's own file in `checks/`.
Impediment: observed obstacle, impact on Goal, owner, next action, needed-by/status.
Decision: question/options, accountable decision-maker, actual decision/source/date,
consequence. Label choices agents made within the goal as agent decisions. Distinguish defects, evidence gaps and pending judgments.

## Handoff and fresh-session prompt

Handoff: date/timezone, active Sprint/items, changed paths/revision, tests/evidence,
decisions, open issues/owners, needs and next action. LATEST: current state in a few
lines and exact newest record links. Master prompt: applicable instructions, record
map, Goal/DoD/current plan, last evidence, authorization/decisions, open issues and the
next useful step. Do not copy private records into public commits/issues.
