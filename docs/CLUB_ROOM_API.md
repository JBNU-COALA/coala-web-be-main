# 동아리실 예약 API

기본 경로 `/api/club-rooms`. 모든 요청에 `Authorization: Bearer <accessToken>` 필요 (미인증 401).
이메일 인증을 완료한 회원만 사용할 수 있다. 응답에는 `Cache-Control: private, no-store`가 붙는다.

## 운영 정책

| 항목 | 값 | 비고 |
|---|---|---|
| 승인 방식 | **즉시 확정** (`approval: "IMMEDIATE"`) | 생성 즉시 `CONFIRMED`. 관리자 승인 단계 없음 |
| 시간대 | Asia/Seoul | 요청·응답의 날짜·시각은 모두 한국 시간 |
| 시간 단위 | 30분 | 시작·종료 모두 :00 또는 :30 |
| 운영 시간 | 09:00 ~ 22:00 (기본값) | 예약은 운영 시간 안에서만 가능. 자정을 넘기는 예약 불가 |
| 정원 | 10명 (기본값) | 인원 1명 ~ 정원 |
| 이용 방식 | 시간대 단독 사용 | 같은 시간에는 한 건만 예약 가능 (인원 합산 방식 아님) |
| 최대 이용 시간 | 1회 180분 |  |
| 예약 가능 기간 | 오늘 ~ 14일 뒤 날짜까지 | 이미 시작한 시간은 예약 불가 |
| 1인 보유 한도 | 종료되지 않은 확정 예약 3건 (동아리실별) | 끝난 예약과 취소된 예약은 세지 않음 |
| 본인 취소 마감 | 시작 시각까지 (`cancelDeadlineMinutes: 0`) | 60이면 시작 60분 전까지 |
| 관리자 | `STAFF`, `SUPER_ADMIN` | 모든 예약 취소, 이용 제한 등록·해제, 정책 수정 |
| 예약 권한 | 이메일 인증 회원, 게시글 작성 제한(제재) 없음 |  |

정원·운영 시간·제한 값은 서버에 고정되어 있지 않다. 동아리실별로 DB에 저장되고 관리자가 `PUT /api/club-rooms/{id}`로 바꾼다.
**프런트는 값을 하드코딩하지 말고 `GET /api/club-rooms` 응답 값을 사용해야 한다.**
정책을 바꿔도 이미 확정된 예약에는 소급 적용하지 않는다. 단, 취소 마감은 취소 시점의 정책을 적용한다.

## 엔드포인트

| 메서드 | 경로 | 권한 | 설명 |
|---|---|---|---|
| GET | `/api/club-rooms` | 회원 | 동아리실 목록 + 정책 (`Room[]`) |
| GET | `/api/club-rooms/{roomId}` | 회원 | 동아리실 정보 + 정책 (`Room`) |
| PUT | `/api/club-rooms/{roomId}` | 관리자 | 정보·정책 수정 (`Room`) |
| GET | `/api/club-rooms/{roomId}/schedule?from=2026-12-07&to=2026-12-13` | 회원 | 기간별 시간표. 양 끝 날짜 포함, 최대 31일 |
| POST | `/api/club-rooms/{roomId}/reservations` | 회원 | 예약 생성. 201 + `Reservation` |
| GET | `/api/club-rooms/reservations/me?scope=UPCOMING&page=0` | 회원 | 내 예약. `UPCOMING`(기본, 종료 전, 시작 빠른 순)·`PAST`(종료됨, 최신순), 30개씩 |
| POST | `/api/club-rooms/reservations/{id}/cancel` | 본인·관리자 | 예약 취소. 본문 생략 가능, 관리자는 `{"reason":"..."}`. 200 + `Reservation` |
| POST | `/api/club-rooms/{roomId}/blocks` | 관리자 | 이용 제한 등록. 201 |
| DELETE | `/api/club-rooms/blocks/{blockId}` | 관리자 | 이용 제한 해제. 204 |

## Room

```json
{
  "id": 1, "name": "동아리실", "location": "공대 7호관 101호", "capacity": 10,
  "openTime": "09:00", "closeTime": "22:00", "slotMinutes": 30,
  "maxDurationMinutes": 180, "bookingWindowDays": 14, "cancelDeadlineMinutes": 0,
  "maxActiveReservations": 3, "timeZone": "Asia/Seoul", "approval": "IMMEDIATE", "version": 0
}
```

`PUT` 요청 본문: `name`, `location`(null 가능), `capacity`, `openTime`, `closeTime`, `maxDurationMinutes`(30의 배수),
`bookingWindowDays`, `cancelDeadlineMinutes`, `maxActiveReservations`, `version`(조회한 값. 다르면 409 `POST_NOT_EDITABLE`).

## 예약 생성

```json
POST /api/club-rooms/1/reservations
{ "date": "2026-12-08", "startTime": "13:00", "endTime": "14:30", "headcount": 4, "purpose": "알고리즘 스터디" }
```

`purpose` 1~100자. 응답 (`Reservation`):

```json
{
  "id": 42, "roomId": 1, "roomName": "동아리실",
  "date": "2026-12-08", "startTime": "13:00", "endTime": "14:30",
  "startAt": "2026-12-08T13:00+09:00", "endAt": "2026-12-08T14:30+09:00",
  "headcount": 4, "purpose": "알고리즘 스터디", "status": "CONFIRMED",
  "cancelledByAdmin": false, "cancelReason": null, "cancellable": true,
  "createdAt": "2026-12-07T06:10:00Z"
}
```

