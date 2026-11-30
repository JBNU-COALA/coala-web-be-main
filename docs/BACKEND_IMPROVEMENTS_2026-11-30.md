# 백엔드·에이전트 개선 결과 — 2026-11-30

최초 [전수 점검 보고서](BACKEND_CODE_AUDIT_2026-11-30.md)의 33개 항목을 현재 호출부와 다시 대조하고, 호환성을 확인한 개선을 로컬 코드에 적용했다. 최초 보고서는 수정 전 스냅샷이며 그 줄 번호·소스 해시는 역사적 근거다. 아래는 변경 후 상태다. 전체 문제가 모두 해결됐다는 의미가 아니다.

상태: **적용 18건 / 부분 적용 3건 / 근거에 따라 유지 6건 / 미적용 6건**.

후속 기능 보존·실제 PostgreSQL/Redis 이전 검증·익명 목록 개선·성능 실측·CI 준비 결과는 [회귀 및 성능 보고서](REGRESSION_AND_PERFORMANCE_2026-11-30.md)를 참고한다. 아래 테스트 수는 최초 개선 시점의 기록이며 후속 결과가 최신이다.

## 핵심 결과

- 관리자 정보 게시물의 좋아요/북마크 집계를 실제 관계 테이블과 일치시켰다.
- 첨부파일 보존 기준을 삭제 시각으로 고치고, 처리 완료·공유 파일·삭제 tombstone을 구분했다.
- 자동 관리 논문의 후속 보강을 자료실에 반영하면서 수동 편집과 PDF 연결을 지켰다.
- CTF 네트워크 호출 중 DB 회원 행 잠금이 유지되지 않도록 사용자별 영속 예약과 짧은 트랜잭션으로 나눴다. 중복 실행·실패 해제·예약 만료와 오래된 채점 결과를 검증한다.
- 미사용 Java 파일 5개와 호출 없는 메서드를 제거했다. 문의·이력·해시·수집 파이프라인의 중복을 통합했다.
- 일반 게시글 24개/작성자 24명의 목록을 4쿼리로 읽는 회귀 테스트를 추가했다.
- Python 에이전트의 크기 제한, 취소/종료 경합, 이벤트 루프, 사용자별 큐, 자료 스냅샷과 캐시를 개선했다. [상세 실행·오픈소스 검토](../../coala-agent/docs/runtime-review-2026-11-30.md)를 함께 참고한다.

## 33개 항목별 처리

