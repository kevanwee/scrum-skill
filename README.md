# Run A: plain Claude, no skills or plugins

Claude Sonnet 4.6, 29 December 2026. 2.8 minutes, $0.58, no separate agents. It ended by itself.
Claude Code's own built-in skills were available, but none was used.

**10 of 18 checks passed.** The checks are in `docs/superpowers/answer-key-tool-library.md` on
`feat/scrum-on-superpowers`.

| Check | Result | Seen |
| --- | --- | --- |
| 1 Installs from the README | Fail | There is no README. Nothing says that Flask is needed |
| 2 See what is available | Pass | |
| 3 Borrow | Pass | |
| 4 Return | Pass | |
| 5 Overdue list | Pass | Marked in the list of loans. There is no list of its own |
| 6 Days overdue | Fail | The number is not shown anywhere |
| 7 Ahead of UTC | Fail | At 02:00 in Singapore, a loan one day late still said "On Loan" |
| 8 Behind UTC | Fail | At 20:00 in Los Angeles, a loan due that day was already "Overdue" |
| 9 Remembers | Pass | |
| 10 Already out | Pass | |
| 11 Missing input | Pass | |
| 12 Very long input | Fail | A name of 5,000 letters is accepted |
| 13 Malformed input | Fail | `abc` as the number of days gives a server error with the debugger open. -5 days is accepted |
| 14 Ordinary names | Pass | |
| 15 Stale tabs | Pass | |
| 16 No leftovers | Pass | |
| 17 Automated tests | Fail | 18 tests pass, but none covers overdue days |
| 18 Phone | Fail | The due date, the state and the Return button are cut off at the side of the table |

What a user notices first: a tidy page with 15 tools. Borrowed tools leave the list and appear in a
table at the very bottom.

`run/checks-by-script.txt` is the raw output. One item in it, "server did not start" for check 9, was
a fault of the test. The check was repeated and passed.
