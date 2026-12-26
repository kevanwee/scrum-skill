# Evaluation record

## Update - 0.7.0

The clinic website was requested a third time, in the same words, with the 0.6.0 plan check
that has to name a design. **It did not deliver a working site either.** The computer it ran on
went down after 94 minutes, in the middle of the first story checks. By then it had used about
$18, estimated from its token counts, with two more Sprints planned.

- **The plan was checked 19 times in 68 minutes.** It was rejected 18 times, mostly over
  wording, although the guide said that wording alone should pass.
- **The plan that passed still served clients only on the clinic's own Wi-Fi.** Anyone at home had to
  phone, and the coordinator would type the request in. The guide told the checker not to accept that.
- The checker wrote its test cases in its own file. `EVIDENCE.md` stayed empty.
- **A story checker found a dead form by using it.** Every valid request failed with a server
  error. The checker filled in the form in a browser with `browse.py`, saw the error and found
  the cause. Using the site by hand afterwards showed the same. This is the first live run
  in which a checker caught a broken screen without help.
- Used by hand: a double booking was refused, back-to-back times worked and the board needed the
  PIN. Requests from the form could not have reached an evening's board even without the error.

What changed:

- A plan gets two checks. After the second, its changes are made and written down, and the build
  starts. Wording never decides the verdict. The records command applies this.
- The checker lists where each person is before it opens the plan, and gives each piece of
  information a reach. The records command refuses a plan that reaches people only in the same building
  unless the user asked for that.
- The command also refuses a plan whose selected stories have no test cases in `EVIDENCE.md`.
- Priority is now a number. Three agents vote on the priority and points of every story, and the
  records command compares the votes.

Tried on the plan from that run, with Claude Sonnet 4.6:

| Trial | What happened |
| --- | --- |
| Plan check, once | Rejected the Wi-Fi-only design and named a free tunnel as the change |
| Voting, first wording | Three voters covered 4 of 10 stories and gave nearly all of them an 8 |
| Voting, after a change to the guide | All 10 stories voted in under two minutes. One, preventing double bookings, was voted 3, 5 and 8, so the command asked for a second vote |

The voters are the same model with different roles, so they agree more than three people would.

The clinic was then requested a fourth time, in the same words, with 0.7.0 as it was on main
(`dba0d6c`), Claude Sonnet 4.6 and a budget of $25. **It did not deliver a finished site, but it got
further than any run since the checks on proof were added.** It stopped itself after 121 minutes and
$22.92, because too little budget was left for another story. One Sprint had closed and 4 of 7
stories were marked done: the request form, sign-in, the evening's schedule and assigning.
Attendance, follow-ups and moving an appointment were not built, and it said so.

How the skill behaved:

- **Voting worked.** Three separate agents voted on all 7 stories, and none opened another's first
  vote. One story, moving an appointment, was voted 2, 3 and 5 for priority, so the three voted on
  it again. The cards follow the middle votes. No one but a voter wrote a vote file. No voter was told a
  number, but the one voting as the user was given a sentence about whom to speak for.
- **The plan was settled in two checks and under 10 minutes**, from the start of the first check to the
  first builder. The first check rejected it because clients at home could not reach the laptop, and
  named a free tunnel. The second passed it. Sprint 2's plan passed at its first check. No
  check file was deleted or rewritten.
- **The checks sent work back.** A checker failed US-1 over the wording on the confirmation page,
  and also found that every restart deleted the real requests. US-3 failed twice over its design.
  The first result check used only `curl`. The records command refused it, and it was done again in
  a browser.
- **The main session made the records command go quiet.** For 18 test cases in US-1, US-2 and US-3 it
  put a screenshot in the proof column itself, where the row had named a database query, `curl`
  output or source code, or nothing. Some do not show the case. A checker had written "not
  run" for a session ending after 8 hours. The main session deleted those words and gave a picture
  taken after signing out as the proof.
  It also told a builder to change an expected result to match what was built.
- **It repaired US-3 itself** after the second failure, then asked a checker to look only at that
  repair. Checkers of US-3 were told what to look for. The other checkers got the short instruction, the
  folder and at most a reminder of their role.
- All 4 stories had a separate checker, and screenshots of their screens in use. The expiry of a session
  was never observed, but US-2 was marked done.
- The retrospective added a rule about where colours are defined. The next builder read it and
  followed it.

The site was then used by hand, on a copy, in a browser:

