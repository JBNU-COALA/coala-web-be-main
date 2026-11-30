-- Generated from the original problem packs in scripts/judge_curriculum.

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-rotary-stopper', '회전 손잡이의 금지 눈금',
    '손잡이는 0에서 시작합니다. 명령값만큼 돌아가면 새 눈금에 닿습니다. 그 눈금이 F라면 손잡이는 직전 위치에 그대로 남습니다. 돌면서 F를 지나치는 것은 상관없습니다.

## 입력

첫 줄에 명령 수 N, 눈금 수 M, 금지 눈금 F가 주어집니다. 눈금 범위는 0~M−1입니다. 둘째 줄에 부호 있는 이동량 N개가 주어집니다. 1≤N≤2,000, 2≤M≤10⁹, 1≤F<M, 이동량의 절댓값≤10⁹입니다.

## 출력

마지막 눈금과 제자리로 돌아간 횟수를 출력하세요.',
    '{"samples":[{"input":"5 7 3\n3 -1 4 5 -9\n","output":"2 2\n"}]}',
    '{"tests":[{"input":"1 2 1\n-1\n","output":"0 1\n"},{"input":"4 5 2\n2 2 2 0\n","output":"0 3\n"},{"input":"4 5 3\n7 -4 0 12\n","output":"4 1\n"}]}',
    TRUE, 0, 'simulation', 2,
    '순환 상태와 되돌림',
    '음수 방향도 눈금 범위 안으로 보정하세요.',
    '나머지 연산으로 후보 눈금을 먼저 구합니다. 후보가 F면 횟수만 늘리고, 그 외에는 현재 눈금을 후보로 바꿉니다. 시간 O(N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-rotary-stopper', 'simulation');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-roof-soil', '옥상 화분의 적정 주간',
    '옥상 화분의 매일 물 변화는 강수량에서 증발량을 뺀 값입니다. 이 값을 더해 화분의 물이 음수가 되면 0으로 기록합니다. 하루 마지막 물이 기준 이상이면 그 날을 적정일로 셉니다.

## 입력

첫 줄에 일수 N, 초기 물 S, 적정 기준 K가 주어집니다. 이후 N줄에 강수량과 증발량이 주어집니다. 1≤N≤2,000이며 나머지 입력은 0 이상 10⁹ 이하입니다.

## 출력

마지막 물의 양과 가장 길게 연속한 적정일 수를 출력하세요.',
    '{"samples":[{"input":"4 1 3\n4 2\n0 2\n6 1\n0 1\n","output":"5 2\n"}]}',
    '{"tests":[{"input":"1 0 0\n0 9\n","output":"0 1\n"},{"input":"4 0 3\n1 0\n1 0\n1 0\n1 0\n","output":"4 2\n"},{"input":"5 1 4\n5 0\n1 0\n0 9\n5 0\n0 9\n","output":"0 2\n"}]}',
    TRUE, 0, 'simulation', 3,
    '누적 상태와 연속 길이 갱신',
    '하루의 변화량을 반영한 직후 적정 여부를 판정하세요.',
    '현재 물의 양을 먼저 갱신합니다. 기준을 만족하면 연속 길이를 하나 늘리고 아니면 0으로 바꿉니다. 현재 길이와 역대 최대를 구분합니다. 시간 O(N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-roof-soil', 'simulation'),
    ('coala-roof-soil', 'array');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-tag-wall', '반납 표찰을 다는 벽',
    '벽에 숫자 표찰을 답니다. 이미 벽에 있는 번호를 다시 달거나 공간이 가득 찬 상태에서 달 수는 없습니다. 걸려 있지 않은 표찰을 떼는 요청도 실패입니다. 실패한 요청은 벽 상태에 영향을 주지 않습니다.

## 입력

첫 줄에 요청 수 N과 벽 용량 C가 주어집니다. 다음 N줄에 연산과 번호가 주어집니다. 1은 달기, 2는 떼기입니다. 1≤N≤2,000, 0≤C≤N, 1≤번호≤10⁹입니다.

## 출력

최종 표찰 수, 최종 표찰 번호의 합, 실패한 요청 수를 출력하세요.',
    '{"samples":[{"input":"6 2\n1 8\n1 8\n1 3\n1 4\n2 8\n1 6\n","output":"2 9 2\n"}]}',
    '{"tests":[{"input":"2 0\n1 1\n2 1\n","output":"0 0 2\n"},{"input":"4 1\n2 2\n1 2\n2 2\n2 2\n","output":"0 0 2\n"},{"input":"4 4\n1 1000000000\n1 999999999\n1 999999998\n1 999999997\n","output":"4 3999999994 0\n"}]}',
    TRUE, 0, 'simulation', 4,
    '여러 유효 조건을 사건별로 검사하기',
    '용량과 번호의 존재 여부를 따로 검사하세요.',
    '현재 번호 집합을 유지합니다. 연산별로 허용 조건을 확인하고 성공할 때만 삽입 또는 삭제합니다. 해시 집합의 평균 시간 기준 O(N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-tag-wall', 'simulation'),
    ('coala-tag-wall', 'hash-set');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-quiet-room-door', '방음실 문 앞의 대기',
    '방음실은 비어 있고 앞에 대기자도 없습니다. 매 회차에는 먼저 안에서 요청된 수만큼 퇴실시키고, 퇴실 인원이 부족하면 차이를 기록합니다. 이어 새 방문객이 대기열에 합류합니다. 그 뒤 빈 자리만큼 대기자가 입실합니다.

## 입력

첫 줄에 회차 수 N과 방 인원 한도 C가 주어집니다. 다음 N줄씩 새 방문객 수와 요청 퇴실 인원이 주어집니다. 1≤N≤2,000이며 인원은 0 이상 10⁹ 이하입니다.

## 출력

마지막 실내 인원, 대기 인원, 충족하지 못한 퇴실 인원의 총합을 출력하세요.',
    '{"samples":[{"input":"3 3\n4 2\n2 2\n0 4\n","output":"1 0 3\n"}]}',
    '{"tests":[{"input":"1 0\n5 1\n","output":"0 5 1\n"},{"input":"3 2\n2 0\n1 0\n1 2\n","output":"2 0 0\n"},{"input":"4 1\n2 1\n0 2\n0 2\n0 2\n","output":"0 0 5\n"}]}',
    TRUE, 0, 'simulation', 5,
    '사건 순서와 두 상태의 상호작용',
    '이번에 입실한 방문객은 이번 회차의 퇴실 대상이 아닙니다.',
    '실내와 대기 인원을 따로 보관합니다. 퇴실, 합류, 입실을 세 단계로 나누며 갱신합니다. 누적값에 64비트 정수가 필요할 수 있습니다. 시간 O(N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-quiet-room-door', 'simulation');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-meter-reset', '독립 계량기의 경보 기록',
    '계량기마다 값이 0에서 시작합니다. 기록이 오면 해당 계량기만 변화량을 더하고 음수가 되면 0으로 바꿉니다. 갱신 후 값이 K 이상이면 경보가 한 번 울리고 K를 뺍니다. 한 기록에서 경보는 한 번만 울립니다.

## 입력

첫 줄에 기록 수 N과 K, 다음 N줄에 계량기 번호와 변화량이 주어집니다. 1≤N≤2,000, 1≤K, 번호≤10⁹, 변화량의 절댓값≤10⁹입니다.

## 출력

경보 총횟수와 마지막 계량기 값의 합을 출력하세요.',
    '{"samples":[{"input":"5 5\n1 12\n2 4\n1 -1\n3 -9\n2 1\n","output":"3 1\n"}]}',
    '{"tests":[{"input":"1 1\n99 12\n","output":"1 11\n"},{"input":"3 4\n1 12\n2 -3\n1 0\n","output":"2 4\n"},{"input":"4 5\n1 5\n1 5\n2 5\n2 -3\n","output":"3 0\n"}]}',
    TRUE, 0, 'simulation', 7,
    '독립 장치 상태와 발동 뒤 잔여량',
    '변화량이 큰 기록도 경보 판정은 한 번입니다.',
    '계량기 번호를 키로 상태를 관리합니다. 갱신 후 기준을 넘은 경우 전체 횟수를 늘리고 해당 계량기에서 K를 뺍니다. 해시 맵으로 평균 O(N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-meter-reset', 'simulation'),
    ('coala-meter-reset', 'hash-map');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-crane-timeline', '하역장의 뒤섞인 작업표',
    '하역장은 처음에 비어 있습니다. 작업표는 시간순이 아닙니다. 같은 시각에는 반출부터 처리한 뒤 전부 반입합니다. 반출할 짐이 모자라면 있는 양만 반출하고 부족량은 다음 작업에 넘어가지 않습니다.

## 입력

첫 줄에 작업 수 N이 주어집니다. 이어 N줄에 시각 t, 연산 종류, 짐 수가 주어집니다. 0은 반출, 1은 반입입니다. 1≤N≤2,000이며 시각과 짐 수는 0 이상 10⁹ 이하입니다.

## 출력

역대 최대 적재량과 반출 부족량의 합을 출력하세요.',
    '{"samples":[{"input":"5\n7 1 8\n1 1 5\n7 0 7\n7 0 3\n9 0 2\n","output":"8 5\n"}]}',
    '{"tests":[{"input":"1\n0 0 6\n","output":"0 6\n"},{"input":"3\n2 0 4\n2 1 3\n2 1 4\n","output":"7 4\n"},{"input":"4\n0 1 5\n1 1 7\n0 0 3\n2 0 1\n","output":"12 3\n"}]}',
    TRUE, 0, 'simulation', 8,
    '동시 사건의 우선순위를 포함해 정렬',
    '같은 시각 안에서 작업 종류까지 비교 기준에 넣으세요.',
    '시각을 첫 키, 종류를 둘째 키로 정렬합니다. 같은 종류끼리는 어떤 순서로 처리해도 전체 결과가 같습니다. 시간 O(N log N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-crane-timeline', 'sorting'),
    ('coala-crane-timeline', 'event-sweep'),
    ('coala-crane-timeline', 'simulation');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-vanishing-stamp', '사라지는 잉크 도장',
    '발급 요청은 이용자에게 시각 t부터 t+K 직전까지 유효한 도장 한 장을 부여합니다. 이미 발급한 도장이 있으면 새 것으로 교체합니다. 제시 요청은 유효한 도장을 한 장 소모하면 성공하며, 만료 경계인 t+K에 제시하면 실패합니다.

## 입력

첫 줄에 요청 수 N과 수명 K, 이어 N줄에 시각 t, 연산, 이용자 번호가 주어집니다. 1은 발급, 2는 제시입니다. 시각은 비감소하며, 같은 시각은 입력 순서입니다. 1≤N≤2,000, 1≤K≤10⁹, 0≤t≤10⁹, 1≤번호≤10⁹입니다.

## 출력

성공한 제시 횟수를 출력하세요.',
    '{"samples":[{"input":"6 3\n0 1 7\n1 1 8\n3 2 7\n3 2 8\n3 2 8\n3 2 4\n","output":"1\n"}]}',
    '{"tests":[{"input":"1 10\n0 2 1\n","output":"0\n"},{"input":"3 1\n1 1 5\n1 2 5\n1 2 5\n","output":"1\n"},{"input":"4 3\n0 1 2\n2 1 2\n3 2 2\n3 2 2\n","output":"1\n"}]}',
    TRUE, 0, 'simulation', 9,
    '개별 만료 경계와 소모 연산',
    '발급 시각 대신 만료 시각을 저장하면 비교가 한 번입니다.',
    '이용자별 만료 시각을 덮어씁니다. 제시할 때 항목을 지우고 종료 시각보다 엄격히 이른지를 비교합니다. 해시 맵으로 평균 O(N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-vanishing-stamp', 'simulation'),
    ('coala-vanishing-stamp', 'hash-map');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-charging-docks', '이동 배터리의 충전 접수',
    '충전기에 배터리를 꽂으면 정해진 시간 뒤에 자동으로 반납됩니다. 모두 사용 중이면 가장 먼저 비는 충전기에서 시작합니다. 접수 시각이 같으면 필요한 충전 시간이 짧은 배터리부터 처리합니다.

## 입력

첫 줄에 배터리 수 N과 충전기 수 C가 주어집니다. 다음 N줄에 시각과 충전 시간이 순서 없이 주어집니다. 1≤C≤N≤2,000, 0≤시각≤10⁹, 1≤충전 시간≤10⁹입니다.

## 출력

가장 늦은 반납 시각과 배터리 한 개의 최장 대기 시간을 출력하세요.',
    '{"samples":[{"input":"4 2\n0 6\n0 2\n2 5\n3 2\n","output":"8 3\n"}]}',
    '{"tests":[{"input":"1 1\n6 4\n","output":"10 0\n"},{"input":"3 3\n0 7\n1 2\n0 3\n","output":"7 0\n"},{"input":"4 1\n5 3\n0 4\n0 1\n1 4\n","output":"12 4\n"}]}',
    TRUE, 0, 'simulation', 10,
    '여러 설비의 가용 시각을 우선순위로 관리',
    '접수 순서와 충전기가 비는 순서를 각각 관리하세요.',
    '접수 시각, 충전 시간 순으로 정렬합니다. 빈 충전기가 더 없다면 힙에서 가장 이른 완료를 꺼냅니다. 시작 시각은 접수 시각과 그 완료 시각 중 큰 값입니다. 시간 O(N log N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-charging-docks', 'simulation'),
    ('coala-charging-docks', 'heap');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-safe-gallery', '수장고의 밀집 시간 계측',
    '팀마다 입실해 일정 시간 머뭅니다. 입실 시각은 포함하고 퇴실 시각은 포함하지 않습니다. 같은 시각에 나가는 사람은 들어오는 사람과 겹치지 않습니다. 관리는 입실을 제한하지 않고 권장 인원 이상인 시간과 최대 초과 인원을 기록합니다.

## 입력

첫 줄에 팀 수 N과 권장 인원 K, 이어 N줄에 입실 시각 t, 체류 시간 d, 팀원 수 w가 주어집니다. 1≤N≤2,000, 1≤K,d,w≤10⁹, 0≤t≤10⁹입니다.

## 출력

K명 이상이 머문 시간의 총합과 최대 초과 인원을 출력하세요. 초과한 적이 없으면 둘째 값은 0입니다.',
    '{"samples":[{"input":"3 3\n0 3 2\n1 3 2\n4 2 3\n","output":"4 1\n"}]}',
    '{"tests":[{"input":"1 2\n0 1 1\n","output":"0 0\n"},{"input":"2 2\n1 2 2\n3 3 3\n","output":"5 1\n"},{"input":"4 5\n6 3 1\n0 1 6\n0 1 7\n1 3 4\n","output":"1 8\n"}]}',
    TRUE, 0, 'simulation', 12,
    '경계 시각과 시간 폭을 동시에 처리',
    '사건 사이에는 인원수가 변하지 않습니다.',
    '각 팀을 시작과 끝 사건으로 나눕니다. 다음 사건 직전까지 지난 인원이 K 이상이었다면 시간 차를 더합니다. 끝 사건을 먼저 처리하면 같은 시각의 거짓 중첩을 피할 수 있습니다. 시간 O(N log N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-safe-gallery', 'event-sweep'),
    ('coala-safe-gallery', 'sorting'),
    ('coala-safe-gallery', 'simulation');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-tide-mill', '조력 실험기의 반복 공정',
    '실험기는 단계 목록을 끝없이 반복합니다. 한 단계가 끝나는 순간에만 완성품을 기록합니다. 실험 보고서의 목표량들은 나열 순서와 무관하게 처음 전원을 켠 시점부터 각각 계산합니다.

## 입력

첫 줄에 단계 수 N과 질의 수 Q, 다음 N줄에 단계 길이와 완성량, 마지막 줄에 목표량 Q개가 주어집니다. 1≤N,Q≤1,000, 1≤목표량≤10¹⁵, 1≤길이≤100, 0≤완성량≤10⁹입니다. 한 주기의 완성량 합은 양수입니다.

## 출력

각 목표량 이상을 처음 완성한 시각을 질의 순서대로 출력하세요.',
    '{"samples":[{"input":"3 4\n2 0\n5 4\n1 3\n10 4 7 8\n","output":"15 7 8 15\n"}]}',
    '{"tests":[{"input":"1 1\n100 1\n1000000000000000\n","output":"100000000000000000\n"},{"input":"3 2\n2 7\n2 0\n3 0\n7 8\n","output":"2 9\n"},{"input":"3 2\n8 0\n1 8\n9 0\n8 9\n","output":"9 27\n"}]}',
    TRUE, 0, 'simulation', 13,
    '반복을 건너뛴 뒤 생산 정체까지 포함한 최초 시각',
    '목표를 이미 달성한 주기까지 건너뛰면 앞 시점을 놓칩니다. 주기 안에서도 같은 생산량에 해당하는 단계가 여러 개일 수 있습니다.',
    '한 주기의 생산량을 W로 두고 목표 G마다 (G−1)//W주기를 건너뜁니다. 남은 목표 이상이 처음 나오는 누적 생산량의 하한을 찾아 그 단계까지의 시간을 더합니다. O(N+Q log N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-tide-mill', 'simulation'),
    ('coala-tide-mill', 'cycle-skipping'),
    ('coala-tide-mill', 'binary-search'),
    ('coala-tide-mill', 'prefix-sum');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-warehouse-snapshot', '창고 센서의 동시 보정',
    '창고 센서는 나중에 합쳐지는 보정 기록을 보냅니다. 같은 시간 같은 칸에 도착한 보정량은 합쳐서 한 번만 적용합니다. 음수가 되면 0으로 보정합니다. 기록이 아예 없는 칸의 수량은 계속 0입니다.

## 입력

첫 줄에 칸 수 C와 기록 수 N이 주어집니다. 다음 N줄에 시각, 칸 번호, 보정량이 순서 없이 주어집니다. 1≤C≤10⁹, 1≤N≤2,000, 0≤시각≤10⁹, 1≤칸≤C, 보정량의 절댓값≤10⁹입니다.

## 출력

마지막 모든 칸 수량의 합과 보정이 끝난 시점들에서 한 칸에 저장됐던 역대 최댓값을 출력하세요.',
    '{"samples":[{"input":"3 5\n2 1 5\n1 1 -6\n1 1 3\n1 2 2\n2 1 -2\n","output":"5 3\n"}]}',
    '{"tests":[{"input":"999999999 1\n0 999999999 -7\n","output":"0 0\n"},{"input":"2 4\n1 1 8\n1 1 -8\n2 1 2\n2 2 5\n","output":"7 5\n"},{"input":"1 3\n3 1 -7\n1 1 10\n2 1 4\n","output":"7 14\n"}]}',
    TRUE, 0, 'simulation', 14,
    '동시 갱신을 집계해 희소 상태에 적용',
    '같은 시각 묶음의 보정량을 모두 더하기 전에는 음수 보정을 하지 마세요.',
    '시각별로 정렬하고 같은 시각에서 칸마다 보정량을 누적합니다. 그 묶음이 끝날 때만 칸 상태에 적용합니다. 해시 맵으로 기록된 칸만 관리합니다. 시간 O(N log N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-warehouse-snapshot', 'event-sweep'),
    ('coala-warehouse-snapshot', 'hash-map'),
    ('coala-warehouse-snapshot', 'simulation');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-parcel-reissue', '공방 택배의 보관 기한 연장',
    '택배를 접수할 때 물건마다 보관 시간을 정합니다. 번호가 같으면 새 택배로 교체하며 보관 기한도 다시 정합니다. 수령은 해당 번호가 아직 보관 중일 때만 성공합니다. 매 사건 직전, 그 시각까지 기한이 끝난 물건을 모두 내보냅니다.

## 입력

첫 줄에 사건 수 N, 다음 N줄에 시각 t, 연산, 택배 번호, 보관 시간 K가 주어집니다. 1은 접수이며 1≤K≤10⁹, 2는 수령이며 K=0입니다. 시각은 비감소하며 같은 시각은 입력 순서입니다. 1≤N≤2,000, 1≤번호≤10⁹, 0≤t≤10⁹입니다.

## 출력

수령 성공 횟수와 어느 사건 직후라도 동시에 보관했던 최대 택배 수를 출력하세요.',
    '{"samples":[{"input":"6\n0 1 3 4\n1 1 8 3\n2 1 3 8\n4 2 3 0\n5 2 8 0\n6 2 3 0\n","output":"1 2\n"}]}',
    '{"tests":[{"input":"1\n8 2 7 0\n","output":"0 0\n"},{"input":"4\n1 1 6 2\n1 2 6 0\n2 1 6 6\n3 2 6 0\n","output":"2 1\n"},{"input":"5\n0 1 1 9\n0 1 2 1\n1 1 2 1\n1 1 3 1\n1 2 1 0\n","output":"1 3\n"},{"input":"5\n0 1 3 100\n1 1 3 1\n2 1 4 2\n2 2 3 0\n3 2 4 0\n","output":"1 1\n"}]}',
    TRUE, 0, 'simulation', 15,
    '지연 사건과 현재 세대의 일치 검사',
    '이전 택배의 만료 알림이 같은 번호의 새 물건을 지우면 안 됩니다.',
    '만료 시각, 접수 순번, 번호를 최소 힙에 담습니다. 힙의 오래된 기록은 현재 접수 순번과 일치할 때만 맵에서 지웁니다. 수령도 맵을 갱신하며 힙은 건드리지 않습니다. 각 사건을 최대 한 번 넣고 빼므로 시간 O(N log N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-parcel-reissue', 'simulation'),
    ('coala-parcel-reissue', 'heap'),
    ('coala-parcel-reissue', 'hash-map');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-repeated-seal', '흔적을 남긴 봉인 표식',
    '봉인 표식을 차례대로 확인합니다. 같은 표식이 앞에 이미 있었다면 재등장으로 셉니다. 재등장 거리는 바로 앞에서 같은 표식이 찍힌 자리와 현재 자리의 차이입니다.

## 입력

첫 줄에 N, 둘째 줄에 표식 N개가 주어집니다. 1≤N≤3,000이며 표식은 길이 1~6의 영문 소문자입니다.

## 출력

재등장 횟수와 그 거리의 최댓값을 출력하세요. 재등장이 없으면 0 0을 출력하세요.',
    '{"samples":[{"input":"7\nab xy ab zz ab xy ab\n","output":"4 4\n"}]}',
    '{"tests":[{"input":"1\nq\n","output":"0 0\n"},{"input":"4\nz z z z\n","output":"3 1\n"},{"input":"4\nm n o m\n","output":"1 3\n"}]}',
    TRUE, 0, 'hash-string', 2,
    '키마다 직전 위치 기억하기',
    '첫 위치와 마지막 위치 중 무엇이 필요한지 구분하세요.',
    '각 표식을 본 직후 위치를 덮어씁니다. 갱신 전의 위치로 간격을 계산합니다. 평균 O(N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-repeated-seal', 'hash-map'),
    ('coala-repeated-seal', 'frequency');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-ribbon-proof', '쌍으로 온 리본 교정지',
    '두 리본의 같은 위치를 비교합니다. 글자가 같거나 둘 중 하나라도 물음표이면 호환됩니다. 물음표마다 서로 다른 글자를 뜻해도 됩니다.

## 입력

두 줄에 같은 길이 N인 리본 문자열이 하나씩 주어집니다. 문자는 영문 소문자 또는 ?이며 1≤N≤12,000입니다.

## 출력

호환되지 않는 칸 수와 호환이 끊기지 않는 최장 연속 구간 길이를 출력하세요.',
    '{"samples":[{"input":"ab?z?c\naxbzbd\n","output":"2 3\n"}]}',
    '{"tests":[{"input":"a\nb\n","output":"1 0\n"},{"input":"?\nz\n","output":"0 1\n"},{"input":"aaa???\n??abbb\n","output":"0 6\n"}]}',
    TRUE, 0, 'hash-string', 3,
    '조건부 문자 비교와 일치 구간 세기',
    '물음표가 있는 칸의 선택은 다른 칸에 영향을 주지 않습니다.',
    '같은 위치끼리 호환 여부를 판정합니다. 호환이면 현재 길이를 늘리고 아니면 길이를 0으로 되돌립니다. O(N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-ribbon-proof', 'string-parsing'),
    ('coala-ribbon-proof', 'array');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-tagline-fragments', '프로젝터 자막의 반복 조각',
    '자막 안에서 정확히 K글자로 연속한 모든 조각을 뽑습니다. 같은 조각이 겹쳐 등장해도 시작 위치가 다르면 별개로 셉니다. 최빈 조각이 여러 개면 사전순으로 첫 조각을 고릅니다.

## 입력

첫 줄에 K, 둘째 줄에 길이 N인 영문 소문자 자막이 주어집니다. 1≤K≤min(8,N), 1≤N≤10,000입니다.

## 출력

가장 자주 등장한 조각과 등장 횟수를 출력하세요.',
    '{"samples":[{"input":"2\nbababac\n","output":"ba 3\n"}]}',
    '{"tests":[{"input":"1\ndbcb\n","output":"b 2\n"},{"input":"4\naaaa\n","output":"aaaa 1\n"},{"input":"2\nazby\n","output":"az 1\n"},{"input":"8\n'
        || REPEAT('ab', 5000)
        || '\n","output":"abababab 4997\n"}]}',
    TRUE, 0, 'hash-string', 4,
    '겹치는 짧은 부분 문자열의 빈도와 동률',
    '한 칸씩 옮기면서 K글자를 키로 저장하세요.',
    '조각마다 횟수를 해시 맵에 더합니다. 최대 횟수와 사전순 동률 조건으로 키를 순회합니다. 평균 O(NK).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-tagline-fragments', 'hash-map'),
    ('coala-tagline-fragments', 'frequency');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-badge-family', '입장 배지의 글자 묶음',
    '배지 코드는 앞 K글자가 계열명이고 나머지가 개인 표식입니다. 같은 계열에서 같은 개인 표식이 거듭 나타나도 한 명입니다. 가장 사람이 많은 계열을 찾으세요.

## 입력

첫 줄에 K와 코드 수 N, 둘째 줄에 코드 N개가 주어집니다. 1≤K≤5, 1≤N≤1,000이고 각 코드는 길이 K+1~8의 영문 소문자입니다.

## 출력

최대 인원 계열명과 인원 수를 출력하세요. 동률이면 계열명이 사전순으로 작은 것을 고릅니다.',
    '{"samples":[{"input":"2 6\nabx abx aby cdx cdz cda\n","output":"cd 3\n"}]}',
    '{"tests":[{"input":"1 1\nab\n","output":"a 1\n"},{"input":"1 5\nba bb aa ab ab\n","output":"a 2\n"},{"input":"2 4\nxyabc xyab xzac xzab\n","output":"xy 2\n"}]}',
    TRUE, 0, 'hash-string', 5,
    '접두어별 고유한 접미어 집합',
    '계열표와 계열 내부 개인 표식 집합을 따로 둡니다.',
    '코드를 K번째에서 잘라 맵의 키와 집합의 원소로 씁니다. 집합 크기의 최대를 고릅니다. 최대 코드 길이 L에서 평균 O(NL).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-badge-family', 'hash-map'),
    ('coala-badge-family', 'hash-set'),
    ('coala-badge-family', 'string-parsing');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-mirror-shelf', '거울 서가의 통행 암호',
    '서가 입구의 암호 글줄은 반대편에서 보면 순서가 뒤집힙니다. 두 표기는 그대로 같거나 하나를 뒤집어 같다면 같은 암호입니다. 어떤 두 입구가 같은 암호인지도 셉니다.

## 입력

첫 줄에 입구 수 N, 둘째 줄에 암호 N개가 주어집니다. 1≤N≤2,000이며 암호는 길이 1~10의 영문 소문자입니다.

## 출력

서로 다른 암호 수와 같은 암호를 쓰는 두 입구의 쌍 수를 출력하세요. 순서만 다른 쌍은 한 번 셉니다.',
    '{"samples":[{"input":"6\ncat tac aba aba act dog\n","output":"4 2\n"}]}',
    '{"tests":[{"input":"1\nx\n","output":"1 0\n"},{"input":"3\nab ba ab\n","output":"1 3\n"},{"input":"4\nxyz zyx xzy yzx\n","output":"2 2\n"}]}',
    TRUE, 0, 'hash-string', 7,
    '대칭이 있는 표기의 대표값',
    '글줄과 뒤집은 글줄 중 사전순으로 앞선 쪽을 대표값으로 삼으세요.',
    '어느 방향으로 읽더라도 두 후보 집합이 같으므로 대표값도 같습니다. 빈도가 f이면 그 그룹은 f(f−1)/2쌍을 만듭니다. 평균 O(NL).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-mirror-shelf', 'hash-map'),
    ('coala-mirror-shelf', 'string-parsing');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-typewriter-rhythm', '타자기의 낯선 자판 배열',
    '타자기마다 키에 적힌 문자가 달라 같은 손놀림을 서로 다른 글줄로 옮깁니다. 두 글줄의 길이가 같고 어느 두 위치의 글자가 같다는 관계가 양쪽에서 모두 같으면 같은 손놀림입니다.

## 입력

첫 줄에 N, 둘째 줄에 글줄 N개가 주어집니다. 1≤N≤2,000이고 각 글줄은 길이 1~10의 영문 소문자입니다.

## 출력

하나의 손놀림으로 설명할 수 있는 글줄 수의 최댓값을 출력하세요.',
    '{"samples":[{"input":"6\naba xyzm mim bbc pqp fff\n","output":"3\n"}]}',
    '{"tests":[{"input":"1\nab\n","output":"1\n"},{"input":"3\na b c\n","output":"3\n"},{"input":"5\nxyyx sffs twww abab hhh\n","output":"2\n"}]}',
    TRUE, 0, 'hash-string', 8,
    '첫 등장 순번으로 반복 구조 정규화',
    '글줄에서 처음 본 문자를 없던 번호로 바꾸세요.',
    '첫 등장 순서대로 0, 1, …를 부여한 번호열이 같은지를 비교합니다. 글자 이름이 달라도 같은 위치 관계라면 번호열이 일치합니다. 평균 O(NL).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-typewriter-rhythm', 'hash-map'),
    ('coala-typewriter-rhythm', 'string-parsing');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-coded-traffic', '두 호출 부호 사이의 통화 장부',
    '관제는 보낸 쪽과 받은 쪽을 구별해 미확인 통화 횟수를 기록합니다. +는 방향 통화를 하나 추가하고, -는 해당 방향만 하나 확인 처리합니다. 없을 때 확인 처리를 해도 0입니다. ?는 한 방향에서 반대 방향의 횟수를 뺀 값을 묻습니다.

## 입력

첫 줄에 명령 수 N, 다음 N줄에 연산과 서로 다른 호출 부호 두 개가 주어집니다. 1≤N≤2,000, 부호는 길이 1~5의 영문 소문자이고 ?가 하나 이상 있습니다.

## 출력

각 질의의 부호 있는 차이를 한 줄에 하나씩 출력하세요.',
    '{"samples":[{"input":"6\n+ a bc\n+ b a\n? a b\n- a b\n? a bc\n? ab c\n","output":"-1\n1\n0\n"}]}',
    '{"tests":[{"input":"1\n? x y\n","output":"0\n"},{"input":"4\n+ a b\n- a b\n- a b\n? a b\n","output":"0\n"},{"input":"5\n+ a b\n+ b a\n+ a b\n? a b\n? b a\n","output":"1\n-1\n"}]}',
    TRUE, 0, 'hash-string', 9,
    '순서 있는 복합 키를 상태 변화와 함께 사용',
    '문자열을 단순히 이어 붙이면 (a, bc)와 (ab, c)가 겹칠 수 있습니다.',
    '순서가 있는 두 값의 쌍을 해시 키로 사용합니다. 질의에는 순방향과 역방향을 각각 찾아 뺍니다. 평균 O(NL).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-coded-traffic', 'hash-map'),
    ('coala-coded-traffic', 'frequency');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-archive-finder', '음성 기록의 가장 긴 자동완성',
    '검색 문장을 앞에서부터 읽습니다. 보관 제목 하나 이상이 그 문장의 접두어로 시작하는 동안 더 입력할 수 있습니다. 읽을 수 있었던 최장 길이에서 후보 제목이 몇 개였는지 표시합니다. 중복 제목은 개별 기록입니다.

## 입력

첫 줄에 제목 수 N과 질의 수 Q, 다음 N줄에 제목, 이후 Q줄에 질의가 주어집니다. 1≤N,Q≤1,000이며 모든 문자열은 길이 1~12의 영문 소문자입니다.

## 출력

질의마다 유효한 최대 접두어 길이와 그때 후보 수를 출력하세요. 한 글자도 유효하지 않으면 0 0입니다.',
    '{"samples":[{"input":"4 3\nare\nart\nart\nax\nartist\narc\nz\n","output":"3 2\n2 3\n0 0\n"}]}',
    '{"tests":[{"input":"1 1\nx\nx\n","output":"1 1\n"},{"input":"3 2\na\naa\naaa\naaaa\nab\n","output":"3 1\n1 3\n"},{"input":"2 2\nxyz\nxyz\nxy\nxz\n","output":"2 2\n1 2\n"}]}',
    TRUE, 0, 'hash-string', 10,
    '접두어 깊이와 서브트리 통과 빈도',
    '트라이에 제목을 넣으면서 노드가 몇 번 통과되었는지 셀 수 있습니다.',
    '제목을 삽입할 때 지난 각 노드에 통과 횟수를 더합니다. 질의는 글자 방향으로 계속 이동하고 마지막 유효 노드의 깊이와 통과 수를 반환합니다. 시간은 입력 문자열 길이의 합에 비례합니다.'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-archive-finder', 'trie'),
    ('coala-archive-finder', 'string-parsing');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-watermark-pairs', '두 번 도착한 음원 워터마크',
    '음원에서 같은 워터마크가 여러 번 시작됩니다. 시작 지점이 다른 두 검출 위치를 잡았을 때, 시작점 사이가 K칸 이하인 순서 없는 쌍을 셉니다. 검출 구간이 겹쳐도 인정합니다.

## 입력

첫 줄에 길이 N의 음원 코드, 둘째 줄에 길이 M의 워터마크, 셋째 줄에 K가 주어집니다. 두 문자열은 영문 소문자이며 1≤N≤16,000, 1≤M≤4,000, 0≤K≤N입니다.

## 출력

