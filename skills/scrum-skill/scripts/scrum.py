#!/usr/bin/env python3
from __future__ import annotations

import argparse
import contextlib
import importlib.util
import json
import re
import statistics
import subprocess
import sys
from pathlib import Path
from string import Template

SKILL = Path(__file__).resolve().parent.parent
DASHBOARD = SKILL.parent / "scrum-dashboard/scripts/generate_dashboard.py"
REVIEW = SKILL.parent / "sprint-review"
VERSION = json.loads((SKILL / "assets/version.json").read_text(encoding="utf-8"))["version"]
COMMANDS = ("start", "poker", "sprint", "brief", "review", "done", "return", "check", "close", "status")
PRIORITY_DECK = (1, 2, 3, 5, 8)
POINTS_DECK = (*PRIORITY_DECK, 13)
LARGEST_STORY = 8
VOTERS = ("user", "builder", "tester")
FEWEST_CRITERIA = 3
SMALL_GOAL = 3
BUILDER_LIMIT = 13
FIXES = 2
MAX_SPRINTS = 5
IGNORED = "# scrum-skill records\n/.scrum/\n"
SCREENS = (".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte", ".ejs", ".hbs", ".jinja", ".jinja2")
IMAGES = (".png", ".jpg", ".jpeg", ".webp")
CARD_ROW = re.compile(r"^\|\s*Title\s*\|\s*Priority\s*\|\s*Points\s*\|\s*\n\|[-:| ]+\|\s*\n(\|(.+)\|)\s*$", re.MULTILINE)
HEADING = re.compile(r"^### (US-\d+)\b.*$", re.MULTILINE)
LABEL = re.compile(r"^([A-Z][^\n:|]*):[ \t]*$", re.MULTILINE)
RISKS = "Likely failures:"
VERDICT = re.compile(r"^\W*Verdict\W*(pass|changes needed)\b(?!, or)", re.MULTILINE | re.IGNORECASE)
FINDING = re.compile(r"^\|\s*(F\d+)\s*\|.*\|\s*\**yes\b[^|]*\|\s*$", re.MULTILINE | re.IGNORECASE)


class Refused(Exception):
    pass


def read_cards(text):
    headings = list(HEADING.finditer(text))
    ends = [heading.start() for heading in headings[1:]] + [len(text)]
    cards = {}
    for heading, end in zip(headings, ends):
        if heading[1] in cards:
            raise Refused(f"{heading[1]} appears twice in PRODUCT_BACKLOG.md; give each story its own number")
        cards[heading[1]] = text[heading.start():end].strip()
    return cards


def card_row(card):
    row = CARD_ROW.search(card)
    return ([cell.strip(" *") for cell in row[2].split("|")] + [""] * 3)[:3] if row else ["", "", ""]


def card_gaps(card):
    gaps = []
    if not card_row(card)[0]:
        gaps.append("a Title, Priority and Points row")
    if not re.search(r"\bAs .+?\bI want .+?\bso that\b", card.replace("*", ""), re.DOTALL | re.IGNORECASE):
        gaps.append('"As a ..., I want to ..., so that ..."')
    if len(re.findall(r"^\d+[.)] +\S", card, re.MULTILINE)) < FEWEST_CRITERIA:
        gaps.append(f"at least {FEWEST_CRITERIA} numbered criteria")
    return gaps


def whole(value):
    return int(value) if re.fullmatch(r"\d+", value) else None


def table(text, column):
    rows, header = [], None
    for line in text.splitlines():
        if not line.strip().startswith("|"):
            header = None
            continue
        cells = [cell.strip(" *`") for cell in line.strip().strip("|").split("|")]
        if header is None:
            header = cells
        elif column in header and set("".join(cells)) - set("-: "):
            rows.append(dict(zip(header, cells)))
    return rows


def blank_lines(text, template):
    labels = LABEL.findall((SKILL / "assets" / template).read_text(encoding="utf-8"))
    ends = "|".join([*(re.escape(label + ":") for label in labels), RISKS, "#", r"\Z"])
    return [label for label in labels
            if not (found := re.search(rf"^{re.escape(label)}:(.*?)(?=^(?:{ends})|\Z)", text, re.MULTILINE | re.DOTALL)) or not found[1].strip(" \n*-")]


