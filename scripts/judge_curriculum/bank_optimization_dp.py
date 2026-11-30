"""Original dynamic programming exercises across sequence, grid, and subset states."""

from functools import cache
from itertools import combinations, permutations
from math import inf

from .authoring import BankPack
from .bank_optimization_common import publish, vocabulary_count


MOD = 1_000_000_007
SEQUENCE = (
    ("seal", "짝수 도착표", "2칸 이동은 도착표 번호가 짝수일 때만 가능합니다.", 2,
     lambda cells, i, j: cells[j][1] % 2 == 0),
    ("cargo", "중간 합 확인", "3칸 이동은 건너뛸 위치들의 기록값 합이 0 이상일 때만 가능합니다.", 3,
     lambda cells, i, j: sum(w for w, _ in cells[i + 1:j]) >= 0),
    ("turn", "대조 도장", "2칸 이동은 출발표 번호와 도착표 번호가 다를 때만 가능합니다.", 2,
     lambda cells, i, j: cells[i][1] != cells[j][1]),
    ("trace", "마지막 표식 대조", "3칸 이동은 바로 앞 칸의 표 번호와 도착표 번호가 같을 때만 가능합니다.", 3,
     lambda cells, i, j: cells[j - 1][1] == cells[j][1]),
    ("rise", "더 높은 도착점", "4칸 이동은 도착 위치의 기록값이 출발 위치의 기록값보다 클 때만 가능합니다.", 4,
     lambda cells, i, j: cells[j][0] > cells[i][0]),
)
GRID = (
    ("glow", "대각 등화", "대각으로 한 칸 아래, 한 칸 오른쪽으로 갈 수 있습니다. 도착 표시가 1이어야 합니다.", (1, 1),
     lambda cells, a, b: cells[b][1] == 1),
    ("bridge", "가로 건너판", "같은 줄에서 오른쪽으로 두 칸 갈 수 있습니다. 출발 표시가 1이어야 합니다.", (0, 2),
     lambda cells, a, b: cells[a][1] == 1),
    ("lift", "세로 승강판", "같은 열에서 아래로 두 칸 갈 수 있습니다. 양 끝의 표시가 같아야 합니다.", (2, 0),
     lambda cells, a, b: cells[a][1] == cells[b][1]),
    ("hinge", "굽은 이송판", "한 칸 아래, 두 칸 오른쪽인 곳으로 갈 수 있습니다. 도착값이 출발값보다 작아야 합니다.", (1, 2),
     lambda cells, a, b: cells[b][0] < cells[a][0]),
    ("chute", "경사 통로", "두 칸 아래, 한 칸 오른쪽인 곳으로 갈 수 있습니다. 출발과 도착 표시가 모두 0이어야 합니다.", (2, 1),
     lambda cells, a, b: cells[a][1] == cells[b][1] == 0),
)
PACKING = (
    ("moist", "습도 보정", "첫 소모량은 a+b, 둘째 소모량은 c, 효과는 d입니다.",
     lambda a, b, c, d: (a + b, c, d)),
    ("parallel", "겹 부품 소모", "첫 소모량은 max(a,b), 둘째 소모량은 a+c, 효과는 d-b입니다.",
     lambda a, b, c, d: (max(a, b), a + c, d - b)),
    ("salvage", "되돌림 공정", "첫 소모량은 max(1,a-c), 둘째 소모량은 b+c, 효과는 d+c입니다.",
     lambda a, b, c, d: (max(1, a-c), b+c, d+c)),
    ("sleeve", "외피 교체", "첫 소모량은 a+c, 둘째 소모량은 max(b,c), 효과는 d+a-b입니다.",
     lambda a, b, c, d: (a+c, max(b,c), d+a-b)),
    ("double", "쌍 배선 선택", "첫 소모량은 b+c, 둘째 소모량은 a, 효과는 d가 양수일 때 2d이고 나머지는 d입니다.",
     lambda a, b, c, d: (b+c, a, 2*d if d > 0 else d)),
)
BLOCKS = (
    ("depth", "수심 폭", "묶음의 비용은 묶음 내 최댓값과 최솟값 차이의 제곱에 1을 더한 값입니다.",
     lambda block: 1 + (max(block)-min(block))**2),
    ("balance", "균형 합", "묶음의 비용은 묶음 안 모든 값의 합의 절댓값에 구간 길이를 더한 값입니다.",
     lambda block: abs(sum(block))+len(block)),
    ("ends", "두 끝 경보", "묶음의 비용은 첫 값과 마지막 값 차이의 절댓값에 구간 길이의 제곱을 더한 값입니다.",
     lambda block: abs(block[0]-block[-1])+len(block)**2),
    ("signal", "반전 신호", "묶음의 비용은 앞에서 둘씩 비교할 때 부호나 0 여부가 달라지는 횟수에 1을 더한 값입니다. 인접 쌍 모두를 확인합니다.",
     lambda block: 1+sum((a > 0)-(a < 0) != (b > 0)-(b < 0) for a, b in zip(block, block[1:]))),
    ("edge", "돌출 누적", "묶음의 비용은 묶음 내 최댓값의 절댓값에 첫 값의 절댓값과 1을 더한 값입니다.",
     lambda block: 1+abs(max(block))+abs(block[0])),
)
TREE = (
    ("not-same", "동색 배선", "두 끝을 모두 고르면 두 표시가 같아서는 안 됩니다.", lambda x, y: x != y),
    ("barrier", "짝수 링크", "두 끝을 모두 고르면 두 표시를 더한 값이 3 이하여야 합니다.", lambda x, y: x+y <= 3),
    ("double-close", "고밀도 설비", "두 끝의 표시가 모두 2 이상이면 동시에 고를 수 없습니다.", lambda x, y: x < 2 or y < 2),
    ("split", "분리 배치", "두 끝을 모두 고르면 두 표시 차이의 절댓값이 2 이상이어야 합니다.", lambda x, y: abs(x-y) >= 2),
)
ORDER = (
    ("capsule", "밀봉 고리", "바로 앞 작업의 표시와 다음 작업의 표시가 다르면 전환 비용 2가 듭니다.",
     lambda a, b: 2 * (a != b)),
    ("window", "채집 창", "바로 앞 작업의 표시가 다음 표시보다 낮으면 그 차이가 전환 비용입니다. 나머지 전환 비용은 0입니다.",
     lambda a, b: max(0, b-a)),
    ("depot", "재고 점검", "두 표시의 합이 홀수이면 합의 두 배가 전환 비용입니다. 짝수이면 전환 비용은 0입니다.",
     lambda a, b: 2*(a+b) if (a+b) % 2 else 0),
    ("arch", "완충 칸", "두 표시 차이의 절댓값이 2 미만이면 전환 비용이 1, 나머지는 그 차이의 제곱입니다.",
     lambda a, b: 1 if abs(a-b) < 2 else (a-b)**2),
    ("alcove", "회전 빈", "다음 표시가 0이면 전환 비용이 없습니다. 아니면 두 표시의 곱에 1을 더한 비용이 듭니다.",
     lambda a, b: 0 if b == 0 else a*b+1),
)


