import contextlib
import importlib.util
import io
import json
import re
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

REPO = Path(__file__).resolve().parents[1]
SKILL = REPO / "skills/scrum-skill"
spec = importlib.util.spec_from_file_location("scrum", SKILL / "scripts/scrum.py")
scrum = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scrum)

REQUEST = "Build me a site for lending tools. It costs $0 & \"works\".\n\nNo accounts.\n"
CARD = """### {id}

| Title | Priority | Points |
| --- | --- | --- |
| {title} | {priority} | {points} |

As a member, I want to {title}, so that I can use it at home.

1. The page lists "Drill" as available.
2. A borrowed tool shows the name.
3. An empty name is refused with "Enter your name".

Origin: {origin}

"""


class ScrumTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve() / "project"
        self.root.mkdir()
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.invalid")

    def git(self, *arguments):
        return subprocess.run(["git", "-C", str(self.root), *arguments], capture_output=True, text=True, check=True).stdout.strip()

    def run_command(self, *arguments, text=""):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out), patch("sys.stdin", io.StringIO(text)):
            try:
                code = scrum.main(["--root", str(self.root), *arguments])
            except SystemExit as stop:
                code = stop.code
        return code, out.getvalue()

    def passes(self, *arguments, text=""):
        code, out = self.run_command(*arguments, text=text)
        self.assertEqual(0, code, out)
        return out

    def refuses(self, *arguments):
        code, out = self.run_command(*arguments)
        self.assertEqual(1, code, out)
        return out

    def record(self, name):
        return self.root / ".scrum" / name

    def read(self, name):
        return self.record(name).read_text(encoding="utf-8")

    def write(self, name, text):
        self.record(name).parent.mkdir(parents=True, exist_ok=True)
        self.record(name).write_text(text, encoding="utf-8")

    def state(self):
        return json.loads(self.read("metrics.json"))

    def item(self, story):
        return next(item for item in self.state()["backlog"] if item["id"] == story)

    def start(self):
        return self.passes("start", "--name", "Tool library", text=REQUEST)

    def cards(self, count, numbers=("-", "-"), first=1, origin="request"):
        body = "".join(CARD.format(id=f"US-{n}", title=f"do thing {n}", priority=numbers[0], points=numbers[1], origin=origin)
                       for n in range(first, first + count))
        self.write("PRODUCT_BACKLOG.md", self.read("PRODUCT_BACKLOG.md") + "\n" + body)

    def fill_goal(self, story="US-1"):
        goal = self.read("PRODUCT_GOAL.md")
        goal = re.sub(r"^(\d\.)[^\n]*$", rf"\1 The computer restarts: {story}", goal, flags=re.MULTILINE)
        self.write("PRODUCT_GOAL.md", re.sub(r"^([A-Z][^\n:|]*):$", r"\1: decided", goal, flags=re.MULTILINE))

    def ready(self, count=2, numbers=(5, 3)):
        self.start()
        self.cards(count, numbers)
        self.fill_goal()

    def vote(self, voter, votes, turn=1):
        rows = "".join(f"| {story} | {priority} | {points} | why {voter} |\n" for story, (priority, points) in votes.items())
        self.write(f"votes/SPRINT-01-ROUND-{turn}-{voter}.md",
                   "| Story | Priority | Points | Why |\n| --- | --- | --- | --- |\n" + rows)

    def commit(self, name, text="work\n"):
        (self.root / name).write_text(text)
        self.git("add", name)
        self.git("commit", "-qm", f"Add {name}")

    def build(self, *stories):
        self.passes("brief", *stories)
        self.commit(f"{'_'.join(stories)}.py")
        name = f"SPRINT-{len(self.state()['sprints']):02}-{'_'.join(stories)}"
        self.write(f"stories/{name}-report.md", "Tests: 3 passed\n")
        return name

    def approve(self, *stories):
        name = self.build(*stories)
        self.passes("review", *stories)
        self.write(f"stories/{name}-review-1.md", "Verdict: pass\n")
        return name

    def finish(self, *stories):
        self.approve(*stories)
        return self.passes("done", *stories, "--", "true")

    def fill_sprint(self, number=1):
        name = f"sprints/SPRINT-{number:02}.md"
        self.write(name, re.sub(r"^([A-Z][^\n|]*):$", r"\1: something", self.read(name), flags=re.MULTILINE))

    def checked(self, verdict="pass", findings="", number=1, checker="a separate agent"):
        self.passes("check")
        self.write("evidence/home.png", "picture")
        self.write(f"sprints/SPRINT-{number:02}-CHECK.md",
                   f"Checked by: {checker}\n\n| Step | Saw | Proof |\n| --- | --- | --- |\n| open | list | evidence/home.png |\n\n{findings}\nVerdict: {verdict}\n")
        self.fill_sprint(number)


