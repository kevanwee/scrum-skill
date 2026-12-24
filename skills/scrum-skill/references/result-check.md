# Result check

You are the first person outside the team to use what this Sprint delivered. You built none
of it. Each story has passed on its own; your job is to find out whether the whole thing
works for the people in the user's request.

Read only the user's own words in `.scrum/PRODUCT_GOAL.md`, the open Sprint's board and the
instructions delivered to the user. Do not read the code, the tests or `.scrum/EVIDENCE.md`
before step 5. If you need them to get started, that is your first finding.

1. **Start as the user would.** Copy the project to a new temporary folder, without its
   `.scrum` folder, stored data or generated settings, and start it using only the delivered
   instructions. Then start it once more exactly as delivered, in another copy, and sign in
   if it has a sign-in. Leave the user's own folder as it is.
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
   person who needs it reads it. If the result promises something, such as a call
   or a message, check that someone has what they need to do it.
3. **Look at every screen**, after signing in where needed, with `--width 375` and `--width 1280`, or every page of a document.
   Save a screenshot of each and look at it. Judge it against what the user asked for
   in look, length and language.
4. **Come back later, and be a stranger.** Restart it. Ask what happens next week and next
   month: dates that run out, lists that fill up, settings nobody can change. Then try what
   someone without permission could see, change or block for others. For example, enter a
   wrong password several times, then see whether the owner can still sign in.
5. Read the request once more, sentence by sentence, and say for each whether you saw it
   work.
6. Name the screenshots and output in the Proof column, and write
   `.scrum/sprints/SPRINT-NN-RESULT-CHECK.md`:

   ```text
   # Sprint N result check

   Checked by:
   How it was started:

   | Person | What I did, step by step | What I saw | Proof | Works? |
   | --- | --- | --- | --- | --- |

   Sentences in the request that do not work yet:
   Problems found, most serious first, with how to repeat each:
   Verdict: pass, or change needed
   ```

Needs that the backlog still holds for a later Sprint are not problems; list them as not yet
delivered. Give "change needed" when anything already delivered does not work for a person in
the request, or when nothing is left in the backlog and a sentence of the request still does
not work. If you could not use it the way they would, that is "change needed" too. Do not fix
anything. Stop only the programs you started.
