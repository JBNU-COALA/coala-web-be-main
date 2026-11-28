# COALA 서버 이관

`coala-web-fe`와 `coala-web-fe-research`는 이관 대상에서 제외한다.
백엔드, Hermes, 수집 파이프라인, Redis, Garage 파일 저장소와 운영 자료를 보존한다.
GitHub에는 실행 코드와 재현 가능한 설정만 올린다. 비밀키·실제 회원 데이터·에이전트
대화/기억은 아래 비공개 백업 디렉터리로 별도 전달한다. private 레포에도 백업을 커밋하지 않는다.

## 포함 항목

| 항목 | 전달 방식 |
| --- | --- |
| 백엔드 소스, DB migration, Hermes 도구·프롬프트·수집 소스 | 이 Git 레포 및 `source.tar.gz`, `source.bundle` |
| 독립 COALA agent 소스·Dockerfile·백엔드 배치 overlay | 별도 `coala-agent` 레포 및 `agent-source.tar.gz`, `agent-source.bundle` |
| 현재 JPU 전용 설정, 유료 OpenAI 캠페인 비활성 상태 | `compose.migration.yml`, `infra/migration/hermes-jpu.yaml` |
| Hermes 기억·SOUL·스킬·플러그인·대화·SQLite·cron 작업/출력 | `coala-web-be-main_hermes-data.tar.gz` 전체 |
| 수집 원문·연구·공지·미디어 작업 상태 | `coala-web-be-main_contest-data.tar.gz` 전체 |
| S3 객체와 Garage 메타데이터/노드 식별자 | `coala-web-be-main_object-data.tar.gz`와 `garage.toml` |
| Redis, 예산 사용 이력 | `redis-data`, `hermes-budget` 볼륨 백업 |
| 업로드 파일 | `uploads.tar.gz` |
| 현재 외부 PostgreSQL 전체 앱 DB | `postgres.dump` (custom format, 소유자/권한 제외) |
| `.env`, Garage RPC/S3 비밀키 | `backend.env`, `garage.toml` (권한 600, Git 제외) |
| 운영 스크립트·작업 기록·과거 백업 | `supplementary.tar.gz`의 `coala-runtime-ops`, `coala-harness-check`, `backup` |
| nginx/lighttpd/systemd/cron 설정과 `/var/www` | `supplementary.tar.gz`, 수동 검토용 |
| 이전/익명 Docker 볼륨 | `--all-volumes`로 보존, 자동 복원하지 않음 |
| 호스트 로컬 PostgreSQL | `--host-postgres`로 `host-postgres.sql` 별도 보존 |

홈의 SSH/GitHub 로그인 자격증명, Codex/Claude 전체 계정 데이터, 캐시, OS 패키지는 복제하지 않는다.
현재 Hermes는 홈 폴더가 아닌 Docker `hermes-data` 볼륨을 사용한다.
프론트 관련 작업 기록이 운영 폴더에 들어 있을 수 있지만 프론트 프로젝트 자체는 포함하지 않는다.
GitHub Actions Secrets/Deploy keys, DNS, 외부 DB 방화벽은 서버 파일 백업에 포함되지 않는다.

## 현재 저장소와 준비 상태 (2026-11-28)

현재 S3 서버는 **Garage v2.6.0**이며 DB 서버가 아니라 백엔드 호스트의 `coala-object-storage` 컨테이너다. 내부 주소는 `http://object-storage:3900`, bucket은 `coala-collected`, 파일/메타데이터는 `coala-web-be-main_object-data` 볼륨이다. PostgreSQL 앱 DB는 별도 외부 서버에 있다. 백엔드 Java 코드는 MinIO **클라이언트 SDK**를 사용해 Garage에 접근하며 MinIO 서버를 띄운 구성은 아니다. 수집 worker는 boto3로 같은 S3 endpoint에 저장한다. 기본 파일 업로드의 `uploads` 디렉터리는 S3와 별도로 백업한다.

이관 시 Garage의 볼륨·설정·키를 함께 복원한다. 저장소를 별도 호스트로 옮길 때 백엔드와 worker는 공통 `APP_S3_ENDPOINT`/`APP_S3_REGION` 설정을 사용한다. 외부 호스트의 S3 기동·주소·방화벽 구성은 별도로 필요하며 이 Compose의 기본값은 기존 내부 서비스다.

