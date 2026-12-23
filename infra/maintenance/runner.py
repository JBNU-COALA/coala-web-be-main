"""Run fixed COALA maintenance jobs outside the Hermes agent subprocess boundary."""
import argparse
from datetime import datetime, timedelta
import fcntl
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
from zoneinfo import ZoneInfo

ZONE = ZoneInfo('Asia/Seoul')
# Three catalogue slots a day: research-1..7 at 03:00, 8..14 at 04:00, 15..21 at 05:00.
RESEARCH_SLOTS = 21
JOBS = ('knowledge', 'review', *(f'research-{i}' for i in range(1, RESEARCH_SLOTS + 1)))


def research_index(job):
    return int(job.removeprefix('research-'))


def next_due(job, stamp):
    when = datetime.fromtimestamp(stamp, ZONE).replace(second=0, microsecond=0) + timedelta(minutes=1)
    for _ in range(8 * 24 * 60):
        match = (job == 'knowledge' and when.minute % 15 == 7 or
                 job == 'review' and when.minute == 40 and when.hour % 6 == 1 or
                 job in JOBS and job.startswith('research-')
                 and when.weekday() == (research_index(job) - 1) % 7
                 and when.hour == 3 + (research_index(job) - 1) // 7 and when.minute == 0)
        if match:
            return when.timestamp()
        when += timedelta(minutes=1)
    raise ValueError('Unknown maintenance job')


def command(job, knowledge_limit=12):
    if job == 'knowledge':
        return [sys.executable, '/app/build-hermes-knowledge.py', '--limit', str(knowledge_limit)]
    if job == 'review':
        return [sys.executable, '/app/review-hermes-content.py', '--limit', '96', '--workers', '2']
    if job in JOBS:
        return [sys.executable, '/app/research_library.py', str(research_index(job))]
    raise ValueError('Unknown maintenance job')


def save(path, state):
    state['heartbeat'] = time.time()
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(state, indent=2))
    tmp.chmod(0o600)
    tmp.replace(path)


def recover(state, now):
    jobs = state.setdefault('jobs', {})
    for job in JOBS:
        record = jobs.setdefault(job, {'next_due': next_due(job, now), 'status': 'scheduled'})
        if record.get('status') == 'running':
            record['status'] = 'interrupted'
            # A crash may follow publication; leave the next scheduled time intact.
        if not isinstance(record.get('next_due'), (int, float)):
            raise ValueError('Invalid persisted schedule')
    return state


def execute(job, state, path, stop, knowledge_limit=12, timeout=None):
    # Reviews stop accepting work at ten minutes and need time to persist the
    # final in-flight source/model calls. Keep a separate hard safety limit.
    if timeout is None:
        timeout = 1800 if job == 'review' else 900
    record = state['jobs'][job]
    for key in ('finished', 'exit_code', 'output'):
        record.pop(key, None)
    record.update(status='running', started=time.time(), next_due=next_due(job, time.time()))
    save(path, state)
    process = subprocess.Popen(command(job, knowledge_limit), stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, text=True, start_new_session=True)
    begun = time.monotonic()
    interrupted = False
    while True:
        try:
            output, _ = process.communicate(timeout=5)
            break
        except subprocess.TimeoutExpired:
            save(path, state)
            if stop() or time.monotonic() - begun > timeout:
                interrupted = True
                os.killpg(process.pid, signal.SIGTERM)
                try:
                    output, _ = process.communicate(timeout=10)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGKILL)
                    output, _ = process.communicate()
                break
    record.update(status='interrupted' if interrupted else ('ok' if process.returncode == 0 else 'failed'),
                  finished=time.time(), exit_code=process.returncode, output=output[-16000:])
    save(path, state)
    print(json.dumps({'job': job, 'status': record['status'], 'exit_code': process.returncode}), flush=True)
    return record['status'] == 'ok'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--once', choices=JOBS)
    parser.add_argument('--knowledge-limit', type=int, default=12)
    args = parser.parse_args()
    if not os.environ.get('JPU_API_KEY'):
        raise SystemExit('JPU_API_KEY is required')
    if not 1 <= args.knowledge_limit <= 48:
        raise SystemExit('Knowledge limit must be between 1 and 48')
    directory = Path(os.environ.get('COALA_MAINTENANCE_STATE', '/state'))
    directory.mkdir(parents=True, exist_ok=True)
    with (directory / 'worker.lock').open('a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit('Maintenance worker already running') from None
        path = directory / 'status.json'
        state = recover(json.loads(path.read_text()) if path.exists() else {}, time.time())
        stopping = [False]
        def stop(*_):
            stopping[0] = True
        signal.signal(signal.SIGTERM, stop)
        signal.signal(signal.SIGINT, stop)
        save(path, state)
        if args.once:
            raise SystemExit(0 if execute(args.once, state, path, lambda: stopping[0], args.knowledge_limit) else 1)
        while not stopping[0]:
            for job in JOBS:
                if stopping[0]:
                    break
                if state['jobs'][job]['next_due'] <= time.time():
                    execute(job, state, path, lambda: stopping[0], args.knowledge_limit)
            save(path, state)
            time.sleep(5)


if __name__ == '__main__':
    main()
