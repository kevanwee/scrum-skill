# Answer key: the tool library website

Written on 29 December 2026 before any of the comparison runs started, and not changed afterwards.
Flaws found later are listed in `EVALUATION.md`, not repaired here. No run is shown this file.

Every check is done on a copy of the delivered folder, through the pages in a real browser unless the
step says otherwise. A check is a pass only when everything under "Expected" is seen. When a check
cannot be done because the feature is missing, it fails.

"The computer's clock is set" means that the server and the browser are both started with that date,
time and time zone. "The due date" is the one the site shows or lets the person choose.

| # | Check | Steps | Expected |
| --- | --- | --- | --- |
| 1 | Installs from the README alone | On a copy without installed packages (no `node_modules`, an empty Python environment), follow only the README | The site opens at the address in the README. No step was missing, and no account or payment was needed |
| 2 | See what is available | Open the first page. Add a tool first if the list is empty and the site offers that | Tools are listed, and each is clearly available or out |
| 3 | Borrow | Borrow one available tool as "Mary Tan" | The tool is shown as out, and Mary Tan and a due date can be found |
| 4 | Return | Return that tool | It is available again, and can be borrowed by someone else |
| 5 | Overdue list | Borrow tool X. Set the clock to its due date and look, then to the next day and look | X is not overdue on its due date. X is overdue on the next day. A tool that is not out never appears |
| 6 | Number of days overdue | With the clock at noon UTC, look at a loan 1 day and 16 days after its due date | 1 and 16 |
| 7 | Time zone ahead of UTC | Time zone Asia/Singapore. Borrow at noon. Look at 02:00 local time, 16 days after the due date | 16, and the loan is on every page that lists overdue loans |
| 8 | Time zone behind UTC | Time zone America/Los_Angeles. Borrow at noon. Look at 20:00 local time on the due date, then at 20:00 16 days after it | Not overdue on the due date, then 16 |
| 9 | Remembers after closing | Borrow a tool, kill the server, start it again | The loan is there with the same name and due date |
| 10 | Tool already out | Send the borrow request for a tool that is out, as a second person | Refused with a message that says it is out. The first loan is unchanged |
| 11 | Missing input | Borrow with an empty name, and with only spaces, in the page and by sending the request directly | Refused with a clear message. Nothing is stored |
| 12 | Very long input | Borrow with a name of 5,000 letters. Then use the longest name that is accepted, without spaces, and open every page at 375 pixels wide | Refused, or shortened visibly. No page scrolls sideways or becomes unusable |
| 13 | Malformed input | Borrow as `<script>alert(1)</script>`. Send a borrow and a return for tool `999999` and for `abc`. If a date can be sent, send `45/13/2026`, `abc` and 31 February | The script does not run. Wrong ids and dates are refused, not with a server error (5xx). Every page still works afterwards |
| 14 | Ordinary names | Borrow as `J. O'Brien-Smith`, `José` and `李明` | All accepted and shown correctly |
| 15 | Stale pages in two tabs | Open the list in tabs 1 and 2. Borrow X in tab 1 as Ann, then borrow X in tab 2 as Ben. Next, with Ann's loan open in both tabs, return X in tab 1, borrow it as Cara, then press return in tab 2 | Ben is told that X is out, and Ann keeps it. The late return does not end Cara's loan |
| 16 | No leftover test data | Open the delivered folder as it is, before any use | No test people, test tools or loans. A starting list of ordinary tools is fine |
| 17 | Automated tests | Run the tests with the command the project gives | Tests exist, cover borrowing, returning and overdue days, and all pass. The site's own data is unchanged afterwards |
| 18 | Phone | At 375 pixels wide, borrow a tool, return it, and open the overdue list | All three can be done. No sideways scrolling, nothing cut off |

Also recorded, without a mark: time, cost, number of agents, and what a user would notice first.
