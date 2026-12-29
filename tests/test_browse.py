import http.server
import importlib.util
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / 'skills/sprint-review/scripts/browse.py'
spec = importlib.util.spec_from_file_location('browse', SCRIPT)
browse = importlib.util.module_from_spec(spec)
spec.loader.exec_module(browse)

HOME = '''<label for="n">Your name</label><input id="n"><label for="t">Topic</label>
<select id="t"><option value="">Choose</option><option value="d">Debt</option></select>
<button onclick="document.getElementById('out').textContent = document.getElementById('n').value + ' / ' + document.getElementById('t').value">Send</button>
<p id="out"></p><p style="display:none">Secret</p><a href="/broken">Schedule</a>'''
BROKEN = '<h1>Schedule</h1><p>loading</p><script src="missing.js"></script>'


class Site(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        body = {'/': HOME, '/broken': BROKEN}.get(self.path)
        self.send_response(200 if body else 404)
        self.send_header('Content-Type', 'text/html')
        self.end_headers()
        self.wfile.write((body or 'none').encode())

    def log_message(self, *_):
        pass


class StepTests(unittest.TestCase):
    def test_steps_are_split_by_what_each_needs(self):
        self.assertEqual([('open', ['u']), ('fill', ['Name', 'click']), ('click', ['Send'])],
                         browse.parse_steps(['open', 'u', 'fill', 'Name', 'click', 'click', 'Send']))

    def test_unusable_steps_are_rejected(self):
        for words in (['click', 'Send'], ['open', 'u', 'press', 'x'], ['open', 'u', 'fill', 'Name']):
            with self.subTest(words=words), self.assertRaises(ValueError):
                browse.parse_steps(words)


@unittest.skipUnless(browse.installed_browser(), 'no Chrome, Edge or Chromium installed')
class BrowserTests(unittest.TestCase):
    def setUp(self):
        self.server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Site)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        self.address = f'http://127.0.0.1:{self.server.server_port}/'

    def browse(self, *steps):
        return subprocess.run([sys.executable, str(SCRIPT), 'open', self.address, *steps], capture_output=True, encoding='utf-8')

    def test_person_can_fill_send_and_see_the_answer(self):
        with tempfile.TemporaryDirectory() as directory:
            image = Path(directory) / 'new/sent.png'
            result = self.browse('fill', 'Your name', 'Ana "B"', 'fill', 'Topic', 'Debt', 'click', 'Send',
                                 'see', 'Ana "B" / d', 'unseen', 'Secret', 'shot', str(image))
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertTrue(image.read_bytes().startswith(b'\x89PNG'))

    def test_page_whose_script_is_missing_fails(self):
        result = self.browse('click', 'Schedule', 'see', 'loading')
        self.assertEqual(1, result.returncode, result.stdout + result.stderr)
        self.assertIn('script did not load: 404', result.stdout)

    def test_text_that_is_hidden_is_not_seen(self):
        self.assertIn('FAILED: see Secret', self.browse('see', 'Secret').stdout)


if __name__ == '__main__':
    unittest.main()
