# 메인 최신순·공통 UX·에이전트 병목 개선

2026-12-01 KST. 로컬 적용 및 검증 결과다. 운영 배포·원격 CI 실행은 하지 않았다. 기존 사용자 작업인 OnlineJudge 화면/교육 과정 변경은 보존했다.

## 화면에 적용한 것

| AS-IS | TO-BE |
|---|---|
| 메인 게시판이 조회·댓글·좋아요 점수를 우선함 | 게시판 구분 없이 작성 시각 내림차순, 동일 시각은 ID 내림차순 |
| 모집은 API 순서에서 먼저 3개 잘라 표시 | 최신순으로 정렬한 뒤 4개 표시; 마감 여부로 날짜 순서를 바꾸지 않음 |
| 정보공유의 잘못된 createdAt은 정렬 기준을 잃음 | 유효한 작성일 우선, 없거나 잘못되면 sourceDate 사용; 동일 날짜는 ID로 안정화 |
| 여러 API가 모두 끝나야 메인 목록 표시, 게시판 요청도 대기 | 정보·게시판·모집·서비스를 독립적으로 시작·표시 |
| 일부 게시판 실패가 글이 있으면 화면에 드러나지 않음 | 받은 글을 유지하고 부분 실패 안내와 해당 영역 재시도 제공 |
| 실패 후 새로고침이 필요함 | 영역별 재시도, 중복 요청 억제, 재시도 중 버튼 비활성화, 이전 내용 유지 |
| 이동용 카드·더보기가 button | 실제 URL을 가진 링크; Ctrl/Cmd 클릭·새 탭·주소 복사 지원, 기존 onOpen 콜백 유지 |
| 배너 자동 재생 정지가 키보드 동작에만 있음 | 이전·다음·정지/재생 버튼 제공, 40px 클릭 영역; reduced-motion 설정과 기존 hover/focus 정지 유지 |
| 상단 메뉴를 매번 탐색해야 함 | 앱 공통 ‘본문 바로가기’, main 포커스 대상, 메인 링크 키보드 포커스 표시 |
| 에디터가 렌더 중 callback ref를 바꿈 | commit 후 layout effect에서 최신 callback 반영, 실패한 이미지 업로드도 최신 오류 처리기로 전달 |
| 임원진 기수 변경 후 effect에서 다시 상태 변경 | 선택 이벤트에서 터치 강조·타이머 함께 정리 |

기존 프런트엔드 lint 오류 10개도 수정했다. 편집기 확장/터미널 렌더러와 기술명 상수를 분리하고, 두 서비스 화면의 중간 BOM을 제거했다. 인증 복귀 경로의 제어 문자 차단 의미는 유지했다. 분석 호환 인자는 수집하지 않는 의도를 코드에 명시했다. 기존 lint 경고 5개는 남아 있으며 검사 종료 코드는 0이다.

이 범위는 메인 피드와 공통 탐색·편집 UX다. 모든 화면을 재설계하거나 모든 접근성 기준을 인증했다는 의미는 아니다.

## 에이전트 변경과 실측

- 실행 스냅샷에서 검색용 문자열을 한 번만 만든다. 다른 질의를 검색할 때 전체 자료의 JSON 변환을 반복하지 않는다.
- 모든 후보를 정렬하던 경로를 필요한 상위 K개 선택으로 바꿨다. 기존 점수·연도·제목·동률 순서·한글/영문 검색 의미는 유지했다.
- 도구 결과와 그 직렬화 문자열을 함께 캐시한다. 모델 호출 전 전체 대화 이력을 다시 UTF-8 변환하던 예산 계산은 추가 메시지의 바이트만 누적한다. 기존 보수적 예산 정책은 바꾸지 않았다.
- 같은 도구와 같은 인자를 연속 5회 요청하면 `tool_loop_detected`로 종료한다. 다른 질의로 진행하는 작업은 중단하지 않는다. 추가 LLM 판별기를 도입하지 않았다.
- `running.queue_wait_ms`, `tool_completed.elapsed_ms`, 기존 `model_completed.elapsed_ms/tokens`로 큐·도구·모델 지연을 나눠 관측한다. 이벤트에 프롬프트나 자료 본문을 추가하지 않았다.

| 5,000자료, 서로 다른 검색 5회, 결과 5개 | AS-IS | TO-BE |
|---|---:|---:|
| 자료 JSON 변환 | 25,000회 | 5,000회 — 80% 감소 |
| 검색 배치 중앙값 | 592.497 ms | 166.153 ms — 약 72.0% 감소 |
| 응답 전체 hash | 동일 | 동일 |

