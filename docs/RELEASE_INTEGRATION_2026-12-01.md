# 2026-12-01 백엔드 배포 통합

기준은 upstream `0760065`다. 운영 확인된 마지막 Flyway 버전 `20261130.1200`에서 이번 변경을 추가한다. 원래 작업 디렉터리의 미완료 Judge curriculum, concept, track, 문제 180개 seed 및 해당 화면/API 변경은 포함하지 않는다. upstream의 비동기 채점, 제출 소스 조회, Redis SSE 알림, 비공개 불편사항, CTF 출처 및 defensive exercise 변경은 유지한다.

## 마이그레이션

- `V20261201_1200__attachment_cleanup_completion.sql`: 첨부 삭제 완료 시각과 조회 인덱스 추가. upstream `V20261130_1200__judge_progress.sql`과 번호가 겹치던 미배포 파일만 새 번호로 정했다.
- `V20261201_1210__education_runtime_leases.sql`: 사용자별 runtime lease 테이블 추가.
- 이전 46개 migration에서 신규 2개를 적용하는 총 48개 경로를 검사한다. 이전에 검증한 로컬 미완료 Judge curriculum의 `20261129.1640`/문제 180개 기준을 사용하지 않는다.
- PostgreSQL 회귀 입력은 upstream에서 문제 0개인 schema에 합성 Judge 문제 1개와 QUEUED 제출을 추가한다. 업그레이드 뒤 문제, 큐 상태, 제출 소스와 전체 ORM mapping을 검증한다.

## 관리자 실습 종료

기존 관리자 종료는 사용자 lease를 거치지 않고 외부 호출 동안 DB transaction을 유지했다. 관리자 HTTP 진입점과 service에서 외부 호출을 transaction 밖으로 옮기고, 종료 대상 사용자의 lease를 공유한다. 종료 성공 뒤 상태와 audit를 같은 짧은 transaction으로 저장한다. 외부 실패 때 기존 ACTIVE 상태를 보존하고 lease를 해제한다.

HTTP 회귀 검사는 사용자 작업과의 충돌 429, runtime 호출 중 transaction 비활성, runtime 실패 503, 상태 보존, 재시도 성공과 lease 해제를 포함한다.

OpenEntityManagerInView는 짧은 transaction 사이에도 같은 HTTP EntityManager를 유지할 수 있다. 각 runtime transaction 시작에 영속성 컨텍스트를 비워 lease와 challenge version을 DB에서 다시 읽고, lease 해제는 DB의 userId와 token이 모두 일치할 때만 수행한다. 외부 채점 중 challenge version이 바뀌면 409와 결과 미기록을, 다른 요청이 lease를 교체하면 503과 새 소유자 token 보존을 HTTP 회귀로 검사한다.

## 회귀 gate

새 upstream NotificationRedisTransportTest도 runner의 loopback 전용 임시 Redis를 사용하도록 연결했다. Windows checkout의 CRLF가 WSL shell helper 실행을 깨뜨린 문제는 `*.sh text eol=lf` Git 속성으로 수정했다. 알림과 비동기 Judge/SSE 테스트를 유지하고 필수 suite에 명시했다.

비공개 fixture가 없으면 명시적으로 허용되는 검사는 다음 3개뿐이다. `--require-private-fixtures`는 이 검사들을 포함해 skip이 하나라도 있으면 실패한다. 누락된 fixture를 합성 값으로 대체하지 않는다.

- `importsTheSuppliedLatest120ProblemsSixTracksAndFourDocumentsIntoTheDatabase`: `build/latest.education-import.json`
- `installsTheEncryptedReleaseAndPreservesExistingChanges`: 유효한 교육 seed key
- `gradesEveryNewStaticProblemFromTheEncryptedRelease`: seed key와 `build/ctf-catalog-additions.json`

이전 날짜 audit 문서와 JSON은 당시 원래 작업 트리의 검증 기록이다. 이번 통합 버전의 실행 결과는 이 문서에 별도로 기록한다.

## 검증 결과

- Java 전체 315개 중 **312개 통과, 비공개 fixture 3개 skip, 실패 0**. 필수 60 suite 누락 0, 예상외 skip 0. runner gate 통과.
- 실제 PostgreSQL 16.15에서 46→48 migration 적용, 재실행 0개, checksum 검증, 전체 Hibernate mapping 검증 및 합성 기존 데이터 보존 통과.
- 실제 임시 Redis 8.6.1에서 chat, notification/Judge SSE 전송, token 호환성 검증 통과.
- HTTP 관리자 stop 및 두 OSIV fencing 회귀 통과. upstream Judge progress, feedback, notification 테스트 유지.
- WSL Python worker 및 회귀 gate 테스트 **39/39 통과**. Windows 전용 실행은 fcntl 부재 때문에 사용하지 않는다.
- Spotless 통과. `bootJar` 검증 통과 후 최종 변경 코드로 artifact 갱신.
- 원시 요약: [backend-release-regression.json](audits/2026-12-01/backend-release-regression.json). 로컬 임시 DB/Redis 컨테이너는 runner 종료 시 제거됨.

실행: `python scripts/run-regression.py --docker-wsl Ubuntu-24.04 --postgres-port 16432 --redis-port 17379` (JAVA_HOME=Temurin21, Gradle worker1). 외부 운영 dotenv는 테스트에 로드하지 않는다. 운영 배포·원격 CI 결과는 별도 배포 기록으로 관리한다.

## 운영 전환 조건

PostgreSQL 및 agent 상태 백업 후 별도 복원을 검증한다. 구버전은 새 CTF lease를 모르므로 `/api/education/hacking/launch/*`, `/stop/*`, `/submit`, **GET `/instances`**, 관리자 `/api/admin/education/instances/*/stop`을 전환 중 차단하고 기존 실행·채점 요청의 종료를 확인한다. 롤백도 진행 중인 새 버전 요청을 먼저 종료해야 한다. DB 열 추가만으로 구·신 실행 프로토콜 동시 사용 안전성이 보장되지 않는다.

## 원격 CI 날짜 경계 보완

첫 원격 CI `46455572436`에서는 기존 `StudyIntegrationTest.validatesDatesAndAttendanceStatus`가 CodeQL과 회귀 job에서 동일하게 실패했다. 시스템 UTC 날짜에 하루를 더한 fixture가 한국 업무 시계에서는 이미 오늘이어서, 미래 날짜 위반을 기대한 assertion이 실패했다. 로컬 KST 전체 회귀에서는 나타나지 않았던 환경 차이다.

Study 테스트의 날짜 생성과 조회 범위를 주입된 `businessClock`으로 통일하고, 검증 위반에 `date`가 포함되는지 직접 확인한다. `JAVA_TOOL_OPTIONS=-Duser.timezone=UTC`로 StudyIntegrationTest 및 ActivityDateValidationTest를 실행하여 전부 통과했다. 실제 forked test JVM의 UTC 사용도 로그로 확인했다. 프로덕션 소스 변경은 없다. 상세 결과는 [backend-ci-calendar-fix.json](audits/2026-12-01/backend-ci-calendar-fix.json)에 기록한다.
