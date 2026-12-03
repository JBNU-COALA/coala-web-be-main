# 개인·그룹 채팅

기존 JWT 인증으로 사용하는 텍스트 채팅 백엔드다. 개인 채팅과 최대 100명의 그룹 채팅, 메시지 이력,
읽음 순번·안 읽은 메시지 수, 여러 기기 동시 접속, heartbeat 기반 접속 상태를 지원한다.
프론트엔드 화면과 외부 모바일/Web Push 알림은 이번 구현에 포함하지 않는다.

## 구조

```mermaid
flowchart LR
    A[사용자 A의 기기] -->|REST / WebSocket| P1[Pod 1]
    B[사용자 B의 기기] -->|REST / WebSocket| P2[Pod 2]
    P1 --> DB[(공통 PostgreSQL)]
    P2 --> DB
    P1 <-->|방 변경 알림| R[(공통 Redis Pub/Sub)]
    P2 <-->|방 변경 알림| R
```

- PostgreSQL은 방, 참여자, 메시지의 원본 저장소다. Redis에는 메시지 이력을 저장하지 않는다.
- 메시지 저장 트랜잭션이 커밋된 후 Redis `chat:room-updated:v1` 채널에 방 ID를 발행한다.
- 각 Pod는 현재 참여자를 확인하고, 해당 사용자의 모든 로컬 연결로 `room.updated`를 전달한다.
- WebSocket 알림에는 메시지 본문이 없다. 클라이언트는 REST 동기화 API로 메시지와 읽음 상태를 받는다.
- Pod마다 같은 DB, Redis, `JWT_SECRET`을 사용한다. Redis HTTP 세션과 sticky session은 필요하지 않다.
- 현재 Redis 채널/접속 상태 키는 서비스 단위 고정 이름이다. 서로 다른 환경은 Redis를 분리한다.
  Redis Pub/Sub 채널은 Redis DB 번호로 격리되지 않는다.

## REST API

모든 요청에 `Authorization: Bearer <accessToken>`을 보낸다. 인증된 이메일 인증 완료 회원만 사용할 수 있다.
비참여자는 방 정보, 대화 내역, 접속 상태를 조회하거나 메시지를 보낼 수 없다.

| 메서드 | 경로 | 요청 / 기능 |
| --- | --- | --- |
| POST | `/api/chat/rooms/direct` | `{"userId":2}` — 같은 두 사용자에게 기존 방 반환 |
| POST | `/api/chat/rooms/group` | `{"name":"스터디","userIds":[2,3]}` — 생성자 자동 포함, 201 |
| GET | `/api/chat/rooms?page=0&size=30` | 본인 방 목록. `items`, `hasNext` 반환 |
| GET | `/api/chat/rooms/{roomId}` | 참여자·읽음 순번·마지막 메시지·안 읽은 수 |
| POST | `/api/chat/rooms/{roomId}/members` | `{"userIds":[4,5]}` — 그룹 방장만 초대 가능 |
| DELETE | `/api/chat/rooms/{roomId}/members/me` | 그룹 나가기, 204 |
| POST | `/api/chat/rooms/{roomId}/messages` | `{"clientMessageId":"UUID","content":"안녕하세요"}` |
| GET | `/api/chat/rooms/{roomId}/messages?limit=50` | 최근 메시지, 오래된 순서로 반환 |
| GET | `/api/chat/rooms/{roomId}/messages?before=100&limit=50` | 순번 100 이전의 대화 |
| GET | `/api/chat/rooms/{roomId}/messages?after=100&limit=50` | 순번 100 이후 누락 메시지 |
| PUT | `/api/chat/rooms/{roomId}/read` | `{"sequence":100}` — 실제 화면에서 읽은 마지막 순번, 204 |
| GET | `/api/chat/rooms/{roomId}/presence` | `[{"userId":2,"online":true}]` |

메시지 응답:

```json
{
  "id": 123,
  "roomId": "5a39fe66-bf1a-4c67-a733-930022be7ccd",
  "sequence": 10,
  "senderId": 1,
  "clientMessageId": "558432b8-e8f5-4eca-9096-72abb8670991",
  "content": "안녕하세요",
  "sentAt": "2026-11-29T01:00:00Z"
}
```

이력 응답은 `{"items":[...],"hasMore":true}`다. `before`와 `after`는 함께 사용할 수 없다.
`limit`, 방 목록 `size`는 1~100이다. 그룹 이름은 100자, 메시지는 Java 문자열 길이 기준 4,000자까지다.
본문은 일반 텍스트로 렌더링한다. HTML로 해석하지 않는다.

## WebSocket 프로토콜

