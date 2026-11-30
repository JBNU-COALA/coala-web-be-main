CREATE TABLE judge_tracks (
    id VARCHAR(40) PRIMARY KEY,
    title VARCHAR(80) NOT NULL,
    description VARCHAR(300) NOT NULL,
    sort_order INTEGER NOT NULL
);

ALTER TABLE judge_problems ADD COLUMN track_id VARCHAR(40) REFERENCES judge_tracks(id);
ALTER TABLE judge_problems ADD COLUMN learning_level INTEGER;
ALTER TABLE judge_problems ADD COLUMN learning_goal VARCHAR(250);
ALTER TABLE judge_problems ADD COLUMN hint TEXT;
ALTER TABLE judge_problems ADD COLUMN explanation TEXT;
ALTER TABLE judge_problems ADD CONSTRAINT ck_judge_learning_level CHECK (
    (track_id IS NULL AND learning_level IS NULL)
    OR (track_id IS NOT NULL AND learning_level IS NOT NULL AND learning_level BETWEEN 1 AND 15)
);
CREATE INDEX idx_judge_submissions_owner_verdict_problem ON judge_submissions(user_id, verdict, problem_id);

INSERT INTO judge_tracks (id, title, description, sort_order) VALUES
    ('simulation', '구현·시뮬레이션', '규칙을 그대로 옮기는 연습부터, 같은 시각에 일어나는 사건의 처리 순서까지 다룹니다.', 10),
    ('hash-string', '해시·문자열', '빈도표, 순서와 무관한 서명, 회전 문자열 검색을 다룹니다.', 20),
    ('stack-queue', '스택·큐·덱', '최근 기록 취소, FIFO 대기열, 단조 스택을 다룹니다.', 30),
    ('sort-search', '정렬·이분 탐색', '복합 정렬, 하한 탐색, 가능한 최소값 탐색을 다룹니다.', 40),
    ('prefix-window', '누적합·슬라이딩 윈도우', '여러 구간 집계, 원형 고정 창, 제약이 있는 가변 창을 다룹니다.', 50),
    ('greedy-heap', '그리디·우선순위 큐', '가장 빠른 종료 선택, 반납 시각 관리, 기한에 맞춘 최대 보상 선택을 다룹니다.', 60),
    ('graph-traversal', '그래프 탐색', '연결 요소, 여러 출발점에서의 BFS, 상태를 확장한 BFS를 다룹니다.', 70),
    ('shortest-path', '최단 경로', '다익스트라, 할인 여부를 포함한 최단 경로, 0-1 BFS를 다룹니다.', 80),
    ('dynamic-programming', '동적 계획법', '연속 선택 제한, 정확한 합을 만드는 배낭, 상태와 복원 순서를 다룹니다.', 90),
    ('tree-connectivity', '트리·유니온 파인드', '트리의 경로 집계, 컴포넌트 병합, 간선 개방 임계값을 다룹니다.', 100),
    ('range-queries', '구간 자료구조', '차분 배열, 펜윅 트리, 세그먼트 트리를 다룹니다.', 110),
    ('backtracking', '완전 탐색·백트래킹', '작은 부분집합 탐색, 가지치기, 제한된 배치 최적화를 다룹니다.', 120);

-- Levels 1–5 are Basic, 6–10 Intermediate, and 11–15 Advanced.
-- Starter problems occupy the first level of each tier.

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
SELECT
    'coala-tool-cabinet', '공구함 접수 기록',
    '공용 공구함에 도구가 S개 들어 있고 최대 C개까지 보관할 수 있습니다. 요청값이 양수면 그만큼 반납하고, 음수면 절댓값만큼 꺼냅니다. 처리했을 때 보관량이 0 미만이거나 C를 넘으면 요청 전체를 거절합니다. 거절 뒤에도 다음 요청은 계속 처리합니다.

## 입력

첫 줄에 요청 수 N, 초기 보관량 S, 용량 C가 주어집니다. 둘째 줄에 N개의 요청값이 순서대로 주어집니다. 1 ≤ N ≤ 5,000, 0 ≤ S ≤ C ≤ 10⁹이고 각 요청값의 절댓값은 10⁹ 이하입니다.

## 출력

최종 보관량과 거절한 요청 수를 공백으로 구분해 출력하세요.',
    '{"samples":[{"input":"6 2 5\n3 1 -4 -2 0 2\n","output":"3 2\n"},{"input":"3 0 0\n-1 0 1\n","output":"0 2\n"}]}',
    '{"tests":[{"input":"1 0 1\n-1\n","output":"0 1\n"},{"input":"5 3 3\n0 -3 -1 3 1\n","output":"3 2\n"},{"input":"4 1000000000 1000000000\n1000000000 -1000000000 -1000000000 1000000000\n","output":"1000000000 2\n"}]}',
    TRUE, 0, 'simulation', 1,
    '조건을 만족하는 요청만 상태에 반영하기',
    '새 보관량을 먼저 계산하고 허용 범위에 있는지 확인하세요.',
    '현재 보관량을 하나의 변수에 저장합니다. 요청값을 더한 결과가 범위에 들어갈 때만 보관량을 바꿉니다. 거절할 때는 횟수만 늘립니다. 요청마다 O(1)이므로 전체 시간은 O(N)입니다.'
WHERE NOT EXISTS (SELECT 1 FROM judge_problems WHERE id = 'coala-tool-cabinet');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
SELECT
    'coala-beacon-switch', '안개 속 신호등',
    '등대 신호등은 처음에 0을 표시합니다. 센서 값이 같은 수로 K번 연속 들어오면 그 수로 표시를 바꿉니다. 이미 표시 중인 수라면 변경으로 세지 않습니다. 센서 값이 달라지면 새 값으로 연속 횟수를 1부터 셉니다.

## 입력

첫 줄에 관측 횟수 N과 연속 기준 K가 주어집니다. 둘째 줄에 0, 1, 2 중 하나인 관측값 N개가 주어집니다. 1 ≤ K ≤ N ≤ 10,000입니다.

## 출력

마지막에 표시하는 수와 실제로 표시가 바뀐 횟수를 공백으로 구분해 출력하세요.',
    '{"samples":[{"input":"10 3\n1 1 0 2 2 2 2 0 0 1\n","output":"2 1\n"},{"input":"4 1\n0 2 2 0\n","output":"0 2\n"}]}',
    '{"tests":[{"input":"4 4\n1 1 1 0\n","output":"0 0\n"},{"input":"5 2\n1 1 0 0 2\n","output":"0 2\n"},{"input":"7 2\n0 0 2 2 0 0 0\n","output":"0 2\n"},{"input":"1 1\n2\n","output":"2 1\n"}]}',
    TRUE, 0, 'simulation', 6,
    '연속 관측값과 확정 상태를 함께 관리하기',
    '직전 관측값과 현재 표시값은 각각 저장하세요.',
    '현재 관측값이 직전과 같으면 연속 길이를 늘리고, 다르면 1로 시작합니다. 길이가 K 이상이면서 관측값이 현재 표시와 다를 때만 변경합니다. 관측값을 한 번씩 처리하므로 O(N)입니다.'
WHERE NOT EXISTS (SELECT 1 FROM judge_problems WHERE id = 'coala-beacon-switch');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
SELECT
    'coala-ice-transfer', '얼음 창고 교대 일지',
    '두 얼음 창고 A와 B는 각각 C칸입니다. 매 교대에 먼저 양쪽 입고량을 반영합니다. 빈칸을 넘겨 들어온 얼음은 바로 녹습니다. 그다음 요청량 R이 양수면 A에서 B로, 음수면 B에서 A로 |R|개를 옮깁니다. 출발지에 충분한 얼음이 없거나 도착지에 빈칸이 부족하면 가능한 수량만 옮깁니다.

## 입력

첫 줄에 교대 수 N, 초기 수량 A와 B, 두 창고의 용량 C가 주어집니다. 다음 N줄에 A 입고량, B 입고량, 이동 요청량 R이 주어집니다. 1 ≤ N ≤ 1,000, 0 ≤ A, B ≤ C ≤ 10⁹이며 입고량은 0 이상 10⁹ 이하, |R| ≤ 10⁹입니다.

## 출력

마지막 창고 A의 수량과 B의 수량, 그리고 모든 교대에서 옮기지 못한 요청량의 합을 출력하세요. 입고 때 녹은 양은 합에 포함하지 않습니다.',
    '{"samples":[{"input":"3 2 3 5\n4 0 4\n0 3 -2\n0 0 -4\n","output":"5 3 6\n"},{"input":"2 0 0 0\n1 2 -3\n2 1 2\n","output":"0 0 5\n"}]}',
    '{"tests":[{"input":"1 0 1 2\n0 0 2\n","output":"0 1 2\n"},{"input":"2 3 0 3\n0 3 2\n0 0 -1\n","output":"3 3 3\n"},{"input":"2 0 0 10\n7 1 -3\n0 2 3\n","output":"5 5 2\n"},{"input":"5 0 0 0\n0 0 1000000000\n0 0 1000000000\n0 0 1000000000\n0 0 1000000000\n0 0 1000000000\n","output":"0 0 5000000000\n"}]}',
    TRUE, 0, 'simulation', 11,
    '동시 입고와 용량 제한이 있는 이동을 순서대로 처리하기',
    '실제로 옮기는 양은 요청량, 출발지 수량, 도착지 빈칸의 최소입니다.',
    '입고를 양쪽에 먼저 적용한 뒤 이동 방향을 정합니다. 실제 이동량을 출발지와 목적지에 각각 빼고 더합니다. 미처리 요청량 누적은 32비트를 넘을 수 있습니다. 시간은 O(N)입니다.'
WHERE NOT EXISTS (SELECT 1 FROM judge_problems WHERE id = 'coala-ice-transfer');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
SELECT
    'coala-sticker-stock', '스티커 교환 장부',
    '창고에 식별 코드가 적힌 스티커가 있습니다. 같은 코드의 스티커가 여러 장 있을 수 있습니다. 요청이 들어올 때 같은 코드의 스티커가 한 장이라도 남아 있으면 한 장을 전달합니다. 없으면 그 요청은 넘깁니다.

## 입력

첫 줄에 보유 스티커 수 N과 요청 수 Q가 주어집니다. 둘째 줄에 보유 코드 N개, 셋째 줄에 요청 코드 Q개가 주어집니다. 1 ≤ N, Q ≤ 2,000이고 각 코드는 1~6자의 영문 대문자입니다.

## 출력

전달한 스티커의 총 장수를 출력하세요.',
    '{"samples":[{"input":"4 6\nAX BB AX CY\nAX AX AX ZZ CY BB\n","output":"4\n"},{"input":"1 2\nZ\nA A\n","output":"0\n"}]}',
    '{"tests":[{"input":"1 1\nA\nA\n","output":"1\n"},{"input":"3 4\nA AA AAA\nAAAA AA A AA\n","output":"2\n"},{"input":"2 4\nB B\nB B B B\n","output":"2\n"}]}',
    TRUE, 0, 'hash-string', 1,
    '문자열 키의 남은 개수를 해시 맵으로 관리하기',
    '코드마다 보유 장수를 세어 두면 전달할 때 한 장씩 빼기 쉽습니다.',
    '코드를 키, 장수를 값으로 하는 해시 맵을 만듭니다. 요청 코드의 수량이 양수면 수량을 줄이고 전달 횟수를 늘립니다. 코드 길이가 최대 6이므로 평균 O(N+Q)입니다.'
WHERE NOT EXISTS (SELECT 1 FROM judge_problems WHERE id = 'coala-sticker-stock');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
SELECT
    'coala-bag-of-glyphs', '활자 조각 감정소',
    '감정소에 봉투 N개가 있습니다. 각 봉투에서 꺼낸 활자를 임의의 순서로 적었습니다. 글자별 개수가 모두 같은 두 봉투를 짝지을 수 있습니다. 서로 다른 두 봉투로 만들 수 있는 짝의 수를 셉니다. 한 봉투가 여러 짝에 포함될 수 있고, 순서만 다른 짝은 한 번만 셉니다.

## 입력