class StartTests(ScrumTests):
    def test_request_is_stored_word_for_word(self):
        self.start()
        self.assertIn(REQUEST, self.read("PRODUCT_GOAL.md"))

    def test_blank_request_is_refused(self):
        self.assertIn("request", self.refuses("start", "--name", "X"))
        self.assertFalse(self.record("metrics.json").exists())

    def test_starting_again_changes_nothing_and_says_what_is_next(self):
        self.start()
        before = {path: path.read_bytes() for path in self.record("").rglob("*") if path.is_file()}
        out = self.passes("start", "--name", "Other", text="Another request")
        self.assertEqual(before, {path: path.read_bytes() for path in self.record("").rglob("*") if path.is_file()})
        self.assertIn("Next:", out)

    def test_new_repository_gets_a_first_commit_on_the_branch_it_has(self):
        self.start()
        self.assertEqual("main", self.git("branch", "--show-current"))
        self.assertEqual("1", self.git("rev-list", "--count", "HEAD"))

    def test_folder_without_a_repository_gets_one(self):
        subprocess.run(["rm", "-r", str(self.root / ".git")], check=True)
        identity = {"GIT_AUTHOR_NAME": "T", "GIT_AUTHOR_EMAIL": "t@example.invalid",
                    "GIT_COMMITTER_NAME": "T", "GIT_COMMITTER_EMAIL": "t@example.invalid"}
        with patch.dict("os.environ", identity):
            self.start()
        self.assertEqual("1", self.git("rev-list", "--count", "HEAD"))

    def test_existing_project_is_built_on_a_branch_of_its_own_and_keeps_its_files(self):
        (self.root / ".gitignore").write_bytes(b"node_modules\r\n")
        self.commit("app.py")
        self.git("add", ".gitignore")
        self.git("commit", "-qm", "ignore")
        (self.root / "notes.txt").write_text("mine")
        self.start()
        self.assertEqual("scrum/tool-library", self.git("branch", "--show-current"))
        self.assertTrue((self.root / ".gitignore").read_bytes().startswith(b"node_modules\r\n"))
        self.assertEqual("?? notes.txt", self.git("status", "--porcelain"))
        self.assertEqual(1, (self.root / ".gitignore").read_text().count("/.scrum/"))

    def test_folder_inside_a_larger_repository_keeps_its_records_out_of_git(self):
        self.commit("app.py")
        self.root = self.root / "service"
        self.root.mkdir()
        self.start()
        self.assertEqual("", self.git("status", "--porcelain"))


class CardTests(ScrumTests):
    def test_card_that_cannot_be_checked_is_named_with_what_is_missing(self):
        self.ready()
        good = self.read("PRODUCT_BACKLOG.md")
        for broken, missing in ((good.replace("3. An empty", "An empty", 1), "3 numbered criteria"),
                                (good.replace("so that", "and", 1), "so that"),
                                (good.replace("| Title | Priority | Points |", "| Title |", 1), "Title, Priority and Points")):
            with self.subTest(missing=missing):
                self.write("PRODUCT_BACKLOG.md", broken)
                out = self.refuses("poker")
                self.assertIn("US-1", out)
                self.assertIn(missing, out)
                self.assertNotIn("US-2", out)

    def test_likely_failures_must_be_filled_in_and_belong_to_a_story(self):
        self.start()
        self.cards(2, (5, 3))
        self.assertIn("likely failures", self.refuses("poker"))
        self.fill_goal("later")
        self.assertIn("likely failures", self.refuses("poker"))
        self.fill_goal()
        self.passes("poker")

    def test_unanswered_plan_lines_are_named(self):
        self.ready()
        self.write("PRODUCT_GOAL.md", re.sub(r"^Test command:.*$", "Test command:", self.read("PRODUCT_GOAL.md"), flags=re.MULTILINE))
        self.assertIn("Test command", self.refuses("poker"))

    def test_same_story_number_twice_is_refused(self):
        self.ready()
        self.cards(1, (5, 3))
        self.assertIn("US-1 appears twice", self.refuses("poker"))

    def test_story_too_large_for_one_agent_is_refused(self):
        self.ready(numbers=(5, 13))
        self.assertIn("split", self.refuses("sprint", "US-1", "--goal", "Borrow"))

    def test_blank_backlog_is_refused(self):
        self.start()
        self.assertIn("no story cards", self.refuses("poker"))