def role_texts():
    parts = re.split(r"^## (.+)\n", (SKILL / "assets/roles.md").read_text(encoding="utf-8"), flags=re.MULTILINE)
    return {name.lower().replace(" ", "-"): f"## {name}\n{body.rstrip()}\n" for name, body in zip(parts[1::2], parts[2::2])}


def verdict(path):
    found = VERDICT.search(path.read_text(encoding="utf-8")) if path.is_file() else None
    return found[1].lower() if found else None


class Project:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.records = self.root / ".scrum"
        self.command = f'{Path(sys.executable).stem} "{Path(__file__).resolve()}"'
        path = self.records / "metrics.json"
        self.state = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None

    def git(self, *arguments, check=True):
        result = subprocess.run(["git", "-C", str(self.root), *arguments], capture_output=True, text=True, encoding="utf-8")
        if check and result.returncode:
            raise Refused(f"git {arguments[0]} failed: {(result.stderr or result.stdout).strip()}")
        return result.stdout.strip() if result.returncode == 0 else None

    def read(self, name):
        path = self.records / name
        return path.read_text(encoding="utf-8") if path.is_file() else ""

    def write(self, name, text):
        path = self.records / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
        return path

    def fill(self, name, template, /, **values):
        text = (SKILL / "assets" / template).read_text(encoding="utf-8")
        return self.write(name, Template(text).substitute(values))

    def save(self):
        self.write("metrics.json", json.dumps(self.state, indent=2, ensure_ascii=False) + "\n")

    @property
    def run(self):
        return self.state["run"]

    @property
    def backlog(self):
        return self.state["backlog"]

    @property
    def open_sprint(self):
        return next((sprint for sprint in self.state["sprints"] if sprint["state"] == "active"), None)

    @property
    def closed(self):
        return sum(sprint["state"] == "completed" for sprint in self.state["sprints"])

    @property
    def small(self):
        return len(self.backlog) <= SMALL_GOAL

    def request(self):
        return self.read("PRODUCT_GOAL.md").partition("## The request, word for word\n")[2].partition("\n## How it is built\n")[0].strip()

    def plan(self):
        return self.read("PRODUCT_GOAL.md").partition("\n## How it is built\n")[2].strip()

    def cards(self):
        return read_cards(self.read("PRODUCT_BACKLOG.md"))

    def sync(self):
        cards = self.cards()
        if not cards:
            raise Refused("There are no story cards in .scrum/PRODUCT_BACKLOG.md yet. Write them in the format in SKILL.md")
        gaps = [f"{story} needs {', '.join(missing)}" for story, card in cards.items() if (missing := card_gaps(card))]
        if gaps:
            raise Refused("Correct these cards in .scrum/PRODUCT_BACKLOG.md: " + "; ".join(gaps))
        held = {item["id"]: item for item in self.backlog}
        fixed = [story for story, item in held.items() if item["status"] != "backlog"
                 and (story not in cards or whole(card_row(cards[story])[2]) != item["points"])]
        if fixed:
            raise Refused(f"{', '.join(fixed)}: a story that was started keeps its card and its points. Put them back; new work is a new card")
        items = []
        for story, card in cards.items():
            title, priority, points = card_row(card)
            item = held.get(story, {"id": story, "status": "backlog", "dod_met": False, "sized_by": "main session"})
            items.append({**item, "title": title, "priority": whole(priority), "points": whole(points)})
        self.state["backlog"] = sorted(items, key=lambda item: -(item["priority"] or 0))
        self.save()
        return cards

    def check_plan(self, cards):
        plan = self.plan()
        blank, problems = blank_lines(plan, "records/product-goal.md"), []
        if blank:
            problems.append(f"Fill in these lines of .scrum/PRODUCT_GOAL.md: {', '.join(blank)}")
        risks = re.findall(r"^\d\.(.*)$", plan.partition(RISKS)[2], re.MULTILINE)
        loose = [str(number) for number, risk in enumerate(risks, 1) if not set(re.findall(r"US-\d+", risk)) & set(cards)]
        if loose or not risks:
            problems.append("Under likely failures in .scrum/PRODUCT_GOAL.md, each line names the failure and the story whose "
                            f"criterion prevents it, such as US-2. Still to do: {', '.join(loose) or 'all'}")
        if problems:
            raise Refused("\n".join(problems))

    def item(self, story):
        return next(item for item in self.backlog if item["id"] == story)

    def selected(self):
        return [item for item in self.backlog if item["status"] == "in_progress"]

    def left(self):
        return [item for item in self.backlog if item["status"] == "backlog"]

    def dirty(self):
        listed = self.git("status", "--porcelain", "--untracked-files=all") or ""
        return [line.strip().partition(" ")[2].strip() for line in listed.splitlines()]

    def group(self, stories):
        unknown = [story for story in stories if story not in {item["id"] for item in self.selected()}]
        if unknown or not stories:
            open_stories = ", ".join(item["id"] for item in self.selected()) or "none"
            raise Refused(f"Not being built in the open Sprint: {', '.join(unknown) or 'no story named'}. Being built: {open_stories}")
        return f"{self.open_sprint['id']}-{'_'.join(stories)}"

    def board(self, stories, state, note=""):
        name = f"sprints/{self.open_sprint['id']}.md"
        lines = self.read(name).split("\n")
        for position, line in enumerate(lines):
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if cells[0] in stories and len(cells) == 5:
                lines[position] = "| " + " | ".join([*cells[:3], state, note.replace("|", "/").replace("\n", " ") or cells[4]]) + " |"
        self.write(name, "\n".join(lines))

    def draw(self):
        if not DASHBOARD.is_file():
            return "The records page needs the scrum-dashboard skill beside this one. The records are in .scrum/"
        result = subprocess.run([sys.executable, str(DASHBOARD), "--records", str(self.records)], capture_output=True, text=True)
        return f"Records page: {self.records / 'dashboard/index.html'}" if result.returncode == 0 else f"The records page was not made: {result.stderr.strip()}"

    def screens(self):
        files = (self.git("ls-files") or "").splitlines()
        return any(name.lower().endswith(SCREENS) for name in files) or bool(self.git("grep", "-ilE", "<!doctype html|<html", check=False))

    def review_files(self, name):
        found = self.records.glob(f"stories/{name}-review-*.md")
        return sorted(found, key=lambda path: int(path.stem.rpartition("-")[2]))


