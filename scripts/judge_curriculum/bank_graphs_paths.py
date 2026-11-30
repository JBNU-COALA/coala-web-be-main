"""Original weighted routing with changed cost, eligibility, and state equations."""

from heapq import heapify, heappop, heappush
from math import inf

from .authoring import BankPack
from .bank_graphs_cases import edges, encode, register, tokens


FORMAT = (
    "첫 줄에 지점 수 N, 길 수 M, 출발점 S, 도착점 T와 기준값 K가 주어집니다. "
    "둘째 줄에 지점별 표식 N개가 번호 순서대로 주어집니다. "
    "나머지 M줄은 방향 길의 시작점 u, 끝점 v, 기본 비용 w입니다. "
    "지점 번호는 1 이상 N 이하이며 S와 T는 서로 다릅니다. "
    "표식과 K는 0 이상 3 이하, 기본 비용은 1 이상 12 이하입니다. "
    "시작과 끝이 같은 길은 없으며 동일 시작점과 끝점을 가진 방향 길은 한 번만 입력됩니다."
)
NO_ROUTE = "갈 수 없으면 -1을 출력하세요."
MIN_COST = "최소 비용을 출력하세요. " + NO_ROUTE


def fixture(rng, n, kind):
    pairs = edges(rng, n, kind)
    return encode((n, len(pairs), 1, n, rng.randrange(4)),
                  [(u, v, rng.randint(1, 12)) for u, v in pairs],
                  [rng.randrange(4) for _ in range(n)])


def read(raw):
    stream = tokens(raw)
    n, m, s, t, k = (next(stream) for _ in range(5))
    a = [0] + [next(stream) for _ in range(n)]
    arcs = list(zip(stream, stream, stream))
    assert m == len(arcs)
    return n, s, t, k, a, arcs


def convert(value):
    return -1 if value == inf else value


def heap_dist(g, starts, advance):
    distances = dict(starts)
    heap = [(cost, u) for u, cost in starts.items()]
    heapify(heap)
    while heap:
        d, u = heappop(heap)
        if d != distances[u]:
            continue
        for v, data in g[u]:
            candidate = advance(d, data)
            if v not in distances or candidate < distances[v]:
                distances[v] = candidate
                heappush(heap, (candidate, v))
    return distances


def relax(n, arcs, starts, advance):
    """Bounded edge-count relaxation reads the previous layer (not a priority queue)."""
    d = dict(starts)
    for _ in range(n - 1):
        updated = d.copy()
        for u, v, w in arcs:
            if u in d:
                candidate = advance(d[u], w)
                if v not in updated or candidate < updated[v]:
                    updated[v] = candidate
        if updated == d:
            break
        d = updated
    return d


def distances(n, arcs, starts, oracle, advance=lambda cost, extra: cost + extra):
    if oracle:
        return relax(n, arcs, starts, advance)
    g = [[] for _ in range(n + 1)]
    for u, v, w in arcs:
        g[u].append((v, w))
    return heap_dist(g, starts, advance)


def direct(raw, i, oracle=False):
    n, s, t, k, a, arcs = read(raw)
    g = {(u, v): w for u, v, w in arcs}
    outgoing = [(v, g[s, v]) for v in range(1, n + 1) if (s, v) in g] if oracle else [
        (v, w) for u, v, w in arcs if u == s
    ]
    if i == 0:
        return convert(min((w + a[v] for v, w in outgoing if a[v] == k), default=inf))
    if i == 1:
        return sum(w <= k + a[v] for v, w in outgoing)
    if i == 2:
        return convert(min((w + g[v, s] for v, w in outgoing if (v, s) in g), default=inf))
    if i == 3:
        return sum(w for v, w in outgoing if v != t and a[v] != a[s])
    return convert(min((w - min(w, k) + a[v] for v, w in outgoing if a[v] != a[t]), default=inf))


def one_stop(raw, i, oracle=False):
    n, s, t, k, a, arcs = read(raw)
    if oracle:
        first = {w: c for u, w, c in arcs if u == s}
        second = {w: c for w, v, c in arcs if v == t}
        joined = [(v, first[v], second[v]) for v in first.keys() & second.keys()]
    else:
        weights = {(u, v): w for u, v, w in arcs}
        joined = [(v, weights[s, v], weights[v, t]) for v in range(1, n + 1)
                  if (s, v) in weights and (v, t) in weights]
    costs = []
    for v, x, y in joined:
        if i == 0 and a[v] == k:
            costs.append(x + y + a[v])
        elif i == 1 and a[v] != a[t]:
            costs.append(max(x, y))
        elif i == 2 and x <= y:
            costs.append(x + max(0, y - k))
        elif i == 3 and y <= x:
            costs.append(abs(x - y) + a[v])
        elif i == 4 and (x + y) % 2 == k % 2:
            costs.append(x * (a[v] + 1) + y)
    return convert(min(costs, default=inf))


def priced(raw, i, oracle=False):
    n, s, t, k, a, arcs = read(raw)
    values = []
    for u, v, w in arcs:
        if i == 0 and a[v] != k:
            values.append((u, v, w + a[v]))
        elif i == 1 and a[u] <= a[v]:
            values.append((u, v, w + a[u]))
        elif i == 2 and w % 4 != k:
            values.append((u, v, max(0, w - a[u])))
        elif i == 3 and a[u] != a[v]:
            values.append((u, v, w * (1 + a[v])))
        elif i == 4 and w > a[v]:
            values.append((u, v, w + abs(a[u] - a[v])))
    return convert(distances(n, values, {s: 0}, oracle).get(t, inf))


