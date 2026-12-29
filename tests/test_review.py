import contextlib
import importlib.util
import io
import re
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SKILL = Path(__file__).resolve().parents[1] / "skills/sprint-review"
spec = importlib.util.spec_from_file_location("review", SKILL / "scripts/review.py")
review = importlib.util.module_from_spec(spec)
spec.loader.exec_module(review)
REQUEST = "A site for lending tools. It costs $0.\n"


class ReviewTests(unittest.TestCase):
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

    def commit(self, name, text="work\n"):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        self.git("add", "-f", name)
        self.git("commit", "-qm", f"Add {name}")

    def run_command(self, text=REQUEST):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), patch("sys.stdin", io.StringIO(text)):
            code = review.main(["--project", str(self.root)])
        return code, out.getvalue()

    def brief(self, out):
        return Path(re.search(r"Read (\S+) and do", out)[1]).read_text()

    def copy(self, out):
        return Path(re.search(r"The product is in `([^`]+)`", self.brief(out))[1])

    def test_reviewer_gets_a_copy_of_what_was_committed_and_nothing_else(self):
        self.commit("app.py")
        self.commit(".gitignore", "library.db\n")
        self.commit(".claude/skills/x/SKILL.md")
        (self.root / "library.db").write_text("Alice")
        code, out = self.run_command()
        self.assertEqual(0, code, out)
        self.assertEqual([".gitignore", "app.py"], sorted(path.name for path in self.copy(out).iterdir()))
        self.assertFalse(self.copy(out).is_relative_to(self.root))

    def test_brief_holds_the_request_and_where_to_write(self):
        self.commit("app.py")
        brief = self.brief(self.run_command()[1])
        self.assertIn(REQUEST.strip(), brief)
        self.assertIn(str(self.root / ".scrum/reviews/REVIEW-01.md"), brief)
        self.assertNotRegex(brief, r"\$[a-z]")

    def test_later_review_starts_from_the_one_before(self):
        self.commit("app.py")
        self.run_command()
        (self.root / ".scrum/reviews/REVIEW-01.md").write_text("Verdict: changes needed\n")
        brief = self.brief(self.run_command()[1])
        self.assertIn("REVIEW-02.md", brief)
        self.assertIn(str(self.root / ".scrum/reviews/REVIEW-01.md"), brief)

    def test_files_left_in_the_project_are_named_for_the_owner_to_look_at(self):
        self.commit("app.py")
        self.commit(".gitignore", "*.db\n__pycache__/\n")
        (self.root / "library.db").write_text("Alice")
        (self.root / "__pycache__").mkdir()
        (self.root / "__pycache__/app.pyc").write_text("x")
        out = self.run_command()[1]
        self.assertIn("library.db", out)
        self.assertNotIn("__pycache__", out)

    def test_work_that_is_not_committed_is_refused_by_name(self):
        self.commit("app.py")
        (self.root / "app.py").write_text("changed")
        code, out = self.run_command()
        self.assertEqual(1, code)
        self.assertIn("app.py", out)

    def test_project_without_a_commit_or_a_request_is_refused(self):
        self.assertIn("commit", self.run_command()[1])
        self.commit("app.py")
        self.assertEqual(1, self.run_command("  ")[0])

    def test_records_do_not_appear_in_the_users_git_status(self):
        self.commit("app.py")
        self.run_command()
        self.run_command()
        self.assertEqual("", self.git("status", "--porcelain"))
        self.assertEqual(["app.py"], self.git("ls-files").splitlines())


if __name__ == "__main__":
    unittest.main()
