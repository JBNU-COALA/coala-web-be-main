"""Original exhaustive search, placement, and exact cover exercises."""

from functools import cache
from itertools import combinations, permutations

from .authoring import BankPack
from .bank_optimization_common import publish, vocabulary_count


MOD = 1_000_000_007
RELATIONS = (
    ("parity", "홀짝 결속", "두 표시의 홀짝이 같을 때만 호환됩니다.", lambda a, b: a % 2 == b % 2),
    ("range", "인접 회로", "두 표시 차이의 절댓값이 1 이하일 때만 호환됩니다.", lambda a, b: abs(a-b) <= 1),
    ("low", "합계 안전표", "두 표시의 합이 3 이하일 때만 호환됩니다.", lambda a, b: a+b <= 3),
    ("disjoint", "비트 간섭 검사", "두 표시를 2비트 수로 보고 같은 자리에 켜진 비트가 없어야 호환됩니다.", lambda a, b: not a & b),
    ("not-opposite", "대응 짝 금지", "두 표시의 합이 3이면 호환되지 않고 나머지는 호환됩니다.", lambda a, b: a+b != 3),
)
TILES = (
    ("rail", "같은 색 두 칸판", "가로 또는 세로로 맞닿은 같은 색 두 칸에 놓을 수 있습니다.",
     (((0, 0), (0, 1)), ((0, 0), (1, 0))), 2, lambda seq: seq[0] == seq[1]),
    ("elbow", "꺾인 세 칸판", "2×2에서 한 칸을 뺀 모양입니다. 세 칸에는 두 색이 모두 나타나야 합니다.",
     tuple(tuple(p for p in ((0,0),(0,1),(1,0),(1,1)) if p != omit)
           for omit in ((0,0),(0,1),(1,0),(1,1))), 3, lambda seq: min(seq) != max(seq)),
    ("row", "중간색 일렬판", "가로로 연속한 세 칸이나 세로로 연속한 세 칸에 놓습니다. 가운데 칸의 색은 1이어야 합니다.",
     (((0, 0), (0, 1), (0, 2)), ((0, 0), (1, 0), (2, 0))), 3, lambda seq: seq[1] == 1),
    ("tile", "체커 패널", "2×2 모양입니다. 같은 대각선의 두 칸은 같은 색이며 두 대각선의 색이 달라야 합니다.",
     (((0, 0), (0, 1), (1, 0), (1, 1)),), 4, lambda seq: seq[0] == seq[3] != seq[1] == seq[2]),
    ("corner", "바람개비 판", "2×3 직사각형의 양쪽 모서리 중 반대 대각선 위치의 두 칸을 비운 네 칸 모양입니다. 90도 회전과 반사도 허용합니다. 네 칸의 색 1의 개수는 짝수여야 합니다.",
     (((0,1),(0,2),(1,0),(1,1)), ((0,0),(0,1),(1,1),(1,2)),
      ((0,0),(1,0),(1,1),(2,1)), ((0,1),(1,0),(1,1),(2,0))),
     4, lambda seq: sum(seq) % 2 == 0),
)


def selection_design(level, variant):
    _, _, _, valid = RELATIONS[variant]
    size = 2 if level == 1 else 3

    def solver(header, data):
        n, k, t = header
        need = k if level == 3 else size
        best = None
        count = 0

        def visit(start, picked, total):
            nonlocal best, count
            left = need - len(picked)
            if left:
                for i in range(start, n-left+1):
                    _, group = data[i]
                    if all(valid(group, data[j][1]) for j in picked):
                        visit(i+1, (*picked, i), total+data[i][0])
                return
            if level == 1:
                candidate = (abs(total-t), *(i+1 for i in picked))
                best = min(best, candidate) if best is not None else candidate
            elif level == 2:
                values = [data[i][0] for i in picked]
                if max(values)-min(values) <= t:
                    count += 1
            elif total >= t:
                if best is None or total < best:
                    best, count = total, 1
                elif total == best:
                    count += 1

        visit(0, (), 0)
        if level == 2:
            return count
        if best is None:
            return "NONE"
        return (best, count) if level == 3 else best

    def oracle(header, data):
        _, k, t = header
        n = k if level == 3 else size
        candidates = [(idx, [data[i][0] for i in idx]) for idx in combinations(range(len(data)), n)
                      if all(valid(data[i][1], data[j][1]) for i, j in combinations(idx, 2))]
        if level == 1:
            return min(((abs(sum(a)-t), i+1, j+1) for (i,j), a in candidates), default="NONE")
        if level == 2:
            return sum(max(a)-min(a) <= t for _, a in candidates)
        totals = [sum(a) for _, a in candidates if sum(a) >= t]
        return (min(totals), totals.count(min(totals))) if totals else "NONE"

    def cases(rng, n):
        n = max(size, n)
        k = rng.randrange(1, n+1) if level == 3 else size
        return (n, k, rng.randint(0, 21) if level == 2 else rng.randint(-10, 18)), [
            (rng.randint(-8, 13), rng.randrange(4)) for _ in range(n)]

    return solver, oracle, cases