브라우저는 `wss://<API 호스트>/api/chat/ws`에 연결한다. 로컬에서는 `ws://`를 사용할 수 있다.
허용 Origin은 기존 `APP_CORS_ALLOWED_ORIGINS` 설정을 따른다. 브라우저 WebSocket API는 임의의
Authorization 헤더를 지원하지 않으므로 연결 후 10초 내 첫 프레임으로 인증한다.
URL에 JWT를 넣지 않는다. HTTP handshake가 허용되어도 인증 전에는 방 알림이나 메시지를 받을 수 없다.

```json
{"type":"auth","accessToken":"로그인으로 받은 Access Token"}
```

성공 응답:

```json
{"type":"ready","userId":1}
```

클라이언트는 20초마다 `{"type":"ping"}`을 보내고 `{"type":"pong"}`을 받는다.
60초간 heartbeat가 없으면 연결이 종료되고 접속 상태도 만료된다.
JWT 만료·블랙리스트 여부를 명령/알림 처리 시와 5초 간격으로 검사한다.
만료 또는 로그아웃 시 연결을 닫는다. 토큰 갱신 후에는 새 연결에서 다시 인증한다.

메시지는 REST 또는 아래 WebSocket 명령으로 보낸다. 두 경로는 같은 저장·권한·중복 방지 로직을 쓴다.

```json
{"type":"send","roomId":"방 UUID","clientMessageId":"메시지 UUID","content":"안녕하세요"}
```

커밋 후 발신 기기에 ACK를 반환한다. `sent`는 서버 저장 완료이며 상대방의 수신·읽음을 뜻하지 않는다.

```json
{"type":"sent","roomId":"방 UUID","clientMessageId":"메시지 UUID","sequence":10,"id":123}
```

방 생성·초대·나가기·메시지·읽음 변경은 현재 참여자의 연결에 다음 알림을 전달한다.
발신 사용자의 다른 기기에도 동일하게 전달된다. 알림 순서와 ACK 순서는 보장하지 않는다.

```json
{"type":"room.updated","roomId":"방 UUID"}
```

잘못된 명령이나 권한 없는 요청에는 `{"type":"error","code":"ACCESS_DENIED"}` 등의 응답을 보낸다.
인증 실패는 1008, 서버 오류는 1011로 연결을 닫는다. 연결을 유지하는 동안에도 REST 요청에는 JWT가 필요하다.
한 Pod의 연결 상한은 현재 10,000개이며, 느린 연결에는 5초/64KiB 전송 제한을 적용한다.
실제 수용량은 부하 테스트로 결정해야 한다.

## 클라이언트 동기화 규칙

### 입력 중 표시

인증 완료 후 `{"type":"typing","roomId":"방 UUID","typing":true}`를 전송한다.
입력을 멈추거나 메시지를 전송하거나 방을 닫으면 동일한 명령을 `typing:false`로 보낸다.
서버는 실제 참여자인지 확인하고 JWT의 사용자 ID를 사용한다. 클라이언트가 보낸 사용자 ID나 입력 본문은 사용하지 않는다.
같은 연결·방의 true 이벤트는 1.5초 이내에 반복 전달하지 않는다. false와 연결 종료는 즉시 종료 이벤트를 발행한다.

Redis `chat:typing:v1`을 통해 다른 Pod에 연결된 참여자에게도 다음 프레임을 전달한다. 발신자 자신의 기기는 제외한다.

```json
{"type":"typing","roomId":"방 UUID","userId":1,"connectionId":"연결 UUID","sequence":1,"typing":true,"ttlMillis":5000}
```

입력 중 상태는 DB·대화 이력·안 읽은 수에 기록하지 않는다. 클라이언트는 연결별 sequence가 증가하는 이벤트만
반영하고 같은 사용자의 기기별 상태를 합친다. 종료가 유실되거나 Pod가 중단되어도 마지막 수신 후 약 5초에 만료한다.
프론트는 실제 입력 시 최대 2초마다 시작 상태를 갱신하고, 2.5초간 입력이 없으면 종료한다.
초안 내용은 전송하지 않는다. 방 전환·입력창 blur·탭 숨김·연결 종료 시에도 상태를 정리한다.

### 메시지 이력 동기화

1. WebSocket `ready` 수신 후 본인 방 목록과 각 방의 필요한 이력을 조회한다.
2. 각 기기가 방별로 **연속해서 저장한 마지막 `sequence`**를 보관한다. 읽음 순번과 별도 값이다.
3. `room.updated` 수신 시 방 정보를 갱신하고 `after=마지막 sequence`로 조회한다.
   `hasMore=true`이면 마지막 응답 순번부터 계속 조회한다. 같은 방의 동기화 요청은 직렬화한다.
4. 중복 알림·응답은 `(roomId, sequence)`로 제거한다. WebSocket ACK의 순번만 보고 동기화 커서를 올리지 않는다.
5. 재접속, 탭 복귀, 네트워크 복구 시 방 목록과 누락 메시지를 다시 조회한다. 연결 중에도 30초마다
   방 목록 및 필요한 방의 동기화를 수행해 Redis 알림 유실을 복구한다.
