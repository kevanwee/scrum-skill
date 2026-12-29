# Sprint 1 Check

## Steps taken

| What I did | What I saw | Saved file |
| --- | --- | --- |
| Copied site to /tmp/toollib-check (no .scrum), created fresh venv, ran `pip install -r requirements.txt`, then `python -m pytest tests/ -v` | 21 tests collected, 21 passed in 0.40 s. No library.db created by tests. | — |
| Opened home page at 1280 px | Title "Neighbourhood Tool Library", all 5 seed tools listed (Drill, Hammer, Ladder, Lawnmower, Wheelbarrow), each showing "Available" and a "Borrow" button | home-1280.png |
| Opened home page at 375 px | Same content, nothing cut off, no horizontal scroll | home-375.png |
| Clicked first "Borrow" (Drill), filled "Your name" with "Ana", submitted | Returned to home page; "Borrowed by Ana since 2026-12-29", "Return" button shown, no "Borrow" button | borrow-form-1280.png, after-borrow-1280.png, after-borrow-375.png |
| Clicked "Return" for Drill | Home page; Drill back to "Available" with "Borrow" button | after-return-1280.png, after-return-375.png |
| Opened /borrow/1 (Hammer), filled name with space (blank after strip), clicked "Borrow" | Message "Enter a name of up to 60 characters", tool unchanged | borrow-empty-name.png |
| POST /borrow/3 with 5000-character name | Response contained "Enter a name of up to 60 characters", tool unchanged | — |
| Sent two concurrent POST requests for /borrow/1: "Alice" and "Charlie" | One succeeded (Hammer borrowed by Alice); second returned "That tool was just borrowed by Alice" | — |
| POST /return/3 (Ladder, already available) | 302 redirect to home; Ladder still shows Available — no crash | — |
| Manually set Drill to 2026-12-22 (7 days ago) and Hammer to 2026-12-21 (8 days ago) in DB, reloaded home page | "Overdue" section at top lists only Hammer — 1 day overdue. Drill not in overdue section and no badge. Hammer shows "(overdue)" badge | overdue-1280.png, overdue-375.png |
| Restarted server (`python app.py`), reloaded home | Hammer still "Borrowed by Alice since 2026-12-29" — data persisted | persistence-after-restart.png |
| `TZ=Pacific/Pago_Pago python app.py` — today is 2026-12-28 in that zone | Hammer (2026-12-21 = 7 days in Pago Pago) no longer shown overdue; Drill (6 days) not overdue. Consistent with local date. | — |
| `TZ=Pacific/Kiritimati python app.py` — today is still 2026-12-29 | Same overdue result as UTC: Hammer 1 day overdue, Drill not overdue | — |
| Requested /borrow/999999 (non-existent tool) | Silently redirected to home page | — |
| Requested /borrow/0 | Silently redirected to home page | — |
| Requested /borrow/abc | 404 Not Found | — |
| Clicked "Manage tools" link at the bottom of the home page | 404 Not Found — `/manage` route does not exist | manage-link-visible.png, manage-404.png |

## Findings

| No. | What is wrong, and how to repeat it | Must fix? |
| --- | --- | --- |
| F1 | **Broken "Manage tools" link.** The home page shows a "Manage tools" link in the footer that points to `/manage`. That route does not exist. Clicking it produces a plain "404 Not Found" error page. Any visitor who clicks it hits a dead end. To repeat: open http://localhost:5000/ and click "Manage tools". | yes |

Not tried, and why: none — all scenarios from the brief were covered.

Verdict: changes needed