class PokerTests(ScrumTests):
    def test_stories_are_ordered_by_value_and_equals_keep_the_order_they_were_written_in(self):
        self.ready(3)
        self.cards(1, (8, 8), first=4)
        backlog = self.read("PRODUCT_BACKLOG.md").replace("| do thing 1 | 5 | 3 |", "| do thing 1 | 5 | 8 |")
        self.write("PRODUCT_BACKLOG.md", backlog)
        self.assertEqual(["US-4", "US-1", "US-2", "US-3"], re.findall(r"^  (US-\d)", self.passes("poker"), re.MULTILINE))

    def test_voting_happens_only_when_asked_for(self):
        self.ready(5, ("-", "-"))
        out = self.passes("poker")
        self.assertNotIn("vote as", out)
        self.assertIn("yourself", out)
        self.assertFalse(self.record("briefs/vote.md").exists())

    def test_larger_goal_starts_three_voters_who_do_not_see_a_number(self):
        self.ready(4, ("-", "-"))
        out = self.passes("poker", "--vote")
        self.assertEqual(3, out.count("vote as"))
        brief = self.read("briefs/vote.md")
        self.assertIn(REQUEST.strip(), brief)
        self.assertIn("### US-4", brief)

    def test_middle_vote_is_written_on_the_cards(self):
        self.ready(4, ("-", "-"))
        for voter, numbers in (("user", (8, 3)), ("builder", (5, 5)), ("tester", (8, 3))):
            self.vote(voter, {f"US-{n}": numbers for n in range(1, 5)})
        out = self.passes("poker")
        self.assertIn("| do thing 2 | 8 | 3 |", self.read("PRODUCT_BACKLOG.md"))
        self.assertIn("Next:", out)
        self.assertEqual(("voted", 8, 3), tuple(self.item("US-2")[key] for key in ("sized_by", "priority", "points")))

    def test_votes_far_apart_are_repeated_for_those_stories_only_and_then_stand(self):
        self.ready(4, ("-", "-"))
        votes = {f"US-{n}": (5, 3) for n in range(1, 5)}
        self.vote("user", votes)
        self.vote("builder", {**votes, "US-3": (5, 8)})
        self.vote("tester", votes)
        out = self.passes("poker")
        self.assertIn("round 2", out)
        brief = self.read("briefs/vote.md")
        self.assertIn("### US-3", brief)
        self.assertNotIn("### US-1", brief)
        self.assertIn("why builder", brief)
        self.assertIn("| do thing 1 | 5 | 3 |", self.read("PRODUCT_BACKLOG.md"))
        for voter, points in (("user", 2), ("builder", 8), ("tester", 5)):
            self.vote(voter, {"US-3": (5, points)}, turn=2)
        self.passes("poker")
        self.assertIn("| do thing 3 | 5 | 5 |", self.read("PRODUCT_BACKLOG.md"))

    def test_missing_or_impossible_votes_are_named(self):
        self.ready(4, ("-", "-"))
        votes = {f"US-{n}": (5, 3) for n in range(1, 5)}
        self.vote("user", votes)
        self.vote("builder", {**votes, "US-2": (5, 4)})
        out = self.passes("poker")
        self.assertIn('vote as "tester"', out)
        self.assertIn('vote as "builder"', out)
        self.assertNotIn('vote as "user"', out)


