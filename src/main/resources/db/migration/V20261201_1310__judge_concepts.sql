-- Generated from scripts/judge_curriculum/taxonomy.py.
CREATE TABLE judge_concepts (
    id VARCHAR(40) PRIMARY KEY,
    title VARCHAR(80) NOT NULL,
    kind VARCHAR(16) NOT NULL CHECK (kind IN ('ALGORITHM', 'DATA_STRUCTURE'))
);

CREATE TABLE judge_problem_concepts (
    problem_id VARCHAR(80) NOT NULL REFERENCES judge_problems(id) ON DELETE CASCADE,
    concept_id VARCHAR(40) NOT NULL REFERENCES judge_concepts(id),
    PRIMARY KEY (problem_id, concept_id)
);

CREATE INDEX idx_judge_problem_concepts_concept ON judge_problem_concepts(concept_id, problem_id);

INSERT INTO judge_concepts (id, title, kind) VALUES
    ('simulation', '시뮬레이션', 'ALGORITHM'),
    ('event-sweep', '이벤트 정렬', 'ALGORITHM'),
    ('cycle-skipping', '주기 찾기', 'ALGORITHM'),
    ('string-parsing', '문자열 파싱', 'ALGORITHM'),
    ('frequency', '빈도 집계', 'ALGORITHM'),
    ('kmp', 'KMP', 'ALGORITHM'),
    ('aho-corasick', '아호 코라식', 'ALGORITHM'),
    ('suffix-array', '접미사 배열', 'ALGORITHM'),
    ('z-function', 'Z 알고리즘', 'ALGORITHM'),
    ('sorting', '정렬', 'ALGORITHM'),
    ('binary-search', '이분 탐색', 'ALGORITHM'),
    ('parametric-search', '매개변수 탐색', 'ALGORITHM'),
    ('coordinate-compression', '좌표 압축', 'ALGORITHM'),
    ('prefix-sum', '누적합', 'ALGORITHM'),
    ('two-pointers', '투 포인터', 'ALGORITHM'),
    ('sliding-window', '슬라이딩 윈도우', 'ALGORITHM'),
    ('divide-conquer', '분할 정복', 'ALGORITHM'),
    ('greedy', '그리디', 'ALGORITHM'),
    ('bfs', '너비 우선 탐색', 'ALGORITHM'),
    ('dfs', '깊이 우선 탐색', 'ALGORITHM'),
    ('topological-sort', '위상 정렬', 'ALGORITHM'),
    ('scc', '강한 연결 요소', 'ALGORITHM'),
    ('state-space-search', '상태 공간 탐색', 'ALGORITHM'),
    ('dijkstra', '다익스트라', 'ALGORITHM'),
    ('zero-one-bfs', '0-1 BFS', 'ALGORITHM'),
    ('bellman-ford', '벨만 포드', 'ALGORITHM'),
    ('floyd-warshall', '플로이드 워셜', 'ALGORITHM'),
    ('dynamic-programming', '동적 계획법', 'ALGORITHM'),
    ('knapsack', '배낭 DP', 'ALGORITHM'),
    ('interval-dp', '구간 DP', 'ALGORITHM'),
    ('bitmask-dp', '비트마스크 DP', 'ALGORITHM'),
    ('tree-dp', '트리 DP', 'ALGORITHM'),
    ('binary-lifting', '이진 리프팅', 'ALGORITHM'),
    ('offline-queries', '오프라인 질의', 'ALGORITHM'),
    ('mst', '최소 신장 트리', 'ALGORITHM'),
    ('difference-array', '차분 배열', 'ALGORITHM'),
    ('lazy-propagation', '느린 전파', 'ALGORITHM'),
    ('exhaustive', '완전 탐색', 'ALGORITHM'),
    ('backtracking', '백트래킹', 'ALGORITHM'),
    ('pruning', '가지치기', 'ALGORITHM'),
    ('meet-in-the-middle', '중간에서 만나기', 'ALGORITHM'),
    ('sweep-line', '스위프 라인', 'ALGORITHM'),
    ('array', '배열', 'DATA_STRUCTURE'),
    ('matrix', '격자·행렬', 'DATA_STRUCTURE'),
    ('hash-map', '해시 맵', 'DATA_STRUCTURE'),
    ('hash-set', '해시 집합', 'DATA_STRUCTURE'),
    ('stack', '스택', 'DATA_STRUCTURE'),
    ('queue', '큐', 'DATA_STRUCTURE'),
    ('deque', '덱', 'DATA_STRUCTURE'),
    ('monotonic-stack', '단조 스택', 'DATA_STRUCTURE'),
    ('monotonic-deque', '단조 덱', 'DATA_STRUCTURE'),
    ('heap', '힙', 'DATA_STRUCTURE'),
    ('graph', '그래프', 'DATA_STRUCTURE'),
    ('tree', '트리', 'DATA_STRUCTURE'),
    ('disjoint-set', '유니온 파인드', 'DATA_STRUCTURE'),
    ('trie', '트라이', 'DATA_STRUCTURE'),
    ('fenwick-tree', '펜윅 트리', 'DATA_STRUCTURE'),
    ('segment-tree', '세그먼트 트리', 'DATA_STRUCTURE'),
    ('bitmask', '비트마스크', 'DATA_STRUCTURE');

