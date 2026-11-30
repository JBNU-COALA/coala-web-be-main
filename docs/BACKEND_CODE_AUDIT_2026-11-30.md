# 백엔드 중복·미사용·구조 조사 — 2026-11-30

현재 로컬 작업 트리 전체를 대상으로 한 정적 조사 결과다. **33개 정리 항목**을 기록했다. 운영 코드 수정·삭제·배포·DB 변경은 하지 않았다. 기존 저지 커리큘럼 작업 중 변경도 조사 입력에 포함하고 보존했다.

## 조사 범위와 판정 기준

- Java 운영 코드 **384개 파일 / 22,081줄**: 전 파일 AST 파싱, 선언·호출·필드 의존·중복 검색. 메서드 1,345개, 호출/메서드 참조 위치 9,550개, 파싱 오류 0개.
- 관련 Python **151개 파일 / 16,265줄**: 백엔드 60개, agent 52개, CTF 25개, OJ 12개, Jupyter 2개. 테스트·이관 보존본·CTF 템플릿·커리큘럼 생성 스크립트를 포함하므로 전부 운영 서버 코드 수가 아니다.
- 프런트 API 호출부, 배포 manifests, Docker/Compose, DB migration, 테스트를 관련 참조 확인에 사용했다.
- 전 파일 기계 검사는 완료했고, 발견 후보와 실제 기능 경로는 수동 대조했다. **모든 줄을 동일 깊이로 수동 검증했다거나 모든 잠재 결함을 증명했다는 의미는 아니다.**
- Spring/JPA reflection, Lombok 생성 메서드, HTTP 진입점, 이벤트, 스케줄러, bean factory는 일반 호출이 없어도 사용 중일 수 있다. 단순 이름 검색 결과를 미사용 판정으로 사용하지 않았다.
- P1: 먼저 바로잡을 동작/자원 문제. P2: 기능 불일치 또는 주요 구조 부채. P3: 낮은 위험의 정리/중복. 외부 호출·실제 운영 활성 여부를 모르는 API는 **퇴역 후보**로 표시했다.
- 운영 접근 로그, 실 DB의 잔존 데이터, 실제 활성 Argo Application, 컨테이너 실행 상태는 조사하지 않았다. 이 증거가 필요한 항목은 삭제 확정 목록과 분리했다.

## 우선 확인할 결과

| ID | 우선순위 | 항목 | 판정 |
|---|---|---|---|
| B01 | P2 | 북마크 집계가 두 체계에 남아 관리자 응답이 틀림 | 확정 |
| B02 | P1 | 첨부 정리의 보존 기준과 처리 완료 상태가 잘못 연결됨 | 확정 |
| B03 | P2 | 논문 원본과 자료실 복제본의 수정 동기화가 없음 | 확정 |
| B04 | P1 | CTF 실행 대기 동안 회원 행 잠금을 유지함 | 확정 |
| B05 | P2 | CTF 파일 다운로드의 구형 fallback이 새 런타임 계약과 맞지 않음 | 조건부 재현 경로 확정 |
| B06 | P2 | 구형 공개 프로필 모델 4개가 업무 경로에서 고립됨 | 저장소 내 업무 참조 없음 확정 |
| B07 | P3 | 사용하지 않는 성공 응답 추상화가 남아 있음 | 확정 |
| B08 | P3 | 호출되지 않는 repository 메서드 13개 | 운영·테스트 직접 호출 없음 확정 |
| B09 | P3 | 완전히 고립된 helper와 도달 불가능한 검증 분기 | 확정 |
| B10 | P2 | 테스트용 구형 overload가 운영 서비스의 별도 정책을 유지함 | 확정 |
| B11 | P2 | JupyterHub OAuth와 새 notebook gateway가 병존함 | 운영 사용 여부 미확인 |
| B12 | P2 | 구형 Resource API가 Attachment API 옆에 남아 있음 | 제품 호출 없음·외부 사용 미확인 |
| B13 | P2 | AI 실행 진입점 네 계열이 통합되지 않음 | 구조 확정·퇴역 판단 보류 |
| B14 | P2 | 구형 CTF 브리지와 새 Kubernetes 실행기가 함께 남음 | 배포 코드 기준 구형·운영 확인 필요 |
| B15 | P3 | 에이전트 이관 보존본과 원본 사이의 중복·분기 | 확정 |
| B16 | P2 | CTF/OJ 공통 실행 코드가 복제되어 수정 정책이 갈라짐 | 확정 |
| B17 | P2 | 도메인/인스턴스 문의 생성이 복제되고 유형이 ID에 숨음 | 확정 |
| B18 | P2 | 게시글/댓글 변경 이력 저장이 관리자와 일반 서비스에 복제됨 | 확정 |
| B19 | P2 | 첨부 동기화 반복 코드 안에 서로 다른 권한 정책이 섞임 | 확정 |
| B20 | P3 | 인증 토큰·인증번호 공통 처리가 여러 곳에 복제됨 | 확정 |
| B21 | P3 | 좋아요 toggle 알고리즘 세 벌 | 확정 |
| B22 | P3 | 회원가입 엔티티를 연속 두 번 조립함 | 확정 |
| B23 | P2 | domain 서비스가 api DTO·api 서비스에 역의존함 | 확정 |
| B24 | P3 | 단순 전달 facade와 실질 업무 facade가 같은 이름으로 혼재 | 정리 후보 |
| B25 | P2 | 교육 서비스가 범용 Map helper와 JSON 설정의 공용 창고가 됨 | 확정 |
| B26 | P2 | 수집·모집 서비스에 독립 책임이 과도하게 모임 | 확정 |
| B27 | P2 | 목록 응답 조립마다 반복 조회하는 경로 | 정적 호출 경로 확정 |
| B28 | P2 | 검색·집계가 전체 데이터를 올린 후 메모리에서 수행됨 | 확정 |
| B29 | P3 | 초기화와 정기 수집의 작업 순서가 복제됨 | 확정 |
| B30 | P3 | 화면 표시·사용자 ID·링크 규칙이 여러 업무에 복제됨 | 확정 |
| B31 | P3 | Python 미사용 import 7건 | Ruff 확인 |
| B32 | P2 | 마이그레이션 테스트가 프로세스 문자 인코딩에 의존함 | 재현 확인 |
| B33 | P3 | 컴파일이 Git hook 설치까지 수행함 | 확정 |

## 상세 근거

### B01 · 북마크 집계가 두 체계에 남아 관리자 응답이 틀림

**P2 · 동작 불일치 · 확정**

InfoArticleService는 info_article_bookmarks를 추가·삭제하고 COUNT로 응답하지만 InfoArticle.bookmarkCount는 갱신하지 않는다. AdminContentResponse.fromInfo는 여전히 이 구형 필드를 읽고 그것을 likeCount 위치에 넣는다. 회원 화면의 실제 북마크 수와 관리자 응답이 다르며, 좋아요/북마크 의미도 섞인다. increaseBookmarkCount의 직접 호출은 테스트에만 남아 있다.

