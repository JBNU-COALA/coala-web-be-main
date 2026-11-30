# 비동기 채점과 SSE 진행률

## 공개 API

- `POST /api/education/algorithms/submit`: 기존 요청 형식 유지. 이제 `202 Accepted`와 제출 스냅샷을 즉시 반환.
- `GET /api/education/algorithms/submissions/{id}`: 본인 제출의 현재 상태. 다른 사용자는 404.
- `GET /api/education/algorithms/submissions`: 기존 최신 50개 내 제출 목록. 진행 필드 추가.

```json
{
  "id": "submission-uuid", "problemId": "sum", "title": "두 수의 합",
  "language": "python", "verdict": "RUNNING", "stage": "TESTING",
  "completedCases": 7, "totalCases": 20, "progress": 35,
  "version": 8, "diagnostic": "", "createdAt": "2026-11-30T00:00:00", "finishedAt": null
}
```

- verdict: 기존 최종 판정 + `QUEUED`, `RUNNING`.
- stage: `QUEUED`, `COMPILING`, `TESTING`, `FINISHED`.
- progress는 완료한 케이스 수 / 전체 수의 정수 백분율. 정답률이 아니다.
- 컴파일 오류는 0개 완료 상태로 종료한다. 실행 오류로 조기 종료하면 100%로 강제 변경하지 않는다.
- ACCEPTED는 모든 케이스를 완료한 판정이므로 100%다.
- 과거 제출은 실제 케이스 완료 기록이 없으므로 0/0으로 유지하며 최종 판정은 보존한다.
- 숨겨진 입력·정답·프로그램 stdout·제출 소스는 스냅샷에 포함하지 않는다.

## 브라우저 전달

기존 `/api/notifications/stream` 연결을 공유한다. 새 연결은 만들지 않는다.
`event: judge-progress`, `data: {}`는 해당 사용자의 채점 상태가 바뀌었다는 신호다.
클라이언트는 본인 제출 조회 API에서 스냅샷을 가져온다. 신호만 전달하므로 순서 역전이 있어도 최신 DB 상태를 읽는다.
Redis 채널 `judge:progress:v1`을 모든 Pod가 구독하며 DB 커밋 후에만 신호를 발행한다.
`ready` 시에도 다시 조회한다. 누락된 신호·재접속을 위해 진행 중인 제출은 저빈도 조회도 병행한다.

## DB 대기열

제출 시 소스·문제 테스트 스냅샷을 DB에 저장한다. 이후 문제 수정이 진행 중인 채점에 영향을 주지 않는다.
각 Pod의 전용 worker는 1초 간격으로 QUEUED 작업을 확인한다. `judge_queue_gate` 단일 행 잠금으로
현재 단일 슬롯인 실행기에 동시에 여러 작업을 할당하지 않는다. 이 잠금은 작업 할당 트랜잭션까지만 유지한다.
실제 실행 중에는 DB 잠금이나 DB 트랜잭션을 유지하지 않는다.

Pod 재시작 시 대기 중인 작업은 다른 worker가 실행할 수 있다. 시작한 지 3분이 지난 RUNNING은
SYSTEM_ERROR로 종료하여 대기열이 영구히 막히지 않게 한다. 실행 중 작업을 자동 재실행하지는 않는다.
사용자당 대기/실행 중 제출은 1개, 기존 분당 제출 제한은 유지한다.
`app.judge.worker.enabled=false`로 worker를 끌 수 있다. Flyway 마이그레이션이 먼저 필요하다.

## 실행기 통신

기존 HMAC 서명 POST `/coala/runtime` 요청에 `submissionId`와 `progressProtocol: "ndjson-v1"`을 추가한다.
지원 실행기는 `Content-Type: application/x-ndjson`으로 줄마다 즉시 flush한다.

```json
{"type":"progress","completedCases":1}
{"type":"progress","completedCases":2}
{"type":"result","verdict":"ACCEPTED"}
```

COMPILE_ERROR인 경우 마지막 result에 diagnostic을 넣을 수 있다. 다른 오류는 진단 상세를 공개하지 않는다.
진행 수는 단조 증가하며 전체 케이스 수를 넘을 수 없다. 최종 result가 누락되거나 통신이 실패하면 SYSTEM_ERROR.
전체 실행기 호출 제한은 120초다. 구형 실행기의 일반 JSON 최종 응답도 지원하지만 중간 진행률은 만들지 않는다.

coala-oj는 sandbox_exec.py가 실제 각 케이스 실행을 마치면 내부 case 프레임을 내보내고,
컨트롤러가 그 프레임에서 완료 개수만 추려 백엔드에 보낸다. 기대 정답은 샌드박스에 전달하지 않는다.
일반 JSON 요청은 기존 동작을 유지한다. coala-oj의 두 이미지(컨트롤러·샌드박스) 모두 배포해야 한다.

## 검증/배포

백엔드: 비동기 202, 진행 저장, 본인 조회, 조기 실패, 다중 worker 중복 방지, SQL 마이그레이션,
실제 HTTP NDJSON 수신 및 Redis 양쪽 Pod 전달 테스트.
프론트: SSE 신호로 진행률/최종 결과 갱신, 기존 제출 기록 및 알림 스트림 회귀 테스트.
실행기: 케이스 스트림 파싱·중간 flush·정리·기존 JSON 호환 테스트. 실제 DMOJ streaming smoke test는 Linux 이미지 CI에서 실행.

세 저장소의 배포가 모두 완료되어야 운영 화면에 케이스별 진행률이 표시된다.
