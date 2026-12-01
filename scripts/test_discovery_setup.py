"""Exercise recurring setup against a persistent fake scheduler, never a live daemon."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class DiscoverySetupTests(unittest.TestCase):
    def test_department_extraction_batches_fit_below_the_compression_window(self):
        source = Path(__file__).with_name('setup-hermes-contest-cron.sh').read_text()
        prompt = source.split('department_notice_prompt=', 1)[1].split('PROMPT\n)', 1)[0]
        self.assertIn('3 parallel web_extract calls with 2 URLs each and char_limit 2000', prompt)
        self.assertIn('at most 8 additional extract calls with char_limit 4000', prompt)

    def test_rerun_reuses_daily_jobs_without_resuming_disabled_backfills(self):
        source = Path(__file__).with_name('setup-hermes-contest-cron.sh').read_text()
        functions = source[source.index('find_job_id() {'):source.index('contest_prompt=')]
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            state = root / 'jobs.json'
            state.write_text(json.dumps([
                {'id': 'a1', 'name': 'daily-korean-contests', 'enabled': False},
                {'id': 'a2', 'name': 'department-three-month-backfill', 'enabled': False},
            ]))
            fake = root / 'fake.py'
            fake.write_text('''import json, os, sys
from pathlib import Path
state=Path(os.environ['FIXTURE_STATE']); jobs=json.loads(state.read_text())
args=sys.argv[1:]; action=args[args.index('cron')+1]
if action=='list':
    for job in jobs: print(job['id']+' [active]\\n  Name: '+job['name'])
elif action=='create':
    jobs.append({'id':format(len(jobs)+1,'x'),'name':args[args.index('--name')+1],'enabled':True,'flags':args})
else:
    job=next(j for j in jobs if j['id']==args[args.index('cron')+2])
    if action=='resume': job['enabled']=True
    elif action=='edit': job['flags']=args
    else: raise ValueError('Unexpected scheduler action')
state.write_text(json.dumps(jobs))
''')
            script = '''set -euo pipefail
compose=("$1" "$2")
''' + functions + '''
for run in 1 2; do
    cron_list="$("${compose[@]}" exec -T hermes hermes cron list)"
    ensure_job daily-korean-contests '0 8 * * *' fixture
    ensure_job daily-jbnu-lab-updates '30 12 * * *' fixture
    ensure_job daily-student-resources '0 18 * * *' fixture
    ensure_job daily-jbnu-department-notices '0 7 * * *' fixture
done
'''
            result = subprocess.run(['bash', '-c', script, 'fixture', sys.executable, str(fake)],
                                    env={**os.environ, 'FIXTURE_STATE': str(state),
                                         'HERMES_DISCOVERY_MODEL': 'auto'}, capture_output=True, text=True)
            self.assertEqual(0, result.returncode, result.stderr)
            jobs = json.loads(state.read_text())
            self.assertEqual(5, len(jobs))
            self.assertFalse(next(j for j in jobs if j['id'] == 'a2')['enabled'])
            for job in [j for j in jobs if j['id'] != 'a2']:
                self.assertTrue(job['enabled'])
                flags = job['flags']
                for key, value in [('--model', 'auto'), ('--provider', 'custom:jpushare'),
                                   ('--timezone', 'Asia/Seoul'), ('--repeat', '0'),
                                   ('--catch-up', 'on'), ('--grace-minutes', '180')]:
                    self.assertEqual(value, flags[flags.index(key)+1])
