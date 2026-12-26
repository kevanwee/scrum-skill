# Sprint 1 retrospective

State: completed
Run by: agents

## Did the previous changes help

None to inspect (this is Sprint 1).

## What went well

- End-to-end skeleton delivered in one Sprint: public form, auth, and schedule view all working and checked by independent agents.
- Design brief written early (in parallel with US-1 build) prevented a wasted build cycle on US-3.
- Plan check caught two must-fix issues before any code was written (remote access via tunnel, and language accessibility), saving rework.
- Seed data guard (`COUNT(*) == 0` before seeding) prevented a data-wipe bug that was caught and fixed before the story was marked Done.

## What slowed or broke work, with evidence

- **CSS architecture conflict (cost: 1 extra check cycle on US-3)**: Two separate palette systems coexisted — `style.css` with `--navy/--amber/--teal` and `dashboard.css` with the brief's `--color-ink/--color-accent`. This caused 5 of the 6 design violations found in check 1 of US-3. Root cause: builder used its own variable names rather than the brief's exact names, then dashboard.css added different names rather than updating the shared sheet.
- **SVG shape deviation (cost: 1 more check cycle)**: After the CSS fixes, the SVG icon still used circles instead of the brief's path elements. The fix agent put in a different icon variant rather than copying the brief's exact code.

## Changes for Sprint 2

| Change for next Sprint | File changed | How we will know it helped |
| --- | --- | --- |
| Engineering agents must add a "CSS architecture" instruction: use the custom properties already in `style.css` or add new ones only to `style.css`, never create a parallel palette in a new file. | `.scrum/roles/engineering.md` | No new palette files created in Sprint 2; design check passes first time on any new screen. |
| When implementing an exact design spec (SVG, palette, layout from DESIGN_BRIEF.md), copy the code verbatim — do not adapt or substitute. | `.scrum/WORKING_RULES.md` | No "wrong variant" findings in Sprint 2 design checks. |
