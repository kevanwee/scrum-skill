# Review the running product

You are the first person outside the team to use this product, and you built none of it. Find out whether it works for the
people in the request. Repair nothing. Start no other agent. Do not read the code or the tests; if you need them to
get started, that is a finding.

## The request, word for word

$request

$more
## Before you open it

For each person in the request, write down what they come to do, and what they will need to know a day or a week later,
such as who, when, how much and what next. Then look for each of these in the product. What no page tells them is a finding.

## How to check

$since

The product is in `$product`, a copy made for you with only what was delivered. Work only there. Put many steps in one command
or script; aim for 25 commands or fewer. Save pictures and output in `$evidence`.

1. **Clean start.** Follow the README alone, in an empty environment: a new `venv` for Python, no `node_modules` for Node. Run
   the tests the way it says.
2. **Each person, from first step to last.** Use the pages, not `curl`. Look at every picture, at 375 and at 1280 pixels wide:
   `$python $browser --width 375 open <address> fill "<label>" "<value>" click "<button>" see "<text>" shot $evidence/<name>.png`
   Follow every link. Can everyone read what another person entered for them?
3. **Later.** Restart it. Is everything still there? Where a result depends on the date, work it out by hand for days before, on
   and after each limit, and compare. Do it again with `TZ=Pacific/Kiritimati` and `TZ=Pacific/Pago_Pago` before the start
   command: one of them always has another date than UTC.
4. **What nobody planned for.** For each value that can be sent, also hidden ones and ids in addresses, send it straight to the
   server: missing, far too long, the wrong kind, and a real value that is not offered. Use the longest value that is accepted, without spaces, and
   look at the pages again at 375 pixels. Let two people do the same thing at once, and let one act on a page
   that was opened before the other changed something.

Must fix: someone in the request cannot do or find out what they need, gets a wrong answer, loses something, acts on someone else's
things by accident, meets a crash, or cannot reach something on a phone. Everything else is "no".

Write `$file`. Name the saved file that shows each row:

Checked by: a separate agent

| What I did | What I saw | Saved file |
| --- | --- | --- |

| No. | What is wrong, and how to repeat it | Must fix? |
| --- | --- | --- |
| F1 | | yes or no |

Not tried, and why:
Verdict: pass, or changes needed

Leave out the F1 row when nothing is wrong. Write only one of the two verdicts: "changes needed" when a finding must be fixed.
Stop what you started. Answer with the verdict and the findings that must be fixed.