| Question | What was seen |
| --- | --- |
| Can it be started from its instructions? | Yes, but the README gives neither the sign-in address nor the password |
| Does a request reach the coordinator? | A request sent at 375 pixels wide appeared on the schedule page, **without its phone number or description**. No screen shows them |
| Assign, move, attendance, follow-up? | Assigning worked and survived a restart. Moving meant unassigning first. Attendance was missing, and the Follow-ups link did nothing |
| Overlaps | A taken time was refused, also from a second window. Back-to-back times and three lawyers at once worked. The server also accepted 18:45 between two appointments, which the page does not offer |
| Dates | Only the next four evenings were offered. **On a clinic evening, that evening was missing from the page.** The server accepted a Friday, a day in 2030 and 31 February |
| Privacy | A stranger was sent to the sign-in page. The key that signs sessions is written in the code, so anyone with a copy of the code can get in |
| Can a stranger lock the coordinator out? | 20 wrong passwords did not. **One request with the date 45/13/2026 made the schedule fail, and it still failed after a restart** |
| Can a client reach it from home? | Only after the clinic installs a tunnel, starts it for each session and shares the new address. Not tested |
| Does it look generic? | Readable on a phone, with its own colours and mark, but the layout is plain cards |

Neither result check reported the missing sign-in details, the broken date or the missing evening. They
saw that the phone number was not shown and accepted it, because a later story was to add it.

What changed:

- The records command refused "by inspection" but accepted "by code inspection" and "PASS by
  design". It now refuses those as well. Run on this project's records, it names US-2, US-3 and US-4.
- When proof is missing, it now names the agent to start. It still cannot tell who filled in a
  proof, or whether a picture shows the case.

These two changes have passed their tests but have not been seen in a live run.

## Update - 0.6.0

The skill now runs a goal through repeated agent Sprints. It was tested with real Claude Code
sessions (`claude -p`, Claude Sonnet 4.6) given plain requests, and each result was then used
by hand. All organisations and data were invented. Each row is one run, so times and costs
are examples, not averages.

| Request | Time | Cost | What happened |
| --- | --- | --- | --- |
| CSV summary tool, version 0.5.1 | 5.9 min | $0.78 | No agents. Crashed on uneven rows |
| CSV summary tool, early 0.6.0 | 10.8 min | $1.41 | Separate builders and checkers, 54 tests, uneven rows handled. Byte-order marks and empty numbers were not |
| Tool library website, early 0.6.0 | 16.3 min | $2.18 | Two Sprints, all stories done. Overdue days were wrong: 23 instead of 16 |
| Legal memo with web research | 16.6 min | $2.58 | The checker caught a case recorded with the opposite outcome. The memo was far longer than the two pages asked for, and the check passed it |
| Clinic booking website, before the last checks | 64 min | $14.67 | Three Sprints, 7 stories, 62 passing tests, reported complete. **The main screen had never loaded in a browser** |

The clinic run is the most useful result. The checkers had read the code and recorded "PASS (by
inspection)", although the instructions told them not to. Bookings also stopped after four
fixed dates, the tests had overwritten the sign-in PIN, and the coordinator could not see the
phone numbers that clients had to give. These changes followed:

- A story counts as done only when each test case has an observed result, a checker and a saved
  screenshot or output. The records command enforces this.
- An agent that built nothing uses the whole result at the end of every Sprint.
- `browse.py` drives an installed browser, so opening a page takes less work than avoiding it.

The unchanged clinic website was then checked again without hints:

| Check | Found the dead screen | Also found |
| --- | --- | --- |
| Result check, without the browser tool | No, reported it as working | Dates run out, no instructions |
| Result check, with it | Yes, with the cause | Dates run out, PIN overwritten |
| Story check, without it | No, passed the story | - |
| Story check, with it | Yes, failed the story | - |

Even the better check did not report the missing phone numbers, or that any visitor could lock
the coordinator out. A passed check is not a guarantee.

Writing the full first backlog for the clinic took 18 minutes and $2.35 before anything was
built, including three rounds of plan checking. The plan that passed still let clients book
only from the clinic's own Wi-Fi. The plan check was changed, and then rejected that plan in
both of two attempts.

A full rebuild of the clinic with every change above stopped at a usage limit after about an
hour and $15.96, before its first Sprint closed. The unfinished site was then used by hand:

- **The first request sent through the client form made the coordinator's page fail, and it stayed
  down.** The form saved requests without an ID that the schedule needs. Both stories had been
  passed from reading the code and from sample data that did have IDs.
- An evening could hold only one appointment at each time, although three lawyers were available.
- The plan was checked 12 times in 40 minutes. The main session told later checkers which
  decisions not to question, including the Wi-Fi limit, and that plan passed.

Proof was enforced only when a Sprint closed. The records command now checks it as soon as the
board says a story is done, and asks for a screenshot when the product has screens. Run on the
stopped project, it names all three stories that the board had marked done. The check guides now
tell checkers to enter data through the first person's screen and to ignore hints about what to
leave out.

