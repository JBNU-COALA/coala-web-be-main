# 기능 보존·이전 검증·성능 비교 — 2026-11-30

이 문서는 [전수 점검](BACKEND_CODE_AUDIT_2026-11-30.md)과 [개선 적용 내역](BACKEND_IMPROVEMENTS_2026-11-30.md)의 후속 검증이다. 변경 코드를 로컬에 적용하고 테스트했다. 운영 배포나 운영 데이터 변경은 수행하지 않았다. 테스트 성공을 모든 운영 조건에서 오류가 없다는 보증으로 해석하지 않는다.

## 실제 실행 결과

| 대상 | 결과 | 실행 범위 |
|---|---|---|
| Java 백엔드 | 299개 중 **297 통과 / 2 건너뜀 / 실패 0** | 전체 Gradle 테스트, 실제 PostgreSQL·Redis 포함, Spotless 통과 |
| 프런트엔드 | **370/370 통과**, production build 성공 | 현재 사용자 작업을 포함한 전체 Vitest·TypeScript·Vite build |
| Python 에이전트 | **40/40 통과**, Ruff 통과 | 실행·취소·큐·격리·기존 SQLite 상태·재시작·백업 복구·HTTP 스트림 정리 |
| CTF | **16/16 통과**, 하위 검사 7개 추가 통과 | auth/gateway/lifecycle/defensive exercises |
| OJ | **6/6 통과** | runtime 권한 경계·judge 계약 |
| 수집·유지관리 스크립트 | **39/39 통과**, 하위 검사 9개 추가 통과 | pytest 및 CI와 동일한 표준 unittest 실행, 회귀 검사 자체의 실패 처리 포함 |
| 미디어 worker 이미지 | **24 통과 / 1 건너뜀** | 실제 libvips·Poppler·Pillow 의존성, 네트워크 없는 컨테이너 |
| 별도 OCR 이미지 | **3/3 통과** | 앞 행에서 건너뛴 실제 vips/Tesseract 검사도 여기서 통과. 다른 두 검사는 중복이므로 합계에 중복 산입하지 않음 |
| CTF 실제 컨테이너 smoke | **49/49 템플릿 시작 성공** | 새로 빌드한 이미지, read-only·cap-drop·network none |
| OJ 실제 DMOJ smoke | **7/7 통과** | Python/C++ 실행, compile error, time/output limit, network/proc 접근 차단 |

프런트엔드 린트는 **기존 오류 10개 / 경고 5개**가 남아 실패한다. 이번 작업에서 프런트엔드 소스는 수정하지 않았다. `ManagementPage`의 effect 상태 변경, `RichPostEditor`의 ref 사용·혼합 export, 서비스 화면 두 파일의 BOM, `posthog` 미사용 인자, `returnTo` 제어 문자 정규식, `TechLogo` 혼합 export가 오류 대상이다. 기능 테스트·빌드 통과와 린트 통과를 구분한다. 자동 린트 예외를 추가해 숨기지 않았다.

비공개 교육 자료 2개는 `build/latest.education-import.json`과 `build/education-seed-key.txt`가 없어서 건너뛴다. 실제 120문제·104첨부 암호화 배포본 설치 검증이므로 합성 자료로 통과한 것처럼 대체하지 않았다. 필요한 파일은 기존 교육 export/seed 절차로 준비하며, 키는 로그·저장소·CI artifact에 넣지 않는다.

## 이전 검증에서 실제 확인한 것

1. **PostgreSQL 16.15:** 현재 배포 매니페스트와 같은 digest 이미지에서 45개 migration으로 이전 버전 `20261129.1640`을 구성했다. 기존 사용자·첨부 tombstone 데이터를 넣은 뒤 신규 migration 2개를 적용했다. 전체 47개 checksum 검증, 2회차 적용 0개, 현재 전체 Hibernate 엔티티의 `validate` 성공을 확인했다.
2. 삭제한 지 얼마 안 된 첨부는 오래된 생성 날짜 때문에 삭제 대상이 되지 않는다. 기존 `deleted_at` 누락 행은 이전 시각부터 보존 기간을 받는다. checksum·기존 열 조회·공개 Judge 문제 180개를 보존한다. 사용자별 runtime lease 중복은 DB 제약으로 거부한다.
3. **Redis 8.6.1:** 구형 SHA-256 값으로 저장된 refresh/email/password-reset/logout 데이터를 새 공통 해시 코드가 읽는다. 목적별 키 분리, TTL, 갱신·삭제, 잘못된 값 거부를 확인했다. 실제 pub/sub의 여러 listener와 presence 검사도 통과했다.
4. **에이전트 SQLite:** 수정 전 commit의 테이블 정의로 queued/running/succeeded/failed/cancelled 기록을 만든 뒤 새 Store로 열었다. 완료 결과·소유자 경계·멱등 키를 유지하고 running은 interrupted로 한 번만 복구한다. SQLite backup API로 복사한 상태를 다시 열어 결과·이벤트를 검증했다. 16개 동시 재요청이 작업·queued 이벤트를 각각 하나만 만든다.
5. **경합/실패:** CTF 실행을 지연시킨 상태에서 같은 회원 정보 수정과 다른 회원 실행이 진행된다. 동일 회원 중복 실행은 거부한다. 채점 도중 문제 버전이 변경되면 오래된 결과가 제출·풀이 기록에 반영되지 않는다. 파일 스토리지 삭제 예외 후 tombstone과 미처리 상태를 유지한다.

