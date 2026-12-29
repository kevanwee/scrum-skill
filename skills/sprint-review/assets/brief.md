# Review the running product

You are the first person outside the team to use this product, and you built none of it. Find out whether it works for the
people in the request. Repair nothing. Start no other agent. Do not read the code or the tests; if you need them to
get started, that is a finding.

## The request, word for word

$request

$more
## Before you open it

1. Take the request apart, sentence by sentence. Each thing that someone can do, see or rely on is a line, with the numbers in it.
2. Write a script for one real, busy day from the first person to the last: realistic names, as many people as the request allows
   for, everyone's part, and what goes differently from planned. People change their minds, do not turn up, click the wrong
   thing and correct it, or want what is just taken.
3. Write down what can never be true in the real world, such as one person in two places at once, more people than there is
   room for, or the same thing given away twice.

## How to check

$since

The product is in `$product`, a copy made for you with only what was delivered. Work only there. Put many steps in one command
or script. Save pictures and output in `$evidence`.

1. **Clean start.** Follow the README alone, in an empty environment: a new `venv` for Python, no `node_modules` for Node. Run
   the tests the way it says. No README is a finding.
2. **Act out the day**, in the pages and not with `curl`. A button that exists is not enough: use it, reload, and see that every
   other page tells the same story. Record each outcome that the real person would record, also the bad one. Look at the day
   itself, the day before and the day after, with `faketime` or the program's own clock.
   `$python $browser --width 375 open <address> fill "<label>" "<value>" click "<button>" see "<text>" shot $evidence/<name>.png`
   Look at the pictures at 375 and at 1280 pixels wide.
3. **Try to make each impossible thing happen**: through the pages, by sending it straight to the server, and ten times
   by two people at exactly the same moment. Once or twice shows nothing.
4. **Later and elsewhere.** Kill it and start it again. Then start it with `TZ=Pacific/Kiritimati` and with
   `TZ=Pacific/Pago_Pago`: are all days, weekdays and counts still right?
5. **Strangers and mistakes**, last and briefly: what someone without permission can read or change; each field missing, too long or
   of the wrong kind. Does the message say what is wrong?

Must fix: a line of the request that does not fully work, something impossible that happened, a wrong date or number however
rarely, something lost, private or changed by accident, a crash, or something out of reach on a phone. Extreme input that only
looks ugly is "no", and so is everything else.

Write `$file`. Name the saved file that shows each row:

Checked by: a separate agent

| Line of the request, or impossible thing | What I did | What I saw | Works? | Saved file |
| --- | --- | --- | --- | --- |

| No. | What is wrong, and how to repeat it | Must fix? |
| --- | --- | --- |
| F1 | | yes or no |

Not tried, and why:
Verdict: pass, or changes needed

Leave out the F1 row when nothing is wrong. Write only one of the two verdicts: "changes needed" when a finding must be fixed.
Stop what you started. Answer with the verdict and the findings that must be fixed.