첫 줄에 N이 주어집니다. 둘째 줄에 봉투 문자열 N개가 주어집니다. 1 ≤ N ≤ 2,000이며 각 문자열은 1~8자의 영문 소문자입니다.

## 출력

가능한 짝의 수를 출력하세요.',
    '{"samples":[{"input":"6\nabba abab ab aabb abb bba\n","output":"4\n"},{"input":"4\nx x x x\n","output":"6\n"}]}',
    '{"tests":[{"input":"1\nab\n","output":"0\n"},{"input":"4\na ab abc abcd\n","output":"0\n"},{"input":"5\naab abb aba baa bab\n","output":"4\n"},{"input":"2000\n'
        || REPEAT('x ', 1999)
        || 'x\n","output":"1999000\n"}]}',
    TRUE, 0, 'hash-string', 6,
    '같은 문자 멀티셋을 하나의 대표값으로 묶기',
    '봉투의 글자를 정렬하면 조합이 같은 봉투는 항상 같은 문자열이 됩니다.',
    '정렬한 문자열이나 26개 문자 빈도를 봉투의 대표값으로 사용합니다. 같은 대표값이 이미 k개라면 새 봉투는 k개의 짝을 만듭니다. 문자열 길이 최대 L에서 정렬 방식은 O(N L log L)입니다.'
WHERE NOT EXISTS (SELECT 1 FROM judge_problems WHERE id = 'coala-bag-of-glyphs');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
SELECT
    'coala-tile-ring', '회전 타일의 판독 위치',
    '원형 띠에 알파벳 타일 N개가 있습니다. 출발 칸을 정한 뒤 시계 방향이나 반시계 방향 중 하나를 골라 출발 칸부터 정확히 N칸을 읽습니다. 판독 코드와 일치하는 방향이 하나라도 있는 시작 칸의 수를 구하세요. 한 시작 칸에서 양쪽 방향 모두 가능해도 한 번만 셉니다.

## 입력

첫 줄에 시계 방향으로 타일을 나열한 문자열 A, 둘째 줄에 판독 코드 B가 주어집니다. 두 문자열은 같은 길이 N이며 영문 소문자로 이루어집니다. 1 ≤ N ≤ 15,000입니다.

## 출력

일치하는 시작 칸의 수를 출력하세요.',
    '{"samples":[{"input":"ababab\nbababa\n","output":"3\n"},{"input":"abcde\nbaedc\n","output":"1\n"}]}',
    '{"tests":[{"input":"x\nx\n","output":"1\n"},{"input":"x\ny\n","output":"0\n"},{"input":"abcd\nabdc\n","output":"0\n"},{"input":"aaaa\naaaa\n","output":"4\n"},{"'
        || 'input":"'
        || REPEAT('a', 15000)
        || '\n'
        || REPEAT('a', 15000)
        || '\n","output":"15000\n"}]}',
    TRUE, 0, 'hash-string', 11,
    '원형 문자열을 양방향으로 검색해 시작 위치의 합집합 구하기',
    '뒤집은 띠에서 0번 칸은 원래 띠의 N−1번 칸입니다.',
    'A와 뒤집은 A를 각각 자기 앞 N−1글자와 이어 붙입니다. 각 문자열에서 KMP로 B를 찾습니다. 뒤집은 문자열의 위치 i를 N−1−i로 바꾼 뒤 원래 위치의 집합에 넣습니다. 일치 직후에도 실패 함수를 따라가며 겹치는 일치를 계속 셉니다. 시간과 공간은 O(N)입니다.'
WHERE NOT EXISTS (SELECT 1 FROM judge_problems WHERE id = 'coala-tile-ring');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
SELECT
    'coala-stamp-undo', '도장 교정 작업대',
    '양수 ID가 들어올 때마다 작업대에 새 도장 기록이 쌓입니다. 0을 입력하면 아직 취소되지 않은 가장 최근 기록을 제거합니다. 남은 기록이 없을 때 입력한 0은 무효 취소로 기록합니다.

## 입력

첫 줄에 명령 수 N, 둘째 줄에 명령 N개가 주어집니다. 1 ≤ N ≤ 4,000이며 명령값은 0 이상 10⁹ 이하입니다.

## 출력

남아 있는 기록의 개수와 ID의 합, 무효 취소 횟수를 순서대로 출력하세요.',
    '{"samples":[{"input":"8\n0 7 2 0 0 0 5 6\n","output":"2 11 2\n"},{"input":"3\n0 0 0\n","output":"0 0 3\n"}]}',
    '{"tests":[{"input":"1\n5\n","output":"1 5 0\n"},{"input":"5\n5 3 0 1 0\n","output":"1 5 0\n"},{"input":"4\n1000000000 1000000000 1000000000 1000000000\n","output":"4 4000000000 0\n"}]}',
    TRUE, 0, 'stack-queue', 1,
    '가장 최근의 유효 기록부터 취소하기',
    '입력과 취소를 리스트의 같은 끝에서 처리하세요.',
    '양수는 스택에 넣고 0이면 스택의 맨 위를 제거합니다. 스택이 비어 있으면 무효 취소 횟수만 증가시킵니다. 마지막에 스택을 합산합니다. 시간과 추가 공간은 O(N)이며 합은 64비트 정수가 필요할 수 있습니다.'
WHERE NOT EXISTS (SELECT 1 FROM judge_problems WHERE id = 'coala-stamp-undo');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
SELECT
    'coala-print-carousel', '순환 인쇄 대기열',
    '인쇄기는 맨 앞 작업에서 한 차례에 최대 K장까지 출력합니다. K장보다 적게 남았다면 전부 출력합니다. 끝난 작업은 대기열에서 제거되고, 미완료 작업은 맨 뒤로 갑니다. 이미 넣은 작업만 처리하며 T차례가 지나거나 대기열이 비면 멈춥니다.

## 입력

첫 줄에 작업 수 N, 시도할 차례 수 T, 한 차례 최대 출력량 K가 주어집니다. 둘째 줄에 작업별 장수가 대기열 순서로 주어집니다. 1 ≤ N ≤ 2,000, 0 ≤ T ≤ 10,000, 1 ≤ K 및 각 장수 ≤ 10⁹입니다. 작업 번호는 입력 순서대로 1부터 시작합니다.

## 출력

첫 줄에는 총 출력 장수와 끝난 작업 수를 출력하세요. 둘째 줄에는 완료 순서대로 작업 번호를 출력하고, 아무 작업도 끝나지 않았다면 -를 출력하세요.',
    '{"samples":[{"input":"4 6 2\n5 1 3 2\n","output":"10 3\n2 4 3\n"},{"input":"2 0 3\n1 1\n","output":"0 0\n-\n"}]}',
    '{"tests":[{"input":"2 8 10\n1 2\n","output":"3 2\n1 2\n"},{"input":"4 3 1\n9 8 7 6\n","output":"3 0\n-\n"},{"input":"3 4 1000000000\n1000000000 1000000000 1000000000\n","output":"3000000000 3\n1 2 3\n"}]}',
    TRUE, 0, 'stack-queue', 6,
    '대기열에서 일부 작업한 항목을 뒤로 보내기',
    '큐에는 작업 번호와 남은 장수를 함께 보관하세요.',
    '덱의 앞에서 작업을 꺼내 실제 출력할 장수를 계산합니다. 남은 장수가 있으면 덱 뒤에 넣습니다. 길이가 0이 되면 즉시 멈추고, 완료 번호는 별도 목록에 기록합니다. 시간 O(N+T), 공간 O(N)입니다.'
WHERE NOT EXISTS (SELECT 1 FROM judge_problems WHERE id = 'coala-print-carousel');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
SELECT
    'coala-cooldown-clock', '가마 냉각 판정표',
    '가마 여러 대의 온도를 순서대로 기록했습니다. 각 가마에 대해 자기 오른쪽에서 자기와 온도가 같거나 더 낮은 첫 가마를 찾습니다. 그런 가마가 있으면 기록 위치의 차이를, 없으면 0을 적습니다.

## 입력

첫 줄에 가마 수 N, 둘째 줄에 온도 N개가 주어집니다. 1 ≤ N ≤ 12,000이며 각 온도는 0 이상 99 이하입니다.

## 출력

가마마다 계산한 값을 입력 순서대로 공백으로 구분해 출력하세요.',
    '{"samples":[{"input":"7\n40 45 45 20 31 30 32\n","output":"3 1 1 0 1 0 0\n"},{"input":"4\n8 8 8 8\n","output":"1 1 1 0\n"}]}',
    '{"tests":[{"input":"1\n0\n","output":"0\n"},{"input":"6\n5 4 3 2 1 0\n","output":"1 1 1 1 1 0\n"},{"input":"6\n0 1 2 3 4 5\n","output":"0 0 0 0 0 0\n"},{"input"'
        || ':"10001\n0'
        || REPEAT(' 90 91 92 93', 2500)
        || '\n","output":"0'
        || REPEAT(' 4 3 2 1', 2499)
        || ' 0 0 0 0\n"}]}',
    TRUE, 0, 'stack-queue', 11,
    '단조 스택으로 다음 작거나 같은 값까지의 거리 구하기',
    '새 온도는 아직 답을 찾지 못한 여러 가마의 답이 될 수 있습니다.',
    '답을 모르는 가마의 위치를 온도가 증가하는 순서로 스택에 둡니다. 새 온도보다 크거나 같은 온도의 가마는 스택 뒤에 모여 있으므로 꺼내며 거리를 기록합니다. 각 위치는 최대 한 번 들어가고 한 번 나오므로 O(N)입니다.'
WHERE NOT EXISTS (SELECT 1 FROM judge_problems WHERE id = 'coala-cooldown-clock');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
SELECT
    'coala-poster-order', '포스터 배치 순서',
    '전시할 포스터마다 관심 점수와 설치 시간이 있습니다. 관심 점수가 높은 포스터부터 배치합니다. 관심 점수가 같으면 설치 시간이 짧은 포스터부터, 두 값이 모두 같으면 먼저 접수된 포스터부터 배치합니다.

## 입력

첫 줄에 포스터 수 N이 주어집니다. 다음 N줄에 관심 점수와 설치 시간이 접수 순서대로 주어집니다. 1 ≤ N ≤ 2,000이고 두 값은 0 이상 10⁹ 이하입니다. 접수 번호는 1부터 시작합니다.

## 출력

배치 순서대로 접수 번호를 공백으로 구분해 출력하세요.',
    '{"samples":[{"input":"5\n20 4\n40 8\n40 1\n20 4\n20 3\n","output":"3 2 5 1 4\n"},{"input":"3\n1 1\n1 1\n1 1\n","output":"1 2 3\n"}]}',
    '{"tests":[{"input":"1\n0 100\n","output":"1\n"},{"input":"4\n0 2\n2 2\n2 0\n0 1\n","output":"3 2 4 1\n"},{"input":"4\n10 0\n8 0\n7 0\n1 0\n","output":"1 2 3 4\n"}]}',
    TRUE, 0, 'sort-search', 1,
    '여러 기준의 우선순위를 정렬 키로 표현하기',
    '점수는 내림차순, 시간과 접수 번호는 오름차순입니다.',
    '각 포스터를 (-점수, 시간, 접수 번호) 순으로 비교하는 키로 정렬합니다. 접수 번호까지 결과에 반영하므로 정렬 알고리즘의 안정성에 의존할 필요가 없습니다. 시간은 O(N log N)입니다.'
WHERE NOT EXISTS (SELECT 1 FROM judge_problems WHERE id = 'coala-poster-order');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
SELECT
    'coala-sensor-slots', '센서 보정 구간',
    '센서 보정값 N개가 오름차순으로 저장되어 있습니다. 같은 값이 여러 번 나올 수 있습니다. 질의마다 허용 구간 [L, R]에 포함되는 보정값의 개수와, 그중 가장 작은 보정값을 구하세요.

## 입력

첫 줄에 N과 질의 수 Q가 주어집니다. 둘째 줄에 정렬된 보정값 N개가 주어집니다. 다음 Q줄에는 L과 R이 주어집니다. 1 ≤ N ≤ 5,000, 1 ≤ Q ≤ 2,000이고 0 ≤ L ≤ R ≤ 10⁹입니다. 보정값도 0 이상 10⁹ 이하입니다.