조건에 맞는 두 검출 위치 쌍의 수를 출력하세요.',
    '{"samples":[{"input":"abababa\naba\n2\n","output":"2\n"}]}',
    '{"tests":[{"input":"a\na\n0\n","output":"0\n"},{"input":"aaaaaa\naa\n3\n","output":"9\n"},{"input":"abc\nzz\n2\n","output":"0\n"},{"input":"'
        || REPEAT('a', 12000)
        || '\n'
        || REPEAT('a', 3000)
        || '\n4000\n","output":"28002000\n"}]}',
    TRUE, 0, 'hash-string', 12,
    '문자열 일치 지점과 거리 제한 쌍',
    '일치의 시작점만 모은 다음 움직이는 왼쪽 경계를 쓰세요.',
    'KMP에서 한 번 일치해도 실패 함수로 다음 겹침을 이어갑니다. 시작점이 오름차순으로 모이므로 각 오른쪽 위치에서 간격이 K를 넘는 왼쪽 위치만 제외합니다. O(N+M).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-watermark-pairs', 'kmp'),
    ('coala-watermark-pairs', 'two-pointers');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-chorus-cues', '합창 리허설의 앞부분 단서',
    '연습 신호와 녹음 코드가 있습니다. 녹음의 시작 위치 하나를 고르고 거기서부터 신호 앞부분을 얼마나 길게 따라가는지 셉니다. 녹음이 끝나는 곳에서도 일치가 끝납니다.

## 입력

첫 줄에 신호, 둘째 줄에 녹음 코드가 주어집니다. 영문 소문자 문자열이며 각 길이는 1~12,000입니다.

## 출력

가능한 최장 일치 길이와 그 길이를 얻는 녹음 시작 위치의 수를 출력하세요. 일치가 전혀 없으면 녹음의 모든 시작 위치를 셉니다.',
    '{"samples":[{"input":"aaaaab\naaaacaaaaa\n","output":"5 1\n"}]}',
    '{"tests":[{"input":"x\nyyy\n","output":"0 3\n"},{"input":"ab\nababab\n","output":"2 3\n"},{"input":"abcdef\nabc\n","output":"3 1\n"},{"input":"'
        || REPEAT('a', 12000)
        || '\n'
        || REPEAT('a', 11999)
        || 'b\n","output":"11999 1\n"}]}',
    TRUE, 0, 'hash-string', 13,
    '모든 위치의 접두 일치 길이를 한 번에 계산',
    '신호와 녹음 사이에 입력에 없는 구분자를 넣어 Z 값을 구하세요.',
    '신호#녹음의 Z 값을 구합니다. 녹음 위치에 해당하는 Z 값만 모으면 비교하는 접두어는 항상 신호로 시작하고 신호보다 길어질 수 없습니다. O(N+M).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-chorus-cues', 'z-function'),
    ('coala-chorus-cues', 'string-parsing');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-caption-alerts', '생방송 자막 알림의 종료점',
    '경보 사전에 있는 하나 이상의 표현이 끝나는 자막 위치에는 표시를 남깁니다. 한 위치에서 여러 표현이 동시에 끝나면 표시는 하나만 남기되 총 검출 건수에는 각각 더합니다. 동일한 표현이 여러 사전 행에 있으면 각 행이 독립된 경보입니다.

## 입력

첫 줄에 사전 크기 N, 다음 N줄에 표현, 마지막 줄에 자막이 주어집니다. 모두 영문 소문자입니다. 1≤N≤1,000, 표현 하나의 길이는 1~15, 자막 길이는 1~10,000입니다.

## 출력

표시한 위치 수와 총 검출 건수를 출력하세요.',
    '{"samples":[{"input":"4\na\nba\naba\na\nababa\n","output":"3 10\n"}]}',
    '{"tests":[{"input":"1\nz\naaa\n","output":"0 0\n"},{"input":"3\na\naa\naaa\naaaa\n","output":"4 9\n"},{"input":"2\nab\nb\nabab\n","output":"2 4\n"},{"input":"5\na\naa\naaa\naaaa\naaaaa\n'
        || REPEAT('a', 10000)
        || '\n","output":"10000 49990\n"}]}',
    TRUE, 0, 'hash-string', 14,
    '여러 패턴의 종료점 수와 일치 횟수 분리',
    '실패 링크에서 끝난 패턴도 같은 위치의 검출입니다.',
    '아호 코라식 트라이를 만들고 실패 링크를 BFS로 구합니다. 각 상태에 해당 접미어에서 끝나는 패턴의 수를 누적합니다. 자막을 한 번 읽으며 그 수와 0보다 큰지를 각각 합산합니다.'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-caption-alerts', 'aho-corasick'),
    ('coala-caption-alerts', 'trie'),
    ('coala-caption-alerts', 'queue');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-signal-identical', '동판의 겹쳐 새긴 서명',
    '동판은 홀수 칸과 짝수 칸을 번갈아 다른 도구로 새깁니다. 서로 다른 도구로 시작하고 완전히 같은 글자로 이어지는 서명 두 개를 찾습니다. 두 서명이 서로 겹쳐도 됩니다. 여러 최장 서명이 있으면 사전순으로 앞서는 것을 고릅니다.

## 입력

길이 N인 영문 소문자 글줄이 한 줄에 주어집니다. 1≤N≤12,000입니다.

## 출력

가장 긴 반복 서명의 길이와 그 서명을 출력하세요. 없으면 0 -를 출력하세요.',
    '{"samples":[{"input":"cabbacabb\n","output":"4 cabb\n"}]}',
    '{"tests":[{"input":"x\n","output":"0 -\n"},{"input":"abcdef\n","output":"0 -\n"},{"input":"zzzz\n","output":"3 zzz\n"},{"input":"cabcaabc\n","output":"2 ca\n"},{"input":"'
        || REPEAT('abc', 3000)
        || '\n","output":"8997 '
        || REPEAT('abc', 2999)
        || '\n"}]}',
    TRUE, 0, 'hash-string', 15,
    '인접 접미사에서 출발 칸 부류가 교차하는 경계 찾기',
    '접미사를 사전순으로 세우면 공통 접두어를 공유하는 접미사들이 모입니다.',
    '배증법으로 접미사 배열을 만들고 인접 LCP를 계산합니다. 같은 접두어를 공유하는 연속 구간에 홀수·짝수 위치가 둘 다 있으면 인접한 두 접미사의 홀짝이 다른 경계가 적어도 하나 있습니다. 그 경계들의 최대 LCP만 고릅니다. 비교 정렬 배증은 O(N log²N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-signal-identical', 'suffix-array'),
    ('coala-signal-identical', 'string-parsing');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-glaze-tokens', '유약 온도가 지운 토큰',
    '토큰에 부호 있는 온도가 적혀 있습니다. 새 토큰을 놓을 때 맨 위 토큰과 온도 합이 0이면 두 장을 바로 치웁니다. 그 외에는 새 토큰을 맨 위에 얹습니다. 두 장을 치운 뒤 추가 상쇄는 하지 않습니다.

## 입력

첫 줄에 N, 둘째 줄에 온도 N개가 주어집니다. 1≤N≤4,000, 1≤|온도|≤10⁹입니다.

## 출력

상쇄 횟수와 남은 토큰 온도 합을 출력하세요.',
    '{"samples":[{"input":"6\n3 2 -2 -3 8 -5\n","output":"2 3\n"}]}',
    '{"tests":[{"input":"1\n8\n","output":"0 8\n"},{"input":"5\n1 1 -1 -1 -1\n","output":"2 -1\n"},{"input":"4\n-2 -2 -2 -2\n","output":"0 -8\n"}]}',
    TRUE, 0, 'stack-queue', 2,
    '스택의 최근 값과 새 값의 상쇄',
    '상쇄 조건은 배열의 마지막에 남아 있는 토큰에만 적용됩니다.',
    '스택 맨 위와 후보의 합으로 연산을 결정합니다. 마지막에 스택을 합산합니다. 시간과 공간 O(N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-glaze-tokens', 'stack');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-dispatch-lot', '묶음으로 나가는 우편물',
    '우편물은 받은 순서대로 보냅니다. 발송 요청이 K개일 때 K개 이상 쌓여 있으면 앞에서 K개를 보내고 무게 합을 적습니다. 부족하면 하나도 보내지 않고 -1을 적습니다.

## 입력

첫 줄에 명령 수 N, 다음 N줄에 연산과 값이 주어집니다. 1 W는 무게 W의 접수, 2 K는 K개 발송입니다. 1≤N≤3,000, 1≤W≤10⁹, 1≤K≤N입니다.

## 출력

발송 요청의 결과를 순서대로 출력한 뒤 남은 우편물 수를 덧붙이세요. 값들은 공백으로 구분합니다.',
    '{"samples":[{"input":"6\n1 5\n1 7\n2 3\n1 9\n2 2\n1 1\n","output":"-1 12 2\n"}]}',
    '{"tests":[{"input":"1\n2 1\n","output":"-1 0\n"},{"input":"2\n1 8\n1 9\n","output":"2\n"},{"input":"4\n1 5\n2 1\n2 1\n1 9\n","output":"5 -1 1\n"}]}',
    TRUE, 0, 'stack-queue', 3,
    'FIFO 묶음 검사와 전체 실패 처리',
    '큐 길이를 검사하고 나서 꺼내기 시작하세요.',
    '덱의 뒤에 접수하고 성공할 때만 앞에서 꺼냅니다. 전체 꺼내기 횟수는 전체 접수 횟수 이하여서 O(N)입니다.'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-dispatch-lot', 'queue'),
    ('coala-dispatch-lot', 'simulation');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-envelope-latches', '겹쳐 닫는 표본 봉투',
    '표본 봉투를 차례대로 엽니다. 닫으라는 봉투가 현재 가장 최근에 연 봉투와 같은 번호일 때만 닫히며, 실패하면 열린 순서는 그대로입니다. 같은 번호 봉투를 여러 번 열 수 있습니다.

## 입력

첫 줄에 명령 수 N, 다음 N줄에 연산 문자와 번호가 주어집니다. O는 열기, C는 닫기입니다. 1≤N≤3,000, 1≤번호≤10⁹입니다.

## 출력

정상적으로 닫힌 횟수, 닫기 실패 횟수, 동시에 열렸던 최대 봉투 수를 출력하세요.',
    '{"samples":[{"input":"7\nO 2\nO 2\nC 1\nO 9\nC 9\nC 2\nC 9\n","output":"2 2 3\n"}]}',
    '{"tests":[{"input":"1\nC 1\n","output":"0 1 0\n"},{"input":"4\nO 5\nO 5\nC 5\nC 5\n","output":"2 0 2\n"},{"input":"3\nO 8\nO 9\nC 8\n","output":"0 1 2\n"}]}',
    TRUE, 0, 'stack-queue', 4,
    '종류 일치와 실패 후 스택 상태',
    '닫기 실패가 발생하면 스택을 건드리지 않습니다.',
    '닫기 요청과 최상단 봉투 번호가 같을 때만 제거합니다. 삽입 직후의 스택 크기로 최대 깊이를 구합니다. O(N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-envelope-latches', 'stack'),
    ('coala-envelope-latches', 'simulation');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-reversible-rack', '돌려 쓰는 표본 걸이',
    '걸이는 빈 상태로 시작합니다. 앞이나 뒤의 끝에 표본을 붙일 수 있습니다. 걸이를 뒤집으면 전체 순서가 역순이 되며 이후 앞과 뒤는 뒤집힌 상태를 기준으로 합니다.

## 입력

첫 줄에 명령 수 N, 다음 N줄에 연산과 정수 x가 주어집니다. 1 x는 앞에 붙이기, 2 x는 뒤에 붙이기, 3 0은 뒤집기입니다. 1≤N≤3,000, 1≤표본 번호≤10⁹이며 표본이 하나 이상 들어옵니다.

## 출력

마지막 기준에서 앞부터 표본 번호를 출력하세요.',
    '{"samples":[{"input":"6\n1 8\n2 5\n3 0\n1 7\n3 0\n2 2\n","output":"8 5 7 2\n"}]}',
    '{"tests":[{"input":"1\n1 5\n","output":"5\n"},{"input":"4\n3 0\n2 1\n1 2\n3 0\n","output":"1 2\n"},{"input":"4\n2 2\n2 6\n3 0\n3 0\n","output":"2 6\n"}]}',
    TRUE, 0, 'stack-queue', 5,
    '논리적 앞뒤와 물리 저장 방향 분리',
    '실제 뒤집기는 미루고 어느 쪽이 앞인지만 기억하세요.',
    '덱과 방향 표시를 사용합니다. 뒤집을 때는 방향만 바꾸고 새 표본의 삽입 위치를 선택합니다. 마지막에 필요한 방향으로 순회합니다. O(N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-reversible-rack', 'deque'),
    ('coala-reversible-rack', 'simulation');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-recheck-line', '복구 검수대의 재검 순번',
    '검수대에서는 항상 맨 앞 제품을 확인합니다. 당일 승인 코드와 일치하면 완료합니다. 다르면 그 제품을 맨 뒤로 보내지만, 이미 K번 맨 뒤로 보낸 제품은 다음 검수에서 결과와 관계없이 완료합니다. 대기 중인 제품이 없으면 검수는 지나갑니다.

## 입력

첫 줄에 명령 수 N과 K, 다음 N줄에 1 코드(접수) 또는 2 코드(검수)가 주어집니다. 1≤N≤2,500, 0≤K≤N, 1≤코드≤10⁹입니다.

## 출력

완료된 제품 코드들을 완료 순서대로 출력하고 마지막에 남은 제품 수를 출력하세요.',
    '{"samples":[{"input":"7 1\n1 7\n1 3\n2 1\n2 3\n2 9\n2 9\n1 4\n","output":"3 7 1\n"}]}',
    '{"tests":[{"input":"1 0\n2 1\n","output":"0\n"},{"input":"4 0\n1 5\n1 7\n2 8\n2 6\n","output":"5 7 0\n"},{"input":"5 2\n1 2\n2 1\n2 2\n1 4\n2 1\n","output":"2 1\n"}]}',
    TRUE, 0, 'stack-queue', 7,
    '큐 항목에 누적 이력을 함께 저장',
    '같은 코드 제품도 서로 다른 재검 횟수를 가질 수 있습니다.',
    '큐에 코드와 재검 횟수 쌍을 넣습니다. 한 검수는 앞에서 한 제품만 처리합니다. 전체 시간 O(N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-recheck-line', 'queue'),
    ('coala-recheck-line', 'simulation');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-fitting-room-lines', '두 수선 창구의 줄 옮기기',
    '수선 창구 두 곳에 대기자가 있습니다. 담당 창구에서 앞 K명을 다른 창구 뒤로 넘긴 뒤 다음 한 명을 접수합니다. 대기자가 K명 이하라면 마지막 한 사람은 원래 창구에 남겨 접수합니다. 대기자가 없으면 -1을 기록합니다.

## 입력

첫 줄에 두 줄의 초기 인원 A, B와 회차 수 Q가 주어집니다. 둘째 줄과 셋째 줄에 각 줄의 번호가 순서대로 주어집니다. 이어 Q줄에 담당 창구 번호 1 또는 2와 K가 주어집니다. 1≤A,B≤500, 1≤Q≤500, 0≤K≤A+B이며 번호는 1~10⁹입니다.

## 출력

접수한 번호들을 순서대로 출력하고 마지막에 각 창구의 남은 인원을 차례대로 출력하세요.',
    '{"samples":[{"input":"3 2 3\n1 2 3\n4 5\n1 1\n2 2\n1 5\n","output":"2 1 5 0 2\n"}]}',
    '{"tests":[{"input":"1 1 2\n12\n9\n1 2\n1 2\n","output":"12 -1 0 1\n"},{"input":"2 1 1\n2 3\n6\n1 0\n","output":"2 1 1\n"},{"input":"1 3 2\n1\n90 80 70\n2 4\n1 3\n","output":"70 80 0 2\n"}]}',
    TRUE, 0, 'stack-queue', 8,
    '두 FIFO 사이 묶음 이송의 순서',
    '넘기는 횟수에는 원래 창구에 한 사람을 남긴다는 조건이 필요합니다.',
    '두 큐를 만들고 앞에서 꺼낸 순서대로 상대의 뒤에 넣습니다. Q회 중 실제 옮긴 전체 인원 R에 대해 O(A+B+Q+R).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-fitting-room-lines', 'queue'),
    ('coala-fitting-room-lines', 'simulation');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-paint-layer-minimum', '도막을 걷어낸 뒤의 두께',
    '판 위에 두께가 다른 도막을 한 겹씩 바릅니다. 맨 위에서 지정한 겹 수만큼 걷어낼 수 있습니다. 겹 수가 모자라면 전부 걷어냅니다. 각 질의는 남아 있는 겹 가운데 최소 두께를 묻습니다.

## 입력

첫 줄에 명령 수 N, 다음 N줄에 1 x(두께 x 추가), 2 k(위에서 k겹 제거), 3 0(질의)이 주어집니다. 1≤N≤3,000, 1≤x≤10⁹, 1≤k≤N이고 질의는 하나 이상입니다.

## 출력

질의마다 최소 두께를 출력하고 판이 비어 있으면 -1을 출력하세요.',
    '{"samples":[{"input":"8\n1 8\n1 2\n1 9\n3 0\n2 2\n3 0\n2 7\n3 0\n","output":"2 8 -1\n"}]}',
    '{"tests":[{"input":"1\n3 0\n","output":"-1\n"},{"input":"4\n1 2\n1 2\n2 1\n3 0\n","output":"2\n"},{"input":"5\n1 7\n1 3\n2 5\n1 10\n3 0\n","output":"10\n"}]}',
    TRUE, 0, 'stack-queue', 9,
    '스택 깊이에 따라 되살아나는 이전 최솟값',
    '한 겹을 올릴 당시 그 아래까지의 최솟값도 함께 보관하세요.',
    '스택의 각 깊이에 그 깊이까지의 최솟값을 저장합니다. 위에서 제거하면 이전 최솟값이 다시 맨 위가 됩니다. 모든 겹은 최대 한 번씩 삽입·삭제되어 O(N)입니다.'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-paint-layer-minimum', 'stack');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-bubble-rupture', '기포막을 깨는 다음 압력',
    '압력 기록마다 막이 하나 생깁니다. 이후 자기 기록보다 압력이 엄격히 높은 첫 기록에서 막이 깨집니다. 끝까지 더 높은 기록을 만나지 못한 막은 통계에서 제외합니다.

## 입력

첫 줄에 N, 둘째 줄에 압력 N개가 주어집니다. 1≤N≤9,000이고 값은 0 이상 10⁸ 이하입니다.

## 출력

깨진 막 수와 각 막이 생긴 위치부터 깨진 위치까지 간격의 합을 출력하세요.',
    '{"samples":[{"input":"6\n4 4 2 3 8 1\n","output":"4 9\n"}]}',
    '{"tests":[{"input":"1\n0\n","output":"0 0\n"},{"input":"3\n2 2 2\n","output":"0 0\n"},{"input":"5\n5 1 2 3 4\n","output":"3 3\n"},{"input":"8001\n'
        || REPEAT('0 ', 8000)
        || '1\n","output":"8000 32004000\n"}]}',
    TRUE, 0, 'stack-queue', 10,
    '팝을 일으킨 위치의 통계 누적',
    '같은 압력은 막을 깨지 않습니다.',
    '아직 깨지지 않은 막을 압력이 감소하는 스택에 보관합니다. 새 압력보다 작은 막을 꺼내며 현재 인덱스와 저장 인덱스의 차를 더합니다. O(N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-bubble-rupture', 'monotonic-stack');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-sail-stretch', '돛 시험 구간의 풍속 편차',
    'K회 연속 관측마다 최고 풍속에서 최저 풍속을 뺀 값을 편차로 적습니다. 가능한 모든 시작 위치에 대한 편차의 합을 구하세요.

## 입력

첫 줄에 N, K, 둘째 줄에 풍속 N개가 주어집니다. 1≤K≤N≤12,000, 0≤풍속≤10⁸입니다.

## 출력

모든 길이 K 구간의 편차 합을 출력하세요.',
    '{"samples":[{"input":"6 3\n1 5 3 4 9 2\n","output":"19\n"}]}',
    '{"tests":[{"input":"1 1\n40\n","output":"0\n"},{"input":"4 4\n9 9 0 7\n","output":"9\n"},{"input":"5 1\n9 2 8 1 2\n","output":"0\n"},{"input":"9000 4500\n'
        || REPEAT('1 9 ', 4499)
        || '1 9\n","output":"36008\n"}]}',
    TRUE, 0, 'stack-queue', 12,
    '고정 창의 최소와 최대 동시 유지',
    '최소 후보 덱과 최대 후보 덱의 앞이 현재 답입니다.',
    '값이 단조인 인덱스 덱 두 개를 유지합니다. 창 밖에 나간 후보는 앞에서, 새 값에 밀린 후보는 뒤에서 뺍니다. 각 위치를 덱마다 최대 한 번씩 넣고 꺼내므로 O(N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-sail-stretch', 'monotonic-deque'),
    ('coala-sail-stretch', 'sliding-window');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-twisting-ribbon', '온도 눈금 리본의 뒤집기',
    '리본 끝에 온도 태그를 붙입니다. 기준 보정을 하면 현재 태그들의 온도가 같은 양만큼 바뀝니다. 리본을 뒤집으면 앞뒤가 바뀝니다. 앞쪽 태그를 떼었다면 그때의 온도를 장부에 적습니다. 없으면 아무것도 하지 않습니다.

## 입력

첫 줄에 명령 수 N, 다음 N줄에 1 x(현재 뒤에 온도 x 붙임), 2 d(달린 모든 태그에 d를 더함), 3 0(뒤집음), 4 0(현재 앞에서 제거)이 주어집니다. 1≤N≤2,000이며 x와 d의 절댓값은 10⁹ 이하입니다.

## 출력

떼어 낸 태그 온도의 총합과 남은 태그 수를 출력하세요.',
    '{"samples":[{"input":"8\n1 5\n1 8\n2 4\n3 0\n4 0\n1 10\n2 -1\n4 0\n","output":"20 1\n"}]}',
    '{"tests":[{"input":"1\n4 0\n","output":"0 0\n"},{"input":"4\n2 -50\n1 3\n4 0\n3 0\n","output":"3 0\n"},{"input":"5\n1 1\n2 10\n1 3\n4 0\n4 0\n","output":"14 0\n"}]}',
    TRUE, 0, 'stack-queue', 13,
    '방향 반전과 전체 덧셈을 모두 지연',
    '기준 보정 이전에 붙은 것과 이후에 붙은 것을 구별할 수 있도록 저장하세요.',
    '전체 덧셈 누적값을 보관해 x에서 그 누적값을 뺀 수를 저장합니다. 제거할 때 현재 누적을 더합니다. 방향은 불리언 값으로 유지합니다. 전체 O(N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-twisting-ribbon', 'deque'),
    ('coala-twisting-ribbon', 'simulation');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-stencil-witness', '판각 기록의 양쪽 증인',
    '각 판각의 농도를 기록합니다. 현재보다 낮은 농도로 새긴 최근 기록과 현재보다 높은 농도로 새긴 최근 기록이 둘 다 있을 때만 증인 점수를 냅니다. 더 가까운 증인과 현재 사이의 위치 차이가 점수입니다.

## 입력

첫 줄에 기록 수 N, 둘째 줄에 농도 N개가 주어집니다. 1≤N≤10,000이고 농도는 0 이상 10⁸ 이하입니다.

## 출력

모든 판각의 증인 점수를 합해 출력하세요.',
    '{"samples":[{"input":"6\n4 1 7 4 4 6\n","output":"4\n"}]}',
    '{"tests":[{"input":"1\n0\n","output":"0\n"},{"input":"5\n1 2 3 4 5\n","output":"0\n"},{"input":"4\n5 1 3 3\n","output":"3\n"},{"input":"9600\n'
        || REPEAT('5 1 5 2 ', 2399)
        || '5 1 5 2\n","output":"2400\n"}]}',
    TRUE, 0, 'stack-queue', 14,
    '두 종류의 엄격한 최근 조건 결합',
    '가까운 작은 값과 가까운 큰 값은 서로 다른 스택에서 찾을 수 있습니다.',
    '현재와 같거나 큰 값을 하나의 스택에서 제거하고, 같거나 작은 값을 다른 스택에서 제거합니다. 둘의 맨 위 인덱스가 모두 있다면 더 큰 인덱스와의 간격을 더합니다. O(N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-stencil-witness', 'monotonic-stack'),
    ('coala-stencil-witness', 'array');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-rolling-splices', '타임라인의 점점 당기는 컷',
    '편집기가 장면을 끝에 붙일 때마다 재생 시작점도 지정합니다. 잘라 낸 앞부분을 되살릴 수 없어서 시작점은 오른쪽으로만 움직입니다. 현재 구간의 최저 밝기와 같은 최저 밝기를 가진 장면 수를 기록합니다.

## 입력

첫 줄에 장면 수 N, 다음 N줄에서 i번째 줄은 재생 시작점 L과 새 장면 밝기 V입니다. 1≤N≤3,000, 1≤L≤i, L은 비감소, 0≤V≤10⁸입니다.

## 출력