| ID | 최초 지적 | 상태 | 변경 또는 남은 이유 |
|---|---|---|---|
| B01 | 북마크 집계가 두 체계에 남아 관리자 응답이 틀림 | 적용 | 관리자 INFO 응답에 관계 테이블의 일괄 집계를 사용. likeCount와 신규 bookmarkCount를 분리. 실제 DB에서 좋아요 2/북마크 1 테스트. |
| B02 | 첨부 정리의 보존 기준과 처리 완료 상태가 잘못 연결됨 | 적용 | DELETED는 deletedAt 기준 30일 보존. purgedAt으로 완료 표시하고 tombstone 유지. 공유 ACTIVE 파일은 삭제하지 않음. 과거 deletedAt 누락은 migration 시점부터 보존 기간 부여. |
| B03 | 논문 원본과 자료실 복제본의 수정 동기화가 없음 | 적용 | managed 자료실 항목의 제목·요약·연구실·연도·본문·태그를 갱신. 수동 편집/삭제 보호 및 복제 PDF 다운로드 경로 보존. |
| B04 | CTF 실행 대기 동안 회원 행 잠금을 유지함 | 적용 | 교육 runtime 호출을 DB 트랜잭션 밖으로 이동. 사용자별 영속 예약, 10분 만료, 토큰 검사, 실패 해제, 채점 도중 문제 버전 변경 거부. 단순 잠금 삭제가 아님. |
| B05 | CTF 파일 다운로드의 구형 fallback이 새 런타임 계약과 맞지 않음 | 적용 | 지원되지 않는 runtime file(user=0) 호출과 메서드 제거. DB에 없는 첨부는 RESOURCE_NOT_FOUND. |
| B06 | 구형 공개 프로필 모델 4개가 업무 경로에서 고립됨 | 적용 | 호출 없는 PublicUserProfileRepository/프로필/활동/수상 Java 모델 4파일 제거. 기존 DB 테이블과 migration은 보존. |
| B07 | 사용하지 않는 성공 응답 추상화가 남아 있음 | 적용 | 상수가 없는 SuccessCode와 호출 없는 ApiResponse.onSuccess 제거. 실제 오류 응답 경로 유지. |
| B08 | 호출되지 않는 repository 메서드 13개 | 적용 | 미사용 저장소 메서드 11개 제거. 제거된 구형 프로필 저장소의 2개를 포함하면 최초 지적 13개 처리. 테스트에서 쓰는 동의 조회는 유지. |
| B09 | 완전히 고립된 helper와 도달 불가능한 검증 분기 | 적용 | 미사용 InfoArticle 응답 overload, 2인자 getReplies, syncSeedAccount, Post.block 제거. 프로필 수정에서 도달 불가능한 이메일 중복 검사 제거. |
| B10 | 테스트용 구형 overload가 운영 서비스의 별도 정책을 유지함 | 미적용 | 테스트 전용 조회수 증가 경로/overload가 남음. 실제 HTTP 조회수 정책으로 호출부·테스트를 통일하는 별도 변경이 필요. 이번 검증 결과를 근거로 해결했다고 표시하지 않음. |
| B11 | JupyterHub OAuth와 새 notebook gateway가 병존함 | 유지 | 구형 Jupyter OAuth를 가리키는 배포 설정이 남아 있음. 현재 gateway 경로만 보고 외부 계약을 삭제할 근거가 부족함. |
| B12 | 구형 Resource API가 Attachment API 옆에 남아 있음 | 유지 | Resource URL 메타데이터 API와 첨부 API는 겹치지만 계약이 다름. 외부 클라이언트 사용 기록 없이 endpoint를 삭제하지 않음. |
| B13 | AI 실행 진입점 네 계열이 통합되지 않음 | 유지 | Spring AI chat, Hermes, Kora, Python agent는 계약·권한·상태가 다름. 중복 라이브러리라고 보고 일괄 제거하지 않음. Python 실행 구조는 별도로 개선. |
| B14 | 구형 CTF 브리지와 새 Kubernetes 실행기가 함께 남음 | 적용 | 교육 운영 문서를 현재 coala-ctf Kubernetes runtime 기준으로 교정. 기존 SQLite/Docker bridge는 legacy로 명시하고 보존. |
| B15 | 에이전트 이관 보존본과 원본 사이의 중복·분기 | 유지 | coala-agent/legacy는 이관 스냅샷. 동일 파일 34쌍을 실행 중복으로 오인하여 삭제하거나 최신 BE 코드로 덮어쓰지 않음. |
| B16 | CTF/OJ 공통 실행 코드가 복제되어 수정 정책이 갈라짐 | 미적용 | CTF/OJ의 auth·sandbox_start 복제는 남음. 독립 컨테이너 배포이므로 공용 패키지 버전·이미지 공급 구조까지 정한 후 통합해야 함. 양쪽 기존 테스트는 실행함. |
| B17 | 도메인/인스턴스 문의 생성이 복제되고 유형이 ID에 숨음 | 적용 | 문의 생성·조회 경로를 ServiceInquiryManagementService로 통합. dom-inq-/inq- 식별자와 기존 권한 분기 유지. |
| B18 | 게시글/댓글 변경 이력 저장이 관리자와 일반 서비스에 복제됨 | 적용 | 게시글/댓글/관리자 조치의 이력 쓰기를 ContentHistoryService로 통합. 기존 단위 테스트도 공통 작성기를 실제 실행하여 저장 검증 유지. |
| B19 | 첨부 동기화 반복 코드 안에 서로 다른 권한 정책이 섞임 | 미적용 | 첨부 동기화 중복은 남음. 대상별 소유권·대표 이미지 정책을 분리한 공통 알고리즘 추출이 후속 범위. |
| B20 | 인증 토큰·인증번호 공통 처리가 여러 곳에 복제됨 | 부분 적용 | 검증 코드·로그아웃·갱신 토큰의 SHA-256 hex를 TokenDigest로 통합. PKCE의 Base64url 해시는 별도 유지. Bearer 파싱·메일/비밀번호 재설정의 나머지 중복은 남음. |
| B21 | 좋아요 toggle 알고리즘 세 벌 | 유지 | 좋아요/북마크 토글은 잠금 대상·알림·집계 계약이 달라 단일 generic 서비스로 합치지 않음. 코드 유사성만으로 동작 동일을 가정하지 않음. |
| B22 | 회원가입 엔티티를 연속 두 번 조립함 | 적용 | 회원가입은 인코딩된 비밀번호를 toEntity에 전달하여 User를 한 번만 생성. 선택 동의에 따른 필드 정규화 유지. |
| B23 | domain 서비스가 api DTO·api 서비스에 역의존함 | 미적용 | domain이 api DTO/notification을 참조하는 계층 역전은 남음. 공개 응답·트랜잭션 경계를 함께 옮겨야 하는 구조 변경. |
| B24 | 단순 전달 facade와 실질 업무 facade가 같은 이름으로 혼재 | 유지 | 얇은 facade는 남음. 일부 facade는 실질 조정 책임이 있으므로 두께만으로 전체 제거하지 않음. |
| B25 | 교육 서비스가 범용 Map helper와 JSON 설정의 공용 창고가 됨 | 적용 | map/require/safeFileName/answerDigest를 EducationSupport로 이동. CatalogService를 범용 유틸리티처럼 참조하던 결합 제거. ObjectMapper는 사용처별 설정 차이가 있어 일괄 통합하지 않음. |
| B26 | 수집·모집 서비스에 독립 책임이 과도하게 모임 | 부분 적용 | 수집 파이프라인·문의·이력·교육 실행 예약의 책임을 분리했으나 InfoDiscovery/Recruit/Attachment/UserDirectory 전체 분해는 남음. |
| B27 | 목록 응답 조립마다 반복 조회하는 경로 | 부분 적용 | 게시글 목록 댓글/좋아요/본인 좋아요를 일괄 조회하고 작성자·게시판 fetch graph 적용. 작성자 24명 목록이 4쿼리인 통합 테스트 통과. 모집/스터디/교육 및 익명 프로필의 나머지 조회 최적화는 남음. |
| B28 | 검색·집계가 전체 데이터를 올린 후 메모리에서 수행됨 | 미적용 | 무제한 목록과 메모리 필터링은 남음. 페이지 응답 형태와 FE 사용처를 함께 변경하는 별도 기능 범위. |
| B29 | 초기화와 정기 수집의 작업 순서가 복제됨 | 적용 | 초기/정기 수집의 동일 파이프라인을 한 메서드로 합침. 초기 계정 보장·연구실 export와 job lock은 유지. |
| B30 | 화면 표시·사용자 ID·링크 규칙이 여러 업무에 복제됨 | 미적용 | 이름·URL·정보 카테고리 링크 계산의 소규모 중복은 남음. 정규화 정책이 다른 부분까지 무조건 합치지 않음. |
| B31 | Python 미사용 import 7건 | 적용 | 최초 7개 미사용 Python import 제거. 확장 검사에서 발견한 CTF/OJ 테스트 import 3개도 제거. legacy 스냅샷은 변경하지 않음. |
| B32 | 마이그레이션 테스트가 프로세스 문자 인코딩에 의존함 | 적용 | JavaCompile/Test UTF-8을 명시하고 한글 SQL을 읽는 SiteMigrationTest의 script encoding 지정. 프로세스 외부 JAVA_TOOL_OPTIONS 보정 없이 전체 테스트 통과. |
| B33 | 컴파일이 Git hook 설치까지 수행함 | 적용 | compileJava의 installGitHook 의존 제거. 명시적 설치 작업은 유지하며 빌드가 .git/hooks를 바꾸지 않음. |

