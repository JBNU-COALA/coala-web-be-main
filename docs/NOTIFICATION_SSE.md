# 알림 SSE

## 계약

`GET /api/notifications/stream`, `Authorization: Bearer <accessToken>`.
응답 `text/event-stream`, `Cache-Control: private, no-store`, `X-Accel-Buffering: no`.
JWT를 URL에 넣지 않는다. 프론트는 Authorization 헤더를 지원하는 fetch 스트리밍으로 접속한다.

- `event: ready`, `data: {}`: 연결 준비. 기존 목록·미확인 개수 API로 동기화.
- `event: changed`, `data: {}`: 해당 사용자의 새 알림 발생. 동일 API로 갱신.
- `event: heartbeat`, `data: {}`: 약 15초 간격 연결 유지.

알림 본문을 스트림에 포함하지 않는다. DB가 알림의 원본이며 SSE는 갱신 신호다.
재생용 이벤트 ID는 없으며 재접속 때 DB 조회로 복구한다. 기존 API는 최신 30개 목록과 전체 미확인 개수를 반환한다.

## 서버

`NotificationWriter.save`가 DB 저장과 도메인 이벤트 발행을 같은 트랜잭션에서 처리한다.
커밋 후 비동기 Redis 채널 `notifications:changed:v1`에 사용자 ID를 발행한다.
각 Pod는 해당 채널을 구독하고 그 사용자의 로컬 SSE 연결에만 신호를 보낸다.
롤백 시 발행하지 않는다. Redis 장애/작업 큐 포화는 이미 저장된 알림을 취소하지 않는다.
기본 활성화 옵션: `app.notifications.realtime.enabled=true`. 테스트에서는 기본 비활성화한다.

연결은 최대 60초 또는 토큰 만료 시점까지 유지한다. 재접속으로 인증·동의를 다시 검사하고
토큰 만료·블랙리스트는 이벤트/heartbeat 전에도 검사한다. 로그아웃한 토큰은 다음 검사에서 연결을 닫는다.

## 프론트

- 기존 access token 헤더로 접속, 401이면 공용 refresh 흐름 사용.
- 연결 종료/실패 시 지수 백오프(최대 약 30초)로 재접속.
- 35초 동안 이벤트가 없으면 연결을 끊고 재시도.
- ready/changed/연결 종료 때 DB 조회. 이벤트가 몰리면 150ms로 합쳐 조회.
- 60초 연결 교체 시 조회하므로 Redis 신호 유실도 다음 재접속에서 보완.
- 403은 반복 재시도하지 않고 기존 API로 인증/동의 오류를 처리.
- 로그아웃·계정 전환 시 fetch, 재시도 타이머, 미완료 UI 갱신을 정리.

## 배포

백엔드와 프론트 양쪽 배포가 필요하다. 프론트 nginx.conf에 스트림 전용 location을 추가했다:
proxy_buffering off, proxy_cache off, gzip off, proxy_read_timeout 90s.
외부 Ingress/로드밸런서도 응답을 버퍼링하지 않고 heartbeat가 통과해야 한다.
이 저장소에서 외부 Ingress 설정은 확인할 수 없으므로 배포 후 실제 경로에서 검증해야 한다.

브라우저 Network에서 stream 요청의 content-type과 ready/heartbeat를 확인하고, 서로 다른 계정으로
새 댓글/불편사항을 생성했을 때 대상 계정에 changed 및 목록 갱신이 발생하는지 확인한다.
브라우저 재연결 후 누락 알림 복구, 최고관리자 외 계정에 비공개 접수 알림이 오지 않는지도 확인한다.