def nearest(raw, i, oracle=False):
    n, s, t, k, a, arcs = read(raw)
    adjusted = [(u, v, w + (
        a[v] if i == 0 else a[u] + a[v] if i == 1 else
        w if w <= a[u] + 1 else 0
    )) for u, v, w in arcs if (
        v != t if i == 0 else a[v] != k if i == 1 else a[u] <= a[v] if i == 2
        else v != s if i == 3 else w % 2 == a[u] % 2
    )]
    ds = distances(n, adjusted, {s: 0}, oracle)
    reached = {v: d for v, d in ds.items() if v != s}
    if i == 0:
        return sum(d <= (k + 1) * 5 for d in reached.values())
    if i == 1:
        return convert(min((d for v, d in reached.items() if a[v] == a[t]), default=inf))
    if i == 2:
        return max(reached.values(), default=-1)
    if i == 3:
        return len(reached), sum(reached.values())
    return sum(a[v] for v, d in reached.items() if (d % 2) == (k % 2))


def journeys(raw, i, oracle=False):
    n, s, t, k, a, arcs = read(raw)
    approved = [(u, v, w) for u, v, w in arcs if (
        w >= k if i == 0 else
        v != s or w > k if i == 1 else
        a[u] != a[v] if i == 2 else
        w % 2 == 0 if i == 3 else
        w % 2 == a[v] % 2
    )]
    ds = distances(n, approved, {s: 0}, oracle)
    if oracle:
        back = {v: distances(n, approved, {v: 0}, True).get(t, inf) for v in range(1, n + 1)}
    else:
        back = distances(n, [(v, u, w) for u, v, w in approved], {t: 0}, False)
    options = [(v, dx, back.get(v, inf)) for v, dx in ds.items() if v not in (s, t) and back.get(v, inf) < inf]
    if i == 0:
        return convert(min((dx + dy + a[v] for v, dx, dy in options), default=inf))
    if i == 1:
        return sum(dx <= dy for _, dx, dy in options)
    if i == 2:
        return convert(min((max(dx, dy) for _, dx, dy in options), default=inf))
    if i == 3:
        return sum(abs(dx - dy) <= k for _, dx, dy in options)
    return convert(min((dx + 2 * dy for _, dx, dy in options), default=inf))


def launch(raw, i, oracle=False):
    n, s, t, k, a, arcs = read(raw)
    starts = {s: 0}
    for v in range(1, n + 1):
        if v in (s, t):
            continue
        if i == 0 and a[v] == k:
            starts[v] = a[v]
        elif i == 1 and a[v] <= a[s]:
            starts[v] = 2 * a[v] + 1
        elif i == 2 and a[v] > a[t]:
            starts[v] = a[v] - a[t]
        elif i == 3 and a[v] != a[t]:
            starts[v] = abs(v - s)
        elif i == 4 and (v + a[v]) % 4 == k:
            starts[v] = k + a[v]
    allowed = [(u, v, w) for u, v, w in arcs if i < 2 or w >= a[v]]
    if oracle:
        all_costs = [relax(n, allowed, {v: cost}, lambda d, w: d + w) for v, cost in starts.items()]
        return convert(min((d.get(t, inf) for d in all_costs), default=inf))
    return convert(distances(n, allowed, starts, False).get(t, inf))


def pairs(raw, i, oracle=False):
    n, s, t, k, a, arcs = read(raw)
    priced = []
    for u, v, w in arcs:
        if i == 0:
            edge = (w, int(a[v] == k))
        elif i == 1:
            edge = (int(w > 6), w)
        elif i == 2:
            edge = (w + a[u], int(a[u] != a[v]))
        elif i == 3:
            if a[u] == k:
                continue
            edge = (w, 1)
        else:
            if a[v] < a[u]:
                continue
            edge = (w, a[v])
        priced.append((u, v, edge))

    def advance(d, w):
        return d[0] + w[0], d[1] + w[1]

    return distances(n, priced, {s: (0, 0)}, oracle, advance).get(t, (-1, -1))


def bottleneck(raw, i, oracle=False):
    n, s, t, k, a, arcs = read(raw)
    priced = []
    for u, v, w in arcs:
        if i == 0:
            priced.append((u, v, w + a[v]))
        elif i == 1 and a[u] != a[v]:
            priced.append((u, v, w))
        elif i == 2:
            priced.append((u, v, abs(w - (a[u] + a[v]))))
        elif i == 3 and a[v] != k:
            priced.append((u, v, w * (1 + a[u])))
        elif i == 4 and v != s:
            priced.append((u, v, max(w, 2 * a[v])))
    if oracle:
        for bound in sorted({w for _, _, w in priced}):
            reached = {s}
            while True:
                expanded = reached | {v for u, v, w in priced if u in reached and w <= bound}
                if expanded == reached:
                    break
                reached = expanded
            if t in reached:
                return bound
        return -1
    return convert(distances(n, priced, {s: 0}, False, max).get(t, inf))


def temporal(raw, i, oracle=False):
    n, s, t, k, a, arcs = read(raw)
    priced = []
    for u, v, w in arcs:
        if i == 0:
            data = (1 + a[u], 0, w)
        elif i == 1:
            data = (4, a[v], w)
        elif i == 2:
            data = (w, k % w, 1 + a[v])
        elif i == 3:
            data = (1 + a[u] + a[v], min(a[u], a[v]), w + 1)
        else:
            if a[v] == k:
                continue
            data = (1 + w % 4, a[v] % (1 + w % 4), w)
        priced.append((u, v, data))

    def advance(time, data):
        period, phase, duration = data
        return time + ((phase - time) % period) + duration

    return convert(distances(n, priced, {s: k}, oracle, advance).get(t, inf))