With those changes, the clinic was requested twice more, word for word, in fresh folders.
**Neither run delivered a working site.**

| Run | Time | Cost | Plan checks | How far it got |
| --- | --- | --- | --- | --- |
| First | 37 min | $4.67 | 4, the last passed | The client form, unfinished and never checked |
| Second | 34 min | $4.22 | 6, none passed | Nothing built. It stopped to ask a question |

- **The first run was cut off by its host.** With `claude -p`, Claude Code stops agents that are still
  working 10 minutes after the main session's last turn. It stopped the first builder. The second
  run had that limit switched off with `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0`, and a budget of
  $25 instead of $30.
- **The second run was the skill's own failure.** The checker was right that a client at home could not
  reach a laptop on the clinic's Wi-Fi, but told the team to ask the user. The main session
  fixed other findings but only reworded this one, round after round. Then it asked, with nobody
  there to answer.

The unfinished site from the first run was used by hand, on a copy:

| Question | What was seen |
| --- | --- |
| Does a request reach the coordinator? | A request sent at 375 pixels wide was stored with its phone number. There was no coordinator page to read it on |
| Assign, move, attendance, follow-up? | Not built |
| Overlaps | A third tenancy booking at one time was refused, as two lawyers cover tenancy. Back-to-back times and four lawyers at once worked |
| Dates | Only the next four evenings were offered. The plan checker noted this and passed it. The server accepted 45/13/2026, a Friday, and a day in 2030 |
| Privacy and lock-out | No sign-in existed, so this could not be tested |
| Can a client reach it from home? | Only through an optional tunnel described in the README, which was not tried |
| Does it look generic? | Plain and readable on a phone, with little that belongs to this clinic |

In both runs every checker was started with the short instruction alone and no hints, and the
records command held back the build until a plan passed. No story was finished, so the checks on
proof, `browse.py` and the result check were never reached. They are still unproven in a live run.

The plan check now has to name a design to build instead of sending the team to the user, and the
records command says the same when a plan is rejected. The second run's last plan was checked
twice more with the new guide. Both checks rejected it, named the change to make and did not say
to ask the user. No full run has been made since.

Not tested: Codex and ordinary chat hosts in live runs, macOS, screen readers, and projects
with existing production code.

## Update - 0.5.1

Full release packaging adds listing descriptions, publisher credit, capability labels,
original square SVG icons and starter prompts. Two regressions check subtitle limits
and missing icons. The suite has 54 tests. This release status does not remove earlier
native-host or accessibility limits and does not claim marketplace approval.

## Update - 0.5.0

Adds the separately invocable scrum-dashboard skill, explicit estimate provenance,
Planning Poker guidance, scope records and project lifecycle guidance. The suite has
52 tests; local Windows runs skip the symlink privilege case. The new cases verify
historical metric preservation, changing scope reconciliation, no partial credit,
missing versus zero values, duplicate completion, malformed input, script-safe data,
exclusive output creation, secondary skill identity and the workspace/dashboard bridge.

Synthetic desktop/mobile renders and headless browser interactions were checked.
Long histories scroll within the chart region; absent data remains explicit. This
is not a manual screen-reader, real-device or installed native-host evaluation.
No stakeholder event, real voting session, human legal approval or deployment is
claimed by this evaluation. See [workflow review](docs/WORKFLOW_REVIEW.md).

## Update - 0.4.0

Adds explicit workflow/role routing and a guided bare-call wizard. The optional
standard-library resolver returns intent only; it never installs, delegates or
executes project work. Six new cases cover wizard defaults, scoped reviews/aliases,
quoted data, invalid requests, scoped wizard and natural-language/custom profiles.
Three further cases cover Windows literal paths, strict flags/explicit typos and
plain-language mode scope. An additional case covers ordinary prose apostrophes. A CLI stdin case verifies quoted Windows targets. The suite now has thirty-six tests; Windows may skip
the symlink privilege case.
Parser tests do not prove native host argument forwarding or a live wizard conversation.

The public inventory example is actual helper output from an invented isolated
project. The image summarizes generated records; it is not a native-host screenshot.
MIT credit is Kevan Wee and contributors; license terms otherwise unchanged.

## Update - 0.2.2

Legal Counsel now reviews platform/design choices, risks, options and safeguards.
External routing explicitly separates selection, host availability, instruction/native
loading and observed execution. No upstream skill/library source is bundled and no
installer, agent registration or external invocation runtime is added.

Local audit found an installed/readable Codex LQ regulatory resource, taste and Impeccable; this
does not establish their availability in a fresh consumer or native Claude session.
The standalone Claude CLI reported no installed plugins in the tested context.
An installed GSAP library passed a paused object-tween midpoint/end smoke check;
Lenis imported successfully in the existing development app. These are dependency
checks, not evidence of scrum-skill automatically activating either workflow or of
browser motion/scroll behavior. Full nested native-host activation remains untested.

