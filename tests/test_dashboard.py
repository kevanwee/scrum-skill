import copy
import hashlib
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


CARD = """### US-N

| Title | Priority | Points |
| --- | --- | --- |
| Borrow a tool | 8 | 1 |

**User story**

As a member, I want to borrow a tool,
so that I can use it at home.

**Acceptance criteria**

1. An available tool has a "Borrow" button.
2. A wrong number shows a message.
3. A borrowed tool shows "On loan".
"""


CHECK = '''# Sprint 1 plan check

| Information | Carried by | Reach |
| --- | --- | --- |
| Booking | HTTPS | {reach} |

{verdict}
'''


CASES = '| Case | Story | Test case | Expected |\n| --- | --- | --- | --- |\n'
SEEN = '| US-1.1 | returned it late | 16 days overdue | `evidence/US-1.txt` | yes |\n'
JOURNEY = """| Information | Read on screen | Proof | Works? |
| --- | --- | --- | --- |
| Phone number | Schedule | evidence/home.png | yes |
"""
INPUTS = '| Kind of input | Where, and what I sent | Proof | Works? |\n| --- | --- | --- | --- |\n' + ''.join(
    f'| {kind} | form | evidence/home.png | yes |\n' for kind in ('missing', 'too long', 'malformed', 'not offered'))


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
        self.write('sprints/SPRINT-02-RESULT-CHECK.md', 'Verdict: pass\n')
        result = self.run_cli()
        self.assertEqual(0, result.returncode, result.stdout)
        self.assertEqual([], self.embedded()['unfinished'])

    def plan_first_sprint(self, statuses, verdict='Verdict: pass',
                          request="The user's request, word for word:\n\nFix bookings\n", planning='State: active.\n',
                          card=CARD, reach='anywhere', cases=True):
        metrics = {'schema_version': 1, 'project': {'name': 'P', 'goal': 'G', 'data_kind': 'project'}, 'sprints': [],
                   'backlog': [{'id': f'US-{n}', 'title': 'T', 'points': 1, 'status': status, 'dod_met': False}
                               for n, status in enumerate(statuses, 1)]}
        self.write('metrics.json', json.dumps(metrics))
        self.write('PRODUCT_GOAL.md', request)
        self.write('PRODUCT_BACKLOG.md', '## Story cards\n\n' + '\n'.join(
            card.replace('US-N', item['id']) for item in metrics['backlog']))
        self.write('sprints/SPRINT-01-PLANNING.md', planning)
        for voter in ('engineering', 'qa', 'user'):
            self.vote(1, voter, {item['id']: (8, 1) for item in metrics['backlog']})
        self.write('EVIDENCE.md', CASES + ''.join(
            f"| {item['id']}.1 | {item['id']} | late tool | 16 days overdue |\n" for item in metrics['backlog'] if cases))
        if verdict:
            self.write('sprints/SPRINT-01-PLAN-CHECK.md', CHECK.format(verdict=verdict, reach=reach))
        return self.run_cli()

    def vote(self, turn, voter, numbers):
        (self.records / 'poker').mkdir(exist_ok=True)
        self.write(f'poker/SPRINT-01-ROUND-{turn}-{voter}.md', '| Story | Priority | Points | Why |\n| --- | --- | --- | --- |\n'
                   + ''.join(f'| {story} | {priority} | {points} | x |\n' for story, (priority, points) in numbers.items()))

    def test_votes_that_are_close_settle_on_the_middle_one(self):
        self.plan_first_sprint(['in_progress', 'backlog'])
        self.vote(1, 'qa', {'US-1': (5, 1), 'US-2': (3, 2)})
        self.vote(1, 'user', {'US-1': (5, 1), 'US-2': (5, 3)})
        self.vote(1, 'engineering', {'US-1': (8, 1), 'US-2': (3, 2)})
        result = self.run_cli()
        self.assertIn('US-1 priority 5, points 1; US-2 priority 3, points 2', result.stdout)
        self.assertIn('US-2 needs the voted priority 3 and points 2', result.stdout)
        self.assertIn('Votes: SPRINT-01-ROUND-1-qa', [r['title'] for r in self.embedded()['records']])

    def test_votes_far_apart_need_one_more_round_and_then_stand(self):
        self.plan_first_sprint(['in_progress'])
        self.vote(1, 'qa', {'US-1': (2, 1)})
        result = self.run_cli()
        self.assertEqual(1, result.returncode)
        self.assertIn('US-1 needs a second vote (priority 2, 8, 8; points 1, 1, 1)', result.stdout)
        for voter, priority in (('engineering', 8), ('qa', 2), ('user', 8)):
            self.vote(2, voter, {'US-1': (priority, 1)})
        self.assertIn('ready to build', self.run_cli().stdout.replace('not ready to build', ''))

    def test_numbers_nobody_voted_for_are_not_ready(self):
        for votes, problem in ((None, 'US-1 has 2 of 3 votes in round 1'), ((8, 13), 'US-1 was voted 13 points; split it'),
                               ((8, 4), 'not a card in the deck'), ((13, 1), 'not a card in the deck')):
            with self.subTest(votes=votes):
                self.plan_first_sprint(['in_progress'])
                for voter in ('engineering', 'qa', 'user'):
                    self.vote(1, voter, {'US-1': votes} if votes else {})
                if votes is None:
                    self.vote(1, 'qa', {'US-1': (8, 1)})
                    self.vote(1, 'user', {'US-1': (8, 1)})
                result = self.run_cli()
                self.assertEqual(1, result.returncode)
                self.assertIn(problem, result.stdout)

    def test_new_story_without_votes_is_named(self):
        self.plan_first_sprint(['in_progress', 'backlog'])
        for voter in ('engineering', 'qa', 'user'):
            self.vote(1, voter, {'US-1': (8, 1)})
        self.assertIn('start 3 agents to vote on US-2 (no votes yet)', self.run_cli().stdout)

    def test_user_decides_a_priority_alone_but_an_agent_does_not(self):
        self.plan_first_sprint(['in_progress'], card=CARD.replace('| 8 |', '| 2 |'))
        self.vote(2, 'qa', {'US-1': (2, 1)})
        self.assertIn('1 of 3 votes in round 2', self.run_cli().stdout)
        self.vote(3, 'product-owner', {'US-1': (2, 1)})
        self.assertIn('Sprint 1 plan is ready to build', self.run_cli().stdout)

    def test_votes_are_shown_before_the_sprint_is_planned(self):
        result = self.plan_first_sprint(['backlog'], verdict=None, planning='State: not run.\n')
        self.assertIn('US-1 priority 8, points 1', result.stdout)

    def test_design_that_reaches_people_only_on_site_is_refused_even_when_passed(self):
        result = self.plan_first_sprint(['in_progress'], reach='same building')
        self.assertEqual(1, result.returncode)
        self.assertIn('works from their own connection', result.stdout)
        self.write('sprints/SPRINT-01-PLAN-CHECK-2.md', CHECK.format(verdict='Verdict: pass', reach='anywhere'))
        self.assertIn('Sprint 1 plan is ready to build', self.run_cli().stdout)

    def test_design_for_the_local_network_is_allowed_when_the_user_asked_for_it(self):
        result = self.plan_first_sprint(['in_progress'], reach='same building',
                                        request="The user's request, word for word:\n\nA notice board on our Wi-Fi\n")
        self.assertIn('Sprint 1 plan is ready to build', result.stdout)

    def test_check_without_a_known_reach_is_not_accepted(self):
        self.assertIn('does not give the reach', self.plan_first_sprint(['in_progress'], reach='yes').stdout)

    def test_second_check_is_the_last_and_its_changes_are_recorded(self):
        planning = 'State: active.\n\nChanges after the last check:\n'
        self.plan_first_sprint(['in_progress'], 'Verdict: change needed', planning=planning)
        self.write('sprints/SPRINT-01-PLAN-CHECK-2.md', CHECK.format(verdict='Verdict: change needed', reach='anywhere'))
        result = self.run_cli()
        self.assertEqual(1, result.returncode)
        self.assertIn('Do not have the plan checked again', result.stdout)
        self.assertIn('sprints/SPRINT-01-PLAN-CHECK-2.md', [r['path'] for r in self.embedded()['records']])
        self.write('sprints/SPRINT-01-PLANNING.md', planning + '1. US-4 now stores the phone number.\n')
        self.assertIn('Sprint 1 plan is ready to build', self.run_cli().stdout)

    def test_selected_story_without_test_cases_is_not_ready(self):
        result = self.plan_first_sprint(['in_progress', 'backlog'], cases=False)
        self.assertEqual(1, result.returncode)
        self.assertIn('no test cases for US-1;', result.stdout)

    def test_story_may_name_its_person_with_any_word(self):
        for person in ('the coordinator', 'any visitor'):
            with self.subTest(person=person):
                result = self.plan_first_sprint(['in_progress'], card=CARD.replace('a member', person))
                self.assertIn('plan is ready to build', result.stdout)

    def test_story_marked_done_on_the_open_board_needs_proof_at_once(self):
        self.plan_first_sprint(['in_progress'])
        self.check_story('| US-1.1 | returned it late | 16 days overdue | by inspection of app.py | yes |\n')
        for state, code in (('verifying', 0), ('done', 1), ('Done', 1), ('**done**', 1)):
            with self.subTest(state=state):
                self.write('sprints/SPRINT-01.md', '# Sprint 1\n\nState: active.\n\n| ID | Story | State |\n'
                                                   f'| --- | --- | --- |\n| US-1 | Borrow | {state} |\n')
                result = self.run_cli()
                self.assertEqual(code, result.returncode, result.stdout)
                self.assertEqual(bool(code), 'US-1 (US-1.1: no saved proof in .scrum/evidence)' in result.stdout, result.stdout)

    def test_checked_plan_that_leaves_stories_for_later_is_ready_to_build(self):
        result = self.plan_first_sprint(['in_progress', 'in_progress', 'backlog', 'backlog'], '## Verdict: **Pass** - every need is carried')
        self.assertEqual(0, result.returncode, result.stdout)
        self.assertIn('Sprint 1 plan is ready to build', result.stdout)
        self.assertIn('sprints/SPRINT-01-PLAN-CHECK.md', [r['path'] for r in self.embedded()['records']])

    def test_small_goal_may_use_one_sprint(self):
        self.assertIn('is ready to build', self.plan_first_sprint(['in_progress'] * 3).stdout)

    def test_plan_with_an_incomplete_story_card_is_not_ready(self):
        for changed, gap in ((CARD.replace('| 8 |', '| High |'), 'the voted priority 8'), (CARD.replace('| 1 |', '| 5 |'), 'metrics.json'),
                             (CARD.replace('so that', 'and'), 'so that'), (CARD.replace('3. ', ''), 'acceptance criteria'),
                             ('- US-N: borrow a tool\n', 'Title, Priority')):
            with self.subTest(gap=gap):
                result = self.plan_first_sprint(['in_progress', 'backlog'], card=changed)
                self.assertEqual(1, result.returncode)
                self.assertIn(gap, result.stdout.partition('US-2 needs')[2])

    def test_documented_story_card_example_passes_the_check(self):
        guide = (ROOT / 'skills/scrum-skill/references/story-card.md').read_text(encoding='utf-8')
        example = guide.split('```text\n')[1].split('```')[0]
        self.assertEqual([], dashboard.card_gaps(example, 3, (8, 3)))

    def test_card_is_not_confused_with_an_id_that_starts_the_same(self):
        cards = dashboard.story_cards('### US-10\nten\n### US-1\none\n', ['US-1', 'US-10'])
        self.assertEqual({'US-10': '\nten\n', 'US-1': '\none\n'}, cards)

    def test_plan_that_takes_the_whole_backlog_is_not_ready(self):
        result = self.plan_first_sprint(['in_progress'] * 4)
        self.assertEqual(1, result.returncode)
        self.assertIn('Sprint 1 takes all 4 stories', result.stdout)

    def test_plan_without_a_passing_check_is_not_ready(self):
        for verdict in (None, 'Verdict: change needed', 'Verdict: pass, or change needed'):
            with self.subTest(verdict=verdict):
                result = self.plan_first_sprint(['in_progress', 'backlog'], verdict)
                self.assertEqual(1, result.returncode)
                self.assertIn('SPRINT-01-PLAN-CHECK.md', result.stdout)
                self.assertNotIn('ready to build', result.stdout.replace('not ready to build', ''))

    def test_rejected_plan_is_settled_without_waiting_for_an_answer(self):
        result = self.plan_first_sprint(['in_progress', 'backlog'], 'Verdict: change needed')
        self.assertIn('do not stop to ask the user', result.stdout)
        guide = ' '.join((ROOT / 'skills/scrum-skill/references/plan-check.md').read_text(encoding='utf-8').split())
        self.assertIn('Never make the plan wait for the user', guide)

    def test_plan_without_the_original_request_is_not_ready(self):
        result = self.plan_first_sprint(['in_progress'], request="The user's request, word for word:\n")
        self.assertEqual(1, result.returncode)
        self.assertIn('word for word', result.stdout)

    def test_plan_that_was_not_recorded_is_never_called_ready(self):
        result = self.plan_first_sprint(['in_progress'], planning='State: not run.\n')
        self.assertNotIn('ready to build', result.stdout)

    def check_story(self, rows, number='', verdict='Verdict: pass', proof='Proof'):
        (self.records / 'checks').mkdir(exist_ok=True)
        self.write(f'checks/US-1-CHECK{number}.md', f'| Case | What I did | Observed result | {proof} | Works? |\n'
                                                    f'| --- | --- | --- | --- | --- |\n{rows}\n{verdict}\n')

    def close_first_sprint(self, rows=SEEN, result_check='Verdict: pass\n', left=(), cases=('US-1.1',), **check):
        for suffix in ('', '-PLANNING', '-REVIEW', '-RETROSPECTIVE'):
            self.write(f'sprints/SPRINT-01{suffix}.md', 'State: closed.\n')
        done = {'id': 'US-1', 'points': 1, 'dod_met': True}
        self.write('metrics.json', json.dumps({
            'schema_version': 1, 'project': {'name': 'P', 'goal': 'G', 'data_kind': 'project'},
            'backlog': [{**done, 'title': 'T', 'status': 'done'}, *left],
            'sprints': [{'id': 'S1', 'label': 'Sprint 1', 'state': 'completed',
                         'snapshot': {'scope_points': 1, 'completed_points': 1, 'unestimated_count': 0},
                         'velocity_items': [done]}]}))
        self.write('EVIDENCE.md', CASES + ''.join(f'| {case} | US-1 | late tool | 16 days overdue |\n' for case in cases))
        for remembered in (self.records / 'checks/fingerprints.json', self.page):
            remembered.unlink(missing_ok=True)
        if rows is not None:
            self.check_story(rows, **check)
        (self.records / 'evidence').mkdir(exist_ok=True)
        self.write('evidence/US-1.txt', '16 days overdue')
        self.write('evidence/empty.txt', '')
        if result_check:
            self.write('sprints/SPRINT-01-RESULT-CHECK.md', result_check)
        return self.run_cli()

    def test_story_done_with_every_case_shown_working_passes_the_check(self):
        result = self.close_first_sprint()
        self.assertEqual(0, result.returncode, result.stdout)
        paths = [r['path'] for r in self.embedded()['records']]
        self.assertIn('sprints/SPRINT-01-RESULT-CHECK.md', paths)
        self.assertIn('checks/US-1-CHECK.md', paths)

    def test_story_done_without_every_case_shown_working_fails_the_check(self):
        proof = 'evidence/US-1.txt'
        for row, gap in (('', 'US-1.2: not in checks/US-1-CHECK.md'),
                         (f'| US-1.2 | x | | {proof} | yes |\n', 'US-1.2: no observed result'),
                         (f'| US-1.2 | x | not run: no browser | {proof} | yes |\n', 'US-1.2: no observed result'),
                         (f'| US-1.2 | x | PASS (by inspection) | {proof} | yes |\n', 'US-1.2: no observed result'),
                         (f'| US-1.2 | x | expiry verified by code inspection | {proof} | yes |\n', 'US-1.2: no observed result'),
                         (f'| US-1.2 | x | PASS by design: 8 hours is set | {proof} | yes |\n', 'US-1.2: no observed result'),
                         (f'| US-1.2 | x | 0 days | {proof} | no |\n', 'US-1.2: not shown to work'),
                         ('| US-1.2 | x | 0 days | | yes |\n', 'US-1.2: no saved proof'),
                         ('| US-1.2 | x | 0 days | evidence/absent.png | yes |\n', 'US-1.2: no saved proof'),
                         ('| US-1.2 | x | 0 days | evidence/empty.txt | yes |\n', 'US-1.2: no saved proof')):
            with self.subTest(row=row):
                result = self.close_first_sprint(SEEN + row, cases=('US-1.1', 'US-1.2'))
                self.assertEqual(1, result.returncode)
                self.assertIn(gap, result.stdout)
                self.assertNotIn('US-1.1:', result.stdout)

    def test_case_shared_by_two_stories_counts_for_both(self):
        self.close_first_sprint()
        self.write('EVIDENCE.md', CASES + '| US-1.1 | US-1 | late tool | 16 days |\n| US-1.2 | US-3, US-1 | late tool | 16 days |\n')
        self.assertIn('US-1.2: not in checks/US-1-CHECK.md', self.run_cli().stdout)

    def test_case_with_a_note_beside_its_number_is_recognised(self):
        added = SEEN.replace('US-1.1', 'US-1.10 (new)')
        result = self.close_first_sprint(SEEN + added, cases=('US-1.1', 'US-1.10'))
        self.assertEqual(0, result.returncode, result.stdout)
        result = self.close_first_sprint(added, cases=('US-1.1', 'US-1.10 (new)'))
        self.assertIn('US-1.1: not in checks/US-1-CHECK.md', result.stdout)
        self.assertNotIn('US-1.10', result.stdout)

    def test_story_done_needs_test_cases_and_a_check_that_passed(self):
        self.assertIn('US-1 (no test cases)', self.close_first_sprint(cases=()).stdout)
        self.assertIn('did not pass', self.close_first_sprint(verdict='Verdict: change needed').stdout)
        self.assertIn('gives no verdict', self.close_first_sprint(verdict='Verdict: pass, or change needed').stdout)

    def test_story_without_a_check_is_sent_to_a_checker(self):
        result = self.close_first_sprint(rows=None)
        self.assertEqual(1, result.returncode)
        self.assertIn('US-1 (no checks/US-1-CHECK.md)', result.stdout)
        self.assertIn('"Read .scrum/STORY_CHECK.md and check story US-1"', result.stdout)

    def test_results_filled_in_after_the_check_was_finished_do_not_count(self):
        gap = '| US-1.1 | returned it late | not run | | no |\n'
        self.close_first_sprint(gap)
        self.check_story(SEEN)
        result = self.run_cli()
        self.assertEqual(1, result.returncode)
        self.assertIn('checks/US-1-CHECK.md was changed or removed after it was finished', result.stdout)
        self.check_story(SEEN, number='-2')
        self.assertEqual(0, self.run_cli().returncode)

    def test_failed_check_cannot_be_removed_to_bring_back_an_older_pass(self):
        self.close_first_sprint()
        self.check_story('| US-1.1 | returned it late | 23 days overdue | evidence/US-1.txt | no |\n', '-2', 'Verdict: change needed')
        self.assertIn('checks/US-1-CHECK-2.md did not pass', self.run_cli().stdout)
        (self.records / 'checks/US-1-CHECK-2.md').unlink()
        self.assertIn('checks/US-1-CHECK-2.md was changed or removed', self.run_cli().stdout)

    def test_check_still_being_written_may_change(self):
        self.close_first_sprint('', verdict='')
        self.check_story(SEEN)
        self.assertEqual(0, self.run_cli().returncode)

    def test_check_without_a_proof_column_fails(self):
        self.assertIn('no saved proof', self.close_first_sprint(proof='Notes').stdout)

    def test_documented_check_formats_are_read_by_the_command(self):
        guides = ROOT / 'skills/scrum-skill/references'
        story = (guides / 'story-check.md').read_text(encoding='utf-8')
        result = (guides / 'result-check.md').read_text(encoding='utf-8')
        columns = {key for row in dashboard.table_rows(story, 'Case') for key in row}
        self.assertLessEqual({'Case', 'Observed result', 'Proof', 'Works?'}, columns)
        for column in ('Read on screen', 'Kind of input'):
            header = next(line for line in result.splitlines() if f'| {column} |' in line)
            self.assertIn('| Proof | Works? |', header)
        for kind in (*dashboard.BAD_INPUT, dashboard.NO_INPUT):
            self.assertIn(f'`{kind}`', result)

    def test_check_guides_ask_for_a_new_check_on_a_clean_computer_and_in_other_time_zones(self):
        guides = ROOT / 'skills/scrum-skill/references'
        result = (guides / 'result-check.md').read_text(encoding='utf-8')
        for guide in (result, (guides / 'story-check.md').read_text(encoding='utf-8')):
            self.assertIn('Do not open an earlier check', guide)
            self.assertIn('before you write that there is no browser', guide)
            self.assertIn('new temporary folder', guide)
        for needed in ('python -m venv', 'TZ=Pacific/Kiritimati', 'TZ=Pacific/Pago_Pago'):
            self.assertIn(needed, result)
        self.assertIn('Your file is .scrum/sprints/SPRINT-01-RESULT-CHECK-2.md', (guides / 'sprint-loop.md').read_text(encoding='utf-8'))

    def test_closed_sprint_needs_a_check_of_the_whole_result(self):
        result = self.close_first_sprint(SEEN, result_check=None)
        self.assertEqual(1, result.returncode)
        self.assertIn('SPRINT-01-RESULT-CHECK.md', result.stdout)

    def test_result_with_screens_needs_a_screenshot(self):
        (self.records.parent / 'public').mkdir()
        (self.records.parent / 'public/index.html').write_text('<p>x</p>')
        self.assertIn('US-1 (no saved screenshot of its screen)', self.close_first_sprint().stdout)
        self.write('evidence/home.png', 'image')
        seen = SEEN.replace('US-1.txt', 'home.png')
        result = self.close_first_sprint(seen)
        self.assertEqual(1, result.returncode)
        self.assertIn('names no saved screenshot', result.stdout)
        result = self.close_first_sprint(seen, f'{JOURNEY}\n{INPUTS}\nVerdict: pass\n')
        self.assertEqual(0, result.returncode, result.stdout)

    def test_result_with_screens_is_used_from_first_person_to_last_and_with_bad_input(self):
        self.close_first_sprint()
        self.write('evidence/home.png', 'image')
        (self.records.parent / 'index.html').write_text('<p>x</p>')
        no_input = INPUTS.splitlines(keepends=True)[:2] + ['| No input: a notice | none | evidence/home.png | yes |\n']
        for tables, gap in ((INPUTS, 'nothing followed from the person who gives it'),
                            (JOURNEY + '\n' + INPUTS.replace('malformed', 'odd'), 'proof of these kinds: malformed;'),
                            ((JOURNEY + '\n' + INPUTS).replace('home.png', 'elsewhere.png') + '\nhome.png\n', 'no proof saved in .scrum/evidence'),
                            (JOURNEY + '\n' + INPUTS.replace('| yes', '| no'), 'a pass although a row does not say that it works'),
                            (JOURNEY.replace('| yes', '| yes (not yet due)') + '\n' + INPUTS, 'a pass although a row does not say that it works'),
                            (JOURNEY + '\n' + ''.join(no_input), None)):
            with self.subTest(gap=gap):
                result = self.close_first_sprint(SEEN.replace('US-1.txt', 'home.png'), f'{tables}\nVerdict: pass\n')
                self.assertEqual(int(bool(gap)), result.returncode, result.stdout)
                self.assertIn(gap or 'Created', result.stdout)

    def test_row_that_blocks_a_pass_is_named(self):
        result = self.close_sprint_with_screens(JOURNEY.replace('| yes', '| n/a') + '\n' + INPUTS.replace('| yes', '| no', 1))
        self.assertEqual(1, result.returncode)
        self.assertIn('does not say that it works: Phone number, missing', result.stdout)

    def test_edited_result_check_needs_a_new_one(self):
        self.close_first_sprint(result_check='Verdict: change needed\n')
        self.write('sprints/SPRINT-01-RESULT-CHECK.md', 'Verdict: pass\n')
        self.assertIn('SPRINT-01-RESULT-CHECK.md was changed or removed', self.run_cli().stdout)
        self.write('sprints/SPRINT-01-RESULT-CHECK-2.md', 'Verdict: pass\n')
        self.assertEqual(0, self.run_cli().returncode)

    def test_proof_may_be_named_from_the_project_folder(self):
        for folder in ('.scrum/evidence/', './.scrum/evidence/', f'{self.records}/evidence/', 'evidence/', ''):
            with self.subTest(folder=folder):
                result = self.close_first_sprint(SEEN.replace('evidence/', folder))
                self.assertEqual(0, result.returncode, result.stdout)
        self.assertEqual(1, self.close_first_sprint(SEEN.replace('evidence/', '.scrum/evidence/absent-')).returncode)

    def close_sprint_with_screens(self, tables):
        (self.records / 'evidence').mkdir(exist_ok=True)
        self.write('evidence/home.png', 'image')
        (self.records.parent / 'index.html').write_text('<p>x</p>')
        return self.close_first_sprint(SEEN.replace('US-1.txt', 'home.png'), f'{tables}\nVerdict: pass\n')

    def test_input_that_does_not_apply_neither_blocks_a_pass_nor_counts_as_tried(self):
        tables = JOURNEY + '\n' + INPUTS
        tried = '| malformed | form | evidence/home.png | yes |\n'
        for row in ('| malformed | each date: | | n/a |\n', '| malformed | n/a: no date field | evidence/home.png | yes |\n',
                    '| malformed | each date that is sent: N/A | evidence/home.png | yes |\n'):
            with self.subTest(row=row):
                result = self.close_sprint_with_screens(tables + row)
                self.assertEqual(0, result.returncode, result.stdout)
                result = self.close_sprint_with_screens(tables.replace(tried, row))
                self.assertEqual(1, result.returncode)
                self.assertIn('proof of these kinds: malformed', result.stdout)

    def test_repeated_check_is_told_which_file_to_write(self):
        result = self.close_first_sprint(result_check='Verdict: pass, or change needed\n')
        self.assertIn('check the result of Sprint 1. Your file is .scrum/sprints/SPRINT-01-RESULT-CHECK-2.md"', result.stdout)
        self.close_first_sprint(verdict='Verdict: change needed')
        self.check_story(SEEN, '-2', 'Verdict: change needed')
        self.assertIn('check story US-1. Your file is .scrum/checks/US-1-CHECK-3.md"', self.run_cli().stdout)
        (self.records / 'checks/US-1-CHECK-2.md').unlink()
        self.assertIn('Your file is .scrum/checks/US-1-CHECK-3.md"', self.run_cli().stdout)

    def test_fingerprints_edited_by_hand_are_put_back_and_reported(self):
        path = self.records / 'checks/fingerprints.json'
        name = 'sprints/SPRINT-01-RESULT-CHECK.md'
        edits = (lambda known: known.pop(name), lambda known: known.clear(),
                 lambda known: known.update({name: hashlib.sha256(b'Verdict: pass\n').hexdigest()}))
        for edit in edits:
            with self.subTest(edit=edits.index(edit)):
                self.close_first_sprint(result_check='Verdict: change needed\n')
                before = path.read_text()
                self.write(name, 'Verdict: pass\n')
                known = json.loads(before)
                edit(known)
                path.write_text(json.dumps(known))
                result = self.run_cli()
                self.assertEqual(1, result.returncode)
                self.assertIn('fingerprints.json was edited by hand', result.stdout)
                self.assertIn(f'{name} was changed or removed', result.stdout)
                self.assertEqual(before, path.read_text())
                self.assertNotIn('edited by hand', self.run_cli().stdout)
                self.write('sprints/SPRINT-01-RESULT-CHECK-2.md', 'Verdict: pass\n')
                self.assertEqual(0, self.run_cli().returncode)
                (self.records / 'sprints/SPRINT-01-RESULT-CHECK-2.md').unlink()

    def test_fingerprints_removed_or_unreadable_are_put_back(self):
        self.close_first_sprint(result_check='Verdict: change needed\n')
        path = self.records / 'checks/fingerprints.json'
        before = path.read_text()
        self.write('sprints/SPRINT-01-RESULT-CHECK.md', 'Verdict: pass\n')
        for damage in (path.unlink, lambda: path.write_text('{')):
            damage()
            result = self.run_cli('--output', str(self.records / 'elsewhere.html'))
            self.assertIn('edited by hand', result.stdout)
            self.assertIn('was changed or removed', result.stdout)
            self.assertEqual(before, path.read_text())

    def test_fingerprints_survive_without_the_page(self):
        self.close_first_sprint(result_check='Verdict: change needed\n')
        self.page.unlink()
        self.write('sprints/SPRINT-01-RESULT-CHECK.md', 'Verdict: pass\n')
        result = self.run_cli()
        self.assertNotIn('edited by hand', result.stdout)
        self.assertIn('was changed or removed', result.stdout)

    def test_pages_of_other_packages_are_not_screens(self):
        (self.records.parent / 'node_modules').mkdir()
        (self.records.parent / 'node_modules/index.html').write_text('<p>x</p>')
        self.assertEqual(0, self.close_first_sprint(SEEN).returncode)

    def test_failed_result_check_needs_its_problems_in_the_backlog(self):
        result = self.close_first_sprint(SEEN, result_check='Verdict: change needed\n')
        self.assertEqual(1, result.returncode)
        self.assertIn('add its problems as stories', result.stdout)
        fix = {'id': 'US-2', 'title': 'F', 'points': 1, 'status': 'backlog', 'dod_met': False}
        result = self.close_first_sprint(SEEN, result_check='Verdict: change needed\n', left=[fix])
        self.assertEqual(0, result.returncode, result.stdout)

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