class SprintTests(ScrumTests):
    def test_first_sprint_leaves_something_for_what_its_review_finds(self):
        self.ready(4)
        self.assertIn("later Sprint", self.refuses("sprint", "US-1", "US-2", "US-3", "US-4", "--goal", "Borrow"))
        self.passes("sprint", "US-1", "US-2", "--goal", "Borrow a tool")
        board = self.read("sprints/SPRINT-01.md")
        self.assertIn("Borrow a tool", board)
        self.assertIn("| US-2 |", board)
        self.assertEqual("in_progress", self.item("US-1")["status"])
        self.assertEqual("backlog", self.item("US-3")["status"])

    def test_small_goal_may_be_one_sprint(self):
        self.ready(3)
        self.passes("sprint", "US-1", "US-2", "US-3", "--goal", "All of it")

    def test_one_sprint_at_a_time_and_only_known_sized_stories(self):
        self.ready(2)
        self.assertIn("US-9", self.refuses("sprint", "US-9", "--goal", "X"))
        self.passes("sprint", "US-1", "--goal", "X")
        self.assertIn("still open", self.refuses("sprint", "US-2", "--goal", "X"))

    def test_story_without_numbers_cannot_be_selected(self):
        self.ready(2, ("-", "-"))
        self.assertIn("poker", self.refuses("sprint", "US-1", "--goal", "X"))