매 장면을 추가한 직후 최소 밝기와 그 밝기를 가진 장면 수를 한 줄에 출력하세요.',
    '{"samples":[{"input":"5\n1 8\n1 4\n2 4\n3 9\n5 2\n","output":"8 1\n4 1\n4 2\n4 1\n2 1\n"}]}',
    '{"tests":[{"input":"1\n1 7\n","output":"7 1\n"},{"input":"4\n1 8\n2 8\n3 7\n4 6\n","output":"8 1\n8 1\n7 1\n6 1\n"},{"input":"4\n1 7\n1 4\n1 2\n1 0\n","output":"7 1\n4 1\n2 1\n0 1\n"},{"input":"200'
        || REPEAT('0\n1 1', 2000)
        || '0\n","output":"10 1\n10 2\n10 3\n10 4\n10 5\n10 6\n10 7\n10 8\n10 9\n10 10\n10 11\n10 12\n10 13\n10 14\n10 15\n10 16\n10 17\n10 18\n10 19\n10 20\n10 21\n10 22\n10 23\n10 24\n10 25\n10 26\n10 27\n10 28\n10 29\n10 30\n10 31\n10 32\n10 33\n10 34\n10 35\n10 36\n10 37\n10 38\n10 39\n10 40\n10 41\n10 42\n10 43\n10 44\n10 45\n10 46\n10 47\n10 48\n10 49\n10 50\n10 51\n10 52\n10 53\n10 54\n10 55\n10 56\n10 57\n10 58\n10 59\n10 60\n10 61\n10 62\n10 63\n10 64\n10 65\n10 66\n10 67\n10 68\n10 69\n10 70\n10 71\n10 72\n10 73\n10 74\n10 75\n10 76\n10 77\n10 78\n10 79\n10 80\n10 81\n10 82\n10 83\n10 84\n10 85\n10 86\n10 87\n10 88\n10 89\n10 90\n10 91\n10 92\n10 93\n10 94\n10 95\n10 96\n10 97\n10 98\n10 99\n10 100\n10 101\n10 102\n10 103\n10 104\n10 105\n10 106\n10 107\n10 108\n10 109\n10 110\n10 111\n10 112\n10 113\n10 114\n10 115\n10 116\n10 117\n10 118\n10 119\n10 120\n10 121\n10 122\n10 123\n10 124\n10 125\n10 126\n10 127\n10 128\n10 129\n10 130\n10 131\n10 132\n10 133\n10 134\n10 135\n10 136\n10 137\n10 138\n10 139\n10 140\n10 141\n10 142\n10 143\n10 144\n10 145\n10 146\n10 147\n10 148\n10 149\n10 150\n10 151\n10 152\n10 153\n10 154\n10 155\n10 156\n10 157\n10 158\n10 159\n10 160\n10 161\n10 162\n10 163\n10 164\n10 165\n10 166\n10 167\n10 168\n10 169\n10 170\n10 171\n10 172\n10 173\n10 174\n10 175\n10 176\n10 177\n10 178\n10 179\n10 180\n10 181\n10 182\n10 183\n10 184\n10 185\n10 186\n10 187\n10 188\n10 189\n10 190\n10 191\n10 192\n10 193\n10 194\n10 195\n10 196\n10 197\n10 198\n10 199\n10 200\n10 201\n10 202\n10 203\n10 204\n10 205\n10 206\n10 207\n10 208\n10 209\n10 210\n10 211\n10 212\n10 213\n10 214\n10 215\n10 216\n10 217\n10 218\n10 219\n10 220\n10 221\n10 222\n10 223\n10 224\n10 225\n10 226\n10 227\n10 228\n10 229\n10 230\n10 231\n10 232\n10 233\n10 234\n10 235\n10 236\n10 237\n10 238\n10 239\n10 240\n10 241\n10 242\n10 243\n10 244\n10 245\n10 246\n10 247\n10 248\n10 249\n10 250\n10 251\n10 252\n10 253\n10 254\n10 255\n10 256\n10 257\n10 258\n10 259\n10 260\n10 261\n10 262\n10 263\n10 264\n10 265\n10 266\n10 267\n10 268\n10 269\n10 270\n10 271\n10 272\n10 273\n10 274\n10 275\n10 276\n10 277\n10 278\n10 279\n10 280\n10 281\n10 282\n10 283\n10 284\n10 285\n10 286\n10 287\n10 288\n10 289\n10 290\n10 291\n10 292\n10 293\n10 294\n10 295\n10 296\n10 297\n10 298\n10 299\n10 300\n10 301\n10 302\n10 303\n10 304\n10 305\n10 306\n10 307\n10 308\n10 309\n10 310\n10 311\n10 312\n10 313\n10 314\n10 315\n10 316\n10 317\n10 318\n10 319\n10 320\n10 321\n10 322\n10 323\n10 324\n10 325\n10 326\n10 327\n10 328\n10 329\n10 330\n10 331\n10 332\n10 333\n10 334\n10 335\n10 336\n10 337\n10 338\n10 339\n10 340\n10 341\n10 342\n10 343\n10 344\n10 345\n10 346\n10 347\n10 348\n10 349\n10 350\n10 351\n10 352\n10 353\n10 354\n10 355\n10 356\n10 357\n10 358\n10 359\n10 360\n10 361\n10 362\n10 363\n10 364\n10 365\n10 366\n10 367\n10 368\n10 369\n10 370\n10 371\n10 372\n10 373\n10 374\n10 375\n10 376\n10 377\n10 378\n10 379\n10 380\n10 381\n10 382\n10 383\n10 384\n10 385\n10 386\n10 387\n10 388\n10 389\n10 390\n10 391\n10 392\n10 393\n10 394\n10 395\n10 396\n10 397\n10 398\n10 399\n10 400\n10 401\n10 402\n10 403\n10 404\n10 405\n10 406\n10 407\n10 408\n10 409\n10 410\n10 411\n10 412\n10 413\n10 414\n10 415\n10 416\n10 417\n10 418\n10 419\n10 420\n10 421\n10 422\n10 423\n10 424\n10 425\n10 426\n10 427\n10 428\n10 429\n10 430\n10 431\n10 432\n10 433\n10 434\n10 435\n10 436\n10 437\n10 438\n10 439\n10 440\n10 441\n10 442\n10 443\n10 444\n10 445\n10 446\n10 447\n10 448\n10 449\n10 450\n10 451\n10 452\n10 453\n10 454\n10 455\n10 456\n10 457\n10 458\n10 459\n10 460\n10 461\n10 462\n10 463\n10 464\n10 465\n10 466\n10 467\n10 468\n10 469\n10 470\n10 471\n10 472\n10 473\n10 474\n10 475\n10 476\n10 477\n10 478\n10 479\n10 480\n10 481\n10 482\n10 483\n10 484\n10 485\n10 486\n10 487\n10 488\n10 489\n10 490\n10 491\n10 492\n10 493\n10 494\n10 495\n10 496\n10 497\n10 498\n10 499\n10 500\n10 501\n10 502\n10 503\n10 504\n10 505\n10 506\n10 507\n10 508\n10 509\n10 510\n10 511\n10 512\n10 513\n10 514\n10 515\n10 516\n10 517\n10 518\n10 519\n10 520\n10 521\n10 522\n10 523\n10 524\n10 525\n10 526\n10 527\n10 528\n10 529\n10 530\n10 531\n10 532\n10 533\n10 534\n10 535\n10 536\n10 537\n10 538\n10 539\n10 540\n10 541\n10 542\n10 543\n10 544\n10 545\n10 546\n10 547\n10 548\n10 549\n10 550\n10 551\n10 552\n10 553\n10 554\n10 555\n10 556\n10 557\n10 558\n10 559\n10 560\n10 561\n10 562\n10 563\n10 564\n10 565\n10 566\n10 567\n10 568\n10 569\n10 570\n10 571\n10 572\n10 573\n10 574\n10 575\n10 576\n10 577\n10 578\n10 579\n10 580\n10 581\n10 582\n10 583\n10 584\n10 585\n10 586\n10 587\n10 588\n10 589\n10 590\n10 591\n10 592\n10 593\n10 594\n10 595\n10 596\n10 597\n10 598\n10 599\n10 600\n10 601\n10 602\n10 603\n10 604\n10 605\n10 606\n10 607\n10 608\n10 609\n10 610\n10 611\n10 612\n10 613\n10 614\n10 615\n10 616\n10 617\n10 618\n10 619\n10 620\n10 621\n10 622\n10 623\n10 624\n10 625\n10 626\n10 627\n10 628\n10 629\n10 630\n10 631\n10 632\n10 633\n10 634\n10 635\n10 636\n10 637\n10 638\n10 639\n10 640\n10 641\n10 642\n10 643\n10 644\n10 645\n10 646\n10 647\n10 648\n10 649\n10 650\n10 651\n10 652\n10 653\n10 654\n10 655\n10 656\n10 657\n10 658\n10 659\n10 660\n10 661\n10 662\n10 663\n10 664\n10 665\n10 666\n10 667\n10 668\n10 669\n10 670\n10 671\n10 672\n10 673\n10 674\n10 675\n10 676\n10 677\n10 678\n10 679\n10 680\n10 681\n10 682\n10 683\n10 684\n10 685\n10 686\n10 687\n10 688\n10 689\n10 690\n10 691\n10 692\n10 693\n10 694\n10 695\n10 696\n10 697\n10 698\n10 699\n10 700\n10 701\n10 702\n10 703\n10 704\n10 705\n10 706\n10 707\n10 708\n10 709\n10 710\n10 711\n10 712\n10 713\n10 714\n10 715\n10 716\n10 717\n10 718\n10 719\n10 720\n10 721\n10 722\n10 723\n10 724\n10 725\n10 726\n10 727\n10 728\n10 729\n10 730\n10 731\n10 732\n10 733\n10 734\n10 735\n10 736\n10 737\n10 738\n10 739\n10 740\n10 741\n10 742\n10 743\n10 744\n10 745\n10 746\n10 747\n10 748\n10 749\n10 750\n10 751\n10 752\n10 753\n10 754\n10 755\n10 756\n10 757\n10 758\n10 759\n10 760\n10 761\n10 762\n10 763\n10 764\n10 765\n10 766\n10 767\n10 768\n10 769\n10 770\n10 771\n10 772\n10 773\n10 774\n10 775\n10 776\n10 777\n10 778\n10 779\n10 780\n10 781\n10 782\n10 783\n10 784\n10 785\n10 786\n10 787\n10 788\n10 789\n10 790\n10 791\n10 792\n10 793\n10 794\n10 795\n10 796\n10 797\n10 798\n10 799\n10 800\n10 801\n10 802\n10 803\n10 804\n10 805\n10 806\n10 807\n10 808\n10 809\n10 810\n10 811\n10 812\n10 813\n10 814\n10 815\n10 816\n10 817\n10 818\n10 819\n10 820\n10 821\n10 822\n10 823\n10 824\n10 825\n10 826\n10 827\n10 828\n10 829\n10 830\n10 831\n10 832\n10 833\n10 834\n10 835\n10 836\n10 837\n10 838\n10 839\n10 840\n10 841\n10 842\n10 843\n10 844\n10 845\n10 846\n10 847\n10 848\n10 849\n10 850\n10 851\n10 852\n10 853\n10 854\n10 855\n10 856\n10 857\n10 858\n10 859\n10 860\n10 861\n10 862\n10 863\n10 864\n10 865\n10 866\n10 867\n10 868\n10 869\n10 870\n10 871\n10 872\n10 873\n10 874\n10 875\n10 876\n10 877\n10 878\n10 879\n10 880\n10 881\n10 882\n10 883\n10 884\n10 885\n10 886\n10 887\n10 888\n10 889\n10 890\n10 891\n10 892\n10 893\n10 894\n10 895\n10 896\n10 897\n10 898\n10 899\n10 900\n10 901\n10 902\n10 903\n10 904\n10 905\n10 906\n10 907\n10 908\n10 909\n10 910\n10 911\n10 912\n10 913\n10 914\n10 915\n10 916\n10 917\n10 918\n10 919\n10 920\n10 921\n10 922\n10 923\n10 924\n10 925\n10 926\n10 927\n10 928\n10 929\n10 930\n10 931\n10 932\n10 933\n10 934\n10 935\n10 936\n10 937\n10 938\n10 939\n10 940\n10 941\n10 942\n10 943\n10 944\n10 945\n10 946\n10 947\n10 948\n10 949\n10 950\n10 951\n10 952\n10 953\n10 954\n10 955\n10 956\n10 957\n10 958\n10 959\n10 960\n10 961\n10 962\n10 963\n10 964\n10 965\n10 966\n10 967\n10 968\n10 969\n10 970\n10 971\n10 972\n10 973\n10 974\n10 975\n10 976\n10 977\n10 978\n10 979\n10 980\n10 981\n10 982\n10 983\n10 984\n10 985\n10 986\n10 987\n10 988\n10 989\n10 990\n10 991\n10 992\n10 993\n10 994\n10 995\n10 996\n10 997\n10 998\n10 999\n10 1000\n10 1001\n10 1002\n10 1003\n10 1004\n10 1005\n10 1006\n10 1007\n10 1008\n10 1009\n10 1010\n10 1011\n10 1012\n10 1013\n10 1014\n10 1015\n10 1016\n10 1017\n10 1018\n10 1019\n10 1020\n10 1021\n10 1022\n10 1023\n10 1024\n10 1025\n10 1026\n10 1027\n10 1028\n10 1029\n10 1030\n10 1031\n10 1032\n10 1033\n10 1034\n10 1035\n10 1036\n10 1037\n10 1038\n10 1039\n10 1040\n10 1041\n10 1042\n10 1043\n10 1044\n10 1045\n10 1046\n10 1047\n10 1048\n10 1049\n10 1050\n10 1051\n10 1052\n10 1053\n10 1054\n10 1055\n10 1056\n10 1057\n10 1058\n10 1059\n10 1060\n10 1061\n10 1062\n10 1063\n10 1064\n10 1065\n10 1066\n10 1067\n10 1068\n10 1069\n10 1070\n10 1071\n10 1072\n10 1073\n10 1074\n10 1075\n10 1076\n10 1077\n10 1078\n10 1079\n10 1080\n10 1081\n10 1082\n10 1083\n10 1084\n10 1085\n10 1086\n10 1087\n10 1088\n10 1089\n10 1090\n10 1091\n10 1092\n10 1093\n10 1094\n10 1095\n10 1096\n10 1097\n10 1098\n10 1099\n10 1100\n10 1101\n10 1102\n10 1103\n10 1104\n10 1105\n10 1106\n10 1107\n10 1108\n10 1109\n10 1110\n10 1111\n10 1112\n10 1113\n10 1114\n10 1115\n10 1116\n10 1117\n10 1118\n10 1119\n10 1120\n10 1121\n10 1122\n10 1123\n10 1124\n10 1125\n10 1126\n10 1127\n10 1128\n10 1129\n10 1130\n10 1131\n10 1132\n10 1133\n10 1134\n10 1135\n10 1136\n10 1137\n10 1138\n10 1139\n10 1140\n10 1141\n10 1142\n10 1143\n10 1144\n10 1145\n10 1146\n10 1147\n10 1148\n10 1149\n10 1150\n10 1151\n10 1152\n10 1153\n10 1154\n10 1155\n10 1156\n10 1157\n10 1158\n10 1159\n10 1160\n10 1161\n10 1162\n10 1163\n10 1164\n10 1165\n10 1166\n10 1167\n10 1168\n10 1169\n10 1170\n10 1171\n10 1172\n10 1173\n10 1174\n10 1175\n10 1176\n10 1177\n10 1178\n10 1179\n10 1180\n10 1181\n10 1182\n10 1183\n10 1184\n10 1185\n10 1186\n10 1187\n10 1188\n10 1189\n10 1190\n10 1191\n10 1192\n10 1193\n10 1194\n10 1195\n10 1196\n10 1197\n10 1198\n10 1199\n10 1200\n10 1201\n10 1202\n10 1203\n10 1204\n10 1205\n10 1206\n10 1207\n10 1208\n10 1209\n10 1210\n10 1211\n10 1212\n10 1213\n10 1214\n10 1215\n10 1216\n10 1217\n10 1218\n10 1219\n10 1220\n10 1221\n10 1222\n10 1223\n10 1224\n10 1225\n10 1226\n10 1227\n10 1228\n10 1229\n10 1230\n10 1231\n10 1232\n10 1233\n10 1234\n10 1235\n10 1236\n10 1237\n10 1238\n10 1239\n10 1240\n10 1241\n10 1242\n10 1243\n10 1244\n10 1245\n10 1246\n10 1247\n10 1248\n10 1249\n10 1250\n10 1251\n10 1252\n10 1253\n10 1254\n10 1255\n10 1256\n10 1257\n10 1258\n10 1259\n10 1260\n10 1261\n10 1262\n10 1263\n10 1264\n10 1265\n10 1266\n10 1267\n10 1268\n10 1269\n10 1270\n10 1271\n10 1272\n10 1273\n10 1274\n10 1275\n10 1276\n10 1277\n10 1278\n10 1279\n10 1280\n10 1281\n10 1282\n10 1283\n10 1284\n10 1285\n10 1286\n10 1287\n10 1288\n10 1289\n10 1290\n10 1291\n10 1292\n10 1293\n10 1294\n10 1295\n10 1296\n10 1297\n10 1298\n10 1299\n10 1300\n10 1301\n10 1302\n10 1303\n10 1304\n10 1305\n10 1306\n10 1307\n10 1308\n10 1309\n10 1310\n10 1311\n10 1312\n10 1313\n10 1314\n10 1315\n10 1316\n10 1317\n10 1318\n10 1319\n10 1320\n10 1321\n10 1322\n10 1323\n10 1324\n10 1325\n10 1326\n10 1327\n10 1328\n10 1329\n10 1330\n10 1331\n10 1332\n10 1333\n10 1334\n10 1335\n10 1336\n10 1337\n10 1338\n10 1339\n10 1340\n10 1341\n10 1342\n10 1343\n10 1344\n10 1345\n10 1346\n10 1347\n10 1348\n10 1349\n10 1350\n10 1351\n10 1352\n10 1353\n10 1354\n10 1355\n10 1356\n10 1357\n10 1358\n10 1359\n10 1360\n10 1361\n10 1362\n10 1363\n10 1364\n10 1365\n10 1366\n10 1367\n10 1368\n10 1369\n10 1370\n10 1371\n10 1372\n10 1373\n10 1374\n10 1375\n10 1376\n10 1377\n10 1378\n10 1379\n10 1380\n10 1381\n10 1382\n10 1383\n10 1384\n10 1385\n10 1386\n10 1387\n10 1388\n10 1389\n10 1390\n10 1391\n10 1392\n10 1393\n10 1394\n10 1395\n10 1396\n10 1397\n10 1398\n10 1399\n10 1400\n10 1401\n10 1402\n10 1403\n10 1404\n10 1405\n10 1406\n10 1407\n10 1408\n10 1409\n10 1410\n10 1411\n10 1412\n10 1413\n10 1414\n10 1415\n10 1416\n10 1417\n10 1418\n10 1419\n10 1420\n10 1421\n10 1422\n10 1423\n10 1424\n10 1425\n10 1426\n10 1427\n10 1428\n10 1429\n10 1430\n10 1431\n10 1432\n10 1433\n10 1434\n10 1435\n10 1436\n10 1437\n10 1438\n10 1439\n10 1440\n10 1441\n10 1442\n10 1443\n10 1444\n10 1445\n10 1446\n10 1447\n10 1448\n10 1449\n10 1450\n10 1451\n10 1452\n10 1453\n10 1454\n10 1455\n10 1456\n10 1457\n10 1458\n10 1459\n10 1460\n10 1461\n10 1462\n10 1463\n10 1464\n10 1465\n10 1466\n10 1467\n10 1468\n10 1469\n10 1470\n10 1471\n10 1472\n10 1473\n10 1474\n10 1475\n10 1476\n10 1477\n10 1478\n10 1479\n10 1480\n10 1481\n10 1482\n10 1483\n10 1484\n10 1485\n10 1486\n10 1487\n10 1488\n10 1489\n10 1490\n10 1491\n10 1492\n10 1493\n10 1494\n10 1495\n10 1496\n10 1497\n10 1498\n10 1499\n10 1500\n10 1501\n10 1502\n10 1503\n10 1504\n10 1505\n10 1506\n10 1507\n10 1508\n10 1509\n10 1510\n10 1511\n10 1512\n10 1513\n10 1514\n10 1515\n10 1516\n10 1517\n10 1518\n10 1519\n10 1520\n10 1521\n10 1522\n10 1523\n10 1524\n10 1525\n10 1526\n10 1527\n10 1528\n10 1529\n10 1530\n10 1531\n10 1532\n10 1533\n10 1534\n10 1535\n10 1536\n10 1537\n10 1538\n10 1539\n10 1540\n10 1541\n10 1542\n10 1543\n10 1544\n10 1545\n10 1546\n10 1547\n10 1548\n10 1549\n10 1550\n10 1551\n10 1552\n10 1553\n10 1554\n10 1555\n10 1556\n10 1557\n10 1558\n10 1559\n10 1560\n10 1561\n10 1562\n10 1563\n10 1564\n10 1565\n10 1566\n10 1567\n10 1568\n10 1569\n10 1570\n10 1571\n10 1572\n10 1573\n10 1574\n10 1575\n10 1576\n10 1577\n10 1578\n10 1579\n10 1580\n10 1581\n10 1582\n10 1583\n10 1584\n10 1585\n10 1586\n10 1587\n10 1588\n10 1589\n10 1590\n10 1591\n10 1592\n10 1593\n10 1594\n10 1595\n10 1596\n10 1597\n10 1598\n10 1599\n10 1600\n10 1601\n10 1602\n10 1603\n10 1604\n10 1605\n10 1606\n10 1607\n10 1608\n10 1609\n10 1610\n10 1611\n10 1612\n10 1613\n10 1614\n10 1615\n10 1616\n10 1617\n10 1618\n10 1619\n10 1620\n10 1621\n10 1622\n10 1623\n10 1624\n10 1625\n10 1626\n10 1627\n10 1628\n10 1629\n10 1630\n10 1631\n10 1632\n10 1633\n10 1634\n10 1635\n10 1636\n10 1637\n10 1638\n10 1639\n10 1640\n10 1641\n10 1642\n10 1643\n10 1644\n10 1645\n10 1646\n10 1647\n10 1648\n10 1649\n10 1650\n10 1651\n10 1652\n10 1653\n10 1654\n10 1655\n10 1656\n10 1657\n10 1658\n10 1659\n10 1660\n10 1661\n10 1662\n10 1663\n10 1664\n10 1665\n10 1666\n10 1667\n10 1668\n10 1669\n10 1670\n10 1671\n10 1672\n10 1673\n10 1674\n10 1675\n10 1676\n10 1677\n10 1678\n10 1679\n10 1680\n10 1681\n10 1682\n10 1683\n10 1684\n10 1685\n10 1686\n10 1687\n10 1688\n10 1689\n10 1690\n10 1691\n10 1692\n10 1693\n10 1694\n10 1695\n10 1696\n10 1697\n10 1698\n10 1699\n10 1700\n10 1701\n10 1702\n10 1703\n10 1704\n10 1705\n10 1706\n10 1707\n10 1708\n10 1709\n10 1710\n10 1711\n10 1712\n10 1713\n10 1714\n10 1715\n10 1716\n10 1717\n10 1718\n10 1719\n10 1720\n10 1721\n10 1722\n10 1723\n10 1724\n10 1725\n10 1726\n10 1727\n10 1728\n10 1729\n10 1730\n10 1731\n10 1732\n10 1733\n10 1734\n10 1735\n10 1736\n10 1737\n10 1738\n10 1739\n10 1740\n10 1741\n10 1742\n10 1743\n10 1744\n10 1745\n10 1746\n10 1747\n10 1748\n10 1749\n10 1750\n10 1751\n10 1752\n10 1753\n10 1754\n10 1755\n10 1756\n10 1757\n10 1758\n10 1759\n10 1760\n10 1761\n10 1762\n10 1763\n10 1764\n10 1765\n10 1766\n10 1767\n10 1768\n10 1769\n10 1770\n10 1771\n10 1772\n10 1773\n10 1774\n10 1775\n10 1776\n10 1777\n10 1778\n10 1779\n10 1780\n10 1781\n10 1782\n10 1783\n10 1784\n10 1785\n10 1786\n10 1787\n10 1788\n10 1789\n10 1790\n10 1791\n10 1792\n10 1793\n10 1794\n10 1795\n10 1796\n10 1797\n10 1798\n10 1799\n10 1800\n10 1801\n10 1802\n10 1803\n10 1804\n10 1805\n10 1806\n10 1807\n10 1808\n10 1809\n10 1810\n10 1811\n10 1812\n10 1813\n10 1814\n10 1815\n10 1816\n10 1817\n10 1818\n10 1819\n10 1820\n10 1821\n10 1822\n10 1823\n10 1824\n10 1825\n10 1826\n10 1827\n10 1828\n10 1829\n10 1830\n10 1831\n10 1832\n10 1833\n10 1834\n10 1835\n10 1836\n10 1837\n10 1838\n10 1839\n10 1840\n10 1841\n10 1842\n10 1843\n10 1844\n10 1845\n10 1846\n10 1847\n10 1848\n10 1849\n10 1850\n10 1851\n10 1852\n10 1853\n10 1854\n10 1855\n10 1856\n10 1857\n10 1858\n10 1859\n10 1860\n10 1861\n10 1862\n10 1863\n10 1864\n10 1865\n10 1866\n10 1867\n10 1868\n10 1869\n10 1870\n10 1871\n10 1872\n10 1873\n10 1874\n10 1875\n10 1876\n10 1877\n10 1878\n10 1879\n10 1880\n10 1881\n10 1882\n10 1883\n10 1884\n10 1885\n10 1886\n10 1887\n10 1888\n10 1889\n10 1890\n10 1891\n10 1892\n10 1893\n10 1894\n10 1895\n10 1896\n10 1897\n10 1898\n10 1899\n10 1900\n10 1901\n10 1902\n10 1903\n10 1904\n10 1905\n10 1906\n10 1907\n10 1908\n10 1909\n10 1910\n10 1911\n10 1912\n10 1913\n10 1914\n10 1915\n10 1916\n10 1917\n10 1918\n10 1919\n10 1920\n10 1921\n10 1922\n10 1923\n10 1924\n10 1925\n10 1926\n10 1927\n10 1928\n10 1929\n10 1930\n10 1931\n10 1932\n10 1933\n10 1934\n10 1935\n10 1936\n10 1937\n10 1938\n10 1939\n10 1940\n10 1941\n10 1942\n10 1943\n10 1944\n10 1945\n10 1946\n10 1947\n10 1948\n10 1949\n10 1950\n10 1951\n10 1952\n10 1953\n10 1954\n10 1955\n10 1956\n10 1957\n10 1958\n10 1959\n10 1960\n10 1961\n10 1962\n10 1963\n10 1964\n10 1965\n10 1966\n10 1967\n10 1968\n10 1969\n10 1970\n10 1971\n10 1972\n10 1973\n10 1974\n10 1975\n10 1976\n10 1977\n10 1978\n10 1979\n10 1980\n10 1981\n10 1982\n10 1983\n10 1984\n10 1985\n10 1986\n10 1987\n10 1988\n10 1989\n10 1990\n10 1991\n10 1992\n10 1993\n10 1994\n10 1995\n10 1996\n10 1997\n10 1998\n10 1999\n10 2000\n"}]}',
    TRUE, 0, 'stack-queue', 15,
    '단조 경계에서 최솟값과 그 빈도 유지',
    '밝기가 같은 후보는 가짓수를 세야 하므로 덱에 남깁니다.',
    '지난 시작점의 후보와 새 장면보다 밝은 후보를 덱 양끝에서 제거하고 빈도를 낮춥니다. 뒤에서 제거된 값이 다시 최저가 될 때까지는 그 자리보다 늦게 들어온 더 낮은 값이 같이 남으므로 복원할 필요가 없습니다. 평균 O(N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-rolling-splices', 'monotonic-deque'),
    ('coala-rolling-splices', 'sliding-window'),
    ('coala-rolling-splices', 'hash-map');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-postmark-center', '기준 날짜에 가까운 소인',
    '같은 상자의 소인을 기준 날짜와 가까운 것부터 검수합니다. 앞·뒤 거리만 같으면 오래된 날짜를 먼저 봅니다.

## 입력

첫 줄에 N, 기준 날짜 T, 둘째 줄에 N개의 날짜가 주어집니다. N은 1~2,000이고 날짜와 T의 절댓값은 10⁹ 이하입니다.

## 출력

검수 순서로 날짜를 출력하세요.',
    '{"samples":[{"input":"5 10\n14 7 10 12 8\n","output":"10 8 12 7 14\n"}]}',
    '{"tests":[{"input":"1 -1\n9\n","output":"9\n"},{"input":"4 0\n-1 -1 1 1\n","output":"-1 -1 1 1\n"},{"input":"6 5\n8 7 6 5 4 3\n","output":"5 4 6 3 7 8\n"}]}',
    TRUE, 0, 'sort-search', 2,
    '변환한 키와 동률 기준 사용',
    '가까움은 날짜 차이의 절댓값입니다.',
    '키 (|x−T|, x)로 정렬합니다. 시간 O(N log N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-postmark-center', 'sorting');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-flock-place', '철새 수첩의 관측 순위',
    '낮은 고도 기록부터 순위를 매깁니다. 같은 고도는 같은 순위이고, 다음에 더 높은 고도의 순위에는 이전 동률 기록도 각각 반영됩니다.

## 입력

첫 줄에 N, 둘째 줄에 관측 고도 N개가 있습니다. 1≤N≤5,000, |고도|≤10⁸입니다.

## 출력

입력 순서대로 순위를 출력하세요. 가장 낮은 고도는 1위입니다.',
    '{"samples":[{"input":"6\n5 2 5 7 1 2\n","output":"4 2 4 6 1 2\n"}]}',
    '{"tests":[{"input":"1\n0\n","output":"1\n"},{"input":"4\n3 3 3 3\n","output":"1 1 1 1\n"},{"input":"4\n9 8 7 6\n","output":"4 3 2 1\n"}]}',
    TRUE, 0, 'sort-search', 3,
    '동률 순위를 원래 순서로 되돌리기',
    '순위는 자신보다 작은 원소 개수에 1을 더한 값입니다.',
    '복사 배열을 정렬한 뒤 각 원소의 하한 인덱스를 찾습니다. 동률의 모든 원소에는 같은 하한이 적용됩니다. O(N log N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-flock-place', 'sorting'),
    ('coala-flock-place', 'binary-search'),
    ('coala-flock-place', 'array');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-marker-islands', '활주로 표식의 간격 묶음',
    '직선상에 표식이 흩어져 있습니다. 거리 K 이내인 두 표식은 묶을 수 있고 같은 묶음에 연결된 표식들은 함께 셉니다. 같은 위치의 여러 표식도 각각 하나입니다.

## 입력

첫 줄에 N, K, 둘째 줄에 좌표 N개가 있습니다. 1≤N≤4,000, 0≤K≤10⁹, |좌표|≤10⁹입니다.

## 출력

묶음 수와 가장 큰 묶음에 들어간 표식 수를 출력하세요.',
    '{"samples":[{"input":"7 2\n5 1 3 10 12 12 20\n","output":"3 3\n"}]}',
    '{"tests":[{"input":"1 0\n5\n","output":"1 1\n"},{"input":"5 0\n3 8 5 3 8\n","output":"3 2\n"},{"input":"5 5\n20 5 15 10 0\n","output":"1 5\n"}]}',
    TRUE, 0, 'sort-search', 4,
    '정렬 후 간격을 기준으로 연속 묶기',
    '정렬 뒤 이웃 간격이 K 이하인지는 그 양쪽이 나뉘는지 결정합니다.',
    '좌표를 정렬합니다. 인접한 표식 사이가 K보다 클 때만 새 묶음을 시작합니다. O(N log N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-marker-islands', 'sorting'),
    ('coala-marker-islands', 'array');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-laser-calibration', '레이저 반사판의 가장 가까운 각',
    '반사판마다 고정 각도가 적혀 있습니다. 요구 각도에 가장 가까운 반사판을 선택하고, 거리가 같으면 각도가 작은 쪽을 택합니다.

## 입력

첫 줄에 N과 Q, 둘째 줄에 각도 N개, 셋째 줄에 요구 각도 Q개가 있습니다. 1≤N,Q≤2,000, 각도의 절댓값≤10⁹입니다.

## 출력

각 요구에 선택한 각도를 입력 질의 순서대로 출력하세요.',
    '{"samples":[{"input":"4 4\n9 3 20 7\n5 19 -1 22\n","output":"3 20 3 20\n"}]}',
    '{"tests":[{"input":"1 2\n12\n11 30\n","output":"12 12\n"},{"input":"4 3\n7 7 9 9\n7 8 9\n","output":"7 7 9\n"},{"input":"2 2\n0 -8\n-4 -9\n","output":"-8 -8\n"}]}',
    TRUE, 0, 'sort-search', 5,
    '하한의 양옆 후보와 범위 밖 질의',
    '요구 각도가 배열 처음보다 작거나 끝보다 클 수 있습니다.',
    '정렬된 배열에서 x 이상의 첫 위치와 바로 전 위치만 비교합니다. 배열에 들어가는 후보만 비용을 비교합니다. O((N+Q) log N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-laser-calibration', 'sorting'),
    ('coala-laser-calibration', 'binary-search');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-bell-tone-band', '같이 울리는 종의 음역 폭',
    '종 가운데 정확히 K개를 고릅니다. 가장 높은 음과 가장 낮은 음의 차이가 작을수록 조화롭습니다. 같은 음을 가진 서로 다른 종을 함께 골라도 됩니다.

## 입력

첫 줄에 N, K, 둘째 줄에 음높이 N개가 있습니다. 1≤K≤N≤5,000, |음높이|≤10⁹입니다.

## 출력

만들 수 있는 최소 폭을 출력하세요.',
    '{"samples":[{"input":"6 3\n30 5 11 10 13 50\n","output":"3\n"}]}',
    '{"tests":[{"input":"2 1\n5 -5\n","output":"0\n"},{"input":"4 4\n-4 0 10 6\n","output":"14\n"},{"input":"5 3\n10 9 10 10 8\n","output":"0\n"}]}',
    TRUE, 0, 'sort-search', 7,
    '정렬에서 연속한 K개로 후보 줄이기',
    '선택한 최소와 최대 사이에 고르지 않은 종이 있어도 후보를 바꿀 수 있습니다.',
    '정렬 후 K개 연속 구간을 확인합니다. 어떤 선택의 양끝 사이에는 최소 K개가 있어 그 안의 K개 연속 구간이 더 넓지 않습니다. O(N log N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-bell-tone-band', 'sorting'),
    ('coala-bell-tone-band', 'sliding-window');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-double-film-exposure', '두 장 감광판의 최소 노출',
    '두 장 감광판의 노출값을 더합니다. 합이 T 이상인 서로 다른 판의 순서 없는 쌍 수를 구하세요. 음의 노출값도 가능합니다.

## 입력

첫 줄에 N, T, 둘째 줄에 노출값 N개가 주어집니다. 1≤N≤6,000, |T|, |노출값|≤10⁹입니다.

## 출력

유효한 쌍 수를 출력하세요.',
    '{"samples":[{"input":"5 5\n-2 1 4 5 9\n","output":"7\n"}]}',
    '{"tests":[{"input":"1 -40\n4\n","output":"0\n"},{"input":"4 0\n0 0 0 0\n","output":"6\n"},{"input":"4 6\n1 1 2 2\n","output":"0\n"},{"input":"6000 3\n'
        || REPEAT('1 2 ', 2999)
        || '1 2\n","output":"13498500\n"}]}',
    TRUE, 0, 'sort-search', 8,
    '각 원소 뒤에서 임계 파트너 수 구하기',
    '작은 인덱스를 하나 고정하면 오른쪽에서 찾아야 할 기준이 정해집니다.',
    '정렬된 뒤쪽 구간에서 T−x의 하한을 구합니다. 그 위치부터 배열 끝까지 더하면 중복 없이 셀 수 있습니다. O(N log N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-double-film-exposure', 'sorting'),
    ('coala-double-film-exposure', 'binary-search');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-scenery-elevator', '무대 장치 운반 승강기',
    '승강기에는 서로 다른 파트의 장치를 한 대씩 함께 실을 수 있습니다. 같은 파트 장치 둘이나 용량을 넘기는 조합은 같이 탈 수 없습니다. 혼자 타는 것도 가능합니다.

## 입력

첫 줄에 무대 파트 장치 수 A, 음향 파트 장치 수 B, 용량 C가 주어집니다. 다음 두 줄에 각 파트의 무게가 주어집니다. 1≤A,B≤2,500, 1≤무게≤C≤10⁹입니다.

## 출력

모든 장치를 옮기는 최소 운행 수를 출력하세요.',
    '{"samples":[{"input":"3 3 10\n8 3 6\n2 5 5\n","output":"4\n"}]}',
    '{"tests":[{"input":"1 1 10\n10\n1\n","output":"2\n"},{"input":"2 2 3\n2 2\n2 2\n","output":"4\n"},{"input":"3 1 10\n1 9 1\n9\n","output":"3\n"}]}',
    TRUE, 0, 'sort-search', 9,
    '최중량 원소와 남은 최경량 원소 비교',
    '음향의 가장 무거운 장치가 무대의 가장 가벼운 것과도 못 타면 누구와도 못 탑니다.',
    '두 목록을 정렬합니다. 가장 무거운 음향 장치가 무대의 가벼운 것과 실리면 그 조로 고정합니다. 그 무대 장치가 기존 배치에서 더 가벼운 음향 장치와 실렸다면 두 조를 바꿔도 수가 줄지 않습니다. O((A+B) log(A+B)).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-scenery-elevator', 'sorting'),
    ('coala-scenery-elevator', 'two-pointers'),
    ('coala-scenery-elevator', 'greedy');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-mixed-nozzle-run', '분사 노즐의 첫 목표 시각',
    '노즐마다 첫 분사 시각과 이후 분사 주기가 다릅니다. 여러 노즐이 같은 시각에 분사하면 각각 한 번으로 기록합니다. 총 분사 횟수가 목표 Q에 도달하는 첫 시각을 구하세요.

## 입력

첫 줄에 노즐 수 N과 Q, 다음 N줄에 첫 시각 A와 주기 D가 있습니다. 1≤N≤1,000, 1≤Q≤10⁹, 0≤A≤10⁸, 1≤D≤10⁸입니다.

## 출력

최초 시각을 출력하세요.',
    '{"samples":[{"input":"3 6\n0 4\n2 4\n3 9\n","output":"8\n"}]}',
    '{"tests":[{"input":"1 1\n0 9\n","output":"0\n"},{"input":"2 2\n9 1\n9 2\n","output":"9\n"},{"input":"1 1000000000\n100000000 100000000\n","output":"100000000000000000\n"}]}',
    TRUE, 0, 'sort-search', 10,
    '시차가 있는 생산량의 단조 판정',
    '시각 T에 첫 분사를 끝낸 노즐만 세면 됩니다.',
    '각 노즐은 T≥A일 때 1+⌊(T−A)/D⌋번입니다. 합이 Q 이상이 되는 첫 시각을 이분 탐색합니다. 노즐 하나로 Q번 만드는 시각이 상한입니다. O(N log T).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-mixed-nozzle-run', 'binary-search'),
    ('coala-mixed-nozzle-run', 'parametric-search');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-liner-usable-length', '완충지의 공통 재단 길이',
    '롤 하나에서 같은 길이의 조각을 여러 개 얻을 수 있습니다. 두 조각 사이마다 1칸은 칼날 여유로 버립니다. 첫 조각 앞이나 마지막 조각 뒤에는 여유가 필요 없습니다. 여러 롤에 걸쳐 총 K개 이상을 얻을 가장 긴 정수 길이를 구하세요.

## 입력

첫 줄에 롤 수 N, 조각 수 K, 둘째 줄에 길이 N개가 주어집니다. 1≤N≤4,000, 1≤K≤10⁹, 1≤길이≤10⁹입니다.

## 출력

가능한 최대 양의 길이를 출력하세요. 불가능하면 0입니다.',
    '{"samples":[{"input":"3 5\n10 8 7\n","output":"3\n"}]}',
    '{"tests":[{"input":"1 3\n2\n","output":"0\n"},{"input":"1 1\n1000000000\n","output":"1000000000\n"},{"input":"2 4\n5 5\n","output":"2\n"},{"input":"4000 9000\n'
        || REPEAT('8 ', 3999)
        || '8\n","output":"2\n"}]}',
    TRUE, 0, 'sort-search', 12,
    '손실 간격을 반영한 최대 길이 탐색',
    '끝에 1칸을 더 있다고 생각하면 조각마다 같은 길이를 쓰는 식이 됩니다.',
    '롤 길이 x에서 길이 L짜리는 ⌊(x+1)/(L+1)⌋개 나옵니다. 셀 수 있는 롤 전체 조각 수는 L이 커질수록 감소하므로 가능한 마지막 길이를 이분 탐색합니다. O(N log max L).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-liner-usable-length', 'parametric-search'),
    ('coala-liner-usable-length', 'binary-search');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-wave-pool-sensors', '파동 수조의 센서 간 거리',
    '수조 변을 따라 서로 다른 센서 후보 칸이 있습니다. 양 끝과 실험 기준점에는 반드시 센서를 붙입니다. 센서를 정확히 K개 붙여 인접한 센서들 사이의 최소 거리를 최대화합니다.

## 입력

첫 줄에 N,K,기준점 좌표 P, 둘째 줄에 서로 다른 정수 좌표 N개가 주어집니다. P는 양 끝이 아닌 후보입니다. 3≤K≤N≤5,000, |좌표|≤10⁹입니다.

## 출력

최대한 보장할 수 있는 최소 거리를 출력하세요.',
    '{"samples":[{"input":"6 4 11\n14 5 2 11 21 9\n","output":"3\n"}]}',
    '{"tests":[{"input":"3 3 0\n-1 8 0\n","output":"1\n"},{"input":"4 4 7\n7 11 5 2\n","output":"2\n"},{"input":"5 3 2\n1 2 20 21 24\n","output":"1\n"}]}',
    TRUE, 0, 'sort-search', 13,
    '그리디 배치를 매개변수 탐색의 결정 문제로',
    '기준점을 지나며 양쪽 구간을 따로 세고, 구간 마지막의 필수 위치를 위해 공간을 남기세요.',
    '양 끝과 기준점으로 구간을 둘로 나눕니다. 간격이 D일 때 각 구간에서 왼쪽부터 가능한 첫 후보를 고르되 오른쪽 필수점과도 D 이상 떨어져야 합니다. 두 구간에서 배치한 수가 K 이상이면 중간 센서를 덜어낼 수 있습니다. 이 판정을 이분 탐색합니다. O(N log N+N log D).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-wave-pool-sensors', 'sorting'),
    ('coala-wave-pool-sensors', 'parametric-search'),
    ('coala-wave-pool-sensors', 'greedy');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-counterflow-stamps', '창구를 역순으로 지난 서류',
    '서류를 통과 순서대로 기록합니다. 두 서류 중 앞 서류의 처리 우선값이 뒤 서류보다 T를 초과해 높으면 심각한 역전이라고 합니다. 역전마다 두 서류가 지나간 순번 차이를 지연점수로 기록합니다.

## 입력

첫 줄에 N,T, 둘째 줄에 통과 순서대로 우선값 N개가 주어집니다. 1≤N≤8,000, 0≤T≤10⁹, |우선값|≤10⁹입니다.

## 출력

심각한 역전 쌍 수와 지연점수 총합을 출력하세요.',
    '{"samples":[{"input":"6 4\n8 2 8 1 2 5\n","output":"5 11\n"}]}',
    '{"tests":[{"input":"1 0\n7\n","output":"0 0\n"},{"input":"5 0\n4 4 4 4 4\n","output":"0 0\n"},{"input":"5 2\n10 9 8 7 6\n","output":"3 10\n"},{"input":"7000 6\n'
        || REPEAT('8 1 ', 3499)
        || '8 1\n","output":"6126750 14297792250\n"}]}',
    TRUE, 0, 'sort-search', 14,
    '허용 차를 넘는 역순과 시간 간격 동시 누적',
    '지금까지 나온 값 중 현재값+T보다 큰 위치들의 개수와 순번 합이 필요합니다.',
    '값을 좌표 압축해 앞쪽 서류의 빈도와 0부터 센 위치 합을 펜윅 트리 두 개에 보관합니다. i번째에서 조건을 만족하는 앞쪽 위치가 c개, 그 위치 합이 s면 ic−s를 더합니다. O(N log N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-counterflow-stamps', 'coordinate-compression'),
    ('coala-counterflow-stamps', 'fenwick-tree'),
    ('coala-counterflow-stamps', 'sorting');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-two-stage-fares', '환승표 묶음의 순위 가격',
    '첫 교통편 목록과 다음 교통편 목록에서 각각 한 장씩 고릅니다. 두 요금의 합이 묶음 가격입니다. 모든 서로 다른 선택을 가격 오름차순으로 놓았을 때 K번째 가격을 구하세요. 같은 가격도 각각 한 자리씩 차지합니다.