def limited(raw, i, oracle=False):
    n, s, t, k, a, arcs = read(raw)
    if oracle and n > 10:
        return None
    length = k + 2
    g = [[] for _ in range(n + 1)]
    for u, v, w in arcs:
        g[u].append((v, w))

    def price(u, v, w, hop):
        if i == 0:
            return w + a[v] if a[v] != k else inf
        if i == 1:
            return w * hop
        if i == 2:
            return w if a[u] % 2 != a[v] % 2 else inf
        if i == 3:
            return (w + 1) // 2 if hop % 2 == 0 else w
        return w + (a[v] if hop % 2 else a[u])

    if oracle:
        def visit(u, count):
            if count == length + 1:
                return 0 if u == t else inf
            return min((price(u, v, w, count) + visit(v, count + 1) for v, w in g[u]), default=inf)
        return convert(visit(s, 1))
    row = {s: 0}
    for hop in range(1, length + 1):
        updated = {}
        for u, cost in row.items():
            for v, w in g[u]:
                updated[v] = min(updated.get(v, inf), cost + price(u, v, w, hop))
        row = updated
    return convert(row.get(t, inf))


def flagged(raw, i, oracle=False):
    n, s, t, k, a, arcs = read(raw)
    initial = s, 0

    def step(state, u, v, w):
        _, count = state
        if i == 0:
            active, used = a[v] == k, 2
        elif i == 1:
            active, used = w <= 4 + k, 1
        elif i == 2:
            active, used = a[u] == a[v], 1
        else:
            active, used = (a[v] + w) % 4 == k, 1
        if not active:
            return (v, count), w
        if count + used <= k + 2:
            return (v, count + used), w + used if i > 1 else w
        return None

    states = [(u, j) for u in range(1, n + 1) for j in range(k + 3)]
    if oracle:
        arcs_in_state = []
        for u, v, w in arcs:
            for j in range(k + 3):
                edge = step((u, j), u, v, w)
                if edge:
                    dest, price = edge
                    arcs_in_state.append(((u, j), dest, price))
        found = relax(len(states), arcs_in_state, {initial: 0}, lambda x, y: x + y)
    else:
        route = {state: [] for state in states}
        for u, v, w in arcs:
            for j in range(k + 3):
                edge = step((u, j), u, v, w)
                if edge:
                    route[u, j].append(edge)
        found = heap_dist(route, {initial: 0}, lambda x, y: x + y)
    return convert(min((cost for (v, j), cost in found.items() if v == t and (i != 3 or j == k)), default=inf))


def adjusted(raw, i, oracle=False):
    n, s, t, k, a, arcs = read(raw)
    arcs = [(u, v, w - (
        a[v] + k if i == 0 else
        2 * a[u] if i == 1 else
        (2 * k if a[u] == a[v] else 0) if i == 2 else
        a[u] + a[v]
    )) for u, v, w in arcs if i != 3 or a[v] <= a[u]]
    if oracle:
        d = [[inf] * (n + 1) for _ in range(n + 1)]
        for u in range(1, n + 1):
            d[u][u] = 0
        for u, v, w in arcs:
            d[u][v] = min(d[u][v], w)
        for u in range(1, n + 1):
            for v in range(1, n + 1):
                for z in range(1, n + 1):
                    d[v][z] = min(d[v][z], d[v][u] + d[u][z])
        if any(d[s][v] < inf and d[v][v] < 0 and d[v][t] < inf for v in range(1, n + 1)):
            return "UNBOUNDED"
        return "NONE" if d[s][t] == inf else d[s][t]
    d = relax(n, arcs, {s: 0}, lambda x, y: x + y)
    further = {v for u, v, w in arcs if u in d and d[u] + w < d.get(v, inf)}
    while True:
        expanded = further | {v for u, v, _ in arcs if u in further}
        if expanded == further:
            break
        further = expanded
    if t in further:
        return "UNBOUNDED"
    return d.get(t, "NONE")


def all_pairs(raw, i, oracle=False):
    n, s, t, k, a, arcs = read(raw)
    available = [(u, v, w + (
        a[u] if i == 0 else a[v] if i == 1 else
        (k if a[u] == a[v] else 0) if i == 2 else abs(a[u] - a[v])
    )) for u, v, w in arcs if (
        a[v] != k if i == 0 else w >= k if i == 1 else
        w <= 8 + a[u] if i == 2 else a[v] <= a[u]
    )]
    if oracle:
        d = {u: relax(n, available, {u: 0}, lambda x, y: x + y) for u in range(1, n + 1)}
    else:
        matrix = [[inf] * (n + 1) for _ in range(n + 1)]
        for u in range(1, n + 1):
            matrix[u][u] = 0
        for u, v, w in available:
            matrix[u][v] = w
        for u in range(1, n + 1):
            for v in range(1, n + 1):
                for z in range(1, n + 1):
                    matrix[v][z] = min(matrix[v][z], matrix[v][u] + matrix[u][z])
        d = {u: {v: matrix[u][v] for v in range(1, n + 1) if matrix[u][v] < inf}
             for u in range(1, n + 1)}
    if i == 0:
        return sum(u != v and v in d[u] for u in d for v in d)
    if i == 1:
        return max((cost for u in d for v, cost in d[u].items() if u != v), default=-1)
    if i == 2:
        return sum(d[u][v] + d[v][u] for u in d for v in d[u] if u < v and u in d[v])
    return sum(cost <= 4 * (k + 1) for u in d for v, cost in d[u].items() if u != v)