def best_with_count(store, key, value, ways, prefer=max):
    if key not in store or prefer(value, store[key][0]) == value and store[key][0] != value:
        store[key] = value, ways
    elif store[key][0] == value:
        store[key] = value, (store[key][1] + ways) % MOD


def sequence_design(level, variant):
    _, _, _, long_step, can_jump = SEQUENCE[variant]

    def solver(header, data):
        n, target = header
        cells = [(0, 0)] + data
        table = [{} for _ in range(n + 1)]
        table[0][0] = (0, 1)
        prefer = min if level == 2 else max
        for i in range(n):
            for j in (i+1, i+long_step):
                if j > n or j > i+1 and not can_jump(cells, i, j):
                    continue
                for used, (score, count) in table[i].items():
                    k = used + (j > i+1) if level == 3 else 0
                    if k <= target:
                        best_with_count(table[j], k, score+cells[j][0], count, prefer)
        state = table[n].get(target if level == 3 else 0)
        if state is None:
            return "NONE"
        return state if level == 2 else state[0]

    def oracle(header, data):
        n, target = header
        cells = [(0, 0)] + data

        def walk(path, k):
            pos = path[-1]
            if pos == n:
                if level != 3 or k == target:
                    yield sum(cells[i][0] for i in path[1:])
                return
            yield from walk(path + [pos+1], k)
            nxt = pos + long_step
            if nxt <= n and can_jump(cells, pos, nxt):
                yield from walk(path + [nxt], k+1)

        scores = list(walk([0], 0))
        if not scores:
            return "NONE"
        if level == 2:
            val = min(scores)
            return (val, scores.count(val) % MOD)
        return max(scores)

    def cases(rng, n):
        return (n, rng.randrange(min(n, 4)+1) if level == 3 else 0), [
            (rng.randint(-9, 12), rng.randrange(4)) for _ in range(n)]

    return solver, oracle, cases