6. 방 목록은 활동 순서로 정렬되므로 갱신 시 첫 페이지부터 병합한다. 동시에 활동 순서가 바뀌면 페이지 간
   중복이 생길 수 있으므로 방 ID로 제거한다.
7. 보내기 재시도에는 **같은 `clientMessageId`와 같은 본문**을 쓴다. 방·발신자·요청 ID가 같으면 기존
   메시지를 반환하며 본문이 다르면 409/`CHAT_CONFLICT`다.
8. 본문을 실제 읽은 뒤에만 `/read`를 호출한다. 계정의 읽음 순번은 여러 기기에서 공유하며 뒤로 가지 않는다.

Redis Pub/Sub는 영속 큐가 아니다. 알림 유실/Pod 재시작 시에도 커밋된 메시지는 DB에 남으며 위 조회로 복구한다.
즉각적인 실시간 알림의 재시도·정확히 한 번 전달을 보장하지 않는다. 더 강한 전달 보장이 필요하면 DB outbox와
재시도 워커 또는 영속 메시지 브로커를 추가한다.

## 참여·접속 상태 정책

- 그룹 초대 전 또는 재초대 전의 메시지는 새 참여자에게 노출하지 않는다. 마지막 메시지 미리보기도 동일하다.
- 그룹 나가기는 즉시 조회·전송 권한을 제거한다. 메시지는 삭제하지 않는다. 방장이 나가면 남은 참여자 중
  사용자 ID가 가장 작은 사람에게 방장을 넘긴다. 마지막 참여자가 나간 방은 목록에서 사라지며 재개하지 않는다.
- 개인 방은 두 사람 사이에서 재사용한다. 개인 방 나가기·숨김·차단 기능은 아직 없다.
- 접속 상태는 Redis sorted set에 기기 연결별로 보관한다. 한 기기를 닫아도 다른 기기가 살아 있으면 online이다.
  Pod 강제 종료 시 heartbeat 임대가 60초 내 만료된다. 스케줄러 지연 등에 따라 접속 종료 감지에 오차가 있을 수 있다.
- 접속 상태는 현재 방의 `/presence`에서 조회한다. 전체 회원에게 상태 변경을 브로드캐스트하지 않는다.
- 메시지 전송·방 생성·초대에는 기존 댓글 작성 제재 정책을 적용한다.

## 배포와 검증

운영 프로필의 Flyway가 `V20261129_1600__create_chat.sql`을 적용한다. 개발 환경에서 Flyway가 비활성화되어
있다면 마이그레이션 또는 개발용 스키마 생성 설정이 필요하다. 운영 DB에 수동으로 테스트 데이터를 넣지 않는다.

모든 Pod에 동일한 DB/Redis/JWT 설정을 전달하고, 프록시/Ingress는 WebSocket Upgrade를 지원해야 한다.
프록시의 유휴 타임아웃은 heartbeat 주기보다 길게 설정한다. 재배포 시 기존 연결은 끊어질 수 있으므로
클라이언트가 지수 백오프로 재접속해야 한다. Redis listener는 기본 활성화이며 `app.chat.realtime.enabled=false`는
격리 테스트용이다. 이를 운영에서 끄면 Pod 간 WebSocket 알림을 받지 못한다.

```bash
./gradlew test --tests 'com.example.coalawebbackend.chat.*' -x installGitHook
# redis-server 설치 환경: 지정한 실행 파일로 격리된 임시 Redis를 생성·종료한다.
CHAT_REDIS_TEST_EXECUTABLE=/opt/homebrew/bin/redis-server ./gradlew test -x installGitHook
```

H2 격리 DB 테스트로 권한·이력·중복 방지·동시성·마이그레이션 제약을 검증하고, WebSocket 테스트로
인증·로그아웃·복수 기기 전달을 검증한다. Redis 실행 파일을 지정하면 실제 Redis에 연결한 두 listener 사이의
알림 전달과 기기별 presence 임대를 검증한다. 실제 다중 Pod/Ingress 및 대규모 부하 검증은 별도 배포 환경이 필요하다.

설계 참고: 사용자가 제공한 [채팅 시스템 설계 글](https://velog.io/@hjinshin/대규모-시스템-설계-기초1-12.-채팅-시스템-설계-x2rrdmb1),
[Spring Data Redis Pub/Sub](https://docs.spring.io/spring-data/redis/reference/4.0/redis/pubsub.html).
글의 5천만 DAU, 10만 자 메시지, 외부 푸시, NoSQL/서비스 탐색 인프라는 현재 구현의 규모·기능 보장이 아니다.

## 그룹 이미지 / 메시지 이미지

그룹 Room의 `image`, 메시지의 `attachments`, 업로드의 `purpose=CHAT`을 지원한다.
요청·응답 예시와 다운로드 권한은 [CHAT_IMAGES_API.md](CHAT_IMAGES_API.md)를 참고한다.