## 출력

질의마다 한 줄에 보정값의 개수와 최솟값을 출력하세요. 범위에 값이 없으면 0 -1을 출력하세요.',
    '{"samples":[{"input":"6 4\n1 4 4 7 8 9\n4 4\n2 6\n8 12\n10 10\n","output":"2 4\n2 4\n2 8\n0 -1\n"},{"input":"1 2\n0\n0 0\n1 3\n","output":"1 0\n0 -1\n"}]}',
    '{"tests":[{"input":"3 2\n10 10 10\n0 9\n10 100\n","output":"0 -1\n3 10\n"},{"input":"3 2\n1 5 9\n0 0\n5 9\n","output":"0 -1\n2 5\n"},{"input":"4 3\n0 1 5 100000'
        || '0000\n1000000000 1000000000\n0 1000000000\n2 4\n","output":"1 1000000000\n4 0\n0 -1\n"},{"input":"5000 1000\n'
        || REPEAT('0 ', 4999)
        || REPEAT('1\n0 ', 1000)
        || '1\n","output":"'
        || REPEAT('5000 0\n', 1000)
        || '"}]}',
    TRUE, 0, 'sort-search', 6,
    '정렬된 데이터에서 하한과 상한을 함께 구하기',
    'L 이상이 되는 첫 위치와 R을 초과하는 첫 위치를 찾아보세요.',
    '이분 탐색으로 하한과 상한을 따로 찾습니다. 두 인덱스 사이의 차이가 원소 수입니다. 양쪽 인덱스가 같으면 빈 구간이고, 다르면 하한 위치의 값이 최솟값입니다. 시간은 O(N+Q log N)입니다.'
WHERE NOT EXISTS (SELECT 1 FROM judge_problems WHERE id = 'coala-sensor-slots');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
SELECT
    'coala-film-packets', '필름 포장 한도',
    '필름을 입력 순서 그대로 최대 K개의 봉투에 나누어 넣습니다. 봉투마다 연속한 필름을 하나 이상 담아야 합니다. 필름 두 장이 같은 봉투에서 이웃할 때마다 사이에 두께 1의 보호지를 넣습니다. 모든 봉투에 공통으로 적용할 수 있는 최소 두께 한도를 구하세요.

## 입력

첫 줄에 필름 수 N과 최대 봉투 수 K가 주어집니다. 둘째 줄에 필름 두께 N개가 주어집니다. 1 ≤ K ≤ N ≤ 3,000이며 각 두께는 1 이상 10⁸ 이하입니다.

## 출력

한 봉투가 담을 수 있어야 하는 최소 두께 한도를 출력하세요.',
    '{"samples":[{"input":"5 2\n2 2 5 1 2\n","output":"10\n"},{"input":"4 4\n1 4 2 7\n","output":"7\n"}]}',
    '{"tests":[{"input":"1 1\n100000000\n","output":"100000000\n"},{"input":"4 1\n100000000 100000000 100000000 100000000\n","output":"400000003\n"},{"input":"5 2\n1'
        || ' 1 1 1 1\n","output":"5\n"},{"input":"3000 18\n'
        || REPEAT('100000000 ', 2999)
        || '100000000\n","output":"16700000166\n"}]}',
    TRUE, 0, 'sort-search', 11,
    '가능 여부를 판정해 최소 포장 한도 찾기',
    '한도를 정하면 현재 봉투에 더 들어갈 수 있을 때 계속 담으세요.',
    '고정한 한도로 각 봉투에 가능한 가장 긴 연속 구간을 담습니다. 첫 봉투를 더 짧게 만들면 뒷부분에 들어갈 필름이 늘어나므로 필요한 봉투 수를 줄일 수 없습니다. 이 판정은 한도가 커질수록 실패에서 성공으로만 바뀝니다. 가능한 첫 한도를 이분 탐색합니다. 두께 총합을 S라 하면 시간은 O(N log(S+N))입니다.'
WHERE NOT EXISTS (SELECT 1 FROM judge_problems WHERE id = 'coala-film-packets');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
SELECT
    'coala-water-ledger', '빗물 탱크 유입 장부',
    '빗물 탱크의 기록값은 유입량이면 양수, 방류량이면 음수, 변화가 없으면 0입니다. 여러 날짜 구간에 대해 방류를 빼지 않은 총 유입량을 구하세요.

## 입력

첫 줄에 기록 수 N과 질의 수 Q가 주어집니다. 둘째 줄에 기록값 N개가 주어집니다. 다음 Q줄에 1 ≤ L ≤ R ≤ N인 구간이 주어집니다. 1 ≤ N ≤ 5,000, 1 ≤ Q ≤ 2,000이며 각 기록값의 절댓값은 10⁹ 이하입니다.

## 출력

질의마다 구간의 양수 기록값 합을 한 줄에 출력하세요.',
    '{"samples":[{"input":"6 4\n3 -2 0 8 -9 4\n1 6\n2 5\n3 3\n4 6\n","output":"15\n8\n0\n12\n"}]}',
    '{"tests":[{"input":"1 2\n-3\n1 1\n1 1\n","output":"0\n0\n"},{"input":"4 3\n1000000000 1000000000 1000000000 1000000000\n1 4\n2 4\n4 4\n","output":"4000000000\n3'
        || '000000000\n1000000000\n"},{"input":"5 3\n0 -4 2 0 1\n1 1\n1 4\n5 5\n","output":"0\n2\n1\n"},{"input":"5000 1000\n'
        || REPEAT('1 ', 4999)
        || '-1'
        || REPEAT('\n1 5000', 1000)
        || '\n","output":"'
        || REPEAT('4999\n', 1000)
        || '"}]}',
    TRUE, 0, 'prefix-window', 1,
    '기록에서 필요한 값만 남겨 구간별로 합산하기',
    '방류를 0으로 바꾼 배열에서 누적합을 만드세요.',
    'P[i]를 처음 i일의 유입량 합으로 두고 P[0]=0으로 시작합니다. P[R]−P[L−1]을 출력하면 양 끝을 포함합니다. 시간 O(N+Q), 공간 O(N)입니다. 누적합에 64비트 정수를 사용하세요.'
WHERE NOT EXISTS (SELECT 1 FROM judge_problems WHERE id = 'coala-water-ledger');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
SELECT
    'coala-night-watch', '야간 순찰 구간',
    '원형 산책로에 지점 N개가 있으며 각 지점에 야간 점수가 있습니다. 어느 지점에서 시작해 시계 방향으로 연속한 K개 지점을 조사합니다. 총점이 가장 큰 시작 지점과 총점을 구하세요. 총점이 같으면 시작 지점 번호가 작은 쪽을 고릅니다.

## 입력

첫 줄에 N과 K가 주어집니다. 둘째 줄에 1번부터 N번 지점까지 시계 방향의 점수가 주어집니다. 1 ≤ K ≤ N ≤ 8,000이며 점수는 −100 이상 100 이하입니다. N번 다음은 1번입니다.

## 출력

시작 지점 번호와 그 구간의 총점을 공백으로 구분해 출력하세요.',
    '{"samples":[{"input":"6 3\n4 -5 2 1 3 6\n","output":"5 13\n"},{"input":"3 3\n-1 -2 -3\n","output":"1 -6\n"}]}',
    '{"tests":[{"input":"1 1\n-8\n","output":"1 -8\n"},{"input":"4 2\n0 9 0 9\n","output":"1 9\n"},{"input":"4 1\n2 2 -1 10\n","output":"4 10\n"},{"input":"8000 7000'
        || '\n'
        || REPEAT('-5 ', 7500)
        || REPEAT('100 ', 499)
        || '100\n","output":"1001 17500\n"}]}',
    TRUE, 0, 'prefix-window', 6,
    '원형 배열에서 고정 길이 구간 합 갱신하기',
    '한 칸 이동할 때 빠지는 점수 하나와 들어오는 점수 하나가 있습니다.',
    '첫 K개의 합을 구합니다. 창을 한 칸씩 옮기며 앞 점수를 빼고, 원형 인덱스로 뒤 점수를 더합니다. 번호가 작은 지점부터 확인하므로 점수가 더 클 때만 답을 바꿉니다. 시간 O(N), 공간 O(N)입니다.'
WHERE NOT EXISTS (SELECT 1 FROM judge_problems WHERE id = 'coala-night-watch');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
SELECT
    'coala-booth-pass', '축제 부스 연속 이용권',
    '길을 따라 축제 부스 N개가 있습니다. 이용권으로 연속한 부스를 방문하려면 전체 비용이 B 이하이고, 방문하는 부스의 서로 다른 구역 코드 수가 K 이하여야 합니다. 가장 긴 구간을 찾되 길이가 같으면 시작 번호가 가장 작은 것을 고릅니다.

## 입력

첫 줄에 N, 예산 B, 구역 코드 한도 K가 주어집니다. 둘째 줄에 비용 N개, 셋째 줄에 구역 코드 N개가 방문 순서대로 주어집니다. 1 ≤ N ≤ 6,000, 0 ≤ B ≤ 10¹³, 0 ≤ K ≤ N입니다. 비용은 0 이상 10⁹ 이하이며 코드값은 1 이상 10⁹ 이하입니다.

## 출력

가장 긴 구간의 길이와 1부터 세는 시작 번호를 출력하세요. 조건에 맞는 비어 있지 않은 구간이 없다면 0 0을 출력하세요.',
    '{"samples":[{"input":"7 8 2\n2 1 2 3 1 4 1\n1 2 1 3 3 2 2\n","output":"3 1\n"},{"input":"4 0 1\n0 0 9 0\n1 1 1 2\n","output":"2 1\n"}]}',
    '{"tests":[{"input":"3 0 0\n0 0 0\n1 1 1\n","output":"0 0\n"},{"input":"3 1 3\n2 2 2\n1 2 3\n","output":"0 0\n"},{"input":"5 2 2\n2 0 0 0 2\n9 1 1 2 2\n","output'
        || '":"4 2\n"},{"input":"6000 2000 1\n'
        || REPEAT('1 ', 5999)
        || '1\n'
        || REPEAT('1 ', 3000)
        || REPEAT('2 ', 2999)
        || '2\n","output":"2000 1\n"}]}',
    TRUE, 0, 'prefix-window', 11,
    '합과 서로 다른 종류 수를 동시에 제한하는 가변 창 관리하기',
    '왼쪽 끝을 줄일 때 구역 빈도가 0이 되는 순간을 구분하세요.',
    '오른쪽을 한 칸 늘릴 때 비용과 구역 빈도를 갱신합니다. 두 제약을 모두 만족할 때까지 왼쪽을 당깁니다. 비용이 음수가 아니므로 이미 실패한 더 긴 창은 오른쪽을 늘려도 다시 유효해지지 않습니다. 양 끝이 각각 최대 N번 이동하므로 평균 O(N)입니다.'
WHERE NOT EXISTS (SELECT 1 FROM judge_problems WHERE id = 'coala-booth-pass');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
SELECT
    'coala-demo-table', '시연대 사용 신청',
    '시연대 한 곳에서 여러 팀의 신청을 처리합니다. 시연이 끝나면 신청서에 적힌 정리 시간만큼 시연대를 더 사용합니다. 정리가 끝나는 시각에 다음 팀이 바로 시작할 수 있습니다. 가장 많은 팀을 받아들이되 그중에서 마지막 정리가 가장 일찍 끝나는 일정을 고르세요.

## 입력

첫 줄에 신청 수 N이 주어집니다. 다음 N줄에 시연 시작 s, 종료 e, 정리 시간 c가 주어집니다. 1 ≤ N ≤ 1,400, 0 ≤ s < e ≤ 10⁹, 0 ≤ c ≤ 10⁹입니다.

## 출력