INSERT INTO judge_problem_concepts (problem_id, concept_id)
SELECT p.id, c.id FROM judge_problems p CROSS JOIN judge_concepts c
WHERE p.id = 'coala-tool-cabinet' AND p.track_id IS NOT NULL AND c.id IN ('simulation');

INSERT INTO judge_problem_concepts (problem_id, concept_id)
SELECT p.id, c.id FROM judge_problems p CROSS JOIN judge_concepts c
WHERE p.id = 'coala-beacon-switch' AND p.track_id IS NOT NULL AND c.id IN ('simulation');

INSERT INTO judge_problem_concepts (problem_id, concept_id)
SELECT p.id, c.id FROM judge_problems p CROSS JOIN judge_concepts c
WHERE p.id = 'coala-ice-transfer' AND p.track_id IS NOT NULL AND c.id IN ('simulation');

INSERT INTO judge_problem_concepts (problem_id, concept_id)
SELECT p.id, c.id FROM judge_problems p CROSS JOIN judge_concepts c
WHERE p.id = 'coala-sticker-stock' AND p.track_id IS NOT NULL AND c.id IN ('hash-map', 'frequency');

INSERT INTO judge_problem_concepts (problem_id, concept_id)
SELECT p.id, c.id FROM judge_problems p CROSS JOIN judge_concepts c
WHERE p.id = 'coala-bag-of-glyphs' AND p.track_id IS NOT NULL AND c.id IN ('sorting', 'hash-map');

INSERT INTO judge_problem_concepts (problem_id, concept_id)
SELECT p.id, c.id FROM judge_problems p CROSS JOIN judge_concepts c
WHERE p.id = 'coala-tile-ring' AND p.track_id IS NOT NULL AND c.id IN ('kmp', 'hash-set');

INSERT INTO judge_problem_concepts (problem_id, concept_id)
SELECT p.id, c.id FROM judge_problems p CROSS JOIN judge_concepts c
WHERE p.id = 'coala-stamp-undo' AND p.track_id IS NOT NULL AND c.id IN ('stack');

INSERT INTO judge_problem_concepts (problem_id, concept_id)
SELECT p.id, c.id FROM judge_problems p CROSS JOIN judge_concepts c
WHERE p.id = 'coala-print-carousel' AND p.track_id IS NOT NULL AND c.id IN ('queue', 'simulation');

INSERT INTO judge_problem_concepts (problem_id, concept_id)
SELECT p.id, c.id FROM judge_problems p CROSS JOIN judge_concepts c
WHERE p.id = 'coala-cooldown-clock' AND p.track_id IS NOT NULL AND c.id IN ('monotonic-stack');

