#!/usr/bin/env python3
"""Hermes no-agent cron entrypoint: validate new checkpoints, then publish atomically."""
import hashlib
import importlib.util
import json
from pathlib import Path

root = Path('/contest-data')
spec = importlib.util.spec_from_file_location('promoter', Path(__file__).with_name('promote-research-catalog.py'))
promoter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(promoter)
approved = json.loads((root / 'research-sources.json').read_text())
for artifact in sorted((root / 'staging/research').glob('*.json')):
    try:
        data = json.loads(artifact.read_text())
        if not data.get('papers'):
            continue
        previous = root / 'research-validation' / artifact.name
        digest = hashlib.sha256(artifact.read_bytes()).hexdigest()
        if previous.exists():
            old = json.loads(previous.read_text())
            policy = hashlib.sha256(json.dumps(approved[data['labName']], sort_keys=True).encode()).hexdigest()
            if (old.get('artifactSha256') == digest and old.get('policySha256') == policy
                    and not old.get('rejected')):
                continue
        report = promoter.promote(artifact, root / 'research' / artifact.name, approved[data['labName']])
        print(json.dumps({'artifact': artifact.name, 'accepted': report['accepted'],
                          'rejected': len(report['rejected'])}, ensure_ascii=False))
    except Exception as error:
        print(json.dumps({'artifact': artifact.name, 'error': str(error)}, ensure_ascii=False))
