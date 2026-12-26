| Story | Priority | Points | Why |
| --- | --- | --- | --- |
| US-1 | 8 | 3 | Nothing else works without the catalogue page; needs Flask skeleton, SQLite schema, and responsive layout, but the scope is well-defined and bounded |
| US-2 | 5 | 5 | Core loan action the user asked for; name validation, 14-day due-date calculation, and concurrent-borrow guard make it the most complex single piece |
| US-3 | 5 | 3 | Symmetric with borrow but simpler; still needs an optimistic-lock guard for simultaneous returns and must record the return date |
| US-4 | 3 | 2 | A filtered DB query plus a date-diff calculation; no new page structure once the catalogue exists; straightforward to implement |
| US-5 | 5 | 5 | Three distinct operations (add, edit, remove) each with its own validation and guard rules; more moving parts than any other single story |
