"""Generate a private, dependency-free HTML report from explicit Scrum records."""
import argparse
import datetime as dt
import hashlib
import json
import math
import os
import re
import statistics
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
GENERATED = '<meta name="generator" content="scrum-dashboard">'
SPRINT_RECORDS = (("", "Sprint board"), ("-PLANNING", "Sprint Planning"),
                  ("-REVIEW", "Sprint Review"), ("-RETROSPECTIVE", "Sprint Retrospective"))
PROJECT_RECORDS = (("PRODUCT_GOAL.md", "Product Goal"), ("DEFINITION_OF_DONE.md", "Definition of Done"),
                   ("PRODUCT_BACKLOG.md", "Product Backlog"), ("EVIDENCE.md", "Test cases"),
                   ("SCOPE_HISTORY.md", "Scope history"), ("ESTIMATES.md", "Estimates"),
                   ("IMPEDIMENTS.md", "Impediments"), ("DECISIONS.md", "Decisions"),
                   ("TEAM.md", "Team"), ("handoffs/LATEST.md", "Latest handoff"))
REQUEST = "The user's request, word for word"
PLAN_CHECK = "-PLAN-CHECK"
RESULT_CHECK = "-RESULT-CHECK"
STORY_CHECK = "-CHECK"
FINISHED = re.compile(r"^\W*Verdict\W*(pass|change needed)\b(?!, or change)", re.MULTILINE | re.IGNORECASE)
PASSED = re.compile(r"^\W*Verdict\W*pass\b(?!, or change)", re.MULTILINE | re.IGNORECASE)
UNOBSERVED = re.compile(r"^not run|\bby (\w+ )?inspection\b|\bby reading\b|\bcode review\b|\bpass(ed)? by design\b", re.IGNORECASE)
CHECK_RECORDS = ((PLAN_CHECK, "Plan check"), (RESULT_CHECK, "Result check"))
FINGERPRINTS = "checks/fingerprints.json"
PAGE = "dashboard/index.html"
PAGE_DATA = re.compile(r'type="application/json">(.*?)</script>', re.DOTALL)
NOT_APPLICABLE = re.compile(r"(^|:\s*)(n/a|not applicable)\b", re.IGNORECASE)
NO_INPUT = "no input"
BAD_INPUT = ("missing", "too long", "malformed", "not offered")
SINGLE_SPRINT_STORIES = 3
CHECKS_BEFORE_BUILDING = 2
AFTER_LAST_CHECK = "Changes after the last check"
REACHES = ("anywhere", "same building", "same device")
ASKED_FOR_ON_SITE = re.compile(r"\bwi-?fi\b|\bintranet\b|\b(local|office|internal) network\b|\bon[- ]site\b", re.IGNORECASE)
PRIORITY_DECK = (1, 2, 3, 5, 8)
POINTS_DECK = (*PRIORITY_DECK, 13)
VOTERS = 3
NO_VOTES = "no votes yet"
SOLE_VOTERS = ({"main-session"}, {"product-owner"})
FEWEST_CRITERIA = 3
SCREENS = (".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte", ".ejs", ".hbs", ".jinja", ".jinja2")
IMAGES = (".png", ".jpg", ".jpeg", ".webp")
NOT_THE_PRODUCT = ("node_modules", "venv", "dist", "build", "coverage")