정리 방향: 관리자 응답도 집계 조회를 사용하고 좋아요/북마크 필드를 명확히 분리한다. 저장 컬럼 제거는 기존 데이터·마이그레이션 의존을 확인한 다음 단계로 한다.

근거:

- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/info/service/InfoArticleService.java:166](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/info/service/InfoArticleService.java:166)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/info/service/InfoArticleService.java:256](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/info/service/InfoArticleService.java:256)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/admin/dto/AdminContentResponse.java:78](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/admin/dto/AdminContentResponse.java:78)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/info/entity/InfoArticle.java:88](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/info/entity/InfoArticle.java:88)

### B02 · 첨부 정리의 보존 기준과 처리 완료 상태가 잘못 연결됨

**P1 · 생명주기 불일치 · 확정**

cleanupDeletedAttachments는 30일 기준을 넘기지만 findCleanupTargets는 deletedAt이 아닌 createdAt으로 조회한다. 60일 전에 올리고 오늘 삭제한 로컬 파일도 다음 정리 실행에서 삭제 대상이 된다. 물리 삭제 후 DELETED 상태를 바꾸지 않아 같은 행이 매일 다시 선택된다. S3 경로는 RoutedFileStorage가 삭제를 생략하므로 매번 같은 무의미한 처리도 반복한다.

정리 방향: DELETED는 deletedAt 기준으로 조회하고 물리 정리 완료를 별도로 표시한다. 수집 첨부의 재수집 방지용 삭제 기록은 보존한다. TEMP와 DELETED의 수명주기를 분리한다.

근거:

- [coala-web-be-main/src/main/java/com/example/coalawebbackend/infra/scheduler/AttachmentCleanupScheduler.java:26](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/infra/scheduler/AttachmentCleanupScheduler.java:26)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/attachment/service/AttachmentService.java:266](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/attachment/service/AttachmentService.java:266)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/attachment/entity/Attachment.java:112](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/attachment/entity/Attachment.java:112)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/infra/storage/RoutedFileStorage.java:22](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/infra/storage/RoutedFileStorage.java:22)

### B03 · 논문 원본과 자료실 복제본의 수정 동기화가 없음

**P2 · 중복 데이터 · 확정**

ResearchCatalogImportService는 자동 관리 논문의 본문·발표 연도를 보강한다. ResearchArchiveImportService는 ArchiveItem이 없을 때만 본문·제목·연도 등을 복사하고, 있으면 잠금을 잡은 뒤 PDF 첨부만 확인한다. managed=true인 복제본조차 원본의 후속 보강을 반영하지 않는다. 사람이 편집한 항목을 보호하는 의도와 자동 관리 항목의 갱신 누락은 구분해야 한다.

정리 방향: 논문 메타데이터의 단일 원본을 두거나, managed 항목에 한해 명시적인 갱신 투영을 구현한다. 사람의 수정·삭제 tombstone은 유지한다.

근거:

- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/ai/service/ResearchCatalogImportService.java:111](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/ai/service/ResearchCatalogImportService.java:111)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/ai/service/ResearchArchiveImportService.java:33](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/ai/service/ResearchArchiveImportService.java:33)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/ai/service/ResearchArchiveImportService.java:50](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/ai/service/ResearchArchiveImportService.java:50)

### B04 · CTF 실행 대기 동안 회원 행 잠금을 유지함

**P1 · 트랜잭션 결합 · 확정**

EducationLearningService.participant가 회원 행을 PESSIMISTIC_WRITE로 잠근다. launch/stop/동적 submit은 같은 @Transactional 범위에서 runtime.call을 기다린다. EducationRuntime의 비-health 요청 제한은 120초이고 launch는 reconcile 호출 후 다시 launch를 호출한다. 느린 실행 서버가 회원의 다른 잠금 기반 요청까지 기다리게 만든다. JudgeService에는 이미 외부 실행 전후를 분리한 TransactionTemplate 구현이 있다.

정리 방향: 저지처럼 사전 상태 예약·커밋 → 외부 실행 → 결과 반영으로 분리하고 중복 실행 방지 키·실패 보정 규칙을 둔다. 단순히 잠금을 삭제해서는 안 된다.

근거:

- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/education/EducationLearningService.java:32](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/education/EducationLearningService.java:32)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/education/EducationLearningService.java:92](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/education/EducationLearningService.java:92)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/education/EducationRuntime.java:46](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/education/EducationRuntime.java:46)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/education/JudgeService.java:128](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/education/JudgeService.java:128)

### B05 · CTF 파일 다운로드의 구형 fallback이 새 런타임 계약과 맞지 않음

**P2 · 레거시 경로 충돌 · 조건부 재현 경로 확정**

EducationLearningService.file은 DB asset이 없으면 EducationRuntime.file로 대체한다. 이 요청은 operation=file, userId=0이다. 현재 coala-ctf/app/server.py는 health 외 요청의 userId>0을 요구하고 file 작업 자체도 지원하지 않는다. DB에 없는 파일을 문제 메타데이터에 유지한 경우 이 fallback은 성공할 수 없다. 모든 운영 파일이 DB에 있으면 이 분기는 관찰되지 않을 수 있다.

정리 방향: 파일 제공의 소유권을 DB asset 경로로 확정해 누락을 명시적으로 처리하거나, 새 런타임에 계약을 함께 구현한다. 구형 브리지용 fallback을 정상 복구 수단처럼 남기지 않는다.

근거:

- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/education/EducationLearningService.java:144](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/education/EducationLearningService.java:144)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/education/EducationRuntime.java:31](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/education/EducationRuntime.java:31)
- [coala-ctf/app/server.py:23](C:/Users/castle/Desktop/project/coala/coala-ctf/app/server.py:23)

### B06 · 구형 공개 프로필 모델 4개가 업무 경로에서 고립됨

**P2 · 미사용 모델 · 저장소 내 업무 참조 없음 확정**

PublicUserProfileRepository를 주입하거나 호출하는 운영·테스트 코드가 없다. PublicUserProfile, PublicUserAward, PublicUserActivityLog는 서로와 이 repository만 참조한다. 실제 회원 디렉터리는 UserDirectoryService가 users를 조회하고 활동은 UserActivityService가 실제 도메인 기록을 조회한다. 다만 @Entity와 Spring Data 스캔 자체는 살아 있으므로 클래스 삭제와 DB 테이블 삭제는 같은 작업이 아니다.

정리 방향: 구형 Java 모델·repository를 제거 대상으로 지정한다. public_user_profiles 및 연관 테이블·기존 V1 마이그레이션은 운영 데이터와 외부 사용 확인 없이 삭제하지 않는다.

근거:

