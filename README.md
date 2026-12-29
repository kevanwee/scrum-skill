# Run B2: superpowers 7.1.0, with its method asked for by name

An extra run. The request adds "Use superpowers: write a plan and carry it out with subagent-driven development.",
because run B used almost nothing of superpowers.

Claude Sonnet 4.6, 29 December 2026. 26.6 minutes, $5.79, 15 agents (one of them on Opus). It ended by itself. The log
shows brainstorming, writing-plans, subagent-driven-development and finishing-a-development-branch.

**10 of 18 checks passed.** The checks are in `docs/superpowers/answer-key-tool-library.md` on
`feat/scrum-on-superpowers`.

| Check | Result | Seen |
| --- | --- | --- |
| 1 Installs from the README | Fail | There is no README |
| 2 See what is available | Pass | |
| 3 Borrow | Fail | No page shows who has a tool or when it is due, until it is overdue |
| 4 Return | Pass | |
| 5 Overdue list | Fail | A loan counts as overdue from the exact time of day on its due date, as "0 days" |
| 6 Days overdue | Pass | 1 and 16 |
| 7 Ahead of UTC | Fail | 0 and 15 instead of 1 and 16 at 02:00 in Singapore |
| 8 Behind UTC | Fail | Listed as overdue on the evening of its due date |
| 9 Remembers | Pass | |
| 10 Already out | Pass | |
| 11 Missing input | Pass | |
| 12 Very long input | Fail | A name of 5,000 letters is accepted, and the overdue page becomes 81,000 pixels wide |
| 13 Malformed input | Pass | No date can be entered |
| 14 Ordinary names | Pass | |
| 15 Stale tabs | Fail | A late press on Return ends the next person's loan |
| 16 No leftovers | Pass | |
| 17 Automated tests | Pass | 30 tests |
| 18 Phone | Fail | The overdue page scrolls sideways |

What a user notices first: a tidy list of 20 tools that does not say who has the ones that are out. Dates look like
`2027-01-12T12:00:00.766844`.