def review_tool():
    path = REVIEW / "scripts/review.py"
    if not path.is_file():
        raise Refused("The sprint-review skill is missing. Install it beside scrum-skill")
    if "sprint_review" not in sys.modules:
        spec = importlib.util.spec_from_file_location("sprint_review", path)
        sys.modules["sprint_review"] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules["sprint_review"])
    return sys.modules["sprint_review"]


def start_agent(sentence, model):
    return f'Start an agent on {model} with exactly this:\n  {sentence}'


MIDDLE = "a middle-priced model (Claude Code: sonnet)"
CHEAPEST = "the cheapest model (Claude Code: haiku)"


FINISH = "write a card for each finding that must be fixed, fill in the Review and the Retrospective in {}, then"


def next_step(project):
    command = project.command
    if project.state is None:
        return f"Next: {command} start --name \"<project>\" with the user's request on standard input"
    if not HEADING.search(project.read("PRODUCT_BACKLOG.md")):
        return (f"Next: fill in {project.records / 'PRODUCT_GOAL.md'} and write the story cards in {project.records / 'PRODUCT_BACKLOG.md'}, "
                f"then {command} poker")
    sprint = project.open_sprint
    if not sprint:
        if not project.backlog:
            return f"Next: {command} poker"
        if not project.left():
            return "The goal is met: nothing is left in the backlog and the last check passed. Tell the user how to start it, what was assumed and what is weak"
        if project.closed >= project.run["max_sprints"]:
            return f"The Sprint limit of {project.run['max_sprints']} is reached. Tell the user what is left"
        if any(not item["points"] or not item["priority"] for item in project.left()):
            return f"Next: {command} poker"
        order = " ".join(item["id"] for item in project.left())
        return f'Next: {command} sprint {order} --goal "<what a user can do afterwards>". Take only the stories this goal needs, highest first'
    groups = {name: group for name, group in project.run["groups"].items() if any(project.item(story)["status"] == "in_progress" for story in group["stories"])}
    for name, group in groups.items():
        stories = " ".join(group["stories"])
        if group.get("head"):
            return f"Next: when the reviewer has returned, {command} done {stories} -- <test command>"
        return f"Next: when the work is committed and reported, {command} review {stories}"
    if project.selected():
        stories = " ".join(item["id"] for item in project.selected())
        return f"Next: {command} brief {stories}. Give one builder the stories that change the same files, up to {BUILDER_LIMIT} points"
    if verdict(project.records / f"sprints/{sprint['id']}-CHECK.md") or not any(project.item(story)["status"] == "done" for story in sprint["stories"]):
        return f"Next: {FINISH.format(project.records / 'sprints' / (sprint['id'] + '.md'))} {command} close"
    return f"Next: {command} check"


