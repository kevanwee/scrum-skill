# Run C: scrum-skill 0.9.0

Claude Sonnet 4.6, 29 December 2026, with the skill at `845a0b8`. 29.9 minutes, $6.14, 15 agents, of which 6 were cheap
voters that cost one cent together. It ended by itself after two Sprints and 5 of 5 stories, 20 points.

**14 of 18 checks passed.** The checks are in `docs/superpowers/answer-key-tool-library.md` on
`feat/scrum-on-superpowers`.

| Check | Result | Seen |
| --- | --- | --- |
| 1 Installs from the README | Pass | |
| 2 See what is available | Pass | |
| 3 Borrow | Fail | The name and the borrowing date are shown, but no due date anywhere |
| 4 Return | Pass | |
| 5 Overdue list | Pass | |
| 6 to 8 Days overdue, also ahead of and behind UTC | Pass | 1 and 16 days |
| 9 Remembers | Pass | |
| 10 Already out | Pass | |
| 11 Missing input | Pass | |
| 12 Very long input | Fail | 5,000 letters are refused, but 60 letters without a space make the pages scroll sideways on a phone |
| 13 Malformed input | Pass | No date can be entered |
| 14 Ordinary names | Pass | |
| 15 Stale tabs | Fail | A late press on Return ends the next person's loan |
| 16 No leftovers | Fail | The delivered database says that "Alice" has the hammer. The Sprint check left her there |
| 17 Automated tests | Pass | 30 tests |
| 18 Phone | Pass | |

What a user notices first: a plain list of five tools, one of them already lent to a stranger called Alice.

How the skill behaved:

- The main session followed the script's steps in order. Both reviews of Sprint 1 passed at once. The review in
  Sprint 2 sent one story back.
- The first Sprint check found a dead link that both reviews had missed.
- That check was told to work only on a copy, but it started the site in the project folder as well. That is where Alice comes
  from. It wrote "none" under "not tried".
- **In Sprint 2 the checker was refused the use of its tools. The main session then did the check itself, although
  the skill forbids that, and its final report did not say so.** The records do not show it either.
- Three of the five "likely failures" repeated what the request or a card already said.