def number(value, name, signed=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number")
    if not signed and value < 0:
        raise ValueError(f"{name} must not be negative")
    return value


def text(value, name):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be nonempty text")


def dates(record):
    for key in ("start_date", "end_date"):
        if key in record:
            value = record[key]
            if not isinstance(value, str) or dt.date.fromisoformat(value).isoformat() != value:
                raise ValueError(f"{key} must use YYYY-MM-DD")
    if record.get("start_date") and record.get("end_date") and record["start_date"] > record["end_date"]:
        raise ValueError("end_date precedes start_date")


def validate(data):
    if not isinstance(data, dict) or type(data.get("schema_version")) is not int or data.get("schema_version") != 1:
        raise ValueError("Expected schema_version 1")
    project = data["project"]
    if not isinstance(project, dict):
        raise ValueError("project must be an object")
    text(project["name"], "project.name")
    text(project["goal"], "project.goal")
    if project["data_kind"] not in ("synthetic", "project"):
        raise ValueError("data_kind must be synthetic or project")
    counted = set()
    previous_snapshot = data.get("baseline")
    if previous_snapshot is not None:
        if not isinstance(previous_snapshot, dict):
            raise ValueError("baseline must be an object")
        number(previous_snapshot["scope_points"], "baseline scope_points")
        number(previous_snapshot["unestimated_count"], "baseline unestimated_count")
        if type(previous_snapshot["unestimated_count"]) is not int:
            raise ValueError("unestimated_count must be an integer")
    previous_completed = None
    for group in ("backlog", "sprints"):
        if not isinstance(data[group], list):
            raise ValueError(f"{group} must be a list")
        ids = set()
        for item in data[group]:
            if not isinstance(item, dict):
                raise ValueError(f"{group} entries must be objects")
            text(item["id"], "id")
            if item["id"] in ids:
                raise ValueError("Duplicate ID")
            ids.add(item["id"])
            if group == "backlog":
                text(item["title"], "title")
                if item["points"] is not None:
                    number(item["points"], "points")
                if item["status"] not in ("backlog", "in_progress", "done") or type(item["dod_met"]) is not bool:
                    raise ValueError("Invalid backlog status/DoD")
                if item["status"] == "done" and not item["dod_met"]:
                    raise ValueError("Done requires DoD")
            else:
                text(item["label"], "label")
                if item["state"] not in ("planned", "active", "completed"):
                    raise ValueError("Invalid Sprint state")
                dates(item)
                if "snapshot" in item:
                    snap = item["snapshot"]
                    if not isinstance(snap, dict):
                        raise ValueError("snapshot must be an object")
                    for key in ("scope_points", "completed_points", "unestimated_count"):
                        number(snap[key], key)
                    if type(snap["unestimated_count"]) is not int:
                        raise ValueError("unestimated_count must be an integer")
                    if snap["completed_points"] > snap["scope_points"]:
                        raise ValueError("Cumulative completion exceeds cumulative scope")
                    if previous_completed is not None and snap["completed_points"] < previous_completed:
                        raise ValueError("Cumulative completed points must not decrease; record rework separately")
                    previous_completed = snap["completed_points"]
                if "scope_changes" in item:
                    if not isinstance(item["scope_changes"], dict):
                        raise ValueError("scope_changes must be an object")
                    for key in ("added_points", "removed_points", "reestimated_delta"):
                        number(item["scope_changes"][key], key, signed=key == "reestimated_delta")
                    if previous_snapshot is not None and "snapshot" in item:
                        change = item["scope_changes"]
                        expected = previous_snapshot["scope_points"] + change["added_points"] - change["removed_points"] + change["reestimated_delta"]
                        if not math.isclose(expected, item["snapshot"]["scope_points"], abs_tol=1e-8):
                            raise ValueError("Scope changes do not reconcile with consecutive snapshots")
                if "velocity_items" in item:
                    if item["state"] != "completed" or not isinstance(item["velocity_items"], list):
                        raise ValueError("Frozen velocity records require a completed Sprint")
                    local = set()
                    for done in item["velocity_items"]:
                        if not isinstance(done, dict):
                            raise ValueError("velocity entries must be objects")
                        text(done["id"], "velocity item id")
                        number(done["points"], "velocity points")
                        if type(done["dod_met"]) is not bool:
                            raise ValueError("dod_met must be boolean")
                        if done["id"] in local or (done["dod_met"] and done["id"] in counted):
                            raise ValueError("Duplicate completed velocity item")
                        local.add(done["id"])
                        if done["dod_met"]:
                            counted.add(done["id"])
                if not isinstance(item.get("timeline", []), list):
                    raise ValueError("timeline must be a list")
                for entry in item.get("timeline", []):
                    if not isinstance(entry, dict):
                        raise ValueError("timeline entries must be objects")
                    text(entry["title"], "timeline title")
                    if entry["kind"] not in ("actual", "forecast"):
                        raise ValueError("Invalid timeline kind")
                    dates(entry)
                previous_snapshot = item.get("snapshot")
    return data


def metrics(data):
    validate(data)
    items = data["backlog"]
    history = []
    baseline = data.get("baseline")
    if baseline:
        history.append({"label": "Start", "state": "before Sprint 1", "scope": baseline["scope_points"],
                        "completed": 0, "remaining": baseline["scope_points"],
                        "unestimated": baseline["unestimated_count"], "velocity": None, "changes": None})
    for sprint in data["sprints"]:
        snap = sprint.get("snapshot")
        history.append({
            "label": sprint["label"], "state": sprint["state"],
            "scope": snap["scope_points"] if snap else None,
            "completed": snap["completed_points"] if snap else None,
            "remaining": snap["scope_points"] - snap["completed_points"] if snap else None,
            "unestimated": snap["unestimated_count"] if snap else None,
            "velocity": sum(x["points"] for x in sprint["velocity_items"] if x["dod_met"])
            if "velocity_items" in sprint else None,
            "changes": sprint.get("scope_changes"),
        })
    return {"known_points": sum(x["points"] for x in items if x["points"] is not None),
            "unestimated": sum(x["points"] is None for x in items),
            "done_points": sum(x["points"] for x in items if x["points"] is not None and x["status"] == "done" and x["dod_met"]),
            "history": history}


def read_records(root):
    boards = [path.stem for path in (root / "sprints").glob("SPRINT-*.md")
              if re.fullmatch(r"SPRINT-\d+", path.stem)]
    boards.sort(key=lambda stem: int(stem.split("-")[1]), reverse=True)
    wanted = [(f"sprints/{stem}{suffix}.md", title, f"Sprint {int(stem.split('-')[1])}")
              for stem in boards for suffix, title in SPRINT_RECORDS]
    wanted += [(f"sprints/{path.name}", title, f"Sprint {int(stem.split('-')[1])}")
               for stem in boards for suffix, title in CHECK_RECORDS
               for path in sorted((root / "sprints").glob(f"{stem}{suffix}*.md"), key=lambda path: (len(path.name), path.name))]
    wanted.sort(key=lambda record: -int(record[2].split()[1]))
    wanted += [(path, title, "Project") for path, title in PROJECT_RECORDS]
    wanted += [(f"checks/{path.name}", path.stem.replace("-", " ").replace("US ", "US-"), "Story checks")
               for path in sorted((root / "checks").glob("*.md"))]
    wanted += [(f"poker/{path.name}", f"Votes: {path.stem}", "Planning Poker") for path in sorted((root / "poker").glob("*.md"))]
    records, missing = [], []
    for path, title, group in wanted:
        if (root / path).is_file():
            records.append({"path": path, "title": title, "group": group,
                            "body": (root / path).read_text(encoding="utf-8")})
        else:
            missing.append(path)
    return records, missing


def story_cards(backlog, ids):
    names = "|".join(re.escape(story) for story in ids)
    headings = list(re.finditer(rf"^#{{2,6}}\s.*?(?<![\w-])({names})(?![\w-]).*$", backlog, re.MULTILINE))
    ends = [heading.start() for heading in headings[1:]] + [len(backlog)]
    return {heading[1]: backlog[heading.end():end] for heading, end in zip(headings, ends)}


def poker_votes(root):
    votes = {}
    for path in (root / "poker").glob("*.md"):
        name = re.fullmatch(r"SPRINT-(\d+)-ROUND-(\d+)-([\w-]+)", path.stem)
        if not name:
            continue
        for row in table_rows(path.read_text(encoding="utf-8"), "Priority"):
            held = votes.setdefault(row.get("Story"), {}).setdefault((int(name[1]), int(name[2])), {})
            held[name[3]] = (row["Priority"], row.get("Points", ""))
    return votes


def far_apart(votes, deck):
    places = [deck.index(vote) for vote in votes]
    return max(places) - min(places) > 1


def still_to_vote(problems):
    waiting = [story for story, problem in problems.items() if problem == NO_VOTES]
    named = [f"{story} {problem}" for story, problem in problems.items() if problem != NO_VOTES]
    return named + ([f"start {VOTERS} agents to vote on {', '.join(waiting)} ({NO_VOTES})"] if waiting else [])


def settle_votes(rounds):
    if not rounds:
        return None, NO_VOTES
    sprint, turn = max(rounds)
    votes = rounds[sprint, turn]
    if len(votes) < VOTERS and set(votes) not in SOLE_VOTERS:
        return None, f"has {len(votes)} of {VOTERS} votes in round {turn}"
    decks = (PRIORITY_DECK, POINTS_DECK)
    if any(vote not in map(str, deck) for pair in votes.values() for vote, deck in zip(pair, decks)):
        return None, "has a vote that is not a card in the deck"
    columns = [sorted(map(int, column)) for column in zip(*votes.values())]
    if turn == 1 and any(far_apart(column, deck) for column, deck in zip(columns, decks)):
        shown = "; ".join(f"{name} {', '.join(map(str, column))}" for name, column in zip(("priority", "points"), columns))
        return None, f"needs a second vote ({shown})"
    priority, points = map(statistics.median_high, columns)
    if points == POINTS_DECK[-1]:
        return None, f"was voted {points} points; split it and vote on the parts"
    return (priority, points), None


def planning_poker(data, root):
    votes = poker_votes(root)
    settled = {item["id"]: settle_votes(votes.get(item["id"])) for item in data["backlog"] if item["status"] != "done"}
    return ({story: numbers for story, (numbers, _) in settled.items() if numbers},
            still_to_vote({story: problem for story, (_, problem) in settled.items() if problem}))


def card_gaps(card, points, voted=None):
    gaps = []
    row = re.search(r"^\|\s*Title\s*\|\s*Priority\s*\|\s*Points\s*\|\s*\n\|[-:| ]+\|\s*\n\|(.+)\|\s*$", card, re.MULTILINE)
    title, priority, size = ([cell.strip(" *") for cell in row[1].split("|")] + [""] * 3)[:3] if row else ("",) * 3
    if not title:
        gaps.append("a Title, Priority and Points row")
    elif voted and (priority, size) != tuple(map(str, voted)):
        gaps.append(f"the voted priority {voted[0]} and points {voted[1]}")
    if title and (points is None or size != f"{points:g}"):
        gaps.append("the same points as metrics.json")
    story, _, criteria = card.partition("Acceptance criteria")
    if not re.search(r"\bAs .+?\bI want .+?\bso that\b", story.replace("*", ""), re.DOTALL | re.IGNORECASE):
        gaps.append('"As a ..., I want to ..., so that ..."')
    if len(re.findall(r"^\d+[.)] +\S", criteria, re.MULTILINE)) < FEWEST_CRITERIA:
        gaps.append(f"at least {FEWEST_CRITERIA} numbered acceptance criteria")
    return gaps


def incomplete_cards(data, records, voted):
    backlog = next((record["body"] for record in records if record["path"] == "PRODUCT_BACKLOG.md"), "")
    cards = story_cards(backlog, [item["id"] for item in data["backlog"]])
    gaps = {item["id"]: card_gaps(cards.get(item["id"], ""), item["points"], voted.get(item["id"]))
            for item in data["backlog"] if item["status"] != "done"}
    return [f"{story} needs {', '.join(missing)}" for story, missing in gaps.items() if missing]


def check_files(name, paths):
    return sorted((path for path in paths if re.fullmatch(rf"{re.escape(name)}(-\d+)?\.md", path)), key=lambda path: (len(path), path))


def plan_check_problem(sprint, bodies):
    name = f"sprints/SPRINT-{sprint:02}{PLAN_CHECK}"
    checks = check_files(name, bodies)
    again = f'start an agent with the instruction "Read .scrum/PLAN_CHECK.md and check the plan of Sprint {sprint}"'
    if not checks:
        return f"no {name}.md; {again}"
    last = checks[-1]
    reaches = [row["Reach"].lower() for row in table_rows(bodies[last], "Reach")]
    if not reaches or any(not reach.startswith(REACHES) for reach in reaches):
        return f'{last} does not give the reach of each piece of information as {", ".join(REACHES)}; {again}'
    request = bodies.get("PRODUCT_GOAL.md", "").partition(REQUEST)[2]
    if any(reach.startswith("same building") for reach in reaches) and not ASKED_FOR_ON_SITE.search(request):
        return (f"{last} shows information that reaches people only in the same building, and the user did not ask for that; "
                f"change the design so that it works from their own connection, then {again}")
    if PASSED.search(bodies[last]):
        return None
    if len(checks) < CHECKS_BEFORE_BUILDING:
        return (f'{last} does not say "Verdict: pass"; make each change it lists, keep the file, then {again}. If it turns on '
                'what the user meant, do not stop to ask the user: plan for the reading that serves every person in the '
                'request, record it as an assumption and put the question in the Sprint report')
    planning = bodies[f"sprints/SPRINT-{sprint:02}-PLANNING.md"]
    if not planning.partition(AFTER_LAST_CHECK)[2].strip(" :*#\n"):
        return (f'{last} was the last check; make each change it lists, say what you did under "{AFTER_LAST_CHECK}" at the '
                "end of the planning file and build. Do not have the plan checked again")
    return None


def case_number(row):
    return row.get("Case", "").partition(" ")[0]


def test_cases(bodies):
    return [(case_number(row), re.findall(r"[\w-]+", row.get("Story", "")))
            for row in table_rows(bodies.get("EVIDENCE.md", ""), "Expected") if row.get("Case")]


def stories_without_cases(data, bodies):
    covered = {story for _, stories in test_cases(bodies) for story in stories}
    return [item["id"] for item in data["backlog"] if item["status"] == "in_progress" and item["id"] not in covered]


def plan_problems(data, records, root):
    bodies = {record["path"]: record["body"] for record in records}
    sprint = sum(sprint["state"] == "completed" for sprint in data["sprints"]) + 1
    planning = bodies.get(f"sprints/SPRINT-{sprint:02}-PLANNING.md", "")
    if not planning or re.search(r"^State: not run", planning, re.MULTILINE):
        return sprint, None
    problems = []
    voted, unsettled = planning_poker(data, root)
    if unsettled:
        problems.append("Planning Poker is not finished (see .scrum/PLANNING_POKER.md): " + "; ".join(unsettled))
    check_problem = plan_check_problem(sprint, bodies)
    if check_problem:
        problems.append(check_problem)
    elif stories_without_cases(data, bodies):
        problems.append("EVIDENCE.md has no test cases for " + ", ".join(stories_without_cases(data, bodies))
                        + "; the plan checker writes them there, each with its own number in the Case column")
    if not bodies.get("PRODUCT_GOAL.md", "").partition(REQUEST)[2].strip(" :*\n"):
        problems.append(f'"{REQUEST}" is blank in PRODUCT_GOAL.md')
    if not data["backlog"]:
        problems.append("metrics.json has no stories")
    incomplete = incomplete_cards(data, records, voted)
    if incomplete:
        problems.append("story cards in PRODUCT_BACKLOG.md do not follow STORY_CARD.md: " + "; ".join(incomplete))
    if sprint == 1 and len(data["backlog"]) > SINGLE_SPRINT_STORIES and all(
            item["status"] != "backlog" for item in data["backlog"]):
        problems.append(f"Sprint 1 takes all {len(data['backlog'])} stories; keep the ones its Goal can do without for later")
    return sprint, problems


def table_rows(body, column):
    rows, header = [], None
    for line in body.splitlines():
        if not line.strip().startswith("|"):
            header = None
            continue
        cells = [cell.strip(" *`") for cell in line.strip().strip("|").split("|")]
        if header is None:
            header = cells
        elif column in header and set("".join(cells)) - set("-: "):
            rows.append(dict(zip(header, cells)))
    return rows


def saved_proof(text, root):
    names = re.findall(r"[\w./-]*\w\.\w+", text)
    files = [root / "evidence" / re.sub(r"^(.*\.scrum/)?evidence/", "", name) for name in names]
    return [file for file in files if file.is_file() and file.stat().st_size]


def read_json(text):
    try:
        return json.loads(text)
    except ValueError:
        return {}


def fingerprint_checks(bodies, root):
    path, page = root / FINGERPRINTS, root / PAGE
    held = read_json(path.read_text(encoding="utf-8")) if path.is_file() else {}
    shown = PAGE_DATA.search(page.read_text(encoding="utf-8")) if page.is_file() else None
    last = read_json(shown[1]).get("fingerprints", {}) if shown else {}
    known = {**held, **last}
    now = {name: hashlib.sha256(body.encode()).hexdigest() for name, body in bodies.items()
           if name.startswith("checks/") or RESULT_CHECK in name}
    first = {name: digest for name, digest in now.items() if name not in known and FINISHED.search(bodies[name])}
    kept = {**known, **first}
    if kept != held:
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(kept, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return {name for name, digest in known.items() if now.get(name) != digest}, set(known) | set(now), kept, known != held


def last_check(name, bodies, fingerprints):
    changed, known, *_ = fingerprints
    checks = check_files(name, known)
    if not checks:
        return None, f"no {name}.md"
    if checks[-1] in changed:
        return None, f"{checks[-1]} was changed or removed after it was finished, so it no longer counts"
    if not FINISHED.search(bodies[checks[-1]]):
        return None, f"{checks[-1]} gives no verdict"
    return checks[-1], None


def check_again(sentence, name, fingerprints):
    checks = check_files(name, fingerprints[1])
    if not checks:
        return f'"{sentence}"'
    number = re.search(r"-(\d+)\.md$", checks[-1])
    return f'"{sentence}. Your file is .scrum/{name}-{int(number[1]) + 1 if number else 2}.md"'


def row_gaps(row, root):
    gaps = []
    observed = row.get("Observed result", "")
    if not observed or UNOBSERVED.search(observed):
        gaps.append("no observed result")
    if not saved_proof(row.get("Proof", ""), root):
        gaps.append("no saved proof in .scrum/evidence")
    if not row.get("Works?", "").lower().startswith("yes"):
        gaps.append("not shown to work")
    return gaps


def story_check_gaps(story, bodies, root, fingerprints, screens):
    cases = [case for case, stories in test_cases(bodies) if story in stories]
    if not cases:
        return ["no test cases"]
    path, problem = last_check(f"checks/{story}{STORY_CHECK}", bodies, fingerprints)
    if problem:
        return [problem]
    if not PASSED.search(bodies[path]):
        return [f"{path} did not pass"]
    checked = {case_number(row): row_gaps(row, root) for row in table_rows(bodies[path], "Case")}
    gaps = {case: checked.get(case, [f"not in {path}"]) for case in cases}
    unseen = ["no saved screenshot of its screen"] if screens and not saved_images(bodies[path], root) else []
    return [f"{case}: {', '.join(missing)}" for case, missing in gaps.items() if missing] + unseen


def done_on_a_board(records):
    return [row["ID"] for record in records if re.fullmatch(r"sprints/SPRINT-\d+\.md", record["path"])
            for row in table_rows(record["body"], "State") if row.get("State", "").lower() == "done"]


def unchecked_stories(data, records, bodies, root, fingerprints):
    if "EVIDENCE.md" not in bodies:
        return []
    screens = has_screens(root.resolve().parent)
    done = [item["id"] for sprint in data["sprints"] if sprint["state"] == "completed"
            for item in sprint.get("velocity_items", []) if item["dod_met"]]
    problems = []
    for story in dict.fromkeys(done + done_on_a_board(records)):
        gaps = story_check_gaps(story, bodies, root, fingerprints, screens)
        if gaps:
            again = check_again(f"Read .scrum/STORY_CHECK.md and check story {story}", f"checks/{story}{STORY_CHECK}", fingerprints)
            problems.append(f"{story} ({'; '.join(gaps)}). Start an agent with the instruction {again}")
    return problems


def saved_images(text, root):
    return [file for file in saved_proof(text, root) if file.suffix.lower() in IMAGES]


def has_screens(project):
    for _, folders, files in os.walk(project):
        folders[:] = [name for name in folders if not name.startswith(".") and name not in NOT_THE_PRODUCT]
        if any(name.lower().endswith(SCREENS) for name in files):
            return True
    return False


def use_gaps(body, root):
    journeys = table_rows(body, "Read on screen")
    inputs = [row for row in table_rows(body, "Kind of input")
              if not any(NOT_APPLICABLE.search(row.get(column, "")) for column in ("Where, and what I sent", "Works?"))]
    if (journeys or inputs) and not any(saved_proof(row.get("Proof", ""), root) for row in journeys + inputs):
        return ["no proof saved in .scrum/evidence"]
    gaps = []
    if not any(saved_proof(row.get("Proof", ""), root) for row in journeys):
        gaps.append("nothing followed from the person who gives it to the person who needs it, with proof")
    kinds = [row.get("Kind of input", "").lower() for row in inputs if saved_proof(row.get("Proof", ""), root)]
    if not any(kind.startswith(NO_INPUT) for kind in kinds):
        missing = [kind for kind in BAD_INPUT if not any(tried.startswith(kind) for tried in kinds)]
        if missing:
            gaps.append(f"no bad input tried with proof of these kinds: {', '.join(missing)}; a row marked n/a does not count as tried")
    unproven = [next(iter(row.values())) for row in journeys + inputs if row.get("Works?", "").lower() != "yes"]
    if PASSED.search(body) and unproven:
        gaps.append(f"a pass although a row does not say that it works: {', '.join(unproven)}")
    return gaps


def result_problem(data, bodies, root, fingerprints):
    closed = sum(sprint["state"] == "completed" for sprint in data["sprints"])
    if not closed:
        return None
    name = f"sprints/SPRINT-{closed:02}{RESULT_CHECK}"
    again = "start an agent with the instruction " + check_again(
        f"Read .scrum/RESULT_CHECK.md and check the result of Sprint {closed}", name, fingerprints)
    path, problem = last_check(name, bodies, fingerprints)
    if problem:
        return f"{problem}; {again}"
    body = bodies[path]
    if has_screens(root.resolve().parent):
        if not saved_images(body, root):
            return (f"{path} names no saved screenshot, but the result has screens; {again}. "
                    "It can use them with .scrum/browse.py, which needs only an installed Chrome or Edge")
        gaps = use_gaps(body, root)
        if gaps:
            return f"{path} has {'; '.join(gaps)}; {again}"
    if not PASSED.search(body) and all(item["status"] == "done" for item in data["backlog"]):
        return f"{path} does not say \"Verdict: pass\" and the backlog is empty; add its problems as stories"
    return None


def unfinished_records(data, records):
    bodies = {record["path"]: record["body"] for record in records}
    paths = [f"sprints/SPRINT-{position:02}{suffix}.md"
             for position, sprint in enumerate(data["sprints"], 1) if sprint["state"] == "completed"
             for suffix, _ in SPRINT_RECORDS]
    return [path for path in paths
            if path not in bodies or re.search(r"^State: (not run|planned)", bodies[path], re.MULTILINE)]


def render(data, records=(), missing=(), unfinished=(), fingerprints=()):
    payload = json.dumps({"data": data, "metrics": metrics(data), "records": list(records),
                          "missing": list(missing), "unfinished": list(unfinished),
                          "fingerprints": dict(fingerprints)}, ensure_ascii=True, allow_nan=False)
    # JSON is text in a script element: prevent HTML parser termination/XSS.
    payload = payload.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    return (BASE / "assets/dashboard.html").read_text(encoding="utf-8").replace("__DATA_JSON__", payload)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--input", type=Path)
    source.add_argument("--demo", action="store_true")
    source.add_argument("--records", type=Path,
                        help="Scrum workspace folder: shows its metrics.json and Markdown records on one refreshable page")
    parser.add_argument("--output", type=Path, help="Defaults to dashboard/index.html inside --records")
    args = parser.parse_args()
    if args.output is None and args.records is None:
        parser.error("--output is required with --input or --demo")
    output = args.output or args.records / PAGE
    try:
        records, missing = read_records(args.records) if args.records else ([], [])
        path = args.records / "metrics.json" if args.records else BASE / "assets/demo.json" if args.demo else args.input
        data = json.loads(path.read_text(encoding="utf-8"))
        validate(data)
        unfinished = unfinished_records(data, records) if args.records else []
        bodies = {record["path"]: record["body"] for record in records}
        fingerprints = fingerprint_checks(bodies, args.records) if args.records else None
        html = render(data, records, missing, unfinished, fingerprints[2] if fingerprints else ())
        if output.exists() and not (args.records and GENERATED in output.read_text(encoding="utf-8")):
            raise ValueError("Output exists; choose a new filename")
        output.parent.mkdir(parents=True, exist_ok=True)
        with output.open("w" if args.records else "x", encoding="utf-8", newline="\n") as out:
            out.write(html)
    except KeyError as error:
        parser.exit(2, f"Dashboard not generated: missing field {error}\n")
    except (ValueError, TypeError, OSError) as error:
        parser.exit(2, f"Dashboard not generated: {error}\n")
    print(f"Created {output.resolve()} (embedded data stays local unless shared)")
    if fingerprints and fingerprints[3]:
        print(f"{FINGERPRINTS} was edited by hand and has been put back. It does not decide what counts: "
              "only a new check by an agent does. Tell the user in the Sprint report")
    if missing:
        print("Records not found: " + ", ".join(missing))
    if unfinished:
        print("Closed Sprint with blank or missing records: " + ", ".join(unfinished))
        return 1
    if args.records:
        voted, unsettled = planning_poker(data, args.records)
        if voted:
            print("Planning Poker, highest priority first: " + "; ".join(
                f"{story} priority {priority}, points {points}"
                for story, (priority, points) in sorted(voted.items(), key=lambda vote: (-vote[1][0], vote[1][1]))))
        if voted and unsettled:
            print("Still to vote: " + "; ".join(unsettled))
        unchecked = unchecked_stories(data, records, bodies, args.records, fingerprints)
        if unchecked:
            print("Counted as Done, but not shown working by a checker: " + "; ".join(unchecked))
            return 1
        problem = result_problem(data, bodies, args.records, fingerprints)
        if problem:
            print(f"The whole result has not passed a check: {problem}")
            return 1
        sprint, problems = plan_problems(data, records, args.records)
        if problems:
            print(f"Sprint {sprint} plan is not ready to build: " + "; ".join(problems))
            return 1
        if problems is not None:
            print(f"Sprint {sprint} plan is ready to build")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