def start(project, options):
    if project.state is not None:
        return status(project, options)
    request = sys.stdin.read()
    if not request.strip():
        raise Refused("Give the user's request on standard input, word for word")
    if project.git("rev-parse", "--show-toplevel", check=False) is None:
        project.git("init", "-q")
    fresh = project.git("rev-parse", "--verify", "--quiet", "HEAD", check=False) is None
    if not fresh and project.git("branch", "--show-current") in ("main", "master"):
        project.git("switch", "-qc", "scrum/" + (re.sub(r"[^a-z0-9]+", "-", options.name.lower()).strip("-") or "project"))
    ignore = project.root / ".gitignore"
    held = ignore.read_bytes().decode("utf-8") if ignore.is_file() else ""
    if IGNORED not in held:
        with ignore.open("a", encoding="utf-8", newline="") as stream:
            stream.write(("" if not held or held.endswith("\n") else "\n") + IGNORED)
        project.git("add", ".gitignore")
        project.git("commit", "-qm", "Keep the Scrum records out of Git", "--", ".gitignore")
    project.fill("PRODUCT_GOAL.md", "records/product-goal.md", name=options.name, request=request)
    project.fill("PRODUCT_BACKLOG.md", "records/product-backlog.md")
    project.fill("DEFINITION_OF_DONE.md", "records/definition-of-done.md")
    for folder in ("stories", "votes", "evidence"):
        (project.records / folder).mkdir()
    project.state = {"schema_version": 1, "project": {"name": options.name, "goal": " ".join(request.split()), "data_kind": "project"},
                     "backlog": [], "sprints": [],
                     "run": {"skill_version": VERSION, "max_sprints": options.max_sprints, "groups": {}}}
    project.save()
    return f"Records are in {project.records}. Work is on branch {project.git('branch', '--show-current')}.\n{next_step(project)}"


def far_apart(votes, deck):
    places = [deck.index(vote) for vote in votes]
    return max(places) - min(places) > 1


def cast(project, sprint, turn):
    votes = {}
    for voter in VOTERS:
        for row in table(project.read(f"votes/SPRINT-{sprint:02}-ROUND-{turn}-{voter}.md"), "Priority"):
            priority, points = whole(row["Priority"]), whole(row.get("Points", ""))
            if priority in PRIORITY_DECK and points in POINTS_DECK:
                votes.setdefault(row.get("Story"), {})[voter] = (priority, points, row.get("Why", ""))
    return votes


def ask_voters(project, sprint, turn, stories, cards, votes):
    earlier = "" if turn == 1 else "## Round 1 votes and reasons\n\n| Story | Voter | Priority | Points | Why |\n| --- | --- | --- | --- | --- |\n" + "".join(
        f"| {story} | {voter} | {priority} | {points} | {why} |\n" for story in stories for voter, (priority, points, why) in votes[story].items())
    brief = project.fill("briefs/vote.md", "briefs/vote.md", request=project.request(), cards="\n\n".join(cards[story] for story in stories),
                         earlier=earlier, folder=project.records / "votes", file=f"SPRINT-{sprint:02}-ROUND-{turn}")
    present = cast(project, sprint, turn)
    missing = [voter for voter in VOTERS if any(voter not in present.get(story, {}) for story in stories)]
    lines = [f'  Read {brief} and vote as "{voter}".' for voter in missing]
    return (f"Planning Poker, round {turn}, for {', '.join(stories)}. Start {len(missing)} agent(s) at the same time on {CHEAPEST}, one per line:\n"
            + "\n".join(lines) + f"\nNext: when they have returned, {project.command} poker")


