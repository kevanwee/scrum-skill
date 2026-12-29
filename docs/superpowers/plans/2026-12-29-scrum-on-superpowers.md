# Scrum on superpowers' working method: implementation plan

**Goal:** Rebuild scrum-skill as 0.9.0: one script that holds the state and writes each agent's brief.

**Architecture:** `scrum.py` reads story cards from Markdown, keeps state in `.scrum/metrics.json`, fills
the templates in `assets/briefs/`, and prints the next step. `generate_dashboard.py` only draws the page.

**Tech stack:** Python 3.10+, standard library, `unittest`, git.

**Spec:** `docs/superpowers/specs/2026-12-29-scrum-on-superpowers-design.md`

## Global constraints

- No comments or docstrings in new code. No dependency, network call, push or deploy.
- Must work without superpowers, in Claude Code and in Codex. No model name without a neutral wording.
- Existing files of the user's project survive. Only `.gitignore` gets a marked block.
- Text an agent reads in a run: under 5,000 words. Version 0.9.0 in every manifest.
- Nothing from the answer key goes into the skill.

## Review focus

1. A project that is not a git repository, or has no commit: `start` prepares it (task 1).
2. A builder that forgot to commit: `review` refuses and names the files (task 3).
3. Code changed after its review: `done` refuses (task 3).
4. An interrupted run in a new session: `status` names the next command (task 4).
5. A card that is malformed or has no numbers: the command names the card and what is missing (task 2).

## Tasks

Each task is test first in `tests/test_scrum.py`: write the tests, see them fail, build, see them pass, commit.

### Task 1: `start`
Files: `skills/scrum-skill/scripts/scrum.py`, `skills/scrum-skill/assets/records/*.md`
- [ ] The request arrives on standard input and is stored byte for byte in `PRODUCT_GOAL.md`
- [ ] A second `start` changes nothing and prints the status
- [ ] No repository: one is made with a first commit. Existing `main` with commits: a new branch is made
- [ ] `.gitignore` keeps its content and gets the block once

### Task 2: cards, `poker` and `sprint`
- [ ] Cards with no title row, no "As a ... I want ... so that", or fewer than 3 criteria are named
- [ ] A blank or unpinned likely failure is refused
- [ ] Three stories or fewer: no vote, the numbers on the cards are used
- [ ] Three votes give the middle one. Votes more than one card apart ask for round 2 on those stories only
- [ ] `sprint` refuses while another is open, and refuses a first Sprint with every one of more than 3 stories

### Task 3: `brief`, `review`, `done` and `return`
- [ ] The brief holds the request, Definition of Done, cards and chosen roles, and no other story's card
- [ ] `review` refuses without a report, with uncommitted work or without a commit; it writes the diff
- [ ] A second `review` covers only the fix. After two fix rounds it says to return the stories
- [ ] `done` refuses without approval of the present code, or when the tests fail

### Task 4: `check`, `close` and `status`
- [ ] `check` refuses while a story is open
- [ ] `close` refuses without a verdict, a screenshot where there are screens, a filled review and
  retrospective, or cards for open findings
- [ ] `close` freezes points and scope changes, draws the page, and says "goal met" only when nothing is
  left and the check passed

### Task 5: the page
Files: `skills/scrum-dashboard/scripts/generate_dashboard.py`, `tests/test_dashboard.py`
- [ ] Remove every gate and its tests. Any record in `sprints/`, `votes/` and `stories/` is shown

### Task 6: the text
Files: `SKILL.md`, `references/`, `assets/briefs/`, `assets/roles.md`
- [ ] Write the short skill and briefs. Try the reviewer and checker briefs on real sites before run C
- [ ] Delete what is unused, with its tests

### Task 7: packaging
- [ ] Version, README, diagrams, site, SOURCES, licence notice, EVALUATION
- [ ] `python scripts/validate_package.py` and the whole suite pass