class BuildTests(ScrumTests):
    def open_sprint(self, count=4, selected=2):
        self.ready(count)
        self.passes("sprint", *(f"US-{n}" for n in range(1, selected + 1)), "--goal", "Borrow")

    def test_brief_holds_what_the_builder_needs_and_no_other_story(self):
        self.open_sprint()
        self.write("DEFINITION_OF_DONE.md", self.read("DEFINITION_OF_DONE.md") + "- Prices show $5\n")
        out = self.passes("brief", "US-1", "--roles", "security")
        brief = self.read("briefs/SPRINT-01-US-1-build.md")
        for part in (REQUEST.strip(), "### US-1", "Prices show $5", "## Security", "SPRINT-01-US-1-report.md"):
            self.assertIn(part, brief)
        for part in ("### US-2", "## Design", "$cards"):
            self.assertNotIn(part, brief)
        self.assertIn("Read ", out)
        self.assertIn("US-1-build.md", out)

    def test_small_goal_is_built_by_the_main_session(self):
        self.open_sprint(2, 2)
        out = self.passes("brief", "US-1", "US-2")
        self.assertIn("yourself", out)
        self.assertNotIn("Start an agent", out)

    def test_unknown_role_and_story_outside_the_sprint_are_refused(self):
        self.open_sprint()
        self.assertIn("design", self.refuses("brief", "US-1", "--roles", "wizard"))
        self.assertIn("US-3", self.refuses("brief", "US-3"))

    def test_group_too_large_for_one_builder_is_refused(self):
        self.ready(5, (5, 8))
        self.passes("sprint", "US-1", "US-2", "--goal", "X")
        self.assertIn("13", self.refuses("brief", "US-1", "US-2"))

    def test_review_needs_a_report_and_committed_work(self):
        self.open_sprint()
        self.passes("brief", "US-1")
        self.assertIn("report", self.refuses("review", "US-1"))
        self.write("stories/SPRINT-01-US-1-report.md", "Tests: 3 passed\n")
        self.assertIn("no commit", self.refuses("review", "US-1"))
        self.commit("app.py")
        (self.root / "forgotten.py").write_text("x")
        self.assertIn("forgotten.py", self.refuses("review", "US-1"))

    def test_files_the_user_had_not_committed_do_not_block_a_review(self):
        self.open_sprint()
        (self.root / "notes.txt").write_text("mine")
        self.build("US-1")
        self.passes("review", "US-1")

    def test_reviewer_gets_the_whole_change_as_a_file(self):
        self.open_sprint()
        self.passes("brief", "US-1", "--roles", "security")
        self.commit("one.py", "first\n")
        self.commit("two.py", "second\n")
        self.write("stories/SPRINT-01-US-1-report.md", "Tests: 3 passed\n")
        self.passes("review", "US-1")
        diff = self.read("briefs/SPRINT-01-US-1-review-1.diff")
        self.assertIn("+first", diff)
        self.assertIn("+second", diff)
        self.assertIn("## Security", self.read("briefs/SPRINT-01-US-1-review-1.md"))

    def test_second_review_looks_only_at_the_fix(self):
        self.open_sprint()
        self.build("US-1")
        self.passes("review", "US-1")
        self.write("stories/SPRINT-01-US-1-review-1.md", "R1 the name is lost\n\nVerdict: changes needed\n")
        out = self.refuses("done", "US-1", "--", "true")
        self.assertIn("US-1-review-1.md", out)
        self.assertIn("no commit", self.refuses("review", "US-1"))
        self.commit("fix.py", "repaired\n")
        self.passes("review", "US-1")
        diff = self.read("briefs/SPRINT-01-US-1-review-2.diff")
        self.assertIn("+repaired", diff)
        self.assertNotIn("+work", diff)
        self.assertIn("US-1-review-1.md", self.read("briefs/SPRINT-01-US-1-review-2.md"))

    def test_after_two_fixes_the_stories_go_back(self):
        self.open_sprint()
        self.build("US-1")
        for turn in (1, 2, 3):
            self.passes("review", "US-1")
            self.write(f"stories/SPRINT-01-US-1-review-{turn}.md", "Verdict: changes needed\n")
            self.commit(f"fix{turn}.py")
        self.assertIn("return US-1", self.refuses("done", "US-1", "--", "true"))
        self.assertIn("return US-1", self.refuses("review", "US-1"))
        self.passes("return", "US-1", "--reason", "The approach does not work")
        self.assertEqual("backlog", self.item("US-1")["status"])
        self.assertIn("The approach does not work", self.read("sprints/SPRINT-01.md"))

    def test_returned_story_starts_afresh_in_a_later_sprint(self):
        self.open_sprint(2, 1)
        self.build("US-1")
        self.passes("review", "US-1")
        self.write("stories/SPRINT-01-US-1-review-1.md", "Verdict: changes needed\n")
        self.passes("return", "US-1", "--reason", "Later")
        self.fill_sprint()
        self.passes("close")
        self.passes("sprint", "US-1", "US-2", "--goal", "Again")
        self.passes("brief", "US-1")
        self.assertIn("no report", self.refuses("review", "US-1"))
        self.assertTrue(self.record("stories/SPRINT-01-US-1-review-1.md").exists())

    def test_done_needs_an_approving_review(self):
        self.open_sprint()
        self.build("US-1")
        self.assertIn("review US-1", self.refuses("done", "US-1", "--", "true"))
        self.passes("review", "US-1")
        self.assertIn("review", self.refuses("done", "US-1", "--", "true"))

    def test_code_changed_after_its_review_is_not_done(self):
        self.open_sprint()
        self.approve("US-1")
        self.commit("late.py")
        self.assertIn("changed after", self.refuses("done", "US-1", "--", "true"))
        self.passes("review", "US-1")
        self.assertIn("+work", self.read("briefs/SPRINT-01-US-1-review-2.diff"))

    def test_uncommitted_change_after_the_review_is_not_done(self):
        self.open_sprint()
        self.approve("US-1")
        (self.root / "US-1.py").write_text("edited by hand\n")
        self.assertIn("US-1.py", self.refuses("done", "US-1", "--", "true"))

    def test_done_runs_the_tests_itself(self):
        self.open_sprint()
        self.approve("US-1")
        self.assertIn("exit 3", self.refuses("done", "US-1", "--", "exit 3"))
        self.assertEqual("in_progress", self.item("US-1")["status"])
        self.passes("done", "US-1", "--", "echo", "3 passed")
        self.assertEqual("done", self.item("US-1")["status"])
        self.assertIn("3 passed", self.read("sprints/SPRINT-01.md"))

    def test_work_without_tests_needs_a_reason(self):
        self.open_sprint()
        self.approve("US-1")
        self.assertIn("test command", self.refuses("done", "US-1"))
        self.passes("done", "US-1", "--no-tests", "A memo")
        self.assertIn("A memo", self.read("sprints/SPRINT-01.md"))

    def test_group_is_reviewed_and_finished_together(self):
        self.open_sprint()
        self.finish("US-1", "US-2")
        self.assertEqual({"done"}, {self.item(story)["status"] for story in ("US-1", "US-2")})