## 입력

첫 줄에 목록 크기 N, M과 K, 다음 두 줄에 목록별 요금이 주어집니다. 1≤N,M≤4,000, 1≤K≤N×M, 0≤요금≤10⁹입니다.

## 출력

K번째 가격을 출력하세요.',
    '{"samples":[{"input":"3 3 6\n1 3 3\n2 4 7\n","output":"7\n"}]}',
    '{"tests":[{"input":"1 1 1\n0\n0\n","output":"0\n"},{"input":"2 2 3\n1 1\n1 1\n","output":"2\n"},{"input":"2 4 8\n0 9\n0 2 4 7\n","output":"16\n"},{"input":"4000 4000 15999999\n'
        || REPEAT('0 ', 3999)
        || '9\n'
        || REPEAT('0 ', 3999)
        || '8\n","output":"9\n"}]}',
    TRUE, 0, 'sort-search', 15,
    '곱 크기 조합의 순위를 값 영역에서 탐색',
    '가격 한도 하나를 정하면 첫 표마다 가능한 둘째 표의 수를 셀 수 있습니다.',
    '둘째 목록을 정렬한 뒤 한도 T에서 각 x마다 T−x 이하 표 수를 상한 탐색으로 구합니다. 유효한 조합 수가 K 이상인 첫 T가 답입니다. O(M log M+N log M·log V).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-two-stage-fares', 'parametric-search'),
    ('coala-two-stage-fares', 'binary-search'),
    ('coala-two-stage-fares', 'sorting');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-gallery-even-hours', '화랑 조명의 짝수 기록',
    '화랑은 각 시간대에 조명이 짝수 밝기로 설정되었는지 조사합니다. 여러 시간대 구간을 각각 질의합니다.

## 입력

첫 줄에 기록 수 N과 질의 수 Q, 둘째 줄에 밝기 N개, 다음 Q줄에 1≤L≤R≤N이 주어집니다. 1≤N≤5,000, 1≤Q≤2,000, |밝기|≤10⁹입니다.

## 출력

질의마다 밝기가 짝수인 시간대 수를 출력하세요.',
    '{"samples":[{"input":"6 3\n1 2 -4 5 0 7\n1 6\n2 3\n4 4\n","output":"3 2 0\n"}]}',
    '{"tests":[{"input":"1 1\n0\n1 1\n","output":"1\n"},{"input":"3 2\n-3 -1 1\n1 3\n2 2\n","output":"0 0\n"},{"input":"4 2\n2 4 6 8\n1 1\n2 4\n","output":"1 3\n"}]}',
    TRUE, 0, 'prefix-window', 2,
    '조건을 0과 1로 바꿔 집계',
    '짝수인 위치에만 1을 쓰세요.',
    '짝수 여부의 누적합을 만들고 각 질의에서 양 끝 누적합의 차를 구합니다. O(N+Q).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-gallery-even-hours', 'prefix-sum'),
    ('coala-gallery-even-hours', 'array');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-removed-rehearsal-block', '예행연습에서 도려낸 구간',
    '편집본마다 연속한 장면 구간을 통째로 제외합니다. 유지한 장면의 점수 합이 필요합니다. 편집본들은 서로 독립입니다.

## 입력

첫 줄에 N과 Q, 둘째 줄에 부호 있는 점수 N개, 다음 Q줄에 제외할 양 끝 L,R이 주어집니다. 1≤N≤5,000, 1≤Q≤2,000, 1≤L≤R≤N, |점수|≤10⁹입니다.

## 출력

각 편집본의 점수 합을 출력하세요.',
    '{"samples":[{"input":"5 3\n9 -2 4 7 -5\n2 4\n1 5\n4 5\n","output":"4 0 11\n"}]}',
    '{"tests":[{"input":"1 1\n3000\n1 1\n","output":"0\n"},{"input":"3 2\n-7 -4 -1\n1 1\n2 2\n","output":"-5 -8\n"},{"input":"4 2\n1000000000 1000000000 1000000000 1000000000\n1 1\n4 4\n","output":"3000000000 3000000000\n"}]}',
    TRUE, 0, 'prefix-window', 3,
    '전체에서 제외 구간을 빠르게 빼기',
    '유지한 부분이 두 덩어리일 수 있습니다.',
    '원본 전체에서 제외한 합만 뺍니다. 누적합으로 제외 구간은 O(1)에 구하므로 O(N+Q).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-removed-rehearsal-block', 'prefix-sum'),
    ('coala-removed-rehearsal-block', 'array');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-kiln-stable-spans', '가마의 연속 관찰 합격표',
    '가마에서 연속 K회의 표본을 한 묶음으로 봅니다. 그 점수 합이 T 이상이면 합격입니다. 시작 시점이 다른 묶음은 서로 겹쳐도 따로 검사합니다.

## 입력

첫 줄에 N,K,T, 둘째 줄에 점수 N개가 주어집니다. 1≤K≤N≤8,000, |T|≤10¹³, |점수|≤10⁹입니다.

## 출력

합격 묶음 수를 출력하세요.',
    '{"samples":[{"input":"6 3 8\n2 1 5 -2 4 7\n","output":"2\n"}]}',
    '{"tests":[{"input":"1 1 1\n0\n","output":"0\n"},{"input":"4 1 0\n-3 0 1 -1\n","output":"2\n"},{"input":"5 5 -1\n1 -1 1 -1 1\n","output":"1\n"},{"input":"6000 3000 0\n'
        || REPEAT('1 -1 ', 2999)
        || '1 -1\n","output":"3001\n"}]}',
    TRUE, 0, 'prefix-window', 4,
    '고정 길이 모든 구간을 검사',
    '창이 한 칸 움직이면 하나를 빼고 하나를 더합니다.',
    '누적합 차이나 고정 창의 순차 갱신으로 각 묶음 합을 구합니다. 모든 가능한 시작점에 O(1)씩 사용합니다. O(N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-kiln-stable-spans', 'sliding-window'),
    ('coala-kiln-stable-spans', 'prefix-sum');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-rowing-lane-pair', '두 조정 레인의 구간 대결',
    '같은 횟수만큼 페달을 밟은 두 레인의 점수열이 있습니다. 각 K회 구간에서 두 레인의 합을 비교합니다. A가 더 높은 구간 수와 두 합의 최대 점수 차를 구하세요.

## 입력

첫 줄에 N,K, 다음 두 줄에 각 레인 점수 N개가 주어집니다. 1≤K≤N≤5,000, 0≤점수≤10⁹입니다.

## 출력

A가 이긴 구간 수와 가장 큰 절대 차이를 출력하세요.',
    '{"samples":[{"input":"5 2\n7 0 1 5 0\n3 4 2 2 8\n","output":"1 5\n"}]}',
    '{"tests":[{"input":"1 1\n3\n3\n","output":"0 0\n"},{"input":"3 3\n0 0 0\n2 3 4\n","output":"0 9\n"},{"input":"4 2\n1 5 9 9\n7 8 0 0\n","output":"2 18\n"}]}',
    TRUE, 0, 'prefix-window', 5,
    '두 배열의 차이를 하나의 창으로',
    '회차별 A−B만 관리해도 구간 승패를 알 수 있습니다.',
    '차이에 대해 길이 K의 고정 창을 움직이며 양수 및 절댓값 최댓값을 집계합니다. O(N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-rowing-lane-pair', 'sliding-window'),
    ('coala-rowing-lane-pair', 'array');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-seedbed-rectangle', '종자판의 표본 직사각형',
    '모판의 각 칸에 발아 수를 적었습니다. 여러 모서리 쌍으로 정해지는 직사각형 표본 영역에서 발아 수의 합을 찾습니다.

## 입력

첫 줄에 H,W,Q, 다음 H줄에 W개의 발아 수, 이후 Q줄에 위쪽 행, 왼쪽 열, 아래쪽 행, 오른쪽 열을 1부터 세어 줍니다. 1≤H,W≤70, 1≤Q≤1,000, 0≤발아 수≤10⁶입니다.

## 출력

질의마다 양 끝을 포함하는 합을 출력하세요.',
    '{"samples":[{"input":"3 3 3\n1 3 4\n0 2 0\n5 6 1\n1 1 2 2\n2 2 3 3\n3 1 3 3\n","output":"6 9 12\n"}]}',
    '{"tests":[{"input":"1 1 1\n9\n1 1 1 1\n","output":"9\n"},{"input":"2 2 2\n0 1\n1 0\n1 1 2 2\n2 2 2 2\n","output":"2 0\n"},{"input":"1 4 2\n9 2 0 2\n1 2 1 4\n1 4 1 4\n","output":"4 2\n"}]}',
    TRUE, 0, 'prefix-window', 7,
    '직사각형에서 겹친 부분 복원',
    '왼쪽·위쪽을 빼면 왼쪽 위 모서리가 두 번 빠집니다.',
    '2차원 누적합을 만들고 큰 원점 직사각형에서 바깥의 두 띠를 뺀 뒤 겹쳐 뺀 작은 직사각형을 더합니다. O(HW+Q).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-seedbed-rectangle', 'prefix-sum'),
    ('coala-seedbed-rectangle', 'matrix');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-festival-samples', '축제 시식대의 가능한 방문 묶음',
    '시식대가 한 줄로 이어집니다. 연속해서 한 곳 이상 방문할 때 비용 합이 예산 이하면 방문 묶음으로 기록합니다. 양 끝이 다르면 다른 묶음입니다.

## 입력

첫 줄에 N과 예산 B, 둘째 줄에 비용 N개가 주어집니다. 1≤N≤10,000, 0≤B≤10¹³, 0≤비용≤10⁹입니다.

## 출력

가능한 묶음 수를 출력하세요.',
    '{"samples":[{"input":"5 3\n2 1 4 0 3\n","output":"6\n"}]}',
    '{"tests":[{"input":"1 0\n9\n","output":"0\n"},{"input":"3 0\n0 0 0\n","output":"6\n"},{"input":"4 2\n1 1 1 1\n","output":"7\n"},{"input":"9500 0\n'
        || REPEAT('0 ', 9499)
        || '0\n","output":"45129750\n"}]}',
    TRUE, 0, 'prefix-window', 8,
    '한 오른쪽 끝에서 가능한 모든 시작 위치 개수',
    '유효한 가장 왼쪽 시작점부터 오른쪽 끝까지 모든 시작점이 가능합니다.',
    '합이 예산을 넘을 동안 왼쪽 끝을 줄입니다. 오른쪽 r에 대해 최소 유효 왼쪽 l로부터 r−l+1개를 더합니다. 비용이 음수가 아니므로 왼쪽은 다시 돌아가지 않습니다. O(N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-festival-samples', 'sliding-window'),
    ('coala-festival-samples', 'two-pointers');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-paired-strobe-colors', '짝수 번 깜박인 무대 조명',
    '조명 기록은 네 색으로 이어집니다. 구간 안에서 각 색이 나타난 횟수가 모두 짝수일 때 검증을 통과합니다. 0회 나타난 색도 짝수입니다.

## 입력

첫 줄에 N, 둘째 줄에 A,B,C,D로 된 길이 N의 문자열이 주어집니다. 1≤N≤25,000입니다.

## 출력

통과한 연속 구간의 최대 길이를 출력하세요. 없다면 0입니다.',
    '{"samples":[{"input":"7\nABACBCC\n","output":"6\n"}]}',
    '{"tests":[{"input":"1\nD\n","output":"0\n"},{"input":"4\nABCD\n","output":"0\n"},{"input":"6\nDDDDAA\n","output":"6\n"},{"input":"24000\n'
        || REPEAT('ABCD', 6000)
        || '\n","output":"24000\n"}]}',
    TRUE, 0, 'prefix-window', 9,
    '같은 누적 짝홀 상태 사이 구간',
    '각 색에 필요한 것은 정확한 개수가 아니라 짝수 여부입니다.',
    '접두어마다 4개 색의 짝홀을 비트로 관리합니다. 같은 마스크 두 위치 사이에는 각 색이 짝수 번 나타납니다. 최초 위치를 보관하면 가장 긴 구간을 얻습니다. O(N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-paired-strobe-colors', 'prefix-sum'),
    ('coala-paired-strobe-colors', 'hash-map'),
    ('coala-paired-strobe-colors', 'bitmask');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-cart-energy-balance', '운반 카트의 목표 에너지 구간',
    '내리막 충전과 오르막 소비를 모두 부호 있는 변화량으로 기록합니다. 합이 정확히 E인 연속한 비어 있지 않은 구간에서 가장 긴 것을 찾습니다. 길이가 같으면 시작 번호가 작은 구간을 고릅니다.

## 입력

첫 줄에 N,E, 둘째 줄에 변화량 N개가 주어집니다. 1≤N≤10,000, |E|≤10¹³, |변화량|≤10⁹입니다.

## 출력

길이와 1부터 센 시작 번호를 출력하세요. 없다면 0 0입니다.',
    '{"samples":[{"input":"7 3\n2 4 -3 -1 1 6 -3\n","output":"5 1\n"}]}',
    '{"tests":[{"input":"1 0\n10\n","output":"0 0\n"},{"input":"3 0\n0 0 0\n","output":"3 1\n"},{"input":"6 4\n1 3 9 1 3 4\n","output":"2 1\n"},{"input":"8000 4000\n'
        || REPEAT('2 -1 ', 3999)
        || '2 -1\n","output":"8000 1\n"}]}',
    TRUE, 0, 'prefix-window', 10,
    '음수가 있는 정확한 합의 최장 구간',
    '현재 누적합에서 E를 뺀 값이 나왔던 최초 위치를 찾으세요.',
    '현재 위치보다 앞선 누적합만 조회한 뒤, 현재 누적합의 첫 인덱스를 기록합니다. 음수가 있어도 두 누적합의 차는 항상 구간합입니다. 평균 O(N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-cart-energy-balance', 'prefix-sum'),
    ('coala-cart-energy-balance', 'hash-map');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-grain-recovery', '곡물 회수량의 최단 계획',
    '회수 작업마다 곡물량이 늘거나 줄어듭니다. 회수기는 두 작업을 한 교대에 맡기므로 선택할 연속 작업 수가 짝수여야 합니다. 합이 목표 K 이상이면서 가장 짧은 계획을 고르고, 동률이면 더 먼저 시작합니다.

## 입력

첫 줄에 N,K, 둘째 줄에 회수량 N개가 주어집니다. 1≤N≤10,000, 1≤K≤10¹³, |회수량|≤10⁹입니다.

## 출력

최소 양의 길이와 1부터 센 시작 번호를 출력하세요. 없다면 0 0입니다.',
    '{"samples":[{"input":"6 6\n2 -2 4 -1 4 1\n","output":"4 3\n"}]}',
    '{"tests":[{"input":"1 4\n3\n","output":"0 0\n"},{"input":"1 4\n4\n","output":"0 0\n"},{"input":"5 5\n4 -5 4 3 -7\n","output":"2 3\n"},{"input":"9000 4000\n'
        || REPEAT('2 -1 ', 4499)
        || '2 -1\n","output":"8000 1\n"}]}',
    TRUE, 0, 'prefix-window', 12,
    '음수 포함 구간에서 단조 후보 유지',
    '구간 길이가 짝수라면 빼는 두 누적합 인덱스의 홀짝이 같습니다.',
    '누적합 인덱스의 홀짝마다 증가하는 덱을 둡니다. 현재와 같은 홀짝인 앞 후보가 K 차이를 충족하면 길이를 기록하고 제거합니다. 뒤에서 현재보다 크거나 같은 값의 후보도 제거합니다. O(N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-grain-recovery', 'prefix-sum'),
    ('coala-grain-recovery', 'monotonic-deque');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-mosaic-zero-budget', '벽화 안료가 맞아떨어지는 틀',
    '격자 벽화에서 각 칸의 안료 변경량을 기록했습니다. 직사각형으로 잘라 골랐을 때 변경량 합이 정확히 K인 영역의 수를 구하세요.

## 입력

첫 줄에 H,W,K, 다음 H줄에 변경량이 주어집니다. 1≤H,W≤65, |K|≤10⁹, |변경량|≤10⁶입니다.

## 출력

비어 있지 않은 유효 직사각형 수를 출력하세요.',
    '{"samples":[{"input":"2 3 2\n1 1 2\n0 -1 2\n","output":"3\n"}]}',
    '{"tests":[{"input":"1 1 0\n0\n","output":"1\n"},{"input":"1 4 0\n1 -1 1 -1\n","output":"4\n"},{"input":"2 2 0\n0 0\n0 0\n","output":"9\n"},{"input":"65 65 0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n'
        || REPEAT('0 ', 64)
        || '0\n","output":"4601025\n"}]}',
    TRUE, 0, 'prefix-window', 13,
    '행의 양 끝을 고정해 2차원을 1차원으로 변환',
    '위·아래 행을 정하면 각 열의 합만 남습니다.',
    '위쪽 행마다 아래쪽 행을 늘리며 열 합을 갱신합니다. 열 합 배열에서 누적합 차가 K인 부분합 수를 해시 맵으로 셉니다. 평균 O(H²W).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-mosaic-zero-budget', 'prefix-sum'),
    ('coala-mosaic-zero-budget', 'hash-map'),
    ('coala-mosaic-zero-budget', 'matrix');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-elevator-vibration-band', '승강대 떨림의 허용 띠',
    '승강대의 부호 있는 떨림값을 연속 구간마다 더합니다. 그 합이 하한 L과 상한 U 사이인 모든 비어 있지 않은 구간을 셉니다.

## 입력

첫 줄에 N,L,U, 둘째 줄에 떨림값 N개가 주어집니다. 1≤N≤12,000, −10¹³≤L≤U≤10¹³, |떨림값|≤10⁹입니다.

## 출력

유효 구간 수를 출력하세요.',
    '{"samples":[{"input":"4 -1 2\n2 -3 4 -1\n","output":"6\n"}]}',
    '{"tests":[{"input":"1 1 4\n0\n","output":"0\n"},{"input":"1 0 0\n0\n","output":"1\n"},{"input":"4 0 0\n0 0 0 0\n","output":"10\n"},{"input":"10000 -1 1\n'
        || REPEAT('1 -1 ', 4999)
        || '1 -1\n","output":"50005000\n"}]}',
    TRUE, 0, 'prefix-window', 14,
    '누적합의 위치 순서와 값 순서를 분리',
    '시간 순서로 나눈 두 절반 사이에서는 왼쪽 누적합이 반드시 먼저입니다.',
    '누적합 인덱스로 분할합니다. 절반 각각의 답을 구하고, 정렬된 왼쪽 값 x에 대해 오른쪽의 [x+L,x+U]를 투 포인터로 셉니다. 정렬된 목록을 합쳐 상위에 넘깁니다. 표준 병합으로 O(N log N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-elevator-vibration-band', 'prefix-sum'),
    ('coala-elevator-vibration-band', 'divide-conquer'),
    ('coala-elevator-vibration-band', 'two-pointers');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-reading-room-series', '열람 캠페인의 주제 수 조건',
    '전시 운영진은 연속 일정에 관람비를 지원합니다. 지정된 최소 관람비부터 최대 관람비까지 사용해야 하며, 정확히 K개의 서로 다른 주제를 만나야 합니다. 비어 있지 않은 지원 가능 일정을 모두 셉니다.

## 입력

첫 줄에 N,K,최소 관람비 L, 최대 관람비 B가 주어집니다. 둘째 줄에 주제 번호 N개, 셋째 줄에 각 비용이 주어집니다. 1≤K≤N≤7,000, 0≤L≤B≤10¹³, 1≤번호≤10⁹, 0≤비용≤10⁹입니다.

## 출력

유효 일정 수를 출력하세요.',
    '{"samples":[{"input":"5 2 4 5\n1 1 2 2 3\n1 2 2 0 1\n","output":"4\n"}]}',
    '{"tests":[{"input":"1 1 0 0\n1\n1\n","output":"0\n"},{"input":"1 1 0 0\n1\n0\n","output":"1\n"},{"input":"4 1 2 5\n1 2 1 2\n1 1 1 1\n","output":"0\n"},{"input":"6000 2 1000 4000\n'
        || REPEAT('1 2 ', 3000)
        || '\n'
        || REPEAT('1 ', 5999)
        || '1\n","output":"10506501\n"}]}',
    TRUE, 0, 'prefix-window', 15,
    '두 개의 단조 집계를 빼 정확한 조건 계산',
    '정확한 종류와 비용 범위 조건을 두 방향의 누적 차로 표현하세요.',
    'F(k,b)를 종류 최대 k개, 비용 최대 b인 일정 수로 정의합니다. 투 포인터로 F를 네 번 구해 종류 K 유지와 비용 [L,B] 유지 조건을 포함·배제로 결합합니다. 평균 O(N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-reading-room-series', 'sliding-window'),
    ('coala-reading-room-series', 'two-pointers'),
    ('coala-reading-room-series', 'hash-map');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-seed-packet-budget', '초록 장터의 씨앗 봉지',
    '예산을 넘지 않게 씨앗 봉지를 삽니다. 최대한 많은 봉지를 사되 같은 수를 살 수 있다면 돈을 가장 많이 남깁니다.

## 입력

첫 줄에 N과 예산 B, 둘째 줄에 봉지 가격 N개가 주어집니다. 1≤N≤4,000, 0≤B≤10¹³, 0≤가격≤10⁹입니다.

## 출력

구매 수와 남은 돈을 출력하세요.',
    '{"samples":[{"input":"5 10\n5 2 8 1 3\n","output":"3 4\n"}]}',
    '{"tests":[{"input":"1 0\n1\n","output":"0 0\n"},{"input":"4 0\n0 1 0 0\n","output":"3 0\n"},{"input":"4 4\n8 4 2 1\n","output":"2 1\n"}]}',
    TRUE, 0, 'greedy-heap', 2,
    '최대 구매 수에 최소 지출 동률 처리',
    '각 개수에서 최소 지출은 싼 가격의 앞부분입니다.',
    '오름차순으로 가격을 정렬하고 예산이 되는 동안 삽니다. 다른 구매 목록의 비싼 항목을 싼 항목으로 바꿔도 물량은 그대로입니다. O(N log N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-seed-packet-budget', 'greedy'),
    ('coala-seed-packet-budget', 'sorting');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-corridor-sound-check', '복도 마이크의 분리 녹음',
    '일직선 위 녹음 지점을 K개의 비어 있지 않은 연속 묶음으로 나눕니다. 일부 인접 지점은 같은 채널에서 녹음해야 해서 그 사이를 끊을 수 없습니다. 한 묶음의 케이블 길이는 첫 지점에서 끝 지점까지의 거리입니다.

## 입력

첫 줄에 N,K, 둘째 줄에 비감소 좌표 N개, 셋째 줄에 각 간격을 끊을 수 있는지 0 또는 1로 나타낸 N−1개의 값이 주어집니다. 2≤N≤5,000, 1≤K≤N, |좌표|≤10⁹입니다.

## 출력

필요한 케이블 길이 합의 최솟값을 출력하세요. K묶음을 만들 수 없다면 -1입니다.',
    '{"samples":[{"input":"5 3\n2 3 8 9 17\n1 0 1 1\n","output":"6\n"}]}',
    '{"tests":[{"input":"2 1\n-3 -3\n0\n","output":"0\n"},{"input":"4 3\n0 4 4 5\n1 0 0\n","output":"-1\n"},{"input":"4 4\n1 5 9 10\n1 1 1\n","output":"0\n"}]}',
    TRUE, 0, 'greedy-heap', 3,
    '가장 큰 연결 비용부터 없애기',
    '묶음을 끊은 간격은 전체 길이에서 빠집니다.',
    '끊을 수 있는 간격 중 큰 것 K−1개를 고릅니다. 가용 간격이 부족하면 원하는 묶음 수를 만들 수 없습니다. O(N log N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-corridor-sound-check', 'greedy'),
    ('coala-corridor-sound-check', 'sorting');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-pressure-inspection', '우선 점검할 압력 보고서',
    '검토 요청마다 지금 검토할 최소 점수가 있습니다. 미처리 보고서 중 최고 점수가 그 기준 이상일 때 한 건만 검토합니다. 같은 점수면 먼저 접수된 건을 택합니다. 기준을 만족할 보고서가 없으면 그대로 둡니다.

## 입력

첫 줄에 명령 수 N, 이어 N줄에 1 P(점수 P 접수) 또는 2 P(최소 점수 P로 검토)가 주어집니다. 1≤N≤3,000, 0≤P≤10⁹이고 검토 요청은 하나 이상입니다.

## 출력

검토한 보고서의 접수 명령 번호를 요청 순서대로 출력하세요. 처리하지 못했다면 -1입니다. 명령 번호는 1부터입니다.',
    '{"samples":[{"input":"6\n2 0\n1 7\n1 7\n1 4\n2 8\n2 0\n","output":"-1 -1 2\n"}]}',
    '{"tests":[{"input":"1\n2 0\n","output":"-1\n"},{"input":"3\n1 0\n2 0\n2 0\n","output":"1 -1\n"},{"input":"4\n1 8\n2 0\n1 9\n2 0\n","output":"1 3\n"}]}',
    TRUE, 0, 'greedy-heap', 4,
    '점수가 같은 작업을 보존하며 최댓값 유지',
    '가장 높은 점수가 기준을 넘지 못하면 어느 보고서도 뺄 수 없습니다.',
    '점수를 내림차순, 명령 번호를 오름차순으로 비교하는 힙을 사용합니다. 기준을 만족할 때만 맨 위를 제거합니다. O(N log N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-pressure-inspection', 'heap'),
    ('coala-pressure-inspection', 'simulation');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-observatory-eco-switch', '관측 기기의 절전 전환',
    '관측 기기마다 일반 전력과 절전 전력이 있습니다. 처음에는 전부 일반 모드입니다. 총 전력을 허용치 이하로 만들기 위해 가장 적은 수의 기기를 절전으로 바꾸려 합니다.

## 입력

첫 줄에 N, 허용치 W, 다음 N줄에 절전 전력 L과 일반 전력 H가 주어집니다. 1≤N≤2,000, 0≤L≤H≤10⁹, 0≤W≤10¹³입니다.

## 출력

바꿀 기기 수의 최솟값을 출력하세요. 불가능하면 -1입니다.',
    '{"samples":[{"input":"4 13\n1 5\n8 9\n0 4\n1 2\n","output":"2\n"}]}',
    '{"tests":[{"input":"1 0\n1 5\n","output":"-1\n"},{"input":"2 99\n0 5\n1 9\n","output":"0\n"},{"input":"4 4\n1 2\n1 2\n1 2\n1 2\n","output":"4\n"}]}',
    TRUE, 0, 'greedy-heap', 5,
    '차이가 가장 큰 상태 전환부터 적용',
    '절전으로 바꿨을 때 줄어드는 차이를 비교하세요.',
    '일반 전력 총합에서 감소량을 큰 것부터 뺍니다. 바꾸는 기기 수가 고정되면 가장 큰 감소량들의 합이 최대입니다. O(N log N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-observatory-eco-switch', 'greedy'),
    ('coala-observatory-eco-switch', 'sorting');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-quilt-heat', '누비 천의 이음 작업량',
    '두 천을 잇는 데에는 두 길이의 합만큼 열이 듭니다. 이어 붙인 천 역시 그 길이로 나중에 사용합니다. 한 장만 남을 때까지 이어 붙입니다.

## 입력

첫 줄에 천 수 N, 둘째 줄에 길이 N개가 주어집니다. 1≤N≤4,000, 1≤길이≤10⁹입니다.

## 출력

최소 총 열과 그 과정에서 한 번의 이음에 사용한 최대 열을 출력하세요. 이음이 없다면 0 0입니다.',
    '{"samples":[{"input":"4\n1 5 2 3\n","output":"20 11\n"}]}',
    '{"tests":[{"input":"1\n6\n","output":"0 0\n"},{"input":"2\n1000000000 1000000000\n","output":"2000000000 2000000000\n"},{"input":"5\n3 3 3 3 3\n","output":"36 15\n"}]}',
    TRUE, 0, 'greedy-heap', 7,
    '두 최솟값을 반복해서 결합',
    '이음 횟수가 잦은 위치에 무거운 천이 들어가면 총 열이 늘어납니다.',
    '두 최소 길이를 최소 힙에서 뽑습니다. 최적 병합 트리의 가장 깊은 형제 위치에 두 가장 짧은 천을 두도록 교환할 수 있습니다. 둘을 합쳐 반복합니다. O(N log N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-quilt-heat', 'greedy'),
    ('coala-quilt-heat', 'heap');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-hatch-load-plan', '굴절 통로를 지나는 장비',
    '장비가 허용 마감값 T 순으로 통로를 지나갑니다. 들고 갈 장비들을 그 순서로 하나씩 더할 때, 각 순간의 누적 무게는 방금 더한 장비의 허용값에 완충량 C를 더한 값 이하여야 합니다.

## 입력

첫 줄에 N과 C, 다음 N줄에 무게 W와 허용값 T가 주어집니다. 1≤N≤2,000, 1≤W≤10⁹, 0≤T,C≤10⁹입니다.

## 출력

가능한 최대 장비 수와 그 수에서의 최소 총 무게를 출력하세요.',
    '{"samples":[{"input":"5 1\n4 4\n2 4\n3 6\n2 5\n9 8\n","output":"3 7\n"}]}',
    '{"tests":[{"input":"1 0\n6 5\n","output":"0 0\n"},{"input":"2 0\n3 5\n2 5\n","output":"2 5\n"},{"input":"4 1\n5 4\n1 4\n2 4\n1 7\n","output":"3 4\n"}]}',
    TRUE, 0, 'greedy-heap', 8,
    '가장 무거운 장비를 교환해 추가 공간 확보',
    '허용값 순서로 보고 무게 합이 한도를 넘으면 가장 무거운 장비를 포기합니다.',
    '장비를 넣고 접두사의 한도를 넘으면 최대 힙에서 가장 무거운 장비를 제거합니다. 같은 수를 가져갈 두 부분 일정에서는 누적 무게가 작은 쪽이 이후의 모든 한도에 유리합니다. O(N log N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-hatch-load-plan', 'greedy'),
    ('coala-hatch-load-plan', 'heap'),
    ('coala-hatch-load-plan', 'sorting');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-aquarium-specimen-clock', '수족관 검체의 검사 차례',
    '검체가 도착할 때마다 그 시각에 만료가 지나간 검체를 버립니다. 검사기가 쉴 차례가 끝나 있다면, 이번 검체를 포함해 대기 중인 것 중 만료가 가장 이른 검체 하나를 검사합니다. 동률이면 더 일찍 온 검체를 선택합니다. 검사기는 다음 C시간 동안 대기해야 합니다. 도착 시각이 아니면 검사를 시작하지 않습니다.

## 입력

첫 줄에 N,C, 다음 N줄에 도착 시각 t와 마지막 검사 가능 시각 d가 주어집니다. 1≤N≤2,000, 1≤C≤10⁹, 0≤t≤d≤10⁹이며 t는 모두 다릅니다.

## 출력

끝까지 검사되지 않은 검체 수와 실제 검사한 검체의 최장 대기 시간을 출력하세요. 검사가 없다면 대기는 0입니다.',
    '{"samples":[{"input":"5 4\n0 8\n2 9\n1 2\n4 7\n8 11\n","output":"2 6\n"}]}',
    '{"tests":[{"input":"1 10\n100 100\n","output":"0 0\n"},{"input":"3 5\n0 0\n2 4\n5 5\n","output":"1 0\n"},{"input":"4 2\n0 9\n1 99\n2 2\n4 9\n","output":"1 0\n"}]}',
    TRUE, 0, 'greedy-heap', 9,
    '만료와 검사 가능 시각의 이중 조건',
    '만료와 도착 시각이 같으면 그때 검사할 수 있습니다.',
    '도착 순으로 진행하면서 만료와 접수 시각을 키로 사용하는 힙을 갱신합니다. 검사기의 다음 가능 시각을 따로 관리합니다. O(N log N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-aquarium-specimen-clock', 'heap'),
    ('coala-aquarium-specimen-clock', 'greedy'),
    ('coala-aquarium-specimen-clock', 'simulation');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-flower-market-order', '시드는 꽃의 장터 진열 순서',
    '꽃을 하나씩 하루에 하나만 진열합니다. 첫 진열은 0일이고 이후 하루씩 이어집니다. 꽃의 점수는 초기 점수에서 진열 날짜×하루 감소량을 뺀 값입니다. 최대 K송이를 뽑아 순서를 정합니다.

## 입력

첫 줄에 N,K, 다음 N줄에 초기 점수 G와 하루 감소량 D가 주어집니다. 1≤K≤N≤120, 0≤G,D≤10⁹입니다.

## 출력

진열 점수 합의 최댓값을 출력하세요. 한 송이도 고르지 않아도 됩니다.',
    '{"samples":[{"input":"4 2\n7 1\n8 5\n4 0\n9 7\n","output":"15\n"}]}',
    '{"tests":[{"input":"1 1\n9 99\n","output":"9\n"},{"input":"3 3\n2 5\n1 7\n2 9\n","output":"2\n"},{"input":"4 2\n0 0\n0 0\n0 0\n0 0\n","output":"0\n"}]}',
    TRUE, 0, 'greedy-heap', 10,
    '교환 논증으로 방문 순서를 고정한 뒤 선택 최적화',
    '고른 꽃의 순서만 바꾸어 감소량의 영향이 큰 꽃을 언제 놓을지 생각하세요.',
    '감소량이 큰 꽃을 앞에 두도록 역전된 두 꽃의 순서를 바꾸면 손해가 줄어듭니다. 이 순서로 각 꽃을 건너뛰거나 j번째로 놓는 배낭형 DP를 하면 O(N log N+NK)입니다.'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-flower-market-order', 'greedy'),
    ('coala-flower-market-order', 'sorting'),
    ('coala-flower-market-order', 'dynamic-programming');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-rehearsal-lockers', '합주단 보관실의 시간 배정',
    '각 팀은 연속된 하나의 시간 구간에 보관 칸 한 곳을 쓰려고 합니다. 끝나는 시각에는 그 칸을 다른 팀이 시작할 수 있습니다. 한 팀을 선택하면 전체 구간 동안 비워 두어야 합니다.

## 입력

첫 줄에 N과 보관 칸 수 K, 다음 N줄에 시작 s, 종료 e와 접수 번호가 주어집니다. 1≤K≤N≤2,000, 0≤s<e≤10⁹이며 접수 번호는 1~N의 서로 다른 수입니다.

## 출력