최대로 받아들일 수 있는 팀 수와 마지막 정리가 끝나는 최소 시각을 출력하세요.',
    '{"samples":[{"input":"5\n0 5 0\n0 2 1\n2 4 0\n3 6 0\n4 5 0\n","output":"2 5\n"},{"input":"3\n4 8 0\n1 7 3\n5 8 1\n","output":"1 8\n"}]}',
    '{"tests":[{"input":"1\n0 1 3\n","output":"1 4\n"},{"input":"4\n0 1 0\n1 2 0\n2 3 0\n3 4 0\n","output":"4 4\n"},{"input":"5\n8 9 1\n0 10 0\n1 7 5\n2 3 1\n5 6 2\n","output":"3 10\n"}]}',
    TRUE, 0, 'greedy-heap', 1,
    '정리 시간까지 포함한 종료 시각으로 선택하기',
    '실제로 시연대가 비는 시각은 e+c입니다.',
    '정리가 끝나는 시각으로 정렬합니다. 현재 시작할 수 있는 팀 가운데 정리가 가장 빠른 팀을 고릅니다. 다른 최적 일정에서 같은 순서에 있던 팀을 이 팀으로 바꿔도 이후 신청들을 그대로 수락할 수 있습니다. 따라서 팀 수를 최대화하면서 마지막 정리 시각도 최소화합니다. 시간은 O(N log N)입니다.'
WHERE NOT EXISTS (SELECT 1 FROM judge_problems WHERE id = 'coala-demo-table');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
SELECT
    'coala-camera-pool', '촬영 장비 반납 시간표',
    '촬영팀마다 같은 종류의 카메라를 한 대씩 빌립니다. 사용 시간은 [시작, 반납)입니다. 한 팀이 반납한 시각에 다른 팀이 바로 받을 수 있습니다. 모든 신청을 만족시키는 데 필요한 카메라 수와, 그 수만큼 처음 동시에 사용한 시각을 구하세요.

## 입력

첫 줄에 신청 수 N이 주어집니다. 다음 N줄에 시작 s와 반납 e가 임의의 순서로 주어집니다. 1 ≤ N ≤ 2,000, 0 ≤ s < e ≤ 10⁹입니다.

## 출력

필요한 카메라 수와 최초 최대 동시 사용 시각을 공백으로 구분해 출력하세요.',
    '{"samples":[{"input":"5\n5 9\n0 5\n2 8\n5 6\n7 10\n","output":"3 5\n"},{"input":"3\n2 5\n2 6\n2 7\n","output":"3 2\n"}]}',
    '{"tests":[{"input":"1\n123 124\n","output":"1 123\n"},{"input":"4\n0 2\n2 3\n3 4\n4 5\n","output":"1 0\n"},{"input":"5\n0 3\n0 4\n0 5\n8 9\n8 9\n","output":"3 0'
        || '\n"},{"input":"2000'
        || REPEAT('\n10 11', 1000)
        || REPEAT('\n9 10', 1000)
        || '\n","output":"1000 9\n"}]}',
    TRUE, 0, 'greedy-heap', 6,
    '최소 힙으로 먼저 끝나는 대여를 정리하기',
    '새 대여가 시작할 때 이미 반납된 카메라의 시각을 전부 제거하세요.',
    '시작 시각으로 정렬하고 현재 대여의 반납 시각을 최소 힙에 둡니다. 힙의 최솟값이 새 시작 시각 이하인 동안 제거한 뒤 새 반납 시각을 넣습니다. 힙의 크기가 처음 최댓값을 갱신하는 시각을 기록합니다. 시간 O(N log N)입니다.'
WHERE NOT EXISTS (SELECT 1 FROM judge_problems WHERE id = 'coala-camera-pool');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
SELECT
    'coala-press-deadline', '인쇄소 마감 포인트',
    '인쇄기는 1일부터 하루에 주문 하나를 끝낼 수 있지만 P의 배수인 날짜에는 정비 때문에 문을 닫습니다. 주문 하나는 정확히 하루가 걸립니다. 각 주문은 마감일 당일까지 끝내면 포인트를 받습니다. 일부 주문을 건너뛰어도 되고 같은 주문을 두 번 처리할 수 없습니다.

## 입력

첫 줄에 주문 수 N과 정비 주기 P가 주어집니다. 다음 N줄에 마감일 D와 포인트 V가 주어집니다. 1 ≤ N ≤ 2,000, 2 ≤ P ≤ 10⁹, 1 ≤ D ≤ 10⁹, 1 ≤ V ≤ 10⁹입니다.

## 출력

얻을 수 있는 최대 포인트 합을 출력하세요.',
    '{"samples":[{"input":"6 3\n1 50\n1 20\n2 40\n3 30\n2 90\n3 25\n","output":"140\n"},{"input":"3 2\n2 1\n2 10\n2 5\n","output":"10\n"}]}',
    '{"tests":[{"input":"1 10\n1 7\n","output":"7\n"},{"input":"3 2\n1 3\n2 5\n3 8\n","output":"13\n"},{"input":"5 4\n3 100\n1 50\n2 10\n1 5\n4 200\n","output":"350\'
        || 'n"},{"input":"2000 4'
        || REPEAT('\n1000 1000000000', 1900)
        || REPEAT('\n999 3', 100)
        || '\n","output":"750000000000\n"}]}',
    TRUE, 0, 'greedy-heap', 11,
    '쉬는 날을 빼고 기한별 작업 한도를 관리하기',
    '마감일까지 실제로 작업할 수 있는 날 수를 먼저 계산하세요.',
    'D일까지 가동일은 D−⌊D/P⌋일입니다. 주문을 마감일 순으로 처리하고, 선택한 주문의 수가 해당 날짜까지의 가동일을 넘을 때 힙에서 가장 작은 포인트를 뺍니다. 더 이른 날짜의 주문을 제거해도 이전 마감에 더 많은 자리가 생길 뿐입니다. 시간 O(N log N)이며 합은 64비트로 저장합니다.'
WHERE NOT EXISTS (SELECT 1 FROM judge_problems WHERE id = 'coala-press-deadline');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
SELECT
    'coala-lichen-patches', '이끼 표본 지도',
    '온실 지도에서 대문자는 이끼 종을 가리키고 .은 빈 칸입니다. 상하좌우로 붙어 있고 글자가 같은 칸끼리 같은 군락이 됩니다. 군락 수와 가장 큰 군락에 포함된 칸 수를 구하세요.

## 입력

첫 줄에 행 수 H와 열 수 W가 주어집니다. 다음 H줄에 A, B, C, .으로 이루어진 길이 W의 행이 주어집니다. 1 ≤ H, W ≤ 100입니다.

## 출력

군락의 개수와 최대 크기를 출력하세요. 이끼가 없다면 0 0을 출력하세요.',
    '{"samples":[{"input":"4 4\nAA.B\nAB.B\n..CC\nB.CC\n","output":"5 4\n"},{"input":"2 2\n..\n..\n","output":"0 0\n"}]}',
    '{"tests":[{"input":"1 1\nA\n","output":"1 1\n"},{"input":"2 2\nA.\n.A\n","output":"2 1\n"},{"input":"3 3\nABA\nBAB\nABA\n","output":"9 1\n"},{"input":"100 100\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n'
        || REPEAT('A', 100)
        || '\n","output":"1 10000\n"}]}',
    TRUE, 0, 'graph-traversal', 1,
    '격자에서 조건이 같은 연결 요소 찾기',
    '새 이끼 칸을 만나면 같은 종으로만 이동해 닿는 칸을 모두 표시하세요.',
    '아직 방문하지 않은 이끼 칸에서 DFS 또는 BFS를 한 번 시작해 군락 크기를 구합니다. 이때 상하좌우의 종과 방문 여부를 확인합니다. 각 칸과 그 이웃을 한 번씩 처리하므로 O(HW)입니다.'
WHERE NOT EXISTS (SELECT 1 FROM judge_problems WHERE id = 'coala-lichen-patches');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
SELECT
    'coala-lantern-reach', '복도의 조명 점검',
    '복도에 전원이 있는 S 칸마다 0초에 빛이 켜집니다. 빛은 매초 벽이 아닌 칸으로 상하좌우 한 칸씩 전달됩니다. P는 점검 대상, .은 빈 복도, #은 벽입니다. 점검 대상 중 빛을 받지 못하는 수와, 빛을 받을 수 있는 대상이 처음 빛을 받는 시각의 최댓값을 구하세요.

## 입력

첫 줄에 H와 W, 다음 H줄에 길이 W의 격자가 주어집니다. 1 ≤ H, W ≤ 120이며 S는 하나 이상입니다. P는 없을 수 있습니다.

## 출력

빛을 받지 못하는 점검 대상의 수와 도달 시각 최댓값을 출력하세요. 도달할 수 있는 P가 없다면 최댓값은 0입니다.',
    '{"samples":[{"input":"4 4\nS..P\n#.#.\nP#P.\n###S\n","output":"1 3\n"},{"input":"1 3\nS#P\n","output":"1 0\n"}]}',
    '{"tests":[{"input":"1 1\nS\n","output":"0 0\n"},{"input":"1 8\nS.P..S.P\n","output":"0 2\n"},{"input":"3 3\nP.S\n###\nPP#\n","output":"2 2\n"},{"input":"120 120'
        || '\nS'
        || REPEAT('.', 119)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 120)
        || '\n'
        || REPEAT('.', 119)
        || 'P\n","output":"0 238\n"}]}',
    TRUE, 0, 'graph-traversal', 6,
    '여러 출발점을 한 큐에 넣고 최단 거리 구하기',
    '모든 S를 거리 0으로 큐에 넣고 BFS를 한 번 실행하세요.',
    '각 칸의 첫 방문 거리가 가장 가까운 S까지의 거리입니다. BFS가 끝나면 P만 순회하며 미방문 수와 방문 거리의 최댓값을 구합니다. 시간과 공간은 O(HW)입니다.'
WHERE NOT EXISTS (SELECT 1 FROM judge_problems WHERE id = 'coala-lantern-reach');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
SELECT
    'coala-rover-charge', '탐사 로봇의 충전 우회',
    '로봇은 S에서 전하 없이 출발해 E까지 상하좌우로 움직입니다. #은 벽, .은 빈 칸, C는 충전 칸, G는 출입문입니다. C에 들어갈 때 전하를 1로 채웁니다. G에 들어갈 때 전하가 1이면 전하를 0으로 쓰고 들어갈 수 있습니다. 전하가 없으면 들어갈 수 없고, 같은 G를 다시 밟을 때도 전하가 필요합니다.

## 입력

첫 줄에 H와 W, 다음 H줄에 길이 W의 격자가 주어집니다. 1 ≤ H, W ≤ 120이며 S와 E는 각각 정확히 하나입니다.

## 출력

E까지 필요한 최소 이동 횟수를 출력하세요. 도착할 수 없다면 -1을 출력하세요.',
    '{"samples":[{"input":"2 5\nS.G.E\nC####\n","output":"6\n"},{"input":"1 5\nSCGGE\n","output":"-1\n"}]}',
    '{"tests":[{"input":"1 2\nSE\n","output":"1\n"},{"input":"1 3\nSGE\n","output":"-1\n"},{"input":"1 6\nSCGCGE\n","output":"5\n"},{"input":"3 6\nS.GG.E\n..C.C.\n#.'
        || '#.##\n","output":"7\n"},{"input":"120 120\nS'
        || REPEAT('.', 118)
        || 'C\n'
        || REPEAT('.', 119)
        || 'G\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || '#\n'
        || REPEAT('.', 119)
        || 'E\n","output":"238\n"}]}',
    TRUE, 0, 'graph-traversal', 11,
    '위치에 충전 여부를 더해 방문 상태 구분하기',
    '같은 칸에 도착했더라도 앞으로 통과할 수 있는 문이 달라질 수 있습니다.',
    'BFS에서 (행, 열, 남은 전하)를 상태로 사용합니다. C에 도달하면 전하가 1인 상태로, G를 통과하면 0인 상태로 이동합니다. 각 칸에 상태가 두 개이므로 시간과 공간은 O(HW)입니다.'
WHERE NOT EXISTS (SELECT 1 FROM judge_problems WHERE id = 'coala-rover-charge');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
SELECT
    'coala-courier-travel', '새벽 배달 경로',
    '배달 로봇이 S 정류장에서 T 정류장으로 이동합니다. 도로마다 방향과 이동 시간이 있습니다. 중간 정류장에 도착할 때마다 장비 확인을 위해 그 정류장에 정해진 시간만큼 대기해야 합니다. 처음 S에서 출발할 때나 T에 도착할 때는 대기하지 않습니다.