def grid_design(level, variant):
    _, _, _, extra, valid = GRID[variant]

    def jumps(h, w, data, y, x):
        for dy, dx in ((1, 0), (0, 1), extra):
            a, b = y+dy, x+dx
            special = (dy, dx) == extra
            if a < h and b < w and (not special or valid(data, y*w+x, a*w+b)):
                yield a*w+b, special

    def solver(header, data):
        h, w, k = header
        table = [{} for _ in data]
        table[0][0] = (data[0][0], 1)
        for i in range(h*w):
            for j, special in jumps(h, w, data, *divmod(i, w)):
                for used, (score, count) in table[i].items():
                    nxt = used + special if level != 4 else 0
                    if nxt > k:
                        continue
                    value = 0 if level == 5 else score + data[j][0]
                    best_with_count(table[j], nxt, value, count)
        if level == 4:
            return table[-1][0][0]
        if level == 5:
            return table[-1].get(k, (0, 0))[1]
        best = max(score for score, _ in table[-1].values())
        return (best, sum(ways for score, ways in table[-1].values() if score == best) % MOD)

    def oracle(header, data):
        h, w, k = header
        values = []

        def search(i, path, used):
            if i == len(data)-1:
                if level == 4 or level == 5 and used == k or level == 6 and used <= k:
                    values.append(sum(data[j][0] for j in path))
                return
            for nxt, special in jumps(h, w, data, *divmod(i, w)):
                search(nxt, (*path, nxt), used+special)

        search(0, (0,), 0)
        if level == 4:
            return max(values)
        if level == 5:
            return len(values) % MOD
        val = max(values)
        return (val, values.count(val) % MOD)

    def cases(rng, n):
        h = 1 if n == 1 else rng.randrange(2, 4)
        w = 1 if n == 1 else rng.randrange(2, 5)
        if n > 12:
            h = w = 24
        return (h, w, rng.randrange(5) if level != 4 else 0), [
            (rng.randint(-9, 9), rng.randrange(2)) for _ in range(h*w)]

    return solver, oracle, cases


def packing_design(level, variant):
    _, _, _, costs = PACKING[variant]

    def solver(header, data):
        _, capacity, second = header
        table = {(0, 0): (0, 1)}
        for row in data:
            primary, secondary, score = costs(*row)
            for (x, y), (value, count) in table.copy().items():
                nxt_y = y + secondary if level == 9 else 0
                nxt = (x+primary, nxt_y)
                if nxt[0] <= capacity and nxt_y <= second:
                    best_with_count(table, nxt, (0 if level == 8 else value+score), count)
        if level == 8:
            return table.get((capacity, 0), (0, 0))[1]
        val = max(value for value, _ in table.values())
        if level == 7:
            return val
        return (val, sum(count for value, count in table.values() if value == val) % MOD)

    def oracle(header, data):
        _, capacity, second = header
        values = [costs(*row) for row in data]
        scores = []
        for k in range(len(values)+1):
            for subset in combinations(values, k):
                p = sum(a for a, _, _ in subset)
                q = sum(b for _, b, _ in subset)
                if (p == capacity if level == 8 else p <= capacity) and (level != 9 or q <= second):
                    scores.append(sum(c for _, _, c in subset))
        if level == 8:
            return len(scores) % MOD
        best = max(scores)
        return best if level == 7 else (best, scores.count(best) % MOD)

    def cases(rng, n):
        return (n, rng.randrange(1, 18), rng.randrange(18) if level == 9 else 0), [
            (rng.randrange(1, 7), rng.randrange(1, 6), rng.randrange(7), rng.randrange(-8, 15))
            for _ in range(n)
        ]

    return solver, oracle, cases