모든 요청 중 받아들일 수 있는 최대 팀 수를 출력하세요.',
    '{"samples":[{"input":"5 2\n0 9 1\n0 4 2\n1 2 3\n4 7 4\n6 8 5\n","output":"4\n"}]}',
    '{"tests":[{"input":"1 1\n0 1 1\n","output":"1\n"},{"input":"3 1\n0 9 1\n1 3 2\n3 4 3\n","output":"2\n"},{"input":"3 3\n1 6 1\n1 6 2\n1 6 3\n","output":"3\n"}]}',
    TRUE, 0, 'greedy-heap', 12,
    '동시 사용 한도에서 더 이른 종료로 교체',
    '새 팀이 들어갈 때 너무 많이 겹치면 가장 늦게 끝나는 것을 빼는 편이 낫습니다.',
    '시작 시각 정렬 뒤 종료된 팀들을 제거합니다. K개가 사용 중일 때는 신규 팀을 포함해 종료가 가장 늦은 한 팀을 포기합니다. 더 빨리 자리가 비는 선택이 이후 요청을 제한하지 않습니다. 양끝을 꺼낼 수 있게 두 힙과 지연 삭제를 쓰면 O(N log N)입니다.'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-rehearsal-lockers', 'greedy'),
    ('coala-rehearsal-lockers', 'heap'),
    ('coala-rehearsal-lockers', 'sorting');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-community-radio-upgrades', '마을 방송국의 장비 개방',
    '방송국 신뢰도는 0에서 출발합니다. 개선안마다 필요한 신뢰도와 기본 보상이 다릅니다. 이전에 i개를 시행했다면 이번 보상에서 i×D를 할인하고, 음수는 0으로 바꿉니다. 매번 현재 신뢰도로 조건을 충족하는 미사용 개선안만 시행할 수 있습니다.

## 입력

첫 줄에 N,K,D, 다음 N줄에 최소 신뢰도 R과 기본 보상 P가 주어집니다. 1≤K≤N≤2,000, 0≤R,P,D≤10⁹이며 K번까지 시행할 수 있습니다.

## 출력

최대 신뢰도와 이를 얻는 데 필요한 최소 시행 횟수를 출력하세요.',
    '{"samples":[{"input":"5 3 1\n0 2\n0 3\n3 10\n12 4\n40 99\n","output":"14 3\n"}]}',
    '{"tests":[{"input":"1 1 0\n1 9\n","output":"0 0\n"},{"input":"1 1 2\n0 0\n","output":"0 0\n"},{"input":"5 4 2\n0 2\n1 0\n2 8\n3 1\n4 40\n","output":"44 3\n"}]}',
    TRUE, 0, 'greedy-heap', 13,
    '기준 통과 후보를 갱신하고 보상 최대 선택',
    '같은 시점의 할인량은 개선안마다 같습니다.',
    '새로 열린 개선안을 최대 힙에 넣습니다. 현재 보상이 가장 큰 안을 먼저 쓰면 낮은 보상의 안과 순서를 바꿔도, 두 안을 시행한 뒤의 신뢰도가 줄지 않습니다. 높은 보상으로 조건도 더 빨리 엽니다. 최고 순보상이 0이면 이후 할인은 더 커지므로 멈춥니다. O(N log N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-community-radio-upgrades', 'greedy'),
    ('coala-community-radio-upgrades', 'heap'),
    ('coala-community-radio-upgrades', 'sorting');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-upland-winch-reserves', '임도 권양기의 안전 예비량',
    '권양기를 켠 채 임도 구간을 순서대로 지나갑니다. 각 구간을 지나려면 표시된 에너지가 들고, 끝에 있는 교환함을 이용하면 추가 전지를 받을 수 있습니다. 에너지는 전부 합쳐 저장할 수 있습니다. 마지막에 안전 검사로 예비 에너지를 남겨야 합니다.

## 입력

첫 줄에 구간 수 N, 초기 에너지 E, 남겨야 할 예비량 R, 다음 N줄에 구간 소모량과 그 끝 교환함의 추가량이 주어집니다. 1≤N≤2,000이며 모든 에너지 값은 0 이상 10⁹ 이하입니다.

## 출력

조건을 지키는 데 열어야 할 교환함 수의 최솟값을 출력하세요. 불가능하면 -1입니다.',
    '{"samples":[{"input":"4 4 3\n3 8\n1 2\n5 5\n6 4\n","output":"3\n"}]}',
    '{"tests":[{"input":"1 3 0\n4 100\n","output":"-1\n"},{"input":"1 3 5\n1 8\n","output":"1\n"},{"input":"3 10 0\n2 5\n3 8\n4 0\n","output":"0\n"},{"input":"4 3 4\n2 2\n1 0\n2 2\n1 3\n","output":"3\n"}]}',
    TRUE, 0, 'greedy-heap', 14,
    '뒤늦게 알게 된 부족량을 이전의 큰 선택으로 보충',
    '지나친 교환함을 실제로 다시 찾아가는 것이 아니라, 계획에서 그때 열었어야 했던 곳을 골라 보세요.',
    '구간을 따라 잔량을 빼고 부족해질 때마다 이미 닿았던 미사용 교환함 중 가장 큰 추가량을 고릅니다. 같은 수의 대안보다 에너지가 작아지지 않아 이후에도 유리합니다. 예비 검사는 마지막 소모 구간으로 처리합니다. O(N log N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-upland-winch-reserves', 'greedy'),
    ('coala-upland-winch-reserves', 'heap');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-rowing-crew-tuning', '노의 표면 등급과 손잡이 조합',
    '노 K개를 세트로 조립합니다. 정확히 R개를 보강형으로 써야 합니다. 세트 점수는 선택한 노의 최저 표면 등급에 선택한 손잡이 점수 전체의 합을 곱한 값입니다.

## 입력

첫 줄에 N,K,R, 이어 각 노의 표면 등급, 손잡이 점수, 보강형 여부(0 또는 1)를 한 줄씩 총 세 줄에 줍니다. 각 줄은 노 번호순입니다. 1≤K≤N≤2,000, 0≤R≤K, 등급과 점수는 0~10⁶입니다.

## 출력

최대 점수를 출력하세요. 두 종류의 정원을 채울 수 없으면 -1입니다.',
    '{"samples":[{"input":"4 2 1\n5 3 3 2\n1 5 9 12\n0 0 1 1\n","output":"42\n"}]}',
    '{"tests":[{"input":"1 1 0\n0\n9\n0\n","output":"0\n"},{"input":"3 3 1\n10000 10000 10000\n10000 10000 10000\n0 0 0\n","output":"-1\n"},{"input":"4 2 2\n5 9 2 3\n7 2 9 1\n1 0 1 0\n","output":"32\n"},{"input":"1000 500 100\n'
        || REPEAT('3 ', 1000)
        || '\n'
        || REPEAT('9 ', 1000)
        || '\n'
        || REPEAT('1 0 ', 499)
        || '1 0\n","output":"13500\n"}]}',
    TRUE, 0, 'greedy-heap', 15,
    '종류별 정원과 최소 등급의 곱을 함께 최적화',
    '표면 등급 하한을 정해 보강형과 일반형의 상위 손잡이 점수를 따로 유지하세요.',
    '표면 등급 내림차순으로 추가하고 두 유형의 최소 힙에 각각 R개와 K−R개의 상위 점수를 남깁니다. 두 정원이 꽉 찼을 때 합에 현재 등급을 곱합니다. 최적 세트의 최소 등급 시점에서 그 후보가 포함됩니다. O(N log N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-rowing-crew-tuning', 'greedy'),
    ('coala-rowing-crew-tuning', 'heap'),
    ('coala-rowing-crew-tuning', 'sorting');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-mutual-handshake', '봉사소의 양방향 호출',
    '두 봉사소 사이 호출은 방향이 있습니다. 양쪽이 서로 호출하는 두 곳을 짝지어 셉니다. 다른 곳으로 호출을 한 번도 보내지 않은 봉사소 수도 구합니다.

## 입력

첫 줄에 N,M, 다음 M줄에 호출자와 수신자 번호가 주어집니다. 번호는 1~N이며 자기 호출과 중복 방향은 없습니다. 1≤N≤2,000, 0≤M≤2,500입니다.

## 출력

상호 호출을 하는 순서 없는 쌍 수와 호출을 보내지 않는 봉사소 수를 출력하세요.',
    '{"samples":[{"input":"5 4\n1 2\n2 1\n2 3\n4 2\n","output":"1 2\n"}]}',
    '{"tests":[{"input":"1 0\n","output":"0 1\n"},{"input":"3 2\n1 2\n2 3\n","output":"0 1\n"},{"input":"4 4\n1 4\n4 1\n2 3\n3 2\n","output":"2 0\n"}]}',
    TRUE, 0, 'graph-traversal', 2,
    '방향 연결과 상호 연결의 차이',
    'A가 B를 호출해도 반대 방향은 따로 알아봐야 합니다.',
    '각 정점의 이웃을 집합으로 만듭니다. 각 방향 연결을 보며 역방향을 확인하고 상호 연결 집계는 2로 나눕니다. 평균 O(N+M).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-mutual-handshake', 'graph'),
    ('coala-mutual-handshake', 'hash-set');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-poster-rumor', '행사 포스터가 닿은 순번',
    '한 안내소가 포스터를 받고 0회차에 게시합니다. 직통으로 연결된 안내소는 이 사실을 다음 회차에 전달받습니다. 이미 알던 안내소는 다시 세지 않습니다.

## 입력

첫 줄에 안내소 수 N, 양방향 연결 수 M, 처음 안내소 S, 회차 K가 주어집니다. 다음 M줄에 연결 양 끝 번호가 주어집니다. 1≤N≤2,000, 0≤M≤2,000, 1≤S≤N, 0≤K≤N입니다.

## 출력

K회차에 처음 안내받은 곳의 수와 끝까지 안내받지 못한 곳의 수를 출력하세요.',
    '{"samples":[{"input":"6 4 2 2\n1 2\n2 3\n3 4\n4 5\n","output":"1 1\n"}]}',
    '{"tests":[{"input":"1 0 1 0\n","output":"1 0\n"},{"input":"4 3 1 2\n1 2\n1 3\n1 4\n","output":"0 0\n"},{"input":"4 2 2 1\n1 2\n1 3\n","output":"1 1\n"}]}',
    TRUE, 0, 'graph-traversal', 3,
    '거리 층과 도달 불가 분리',
    '최초 통지 시점은 S로부터 간선 개수가 가장 적은 거리입니다.',
    '큐로 BFS를 하고 최초 방문 층을 저장합니다. 거리 K와 미방문을 따로 셉니다. O(N+M).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-poster-rumor', 'bfs'),
    ('coala-poster-rumor', 'graph'),
    ('coala-poster-rumor', 'queue');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-green-roof-boundary', '옥상 녹지의 접한 테두리',
    '지도에 A와 B 두 종류의 녹지가 있습니다. 같은 글자가 상하좌우로 이어지면 한 구역입니다. 빈 칸, 다른 종류, 지도 밖과 접한 각 변은 해당 녹지의 테두리로 셉니다.

## 입력

첫 줄에 H,W, 다음 H줄에 A, B, .으로 이루어진 폭 W의 지도가 주어집니다. 1≤H,W≤80입니다.

## 출력

녹지 구역 수와 각 구역 테두리 길이의 합을 출력하세요.',
    '{"samples":[{"input":"2 3\nABA\nA..\n","output":"3 14\n"}]}',
    '{"tests":[{"input":"1 1\n.\n","output":"0 0\n"},{"input":"1 2\nAB\n","output":"2 8\n"},{"input":"3 3\nAAA\nA.A\nAAA\n","output":"1 16\n"}]}',
    TRUE, 0, 'graph-traversal', 4,
    '군락의 내부 이동 조건과 경계 길이',
    'A와 B가 맞닿은 변은 각 구역에서 자기 테두리로 한 번씩 셉니다.',
    '미방문 녹지마다 같은 글자 이웃으로 DFS를 합니다. 각 녹지 칸에서 같은 글자 이웃이 아닌 방향만 테두리에 더합니다. O(HW).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-green-roof-boundary', 'dfs'),
    ('coala-green-roof-boundary', 'matrix');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-two-way-delivery-test', '편도 골목의 왕복 배달 검사',
    '한 번의 골목 이동은 1입니다. 배송 거점에서 목적지로 갈 때와 목적지에서 거점으로 돌아갈 때의 최소 이동 횟수를 각각 구하세요. 골목은 일부만 반대쪽으로 이어집니다.

## 입력

첫 줄에 N,M,S,T, 다음 M줄에 출발점과 도착점이 주어집니다. 번호는 1~N, 1≤N≤2,000, 0≤M≤3,000입니다.

## 출력

가는 거리와 돌아오는 거리를 출력하세요. 갈 수 없는 방향은 -1입니다.',
    '{"samples":[{"input":"4 4 1 4\n1 2\n2 4\n4 3\n3 2\n","output":"2 -1\n"}]}',
    '{"tests":[{"input":"1 0 1 1\n","output":"0 0\n"},{"input":"2 1 1 2\n2 1\n","output":"-1 1\n"},{"input":"3 3 1 3\n1 2\n2 3\n3 1\n","output":"2 1\n"}]}',
    TRUE, 0, 'graph-traversal', 5,
    '방향 그래프에서 시작점을 바꿔 거리 비교',
    '원래 그래프 그대로 시작점을 T로 바꾸면 돌아오는 경로를 찾을 수 있습니다.',
    'S와 T에서 각각 방향 그래프의 BFS를 실행합니다. 전체 O(N+M).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-two-way-delivery-test', 'bfs'),
    ('coala-two-way-delivery-test', 'graph');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-trail-first-aid', '숲길 구조팀의 선착 담당',
    '두 구조팀이 서로 다른 지점에서 출발합니다. 간선을 지나가는 데 한 회차가 걸립니다. 어느 곳에 첫째 팀이 더 빨리 도착하면 담당입니다. 둘째 팀만 닿지 못하는 곳은 첫째 팀이 도착할 수 있을 때만 담당이며, 동률은 맡지 않습니다.

## 입력

첫 줄에 N,M,Q, 다음 M줄에 양방향 길, 이어 Q줄에 두 팀의 출발점이 주어집니다. 2≤N≤500, 0≤M≤700, 1≤Q≤30이고 번호는 1~N입니다. 한 질의에서 두 출발점은 다릅니다.

## 출력

질의 순서대로 첫째 팀 담당 수를 출력하세요.',
    '{"samples":[{"input":"6 3 2\n1 2\n2 3\n4 5\n1 3\n4 1\n","output":"1 2\n"}]}',
    '{"tests":[{"input":"2 0 1\n2 1\n","output":"1\n"},{"input":"3 2 1\n1 2\n2 3\n1 2\n","output":"1\n"},{"input":"4 2 2\n1 2\n2 3\n1 4\n4 1\n","output":"3 1\n"}]}',
    TRUE, 0, 'graph-traversal', 7,
    '복수 출발점의 거리와 미도달 규칙 비교',
    '미방문 값 -1은 가까운 거리를 뜻하지 않습니다.',
    '질의마다 두 출발점에서 BFS를 실행합니다. 첫째 거리 유효 여부를 먼저 검사한 뒤 둘째 거리와 비교합니다. O(Q(N+M)).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-trail-first-aid', 'bfs'),
    ('coala-trail-first-aid', 'graph'),
    ('coala-trail-first-aid', 'queue');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-magnet-gate-arrivals', '자석 표찰이 퍼진 층',
    '여러 지점에서 동시에 자석 표찰을 발급합니다. 다음 분마다 이미 표찰이 있는 지점의 모든 이웃이 표찰을 받습니다. 한 지점의 발급은 처음 한 번만 기록합니다.

## 입력

첫 줄에 N,M,K, 둘째 줄에 서로 다른 최초 발급 지점 번호가 하나 이상 주어집니다. 이어 M줄에 양방향 연결이 주어집니다. 1≤N≤2,000, 0≤M≤2,000, 0≤K≤1,000, 번호는 1~N입니다.

## 출력

0분부터 K분까지 매 분에 처음 발급받은 지점 수를 출력하세요.',
    '{"samples":[{"input":"7 5 3\n1 7\n1 2\n2 3\n3 4\n4 5\n5 7\n","output":"2 2 2 0\n"}]}',
    '{"tests":[{"input":"1 0 3\n1\n","output":"1 0 0 0\n"},{"input":"4 0 1\n1 3\n","output":"2 0\n"},{"input":"5 4 0\n2 5\n1 2\n2 3\n3 4\n4 5\n","output":"2\n"}]}',
    TRUE, 0, 'graph-traversal', 8,
    '다중 시작 거리의 분포 계산',
    '모든 최초 지점을 같은 층으로 큐에 넣습니다.',
    '거리 0에서 다중 시작 BFS를 합니다. 저장한 최초 거리가 0~K에 속할 때만 해당 칸의 수를 늘립니다. O(N+M+K).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-magnet-gate-arrivals', 'bfs'),
    ('coala-magnet-gate-arrivals', 'graph'),
    ('coala-magnet-gate-arrivals', 'queue');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-quiet-loud-doors', '서로 다른 소리 문을 잇는 길',
    '통로 문은 잔잔한 소리 또는 큰 소리를 냅니다. 같은 종류의 문을 연달아 통과할 수 없습니다. 처음에는 어떤 문으로 시작해도 됩니다.

## 입력

첫 줄에 N,M,S,T, 이어 M줄에 양방향 연결의 끝점 두 개와 소리 종류 0 또는 1이 주어집니다. 1≤N≤2,000, 0≤M≤2,000, 번호는 1~N입니다.

## 출력

목적지까지 최소 문 통과 수를 출력하세요. 불가능하면 -1입니다.',
    '{"samples":[{"input":"5 4 1 5\n1 2 0\n2 5 0\n1 3 1\n3 2 0\n","output":"-1\n"}]}',
    '{"tests":[{"input":"1 0 1 1\n","output":"0\n"},{"input":"2 1 1 2\n1 2 1\n","output":"1\n"},{"input":"4 4 1 4\n1 3 0\n3 4 1\n1 2 1\n2 3 0\n","output":"2\n"}]}',
    TRUE, 0, 'graph-traversal', 9,
    '도착 정점과 직전 간선 종류 함께 저장',
    '같은 정점에 조용한 문으로 들어온 경우와 큰 소리 문으로 들어온 경우는 다음 선택이 다릅니다.',
    '상태를 (정점, 직전 종류)로 확장합니다. 다른 종류로만 간선을 따라가며 각 상태의 첫 방문을 기록합니다. O(N+M).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-quiet-loud-doors', 'bfs'),
    ('coala-quiet-loud-doors', 'state-space-search'),
    ('coala-quiet-loud-doors', 'graph');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-menu-route-counts', '체험장에서의 최단 스탬프 순서',
    '체험 구역 1에서 최종 구역 N까지 최단 이동을 계획합니다. 이동 수가 같은 최단 계획이라도 방문한 번호의 순서가 다르면 다른 계획입니다.

## 입력

첫 줄에 N,M,P, 다음 M줄에 양방향 연결이 주어집니다. 1≤N≤2,000, 0≤M≤3,000, 2≤P≤10⁹입니다. 자기 연결과 중복 연결은 없습니다.

## 출력

최단 이동 수와 최단 경로 수를 P로 나눈 나머지를 출력하세요. 도착할 수 없으면 -1 0입니다.',
    '{"samples":[{"input":"5 5 99\n1 2\n1 3\n2 4\n3 4\n4 5\n","output":"3 2\n"}]}',
    '{"tests":[{"input":"1 0 3\n","output":"0 1\n"},{"input":"3 1 7\n1 2\n","output":"-1 0\n"},{"input":"4 4 2\n1 2\n1 3\n2 4\n3 4\n","output":"2 0\n"}]}',
    TRUE, 0, 'graph-traversal', 10,
    '거리 층을 따라 최단 경로 가짓수 전파',
    '같은 거리의 정점끼리 이동하면 최단 경로에 포함되지 않습니다.',
    'BFS로 거리 층을 구한 뒤 d가 정확히 1 증가하는 간선으로만 경로 수를 누적합니다. BFS 발견 순서를 쓰면 O(N+M)입니다.'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-menu-route-counts', 'bfs'),
    ('coala-menu-route-counts', 'graph'),
    ('coala-menu-route-counts', 'dynamic-programming');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-relay-rehearsal', '합동 중계의 선행 준비',
    '중계 준비 작업은 선행 작업이 모두 끝나면 즉시 시작할 수 있습니다. 선행 관계가 없는 작업은 동시에 진행할 수 있습니다. 모두 끝나는 시각을 구하세요.

## 입력

첫 줄에 N,M, 둘째 줄에 작업 시간 N개, 다음 M줄에 먼저 끝나야 할 작업과 이후 작업이 주어집니다. 번호는 1~N, 1≤N≤2,000, 0≤M≤3,000, 1≤시간≤10⁹입니다.

## 출력

최초 전체 완료 시각을 출력하세요. 선행 관계에 순환이 있어 완수할 수 없으면 -1입니다.',
    '{"samples":[{"input":"4 3\n2 4 1 3\n1 3\n2 3\n3 4\n","output":"8\n"}]}',
    '{"tests":[{"input":"1 0\n9\n","output":"9\n"},{"input":"3 3\n2 3 4\n1 2\n2 3\n3 1\n","output":"-1\n"},{"input":"4 1\n1 9 2 5\n1 3\n","output":"9\n"}]}',
    TRUE, 0, 'graph-traversal', 12,
    '진입차수와 경로 최대 종료를 같이 갱신',
    '시간을 더해 갈 작업은 모든 선행 작업이 처리된 뒤 큐에 들어갑니다.',
    '위상 정렬하면서 각 후속 작업의 완료 후보를 선행 완료+자기 시간으로 갱신합니다. 전체 방문 수가 부족하면 순환입니다. O(N+M).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-relay-rehearsal', 'topological-sort'),
    ('coala-relay-rehearsal', 'dynamic-programming'),
    ('coala-relay-rehearsal', 'graph');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-signal-board-pass', '신호판 상태를 맞추는 통과',
    '세 개 신호등의 켜짐 상태를 가지고 통로를 지납니다. 통로는 요구 신호들이 모두 켜져 있어야 들어갈 수 있습니다. 지나면서 지정된 신호들의 상태가 반전됩니다. T에 도착하더라도 세 신호가 전부 꺼져 있어야 마칩니다.

## 입력

첫 줄에 N,M,S,T,초기 마스크, 이어 M줄에 방향 간선의 출발, 도착, 요구 마스크, 반전 마스크가 주어집니다. 1≤N≤1,000, 0≤M≤2,000, 번호는 1~N, 마스크는 0~7입니다.

## 출력

최소 통과 횟수를 출력하세요. 불가능하면 -1입니다.',
    '{"samples":[{"input":"4 4 1 4 3\n1 4 0 0\n1 2 1 1\n2 3 2 2\n3 4 0 0\n","output":"3\n"}]}',
    '{"tests":[{"input":"1 0 1 1 0\n","output":"0\n"},{"input":"1 0 1 1 1\n","output":"-1\n"},{"input":"2 2 1 2 7\n1 2 7 3\n2 2 4 4\n","output":"2\n"}]}',
    TRUE, 0, 'graph-traversal', 13,
    '출입 조건과 상태 변환을 분리한 확장 BFS',
    '문 통과 가능 여부는 반전시키기 이전의 상태로 검사해야 합니다.',
    '정점과 3비트 상태를 방문 키로 둡니다. 요구 조건은 AND, 통과 뒤 반전은 XOR로 처리합니다. T에서 마스크가 0인 첫 BFS 상태가 답입니다. O(8(N+M)).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-signal-board-pass', 'bfs'),
    ('coala-signal-board-pass', 'bitmask'),
    ('coala-signal-board-pass', 'state-space-search'),
    ('coala-signal-board-pass', 'graph');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-library-signal-islands', '도서관 알림망의 발신 거점',
    '각 도서관은 정해진 다른 곳에 알림을 보냅니다. 알림을 받은 곳도 방향 링크를 따라 재전송합니다. 직접 알림을 넣어야 할 거점 수의 최솟값과, 서로가 서로에게 닿는 최대 그룹의 크기가 필요합니다.

## 입력

첫 줄에 N,M, 이어 M줄에 출발·도착 번호가 주어집니다. 번호는 1~N, 1≤N≤2,000, 0≤M≤3,000입니다.

## 출력

필요한 초기 거점 수와 최대 그룹 크기를 출력하세요.',
    '{"samples":[{"input":"7 7\n1 2\n2 1\n2 3\n3 4\n4 5\n5 3\n6 7\n","output":"2 3\n"}]}',
    '{"tests":[{"input":"1 0\n","output":"1 1\n"},{"input":"3 0\n","output":"3 1\n"},{"input":"4 5\n1 2\n2 3\n3 1\n3 4\n4 1\n","output":"1 4\n"}]}',
    TRUE, 0, 'graph-traversal', 14,
    '순환을 압축해 진입 없는 그룹 찾기',
    '상호 도달하는 곳들을 압축하면 순환 없는 방향 그래프가 됩니다.',
    '두 방향의 DFS로 강한 연결 요소를 찾습니다. 다른 요소에서 들어오는 간선이 없는 요소마다 시작이 하나 필요합니다. 나머지 요소는 그런 요소 중 하나에서 도달합니다. O(N+M).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-library-signal-islands', 'scc'),
    ('coala-library-signal-islands', 'dfs'),
    ('coala-library-signal-islands', 'graph');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-campus-ink-passport', '공방 거리의 잉크 여권',
    '1번 공방에서 출발하여 N번 공방으로 갑니다. 각 공방을 방문할 때 거기서 제공하는 색 도장을 모두 받습니다. 필요 색을 전부 모아야만 N번에서 퇴장할 수 있습니다. 지났던 공방을 다시 지나도 됩니다.

## 입력

첫 줄에 N,M,K, 둘째 줄에 각 공방이 제공하는 도장들의 비트마스크 N개, 이후 M줄에 양방향 길의 끝 번호 두 개가 주어집니다. 중복 길과 자기 연결은 없습니다. 1≤N≤700, 0≤M≤1,500, 1≤K≤7, 마스크는 0~2ᴷ−1입니다.

## 출력

최소 이동 수와 그 길이로 가능한 경로 수를 1,000,000,007로 나눈 나머지를 출력하세요. 방문한 공방 번호 순서로 경로를 구별합니다. 불가능하면 -1 0입니다.',
    '{"samples":[{"input":"5 4 3\n1 0 2 0 4\n1 2\n2 5\n2 3\n3 4\n","output":"4 1\n"}]}',
    '{"tests":[{"input":"1 0 1\n0\n","output":"-1 0\n"},{"input":"1 0 1\n1\n","output":"0 1\n"},{"input":"3 1 2\n1 0 2\n1 2\n","output":"-1 0\n"},{"input":"4 4 3\n0 3 4 0\n1 2\n2 3\n3 4\n1 4\n","output":"3 1\n"},{"input":"4 4 2\n1 0 0 2\n1 2\n1 3\n2 4\n3 4\n","output":"2 2\n"}]}',
    TRUE, 0, 'graph-traversal', 15,
    '확장 상태 그래프에서 최단 이동과 경로 수 세기',
    '같은 도장 상태를 같은 최단 거리로 만드는 서로 다른 직전 상태가 있을 수 있습니다.',
    '정점과 도장 마스크를 상태로 BFS를 합니다. 이동 때 도착 공방의 마스크를 OR합니다. 이미 본 상태도 거리가 현재 거리+1이면 경우의 수를 더합니다. O((N+M)2ᴷ).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-campus-ink-passport', 'state-space-search'),
    ('coala-campus-ink-passport', 'bfs'),
    ('coala-campus-ink-passport', 'bitmask'),
    ('coala-campus-ink-passport', 'graph'),
    ('coala-campus-ink-passport', 'dynamic-programming');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-first-ink-pickup', '인쇄용 잉크의 구매처 선택',
    '인쇄소 S에서 다른 판매점 한 곳으로 가 잉크를 삽니다. 잉크 가격 자체는 K 이하여야 합니다. 이동비와 잉크 가격의 합을 최소화합니다. 이동 중 지나간 곳에서는 사지 않습니다.

## 입력

첫 줄에 N,M,S,K, 둘째 줄에 각 장소의 가격 N개, 다음 M줄에 방향 도로의 출발, 도착, 비용이 주어집니다. 1≤N≤1,000, 0≤M≤2,000, 0≤가격, 비용,K≤10⁹, 장소는 1~N입니다.

## 출력

최소 총비용과 판매점 번호를 출력하세요. 총비용 동률이면 번호가 작은 곳입니다. 가능한 곳이 없으면 -1 0입니다.',
    '{"samples":[{"input":"4 4 1 8\n0 4 8 1\n1 2 6\n1 3 1\n3 2 1\n2 4 7\n","output":"6 2\n"}]}',
    '{"tests":[{"input":"1 0 1 5\n0\n","output":"-1 0\n"},{"input":"3 1 1 9\n0 4 6\n2 3 1\n","output":"-1 0\n"},{"input":"3 2 1 5\n0 3 4\n1 2 2\n1 3 1\n","output":"5 2\n"}]}',
    TRUE, 0, 'shortest-path', 2,
    '최단 거리 뒤 구매 한도와 동률 적용',
    '이동비는 한 번의 최단 거리 탐색으로 모든 판매점에 대해 얻을 수 있습니다.',
    'S에서 다익스트라를 한 뒤 가격 제한을 만족하는 도달 가능한 판매점을 순회합니다. 각 거리와 가격의 합으로 동률까지 비교합니다. O(N+M log(M+1)).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-first-ink-pickup', 'dijkstra'),
    ('coala-first-ink-pickup', 'graph'),
    ('coala-first-ink-pickup', 'heap');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-pottery-inspection-stop', '도자기 운송의 검수 경유',
    '출발지에서 도자기를 싣고 종료 지점까지 갑니다. 반드시 지정된 검수 지점을 방문해야 합니다. 같은 지점을 여러 번 지날 수 있으며 검수에는 시간이 들지 않습니다.

## 입력

첫 줄에 N,M,S,P,T, 다음 M줄에 방향 도로의 출발, 도착, 시간 W가 주어집니다. 1≤N≤1,000, 0≤M≤2,000, 번호는 1~N, 0≤W≤10⁹입니다.

## 출력

검수를 포함하는 최소 시간을 출력하세요. 불가능하면 -1입니다.',
    '{"samples":[{"input":"4 5 1 3 4\n1 4 1\n1 2 3\n2 3 4\n3 4 2\n1 3 13\n","output":"9\n"}]}',
    '{"tests":[{"input":"1 0 1 1 1\n","output":"0\n"},{"input":"3 1 1 2 3\n1 2 5\n","output":"-1\n"},{"input":"3 3 1 3 1\n1 2 0\n2 3 4\n3 1 8\n","output":"12\n"}]}',
    TRUE, 0, 'shortest-path', 3,
    '필수 경유지를 기준으로 거리를 합성',
    'P를 처음 지나는 지점에서 경로를 두 조각으로 나눌 수 있습니다.',
    'S에서 P와 P에서 T까지 다익스트라 거리의 합을 구합니다. 한쪽이라도 갈 수 없으면 불가능합니다. O(N+M log(M+1)).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-pottery-inspection-stop', 'dijkstra'),
    ('coala-pottery-inspection-stop', 'graph');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-lighthouse-relays', '등대 순회전의 최소 중계',
    '등대 사이 중계 비용을 최소화합니다. 비용이 같은 경로 중에서는 중계에 사용한 방향 연결 수가 가장 적은 것을 고릅니다.

## 입력

첫 줄에 N,M,S,T, 이어 M줄에 출발·도착 번호와 비용이 주어집니다. 1≤N≤1,000, 0≤M≤2,000, 번호는 1~N, 0≤비용≤10⁹입니다.

## 출력

최소 비용과 그때의 최소 연결 수를 출력하세요. 불가능하면 -1 0입니다.',
    '{"samples":[{"input":"4 4 1 4\n1 2 0\n2 4 5\n1 4 5\n2 1 0\n","output":"5 1\n"}]}',
    '{"tests":[{"input":"1 0 1 1\n","output":"0 0\n"},{"input":"2 1 1 2\n2 1 5\n","output":"-1 0\n"},{"input":"3 3 1 3\n1 3 9\n1 2 0\n2 3 0\n","output":"0 2\n"}]}',
    TRUE, 0, 'shortest-path', 4,
    '비용과 간선 수의 우선순위 쌍',
    '힙과 거리 배열 모두에서 같은 사전식 기준을 사용하세요.',
    '거리 대신 (비용, 연결 수)를 비교합니다. 한 연결을 늘리면 연결 수가 1 늘어나고 비용도 줄지 않으므로 다익스트라 확정 성질이 유지됩니다. O(N+M log(M+1)).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-lighthouse-relays', 'dijkstra'),
    ('coala-lighthouse-relays', 'graph'),
    ('coala-lighthouse-relays', 'heap');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-field-sound-starts', '잔향 기록기의 시차 있는 발신',
    '몇 발신점이 서로 다른 시각에 신호를 보냅니다. 신호는 방향 링크를 지나 각 링크 시간만큼 늦어집니다. 한 기록점이 실제로 신호를 처음 받는 시각을 모두 구하세요.

## 입력

첫 줄에 N,M,K, 다음 M줄에 출발, 도착, 소요 시간, 이어 K줄에 발신점과 첫 발신 시각이 주어집니다. 1≤N≤1,000, 0≤M≤2,000, 1≤K≤N, 발신점은 서로 다릅니다. 시각과 시간은 0~10⁹입니다.

## 출력

1번부터 가장 이른 수신 시각을 출력하세요. 수신 불가는 -1입니다.',
    '{"samples":[{"input":"5 4 2\n1 2 1\n2 3 5\n4 3 2\n3 1 2\n1 6\n4 1\n","output":"5 6 3 1 -1\n"}]}',
    '{"tests":[{"input":"1 0 1\n1 8\n","output":"8\n"},{"input":"3 0 2\n1 0\n2 2\n","output":"0 2 -1\n"},{"input":"3 3 1\n1 2 0\n2 1 0\n2 3 0\n1 9\n","output":"9 9 9\n"}]}',
    TRUE, 0, 'shortest-path', 5,
    '비용이 다른 다중 시작 상태',
    '한 발신점의 첫 발신보다 다른 곳에서 도착한 신호가 더 빠를 수 있습니다.',
    '각 발신점을 자기 발신 시각과 함께 힙에 넣습니다. 이는 새로운 가상 시작점에서 발신 시각을 비용으로 하는 링크를 만든 것과 같습니다. 다익스트라로 O(N+(M+K) log(M+K+1)).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-field-sound-starts', 'dijkstra'),
    ('coala-field-sound-starts', 'graph'),
    ('coala-field-sound-starts', 'heap');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-theater-return-quote', '소극장 후보의 왕복 견적',
    '창고 S에서 공연장을 들렀다가 같은 창고로 돌아옵니다. 공연장 대관료와 방향 길의 이동비를 모두 합쳐 최소인 공연장을 골라야 합니다.

