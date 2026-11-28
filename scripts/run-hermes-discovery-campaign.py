#!/usr/bin/env python3
"""One-time OpenAI enrichment; recurring jobs retain their DeepSeek provider."""
import importlib.util
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('runner', ROOT / 'scripts/run-hermes-research.py')
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)
jobs = json.loads(runner.docker('exec','-T','hermes','cat','/opt/data/cron/jobs.json',capture_output=True).stdout)['jobs']
for kind, original in [('resource','daily-student-resources'),('contest','daily-korean-contests')]:
    source = next(j for j in jobs if j.get('name') == original)
    prompt = source['prompt'].replace('Keep exactly 1 best high-confidence item', 'Keep up to 6 distinct high-confidence items')
    prompt = prompt.replace('at most 2 web_extract calls', 'at most 8 web_extract calls').replace('second extract', 'eighth extract')
    prompt = ('This is a bounded initial database enrichment. Complete the task now. '
              'Use web_search to discover candidates, then inspect official source pages. If search is unavailable, use direct official seed pages and follow their article links. '
              'For developer resources also inspect https://spring.io/blog/ and https://nodejs.org/en/blog for officially dated '
              'technical resources useful to CS students. For contests inspect all six official CSAI boards for current opportunities '
              'and follow the original organizer links. Do not claim missing dates or eligibility. '
              + prompt)
    name = f'kora-openai-enrichment-{kind}'
    existing = next((j for j in jobs if j.get('name') == name), None)
    flags = ['--model','gpt-6.2-sol','--provider','custom:openai-budget','--reasoning-effort','medium',
             '--workdir','/contest-data','--repeat','1','--deliver','local','--failure-deliver','local']
    if existing:
        runner.docker('exec','-T','hermes','hermes','cron','edit',existing['id'],'--prompt',prompt,*flags,capture_output=True)
    else:
        runner.docker('exec','-T','hermes','hermes','cron','create','0 0 1 1 *',prompt,'--name',name,*flags,'--paused',capture_output=True)
    jobs = json.loads(runner.docker('exec','-T','hermes','cat','/opt/data/cron/jobs.json',capture_output=True).stdout)['jobs']
    job = next(j for j in jobs if j.get('name') == name)
    print('Starting enrichment:',kind,flush=True)
    with (ROOT/'build'/f'hermes-enrichment-{kind}.log').open('a') as log:
        try:
            runner.docker('exec','-T','hermes','hermes','cron','resume',job['id'],stdout=log,stderr=log)
            result = subprocess.run(runner.COMPOSE+['exec','-T','hermes','hermes','cron','run',job['id']],cwd=ROOT,stdout=log,stderr=log,timeout=1100)
            print('Finished enrichment:',kind,'exit=',result.returncode,flush=True)
        finally:
            runner.docker('exec','-T','hermes','hermes','cron','pause',job['id'],stdout=log,stderr=log)