INSERT INTO judge_problem_concepts (problem_id, concept_id)
SELECT p.id, c.id FROM judge_problems p CROSS JOIN judge_concepts c
WHERE p.id = 'coala-poster-order' AND p.track_id IS NOT NULL AND c.id IN ('sorting');

INSERT INTO judge_problem_concepts (problem_id, concept_id)
SELECT p.id, c.id FROM judge_problems p CROSS JOIN judge_concepts c
WHERE p.id = 'coala-sensor-slots' AND p.track_id IS NOT NULL AND c.id IN ('binary-search', 'array');

INSERT INTO judge_problem_concepts (problem_id, concept_id)
SELECT p.id, c.id FROM judge_problems p CROSS JOIN judge_concepts c
WHERE p.id = 'coala-film-packets' AND p.track_id IS NOT NULL AND c.id IN ('parametric-search', 'greedy');

INSERT INTO judge_problem_concepts (problem_id, concept_id)
SELECT p.id, c.id FROM judge_problems p CROSS JOIN judge_concepts c
WHERE p.id = 'coala-water-ledger' AND p.track_id IS NOT NULL AND c.id IN ('prefix-sum', 'array');

INSERT INTO judge_problem_concepts (problem_id, concept_id)
SELECT p.id, c.id FROM judge_problems p CROSS JOIN judge_concepts c
WHERE p.id = 'coala-night-watch' AND p.track_id IS NOT NULL AND c.id IN ('sliding-window', 'array');

INSERT INTO judge_problem_concepts (problem_id, concept_id)
SELECT p.id, c.id FROM judge_problems p CROSS JOIN judge_concepts c
WHERE p.id = 'coala-booth-pass' AND p.track_id IS NOT NULL AND c.id IN ('sliding-window', 'two-pointers', 'hash-map');

INSERT INTO judge_problem_concepts (problem_id, concept_id)
SELECT p.id, c.id FROM judge_problems p CROSS JOIN judge_concepts c
WHERE p.id = 'coala-demo-table' AND p.track_id IS NOT NULL AND c.id IN ('greedy', 'sorting');

INSERT INTO judge_problem_concepts (problem_id, concept_id)
SELECT p.id, c.id FROM judge_problems p CROSS JOIN judge_concepts c
WHERE p.id = 'coala-camera-pool' AND p.track_id IS NOT NULL AND c.id IN ('heap', 'sorting');

INSERT INTO judge_problem_concepts (problem_id, concept_id)
SELECT p.id, c.id FROM judge_problems p CROSS JOIN judge_concepts c
WHERE p.id = 'coala-press-deadline' AND p.track_id IS NOT NULL AND c.id IN ('heap', 'greedy');

INSERT INTO judge_problem_concepts (problem_id, concept_id)
SELECT p.id, c.id FROM judge_problems p CROSS JOIN judge_concepts c
WHERE p.id = 'coala-lichen-patches' AND p.track_id IS NOT NULL AND c.id IN ('dfs', 'matrix');

INSERT INTO judge_problem_concepts (problem_id, concept_id)
SELECT p.id, c.id FROM judge_problems p CROSS JOIN judge_concepts c
WHERE p.id = 'coala-lantern-reach' AND p.track_id IS NOT NULL AND c.id IN ('bfs', 'queue', 'matrix');

INSERT INTO judge_problem_concepts (problem_id, concept_id)
SELECT p.id, c.id FROM judge_problems p CROSS JOIN judge_concepts c
WHERE p.id = 'coala-rover-charge' AND p.track_id IS NOT NULL AND c.id IN ('bfs', 'state-space-search', 'queue', 'matrix');

INSERT INTO judge_problem_concepts (problem_id, concept_id)
SELECT p.id, c.id FROM judge_problems p CROSS JOIN judge_concepts c
WHERE p.id = 'coala-courier-travel' AND p.track_id IS NOT NULL AND c.id IN ('dijkstra', 'graph', 'heap');

INSERT INTO judge_problem_concepts (problem_id, concept_id)
SELECT p.id, c.id FROM judge_problems p CROSS JOIN judge_concepts c
WHERE p.id = 'coala-ferry-voucher' AND p.track_id IS NOT NULL AND c.id IN ('dijkstra', 'state-space-search', 'graph', 'heap');

