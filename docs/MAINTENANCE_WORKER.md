# 예약 유지보수 worker

`maintenance-worker`는 이미지에 포함한 고정 Python 작업만 실행한다. Hermes는 도구/cron 하위 프로세스에 공급자 키를 전달하지 않으므로 키가 필요한 작업들을 별도 컨테이너로 분리했다. Hermes의 키 필터는 유지한다.

| 작업 | 한국 시간 예약 | 실행 범위 |
| --- | --- | --- |
| knowledge | 매시 07·22·37·52분 | 4건씩 최대 12건, 원문 인용 검증 |
| review | 01:40·07:40·13:40·19:40 | 최대 96건, 검토 결과/제안 저장 |
| research-1~6 | 월~토 03:00, 하루 한 연구실 | 공식 페이지 최대 4개, 기존 연구 검증기 적용 |

백엔드가 결과 파일을 읽어 DB에 반영하는 경계를 유지한다. worker에는 DB 자격증명이나 S3 키를 전달하지 않는다. 리뷰 생성 자체는 댓글 게시/게시글 수정 승인이 아니다.

## 구성

기존 `.env`의 Compose 파일 목록과 profile에 유지보수 구성을 추가한다. `JPU_API_KEY`는 기존 비공개 환경 설정을 사용한다. 기존 agent 등을 누락하지 않는다.

```dotenv
COMPOSE_FILE=docker-compose.yml:compose.migration.yml:compose.storage-external.yml:../coala-agent/deploy/compose.backend.yml:compose.maintenance.yml
COMPOSE_PROFILES=agent,maintenance
COALA_AGENT_SOURCE=../coala-agent
COALA_MAINTENANCE_SOURCE=.
HERMES_PRESERVE_STATE=true
```

기존 Hermes 작업 `coala-knowledge-build`, `coala-content-review`, `kora-research-catalog-1`~`6`을 `hermes cron pause <id>`로 중지한 다음 worker를 시작한다. 기존 작업과 이력은 삭제하지 않는다. setup 스크립트도 maintenance profile을 감지하면 중복 작업을 활성화하지 않는다. 복원할 Hermes 상태 백업에 이 중지 상태가 포함되어야 한다. 공지 수집, inventory와 research publisher는 Hermes에 남는다.

```bash
docker compose build maintenance-worker
docker compose up -d --no-deps --no-build maintenance-worker
docker compose logs --tail 30 maintenance-worker
docker compose exec -T maintenance-worker python -c \
  'import json; print(json.dumps(json.load(open("/state/status.json")), indent=2))'
```

상태 파일은 작업 시작/종료, exit code, 마지막 출력과 다음 예약을 기록한다. heartbeat health는 프로세스 생존 여부다. 작업 성공과 구분한다. 지식 작업의 `validated`는 실제 채택 건수다. 모델 요청 성공만으로 근거 검증 통과를 뜻하지 않는다. 공급자 실패는 nonzero로 종료하며 원문 근거 검증의 기존 최대 3회 제한은 유지한다.

상태는 `maintenance-state`, 결과는 `contest-data` 볼륨에 저장한다. 읽기 전용 루트, UID 1000, 메모리 192MB, CPU 0.5를 사용하며 호스트 포트는 없다. 현재 Snap Docker만 `COALA_NO_NEW_PRIVILEGES=false`를 사용한다. 새 서버 기본값은 true다.

단일 인스턴스만 허용하며 볼륨 파일 잠금이 중복 실행을 막는다. 실행 전에 다음 예약을 저장한다. 재시작 시 미완료 작업은 `interrupted`가 되고 예약 시간이 지난 작업은 한 번 실행한 뒤 다음 시각으로 넘어간다. 900초 제한/종료 신호 시 하위 프로세스 그룹을 종료한다. 이미 보낸 외부 모델 요청의 과금까지 취소하지는 않는다.

수동 단건 검증은 이 worker만 정지한 뒤 실행한다.

```bash
docker compose stop maintenance-worker
docker compose run --rm --no-deps maintenance-worker \
  python /app/runner.py --once knowledge --knowledge-limit 4
docker compose up -d --no-deps --no-build maintenance-worker
```

현재 서버는 이관 worktree의 overlay와 소스를 참조한다. main 병합 및 경로 전환 전에는 `coala-server-migration`을 제거하면 안 된다. 복원 도구는 새 서버의 소스 경로를 `.`으로 바꾸고 `maintenance-state`를 필수 백업·복원 목록에 포함한다. 최종 백업 시 이 worker도 정지한다.