def ordering(level, variant):
    _, _, _, valid = RELATIONS[variant]

    def solver(header, data):
        n, k, target = header
        count = 0
        best = None
        winner = None

        def visit(path, used, score, waived):
            nonlocal count, best, winner
            if len(path) == k:
                if level == 4:
                    count += 1
                elif level == 5 and score == target:
                    winner = path
                    return True
                elif level == 6 and waived == 1:
                    if best is None or score > best:
                        best, count = score, 1
                    elif score == best:
                        count += 1
                return False
            for i, (weight, group) in enumerate(data):
                if used & (1 << i):
                    continue
                outside = bool(path and not valid(data[path[-1]][1], group))
                use = waived + outside
                if use <= (level == 6) and visit((*path, i), used | (1 << i), score+weight, use):
                    return True
            return False

        visit((), 0, 0, 0)
        if level == 4:
            return count
        if level == 5:
            return tuple(i+1 for i in winner) if winner is not None else "NONE"
        return (best, count) if best is not None else "NONE"

    def oracle(header, data):
        _, k, target = header
        result = []
        for order in permutations(range(len(data)), k):
            violations = sum(not valid(data[a][1], data[b][1]) for a, b in zip(order, order[1:]))
            if violations != (level == 6):
                continue
            score = sum(data[j][0] for j in order)
            if level == 5 and score == target:
                return tuple(i+1 for i in order)
            result.append(score)
        if level == 4:
            return len(result)
        if level == 6 and result:
            return (max(result), result.count(max(result)))
        return "NONE"

    def cases(rng, n):
        n = max(2, n)
        k = rng.randint(2, min(n, 6))
        return (n, k, rng.randint(-9, 14) if level == 5 else 0), [
            (rng.randint(-8, 10), rng.randrange(4)) for _ in range(n)]

    return solver, oracle, cases


