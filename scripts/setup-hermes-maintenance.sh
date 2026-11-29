#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [ -x /snap/bin/docker ]; then compose=(/snap/bin/docker compose); else compose=(docker compose); fi
source scripts/maintenance-mode.sh
"${compose[@]}" exec -T hermes mkdir -p /opt/data/scripts
for script in maintenance_common.py review-hermes-content.py hermes-maintenance-tools.py polish-hermes-content.py; do
    "${compose[@]}" cp "scripts/$script" "hermes:/opt/data/scripts/$script"
done
"${compose[@]}" cp infra/hermes/MAINTENANCE_HARNESS.md hermes:/contest-data/MAINTENANCE_HARNESS.md
"${compose[@]}" cp infra/hermes/KOREAN_STYLE.md hermes:/contest-data/KOREAN_STYLE.md
job_id="$("${compose[@]}" exec -T hermes python -c 'import json;d=json.load(open("/opt/data/cron/jobs.json"));print(next((j["id"] for j in d["jobs"] if j.get("name")=="coala-content-review"),""))')"
if maintenance_worker_enabled; then
    if [ -n "$job_id" ]; then "${compose[@]}" exec -T hermes hermes cron pause "$job_id"; fi
    echo 'Content review is scheduled by maintenance-worker.'
elif [ -n "$job_id" ]; then
    "${compose[@]}" exec -T hermes hermes cron edit "$job_id" --schedule '40 1,7,13,19 * * *' \
        --script review-hermes-content.py --no-agent --deliver local --failure-deliver local --repeat 0
    "${compose[@]}" exec -T hermes hermes cron resume "$job_id"
else
    "${compose[@]}" exec -T hermes hermes cron create '40 1,7,13,19 * * *' \
        'Review public posts and comments, stage grounded proposals and retain execution receipts. Use the recurring DeepSeek provider.' \
        --name coala-content-review --script review-hermes-content.py --no-agent --deliver local --failure-deliver local --timezone Asia/Seoul
fi
