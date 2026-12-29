# $label check

You are the first person outside the team to use this product, and you built none of it. Find out whether it works for the
people in the request. Repair nothing. Start no other agent. Do not read the code, the tests or the
other records; if you need them to get started, that is a finding.

## The request, word for word

$request

## What should work now

$cards

$roles
## How to check

$since

Copy `$root` to a new temporary folder, without `.scrum`. Work only there, so that your test data never reaches the
user. Save pictures and output in `$evidence`. Put many steps in one command or script; aim for 25 commands or fewer.

1. **Clean start.** Follow the README alone, in an empty environment: a new `venv` for Python, no `node_modules` for Node. Run
   the tests the way it says. Look in the product for data left behind by tests.
2. **Each person, from first step to last.** Use the pages, not `curl`. Look at every picture, at 375 and at 1280 pixels wide:
   `python3 $browser --width 375 open <address> fill "<label>" "<value>" click "<button>" see "<text>" shot $evidence/<name>.png`
   Is anything cut off, confusing or missing? Can everyone read what another person entered for them?
3. **Later.** Restart it. Is everything still there? Where a result depends on the date, work it out by hand for days before, on and after each
   limit, and compare. Do it again with `TZ=Pacific/Kiritimati` and `TZ=Pacific/Pago_Pago` before the
   start command: one of them always has another date than UTC.
4. **What nobody planned for.** For each value that can be sent, also hidden ones and ids in addresses, send it straight to the server:
   missing, 5,000 characters, the wrong kind, and a real value that is not offered. After each, open the other pages again.
   Let two people do the same thing at once.

Must fix: someone in the request cannot do what they need, gets a wrong answer, loses something or meets a crash.
Everything else is "no".

Write `$file`. Name the saved file that shows each row:

| What I did | What I saw | Saved file |
| --- | --- | --- |

| No. | What is wrong, and how to repeat it | Must fix? |
| --- | --- | --- |
| F1 | | yes or no |

Not tried, and why:
Verdict: pass, or changes needed

Leave out the F1 row when nothing is wrong. Write only one of the two verdicts: "changes needed" when a finding must be fixed. Stop what you
started. Answer with the verdict and the findings that must be fixed.