- [coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/profile/repository/PublicUserProfileRepository.java:1](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/profile/repository/PublicUserProfileRepository.java:1)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/profile/entity/PublicUserProfile.java:1](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/profile/entity/PublicUserProfile.java:1)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/profile/entity/PublicUserAward.java:1](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/profile/entity/PublicUserAward.java:1)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/profile/entity/PublicUserActivityLog.java:1](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/profile/entity/PublicUserActivityLog.java:1)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/users/service/UserDirectoryService.java:34](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/users/service/UserDirectoryService.java:34)

### B07 · 사용하지 않는 성공 응답 추상화가 남아 있음

**P3 · 미사용 코드 · 확정**

SuccessCode enum은 상수가 하나도 없고 다른 운영 클래스가 참조하지 않는다. ApiResponse.onSuccess도 호출되지 않는다. 실제 성공 API는 DTO/Map을 직접 반환하고 ApiResponse는 오류 응답에서 사용한다. 따라서 ApiResponse 전체나 ApiResult까지 미사용이라고 지우면 오류 처리가 깨진다.

정리 방향: SuccessCode와 미사용 성공 factory를 우선 정리하고, 오류 응답에 필요한 BaseCode/ErrorCode/ApiResult 경로는 보존한다.

근거:

- [coala-web-be-main/src/main/java/com/example/coalawebbackend/common/enums/SuccessCode.java:1](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/common/enums/SuccessCode.java:1)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/common/response/ApiResponse.java:34](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/common/response/ApiResponse.java:34)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/common/exception/GlobalExceptionHandler.java:18](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/common/exception/GlobalExceptionHandler.java:18)

### B08 · 호출되지 않는 repository 메서드 13개

**P3 · 미사용 코드 · 운영·테스트 직접 호출 없음 확정**

AST 호출 검색과 전체 src 재검색에서 다음 13개가 남는다: StudyRecordRepository.findByDateBetweenOrderByDateDescUpdatedAtDesc; CommentRepository.deleteByPost/backdateTimestamps; CommentLikeRepository.deleteByPost; InfoArticleRepository.existsByPublicationKey/existsByPublicationYearAndTitleIgnoreCaseAndMeta; ServiceInquiryRepository.findAllByOrderByCreatedDateDesc; PostRepository.backdateTimestamps; PostLikeRepository.deleteByPost; ResourceRepository.deleteByPost; PublicUserProfileRepository.existsByGithubHandle/findAllByOrderByIdAsc; UserRepository.findByVerifiedTrue. 삭제 방식이 soft delete로 이동한 뒤 남은 물리 삭제 API와 seed용 시간 변경 API 등이 섞여 있다. 이 목록은 B06과 일부 겹친다.

정리 방향: 외부 reflection 사용이 없는 현재 구조에서 삭제 후보로 묶는다. UserConsentRepository.findByUserIdOrderByIdAsc는 테스트에서 사용되므로 이 13개에 포함하지 않는다.

근거:

- [coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/comment/repository/CommentRepository.java:51](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/comment/repository/CommentRepository.java:51)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/post/repository/PostRepository.java:29](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/post/repository/PostRepository.java:29)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/info/repository/InfoArticleRepository.java:13](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/info/repository/InfoArticleRepository.java:13)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/user/repository/UserRepository.java:27](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/user/repository/UserRepository.java:27)

### B09 · 완전히 고립된 helper와 도달 불가능한 검증 분기

**P3 · 미사용 코드 · 확정**

InfoArticleService.toResponse(InfoArticle) private overload는 호출이 없다. CommentService.getReplies(Long, Long)의 두 인자 overload도 운영·테스트 호출이 없고 실제 facade는 세 인자 버전을 쓴다. User.syncSeedAccount 및 Post.block의 호출도 없다. UserDirectoryService.updateMyProfile은 이메일 변경을 먼저 거절하는데 뒤의 validateUniqueProfileFields는 다시 변경 이메일의 중복을 검사하므로 그 중복 오류 분기는 현 경로에서 도달할 수 없다.

정리 방향: 고립 메서드와 불가능한 이메일 분기를 제거 대상으로 지정한다. PostStatus.BLOCKED 값 자체는 기존 저장 데이터와 조회 규칙이 있을 수 있어 메서드와 별도로 판단한다.

근거:

- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/info/service/InfoArticleService.java:252](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/info/service/InfoArticleService.java:252)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/comment/service/CommentService.java:87](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/comment/service/CommentService.java:87)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/user/entity/User.java:211](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/user/entity/User.java:211)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/post/entity/Post.java:135](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/post/entity/Post.java:135)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/users/service/UserDirectoryService.java:115](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/users/service/UserDirectoryService.java:115)

### B10 · 테스트용 구형 overload가 운영 서비스의 별도 정책을 유지함

**P2 · 레거시 정책 중복 · 확정**

PostService에는 legacyUnconditionalCount를 이용한 무조건 조회수 증가 경로와 ViewCountService를 통과하는 HTTP 경로가 동시에 있다. RecruitService.getRecruit(String), InfoArticleService의 request 없는 상세 조회도 무조건 조회수를 증가시킨다. 컨트롤러는 request를 받는 경로를 사용한다. getArticles(filter,query), AttachmentService.getDownload(id), PostService.getPosts(boardId) 등도 테스트 편의용 overload가 남아 있다. 이름만 같은 호출 검색으로 이를 모두 운영 사용으로 세면 미사용 코드가 숨는다.

정리 방향: 테스트가 실제 공개 서비스 경로를 사용하도록 옮긴 뒤 구형 overload를 정리한다. 테스트 전용 조회 편의와 실제 조회수 정책을 하나의 운영 메서드 안에서 boolean으로 갈라두지 않는다.

근거:

- [coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/post/service/PostService.java:111](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/post/service/PostService.java:111)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/recruit/service/RecruitService.java:78](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/recruit/service/RecruitService.java:78)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/info/service/InfoArticleService.java:80](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/info/service/InfoArticleService.java:80)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/info/controller/InfoArticleController.java:53](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/info/controller/InfoArticleController.java:53)

### B11 · JupyterHub OAuth와 새 notebook gateway가 병존함

**P2 · 퇴역 후보 · 운영 사용 여부 미확인**

Java JupyterController는 /authorize,/token,/userinfo와 /hub/oauth_login 흐름을 제공한다. 현재 gateway/server.py는 /api/users/me/account로 회원을 확인하고 프런트엔드도 /jupyter/api를 사용한다. 하지만 coala-jupyter/helm/values.yaml과 manifests의 기존 JupyterHub Application은 구형 OAuth를 계속 참조한다. 프런트에서 안 보인다는 이유만으로 Java controller를 즉시 삭제할 수 없다.

정리 방향: 실제 활성 Argo Application·Hub 사용 여부를 확인한 뒤 Java OAuth controller, security 허용 경로, Helm 설정, 전용 테스트를 한 단위로 퇴역시킨다. GPU controller는 별도 기능이며 포함하지 않는다.

근거:

- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/education/JupyterController.java:66](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/education/JupyterController.java:66)
- [coala-jupyter/gateway/server.py:17](C:/Users/castle/Desktop/project/coala/coala-jupyter/gateway/server.py:17)
- [coala-jupyter/helm/values.yaml:27](C:/Users/castle/Desktop/project/coala/coala-jupyter/helm/values.yaml:27)
- [coala-k8s-manifests/apps/jupyter/application.yaml:1](C:/Users/castle/Desktop/project/coala/coala-k8s-manifests/apps/jupyter/application.yaml:1)

### B12 · 구형 Resource API가 Attachment API 옆에 남아 있음

**P2 · 퇴역 후보 · 제품 호출 없음·외부 사용 미확인**

ResourceService는 사용자가 전달한 파일 URL/메타데이터를 resources 테이블에 기록한다. AttachmentService는 실제 업로드·검증·대상 연결·삭제를 담당한다. 프런트 resourcesApi는 선언만 있고 사용처가 없으며 업로드 UI는 attachmentsApi를 사용한다. ResourceController와 API smoke 테스트는 여전히 살아 있어 완전한 미사용으로 단정할 수 없다.

정리 방향: 구형 /api/posts/{postId}/resources의 접근 기록과 기존 resources 데이터를 확인한 뒤 호환 종료 여부를 결정한다. 단순 파일명 유사성이 아니라 실제 책임과 데이터 이관 기준으로 통합한다.

근거:

- [coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/resource/service/ResourceService.java:24](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/resource/service/ResourceService.java:24)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/attachment/service/AttachmentService.java:289](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/attachment/service/AttachmentService.java:289)
- [coala-web-fe/src/shared/api/resources.ts:20](C:/Users/castle/Desktop/project/coala/coala-web-fe/src/shared/api/resources.ts:20)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/resource/controller/ResourceController.java:1](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/resource/controller/ResourceController.java:1)

### B13 · AI 실행 진입점 네 계열이 통합되지 않음

**P2 · 기능 병존 · 구조 확정·퇴역 판단 보류**

Java /api/ai/chat의 Spring AI JpuChatService, /api/ai/agent의 HermesAgentService, /api/ai/kora의 KoraHarness, Python coala-agent의 /v1/runs가 병존한다. 연구 조회/대화/모델 호출 범위는 겹치지만 대화 저장·도구·출처 검증·작업 큐 계약은 다르므로 동일 기능이라고 일괄 합치면 안 된다. Java에서 신규 coala-agent를 호출하는 연결은 발견되지 않았고 README에도 미연결이라고 명시되어 있다. Spring AI 의존성은 JpuChatService가 실제 참조하므로 현재 미사용 라이브러리가 아니다.

정리 방향: 사용자 대화·비동기 연구 조회·운영 수집의 책임을 확정하고 사용 없는 공개 진입점부터 종료한다. 활성 경로가 결정되기 전에는 모델 라이브러리나 Redis 대화 저장을 삭제하지 않는다.

근거:

- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/ai/controller/AiController.java:1](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/ai/controller/AiController.java:1)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/ai/service/JpuChatService.java:1](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/ai/service/JpuChatService.java:1)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/ai/kora/KoraController.java:1](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/ai/kora/KoraController.java:1)
- [coala-agent/src/coala_agent/app.py:21](C:/Users/castle/Desktop/project/coala/coala-agent/src/coala_agent/app.py:21)
- [coala-agent/README.md:29](C:/Users/castle/Desktop/project/coala/coala-agent/README.md:29)

### B14 · 구형 CTF 브리지와 새 Kubernetes 실행기가 함께 남음

**P2 · 퇴역 후보 · 배포 코드 기준 구형·운영 확인 필요**

백엔드 infra/ctf-runtime/coala_bridge.py는 ctfplat·SQLite·외부 원본 플랫폼에 결합된 브리지다. 별도 coala-ctf는 Kubernetes 기반 실행기를 제공하고 현재 manifests의 CTF Deployment는 이 이미지를 참조한다. 교육 문서는 여전히 구형 브리지 설치를 안내한다. Java 파일 fallback의 계약 불일치(B05)도 이 이행 잔재와 연결된다.

정리 방향: 현행 배포 기준으로 문서를 정리하고 구형 브리지는 archive/legacy로 명시하거나 제거한다. 실행 가능 운영 예제 두 개를 같은 현행 안내로 두지 않는다.

근거:

- [coala-web-be-main/infra/ctf-runtime/coala_bridge.py:142](C:/Users/castle/Desktop/project/coala/coala-web-be-main/infra/ctf-runtime/coala_bridge.py:142)
- [coala-web-be-main/docs/EDUCATION_AND_EMPLOYMENT.md:30](C:/Users/castle/Desktop/project/coala/coala-web-be-main/docs/EDUCATION_AND_EMPLOYMENT.md:30)
- [coala-k8s-manifests/apps/ctf/deployment.yaml:32](C:/Users/castle/Desktop/project/coala/coala-k8s-manifests/apps/ctf/deployment.yaml:32)

### B15 · 에이전트 이관 보존본과 원본 사이의 중복·분기

**P3 · 의도된 중복/이관 부채 · 확정**

선정 확장자와 Dockerfile의 줄바꿈 정규화 해시 비교에서 저장소 간 동일 파일 그룹 37개를 찾았다. 이 중 34개는 백엔드와 coala-agent/legacy 사이 보존본, 1개는 update-deployment-image.py, 2개는 CTF/OJ 공통 파일이다. legacy의 build-hermes-knowledge.py, review-hermes-content.py, test_knowledge.py는 이미 원본과 달라졌다. migration 문서는 legacy를 보존본, 백엔드를 현재 수정 기준으로 명확히 지정한다. 따라서 두 워커가 실제 동시에 실행된다는 증거는 아니다.

정리 방향: 보존본을 현행 코드로 오인하지 않게 기준 커밋과 실행 기준을 유지한다. 이미지 빌드·마운트·배포 참조 이관을 끝낸 뒤 중복을 제거한다. 양쪽을 임의로 동기화하거나 둘 중 하나를 지금 삭제하지 않는다.

근거:

- [coala-agent/docs/migration.md:5](C:/Users/castle/Desktop/project/coala/coala-agent/docs/migration.md:5)
- [coala-web-be-main/scripts/build-hermes-knowledge.py:1](C:/Users/castle/Desktop/project/coala/coala-web-be-main/scripts/build-hermes-knowledge.py:1)
- [coala-agent/legacy/scripts/build-hermes-knowledge.py:1](C:/Users/castle/Desktop/project/coala/coala-agent/legacy/scripts/build-hermes-knowledge.py:1)

### B16 · CTF/OJ 공통 실행 코드가 복제되어 수정 정책이 갈라짐

**P2 · 중복 구현 · 확정**

auth.py와 sandbox_start.py는 두 저장소에서 동일하다. sandbox.py의 execute/upload/Sandboxes도 대체로 복제됐지만 CTF는 원자적 파일 교체·readinessProbe·삭제 완료 대기가 추가됐고 OJ는 별도 버전을 유지한다. 각 제품의 필요 차이는 정당할 수 있으나 공통 프로토콜·자원 정리 수정은 두 곳을 점검해야 한다.