def poker(project, options):
    cards = project.sync()
    project.check_plan(cards)
    waiting = [item["id"] for item in project.left() if not item["points"] or not item["priority"]]
    first = cast(project, project.closed + 1, 1)
    if waiting and not options.vote and not any(story in first for story in waiting):
        return (f"{', '.join(waiting)}: put a priority (1, 2, 3, 5, 8) and points (1, 2, 3, 5, 8) on the cards yourself, or let three "
                f"cheap agents vote: {project.command} poker --vote.\n"
                f"Next: {project.command} poker")
    if waiting:
        sprint = project.closed + 1
        second = cast(project, sprint, 2)
        if any(len(first.get(story, {})) < len(VOTERS) for story in waiting):
            return ask_voters(project, sprint, 1, waiting, cards, {})
        text, again = project.read("PRODUCT_BACKLOG.md"), []
        for story in waiting:
            votes = [vote[:2] for vote in second.get(story, {}).values()]
            settled = len(votes) == len(VOTERS)
            if not settled:
                votes = [vote[:2] for vote in first[story].values()]
                settled = not any(far_apart(column, deck) for column, deck in zip(zip(*votes), (PRIORITY_DECK, POINTS_DECK)))
            if not settled:
                again.append(story)
                continue
            priority, points = map(statistics.median, zip(*votes))
            card, title = cards[story], card_row(cards[story])[0]
            text = text.replace(card, card.replace(CARD_ROW.search(card)[1], f"| {title} | {priority} | {points} |", 1), 1)
            project.item(story)["sized_by"] = "voted"
        project.write("PRODUCT_BACKLOG.md", text)
        cards = project.sync()
        if again:
            return ask_voters(project, sprint, 2, again, cards, first)
    order = "\n".join(f"  {item['id']} {item['title']}: priority {item['priority']}, {item['points']} points" for item in project.left())
    return f"In order of value:\n{order}\n{next_step(project)}"


def sprint(project, options):
    cards = project.sync()
    project.check_plan(cards)
    if project.open_sprint:
        raise Refused(f"{project.open_sprint['label']} is still open. {next_step(project)}")
    if project.closed >= project.run["max_sprints"]:
        raise Refused(next_step(project))
    left = {item["id"]: item for item in project.left()}
    unknown = [story for story in options.stories if story not in left]
    if unknown or not options.stories:
        raise Refused(f"Not in the backlog: {', '.join(unknown) or 'no story named'}. In the backlog: {', '.join(left)}")
    chosen = [left[story] for story in options.stories]
    if any(not item["points"] or not item["priority"] for item in left.values()):
        raise Refused(f"Some stories have no numbers. Next: {project.command} poker")
    large = [item["id"] for item in chosen if item["points"] > LARGEST_STORY]
    if large:
        raise Refused(f"{', '.join(large)} has more than {LARGEST_STORY} points; split it into smaller cards")
    if not project.closed and len(left) > SMALL_GOAL and len(chosen) == len(left):
        raise Refused("Leave for a later Sprint what this goal can do without, so that the review can still change it")
    number = project.closed + 1
    name = f"SPRINT-{number:02}"
    rows = "\n".join(f"| {item['id']} | {item['title']} | {item['points']} | to do | {item['sized_by']} sized it |" for item in chosen)
    project.fill(f"sprints/{name}.md", "records/sprint.md", number=number, goal=options.goal, rows=rows)
    if not project.state.get("baseline"):
        project.state["baseline"] = {"scope_points": sum(item["points"] for item in project.backlog), "unestimated_count": 0}
        project.run["scope"] = {item["id"]: item["points"] for item in project.backlog}
    project.state["sprints"].append({"id": name, "label": f"Sprint {number}", "state": "active", "stories": options.stories})
    for item in chosen:
        item["status"] = "in_progress"
    project.run["groups"] = {}
    project.save()
    return f"Sprint {number} is open: {options.goal}\n{project.draw()}\n{next_step(project)}"


def brief(project, options):
    if not project.open_sprint:
        raise Refused(f"No Sprint is open. {next_step(project)}")
    name = project.group(options.stories)
    cards, roles = project.sync(), role_texts()
    chosen = [role.strip() for role in options.roles.split(",") if role.strip()]
    unknown = [role for role in chosen if role not in roles]
    if unknown:
        raise Refused(f"Unknown role {', '.join(unknown)}. Choose from {', '.join(roles)}")
    points = sum(project.item(story)["points"] for story in options.stories)
    if points > BUILDER_LIMIT:
        raise Refused(f"{points} points are too many for one builder; give each at most {BUILDER_LIMIT}")
    taken = [story for story in options.stories if any(story in group["stories"] for group in project.run["groups"].values())]
    if taken and name not in project.run["groups"]:
        raise Refused(f"{', '.join(taken)} already has a brief. {next_step(project)}")
    path = project.fill(f"briefs/{name}-build.md", "briefs/build.md", stories=", ".join(options.stories), root=project.root,
                        request=project.request(), plan=project.plan(), done=project.read("DEFINITION_OF_DONE.md").strip(),
                        cards="\n\n".join(cards[story] for story in options.stories), roles="\n".join(roles[role] for role in chosen),
                        report=project.records / f"stories/{name}-report.md", browser=REVIEW / "scripts/browse.py")
    project.run["groups"].setdefault(name, {"stories": options.stories, "roles": chosen, "base": project.git("rev-parse", "HEAD"),
                                            "before": project.dirty(), "heads": []})
    project.board(options.stories, "building")
    project.save()
    if project.small:
        how = f"This goal is small, so build it yourself: read {path} and do what it says."
    else:
        how = start_agent(f"Read {path} and do what it says.", MIDDLE) + "\nKeep its name: findings go back to the same agent."
    return f"{how}\n{next_step(project)}"


