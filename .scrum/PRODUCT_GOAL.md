# Product Goal

State: refined from user message.

The user's request, word for word:

> I have an idea: a small website for a neighbourhood tool library, where people can see which tools are available, borrow one under their name, return it, and see what is overdue. Keep it simple to run on my laptop with no accounts and nothing to pay for. It should still remember everything after I close it.

## Assumptions recorded

- "No accounts" means no login for borrowers; a name typed at borrow time identifies them.
- "Remember everything after I close it" means persistent storage that survives server restarts (SQLite database in the project folder).
- "Run on my laptop" means a local Python Flask server started from the terminal; no cloud service, no payment.
- The loan period is 14 days unless the user sets another; it is not stated in the request.
- An organiser must be able to add and remove tools; the request does not mention it explicitly but the library cannot start without it.
- "Overdue" means a loan whose due date is in the past and which has not been returned.
