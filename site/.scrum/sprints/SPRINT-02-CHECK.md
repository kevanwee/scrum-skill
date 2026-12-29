# Sprint 2 Check

## Steps taken

| What I did | What I saw | Saved file |
| --- | --- | --- |
| Copied site to /tmp/toollib-check2-T7If (no .scrum), created fresh venv, ran `pip install -r requirements.txt`, then `python -m pytest tests/ -v` | 30 tests collected, 30 passed in 0.50 s. | — |
| Opened home page at 1280 and 375 px | Title "Neighbourhood Tool Library", 5 seed tools, Hammer "Borrowed by Alice since 2026-12-29" with Return button, all others Available with Borrow buttons. "Manage tools" link in footer. Nothing cut off at 375 px. | s2-home-1280.png, s2-home-375.png |
| Opened /manage at 1280 and 375 px | "Manage tools" heading, Add tool form, all 5 tools listed. Each has a Remove button regardless of borrow status. Hammer shows "Borrowed by Alice" alongside its Remove button. | s2-manage-1280.png, s2-manage-375.png |
| Filled "Tool name" with "Shovel" and clicked "Add tool" | Shovel appeared in the list as "Available" with a Remove button. | s2-add-shovel.png |
| Filled "Tool name" with "shovel" (lowercase) and clicked "Add tool" | Flash message "A tool called 'shovel' already exists" appeared; Shovel still listed once. | s2-add-duplicate.png |
| Filled "Tool name" with blank and clicked "Add tool" | Flash message "Enter a tool name of up to 60 characters" appeared; list unchanged. | s2-add-blank.png |
| Sent POST to /manage/remove/1 (Hammer, borrowed) with cookie jar via Python urllib | Response contained "Cannot remove a borrowed tool"; Hammer still in catalogue as "Borrowed by Alice". | — |
| Sent POST to /manage/remove/6 (Shovel, available) | Shovel no longer appeared in the catalogue. | — |
| Clicked "Borrow" on Drill, entered name "Kevan", submitted | Redirected to home; Drill showed "Borrowed by Kevan since 2026-12-29" with Return button. | s2-after-borrow.png |
| Clicked "Return" on Drill | Redirected to home; Drill back to "Available" with Borrow button. | s2-after-return.png |
| Set Ladder's borrowed_at to 2026-12-21 (8 days ago) in SQLite | "Overdue" section appeared at top: "Ladder — borrowed by Bob — 1 day overdue". Ladder showed "(overdue)" badge in catalogue. | s2-overdue-full.png |
| Restarted server (`python app.py`); reloaded home page | Alice's borrow of Hammer and Bob's overdue borrow of Ladder both present. | s2-after-restart.png |
| GET /borrow/999999 | 302 redirect to home; no crash. | — |
| GET /borrow/abc | 404 Not Found; home still healthy. | — |
| POST /borrow/3 with 5000-character name | Response contained "Enter a name of up to 60 characters"; tool unchanged. | — |
| POST /manage with 5000-character tool_name | Response contained "Enter a tool name of up to 60 characters"; catalogue unchanged. | — |

## Findings

Nothing wrong found.

Not tried, and why: none — all scenarios from the brief were covered.

Verdict: pass