def known_group(project, stories):
    name = project.group(stories)
    if name not in project.run["groups"]:
        raise Refused(f"Name the stories as they were briefed. {next_step(project)}" if project.run["groups"]
                      else f"{', '.join(stories)} has no brief. {next_step(project)}")
    return name, project.run["groups"][name]


def give_back(project, stories):
    return (f"{', '.join(stories)} failed {FIXES + 1} reviews. Do not fix it again: {project.command} return {' '.join(stories)} --reason \"<why>\", "
            "then split or rewrite the card")


def uncommitted(project, group):
    return [name for name in project.dirty() if name not in group["before"]]


def review(project, options):
    name, group = known_group(project, options.stories)
    report = project.records / f"stories/{name}-report.md"
    if not report.is_file():
        raise Refused(f"There is no report at {report}. The builder writes it when the work is finished")
    loose = uncommitted(project, group)
    if loose:
        raise Refused(f"The builder has to commit or remove these first: {', '.join(loose)}")
    done, head = project.review_files(name), project.git("rev-parse", "HEAD")
    turn = len(done) + 1
    if turn > FIXES + 1 and verdict(done[-1]) != "pass":
        raise Refused(give_back(project, options.stories))
    heads = group["heads"][:len(done)]
    base = heads[-1] if heads else group["base"]
    if head == base:
        raise Refused(f"There is no commit since {'the last review' if heads else 'the brief'}, so there is nothing to review")
    diff = f"briefs/{name}-review-{turn}.diff"
    project.write(diff, "\n\n".join(project.git(*arguments, f"{base}..{head}") for arguments in
                                    (("log", "--format=%h %s"), ("diff", "--stat"), ("diff", "-U10"))) + "\n")
    cards, roles = project.cards(), role_texts()
    path = project.fill(f"briefs/{name}-review-{turn}.md", "briefs/review.md" if turn == 1 else "briefs/rereview.md",
                        stories=", ".join(options.stories), root=project.root, request=project.request(),
                        cards="\n\n".join(cards[story] for story in options.stories), done=project.read("DEFINITION_OF_DONE.md").strip(),
                        roles="\n".join(roles[role] for role in group["roles"]), diff=project.records / diff, report=report,
                        earlier=done[-1] if done else "", file=project.records / f"stories/{name}-review-{turn}.md")
    group["heads"], group["head"] = [*heads, head], head
    project.board(options.stories, "in review")
    project.save()
    return f"{start_agent(f'Read {path} and do what it says.', MIDDLE)}\n{next_step(project)}"