정리 방향: HMAC 검증·공통 exec 전송 등 정말 같은 부분만 버전 고정된 공통 패키지 또는 계약 테스트로 관리한다. CTF와 OJ의 서로 다른 수명주기 정책은 명시적으로 분리한다.

근거:

- [coala-ctf/app/auth.py:1](C:/Users/castle/Desktop/project/coala/coala-ctf/app/auth.py:1)
- [coala-oj/app/auth.py:1](C:/Users/castle/Desktop/project/coala/coala-oj/app/auth.py:1)
- [coala-ctf/app/sandbox.py:39](C:/Users/castle/Desktop/project/coala/coala-ctf/app/sandbox.py:39)
- [coala-oj/app/sandbox.py:36](C:/Users/castle/Desktop/project/coala/coala-oj/app/sandbox.py:36)

### B17 · 도메인/인스턴스 문의 생성이 복제되고 유형이 ID에 숨음

**P2 · 중복 구현 · 확정**

DomainApplicationService.createInquiry와 InstanceApplicationService.createInquiry는 같은 본문이다. 조회도 ID prefix만 달라진다. 수정은 별도 ServiceInquiryManagementService가 담당하므로 문의 한 기능의 생성·조회·수정이 세 서비스로 흩어져 있다. 유형 구분은 dom-inq-/inq- 문자열에 의존한다.

정리 방향: 문의 생성·조회·수정을 하나의 업무 서비스로 옮기고 유형을 명시적 값으로 관리한다. 기존 ID와 URL 호환은 유지한다.

근거:

- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/services/service/DomainApplicationService.java:87](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/services/service/DomainApplicationService.java:87)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/services/service/InstanceApplicationService.java:91](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/services/service/InstanceApplicationService.java:91)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/services/service/ServiceInquiryManagementService.java:21](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/services/service/ServiceInquiryManagementService.java:21)

### B18 · 게시글/댓글 변경 이력 저장이 관리자와 일반 서비스에 복제됨

**P2 · 중복 구현 · 확정**

ModerationService.savePostHistory와 PostService.saveHistory, ModerationService.saveCommentHistory와 CommentService.saveHistory의 본문이 각각 동일하다. 이력 필드가 바뀌면 관리자와 작성자 경로를 따로 고쳐야 한다.

정리 방향: 전용 콘텐츠 이력 저장 서비스로 모으고 변경 전/후 어느 시점의 상태를 기록하는지는 호출부에서 명확히 전달한다.

근거:

- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/moderation/service/ModerationService.java:256](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/moderation/service/ModerationService.java:256)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/post/service/PostService.java:221](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/post/service/PostService.java:221)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/moderation/service/ModerationService.java:268](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/moderation/service/ModerationService.java:268)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/comment/service/CommentService.java:161](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/comment/service/CommentService.java:161)

### B19 · 첨부 동기화 반복 코드 안에 서로 다른 권한 정책이 섞임

**P2 · 중복 구현/정책 분산 · 확정**

syncPostAttachments와 syncInfoArticleAttachments는 목록 정규화→현재 목록→삭제 표시→활성화 순서를 복제한다. validateAttachable은 기존 게시글 첨부에도 업로더 일치를 먼저 요구하지만 InfoArticle/Archive는 같은 대상의 ACTIVE 첨부를 먼저 허용한다. 이는 관리자 편집 등의 정책 차이일 수 있으므로 단순 문자열 치환 통합은 위험하다. 대상별 조회 repository가 AttachmentService 한 곳에 집중된다.

정리 방향: 공통 목록 동기화 알고리즘과 대상별 접근 정책을 분리한다. 기존·신규 첨부, 소유자·관리자 조합을 검증하면서 통합한다.

근거:

- [coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/attachment/service/AttachmentService.java:124](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/attachment/service/AttachmentService.java:124)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/attachment/service/AttachmentService.java:156](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/attachment/service/AttachmentService.java:156)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/attachment/service/AttachmentService.java:369](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/attachment/service/AttachmentService.java:369)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/attachment/service/AttachmentService.java:384](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/attachment/service/AttachmentService.java:384)

### B20 · 인증 토큰·인증번호 공통 처리가 여러 곳에 복제됨

**P3 · 중복 구현 · 확정**

EmailVerificationCodeStore/LogoutTokenStore/RefreshTokenStore의 SHA-256 hex hash 본문은 동일하다. AuthController/JwtAuthenticationFilter의 bearer 추출도 동일하다. EmailVerificationService/PasswordResetService는 이메일 정규화·조회·6자리 코드 생성을 복제한다. 이메일 인증과 비밀번호 초기화 저장도 동일 클래스로 묶였지만 save/validate/delete가 prefix별로 복제되어 있다.

정리 방향: 해시 표현과 토큰 추출 같은 순수 함수, purpose를 명시한 일회용 코드 저장을 공유한다. 키 prefix·만료·동작 차이는 유지하고 Jupyter PKCE의 Base64url digest까지 hex hash로 바꾸지 않는다.

근거:

- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/auth/service/EmailVerificationCodeStore.java:68](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/auth/service/EmailVerificationCodeStore.java:68)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/common/jwt/LogoutTokenStore.java:43](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/common/jwt/LogoutTokenStore.java:43)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/common/jwt/RefreshTokenStore.java:43](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/common/jwt/RefreshTokenStore.java:43)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/auth/controller/AuthController.java:96](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/auth/controller/AuthController.java:96)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/auth/service/EmailVerificationService.java:58](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/auth/service/EmailVerificationService.java:58)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/auth/service/PasswordResetService.java:46](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/auth/service/PasswordResetService.java:46)

### B21 · 좋아요 toggle 알고리즘 세 벌

**P3 · 중복 구현 · 확정**

PostLikeService, CommentLikeService, InfoArticleService.toggleLike가 조회/기존 삭제/새 저장 및 flush/중복 오류 변환/count 패턴을 반복한다. 대상별 알림 유무는 다르다. 비슷한 코드라는 이유만으로 관계 엔티티·테이블을 합칠 필요는 없지만 경합 처리 변경이 세 곳에 전파되어야 한다.

정리 방향: 동시 요청과 중복 처리에 대한 공통 계약 테스트부터 맞추고 필요한 경우 작은 공통 실행 helper를 추출한다. 알림과 대상별 권한은 각 업무에 둔다.

근거:

- [coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/postlike/service/PostLikeService.java:26](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/postlike/service/PostLikeService.java:26)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/commentlike/service/CommentLikeService.java:24](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/commentlike/service/CommentLikeService.java:24)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/info/service/InfoArticleService.java:186](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/info/service/InfoArticleService.java:186)

### B22 · 회원가입 엔티티를 연속 두 번 조립함

**P3 · 불필요한 변환 · 확정**