## 입력

첫 줄에 정류장 수 N, 도로 수 M, S, T가 주어집니다. 둘째 줄에 1번부터 N번까지 각 정류장의 대기 시간이 주어집니다. 다음 M줄에는 출발 A, 도착 B, 이동 시간 W가 주어집니다. 1 ≤ N ≤ 1,000, 0 ≤ M ≤ 2,000이며 대기 시간과 W는 0 이상 10⁹ 이하입니다. 같은 방향에 도로가 여러 개일 수 있습니다.

## 출력

대기를 포함한 최소 이동 시간을 출력하세요. 도착할 수 없다면 -1을 출력하세요.',
    '{"samples":[{"input":"4 5 1 4\n99 20 2 99\n1 4 15\n1 2 1\n2 4 4\n1 3 0\n3 4 8\n","output":"10\n"},{"input":"2 1 2 1\n0 0\n1 2 3\n","output":"-1\n"}]}',
    '{"tests":[{"input":"1 0 1 1\n99\n","output":"0\n"},{"input":"3 4 1 3\n100 0 99\n1 2 7\n1 2 0\n2 3 0\n3 1 1\n","output":"0\n"},{"input":"5 4 1 5\n0 1000000000 0 1000000000 0\n1 2 1000000000\n2 3 1000000000\n3 4 1000000000\n4 5 1000000000\n","output":"6000000000\n"}]}',
    TRUE, 0, 'shortest-path', 1,
    '도로 이동 시간과 정차 시간을 합쳐 다익스트라 적용하기',
    '중간 정류장에 들어가는 데 드는 비용에 그 정류장의 대기 시간을 포함하세요.',
    '각 도로 비용을 이동 시간과 도착 정류장의 대기 시간의 합으로 바꿉니다. 도로가 T에 도착하면 대기 시간을 더하지 않습니다. S의 초기 거리를 0으로 둔 뒤 다익스트라를 실행합니다. 시간은 O(N+M log(M+1))입니다.'
WHERE NOT EXISTS (SELECT 1 FROM judge_problems WHERE id = 'coala-courier-travel');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
SELECT
    'coala-ferry-voucher', '연결선 할인 승선권',
    '섬 사이를 운항하는 배편의 요금은 이동 방향별로 주어집니다. 승선권을 최대 한 번 사용해 한 배편의 요금을 절반으로 내림할 수 있습니다. 예를 들어 요금이 9라면 승선권으로 4를 냅니다.

## 입력

첫 줄에 섬 수 N, 배편 수 M, 시작 S, 도착 T가 주어집니다. 다음 M줄에 출발 섬 A, 도착 섬 B, 요금 W가 주어집니다. 1 ≤ N ≤ 1,000, 0 ≤ M ≤ 2,000, 1 ≤ W ≤ 10⁹입니다. 섬 번호는 1부터 N까지입니다.

## 출력

목적지까지 가는 최소 요금 합계를 출력하세요. 갈 수 없다면 -1을 출력하세요.',
    '{"samples":[{"input":"4 4 1 4\n1 2 2\n2 4 11\n1 3 6\n3 4 6\n","output":"7\n"},{"input":"3 3 1 3\n1 2 6\n2 3 6\n1 3 15\n","output":"7\n"}]}',
    '{"tests":[{"input":"2 0 1 2\n","output":"-1\n"},{"input":"2 1 1 2\n1 2 1\n","output":"0\n"},{"input":"1 0 1 1\n","output":"0\n"},{"input":"5 5 1 5\n1 2 1000000000\n2 3 1000000000\n3 4 1000000000\n4 5 1000000000\n1 5 1000000000\n","output":"500000000\n"},{"input":"4 3 1 4\n1 2 1000000000\n2 3 1000000000\n3 4 1000000000\n","output":"2500000000\n"}]}',
    TRUE, 0, 'shortest-path', 6,
    '할인권 사용 여부를 상태에 포함해 최단 경로 찾기',
    '같은 섬에 도착해도 승선권이 남은 경우와 이미 사용한 경우를 따로 비교하세요.',
    '정점을 (섬, 사용 여부) 두 층으로 나눕니다. 일반 요금 간선은 같은 층에 남고, 할인 간선은 미사용에서 사용으로만 이어집니다. 이 그래프에서 다익스트라를 실행하고 목적지 두 상태의 최소를 택합니다. 시간은 O(N+M log(M+1))입니다.'
WHERE NOT EXISTS (SELECT 1 FROM judge_problems WHERE id = 'coala-ferry-voucher');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
SELECT
    'coala-rail-levers', '화물 레일의 분기 레버',
    '화물은 격자 왼쪽 위에서 오른쪽 아래까지 이동합니다. 상하좌우의 빈 칸으로만 갈 수 있습니다. 현재 칸의 화살표 방향으로 한 칸 가면 레버를 조작하지 않습니다. 다른 방향을 선택하면 레버를 한 번 조작합니다. 레버 조작은 한 번의 이동에만 적용되며, 화살표는 바뀌지 않습니다.

## 입력

첫 줄에 H와 W가 주어지고 다음 H줄에 U(위), D(아래), L(왼쪽), R(오른쪽) 또는 #(벽)으로 이루어진 길이 W의 행이 주어집니다. 1 ≤ H, W ≤ 150이며 출발과 도착 칸은 벽이 아닙니다.

## 출력

최소 레버 조작 횟수를 출력하세요. 도착할 수 없다면 -1을 출력하세요.',
    '{"samples":[{"input":"3 3\nRDL\nURD\nURR\n","output":"0\n"},{"input":"3 3\nRD#\n#U#\n##L\n","output":"-1\n"}]}',
    '{"tests":[{"input":"1 1\nU\n","output":"0\n"},{"input":"1 3\nLLL\n","output":"2\n"},{"input":"3 3\nDRD\nUR#\nRRU\n","output":"1\n"},{"input":"150 150\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n'
        || REPEAT('U', 150)
        || '\n","output":"298\n"}]}',
    TRUE, 0, 'shortest-path', 11,
    '비용이 0 또는 1일 때 덱으로 최단 경로 구하기',
    '이동 횟수 대신 각 칸까지 조작한 횟수를 거리로 삼으세요.',
    '각 이동의 비용이 0이나 1입니다. 더 적은 비용으로 칸에 도달하면 갱신하고, 비용 0인 다음 칸은 덱 앞에, 비용 1인 칸은 덱 뒤에 넣습니다. 덱에서 더 작은 거리부터 처리되므로 0-1 BFS로 시간과 공간 O(HW)에 풀 수 있습니다.'
WHERE NOT EXISTS (SELECT 1 FROM judge_problems WHERE id = 'coala-rail-levers');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
SELECT
    'coala-drying-shelves', '염료 건조 선반',
    '염료를 말리는 선반이 일렬로 놓여 있습니다. i번 선반을 쓰면 점수를 얻지만, 그 선반 오른쪽의 G개 선반에는 염료를 놓을 수 없습니다. 오른쪽에 선반이 G개보다 적으면 남은 선반 모두를 쓸 수 없습니다. 하나도 선택하지 않아도 됩니다.

## 입력

첫 줄에 선반 수 N이 주어집니다. 다음 N줄에 점수 S와 사용하지 못하게 되는 오른쪽 선반 수 G가 주어집니다. 1 ≤ N ≤ 2,000, |S| ≤ 10⁹, 0 ≤ G ≤ 2입니다.

## 출력

얻을 수 있는 점수의 최댓값을 출력하세요.',
    '{"samples":[{"input":"6\n4 0\n-2 0\n6 2\n9 1\n1 0\n5 0\n","output":"18\n"},{"input":"3\n-1 1\n-5 0\n-2 2\n","output":"0\n"}]}',
    '{"tests":[{"input":"1\n11 2\n","output":"11\n"},{"input":"2\n9 0\n10 0\n","output":"19\n"},{"input":"6\n10 0\n20 2\n-10 1\n9 2\n10 1\n9 0\n","output":"40\n"},{"'
        || 'input":"200'
        || REPEAT('0\n1000000000 1\n-1 ', 1000)
        || '0\n","output":"1'
        || REPEAT('0', 12)
        || '\n"}]}',
    TRUE, 0, 'dynamic-programming', 1,
    '선택에 따라 다음 후보가 달라지는 점화식 만들기',
    '쓰지 않으면 바로 오른쪽 선반부터, 쓰면 영향을 받지 않는 첫 선반부터 같은 문제를 풀 수 있습니다.',
    'D[i]를 i번부터 마지막 선반까지의 최대 점수로 둡니다. i번을 건너뛰면 D[i+1], 선택하면 i번 점수에 D[i+G+1]을 더합니다. 두 값 중 큰 값을 뒤에서부터 채웁니다. 마지막 선반을 넘는 상태의 값은 0입니다. 시간 O(N), 공간 O(N)입니다.'
WHERE NOT EXISTS (SELECT 1 FROM judge_problems WHERE id = 'coala-drying-shelves');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
SELECT
    'coala-battery-fit', '교체 배터리의 정확한 용량',
    '센서에 한 번 장착할 배터리 팩을 만듭니다. 보유한 모듈을 각각 최대 한 번 골라 용량을 정확히 E로 맞춰야 합니다. 용량이 같은 모듈이 여러 개 있을 수 있습니다.

## 입력

첫 줄에 모듈 수 N과 목표 용량 E가 주어집니다. 둘째 줄에 용량 N개가 주어집니다. 1 ≤ N ≤ 150, 0 ≤ E ≤ 3,000이고 각 모듈 용량은 1 이상 3,000 이하입니다.

## 출력

목표를 달성하는 데 필요한 최소 모듈 수를 출력하세요. 불가능하면 -1을 출력하세요.',
    '{"samples":[{"input":"6 15\n5 5 4 2 11 9\n","output":"2\n"},{"input":"3 0\n2 4 6\n","output":"0\n"}]}',
    '{"tests":[{"input":"1 8\n4\n","output":"-1\n"},{"input":"3 8\n4 4 6\n","output":"2\n"},{"input":"3 8\n2 3 4\n","output":"-1\n"},{"input":"150 3000\n'
        || REPEAT('19 ', 149)
        || '3000\n","output":"1\n"}]}',
    TRUE, 0, 'dynamic-programming', 6,
    '같은 항목을 재사용하지 않는 배낭 DP 구성하기',
    '한 모듈을 처리할 때 더 큰 합부터 갱신해야 그 모듈을 다시 쓰지 않습니다.',
    'D[e]는 현재까지 본 모듈만으로 용량 e를 만들 때의 최소 개수입니다. D[0]=0에서 시작해 모듈 용량 c마다 e를 E부터 c까지 내림차순으로 보며 D[e−c]+1을 후보로 삼습니다. 시간 O(NE), 공간 O(E)입니다.'
WHERE NOT EXISTS (SELECT 1 FROM judge_problems WHERE id = 'coala-battery-fit');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
SELECT
    'coala-studio-switch', '두 녹음실 편성표',
    'N개의 짧은 방송을 순서대로 송출합니다. 각 방송은 녹음실 A, B 중 하나에 배정합니다. 이전 방송과 다른 방을 사용하면 전환 1회이며, 첫 방송은 전환이 아닙니다. 전환을 최대 K번 사용하면서 방송별 점수의 합을 최대화합니다. 최적 편성표가 여러 개면 A가 B보다 앞서는 사전순으로 가장 작은 편성표를 고릅니다.

## 입력

첫 줄에 N, K가 주어집니다. 다음 N줄에 해당 방송을 A와 B에 편성할 때의 점수가 차례로 주어집니다. 1 ≤ N ≤ 1,400, 0 ≤ K ≤ min(30, N−1)이며 각 점수의 절댓값은 10⁹ 이하입니다.

## 출력