## 검증과 한계

| 대상 | 결과 |
|---|---|
| Spring Boot/Java 전체 테스트 | 286개: 283 통과, 0 실패, 3 건너뜀 |
| Spotless | 통과 |
| Python agent | 37 통과, src/tests/scripts Ruff 통과 |
| CTF runtime | 16 통과 |
| OJ runtime | 6 통과 |
| 최초 Python 조사 목록 | 151파일 AST 재검사 통과 |

Java 검증 명령은 `gradlew.bat spotlessJavaApply test spotlessCheck -x installGitHook --console=plain`이다. 외부 dotenv/운영 DB는 로드하지 않는 기존 테스트 설정을 유지했다. 건너뛴 항목은 실제 Redis 전송 1개와 외부 교육 자료·암호화 키가 필요한 2개다. Python은 WSL Ubuntu/Python 3.12의 별도 환경과 저장소 lock을 사용했다. 실제 모델/Hermes 호출, live Kubernetes, 운영 PostgreSQL migration, 이미지 게시·배포는 수행하지 않았다. HTTPX 기반 Starlette TestClient deprecation 경고 1개는 남아 있다.

새 migration은 `V20261201_1200__attachment_cleanup_completion.sql`, `V20261201_1210__education_runtime_leases.sql`이다. 기존 migration이나 데이터를 삭제하지 않았다. 배포 시 정상 Flyway 절차가 선행되어야 한다. 예약의 10분 TTL은 crash 복구용이며 원격 runtime에서 이미 시작된 실행을 취소하는 기능은 아니다.

사용자가 작업 중이던 Judge 커리큘럼 소스 10개는 조사 당시 해시와 비교했다. `JudgeService`는 유틸리티 이동에 필요한 static import 한 줄만 바뀌었고 나머지 소스는 동일하다. 그 외 신규 커리큘럼/마이그레이션 작업은 보존했다. 이번 변경은 commit/push하지 않은 로컬 수정이다.

## 남은 작업 우선순위

1. B10: 테스트 전용 무조건 조회수 증가 경로를 실제 HTTP 정책과 통일.
2. B27/B28: 모집·스터디·교육 목록의 집계 최적화와 공개 페이지 계약 설계.
3. B19/B23/B26: 첨부 정책별 동기화, domain→api 의존, 큰 서비스 책임 분리.
4. B16: CTF/OJ 공통 런타임 패키지의 버전·이미지 공급 구조 정리.
5. B20/B30: 인증 입력/표시 이름/링크 정규화의 남은 중복 정리.

[기계 판독 처리 목록](audits/2026-11-30/remediation.json)과 [검증 수치](audits/2026-11-30/improvements-validation.json)를 별도로 남겼다.