UserCreateRequest.toEntity가 전체 회원을 만든 뒤 UserFacade.createUser가 비밀번호 해시를 넣기 위해 거의 모든 필드를 다시 복사해 새 User를 만든다. 새 회원 필드를 추가할 때 두 builder를 함께 수정해야 한다. 현재 필드 유실을 주장하는 것은 아니지만 이중 매핑 자체는 불필요하다.

정리 방향: 비밀번호 해시를 받는 단일 생성 경로를 두거나 가입 command→User 변환을 한 곳으로 모은다. 선택 정보 동의에 따른 lab/linkedin 제외 규칙은 보존한다.

근거:

- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/user/dto/UserCreateRequest.java:101](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/user/dto/UserCreateRequest.java:101)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/user/facade/UserFacade.java:28](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/user/facade/UserFacade.java:28)

### B23 · domain 서비스가 api DTO·api 서비스에 역의존함

**P2 · 계층 결합 · 확정**

Attachment/Board/Comment/CommentLike/Post/PostLike/Resource/SignupConsent 등 8개 domain 서비스가 api 패키지 타입을 import한다. 특히 CommentService/PostLikeService는 api.notification.service.NotificationService까지 호출한다. API가 domain을 호출하고 domain이 API 구현을 다시 알아야 하므로 현재 이름의 계층 분리가 실제 의존 방향과 맞지 않는다. 생성자 필드 그래프에서 서비스 빈 간 순환은 확인되지 않았으며, 엔티티 양방향 연관을 빈 순환으로 오인하지 않았다.

정리 방향: 현재 domain 서비스가 실제 application service라면 그 위치/명칭을 맞추거나, command/result와 알림 port를 안쪽 계층으로 옮긴다. 모든 DTO를 기계적으로 복제하는 방식은 피한다.

근거:

- [coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/comment/service/CommentService.java:8](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/comment/service/CommentService.java:8)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/postlike/service/PostLikeService.java:3](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/postlike/service/PostLikeService.java:3)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/user/service/SignupConsentService.java:3](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/user/service/SignupConsentService.java:3)

### B24 · 단순 전달 facade와 실질 업무 facade가 같은 이름으로 혼재

**P3 · 불필요한 계층 · 정리 후보**

BoardFacade의 getBoards/getBoard는 단순 전달이고 생성·수정·삭제도 사용자 조회 후 서비스 호출이다. PostLikeFacade도 같은 형태다. 반면 AuthFacade는 토큰 발급·회전 등 실질 업무 조합을 수행하고 GithubActivityFacade는 외부 조회·캐시를 구현한다. 모든 facade를 동일 규칙으로 유지하거나 일괄 제거할 근거가 없다.

정리 방향: 사용자 해석을 한 경계로 모은 뒤 단순 forwarding facade만 줄인다. 트랜잭션 경계와 업무 오케스트레이션이 있는 facade는 책임에 맞게 유지한다.

근거:

- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/board/facade/BoardFacade.java:30](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/board/facade/BoardFacade.java:30)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/postlike/facade/PostLikeFacade.java:1](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/postlike/facade/PostLikeFacade.java:1)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/auth/facade/AuthFacade.java:1](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/auth/facade/AuthFacade.java:1)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/github/facade/GithubActivityFacade.java:1](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/github/facade/GithubActivityFacade.java:1)

### B25 · 교육 서비스가 범용 Map helper와 JSON 설정의 공용 창고가 됨

**P2 · 계층 결합/비정형 계약 · 확정**

EducationCatalogService.map/require/safeFileName 등을 EducationLearningService, EducationAssetService, EducationAdministrationService, JudgeService, EducationInstanceContract가 가져간다. 저지 기능도 카탈로그 업무 서비스의 static 함수에 의존한다. 반환형 Object/Map<String,Object>와 문자열 필드 키가 많아 응답 변경을 컴파일러가 충분히 확인하지 못한다. 별도로 운영 코드 15곳에서 ObjectMapper를 직접 만들며 unknown-property/date module 설정도 서로 다르다.

정리 방향: 범용 검증·파일명·응답 타입은 업무 카탈로그에서 분리한다. 계약이 안정된 응답부터 record DTO로 바꾸고 JSON mapper는 목적별로 명시적으로 구성한다. 외부 입력용 strictness 차이를 무조건 없애지 않는다.

근거:

- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/education/EducationCatalogService.java:212](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/education/EducationCatalogService.java:212)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/education/JudgeService.java:3](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/education/JudgeService.java:3)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/education/EducationInstanceContract.java:28](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/education/EducationInstanceContract.java:28)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/education/EducationJson.java:10](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/education/EducationJson.java:10)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/ai/service/ResearchCatalogImportService.java:36](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/ai/service/ResearchCatalogImportService.java:36)

### B26 · 수집·모집 서비스에 독립 책임이 과도하게 모임

**P2 · 과도한 책임 · 확정**

InfoDiscoveryImportService는 672줄로 파일 탐색, import, 학과 공지 검증, URL/출처 검증, 이미지 선택, 연구실 export, published-index export, 원자적 파일 쓰기를 함께 맡는다. RecruitService 484줄은 모집 CRUD, 댓글, 신청/승인, 북마크, 역할 정원, 스터디 생성 및 응답 조립까지 맡는다. AttachmentService 413줄, UserDirectoryService 369줄도 대상 정책·입력 정규화·출력 조합이 섞인다. 줄 수 자체가 결함이라는 뜻은 아니다.

정리 방향: 수집은 입력 검증/저장/export로, 모집은 모집/지원 결정/문의/북마크 등 실제 변경 이유를 기준으로 분리한다. 파일을 잘게 나누기만 하고 기존 다중 책임을 유지하는 추출은 피한다.

근거:

- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/ai/service/InfoDiscoveryImportService.java:43](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/ai/service/InfoDiscoveryImportService.java:43)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/recruit/service/RecruitService.java:42](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/recruit/service/RecruitService.java:42)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/attachment/service/AttachmentService.java:38](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/attachment/service/AttachmentService.java:38)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/users/service/UserDirectoryService.java:26](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/users/service/UserDirectoryService.java:26)

### B27 · 목록 응답 조립마다 반복 조회하는 경로

**P2 · 불필요한 작업 · 정적 호출 경로 확정**

PostService.getPosts는 게시물마다 댓글 count, 좋아요 count, 로그인 시 내 좋아요 exists를 호출한다. RecruitService.toPostResponse는 목록의 각 모집마다 댓글 전체를 조회한다. StudyService.toRecord도 각 기록마다 사진을 조회하고 EducationCatalogService.subjects/courses는 항목마다 강좌 수·진도를 조회한다. 실제 SQL 수는 영속성 컨텍스트·데이터 크기에 달리지만 명시적 repository 호출 반복은 확정된다. InfoArticleService.toListResponses에는 이미 batch 집계·첨부 조회 구현이 있어 재사용할 접근법이 있다.

정리 방향: 목록과 상세 응답을 분리하고 ID 목록별 일괄 집계·사진/댓글 로드를 적용한다. 데이터 크기별 query-count 검증을 추가한다.