class CloseTests(ScrumTests):
    def one_sprint(self, count=2, selected=2):
        self.ready(count)
        stories = [f"US-{n}" for n in range(1, selected + 1)]
        self.passes("sprint", *stories, "--goal", "Borrow")
        self.finish(*stories)

    def test_product_is_checked_only_when_every_story_is_settled(self):
        self.ready(2)
        self.passes("sprint", "US-1", "US-2", "--goal", "Borrow")
        self.finish("US-1")
        self.assertIn("US-2", self.refuses("check"))

    def test_checker_is_told_what_was_asked_and_not_how_it_was_built(self):
        self.one_sprint()
        self.passes("check")
        brief = self.read("briefs/SPRINT-01-check.md")
        self.assertIn(REQUEST.strip(), brief)
        self.assertIn("browse.py", brief)
        self.assertNotIn("Test command", brief)

    def test_close_needs_the_check_and_filled_records(self):
        self.one_sprint()
        self.passes("check")
        self.assertIn("SPRINT-01-CHECK.md", self.refuses("close"))
        self.write("sprints/SPRINT-01-CHECK.md", "Looks fine\n")
        self.assertIn("Verdict", self.refuses("close"))
        self.write("evidence/run.txt", "output")
        self.write("sprints/SPRINT-01-CHECK.md", "evidence/run.txt\nVerdict: pass\n")
        self.assertIn("What went well", self.refuses("close"))

    def test_result_with_screens_needs_a_screenshot_that_exists(self):
        self.one_sprint()
        self.commit("index.html", "<h1>Tools</h1>")
        self.checked()
        self.record("evidence/home.png").unlink()
        self.write("evidence/run.txt", "output")
        self.write("sprints/SPRINT-01-CHECK.md", "evidence/home.png evidence/run.txt\nVerdict: pass\n")
        self.assertIn("screenshot", self.refuses("close"))
        self.write("evidence/home.png", "picture")
        self.passes("close")

    def test_goal_is_met_when_nothing_is_left_and_the_check_passed(self):
        self.one_sprint()
        self.checked()
        self.assertIn("goal is met", self.passes("close"))
        self.assertTrue(self.record("dashboard/index.html").is_file())
        sprint = self.state()["sprints"][0]
        self.assertEqual({"scope_points": 6, "completed_points": 6, "unestimated_count": 0}, sprint["snapshot"])
        self.assertEqual("completed", sprint["state"])

    def test_check_by_the_main_session_has_to_be_reported(self):
        self.one_sprint()
        self.checked(checker="the main session, not independent")
        self.assertIn("not made by a separate agent", self.passes("close"))

    def test_check_by_a_separate_agent_needs_no_remark(self):
        self.one_sprint()
        self.checked()
        self.assertNotIn("not made by", self.passes("close"))

    def test_every_serious_finding_becomes_a_story_before_the_sprint_closes(self):
        self.one_sprint()
        findings = ("| No. | What happens | Must fix? |\n| --- | --- | --- |\n| F1 | Page fails | yes |\n"
                    "| F2 | Colour is dull | no |\n| F3 | Name is lost | Yes |\n")
        self.checked("changes needed", findings)
        out = self.refuses("close")
        self.assertIn("F1", out)
        self.assertIn("F3", out)
        self.assertNotIn("F2", out)
        self.cards(1, (8, 2), first=3, origin="Sprint 1 check, F1 and F3")
        out = self.passes("close")
        self.assertNotIn("goal is met", out)
        self.assertEqual({"added_points": 2, "removed_points": 0, "reestimated_delta": 0},
                         self.state()["sprints"][0]["scope_changes"])

    def test_pass_with_a_serious_finding_is_refused(self):
        self.one_sprint()
        self.checked("pass", "| No. | What happens | Must fix? |\n| --- | --- | --- |\n| F1 | Page fails | yes |\n")
        self.assertIn("F1", self.refuses("close"))

    def test_failed_check_without_a_listed_finding_is_refused(self):
        self.one_sprint()
        self.checked("changes needed")
        self.assertIn("finding", self.refuses("close"))

    def test_next_check_starts_from_what_the_last_one_found(self):
        self.one_sprint(4, 2)
        self.checked()
        self.assertIn("Sprint 2", self.passes("close"))
        self.passes("sprint", "US-3", "US-4", "--goal", "Rest")
        self.finish("US-3", "US-4")
        self.passes("check")
        self.assertIn("SPRINT-01-CHECK.md", self.read("briefs/SPRINT-02-check.md"))
        self.checked(number=2)
        self.assertIn("goal is met", self.passes("close"))
        self.assertEqual([6, 6], [sum(done["points"] for done in sprint["velocity_items"]) for sprint in self.state()["sprints"]])

    def test_removed_and_resized_stories_show_as_scope_changes(self):
        self.one_sprint(4, 2)
        self.checked()
        backlog = self.read("PRODUCT_BACKLOG.md").replace("| do thing 3 | 5 | 3 |", "| do thing 3 | 5 | 5 |")
        self.write("PRODUCT_BACKLOG.md", backlog[:backlog.index("### US-4")])
        self.passes("close")
        self.assertEqual({"added_points": 0, "removed_points": 3, "reestimated_delta": 2},
                         self.state()["sprints"][0]["scope_changes"])

    def test_finished_story_cannot_be_removed_or_resized(self):
        self.one_sprint()
        backlog = self.read("PRODUCT_BACKLOG.md")
        self.write("PRODUCT_BACKLOG.md", backlog[:backlog.index("### US-2")])
        self.assertIn("US-2", self.refuses("check"))

    def test_run_stops_at_the_sprint_limit_and_when_nothing_was_finished(self):
        self.passes("start", "--name", "X", "--max-sprints", "1", text=REQUEST)
        self.cards(4, (5, 3))
        self.fill_goal()
        self.passes("sprint", "US-1", "--goal", "Borrow")
        self.finish("US-1")
        self.checked()
        self.assertIn("limit", self.passes("close"))
        self.assertIn("limit", self.refuses("sprint", "US-2", "--goal", "More"))

    def test_sprint_that_finished_nothing_closes_without_a_check(self):
        self.ready(2)
        self.passes("sprint", "US-1", "--goal", "Borrow")
        self.passes("return", "US-1", "--reason", "Needs the owner")
        self.fill_sprint()
        self.assertIn("finished nothing", self.passes("close"))