def scheduled(raw, i, oracle=False):
    n, s, t, k, a, arcs = read(raw)
    # Residue tracks the clock independently of cost. Each move also consumes a positive slot.
    horizon = 2 * k + 8
    g = [[] for _ in range(n + 1)]
    for u, v, w in arcs:
        g[u].append((v, w))

    def step(u, v, w, time):
        if i == 0:
            return (time + 1 + a[v], w) if time % 2 != a[v] % 2 else None
        if i == 1:
            return (time + 1 + a[u], w + time % 3) if a[u] <= a[v] else None
        if i == 2:
            return time + (1 + (w % 3)), w * (1 + time % 2)
        return (time + 1 + (a[v] % 2), max(0, w - a[u])) if time % 4 != k else None

    def acceptable(time):
        return time <= horizon and (time % 2 == k % 2 if i == 2 else True)

    if oracle:
        states = [(u, h) for u in range(1, n + 1) for h in range(horizon + 1)]
        state_arcs = []
        for u, time in states:
            for v, w in g[u]:
                moved = step(u, v, w, time)
                if moved and moved[0] <= horizon:
                    state_arcs.append(((u, time), (v, moved[0]), moved[1]))
        d = relax(len(states), state_arcs, {(s, 0): 0}, lambda x, y: x + y)
        return convert(min((c for (u, time), c in d.items() if u == t and acceptable(time)), default=inf))
    d = [{} for _ in range(horizon + 1)]
    d[0][s] = 0
    for time, slots in enumerate(d):
        for u, cost in slots.items():
            for v, w in g[u]:
                moved = step(u, v, w, time)
                if moved and moved[0] <= horizon:
                    next_time, extra = moved
                    d[next_time][v] = min(d[next_time].get(v, inf), cost + extra)
    return convert(min((slots.get(t, inf) for time, slots in enumerate(d) if acceptable(time)), default=inf))


def weighted_reach(raw, i, oracle=False):
    n, s, t, k, a, arcs = read(raw)
    allowed = [(u, v, w + (a[v] if i == 0 else a[u] if i == 1 else 0))
               for u, v, w in arcs if (
                   w <= k + 6 if i == 0 else
                   (a[u] + a[v]) % 2 == k % 2 if i == 1 else
                   w != k if i == 2 else
                   a[v] != k
               )]
    d = distances(n, allowed, {s: 0}, oracle)
    if i == 0:
        return sum(v != s and c <= 5 + 3 * k for v, c in d.items())
    if i == 1:
        return sum(v != s and c >= k + 3 for v, c in d.items())
    if i == 2:
        return convert(d.get(t, inf))
    return sum(a[v] * cost for v, cost in d.items())


