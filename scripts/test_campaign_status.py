import contextlib
import importlib.util
import io
import json
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('campaign_status', Path(__file__).with_name('hermes-campaign-status.py'))
status = importlib.util.module_from_spec(spec)
spec.loader.exec_module(status)


class CampaignStatusTests(unittest.TestCase):
    def test_disabled_budget_does_not_break_the_whole_operational_report(self):
        for state, code in [('exited', 0), ('', 1)]:
            with self.subTest(state=state), patch.object(status, 'inside', return_value={'objects': {'count': 12}}) as inside, \
                    patch.object(status.subprocess, 'run', return_value=SimpleNamespace(stdout=state, returncode=code)), \
                    patch.object(status.urllib.request, 'urlopen', return_value=io.BytesIO(b'[]')), \
                    contextlib.redirect_stdout(io.StringIO()) as output:
                status.main()
                report = json.loads(output.getvalue())
                self.assertEqual('inactive', report['budget']['status'])
                self.assertEqual(12, report['objects']['count'])
                self.assertEqual(1, inside.call_count)

    def test_active_budget_is_read_and_included(self):
        with patch.object(status, 'inside', side_effect=[{}, {'limitUsd': 100, 'ledger': []}, {'heartbeatAge': 2}]) as inside, \
                patch.object(status.subprocess, 'run', return_value=SimpleNamespace(stdout='running', returncode=0)), \
                patch.object(status.urllib.request, 'urlopen', return_value=io.BytesIO(b'[]')), \
                contextlib.redirect_stdout(io.StringIO()) as output:
            status.main()
            self.assertEqual(100, json.loads(output.getvalue())['budget']['limitUsd'])
            self.assertEqual(3, inside.call_count)