`scripts/benchmark_search.py`가 이전 알고리즘을 테스트용으로 재현해 비교한다. 기본 6단계 예산에서 검색 5회와 최종 답변 1회가 가능한 조건을 사용했다. 워밍업 1회 후 5회, 이전/현재 실행 순서를 번갈아 측정하며 인덱스 생성 비용도 포함했다. 직렬화 횟수 측정은 타이밍 측정과 분리하여 mock 계측 비용이 비교를 부풀리지 않도록 했다. 메모리 내 검색 측정이며 파일 I/O·실제 모델·네트워크·전체 응답 시간 측정이 아니다. 고정 시간 임계치 대신 결과 동등성으로 회귀를 검사한다.

인덱스는 실행 단위로만 유지한다. 새 실행은 새 자료를 읽고, 실행 중에는 기존 스냅샷을 사용한다. 전역 캐시·벡터 DB·추가 프레임워크·분산 큐는 추가하지 않았다. 단일 worker에서 긴 작업이 뒤 작업을 기다리게 하는 구조는 그대로이며, 새 queue_wait 지표를 근거로 동시성 변경 필요성을 판단해야 한다.

## 실제 참고한 오픈소스와 적용 경계

| 공식 소스 | 확인 내용과 COALA 적용 |
|---|---|
| [Grok Build repository layout](https://github.com/xai-org/grok-build/blob/2bdd1d6a6369de0e8c68132ea4539e9abd9e14a8/README.md#repository-layout) | UI·runtime·tools·workspace 책임을 분리한다. COALA도 기존 engine/tools/store 경계를 유지하고 도구 내부 병목을 개선했다. Rust CLI/TUI를 새 실행기로 추가하지 않음. |
| [Grok session search](https://github.com/xai-org/grok-build/blob/2bdd1d6a6369de0e8c68132ea4539e9abd9e14a8/crates/codegen/xai-grok-session-search/src/lib.rs) | 원본 store와 재구축 가능한 검색 캐시의 책임을 분리한다. COALA는 작은 읽기 전용 코퍼스에 실행별 메모리 인덱스를 적용했다. Grok의 SQLite FTS5/BM25를 도입했다는 뜻은 아님. |
| [Grok token estimation](https://github.com/xai-org/grok-build/blob/2bdd1d6a6369de0e8c68132ea4539e9abd9e14a8/crates/codegen/xai-token-estimation/src/lib.rs) | 예산 산술을 일관된 순수 로직으로 관리한다. COALA는 기존 바이트 추정 의미를 유지하며 증분 계산했다. Grok의 bytes/4 수치를 복사하지 않음. |
| [Gemini CLI loop detection](https://github.com/google-gemini/gemini-cli/blob/v0.71.1/packages/core/src/services/loopDetectionService.ts) | 동일 도구·인자 반복과 진행 중인 다른 작업을 구분한다. 작은 native loop에 결정적 5회 반복 중단만 적용했다. 모델 기반 추가 판별·다중 agent는 도입하지 않음. |

구조를 참고하여 COALA 코드로 구현했으며 upstream 소스나 새 의존성을 복사·설치하지 않았다. 연구실 추천 품질/한영 의미 검색은 별도 기능이며 이번 성능 개선만으로 추천 정확도가 향상됐다고 주장하지 않는다.

## 검증과 재실행

- 프런트엔드 전체 **380/380 통과**, TypeScript/Vite build 통과, ESLint **오류 0 / 기존 경고 5**.
- 에이전트 전체 결과와 원시 측정은 [검증 JSON](audits/2026-12-01/ux-agent-validation.json)에 기록한다. 검색 결과·동률·limit·한글·자료 교체·반복 중단·상태 호환·큐 지연 이벤트를 검사한다.
- 실제 ego-browser에서 로컬 HomePage와 합성 API를 연결하여 최신순, 실패→재시도 성공, 배너 정지/다음, 느린 정보 API와 독립적인 게시글 표시를 확인했다. 390px에서 가로 overflow 없음, 열 너비 약 366px, 컨트롤 40×40px을 DOM으로 확인했다. screenshot API가 timeout되어 이미지 캡처 기반 시각 검증은 완료하지 못했다. 운영 데이터/서버를 연결한 E2E는 수행하지 않았다.
- 테스트용 브라우저 공간과 dev server는 종료했다. 프리뷰 fixture는 빌드 폴더 안에만 만들었으며 production build가 이를 제거했다.
- agent CI에 검색 benchmark 실행과 JSON artifact 저장을 추가했다. 원격 CI는 실행하지 않았다.

```sh
# coala-web-fe
npm test
npm run lint
npm run build

# coala-agent: 기존 requirements-dev.lock 개발 환경
pytest -q
ruff check src tests scripts
PYTHONPATH=src python scripts/benchmark_search.py
python scripts/benchmark_runtime.py
```