SPECS = (
    ("direct", "시장 영수증에 방향 길마다 기본 비용이 적혀 있습니다. S에서 바로 나갈 수 있는 길을 대상으로 규칙에 따라 결제액이나 집계 항목을 계산합니다.", "graph array", direct, (
        ("한 칸 운반의 보관료", "표식 K인 곳으로 가며 기본 비용에 도착 표식을 더합니다.", MIN_COST),
        ("지점별 상한 영수증", "지점으로 가는 비용이 K와 도착 표식의 합 이하일 때만 길을 기록합니다.", "기록한 길 수를 출력하세요."),
        ("바로 돌아오는 통행증", "한 길로 가서 반대 방향 길이 있으면 곧장 S로 돌아옵니다. 비용은 두 기본 비용의 합입니다.", MIN_COST),
        ("작업표의 다른 색 방향", "도착이 T가 아니고 S와 표식이 다른 곳으로 나가는 길만 남깁니다.", "남긴 길의 기본 비용 합을 출력하세요."),
        ("유인 창구의 절삭 요금", "T와 표식이 다른 곳만 이용합니다. 기본 비용에서 K를 빼되 0 미만으로 내리지 않은 값에 도착 표식을 더합니다.", MIN_COST),
    )),
    ("single-connection", "이동 준비가 끝난 화부는 두 방향 길을 사용해 S에서 T로 갑니다. 가운데 정점은 S와 T가 될 수 없습니다.", "graph exhaustive", one_stop, (
        ("중간 작업장의 표식 요금", "중간 정점은 표식 K여야 하며 두 요금과 중간 표식의 합을 냅니다.", MIN_COST),
        ("가장 높은 한 구간 요금", "중간 표식은 T의 표식과 달라야 하며 두 기본 비용 중 큰 것만 냅니다.", MIN_COST),
        ("두 번째 오르막의 할인", "첫 기본 비용 이하는 두 번째 기본 비용이어야 합니다. 두 번째 비용만 K를 빼되 0 미만이 되지 않도록 할인합니다.", MIN_COST),
        ("차이가 적은 하역 동선", "첫 기본 비용이 두 번째 기본 비용 이상이어야 합니다. 두 비용 차의 절댓값에 중간 표식을 더합니다.", MIN_COST),
        ("짝홀 합의 특수 환적료", "두 기본 비용 합과 K의 짝홀이 같아야 합니다. 첫 비용에 중간 표식+1을 곱한 뒤 둘째 비용을 더합니다.", MIN_COST),
    )),
    ("entry-pricing", "물류 창구는 S에서 T까지 방향 길을 어떤 횟수든 사용합니다. 각 이동의 결제액은 규칙으로 정하며, 총 결제액을 최소화합니다.", "dijkstra heap graph", priced, (
        ("제외 표식과 입장료", "도착 표식 K인 길은 사용하지 않습니다. 기본 비용에 도착 표식을 더합니다.", MIN_COST),
        ("오름표 통행의 지불 명세", "출발 표식 이하인 곳에서 그 이상인 표식으로만 이동합니다. 기본 비용에 출발 표식을 더합니다.", MIN_COST),
        ("잔여 눈금 감면 영수증", "기본 비용을 4로 나눈 나머지가 K인 길은 제외합니다. 기본 비용에서 출발 표식을 뺀 값과 0 중 큰 값을 냅니다.", MIN_COST),
        ("염료 농도별 계산대", "같은 표식끼리는 이동할 수 없습니다. 기본 비용에 도착 표식+1을 곱합니다.", MIN_COST),
        ("두 표식 차의 추가 징수", "기본 비용이 도착 표식보다 큰 길만 사용합니다. 기본 비용에 두 끝 표식 차의 절댓값을 더합니다.", MIN_COST),
    )),
    ("market-stat", "S에서 출발한 검사표는 방향 길을 이어갈 수 있고 각 정점까지의 가장 싼 비용만 집계합니다. 집계에는 S 자신을 넣지 않습니다.", "dijkstra heap graph", nearest, (
        ("지정 창문 밖의 소액 도달", "T로 들어가는 길은 닫습니다. 사용료는 기본 비용과 도착 표식의 합입니다.", "최소 비용이 5×(K+1) 이하인 지점 수를 출력하세요."),
        ("같은 상품표에 닿는 지출", "도착 표식 K인 길은 닫습니다. 기본 비용에 양 끝 표식을 더합니다.", "T와 표식이 같은 정점까지의 최소 비용 중 최솟값을 출력하세요. 없으면 -1입니다."),
        ("오름 순서의 최원거리 장부", "감소하는 표식으로 이동하지 않습니다. 기본 비용이 출발 표식+1 이하면 기본 비용을 두 배로 올립니다.", "도달 가능한 정점들의 최소 비용 중 최대를 출력하세요. 없으면 -1입니다."),
        ("재진입 금지 검표 구역", "S로 들어가는 길을 쓰지 않습니다. 기본 비용이 출발 표식+1 이하이면 기본 비용을 두 배로 적용합니다.", "도달한 정점 수와 그 정점들의 최소 비용 합을 한 줄에 출력하세요."),
        ("짝홀 맞춤 경비 집계", "기본 비용과 출발 표식의 짝홀이 같은 길만 둡니다. 기본 비용은 출발 표식+1 이하일 때만 두 배가 됩니다.", "최소 비용과 K의 짝홀이 같은 도달 지점의 표식 합을 출력하세요."),
    )),
    ("branch-stat", "상자를 S에서 중간 거점 v까지 보낸 후 v에서 T까지 다시 보냅니다. S와 T가 아닌 거점 중 두 구간이 모두 가능한 곳만 검토하며, 두 구간의 최소 비용을 각각 x, y라 합니다.", "dijkstra heap graph", journeys, (
        ("검수대를 거치는 두 구간의 총액", "기본 비용 K 이상만 사용합니다. 기본 비용을 그대로 더한 두 구간 요금에 거점 표식을 추가합니다.", MIN_COST),
        ("먼 쪽에 남기는 시간표", "S에 들어오는 기본 비용 K 이하의 길만 금지합니다. 기본 비용을 그대로 더해 첫 구간이 둘째 구간보다 비싸지 않은 거점을 셉니다.", "해당 거점 수를 출력하세요."),
        ("두 기사 사이의 부담 맞추기", "표식이 서로 다른 정점끼리만 연결하고 기본 비용을 더합니다. 거점 평가값은 x와 y 중 큰 값입니다.", "최소 평가값을 출력하세요. 거점이 없으면 -1입니다."),
        ("왕복 장부의 작은 구간 차", "기본 비용이 짝수인 길만 남기고 기본 비용을 더합니다.", "x와 y의 차가 K 이하인 거점 수를 출력하세요."),
        ("두 번째 차량의 가중 영수증", "기본 비용과 도착 표식의 짝홀이 같은 길을 사용합니다. 기본 비용을 더한 구간별 결과로 x+2y를 계산합니다.", "가능한 거점의 x+2y 중 최솟값을 출력하세요. 없으면 -1입니다."),
    )),
    ("few-sources", "여러 발송대가 각자의 초기 비용을 내고 출발할 수 있습니다. S는 항상 초기 비용 0으로 적법하고 T 자체에서는 출발하지 않습니다. 초기 비용과 방향 길의 기본 비용을 모두 더합니다.", "dijkstra heap graph", launch, (
        ("K 표식 발송대의 동시 개통", "S, T 외에는 표식 K인 곳에서 그 표식을 초기 비용으로 출발할 수 있습니다. 모든 길이 열려 있습니다.", MIN_COST),
        ("낮은 표식 발송의 초기 비용", "S보다 표식이 크지 않은 곳에서 2×표식+1을 내면 출발할 수 있습니다. 모든 길을 사용합니다.", MIN_COST),
        ("높은 표식의 추가 출발권", "도착 표식보다 큰 곳의 초기 비용은 두 표식의 차입니다. 기본 요금이 도착 정점 표식 이상인 길만 열립니다.", MIN_COST),
        ("기준점 거리만큼 드는 서류", "T와 표식이 다른 곳도 출발할 수 있으며 초기 비용은 S와 그 지점 번호의 차의 절댓값입니다. 도착 표식보다 기본 비용이 작은 길은 닫습니다.", MIN_COST),
        ("네 칸 배치에서 고른 출발대", "번호와 표식의 합을 4로 나눈 나머지가 K인 곳은 K와 표식의 합을 내고 출발합니다. 기본 요금이 도착 표식 이상인 길만 통과합니다.", MIN_COST),
    )),
    ("dual", "장치마다 두 개의 누적 수치를 기록합니다. S에서 두 수치 0으로 출발해 T에 도달합니다. 첫째 수치를 최소화하고, 동률일 때만 둘째 수치를 최소화합니다.", "dijkstra heap graph", pairs, (
        ("지불 뒤에 확인하는 경보 횟수", "첫째에 기본 비용을 더하고, 도착 표식이 K일 때만 둘째에 1을 더합니다.", "최적의 두 수치를 출력하세요. 불가능하면 -1 -1입니다."),
        ("6을 넘는 지출부터 줄이는 표", "기본 비용이 6보다 크면 첫째에 1을 더하고, 기본 비용을 둘째에 더합니다.", "최적의 두 수치를 출력하세요. 불가능하면 -1 -1입니다."),
        ("표식 전환을 덜 남긴 경로", "첫째에 기본 비용과 출발 표식을 더하고, 두 끝의 표식이 다르면 둘째에 1을 추가합니다.", "최적의 두 수치를 출력하세요. 불가능하면 -1 -1입니다."),
        ("출발 금지 다이얼과 이동 횟수", "출발 표식 K인 길은 제외합니다. 첫째는 기본 비용 합, 둘째는 이동 횟수입니다.", "최적의 두 수치를 출력하세요. 불가능하면 -1 -1입니다."),
        ("증가 표식으로 쌓는 두 장부", "감소 표식으로 이동하지 않으며 첫째에 기본 비용, 둘째에 도착 표식을 더합니다.", "최적의 두 수치를 출력하세요. 불가능하면 -1 -1입니다."),
    )),
    ("threshold-routes", "통풍기 경로의 필요 정격은 사용한 길의 평가값 중 가장 큰 값입니다. 여러 방향 길을 거쳐 S에서 T로 갈 때 필요한 정격을 가장 작게 만듭니다.", "dijkstra heap graph", bottleneck, (
        ("출구 표식까지 고려한 최대 부하", "평가값은 기본 비용과 도착 표식의 합입니다.", MIN_COST),
        ("입김이 다른 표식 사이의 정격", "표식이 같은 곳으로 가는 길은 쓰지 않습니다. 평가값은 기본 비용입니다.", MIN_COST),
        ("진동 상쇄 후 잔류 정격", "기본 비용에서 두 끝 표식의 합을 뺀 값의 절댓값을 평가값으로 봅니다.", MIN_COST),
        ("닫힌 배기판과 발신 곱셈", "K 표식으로 들어가는 길은 닫습니다. 평가값은 기본 비용에 출발 표식+1을 곱한 값입니다.", MIN_COST),
        ("되돌림 차단기의 최대 눈금", "S에 재진입하는 길을 쓰지 않습니다. 기본 비용과 도착 표식의 두 배 중 큰 값이 평가값입니다.", MIN_COST),
    )),
    ("alarm-clock", "정비차는 시각 K에 S에 있으며 각 지점에서 기다릴 수 있습니다. 방향 길은 정수 시간에 관측한 시각을 주기로 나눈 나머지가 지정 위상과 같은 때만 출발할 수 있습니다.", "dijkstra heap graph", temporal, (
        ("발신 눈금으로 재는 열린 시각", "주기는 출발 표식+1, 위상은 0, 이동 시간은 기본 비용입니다.", "T에 가장 빨리 도착하는 시각을 출력하세요. 불가능하면 -1입니다."),
        ("도착 눈금으로 정한 네 차례", "주기는 4, 위상은 도착 표식, 이동 시간은 기본 비용입니다.", "최초 도착 시각을 출력하세요. 불가능하면 -1입니다."),
        ("기본 비용표가 되는 여닫이 주기", "기본 비용이 주기이고 위상은 K를 주기로 나눈 나머지입니다. 이동 시간은 도착 표식+1입니다.", "최소 도착 시각을 출력하세요. 도달할 수 없으면 -1입니다."),
        ("두 끝의 작은 위상으로 개문", "주기는 두 표식의 합+1, 위상은 두 표식 중 작은 것, 이동 시간은 기본 비용+1입니다.", "도착 시각의 최솟값을 출력하세요. 불가능하면 -1입니다."),
        ("닫힌 출구를 뺀 순차 개방", "도착 표식 K인 길을 닫습니다. 주기는 기본 비용을 4로 나눈 나머지+1, 위상은 도착 표식을 주기로 나눈 나머지, 이동 시간은 기본 비용입니다.", "최소 도착 시각을 출력하세요. 불가능하면 -1입니다."),
    )),
    ("fixed-hop", "검교정용 운반판은 방향 길을 정확히 K+2번 사용한 뒤 T에서 멈춥니다. 같은 정점에 여러 번 도착할 수 있으며 첫 이동의 순번은 1입니다.", "dynamic-programming graph", limited, (
        ("통과 금지 누름판과 정수 횟수", "표식 K인 정점에는 들어갈 수 없습니다. 기본 비용에 도착 표식을 더합니다.", MIN_COST),
        ("이동 순번에 비례하는 점검표", "각 이동은 그 이동 순번과 해당 길의 기본 비용을 곱한 요금을 냅니다.", MIN_COST),
        ("짝홀을 교대하는 고정 경로", "표식의 짝홀이 다른 곳으로만 갈 수 있으며 기본 비용을 냅니다.", MIN_COST),
        ("짝수 번째 운반 비용 할인", "짝수 순번 이동에만 기본 비용을 절반으로 올림해 냅니다. 홀수 순번에는 기본 비용을 냅니다.", MIN_COST),
        ("교대로 읽는 발신과 수신표", "홀수 순번은 기본 비용에 도착 표식을, 짝수 순번은 출발 표식을 더합니다.", MIN_COST),
    )),
    ("weighted-reach", "각 정점의 최소 통행 요금을 알기 위해 S에서 여러 방향 길을 조합합니다. 도달할 수 없는 곳은 집계하지 않습니다.", "dijkstra heap graph", weighted_reach, (
        ("저가 안전 길의 예산 보고서", "기본 비용 K+6 이하 길만 쓰며 비용에는 도착 표식을 더합니다.", "S를 제외하고 최소 비용 5+3K 이하인 곳의 수를 출력하세요."),
        ("짝홀 조건을 만난 먼 발송지", "양 끝 표식 합의 짝홀이 K와 같은 길을 사용하고 기본 비용에 출발 표식을 더합니다.", "S를 제외하고 최소 비용이 K+3 이상인 곳의 수를 출력하세요."),
        ("한 종류 영수증을 제외한 목적지", "기본 비용 K인 길을 닫습니다.", MIN_COST),
        ("최단 통행료가 움직인 표식 총량", "도착 표식 K인 길을 닫고 기본 비용을 더합니다.", "도달지마다 최단 통행료에 표식을 곱해 모두 더한 값을 출력하세요."),
    )),
    ("tracked", "각 이동은 기본 비용이 들고 일부 이동은 제한 원장을 채웁니다. 제한 원장은 0부터 시작하며 어느 순간에도 K+2를 넘지 않습니다.", "dijkstra heap state-space-search graph", flagged, (
        ("동일 표식 입구의 소모 장부", "도착 표식 K인 이동에서 제한 원장을 2만큼 채웁니다.", MIN_COST),
        ("싼 방향 길에 붙는 횟수 표", "기본 비용 4+K 이하의 이동에서 제한 원장을 1만큼 채웁니다.", MIN_COST),
        ("같은 표식 구간의 이중 기록", "같은 표식 사이를 지나면 원장을 1 채우고 추가 요금 1을 냅니다.", MIN_COST),
        ("최종 수치가 맞는 때의 영수증", "기본 비용과 도착 표식의 합을 4로 나눈 나머지가 K이면 원장을 1 채우고 추가 요금 1을 냅니다. T에서 원장에 정확히 K가 있어야 합니다.", MIN_COST),
    )),
    ("credit-path", "표본을 반복 운송할 수 있는 방향 길마다 실제 비용이 정해집니다. 실제 비용이 음수여도 사용할 수 있습니다.", "bellman-ford graph bfs", adjusted, (
        ("도착 보정으로 쌓이는 통행 적립", "기본 비용에서 도착 표식과 K를 뺍니다.", "T에 닿는 최소 비용을 출력하세요. 불가능하면 NONE, 비용을 끝없이 줄일 수 있으면 UNBOUNDED입니다."),
        ("출발지 보조금의 행선 점검", "기본 비용에서 출발 표식의 두 배를 뺍니다.", "최소 비용을 출력하세요. 도달 불가능하면 NONE, 하한이 없으면 UNBOUNDED입니다."),
        ("같은 표식만 받은 차감 장부", "두 끝 표식이 같은 길만 기본 비용에서 2K를 뺍니다.", "최소 비용을 출력하세요. 도달 불가능하면 NONE, 하한이 없으면 UNBOUNDED입니다."),
        ("감소 경로의 겹친 차감표", "도착 표식이 출발 표식보다 큰 길을 제거합니다. 남은 기본 비용에서 두 표식의 합을 뺍니다.", "최소 비용을 출력하세요. 도달 불가능하면 NONE, 하한이 없으면 UNBOUNDED입니다."),
    )),
    ("cost-matrix", "검수자가 열린 방향 길을 바탕으로 서로 다른 두 정점 사이의 최소 비용 장부를 작성합니다. 출발과 도착이 바뀌면 별도 항목이며, 도달하지 않는 방향은 기입하지 않습니다.", "floyd-warshall matrix graph", all_pairs, (
        ("도착 금지 표식 뒤의 통행 장부", "도착 표식 K인 길을 닫으며 기본 비용에 출발 표식을 더합니다.", "정점이 서로 다르고 도달 가능한 순서쌍 수를 출력하세요."),
        ("최저 요금선 중 가장 무거운 칸", "기본 비용이 K보다 작으면 닫으며 기본 비용에 도착 표식을 더합니다.", "장부의 최소 비용 중 가장 큰 값을 출력하세요. 장부가 비면 -1입니다."),
        ("승인 비용선의 양방향 합계", "기본 비용이 8+출발 표식 이하인 길만 승인합니다. 같은 표식 사이에서는 기본 비용에 K를 더합니다.", "양방향 모두 가능할 때만 정점 쌍마다 두 방향 최단 비용을 더한 후 모두 합산하세요. 한 쌍은 한 번만 셉니다."),
        ("내림 표식 이동의 예산별 집계", "도착 표식이 출발 표식보다 큰 길을 닫으며 기본 비용에 두 표식의 차의 절댓값을 더합니다.", "최단 비용이 4×(K+1) 이하인 서로 다른 출발·도착 순서쌍 수를 출력하세요."),
    )),
    ("time-budget", "예약 차량은 시각 0에 S를 출발해 시각 2K+8 이내에 T에 도착해야 합니다. 대기할 수 없으며 각 이동은 시간과 요금을 별도로 소비합니다.", "dynamic-programming state-space-search graph", scheduled, (
        ("서로 다른 짝홀에서만 여는 문", "출발 시각과 도착 표식의 짝홀이 다를 때만 이동합니다. 시간은 도착 표식+1, 요금은 기본 비용입니다.", MIN_COST),
        ("점점 밝아지는 길의 시각 할증", "도착 표식이 출발 표식보다 작아질 수 없습니다. 시간은 출발 표식+1, 요금은 기본 비용과 출발 시각을 3으로 나눈 나머지의 합입니다.", MIN_COST),
        ("도착 짝홀까지 맞추는 시간표", "시간은 기본 비용을 3으로 나눈 나머지+1이고, 출발 시각이 홀수일 때만 기본 비용의 두 배를 냅니다. T에 도착하는 시각과 K의 짝홀은 같아야 합니다.", MIN_COST),
        ("휴지기에는 움직이지 못하는 차량", "출발 시각을 4로 나눈 나머지가 K이면 이동을 시작할 수 없습니다. 시간은 도착 표식이 짝수면 1, 홀수면 2입니다. 기본 비용에서 출발 표식을 뺀 뒤 0 미만이면 0을 냅니다.", MIN_COST),
    )),
)


