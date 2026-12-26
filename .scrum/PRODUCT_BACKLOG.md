# Product Backlog

Ordered by priority (highest first). Priority and points from Planning Poker round 1, Sprint 1.

---

### US-1

| Title | Priority | Points |
| --- | --- | --- |
| View the tool catalogue | 8 | 3 |

**User story**

As a neighbour visiting the website, I want to see every tool in the library with its current status, so that I know what is available before I make a trip.

**Acceptance criteria**

1. The home page lists every tool with its name and status. Status is exactly one of: "Available", "On loan", or "Being repaired".
2. Tools that are "On loan" show the borrower's name and the due date written as 3-letter weekday, space, day number with no leading zero, space, 3-letter month — for example "Sat 2 Jan".
3. Tools that are "Available" show a "Borrow" button; tools that are not available do not.
4. When the library has no tools, the page shows "No tools in the library yet" instead of an empty list.
5. The page works at 320 px wide with no sideways scrolling and every button at least 44 px tall.
6. The page loads and shows current data after a server restart without any data loss.

Origin: initial
Depends on: none
Assumptions: none

---

### US-2

| Title | Priority | Points |
| --- | --- | --- |
| Borrow a tool | 5 | 5 |

**User story**

As a neighbour, I want to borrow an available tool by typing my name, so that I can take it home and the library records it.

**Acceptance criteria**

1. Clicking "Borrow" on an available tool shows a form asking for the borrower's name. The form has one field and a "Confirm" button.
2. The name field accepts 1 to 100 characters. An empty name shows "Please enter your name" and lends nothing.
3. A name longer than 100 characters shows "Name must be 100 characters or fewer" and lends nothing.
4. After confirming, the tool's status changes to "On loan" and the page shows the borrower's name and due date (today + 14 days, written as 3-letter weekday, space, day number with no leading zero, space, 3-letter month — for example "Sat 2 Jan").
5. The borrow record is saved to disk immediately; a server restart does not lose it.
6. If the same tool is borrowed by two people at the same moment, the first request wins and the second sees "Someone just borrowed this tool — please choose another." The second person's page then shows the tool as "On loan" with no "Borrow" button.
7. A tool that is "On loan" or "Being repaired" cannot be borrowed; there is no "Borrow" button for it.

Origin: initial
Depends on: US-1
Assumptions: 14-day loan period — not stated in the request; assumed standard

---

### US-3

| Title | Priority | Points |
| --- | --- | --- |
| Return a tool | 5 | 3 |

**User story**

As a neighbour who has borrowed a tool, I want to mark it returned on the website, so that the library shows it as available again.

**Acceptance criteria**

1. Every tool shown as "On loan" has a "Return" button visible to any visitor.
2. Clicking "Return" shows an inline confirmation section on the page (not a browser `confirm()` dialog, which is suppressed on mobile) containing the text "Return [tool name] borrowed by [name]?" and two buttons: "Yes, return it" and "Cancel".
3. After confirming, the tool's status changes to "Available" and the borrower name and due date are removed.
4. The return is saved to disk immediately; a server restart does not lose it.
5. If the tool has already been returned by someone else before the confirmation is submitted, the page shows "This tool has already been returned" and the list refreshes.
6. The return date is recorded internally (not displayed, but stored) for future reporting.

Origin: initial
Depends on: US-2
Assumptions: no login needed to return — any visitor can return any tool

---

### US-5

| Title | Priority | Points |
| --- | --- | --- |
| Manage the tool catalogue | 5 | 5 |

**User story**

As a library organiser, I want to add, edit and remove tools from the catalogue, so that the list stays accurate as tools are donated, broken or given away.

**Acceptance criteria**

1. The site has a "Manage tools" page or section reachable from the home page.
2. The page has a form to add a new tool with a required name (1–80 characters) and an optional description (up to 200 characters). Submitting with an empty name shows "Tool name is required" and adds nothing.
3. Each existing tool has an "Edit" button that lets the organiser update the name and description in place. Saving with an empty name shows "Tool name is required" and saves nothing.
4. Each tool that is not currently on loan has a "Remove" button. Confirming removes it. A tool that is on loan shows "Cannot remove — currently on loan" and is not removed.
5. Changes are saved to disk immediately; a server restart does not lose them.
6. No login is required; the manage page is accessible to any visitor.

Origin: initial
Depends on: US-1
Assumptions: no authentication — appropriate for a small neighbourhood group

---

### US-6

| Title | Priority | Points |
| --- | --- | --- |
| Safe remove confirmation | 3 | 2 |

**User story**

As a library organiser, I want the "Remove tool" action to ask me to confirm using a page section (not a pop-up dialog), so that the confirmation works on mobile and tool names with apostrophes do not skip the prompt silently.

**Acceptance criteria**

1. Clicking "Remove" on the manage page shows an inline confirmation section on the page (not a `confirm()` dialog) containing "Remove [tool name]?" and two buttons: "Yes, remove it" and "Cancel".
2. Tool names containing apostrophes, quotes, angle brackets or other special characters display correctly in the confirmation text with no JavaScript error.
3. Clicking "Cancel" hides the confirmation section and leaves the tool in place.
4. After confirming, the tool is removed and the page refreshes showing it gone. If the tool was borrowed since the button was clicked, the server returns "Cannot remove — currently on loan" and the tool stays.
5. The two add/edit forms on the manage page each have a distinct label so keyboard users can tell them apart.

Origin: added in refinement, Sprint 1 — found in result check
Depends on: US-5
Assumptions: none

---

### US-4

| Title | Priority | Points |
| --- | --- | --- |
| See overdue loans | 5 | 2 |

**User story**

As a neighbour or organiser visiting the site, I want to see which loans are overdue, so that the community can follow up with borrowers.

**Acceptance criteria**

1. The site has a clearly labelled "Overdue" section or page.
2. It lists every loan whose due date is in the past and that has not been returned, showing: tool name, borrower name, due date, and number of days overdue.
3. The list is sorted with the most overdue item first.
4. When there are no overdue loans, the section shows "No overdue loans — great!"
5. A tool that has been returned never appears in the overdue list, even if it was returned late.
6. "Days overdue" is calculated from today's date at the time the page is loaded, not from when the server started.

Origin: initial
Depends on: US-2
Assumptions: "overdue" means due date is before today

---
