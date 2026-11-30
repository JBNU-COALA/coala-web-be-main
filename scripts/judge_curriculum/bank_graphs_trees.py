"""Original rooted-tree, connectivity, spanning, and tree-DP exercises."""

from collections import Counter
from itertools import combinations
from math import inf

from .authoring import BankPack
from .bank_graphs_cases import edges, encode, register, tokens


FMT = (
    "첫 줄에 정점 수 N, 연결 수 M, 서로 다른 정점 S와 T, 기준값 K가 주어집니다. "
    "둘째 줄에 정점 번호 1부터 N까지의 표식 N개가 차례로 주어집니다. "
    "이어지는 M줄은 양방향 연결의 양 끝 u, v, 양의 무게 w입니다. "
    "정점 번호는 1 이상 N 이하입니다. 한 쌍의 연결은 한 번만 주어지고 자기 자신과 연결되지 않습니다. "
    "표식과 K는 0 이상 3 이하, 무게는 1 이상 8 이하입니다."
)


def fixture(rng, n, kind, general=False):
    if general:
        connections = edges(rng, n, kind, undirected=True)
    elif kind == 0:
        hub = rng.randint(1, n)
        connections = [(hub, v) for v in range(1, n + 1) if hub != v]
    elif kind == 1:
        connections = [(v, v + 1) for v in range(1, n)]
    else:
        order = list(range(1, n + 1))
        rng.shuffle(order)
        connections = [(rng.choice(order[:i]), u) for i, u in enumerate(order[1:], 1)]
    s, t = rng.sample(range(1, n + 1), 2)
    return encode((n, len(connections), s, t, rng.randrange(4)),
                  [(u, v, rng.randint(1, 8)) for u, v in connections],
                  [rng.randrange(4) for _ in range(n)])


def read(raw):
    stream = tokens(raw)
    n, m, s, t, k = (next(stream) for _ in range(5))
    a = [0] + [next(stream) for _ in range(n)]
    links = list(zip(stream, stream, stream))
    assert len(links) == m
    return n, s, t, k, a, links


def graph(n, links):
    g = [[] for _ in range(n + 1)]
    for v, u, w in links:
        g[v].append((u, w))
        g[u].append((v, w))
    return g


def rooted(g, root):
    n = len(g) - 1
    parent = [0] * (n + 1)
    depth = [0] * (n + 1)
    dist = [0] * (n + 1)
    order = [root]
    for v in order:
        for u, w in g[v]:
            if u != parent[v]:
                parent[u] = v
                depth[u] = depth[v] + 1
                dist[u] = dist[v] + w
                order.append(u)
    return parent, depth, dist, order


def simple_path(g, start, end):
    """Enumerate paths until reaching the endpoint, without any rooted metadata."""
    stack = [(start, (start,), ())]
    while stack:
        v, path, cost = stack.pop()
        if v == end:
            return path, cost
        stack.extend((u, path + (u,), cost + (w,)) for u, w in g[v] if u not in path)
    return (), ()


def vertex_degree(raw, i, oracle=False):
    n, s, t, k, a, links = read(raw)
    if oracle:
        neighbors = {v: {x if y == v else y for x, y, _ in links if v in (x, y)} for v in range(1, n + 1)}
    else:
        neighbors = {v: {u for u, _ in ns} for v, ns in enumerate(graph(n, links)) if v}
    if i == 0:
        return sum(len(ns) == 1 and a[v] == k for v, ns in neighbors.items())
    if i == 1:
        return sum(len(ns) >= k + 1 and v != t for v, ns in neighbors.items())
    if i == 2:
        return sum(a[v] != a[s] for v in neighbors[s])
    if i == 3:
        return sum(a[v] for v, ns in neighbors.items() if len(ns) % 2 == k % 2)
    return sum(w for u, v, w in links if len(neighbors[u]) == 1 or len(neighbors[v]) == 1)


def root_report(raw, i, oracle=False):
    n, s, t, k, a, links = read(raw)
    g = graph(n, links)
    if oracle:
        paths = [(), *(simple_path(g, s, v)[0] for v in range(1, n + 1))]
        parent = [0 if len(path) <= 1 else path[-2] for path in paths]
        depth = [len(path) - 1 for path in paths]
    else:
        parent, depth, _, _ = rooted(g, s)
    if i == 0:
        return sum(depth[v] == k + 1 for v in range(1, n + 1))
    if i == 1:
        return sum(v != s and a[v] == a[parent[v]] for v in range(1, n + 1))
    if i == 2:
        return sum(depth[v] for v in range(1, n + 1) if a[v] == a[t])
    if i == 3:
        return sum(depth[v] for v in range(1, n + 1) if parent[v] == t)
    return max(depth[v] for v in range(1, n + 1) if depth[v] % 2 == k % 2) if any(
        depth[v] % 2 == k % 2 for v in range(1, n + 1)) else -1


def branches(raw, i, oracle=False):
    n, s, t, k, a, links = read(raw)
    g = graph(n, links)
    parent, depth, _, order = rooted(g, s)
    if i == 0:
        weight = [0] + [1] * n
    elif i == 1:
        weight = [0] + [int(a[v] == k) for v in range(1, n + 1)]
    elif i == 2:
        weight = a[:]
    elif i == 3:
        weight = [0] + [int(a[v] != a[t]) for v in range(1, n + 1)]
    else:
        weight = [0] + [int(len(g[v]) == 1 and v != s) for v in range(1, n + 1)]
    if oracle:
        summary = [0] * (n + 1)
        for v in range(1, n + 1):
            for w in simple_path(g, s, v)[0]:
                summary[w] += weight[v]
    else:
        summary = weight[:]
        for v in reversed(order[1:]):
            summary[parent[v]] += summary[v]
    if i == 0:
        return summary[t]
    if i == 1:
        return max(summary[v] for v in range(1, n + 1) if v != s)
    if i == 2:
        return sum(summary[v] >= k + 1 for v in range(1, n + 1) if v != s)
    if i == 3:
        return summary[s] - summary[t]
    return sum(summary[v] == k + 1 for v in range(1, n + 1))


