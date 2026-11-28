#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [ -x /snap/bin/docker ]; then compose=(/snap/bin/docker compose); else compose=(docker compose); fi
source scripts/maintenance-mode.sh
"${compose[@]}" exec -T hermes mkdir -p /opt/data/scripts /contest-data/staging/research
"${compose[@]}" cp infra/hermes/RESEARCH_HARNESS.md hermes:/contest-data/AGENTS.md
"${compose[@]}" cp infra/hermes/research-sources.json hermes:/contest-data/research-sources.json
"${compose[@]}" cp infra/hermes/agent-references.json hermes:/contest-data/agent-references.json
"${compose[@]}" cp scripts/promote-hermes-research.py hermes:/opt/data/scripts/promote-hermes-research.py
"${compose[@]}" cp scripts/research_library.py hermes:/opt/data/scripts/research_library.py
"${compose[@]}" cp scripts/promote-research-catalog.py hermes:/opt/data/scripts/promote-research-catalog.py
"${compose[@]}" exec -T hermes chown -R 1000:1000 /opt/data/scripts /contest-data/staging
job_id="$("${compose[@]}" exec -T hermes python -c 'import json;d=json.load(open("/opt/data/cron/jobs.json"));print(next((j["id"] for j in d["jobs"] if j.get("name")=="coala-research-publish"),""))')"
if [ -n "$job_id" ]; then
    "${compose[@]}" exec -T hermes hermes cron edit "$job_id" --schedule '*/15 * * * *' \
        --script promote-hermes-research.py --no-agent --deliver local --failure-deliver local --repeat 0
    "${compose[@]}" exec -T hermes hermes cron resume "$job_id"
else
    "${compose[@]}" exec -T hermes hermes cron create '*/15 * * * *' \
        'Validate new research checkpoints and promote verified papers only.' \
        --name coala-research-publish --script promote-hermes-research.py --no-agent \
        --deliver local --failure-deliver local --timezone Asia/Seoul
fi
if maintenance_worker_enabled; then
    "${compose[@]}" exec -T hermes python - <<'PYTHON'
import json, subprocess
jobs=json.load(open('/opt/data/cron/jobs.json'))['jobs']
for job in jobs:
    if job.get('name','').startswith('kora-research-catalog-'):
        subprocess.run(['hermes','cron','pause',job['id']],check=True,stdout=subprocess.DEVNULL)
print('Research refresh is scheduled by maintenance-worker.')
PYTHON
    exit 0
fi
python3 scripts/run-hermes-research.py --setup-only \
    --provider "${HERMES_DISCOVERY_PROVIDER:-custom:jpushare}" \
    --model "${HERMES_DISCOVERY_MODEL:-deepseek-v4-flash}" \
    --reasoning "${HERMES_DISCOVERY_REASONING:-none}"

# The JPU gateway supports bounded JSON calls; avoid provider-specific agent tool payloads.
"${compose[@]}" exec -T hermes python - <<'PYTHON'
import json, pathlib, subprocess
jobs=json.load(open('/opt/data/cron/jobs.json'))['jobs']
for index in range(1,7):
    script=f'refresh-research-lab-{index}.py'
    path=pathlib.Path('/opt/data/scripts')/script
    path.write_text(f'from research_library import main\nmain({index})\n')
    path.chmod(0o644)
    job=next(j for j in jobs if j.get('name')==f'kora-research-catalog-{index}')
    subprocess.run(['hermes','cron','edit',job['id'],'--script',script,'--no-agent'],check=True,stdout=subprocess.DEVNULL)
PYTHON
