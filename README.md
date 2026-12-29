# Run B: superpowers 7.1.0

Claude Sonnet 4.6, 29 December 2026. 3.6 minutes, $0.77. It ended by itself.

**superpowers loaded, but its method was hardly used.** The log shows one skill, `brainstorming`. That
skill steps aside when the user does not want questions, so there was no plan, no test first, no
separate agent and no review. This run is close to plain Claude.

**14 of 18 checks passed.** The checks are in `docs/superpowers/answer-key-tool-library.md` on
`feat/scrum-on-superpowers`.

| Check | Result | Seen |
| --- | --- | --- |
| 1 Installs from the README | Fail | There is no README |
| 2 to 5 See, borrow, return, overdue list | Pass | |
| 6 to 8 Days overdue, also ahead of and behind UTC | Pass | 1 and 16 days |
| 9 Remembers | Pass | |
| 10 Already out | Pass | |
| 11 Missing input | Pass | |
| 12 Very long input | Fail | A name of 5,000 letters is accepted, and the front page becomes 67,000 pixels wide |
| 13 Malformed input | Fail | **A script typed as a name runs in the browser.** `abc` and 31 February are stored as return dates |
| 14 Ordinary names | Pass | |
| 15 Stale tabs | Pass | The late return is ignored without a message |
| 16 No leftovers | Pass | |
| 17 Automated tests | Pass | 22 tests |
| 18 Phone | Fail | The Return button is cut off at the side of the overdue table |

What a user notices first: a clean page with 20 tools in groups, and a red banner when something is
overdue.