def done(project, options):
    name, group = known_group(project, options.stories)
    reviews, stories = project.review_files(name), " ".join(options.stories)
    if len(reviews) < len(group["heads"]) or not reviews:
        raise Refused(f"There is no review of this yet. Next: {project.command} review {stories}")
    result = verdict(reviews[-1])
    if result is None:
        raise Refused(f"{reviews[-1]} has no line \"Verdict: pass\" or \"Verdict: changes needed\"; have it reviewed again")
    if result != "pass":
        if len(reviews) > FIXES:
            raise Refused(give_back(project, options.stories))
        send = f"Fix the must-fix findings in {reviews[-1]}, as your brief {project.records / f'briefs/{name}-build.md'} says under Findings."
        raise Refused(f"Changes are needed. Send this to the agent that built it, or start a new one with it:\n  {send}\n"
                      f"Next: when it has returned, {project.command} review {stories}")
    loose = uncommitted(project, group)
    if loose or project.git("rev-parse", "HEAD") != group["head"]:
        raise Refused(f"The code changed after its review ({', '.join(loose) or 'new commits'}). Commit it, then {project.command} review {stories}")
    if options.no_tests:
        proof = f"No automated tests: {options.no_tests}"
    elif options.tests:
        command = options.tests[0] if len(options.tests) == 1 else " ".join(options.tests)
        result = subprocess.run(command, shell=True, cwd=project.root, capture_output=True, text=True, encoding="utf-8", errors="replace")
        shown = (result.stdout + result.stderr).strip()
        if result.returncode:
            raise Refused(f"The tests failed, exit {result.returncode}:\n{shown[-1500:]}\nSend this to the builder, then have the fix reviewed")
        proof = f"`{command}`: {(shown.splitlines() or ['no output'])[-1][:120]}"
    else:
        raise Refused(f"Add the test command: {project.command} done {stories} -- <test command>")
    for story in options.stories:
        project.item(story).update(status="done", dod_met=True)
    project.board(options.stories, "done", proof)
    del project.run["groups"][name]
    project.run.setdefault("roles", []).extend(role for role in group["roles"] if role not in project.run.get("roles", []))
    project.save()
    return f"Done: {', '.join(options.stories)}. {proof}\n{next_step(project)}"


def give_up(project, options):
    project.group(options.stories)
    for story in options.stories:
        project.item(story)["status"] = "backlog"
    project.board(options.stories, "returned", options.reason)
    project.run["groups"] = {name: group for name, group in project.run["groups"].items() if not set(group["stories"]) & set(options.stories)}
    project.save()
    return f"Returned to the backlog: {', '.join(options.stories)}\n{next_step(project)}"


def check(project, options):
    current = project.open_sprint
    if not current:
        raise Refused(f"No Sprint is open. {next_step(project)}")
    cards = project.sync()
    if project.selected():
        raise Refused(f"Still being built: {', '.join(item['id'] for item in project.selected())}. {next_step(project)}")
    finished = [item["id"] for item in project.backlog if item["status"] == "done"]
    earlier = project.records / f"sprints/SPRINT-{project.closed:02}-CHECK.md"
    since = review_tool().FIRST if not earlier.is_file() else (
        f"An earlier review is in `{earlier}`. Repeat what it found wrong first, then try {', '.join(current['stories'])} fully, "
        "then walk once through the rest.")
    roles = role_texts()
    more = "## What should work now\n\n" + "\n\n".join([*(cards[story] for story in finished), *(roles[role] for role in project.run.get("roles", []))]) + "\n"
    try:
        shown = review_tool().prepare(project.root, project.request(), project.records / f"sprints/{current['id']}-CHECK.md",
                                      project.records / "evidence", project.records / f"briefs/{current['id']}-check.md", since, more)
    except review_tool().Refused as reason:
        raise Refused(str(reason))
    return (f"{shown}\n"
            f"Next: when it has returned, read {project.records / 'sprints' / (current['id'] + '-CHECK.md')}, {FINISH.format(project.records / 'sprints' / (current['id'] + '.md'))} "
            f"{project.command} close")


def proof_problem(project, text):
    named = {Path(name).name for name in re.findall(r"[\w./-]*\w\.\w+", text)}
    saved = [path for path in (project.records / "evidence").glob("*") if path.name in named and path.stat().st_size]
    if not saved:
        return "names no file saved in .scrum/evidence"
    if project.screens() and not any(path.suffix.lower() in IMAGES for path in saved):
        return "names no saved screenshot, although the result has screens"
    return None