PostgreSQL 테스트는 운영 DB 복제본이 아닌 합성 데이터로 실행했다. ORM 검증은 실제 PostgreSQL에서 수행했지만 모든 HTTP 통합 테스트를 PostgreSQL로 바꾼 것은 아니다. 일반 통합 테스트는 격리 H2를 사용한다. 실제 Kubernetes 조정기, 메일, 외부 모델·Hermes 서버, 운영 S3와의 종단 간 검증은 별도다.

## AS-IS / TO-BE 실측

| 동일 입력 | AS-IS | TO-BE | 검증 |
|---|---:|---:|---|
| 일반 게시글 24개, 로그인 | SQL 98회 | **4회** | 응답 전체 재귀 비교 일치 |
| 일반 게시글 100개, 로그인 | SQL 402회 | **4회** | 응답 전체 일치, 99.0% 감소 |
| 익명 게시글 24개, 로그인 | SQL 98회 | **5회** | 게시판별 이름·기본 이름·본인 표시·ID 비공개 보존 |
| 익명 게시글 100개, 로그인 | SQL 402회 | **5회** | 응답 전체 일치, 98.8% 감소 |
| 일반 게시글 24개, 비로그인 | SQL 74회 | **3회** | 개인 좋아요 false 보존 |
| 익명 게시글 24개, 비로그인 | SQL 74회 | **4회** | 다른 게시판의 익명 이름 유출 없음 |
| 빈 게시판 | SQL 1회 | **1회** | 빈 목록 및 관계 조회 생략 |
| agent: 12파일·1,800자료·도구 4회 | 파일 읽기 48회 / 3,071,864 B | **12회 / 767,966 B** | 읽기 75% 감소, 최종 응답 SHA-256 일치 |
| 같은 agent workload, 7회 중앙값 | 111.802 ms | **33.181 ms** | 로컬 자료 처리+실행 관리 시간 약 70.3% 감소 |

게시글 AS-IS는 `4c6f5b5a595bf3247cf2bef6f9a64d8e5240b5d3`의 목록 조회·응답 조립 알고리즘을 테스트 전용으로 재현했다. 동일 fixture, 캐시를 비운 persistence context, Hibernate statement counter를 사용한다. 현재 코드는 댓글·좋아요·개인 좋아요를 일괄 조회하며 익명 이름도 게시판/작성자 집합으로 한 번에 조회한다. 0/1/24/100개와 로그인·비로그인 조합 8개를 비교했다. SQL 개수는 지연 시간과 같은 지표가 아니다.

agent AS-IS는 `e399884e871679c8c5d7742fcbb30b16409d55a1` 소스를 `git archive`로 추출하여 별도 Python 프로세스에서 실행했다. 현재 소스와 같은 합성 코퍼스·고정 모델 응답·의존성·입력·호출 수를 사용했고, 각 1회 워밍업 후 7회 측정했다. 모델 호출 수는 양쪽 모두 5회다. **실제 모델 API 지연·과금·전체 서비스 응답 시간이 70.3% 줄었다는 의미가 아니다.** 시간은 환경 의존 값이고 CI는 시간 임계치 대신 응답 일치와 자료 읽기 감소를 검사한다.

원시 결과는 [regression-performance.json](audits/2026-11-30/regression-performance.json)에 보존한다. 테스트 실행 시 상세 결과는 `build/reports/performance/`, agent의 `build/runtime-comparison.json`에 다시 생성된다.

## 다시 실행하는 방법과 CI

백엔드 저장소 루트에서 Java 21 toolchain, Python 3.10 이상, 로컬 Docker가 필요하다.

```sh
# Linux / macOS
python3 scripts/run-regression.py

# Windows에서 WSL Docker 사용
python scripts/run-regression.py --docker-wsl Ubuntu-24.04

# 포트가 이미 사용 중이면 다른 전용 포트 지정
python scripts/run-regression.py --docker-wsl Ubuntu-24.04 --postgres-port 15433 --redis-port 16380

# 비공개 교육 fixture까지 준비된 환경에서: 건너뜀 하나라도 있으면 실패
python scripts/run-regression.py --require-private-fixtures

python -m unittest discover -s scripts -p 'test_*.py'
```

runner는 loopback에만 공개한 임시 PostgreSQL/Redis를 새 이름으로 만들고 종료 시 자신이 만든 컨테이너만 제거한다. PostgreSQL은 tmpfs이며 운영 볼륨을 마운트하지 않는다. 기존 사용 중인 포트는 거부한다. Windows/WSL 조합의 실제 전체 실행을 검증했다. 테스트 후 컨테이너 제거도 확인했다. 다른 OS의 runner 실행은 로컬에서 검증하지 않았으며 CI 실행은 아직 하지 않았다.

