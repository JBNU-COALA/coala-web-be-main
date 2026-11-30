# 불편사항·개선 제안 API

기본 경로 `/api/feedback`. 모든 요청에 `Authorization: Bearer <accessToken>` 필요.
이메일 인증을 완료한 회원 대상. 작성자는 본인 접수만 조회하며, 관리자 중 **SUPER_ADMIN만** 전체 조회·답변·상태 변경 가능하다. STAFF는 다른 회원의 접수·첨부를 볼 수 없다. 서버가 현재 DB 역할로 검증한다.
접수글은 공개 게시판/검색에 포함되지 않는다. 접수 응답은 `Cache-Control: private, no-store`이며 프론트에서도 본문·첨부를 localStorage나 공용 캐시에 저장하지 않는다.

## 분류와 상태

- category: `BUG` 오류 신고 / `INCONVENIENCE` 불편사항 / `SUGGESTION` 개선 제안
- status: `RECEIVED` 접수 / `REVIEWING` 검토 중 / `IN_PROGRESS` 진행 중 / `COMPLETED` 완료 / `ON_HOLD` 보류
- 제목 1~100자, 본문 1~10,000자, 답변 최대 10,000자. 공백만 있는 제목·본문은 불가.
- 이미지/파일 최대 5개. 기본 업로드 한도는 파일당 10MiB이며 서버 설정에 따라 달라질 수 있다.

## 엔드포인트

| 메서드 | 경로 | 설명 |
|---|---|---|
| GET | `/api/feedback?page=0` | 내 접수 목록 (30개, 최신순) |
| GET | `/api/feedback?manage=true&page=0&status=RECEIVED` | 최고관리자 전체 접수 목록. status 생략 시 전체 |
| GET | `/api/feedback/{id}` | 본인 또는 최고관리자 상세 조회 |
| POST | `/api/feedback` | 신규 접수. 201 + Detail |
| POST | `/api/feedback/attachments` | multipart `file` 비공개 업로드. 201 + Attachment |
| PATCH | `/api/feedback/{id}` | 최고관리자 답변·상태 변경. 200 + Detail |
| GET | `/api/attachments/{attachmentId}/download` | 인증 헤더를 포함한 파일 다운로드 |

`page`는 0부터 시작한다. 내 접수 목록에서 status는 사용하지 않는다.

## 신규 접수 요청

```json
{
  "category": "BUG",
  "title": "모바일에서 버튼이 눌리지 않아요",
  "content": "## 발생 상황\n로그인 후 버튼을 누르면 반응이 없습니다.",
  "attachmentIds": [123]
}
```

content는 기존 게시글 편집기의 Markdown 문자열을 전달하면 된다. 파일은 반드시 **접수 전용 업로드 API**로 올린 뒤 attachmentId를 전달한다. 일반 공개 업로드 파일, 다른 사용자의 파일, 이미 접수에 사용된 파일은 거절한다. 첨부가 없으면 빈 배열 또는 생략 가능.

## 목록 응답

```json
{
  "items": [{
    "id": 1, "authorId": 42, "authorName": "홍길동",
    "category": "BUG", "title": "모바일에서 버튼이 눌리지 않아요",
    "status": "RECEIVED", "createdAt": "2026-11-30T01:00:00Z",
    "updatedAt": "2026-11-30T01:00:00Z"
  }],
  "hasNext": false
}
```

## 상세 응답 (Detail)

```json
{
  "feedback": {
    "id": 1, "authorId": 42, "authorName": "홍길동",
    "category": "BUG", "title": "모바일에서 버튼이 눌리지 않아요",
    "status": "RECEIVED", "createdAt": "2026-11-30T01:00:00Z",
    "updatedAt": "2026-11-30T01:00:00Z"
  },
  "content": "## 발생 상황\n로그인 후 버튼을 누르면 반응이 없습니다.",
  "reply": null, "respondedBy": null, "respondedAt": null,
  "version": 0,
  "attachments": [{
    "attachmentId": 123, "originalName": "screenshot.png",
    "contentType": "image/png", "fileSize": 12345,
    "url": "/media/attachments/123/download", "status": "ACTIVE"
  }]
}
```

업로드 응답은 attachments 배열의 단일 객체 형식이며 status는 `TEMP`다. 미접수 TEMP 파일은 업로더 본인만 조회 가능하고, 접수 이후에는 작성자·최고관리자만 조회 가능하다.

## 최고관리자 답변

```json
{ "status": "COMPLETED", "reply": "모바일 버튼 오류를 수정했습니다.", "version": 0 }
```

PATCH는 현재 상세 조회에서 받은 version을 반드시 전달한다. 성공 응답의 새 version으로 화면 상태를 갱신한다. 완료·보류 상태는 공백이 아닌 답변이 필수다. 그 외 상태는 답변 없이 변경 가능하다. 답변은 한 개이며 수정 시 대체된다. 작성자 수정·삭제와 댓글 API는 이 기능에 포함되지 않는다. 새 접수는 인증된 최고관리자들에게, 답변·상태 변경은 작성자에게 기존 알림 API로 전달된다. 본인 행동 및 변경 없는 저장은 알림을 만들지 않는다.

## 비공개 파일 표시/다운로드

반환된 URL을 일반 `<img src>`나 `<a href>`에 바로 넣으면 JWT 인증 헤더가 붙지 않는다. 인증이 설정된 기존 axios client로 blob을 받고 임시 객체 URL을 사용한다.

```ts
const { data } = await client.get(`/api/attachments/${file.attachmentId}/download`, {
  responseType: 'blob',
})
const url = URL.createObjectURL(data)
// 이미지 미리보기 또는 download 링크에 url을 사용한다.
// 다운로드 완료 또는 컴포넌트 해제 시 URL.revokeObjectURL(url).
```

본문 이미지도 일반 공개 업로드 API로 올리지 않는다. 별도 비공개 첨부 목록으로 표시하거나 위 인증 다운로드를 사용하는 이미지 렌더러를 제공한다. Markdown 렌더링은 raw HTML 실행과 외부 이미지 자동 요청을 차단한다.

## 오류 처리와 화면 권한

- 미인증: 401. 이메일 미인증·권한 없음: 403.
- 잘못된 입력/첨부: 400. 없는 접수·파일: 404.
- 동시 수정: 409 `FEEDBACK_CONFLICT`. 최신 상세를 다시 불러와 작성 내용을 확인한 뒤 재시도한다.
- 파일 크기 초과는 업로드 제한에 따라 413 등 기존 업로드 오류를 처리한다.
- 전체 접수/답변 버튼은 SUPER_ADMIN에게만 표시. STAFF에게는 본인 접수 화면만 제공.
- 권한 오류 시 기존 본문/파일 미리보기를 지우고 접근 불가 상태를 표시.
- 계정 전환·로그아웃 시 이전 계정의 접수 데이터와 blob URL을 정리.

현재 프론트 `src/shared/api/feedback.ts`의 list/get/create/upload 형식과 호환된다. 최고관리자 화면에는 manage=true 목록 요청과 PATCH respond 메서드를 추가하면 된다.

## 실시간 알림

알림 type에 `FEEDBACK`이 추가되었다. 알림 클릭 URL은 `/users/feedback/{id}`다.
알림 메시지에는 비공개 제목·본문·답변을 포함하지 않으며, 상세 화면은 기존 권한 검사를 적용한다.
전달 방식과 배포 설정은 [NOTIFICATION_SSE.md](NOTIFICATION_SSE.md)를 참고한다.