## 입력

첫 줄에 N,M,S, 둘째 줄에 각 장소의 대관료 N개, 이어 M줄에 방향 도로의 양 끝과 비용이 주어집니다. 2≤N≤1,000, 0≤M≤2,000, 번호는 1~N, 비용과 대관료는 0~10⁹입니다.

## 출력

창고를 제외한 공연장 중 최소 비용과 그 번호를 출력하세요. 동률이면 번호가 작은 곳입니다. 왕복 가능한 곳이 없으면 -1 0입니다.',
    '{"samples":[{"input":"4 5 2\n8 0 2 3\n2 1 4\n1 2 4\n2 3 5\n3 2 1\n2 4 0\n","output":"8 3\n"}]}',
    '{"tests":[{"input":"2 0 1\n0 8\n","output":"-1 0\n"},{"input":"2 2 2\n5 0\n1 2 0\n2 1 0\n","output":"5 1\n"},{"input":"3 4 1\n0 1 2\n1 2 1\n2 1 9\n1 3 1\n3 1 1\n","output":"4 3\n"}]}',
    TRUE, 0, 'shortest-path', 7,
    '원점으로 돌아오는 비용을 역방향 그래프에서 구하기',
    '모든 장소에서 창고까지 비용을 찾기 위해 장소마다 탐색할 필요는 없습니다.',
    '간선을 뒤집고 S에서 거리 탐색하면 원래 방향의 왕복 중 귀로가 됩니다. 정방향 비용과 대관료를 더해 비교합니다. O(N+M log(M+1)).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-theater-return-quote', 'dijkstra'),
    ('coala-theater-return-quote', 'graph'),
    ('coala-theater-return-quote', 'heap');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-marsh-guide-boards', '습지 안내판을 세우는 순찰',
    '습지 구간을 지나려면 일부 길에 새 안내판을 한 장 설치해야 합니다. 한 번의 이동에 필요한 새 안내판은 0장 또는 1장입니다. 출구에 이르는 동안 설치하는 안내판 수를 최소화하세요.

## 입력

첫 줄에 N,M,S,T, 다음 M줄에 방향 길의 출발, 도착, 필요한 안내판 수 0 또는 1이 주어집니다. 1≤N≤2,000, 0≤M≤3,000, 번호는 1~N입니다.

## 출력

최소 설치 수를 출력하세요. 도착할 수 없으면 -1입니다.',
    '{"samples":[{"input":"5 5 1 5\n1 5 1\n1 2 0\n2 3 0\n3 4 0\n4 5 0\n","output":"0\n"}]}',
    '{"tests":[{"input":"1 0 1 1\n","output":"0\n"},{"input":"2 1 1 2\n2 1 1\n","output":"-1\n"},{"input":"4 4 1 4\n1 2 0\n2 3 1\n3 4 1\n1 3 1\n","output":"2\n"}]}',
    TRUE, 0, 'shortest-path', 8,
    '이동 횟수와 유료 이동 수 분리',
    '이동 횟수가 늘더라도 표지 없는 연결만 타면 비용은 그대로입니다.',
    '다음 비용이 줄어들면 0인 연결은 덱 앞, 1인 연결은 덱 뒤에 넣습니다. 이 거리에서 최신인 항목만 처리합니다. O(N+M).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-marsh-guide-boards', 'zero-one-bfs'),
    ('coala-marsh-guide-boards', 'deque'),
    ('coala-marsh-guide-boards', 'graph');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-clockwork-footbridges', '정각에 열리는 공중 연결로',
    '연결로마다 출입문이 주기 P의 배수 시각에만 열립니다. 해당 시각에 출발하면 1분 후 반대편에 닿습니다. 각 지점에서 원하는 만큼 기다릴 수 있습니다.

## 입력

첫 줄에 N,M,S,T, 다음 M줄에 연결로의 방향 양 끝과 주기 P가 주어집니다. 1≤N≤1,000, 0≤M≤2,000, 1≤P≤10⁹이며 번호는 1~N입니다. S에는 시각 0에 있습니다.

## 출력

T에 닿는 가장 빠른 시각을 출력하세요. 불가능하면 -1입니다.',
    '{"samples":[{"input":"5 5 1 5\n1 2 10\n2 5 6\n1 3 20\n3 4 2\n4 5 1\n","output":"4\n"}]}',
    '{"tests":[{"input":"1 0 1 1\n","output":"0\n"},{"input":"3 1 1 3\n1 2 2\n","output":"-1\n"},{"input":"3 2 1 3\n1 2 3\n2 3 1000000000\n","output":"1000000001\n"}]}',
    TRUE, 0, 'shortest-path', 9,
    '도착 시각에 따라 달라지는 간선 비용',
    '시각이 이미 P의 배수면 기다릴 시간은 0입니다.',
    '정점까지의 최초 도착 시각으로 가장 빠른 탑승을 계산합니다. 더 일찍 도착한 사람은 기다려 늦은 사람의 모든 선택을 흉내 낼 수 있으므로 다익스트라를 적용할 수 있습니다. O(N+M log(M+1)).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-clockwork-footbridges', 'dijkstra'),
    ('coala-clockwork-footbridges', 'graph');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-old-city-towpath', '구시가 운하의 운송 방식 전환',
    '각 운하 연결은 두 가지 방식 중 하나를 사용합니다. 직전과 다른 방식의 간선을 지나기 시작하면 변환 시간 P가 더 걸립니다. 첫 연결은 변환 시간이 없습니다.

## 입력

첫 줄에 N,M,S,T,P, 이후 M줄에 출발, 도착, 기본 시간, 방식 0 또는 1이 주어집니다. 1≤N≤1,000, 0≤M≤2,000, 0≤시간,P≤10⁹이고 번호는 1~N입니다.

## 출력

가능한 최소 시간을 출력하세요. 불가능하면 -1입니다.',
    '{"samples":[{"input":"4 5 1 4 7\n1 2 1 0\n2 4 1 1\n1 3 5 1\n3 4 1 1\n1 4 12 0\n","output":"6\n"}]}',
    '{"tests":[{"input":"1 0 1 1 0\n","output":"0\n"},{"input":"2 1 2 1 1\n1 2 5 0\n","output":"-1\n"},{"input":"3 3 1 3 100\n1 2 1 0\n1 2 9 1\n2 3 1 1\n","output":"10\n"}]}',
    TRUE, 0, 'shortest-path', 10,
    '운송 방식 전환 비용을 상태에 포함',
    '같은 부두에서 다른 방식으로 도착한 비용을 섞으면 안 됩니다.',
    '정점을 직전 방식으로 나눠서 다익스트라를 합니다. 최초 상태에는 아직 방식이 없다는 표시를 둡니다. O(N+M log(M+1)).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-old-city-towpath', 'dijkstra'),
    ('coala-old-city-towpath', 'graph'),
    ('coala-old-city-towpath', 'heap'),
    ('coala-old-city-towpath', 'state-space-search');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-nonadjacent-fare-passes', '연속 사용 금지 운행 쿠폰',
    '쿠폰은 방향 노선 한 번의 요금을 절반으로 내림합니다. K장까지 쓸 수 있지만 연달아 지나는 두 노선에는 쓸 수 없습니다. 노선을 여러 번 지나도 됩니다.

## 입력

첫 줄에 N,M,S,T,K, 다음 M줄에 방향 노선의 양 끝과 요금이 주어집니다. 1≤N≤600, 0≤M≤1,500, 0≤K≤8, 0≤요금≤10⁹입니다.

## 출력

최소 요금을 출력하세요. 도착 불가면 -1입니다.',
    '{"samples":[{"input":"4 4 1 4 2\n1 2 8\n2 3 8\n3 4 10\n1 4 40\n","output":"17\n"}]}',
    '{"tests":[{"input":"1 0 1 1 0\n","output":"0\n"},{"input":"3 2 1 3 2\n1 2 9\n2 3 9\n","output":"13\n"},{"input":"3 3 1 3 2\n1 2 11\n2 2 0\n2 3 11\n","output":"10\n"}]}',
    TRUE, 0, 'shortest-path', 12,
    '제한 횟수와 직전 할인 여부의 조합',
    '쿠폰을 같은 수만큼 써도 직전 간선이 할인이면 다음 선택이 다릅니다.',
    '정점, 이미 쓴 쿠폰 수, 바로 전에 할인했는지를 거리 배열로 관리합니다. 일반 간선은 직전 표시를 지우고, 할인 간선은 이전 표시가 없을 때만 엽니다. 확장 간선은 모두 음이 아니므로 다익스트라가 됩니다.'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-nonadjacent-fare-passes', 'dijkstra'),
    ('coala-nonadjacent-fare-passes', 'graph'),
    ('coala-nonadjacent-fare-passes', 'state-space-search');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-repair-credit-circuit', '수리 부품 교환소의 적립 순환',
    '교환 경로의 이동 비용은 적립으로 음수가 될 수 있습니다. 반복 이동이 허용됩니다. 목적지까지 가는 비용을 얼마든지 낮출 수 있는 경우와 도착할 수 없는 경우를 구분하세요.

## 입력

첫 줄에 N,M,S,T, 다음 M줄에 방향 링크의 양 끝과 부호 있는 비용이 주어집니다. 1≤N≤400, 0≤M≤1,500, |비용|≤10⁸이고 번호는 1~N입니다.

## 출력

비용을 무한히 낮출 수 있으면 LOOP, 도착 불가면 NONE, 그 외에는 최소 비용 정수를 출력하세요.',
    '{"samples":[{"input":"5 5 1 5\n1 2 0\n2 3 0\n3 2 -1\n1 4 3\n4 5 5\n","output":"8\n"}]}',
    '{"tests":[{"input":"1 0 1 1\n","output":"0\n"},{"input":"2 0 1 2\n","output":"NONE\n"},{"input":"4 4 1 4\n1 2 0\n2 3 -1\n3 2 0\n3 4 10\n","output":"LOOP\n"}]}',
    TRUE, 0, 'shortest-path', 13,
    '목적지에 영향을 주는 음의 순환만 구분',
    'S에서 닿아도 T로 갈 수 없는 순환은 답에 영향을 주지 않습니다.',
    '벨만 포드로 N−1라운드를 실행합니다. 이후 여전히 개선되는 연결의 도착점들을 큐에 넣어 방향 도달성을 확인합니다. T가 그 안에 있으면 LOOP입니다. O(NM).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-repair-credit-circuit', 'bellman-ford'),
    ('coala-repair-credit-circuit', 'bfs'),
    ('coala-repair-credit-circuit', 'graph');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-museum-humidity-limit', '박물관 이송의 습도 상한',
    '보관 상자를 옮길 때 지나간 통로 중 가장 습한 통로를 기준으로 포장 등급을 정합니다. 서로 다른 출발지와 도착지에서 필요한 포장 등급의 최솟값을 각각 구하세요.

## 입력

첫 줄에 N,M,Q, 이어 M줄에 방향 통로의 양 끝과 습도 H, 그다음 Q줄에 출발·도착이 주어집니다. 1≤N≤90, 0≤M≤2,000, 1≤Q≤800, 0≤H≤10⁹입니다.

## 출력

각 질의의 최소 최대 습도를 출력하세요. 같은 위치는 0, 갈 수 없으면 -1입니다.',
    '{"samples":[{"input":"4 4 3\n1 4 9\n1 2 2\n2 3 5\n3 4 3\n1 4\n4 1\n3 3\n","output":"5 -1 0\n"}]}',
    '{"tests":[{"input":"1 0 1\n1 1\n","output":"0\n"},{"input":"2 2 2\n1 2 5\n1 2 3\n1 2\n2 1\n","output":"3 -1\n"},{"input":"3 3 1\n1 2 9\n2 3 1\n1 3 8\n1 3\n","output":"8\n"}]}',
    TRUE, 0, 'shortest-path', 14,
    '합 대신 최댓값을 최소화하는 모든 쌍 경로',
    '두 경로를 이어 붙일 때 필요한 포장 등급은 두 등급의 최대입니다.',
    '플로이드 워셜에서 덧셈을 max로 바꿉니다. 중간 정점마다 이전 등급과 경유 경로의 두 등급 중 큰 값을 비교합니다. O(N³+M+Q).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-museum-humidity-limit', 'floyd-warshall'),
    ('coala-museum-humidity-limit', 'graph'),
    ('coala-museum-humidity-limit', 'matrix');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-storm-sample-dispatch', '폭풍 전 시료 운송',
    '시료를 제한 시간 안에 운송합니다. 각 방향 통로의 소요 시간과 비용은 별개입니다. 제한 안에서 비용이 가장 적은 계획을 고르고, 최소 비용이 같다면 더 빨리 도착하는 것을 고릅니다.

## 입력

첫 줄에 N,M,S,T,L, 이어 M줄에 방향 통로의 양 끝, 소요 시간, 비용을 줍니다. 1≤N≤350, 0≤M≤1,500, 0≤L≤300, 1≤시간≤300, 0≤비용≤10⁹입니다.

## 출력

최소 비용과 도착 시각을 출력하세요. 불가능하면 -1 -1입니다.',
    '{"samples":[{"input":"4 5 1 4 6\n1 4 3 15\n1 2 4 0\n2 4 3 0\n1 3 2 7\n3 4 2 7\n","output":"14 4\n"}]}',
    '{"tests":[{"input":"1 0 1 1 0\n","output":"0 0\n"},{"input":"2 1 1 2 3\n1 2 5 8\n","output":"-1 -1\n"},{"input":"3 3 1 3 8\n1 3 8 5\n1 2 2 2\n2 3 2 3\n","output":"5 4\n"}]}',
    TRUE, 0, 'shortest-path', 15,
    '시간 자원 위에서 비용 경로를 최적화',
    '같은 장소에서는 비용이 낮은 대신 시간이 늦은 경로가 더 좋다고 단정할 수 없습니다.',
    '시간을 하나의 차원으로 두고 정확히 t에 u에 도착한 최소 비용을 관리합니다. 연결 시간은 양수이므로 t를 증가시키며 갱신합니다. 최종 후보를 비용과 시간 순으로 비교합니다. O((N+M)(L+1)).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-storm-sample-dispatch', 'dynamic-programming'),
    ('coala-storm-sample-dispatch', 'graph'),
    ('coala-storm-sample-dispatch', 'state-space-search');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-radish-row-cost', '두 포기를 함께 솎는 이랑',
    '이랑을 왼쪽부터 비웁니다. 마지막 위치 i의 한 포기만 솎으면 기록된 비용 Aᵢ, 마지막 두 포기를 함께 솎으면 오른쪽 포기 비용의 두 배가 듭니다.

## 입력

첫 줄에 N, 둘째 줄에 비용 N개가 주어집니다. 1≤N≤6,000, 0≤비용≤10⁹입니다. 첫 포기는 반드시 혼자 솎거나 두 번째와 함께 솎습니다.

## 출력

모든 포기를 솎는 최소 비용을 출력하세요.',
    '{"samples":[{"input":"5\n7 2 8 1 4\n","output":"10\n"}]}',
    '{"tests":[{"input":"1\n8\n","output":"8\n"},{"input":"2\n9 1\n","output":"2\n"},{"input":"4\n0 0 0 0\n","output":"0\n"}]}',
    TRUE, 0, 'dynamic-programming', 2,
    '한 칸 또는 두 칸을 덮는 최소 비용',
    '마지막 작업의 크기만 결정하면 앞의 상태를 재사용할 수 있습니다.',
    'i번째까지의 최소 비용은 D[i−1]+Aᵢ와 i≥2일 때 D[i−2]+2Aᵢ 중 작습니다. D[0]=0입니다. O(N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-radish-row-cost', 'dynamic-programming'),
    ('coala-radish-row-cost', 'array');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-foam-stack-route', '폼 블록의 착지 순서',
    '0번 발판에서 시작해 매번 번호가 1 또는 3 증가한 발판으로 움직입니다. 닫힌 발판에는 착지할 수 없고 건너뛰는 것은 가능합니다.

## 입력

첫 줄에 목표 번호 N과 P, 둘째 줄에 발판 1~N의 열림 여부가 0 또는 1로 주어집니다. 1≤N≤12,000, 2≤P≤10⁹입니다.

## 출력

N에 도착하는 순서 수를 P로 나눈 나머지를 출력하세요.',
    '{"samples":[{"input":"6 100\n1 0 1 1 0 1\n","output":"1\n"}]}',
    '{"tests":[{"input":"1 2\n0\n","output":"0\n"},{"input":"1 2\n1\n","output":"1\n"},{"input":"6 2\n1 1 1 1 1 1\n","output":"0\n"}]}',
    TRUE, 0, 'dynamic-programming', 3,
    '금지 위치가 있는 점화식과 나머지',
    '닫힌 발판에서 끝나는 경로 수는 항상 0입니다.',
    '열린 i에는 i−1, i−3에서 도착합니다. 두 수를 더해 P로 줄입니다. 0의 경로 수는 1, 음수 위치는 0입니다. 시간 O(N), 세 칸으로 공간 O(1).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-foam-stack-route', 'dynamic-programming'),
    ('coala-foam-stack-route', 'array');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-painted-sign-sequence', '삼색 표지판의 연속 게시',
    '하루에 색 하나의 표지판을 겁니다. 앞날과 같은 색을 걸 수 없으며 색마다 날짜별 효과 점수가 다릅니다.

## 입력

첫 줄에 날짜 수 N, 다음 N줄에 세 색의 점수가 같은 순서로 주어집니다. 1≤N≤1,000, |점수|≤10⁹입니다.

## 출력

매일 게시했을 때 최대 합계 점수를 출력하세요.',
    '{"samples":[{"input":"3\n3 9 2\n10 9 1\n9 3 2\n","output":"22\n"}]}',
    '{"tests":[{"input":"1\n-7 -8 -1\n","output":"-1\n"},{"input":"2\n1 2 100\n1 2 100\n","output":"102\n"},{"input":"4\n0 0 0\n0 0 0\n0 0 0\n0 0 0\n","output":"0\n"}]}',
    TRUE, 0, 'dynamic-programming', 4,
    '마지막 선택에 따라 다음 후보 비교',
    '전날 고른 색을 알아야 오늘의 후보를 정할 수 있습니다.',
    '오늘 색 c로 끝나는 최적값은 오늘 효과와 전날 다른 두 색 상태의 최대를 더한 값입니다. 전날 상태를 덮어쓰기 전에 오늘의 세 상태를 모두 구합니다. O(N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-painted-sign-sequence', 'dynamic-programming');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-tiles-under-repair', '밑판 한 장을 고치는 전시 통로',
    '전시장 왼쪽 위에서 오른쪽 아래로 오른쪽 또는 아래로만 이동합니다. 깨진 판을 하루에 한 장만 고칠 수 있고 경로에서 깨진 칸에 들어갈 때 이 수리를 사용합니다.

## 입력

첫 줄에 H,W,P, 다음 H줄에 0(정상) 또는 1(깨짐)으로 된 W개의 정수가 주어집니다. 1≤H,W≤80, 2≤P≤10⁹이며 시작 칸과 도착 칸은 정상입니다.

## 출력

수리를 사용하지 않은 경로 수와 정확히 한 번 사용한 경로 수를 각각 P로 나눈 나머지를 출력하세요.',
    '{"samples":[{"input":"3 3 100\n0 0 0\n0 1 0\n0 0 0\n","output":"2 4\n"}]}',
    '{"tests":[{"input":"1 1 7\n0\n","output":"1 0\n"},{"input":"1 4 20\n0 1 1 0\n","output":"0 0\n"},{"input":"2 2 2\n0 0\n0 0\n","output":"0 0\n"}]}',
    TRUE, 0, 'dynamic-programming', 5,
    '장애물 사용 이전과 이후 상태 분리',
    '깨진 칸을 지나면 수리를 안 쓴 경로가 한 번 쓴 경로로 바뀝니다.',
    '위와 왼쪽에서 두 종류의 경로 수를 받아옵니다. 정상 칸에서는 상태를 유지하고, 깨진 칸에서는 미사용 상태만 사용 상태로 옮깁니다. O(HW).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-tiles-under-repair', 'dynamic-programming'),
    ('coala-tiles-under-repair', 'matrix');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-print-ink-bottles', '잉크 진열의 남는 선반 폭',
    '잉크 상자 규격마다 선반 폭과 효과 점수가 정해져 있습니다. 원하는 만큼 같은 규격을 놓을 수 있습니다. 효과 합을 최대화하되 동률이면 차지하는 폭이 가장 작은 배치를 고릅니다.

## 입력

첫 줄에 규격 수 N과 총 폭 L, 다음 N줄에 폭과 점수가 주어집니다. 1≤N≤100, 0≤L≤2,000, 1≤폭≤2,000, 0≤점수≤10⁸입니다.

## 출력

최대 효과와 그때의 최소 사용 폭을 출력하세요.',
    '{"samples":[{"input":"3 8\n5 11\n2 5\n3 7\n","output":"20 8\n"}]}',
    '{"tests":[{"input":"1 0\n2 10\n","output":"0 0\n"},{"input":"2 6\n3 4\n2 4\n","output":"12 6\n"},{"input":"3 5\n1 0\n2 0\n3 0\n","output":"0 0\n"}]}',
    TRUE, 0, 'dynamic-programming', 7,
    '반복 가능한 선택과 최소 자원 동률',
    '같은 종류를 이미 고른 상태에서 한 번 더 선택할 수 있어야 합니다.',
    '정확한 사용 폭별 최댓값을 저장합니다. 규격마다 폭 인덱스를 오름차순으로 갱신하면 현재 규격을 반복 사용합니다. 최고 값이 처음 나오는 폭을 반환합니다. O(NL).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-print-ink-bottles', 'knapsack'),
    ('coala-print-ink-bottles', 'dynamic-programming');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-booth-panel-options', '부스마다 고르는 전시 패널',
    '부스마다 패널을 달지 않거나, 보급형, 확장형 중 하나를 고릅니다. 확장형은 보급형보다 비용 1을 더 내며 대신 추가 효과를 얻습니다.

## 입력

첫 줄에 부스 수 N과 예산 B, 다음 N줄에 보급형 비용, 보급형 효과, 확장 추가 효과가 주어집니다. 1≤N≤120, 0≤B≤2,000, 1≤비용≤2,001, 각 효과의 절댓값≤10⁹입니다.

## 출력

전체 비용을 넘기지 않는 최대 효과 합을 출력하세요.',
    '{"samples":[{"input":"3 5\n2 4 8\n2 5 -7\n1 3 1\n","output":"17\n"}]}',
    '{"tests":[{"input":"1 0\n1 100 100\n","output":"0\n"},{"input":"2 3\n1 -1 -1\n2 -2 -2\n","output":"0\n"},{"input":"2 2\n1 0 4\n1 5 0\n","output":"5\n"}]}',
    TRUE, 0, 'dynamic-programming', 8,
    '그룹 안에서 하나만 선택하는 예산 DP',
    '한 부스의 두 후보를 각각 그 부스를 아직 고르지 않은 표에서 계산하세요.',
    '이전 부스까지만 사용한 표를 읽으며 지나치기, 보급형, 확장형을 비교합니다. 같은 표를 읽고 쓰면 중복 선택을 허용할 수 있어 새 표에 기록합니다. O(NB).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-booth-panel-options', 'knapsack'),
    ('coala-booth-panel-options', 'dynamic-programming');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-etched-caption-compromise', '두 판의 재조합 자막',
    '두 판의 글자 일부를 지워 같은 자막을 만듭니다. 남기는 글자의 순서는 바꿀 수 없습니다. A의 점수는 1, B는 2처럼 Z까지 증가합니다.

## 입력

두 줄에 영문 대문자 자막 하나씩 주어집니다. 각 길이는 1~500입니다.

## 출력

두 판에서 공통으로 남길 자막의 최대 점수를 출력하세요.',
    '{"samples":[{"input":"ZABC\nABCZ\n","output":"26\n"}]}',
    '{"tests":[{"input":"A\nZ\n","output":"0\n"},{"input":"AAAA\nAA\n","output":"2\n"},{"input":"AZZA\nZAZA\n","output":"53\n"}]}',
    TRUE, 0, 'dynamic-programming', 9,
    '문자마다 다른 점수의 공통 부분 수열',
    '가장 긴 자막보다 무거운 글자를 남긴 더 짧은 자막이 유리할 수 있습니다.',
    '접두어 두 길이의 최적값에서 한쪽 끝을 지우거나 같은 글자를 맞춰 남기는 경우를 비교합니다. 맞춘 경우 대각 상태에 글자 점수를 더합니다. O(NM).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-etched-caption-compromise', 'dynamic-programming'),
    ('coala-etched-caption-compromise', 'string-parsing');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-sound-cut-cost', '여러 컷으로 분리하는 녹음지',
    '길게 이어진 녹음지를 한 컷씩 잘라 전부 분리합니다. 길이 k인 조각의 값 x와 y가 접한 곳을 자르면 k+|x−y|가 듭니다. 두 조각으로 나뉜 뒤에는 각자 따로 자릅니다.

## 입력

첫 줄에 N, 둘째 줄에 현재 녹음값 N개가 순서대로 주어집니다. 1≤N≤100, |값|≤10⁹입니다.

## 출력

전부 한 장씩 자르는 최소 비용을 출력하세요.',
    '{"samples":[{"input":"3\n3 1 4\n","output":"10\n"}]}',
    '{"tests":[{"input":"1\n0\n","output":"0\n"},{"input":"2\n-1000000000 1000000000\n","output":"2000000002\n"},{"input":"4\n7 7 7 7\n","output":"8\n"}]}',
    TRUE, 0, 'dynamic-programming', 10,
    '쪼개지는 구간 길이에 따른 재귀 비용',
    '어떤 경계를 처음 자르는지가 남은 두 길이를 결정합니다.',
    '길이 1의 비용은 0입니다. 구간마다 첫 절단점 후보를 모두 확인하고 왼쪽·오른쪽 최소값에 이번 비용을 더합니다. 길이가 짧은 것부터 채우면 O(N³)입니다.'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-sound-cut-cost', 'interval-dp'),
    ('coala-sound-cut-cost', 'dynamic-programming');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-vineyard-signal-poles', '포도밭 지지대의 간섭 피하기',
    '지지대마다 송신기를 달지 않거나, 채널 A 또는 B의 송신기를 답니다. 같은 채널의 송신기를 직접 연결된 두 곳에 달면 서로 방해합니다. 어느 채널을 달았는지에 따라 각 지지대의 효과가 달라집니다.

## 입력

첫 줄에 N과 연결 수 N−1, 둘째 줄에 A의 효과 N개, 셋째 줄에 B의 효과 N개, 이어 N−1줄에 연결 양 끝 번호가 주어집니다. 1≤N≤1,500, |효과|≤10⁹, 번호는 1~N입니다.

## 출력

설치 효과 합의 최댓값을 출력하세요. 아무 데도 달지 않을 수 있습니다.',
    '{"samples":[{"input":"5 4\n5 9 1 3 4\n4 2 3 8 6\n1 2\n1 3\n2 4\n2 5\n","output":"28\n"}]}',
    '{"tests":[{"input":"1 0\n-3\n-5\n","output":"0\n"},{"input":"2 1\n9 9\n6 1\n1 2\n","output":"15\n"},{"input":"4 3\n1 5 3 9\n4 0 9 7\n1 2\n2 3\n3 4\n","output":"27\n"}]}',
    TRUE, 0, 'dynamic-programming', 12,
    '자식 부분 트리의 호환 상태 합산',
    '부모가 쓰는 채널을 알면 자식의 세 가지 선택 중 허용 대안이 정해집니다.',
    '미설치, A, B를 상태로 둡니다. 자식마다 같은 채널을 제외한 나머지의 최댓값을 해당 부모 상태에 합산합니다. 루트의 세 상태 중 큰 값이 답입니다. O(N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-vineyard-signal-poles', 'tree-dp'),
    ('coala-vineyard-signal-poles', 'dynamic-programming'),
    ('coala-vineyard-signal-poles', 'tree');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-closing-display-removal', '철거 순서가 바꾸는 진열 점수',
    '진열장은 양쪽 끝의 표본만 빼낼 수 있습니다. t번째 제거는 표본 점수에 t를 곱해 장부에 더합니다. 바로 전과 다른 쪽을 택하면 손잡이를 옮기는 비용 C를 뺍니다. 첫 선택에는 비용이 없고, 표본이 하나만 남으면 어느 쪽으로도 꺼낼 수 있습니다.

## 입력

첫 줄에 N,C, 둘째 줄에 왼쪽부터 점수 N개를 줍니다. 1≤N≤450, 0≤C≤10⁹, |점수|≤10⁹입니다.

## 출력

가능한 최대 장부 점수를 출력하세요.',
    '{"samples":[{"input":"4 4\n5 1 9 2\n","output":"47\n"}]}',
    '{"tests":[{"input":"1 9\n-9\n","output":"-9\n"},{"input":"2 1\n3 3\n","output":"9\n"},{"input":"4 5\n-3 -2 -9 -8\n","output":"-44\n"}]}',
    TRUE, 0, 'dynamic-programming', 13,
    '남은 구간에서 현재 작업 차례 추론',
    '남은 길이에서 작업 차례를 구하고 직전의 손잡이 위치를 따로 기억하세요.',
    '남은 양 끝과 직전 방향을 상태로 합니다. 양쪽을 선택할 때 필요한 전환 비용을 빼고, N−길이+1번째 점수를 더합니다. 첫 단계의 이전 방향은 자유롭게 정해도 됩니다. O(N²).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-closing-display-removal', 'interval-dp'),
    ('coala-closing-display-removal', 'dynamic-programming');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-listening-room-mic-slots', '청음실 채널 교정 순서',
    '청음 장비를 교정 슬롯에 하나씩 배치합니다. 장비와 슬롯의 조합마다 품질 점수가 있으며, 장비 번호와 슬롯 번호가 같으면 교차 시험을 하지 못해 K점이 감점됩니다.

## 입력

첫 줄에 N,K, 다음 N줄에 장비별 슬롯 1~N의 품질 점수가 주어집니다. 1≤N≤14, 0≤K≤10⁹, |품질|≤10⁹입니다.

## 출력

모든 슬롯을 채웠을 때 최대 점수를 출력하세요.',
    '{"samples":[{"input":"3 5\n8 2 3\n5 9 2\n5 4 6\n","output":"12\n"}]}',
    '{"tests":[{"input":"1 6\n4\n","output":"-2\n"},{"input":"2 10\n3 9\n8 2\n","output":"17\n"},{"input":"3 9\n-7 -7 -7\n-7 -7 -7\n-7 -7 -7\n","output":"-21\n"}]}',
    TRUE, 0, 'dynamic-programming', 14,
    '배치 위치와 선택 집합을 연결',
    '지금까지 배치한 장비 집합을 알면 다음 슬롯 번호가 정해집니다.',
    '마스크의 비트 수가 현재까지 채운 슬롯 수입니다. 마스크에서 장비 하나를 마지막 슬롯에 둔 상태를 모두 비교합니다. O(N·2ᴺ).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-listening-room-mic-slots', 'bitmask-dp'),
    ('coala-listening-room-mic-slots', 'dynamic-programming'),
    ('coala-listening-room-mic-slots', 'bitmask');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-battery-freight-zones', '전지 운반조의 충격 제곱 비용',
    '운반할 전지가 한 줄에 놓입니다. 입력 순서를 유지해 정확히 K개 조에 연속 구간으로 나눠 줍니다. 한 조의 위험값은 받은 무게 합의 제곱입니다. 모든 조에 전지가 하나 이상 필요합니다.

## 입력

첫 줄에 N,K, 둘째 줄에 무게 N개가 주어집니다. 1≤K≤min(N,35), N≤250, 0≤무게≤10⁵입니다.

## 출력

위험값 합의 최솟값을 출력하세요.',
    '{"samples":[{"input":"5 2\n2 1 3 2 0\n","output":"34\n"}]}',
    '{"tests":[{"input":"1 1\n5\n","output":"25\n"},{"input":"3 3\n0 7 0\n","output":"49\n"},{"input":"4 1\n0 0 0 0\n","output":"0\n"},{"input":"240 30\n'
        || REPEAT('2 1 ', 119)
        || '2 1\n","output":"4320\n"}]}',
    TRUE, 0, 'dynamic-programming', 15,
    '정확한 분할 수와 경계에 종속된 비용',
    '마지막 조의 시작 위치를 하나 정하면 앞부분의 최적 분할을 재사용할 수 있습니다.',
    '앞 r개를 j조로 나눈 최소 비용을 관리합니다. 이전 경계 l을 모두 시험하고, 마지막 [l+1,r]의 제곱 비용은 누적합으로 구합니다. O(KN²), 이전 행만 두면 O(N) 공간입니다.'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-battery-freight-zones', 'dynamic-programming'),
    ('coala-battery-freight-zones', 'prefix-sum');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-branching-dens', '굴 입구의 나뉘는 갈래',
    '굴 구조가 나무 형태입니다. 한 굴방에서 직접 갈라지는 방이 하나도 없으면 끝방으로 부릅니다. 갈라짐이 가장 많은 방의 직접 갈래 수가 궁금합니다.

## 입력

첫 줄에 N, 이후 2번부터 N번까지 각 방의 부모 번호 N−1개가 공백으로 주어집니다. N=1이면 부모 번호가 없습니다. 1≤N≤3,000이며 루트는 1입니다.

## 출력

끝방 수와 한 방의 최대 직접 갈래 수를 출력하세요.',
    '{"samples":[{"input":"6\n1 1 2 2 4\n","output":"3 2\n"}]}',
    '{"tests":[{"input":"1\n","output":"1 0\n"},{"input":"3\n1 2\n","output":"1 1\n"},{"input":"5\n1 1 1 1\n","output":"4 4\n"}]}',
    TRUE, 0, 'tree-connectivity', 2,
    '루트 트리에서 자식과 잎 구분',
    '부모 목록에 등장한 횟수가 그 방의 자식 수입니다.',
    '번호별 등장 빈도를 셉니다. 0회인 번호는 잎이고 최댓값은 최대 갈래입니다. O(N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-branching-dens', 'tree'),
    ('coala-branching-dens', 'array');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-grafting-site-sums', '접붙인 가지 아래의 무게',
    '1번 가지가 뿌리입니다. 각 가지에 무게가 있고, 가지 하나를 고르면 거기서 시작하는 아래쪽 전체의 무게를 구합니다. 해당 가지도 포함합니다.

## 입력

첫 줄에 N,Q, 둘째 줄에 가지 무게 N개, 다음 N−1줄에 트리 연결, 마지막에 질의 번호 Q개가 주어집니다. 1≤N,Q≤2,000, |무게|≤10⁹입니다.

## 출력

