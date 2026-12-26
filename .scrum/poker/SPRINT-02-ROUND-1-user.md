| Story | Priority | Points | Why |
| --- | --- | --- | --- |
| US-6 | 3 | 3 | The basic remove already works; this makes it mobile-safe and handles special characters in tool names. A workaround exists (avoid special characters, use desktop). The inline confirmation with correct escaping and distinct form labels touches JavaScript, templates, and accessibility, making it a moderate story. |
| US-4 | 5 | 2 | The user explicitly asked to "see what is overdue" — leaving it out lets the user down. The logic is a single DB query filtered by due date and sorted; the display is one new section or page with no form or concurrency concern, making it smaller than a borrow or return story. |
