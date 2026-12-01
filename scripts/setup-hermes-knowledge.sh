#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [ -x /snap/bin/docker ]; then compose=(/snap/bin/docker compose); else compose=(docker compose); fi
source scripts/maintenance-mode.sh
"${compose[@]}" exec -T hermes mkdir -p /opt/data/scripts
"${compose[@]}" cp scripts/maintenance_common.py hermes:/opt/data/scripts/maintenance_common.py
"${compose[@]}" cp scripts/build-hermes-knowledge.py hermes:/opt/data/scripts/build-hermes-knowledge.py
"${compose[@]}" cp scripts/build-department-notice-inventory.py hermes:/opt/data/scripts/build-department-notice-inventory.py
"${compose[@]}" cp scripts/refresh-hermes-notice-inventory.py hermes:/opt/data/scripts/refresh-hermes-notice-inventory.py
"${compose[@]}" cp infra/hermes/RESEARCH_HARNESS.md hermes:/contest-data/AGENTS.md
"${compose[@]}" exec -T hermes chown 1000:1000 /opt/data/scripts/build-hermes-knowledge.py
job_id="$("${compose[@]}" exec -T hermes python -c 'import json;d=json.load(open("/opt/data/cron/jobs.json"));print(next((j["id"] for j in d["jobs"] if j.get("name")=="coala-knowledge-build"),""))')"
if maintenance_worker_enabled; then
    if [ -n "$job_id" ]; then "${compose[@]}" exec -T hermes hermes cron pause "$job_id"; fi
    echo 'Knowledge generation is scheduled by maintenance-worker.'
elif [ -n "$job_id" ]; then
    "${compose[@]}" exec -T hermes hermes cron edit "$job_id" --schedule '7,22,37,52 * * * *' \
        --script build-hermes-knowledge.py --no-agent --deliver local --failure-deliver local --repeat 0
    "${compose[@]}" exec -T hermes hermes cron resume "$job_id"
else
    "${compose[@]}" exec -T hermes hermes cron create '7,22,37,52 * * * *' \
        'Build grounded retrieval records from official archived evidence using the recurring JPU provider.' \
        --name coala-knowledge-build --script build-hermes-knowledge.py --no-agent \
        --deliver local --failure-deliver local --timezone Asia/Seoul
fi
inventory_job="$("${compose[@]}" exec -T hermes python -c 'import json;d=json.load(open("/opt/data/cron/jobs.json"));print(next((j["id"] for j in d["jobs"] if j.get("name")=="coala-notice-inventory"),""))')"
if [ -n "$inventory_job" ]; then
    "${compose[@]}" exec -T hermes hermes cron edit "$inventory_job" --schedule '20 6,12,17 * * *' \
        --script refresh-hermes-notice-inventory.py --no-agent --deliver local --failure-deliver local --repeat 0
    "${compose[@]}" exec -T hermes hermes cron resume "$inventory_job"
else
    "${compose[@]}" exec -T hermes hermes cron create '20 6,12,17 * * *' \
        'Refresh verified recent notice metadata before media archival and OCR.' --name coala-notice-inventory \
        --script refresh-hermes-notice-inventory.py --no-agent --deliver local --failure-deliver local --timezone Asia/Seoul
fi
