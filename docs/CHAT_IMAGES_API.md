# 채팅 이미지 연동

그룹 채팅방 대표 이미지와 개인/그룹 채팅의 이미지 메시지를 지원한다.
기존 텍스트 메시지 API는 유지하며, 클라이언트는 추가된 필드만 사용하면 된다.
모든 요청은 `Authorization: Bearer <accessToken>`을 사용한다.

## 1. 기존 업로드 API로 비공개 이미지 업로드

`POST /api/attachments/images?purpose=CHAT`, multipart `file`.

```ts
const body = new FormData()
body.append('file', file)
const { data: image } = await client.post('/api/attachments/images?purpose=CHAT', body)
```

```json
{
  "attachmentId": 123,
  "originalName": "photo.png",
  "contentType": "image/png",
  "fileSize": 12345,
  "url": "/media/attachments/123/download",
  "status": "TEMP"
}
```

- 이메일 인증을 완료하고 작성 제재가 없는 회원이 업로드할 수 있다.
- PNG/JPEG/WebP/GIF만 허용하고 파일 헤더와 MIME 형식을 확인한다. SVG는 허용하지 않는다.
- 백엔드 기본 크기 제한은 파일당 10MiB (`app.storage.max-file-size`). 프록시 업로드 제한도 적용된다.
- `purpose` 생략 시 기존 공개 업로드다. **채팅에는 반드시 CHAT으로 업로드한다.** 공개 업로드 파일을 채팅에 재사용하면 400.
- TEMP 파일은 업로더 본인만 조회한다. 채팅방/메시지에 연결하면 ACTIVE로 바뀐다.
- 같은 파일 ID는 한 곳에만 연결할 수 있다. 같은 이미지를 다른 메시지에 다시 보내려면 다시 업로드한다.

## 2. 그룹 생성 시 이미지 지정

`POST /api/chat/rooms/group`

```json
{ "name": "스터디", "userIds": [2, 3], "imageAttachmentId": 123 }
```

imageAttachmentId는 선택 값이다. 생략하면 이미지 없이 생성한다.
생성·상세·목록 응답의 Room에 `image`가 추가된다.

```json
{ "id": "room-uuid", "kind": "GROUP", "image": {
  "attachmentId": 123, "originalName": "photo.png", "contentType": "image/png",
  "fileSize": 12345, "url": "/media/attachments/123/download", "status": "ACTIVE"
} }
```

예시는 추가 필드만 보여주며 기존 Room 필드는 유지한다. 이미지가 없으면 `image: null`.

## 3. 그룹 이미지 변경/제거

`PUT /api/chat/rooms/{roomId}/image`

```json
{ "imageAttachmentId": 456 }
```

제거는 `{ "imageAttachmentId": null }`. 응답은 갱신된 Room이다.
현재 방장만 변경 가능하고, 개인 채팅방에서는 사용할 수 없다.
교체/제거한 이전 이미지는 즉시 다운로드가 차단되고 기존 삭제 파일 정리 작업의 대상이 된다.
변경 시 `room.updated` 이벤트를 보내므로 클라이언트가 Room을 다시 조회한다.

## 4. 이미지 메시지 전송

`POST /api/chat/rooms/{roomId}/messages`

```json
{
  "clientMessageId": "13a57ebf-aa54-4f00-8669-687f2fc53051",
  "content": "같이 확인해주세요",
  "attachmentIds": [123, 456]
}
```

- 메시지당 최대 5개, 입력한 순서를 유지한다.
- 이미지만 보내는 경우 content는 빈 문자열/null/생략 가능.
- 텍스트와 이미지가 모두 비어 있으면 400. 텍스트는 기존 4,000자 제한.
- 본인 CHAT TEMP 이미지 ID만 연결할 수 있다. 다른 사람의 파일, 일반 파일, 중복 ID, 사용 중인 ID는 거절한다.
- 동일 clientMessageId 재시도는 내용과 이미지 ID/순서가 같을 때만 같은 메시지를 반환한다. 달라지면 409 CHAT_CONFLICT.

WebSocket `send`에도 같은 attachmentIds를 추가한다.

```json
{"type":"send","roomId":"room-uuid","clientMessageId":"13a57ebf-aa54-4f00-8669-687f2fc53051","content":"","attachmentIds":[123]}
```

전송 응답·메시지 이력·Room.lastMessage에 `attachments` 배열이 추가된다.
배열 요소는 위 업로드 응답 형식이고 상태는 ACTIVE다. 텍스트 메시지는 빈 배열이다.
기존 Redis/WebSocket `room.updated` 동기화로 상대방과 같은 계정의 다른 기기에 전달한다.

## 5. 이미지 표시와 권한

`GET /api/attachments/{attachmentId}/download` 또는 반환된 `/media/...` 주소를 인증 헤더와 함께 요청한다.
일반 `<img src="/media/...">`는 JWT 헤더를 보낼 수 없으므로 인증된 axios client로 blob을 받아 표시한다.

```ts
const { data } = await client.get(`/api/attachments/${id}/download`, { responseType: 'blob' })
const objectUrl = URL.createObjectURL(data)
// <img src={objectUrl} />
// 컴포넌트 해제/계정 전환 시 URL.revokeObjectURL(objectUrl).
```

- 현재 참여자만 그룹 대표 이미지와 메시지 이미지를 다운로드할 수 있다.
- 메시지 이미지는 메시지 이력과 같은 초대 시점 제한을 적용한다.
- 퇴장하면 접근을 잃고, 재입장해도 재입장 전 메시지 이미지에는 접근할 수 없다.
- 방장·일반 관리자·최고관리자 역할만으로 비참여자의 접근을 허용하지 않는다.
- 인증 없이 직접 URL을 요청해도 차단한다. 응답은 private, no-store이며 S3 직접 URL은 노출하지 않는다.

## 저장소/배포

`app.s3.enabled=true`이면 채팅 업로드는 기존 S3 연결의 비공개 버킷(`app.s3.bucket`) 내
`chat/<UUID>.<extension>`에 저장한다. 버킷은 비공개여야 하며 실행 계정에 해당 접두사의
PutObject/GetObject/DeleteObject 권한이 필요하다. 기존 `objects/` 수집 콘텐츠는 삭제하지 않는다.
S3 비활성화 환경은 기존 로컬 저장소를 사용한다.

DB 저장 롤백 시 업로드 객체 삭제를 시도하고, 미사용 TEMP 파일은 기존 정리 작업으로 처리한다.
첨부 연결과 정리 작업은 첨부 행 잠금을 사용하여 연결된 이미지를 정리 작업이 삭제하지 않도록 한다.
`V20261203_2300__chat_images.sql` 배포가 필요하다. 프론트 채팅 화면에는 이미지 첨부·미리보기·메시지 표시와 그룹 이미지 설정을 연결했다. 프론트와 백엔드를 함께 배포해야 한다.