현재 워크로드에는 Garage를 유지한다. 기본 S3 파일 입출력은 지원하지만 객체 버전 관리는 지원하지 않으므로 이전 버전 보존은 별도 백업으로 처리해야 한다([공식 호환성](https://garagehq.deuxfleurs.fr/documentation/reference-manual/s3-compatibility/)). MinIO Community 레포는 2026-04-25 archive됐으며 유지보수 종료가 명시돼 있다([공식 레포](https://github.com/minio/minio)). AIStor는 별도 제품이다. 현재 단일 Garage 노드와 같은 호스트의 백업만으로는 호스트 장애에 대비할 수 없으므로 이관 백업은 다른 호스트에도 전달해야 한다.

### 이미 생성된 외부 Garage bucket으로 객체 복사

대상 서버에서 새 bucket과 키를 만든 경우에는 원본 Garage의 내부 볼륨/노드 식별자를 그 서버에 덮어쓰지 않는다. `scripts/migrate-s3.py`로 S3 API를 통해 객체를 복사한다. 이 작업은 PostgreSQL이나 Hermes 상태를 변경하지 않는다.

자격증명은 각각 `APP_S3_ENDPOINT`, `APP_S3_REGION`, `APP_S3_BUCKET`, `APP_S3_ACCESS_KEY`, `APP_S3_SECRET_KEY`가 들어 있는 권한 600 파일로 전달한다. 원본 endpoint가 Docker 내부 DNS라면 호스트에서 접근 가능한 컨테이너 IP를 원본 설정에 사용하거나 `--source-endpoint`로 지정한다. 이 IP는 컨테이너 재생성 시 다시 확인한다. 대상 검증 전에는 운영 `.env`를 변경하지 않는다.

```bash
python3 -m venv .migration/s3-venv
.migration/s3-venv/bin/pip install 'boto3==1.42.0'
.migration/s3-venv/bin/python scripts/migrate-s3.py probe \
  --source-env .migration/s3-source.env --target-env /안전한경로/target.env
# 최종 복사 전 원본과 대상의 쓰기를 중지한다. 원본 Garage는 읽기를 위해 실행한다.
.migration/s3-venv/bin/python scripts/migrate-s3.py copy \
  --source-env .migration/s3-source.env --target-env /안전한경로/target.env \
  --report .migration/s3-copy-report.json
.migration/s3-venv/bin/python scripts/migrate-s3.py verify \
  --source-env .migration/s3-source.env --target-env /안전한경로/target.env \
  --report .migration/s3-verify-report.json
```

도구는 대상의 추가 객체나 같은 key의 다른 내용을 발견하면 덮어쓰거나 삭제하지 않고 중단한다. 대상에 없는 key는 conditional PUT(`If-None-Match: *`)으로 생성한다. 대상 서버의 conditional PUT 지원을 확인해야 하며, 이 조건을 제거해 재시도하지 않는다. 각 객체의 실제 GET 내용과 길이를 SHA-256으로 비교하고 시작/종료 시 inventory 변경도 확인한다. ETag는 변경 감지용으로만 쓰며 SHA-256 대용으로 사용하지 않는다. 실패 후 재실행하면 이미 같은 내용인 객체는 검증만 하고 다시 업로드하지 않는다. 임시 디스크 사용량은 한 객체 크기이며 버킷 전체를 로컬에 추가 저장하지 않는다.

성공 보고서가 나온 후에만 백엔드와 media-worker의 S3 환경변수를 함께 전환하고 실제 다운로드를 확인한다. 원본 bucket/볼륨은 롤백용으로 남긴다. 원본 서비스의 자동 배포 설정도 외부 endpoint를 유지하는지 확인한다. 버킷 정책·IAM·lifecycle 등 관리 설정은 이 객체 복사 도구의 대상이 아니다.

완료된 준비: 기존 사전 백업 37개 파일 checksum 검증, 백엔드 이관 스크립트/복원 리허설, 신규 agent 이미지/실제 모델 smoke, 두 레포 버전 고정 및 통합 Compose 설정 검증. 기존 사전 백업은 agent 분리 전 생성된 format 1이며 `agent-source-20261128`의 별도 소스 묶음을 함께 보존했다. 새 백업은 format 2로 두 레포 소스를 함께 보존한다. 신규 `agent-state` 볼륨이 존재하거나 통합 서비스가 설정돼 있으면 필수 백업/복원 목록에 포함한다.

아직 남은 전환 작업: 새 서버 정보/네트워크 확정, 쓰기를 멈춘 최종 백업, 새 DB·볼륨 복원 및 실제 다운로드/AI 검증, DNS와 배포 Secrets 변경. 신규 native agent의 Java API 연결·회원 subject 매핑은 별도 구현 단계이며 기존 Hermes를 사용하는 현재 운영 기능을 자동 대체하지 않는다. 현재 사전 백업으로 곧바로 최종 전환을 완료했다고 판단하지 않는다.

## 사전 백업 (현재 서비스 유지)

필수 도구: Python 3, Git, Docker, Docker Compose(JSON config 지원), PostgreSQL 16 클라이언트.
백업 디렉터리는 레포 밖의 디스크를 권장한다. 전체 원본은 약 3GB이며 여유 공간을 확인한다.

먼저 `migration-sources.json`의 커밋으로 `coala-agent`를 checkout한다. 기본 경로는 백엔드와 형제 디렉터리인 `/home/ubuntu/coala-agent`다. 다른 경로는 `--agent-source`로 지정한다. 커밋 불일치나 미커밋 소스가 있으면 실제 데이터 백업 전에 실패한다. `.env`·비공개 상태처럼 Git에서 제외한 파일은 소스 묶음에 들어가지 않는다.

```bash
git clone https://github.com/JBNU-COALA/coala-agent.git /home/ubuntu/coala-agent
git -C /home/ubuntu/coala-agent checkout 8b12197b17fc548784e5f418ee6a9f2645e786a8
```

```bash
python3 scripts/server-migration.py backup \
  --source /home/ubuntu/coala-web-be-main \
  --bundle /home/ubuntu/coala-migration-backups/preflight-YYYYMMDD \
  --mode online --all-volumes --host-postgres
python3 scripts/server-migration.py verify \
  --bundle /home/ubuntu/coala-migration-backups/preflight-YYYYMMDD
```

`online`은 리허설/보존용이다. 실행 중인 SQLite/WAL, Garage, Redis, 업로드 파일과
DB가 서로 다른 시점일 수 있으므로 최종 운영 복원에는 쓰지 않는다. `COMPLETE`는
파일 생성과 checksum 기록이 끝났다는 뜻이며 시점 일관성을 보장하지 않는다.
DB dump 자체는 PostgreSQL의 일관된 스냅샷이다.

## 최종 백업과 전환

1. 새 서버의 Docker, Compose, Java 21, Python 3, PostgreSQL 클라이언트와 디스크를 준비한다.
2. 기존 서비스의 외부 쓰기 요청과 배포 Actions를 중지한다. 외부 DB를 쓰는 다른 서버도
   있다면 그 쓰기를 중지한다. 아래 명령은 서비스 중단을 일으키므로 전환 시간에 실행한다.
3. 기존 서버에서 모든 기본/연구 서비스의 쓰기를 정지하고 최종 백업한다.

```bash
cd /home/ubuntu/coala-web-be-main
# 이 서버는 /snap/bin/docker compose를 사용한다.
/snap/bin/docker compose --profile research stop
python3 /home/ubuntu/coala-server-migration/scripts/server-migration.py backup \
  --source "$PWD" --bundle /외장디스크/coala-final \
  --mode stopped --all-volumes --host-postgres
python3 /home/ubuntu/coala-server-migration/scripts/server-migration.py verify \
  --bundle /외장디스크/coala-final
```

`stopped`는 선택된 볼륨을 사용하는 실행 중 컨테이너가 있으면 실패한다. 도구가 서비스를
자동 중지하거나 재시작하지 않는다. 외부 DB의 다른 writer는 운영자가 별도로 확인한다.
standalone `coala-agent`도 운영 중이라면 해당 프로젝트를 별도로 정지해야 한다. 통합 profile을 사용하는 경우 복원된 `.env`의 `COMPOSE_FILE`/`COMPOSE_PROFILES`가 agent overlay를 포함하는지도 확인한다.
백업 실패 시 구서버에서 `/snap/bin/docker compose up -d`로 기존 기본 서비스를 복구한다.
최종 백업 후 구서버를 다시 쓰기 가능하게 만들었다면 전환 전에 백업을 다시 생성한다.

디렉터리 전체를 SSH/SCP/rsync로 새 서버에 전달하고 디렉터리 700/파일 600 권한을 유지한다.
백업은 암호화되지 않은 비공개 파일이므로 공개 링크나 GitHub Release로 전달하지 않는다.

## 새 서버 복원

현재 배포 workflow의 경로와 맞추려면 `/home/ubuntu/coala-web-be-main`으로 clone한다.
운영 기존 Docker와 볼륨 이름이 충돌하지 않는 **새 Docker 호스트**에서 실행한다.

```bash
git clone --branch codex/server-migration-20261128 \
  https://github.com/JBNU-COALA/coala-web-be-main.git /home/ubuntu/coala-web-be-main
cd /home/ubuntu/coala-web-be-main
python3 scripts/server-migration.py verify --bundle /안전한경로/coala-final
python3 scripts/server-migration.py restore --bundle /안전한경로/coala-final --target "$PWD"
docker network create --driver bridge --opt com.docker.network.driver.mtu=1450 coala-local-mtu1450
```

복원은 핵심 5개 볼륨과 manifest에 추가된 agent 상태, 업로드와 설정을 복구하며 컨테이너를 시작하지 않는다. 기존 볼륨,
`.migration`, `.env`가 있으면 덮어쓰지 않고 중단한다. 재시도 시 부분 복원 내용을 검토해야 한다.
기타/과거 볼륨은 manifest를 보고 필요한 것만 별도로 복원한다. 호스트 설정은 새 OS에
통째로 덮어쓰지 않고 검토한다. `host-postgres.sql`은 앱 DB dump와 다른 보존 자료다.

format 2 백업의 agent 소스는 GitHub 없이도 복원할 수 있다. 아래 clone은 백업에 고정된 커밋을 복원하며 기존 디렉터리를 덮어쓰지 않는다.

```bash
git clone /안전한경로/coala-final/agent-source.bundle /home/ubuntu/coala-agent
git -C /home/ubuntu/coala-agent remote set-url origin https://github.com/JBNU-COALA/coala-agent.git
```

신규 native agent도 배치하려면 해당 레포의 `docs/migration.md`에 따라 `deploy/compose.backend.yml`을 기존 Compose 뒤에 병합한다. 공유 자료는 읽기 전용, 작업 상태는 별도 볼륨이며 호스트 포트는 공개하지 않는다. `agent` profile은 선택 사항이다.

`.env`의 `DB_URL`은 원본 외부 DB 주소가 유지되어 있으므로 **서비스 시작 전에 새 DB로 변경한다.**
메일/JPU/JWT/S3 비밀키는 유지한다. Garage 설정/노드 데이터는 함께 복원하고
`setup-local-object-storage.py`로 키를 새로 생성하지 않는다.

### DB도 새 서버 Docker로 옮기는 경우

`.env`에서 다음 두 줄을 수정한다. 이 외의 복원된 비밀값은 그대로 유지한다.

```dotenv
DB_URL=jdbc:postgresql://database:5432/coala_db_main
COMPOSE_FILE=docker-compose.yml:compose.migration.yml:compose.migration-db.yml
```

```bash
docker compose up -d database
# DB가 준비될 때까지 확인한 뒤, 비어 있는 새 DB에 한 번만 복원한다.
docker compose exec -T database sh -c 'pg_isready -U "$POSTGRES_USER" -d "$POSTGRES_DB"'
docker compose exec -T database sh -c \
  'pg_restore --exit-on-error --single-transaction --no-owner --no-acl -U "$POSTGRES_USER" -d "$POSTGRES_DB"' \
  < /안전한경로/coala-final/postgres.dump
```

다른 외부 PostgreSQL로 옮긴다면 신규 빈 DB를 생성하고 `pg_restore --exit-on-error
--single-transaction --no-owner --no-acl`로 같은 dump를 복원한 뒤 그 주소를 설정한다.
기존 원본 DB에 복원하지 않는다. 원본 DB의 역할/접근 권한은 별도 설정한다.

### 시작과 검증

```bash
chmod +x gradlew
./gradlew bootJar
docker compose config --quiet
docker compose build
# Hermes의 예약 작업 중복 실행을 막기 위해 먼저 API/파일 서비스만 확인한다.
docker compose up -d redis object-storage contest-data-init coala-web-be-main
docker compose ps
```

먼저 DB 테이블/주요 행 수, 로그인, 기존 업로드 다운로드, 수집 PDF·이미지·원문,
Garage 객체 접근을 확인한다. 이 시점에는 Hermes를 아직 시작하지 않아 AI 요청은 사용할 수 없다.
구서버 Hermes와 worker가 멈췄는지 확인한 뒤 시작한다.

```bash
docker compose up -d searxng hermes media-worker media-ocr-local
docker compose ps
docker compose exec -T hermes python -c \
  "import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:8642/health').status)"
```

Hermes의 cron 활성/비활성 상태와 작업 수, 기억·SOUL·스킬, 기존 대화가 유지되는지 확인한다.
`setup-hermes-*.sh`는 복원 직후 실행하지 않는다. 현재 꺼둔 작업까지 재등록할 수 있다.
복원 도구가 `HERMES_PRESERVE_STATE=true`를 설정하며 수정된 배포 workflow는 그 상태를 유지한다.
OpenAI 연구 profile을 임의로 켜지 않는다. 마이그레이션 override는 현재 운영 중 이미지의
digest를 고정한다. CPU 아키텍처가 다른 서버는 사전 검증이 필요하다.

최종 전환 때 DNS/리버스 프록시와 CORS를 새 서버에 맞추고, GitHub Actions의
`SERVER_HOST`, `SERVER_USERNAME`, `SERVER_PORT`, `SSH_KEY` 및 DB Secrets를 갱신한다.
기존 Actions는 main push 시 구서버에 배포하므로, 전환 전에 workflow를 중지/수정하고
이 브랜치를 검토·병합한다. 롤백 시 신서버 writer를 먼저 정지하고 데이터 변경분의
처리 방침을 정한 후 구서버를 재개한다. 이전 볼륨을 삭제하는 `down -v`는 사용하지 않는다.
