# Tool library

## The request, word for word
I have an idea: a small website for a neighbourhood tool library, where people can see which tools are available, borrow one under their name, return it, and see what is overdue. Keep it simple to run on my laptop with no accounts and nothing to pay for. It should still remember everything after I close it. Use scrum with a team of agents. Take it from this idea to a finished, tested website in this folder. I am going out, so decide anything open yourself and do not wait for me.

## How it is built
Who uses it, where, and on what device:
Neighbours sharing tools in a small community. They open a browser on any device connected to the same laptop (phone, tablet, another laptop on the same Wi-Fi). No accounts, no login.

What is built, and with what:
A Python Flask web application backed by an SQLite database file. No npm, no build step. HTML pages rendered with Jinja2 templates, styled with plain CSS. The SQLite file (library.db) lives in the project folder and persists all data between restarts.

How it starts on a clean computer:
1. `pip install flask` (only dependency)
2. `python app.py`
3. Open http://localhost:5000 in a browser

Test command:
`python -m pytest tests/ -v`

Assumed, because the request does not say:
- Loan period is 7 days; a tool overdue after 7 days.
- Any neighbour can return any tool — no name check (trust system, no accounts).
- Seed data: a small set of common tools is added on first run so the page is not blank.
- A /manage page (linked from the footer, no password) lets anyone add or remove tools.
- Tool names are unique (case-insensitive).

Likely failures: the five things real use will bring that the request does not mention, most likely
first. Each line names the failure and the story with the criterion that prevents it.

1. Two neighbours borrow the same tool at the same moment — one should win and the other see a clear message. US-2, criterion 4.
2. A neighbour clicks Borrow then submits the form with an empty name — the app should reject it without breaking. US-2, criterion 3.
3. The server is stopped and restarted — all borrows must still be there. US-1, criterion 6.
4. A tool has been out for ten days with no visual sign — neighbours cannot tell it is overdue. US-4, criteria 1-2.
5. Someone tries to remove a tool from the catalogue while it is borrowed — the tool must not disappear. US-5, criteria 5-6.
