"""Render a manual database maintenance Job for GitOps; no server SSH is needed."""
import json
import os
from pathlib import Path

name = 'coala-seed-audit-' + os.environ['GITHUB_RUN_ID'] + '-' + os.environ['GITHUB_RUN_ATTEMPT']
apply = os.environ.get('DELETE_SEEDS', 'false')
if apply not in ('true', 'false'):
    raise SystemExit('Invalid delete_accounts value')
metadata = {'name': name, 'namespace': 'coala'}
config = {'apiVersion': 'v1', 'kind': 'ConfigMap', 'metadata': metadata,
          'data': {'audit.sql': Path('scripts/sql/delete-known-seed-accounts.sql').read_text()}}
env = [{'name': key, 'valueFrom': {'secretKeyRef': {'name': 'coala-backend-secret', 'key': source}}}
       for key, source in [('DB_URL', 'DB_URL'), ('PGUSER', 'DB_USERNAME'), ('PGPASSWORD', 'DB_PASSWORD')]]
env += [{'name': key, 'value': value} for key, value in [('PGHOST', 'coala-postgres-rw'),
        ('PGPORT', '5432'), ('PGSSLMODE', 'require'), ('DELETE_SEEDS', apply)]]
job = {'apiVersion': 'batch/v1', 'kind': 'Job', 'metadata': metadata, 'spec': {
    'backoffLimit': 0, 'activeDeadlineSeconds': 180,
    'template': {'metadata': {'labels': {'app.kubernetes.io/name': 'coala-seed-audit'}}, 'spec': {
        'automountServiceAccountToken': False, 'restartPolicy': 'Never',
        'containers': [{'name': 'audit',
            'image': 'postgres:16.15-bookworm@sha256:5264710be20f409750ac6dc4e5706dcef929c87e241605463f0f9aefa932a8d9',
            'command': ['bash', '-ec', 'url="${DB_URL%%\\?*}"; export PGDATABASE="${url##*/}"; exec psql -v ON_ERROR_STOP=1 -v apply="$DELETE_SEEDS" -f /sql/audit.sql'],
            'env': env, 'resources': {'requests': {'cpu': '25m', 'memory': '32Mi'}, 'limits': {'memory': '128Mi'}},
            'volumeMounts': [{'name': 'sql', 'mountPath': '/sql', 'readOnly': True}]}],
        'volumes': [{'name': 'sql', 'configMap': {'name': name}}]}}}}
destination = Path('manifests/apps/maintenance')
destination.mkdir(parents=True, exist_ok=True)
(destination / 'job.json').write_text(json.dumps({'apiVersion': 'v1', 'kind': 'List', 'items': [config, job]}, indent=2) + '\n')
(destination / 'kustomization.yaml').write_text('apiVersion: kustomize.config.k8s.io/v1beta1\nkind: Kustomization\nnamespace: coala\nresources:\n  - job.json\n')
print('Prepared ' + name + (' (delete enabled)' if apply == 'true' else ' (rollback-only rehearsal)'))
