# 수동 운영 도구

기존 `/home/ubuntu/coala-runtime-ops`의 재사용 가능한 Python 코드를 이 폴더로 통합했다.
서버의 원본은 `coala-runtime-ops/archive/20261128/`에 보존했고 새 서버에서는 이 레포의 파일을 기준으로 사용한다.
자동 배포/부팅에서는 실행하지 않는다. 실행 중 DB 수정 작업도 이번 통합 과정에서는 수행하지 않았다.

| 코드 | 용도 |
| --- | --- |
| `bootstrap-maintenance.py` | 읽기 전용 DB 검수 스냅샷을 `maintenance-snapshot.json`으로 내보내기 |
| `export-image-attachments.py` | 관리 이미지 첨부 정보 내보내기 |
| `prepare-editorial.py` | 과거 윤문 검토 자료로 적용 후보 생성. 2026-11-28 배치 전용 규칙 포함 |
| `apply-editorial.py` | 기존 검토 JSON과 현재 원문 대조, `--apply` 지정 시 변경 |
| `apply-image-upgrades.py` | 이미지 교체 계획 적용. 검토한 계획과 `--apply` 필요 |
| `research-scan.py`, `research-enrich.py` | 기존 lab-5 연구 목록 조사/보강 작업. enrich는 JPU API 호출 포함 |
| `research-download-mirrors.py` | 현재 `infra/media/worker.py`를 재사용하는 PDF mirror 수집 |
| `research-verify.py` | API PDF 다운로드와 DB checksum 비교. 기존 배치의 최소 16개 PDF 기준 포함 |
| `research-oa-probe.py`, `research-pmc-probe.py` | 기존 논문의 공개 원문/라이선스 API 확인 |

환경 변수:

- `COALA_ENV_FILE`: DB 연결 정보 파일. 기본은 레포 루트 `.env`.
- `COALA_OPS_DATA`: 검토 자료/결과 디렉터리. 기본은 Git에서 제외한 `.migration/ops`.
- `COALA_CONTEST_DATA`: 수집 자료 경로. 기본은 기존 `DISCOVERY_ROOT` 또는 `/contest-data`. 공통 모듈이 worker의 `DISCOVERY_ROOT`도 같은 경로로 설정한다.
- `COALA_BASE_URL`: 다운로드 검사 대상 API. 기본 `http://127.0.0.1:8080`.

기존 `supplementary.tar.gz`의 `coala-runtime-ops` 자료 중 필요한 JSON/리뷰만
`COALA_OPS_DATA`로 옮긴다. Python 코드 파일을 데이터 디렉터리에 복제할 필요는 없다.
연구 도구는 기존 media 이미지의 의존성(boto3/Pillow/pyvips/bs4 등)이 필요하며
API 키·볼륨·S3 환경을 전달한 유지보수 환경에서 수동 실행한다.

과거 `coala-harness-check`의 12개 파일은 `scripts/`와 `infra/media/`에 모두 대응 파일이 있다.
8개는 동일하고 4개는 최신 레포가 추가 검증/기능/테스트를 포함한다.
`coala-runtime-ops/media-tests` 2개도 최신 `infra/media`에 반영된 이전 사본이다.
따라서 중복 디렉터리를 새 레포에 만들지 않는다.
원본 사본은 운영 archive의 `harness-check/`에 보관했다.

이미 적용된 소스 패치 생성기(`implement-archive.py`, `patch-worker.py`), 프론트 수정기
(`archive-fe.py`), 일회성 과거 Compose override와 로그는 원본 백업에 보존한다.
현재 실행 설정은 루트 `compose.migration.yml`과 `infra/migration/hermes-jpu.yaml`이 기준이다.
외부 `im-not-ai` checkout도 원본 백업에 보존하며 우리 운영 코드로 복제하지 않는다.