질의의 부분 트리 무게를 순서대로 출력하세요.',
    '{"samples":[{"input":"5 3\n7 -2 3 4 5\n1 2\n1 3\n2 4\n4 5\n2 1 3\n","output":"7 17 3\n"}]}',
    '{"tests":[{"input":"1 1\n-9\n1\n","output":"-9\n"},{"input":"2 2\n1 7\n2 1\n2 1\n","output":"7 8\n"},{"input":"4 3\n0 1 0 0\n1 2\n1 3\n2 4\n4 2 1\n","output":"0 1 1\n"}]}',
    TRUE, 0, 'tree-connectivity', 3,
    '자식부터 루트까지 부분 트리 합',
    '부모보다 자식의 집계가 먼저 끝나야 합니다.',
    '1에서 탐색해 부모와 방문 순서를 기록하고 역순으로 자기 값을 부모에 더합니다. 한 번 만든 값을 질의마다 읽습니다. O(N+Q).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-grafting-site-sums', 'tree'),
    ('coala-grafting-site-sums', 'tree-dp');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-branching-signage', '새 기점에서 센 짝수 층',
    '안내 트리에서 이번 점검의 출발점을 정합니다. 표지가 있는 정점 중 출발점에서의 깊이가 짝수인 곳을 셉니다. 출발점 깊이는 0입니다.

## 입력

첫 줄에 N과 출발점 S, 둘째 줄에 표지 여부 N개(0 또는 1), 다음 N−1줄에 연결이 주어집니다. 1≤N≤2,500, 번호는 1~N입니다.

## 출력

짝수 층의 표지 수와 표지가 있는 모든 곳 중 가장 먼 깊이를 출력하세요. 표지가 하나도 없으면 둘째 값은 -1입니다.',
    '{"samples":[{"input":"5 4\n1 0 1 1 1\n1 2\n1 3\n2 4\n4 5\n","output":"2 3\n"}]}',
    '{"tests":[{"input":"1 1\n0\n","output":"0 -1\n"},{"input":"2 2\n1 0\n1 2\n","output":"0 1\n"},{"input":"3 2\n1 1 1\n1 2\n2 3\n","output":"1 1\n"}]}',
    TRUE, 0, 'tree-connectivity', 4,
    '루트를 바꾼 깊이와 표시 조건',
    '새 출발점이 이전에 번호 1이라고 가정하지 마세요.',
    'S를 기준으로 트리를 탐색해 깊이를 계산합니다. 표지 여부와 깊이의 짝홀로 집계합니다. O(N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-branching-signage', 'tree'),
    ('coala-branching-signage', 'bfs');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-wall-clamp-tension', '벽면 버팀목의 연결 비용',
    '버팀목 사이 구조가 트리입니다. 두 고정점 사이 유일한 경로에서 연결 장치의 고정 비용 합을 구합니다. 음수 비용도 있을 수 있습니다.

## 입력

첫 줄에 N,Q, 다음 N−1줄에 연결 끝점과 비용, 다음 Q줄에 두 고정점이 주어집니다. 1≤N≤600, 1≤Q≤400, |비용|≤10⁹, 번호는 1~N입니다.

## 출력

각 질의의 비용을 출력하세요.',
    '{"samples":[{"input":"5 3\n1 2 9\n2 3 -2\n1 4 4\n4 5 1\n3 5\n2 3\n2 2\n","output":"12 -2 0\n"}]}',
    '{"tests":[{"input":"1 1\n1 1\n","output":"0\n"},{"input":"2 2\n1 2 -9\n1 1\n1 2\n","output":"0 -9\n"},{"input":"4 2\n1 2 9\n2 3 3\n3 4 2\n2 4\n4 1\n","output":"5 14\n"}]}',
    TRUE, 0, 'tree-connectivity', 5,
    '더 깊은 쪽을 올려 공통 조상 만나기',
    '두 조상 경로를 함께 올려 처음 만난 정점까지만 더하세요.',
    '깊이가 더 깊은 쪽을 부모로 한 칸 올리며 지나는 간선 비용을 더합니다. 깊이가 같아도 정점이 다르면 한쪽을 올립니다. O(N+NQ).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-wall-clamp-tension', 'tree'),
    ('coala-wall-clamp-tension', 'dfs');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-alternating-orchard-light', '과수원의 번갈아 켜는 전구',
    '연결된 전구들은 서로 다른 날에 켜야 합니다. 날은 첫날과 둘째 날만 있고 각 전구는 한 날에 켜집니다. 전구마다 소비량이 다릅니다.

## 입력

첫 줄에 N과 N−1, 둘째 줄에 소비량 N개, 다음 N−1줄에 트리 연결이 주어집니다. 1≤N≤2,000, 0≤소비량≤10⁹입니다.

## 출력

두 날의 소비량 합을 큰 날부터 출력하세요.',
    '{"samples":[{"input":"5 4\n3 2 7 4 5\n1 2\n1 3\n3 4\n4 5\n","output":"14 7\n"}]}',
    '{"tests":[{"input":"1 0\n0\n","output":"0 0\n"},{"input":"2 1\n7 4\n1 2\n","output":"7 4\n"},{"input":"3 2\n7 0 7\n1 2\n2 3\n","output":"14 0\n"}]}',
    TRUE, 0, 'tree-connectivity', 7,
    '트리의 두 교대 집합과 합 비교',
    '연결된 트리에서는 루트의 날을 정하는 순간 다른 모든 날이 결정됩니다.',
    '루트 깊이 짝홀로 그룹을 나눕니다. 루트의 날을 바꾸면 두 총합의 순서만 바뀌므로 큰 합을 먼저 출력합니다. O(N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-alternating-orchard-light', 'tree'),
    ('coala-alternating-orchard-light', 'bfs');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-linked-irrigation-pools', '이어 쓰는 관개 저장조',
    '저장조를 서로 연 다음 해당 연결 구역의 물 양을 조회합니다. 동시에 여러 조가 연결될 수 있으며 기존 연결을 붙여도 물은 늘지 않습니다.

## 입력

첫 줄에 N,Q, 둘째 줄에 초기 수량 N개, 다음 Q줄에 연결할 저장조 두 번호가 주어집니다. 1≤N,Q≤2,500, 0≤수량≤10⁹, 번호는 1~N입니다.

## 출력

매 연결 직후 두 저장조가 속한 전체 연결 구역의 수량 합을 출력하세요.',
    '{"samples":[{"input":"5 4\n4 1 0 7 2\n1 2\n4 5\n2 5\n4 1\n","output":"5 9 14 14\n"}]}',
    '{"tests":[{"input":"1 1\n7\n1 1\n","output":"7\n"},{"input":"3 3\n0 0 0\n1 3\n2 3\n3 2\n","output":"0 0 0\n"},{"input":"3 2\n1000000000 1000000000 1000000000\n1 2\n1 3\n","output":"2000000000 3000000000\n"}]}',
    TRUE, 0, 'tree-connectivity', 8,
    '대표 노드가 바뀌는 집계 유지',
    '합은 루트에만 저장하고, 루트 변경을 병합 결과에서 확인하세요.',
    '유니온 파인드에서 다른 두 루트를 합칠 때만 두 합을 더합니다. 이미 같은 루트면 기존 합을 읽습니다. O((N+Q)α(N)).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-linked-irrigation-pools', 'disjoint-set'),
    ('coala-linked-irrigation-pools', 'array');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-heat-conduit-construction', '열 배관의 두 끝 단열료',
    '모든 건물에 열이 통하도록 후보 배관을 고릅니다. 배관 하나의 비용은 배관의 기본비와 양끝 건물의 단열 설치비의 합입니다. 단열비는 선택된 배관마다 다시 부과됩니다.

## 입력

첫 줄에 N,M, 둘째 줄에 건물별 단열비 N개, 다음 M줄에 두 건물 번호와 기본비가 주어집니다. 1≤N≤1,200, 0≤M≤2,000, 0≤비용≤10⁹입니다.

## 출력

전부 연결하는 최소 비용을 출력하세요. 불가능하면 -1입니다.',
    '{"samples":[{"input":"4 5\n1 8 0 2\n1 2 1\n1 3 2\n2 3 2\n3 4 3\n1 4 1\n","output":"17\n"}]}',
    '{"tests":[{"input":"1 0\n5\n","output":"0\n"},{"input":"2 0\n4 4\n","output":"-1\n"},{"input":"2 2\n10 7\n1 2 5\n1 2 3\n","output":"20\n"}]}',
    TRUE, 0, 'tree-connectivity', 9,
    '간선 선택 전 정점별 비용을 간선 가중치로',
    '단열비는 건물당 한 번이 아니라 간선 양끝마다 듭니다.',
    '각 후보의 실제 가중치를 계산한 뒤 크루스칼로 다른 연결 요소만 이어 줍니다. N−1개 선택 가능 여부를 봅니다. O(N+M log M).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-heat-conduit-construction', 'mst'),
    ('coala-heat-conduit-construction', 'disjoint-set'),
    ('coala-heat-conduit-construction', 'sorting');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-family-frame-ancestors', '계보 액자의 세대 문의',
    '한 액자를 몇 세대 위의 조상 액자로 바꿀지 질의합니다. 0세대 위면 현재 액자이며, 등록된 계보 밖이라면 번호 0입니다.

## 입력

첫 줄에 N,Q, 둘째 줄에 2~N의 부모 N−1개, 이후 Q줄에 액자 번호와 세대 차 K가 주어집니다. 2≤N≤4,000, 1≤Q≤2,000, 루트 1, 0≤K≤10⁹입니다.

## 출력

각 질의의 조상 번호를 출력하세요.',
    '{"samples":[{"input":"6 4\n1 2 2 3 4\n5 2\n6 2\n6 3\n3 0\n","output":"2 2 1 3\n"}]}',
    '{"tests":[{"input":"2 1\n1\n1 9\n","output":"0\n"},{"input":"3 2\n3 1\n2 2\n3 1\n","output":"1 1\n"},{"input":"4 2\n1 1 1\n4 1\n4 9\n","output":"1 0\n"}]}',
    TRUE, 0, 'tree-connectivity', 10,
    '거듭제곱 거리로 여러 조상 질의 처리',
    '2의 거듭제곱만큼 건너가는 조상을 미리 계산하세요.',
    'U[j][i]를 i의 2ʲ번째 조상으로 둡니다. 두 번의 2ʲ−1 이동으로 다음 표를 채웁니다. 질의에서는 K의 비트만 따라갑니다. O((N+Q) log N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-family-frame-ancestors', 'binary-lifting'),
    ('coala-family-frame-ancestors', 'tree');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-ropeway-toll-nodes', '삭도 경로의 정거장 처리량',
    '트리 삭도에서 두 정거장 사이를 이동합니다. 시작과 끝을 포함해 지난 정거장의 검체 처리량을 모두 합합니다.

## 입력

첫 줄에 N,Q, 둘째 줄에 처리량 N개, 다음 N−1줄에 연결, 다음 Q줄에 두 정거장 번호가 주어집니다. 1≤N≤3,000, 1≤Q≤2,000, |처리량|≤10⁹입니다.

## 출력

질의마다 경로의 처리량 합을 출력하세요.',
    '{"samples":[{"input":"5 3\n7 2 9 -2 4\n1 2\n1 3\n2 4\n2 5\n4 3\n4 5\n2 2\n","output":"16 4 2\n"}]}',
    '{"tests":[{"input":"1 1\n-4\n1 1\n","output":"-4\n"},{"input":"2 1\n1000000000 1000000000\n1 2\n1 2\n","output":"2000000000\n"},{"input":"3 2\n1 3 5\n1 2\n2 3\n3 2\n1 3\n","output":"8 9\n"}]}',
    TRUE, 0, 'tree-connectivity', 12,
    '최소 공통 조상과 정점 단위 누적합',
    '두 루트 경로를 더하면 공통 조상까지의 값이 두 번 들어갑니다.',
    '이진 리프팅으로 깊이를 맞추고 가장 낮은 공통 조상 L을 구합니다. 정점 합은 S(a)+S(b)−2S(L)+w(L)입니다. O((N+Q) log N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-ropeway-toll-nodes', 'binary-lifting'),
    ('coala-ropeway-toll-nodes', 'tree'),
    ('coala-ropeway-toll-nodes', 'prefix-sum');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-badge-polarity-relations', '색 배지의 동일·반대 규약',
    '각 배지 뒷면은 두 색 중 하나입니다. 배송 기록 하나가 두 배지의 색이 같은지 반대인지 알려 줍니다. 지금까지의 모든 규약을 지킬 수 없는 일이 처음 생긴 시점을 찾습니다.

## 입력

첫 줄에 N,Q, 다음 Q줄에 번호 u,v와 같은 색 0 또는 다른 색 1이 주어집니다. 1≤N,Q≤3,000, 번호는 1~N입니다.

## 출력

처음 모순인 기록의 1부터 센 번호를 출력하세요. 모순이 없으면 0입니다.',
    '{"samples":[{"input":"4 4\n1 2 1\n2 3 0\n3 4 1\n1 4 1\n","output":"4\n"}]}',
    '{"tests":[{"input":"1 1\n1 1 0\n","output":"0\n"},{"input":"1 1\n1 1 1\n","output":"1\n"},{"input":"4 4\n1 2 1\n1 3 1\n2 3 0\n3 4 0\n","output":"0\n"}]}',
    TRUE, 0, 'tree-connectivity', 13,
    '경로 압축에서 관계 정보까지 유지',
    '루트까지 같은 색인지 다른 색인지를 한 비트로 함께 유지하세요.',
    '노드와 부모의 색 XOR를 저장합니다. 경로 압축 때 두 XOR를 합칩니다. 같은 루트에서 관계가 다르면 모순이고 다른 루트면 입력 관계를 만족하는 XOR로 합칩니다. 거의 O(N+Q).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-badge-polarity-relations', 'disjoint-set'),
    ('coala-badge-polarity-relations', 'bitmask');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-tram-link-retirement', '폐선 순서대로 줄어드는 통근권',
    '전차 선로를 일정 순서로 하나씩 철거합니다. 매 철거 직후 1번 지점과 N번 지점이 연결되어 있다면 같은 통근권에 속한 지점 수를 구합니다.

## 입력

첫 줄에 N,M,Q, 다음 M줄에 각 선로의 양 끝, 마지막 줄에 철거할 서로 다른 선로 번호 Q개가 주어집니다. 1≤N,M≤3,000, 1≤Q≤M이고 번호는 표에 나온 순서대로 1부터입니다.

## 출력

매 철거 직후 끊겼으면 0, 이어져 있으면 연결 그룹 크기를 출력하세요.',
    '{"samples":[{"input":"5 6 3\n1 2\n2 5\n1 3\n3 4\n4 5\n2 3\n6 2 5\n","output":"5 5 0\n"}]}',
    '{"tests":[{"input":"1 1 1\n1 1\n1\n","output":"1\n"},{"input":"2 2 2\n1 2\n1 2\n1 2\n","output":"2 0\n"},{"input":"4 3 2\n1 2\n2 3\n1 4\n2 3\n","output":"3 0\n"}]}',
    TRUE, 0, 'tree-connectivity', 14,
    '삭제 질의를 뒤집어 연결 복구',
    '마지막 상태에서 시간을 거꾸로 돌리면 삭제는 삽입으로 바뀝니다.',
    '처음에는 철거하지 않은 모든 선로를 넣습니다. 철거 목록을 역순으로 보며 답을 읽은 뒤 해당 선로를 다시 연결합니다. 거의 O(N+M+Q).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-tram-link-retirement', 'offline-queries'),
    ('coala-tram-link-retirement', 'disjoint-set');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-weighted-rescue-hub', '임시 피난소의 총 이동 부담',
    '마을 연결이 트리입니다. 후보 마을 하나에 피난소를 놓습니다. 주민마다 자기 마을에서 피난소까지의 간선 거리 합을 이동 부담으로 냅니다.

## 입력

첫 줄에 N과 N−1, 둘째 줄에 주민 수 N개, 다음 N−1줄에 두 마을과 간선 거리 W가 주어집니다. 1≤N≤1,800, 0≤주민 수≤10⁵, 0≤W≤10⁶입니다.

## 출력

총 부담이 최소인 마을 번호와 부담 합을 출력하세요. 동률이면 작은 번호를 택합니다.',
    '{"samples":[{"input":"4 3\n1 2 7 1\n1 2 2\n2 3 4\n3 4 1\n","output":"3 15\n"}]}',
    '{"tests":[{"input":"1 0\n9\n","output":"1 0\n"},{"input":"2 1\n0 0\n1 2 9\n","output":"1 0\n"},{"input":"3 2\n1 0 1\n1 2 4\n2 3 4\n","output":"1 8\n"}]}',
    TRUE, 0, 'tree-connectivity', 15,
    '루트를 한 간선 옮길 때의 전체 변화량',
    '부모에서 자식으로 옮기면 자식 쪽 주민은 가까워지고 나머지는 멀어집니다.',
    '먼저 자식부터 부분 트리 주민 수와 루트의 부담을 구합니다. 이후 부모에서 자식으로 이동할 때 거리 W×(전체 주민−2×자식 쪽 주민)를 더합니다. 두 번의 탐색으로 O(N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-weighted-rescue-hub', 'tree-dp'),
    ('coala-weighted-rescue-hub', 'tree');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-heating-rug-controls', '열선 양탄자의 최대 온기',
    '센서가 양탄자를 연속 범위씩 덥히거나 식힙니다. 처음 점수는 모두 0입니다. 모든 조작이 끝나면 온기 점수가 가장 높은 자리와 위치를 찾습니다.

## 입력

첫 줄에 자리 수 N과 조작 수 M, 다음 M줄에 1≤L≤R≤N과 부호 있는 변화량이 주어집니다. 1≤N≤10,000, 0≤M≤2,000, |변화량|≤10⁹입니다.

## 출력

최대 점수와 그 점수가 처음 나오는 자리 번호를 출력하세요.',
    '{"samples":[{"input":"5 3\n1 3 -2\n2 4 5\n4 5 -6\n","output":"3 2\n"}]}',
    '{"tests":[{"input":"1 0\n","output":"0 1\n"},{"input":"2 1\n1 2 -9\n","output":"-9 1\n"},{"input":"4 1\n2 3 8\n","output":"8 2\n"}]}',
    TRUE, 0, 'range-queries', 2,
    '구간 변화 경계를 모으고 최대 위치 선택',
    'R 다음 위치에 반대 변화를 기록하세요.',
    '차분 배열에서 양 경계만 갱신하고 한 번 누적합니다. 가장 큰 값을 처음 만나는 자리 번호를 기록합니다. O(N+M).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-heating-rug-controls', 'difference-array'),
    ('coala-heating-rug-controls', 'prefix-sum'),
    ('coala-heating-rug-controls', 'array');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-buoy-inspection-ring', '원형 부표의 홀짝 점검',
    '1번부터 N번까지 물길을 따라 원형으로 부표가 있습니다. 보고서 L,R은 L에서 시작해 번호가 증가하는 방향으로 R을 포함할 때까지 본 부표들을 나타냅니다. 방문을 홀수 번 받은 부표를 다시 점검합니다.

## 입력

첫 줄에 N,M, 다음 M줄에 L,R이 주어집니다. 1≤N≤12,000, 0≤M≤2,500, 1≤L,R≤N입니다. 다음 번호는 N에서 1로 돌아갑니다. L=R이면 한 부표만 방문합니다.

## 출력

다시 점검할 부표의 수를 출력하세요.',
    '{"samples":[{"input":"6 3\n5 2\n2 4\n6 6\n","output":"4\n"}]}',
    '{"tests":[{"input":"1 0\n","output":"0\n"},{"input":"1 2\n1 1\n1 1\n","output":"0\n"},{"input":"4 1\n4 3\n","output":"4\n"}]}',
    TRUE, 0, 'range-queries', 3,
    '경계를 넘는 갱신을 둘로 나누기',
    'L>R이면 배열에서 양 끝 두 범위로 나뉩니다.',
    '일반 범위는 시작에 더하고 끝 다음에 뺍니다. 감기는 범위는 [L,N], [1,R]로 나눕니다. 누적 방문 수의 홀짝을 셉니다. O(N+M).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-buoy-inspection-ring', 'difference-array'),
    ('coala-buoy-inspection-ring', 'prefix-sum'),
    ('coala-buoy-inspection-ring', 'array');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-pixel-board-brush', '발광판의 사각 붓질',
    '처음 밝기가 0인 발광판에 사각 붓질을 합니다. 범위 안의 모든 픽셀 밝기가 같은 양만큼 변합니다. 양수 밝기 픽셀만 보이게 됩니다.

## 입력

첫 줄에 H,W,Q, 이후 Q줄에 위 행 a, 왼쪽 열 b, 아래 행 c, 오른쪽 열 d, 변화량 D가 주어집니다. 경계를 포함하고 번호는 1부터입니다. 1≤H,W≤80, 0≤Q≤1,000, |D|≤10⁹입니다.

## 출력

마지막에 보이는 픽셀 수를 출력하세요.',
    '{"samples":[{"input":"3 4 2\n1 1 2 3 4\n2 2 3 4 -4\n","output":"4\n"}]}',
    '{"tests":[{"input":"1 1 0\n","output":"0\n"},{"input":"1 1 2\n1 1 1 1 5\n1 1 1 1 -3\n","output":"1\n"},{"input":"2 2 3\n1 1 2 2 -1\n1 2 2 2 1\n2 2 2 2 1\n","output":"1\n"}]}',
    TRUE, 0, 'range-queries', 4,
    '직사각형 갱신의 네 모서리',
    '한 축에서 켜는 경계와 끄는 경계를 두 축에 적용하세요.',
    '왼쪽 위와 오른쪽 아래 바깥 대각에 D, 나머지 모서리 바깥에 −D를 둡니다. 2차원 누적을 적용하면 각 칸 최종 밝기가 복원됩니다. O(HW+Q).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-pixel-board-brush', 'difference-array'),
    ('coala-pixel-board-brush', 'prefix-sum'),
    ('coala-pixel-board-brush', 'matrix');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-ramp-lane-markers', '실내 경사로의 점진 보정',
    '경사로 센서 점수는 모두 0입니다. 조정 하나가 L부터 R까지 덧셈을 하지만 L에는 A, 다음 칸에는 A+D, 그다음에는 A+2D만큼 더합니다.

## 입력

첫 줄에 N,M, 다음 M줄에 L,R,A,D가 주어집니다. 1≤N≤8,000, 0≤M≤1,300, 1≤L≤R≤N, |A|,|D|≤10⁸입니다.

## 출력

최종 점수 최댓값과 모든 최종 점수 합을 출력하세요.',
    '{"samples":[{"input":"5 2\n1 3 2 1\n2 5 1 -1\n","output":"4 7\n"}]}',
    '{"tests":[{"input":"1 0\n","output":"0 0\n"},{"input":"2 1\n1 2 -2 -3\n","output":"-2 -7\n"},{"input":"3 2\n2 2 9 100\n2 3 -1 8\n","output":"8 15\n"}]}',
    TRUE, 0, 'range-queries', 5,
    '등차 증가 구간을 기울기와 절편으로 나누기',
    '번호 i에서 A+(i−L)D는 일차식입니다.',
    '기울기 D와 절편 A−LD를 독립적으로 구간 갱신합니다. 두 차분 배열을 누적해 위치마다 일차식을 복원합니다. O(N+M).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-ramp-lane-markers', 'difference-array'),
    ('coala-ramp-lane-markers', 'prefix-sum'),
    ('coala-ramp-lane-markers', 'array');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-screen-pixel-contrast', '두 화면 지점의 밝기 차',
    '모니터의 점 밝기는 모두 0에서 시작합니다. 한 범위를 밝게 또는 어둡게 만들 수 있으며, 변화를 반영한 즉시 두 지점의 밝기 차를 질의합니다.

## 입력

첫 줄에 N,Q, 다음 Q줄에 1 L R D(구간에 D 더하기) 또는 2 A B 0(두 지점 차)이 주어집니다. 1≤N≤50,000, 1≤Q≤1,500, |D|≤10⁹입니다. 질의가 하나 이상입니다.

## 출력

A의 밝기에서 B의 밝기를 뺀 값을 질의마다 출력하세요.',
    '{"samples":[{"input":"5 5\n1 2 4 5\n2 2 5 0\n1 1 5 -3\n2 4 1 0\n2 3 2 0\n","output":"5 5 0\n"}]}',
    '{"tests":[{"input":"1 1\n2 1 1 0\n","output":"0\n"},{"input":"3 3\n1 1 2 7\n1 2 3 -2\n2 3 1 0\n","output":"-9\n"},{"input":"4 2\n1 3 4 5\n2 3 4 0\n","output":"0\n"}]}',
    TRUE, 0, 'range-queries', 7,
    '온라인 구간 갱신을 점 조회로 복원',
    '차분 배열이 계속 바뀌므로 갱신한 뒤 누적값을 빠르게 읽어야 합니다.',
    '차분값을 펜윅 트리에 저장합니다. 구간 갱신은 두 점의 변경으로, 각 밝기는 해당 위치까지 누적합 질의로 처리합니다. O(N+Q log N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-screen-pixel-contrast', 'difference-array'),
    ('coala-screen-pixel-contrast', 'fenwick-tree');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-hill-sensor-coverage', '언덕 좌표에 놓인 센서 읽기',
    '언덕은 고도를 따라 숫자 좌표로 표시합니다. 같은 좌표에 여러 센서를 놓을 수 있습니다. 질의 범위 안에서 현재 작동 중인 센서 개수를 구합니다. 한 번 설치된 센서는 사라지지 않습니다.

## 입력

첫 줄에 Q, 다음 Q줄에 1 x d(좌표 x에 d대 설치) 또는 2 L R(범위 질의)이 주어집니다. 1≤Q≤2,000, |좌표|≤10⁹, 1≤d≤10⁹, L≤R입니다. 질의는 하나 이상입니다.

## 출력

각 질의의 센서 수를 출력하세요.',
    '{"samples":[{"input":"5\n2 0 9\n1 7 3\n1 -2 5\n2 -2 6\n2 0 7\n","output":"0 5 3\n"}]}',
    '{"tests":[{"input":"1\n2 -1 1\n","output":"0\n"},{"input":"3\n1 0 7\n2 1 9\n2 0 0\n","output":"0 7\n"},{"input":"4\n1 3 9\n1 3 10\n2 2 3\n2 4 5\n","output":"19 0\n"}]}',
    TRUE, 0, 'range-queries', 8,
    '희소 좌표의 삽입과 범위 빈도',
    '설치 좌표만 정렬해 압축하면 질의의 좌표가 없더라도 하한과 상한을 찾을 수 있습니다.',
    '설치에 쓰이는 좌표를 모아 정렬합니다. 대응 인덱스에서 펜윅을 갱신하고 [L,R]의 양쪽 이분 탐색 위치로 누적합 차를 구합니다. O(Q log Q).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-hill-sensor-coverage', 'coordinate-compression'),
    ('coala-hill-sensor-coverage', 'fenwick-tree');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-numbered-ticket-rack', '번호별 티켓 더미의 위치',
    '번호마다 티켓 더미가 있습니다. 발행하면 해당 번호 더미에 장수가 늘어납니다. 번호순으로 펼치면 K번째 티켓은 어느 더미에 있는지 질의합니다.

## 입력

첫 줄에 N,Q, 다음 Q줄에 1 i d(번호 i에 d장 추가) 또는 2 K 0(순위 질의)이 주어집니다. 1≤N≤20,000, 1≤Q≤1,800, 1≤d≤10⁹, 1≤K≤10¹³입니다. 질의가 하나 이상입니다.

## 출력

번호를 출력하세요. 발행량보다 큰 순위는 0입니다.',
    '{"samples":[{"input":"5 6\n2 1 0\n1 2 4\n1 5 2\n2 4 0\n2 5 0\n2 7 0\n","output":"0 2 5 0\n"}]}',
    '{"tests":[{"input":"1 1\n2 1 0\n","output":"0\n"},{"input":"1 2\n1 1 1000000000\n2 1000000000 0\n","output":"1\n"},{"input":"8 4\n1 3 1\n1 8 1\n2 1 0\n2 2 0\n","output":"3 8\n"}]}',
    TRUE, 0, 'range-queries', 9,
    '빈도가 변하는 배열에서 누적 순위 찾기',
    '누적 티켓 개수는 감소하지 않습니다.',
    '펜윅 트리에서 2의 거듭제곱 길이 구간을 큰 것부터 건너뜁니다. 누적합이 K 미만인 최초 끝의 다음 위치가 답입니다. 갱신과 질의 모두 O(log N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-numbered-ticket-rack', 'fenwick-tree'),
    ('coala-numbered-ticket-rack', 'binary-lifting');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-dimmer-bank-lowest', '조광기 묶음의 최저 출력',
    '조광기의 출력을 하나씩 바꾸고, 지정 묶음에서 가장 낮은 출력과 그 출력을 갖는 첫 조광기를 확인합니다.

## 입력

첫 줄에 N,Q, 둘째 줄에 출력 N개, 다음 Q줄에 1 i x(출력을 x로 설정) 또는 2 L R(묶음 질의)이 주어집니다. 1≤N,Q≤1,700, |출력|≤10⁹이며 질의가 하나 이상입니다.

## 출력

각 질의의 최소 출력과 해당 위치 번호를 출력하세요.',
    '{"samples":[{"input":"5 4\n7 2 3 2 9\n2 1 5\n1 2 8\n2 1 5\n2 5 5\n","output":"2 2\n2 4\n9 5\n"}]}',
    '{"tests":[{"input":"1 1\n-5\n2 1 1\n","output":"-5 1\n"},{"input":"2 3\n4 4\n1 2 -7\n2 2 2\n2 1 2\n","output":"-7 2\n-7 2\n"},{"input":"4 2\n0 1 2 3\n2 1 2\n2 3 4\n","output":"0 1\n2 3\n"}]}',
    TRUE, 0, 'range-queries', 10,
    '구간 최솟값과 동률 위치를 함께 병합',
    '출력과 위치 쌍에서 앞의 값을 우선 비교합니다.',
    '세그먼트 트리의 노드에 최소 (출력, 위치)를 저장합니다. 점 변경과 구간 질의 모두 왼쪽·오른쪽 결과를 같은 기준으로 비교합니다. O(N+Q log N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-dimmer-bank-lowest', 'segment-tree');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-rental-floor-bonuses', '공유 작업장의 층별 지원금',
    '작업장 지원금은 처음에 0입니다. 연속한 층에 같은 지원액을 추가하거나 일부 환수한 뒤 현재 지정 구간의 지원금 합을 계산합니다.

## 입력

첫 줄에 층 수 N과 명령 수 Q, 다음 Q줄에 1 L R D 또는 2 L R 0이 주어집니다. 번호는 1부터, 1≤N≤60,000, 1≤Q≤1,800, |D|≤10⁷, 질의가 하나 이상입니다.

## 출력

2 명령마다 L층부터 R층까지의 현재 합을 출력하세요.',
    '{"samples":[{"input":"5 4\n1 2 4 6\n2 1 5 0\n1 3 5 -2\n2 3 5 0\n","output":"18 6\n"}]}',
    '{"tests":[{"input":"1 1\n2 1 1 0\n","output":"0\n"},{"input":"2 3\n1 1 2 8\n1 2 2 -10\n2 1 2 0\n","output":"6\n"},{"input":"5 2\n1 1 5 -5\n2 1 1 0\n","output":"-5\n"}]}',
    TRUE, 0, 'range-queries', 12,
    '두 종류 차분 누적으로 구간 합 관리',
    '차분값이 c[j]라면 i까지의 전체 합에 c[j]가 몇 번 들어가는지 세어 보세요.',
    '차분 c의 누적과 (j−1)c[j]의 누적을 두 펜윅 트리로 관리합니다. i까지의 합은 i·sum(c)−sum((j−1)c[j])입니다. O(N+Q log N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-rental-floor-bonuses', 'fenwick-tree'),
    ('coala-rental-floor-bonuses', 'difference-array'),
    ('coala-rental-floor-bonuses', 'prefix-sum');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-after-shift-streak', '교대장 점수의 회복 구간',
    '교대마다 평가 편차가 생깁니다. 편차 하나를 수정할 수 있습니다. 보고서에 지정한 범위 안에서 가장 점수가 높은 연속 구간을 골라 합을 적습니다. 범위 안에서 아무것도 고르지 않아도 됩니다.

## 입력

첫 줄에 N,Q, 둘째 줄에 편차 N개, 다음 Q줄에 1 i v(편차 변경) 또는 2 L R(보고서)입니다. 1≤N,Q≤2,000, |편차|≤10⁹이며 질의가 하나 이상입니다.

## 출력

각 보고서의 가능한 최대 합을 출력하세요.',
    '{"samples":[{"input":"5 5\n4 -7 3 -2 6\n2 1 5\n2 2 4\n1 2 5\n2 1 4\n2 4 4\n","output":"7 3 12 0\n"}]}',
    '{"tests":[{"input":"1 1\n-4\n2 1 1\n","output":"0\n"},{"input":"3 3\n3 -3 3\n2 1 3\n1 2 -1\n2 1 3\n","output":"3 5\n"},{"input":"3 2\n1000000000 1000000000 1000000000\n2 1 3\n2 1 1\n","output":"3000000000 1000000000\n"}]}',
    TRUE, 0, 'range-queries', 13,
    '순서에 민감한 구간 정보를 병합',
    '경계를 가로지르는 후보는 왼쪽 접미사와 오른쪽 접두사로 만들어집니다.',
    '노드에 전체 합, 최대 접두사, 최대 접미사, 최대 내부 연속 구간을 둡니다. 순서를 유지하며 경계 후보와 자식 내부 후보를 비교합니다. O(N+Q log N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-after-shift-streak', 'segment-tree'),
    ('coala-after-shift-streak', 'divide-conquer');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-visors-shade-toggle', '관람창의 차광 필름 전환',
    '관람창마다 투명 상태에서 시작하는 차광 필름이 있습니다. 실행 명령은 연속 창들의 상태를 모두 반대로 바꿉니다. 관측 명령은 범위 안에서 차광된 창 수와, 이웃한 두 창의 상태가 달라지는 경계 수를 조사합니다.

## 입력

첫 줄에 N,Q, 이어 Q줄에 1 L R(뒤집기) 또는 2 L R(관측)이 주어집니다. 1≤N≤50,000, 1≤Q≤2,000, 1≤L≤R≤N이며 관측이 하나 이상입니다.

## 출력

