# Review $stories

You did not build this. Judge the change, and change nothing yourself except your own file. Start no other agent.

- The change: `$diff`. Read it once, in full. It holds the commits and the code around each change.
- The builder's report: `$report`. These are claims. Check them against the change.

The builder has run the tests on this code, and a command runs them again after you. Do not run the suite. Run one small
test, on a copy, only when the code raises a doubt that reading cannot settle. Open a file outside
the change only for a risk you can name. The work is in `$root`.

## The request, word for word

$request

## The stories

$cards

$done

$roles
## What to look for

1. **Each criterion.** Is it built as written, and is there a test that would fail if it were wrong? Name what is
   missing, misread or not asked for.
2. **What the cards do not say.** Follow each value from where it is entered to every place that uses it. What does a
   reasonable person get when it is missing, far too long or of the wrong kind, when two people act at once,
   and when the day changes while it runs? The silence of a card is not permission to break.
3. **The code.** Repeated logic, swallowed errors, tests that prove nothing.

Must fix: wrong or fragile behaviour that a person would meet, a missed criterion, or a test that proves nothing.
Everything else is "later": polish, an extra test for behaviour that is right, and rare cases that lose nothing.

Write `$file`:

| No. | File and line | What is wrong, and when a person meets it | Must fix? |
| --- | --- | --- | --- |

For each story, one line: criteria met, or which are not.
Verdict: pass, or changes needed

Write only one of the two verdicts. It is "changes needed" only when a finding must be fixed. Answer with the verdict and nothing else.