def paths(level, variant):
    _, _, _, valid = RELATIONS[variant]

    def neighbors(i, h, w):
        y, x = divmod(i, w)
        for dy, dx in ((-1,0),(0,1),(1,0),(0,-1)):
            a, b = y+dy, x+dx
            if 0 <= a < h and 0 <= b < w:
                yield a*w+b

    def solver(header, data):
        h, w, length = header
        graph = [tuple(neighbors(i, h, w)) for i in range(h*w)]
        total = 0
        best = None

        def explore(i, mask, steps, score, skips):
            nonlocal total, best
            if level == 8 and abs(i//w - h + 1) + abs(i%w - w + 1) > length-steps:
                return
            if steps == length:
                if level == 9 and skips != 1 or level == 8 and i != h*w-1:
                    return
                if level == 7:
                    total += 1
                elif best is None or score > best:
                    best, total = score, 1
                elif score == best:
                    total += 1
                return
            for j in graph[i]:
                weight, group = data[j]
                if group == -1 or (mask & (1 << j)):
                    continue
                penalty = not valid(data[i][1], group)
                if skips + penalty <= (level == 9):
                    explore(j, mask | (1 << j), steps+1, score+weight, skips+penalty)

        for i in ([0] if level == 8 else range(h*w)):
            if data[i][1] != -1:
                explore(i, 1 << i, 1, data[i][0], 0)
        if level == 7:
            return total
        if best is None:
            return "NONE"
        return best if level == 8 else (best,total)

    def oracle(header, data):
        h, w, length = header
        records = [(i,) for i, (_, group) in enumerate(data) if group != -1 and (level != 8 or i == 0)]
        for _ in range(1, length):
            records = [path + (i,) for path in records for i, (_, group) in enumerate(data)
                       if group != -1 and i not in path
                       and abs(i//w-path[-1]//w)+abs(i%w-path[-1]%w) == 1]
        scores = []
        for path in records:
            if level == 8 and path[-1] != len(data)-1:
                continue
            errors = sum(not valid(data[a][1], data[b][1]) for a,b in zip(path,path[1:]))
            if errors == (level == 9):
                scores.append(sum(data[i][0] for i in path))
        if level == 7:
            return len(scores)
        if not scores:
            return "NONE"
        best = max(scores)
        return best if level == 8 else (best, scores.count(best))

    def cases(rng, n):
        if n == 1 and level == 8:
            return (1, 2, 2), [(2, 1), (3, 1)]
        h = 1 if n == 1 else rng.randrange(2,4)
        w = 1 if n == 1 else rng.randrange(2,5)
        data = [(rng.randint(-9, 12), rng.choice((-1,0,1,2,3))) for _ in range(h*w)]
        length = rng.randint(1, min(h*w, 6))
        if level == 8:
            # Leave a connected baseline in most generated layouts.
            for i in [row*w for row in range(h-1)] + list(range((h-1)*w,h*w)):
                if data[i][1] == -1:
                    data[i] = data[i][0], rng.randrange(4)
            if rng.randrange(4):
                length = h+w-1
        return (h, w, length), data

    return solver, oracle, cases


def staffing(level, variant):
    _, _, _, valid = RELATIONS[variant]

    def decode(header, data):
        n, m, k, budget = header
        applicants = data[:m]
        seats = data[m:]
        compatible = [[j for j, (_, g) in enumerate(applicants) if valid(kind, g)] for _, kind in seats]
        return compatible, applicants, seats

    def solver(header, data):
        n, m, k, budget = header
        edges, workers, seats = decode(header, data)
        count = 0
        best = None
        optimum = None

        def visit(i, chosen, used, cost, score):
            nonlocal count, best, optimum
            available = sum(j > 0 for j in chosen)
            if i == n:
                if available != k:
                    return
                if level == 10:
                    count += 1
                elif best is None or score > best:
                    best, optimum, count = score, chosen, 1
                elif score == best:
                    optimum = min(optimum, chosen)
                    count += 1
                return
            if n-i < k-available or cost > budget and level == 12:
                return
            if level == 12:
                visit(i+1, (*chosen, 0), used, cost, score)
            if available < k:
                base, _ = seats[i]
                for j in edges[i]:
                    if not used & (1 << j):
                        hours, _ = workers[j]
                        width = cost+hours
                        if level != 12 or width <= budget:
                            visit(i+1, (*chosen, j+1), used | (1 << j), width, score+base*hours)

        visit(0, (), 0, 0, 0)
        if level == 10:
            return count
        if best is None:
            return "NONE"
        return (best, *optimum) if level == 11 else (best, count)

    def oracle(header, data):
        n,m,k,budget = header
        workers, seats = data[:m], data[m:]
        results = []
        for assigned in combinations(range(n), k):
            for ids in permutations(range(m), k):
                if level == 12 and sum(workers[j][0] for j in ids) > budget:
                    continue
                if not all(valid(seats[i][1], workers[j][1]) for i, j in zip(assigned, ids)):
                    continue
                value = sum(seats[i][0]*workers[j][0] for i,j in zip(assigned, ids))
                results.append((value, tuple(j+1 for j in ids)))
        if level == 10:
            return len(results)
        if not results:
            return "NONE"
        best = max(score for score, _ in results)
        return (best, *min(order for score, order in results if score == best)) if level == 11 else (
            best, sum(score == best for score,_ in results))

    def cases(rng, n):
        if n == 1 and level == 10:
            return (1, 1, 1, 0), [(2, 0), (3, 0)]
        n = min(6, n)
        m = rng.randint(max(1, n-1), min(6, n+1))
        k = rng.randrange(min(m,n)+1) if level == 12 else n
        return (n, m, k, rng.randrange(24) if level == 12 else 0), [
            (rng.randrange(1, 12), rng.randrange(4)) for _ in range(m)
        ] + [(rng.randrange(1, 12), rng.randrange(4)) for _ in range(n)]

    return solver, oracle, cases


def boxes(level, variant):
    _, _, _, valid = RELATIONS[variant]

    def solver(header, data):
        n, capacity, k = header
        groups = []
        weights = []
        target = n+1
        count = 0

        def place(i):
            nonlocal count, target
            if i == n:
                if level == 13 and len(groups) == k:
                    count += 1
                elif level == 14:
                    if len(groups) < target:
                        target, count = len(groups), 1
                    elif len(groups) == target:
                        count += 1
                return
            if level == 13 and len(groups)+n-i < k or level == 14 and len(groups) > target:
                return
            mass, kind = data[i]
            for j, members in enumerate(groups):
                if weights[j]+mass <= capacity and all(valid(kind, flag) for flag in members):
                    members.append(kind)
                    weights[j] += mass
                    place(i+1)
                    weights[j] -= mass
                    members.pop()
            if mass <= capacity and (len(groups) < k if level == 13 else len(groups) < target):
                groups.append([kind])
                weights.append(mass)
                place(i+1)
                groups.pop()
                weights.pop()

        place(0)
        if level == 13:
            return count
        return (target, count) if count else "NONE"

    def oracle(header, data):
        n, capacity, k = header
        groups = []
        for size in range(1,n+1):
            for chosen in combinations(range(n), size):
                if sum(data[i][0] for i in chosen) > capacity:
                    continue
                if not all(valid(data[i][1], data[j][1]) for i,j in combinations(chosen,2)):
                    continue
                groups.append(sum(1 << i for i in chosen))

        @cache
        def arrange(remaining, parts):
            if not remaining:
                return int(not parts)
            if not parts:
                return 0
            first = remaining & -remaining
            return sum(arrange(remaining ^ group, parts-1) for group in groups
                       if group & first and group & remaining == group)

        full = (1 << n)-1
        if level == 13:
            return arrange(full,k)
        for amount in range(1,n+1):
            count = arrange(full,amount)
            if count:
                return (amount,count)
        return "NONE"

    def cases(rng, n):
        return (n, rng.randrange(3, 22), rng.randint(1,n) if level == 13 else 0), [
            (rng.randrange(1, 13), rng.randrange(4)) for _ in range(n)]

    return solver, oracle, cases


def tiles(level, variant):
    _, _, _, orientations, tile_size, valid = TILES[variant]

    def solver(header, data):
        h, w, k = header
        colors = [row[0] for row in data]
        planes = {i: [] for i, color in enumerate(colors) if color >= 0}
        for r in range(h):
            for c in range(w):
                for shape in orientations:
                    if not all(r+dy < h and c+dx < w for dy,dx in shape):
                        continue
                    cells = [(r+dy)*w+c+dx for dy,dx in shape]
                    if not all(i in planes for i in cells) or not valid([colors[i] for i in cells]):
                        continue
                    mask = sum(1 << i for i in cells)
                    for i in cells:
                        planes[i].append(mask)

        @cache
        def visit(open_cells, needed):
            if needed * tile_size > open_cells.bit_count():
                return 0
            if not needed:
                return 1
            choices = [i for i in planes if open_cells & (1 << i)]
            i = min(choices, key=lambda j: sum(mask & open_cells == mask for mask in planes[j]))
            total = visit(open_cells ^ (1 << i), needed)
            for piece in planes[i]:
                if open_cells & piece == piece:
                    total += visit(open_cells ^ piece, needed-1)
            return total % MOD

        return visit(sum(1 << i for i in planes),k)

    def oracle(header, data):
        h, w, k = header
        board = {(r,c):data[r*w+c][0] for r in range(h) for c in range(w) if data[r*w+c][0] >= 0}
        candidates = set()
        for r,c in ((y,x) for y in range(h) for x in range(w)):
            for shape in orientations:
                cells = tuple((r+a,c+b) for a,b in shape)
                if all(pt in board for pt in cells) and valid([board[pt] for pt in cells]):
                    candidates.add(frozenset(cells))
        answer = 0
        for combination in combinations(candidates,k):
            taken = set()
            for piece in combination:
                if taken & piece:
                    break
                taken |= piece
            else:
                answer += 1
        return answer % MOD

    def cases(rng, n):
        h = 1 if n==1 else rng.randrange(2,4)
        w = 1 if n==1 else rng.randrange(2,5)
        return (h, w, rng.randint(0,min(3,h*w//tile_size))), [
            (rng.choice((-1,0,0,1,1)),) for _ in range(h*w)]

    return solver, oracle, cases


STAGES = (
    ("counterweight", "양쪽 난간의 평형추", "exhaustive array", selection_design, RELATIONS,
     "무게추 두 개를 한 쌍으로 골라 난간을 고정합니다. 두 추의 무게 합이 기준 T에서 얼마나 차이가 나는지 계산합니다. 짝의 두 표시가 호환될 때만 설치할 수 있습니다.",
     "첫 줄은 추의 수 N, 고를 수 2, 기준 T입니다. 다음 N줄은 무게와 표시입니다. 2 ≤ N ≤ 11, -50 ≤ 무게,T ≤ 50, 0 ≤ 표시 ≤ 3입니다. 추의 번호는 1부터 입력 순서입니다.",
     "최소 차이와 선택한 두 번호를 작은 번호부터 출력합니다. 최소 차이인 쌍이 여러 개면 번호쌍을 사전순으로 비교합니다. 짝이 없으면 NONE입니다.",
     "앞 번호를 정하면 뒤 번호만 살펴도 같은 짝을 두 번 확인하지 않습니다.",
     "i<j인 번호쌍을 각각 검사합니다. 호환될 때 (차이,i,j)를 이전 답과 비교합니다. O(N²)입니다."),
    ("lens", "사진실의 렌즈 삼각표", "exhaustive backtracking", selection_design, RELATIONS,
     "렌즈 세 개를 함께 보정할 수 있는 조합 수를 셉니다. 세 쌍의 표시가 각각 호환되어야 하고 세 렌즈의 초점값 범위가 T 이하여야 합니다.",
     "첫 줄은 N, 고를 수 3, T입니다. 다음 N줄은 렌즈의 초점값과 표시입니다. 3 ≤ N ≤ 11, 0 ≤ T ≤ 50, 초점값은 -50 이상 50 이하, 표시가 0 이상 3 이하입니다. 입력 행으로 렌즈를 구별합니다.",
     "보정 가능한 서로 다른 조합 수를 출력합니다.", "새 렌즈를 더할 때는 이미 고른 렌즈와만 호환되는지 보면 됩니다.",
     "번호가 증가하도록 세 자리를 채웁니다. 세 개를 채우면 최댓값에서 최솟값을 빼서 범위를 확인합니다. O(N³)입니다."),
    ("sample-rack", "염분 표본의 최소 합격선", "exhaustive backtracking pruning", selection_design, RELATIONS,
     "표본 K개의 질량을 합산해 T 이상을 만들려 합니다. 실험대에 같이 놓인 모든 두 표본의 표시가 호환되어야 합니다. 합격 후보에서 가장 작은 총질량과 그 조합 수를 구합니다.",
     "첫 줄은 N K T입니다. 뒤의 N줄은 질량 변화량과 표시입니다. 2 ≤ N ≤ 11, 1 ≤ K ≤ N, -50 ≤ 변화량,T ≤ 50, 0 ≤ 표시 ≤ 3입니다.",
     "합격 가능한 최소 총질량과 그 조합 수를 출력합니다. 합격안이 없으면 NONE입니다.", "음수가 허용되므로 중간 합만 보고 실패로 판단할 수 없습니다.",
     "선택 인덱스를 증가시키며 현재 표시와 이미 선택한 표시를 비교합니다. 남은 개수가 모자라거나 한 쌍이 호환되지 않으면 가지치기합니다. 최악 O(2ᴺN²)입니다."),
    ("queue", "회랑의 작품 배치 순서", "backtracking bitmask", ordering, RELATIONS,
     "전시 작품 N개 중 K개를 벽에 일렬로 걸어 봅니다. 서로 바로 옆에 놓인 작품의 표시가 호환되어야 합니다. 같은 작품을 두 번 걸 수 없습니다.",
     "첫 줄은 N K 0이고 다음 N줄은 작품별 기록값과 표시입니다. 이 문제에서는 기록값을 사용하지 않습니다. 2 ≤ K ≤ min(6,N), N ≤ 10, -50 ≤ 기록값 ≤ 50, 0 ≤ 표시 ≤ 3입니다.",
     "가능한 서로 다른 작품 번호 순서의 수를 출력합니다.", "지금 추가하는 작품은 앞의 모든 작품이 아니라 바로 옆 작품과만 비교합니다.",
     "순서 배열과 사용 집합을 관리합니다. 어떤 후보가 사용되지 않았고 직전 후보와 호환될 때만 재귀를 진행합니다. 최악 O(N·P(N,K))입니다."),
    ("blueprint", "회수 설계도의 첫 복원안", "backtracking pruning bitmask", ordering, RELATIONS,
     "설계판 K장을 겹치지 않게 일렬로 나열합니다. 인접한 두 장은 표시가 호환되어야 하고 합산 눈금은 정확히 T여야 합니다. 가능하면 입력 번호 순서가 사전순으로 가장 빠른 복원안을 결정합니다.",
     "첫 줄은 N K T이고 다음 N줄은 설계판 눈금과 표시입니다. 2 ≤ K ≤ min(6,N), N ≤ 10, -50 ≤ 눈금,T ≤ 50, 0 ≤ 표시 ≤ 3입니다. 번호는 1부터입니다.",
     "복원안의 K개 번호를 순서대로 출력합니다. 없으면 NONE입니다.", "번호가 작은 후보를 먼저 탐색하면 첫 성공 직후 종료할 수 있습니다.",
     "사용한 판과 점수 합을 기록합니다. 매 위치에서 번호 오름차순으로 호환 후보를 시도하고, 길이 K이며 합이 T인 첫 상태를 반환합니다. 최악 O(N·P(N,K))입니다."),
    ("pass", "정비 교열의 예외 허가", "backtracking bitmask", ordering, RELATIONS,
     "N개의 정비 작업 중 서로 다른 K개를 골라 순서대로 수행합니다. 연속 작업의 표시가 맞아야 하나, 정확히 한 번만 맞지 않는 전환을 승인해야 합니다. 자신에게 돌아가는 보상은 각 작업의 기록값 합입니다.",
     "첫 줄은 N K 0이고 다음 N줄은 작업별 기록값과 표시입니다. 2 ≤ K ≤ min(6,N), N ≤ 10, -50 ≤ 기록값 ≤ 50, 0 ≤ 표시 ≤ 3입니다.",
     "가능한 최고 보상과 그 보상을 받는 순서의 개수를 출력합니다. 불가능하면 NONE입니다.",
     "인접 검사 결과와 이미 예외를 사용했는지의 값을 따로 유지하세요.",
     "현재 길이와 점수, 사용한 작업 집합, 예외 횟수 하나를 넘깁니다. 두 번째 위반은 더 진행하지 않고 완성 시 위반이 정확히 한 번인 후보를 비교합니다. 최악 O(N·P(N,K))입니다."),
    ("traces", "잔광 모자이크의 순회선", "backtracking dfs matrix bitmask", paths, RELATIONS,
     "모자이크의 빈 칸에서 시작하여 상하좌우의 칸으로 이동합니다. 벽을 밟거나 같은 칸을 두 번 밟을 수 없습니다. 연속해서 밟은 두 칸의 표시가 호환되어야 합니다. 출발점을 포함해 정확히 L개 칸을 밟습니다.",
     "첫 줄은 H W L입니다. 다음 H×W줄은 행 순으로 칸별 값과 표시를 줍니다. 표시 -1은 벽이고 나머지는 0~3입니다. 1 ≤ H,W ≤ 4, 1 ≤ L ≤ min(6,H×W), 값은 -50 이상 50 이하입니다. 값은 이 문제에서 쓰지 않습니다.",
     "밟은 칸의 순서가 다른 전체 순회선 수를 출력합니다.", "각 출발점에서 길이가 L이 될 때까지만 탐색합니다.",
     "현재 칸, 방문 집합, 밟은 개수를 관리합니다. 미방문 이웃을 확인해 표시 조건을 만족할 때만 이어갑니다. O(HW·4^L)입니다."),
    ("roof", "온실 지붕의 지정 통로", "backtracking dfs pruning matrix", paths, RELATIONS,
     "왼쪽 위에서 오른쪽 아래로 정확히 L개 칸을 밟으며 표본 점수를 수집합니다. 상하좌우 이동만 허용하며 지나간 위치는 다시 밟을 수 없습니다. 벽이 아닌 서로 호환되는 표시 사이로만 이동할 수 있습니다.",
     "첫 줄은 H W L입니다. 다음 H×W줄은 행 순으로 칸별 값과 표시를 줍니다. 표시 -1은 벽이고 나머지는 0~3입니다. 1 ≤ H,W ≤ 4, 1 ≤ L ≤ min(6,H×W), 값은 -50 이상 50 이하입니다.",
     "모든 방문 칸의 값 합에서 최댓값을 출력합니다. 조건에 맞는 경로가 없으면 NONE입니다.",
     "끝점까지의 맨해튼 거리가 남은 이동 수보다 크면 이어가도 도착할 수 없습니다.",
     "현재 위치와 방문 상태로 DFS를 진행합니다. 목표까지 필요한 최소 이동 수가 남은 이동 수보다 크면 중단합니다. O(4^L)입니다."),
    ("gate", "바닥등의 임시 연결로", "backtracking dfs matrix bitmask", paths, RELATIONS,
     "바닥등 중 아무 벽 아닌 칸에서 출발합니다. 상하좌우로 이동할 수 있고 서로 다른 칸 L개를 이어야 합니다. 연속 칸의 표시가 맞지 않는 이동을 정확히 한 번만 임시로 허용합니다.",
     "첫 줄은 H W L입니다. 다음 H×W줄은 행 순으로 칸별 값과 표시입니다. 표시 -1은 벽이고 나머지는 0~3입니다. 1 ≤ H,W ≤ 4, 1 ≤ L ≤ min(6,H×W), 값은 -50 이상 50 이하입니다.",
     "가능한 최대 방문 값 합과 그 합을 내는 칸 순서 수를 출력합니다. 가능하지 않으면 NONE입니다.",
     "임시 연결을 아직 쓰지 않은 경로와 한 번 쓴 경로는 계속 다르게 다룹니다.",
     "DFS에 방문 집합과 비호환 이동 횟수를 전달합니다. 두 번 위반하면 가지치기합니다. 길이 L인 경로의 총점 및 동률을 검사합니다. O(HW·4^L)입니다."),
    ("pods", "차폐건물의 초소 배정", "backtracking bitmask", staffing, RELATIONS,
     "N개의 관측 초소마다 서로 다른 지원자 한 명을 배정합니다. 초소와 지원자의 표시가 호환되어야 합니다. 입장 자격이 같은 사람도 각각 이름이 다릅니다.",
     "첫 줄은 N M N 0입니다. M줄에 지원자의 근무값과 표시가 주어지고 다음 N줄은 초소의 계수와 표시입니다. 지원자는 1번부터입니다. 1 ≤ N,M ≤ 6, 1 ≤ 근무값,계수 ≤ 20, 0 ≤ 표시 ≤ 3입니다. 값과 계수는 이 작업에서 사용하지 않습니다.",
     "조건을 만족하는 전체 배치 수를 출력합니다.", "지원자가 모자라면 배치 수가 0입니다.",
     "초소 순서대로 후보 지원자를 넣고 사용 집합을 갱신합니다. 표시가 맞지 않거나 이미 다른 초소에 배정한 지원자는 건너뜁니다. 최악 O(M·P(M,N))입니다."),
    ("charts", "수로 탐독반의 최고 기록", "backtracking bitmask", staffing, RELATIONS,
     "모든 초소에 다른 직원을 배정해야 합니다. 직원과 초소의 표시가 호환되어야 하고, 한 초소의 보상은 직원 근무값과 초소 계수의 곱입니다. 보상 합이 같다면 지원자 번호 순서가 사전순으로 가장 빠른 안을 택합니다.",
     "첫 줄은 N M N 0입니다. M줄에 지원자의 근무값과 표시가 주어지고 다음 N줄은 초소의 계수와 표시입니다. 지원자는 1번부터입니다. 1 ≤ N,M ≤ 6, 1 ≤ 근무값,계수 ≤ 20, 0 ≤ 표시 ≤ 3입니다.",
     "최고 보상과 각 초소의 지원자 번호를 차례로 출력합니다. 배정이 불가능하면 NONE입니다.",
     "보상의 합과 번호열 동률 기준을 따로 비교하세요.",
     "모든 초소를 채우는 후보를 탐색합니다. 근무 점수 곱을 누적하고 완료한 곳에서 최댓값과 사전순 조건을 비교합니다. 최악 O(M·P(M,N))입니다."),
    ("budgets", "산지 탐사반의 미개방 초소", "backtracking pruning bitmask", staffing, RELATIONS,
     "N개의 초소 중 K곳을 열고 서로 다른 지원자를 배정합니다. 초소와 지원자의 표시가 호환되어야 합니다. 그 지원자들의 근무값 합이 예산 B 이하여야 하고, 초소의 보상은 지원자 근무값에 초소 계수를 곱한 값입니다.",
     "첫 줄은 N M K B입니다. M줄은 지원자의 근무값과 표시이고 다음 N줄은 초소의 계수와 표시입니다. 1 ≤ N,M ≤ 6, 0 ≤ K ≤ min(N,M), 0 ≤ B ≤ 80, 1 ≤ 근무값,계수 ≤ 20, 0 ≤ 표시 ≤ 3입니다.",
     "최고 보상과 그 보상을 받는 배정의 수를 출력합니다. 초소를 고르는 방법 또는 지원자 배정이 다르면 다른 방법입니다. 불가능하면 NONE입니다.",
     "해당 초소를 비워 두고 다음 초소를 보는 분기도 필요합니다.",
     "초소 순서대로 비우거나 호환 지원자를 배정합니다. 남은 자리보다 더 많이 필요하거나 예산을 이미 넘을 때는 진행하지 않습니다. 최악 O(2ᴺ·M·P(M,K))입니다."),
    ("bins", "위상 검사용 봉인함", "backtracking pruning array", boxes, RELATIONS,
     "이름 없는 봉인함 K개에 점검품을 나누어 넣습니다. 각 봉인함은 비워 둘 수 없습니다. 한 함의 무게 합은 용량 C 이하이고 한 함 안 모든 두 표시가 호환되어야 합니다. 점검품은 입력 번호로 구별합니다.",
     "첫 줄은 N C K입니다. 다음 N줄은 무게와 표시입니다. 1 ≤ N ≤ 10, 1 ≤ K ≤ N, 1 ≤ C ≤ 30, 1 ≤ 무게 ≤ 20, 0 ≤ 표시 ≤ 3입니다.",
     "서로 다른 배치 수를 출력합니다. 함의 이름만 바꾼 경우는 같은 배치입니다.",
     "새 함을 열 때마다 새로운 이름 여러 개를 고를 이유가 없습니다.",
     "기존 봉인함에 넣을 수 있는지 검사한 뒤 필요하면 번호상 다음 함 하나를 엽니다. 이 순서가 각 묶음을 한 번씩만 만듭니다. 최악 O(N·B_N)이며 B_N은 벨 수입니다."),
    ("packs", "화분 수송의 최소 완충함", "backtracking pruning array", boxes, RELATIONS,
     "화분 묶음을 제한 용량의 완충함에 담습니다. 같이 담긴 모든 두 화분의 표시가 호환되어야 합니다. 필요한 함의 수를 최소화하면서 동일한 최소 함 수를 쓰는 배치 수도 구합니다. 빈 함은 배치에 넣지 않습니다.",
     "첫 줄은 N C 0입니다. 다음 N줄은 화분 무게와 표시입니다. 1 ≤ N ≤ 10, 1 ≤ C ≤ 30, 1 ≤ 무게 ≤ 20, 0 ≤ 표시 ≤ 3입니다. 입력 번호로 화분을 구별합니다.",
     "최소 완충함 수와 그 배치 수를 출력합니다. 함 사이 순서만 다른 경우는 하나입니다. 불가능하면 NONE입니다.",
     "이미 발견한 답보다 많은 함을 열었다면 남은 물건을 넣어도 최적이 될 수 없습니다.",
     "이미 열린 함의 잔여 용량과 표식 목록을 관리합니다. 탐색 중 최선 함 수보다 많이 열린 곳은 버리고 새 함에는 순서대로 라벨을 붙입니다. 최악 O(N·B_N)입니다."),
    ("fitting", "빛우물 덮개의 비정형 짜맞춤", "backtracking pruning bitmask matrix", tiles, TILES,
     "빛우물 바닥은 열려 있거나 막혀 있습니다. 열린 칸마다 색 0 또는 1이 붙어 있습니다. 특수 판을 정확히 K개 놓고 남는 열린 칸은 모두 한 칸 덮개로 채웁니다. 막힌 칸에는 아무것도 올리지 않습니다.",
     "첫 줄은 H W K입니다. 다음 H×W줄은 행 순으로 한 칸의 표시 하나씩입니다. -1은 막힘이고 0 또는 1은 열린 칸의 색입니다. 1 ≤ H,W ≤ 4, 0 ≤ K ≤ 5입니다.",
     "특수 판 배치 수를 1000000007로 나눈 나머지를 출력합니다. 같은 칸 집합을 같은 판이 덮으면 회전 방향을 달리 설명해도 같은 배치입니다.",
     "미처리 칸 하나를 집으면 그 칸에 한 칸 덮개를 놓거나, 그 칸을 포함하는 특수 판을 고릅니다.",
     "특수 판의 가능한 위치를 비트 집합으로 구합니다. 남은 칸 비트마스크와 추가로 놓을 특수 판 수를 메모하며 두 경우를 탐색합니다. 남은 칸이 필요한 넓이보다 작으면 중단합니다. 최악 O(2^(HW)·(K+1)·HW) 규모입니다."),
)


def build():
    pack = BankPack("backtracking")
    for level, (key, label, tags, factory, variants, story, inp, out, hint, explanation) in enumerate(STAGES, 1):
        for i, (kind, title, condition, *_) in enumerate(variants[:vocabulary_count(level)]):
            solver, oracle, cases = factory(level, i)
            rule = f"{story}\n\n{title} 규칙을 적용합니다. {condition}"
            publish(pack, level, f"bank-backtrack-{key}-{kind}", f"{label} · {title}", tags, hint, rule,
                    inp, out, hint, explanation, solver, oracle, cases)
    return pack.problems