근거:

- [coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/post/service/PostService.java:174](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/domain/post/service/PostService.java:174)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/recruit/service/RecruitService.java:306](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/recruit/service/RecruitService.java:306)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/study/StudyService.java:203](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/study/StudyService.java:203)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/education/EducationCatalogService.java:35](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/education/EducationCatalogService.java:35)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/info/service/InfoArticleService.java:263](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/info/service/InfoArticleService.java:263)

### B28 · 검색·집계가 전체 데이터를 올린 후 메모리에서 수행됨

**P2 · 불필요한 작업 · 확정**

InfoArticleService.getArticles/ArchiveItemService.getItems/RecruitService.getRecruits는 DB 목록을 받은 후 문자열 검색·필터/정렬한다. UserActivityService.getOverview는 여러 도메인의 이력을 전부 모아 정렬하고 count를 반복 계산한다. EducationLearningService.scoreboard 및 EducationAdministrationService.learners도 전체 풀이·제출·진도를 메모리에 올린다. 현재 데이터량에서 느리다고 측정한 것은 아니며 성장에 비례하는 처리 경로다.

정리 방향: 검색 조건·페이지·집계를 repository 쿼리로 옮기고 대시보드 요약과 상세 이력 페이지를 분리한다. 기존 정렬과 필터 의미를 먼저 고정한다.

근거:

- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/info/service/InfoArticleService.java:63](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/info/service/InfoArticleService.java:63)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/archive/service/ArchiveItemService.java:42](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/archive/service/ArchiveItemService.java:42)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/users/service/UserActivityService.java:59](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/users/service/UserActivityService.java:59)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/education/EducationLearningService.java:76](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/education/EducationLearningService.java:76)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/education/EducationAdministrationService.java:27](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/education/EducationAdministrationService.java:27)

### B29 · 초기화와 정기 수집의 작업 순서가 복제됨

**P3 · 중복 구현 · 확정**

InfoDiscoveryScheduler.initializeDiscovery와 importDiscoveries는 import→research→media→archive→knowledge→export→review→snapshot→receipt 순서를 각각 나열한다. 초기화에 필요한 계정 생성·연구실 export 외에는 동일하다. 새 단계 추가나 순서 조정 때 한쪽만 갱신될 여지가 있다.

정리 방향: 공통 수집 파이프라인 메서드를 추출하고 초기화 전용 단계만 앞에 둔다. cluster job lock과 각 서비스의 트랜잭션 의미는 유지한다.

근거:

- [coala-web-be-main/src/main/java/com/example/coalawebbackend/infra/scheduler/InfoDiscoveryScheduler.java:34](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/infra/scheduler/InfoDiscoveryScheduler.java:34)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/infra/scheduler/InfoDiscoveryScheduler.java:59](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/infra/scheduler/InfoDiscoveryScheduler.java:59)

### B30 · 화면 표시·사용자 ID·링크 규칙이 여러 업무에 복제됨

**P3 · 중복 정책 · 확정**

CommentFacade/PostFacade의 parseUserId는 동일하고 InfoArticleService/RecruitService에도 같은 목적의 처리가 있다. displayName/defaultIfBlank/normalizeUrl/normalizeBlank 등이 여러 서비스와 User 엔티티에 퍼져 있다. NotificationService와 InterestNotificationService는 정보공유 분류→11/12/13/14 URL 번호를 각각 하드코딩한다. 다만 익명 게시판이나 학습자 표시 이름처럼 의도적으로 다른 정책은 합치면 안 된다.

정리 방향: 같은 계약의 principal 파싱·정보공유 route·기본 표시 규칙만 공통화한다. 익명성·fallback 차이는 별도 정책으로 남긴다.

근거:

- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/comment/facade/CommentFacade.java:42](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/comment/facade/CommentFacade.java:42)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/post/facade/PostFacade.java:62](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/post/facade/PostFacade.java:62)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/notification/service/NotificationService.java:203](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/notification/service/NotificationService.java:203)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/notification/service/InterestNotificationService.java:69](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/notification/service/InterestNotificationService.java:69)
- [coala-web-be-main/src/main/java/com/example/coalawebbackend/api/users/service/UserDirectoryService.java:217](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/main/java/com/example/coalawebbackend/api/users/service/UserDirectoryService.java:217)

### B31 · Python 미사용 import 7건

**P3 · 미사용 코드 · Ruff 확인**

CTF app/ctf.py의 asyncio, CTF/OJ app/sandbox.py의 os, 백엔드 scripts/setup-local-object-storage.py의 os, upgrade-collected-images.py의 sys, infra/media/test_quality.py의 Mock, test_worker.py의 sqlite3가 미사용이다. F811/F841은 이번 선택 범위에서 검출되지 않았다. legacy 보존본을 일괄 수정하지 않기 위해 lint 실행 범위에서는 제외했다.

정리 방향: 현행 소스의 import만 제거한다. 테스트 파일 2건을 운영 코드 결함으로 과장하지 않는다.

근거:

- [coala-ctf/app/ctf.py:1](C:/Users/castle/Desktop/project/coala/coala-ctf/app/ctf.py:1)
- [coala-ctf/app/sandbox.py:4](C:/Users/castle/Desktop/project/coala/coala-ctf/app/sandbox.py:4)
- [coala-oj/app/sandbox.py:4](C:/Users/castle/Desktop/project/coala/coala-oj/app/sandbox.py:4)
- [coala-web-be-main/scripts/setup-local-object-storage.py:3](C:/Users/castle/Desktop/project/coala/coala-web-be-main/scripts/setup-local-object-storage.py:3)

### B32 · 마이그레이션 테스트가 프로세스 문자 인코딩에 의존함

**P2 · 검증 환경 결합 · 재현 확인**

첫 전체 Gradle test에서 SiteMigrationTest의 공지→notice 매핑이 null로 실패했다. SQL 파일 및 컴파일된 테스트 클래스에 올바른 UTF-8 한글이 있는 것을 확인했다. JAVA_TOOL_OPTIONS=-Dfile.encoding=UTF-8을 명시한 동일 테스트는 통과했다. 테스트의 ResourceDatabasePopulator에 SQL encoding 명시가 없다. 이 결과만으로 운영 PostgreSQL 마이그레이션이 잘못됐다고 결론 내릴 수 없다.

정리 방향: 한국어 SQL을 읽는 migration 테스트에 UTF-8을 명시하고 Java compile/test 인코딩도 재현 가능하게 고정한다. SQL 이름 매핑을 임의로 바꾸는 방식으로 고치지 않는다.

근거:

- [coala-web-be-main/src/test/java/com/example/coalawebbackend/site/SiteMigrationTest.java:23](C:/Users/castle/Desktop/project/coala/coala-web-be-main/src/test/java/com/example/coalawebbackend/site/SiteMigrationTest.java:23)
- [coala-web-be-main/build.gradle:75](C:/Users/castle/Desktop/project/coala/coala-web-be-main/build.gradle:75)