ADVICE = (
    ("S에 인접한 방향 길을 따로 꺼냅니다.", "방향을 보존한 채 인접 비용을 정리해 조건을 만족하는 길만 집계합니다."),
    ("첫 번째 길과 두 번째 길이 만나는 정점만 확인합니다.", "S에서 나가는 길과 T로 들어가는 길을 중간 정점 번호로 대응시켜 비용을 계산합니다."),
    ("각 길의 실제 결제액을 먼저 계산합니다.", "이동 가능 여부와 음수가 아닌 비용을 정한 뒤 다익스트라로 최소 비용을 구합니다."),
    ("정점마다 최단 거리를 한 번 구하고 별도로 집계합니다.", "사용하는 길과 비용을 먼저 구한 뒤 S에서 다익스트라를 합니다. 최단 비용 기록에 있는 정점만 집계하고 S는 제외합니다."),
    ("거점별로 각각 탐색할 필요는 없습니다.", "S에서 다익스트라를 하고, T에서 역방향 길로 다익스트라를 해 두 구간의 값을 구합니다. 둘 다 도달이 가능한 후보에서 조건을 계산합니다."),
    ("초기 비용이 다른 여러 정점을 한 힙에 넣습니다.", "출발 가능한 지점 모두를 초기 비용과 함께 우선순위 큐에 넣고 다익스트라를 진행합니다. 가상의 공통 출발점에서 초기 비용 간선을 두는 것과 같습니다."),
    ("힙의 우선순위를 두 수치의 순서쌍으로 둡니다.", "이동마다 음수가 아닌 두 수치를 더하고 순서쌍을 사전식으로 비교합니다. 더 좋은 순서쌍으로 갱신하는 다익스트라로 계산합니다."),
    ("다음 길을 지날 때 정격이 얼마나 커지는지 확인합니다.", "현재 정격과 다음 길의 평가값 중 큰 값을 다음 정격으로 사용합니다. 확장해도 값이 줄지 않아 다익스트라로 최소 정격을 구할 수 있습니다."),
    ("출발 가능한 다음 시각을 나머지 연산으로 구합니다.", "현재 시각 t, 주기 p, 위상 r일 때 기다림은 r−t를 p로 나눈 0 이상 나머지입니다. 대기해 더 늦게 출발해도 더 일찍 도착할 수 없으므로 도착 시각을 기준으로 다익스트라를 적용합니다."),
    ("정점 둘만으로는 이동 순번을 알 수 없습니다.", "이전 층의 정점별 최솟값만 읽으며 방향 길을 완화합니다. 새 층이 정확히 한 번 더 이동한 뒤의 최소 비용을 나타냅니다."),
    ("최단 거리를 계산한 뒤에 보고서 조건을 적용합니다.", "사용 가능한 방향 길을 정한 뒤 S에서 다익스트라를 합니다. 도달 지점의 최단 거리로 목표 지표를 계산합니다."),
    ("같은 지점이라도 원장 값마다 별도의 거리가 필요합니다.", "정점과 누적 원장 값으로 상태를 만들고 원장 상한을 넘는 이동을 추가하지 않습니다. 상태 그래프에서 최소 비용을 구합니다."),
    ("비용을 끝없이 낮추는 순환이 T에 영향을 주는지 확인합니다.", "벨먼-포드 계산에서 N번째에 갱신되는 정점으로부터 갈 수 있는 곳을 찾습니다. T가 거기에 있으면 하한이 없습니다. 순환이 출발에서 닿고 도착도 그 영향에 들어야 합니다."),
    ("모든 출발점에서의 최소 비용을 작은 행렬로 유지합니다.", "대각은 0, 직행은 실제 비용, 나머지는 무한대로 준비합니다. 중간에 허용하는 정점을 하나씩 늘리는 플로이드-워셜을 적용합니다."),
    ("사용한 시간별로 정점의 최저 요금을 따로 둡니다.", "이동 시간이 양수이므로 시각 오름차순으로 갱신합니다. 규칙에서 금지하거나 기한을 넘는 이동을 건너뛰고, 원하는 시각 조건에서 T의 비용을 비교합니다."),
)


def build():
    pack = BankPack("shortest-path")
    stress = {3: 56, 5: 50, 7: 62, 8: 55, 9: 57, 10: 45, 11: 57, 12: 51, 13: 52, 14: 44, 15: 48}
    for level, ((name, rule, tags, solve, variants), (hint, explanation)) in enumerate(zip(SPECS, ADVICE), 1):
        register(pack, level, "routes-" + name, variants, rule,
                 f"{FORMAT} 2≤N≤100, 0≤M≤4N.", tags, hint, explanation, solve,
                 lambda raw, i, solve=solve: solve(raw, i, True), fixture, hard=stress.get(level, 0))
    return pack.problems
