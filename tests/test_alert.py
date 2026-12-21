import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('alert', Path(__file__).parents[1] / 'scripts/source_alert.py')
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)


def data(*statuses):
    return dict(last_attempt='2026-12-21T06:22:32+00:00', sources=[
        dict(id=f's{i}', label=f'Source {i}', status=st, required=i == 0, last_success='2026-11-07T18:56:57+00:00',
             **({'error': 'HTTPError: HTTP Error 403: Forbidden'} if st == 'error' else {})) for i, st in enumerate(statuses)])


class AlertTests(unittest.TestCase):
    def test_healthy_sources_need_no_issue(self):
        self.assertIsNone(a.report(data('ok', 'ok')))

    def test_failing_source_is_named_with_its_last_good_copy(self):
        text = a.report(data('ok', 'error'))
        self.assertIn('Source 1', text)
        self.assertIn('403', text)
        self.assertIn('2026-11-07T18:56:57', text)
        self.assertNotIn('Source 0', text)

    def test_partial_source_also_counts_as_failing(self):
        self.assertEqual(a.signature(data('partial', 'ok', 'error')), ['s0', 's2'])