### B33 · 컴파일이 Git hook 설치까지 수행함

**P3 · 불필요한 빌드 결합 · 확정**

compileJava가 installGitHook와 spotlessCheck에 의존한다. installGitHook는 .git/hooks로 pre-commit을 복사하므로 단순 테스트·컴파일에도 개발자 Git 설정 변경이 결합되어 있다. 특히 worktree의 .git은 디렉터리가 아닐 수 있다. 이번 조사는 코드·hook을 보존하려고 test에 -x installGitHook를 지정했고 spotlessCheck는 별도 실행했다.

정리 방향: Git hook 설치는 명시적 개발환경 setup 작업으로 분리한다. 형식 검증은 CI/check에 연결하되 프로젝트에서 요구하는 검사 자체를 없애지는 않는다.

근거:

- [coala-web-be-main/build.gradle:123](C:/Users/castle/Desktop/project/coala/coala-web-be-main/build.gradle:123)
- [coala-web-be-main/build.gradle:129](C:/Users/castle/Desktop/project/coala/coala-web-be-main/build.gradle:129)

## 중복으로 보이지만 일괄 삭제하면 안 되는 것

- **Spring 자동 진입점**: controller, configuration, scheduler, @EventListener/@TransactionalEventListener, WebSocket callback, JPA @PrePersist. 예를 들어 ChatEventBridge.publishTyping은 일반 메서드 호출이 없어도 이벤트로 실행된다.
- **LocalFileStorage / CollectedObjectStorage / RoutedFileStorage**: 서로 다른 저장 매체와 라우팅 구현이다. RoutedFileStorage는 조건부 @Primary로 주입된다. 참조 이름이 없다는 이유로 제거하면 S3 경로가 깨진다.
- **InfoArticle bookmark toggle / Kora bookmark PUT**: UI의 toggle과 멱등 저장은 계약이 다르다. 하나를 그대로 다른 것으로 바꾸면 재시도 동작이 달라진다.
- **CTF / OJ / Jupyter 실행기**: 문제 검증·컴파일 채점·지속 노트북의 수명주기와 권한이 다르다. 공통 저수준 코드만 통합 대상으로 본다.
- **GPU 비활성 기능**: 설정으로 중지되어도 회원 작업 기록과 복구 경로가 남아 있으므로 미사용 코드와 같지 않다.
- **기존 Flyway SQL**: 현재 엔티티가 쓰지 않는 테이블이 있어도 이미 적용된 migration을 삭제/수정하는 근거가 되지 않는다.
- **테스트용 repository 조회**: UserConsentRepository.findByUserIdOrderByIdAsc는 운영 호출이 없어도 회귀 테스트에서 실제 사용한다.
- **엔티티 양방향 참조**: RecruitPost↔RecruitRole, PublicUserProfile↔하위 엔티티가 정적 필드 SCC로 나온다. 전자는 정상 모델 관계이며 Spring bean 순환으로 보고하지 않았다.
- **JSON parser 설정과 표시 이름**: 외부 계약별 unknown-property 정책과 익명/학습자 이름 정책은 다를 수 있다. 같은 모양의 함수라는 이유만으로 통일하지 않는다.

## 권장 정리 순서

1. B02/B04의 파일 생명주기·장기 잠금, B01/B03/B05의 실제 계약 불일치를 먼저 고친다. 기존 동작을 보호하는 회귀 검증과 함께 처리한다.
2. B06~B10/B31의 미사용 Java 코드와 Python import를 정리한다. 테스트에서만 쓰는 overload는 테스트를 실제 경로로 옮긴 뒤 제거한다. DB 컬럼/테이블 변경은 별도다.
3. B17~B22/B29~B30의 공통 로직을 작은 단위로 합친다. 권한·idempotency·트랜잭션 차이는 명시적으로 유지한다.
4. B23~B28의 계층·조회 구조를 업무별로 개선한다. 불필요한 DTO·추상 클래스가 새로 늘어나지 않도록 책임을 먼저 정한다.
5. B11~B16의 구형 API/브리지/이관 보존본은 실제 배포와 사용 기록을 확인한 뒤 종료한다. 현재 정적 조사만으로 일괄 삭제하지 않는다.
6. B32/B33의 검증 재현성과 빌드 부수효과를 정리한다.

## 검증 결과

**최종 전체 테스트: 276개 중 273개 통과, 실패 0개, 3개 건너뜀.** UTF-8을 명시한 재실행 결과이며 전체 검증 기록은 [validation.json](audits/2026-11-30/validation.json)에 보관했다. 조사 중 실제 모델/API 과금 호출이나 운영 애플리케이션 기동은 하지 않았다.

- 초기 전체 테스트: `gradlew.bat test -x spotlessCheck -x installGitHook --console=plain` → **276개, 통과 272, 실패 1, skip 3**. 실패: SiteMigrationTest:48, 기대 notice / 실제 null.
- UTF-8 명시 후 해당 테스트: **통과**. `JAVA_TOOL_OPTIONS=-Dfile.encoding=UTF-8`을 해당 명령 프로세스에만 적용. 시스템 설정·소스 수정 없음.
- UTF-8 명시 후 전체 재실행: **273개 통과 / 실패 0개 / skip 3개**. Redis 실연결 테스트 1개와 외부 교육 배포자료가 필요한 테스트 2개는 건너뛰었다.
- `gradlew.bat spotlessCheck --console=plain` → **통과**.
- Python AST: **151개 파싱 성공**. Ruff `F401,F811,F841` 선택 검사: **미사용 import 7건**, 그 외 선택 규칙 검출 0. 이 결과는 전체 Python 테스트 통과를 뜻하지 않는다.
- Python 통합 테스트, 실제 Redis/PostgreSQL/Kubernetes/모델 공급자 연동은 실행하지 않았다. Python 분석용 tree-sitter/Ruff는 임시 디렉터리에만 설치했다.

## 조사 산출물

- [전체 소스 목록·파일 해시](audits/2026-11-30/source-inventory.csv): 535개 행. 검사 깊이와 테스트/보존본 여부 포함.
- [판정된 33개 항목](audits/2026-11-30/findings.json): 경로·줄 번호·조치 방향.
- [정적 후보와 동일 메서드 본문](audits/2026-11-30/static-candidates.json): raw 후보에는 자동 진입점 등 오탐이 포함된다. 삭제 목록이 아니다. 100자 이상 본문 기준 공백 정규화 일치 11그룹.
- [Python lint 세부 결과](audits/2026-11-30/python-lint.json): 검사 규칙·위치 포함.
- [검증·저장소 커밋 기준](audits/2026-11-30/validation.json): 로컬 미커밋 파일 기준은 source-inventory의 해시로 식별.
- [동일 파일 37그룹](audits/2026-11-30/duplicate-files.json): 줄바꿈 정규화 SHA-256 기준. 선정 확장자 및 Dockerfile 대상이며 모든 리소스 중복을 뜻하지 않는다.