- `status`: `CONFIRMED` | `CANCELLED`
- `cancellable`: 현재 요청자가 지금 취소할 수 있는지. 취소 버튼 표시에 사용
- `cancelledByAdmin`, `cancelReason`: 관리자 취소일 때 표시. 본인 취소이면 `cancelReason`은 null
- 시작 시각과 종료 시각이 같으면 겹침으로 보지 않는다 (13:00~14:00 다음에 14:00~15:00 가능)

## 시간표 (Schedule)

```json
{
  "roomId": 1, "from": "2026-12-07", "to": "2026-12-13", "canManage": false,
  "reservations": [
    { "date": "2026-12-08", "startTime": "13:00", "endTime": "14:00",
      "startAt": "2026-12-08T13:00+09:00", "endAt": "2026-12-08T14:00+09:00", "mine": false },
    { "id": 42, "date": "2026-12-08", "startTime": "15:00", "endTime": "16:30",
      "startAt": "...", "endAt": "...", "mine": true, "headcount": 4, "purpose": "알고리즘 스터디" }
  ],
  "blocks": [
    { "id": 7, "date": "2026-12-10", "startTime": "09:00", "endTime": "22:00",
      "startAt": "...", "endAt": "...", "reason": "정기 휴무" }
  ]
}
```

개인정보 최소화: 다른 회원의 예약은 **시간만** 공개한다. `id`, `headcount`, `purpose` 필드가 응답에 아예 없다.
본인 예약에는 `id`·`headcount`·`purpose`가 포함된다. 관리자(`canManage: true`)에게는 모든 예약의 상세와 `reserverName`이 포함된다.
취소된 예약은 시간표에 나오지 않는다. 이용 제한의 `reason`은 모든 회원에게 공개되므로 개인 정보를 적지 않는다.

## 이용 제한 (관리자)

```json
POST /api/club-rooms/1/blocks
{ "date": "2026-12-10", "startTime": "12:00", "endTime": "18:00", "reason": "정기 행사", "cancelConflicts": false }
```

- `startTime`·`endTime`을 생략하면 그날 운영 시간 전체를 막는다
- 겹치는 확정 예약이 있으면 `cancelConflicts: false`일 때 409 `CLUB_ROOM_BLOCK_CONFLICT`를 반환한다.
  `true`이면 겹치는 예약을 함께 취소하고, 해당 회원에게 알림(`CLUB_ROOM`, 링크 `/club-room`)을 보낸다
- 응답: `{ "block": Block, "cancelledReservations": 1 }`
- 관리자가 다른 회원의 예약을 취소할 때도 같은 알림을 보낸다

## 오류

공통 실패 형식: `{ "isSuccess": false, "message": "...", "errorCode": "CLUB_ROOM_TIME_CONFLICT" }`.
분기 처리에는 `errorCode`를 사용한다.

| HTTP | errorCode | 상황 |
|---|---|---|
| 400 | `VALIDATION_FAILED` | 필수값 누락, 길이 초과, 조회 기간 31일 초과 등 |
| 400 | `CLUB_ROOM_INVALID_TIME` | 30분 단위가 아님, 종료가 시작보다 늦지 않음, 운영 시간 밖 |
| 400 | `CLUB_ROOM_PAST_TIME` | 이미 시작했거나 지난 시간 |
| 400 | `CLUB_ROOM_OUTSIDE_BOOKING_WINDOW` | 예약 가능 기간 이후 날짜 |
| 400 | `CLUB_ROOM_DURATION_EXCEEDED` | 최대 이용 시간 초과 |
| 400 | `CLUB_ROOM_CAPACITY_EXCEEDED` | 인원이 정원 초과 |
| 401 | - | 로그인 필요 |
| 403 | `EMAIL_NOT_VERIFIED` / `USER_SANCTIONED` / `ACCESS_DENIED` | 미인증, 제재, 관리자 전용 기능 |
| 404 | `CLUB_ROOM_NOT_FOUND` / `CLUB_ROOM_RESERVATION_NOT_FOUND` | 다른 회원의 예약을 취소하려 해도 404 |
| 409 | `CLUB_ROOM_TIME_CONFLICT` | 다른 예약이나 이용 제한과 시간이 겹침 → 시간표를 다시 불러오도록 안내 |
| 409 | `CLUB_ROOM_RESERVATION_LIMIT` | 보유 예약 수 한도 초과 |
| 409 | `CLUB_ROOM_CANCEL_CLOSED` | 취소 마감 경과, 이미 취소됨, 종료된 예약 |
| 409 | `CLUB_ROOM_BLOCK_CONFLICT` | 이용 제한 시간에 확정 예약 있음 (관리자) |
| 409 | `POST_NOT_EDITABLE` | 동시에 같은 예약을 취소했거나 정책 `version`이 다름 |

## 동시성

예약 생성, 이용 제한 등록, 정책 수정은 해당 동아리실 행을 `SELECT ... FOR UPDATE`로 잠근 뒤 겹침과 한도를 검사하고 저장한다.
같은 동아리실에 대한 쓰기는 한 번에 하나씩 처리되므로, 겹치는 요청이 동시에 와도 한 건만 성공하고 나머지는 409 `CLUB_ROOM_TIME_CONFLICT`를 받는다
(`ClubRoomConcurrencyTest`: 8건 동시 요청 시 1건 성공). 예약 생성은 반드시 `ClubRoomService`를 거쳐야 한다.