INSERT INTO judge_problem_concepts (problem_id, concept_id)
SELECT p.id, c.id FROM judge_problems p CROSS JOIN judge_concepts c
WHERE p.id = 'coala-rail-levers' AND p.track_id IS NOT NULL AND c.id IN ('zero-one-bfs', 'deque', 'matrix');

INSERT INTO judge_problem_concepts (problem_id, concept_id)
SELECT p.id, c.id FROM judge_problems p CROSS JOIN judge_concepts c
WHERE p.id = 'coala-drying-shelves' AND p.track_id IS NOT NULL AND c.id IN ('dynamic-programming', 'array');

INSERT INTO judge_problem_concepts (problem_id, concept_id)
SELECT p.id, c.id FROM judge_problems p CROSS JOIN judge_concepts c
WHERE p.id = 'coala-battery-fit' AND p.track_id IS NOT NULL AND c.id IN ('knapsack', 'array');

INSERT INTO judge_problem_concepts (problem_id, concept_id)
SELECT p.id, c.id FROM judge_problems p CROSS JOIN judge_concepts c
WHERE p.id = 'coala-studio-switch' AND p.track_id IS NOT NULL AND c.id IN ('dynamic-programming', 'array');

INSERT INTO judge_problem_concepts (problem_id, concept_id)
SELECT p.id, c.id FROM judge_problems p CROSS JOIN judge_concepts c
WHERE p.id = 'coala-canopy-cables' AND p.track_id IS NOT NULL AND c.id IN ('dfs', 'tree');

INSERT INTO judge_problem_concepts (problem_id, concept_id)
SELECT p.id, c.id FROM judge_problems p CROSS JOIN judge_concepts c
WHERE p.id = 'coala-tunnel-opening' AND p.track_id IS NOT NULL AND c.id IN ('disjoint-set');

INSERT INTO judge_problem_concepts (problem_id, concept_id)
SELECT p.id, c.id FROM judge_problems p CROSS JOIN judge_concepts c
WHERE p.id = 'coala-radio-dial' AND p.track_id IS NOT NULL AND c.id IN ('offline-queries', 'disjoint-set');

INSERT INTO judge_problem_concepts (problem_id, concept_id)
SELECT p.id, c.id FROM judge_problems p CROSS JOIN judge_concepts c
WHERE p.id = 'coala-shade-strip' AND p.track_id IS NOT NULL AND c.id IN ('difference-array', 'prefix-sum');

INSERT INTO judge_problem_concepts (problem_id, concept_id)
SELECT p.id, c.id FROM judge_problems p CROSS JOIN judge_concepts c
WHERE p.id = 'coala-locker-score' AND p.track_id IS NOT NULL AND c.id IN ('fenwick-tree');

INSERT INTO judge_problem_concepts (problem_id, concept_id)
SELECT p.id, c.id FROM judge_problems p CROSS JOIN judge_concepts c
WHERE p.id = 'coala-bench-row' AND p.track_id IS NOT NULL AND c.id IN ('segment-tree');

INSERT INTO judge_problem_concepts (problem_id, concept_id)
SELECT p.id, c.id FROM judge_problems p CROSS JOIN judge_concepts c
WHERE p.id = 'coala-repair-kit' AND p.track_id IS NOT NULL AND c.id IN ('exhaustive', 'bitmask');

INSERT INTO judge_problem_concepts (problem_id, concept_id)
SELECT p.id, c.id FROM judge_problems p CROSS JOIN judge_concepts c
WHERE p.id = 'coala-palette-bands' AND p.track_id IS NOT NULL AND c.id IN ('backtracking', 'pruning');

INSERT INTO judge_problem_concepts (problem_id, concept_id)
SELECT p.id, c.id FROM judge_problems p CROSS JOIN judge_concepts c
WHERE p.id = 'coala-stage-slots' AND p.track_id IS NOT NULL AND c.id IN ('backtracking', 'pruning', 'bitmask');
