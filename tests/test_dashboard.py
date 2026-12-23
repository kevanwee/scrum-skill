import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'skills/scrum-dashboard'
SCRIPT = SKILL / 'scripts/generate_dashboard.py'
spec = importlib.util.spec_from_file_location('dashboard', SCRIPT)
dashboard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dashboard)


class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((SKILL / 'assets/demo.json').read_text())

    def test_estimate_changes_do_not_rewrite_history(self):
        before = dashboard.metrics(self.data)
        self.data['backlog'][0]['points'] = 100
        after = dashboard.metrics(self.data)
        self.assertEqual(before['history'], after['history'])
        self.assertNotEqual(before['known_points'], after['known_points'])

    def test_scope_addition_can_keep_remaining_flat(self):
        values = dashboard.metrics(self.data)['history']
        self.assertEqual([34, 26, 26, 21], [r['remaining'] for r in values])
        self.assertEqual([None, 8, 13, None], [r['velocity'] for r in values])

    def test_no_partial_credit(self):
        self.data['sprints'][0]['velocity_items'].append({'id':'unfinished','points':21,'dod_met':False})
        self.assertEqual(8, dashboard.metrics(self.data)['history'][1]['velocity'])

    def test_missing_and_zero_are_different(self):
        self.data['sprints'][0].pop('velocity_items')
        self.data['sprints'][1]['velocity_items'] = []
        self.data['sprints'][2].pop('snapshot')
        rows = dashboard.metrics(self.data)['history'][1:]
        self.assertIsNone(rows[0]['velocity'])
        self.assertEqual(0, rows[1]['velocity'])
        self.assertIsNone(rows[2]['remaining'])

    def test_duplicate_completion_rejected(self):
        self.data['sprints'][1]['velocity_items'][0]['id'] = 'A'
        with self.assertRaises(ValueError):
            dashboard.validate(self.data)

    def test_invalid_metrics_rejected(self):
        for points in (True, -1, float('nan'), float('inf'), '8'):
            value = copy.deepcopy(self.data)
            value['backlog'][0]['points'] = points
            with self.subTest(points=points), self.assertRaises(ValueError):
                dashboard.validate(value)

    def test_dod_and_dates_validated(self):
        self.data['backlog'][0]['dod_met'] = False
        with self.assertRaises(ValueError):
            dashboard.validate(self.data)
        self.data['backlog'][0]['dod_met'] = True
        self.data['sprints'][0]['timeline'][0]['end_date'] = '2026-08-01'
        with self.assertRaises(ValueError):
            dashboard.validate(self.data)

    def test_active_velocity_rejected(self):
        self.data['sprints'][2]['velocity_items'] = []
        with self.assertRaises(ValueError):
            dashboard.validate(self.data)

    def test_scope_ledger_must_reconcile(self):
        self.data['sprints'][1]['scope_changes']['added_points'] = 9
        with self.assertRaises(ValueError):
            dashboard.validate(self.data)

    def test_completion_history_must_not_decrease(self):
        self.data['sprints'][2]['snapshot']['completed_points'] = 20
        with self.assertRaises(ValueError):
            dashboard.validate(self.data)

    def test_malformed_container_cli_is_graceful(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'input.json'
            self.data['sprints'][0]['timeline'] = [False]
            source.write_text(json.dumps(self.data))
            result = subprocess.run([sys.executable, str(SCRIPT), '--input', str(source), '--output', str(Path(directory) / 'out.html')], capture_output=True)
            self.assertEqual(2, result.returncode)
            self.assertNotIn(b'Traceback', result.stderr)

    def test_embedded_data_cannot_break_out_of_script(self):
        self.data['project']['name'] = '</script><script>alert(1)</script>&'
        html = dashboard.render(self.data)
        self.assertNotIn('</script><script>alert(1)', html)
        start = html.index('type="application/json">') + len('type="application/json">')
        embedded = json.loads(html[start:html.index('</script>', start)])
        self.assertEqual(self.data['project']['name'], embedded['data']['project']['name'])

    def test_cli_creates_and_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / 'report.html'
            command = [sys.executable, str(SCRIPT), '--demo', '--output', str(out)]
            first = subprocess.run(command, capture_output=True)
            self.assertEqual(0, first.returncode, first.stderr)
            original = out.read_bytes()
            second = subprocess.run(command, capture_output=True)
            self.assertEqual(2, second.returncode)
            self.assertEqual(original, out.read_bytes())

    def test_baseline_gives_the_burndown_a_starting_point(self):
        self.data['baseline'] = {'scope_points': 34, 'unestimated_count': 2}
        first, second = dashboard.metrics(self.data)['history'][:2]
        self.assertEqual(('Start', 34, 0, 34, 2), tuple(first[k] for k in ('label', 'scope', 'completed', 'remaining', 'unestimated')))
        self.assertIsNone(first['velocity'])
        self.assertEqual(26, second['remaining'])

    def test_first_sprint_scope_changes_reconcile_with_baseline(self):
        self.data['baseline'] = {'scope_points': 30, 'unestimated_count': 0}
        with self.assertRaisesRegex(ValueError, 'reconcile'):
            dashboard.validate(self.data)

    def test_malformed_baseline_rejected(self):
        for value in ([], {'scope_points': -1, 'unestimated_count': 0}, {'scope_points': 34, 'unestimated_count': 0.5}):
            self.data['baseline'] = value
            with self.subTest(value=value), self.assertRaises(ValueError):
                dashboard.validate(self.data)


class RecordsPageTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.records = Path(temp.name) / '.scrum'
        (self.records / 'sprints').mkdir(parents=True)
        (self.records / 'metrics.json').write_bytes((SKILL / 'assets/demo.json').read_bytes())
        self.write('DEFINITION_OF_DONE.md', '# Shared Definition of Done\n\n- Checks pass \u2013 always\n')
        for sprint in ('01', '02', '10'):
            self.write(f'sprints/SPRINT-{sprint}.md', f'# Sprint {sprint}\n')
        self.write('sprints/SPRINT-02-RETROSPECTIVE.md', '# Sprint 2 retrospective\n</script><b>x</b>\n')
        self.page = self.records / 'dashboard/index.html'

    def write(self, name, body):
        (self.records / name).write_text(body, encoding='utf-8')

    def run_cli(self, *extra):
        return subprocess.run([sys.executable, str(SCRIPT), '--records', str(self.records), *extra],
                              capture_output=True, text=True)

    def embedded(self):
        html = self.page.read_text(encoding='utf-8')
        start = html.index('type="application/json">') + len('type="application/json">')
        return json.loads(html[start:html.index('</script>', start)])

    def test_records_mode_embeds_artifacts_beside_the_charts(self):
        self.run_cli()
        payload = self.embedded()
        bodies = {record['path']: record['body'] for record in payload['records']}
        self.assertIn('Checks pass \u2013 always', bodies['DEFINITION_OF_DONE.md'])
        self.assertIn('</script><b>x</b>', bodies['sprints/SPRINT-02-RETROSPECTIVE.md'])
        self.assertEqual(4, len(payload['metrics']['history']))

    def test_newest_sprint_is_listed_first_in_number_order(self):
        self.run_cli()
        boards = [r['path'] for r in self.embedded()['records'] if r['title'] == 'Sprint board']
        self.assertEqual(['sprints/SPRINT-10.md', 'sprints/SPRINT-02.md', 'sprints/SPRINT-01.md'], boards)

    def test_missing_records_are_reported_not_silently_dropped(self):
        result = self.run_cli()
        self.assertIn('PRODUCT_BACKLOG.md', result.stdout)
        self.assertIn('PRODUCT_BACKLOG.md', self.embedded()['missing'])
        self.assertIn('sprints/SPRINT-01-REVIEW.md', self.embedded()['missing'])

    def test_closed_sprint_with_blank_records_is_reported_and_fails_the_check(self):
        self.write('sprints/SPRINT-01-REVIEW.md', '# Sprint 1 review\n\nState: not run.\n')
        self.write('sprints/SPRINT-02.md', '# Sprint 2\n\nState: planned (planned/active/closed).\n')
        self.write('sprints/SPRINT-10.md', '# Sprint 10\n\nState: planned (planned/active/closed).\n')
        result = self.run_cli()
        self.assertEqual(1, result.returncode)
        self.assertTrue(self.page.is_file())
        unfinished = self.embedded()['unfinished']
        self.assertIn('sprints/SPRINT-01-REVIEW.md', unfinished)
        self.assertIn('sprints/SPRINT-02.md', unfinished)
        self.assertIn('sprints/SPRINT-02-REVIEW.md', unfinished)
        self.assertNotIn('sprints/SPRINT-10.md', unfinished)
        for path in unfinished:
            self.assertIn(path, result.stdout)

    def test_closed_sprint_with_filled_records_passes_the_check(self):
        for sprint in ('01', '02'):
            for suffix in ('', '-PLANNING', '-REVIEW', '-RETROSPECTIVE'):
                self.write(f'sprints/SPRINT-{sprint}{suffix}.md', 'State: closed.\n')
        result = self.run_cli()
        self.assertEqual(0, result.returncode, result.stdout)
        self.assertEqual([], self.embedded()['unfinished'])

    def test_refresh_replaces_its_own_page(self):
        self.run_cli()
        self.write('DEFINITION_OF_DONE.md', 'Second version')
        self.run_cli()
        self.assertIn('Second version', self.page.read_text(encoding='utf-8'))

    def test_refresh_never_replaces_a_file_it_did_not_make(self):
        self.page.parent.mkdir()
        self.page.write_text('<html>mine</html>', encoding='utf-8')
        self.assertEqual(2, self.run_cli().returncode)
        self.assertEqual('<html>mine</html>', self.page.read_text(encoding='utf-8'))

    def test_invalid_metrics_leave_the_previous_page_in_place(self):
        self.run_cli()
        before = self.page.read_bytes()
        self.write('metrics.json', '{}')
        result = self.run_cli()
        self.assertEqual(2, result.returncode)
        self.assertNotIn('Traceback', result.stderr)
        self.assertEqual(before, self.page.read_bytes())


if __name__ == '__main__':
    unittest.main()
