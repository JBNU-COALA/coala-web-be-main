import contextlib
from datetime import datetime
import importlib.util
import io
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


runner = load('maintenance_runner', Path(__file__).resolve().parents[1] / 'infra/maintenance/runner.py')
reviewer = load('content_reviewer', Path(__file__).with_name('review-hermes-content.py'))


class RunnerTests(unittest.TestCase):
    def test_setup_detects_worker_and_stops_when_compose_configuration_fails(self):
        helper = Path(__file__).with_name('maintenance-mode.sh')
        for services, code, expected in [('hermes\nmaintenance-worker', 0, 'enabled'),
                                          ('hermes', 0, 'disabled'), ('', 1, '')]:
            with self.subTest(services=services, code=code):
                script = '''source "$1"
fake_compose() { printf '%s\n' "$SERVICES"; return "$CODE"; }
compose=(fake_compose)
if maintenance_worker_enabled; then echo enabled; else echo disabled; fi
'''
                result = subprocess.run(['bash', '-c', script, 'fixture', str(helper)],
                                        env={**os.environ, 'SERVICES': services, 'CODE': str(code)},
                                        capture_output=True, text=True)
                self.assertEqual(expected, result.stdout.strip())
                self.assertEqual(code, result.returncode)

    def test_existing_schedules_use_korea_time_across_day_and_week_boundaries(self):
        for job, before, after in [
            ('knowledge', '2026-11-28T23:52:00', '2026-11-29T00:07:00'),
            ('review', '2026-11-28T19:40:00', '2026-11-29T01:40:00'),
            ('research-1', '2026-11-30T03:00:00', '2026-12-07T03:00:00'),
            ('research-6', '2026-11-27T23:00:00', '2026-11-28T03:00:00'),
            ('research-7', '2026-11-28T03:00:00', '2026-11-29T03:00:00'),
            ('research-8', '2026-11-30T03:00:00', '2026-11-30T04:00:00'),
            ('research-14', '2026-11-29T04:00:00', '2026-12-06T04:00:00'),
            ('research-21', '2026-11-28T03:00:00', '2026-11-29T05:00:00'),
        ]:
            with self.subTest(job=job):
                stamp = datetime.fromisoformat(before).replace(tzinfo=runner.ZONE).timestamp()
                actual = datetime.fromtimestamp(runner.next_due(job, stamp), runner.ZONE)
                self.assertEqual(after, actual.replace(tzinfo=None).isoformat())

    def test_restart_keeps_next_schedule_and_marks_inflight_work_interrupted(self):
        state = runner.recover({}, 1000)
        state['jobs']['knowledge']['status'] = 'running'
        due = state['jobs']['knowledge']['next_due']
        restored = runner.recover(json.loads(json.dumps(state)), 1100)
        self.assertEqual('interrupted', restored['jobs']['knowledge']['status'])
        self.assertEqual(due, restored['jobs']['knowledge']['next_due'])

    def test_arbitrary_commands_are_not_jobs(self):
        with self.assertRaises(ValueError):
            runner.command('research-1; echo bad')
        with self.assertRaises(ValueError):
            runner.command('research-22')
        self.assertEqual('12', runner.command('research-12')[-1])

    def test_failed_child_is_persisted_and_not_immediately_replayed(self):
        with tempfile.TemporaryDirectory() as temp, \
                patch.object(runner, 'command', return_value=[sys.executable, '-c', 'raise SystemExit(7)']), \
                contextlib.redirect_stdout(io.StringIO()):
            path = Path(temp) / 'status.json'
            state = runner.recover({}, 1000)
            self.assertFalse(runner.execute('knowledge', state, path, lambda: False))
            actual = json.loads(path.read_text())['jobs']['knowledge']
            self.assertEqual(('failed', 7), (actual['status'], actual['exit_code']))
            self.assertGreater(actual['next_due'], actual['started'])
            self.assertEqual(0o600, path.stat().st_mode & 0o777)

    def test_shutdown_terminates_running_child_and_records_interruption(self):
        with tempfile.TemporaryDirectory() as temp, \
                patch.object(runner, 'command', return_value=[sys.executable, '-c', 'import time; time.sleep(60)']), \
                contextlib.redirect_stdout(io.StringIO()):
            path = Path(temp) / 'status.json'
            state = runner.recover({}, 1000)
            self.assertFalse(runner.execute('knowledge', state, path, lambda: True))
            self.assertEqual('interrupted', state['jobs']['knowledge']['status'])
            self.assertLess(state['jobs']['knowledge']['exit_code'], 0)


class ReviewerExitTests(unittest.TestCase):
    def test_time_budget_preserves_completed_work_and_leaves_pending_for_next_run(self):
        items = [{'kind': 'POST', 'targetId': str(i), 'documentHash': str(i)} for i in range(3)]
        clock = [0]
        def review(document, provider):
            clock[0] += 601
            return {'asOfDate': reviewer.today()}
        with tempfile.TemporaryDirectory() as temp, patch.object(reviewer, 'ROOT', Path(temp)), \
                patch.dict(os.environ, {'JPU_API_KEY': 'fixture-only'}), \
                patch.object(sys, 'argv', ['review', '--workers', '1']), \
                patch.object(reviewer, 'documents', return_value=items), \
                patch.object(reviewer, 'review', side_effect=review) as model, \
                patch.object(reviewer.time, 'monotonic', side_effect=lambda: clock[0]), \
                patch('signal.signal'), contextlib.redirect_stdout(io.StringIO()):
            reviewer.main()
            self.assertEqual(1, model.call_count)
            with sqlite3.connect(Path(temp) / 'maintenance/campaign.sqlite') as db:
                self.assertEqual([('0', 'complete')], db.execute('SELECT target_id,state FROM reviews').fetchall())
            clock[0] = 0
            reviewer.main()
            self.assertEqual(2, model.call_count)
            with sqlite3.connect(Path(temp) / 'maintenance/campaign.sqlite') as db:
                self.assertEqual([('0', 'complete'), ('1', 'complete')], db.execute('SELECT target_id,state FROM reviews ORDER BY target_id').fetchall())

    def test_missing_key_is_rejected_without_creating_state(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(reviewer, 'ROOT', Path(temp)), \
                patch.dict(os.environ, {}, clear=True), patch.object(sys, 'argv', ['review']):
            with self.assertRaisesRegex(SystemExit, 'JPU_API_KEY is required'):
                reviewer.main()
            self.assertEqual([], list(Path(temp).iterdir()))

    def test_provider_failure_is_reported_to_scheduler(self):
        document = {'kind': 'POST', 'targetId': 'fixture', 'documentHash': 'fixture'}
        with tempfile.TemporaryDirectory() as temp, patch.object(reviewer, 'ROOT', Path(temp)), \
                patch.dict(os.environ, {'JPU_API_KEY': 'fixture-only'}), \
                patch.object(sys, 'argv', ['review', '--limit', '1']), \
                patch.object(reviewer, 'documents', return_value=[document]), \
                patch.object(reviewer, 'review', side_effect=ValueError('Model HTTP 400')), \
                patch('signal.signal'), contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(SystemExit) as error:
                reviewer.main()
            self.assertEqual(1, error.exception.code)
            with sqlite3.connect(Path(temp) / 'maintenance/campaign.sqlite') as db:
                self.assertEqual(('error', 1), db.execute('SELECT state,attempts FROM reviews').fetchone())
