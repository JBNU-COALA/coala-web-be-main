# 코드·실행 설정·데이터 배치

## 구성 원칙

백엔드는 인증, 회원 권한, 작업 요청과 결과의 DB 반영을 관리한다. 각 프로세스의 실행·재시작은 Compose가 관리한다. 백엔드에 Docker 소켓을 연결하지 않는다.

| 구성 요소 | 코드 기준 | 이미지·상태 경계 |
| --- | --- | --- |
| 웹 API | `src/` | Java 백엔드 이미지, 외부 PostgreSQL, Redis, 로컬 업로드 |
| 현재 수집 에이전트 | `infra/hermes/`, `scripts/setup-hermes-*` | Hermes 이미지와 전용 상태 볼륨, upstream 이미지 digest 고정 |
| 파일 수집·OCR | `infra/media/` | media-worker와 media-ocr-local 이미지, 공유 수집 볼륨, 외부 Garage |
| 예약 지식 생성·검수·연구 갱신 | `infra/maintenance/`, `scripts/` | 고정 작업을 실행하는 maintenance-worker 이미지, 별도 예약 상태 볼륨 |
| 신규 자체 에이전트 | 별도 `JBNU-COALA/coala-agent` 레포 | API·큐·native engine·공급자 어댑터, 독립 상태 볼륨, 자료 읽기 전용 |
| 수동 운영 도구 | `scripts/ops/` | 수동 실행, 결과는 `.migration/ops/` 등 비공개 경로 |
| 이전·복원 | `scripts/server-migration.py`, `scripts/migrate-s3.py` | 코드와 비공개 데이터 백업 분리 |

신규 agent는 현재 연구 자료 조회 MVP이며, 기존 서버의 내부 `http://coala-agent:8095`에서 실행 중이다. 실제 연구 자료 179건, JPU 모델 요청, 인증·subject 격리와 재시작 후 작업 보존을 검증했다. 기존 Hermes 수집 기능과 Java API를 자동 대체하지 않는다. `coala-agent/legacy`는 이전 코드 보존본이며 현재 수집·OCR 코드의 수정 기준은 이 백엔드 레포다. 실제 호출 경로를 이전할 때 한 번에 하나씩 수정 기준을 전환한다.

## 현재 서버 디렉터리

| 경로 (`/home/ubuntu/` 기준) | 용도 |
| --- | --- |
| `coala-web-be-main/` | 현재 실행 중인 백엔드 checkout과 비공개 `.env` |
| `coala-server-migration/` | 이관 브랜치 worktree. 이관·정돈 변경의 기준 |
| `coala-agent/` | `migration-sources.json`에 버전을 고정한 독립 레포 |
| `coala-data/uploads/` | 일반 업로드 원본. S3 이전과 별개로 보존 |
| `coala-runtime-ops/` | 현재 컨테이너가 참조하는 JPU/Hermes·외부 S3 설정 |
| `coala-runtime-ops/archive/20261128/` | 과거 로그·검토 JSON·일회성 스크립트·중복 테스트. 원래 경로는 `relocations.json`에 기록 |
| `coala-runtime-ops/im-not-ai/` | 보존한 외부 도구 checkout |
| `coala-migration-backups/` | 비공개 사전 백업, agent 소스 묶음, S3 전환 전 설정과 검증 보고서 |

기존 `coala-harness-check/`의 중복 검증 사본은 위 archive의 `harness-check/`로 이동했다. 운영 컨테이너의 bind mount와 Compose가 사용하는 설정 경로는 유지했다. 프론트 checkout은 이관·정돈 대상에서 제외했다.

## 새 서버에서 사용할 경로

새 서버는 `coala-web-be-main/`과 형제 `coala-agent/`만 소스 checkout으로 둔다. 현재 서버의 개발용 worktree와 과거 임시 스크립트는 실행 경로로 사용하지 않는다.

```dotenv
COMPOSE_FILE=docker-compose.yml:compose.migration.yml:compose.storage-external.yml
HERMES_PRESERVE_STATE=true
```

복원 도구는 uploads와 비공개 설정을 `.migration/` 아래에 복원한다. 외부 PostgreSQL과 Garage를 유지하므로 기존 DB에 덤프를 다시 넣거나 로컬 Garage를 시작하지 않는다. 새 앱 서버 IP 허용, 최종 쓰기 중지 백업, DNS·배포 대상 변경은 실제 서버 전환 단계에서 수행한다.

키, DB 덤프, 회원 데이터, Hermes 기억·대화·SQLite, 작업 검토 JSON, 전체 Compose config 출력은 Git에 넣지 않는다. 사전 백업은 당시 스냅샷이고 이후 변경분을 포함하지 않는다. 자세한 절차는 [서버 이관 문서](SERVER_MIGRATION.md)를 따른다.