def path_report(raw, i, oracle=False):
    n, s, t, k, a, links = read(raw)
    g = graph(n, links)
    if oracle:
        vertices, weights = simple_path(g, s, t)
    else:
        parent, _, dist, _ = rooted(g, s)
        vertices = [t]
        weights = []
        while vertices[-1] != s:
            v = vertices[-1]
            weights.append(dist[v] - dist[parent[v]])
            vertices.append(parent[v])
        vertices.reverse()
        weights.reverse()
    if i == 0:
        return sum(w for w in weights if w <= k + 2)
    if i == 1:
        return sum(a[v] != a[u] for v, u in zip(vertices, vertices[1:]))
    if i == 2:
        return sum(w for j, w in enumerate(weights, 1) if j % 2 == k % 2)
    if i == 3:
        return sum(a[u] == k for u in vertices[1:-1])
    return max(abs(w - a[v]) for w, v in zip(weights, vertices[1:]))


def clipped(raw, i, oracle=False):
    n, s, t, k, a, links = read(raw)
    remaining = [(u, v, w) for u, v, w in links if (
        w <= k + 2 if i == 0 else a[u] != a[v] if i == 1 else a[v] != k and a[u] != k if i == 2
        else (a[u] + a[v]) % 2 == w % 2 if i == 3 else w > abs(a[u] - a[v])
    )]
    if oracle:
        labels = list(range(n + 1))
        for u, v, _ in remaining:
            keep, drop = labels[u], labels[v]
            labels = [keep if x == drop else x for x in labels]
    else:
        components = Union(n)
        for u, v, _ in remaining:
            components.join(u, v)
        labels = [0] + [components.root(v) for v in range(1, n + 1)]
    counts = Counter(labels[1:])
    if i == 0:
        return max(counts.values())
    if i == 1:
        return counts[labels[s]]
    if i == 2:
        return int(counts[labels[t]] == 1)
    if i == 3:
        return sum(c * (c - 1) // 2 for c in counts.values())
    return int(labels[s] == labels[t])


def ancestors(raw, i, oracle=False):
    n, s, t, k, a, links = read(raw)
    g = graph(n, links)

    def count(path, weights):
        # Ancestors exclude the queried vertex itself.
        if i == 0:
            return len(path) > k + 1 and path[-k - 2] or 0
        if i == 1:
            return next((v for v in reversed(path[:-1]) if a[v] == k), 0)
        if i == 2:
            return sum(a[v] == a[t] for v in path[:-1])
        if i == 3:
            return sum(w <= k + 2 for w in weights)
        return sum(a[v] != a[t] for v in path[:-1])

    if oracle:
        return count(*simple_path(g, s, t))
    parent, _, dist, _ = rooted(g, s)
    path = [t]
    w = []
    while parent[path[-1]]:
        last = path[-1]
        w.append(dist[last] - dist[parent[last]])
        path.append(parent[last])
    return count(path[::-1], w[::-1])


def best_spread(raw, i, oracle=False):
    n, s, t, k, a, links = read(raw)
    weights = [(u, v, w + (
        a[u] + a[v] if i == 0 else
        int(a[u] == a[v]) if i == 1 else
        abs(a[u] - a[v]) if i == 2 else
        int(w > k + 1) if i == 3 else
        (w if a[u] == a[v] else 0)
    )) for u, v, w in links]
    g = graph(n, weights)
    if oracle:
        result = [-1] + [max(sum(simple_path(g, v, u)[1]) for u in range(1, n + 1)) for v in range(1, n + 1)]
    else:
        first = max(range(1, n + 1), key=rooted(g, 1)[2].__getitem__)
        dl = rooted(g, first)[2]
        second = max(range(1, n + 1), key=dl.__getitem__)
        dr = rooted(g, second)[2]
        result = [max(x, y) for x, y in zip(dl, dr)]
    if i == 0:
        return max(result)
    if i == 1:
        return min(result[1:])
    if i == 2:
        return sum(v == min(result[1:]) for v in result[1:])
    if i == 3:
        return result[s] + result[t]
    return min(range(1, n + 1), key=lambda v: (result[v], v))


def common(raw, i, oracle=False):
    n, s, t, k, a, links = read(raw)
    g = graph(n, links)
    parent, depth, d, _ = rooted(g, s)

    def locate(u, v):
        if oracle:
            p, q = simple_path(g, s, u)[0], simple_path(g, s, v)[0]
            return next((x for x, y in reversed(list(zip(p, q))) if x == y))
        while u != v:
            if depth[u] >= depth[v]:
                u = parent[u]
            else:
                v = parent[v]
        return u

    if i == 0:
        report = [locate(v, t) for v in range(1, n + 1) if a[v] == k]
        return sum(depth[w] for w in report)
    if i == 1:
        report = [locate(u, v) for u, v in combinations(range(1, n + 1), 2) if a[u] == a[v]]
        return sum(w == t for w in report)
    if i == 2:
        report = [locate(v, t) for v in range(1, n + 1) if v != t and a[v] != a[t]]
        return len(set(report))
    if i == 3:
        report = [(locate(u, v), u, v) for u, v in combinations(range(1, n + 1), 2) if a[u] != a[v]]
        return sum(d[u] + d[v] - 2 * d[w] <= k + 6 for w, u, v in report)
    report = [(locate(v, t), v) for v in range(1, n + 1) if a[v] == k and v != t]
    return max((depth[t] - depth[w] for w, _ in report), default=-1)


def decodable(raw, i, oracle=False):
    n, s, t, k, a, links = read(raw)
    g = graph(n, links)

    def step(value, w, code):
        if i == 0:
            return (value + w + code) % 4
        if i == 1:
            return (2 * value + code + w) % 4
        if i == 2:
            return value ^ ((code + w) % 4)
        if i == 3:
            return min(3, max(0, value + code - w))
        return (value + (1 if code == value else w)) % 4

    values = {}
    if oracle:
        for v in range(1, n + 1):
            p, ws = simple_path(g, s, v)
            value = a[s]
            for z, w in zip(p[1:], ws):
                value = step(value, w, a[z])
            values[v] = value
    else:
        p, _, d, order = rooted(g, s)
        values[s] = a[s]
        for v in order[1:]:
            values[v] = step(values[p[v]], d[v] - d[p[v]], a[v])
    return values[t], sum(value == k for value in values.values())


def selected(raw, i, oracle=False):
    n, s, t, k, a, links = read(raw)
    if oracle and n > 12:
        return None
    g = graph(n, links)

    def allowed(v):
        return v != t if i == 0 else a[v] != k if i == 1 else True

    def weight(v):
        return (
            1 + a[v] if i == 0 else a[v] if i == 1 else
            1 if i == 2 else a[v] + int(v == t) if i == 3 else
            (k + 1) if a[v] == a[t] else 1
        )

    if oracle:
        best = -1
        for mask in range(1 << n):
            chosen = {v for v in range(1, n + 1) if mask & (1 << (v - 1))}
            if (i != 2 or s in chosen) and all(map(allowed, chosen)) and not any(
                u in chosen and v in chosen for u, v, _ in links
            ):
                best = max(best, sum(map(weight, chosen)))
        return best
    parent, _, _, order = rooted(g, s)
    yes = [weight(v) if allowed(v) else -inf for v in range(n + 1)]
    no = [0] * (n + 1)
    for v in reversed(order[1:]):
        yes[parent[v]] += no[v]
        no[parent[v]] += max(yes[v], no[v])
    return yes[s] if i == 2 else max(yes[s], no[s])


def rerooted(raw, i, oracle=False):
    n, s, t, k, a, links = read(raw)
    weights = [(u, v, (
        w if i in (0, 1) else w + abs(a[u] - a[v]) if i == 2 else w * (1 + int(a[u] == a[v]))
    )) for u, v, w in links]
    mass = [0] + [(
        int(a[v] == k) if i == 0 else
        a[v] + 1 if i == 1 else
        int(v != s and v != t) if i == 2 else
        2 if a[v] == a[t] else 1
    ) for v in range(1, n + 1)]
    g = graph(n, weights)
    if oracle:
        costs = [0] + [sum(mass[v] * sum(simple_path(g, u, v)[1]) for v in range(1, n + 1))
                       for u in range(1, n + 1)]
    else:
        p, _, ds, order = rooted(g, s)
        size = mass[:]
        for v in reversed(order[1:]):
            size[p[v]] += size[v]
        costs = [0] * (n + 1)
        costs[s] = sum(x * y for x, y in zip(ds, mass))
        total = size[s]
        for v in order[1:]:
            costs[v] = costs[p[v]] + (ds[v] - ds[p[v]]) * (total - 2 * size[v])
    if i == 0:
        return min(costs[1:])
    if i == 1:
        return sum(v == max(costs[1:]) for v in costs[1:])
    if i == 2:
        return min(range(1, n + 1), key=lambda v: (costs[v], v))
    return max(costs[1:]) - min(costs[1:])


class Union:
    def __init__(self, size):
        self.parents = list(range(size + 1))
        self.sizes = [1] * (size + 1)

    def root(self, v):
        while self.parents[v] != v:
            self.parents[v] = self.parents[self.parents[v]]
            v = self.parents[v]
        return v

    def join(self, a, b):
        a, b = self.root(a), self.root(b)
        if a == b:
            return False
        if self.sizes[a] < self.sizes[b]:
            a, b = b, a
        self.parents[b] = a
        self.sizes[a] += self.sizes[b]
        return True


def opening(raw, i, oracle=False):
    n, s, t, k, a, links = read(raw)
    weighted = [(u, v, (
        w + a[u] + a[v] if i == 0 else
        w + int(a[u] != a[v]) if i == 1 else
        w + abs(a[u] - a[v]) if i == 2 else
        w * (k + 1) + int(a[u] == a[v])
    )) for u, v, w in links]
    thresholds = sorted({w for _, _, w in weighted})
    if oracle:
        for limit in thresholds:
            g = graph(n, [(u, v, w) for u, v, w in weighted if w <= limit])
            group = rooted(g, s)[3]
            if (t in group if i in (0, 3) else
                len(group) >= min(n, k + 2) if i == 1 else
                sum(a[v] == a[t] for v in group) >= min(sum(x == a[t] for x in a[1:]), k + 1)):
                return limit
        return -1
    components = Union(n)
    nr = [0] + [int(a[v] == a[t]) for v in range(1, n + 1)]
    chosen = sorted(weighted, key=lambda x: x[2])
    for u, v, w in chosen:
        pa, pb = components.root(u), components.root(v)
        if components.join(u, v):
            nr[components.root(u)] = nr[pa] + nr[pb]
        home = components.root(s)
        if (home == components.root(t) if i in (0, 3) else
            components.sizes[home] >= min(n, k + 2) if i == 1 else
            nr[home] >= min(sum(x == a[t] for x in a[1:]), k + 1)):
            return w
    return -1


def spine(raw, i, oracle=False):
    n, s, t, k, a, links = read(raw)
    selected = [(u, v, w + (
        a[u] + a[v] if i == 0 else (1 if a[u] == a[v] else 0) if i == 1
        else k if a[u] == a[v] else 0
    )) for u, v, w in links if (
        w <= 6 + k if i == 0 else a[u] != k and a[v] != k if i == 1
        else w % 2 == k % 2 if i == 2 else a[u] != a[v]
    )]
    if oracle:
        g = graph(n, selected)
        seen = {s}
        total = 0
        while len(seen) < n:
            available = [(w, v) for u in seen for v, w in g[u] if v not in seen]
            if not available:
                return -1
            w, v = min(available) if i != 3 else max(available)
            total += w
            seen.add(v)
        return total
    dsu = Union(n)
    total = used = 0
    for u, v, w in sorted(selected, key=lambda x: x[2], reverse=i == 3):
        if dsu.join(u, v):
            used += 1
            total += w
    return total if used == n - 1 else -1


def binary_report(raw, i, oracle=False):
    n, s, t, k, a, links = read(raw)
    g = graph(n, links)
    p, depth, _, order = rooted(g, s)
    pairs = [(u, v) for u, v in combinations(range(1, n + 1), 2) if (
        a[u] == a[v] if i == 0 else a[u] != a[v] if i == 1 else
        a[u] == k or a[v] == k if i == 2 else t not in (u, v)
    )]

    def metric(u, v, w):
        if i == 0:
            return w + a[u] + a[v]
        if i == 1:
            return int(w <= k + 2)
        if i == 2:
            return w * (1 + int(a[u] == a[v]))
        return int(a[u] != a[v])

    if oracle:
        results = []
        for u, v in pairs:
            path, ws = simple_path(g, u, v)
            values = [metric(x, y, w) for x, y, w in zip(path, path[1:], ws)]
            results.append(max(values) if i in (0, 2) else sum(values))
    else:
        initial = [0] * (n + 1)
        for u, v, w in links:
            child = u if p[u] == v else v
            initial[child] = metric(u, v, w)
        combine = max if i in (0, 2) else lambda x, y: x + y
        ancestors = [p]
        metrics = [initial]
        for _ in range(n.bit_length()):
            a0, m0 = ancestors[-1], metrics[-1]
            ancestors.append([a0[a0[u]] for u in range(n + 1)])
            metrics.append([combine(m0[u], m0[a0[u]]) for u in range(n + 1)])

        def query(u, v):
            if depth[u] < depth[v]:
                u, v = v, u
            dif = depth[u] - depth[v]
            value = 0
            for bit in range(n.bit_length()):
                if dif & (1 << bit):
                    value = combine(value, metrics[bit][u])
                    u = ancestors[bit][u]
            if u == v:
                return value
            for bit in range(n.bit_length() - 1, -1, -1):
                if ancestors[bit][u] != ancestors[bit][v]:
                    value = combine(value, combine(metrics[bit][u], metrics[bit][v]))
                    u, v = ancestors[bit][u], ancestors[bit][v]
            return combine(value, combine(initial[u], initial[v]))

        results = [query(u, v) for u, v in pairs]
    if i == 0:
        return sum(results)
    if i == 1:
        return max(results, default=-1)
    if i == 2:
        return sum(value <= k + 7 for value in results)
    return sum(value == k for value in results)


def connected_selection(raw, i, oracle=False):
    n, s, t, k, a, links = read(raw)
    if oracle and n > 12:
        return None
    want = k + 2
    if n < want:
        return -1
    g = graph(n, links)
    def usable(v):
        return v != t if i == 0 else a[v] != k if i == 1 else True
    def score(v):
        return (a[v] if i < 2 else a[v] + 1 if i == 2 else int(a[v] == a[t]))

    if oracle:
        best = -1
        for vertices in combinations(range(1, n + 1), want):
            chosen = set(vertices)
            if i == 3 and s not in chosen:
                continue
            if not all(map(usable, chosen)):
                continue
            inside = sum(u in chosen and v in chosen for u, v, _ in links)
            if inside == want - 1:
                best = max(best, sum(map(score, chosen)))
        return best
    parent, _, _, order = rooted(g, s)
    reports = [{} for _ in range(n + 1)]
    for v in reversed(order):
        if not usable(v):
            continue
        chosen = {1: score(v)}
        for u, _ in g[v]:
            if parent[u] != v:
                continue
            merge = chosen.copy()
            for left, first in chosen.items():
                for right, second in reports[u].items():
                    size = left + right
                    if size <= want:
                        merge[size] = max(merge.get(size, -1), first + second)
            chosen = merge
        reports[v] = chosen
    return reports[s].get(want, -1) if i == 3 else max(row.get(want, -1) for row in reports)


SPECS = (
    ("connections", "연결대 번호 옆에 직접 맞물린 연결 수를 차수로 적습니다. 접합 방향은 없습니다.",
     "tree frequency", vertex_degree, "각 연결의 양쪽 차수에 1을 더합니다.", (
         ("외갈래에 붙은 확인 마크", "차수가 1이고 표식이 K인 곳만 확인합니다.", "확인한 정점 수를 출력하세요."),
         ("밀집 받침대의 점검 수", "T를 제외하고 차수가 K+1 이상인 정점을 찾습니다.", "찾은 정점 수를 출력하세요."),
         ("다른 표식으로 쇳대를 받치는 곳", "S와 직접 연결되고 S와 표식이 다른 정점을 셉니다.", "정점 수를 출력하세요."),
         ("짝홀 차수 장부의 표식 합", "차수와 K의 짝홀이 같은 정점만 장부에 넣습니다.", "장부 정점의 표식 합을 출력하세요."),
         ("끝단 받침쇠의 무게 집계", "양 끝 중 적어도 하나의 차수가 1인 연결을 기록합니다.", "기록한 연결의 무게 합을 출력하세요. 한 연결은 한 번만 셉니다."),
     )),
    ("levels", "종이 가지 모형의 뿌리를 S에 놓습니다. 뿌리와 정점 사이의 연결 수를 깊이라 하며 뿌리 깊이는 0입니다.",
     "tree bfs", root_report, "뿌리에서 탐색해 부모와 깊이를 채웁니다.", (
         ("건축 모형의 한 층 더 아래", "깊이가 K+1인 정점을 읽습니다.", "해당 정점 수를 출력하세요."),
         ("부모 판과 같은 결", "부모와 표식이 같은 정점만 기록합니다. 뿌리에는 부모가 없습니다.", "기록한 정점 수를 출력하세요."),
         ("T 표식에 딸린 계단 길이", "T와 표식이 같은 정점을 모두 찾습니다.", "찾은 정점 깊이의 합을 출력하세요."),
         ("분기상자의 바로 아래 칸", "부모가 T인 정점만 찾습니다.", "찾은 정점의 깊이 합을 출력하세요."),
         ("짝홀 층의 최대 표시 높이", "깊이의 짝홀이 기준값 K와 같은 정점만 살핍니다.", "조건을 만족하는 가장 깊은 깊이를 출력하세요. 없으면 -1입니다."),
     )),
    ("branches", "철제 가지의 뿌리를 S로 봅니다. 어떤 정점의 아래에는 자기 자신과 그 정점을 거쳐 뿌리로 가는 모든 자손이 포함됩니다.",
     "tree dfs dynamic-programming", branches, "자식의 집계를 부모로 보내는 순서는 뿌리에서 출발한 순서의 역순입니다.", (
         ("T 아래 조립물의 부품 수", "T의 아래에 놓인 정점을 기록합니다.", "기록한 정점 수를 출력하세요."),
         ("표식 K를 많이 감싼 가지", "뿌리를 뺀 각 정점에 대해 그 아래 표식 K인 정점을 셉니다.", "정점별 계산값의 최댓값을 출력하세요."),
         ("합계 선을 넘은 가지 판정", "뿌리 외 각 정점 아래에 들어 있는 표식을 더합니다.", "그 합계가 K+1 이상인 정점 수를 출력하세요."),
         ("T의 받침을 들어낸 검사", "T의 아래를 통째로 제외합니다. 남은 곳 중 T와 표식이 다른 정점만 검사합니다.", "검사한 정점 수를 출력하세요."),
         ("정확한 잎 개수의 꺾쇠", "자식이 하나도 없는 정점을 잎으로 봅니다. 각 정점 아래에 있는 잎 수를 구하며 뿌리도 하나의 후보입니다.", "아래의 잎 수가 K+1인 정점 수를 출력하세요."),
     )),
    ("single-trail", "스튜디오 케이블은 순환이 없는 한 망을 이루므로 S에서 T에 이르는 단순 경로가 하나뿐입니다. 이번 기록은 그 경로만 읽습니다.",
     "tree dfs", path_report, "뿌리를 S로 두고 T에서 부모를 따라가면 경로를 역순으로 훑을 수 있습니다.", (
         ("가벼운 케이블만 저울에", "무게가 K+2 이하인 경로 연결만 저울에 올립니다.", "그 연결 무게 합을 출력하세요."),
         ("케이블을 따라 바뀐 표식 수", "경로를 가며 직전과 정점 표식이 달라질 때마다 기록합니다.", "기록 수를 출력하세요."),
         ("출발부터 하나씩 건넨 차수표", "첫 연결부터 1번으로 번호를 붙입니다. 번호의 짝홀이 K와 같은 연결만 기록합니다.", "기록한 연결의 무게 합을 출력하세요."),
         ("양 끝을 뺀 표식 점검", "경로 위의 S와 T를 뺀 나머지 정점 중 표식 K인 곳을 셉니다.", "정점 수를 출력하세요."),
         ("도착 눈금 대비 케이블 이격", "경로의 각 이동을 순서대로 보고 연결 무게와 그 이동의 도착 표식의 차에 절댓값을 취합니다.", "차의 최댓값을 출력하세요."),
     )),
    ("removals", "책장 부품을 이어 두었지만 품질 규칙에 맞지 않는 연결은 잘라냅니다. 정점은 버리지 않습니다. 남은 연결로만 왕복할 수 있습니다.",
     "tree disjoint-set", clipped, "통과한 연결을 유니온 파인드로 합칩니다.", (
         ("분리 선반의 가장 큰 단위", "무게가 K+2를 넘는 연결을 모두 끊습니다.", "가장 큰 그룹의 정점 수를 출력하세요."),
         ("같은 결을 잘라낸 선반", "같은 표식끼리 이은 연결을 끊습니다.", "S가 남은 그룹의 정점 수를 출력하세요."),
         ("표식 K에 닿은 선반의 흔들림", "표식 K인 끝이 하나라도 있는 연결을 끊습니다.", "T가 혼자 남으면 1, 아니면 0을 출력하세요."),
         ("홀짝 접합의 같은 그룹 쌍", "두 표식 합과 무게의 짝홀이 다르면 끊습니다.", "같은 그룹에 속한 서로 다른 정점의 순서 없는 쌍 수를 출력하세요."),
         ("새김 차보다 무거운 결속재", "두 표식 차의 절댓값 이하인 무게의 연결을 끊습니다.", "S와 T가 연결되어 있으면 1, 아니면 0을 출력하세요."),
     )),
    ("ancestors", "매달린 전선 망에서 S를 뿌리로 두고 T부터 부모를 따라 올라갑니다. T 자신은 조상이 아닙니다.",
     "tree dfs", ancestors, "부모 목록과 부모 연결의 무게를 미리 기록합니다.", (
         ("K 단계를 넘겨 찾는 지도핀", "바로 위 부모를 첫 조상으로 세고 K+1번째 조상을 찾습니다.", "선택된 번호를 출력하세요. 없으면 0입니다."),
         ("위쪽에서 가장 가까운 스위치", "표식 K인 조상 중 T에 가장 가까운 곳을 찾습니다.", "찾은 정점 번호를 출력하세요. 없으면 0입니다."),
         ("같은 표식을 가진 상위 배선", "T와 표식이 같은 조상을 셉니다.", "센 조상 수를 출력하세요."),
         ("조상 사다리의 저중량 발판", "조상으로 한 번 오를 때마다 사용한 연결 무게가 K+2 이하인지 확인합니다.", "조건에 맞는 연결 수를 출력하세요."),
         ("다른 표식만 읽는 상향 검사", "T와 표식이 다른 조상만 골라냅니다.", "골라낸 조상 수를 출력하세요."),
     )),
    ("spread", "실험 기둥의 길이를 규칙으로 다시 환산합니다. 두 정점 사이 거리는 단순 경로의 환산 길이 합입니다. 한 정점의 최고 거리는 그 정점에서 다른 정점까지 거리 중 최댓값입니다.",
     "tree dfs", best_spread, "환산 길이로 계산한 가장 긴 경로의 양쪽 끝을 이용합니다.", (
         ("양쪽 눈금이 늘린 기둥 지름", "각 연결의 환산 길이는 무게와 양쪽 표식의 합입니다.", "모든 정점 쌍 사이 거리의 최댓값을 출력하세요."),
         ("동일 눈금 보정 뒤의 중심 반경", "양 끝의 표식이 같으면 무게에 1을 더하고 그 외에는 무게를 그대로 씁니다.", "정점별 최고 거리 중 최솟값을 출력하세요."),
         ("표식 차를 받는 중심 후보 수", "무게에 두 표식 차의 절댓값을 더합니다.", "최소 최고 거리를 만드는 정점 수를 출력하세요."),
         ("두 기준 기둥에서 본 최고 길이", "무게가 K+1보다 크면 환산 길이에 1을 더합니다.", "S의 최고 거리와 T의 최고 거리를 더해 출력하세요."),
         ("밝기가 같은 끝에서 늘어난 지름", "두 표식이 같으면 무게를 두 배로 쓰고 그 외에는 무게를 그대로 씁니다.", "최고 거리가 가장 작은 정점 번호를 출력하세요. 동률이면 가장 작은 번호입니다."),
     )),
    ("confluence", "유리관 망을 S에 매달면 두 정점이 뿌리 쪽으로 올라가는 길은 어느 정점에서 처음 합쳐집니다. 그 정점을 공통 합류점이라 부릅니다.",
     "tree dfs", common, "두 정점의 깊이를 먼저 맞춥니다.", (
         ("K 표식 유리관들의 합류 깊이", "표식 K인 정점 각각과 T의 공통 합류점을 구합니다. 뿌리의 깊이는 0입니다.", "합류점들의 깊이 합을 출력하세요. 같은 합류점도 계산할 때마다 더합니다."),
         ("한 상자에서 합류하는 같은 잉크", "서로 다른 같은 표식 정점의 순서 없는 쌍을 조사합니다.", "공통 합류점이 T인 쌍의 수를 출력하세요."),
         ("한눈에 모이는 각기 다른 관", "T와 표식이 다른 각각의 정점과 T의 공통 합류점을 찾습니다.", "찾은 서로 다른 합류점 수를 출력하세요."),
         ("닿을 만한 반대 표식 유리관", "서로 다른 표식의 정점 쌍 사이 길의 연결 무게 합을 계산합니다.", "무게 합이 K+6 이하인 순서 없는 쌍 수를 출력하세요."),
         ("T가 가장 멀리 올라가는 목", "T 자신을 제외하고 표식 K인 정점과 T의 합류점을 구합니다.", "T에서 합류점까지 건너는 연결 수의 최댓값을 출력하세요. 후보 정점이 없으면 -1입니다."),
     )),
    ("decoder", "S에서 정점 표식 값으로 발신합니다. 수신 관을 지나는 동안 아래 규칙으로 신호를 갱신합니다. 모든 정점은 뿌리 쪽에서 자기 쪽으로 들어오는 신호를 받습니다.",
     "tree dfs simulation", decodable, "뿌리에서 멀어지는 순서로 스택 또는 큐에 상태를 싣습니다.", (
         ("관문 무게를 더하는 잔여 신호", "새 신호는 직전 신호, 연결 무게, 도착 표식 합의 4로 나눈 나머지입니다.", "T의 수신 신호와 수신 신호가 K인 정점 수를 출력하세요."),
         ("입력 신호를 배가하는 유리판", "직전 신호를 두 배 한 뒤 도착 표식과 무게를 더해 4로 나눈 나머지를 씁니다.", "T의 신호와 K 신호를 받은 정점 수를 출력하세요."),
         ("배선 표식의 배타 신호", "직전 신호와 도착 표식+무게를 4로 나눈 나머지에 비트 XOR를 적용합니다.", "T의 신호와 K를 받은 정점 수를 출력하세요."),
         ("빛이 깎인 네 칸 계기", "직전 신호에 도착 표식을 더한 뒤 무게를 뺍니다. 결과가 0보다 작으면 0, 3보다 크면 3입니다.", "T의 신호와 K를 받은 정점 수를 출력하세요."),
         ("값이 같을 때만 넘기는 눈금", "직전과 도착 표식이 같으면 직전 신호에 1, 다르면 무게를 더합니다. 그 값을 4로 나눈 나머지를 씁니다.", "T의 신호와 K를 받은 정점 수를 출력하세요."),
     )),
    ("nonadjacent", "장식의 후보 정점마다 점수가 있습니다. 직접 연결된 두 정점에 동시에 장식을 달 수 없습니다. 정점별 규칙을 지키면서 총 점수를 가장 크게 만듭니다.",
     "tree tree-dp", selected, "각 가지의 꼭대기를 고른 경우와 고르지 않은 경우를 분리합니다.", (
         ("T 고리를 피하는 걸이 배치", "T는 선택할 수 없고 나머지 점수는 표식+1입니다.", "최대 점수 합을 출력하세요."),
         ("금지 인장을 뺀 작은 장식", "표식 K인 정점은 선택할 수 없으며 선택 점수는 표식입니다.", "최대 점수 합을 출력하세요."),
         ("뿌리 고리를 반드시 쓰는 장식", "S를 꼭 골라야 하며 선택 정점당 점수는 1입니다.", "최대 점수 합을 출력하세요."),
         ("기념 고리가 추가한 한 점", "정점의 점수는 표식이고 T만 점수에 1을 더합니다.", "최대 점수 합을 출력하세요."),
         ("같은 기념표의 묶음 점수", "T와 표식이 같은 정점은 점수가 K+1, 나머지는 1입니다.", "최대 점수 합을 출력하세요."),
     )),
    ("shift-root", "공연 무대 후보지마다 모든 정점으로 신호를 보낼 때의 총 손실을 구합니다. 정점별 손실은 경로 길이에 그 정점의 수신량을 곱한 값입니다.",
     "tree tree-dp", rerooted, "뿌리가 연결 하나를 넘어가면 그 아래의 수신량과 나머지 수신량이 반대 방향으로 손실을 바꿉니다.", (
         ("K 표가 있는 좌석의 최소 손실", "표식 K인 좌석만 수신량이 1이며 연결 길이는 무게입니다.", "후보지들 중 최소 총 손실을 출력하세요."),
         ("표식 수신량에서 최대 손실점 수", "수신량은 정점 표식+1, 길이는 무게입니다.", "최대 총 손실이 나오는 후보지 수를 출력하세요."),
         ("두 좌석을 뺀 신호 중심", "S와 T의 수신량은 0이고 나머지는 1입니다. 연결 길이는 무게와 두 표식 차의 절댓값의 합입니다.", "손실을 최소화하는 정점 번호를 출력하세요. 동률이면 가장 작은 번호입니다."),
         ("같은 눈금의 보강 길이 범위", "T와 표식이 같은 정점의 수신량은 2, 나머지는 1입니다. 표식이 같은 양 끝을 잇는 연결은 무게의 두 배를 길이로 쓰며 나머지는 무게입니다.", "후보지 총 손실의 최댓값과 최솟값의 차를 출력하세요."),
     )),
    ("progressive", "방파제의 연결마다 개방 시각을 계산합니다. 시각이 같은 연결은 함께 열립니다. 등록된 첫 개방 시각부터 마지막 개방 시각까지만 점검합니다.",
     "tree disjoint-set offline-queries", opening, "개방 시각이 작은 연결부터 합치면 이미 열린 연결의 상태를 되돌릴 필요가 없습니다.", (
         ("두 발판을 잇는 최초 개방 시각", "개방 시각은 무게와 양 끝 표식 합입니다.", "S와 T가 연결되는 첫 점검 시각을 출력하세요."),
         ("발판 K+2개를 품는 개방", "양 끝 표식이 다르면 무게+1, 같으면 무게가 개방 시각입니다.", "S의 연결 그룹이 min(N,K+2)개 이상이 되는 첫 점검 시각을 출력하세요."),
         ("같은 표식 발판을 모은 접속", "개방 시각은 무게에 표식 차의 절댓값을 더한 값입니다. T와 같은 표식 발판 개수를 F라 합니다.", "S의 연결 그룹에 그 표식이 min(F,K+1)개 이상 들어가는 첫 점검 시각을 출력하세요."),
         ("표식 동률 할증의 개문 순서", "개방 시각은 무게에 K+1을 곱한 값입니다. 같은 표식끼리 연결하면 시각을 1 더 늦춥니다.", "S와 T가 연결되는 첫 점검 시각을 출력하세요."),
     )),
    ("spanning", "금속 발판 후보를 연결하는 양방향 부품의 일부를 골라 모든 정점을 연결하려고 합니다. 순환을 만들지 않으므로 선택하는 부품은 정확히 N-1개입니다.",
     "mst disjoint-set graph sorting", spine, "조사 규칙을 적용한 실제 무게로 연결을 정렬합니다.", (
         ("과중 부품을 뺀 작업장 골격", "무게가 6+K를 넘는 부품을 빼고 실제 무게는 무게와 양 끝 표식의 합입니다.", "전체를 연결하는 최소 실제 무게 합을 출력하세요. 불가능하면 -1입니다."),
         ("금지 표식에 닿지 않는 골격", "표식 K인 정점에 닿는 부품을 뺍니다. 실제 무게는 원래 무게이며 두 표식이 같으면 1을 더합니다.", "최소 실제 무게 합을 출력하세요. 불가능하면 -1입니다."),
         ("홀짝 규격으로 세운 골격", "부품 무게와 K의 짝홀이 같아야 합니다. 두 끝 표식이 같으면 실제 무게에 K를 더합니다.", "최소 실제 무게 합을 출력하세요. 불가능하면 -1입니다."),
         ("다른 표식의 최대 중량 지지대", "서로 다른 표식을 잇는 부품만 사용합니다. 실제 무게는 원래 무게입니다.", "전체를 잇는 실제 무게 합의 최댓값을 출력하세요. 불가능하면 -1입니다."),
     )),
    ("jump-report", "긴 배선 망의 서로 다른 두 정점 쌍을 조사합니다. 순서를 바꾸어 같은 쌍을 반복하지 않으며 선정 규칙을 통과한 쌍의 유일 경로만 읽습니다.",
     "tree binary-lifting", binary_report, "조상 점프와 그동안의 경로 통계를 같은 표에 저장합니다.", (
         ("같은 표식 쌍의 정격 청구서", "같은 표식인 쌍만 조사합니다. 경로 정격은 연결 무게와 양 끝 표식을 더한 값의 경로 최댓값입니다.", "모든 해당 쌍의 정격 합을 출력하세요."),
         ("다른 표식 경로의 경량 연결 수", "표식이 다른 쌍만 조사합니다. 경로에서 무게가 K+2 이하인 연결을 셉니다.", "쌍별 연결 수 중 가장 큰 값을 출력하세요. 해당 쌍이 없으면 -1입니다."),
         ("표식 K를 끼운 정격 준수 쌍", "한 끝 이상의 표식이 K인 쌍만 조사합니다. 연결 정격은 무게이며 같은 표식 간 정격은 무게의 두 배입니다.", "모든 경로 연결 정격이 K+7 이하인 쌍의 수를 출력하세요."),
         ("기준 발판을 제외한 정확한 색 전환", "끝점으로 T를 쓰지 않은 쌍만 조사합니다. 경로에서 통과한 연결 양 끝의 표식이 다를 때마다 전환 하나를 셉니다.", "전환이 정확히 K번인 쌍 수를 출력하세요."),
     )),
    ("branch-packing", "가벼운 등 조각을 정점에 달아 정확히 K+2곳을 고릅니다. 고른 정점끼리의 연결만 남겨도 서로 도달할 수 있어야 하고 규칙에 따라 점수를 더합니다.",
     "tree tree-dp knapsack", connected_selection, "연결된 선택의 가장 위 정점을 기록한 뒤 자식 방향에서 가져올 개수를 나눕니다.", (
         ("기준 걸이를 뺀 연결 장식단", "T는 선택할 수 없습니다. 선택 점수는 정점 표식입니다.", "가능한 점수 합의 최댓값을 출력하세요. 없으면 -1입니다."),
         ("금지 칠을 건너뛰지 않는 장식단", "표식 K인 정점은 선택할 수 없습니다. 선택 점수는 정점 표식입니다.", "가능한 점수 합의 최댓값을 출력하세요. 없으면 -1입니다."),
         ("일정 개수 등 조각의 최대 밝기", "모든 정점을 선택할 수 있습니다. 선택 점수는 표식+1입니다.", "가능한 최대 합을 출력하세요. 없으면 -1입니다."),
         ("뿌리를 끼운 등 조각의 같은 색 합", "S를 반드시 선택합니다. T와 표식이 같은 정점은 1점, 나머지는 0점입니다.", "가능한 점수 합의 최댓값을 출력하세요. 없으면 -1입니다."),
     )),
)


def build():
    pack = BankPack("tree-connectivity")
    stress = {3: 70, 5: 76, 7: 58, 9: 70, 10: 72, 11: 60, 12: 64, 13: 60, 14: 56, 15: 52}
    extra_cases = {
        # Both endpoints and an off-path vertex match K. Only vertex 2 counts.
        "single-trail": {3: [encode((5, 4, 1, 4, 2), [(1, 2, 2), (2, 3, 3), (3, 4, 1), (3, 5, 5)],
                                    [2, 2, 0, 2, 2])]},
        # Equal weights and demands make the path ends and the star leaves tie.
        "shift-root": {1: [
            encode((5, 4, 1, 4, 0), [(v, v + 1, 1) for v in range(1, 5)], [0] * 5),
            encode((6, 5, 4, 6, 0), [(1, v, 1) for v in range(2, 7)], [0] * 6),
        ]},
    }
    for level, (family, rule, tags, solve, hint, variants) in enumerate(SPECS, 1):
        kind = "연결은 트리를 이루며 M=N-1입니다." if level != 13 else "0≤M≤4N이며 그래프가 끊어져 있을 수 있습니다."
        if level != 13:
            make = fixture
        else:
            make = lambda rng, n, sample_kind: fixture(rng, n, sample_kind, general=True)
        explanation = {
            1: "양 끝 차수를 한 번씩 갱신한 뒤 요구 조건을 읽습니다. 모든 연결을 한 번 훑으면 차수가 나옵니다.",
            2: "탐색하며 자식의 깊이를 부모 깊이보다 1 늘리고 부모를 고정합니다. 기록한 배열을 조건에 맞게 집계합니다.",
            3: "뿌리에서 부모를 기록합니다. 각 정점이 내는 초기값을 정하고, 방문 순서의 역순으로 부모에 더하면 모든 아래 가지의 값이 구해집니다.",
            4: "S를 뿌리로 탐색하고 T에서 부모 사슬을 추적합니다. 이동 순서가 필요한 규칙은 사슬을 뒤집어 S부터 적용합니다.",
            5: "조건상 유효한 연결마다 그룹을 합칩니다. 합쳐진 정점의 대표자와 그룹 크기로 필요한 정보를 계산합니다.",
            6: "T부터 부모 배열을 따라가며 규칙을 적용합니다. S까지 올라간 뒤에는 조상이 없습니다.",
            7: "환산 길이를 가진 트리에서 가장 먼 정점을 두 번 찾아 지름의 두 끝을 정합니다. 각 후보의 최고 거리는 두 끝까지의 거리 중 큰 값입니다.",
            8: "부모와 깊이를 기록합니다. 깊이가 큰 쪽부터 올리고, 같아진 뒤에도 같은 정점에 도달할 때까지 두 쪽을 올리면 공통 합류점이 나옵니다.",
            9: "뿌리의 값을 먼저 정합니다. 자식 값은 부모 값과 연결 무게와 자식 표식으로 계산되므로 부모보다 자식을 먼저 읽지 않습니다.",
            10: "선택했으면 자식을 고르지 않은 최댓값을 합칩니다. 선택하지 않았다면 자식마다 두 값 중 큰 것을 고릅니다. 금지 정점은 선택 가능 값을 두지 않습니다.",
            11: "한 뿌리에서 총 손실을 구하고 아래 가지의 수신량을 모읍니다. 자식으로 이동할 때 연결 길이에 총 수신량-2×그 아래 수신량을 곱한 값만큼 손실이 변합니다.",
            12: "시각 오름차순으로 연결을 합칩니다. 그룹 크기와 표식별 집계는 합칠 때 더합니다. 요구 조건을 만족한 첫 시각이 답입니다.",
            13: "서로 다른 그룹을 잇는 연결만 고릅니다. 최소일 때는 무게 오름차순, 최대일 때는 내림차순으로 순회합니다. N-1개를 고르지 못하면 불가능합니다.",
            14: "2의 거듭제곱만큼의 조상과 그 구간 통계를 함께 전처리합니다. 두 정점을 공통 조상 바로 아래까지 올리고 마지막 양쪽 연결을 모으면 경로 통계가 나옵니다.",
            15: "정점을 포함하고 아래 방향에서 정확히 j개 고른 최대 점수를 둡니다. 자식에서 0개를 고르거나 자식을 반드시 포함하는 연결 묶음의 점수를 합칩니다. 가장 위 정점이 자유라면 그 후보를 모두 확인합니다.",
        }[level]
        register(pack, level, "trees-" + family, variants, rule, f"{FMT} 2≤N≤100. {kind}",
                 tags, hint, explanation, solve, lambda raw, i, solve=solve: solve(raw, i, True), make,
                 hard=stress.get(level, 0), extra_tests=extra_cases.get(family))
    return pack.problems
