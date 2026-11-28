# coala-web-be-community

## 코라 하네스

로그인한 회원의 질문을 모델에 전달하고, 모델이 요청한 홈페이지 조회 도구를 실행한 뒤 결과를 돌려주는 실행부입니다.
기본 모델은 `gpt-6.2-sol`, 통신 방식은 Responses API, reasoning은 `medium`입니다.
도구 호출에 Responses API가 필요한 모델 조건은 [OpenAI 공식 문서](https://developers.openai.com/api/docs/guides/latest-model)를 따릅니다.

서버 `.env`에 `OPENAI_API_KEY`를 설정하세요. 별도 키는 `KORA_API_KEY`로 지정할 수 있습니다.
`KORA_BASE_URL`, `KORA_MODEL`, `KORA_PROTOCOL`, `KORA_REASONING`도 변경 가능합니다.
JPU 전환 시 키와 주소·모델을 함께 지정하고 `KORA_PROTOCOL=chat-completions`를 사용하세요.
선택한 공급자와 모델의 도구 호출 지원은 실제 호출로 검증해야 합니다. 키만 바꿔서는 전환되지 않습니다.

| API | 용도 |
| --- | --- |
| `GET /api/ai/kora/status` | 키 설정 여부와 모델명 (실시간 연결 상태는 아님) |
| `POST /api/ai/kora/chat` | `{"message":"이번 주 챙길 학과 공지를 찾아줘"}` |
| `GET /api/ai/kora/conversation` | 본인의 최근 대화 |
| `DELETE /api/ai/kora/conversation` | 본인의 대화 삭제 |
| `GET /api/ai/kora/bookmarks` | 본인의 최근 저장 글 |
| `PUT /api/ai/kora/bookmarks/{articleId}` | 명시적인 사용자 동작으로 글 저장 |

모든 API는 기존 인증을 사용합니다. 모델 도구는 `search_info`, `read_info`, `my_profile`, `my_bookmarks` 네 개이며,
사용자 ID는 서버가 인증 정보에서 결정합니다. 글 저장은 모델 도구에 포함하지 않습니다.
답변에는 실제 조회한 `sources`, 사용한 `tools`, 실행 ID·모델 호출 수·토큰 수·소요 시간을 담은 `run`이 반환됩니다.
조회 자료는 저장된 홈페이지 콘텐츠이며 실시간 원문 검증을 의미하지 않습니다.

대화는 Redis에 회원별로 최근 6왕복을 보관하고 마지막 성공 응답부터 7일 뒤 만료합니다.
진행 중인 요청에는 3분 잠금을 적용하고, 성공한 대화만 잠금 소유권을 확인하여 저장합니다.
한 요청의 모델 호출은 최대 6회, 도구 호출은 최대 12회입니다. 90초가 지나면 새 모델 호출을 시작하지 않으며,
이미 진행 중인 HTTP 요청에는 연결 5초·읽기 30초 제한이 적용됩니다.
OpenAI 요청에는 `store=false`를 사용하고, 서버 로그에는 대화 내용과 키를 기록하지 않습니다.

검증 명령:

```bash
./gradlew test
# 실제 공급자 호출: 키를 프로세스 환경변수로 설정한 뒤 실행 (API 사용량 발생)
./gradlew koraSmoke
```

`koraSmoke`는 합성 공지 자료로 실제 하네스의 검색 → 상세 조회 → 최종 답변을 확인합니다.
운영 DB·Redis·애플리케이션을 시작하지 않습니다. 일반 테스트는 외부 모델을 호출하지 않습니다.
코라 채팅 화면은 별도 연결이 필요합니다. 정보공유 수집과 논문 목록은 아래 운영 경로로 배포됩니다.

### 검증 결과 (2026-11-28)

- `./gradlew test spotlessCheck`: 전체 200개 중 198개 통과, 실패 0개, 외부 자료가 필요한 교육 테스트 2개 건너뜀. 코라 테스트 19개는 모두 통과했습니다.
- 인증 없는 접근 거부, 회원별 북마크 격리와 중복 저장, DB 검색, 도구 인자 검증, 호출 한도, 실패 시 대화 미저장과 잠금 해제를 확인했습니다. Redis 저장·잠금은 모의 객체 기반 테스트이며 운영 Redis 연결 검증은 포함하지 않습니다.
- `./gradlew koraSmoke bootJar`: 실제 `gpt-6.2-sol`에서 `search_info` → `read_info` → 출처를 포함한 최종 답변까지 성공했습니다. 합성 자료의 확인 코드 `KORA_HARNESS_OK`를 반환했고, 모델 호출 3회·도구 실행 2회·총 사용 토큰 2,182개·하네스 실행 시간 8,168ms였습니다. 실행 ID는 `dd57ab69-28ea-4233-93c5-aa28cf0688d0`입니다.
- 운영 백엔드에서 코라의 `search_knowledge` 조회와 출처 응답을 별도 봇 계정으로 확인했습니다. 실제 이미지·PDF 첨부 다운로드도 확인했습니다. 코라 채팅 화면 연결은 별도 작업입니다.

## Hermes 정보공유·연구실 자료 수집

운영 경로는 `Hermes → staging 체크포인트 → 출처 검증 → research JSON → Spring importer → PostgreSQL → /api/info`입니다.
기존 공지·대회·개발자료는 지정 JSON 파일과 별도의 본문·출처 검증을 사용합니다.
논문은 회원 DB의 연구실명과 정확히 연결하며, 과거 발표 이력까지 수집합니다. 공개 목록의 제목·저자·연도·DOI와 한국어 요약,
원문 링크를 게시하고 재배포 권한이 확인되지 않은 PDF는 복제하지 않습니다.

- 하네스: [RESEARCH_HARNESS.md](infra/hermes/RESEARCH_HARNESS.md). 컨테이너의 `/contest-data/AGENTS.md`에 설치됩니다.
- 승인한 연구실 출처: [research-sources.json](infra/hermes/research-sources.json). 학과·교수 페이지에서 확인한 URL만 추가합니다.
- 검색 장애 시 시작점: [discovery-sources.json](infra/hermes/discovery-sources.json).
- 백엔드는 `lab-targets.json`과 `published-index.json`을 내보내므로 Hermes가 대상 연구실과 이미 게시된 URL을 확인할 수 있습니다.
- 논문 체크포인트는 `/contest-data/staging/research/`, 검증 보고서는 `/contest-data/research-validation/`, 게시 대상은 `/contest-data/research/`에 보존됩니다.
- 원문 제목이 승인된 공식 페이지에 없거나 연도·필수 서지가 검증되지 않으면 게시에서 제외합니다. 실패해도 이전 검증 결과는 보존합니다.
- 논문 중복은 연구실·정규화한 제목·연도로 차단합니다. 검증된 DOI·요약이 추가되면 자동 수집이 관리하는 글의 본문을 보강합니다. 사람이 편집하면 `publicationManaged=false`가 되어 이후 자동 수집이 덮어쓰지 않습니다.
- `publicationYear`가 있는 자료는 화면과 코라 출처에서 연도만 표시합니다. 내부 정렬용 `sourceDate`의 1월 1일을 실제 발표일로 해석하면 안 됩니다.

정기 작업은 JPU의 `deepseek-v4-flash`를 사용합니다. 공지 07:00, 대회 08:00, 연구 소식 12:30, 개발자료 18:00에 실행하고,
연구실 전체 목록은 연구실별로 주 1회 03:00에 확인합니다. 검증 작업과 백엔드 가져오기는 각각 15분 간격입니다. 시간대는 Asia/Seoul입니다.
연구실 목록 재설치와 공급자 전환은 다음 명령으로 수행합니다. 수집 중인 동일 작업의 모델을 바꾸지 않도록 초기 수집이 끝난 후 실행하세요.

```bash
bash scripts/setup-hermes-contest-cron.sh
bash scripts/setup-hermes-research.sh
# 공급자 교체: HERMES_DISCOVERY_PROVIDER / HERMES_DISCOVERY_MODEL / HERMES_DISCOVERY_REASONING 지정
```

일회성 OpenAI 수집은 내부 비용 프록시를 거칩니다. `OPENAI_API_KEY`와 `HERMES_API_SERVER_KEY`를 서버 `.env`에 설정하고 실행합니다.
기본 누적 한도는 `HERMES_CAMPAIGN_BUDGET_USD=100`이며, 별도의 영속 SQLite 원장에 요청 전 예약액과 완료 사용량을 기록합니다.
이 한도는 이 프록시를 이용하는 수집 작업에만 적용됩니다. 코라 채팅 API 등 다른 직접 호출에는 적용되지 않습니다.
과금 불명확한 요청은 예약액을 남겨 보수적으로 계산하며, 캐시 할인은 반영하지 않습니다. 원장은 재시작해도 유지합니다.

```bash
/snap/bin/docker compose --profile research up -d openai-budget
python3 scripts/run-hermes-research.py             # 등록된 모든 연구실
python3 scripts/run-hermes-research.py --only 1    # 체크포인트부터 특정 연구실 재개
python3 scripts/run-hermes-discovery-campaign.py  # 개발자료·대회 보강
# 공지 복구: 공식 목록을 먼저 생성한 뒤 누락한 URL만 수집
python3 scripts/run-hermes-notice-recovery.py --inventory build/department-notice-inventory.json
```

`coverage.complete`와 `coverage.remaining`으로 미확인 연도·페이지를 구분합니다. 모델 실행 성공이 전체 논문 수집 완료를 뜻하지 않습니다.
검색·공식 사이트가 차단된 경우 오류를 게시물로 만들지 않고 다음 실행의 미해결 목록에 남깁니다.

검증: `python3 -m unittest discover -s infra/hermes -p test_budget_proxy.py`,
`python3 -m unittest discover -s scripts -p test_research_promotion.py`, `./gradlew test spotlessCheck`.
Hermes 내부의 DeepSeek 실제 파일 읽기·쓰기와 정기 대회 수집 실행도 확인했습니다.

### Hermes 자료 저장 및 재사용

`python3 scripts/setup-local-object-storage.py`는 서버 `.env`와 `~/.config/coala/garage.toml`에
영구 자격 증명과 설정을 만들고 Garage 로컬 S3를 시작합니다. 버킷은 비공개이며 외부 포트를 열지 않습니다.
`docker compose up -d --build media-worker media-ocr-local`로 공식 공지 이미지·논문 PDF 수집과 로컬 한국어 OCR을 실행합니다.
객체는 SHA-256으로 중복 제거하며 기본 저장 상한은 2GB입니다. 남은 디스크가 1GB 미만이면 새 객체 저장을 중단합니다.
PDF는 전용 출판 페이지의 정확한 제목과 CC BY/BY-SA/CC0 라이선스를 확인한 경우에만 저장합니다.
출판 페이지를 조회할 수 없으면 Crossref의 출판사 등록 정보를 확인하며 제목·버전·라이선스 적용일이 일치해야 합니다.
DOI가 없는 자료는 제목·연도·저자가 일치하는 단일 등록 결과만 사용합니다.
그 외에는 원문 링크와 미수집 사유를 유지합니다. 로컬 저장소의 백업 대상은 `object-data` 볼륨과 Garage 설정 파일입니다.

수집 상태는 공유 볼륨의 `media/status.json`, `media/catalog.sqlite`, `media/manifest.json`에 기록합니다.
백엔드는 기존 게시글에 첨부를 연결하며 `/media/attachments/{id}/download`로 제공합니다.
사용자가 삭제한 첨부는 재수집으로 복구하지 않습니다. 연구실 논문은 전체 제목·연도·연구실 이름으로 연결하고,
공지 이미지는 정확한 공식 원문 URL로 연결합니다.
새로 게시된 자동 수집 학과 공지도 `published-index.json`에서 찾아 이미지 저장 대기열에 넣습니다.
프런트엔드는 첨부 주소를 공개 프록시 경로 `/api/attachments/{id}/download`로 변환합니다.

OpenAI 사전 작업은 `docker compose --profile research up -d --build openai-budget media-ocr`와
`docker compose --profile research up -d knowledge-campaign` 명령을 사용합니다.
캠페인 컨테이너는 Hermes 이미지에서 동일한 구축 스크립트를 실행하며 재시작 후 체크포인트를 이어갑니다. 모든 OpenAI 호출은 **gpt-6.2-sol**로 제한됩니다. 별도 크레딧 상한은 기존 예산 프록시가 집행합니다.
`bash scripts/setup-hermes-knowledge.sh`로 설치한 주기 작업은 DeepSeek로 실행하며 기존 OpenAI 결과를 재사용합니다.
코퍼스 구축기는 파일 잠금으로 중복 실행을 막고, 원문이 변경되면 다시 검증합니다.

원문·포스터 전사·요약·원문 인용·자료당 질문 2개는 `media/`와 `knowledge/`에 보존됩니다.
백엔드는 제목·날짜·URL·본문 해시·인용문을 다시 검사한 뒤 `discovery_knowledge` 테이블에 저장합니다.
코라의 `search_knowledge` 도구가 이 자료를 조회하여 공식 원문 URL을 반환합니다.
과거 자료는 검색용으로 유지하며 현재 모집 공지처럼 정보공유 피드에 일괄 게시하지 않습니다.
사전 생성 질문은 회귀 검증용 데이터이며, 특정 모델이 그 질문들을 모두 통과했다는 의미는 아닙니다.

배포 네트워크 `coala-local-mtu1450`는 OpenStack 서버의 MTU 1450에 맞춥니다.
기존 MTU 1500 네트워크에서 발생하던 일부 HTTPS TLS 핸드셰이크 지연을 방지합니다.

`python3 scripts/hermes-campaign-status.py`로 코퍼스·검증 질문·OCR·객체·논문·비용 원장의 현재 건수를 확인합니다.
확정 사용액과 진행 중이거나 과금 여부가 불명확한 예약액은 분리해 표시합니다.
정상 실행 중인 비용 프록시를 재시작하면 진행 중 요청의 실제 사용량을 확인하지 못할 수 있으므로 유지하세요.

### 검색·포스터·사실 검증

Hermes 웹검색은 현재 실제 한국어 검색을 확인한 `firecrawl` 공급자를 사용합니다. 내장 공급자 선택에 따라
실제 응답의 `served_by`가 달라질 수 있으며, 검색 결과는 공식 원문 확인 전까지 후보로 취급합니다.
검색 장애 시 승인된 공식 게시판을 직접 확인합니다. 원문 URL은 포스터·라이선스 URL과 별도 필드로 내보냅니다.

매일 06:20·12:20·17:20에 최근 7일의 공식 공지 제목·날짜를 먼저 확인합니다. 아직 게시하지 않은 이미지 공지도
미디어 저장과 OCR 대상이 됩니다. `/contest-data/media/notice-context-index.json`은 최근 14일 공지의 개별
본문·OCR 파일 경로를 제공합니다. Hermes는 이 파일을 읽고 나서 요약하며, 판독 대기 상태를 완료로 표시하지 않습니다.
이미지는 본문·지연 로딩·srcset·이미지 첨부 링크에서 찾고, Open Graph 이미지는 마지막 후보로만 사용합니다.
최근 공지는 하루에 한 번 다시 확인합니다. 일시적 네트워크 실패는 하루 최대 5회 시도 후 다음 날 재시도합니다.

긴 이미지와 큰 PNG는 libvips로 메모리 사용을 줄여 처리합니다. 긴 포스터 OCR은 겹치는 확대 영역을 나눠
요청당 최대 이미지 4개로 판독합니다. 이미지 원본의 제한을 넘거나 접근이 차단되면 사유를 남깁니다.
이미지 변환은 메모리·실행 시간이 제한된 별도 프로세스에서 수행하여 특정 이미지의 실패가 수집 워커를 종료하지 않습니다.
OpenAI 없이 사용하는 로컬 Tesseract도 최대 200만 픽셀의 겹치는 조각으로 나누어 긴 포스터의 끝까지 판독합니다.
저장 영수증의 크기·SHA-256을 검사하고, 다운로드·저장·실패 단계는 `media/traces/`에 보존합니다.

```bash
docker compose --profile research up -d --build quality-campaign
docker compose exec media-worker python /app/verify_archive.py
```

검증 캠페인은 `gpt-6.2-sol`로 요약 최대 3,000건과 포스터 최대 2,000개를 원문·이미지에 대조합니다.
버전이 있는 판정 기준, 입력 파일 해시, 사용량, 오류를 `quality/`에 남기며 재시작 시 검증된 항목을 건너뜁니다.
이는 모델 판정이며 사람의 정답 라벨과 같지 않습니다. 정확히 같은 파일에 대한 오류 판정은 검색 DB에서 제외하고,
요약은 최대 두 번, 날짜·금액 등 중요한 OCR 오류는 한 번 수정한 뒤 다시 검증합니다. 수정 전 OCR도 보존합니다.
별도 무결성 검사는 S3 파일 전체와 공개 첨부 응답을 실제로 내려받아 바이트 해시·크기·형식을 비교합니다.
기존 파일시스템 첨부는 운영 DB의 영수증으로 대조하며, 영수증이 없으면 미검증으로 구분합니다.

설계 참고 문헌과 적용 범위는 [agent-references.json](infra/hermes/agent-references.json)에 있습니다.
[ReAct](https://arxiv.org/abs/2210.03629)의 실행과 관찰,
[Reflexion](https://arxiv.org/abs/2303.11366)의 실패 피드백,
[VisualWebArena](https://aclanthology.org/2024.acl-long.50/)의 시각 자료 기반 평가에서 아이디어를 적용했습니다.
해당 논문의 벤치마크를 재현했다는 의미는 아닙니다. 참고 논문은 대학 연구실 논문 목록과 별도로 저장합니다.
# 서버 이관 및 운영 코드

- [서버 이관 절차](docs/SERVER_MIGRATION.md): 프론트를 제외한 DB·파일·Hermes 상태 백업/복원.
- [통합 운영 도구](scripts/ops/README.md): 서버에 분산됐던 수동 운영 코드와 공통 경로 설정.
- [예약 유지보수 worker](docs/MAINTENANCE_WORKER.md): Hermes에서 분리한 지식 생성·검수·연구 갱신과 중복 예약 방지.
- [2026-11-28 실서버 점검 결과](docs/VALIDATION_20261128.md): 통과한 검증과 원본 누락 등 남은 항목.
- [코드·실행 설정·데이터 배치](docs/OPERATIONS_LAYOUT.md): 각 레포와 이미지의 책임, 현재 폴더와 새 서버 경로.
- 현재 외부 S3 환경 재현: `docker-compose.yml` + `compose.migration.yml` + `compose.storage-external.yml`.
