import re
import subprocess
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Page(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.links, self.ids = [], set()
        self.feed(source)

    def handle_starttag(self, tag, attributes):
        attributes = dict(attributes)
        self.ids.add(attributes.get("id"))
        self.links += [attributes[name] for name in ("href", "src", "srcset") if attributes.get(name)]


class SiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.site = Path(folder.name) / "scrum-skill"
        subprocess.run([sys.executable, str(ROOT / "scripts/publish_site.py"), str(cls.site)],
                       check=True, capture_output=True)
        cls.source = (cls.site / "index.html").read_text(encoding="utf-8")
        cls.page = Page(cls.source)

    def test_every_local_link_is_published_and_works_from_a_sub_path(self):
        for link in self.page.links:
            if link.startswith("https://"):
                continue
            with self.subTest(link=link):
                self.assertFalse(link.startswith("/"))
                target, _, anchor = link.partition("#")
                if target:
                    self.assertTrue((self.site / target).is_file())
                else:
                    self.assertIn(anchor, self.page.ids)

    def test_repository_links_point_at_files_that_exist(self):
        for path in re.findall(r"scrum-skill/blob/main/([^\"#]+)", self.source):
            with self.subTest(path=path):
                self.assertTrue((ROOT / path).is_file())

    def test_install_commands_match_the_readme(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for host in ("claude", "codex"):
            commands = re.search(rf"```sh\n({host} plugin .*?)\n```", readme, re.DOTALL)[1]
            self.assertEqual(self.source.count(f"<code>{commands}</code>"), 2)

    def test_example_records_page_is_labelled_as_invented(self):
        self.assertIn('"data_kind": "synthetic"', (self.site / "records/index.html").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