첫 줄에 최대 점수를 출력하세요. 둘째 줄에 편성 순서대로 A와 B를 공백 없이 이어 출력하세요.',
    '{"samples":[{"input":"4 1\n7 1\n4 7\n0 5\n4 0\n","output":"19\nABBB\n"},{"input":"3 2\n1 1\n1 1\n1 1\n","output":"3\nAAA\n"}]}',
    '{"tests":[{"input":"1 0\n-2 -3\n","output":"-2\nA\n"},{"input":"3 0\n-3 2\n5 0\n1 4\n","output":"6\nBBB\n"},{"input":"3 2\n0 9\n4 0\n0 4\n","output":"17\nBAB\n"'
        || '},{"input":"5 2\n9 1\n1 2\n0 -1\n0 2\n-1 0\n","output":"12\nAAABB\n"},{"input":"1400 30'
        || REPEAT('\n1 9\n9 1', 700)
        || '\n","output":"7120\n'
        || REPEAT('A', 1370)
        || REPEAT('BA', 15)
        || '\n"}]}',
    TRUE, 0, 'dynamic-programming', 11,
    '전환 횟수를 상태로 두고 사전순 최소 최적해 복원하기',
    '뒤쪽의 최대 점수를 먼저 계산하면, 앞에서 A를 골라도 최적 점수를 유지할 수 있는지 확인할 수 있습니다.',
    'D[i][k][r]을 i번 방송을 방 r에 배정하고 이후 전환을 최대 k번 할 때의 점수로 둡니다. 뒤에서부터 같은 방을 유지하는 경우와 전환하는 경우를 비교합니다. 최댓값을 유지하는 후보 중 A부터 확인하며 편성표를 앞에서 복원합니다. 시간과 공간은 O(N(K+1))입니다.'
WHERE NOT EXISTS (SELECT 1 FROM judge_problems WHERE id = 'coala-studio-switch');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
SELECT
    'coala-canopy-cables', '나무 관측소의 신호선',
    '관측소 1은 나무 꼭대기의 중앙 기지입니다. 나머지 관측소는 각자 부모 관측소와 신호선 하나로 연결되어 전체 구조가 트리를 이룹니다. 신호가 1번에서 출발해 전달될 때 가장 늦게 도착하는 관측소를 찾으세요. 지연이 같으면 번호가 작은 관측소를 고릅니다.

## 입력

첫 줄에 N이 주어집니다. 다음 N−1줄은 2번부터 N번까지 순서대로 해당 관측소의 부모 번호와 신호선 지연을 나타냅니다. 1 ≤ N ≤ 2,000, 지연은 0 이상 10⁹ 이하입니다. 부모 번호는 자식 번호보다 클 수 있습니다.

## 출력

관측소 번호와 지연 합을 공백으로 구분해 출력하세요.',
    '{"samples":[{"input":"5\n4 2\n1 6\n1 4\n3 1\n","output":"5 7\n"},{"input":"1\n","output":"1 0\n"}]}',
    '{"tests":[{"input":"4\n1 0\n2 0\n3 0\n","output":"1 0\n"},{"input":"5\n1 3\n1 3\n2 7\n3 7\n","output":"4 10\n"},{"input":"5\n3 1000000000\n4 1000000000\n5 1000000000\n1 1000000000\n","output":"2 4000000000\n"}]}',
    TRUE, 0, 'tree-connectivity', 1,
    '부모에서 자식으로 이동하며 경로의 누적 비용 계산하기',
    '인접 목록을 만든 뒤 1번부터 방문하면 부모의 지연 합을 이미 알 수 있습니다.',
    '부모마다 자식 목록을 만들어 1번을 BFS 또는 DFS로 탐색합니다. 자식까지 지연은 부모까지의 지연에 두 정점을 연결하는 간선 지연을 더한 값입니다. 시간 O(N), 공간 O(N)입니다.'
WHERE NOT EXISTS (SELECT 1 FROM judge_problems WHERE id = 'coala-canopy-cables');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
SELECT
    'coala-tunnel-opening', '온실 연결 통로 개통',
    '처음에는 온실 N개가 서로 연결되어 있지 않습니다. 양방향 통로를 하나씩 열 때마다 그 순간 처음으로 서로 오갈 수 있게 된 서로 다른 온실 쌍의 수를 구하세요. 이미 연결된 곳에 통로를 더 열 수도 있습니다. 순서를 바꾼 두 쌍은 한 번만 셉니다.

## 입력

첫 줄에 온실 수 N과 개통 수 Q가 주어집니다. 다음 Q줄에 통로 양 끝의 온실 번호가 주어집니다. 1 ≤ N ≤ 6,000, 1 ≤ Q ≤ 3,000이고 번호는 1부터 N까지입니다.

## 출력

각 통로를 연 직후 처음으로 연결된 온실 쌍의 수를 한 줄에 출력하세요.',
    '{"samples":[{"input":"6 5\n1 2\n3 4\n2 3\n1 4\n4 5\n","output":"1\n1\n4\n0\n4\n"},{"input":"2 2\n1 1\n1 2\n","output":"0\n1\n"}]}',
    '{"tests":[{"input":"1 1\n1 1\n","output":"0\n"},{"input":"5 5\n1 2\n2 3\n4 5\n5 3\n1 4\n","output":"1\n2\n1\n6\n0\n"},{"input":"4 4\n1 2\n2 1\n3 4\n3 3\n","outp'
        || 'ut":"1\n0\n1\n0\n"},{"input":"3001 3000\n1 2\n1 3\n1 4\n1 5\n1 6\n1 7\n1 8\n1 9\n1 10\n1 11\n1 12\n1 13\n1 14\n1 15\n1 16\n1 17\n1 18\n1 19\n1 20\n1 21\n1 22\n1'
        || ' 23\n1 24\n1 25\n1 26\n1 27\n1 28\n1 29\n1 30\n1 31\n1 32\n1 33\n1 34\n1 35\n1 36\n1 37\n1 38\n1 39\n1 40\n1 41\n1 42\n1 43\n1 44\n1 45\n1 46\n1 47\n1 48\n1 49\'
        || 'n1 50\n1 51\n1 52\n1 53\n1 54\n1 55\n1 56\n1 57\n1 58\n1 59\n1 60\n1 61\n1 62\n1 63\n1 64\n1 65\n1 66\n1 67\n1 68\n1 69\n1 70\n1 71\n1 72\n1 73\n1 74\n1 75\n1 7'
        || '6\n1 77\n1 78\n1 79\n1 80\n1 81\n1 82\n1 83\n1 84\n1 85\n1 86\n1 87\n1 88\n1 89\n1 90\n1 91\n1 92\n1 93\n1 94\n1 95\n1 96\n1 97\n1 98\n1 99\n1 100\n1 101\n1 102'
        || '\n1 103\n1 104\n1 105\n1 106\n1 107\n1 108\n1 109\n1 110\n1 111\n1 112\n1 113\n1 114\n1 115\n1 116\n1 117\n1 118\n1 119\n1 120\n1 121\n1 122\n1 123\n1 124\n1 12'
        || '5\n1 126\n1 127\n1 128\n1 129\n1 130\n1 131\n1 132\n1 133\n1 134\n1 135\n1 136\n1 137\n1 138\n1 139\n1 140\n1 141\n1 142\n1 143\n1 144\n1 145\n1 146\n1 147\n1 1'
        || '48\n1 149\n1 150\n1 151\n1 152\n1 153\n1 154\n1 155\n1 156\n1 157\n1 158\n1 159\n1 160\n1 161\n1 162\n1 163\n1 164\n1 165\n1 166\n1 167\n1 168\n1 169\n1 170\n1 '
        || '171\n1 172\n1 173\n1 174\n1 175\n1 176\n1 177\n1 178\n1 179\n1 180\n1 181\n1 182\n1 183\n1 184\n1 185\n1 186\n1 187\n1 188\n1 189\n1 190\n1 191\n1 192\n1 193\n1'
        || ' 194\n1 195\n1 196\n1 197\n1 198\n1 199\n1 200\n1 201\n1 202\n1 203\n1 204\n1 205\n1 206\n1 207\n1 208\n1 209\n1 210\n1 211\n1 212\n1 213\n1 214\n1 215\n1 216\n'
        || '1 217\n1 218\n1 219\n1 220\n1 221\n1 222\n1 223\n1 224\n1 225\n1 226\n1 227\n1 228\n1 229\n1 230\n1 231\n1 232\n1 233\n1 234\n1 235\n1 236\n1 237\n1 238\n1 239\'
        || 'n1 240\n1 241\n1 242\n1 243\n1 244\n1 245\n1 246\n1 247\n1 248\n1 249\n1 250\n1 251\n1 252\n1 253\n1 254\n1 255\n1 256\n1 257\n1 258\n1 259\n1 260\n1 261\n1 262'
        || '\n1 263\n1 264\n1 265\n1 266\n1 267\n1 268\n1 269\n1 270\n1 271\n1 272\n1 273\n1 274\n1 275\n1 276\n1 277\n1 278\n1 279\n1 280\n1 281\n1 282\n1 283\n1 284\n1 28'
        || '5\n1 286\n1 287\n1 288\n1 289\n1 290\n1 291\n1 292\n1 293\n1 294\n1 295\n1 296\n1 297\n1 298\n1 299\n1 300\n1 301'
        || REPEAT('\n1 2', 2699)
        || '\n3000 3001\n","output":"1\n2\n3\n4\n5\n6\n7\n8\n9\n10\n11\n12\n13\n14\n15\n16\n17\n18\n19\n20\n21\n22\n23\n24\n25\n26\n27\n28\n29\n30\n31\n32\n33\n34\n35\n36\n'
        || '37\n38\n39\n40\n41\n42\n43\n44\n45\n46\n47\n48\n49\n50\n51\n52\n53\n54\n55\n56\n57\n58\n59\n60\n61\n62\n63\n64\n65\n66\n67\n68\n69\n70\n71\n72\n73\n74\n75\n76\n'
        || '77\n78\n79\n80\n81\n82\n83\n84\n85\n86\n87\n88\n89\n90\n91\n92\n93\n94\n95\n96\n97\n98\n99\n100\n101\n102\n103\n104\n105\n106\n107\n108\n109\n110\n111\n112\n113'
        || '\n114\n115\n116\n117\n118\n119\n120\n121\n122\n123\n124\n125\n126\n127\n128\n129\n130\n131\n132\n133\n134\n135\n136\n137\n138\n139\n140\n141\n142\n143\n144\n145'
        || '\n146\n147\n148\n149\n150\n151\n152\n153\n154\n155\n156\n157\n158\n159\n160\n161\n162\n163\n164\n165\n166\n167\n168\n169\n170\n171\n172\n173\n174\n175\n176\n177'
        || '\n178\n179\n180\n181\n182\n183\n184\n185\n186\n187\n188\n189\n190\n191\n192\n193\n194\n195\n196\n197\n198\n199\n200\n201\n202\n203\n204\n205\n206\n207\n208\n209'
        || '\n210\n211\n212\n213\n214\n215\n216\n217\n218\n219\n220\n221\n222\n223\n224\n225\n226\n227\n228\n229\n230\n231\n232\n233\n234\n235\n236\n237\n238\n239\n240\n241'
        || '\n242\n243\n244\n245\n246\n247\n248\n249\n250\n251\n252\n253\n254\n255\n256\n257\n258\n259\n260\n261\n262\n263\n264\n265\n266\n267\n268\n269\n270\n271\n272\n273'
        || '\n274\n275\n276\n277\n278\n279\n280\n281\n282\n283\n284\n285\n286\n287\n288\n289\n290\n291\n292\n293\n294\n295\n296\n297\n298\n299\n30'
        || REPEAT('0\n', 2700)
        || '1\n"}]}',
    TRUE, 0, 'tree-connectivity', 6,
    '컴포넌트 크기를 이용해 새로 연결된 쌍 세기',
    '서로 다른 두 그룹을 잇는다면 두 그룹의 크기만 알면 됩니다.',
    '유니온 파인드에서 각 루트의 그룹 크기를 관리합니다. 양 끝의 루트가 같으면 새 쌍은 0개입니다. 다르면 한 그룹에서 온실 하나씩 고를 수 있으므로 두 크기를 곱한 뒤 합칩니다. 경로 압축과 크기 기반 병합으로 시간은 거의 O(N+Q)입니다.'