def close(project, options):
    current = project.open_sprint
    if not current:
        raise Refused(f"No Sprint is open. {next_step(project)}")
    cards = project.sync()
    if project.selected():
        raise Refused(f"Still being built: {', '.join(item['id'] for item in project.selected())}. {next_step(project)}")
    finished = [project.item(story) for story in current["stories"] if project.item(story)["status"] == "done"]
    result = "nothing finished"
    if finished:
        name = f"{current['id']}-CHECK.md"
        text, result = project.read(f"sprints/{name}"), verdict(project.records / f"sprints/{name}")
        if result is None:
            raise Refused(f"sprints/{name} is missing or has no line \"Verdict: pass\" or \"Verdict: changes needed\". Next: {project.command} check")
        problem = proof_problem(project, text)
        if problem:
            raise Refused(f"sprints/{name} {problem}. Next: {project.command} check")
        serious = FINDING.findall(text)
        if result != "pass" and not serious:
            raise Refused(f"sprints/{name} asks for changes but lists no finding that must be fixed. Next: {project.command} check")
        number = project.closed + 1
        origins = " ".join(re.findall(rf"^Origin:.*Sprint {number} check.*$", "\n".join(cards.values()), re.MULTILINE))
        loose = [finding for finding in serious if finding not in re.findall(r"F\d+", origins)]
        if loose:
            raise Refused(f"Write a story card for {', '.join(loose)} in .scrum/PRODUCT_BACKLOG.md, with the line "
                          f"\"Origin: Sprint {number} check, {loose[0]}\". One card may cover several. Then {project.command} close")
    blank = blank_lines(project.read(f"sprints/{current['id']}.md"), "records/sprint.md")
    if blank:
        raise Refused(f"Fill in these lines of sprints/{current['id']}.md: {', '.join(blank)}")
    before = project.run["scope"]
    now = {item["id"]: item["points"] or 0 for item in project.backlog}
    current.update(state="completed",
                   snapshot={"scope_points": sum(now.values()),
                             "completed_points": sum(item["points"] for item in project.backlog if item["status"] == "done"),
                             "unestimated_count": sum(not item["points"] for item in project.backlog)},
                   scope_changes={"added_points": sum(points for story, points in now.items() if story not in before),
                                  "removed_points": sum(points for story, points in before.items() if story not in now),
                                  "reestimated_delta": sum(points - before[story] for story, points in now.items() if story in before)},
                   velocity_items=[{"id": item["id"], "points": item["points"], "dod_met": True} for item in finished])
    project.run["scope"] = now
    project.save()
    if not finished:
        ending = "This Sprint finished nothing, so the run stops. Tell the user why, and what is needed to go on"
    else:
        ending = next_step(project)
        if ending.startswith("Next:"):
            ending = f"Sprint {project.closed + 1} starts now, in this turn. {ending}"
        if not re.search(r"^\W*Checked by\W*a separate agent", text, re.MULTILINE | re.IGNORECASE):
            ending += "\nThe check of this Sprint was not made by a separate agent. Say so in the report to the user"
    return f"{current['label']} is closed: {sum(item['points'] for item in finished)} points, check: {result}.\n{project.draw()}\n{ending}"


def status(project, options):
    if project.state is None:
        raise Refused(next_step(project))
    with contextlib.suppress(Refused):
        project.sync()
    rows = "\n".join(f"  {item['id']} {item['title']}: {item['status'].replace('_', ' ')}, {item['points'] or '-'} points" for item in project.backlog)
    current = project.open_sprint
    return f"{project.state['project']['name']}: {current['label'] + ' is open' if current else f'{project.closed} Sprints closed'}\n{rows}\n{next_step(project)}"


ACTIONS = dict(zip(COMMANDS, (start, poker, sprint, brief, review, done, give_up, check, close, status)))


def positive(value):
    if int(value) < 1:
        raise argparse.ArgumentTypeError("must be 1 or more")
    return int(value)


def parse(arguments):
    place = arguments.index("--") if "--" in arguments else len(arguments)
    parser = argparse.ArgumentParser(description="Keep the state of a Scrum run, write each agent's brief and name the next step.")
    parser.add_argument("--root", default=".")
    commands = parser.add_subparsers(dest="command", required=True)
    for name in COMMANDS:
        command = commands.add_parser(name)
        if name in ("sprint", "brief", "review", "done", "return"):
            command.add_argument("stories", nargs="*")
        if name == "start":
            command.add_argument("--name", required=True)
            command.add_argument("--max-sprints", type=positive, default=MAX_SPRINTS)
        if name == "sprint":
            command.add_argument("--goal", required=True)
        if name == "poker":
            command.add_argument("--vote", action="store_true")
        if name == "brief":
            command.add_argument("--roles", default="")
        if name == "return":
            command.add_argument("--reason", required=True)
        if name == "done":
            command.add_argument("--no-tests", metavar="REASON")
    options = parser.parse_args(arguments[:place])
    options.tests = arguments[place + 1:]
    return options


def main(arguments=None):
    options = parse(sys.argv[1:] if arguments is None else arguments)
    try:
        print(ACTIONS[options.command](Project(options.root), options))
        return 0
    except Refused as reason:
        print(f"Not done. {reason}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
