| Story | Priority | Points | Why |
| --- | --- | --- | --- |
| US-1 | 8 | 3 | The catalogue page is the entry point for everything; without it no other story is reachable. The criteria are concrete (date format, button visibility, 320 px mobile, empty state) but all on one page. |
| US-2 | 8 | 5 | Borrowing is the core action the user asked for; the site has no value without it. Concurrency guard and form validation add meaningful test surface. |
| US-3 | 5 | 3 | Returning closes the loan cycle; without it tools stay "On loan" forever. Simpler than borrowing but includes a concurrency edge case and inline confirmation. |
| US-5 | 5 | 5 | The library cannot hold any tools without this; organiser workflow covers add, edit and remove with separate validation paths and on-loan guard. |
| US-6 | 3 | 2 | Improves mobile safety and special-character handling on the remove action; a workaround exists (browser confirm on desktop). Small scope: one inline section and label fix. |
| US-4 | 3 | 2 | Useful for community follow-up but the user can spot overdue loans on the catalogue page in the short term. A single sorted query and display with no interaction. |