WHERE NOT EXISTS (SELECT 1 FROM judge_problems WHERE id = 'coala-tunnel-opening');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
SELECT
    'coala-radio-dial', '섬 연구소의 통신 다이얼',
    '연구소 N개 사이에 양방향 무선 연결이 있습니다. 수신 설정 T에서 필요한 출력이 T 이하인 연결만 열립니다. 여러 연결을 거쳐 서로 통신할 수 있는 서로 다른 연구소 쌍은 몇 개인지, 여러 T에 대해 구하세요. 매 질의는 해당 설정의 연결들로 판단하고, 순서만 바꾼 쌍은 한 번만 셉니다.

## 입력

첫 줄에 연구소 수 N, 연결 수 M, 질의 수 Q가 주어집니다. 다음 M줄에는 두 연구소 번호와 필요한 출력 W가 주어집니다. 마지막 줄에 질의 T가 Q개 주어집니다. 1 ≤ N ≤ 100,000, 0 ≤ M ≤ 2,000, 1 ≤ Q ≤ 2,000이며 0 ≤ W, T ≤ 10⁹입니다. 같은 두 연구소 사이 연결이 여러 개일 수 있습니다.

## 출력

질의 순서대로 연결된 연구소 쌍의 수를 한 줄씩 출력하세요.',
    '{"samples":[{"input":"5 4 5\n1 2 1\n2 3 4\n4 5 4\n3 5 8\n4 0 8 1 4\n","output":"4\n0\n10\n1\n4\n"},{"input":"3 0 2\n0 999\n","output":"0\n0\n"}]}',
    '{"tests":[{"input":"1 1 1\n1 1 0\n0\n","output":"0\n"},{"input":"5 5 4\n1 2 1\n2 3 1\n3 1 1\n3 4 4\n4 1 3\n0 1 3 4\n","output":"0\n3\n6\n6\n"},{"input":"4 2 5\n'
        || '1 2 0\n3 4 0\n9 0 9 0 9\n","output":"2\n2\n2\n2\n2\n"},{"input":"2100 2000 2000\n1 2 1\n1 3 2\n1 4 3\n1 5 4\n1 6 5\n1 7 6\n1 8 0\n1 9 1\n1 10 2\n1 11 3\n1 12 4\'
        || 'n1 13 5\n1 14 6\n1 15 0\n1 16 1\n1 17 2\n1 18 3\n1 19 4\n1 20 5\n1 21 6\n1 22 0\n1 23 1\n1 24 2\n1 25 3\n1 26 4\n1 27 5\n1 28 6\n1 29 0\n1 30 1\n1 31 2\n1 32 3\'
        || 'n1 33 4\n1 34 5\n1 35 6\n1 36 0\n1 37 1\n1 38 2\n1 39 3\n1 40 4\n1 41 5\n1 42 6\n1 43 0\n1 44 1\n1 45 2\n1 46 3\n1 47 4\n1 48 5\n1 49 6\n1 50 0\n1 51 1\n1 52 2\'
        || 'n1 53 3\n1 54 4\n1 55 5\n1 56 6\n1 57 0\n1 58 1\n1 59 2\n1 60 3\n1 61 4\n1 62 5\n1 63 6\n1 64 0\n1 65 1\n1 66 2\n1 67 3\n1 68 4\n1 69 5\n1 70 6\n1 71 0\n1 72 1\'
        || 'n1 73 2\n1 74 3\n1 75 4\n1 76 5\n1 77 6\n1 78 0\n1 79 1\n1 80 2\n1 81 3\n1 82 4\n1 83 5\n1 84 6\n1 85 0\n1 86 1\n1 87 2\n1 88 3\n1 89 4\n1 90 5\n1 91 6\n1 92 0\'
        || 'n1 93 1\n1 94 2\n1 95 3\n1 96 4\n1 97 5\n1 98 6\n1 99 0\n1 100 1\n1 101 2\n1 102 3\n1 103 4\n1 104 5\n1 105 6\n1 106 0\n1 107 1\n1 108 2\n1 109 3\n1 110 4\n1 11'
        || '1 5\n1 112 6\n1 113 0\n1 114 1\n1 115 2\n1 116 3\n1 117 4\n1 118 5\n1 119 6\n1 120 0\n1 121 1\n1 122 2\n1 123 3\n1 124 4\n1 125 5\n1 126 6\n1 127 0\n1 128 1\n1 '
        || '129 2\n1 130 3\n1 131 4\n1 132 5\n1 133 6\n1 134 0\n1 135 1\n1 136 2\n1 137 3\n1 138 4\n1 139 5\n1 140 6\n1 141 0\n1 142 1\n1 143 2\n1 144 3\n1 145 4\n1 146 5\n'
        || '1 147 6\n1 148 0\n1 149 1\n1 150 2\n1 151 3\n1 152 4\n1 153 5\n1 154 6\n1 155 0\n1 156 1\n1 157 2\n1 158 3\n1 159 4\n1 160 5\n1 161 6\n1 162 0\n1 163 1\n1 164 2'
        || '\n1 165 3\n1 166 4\n1 167 5\n1 168 6\n1 169 0\n1 170 1\n1 171 2\n1 172 3\n1 173 4\n1 174 5\n1 175 6\n1 176 0\n1 177 1\n1 178 2\n1 179 3\n1 180 4\n1 181 5\n1 182'
        || ' 6\n1 183 0\n1 184 1\n1 185 2\n1 186 3\n1 187 4\n1 188 5\n1 189 6\n1 190 0\n1 191 1\n1 192 2\n1 193 3\n1 194 4\n1 195 5\n1 196 6\n1 197 0\n1 198 1\n1 199 2\n1 2'
        || '00 3\n1 201 4\n1 202 5\n1 203 6\n1 204 0\n1 205 1\n1 206 2\n1 207 3\n1 208 4\n1 209 5\n1 210 6\n1 211 0\n1 212 1\n1 213 2\n1 214 3\n1 215 4\n1 216 5\n1 217 6\n1'
        || ' 218 0\n1 219 1\n1 220 2\n1 221 3\n1 222 4\n1 223 5\n1 224 6\n1 225 0\n1 226 1\n1 227 2\n1 228 3\n1 229 4\n1 230 5\n1 231 6\n1 232 0\n1 233 1\n1 234 2\n1 235 3\'
        || 'n1 236 4\n1 237 5\n1 238 6\n1 239 0\n1 240 1\n1 241 2\n1 242 3\n1 243 4\n1 244 5\n1 245 6\n1 246 0\n1 247 1\n1 248 2\n1 249 3\n1 250 4\n1 251 5\n1 252 6\n1 253 '
        || '0\n1 254 1\n1 255 2\n1 256 3\n1 257 4\n1 258 5\n1 259 6\n1 260 0\n1 261 1\n1 262 2\n1 263 3\n1 264 4\n1 265 5\n1 266 6\n1 267 0\n1 268 1\n1 269 2\n1 270 3\n1 27'
        || '1 4\n1 272 5\n1 273 6\n1 274 0\n1 275 1\n1 276 2\n1 277 3\n1 278 4\n1 279 5\n1 280 6\n1 281 0\n1 282 1\n1 283 2\n1 284 3\n1 285 4\n1 286 5\n1 287 6\n1 288 0\n1 '
        || '289 1\n1 290 2\n1 291 3\n1 292 4\n1 293 5\n1 294 6\n1 295 0\n1 296 1\n1 297 2\n1 298 3\n1 299 4\n1 300 5\n1 301 6'
        || REPEAT('\n1 2 0', 1700)
        || '\n'
        || REPEAT('6 ', 1000)
        || REPEAT('0 ', 999)
        || '0\n","output":"'
        || REPEAT('45150\n', 1000)
        || REPEAT('946\n', 1000)
        || '"}]}',
    TRUE, 0, 'tree-connectivity', 11,
    '임계값 질의를 정렬해 연결 상태를 재사용하기',
    '설정을 작은 것부터 처리하면 지난 질의의 연결을 끊을 일이 없습니다.',
    '연결과 질의를 각각 출력 한도 순서로 정렬합니다. 다음 질의 한도까지 연결을 더하면서 서로 다른 두 컴포넌트를 합칠 때만 크기의 곱을 쌍의 총합에 더합니다. 원래 질의 인덱스로 답을 복원합니다. 정렬 외의 작업은 거의 O(N+M+Q)입니다.'
WHERE NOT EXISTS (SELECT 1 FROM judge_problems WHERE id = 'coala-radio-dial');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
SELECT
    'coala-shade-strip', '정원 차광막 작업표',
    '정원에 화단 N개가 일렬로 있고 처음 차광 점수는 모두 0입니다. 작업마다 연속된 화단의 점수를 같은 양만큼 올리거나 내립니다. 모든 작업 뒤 점수가 기준 H 이상인 화단 수와 번호가 가장 작은 해당 화단을 구하세요.

## 입력

첫 줄에 화단 수 N, 작업 수 M, 기준 H가 주어집니다. 다음 M줄에 1부터 세는 양 끝 L과 R, 변화량 D가 주어집니다. 1 ≤ N ≤ 10,000, 0 ≤ M ≤ 1,500, 1 ≤ L ≤ R ≤ N이며 |H|, |D| ≤ 10⁹입니다.

## 출력

조건을 만족하는 화단 수와 첫 번호를 출력하세요. 없다면 0 0을 출력하세요.',
    '{"samples":[{"input":"7 4 3\n2 5 3\n3 6 2\n1 3 -3\n6 7 1\n","output":"3 4\n"},{"input":"2 0 1\n","output":"0 0\n"}]}',
    '{"tests":[{"input":"1 0 0\n","output":"1 1\n"},{"input":"3 2 0\n1 3 -1\n2 2 1\n","output":"1 2\n"},{"input":"3 4 1000000000\n1 1 1000000000\n1 3 1000000000\n2 2'
        || ' -1000000000\n2 3 1000000000\n","output":"3 1\n"},{"input":"10000 1500 1500'
        || REPEAT('\n1 10000 1', 1500)
        || '\n","output":"10000 1\n"}]}',
    TRUE, 0, 'range-queries', 1,
    '차분 배열로 구간 갱신 전체를 한 번에 적용하기',
    '구간의 왼쪽 끝에서 변화량을 켜고 오른쪽 끝 바로 다음에서 끌 수 있습니다.',
    '차분 배열의 L 위치에 D를 더하고 R+1 위치에서 뺍니다. 마지막에 배열의 누적합이 각 화단의 점수입니다. 기준 비교와 최초 번호 기록을 함께 합니다. 시간 O(N+M), 공간 O(N)입니다.'
WHERE NOT EXISTS (SELECT 1 FROM judge_problems WHERE id = 'coala-shade-strip');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
SELECT
    'coala-locker-score', '보관함 기여도 집계',
    '보관함마다 잔액이 있고 처음에는 모두 0입니다. 번호 i인 보관함의 기여도는 i에 현재 잔액을 곱한 값입니다. 보관함 한 곳의 잔액이 바뀌거나, 연속한 구간의 기여도 합을 확인합니다. 명령은 주어진 순서대로 처리합니다.

## 입력

첫 줄에 보관함 수 N, 명령 수 Q가 주어집니다. 명령 1 i D는 i번 잔액에 D를 더하고, 명령 2 L R은 구간 [L, R]의 기여도 합을 묻습니다. 1 ≤ N ≤ 100,000, 1 ≤ Q ≤ 2,000, |D| ≤ 10⁹이며 번호는 1부터 N까지입니다. 질의가 적어도 한 번 주어집니다.

## 출력