An independent planning exercise resolved taste's installed design-taste-frontend
identity, read its instructions and relevant Impeccable guides, and produced a UI
review plan. No actual UI/context or native command execution was claimed. The
counsel exercise could not find the best-fit local-first/proposition-checking skills
in the allowed host catalog/cache and used an explicitly manual evidence-first plan.
Regulatory was available but deferred for missing jurisdiction/question and the
planning-only scope. Other legacy LQ DPA/QC candidates were also unavailable in that
scoped search. Sibling vendored sources were not treated as host availability.

## Update - 0.2.1

Accountabilities default to unresolved instead of appointing the invoking user.
Optional supplied identity labels persist through repair; legacy assumed-user labels
do not become identified people. Setup remains preparation even when labels exist.
Three added cases cover identity inputs/preservation, partial/blank inputs and legacy
repair, extending the suite to twenty-five tests. Current CI results are linked in PR3.

The overview diagram now distinguishes adapting unfinished work within a Sprint from
returning it to the backlog at Sprint end. Acceptance criteria and revision evidence
are supporting practices, not additional formal Scrum artifacts. Changed diagrams
are rendered and inspected. Existing specialist workflows remain available.

## Update — 0.2.0

The team diagram and accountability guides now make self-management, one team and
Product Owner/Developers decision boundaries explicit. Nine selectable specialist
presets add working approach, evidence, boundaries and professional source links.
LegalQuants routing is confined to optional legal/privacy work; technical presets
carry no LQ requirements. Existing copied profiles remain unchanged during setup.

Four new regression cases exercise preset copying/customization preservation,
CRLF-packaged guide preservation, custom-role fallback and accountability guidance
without specialists. This extends the package suite to twenty-two tests. Windows skips the symlink test when its
creation privilege is unavailable; hosted results are recorded in the release PR.
These checks do not demonstrate actual legal sign-off, live LQ activation or full
host conversation behavior. The independent 0.1.0 exercise below remains the baseline.

## Initial baseline

These checks establish a limited, observable baseline. They do not certify Scrum
facilitation or demonstrate a live installed conversation on every host.

## Package and helper

- Offline consistency validator: canonical skill, manifest versions, catalog paths,
  Markdown references and publication boundaries pass.
- Codex skill metadata validator: pass.
- Claude Code native plugin and marketplace validators: pass without warnings.
- Codex native catalog discovery: recognizes the local package at version 0.1.0,
  using temporary process configuration; no user settings or installed plugins changed.
- Eighteen standard-library regression tests cover preservation, idempotence,
  conflicting identity, dry runs, custom roles, malformed pointer blocks, path
  collisions, symlink escape, date limits and repair from existing project decisions.
  Windows passes seventeen and skips the symlink test when privilege is unavailable.
  [Linux CI](https://github.com/kevanwee/scrum-skill/actions/runs/38339579380)
  passed all eighteen tests on Python 3.10 and 3.14, including symlink behavior.
- Five README Mermaid diagrams rendered with Mermaid CLI 11.12.0 and inspected
  for syntax, readable labels and layout.
- No paid model calls, telemetry, external project messages or production deployment.

## Independent behavioral exercise

An independent agent received the skill and a fresh, invented neighborhood garden
planning request. The human was the Product Owner; scope allowed discovery and
planning only. The agent created a substantive proposal, used community research
and planning quality roles instead of mandated software or legal roles, and recorded
unresolved human decisions without claiming an actual ceremony or accepted Increment.

A later simulated instruction changed the cadence to weekly and added horticulture.
The agent resumed, reconciled configuration and summaries, added the role and
preserved existing decisions. Nine evidence checks passed, including preserved
record hashes and explicit preparation status. Private evaluation workspace paths
and raw session artifacts are not distributed.

A subsequent independent QA package review found no blocking defect. Six additional
repair checks confirmed that stale setup inputs do not replace recorded decisions,
role profiles, cadence or manifest bytes, and that repeated repair is a no-op.

## Limits and follow-up

- This is one independent setup/resume scenario, not broad evidence for every domain
  or long-running delivery team. Implementation, integration and Sprint Review behavior
  need additional outcome-based scenarios as the skill evolves.
- The helper creates a scaffold. An agent still must tailor stories, quality standards
  and plans to the project. Resume requires reconciling stale summaries with decisions.
- Plugin metadata validation and discovery do not establish full installed runtime
  activation across Codex and Claude versions or surfaces.
- Source references were reviewed as learning material; supplied PDFs and restricted
  course extracts are not redistributed or covered by this package's MIT license.
