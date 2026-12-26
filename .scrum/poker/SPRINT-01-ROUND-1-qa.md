| Story | Priority | Points | Why |
| --- | --- | --- | --- |
| US-1 | 8 | 2 | The whole site makes no sense without a tool list; it is a single DB read and one template with straightforward status display |
| US-2 | 8 | 5 | Borrowing is the central action the user named; the form is simple but concurrency handling and validation edge cases add real effort |
| US-3 | 5 | 3 | Without returns tools stay on loan forever and the library fails quickly, letting the community down; logic mirrors the borrow path but needs a confirmation step and a race-condition guard |
| US-4 | 3 | 2 | The user mentioned overdue visibility but it is a filtered query plus a calculated field — work-aroundable by checking dates manually; small effort |
| US-5 | 5 | 5 | The library cannot be populated without it, so an organiser is let down from the start; full CRUD with two forms, inline edit, and the on-loan removal guard adds up |