명령 2의 답을 순서대로 한 줄씩 출력하세요.',
    '{"samples":[{"input":"5 6\n2 1 5\n1 2 3\n1 4 2\n2 2 4\n1 4 -3\n2 4 5\n","output":"0\n14\n-4\n"},{"input":"1 1\n2 1 1\n","output":"0\n"}]}',
    '{"tests":[{"input":"1 4\n1 1 2\n1 1 -5\n2 1 1\n2 1 1\n","output":"-3\n-3\n"},{"input":"5 6\n1 5 10\n1 1 7\n2 1 1\n2 2 4\n2 5 5\n2 1 5\n","output":"7\n0\n50\n57\'
        || 'n"},{"input":"100000 1001'
        || REPEAT('\n1 100000 1000000000', 999)
        || '\n2 100000 100000\n2 1 99999\n","output":"999'
        || REPEAT('0', 14)
        || '\n0\n"}]}',
    TRUE, 0, 'range-queries', 6,
    '펜윅 트리로 한 지점 변경과 구간 합 질의 처리하기',
    '잔액이 D만큼 바뀌면 기여도는 i×D만큼 바뀝니다.',
    '보관함별 기여도를 펜윅 트리에 둡니다. 1 명령은 위치 i에 i×D를 더하고, 2 명령은 누적합 R에서 L−1까지의 누적합을 뺍니다. 64비트 정수를 사용합니다. 시간 O(N+Q log N), 공간 O(N)입니다.'
WHERE NOT EXISTS (SELECT 1 FROM judge_problems WHERE id = 'coala-locker-score');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
SELECT
    'coala-bench-row', '열람실의 연속 빈자리',
    '열람실 좌석이 원형으로 놓여 있어 N번 다음이 1번입니다. 사용 가능 좌석은 ., 사용 불가 좌석은 X로 표시합니다. 명령마다 지정된 좌석의 상태를 반대로 바꿉니다. 변경 직후에 연속해서 사용할 수 있는 가장 긴 좌석 구간의 길이를 구합니다. 한 구간에 같은 좌석을 두 번 포함할 수 없습니다.

## 입력

첫 줄에 좌석 수 N과 명령 수 Q가 주어집니다. 둘째 줄에 초기 상태 N자가 붙여 쓰여 있습니다. 셋째 줄에 상태를 바꿀 좌석 번호 Q개가 주어집니다. 1 ≤ N ≤ 14,000, 1 ≤ Q ≤ 3,000이며 좌석 번호는 1부터 N까지입니다.

## 출력

각 변경 직후 최장 구간 길이를 한 줄에 하나씩 출력하세요. 사용할 수 있는 좌석이 없다면 0을 출력하세요.',
    '{"samples":[{"input":"6 5\n..X.X.\n3 5 1 4 6\n","output":"5\n6\n5\n2\n2\n"},{"input":"1 2\nX\n1 1\n","output":"1\n0\n"}]}',
    '{"tests":[{"input":"5 3\nXXXXX\n1 5 3\n","output":"1\n2\n2\n"},{"input":"5 5\n.....\n3 2 3 4 2\n","output":"4\n3\n4\n2\n4\n"},{"input":"7 5\n.X..X..\n2 5 4 3 4\'
        || 'n","output":"6\n7\n6\n5\n6\n"},{"input":"14000 3000\n'
        || REPEAT('.', 14000)
        || '\n'
        || REPEAT('7777 ', 2999)
        || '7777\n","output":"'
        || REPEAT('13999\n14000\n', 1500)
        || '"}]}',
    TRUE, 0, 'range-queries', 11,
    '접두·접미 길이를 합쳐 최장 연속 구간 유지하기',
    '양 끝을 걸치는 빈자리도 있으므로 전체 배열 앞뒤의 연속 빈자리 길이가 필요합니다.',
    '세그먼트 트리 각 노드에 구간 길이, 앞과 뒤의 연속 빈자리 길이, 내부 최댓값을 저장합니다. 부모 최댓값은 두 자식의 최댓값과 왼쪽 접미 길이+오른쪽 접두 길이 중 가장 큰 값입니다. 바뀐 좌석에서 루트까지 재계산합니다. 최종 답은 루트의 내부 최댓값과 앞뒤 연속 길이의 합 중 큰 값이며, 합은 N으로 제한합니다. 시간 O(N+Q log N), 공간 O(N)입니다.'
WHERE NOT EXISTS (SELECT 1 FROM judge_problems WHERE id = 'coala-bench-row');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
SELECT
    'coala-repair-kit', '동물집 수리 도구 꾸러미',
    '수리 꾸러미마다 나사와 경첩이 일정 개수 들어 있습니다. 목표 개수 이상의 나사와 경첩을 구하기 위해 여러 꾸러미를 고를 수 있습니다. 각 꾸러미는 한 번만 살 수 있고 둘 다 목표 이상이면 남아도 됩니다.

## 입력

첫 줄에 꾸러미 수 N, 필요한 나사 수 A와 경첩 수 B가 주어집니다. 다음 N줄에 꾸러미에 든 나사 수, 경첩 수, 가격이 주어집니다. 1 ≤ N ≤ 15, 0 ≤ A,B ≤ 10⁷이고 꾸러미의 부품 수와 가격은 모두 0 이상 10⁷ 이하입니다.

## 출력

조건을 만족하는 최소 비용을 출력하세요. 불가능하면 -1을 출력하세요.',
    '{"samples":[{"input":"4 5 4\n5 0 10\n0 4 8\n4 4 12\n1 1 2\n","output":"14\n"},{"input":"2 0 0\n2 3 5\n1 0 4\n","output":"0\n"}]}',
    '{"tests":[{"input":"1 5 0\n4 3 0\n","output":"-1\n"},{"input":"1 1 2\n1 2 0\n","output":"0\n"},{"input":"3 8 9\n8 0 3\n6 7 2\n0 2 1\n","output":"6\n"},{"input":"15 15 15\n1 1 6\n1 1 6\n1 1 6\n1 1 6\n1 1 6\n1 1 6\n1 1 6\n1 1 6\n1 1 6\n1 1 6\n1 1 6\n1 1 6\n1 1 6\n1 1 6\n1 1 6\n","output":"90\n"}]}',
    TRUE, 0, 'backtracking', 1,
    '작은 입력에서 포함 여부를 모두 탐색하기',
    '꾸러미마다 산다와 사지 않는다 두 선택으로 경우를 나눌 수 있습니다.',
    '각 꾸러미를 살지 여부를 비트마스크로 전부 열거합니다. 부분집합마다 나사, 경첩, 비용을 구하고 조건을 통과한 후보의 최소 비용을 기록합니다. O(N·2ᴺ)이며 재귀에서 누적값을 넘기면 O(2ᴺ)에도 풀 수 있습니다.'
WHERE NOT EXISTS (SELECT 1 FROM judge_problems WHERE id = 'coala-repair-kit');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
SELECT
    'coala-palette-bands', '천 염색 색띠 조합',
    '천에 색띠 N줄을 차례대로 놓습니다. 한 줄에는 제공된 세 농도 중 하나만 쓸 수 있습니다. 서로 이웃한 두 줄의 농도는 달라야 합니다. 전체 농도의 합이 정확히 T가 되는 조합 수를 구하세요.

## 입력

첫 줄에 줄 수 N, 목표 합 T가 주어집니다. 다음 N줄에 각 줄에서 가능한 서로 다른 농도 세 개가 주어집니다. 1 ≤ N ≤ 11, 0 ≤ T ≤ 99이며 각 농도는 0 이상 9 이하입니다.

## 출력

조건을 만족하는 조합 수를 출력하세요.',
    '{"samples":[{"input":"3 5\n0 1 3\n2 1 4\n1 3 0\n","output":"4\n"},{"input":"2 2\n1 2 3\n1 4 5\n","output":"0\n"}]}',
    '{"tests":[{"input":"1 0\n0 5 9\n","output":"1\n"},{"input":"4 4\n0 1 2\n2 3 4\n0 1 4\n0 1 7\n","output":"4\n"},{"input":"11 15\n0 1 4\n0 1 4\n0 1 4\n0 1 4\n0 1 4\n0 1 4\n0 1 4\n0 1 4\n0 1 4\n0 1 4\n0 1 4\n","output":"212\n"}]}',
    TRUE, 0, 'backtracking', 6,
    '이웃 제약과 남은 합으로 탐색 가지치기하기',
    '직전 농도와 같거나 현재 합이 목표를 넘는 선택은 더 탐색할 필요가 없습니다.',
    '현재 줄 번호, 직전 농도, 지금까지의 합을 넘기며 DFS를 합니다. 직전 농도와 같은 선택을 건너뜁니다. 모든 값이 음이 아니므로 합이 T를 넘으면 중단합니다. 남은 줄의 최솟값과 최댓값을 더해 도달할 수 있는 범위로도 가지치기할 수 있습니다. 최악 시간 O(3ᴺ)입니다.'
WHERE NOT EXISTS (SELECT 1 FROM judge_problems WHERE id = 'coala-palette-bands');

INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
SELECT
    'coala-stage-slots', '거리 음악회 시간 배치',
    '팀 N개가 거리 음악회에 참가합니다. 팀마다 공연 시간대를 하나씩 배정하고 어떤 시간대에도 두 팀을 배정할 수 없습니다. 팀과 시간대의 조합마다 예상 점수가 주어지며 값이 -1이면 그 팀은 해당 시간에 공연할 수 없습니다.

## 입력

첫 줄에 팀 수 N과 시간대 수 M이 주어집니다. 다음 N줄에 각 팀이 시간대 1부터 M까지 배정될 때의 점수가 차례로 주어집니다. 1 ≤ N ≤ M ≤ 9이며 점수는 -1 또는 0 이상 10⁹ 이하입니다.

## 출력

모든 팀을 배정했을 때 최대 합계 점수와 그 점수를 얻는 서로 다른 배치 수를 출력하세요. 배정이 불가능하면 -1 0을 출력하세요. 어느 팀의 배정 시간대가 다르면 다른 배치입니다.',
    '{"samples":[{"input":"3 4\n3 -1 5 0\n3 0 5 -1\n-1 3 1 0\n","output":"11 2\n"},{"input":"2 2\n2 -1\n4 -1\n","output":"-1 0\n"}]}',
    '{"tests":[{"input":"1 2\n0 0\n","output":"0 2\n"},{"input":"3 3\n0 0 0\n0 0 0\n0 0 0\n","output":"0 6\n"},{"input":"3 4\n-1 9 0 0\n8 9 0 -1\n-1 -1 2 0\n","outpu'
        || 't":"19 1\n"},{"input":"9 9\n1000000000 1000000000 1000000000 1000000000 1000000000 1000000000 1000000000 1000000000 1000000000\n1000000000 1000000000 1000000000'
        || ' 1000000000 1000000000 1000000000 1000000000 1000000000 1000000000\n1000000000 1000000000 1000000000 1000000000 1000000000 1000000000 1000000000 1000000000 1000'
        || '000000\n1000000000 1000000000 1000000000 1000000000 1000000000 1000000000 1000000000 1000000000 1000000000\n1000000000 1000000000 1000000000 1000000000 10000000'
        || '00 1000000000 1000000000 1000000000 1000000000\n1000000000 1000000000 1000000000 1000000000 1000000000 1000000000 1000000000 1000000000 1000000000\n1000000000 1'
        || '000000000 1000000000 1000000000 1000000000 1000000000 1000000000 1000000000 1000000000\n1000000000 1000000000 1000000000 1000000000 1000000000 1000000000 100000'
        || '0000 1000000000 1000000000\n1000000000 1000000000 1000000000 1000000000 1000000000 1000000000 1000000000 1000000000 1000000000\n","output":"9000000000 362880\n"'
        || '}]}',
    TRUE, 0, 'backtracking', 11,
    '선택 충돌을 기록하고 최적 배치 수까지 세기',
    '사용한 시간대를 비트마스크로 기록하고, 점수가 현재 최고와 같을 때도 개수를 더하세요.',
    '팀을 하나씩 처리하며 공연할 수 있는 미사용 시간대를 선택해 DFS를 합니다. 끝까지 배정했을 때 더 높은 점수면 배치 수를 1로 초기화하고, 같으면 1을 더합니다. 미배정 팀별 가능한 최고점을 더한 상한이 현재 최고보다 작을 때만 탐색을 멈출 수 있습니다. 최악에는 M개의 시간대에서 N개를 순서 있게 고르는 경우를 모두 방문합니다.'
WHERE NOT EXISTS (SELECT 1 FROM judge_problems WHERE id = 'coala-stage-slots');
