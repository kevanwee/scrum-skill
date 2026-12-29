| Story | Priority | Points | Why |
| --- | --- | --- | --- |
| US-1 | 8 | 5 | Nothing works without the catalogue; persistence, seeds, requirements and tests make it several parts. |
| US-2 | 8 | 5 | Core purpose of the library; the concurrent-borrow race and name validation are the riskiest parts to test. |
| US-3 | 5 | 2 | Without return, tools stay locked forever and someone is let down; the logic is a small state change with an idempotent double-click case. |
| US-4 | 5 | 3 | The community loses its follow-up view; date boundaries (7 vs 8 days) and badge/section consistency need careful tests. |
| US-5 | 3 | 5 | People can work around it by editing the seed data; duplicate and borrowed-removal rules add several test cases. |
