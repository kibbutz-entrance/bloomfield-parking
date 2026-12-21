import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('alert', Path(__file__).parents[1] / 'scripts/source_alert.py')
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)


def data(*statuses, attempt='2026-12-21T06:22:32+00:00'):
    return dict(last_attempt=attempt, sources=[
        dict(id=f's{i}', label=f'Source {i}', status=st, required=i == 0, last_success='2026-11-07T18:56:57+00:00',
             **({'error': 'HTTPError: HTTP Error 403: Forbidden'} if st == 'error' else {})) for i, st in enumerate(statuses)])


class AlertTests(unittest.TestCase):
    def test_clean_run_needs_no_issue(self):
        jobs = {name: dict(result='success') for name in ('build', 'deploy', 'persist', 'verify')}
        found = a.problems(data('ok', 'ok'), data('ok', attempt='2026-12-21T01:00:00+00:00'), jobs)
        self.assertEqual(found, [])
        self.assertIsNone(a.report(found, data('ok')))

    def test_failing_source_is_named_with_its_last_good_copy(self):
        found = a.problems(data('ok', 'error'))
        self.assertEqual([k for k, _ in found], ['source:s1'])
        self.assertIn('403', found[0][1])
        self.assertIn('2026-11-07T18:56:57', found[0][1])

    def test_partial_source_also_counts(self):
        self.assertEqual([k for k, _ in a.problems(data('partial', 'ok', 'error'))], ['source:s0', 'source:s2'])

    def test_failed_job_is_reported_but_superseded_skip_is_not(self):
        jobs = dict(build=dict(result='success'), deploy=dict(result='skipped'), persist=dict(result='failure'))
        self.assertEqual([k for k, _ in a.problems(data('ok'), None, jobs)], ['job:persist'])

    def test_failed_build_without_snapshot_is_still_reported(self):
        found = a.problems(None, None, dict(build=dict(result='failure')))
        self.assertEqual([k for k, _ in found], ['job:build'])
        self.assertIn('@kibbutz-entrance', a.report(found, None))

    def test_refresh_gap_over_a_day_is_reported(self):
        found = a.problems(data('ok'), data('ok', attempt='2026-12-20T05:00:00+00:00'))
        self.assertEqual([k for k, _ in found], ['gap'])
        self.assertIn('25 hours', found[0][1])
        self.assertEqual(a.problems(data('ok'), data('ok', attempt='2026-12-20T07:00:00+00:00')), [])
