# Sprint 1 result check

Checked by: result-check agent (outside the Sprint 1 team)
How it was started: A clean copy was made from the project folder with `.scrum`, `clinic.db` and `__pycache__` excluded (`cp -r` then remove). Dependencies installed with `pip install -r requirements.txt`. Started with `python app.py` as documented in README.md. The app printed "Seed complete." and started at http://0.0.0.0:5000. All screens below were visited in a real headless Chrome browser via `.scrum/browse.py` at both 375 px (phone) and 1024 px (laptop) widths. Each screenshot was inspected for visible text and layout.

| Person | What I did, step by step | What I saw | Proof | Works? |
| --- | --- | --- | --- | --- |
| Client (phone, 375 px) | Opened `http://127.0.0.1:5000/`. Read the page. | "Harbour Street Legal Clinic", "Tuesday & Thursday evenings", "6:30 pm – 9:00 pm", four topic areas (Tenancy / Employment / Family / Debt), multilingual notices in EN/ES/FR, "Request an appointment" CTA button. No login link, no staff names, nothing about the schedule. Font and layout readable on a phone width. | sprint1-result-home-375.png | Yes |
| Client (laptop, 1024 px) | Opened `http://127.0.0.1:5000/`. | Same content, wider layout. No horizontal scroll. | sprint1-result-home-1024.png | Yes |
| Client (phone, 375 px) | Opened `/request`. | Form with: given name field, phone/email field, four large topic radio buttons (Tenancy / Employment / Family / Debt), optional description textarea with "500 characters remaining" counter, date selector showing 4 upcoming Tue/Thu dates plus "No date preference". Multilingual notice. "Send request" button. | sprint1-result-request-375.png | Yes |
| Client (laptop, 1024 px) | Opened `/request`. | Same form, wider layout, no horizontal scroll. | sprint1-result-request-1024.png | Yes |
| Client — Sandra (phone, 375 px) | Filled form: name="Sandra", contact="07700900456", clicked Tenancy, clicked "Send request". | Redirected to `/confirmation/UN8N07`. Page shows reference code UN8N07, topic "tenancy", "No date preference given", "We will be in touch to confirm your time." Contact number (07700900456) and description are NOT visible in page text. | sprint1-result-confirmation-375.png | Yes |
| Client — Pedro (laptop, 1024 px) | Filled form: name="Pedro", contact="pedro@example.com", clicked Employment, clicked "Send request". | Redirected to `/confirmation/Z3GCRX`. Same layout: reference code, topic "employment", no date, privacy message. Contact and description not shown. | sprint1-result-confirmation-1024.png | Yes |
| Stranger / public (phone, 375 px) | Opened `/dashboard` without signing in. | Redirected to `/login` with flash "Please sign in to continue." Page shows only the sign-in form — no schedule, no client names. | sprint1-result-dashboard-redirect-375.png | Yes |
| Coordinator (phone, 375 px) | Opened `/login`. Entered username="coordinator", password="wrongpass", clicked Sign in. | "Username or password is incorrect" shown. Username field retains "coordinator". Password cleared. No redirect. | sprint1-result-login-wrong-375.png | Yes |
| Coordinator (phone, 375 px) | Opened `/login`, entered correct credentials (coordinator / clinic2024), clicked Sign in. | Redirected to `/dashboard`. Schedule grid shows 3 lawyer columns (Maya Patel — Tenancy/Employment; Sam Okafor — Family/Debt; Lena Brandt — Tenancy/Family) with 5 time slots 18:30–20:30. Two seeded appointments visible (Reza Tehrani 18:30/Maya Patel, Fatima Al-Hassan 19:00/Sam Okafor). Pending panel shows 8 items including "Sandra – Tenancy – No preference – UN8N07" and "Pedro – Employment – No preference – Z3GCRX" submitted above. Contact numbers and descriptions not shown in pending list. | sprint1-result-dashboard-375.png | Yes |
| Coordinator (laptop, 1024 px) | Signed in and viewed `/dashboard`. | Same schedule and pending data, wider layout. Date selector shows 4 upcoming sessions. No horizontal scroll. Follow-ups nav link present (points to `#`, not yet delivered). | sprint1-result-dashboard-1024.png | Yes |
| Coordinator (phone, 375 px) | Viewed `/login` page. | Clean sign-in form, clinic branding, no link to register or any other admin page. Not a generic template. | sprint1-result-login-375.png | Yes |
| Coordinator (laptop, 1024 px) | Viewed `/login` page. | Same, wider layout. | sprint1-result-login-1024.png | Yes |

**End-to-end data trace:** Sandra submitted tenancy request (ref UN8N07, phone 07700900456). Confirmation page showed ref code and topic but NOT the phone number. Coordinator dashboard showed Sandra's name, topic, date preference and ref code — but NOT the phone number or description. The contact detail travels from client to coordinator via the database, not via the page; it will appear in the detail view (US-6, later backlog). This matches the design intent and the privacy requirement in the product goal.

**Follow-ups nav link:** The dashboard shows a "Follow-ups" nav link pointing to `href="#"`. It navigates to nowhere. US-7 (Coordinator views the follow-up list) is a later backlog item. Not a Sprint 1 failure.

**Google Fonts:** The base template loads the Lora font from `fonts.googleapis.com`. In this environment the CDN was blocked (proxy 403) so the font fell back to a system serif. The page remained fully usable and readable at both widths.

## Sentences in the request that do not work yet

- "assigns or moves appointments" — US-4 (assign) and US-5 (move) are in the backlog; not in Sprint 1.
- "marks who turned up" — US-6 (attendance) is in the backlog.
- "notes who needs a follow-up by when" — US-6 (follow-up notes) and US-7 (follow-up list) are in the backlog.

These are backlog items, not problems with what was delivered.

## Problems found, most serious first, with how to repeat each

None. All Sprint 1 stories work end-to-end for the people in the request. Every screen was visited in a real browser at 375 px and 1024 px. Sandra's request submitted on the phone appeared in the coordinator's dashboard without exposing private details.

Minor observation (not a failure): the coordinator's pending panel shows client name, topic, preferred date and reference code, but not the contact number or description. Per US-3 AC 3, those appear in a detail view in a later story (US-6). This is correct and intentional.

## Verdict: pass