class StatusTests(ScrumTests):
    def test_status_names_the_next_command_at_every_point(self):
        self.assertIn("start", self.refuses("status"))
        self.start()
        self.assertIn("PRODUCT_BACKLOG.md", self.passes("status"))
        self.cards(2, (5, 3))
        self.fill_goal()
        self.assertIn("sprint US-", self.passes("status"))
        self.passes("sprint", "US-1", "US-2", "--goal", "Borrow")
        self.assertIn("brief US-1 US-2", self.passes("status"))
        self.passes("brief", "US-1", "US-2")
        self.assertIn("review US-1 US-2", self.passes("status"))
        self.commit("app.py")
        self.write("stories/SPRINT-01-US-1_US-2-report.md", "Tests: 3 passed\n")
        self.passes("review", "US-1", "US-2")
        self.assertIn("done US-1 US-2", self.passes("status"))
        self.write("stories/SPRINT-01-US-1_US-2-review-1.md", "Verdict: pass\n")
        self.passes("done", "US-1", "US-2", "--", "true")
        self.assertIn("check", self.passes("status"))
        self.checked()
        self.assertIn("close", self.passes("status"))
        self.passes("close")
        self.assertIn("goal is met", self.passes("status"))

    def test_commands_can_be_copied_and_run_from_the_project(self):
        out = self.start()
        self.assertIn(str(SKILL / "scripts/scrum.py"), out)


class TextTests(unittest.TestCase):
    def skill(self, name):
        return (SKILL.parent / name / "SKILL.md").read_text(encoding="utf-8")

    def test_documented_card_is_accepted(self):
        card = re.search(r"```text\n(### US-1\n.*?)```", self.skill("sprint-plan"), re.DOTALL)[1]
        self.assertEqual([], scrum.card_gaps(scrum.read_cards(card)["US-1"]))

    def test_every_command_and_role_is_explained(self):
        body = self.skill("sprint-plan") + self.skill("sprint-build")
        for command in scrum.COMMANDS:
            self.assertRegex(body, rf"`{command}\b|scrum\.py {command}\b")
        for role in scrum.role_texts():
            self.assertIn(role, body)

    def test_skills_name_only_skills_that_exist(self):
        for path in SKILL.parent.glob("*/SKILL.md"):
            for name in re.findall(r"`((?:sprint|scrum)-[a-z]+)`", path.read_text(encoding="utf-8")):
                with self.subTest(skill=path.parent.name, name=name):
                    self.assertTrue((SKILL.parent / name / "SKILL.md").is_file())

    def test_the_short_loop_reads_little(self):
        texts = [self.skill("scrum-skill"), self.skill("sprint-review"), (SKILL.parent / "sprint-review/assets/brief.md").read_text(encoding="utf-8")]
        self.assertLess(sum(len(text.split()) for text in texts), 1600)


if __name__ == "__main__":
    unittest.main()