def segmentation(level, variant):
    _, _, _, cost = BLOCKS[variant]

    def solver(header, data):
        n, width, k = header
        values = [val for val, in data]
        table = [{} for _ in range(n+1)]
        table[0][0] = (0, 1)
        for end in range(1, n+1):
            for start in range(max(0, end-width), end):
                signal = cost(values[start:end])
                for count, (value, ways) in table[start].items():
                    next_count = count+1 if level != 10 else 0
                    if next_count <= k:
                        candidate = max(signal, value) if level == 11 else signal+value
                        best_with_count(table[end], next_count, candidate, ways, min)
        res = table[n].get(k if level != 10 else 0)
        if res is None:
            return "NONE"
        return res if level == 12 else res[0]

    def oracle(header, data):
        n, width, k = header
        values = [val for val, in data]
        totals = []
        for cuts in range(1 << (n-1)):
            points = [0] + [j+1 for j in range(n-1) if cuts & (1 << j)] + [n]
            if level != 10 and len(points)-1 != k:
                continue
            if any(b-a > width for a, b in zip(points, points[1:])):
                continue
            parts = [cost(values[a:b]) for a, b in zip(points, points[1:])]
            totals.append(max(parts) if level == 11 else sum(parts))
        if not totals:
            return "NONE"
        best = min(totals)
        return (best, totals.count(best) % MOD) if level == 12 else best

    def cases(rng, n):
        return (n, rng.randrange(1, min(n+1, 13)), rng.randrange(1, min(n+1, 19)) if level != 10 else 0), [
            (rng.randint(-9, 9),) for _ in range(n)]

    return solver, oracle, cases


def tree_design(level, variant):
    _, _, _, acceptable = TREE[variant]

    def solver(header, data):
        n, k = header
        children = [[] for _ in range(n)]
        for i, (p, _, _) in enumerate(data[1:], 1):
            children[p].append(i)
        scores = [None] * n
        for i in reversed(range(n)):
            _, weight, label = data[i]
            state = ({0: 0}, {1: weight} if k else {})
            for child in children[i]:
                joined = ({}, {})
                for selected in (0, 1):
                    for other in (0, 1):
                        if selected and other and not acceptable(label, data[child][2]):
                            continue
                        for a, val in state[selected].items():
                            for b, below in scores[child][other].items():
                                if a+b <= k:
                                    merged = joined[selected]
                                    merged[a+b] = max(merged.get(a+b, -inf), val+below)
                state = joined
            scores[i] = state
        result = max(scores[0][0].get(k, -inf), scores[0][1].get(k, -inf))
        return "NONE" if result == -inf else result

    def oracle(header, data):
        n, k = header
        values = []
        for subset in combinations(range(n), k):
            selected = set(subset)
            if any(j and p in selected and not acceptable(flag, data[p][2])
                   for j in selected for p, _, flag in [data[j]]):
                continue
            values.append(sum(data[j][1] for j in selected))
        return max(values) if values else "NONE"

    def cases(rng, n):
        data = [(0, rng.randint(-9, 9), rng.randrange(4))]
        for j in range(1, n):
            data.append((rng.randrange(j), rng.randint(-12, 22), rng.randrange(4)))
        return (n, rng.randrange(min(n+1, 17))), data

    return solver, oracle, cases


def order_design(level, variant):
    _, _, _, penalty = ORDER[variant]

    def solver(header, data):
        n, k = header

        @cache
        def visit(mask, previous, waivers):
            i = mask.bit_count()
            if i == n:
                return (0, 1) if waivers == k else (inf, 0)
            best, count = inf, 0
            for j, (base, repeat, label) in enumerate(data):
                if mask & (1 << j):
                    continue
                travel = penalty(data[previous][2], label) if previous != n else 0
                nxt = mask | (1 << j)
                for waive in range(2 if level == 15 and previous != n and waivers < k and travel else 1):
                    total, ways = visit(nxt, j, waivers+waive)
                    cost = base+repeat*i+total+(0 if waive else travel)
                    if cost < best:
                        best, count = cost, ways
                    elif cost == best:
                        count = (count + ways) % MOD
            return best, count

        score, ways = visit(0, n, 0)
        if score == inf:
            return "NONE"
        return (score, ways) if level == 15 else score

    def oracle(header, data):
        n, k = header
        best, ways = inf, 0
        for perm in permutations(data):
            transitions = [penalty(a[2], b[2]) for a, b in zip(perm, perm[1:])]
            positive = [i for i, v in enumerate(transitions) if v > 0]
            if len(positive) < k:
                continue
            base = sum(row[0]+i*row[1] for i, row in enumerate(perm)) + sum(transitions)
            for waived in combinations(positive, k):
                score = base - sum(transitions[i] for i in waived)
                if score < best:
                    best, ways = score, 1
                elif score == best:
                    ways += 1
        if best == inf:
            return "NONE"
        return (best, ways % MOD) if level == 15 else best

    def cases(rng, n):
        n = min(n, 7) if n <= 12 else 10
        return (n, rng.randrange(min(n, 4)) if level == 15 else 0), [
            (rng.randrange(20), rng.randrange(10), rng.randrange(4)) for _ in range(n)]

    return solver, oracle, cases