`cleanTest test spotlessCheck -PfullRegression`을 실행한다. 필수 DB 환경이 없으면 Gradle 단계에서 실패한다. `verify-regression.py`는 모든 Java 테스트 소스의 실행 여부, 실패, 예상 밖 skip을 검사하고 `build/regression-summary.json`을 남긴다. 알려진 비공개 fixture 2개만 기본 모드에서 예외이며 결과에 항상 표시한다. 누락 suite·예상 밖 skip·엄격 모드 실패 처리 자체도 3개 테스트로 검증한다.

`.github/workflows/regression.yml`을 PR·수동·재사용 workflow로 추가했다. backend publish는 CodeQL과 이 회귀 검사에 모두 성공해야 진행한다. worker workflow는 모든 수집 테스트와 별도 OCR runtime 검사를 실행하도록 확대했다. agent CI는 전체 테스트와 고정 commit 대비 오프라인 성능 검사를 실행하고 JUnit·비교 JSON을 저장한다. 원격 push·CI 실행·이미지 게시·배포는 수행하지 않았다.

agent 저장소에서는 기존 설치 절차 후 다음을 실행한다.

```sh
pytest -q --junitxml=build/regression.xml
ruff check src tests scripts
python scripts/benchmark_runtime.py --output build/runtime-comparison.json
```

benchmark는 기준 Git commit이 로컬에 있어야 한다. CI checkout은 해당 근거 소스를 얻도록 전체 이력을 받는다. frontend는 `npm test`, `npm run build`, `npm run lint`를 별도로 실행한다. CTF/OJ의 native smoke 명령은 각 저장소 `.github/workflows/ci.yml`에 있고 이번 검증에서 그대로 실행했다.

## 전환·복구 조건

- 적용 전 PostgreSQL 백업과 agent SQLite의 일관된 backup을 확보하고 별도 환경에서 복원한다. 이번 실행은 합성 SQLite backup 복구를 확인했으며 운영 백업의 복원을 대신하지 않는다.
- 신규 DB 변경은 열·테이블 추가다. 기존 열 조회 호환성은 검증했지만 **구·신 버전의 CTF 실행 프로토콜을 동시에 사용해도 안전하다는 검증은 하지 않았다.** 구 버전은 새 lease를 모른다. CTF 변경 요청을 잠시 차단하고 진행 중인 실행·채점을 마친 뒤 전환한다. 구 버전으로 복귀할 때도 신 버전 실행을 먼저 종료·정리한다.
- agent는 state 디렉터리당 단일 worker 계약을 유지한다. 이전 worker를 종료하고 상태를 백업한 뒤 새 worker를 시작한다. running 기록은 interrupted로 복구되므로 외부 실행 성공 여부를 확인하지 않고 자동 재전송하지 않는다.
- 전환 직후 로그인/갱신, 게시판·익명 표시, 첨부 다운로드, 교육 실행·채점, 채팅, agent 접수·취소·결과 조회를 스테이징에서 확인한다. 실제 외부 서비스 계약 검증 없이 자동 운영 전환하지 않는다.
- 복귀 시 추가된 열·테이블을 급히 삭제하지 않는다. 실제 롤백은 이전 이미지·설정·외부 상태를 함께 확인해야 하며, SQL 구형 조회 가능 여부만으로 전체 롤백 가능을 판정하지 않는다.

## 다음 성능 작업의 측정·완료 기준

| 영역 | 현재 남은 점 | 준비할 측정 / 완료 기준 |
|---|---|---|
| 모집·스터디·교육 목록 | 일부 목록은 여전히 무제한 응답/추가 조회 | 100/1,000건 fixture의 SQL 수·응답 bytes·p50/p95 측정. 정렬·권한·응답 동등성부터 고정하고 별도 호환 가능한 pagination 계약으로 진행 |
| agent 검색 | 실행마다 최대 20 MB/5,000건 스냅샷; 인덱스는 없음 | 1,800/5,000건의 RSS·CPU·p95와 검색 결과/출처 일치 측정. corpus 버전별 인덱스가 유효할 때만 도입 |
| CTF/OJ | 이번에는 local runtime smoke까지 검증 | 스테이징에서 동시 사용자 1/10/50의 queue wait·실행 p95·실패율·DB connection 점유 측정. 중복 실행 0건, 기존 응답 계약 보존 |
| 외부 모델 | 실제 latency·요금은 측정하지 않음 | 기존 model_completed의 단계별 elapsed_ms/tokens로 대시보드 구성. 같은 평가 질의·출처 정확도·실패율을 유지한 비교 후 결정 |
| 프런트엔드 정적 검사 | 기존 lint 오류 10개/경고 5개 | 본문 편집·임원진 선택·인증 복귀 동작 테스트와 함께 수정. 현재 backend 변경과 무관한 오류를 성공으로 처리하지 않음 |

미적용 전수 점검 항목(B10/B16/B19/B23/B28/B30 등)은 최초 보고서와 개선 보고서에 남아 있다. 이번 회귀·성능 검증을 근거로 미적용 항목까지 해결했다고 표시하지 않는다.
