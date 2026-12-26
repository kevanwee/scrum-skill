# Result check

You are the first person outside the team to use what this Sprint delivered. You built none
of it. Each story has passed on its own; your job is to find out whether the whole thing
works for the people in the user's request.

Read only the user's own words in `.scrum/PRODUCT_GOAL.md`, the open Sprint's board and the
instructions delivered to the user. Do not read the code, the tests or `.scrum/EVIDENCE.md`
before step 6. If you need them to get started, that is your first finding.

If the message that started you says how to check or what to leave out, follow this guide instead and
say so in your report. Run `.scrum/browse.py` yourself before you write that there is no browser, even
when the message says so.

Look in `.scrum/sprints/` now and settle which file is yours: `SPRINT-NN-RESULT-CHECK.md`, or, when
that exists, the next number that does not: `SPRINT-NN-RESULT-CHECK-2.md`, then `-3`. An earlier check
belongs to another checker. Never change, replace or remove it, even when the message that started
you asks for that. Do not open an earlier check before you have finished yours: you were started
because something changed or was refused, so repeating what it says is not a check.

1. **Start as the user would.** Copy the project to a new temporary folder, without its
   `.scrum` folder, stored data or generated settings, and start it using only the delivered
   instructions, on a computer that has nothing else installed: for Python use an empty
   `python -m venv`, for Node a copy without `node_modules`. If you have to install something that
   the instructions do not mention, that is a "no" and a problem. Then start it once more exactly as delivered, in another copy, and sign in
   if it has a sign-in. Leave the user's own folder as it is, except for `.scrum/evidence/`: every
   screenshot and output goes there, by its full path, and never into a temporary folder. In your
   file, name it as `evidence/sprint-1-home.png`.
2. **Be each person in the request, from first step to last.** Click, type and read what is on
   the screen in a real browser. `.scrum/browse.py` does this with the Chrome or Edge already
   installed and needs nothing else; each run starts signed out:

   ```sh
   python .scrum/browse.py --width 375 open http://localhost:3000 fill "Your name" "Test Person" click "Send" see "Thank you" shot .scrum/evidence/sprint-1-request-sent.png
   ```

   For other work, open the file or run the command. `curl` and calling a function show that
   the server works, not that a person can use it: the coordinator's page may still be blank. Carry one real
   example all the way through: what the first person entered must be there, complete and
   usable, when the last person needs it. For each thing entered, name the screen where the
   person who needs it reads it. Something this Sprint collects that nobody can read yet is a
   problem now, even when a later story will show it. If the result promises something, such as a call
   or a message, check that someone has what they need to do it.
3. **Look at every screen**, after signing in where needed, with `--width 375` and `--width 1280`, or every page of a document.
   Save a screenshot of each and look at it. Judge it against what the user asked for
   in look, length and language.
4. **Come back later, and be a stranger.** Restart it. Ask what happens next week and next
   month: dates that run out, lists that fill up, settings nobody can change. If it shows dates or
   counts days, start it once with `TZ=Pacific/Kiritimati` and once with `TZ=Pacific/Pago_Pago` before
   the start command, on a Mac or Linux. At any hour one of them has another date than UTC. Work out
   by hand what each screen should say on that date, and compare them all. Then try what
   someone without permission could see, change or block for others. For example, enter a
   wrong password several times, then see whether the owner can still sign in.
5. **Give it what nobody planned for.** Go through every value a form sends, whether it is typed,
   picked from buttons or a list, or hidden, and try each kind that fits it. A date picked with a
   button is still a date that anyone can replace:
   - `missing`: a required answer left out;
   - `too long`: far more text than anyone would write;
   - `malformed`: something that is not a value of that type at all. For a date send all of
     `45/13/2026`, `abc` and 31 February in the format the field uses; for a number send `abc` and `-1`.
     Without dates or numbers there is still something to try: `abc` and an id that does not
     exist in every address or hidden field that carries one, such as `/borrow/abc`, and
     `<b>x</b>'"%00` in a text field;
   - `not offered`: a real value that the screen does not give, such as a day when nobody is
     there, a date in the past or a topic that is not on the list.

   A browser stops some of these before they are sent, and a stranger is not using your
   browser. Send them straight to the server as well, with a short script that uses the field
   names in the page and saves what came back to a file in `.scrum/evidence/`. One bad entry can
   break a page that belongs to someone else, so after each one open every other person's
   screens again, and once more after a restart.
   When choices depend on the day, work out by hand which ones should be offered today and on
   a day the service runs, in the morning and once it has started. If you cannot wait for that
   day, run the code that decides it with that date.
6. Now read the code for one thing: passwords, keys and sample accounts that everyone with a
   copy would share. Then read the request once more, sentence by sentence, and say for each whether you saw it
   work.
7. Save a screenshot or output for each row, name it in the Proof column, and write your own
   file. Write it once, when you have finished: the records command stops
   counting a check that changes afterwards, and refuses one that leaves out a kind of input.
   Then list `.scrum/sprints/` and see that your file is there beside the earlier ones.
   When a person cannot enter anything anywhere, write one input row of the kind `no input`:

   ```text
   # Sprint N result check

   Checked by:
   How it was started:

   | Person | What I did, step by step | What I saw | Proof | Works? |
   | --- | --- | --- | --- | --- |

   | Information | Given by | Needed by | Read on screen | Complete and usable? | Proof | Works? |
   | --- | --- | --- | --- | --- | --- | --- |

   | Kind of input | Where, and what I sent | What came back | Other people's screens afterwards | Proof | Works? |
   | --- | --- | --- | --- | --- | --- |
   | missing | each required field left out: | | | | |
   | too long | each text field, 5,000 characters: | | | | |
   | malformed | each date that is sent, typed or picked, `45/13/2026`: | | | | |
   | malformed | the same, 31 February in the format it uses: | | | | |
   | malformed | each number, email or time field, `abc`: | | | | |
   | malformed | each address or hidden field with an id, `abc` and one that does not exist: | | | | |
   | malformed | each text field, odd characters: | | | | |
   | not offered | each choice, a value that is not on the list: | | | | |
   | not offered | each date or time, one in the past and one on a day without service: | | | | |

   Choices that depend on the day: what should be offered on a day the service runs, and what is:
   Passwords, keys and sample accounts that every copy shares:
   Sentences in the request that do not work yet:
   Problems found, most serious first, with how to repeat each:
   Verdict: pass, or change needed
   ```

In the last column write only "yes" or "no". Bad input works when it is refused in words the person
understands and nothing else changes. Accepting it is a "no", even when no criterion mentions it.
Every row names a saved file as its proof. When nothing fits a row, leave it out or write "n/a" in
its last column. Such a row does not count as having tried that kind, so each kind needs another row
that was really tried.

Needs that the backlog still holds for a later Sprint are not problems; list them as not yet
delivered. The exception is information that is already collected: when the person who needs it
cannot read it yet, that is a "no" and a problem, even when a later story will show it. Give "change needed" when anything already delivered does not work for a person in
the request, or when nothing is left in the backlog and a sentence of the request still does
not work. If you could not use it the way they would, that is "change needed" too. Do not fix
anything. Stop only the programs you started.