STAGES = (
    ("bars", "접안로의 표본 발걸음", "dynamic-programming array", sequence_design, SEQUENCE,
     "지점 0에서 출발해 번호 N까지 전진합니다. 한 칸 이동은 항상 할 수 있습니다. 특별 이동의 조건은 별도로 주어집니다. 방문한 유효 지점의 기록값만 합산합니다. 번호 0의 기록값과 표 번호는 모두 0입니다.",
     "첫 줄은 지점 수 N과 0입니다. 다음 N줄은 번호 1부터 순서대로 기록값과 표 번호입니다. 1 ≤ N ≤ 160, 기록값의 절댓값은 100 이하, 표 번호는 0 이상 3 이하입니다.",
     "얻을 수 있는 가장 큰 합을 출력합니다.", "도착 지점이 같은 모든 경로를 점수 하나로 비교할 수 있습니다.",
     "번호를 오름차순으로 확인하며 각 위치에서 도달 가능한 한 칸 및 특별 이동을 갱신합니다. 도착점마다 최대 합만 유지합니다. O(N)입니다."),
    ("stove", "공방 배기 점검 순서", "dynamic-programming array", sequence_design, SEQUENCE,
     "배기 점검원은 0번에서 N번까지 앞쪽으로만 이동합니다. 한 칸 전진이 늘 가능하며, 조건에 맞으면 특별 이동을 할 수 있습니다. 밟은 지점에서 그 기록값만큼 비용이 가산됩니다. 0번 기록값과 표 번호는 0입니다.",
     "첫 줄은 N과 0입니다. 다음 N줄은 번호 1부터 순서대로 기록값과 표 번호입니다. 1 ≤ N ≤ 160, 기록값은 -100 이상 100 이하, 표 번호는 0 이상 3 이하입니다.",
     "최소 비용과 최소 비용 경로 수를 출력합니다. 경로 수는 1000000007로 나눈 나머지입니다.",
     "같은 최소 비용으로 도착한 경로는 수만 더해도 됩니다.",
     "각 지점에 최소 비용과 그 경로 수를 둡니다. 더 작은 비용이 오면 교체하고 같은 비용이면 개수를 더합니다. O(N)입니다."),
    ("voucher", "냉장 수레의 전진권", "dynamic-programming array", sequence_design, SEQUENCE,
     "0번에서 N번으로 냉장 수레를 보냅니다. 한 칸 전진에는 전진권이 들지 않고 특별 이동에는 한 장이 필요합니다. 반드시 K장을 써야 합니다. 들른 지점의 기록값을 합산하며 0번의 두 값은 모두 0입니다.",
     "첫 줄은 N K입니다. 다음 N줄은 1번부터 기록값과 표 번호입니다. 1 ≤ N ≤ 160, 0 ≤ K ≤ N, 기록값은 -100 이상 100 이하, 표 번호는 0 이상 3 이하입니다.",
     "전진권을 전부 쓴 경로에서 최대 합을 출력합니다. 그러한 경로가 없으면 NONE을 출력합니다.",
     "같은 곳에 있어도 전진권을 몇 장 썼는지에 따라 이후가 다릅니다.",
     "지점과 사용한 전진권 수를 상태로 둡니다. 한 칸 이동은 수를 유지하고 특별 이동은 1 증가시킵니다. O(N(K+1))입니다."),
    ("cinder", "재생석의 표면 수집", "dynamic-programming matrix", grid_design, GRID,
     "격자의 왼쪽 위에서 오른쪽 아래 끝으로 이동합니다. 보통은 오른쪽과 아래로 한 칸만 이동합니다. 장치를 쓰면 특별 이동이 열립니다. 장치는 횟수 제한이 없습니다. 시작과 끝을 포함해 착지한 칸의 기록값을 합산합니다.",
     "첫 줄에 높이 H, 너비 W, 0이 주어집니다. 다음 H×W줄은 위에서부터 행순으로 읽은 각 칸의 기록값과 표시입니다. 1 ≤ H,W ≤ 24, 표시가 0 또는 1이며 기록값은 -100 이상 100 이하입니다.",
     "최대 기록값 합을 출력합니다.", "도착 가능한 칸이 연속해서 앞쪽 행이나 열에 있어야 합니다.",
     "행 순서로 각 칸을 한 번 확인합니다. 최댓값에 다음 착지값을 더해 가능한 모든 칸을 갱신합니다. O(HW)입니다."),
    ("pins", "냉동 포장길의 사용 기록", "dynamic-programming matrix", grid_design, GRID,
     "격자 왼쪽 위에서 출발해 오른쪽 아래 칸까지 갑니다. 보통 이동은 오른쪽이나 아래로 한 칸입니다. 특별 이동을 K번 정확히 사용해야 합니다. 지나간 칸은 착지 순서가 다르면 다른 경로입니다.",
     "첫 줄은 H W K입니다. 다음 H×W줄에는 위에서부터 행순으로 칸마다 기록값과 표시가 주어집니다. 1 ≤ H,W ≤ 24, 0 ≤ K ≤ 10, 표시가 0 또는 1이고 기록값은 -100 이상 100 이하입니다.",
     "특별 이동을 정확히 K회 쓴 경로 수를 1000000007로 나눈 나머지를 출력합니다.",
     "현재 칸뿐 아니라 특별 이동을 사용한 횟수를 상태에 넣으세요.",
     "각 상태의 경로 수를 이용하여 보통 이동과 특별 이동을 각각 한 번 처리합니다. 전이마다 나머지를 취합니다. O(HW(K+1))입니다."),
    ("vault", "지하 온습도 센서 우회", "dynamic-programming matrix", grid_design, GRID,
     "왼쪽 위에서 시작하여 오른쪽 아래까지 방문 점수를 모읍니다. 평상시에는 오른쪽·아래로 한 칸씩만 이동하고 특별 이동은 K번 이하만 허용됩니다. 시작점과 도착점의 기록값도 받습니다.",
     "첫 줄은 H W K입니다. 뒤의 H×W줄은 위에서부터 행순으로 칸마다 기록값과 표시입니다. 1 ≤ H,W ≤ 24, 0 ≤ K ≤ 10, 표시가 0 또는 1이고 기록값은 -100 이상 100 이하입니다.",
     "최대 점수와 그 점수를 내는 경로 수를 출력합니다. 경로 수는 1000000007로 나눈 나머지입니다.",
     "각 횟수를 별도로 최적화한 뒤 도착점 점수가 같은 경우를 합칠 수 있습니다.",
     "칸과 특별 이동 횟수마다 최대 점수 및 그 경로 수를 기록합니다. 더 높은 점수가 오면 교체하고 동률이면 합칩니다. O(HW(K+1))입니다."),
    ("sample-packing", "기상 기기와 전력 상한", "dynamic-programming knapsack array", packing_design, PACKING,
     "효과가 서로 다른 기상 기기들이 있습니다. 전력 한도 P를 넘지 않게 일부를 켜서 효과 합을 가장 크게 합니다. 기기를 전부 끄면 효과와 소모량은 0입니다. 이 작업의 한도는 첫 소모량에만 적용됩니다.",
     "첫 줄은 후보 수 N, 한도 P, 0입니다. 다음 N줄은 a b c d입니다. 1 ≤ N ≤ 110, 0 ≤ P ≤ 100, 1 ≤ a,b ≤ 20, 0 ≤ c ≤ 20, -100 ≤ d ≤ 100입니다.",
     "최대 효과를 출력합니다.", "한 기기 처리 전 상태를 보존하면 효과가 중복해서 더해지지 않습니다.",
     "지금까지 사용한 첫 소모량을 인덱스로 두고 기기를 끄거나 켜는 경우를 비교합니다. O(N(P+1))입니다."),
    ("exact-power", "양액 배합의 정량 배치", "dynamic-programming knapsack array", packing_design, PACKING,
     "여러 자재를 선택해 첫 소모량의 합을 P에 정확히 맞추려 합니다. 둘째 소모량과 효과는 사용하지 않습니다. 모든 자재는 입력 번호로 구별합니다.",
     "첫 줄은 N P 0입니다. 다음 N줄은 a b c d입니다. 1 ≤ N ≤ 110, 0 ≤ P ≤ 100, 1 ≤ a,b ≤ 20, 0 ≤ c ≤ 20, -100 ≤ d ≤ 100입니다.",
     "정량을 채운 부분집합의 수를 1000000007로 나눈 나머지를 출력합니다.", "합이 0인 부분집합에는 아무것도 고르지 않은 경우가 있습니다.",
     "첫 소모량별 부분집합 수를 저장하고 자재 하나마다 기존 상태에서 사용 전이만 더합니다. 기존 표를 복사하거나 인덱스를 내림차순으로 처리하면 한 번만 사용합니다. O(N(P+1))입니다."),
    ("two-power", "하역대의 두 가지 용량", "dynamic-programming knapsack matrix", packing_design, PACKING,
     "하역대의 두 자원이 각각 P, Q만큼 있습니다. 각 물품은 자원을 두 유형만큼 소모하고 효과를 냅니다. 두 상한을 각각 지키면서 효과 합을 최대화하고, 최적 부분집합을 셉니다.",
     "첫 줄은 N P Q입니다. 다음 N줄은 a b c d입니다. 1 ≤ N ≤ 110, 0 ≤ P,Q ≤ 35, 1 ≤ a,b ≤ 20, 0 ≤ c ≤ 20, -100 ≤ d ≤ 100입니다.",
     "최대 효과와 그 효과를 내는 부분집합 수를 출력합니다. 부분집합 수는 1000000007로 나눈 나머지입니다.",
     "첫 자원의 사용량이 같아도 둘째 자원의 사용량이 다르면 조건이 달라집니다.",
     "각 소모량 쌍마다 가능한 최대 효과와 그 경우의 수를 저장합니다. 한 품목을 쓰기 전 표만 읽어 테이블을 갱신한 뒤 한도 안의 최댓값을 찾습니다. O(N(P+1)(Q+1))입니다."),
    ("frames", "창틀 계측의 묶음 요금", "dynamic-programming array", segmentation, BLOCKS,
     "연속한 측정치 전체를 여러 묶음으로 자릅니다. 값의 순서는 유지하고 같은 값이 있어도 위치는 구별합니다. 한 묶음은 하나 이상, W개 이하의 연속 값입니다.",
     "첫 줄은 값의 수 N, 길이 상한 W, 0입니다. 다음 N줄에 값 하나씩 주어집니다. 1 ≤ N ≤ 110, 1 ≤ W ≤ min(12,N), 값의 절댓값은 100 이하입니다.",
     "모든 묶음 비용을 더한 값의 최솟값을 출력합니다.", "맨 마지막 묶음의 시작점만 정하면 이전 구간은 같은 문제입니다.",
     "마지막 묶음의 가능한 W가지 길이를 확인합니다. 해당 묶음 비용은 입력 길이만큼 직접 계산할 수 있습니다. O(NW²)입니다."),
    ("shocks", "수송 상자의 충격 분산", "dynamic-programming array", segmentation, BLOCKS,
     "일렬로 놓인 N개 충격 표본을 K개의 연속 묶음으로 나눕니다. 한 묶음은 최소 한 개, 최대 W개입니다. 가장 큰 묶음 비용을 줄입니다.",
     "첫 줄은 N W K입니다. 다음 N줄은 값 하나씩입니다. 1 ≤ N ≤ 110, 1 ≤ W ≤ min(12,N), 1 ≤ K ≤ min(18,N), 값의 절댓값은 100 이하입니다.",
     "최적 분할에서 가장 큰 묶음 비용을 출력합니다. 불가능하면 NONE입니다.", "묶음 수를 정한 뒤 새 묶음을 붙일 때 이전 최댓값과 비교해 보세요.",
     "접두부 길이와 묶음 수로 이미 만들어진 최대 비용의 최솟값을 보관합니다. 새 묶음을 붙일 때 최대 비용을 갱신합니다. O(NKW²)입니다."),
    ("casting", "주물 검사판의 비용 동률", "dynamic-programming array", segmentation, BLOCKS,
     "검사 수치를 정확히 K개의 연속 묶음으로 나눕니다. 묶음 하나에는 적어도 하나, 많아도 W개의 값만 담습니다. 나누는 경계가 다르면 다른 분할입니다.",
     "첫 줄은 N W K입니다. 다음 N줄에 검사 수치 하나씩 주어집니다. 1 ≤ N ≤ 110, 1 ≤ W ≤ min(12,N), 1 ≤ K ≤ min(18,N), 값의 절댓값은 100 이하입니다.",
     "비용 총합의 최솟값과 그 분할의 수를 출력합니다. 수는 1000000007로 나눈 나머지입니다. 분할할 수 없으면 NONE입니다.",
     "비용이 같으면 그 전에 어떻게 잘렸는지의 수가 결과에 포함됩니다.",
     "접두부와 묶음 수별로 최소 비용 및 개수를 유지합니다. 전이는 마지막 묶음의 길이이고 같은 비용이면 개수를 더합니다. O(NKW²)입니다."),
    ("aerial", "오솔길 관측판의 가지 배치", "tree-dp dynamic-programming tree", tree_design, TREE,
     "나무 모양의 관측 경로에서 정확히 K개 지점의 판을 작동시킵니다. 두 지점 사이 연결선마다 선택 조합의 제약이 있습니다. 이를 만족하면서 작동한 판의 점수 합을 최대화하세요.",
     "첫 줄은 N K입니다. 다음 N줄은 지점 0부터 부모 번호 p, 점수, 표시 순입니다. 0번의 p는 0이고, 다른 지점의 p는 자신의 번호보다 작습니다. 1 ≤ N ≤ 110, 0 ≤ K ≤ min(16,N), 점수의 절댓값은 100 이하, 표시는 0 이상 3 이하입니다.",
     "최대 점수 합을 출력합니다. K개를 고를 수 없으면 NONE입니다.", "자식에서 선택한 개수에 부모와의 연결 조건을 함께 고려하세요.",
     "각 서브트리에서 뿌리 선택 여부와 선택 개수에 따른 최대 점수를 구합니다. 자식을 하나씩 합치면서 연결선 조건을 검사합니다. O(N(K+1)²)입니다."),
    ("coating", "유약 시험의 순서 비용", "bitmask-dp dynamic-programming bitmask", order_design, ORDER,
     "번호가 있는 모든 시험을 한 번씩 수행합니다. 순서가 0부터 시작할 때 i번째 시험의 실행 비용은 기본값에 i×증가율을 더한 값입니다. 두 연속 시험 사이에 표시로 정해지는 전환 비용도 지불합니다.",
     "첫 줄은 N과 0입니다. 다음 N줄은 시험의 기본값, 증가율, 표시입니다. 1 ≤ N ≤ 10, 기본값·증가율은 0 이상 100 이하이고 표시는 0 이상 3 이하입니다.",
     "모든 시험을 완료하는 최소 비용을 출력합니다.", "같은 시험을 수행했어도 바로 앞 시험이 다르면 전환 비용이 달라집니다.",
     "이미 한 시험의 비트 집합과 가장 최근 시험을 상태로 둡니다. 실행 순서는 비트 수로 결정됩니다. 다음 시험을 붙일 때 실행·전환 비용을 더합니다. O(2ᴺN²)입니다."),
    ("maintenance-window", "이동 정비대의 전환권", "bitmask-dp dynamic-programming bitmask", order_design, ORDER,
     "번호가 있는 정비 N건을 한 번씩 배치합니다. 0번째부터 i번째 정비의 실행 비용은 기본값에 i×증가율을 더한 값입니다. 연속한 두 정비 사이의 양수 전환 비용만 전환권으로 없앨 수 있습니다. 정확히 K장을 써야 하며 첫 정비 전에는 전환이 없습니다.",
     "첫 줄은 N K입니다. 다음 N줄은 기본값, 증가율, 표시입니다. 1 ≤ N ≤ 10, 0 ≤ K < N, 기본값·증가율은 0 이상 100 이하이고 표시는 0 이상 3 이하입니다.",
     "최소 비용과 최적 배치 수를 출력합니다. 정비 순서나 전환권을 쓴 전환 위치가 다르면 다른 배치입니다. 수는 1000000007로 나눈 나머지입니다. 불가능하면 NONE입니다.",
     "완료한 집합에 최근 작업과 사용한 전환권 수를 더해 상태를 구분하세요.",
     "비트 집합과 이전 작업, 전환권 수를 상태로 계산합니다. 양수인 전환마다 지불 또는 면제를 비교합니다. 비용 동률에서 배치 수를 합산합니다. O(2ᴺN²(K+1))입니다."),
)


def build():
    pack = BankPack("dynamic-programming")
    for level, (key, label, tags, factory, variants, story, inp, out, hint, explanation) in enumerate(STAGES, 1):
        for i, (variant, title, condition, *_) in enumerate(variants[:vocabulary_count(level)]):
            solver, oracle, cases = factory(level, i)
            if level <= 3:
                addendum = "특별 이동 중에는 건너뛴 곳의 값이 합계에 들어가지 않습니다."
            elif level <= 6:
                addendum = "특별 이동도 도착 위치가 격자 안일 때만 할 수 있습니다."
            elif level <= 12:
                addendum = ""
            elif level == 13:
                addendum = "연결선의 한쪽만 작동하거나 양쪽 모두 꺼 두면 제약을 위반하지 않습니다."
            else:
                addendum = ""
            rule = f"{story}\n\n{title} 규칙을 적용합니다. {condition} {addendum}".rstrip()
            publish(pack, level, f"bank-dp-{key}-{variant}", f"{label} · {title}", tags, hint, rule,
                    inp, out, hint, explanation, solver, oracle, cases,
                    large_case=lambda rng: cases(rng, 96))
    return pack.problems
