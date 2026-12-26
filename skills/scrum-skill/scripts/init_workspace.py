#!/usr/bin/env python3
"""Initialize local Scrum records without replacing existing project work.

Python 3.10+; stdlib only. No network, Git, hooks or package installation.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
VERSION = json.loads((SKILL / "assets/version.json").read_text(encoding="utf-8"))["version"]
DEFAULT_MAX_SPRINTS = 5
START = "<!-- scrum-skill:begin -->"
END = "<!-- scrum-skill:end -->"
POINTER = f"""{START}
## Scrum workspace
Read `.scrum/MASTER_PROMPT.md` and `.scrum/handoffs/LATEST.md` to resume.
Keep `.scrum/` local unless the project owner explicitly chooses publication.
Apply existing project instructions first; do not infer human approval from agent notes.
{END}
"""


def read_guide(path: Path) -> str:
    """Preserve distributed guide newlines when copying a selected profile."""
    with path.open(encoding="utf-8", newline="") as stream:
        return stream.read()


def identity(value: str | None) -> str | None:
    """Only supplied identities count; legacy assumptions remain unresolved."""
    if value is None:
        return None
    if not isinstance(value, str) or not value.strip():
        raise ValueError("accountability identity must be a non-empty supplied label")
    if value.strip() in {"unresolved", "human user (confirm identity if needed)"}:
        return None
    return value.strip()


def specialists(value: str) -> list[str]:
    if value == "none":
        return []
    names = [part.strip() for part in value.split(",")]
    if not names or any(not re.fullmatch(r"[a-z][a-z0-9-]{0,47}", n) for n in names):
        raise ValueError("specialists must be comma-separated lowercase role slugs, or none")
    if len(set(names)) != len(names):
        raise ValueError("duplicate specialist names")
    return names


def ensure_inside(root: Path, path: Path) -> None:
    if not path.resolve().is_relative_to(root):
        raise ValueError(f"destination escapes project root: {path}")
    current = path
    while current != root:
        if current.is_symlink():
            raise ValueError(f"symlink destination not supported: {current}")
        current = current.parent


def append_block(existing: str, block: str) -> str:
    has_start, has_end = START in existing, END in existing
    if has_start != has_end or existing.count(START) > 1 or existing.count(END) > 1:
        raise ValueError("malformed or duplicate scrum-skill pointer block")
    if has_start:
        if existing.index(START) > existing.index(END):
            raise ValueError("reversed scrum-skill pointer markers")
        return existing
    separator = "\n" if not existing or existing.endswith("\n") else "\n\n"
    return existing + separator + block


def plan(root: Path, name: str, goal: str, roles: list[str],
         max_sprints: int = DEFAULT_MAX_SPRINTS, product_owner: str | None = None,
         scrum_master: str | None = None) -> dict[Path, str]:
    """Preflight every destination, then return only necessary writes."""
    root = root.resolve()
    if not root.is_dir():
        raise ValueError("project root must be an existing directory")
    if not name.strip() or not goal.strip():
        raise ValueError("project name and goal must be non-empty")
    if max_sprints < 1:
        raise ValueError("max-sprints must be a positive whole number")
    product_owner, scrum_master = identity(product_owner), identity(scrum_master)
    state_dir = root / ".scrum"
    ensure_inside(root, state_dir)
    manifest = state_dir / "workspace.json"
    if manifest.exists():
        ensure_inside(root, manifest)
        prior = json.loads(manifest.read_text(encoding="utf-8"))
        if prior.get("project_name") != name:
            raise ValueError("existing Scrum workspace belongs to a different project name")
        # Resumption preserves the existing Goal, roles, limit, version and decisions.
        try:
            goal = prior["product_goal"]
            roles = specialists(",".join(prior["specialists"])) if prior["specialists"] else []
            max_sprints = prior.get("max_sprints", DEFAULT_MAX_SPRINTS)
            product_owner = identity(prior.get("product_owner"))
            scrum_master = identity(prior.get("scrum_master"))
            if not isinstance(goal, str) or not goal.strip() or not isinstance(max_sprints, int) or max_sprints < 1:
                raise ValueError("invalid existing workspace metadata")
        except (KeyError, TypeError) as error:
            raise ValueError("invalid existing workspace metadata") from error
    state = {"skill_version": VERSION, "project_name": name, "product_goal": goal,
             "product_owner": product_owner, "scrum_master": scrum_master,
             "accountabilities": "identified" if product_owner and scrum_master else "unresolved",
             "framework_status": "Scrum-informed; Sprints close on completed work, not on a date",
             "specialists": roles, "max_sprints": max_sprints,
             "state": "proposed", "authorization": "setup only; use actual user instructions"}
    team = "\n".join(f"- {role}: adaptable specialist profile in roles/{role}.md" for role in roles)
    artifacts = {
        "workspace.json": json.dumps(state, indent=2) + "\n",
        "PRODUCT_GOAL.md": f"# Product Goal\n\n{goal}\n\nState: user-supplied direction; scope/refinement pending.\n\n"
                           "The user's request, word for word:\n",
        "README.md": "# Start here\n\n"
                     "Open `dashboard/index.html` in a browser to see everything below on one page, with the burndown chart.\n"
                     "It is made when Sprint 1 starts and refreshed when each Sprint closes.\n\n"
                     "| To see | Open |\n| --- | --- |\n"
                     "| What we are trying to achieve | [Product Goal](PRODUCT_GOAL.md) |\n"
                     "| Everything still to do, in order | [Product Backlog](PRODUCT_BACKLOG.md) |\n"
                     "| When a story counts as finished | [Definition of Done](DEFINITION_OF_DONE.md) |\n"
                     "| What this Sprint will deliver and why | [Sprint 1 planning](sprints/SPRINT-01-PLANNING.md) |\n"
                     "| Who is doing what now | [Sprint 1 board](sprints/SPRINT-01.md) |\n"
                     "| What got finished | [Sprint 1 review](sprints/SPRINT-01-REVIEW.md) |\n"
                     "| What we changed about how we work | [Sprint 1 retrospective](sprints/SPRINT-01-RETROSPECTIVE.md) |\n"
                     "| Work left after each Sprint | [Burndown figures](SCOPE_HISTORY.md) |\n"
                     "| How each story was tested | [Test cases and evidence](EVIDENCE.md) |\n"
                     "| The rules every agent works by | [Working rules](WORKING_RULES.md) |\n"
                     "| Where things stand | [Latest handoff](handoffs/LATEST.md) |\n\n"
                     "Later Sprints have the same four files in `sprints/`, numbered 02, 03 and so on.\n",
        "TEAM.md": "# Proposed team agreement\n\nTarget: one Scrum Team; no sub-teams or internal hierarchy.\n"
                   f"Product Owner: {product_owner or 'unresolved'}; accountable for value, Product Goal and backlog management.\n"
                   f"Scrum Master: {scrum_master or 'unresolved'}; accountable for team effectiveness and establishing Scrum.\n"
                   "Developers: cross-functional; own plan/estimates and decide who does what, when and how.\n"
                   "Mode: Scrum-informed agent Sprints; each closes when its stories are Done or returned.\n"
                   f"Sprint limit for the run: {max_sprints}.\n"
                   "Agents facilitate and deliver; product decisions stay with the Product Owner.\n"
                   "Read ACCOUNTABILITIES.md; profiles are skills within Developers, not separate teams.\n\n"
                   + (team or "- Sequential generalist mode; no spawned agents claimed.") +
                   "\n\nProfile selection is configurable; no legal qualification or vendor tool is required.\n",
        "PRODUCT_BACKLOG.md": "# Ordered Product Backlog\n\nState: refinement pending; no accepted items or estimates invented.\n\n"
                              "| Order | ID | Title | Priority | Points | State | Sprint |\n"
                              "| --- | --- | --- | --- | --- | --- | --- |\n"
                              "\nStates: backlog, selected, done. Priority and points are voted: see PLANNING_POKER.md and the votes in `poker/`.\n\n"
                              "## Story cards\n\n"
                              "Write every story in the format in STORY_CARD.md, including those for later Sprints.\n",
        "ESTIMATES.md": "# Estimate decisions\n\nStory points are relative sizes, not hours: 1, 2, 3, 5, 8, 13. Split a story above 8.\n"
                        "Priority and points come from Planning Poker: three agents vote in `poker/`, the records command compares them.\n"
                        "Record actual participants/votes/decision; agent estimates are labelled agent-estimated.\n\n"
                        "| Item ID | Points (number/null) | Unestimated/agent-estimated/agreed | Method | Actual participants and decision source | Date | Uncertainty/reference |\n"
                        "| --- | --- | --- | --- | --- | --- | --- |\n",
        "SCOPE_HISTORY.md": "# Scope and Sprint snapshots\n\nNo historical snapshots or velocity invented.\n"
                            "Record added/removed/re-estimated points and stable item IDs at each Sprint snapshot.\n"
                            "Freeze DoD-complete items/points when a Sprint closes; unfinished items earn no partial points.\n"
                            "Do not change closed history when current estimates change. Retired split parents are excluded.\n"
                            "metrics.json holds the same figures for the burndown chart; update both together.\n\n"
                            "| Checkpoint | Total points | Done | Remaining | Unestimated stories | Velocity | Added / removed / re-estimated |\n"
                            "| --- | --- | --- | --- | --- | --- | --- |\n",
        "metrics.json": json.dumps({"schema_version": 1,
                                    "project": {"name": name, "goal": goal, "data_kind": "project"},
                                    "backlog": [], "sprints": []}, indent=2) + "\n",
        "DEFINITION_OF_DONE.md": "# Shared Definition of Done\n\nState: proposed; tailor to product and organization standards.\n\n"
                                 "A story is Done when all of these are true:\n\n"
                                 "- Every acceptance criterion is met.\n"
                                 "- Its test cases were written before the build and pass, including negative and boundary cases.\n"
                                 "- Someone other than its builder checked it.\n"
                                 "- It works together with everything already Done, and earlier Sprints' test cases still pass.\n"
                                 "- It follows WORKING_RULES.md.\n"
                                 "- The project's own checks and required reviews pass.\n"
                                 "- Documentation affected by the change is up to date, and explains how it works in plain words.\n"
                                 "- Evidence is recorded in EVIDENCE.md, including any check that could not run.\n\n"
                                 "Add the standards this product needs. A check that could not run leaves the story unfinished.\n\n"
                                 "Source merge, stakeholder acceptance, deployment and release are separate states.\n",
        "DECISIONS.md": "# Decisions\n\nWrite agents as the decider unless the user decided it, and then quote the user's words.\n"
                        "What agents concluded from the request is an assumption, not the user's decision.\n\n"
                        "| ID | Question | Decided by | Actual decision/source/date | Status |\n"
                        "| --- | --- | --- | --- | --- |\n",
        "IMPEDIMENTS.md": "# Impediments\n\n| ID | Observed obstacle | Goal impact | Owner | Next action | Status |\n"
                          "| --- | --- | --- | --- | --- | --- |\n",
        "EVIDENCE.md": "# Test cases and evidence\n\nWrite the test cases before the story is built. Kinds: normal, negative, boundary.\n"
                       "Proof is the path of a screenshot or saved output in `evidence/` that shows the observed result.\n\n"
                       "| Story | Criterion | Test case | Kind | Expected | Observed result | Checked by, at revision | Proof | Limitation |\n"
                       "| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n",
        "sprints/SPRINT-01.md": "# Sprint 1\n\nState: planned (planned/active/closed). Closes when every story is Done or returned.\n"
                                "Sprint Goal:\n\n"
                                "| ID | Story | Points | Role | Owned files | Depends on | State | Failed attempts | Evidence or return reason |\n"
                                "| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n"
                                "\nStory states: todo, building, verifying, done, returned.\n",
        "sprints/SPRINT-01-PLANNING.md": "# Sprint 1 planning\n\nState: not run.\nRun by:\n\n"
                                         "Retro changes applied from the previous Sprint:\nWhy this Goal:\nStories selected, with points:\nOrder and parallel work:\nRisks:\n\n"
                                         "Changes after the last check:\n",
        "sprints/SPRINT-01-REVIEW.md": "# Sprint 1 review\n\nState: not run.\nRun by:\n\n"
                                      "Working result checked, and how:\nProgress toward the Product Goal:\n"
                                      "Done:\nReturned, with reasons:\nBacklog changes:\nProduct Owner feedback (only if actually given):\n",
        "sprints/SPRINT-01-RETROSPECTIVE.md": "# Sprint 1 retrospective\n\nState: not run.\nRun by:\n\n"
                                             "Did the previous changes help:\nWhat went well:\nWhat slowed or broke work, with evidence:\n\n"
                                             "| Change for next Sprint | File changed | How we will know it helped |\n| --- | --- | --- |\n",
        "handoffs/INITIAL.md": "# Initialization handoff\n\nCreated local records from the user's setup inputs.\n"
                               "No implementation, tests, stakeholder ceremony, release or Git publication performed by this helper.\n\n"
                               "Next: inspect existing project instructions and refine Goal, team, backlog and DoD.\n",
        "handoffs/LATEST.md": "# Latest checkpoint\n\nWorkspace initialized; planning is proposed, no work claimed Done.\n"
                              "Read INITIAL.md, ../TEAM.md, ../PRODUCT_GOAL.md, ../PRODUCT_BACKLOG.md and ../MASTER_PROMPT.md.\n",
        "MASTER_PROMPT.md": "# Fresh-session entrypoint\n\nRead project AGENTS.md and this workspace's TEAM, Goal, backlog, DoD and handoffs/LATEST.\n"
                            "Read WORKING_RULES.md, ACCOUNTABILITIES.md and selected role profiles when taking on work.\n"
                            "Read ESTIMATES.md and SCOPE_HISTORY.md when estimating or inspecting project metrics.\n"
                            "Inspect actual files/revision/evidence before resuming. Reconcile stale status rather than reinitializing.\n"
                            "Respect user/project permissions; do not infer agreement, test success or human judgment.\n"
                            "If a run was requested, continue the Sprint loop from the open Sprint; otherwise refine the next slice.\n",
    }
    artifacts["ACCOUNTABILITIES.md"] = read_guide(SKILL / "references/accountabilities.md")
    artifacts["WORKING_RULES.md"] = read_guide(SKILL / "references/working-rules.md")
    artifacts["PLAN_CHECK.md"] = read_guide(SKILL / "references/plan-check.md")
    artifacts["PLANNING_POKER.md"] = read_guide(SKILL / "references/planning-poker.md")
    artifacts["browse.py"] = read_guide(SKILL / "scripts/browse.py")
    artifacts["RESULT_CHECK.md"] = read_guide(SKILL / "references/result-check.md")
    artifacts["STORY_CARD.md"] = read_guide(SKILL / "references/story-card.md")
    artifacts["STORY_CHECK.md"] = read_guide(SKILL / "references/story-check.md")
    profile = read_guide(SKILL / "assets/role-profile.md")
    for role in roles:
        preset = SKILL / "assets/profiles" / f"{role}.md"
        artifacts[f"roles/{role}.md"] = (
            read_guide(preset) if preset.is_file()
            else profile.replace("[specialism]", role)
        )
    writes: dict[Path, str] = {}
    for rel, body in artifacts.items():
        target = state_dir / rel
        ensure_inside(root, target)
        if target.exists():
            if not target.is_file():
                raise ValueError(f"file destination is not a file: {target}")
        else:
            writes[target] = body
    for rel in ("AGENTS.md", "CLAUDE.md", ".gitignore"):
        target = root / rel
        ensure_inside(root, target)
        if target.exists() and not target.is_file():
            raise ValueError(f"file destination is not a file: {target}")
        # newline='' preserves existing text bytes, including CRLF, when appending.
        old = ""
        if target.exists():
            with target.open(encoding="utf-8", newline="") as stream:
                old = stream.read()
        block = f"{START}\n/.scrum/\n{END}\n" if rel == ".gitignore" else POINTER
        new = append_block(old, block)
        if new != old:
            writes[target] = new
    # Check parent collisions before any writes, including missing intermediate dirs.
    for target in writes:
        for parent in target.parents:
            if parent == root:
                break
            if parent.exists() and not parent.is_dir():
                raise ValueError(f"parent destination is not a directory: {parent}")
    return writes


def apply(writes: dict[Path, str]) -> None:
    for path, text in writes.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8", newline="") as stream:
            stream.write(text)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--goal", required=True)
    parser.add_argument("--specialists", default="engineering,qa")
    parser.add_argument("--max-sprints", type=int, default=DEFAULT_MAX_SPRINTS)
    parser.add_argument("--product-owner", help="Human already identified by user/project; otherwise unresolved")
    parser.add_argument("--scrum-master", help="Person already identified by user/project; otherwise unresolved")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    try:
        writes = plan(args.root, args.name, args.goal, specialists(args.specialists),
                      args.max_sprints, args.product_owner, args.scrum_master)
        if not args.dry_run:
            apply(writes)
        verb = "Would write" if args.dry_run else "Wrote"
        print(f"{verb} {len(writes)} files; existing records preserved.")
        for path in writes:
            print(path.relative_to(args.root.resolve()))
        return 0
    except (ValueError, OSError) as exc:
        parser.exit(2, f"scrum-skill: {exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