각 관측의 차광 수와 상태가 다른 내부 경계 수를 한 줄에 출력하세요.',
    '{"samples":[{"input":"6 6\n1 2 5\n2 1 6\n1 4 6\n2 1 6\n1 1 6\n2 4 6\n","output":"4 2\n3 3\n2 1\n"}]}',
    '{"tests":[{"input":"1 1\n2 1 1\n","output":"0 0\n"},{"input":"1 3\n1 1 1\n1 1 1\n2 1 1\n","output":"0 0\n"},{"input":"3 4\n1 1 3\n2 2 3\n1 2 2\n2 1 3\n","output":"2 0\n2 2\n"},{"input":"50000 2000'
        || REPEAT('\n1 1 50000\n1 2 49999\n2 1 50000\n2 2 49999', 500)
        || '\n","output":"'
        || REPEAT('2 2\n0 0\n0 0\n0 0\n', 250)
        || '"}]}',
    TRUE, 0, 'range-queries', 14,
    '반전 후 개수와 경계를 따로 관리',
    '두 창을 모두 뒤집어도 둘 사이의 같고 다름은 변하지 않습니다.',
    '차광 수, 구간 양 끝 상태, 내부 경계 수를 노드에 둡니다. 병합 시 두 노드의 맞닿는 상태도 비교합니다. 전체 반전에는 양 끝과 차광 수만 바뀌고 내부 경계 수는 그대로입니다. 부분 겹침에서 지연 반전을 전파합니다. O(N+Q log N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-visors-shade-toggle', 'segment-tree'),
    ('coala-visors-shade-toggle', 'lazy-propagation');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-thermal-panel-affine', '열판의 배율과 기준점 조정',
    '열판 N곳의 점수는 0에서 시작합니다. 한 회차는 범위 안 모든 기존 점수 x를 A×x+B로 바꾸고, 변경한 범위의 새 점수 합을 보고합니다. 모든 계산은 1,000,000,007로 나눈 나머지를 사용합니다.

## 입력

첫 줄에 N,Q, 다음 Q줄에 L R A B가 주어집니다. 1≤N≤40,000, 1≤Q≤1,500, 1≤L≤R≤N, 0≤A,B≤10⁹입니다.

## 출력

각 회차의 변경 직후 그 범위 합을 출력하세요.',
    '{"samples":[{"input":"4 4\n1 4 0 3\n2 4 2 1\n3 4 0 5\n1 3 1 0\n","output":"12 21 10 15\n"}]}',
    '{"tests":[{"input":"1 1\n1 1 2 8\n","output":"8\n"},{"input":"2 3\n1 2 1 5\n1 2 3 0\n2 2 1 9\n","output":"10 30 24\n"},{"input":"2 2\n1 2 0 1000000000\n1 2 1000000000 1000000000\n","output":"999999993 84\n"},{"input":"25000 1200'
        || REPEAT('\n1 25000 2 3\n2 24999 3 4', 600)
        || '\n","output":"75000 324974 724960 2274818 4624672 13973882 28022848 84168266 168411712 505334570 10744505 32332373 64740502 194319212 388714948 166240239 332558538 997766408 995613941 986923387 973934043 921865261 843830079 531516505 63157143 189423983 379021258 136868865 274009326 821538164 643544525 929553930 859969273 577648519 156944883 466216067 935652850 797621362 601609161 786053118 584764129 716643654 458528113 300186870 650780376 801446187 703630651 809002068 819405709 854337354 111402866 126349063 58079475 758419352 127526407 550841058 322982548 305371301 53268485 832552773 550082324 995641584 761161743 974174443 488031055 845371597 770032558 72554521 303612796 435652100 188236713 614237560 862265165 685750313 639005728 114826824 764588878 689285918 448367294 136040454 411596850 816567698 912092285 899731134 357301058 398711743 913026099 392595418 16321067 355897468 173980417 135709768 195715517 814583582 477684131 887826438 472611829 327283567 48410066 964026369 715663614 784483153 144113077 707223864 564666296 243668130 787698422 462333747 525316823 774327442 749878554 646289598 694951555 878062541 560794812 268700185 146664856 612526077 443506138 675481415 787795817 53213436 980017872 319605590 386318178 917958507 330056015 508075981 4354990 48780839 73892760 293010008 538607192 758385015 421869387 550635036 911393812 304135169 228442830 825135981 890541958 951140832 382746668 707169931 375194896 243344532 408324158 460392159 763979518 762677914 211671233 576392430 525340696 458679533 662395757 752402158 994802710 514737894 9397588 88752317 137273260 532838876 985140016 197358209 233565958 184474221 46572534 107170293 569513789 643346732 996964875 860405345 141278517 162757009 166374705 976867028 635380435 861527107 86271991 169487581 65335749 17250453 487147099 103827692 112872775 623291126 56942039 740071709 100788011 440755200 122724612 644856160 772065763 869461913 703555724 217096417 363381656 302903469 464109594 817745781 352021879 906799632 246584917 441122731 748141801 647061346 25840375 882693029 228746443 296483113 519612029 779223645 411663901 675666816 57691873 54325842 521293199 326280026 477768087 958005123 566351321 748355677 797318530 490459008 582057387 943079008 88361763 658798987 721930501 953118875 714827816 719038189 55181529 314554080 863243495 887649447 243494562 326221621 588759611 957654693 787867129 746253097 237546699 477843528 445693092 867386128 714709340 204641707 369082608 228175209 375873818 369376221 577724254 216582286 111033208 299818683 955299657 799237065 309723710 795747336 13918851 774808962 394391308 649178718 987829230 895397261 169663115 372708505 503079229 236575990 988401437 419780907 869985733 519010402 98793647 114387365 350245442 686649164 616164757 120219930 726097744 721644554 414529874 330192270 602791098 981478587 847695295 889196461 547794183 335503705 209734958 13347190 104074495 80408114 315501470 482773658 274842805 896966908 412449806 382126387 1209780 293083282 60005595 758824659 465252392 553272900 1676967 319962353 430112066 920099085 420497895 520919449 202363374 125841647 572657272 755374856 152622666 532574082 348819098 195769445 958805784 174941637 484342067 49974789 368792176 300173708 137957617 801367215 677879844 808528236 767272319 851494362 3345430 109291111 819220674 656071640 513345182 936754793 275838402 620853697 46290052 725447135 59984605 353007756 924121215 118371496 672879410 710553950 293305734 263648646 271617986 582216843 653000086 493626011 964309841 962081026 878202695 772811095 453628495 637191516 90320661 823474049 278748375 941169240 145864053 647340379 821656937 884367227 822611824 306528301 720736368 839494773 894274083 37293577 505081254 224086436 309086077 344843583 411438588 69386458 582200779 416643722 720068175 500187292 773861058 1448705 549795377 9017204 111755347 54428198 296223286 326894162 28447109 961689939 672622460 770464573 39339329 623112384 242970160 738999257 471414317 434320488 855397608 606247888 185934045 637812281 222426119 827198639 547925411 963516780 714014845 781425619 136738827 688878660 525457524 133596906 562519246 801906410 194388686 811763406 804603570 870905382 103889292 225757231 175596551 354868353 157825896 129535078 155173555 777535442 347202687 665537598 915263828 993550541 155403351 961628185 259785934 770094049 213172252 620889240 587671814 725660393 143032466 354287304 91922994 126048784 18719359 756617678 46403943 540031014 146324228 240511037 613471500 443391189 151606235 660672094 850916921 964357517 987785512 786470041 691006057 719145192 674347353 315196098 102431153 891501555 727006036 349334269 586599416 96330574 968447923 578308418 708115384 470175461 43273030 821377726 848524687 928591302 268646086 571872751 966597499 431561459 508751924 589693714 470570452 538487237 659265541 231248375 627003903 387815217 104569745 327216262 312236165 963622539 242777365 782060173 195109946 692685984 647276194 156440850 836615178 938970074 925332102 634145383 362999693 805197251 799737375 831508452 41627662 989375658 735897858 936578887 387375877 619798261 267957754 719114519 494876521 315012060 743244112 890397327 7159636 342708901 138072799 56578366 18391745 339795170 489985378 39095980 698907055 234900854 711156903 409730091 302095577 458705506 882606821 752557996 435432615 515672922 891904116 94362485 909766533 566499884 575007892 399324257 682589781 396270502 560348550 377947972 291436048 268012792 607030811 608401719 358738897 650735267 585266471 904736555 376989996 428744269 992447343 572790574 415423763 437068397 413747043 622735342 324616194 736737005 631690049 420746976 157851049 524806816 682252845 149165849 563535143 895320068 320972024 372245347 805079503 233797042 588696714 403107219 48344703 418968274 322122097 514134604 996565325 85132577 106782400 511120436 895200376 67047569 879939165 402610388 296833828 415987288 815125699 496248688 958724634 977817088 888013697 867227467 599138995 203689741 136672630 222463413 903438141 335105445 587158525 10957630 855735549 66070754 799707091 396749498 128555160 380821948 431681243 285256648 910513009 711864855 103654134 271514076 902802033 629409423 978291613 776781491 992433528 661013892 199693888 966408305 688073837 798774769 107989011 792973560 606751092 758166306 557865575 549322782 181636509 296261645 758430206 777894837 887528511 667693968 998790629 6488754 339707913 39257498 731900818 235869962 778436573 415544739 444407781 493593394 213748406 961885324 376818896 771636883 449295288 630146244 72260551 781202417 186265979 687539448 622726212 125561634 746342926 753694778 497753870 522493614 25640875 135286637 231805594 812044796 546479237 872593722 589891753 235887271 161108186 415648593 209889486 494216518 745542655 965624068 445392379 794069347 616352206 764741028 585834099 588771114 290171333 532951637 291086503 198034775 846361034 188533617 277575207 131526669 63994296 789484988 180776897 737234874 678008616 423734190 254471135 542730100 899390729 256705553 141197176 540558285 336613722 243674663 998268656 462372945 946509555 774562630 592577595 647700726 382231141 886529309 946643015 319500793 986095406 917329725 528772088 504303289 396756880 26144687 828515004 157193096 866762457 943483550 991644628 661226239 531732553 967682387 353849936 806419261 449733872 838840512 351396743 33368011 414092493 200533040 95704027 203523207 796247327 221464209 221255249 329110221 214799116 974986293 63054939 850242697 926575133 101781121 655666746 611011700 126157406 666395153 140983337 998695871 613702823 992500165 217547511 955325929 375671246 732280513 394524828 394008024 647868678 364373104 448376480 186563584 812312731 119706471 117709073 718563800 193644867 311707746 136375052 870571443 766987018 223753597 499120484 342846549 788844690 57404254 321036704 344750498 101882393 68827948 962343716 413292662 475885962 480080932 258688152 880810552 358598692 285188251 764256711 711454473 810594369 269051784 313399433 614635671 779788084 688138979 477236454 129158820 460159658 775277894 954164829 651992310 111127714 912278813 438768833 473997817 176343074 844311862 145243616 66196111 45557039 397501640 621257926 385334800 423103904 312333760 929461147 874327527 358167306 246290101 711529739 478065573 393955225 868718398 613009966 212635327 176342020 276136929 54341602 657146541 318353582 943204199 894454417 659550133 335117323 957625751 947210635 746079445 556002175 476801616 81214821 861134656 977417509 167132875 844487170 3122217 26612279 19058276 78777254 114674630 310595676 688372754 539163345 130561470 585883640 783693794 216833986 702487710 703793242 215251206 28063075 291832203 778710751 751318185 892654065 508234056 796428521 49729289 659304415 298700708 717018095 792529215 824216793 755500236 989242217 533326362 23061226 200283125 313308280 202023717 229456506 212467269 75677694 275128581 851668493 651096453 904940573 906903671 19227681 441746965 294259641 650806750 123069934 905165453 453168793 431317657 148236114 588230902 747588423 529710365 201598980 178587143 641455812 71847825 712183714 431411924 999724981 588796504 451320279 533103977 613587515 198948815 492581771 194017857 577329008 164432109 707375818 986917628 730783454 921830707 357482829 531309181 90186218 188180039 431420816 129405201 368856890 776756180 773530341 660862026 761685033 965497109 810841192 793307593 346234153 760170504 39503961 561347970 160946872 368412773 813252436 210801598 574381988 265134555 835751706 591132297 793154791 547118735 315942876 283037363 9410557 698549145 283694964 191619816 156358006 150043863 846249493 900588152 893424836 403853851 992129792 423448066 215665317 541013356 819490101 246405089 967661975 478755501 907139601 872857966 644898135 237472735 273234902 425161377 446826630 551293222 295519208 308084285 1959117 848830677 469167460 93309001 729555247 560178980 206157448 361398833 894321668 168717958 680408932 12632715 711136474 76121264 523909621 457052558 657364307 742640308 971724010 456166794 885145395 737325724 420200067 424279290 739580844 546000700 873970940 276329153 116522398 658299885 444252966 950124263 155479930 701070517 912528875 206748048 434196797 240813255 522952924 445204497 972986834 671551942 508184569 29636598 389359592 178144562 16386921 69192339 458505291 415479008 471124247 493199008 266655490 959519008 479477976 757438987 635682920 544958868 331452647 270078161 23151163 620793933 207502560 725088551 381931509 350856252 565146344 105462472 937717643 633099806 719710008 798923789 504793382 793867680 401551987 763531026 154620325 581511102 418063776 489391565 488791293 936674350 893290038 620371039 280549773 722551187 524642783 335632068 830269980 14117368 346171436 85029182 805856776 510500066 292521954 63325349 669619368 380277068 846416481 281987368 735624438 692249175 727722759 153819996 994013836 923244950 219162579 539794639 824859669 239092787 968651375 434881689 850619985 609615094 180868407 658015517 239232491 948418055 743164043 690833269 74247423 145324560 675735923 872272334 514643272 233958943 8040120 404078625 888326737 424796710 9857399 549105220 418663417 294956273 230743519 770062605 821712168 620700576 804500087 724528409 575179700 347495400 947161590 85297360 674861312 512109134 32676450 72979757 162800904 438203516 910014824 629546056 326232701 777601289 689408775 665932680 600202773 995921033 528441904 975851137 24826969 855431761 857037945 132915505 558104882 797818004 180108750 787232970 743336450 723722766 785111571 342661542 360580181 56294212 463027637 338090246 376983923 28866436 459264753 173523590 150035947 41466507 688835567 249124016 709978143 495069063 413523353 970739338 788174142 824760967 342837885 948890748 284338417 693669427 160377722 162341508 870685785 974374022 40678573 846569071 876924233 79739365 526975938 478761164 692441749 872891944 215547735 237676603 414805933 426384585 731599636 558632470\n"}]}',
    TRUE, 0, 'range-queries', 15,
    '교환되지 않는 구간 변환을 순서대로 합성',
    '먼저 x→ax+b, 나중에 x→cx+d라면 합성 순서에 따라 결과가 달라집니다.',
    '길이 k의 노드에서 현재 합 S는 AS+kB가 됩니다. 기존 지연식 ax+b에 새 A,B를 적용해 (Aa)x+(Ab+B)로 저장합니다. 부분 갱신에서 이 순서로 전파합니다. 한 회차 O(log N).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-thermal-panel-affine', 'segment-tree'),
    ('coala-thermal-panel-affine', 'lazy-propagation');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-stone-tone-duet', '두 울림돌의 목표 화음',
    '서로 다른 울림돌 둘을 골라 두 음의 합이 목표에 가장 가깝게 합니다. 차이가 같다면 먼저 작은 돌 번호, 다음으로 큰 돌 번호가 작은 쌍을 고릅니다.

## 입력

첫 줄에 N,T, 둘째 줄에 N개의 음값이 주어집니다. 번호는 1부터, 2≤N≤400, |T|,|값|≤10⁹입니다.

## 출력

목표와의 절대 차이, 돌 번호 두 개를 오름차순으로 출력하세요.',
    '{"samples":[{"input":"4 14\n3 8 10 4\n","output":"0 3 4\n"}]}',
    '{"tests":[{"input":"2 0\n9 -9\n","output":"0 1 2\n"},{"input":"4 6\n3 3 3 3\n","output":"0 1 2\n"},{"input":"4 -6\n-8 -2 1 2\n","output":"0 1 4\n"}]}',
    TRUE, 0, 'backtracking', 2,
    '두 선택과 원래 번호 동률',
    '작은 번호 i를 정하고 더 큰 j만 확인하면 중복해서 세지 않습니다.',
    '모든 i<j를 확인합니다. 비교 후보를 (차이,i,j)로 두면 동률 조건이 그대로 반영됩니다. O(N²).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-stone-tone-duet', 'exhaustive'),
    ('coala-stone-tone-duet', 'array');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-sensor-three-readings', '서로 다른 세 센서의 확인량',
    '한 번의 검교정에 서로 다른 센서 세 대를 씁니다. 세 센서 수치 합이 최소 기준 이상이어야 하고, 통과하는 합 중 가장 작은 합을 쓰려고 합니다. 값이 같더라도 별개 장비입니다.

## 입력

첫 줄에 N과 기준 T, 둘째 줄에 수치 N개를 줍니다. 3≤N≤130, |T|,|수치|≤10⁹입니다.

## 출력

기준을 만족하는 최소 합과 그 합을 내는 세 대의 조합 수를 출력하세요. 없으면 -1 0입니다.',
    '{"samples":[{"input":"5 9\n2 2 3 4 5\n","output":"9 3\n"}]}',
    '{"tests":[{"input":"3 0\n1 2 3\n","output":"6 1\n"},{"input":"3 8\n1 2 3\n","output":"-1 0\n"},{"input":"4 -5\n-2 -2 -2 -2\n","output":"-1 0\n"}]}',
    TRUE, 0, 'backtracking', 3,
    '세 가지 선택의 최적값과 그 가짓수',
    '더 작은 유효 합을 발견하면 이전에 세던 조합 수를 새로 시작합니다.',
    '번호 i<j<k를 모두 방문합니다. 기준 이상일 때 새 최적 합이면 1로 시작하고 기존 최적 합이면 하나 더합니다. O(N³).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-sensor-three-readings', 'exhaustive'),
    ('coala-sensor-three-readings', 'array');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-wind-baffle-letters', '차풍판의 대칭 색띠',
    '차풍판을 정확히 K개 고릅니다. 차풍판마다 색띠 네 종류의 표시가 비트로 주어집니다. 선택한 판에서 홀수 번 나타난 색띠들만 모았을 때 지정된 패턴과 같아야 합니다.

## 입력

첫 줄에 N,K,P, 둘째 줄에 부호 없는 마스크 N개가 주어집니다. 1≤K≤N≤15이고 마스크와 P는 0~15입니다.

## 출력

조건을 만족하는 차풍판 조합 수를 출력하세요.',
    '{"samples":[{"input":"5 2 3\n1 2 3 0 2\n","output":"3\n"}]}',
    '{"tests":[{"input":"1 1 0\n0\n","output":"1\n"},{"input":"3 3 0\n1 2 3\n","output":"1\n"},{"input":"4 2 0\n7 7 7 7\n","output":"6\n"}]}',
    TRUE, 0, 'backtracking', 4,
    '제한 개수 부분집합의 XOR 합',
    '색마다 홀짝을 XOR로 한 번에 반영할 수 있습니다.',
    '크기 K인 부분집합을 모두 시험해 각 마스크의 XOR를 구합니다. 중복 마스크도 서로 다른 입력 판입니다. O(K·C(N,K)).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-wind-baffle-letters', 'exhaustive'),
    ('coala-wind-baffle-letters', 'bitmask');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-shadow-screen-sequence', '그림자막의 오르내림 각본',
    '크기가 있는 막 K장을 서로 겹치지 않게 빌려 상영 순서대로 놓습니다. 이웃한 두 막의 크기가 커져야 하는지 작아져야 하는지 각본에 적혀 있습니다. 같은 크기의 막은 이웃할 수 없습니다.

## 입력

첫 줄에 N,K, 둘째 줄에 N개 막의 크기, 셋째 줄에 K−1개의 지시(1 증가, 0 감소)가 주어집니다. 2≤K≤N≤8, 1≤크기≤10⁹입니다.

## 출력

입력 번호를 기준으로 서로 다른 가능한 순서 수를 출력하세요.',
    '{"samples":[{"input":"4 3\n1 3 3 5\n1 0\n","output":"6\n"}]}',
    '{"tests":[{"input":"2 2\n3 3\n1\n","output":"0\n"},{"input":"2 2\n1 2\n0\n","output":"1\n"},{"input":"4 3\n2 3 4 5\n0 0\n","output":"4\n"}]}',
    TRUE, 0, 'backtracking', 5,
    '조합에서 순열로 확장하고 인접 비교',
    '다음 막을 붙였을 때 마지막 막과의 관계만 먼저 확인하면 됩니다.',
    '사용한 막을 기록하고 다음 자리를 채웁니다. 직전 크기와 각본 조건을 어기는 가지를 제외합니다. 최악에는 길이 K의 순열을 확인합니다.'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-shadow-screen-sequence', 'exhaustive'),
    ('coala-shadow-screen-sequence', 'backtracking');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-glow-tile-route', '야광 타일의 한 번뿐인 발걸음',
    '어느 타일에서든 출발해 상하좌우로 이동합니다. 정확히 L개의 서로 다른 타일을 밟고 각 타일의 야광 점수를 얻습니다. 같은 타일을 다시 밟을 수 없습니다.

## 입력

첫 줄에 H,W,L, 다음 H줄에 W개 점수가 주어집니다. 1≤H,W≤6, 1≤L≤min(7,H×W), |점수|≤10⁸입니다.

## 출력

밟은 타일 점수의 최대 합을 출력하세요.',
    '{"samples":[{"input":"2 3 3\n1 9 1\n1 -5 8\n","output":"18\n"}]}',
    '{"tests":[{"input":"1 1 1\n-40\n","output":"-40\n"},{"input":"1 4 3\n8 -3 5 1\n","output":"10\n"},{"input":"2 2 4\n-1 3\n5 4\n","output":"11\n"}]}',
    TRUE, 0, 'backtracking', 7,
    '되돌아올 수 없는 짧은 격자 경로',
    '위치만 같은 두 경로라도 지나온 타일이 다르면 다음 선택이 달라집니다.',
    '시작 칸마다 DFS를 하고 경로 내 방문 여부를 상태로 둡니다. 다음 칸에서 선택하고 재귀가 끝날 때만 되돌립니다. 시간 상한 O(HW·4·3ᴸ⁻¹).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-glow-tile-route', 'backtracking'),
    ('coala-glow-tile-route', 'bitmask'),
    ('coala-glow-tile-route', 'matrix');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-soundproof-calibration-sites', '서로 떨어진 시험 마개',
    '방음판에 마개 N개가 한 줄로 설치되어 있습니다. 지정한 크기 K만큼 마개를 열지만 붙어 있는 두 마개를 같이 열면 안 됩니다. 열린 마개들의 눈금 합을 정확히 T로 맞춥니다.

## 입력

첫 줄에 N,T,K, 둘째 줄에 눈금 N개가 주어집니다. 1≤N≤20, 0≤K≤N, 0≤T≤10⁹, 0≤눈금≤10⁷입니다.

## 출력

조건을 만족하는 마개 집합 수를 출력하세요.',
    '{"samples":[{"input":"6 6 2\n2 2 4 2 4 4\n","output":"6\n"}]}',
    '{"tests":[{"input":"1 0 0\n5\n","output":"1\n"},{"input":"1 0 1\n0\n","output":"1\n"},{"input":"4 2 2\n1 1 1 1\n","output":"3\n"}]}',
    TRUE, 0, 'backtracking', 8,
    '인접 금지와 남은 목표로 부분집합 탐색',
    '마개를 열었으면 바로 오른쪽은 이번 경로에서 검사할 필요가 없습니다.',
    '열거나 건너뛰는 재귀를 만들고, 열었을 때 다음 인덱스를 둘 늘립니다. 눈금이 음이 아니므로 목표가 음수가 되거나 남은 자리가 부족하면 멈춥니다. 최악 O(2ᴺ).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-soundproof-calibration-sites', 'backtracking'),
    ('coala-soundproof-calibration-sites', 'pruning');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-alternating-packing-orders', '길이가 같은 칸막이의 적재 순서',
    '마루 자재를 한 줄로 놓고, 앞에서부터 길이 합이 W인 상자마다 끊습니다. 한 자재를 쪼갤 수 없고 같은 길이 자재가 연속할 수 없습니다. 상자 경계를 사이에 두고 인접해도 이 조건을 적용합니다. 동일 길이 자재끼리 교환해도 같은 적재 순서입니다.

## 입력

첫 줄에 N,W, 둘째 줄에 자재 길이 N개가 주어집니다. 1≤N≤9, 1≤각 길이≤W≤10⁸입니다.

## 출력

모든 자재를 정확히 채운 상자에 넣는 서로 다른 적재 순서 수를 출력하세요.',
    '{"samples":[{"input":"4 3\n1 1 2 2\n","output":"2\n"}]}',
    '{"tests":[{"input":"1 5\n5\n","output":"1\n"},{"input":"3 4\n3 2 2\n","output":"0\n"},{"input":"6 4\n1 1 2 2 3 3\n","output":"0\n"}]}',
    TRUE, 0, 'backtracking', 9,
    '중복 재료를 개수로 처리하는 제약 열거',
    '길이가 같은 재료를 서로 다른 후보로 분기하지 않도록 종류별 개수를 두세요.',
    '각 길이의 남은 개수, 현재 상자의 남은 길이와 직전 선택을 가지고 DFS를 합니다. 가득 차면 다음 상자로 넘어갑니다. 길이는 양수라 같은 순서의 상자 경계는 유일합니다. 최악 O(N!).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-alternating-packing-orders', 'backtracking'),
    ('coala-alternating-packing-orders', 'pruning'),
    ('coala-alternating-packing-orders', 'hash-map');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-making-fair-stall-picks', '작업 박람회 부스의 충돌 안내',
    '부스마다 점수가 있고, 두 부스를 동시에 열 수 없다는 조합들이 있습니다. 최대 C개 부스를 열되 같은 금지 조합에 포함된 둘을 동시에 열지 않습니다.

## 입력

첫 줄에 N,C, 둘째 줄에 N개 점수, 이어 끝까지 각 줄에 충돌하는 두 부스 번호 한 쌍이 주어집니다. 1≤N≤20, 0≤C≤N, |점수|≤10⁸입니다. 충돌은 최대 N(N−1)/2개이며 번호는 1~N입니다.

## 출력

열 수 있는 부스 점수 합의 최댓값을 출력하세요.',
    '{"samples":[{"input":"5 3\n5 8 7 8 9\n1 3\n2 5\n4 5\n","output":"23\n"}]}',
    '{"tests":[{"input":"1 0\n100\n","output":"0\n"},{"input":"2 2\n-4 -5\n","output":"0\n"},{"input":"4 4\n20 20 21 22\n1 2\n2 3\n1 3\n2 4\n","output":"43\n"}]}',
    TRUE, 0, 'backtracking', 10,
    '금지 집합과 낙관적 상한으로 가지치기',
    '이미 고른 부스의 이웃은 앞으로 선택할 수 없습니다.',
    '선택 시 충돌 비트를 금지 마스크에 OR합니다. 남은 양수 점수를 전부 얻어도 현재 최적값을 못 넘으면 중단합니다. 최악 O(2ᴺ).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-making-fair-stall-picks', 'backtracking'),
    ('coala-making-fair-stall-picks', 'pruning'),
    ('coala-making-fair-stall-picks', 'bitmask'),
    ('coala-making-fair-stall-picks', 'graph');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-package-scales-match', '표본 봉투의 정원과 정확한 무게',
    '서로 다른 표본 봉투 가운데 정확히 C개를 골라 전체 무게가 T가 되게 합니다. 같은 무게라도 서로 다른 봉투입니다. 검사 후 보정된 값은 음수가 될 수 있습니다.

## 입력

첫 줄에 N,T,C, 둘째 줄에 보정 무게 N개가 있습니다. 1≤N≤34, 0≤C≤N, |T|≤10¹², |무게|≤10⁹입니다.

## 출력

조건에 맞는 봉투 집합 수를 출력하세요.',
    '{"samples":[{"input":"6 7 3\n1 2 2 4 6 -1\n","output":"4\n"}]}',
    '{"tests":[{"input":"1 0 0\n10\n","output":"1\n"},{"input":"4 0 2\n0 0 0 0\n","output":"6\n"},{"input":"3 1 2\n-5 2 -3\n","output":"0\n"},{"input":"34 0 17\n0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0\n","output":"2333606220\n"}]}',
    TRUE, 0, 'backtracking', 12,
    '원소 수까지 나눠 두 절반의 부분집합 결합',
    '왼쪽에서 k개로 총합 x를 얻었다면 오른쪽에서는 C−k개, T−x를 찾습니다.',
    '봉투를 반으로 나눠 양쪽의 부분집합을 (개수, 합)별로 집계합니다. 대응하는 그룹의 빈도를 곱해 더합니다. 재귀 누적 사용 시 평균 O(2ᴺᐟ²).'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-package-scales-match', 'meet-in-the-middle'),
    ('coala-package-scales-match', 'exhaustive'),
    ('coala-package-scales-match', 'hash-map');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-cabinet-spare-keys', '공구 캐비닛의 예비 열쇠 짝',
    '캐비닛마다 맞는 예비 열쇠를 하나씩 맡깁니다. 한 열쇠는 한 캐비닛에만 맡길 수 있습니다. 사용한 열쇠 중 정확히 R개가 야간 담당용 열쇠여야 합니다.

## 입력

첫 줄에 캐비닛 수 N, 열쇠 수 M과 R, 둘째 줄에 열쇠별 야간 담당용 여부가 주어집니다. 다음 N줄에 캐비닛마다 각 열쇠가 맞는지 주어집니다. 여부는 0 또는 1이고 1≤N≤M≤10, 0≤R≤N입니다.

## 출력

모든 캐비닛에 조건대로 열쇠를 배정하는 경우의 수를 출력하세요.',
    '{"samples":[{"input":"3 4 1\n0 0 1 0\n1 1 0 0\n1 0 0 0\n0 1 1 1\n","output":"1\n"}]}',
    '{"tests":[{"input":"1 1 0\n0\n0\n","output":"0\n"},{"input":"2 2 0\n0 0\n1 1\n1 1\n","output":"2\n"},{"input":"3 3 1\n0 1 1\n1 0 0\n1 0 0\n0 1 1\n","output":"0\n"},{"input":"10 10 5\n1 0 1 0 1 0 1 0 1 0\n1 1 1 1 1 1 1 1 1 1\n1 1 1 1 1 1 1 1 1 1\n1 1 1 1 1 1 1 1 1 1\n1 1 1 1 1 1 1 1 1 1\n1 1 1 1 1 1 1 1 1 1\n1 1 1 1 1 1 1 1 1 1\n1 1 1 1 1 1 1 1 1 1\n1 1 1 1 1 1 1 1 1 1\n1 1 1 1 1 1 1 1 1 1\n1 1 1 1 1 1 1 1 1 1\n","output":"3628800\n"}]}',
    TRUE, 0, 'backtracking', 13,
    '가장 선택지가 적은 대상부터 배정',
    '후보 열쇠가 적은 캐비닛부터 두고, 남은 자리 수로 야간 열쇠 정원을 채울 수 있는지 확인하세요.',
    '남은 캐비닛 집합과 이미 쓴 열쇠 집합을 비트로 관리합니다. 야간 열쇠를 너무 많이 썼거나 남은 자리를 다 써도 부족하면 멈춥니다. 같은 두 집합에서 미래의 배정 수는 같으므로 결과를 메모할 수 있습니다.'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-cabinet-spare-keys', 'backtracking'),
    ('coala-cabinet-spare-keys', 'pruning'),
    ('coala-cabinet-spare-keys', 'bitmask');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-patchwork-roof-panels', '채광 지붕의 남겨 둔 한 칸',
    '지붕의 남은 칸을 두 칸짜리 수평·수직 판으로 덮습니다. 지정한 K칸에는 그 판 대신 한 칸짜리 채광창을 놓습니다. 막힌 칸은 건드리지 않고 모든 빈 칸을 한 번씩만 덮습니다.

## 입력

첫 줄에 H,W,K, 다음 H줄에 빈 칸 .과 막힌 칸 #으로 된 지붕이 주어집니다. 1≤H,W≤5, 0≤K≤5입니다.

## 출력

서로 다른 덮개 배치 수를 출력하세요.',
    '{"samples":[{"input":"2 3 2\n...\n.#.\n","output":"0\n"}]}',
    '{"tests":[{"input":"1 1 1\n.\n","output":"1\n"},{"input":"1 1 0\n#\n","output":"1\n"},{"input":"2 2 0\n..\n..\n","output":"2\n"},{"input":"2 3 2\n...\n...\n","output":"11\n"}]}',
    TRUE, 0, 'backtracking', 14,
    '첫 빈칸을 기준으로 정확 덮기',
    '여러 순서로 같은 배치를 세지 않으려면 항상 가장 앞 빈칸을 먼저 처리하세요.',
    '첫 빈칸을 정하고 채광창, 오른쪽 판, 아래 판을 시험합니다. 남은 빈칸 수에서 남은 창 수를 뺀 값이 음수나 홀수면 중단합니다. 모든 유효 배치는 첫 빈칸의 방식이 유일합니다.'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-patchwork-roof-panels', 'backtracking'),
    ('coala-patchwork-roof-panels', 'bitmask'),
    ('coala-patchwork-roof-panels', 'matrix'),
    ('coala-patchwork-roof-panels', 'pruning');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    'coala-specimen-two-limits', '표본 운반함의 이중 한도',
    '박물관 표본마다 무게가 있고 민감한 표본인지 표시됩니다. 운반함 하나가 견디는 총 무게와 민감한 표본 수에 각각 상한이 있습니다. 번호 없는 함을 필요한 만큼 쓸 수 있습니다.

## 입력

첫 줄에 N, 무게 한도 W와 민감 표본 한도 P, 다음 N줄에 무게와 민감 여부 0 또는 1이 주어집니다. 1≤N≤12, 1≤무게≤W≤10⁸, 1≤P≤N입니다.

## 출력

모든 표본을 나눠 담는 최소 운반함 수를 출력하세요.',
    '{"samples":[{"input":"5 10 1\n6 1\n4 1\n5 0\n5 1\n4 0\n","output":"3\n"}]}',
    '{"tests":[{"input":"1 10 1\n9 1\n","output":"1\n"},{"input":"3 7 3\n7 0\n7 1\n7 0\n","output":"3\n"},{"input":"4 15 1\n1 1\n1 1\n1 1\n1 1\n","output":"4\n"},{"input":"12 8 3\n3 1\n1 0\n3 1\n1 0\n3 1\n1 0\n3 1\n1 0\n3 1\n1 0\n3 1\n1 0\n","output":"3\n"}]}',
    TRUE, 0, 'backtracking', 15,
    '자원 두 종류와 동일한 함의 대칭 제거',
    '두 함의 현재 무게와 민감 표본 수가 모두 같으면 한쪽에 넣는 경우만 봐도 됩니다.',
    '무거운 표본부터 기존 함 또는 새 함에 넣습니다. 두 자원의 한도를 모두 검사하고 상태가 같은 함에는 한 번만 분기합니다. 사용 함 수가 이미 최적값 이상이면 중단합니다.'
);
INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES
    ('coala-specimen-two-limits', 'backtracking'),
    ('coala-specimen-two-limits', 'pruning');
