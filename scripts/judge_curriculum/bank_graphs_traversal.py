"""Original traversal exercises, from local incidence to a joint state space."""

from collections import Counter, deque
from heapq import heappop, heappush

from .authoring import BankPack
from .bank_graphs_cases import bfs, edges, encode, layers, register, tokens


FORMAT = (
    "첫 줄에 정점 수 N, 통로 수 M, 출발점 S, 기준점 T, 기준값 K가 주어집니다. "
    "다음 줄의 N개 정수는 번호순 정점 표식입니다. 다음 M줄은 서로 다른 두 정점 u, v와 통로 신호 c입니다. "
    "정점 번호는 1부터 N까지이며, 같은 순서쌍의 통로는 한 번만 나옵니다. "
    "S와 T는 다릅니다. 정점 표식과 c와 K는 0 이상 3 이하입니다."
)


def network(rng, n, kind, *, undirected=False, dag=False):
    links = edges(rng, n, kind, undirected=undirected or dag)
    if dag:
        permutation = list(range(1, n + 1))
        rng.shuffle(permutation)
        links = [(permutation[a - 1], permutation[b - 1]) for a, b in links]
    source, target = (1, n) if kind < 2 else rng.sample(range(1, n + 1), 2)
    return encode(
        (n, len(links), source, target, rng.randrange(4)),
        [(a, b, rng.randrange(4)) for a, b in links],
        [rng.randrange(4) for _ in range(n)],
    )


def read(raw):
    stream = tokens(raw)
    n, m, s, t, k = (next(stream) for _ in range(5))
    marks = [0] + [next(stream) for _ in range(n)]
    links = list(zip(stream, stream, stream))
    assert len(links) == m
    return n, s, t, k, marks, links


def adjacency(n, links, directed=True):
    g = [[] for _ in range(n + 1)]
    for u, v in links:
        g[u].append(v)
        if not directed:
            g[v].append(u)
    return g


def local(raw, i, oracle=False):
    n, s, t, k, a, links = read(raw)
    g = adjacency(n, [(u, v) for u, v, _ in links])
    if oracle:
        adjacency_set = {(u, v) for u, v, _ in links}
        outgoing = {v for v in range(1, n + 1) if (s, v) in adjacency_set}
        incoming = {v for v in range(1, n + 1) if (v, s) in adjacency_set}
        two = {v for x, v in adjacency_set if x in outgoing}
    else:
        outgoing = set(g[s])
        incoming = {u for u, _, _ in links if s in g[u]}
        two = {v for x in outgoing for v in g[x]}
    if i == 0:
        return len(outgoing & incoming)
    if i == 1:
        return sum(a[v] == k for v in outgoing - incoming)
    if i == 2:
        return len(two - outgoing - {s})
    if i == 3:
        return len(outgoing & set(g[t]))
    return len({v for v in incoming if t in g[v]})


def turn_allowed(i, u, v, c, a, k):
    if i == 0:
        return a[v] != k
    if i == 1:
        return a[u] <= a[v]
    if i == 2:
        return c == a[u]
    if i == 3:
        return c != a[v]
    return (a[u] + c) % 4 == a[v]


def filtered(raw, i, oracle=False):
    n, s, _, k, a, links = read(raw)
    if oracle:
        reached = layers(n, lambda x: (
            v for u, v, c in links if u == x and turn_allowed(i, u, v, c, a, k)
        ), [s])
    else:
        g = adjacency(n, [(u, v) for u, v, c in links if turn_allowed(i, u, v, c, a, k)])
        reached = bfs(g, [s])
    return len(reached) - 1


def islands(raw, i, oracle=False):
    n, s, t, k, a, links = read(raw)
    chosen = [(u, v) for u, v, c in links if (
        c <= k if i == 0 else
        a[u] == a[v] if i == 1 else
        a[u] != a[v] if i == 2 else
        (a[u] + a[v] + c) % 2 == 0 if i == 3 else
        c not in (a[u], a[v])
    )]
    if oracle:
        labels = list(range(n + 1))
        for u, v in chosen:
            old, new = labels[u], labels[v]
            labels = [new if g == old else g for g in labels]
        groups = [{v for v in range(1, n + 1) if labels[v] == code} for code in set(labels[1:])]
    else:
        g = adjacency(n, chosen, directed=False)
        unseen = set(range(1, n + 1))
        groups = []
        while unseen:
            group = set(bfs(g, [min(unseen)]))
            unseen -= group
            groups.append(group)
    if i == 0:
        return max(map(len, groups))
    if i == 1:
        return sum(len(group) == 1 for group in groups)
    if i == 2:
        return sum(len(group) * (len(group) - 1) // 2 for group in groups)
    if i == 3:
        return len(next(group for group in groups if s in group))
    return int(any(s in group and t in group for group in groups))


def distance_report(raw, i, oracle=False):
    n, s, t, k, a, links = read(raw)
    selected = [(u, v) for u, v, c in links if (
        c != k if i == 0 else
        c == k or a[u] == a[v] if i == 1 else
        v != t if i == 2 else
        a[u] <= a[v] if i == 3 else c <= max(a[u], a[v])
    )]
    g = adjacency(n, selected)
    ds = layers(n, g.__getitem__, [s]) if oracle else bfs(g, [s])
    if i == 0:
        return sum(d == k for d in ds.values())
    if i == 1:
        return ds.get(t, -1)
    if i == 2:
        return max(ds.values())
    if i == 3:
        return sum(ds.get(v, n) <= k + 1 for v in range(1, n + 1) if a[v] == a[t])
    return sum(1 if v not in ds else ds[v] for v in range(1, n + 1))


def competition(raw, i, oracle=False):
    n, s, t, k, a, links = read(raw)
    left = [s]
    right = [t]
    if i == 0:
        left.extend(v for v in range(1, n + 1) if a[v] == k)
    elif i == 1:
        right.extend(v for v in range(1, n + 1) if a[v] == k)
    elif i == 2:
        left.extend(v for v in range(1, n + 1) if a[v] < k)
        right.extend(v for v in range(1, n + 1) if a[v] > k)
    elif i == 3:
        links = [edge for edge in links if edge[2] != k]
    else:
        links = [edge for edge in links if a[edge[0]] != a[edge[1]]]
    g = adjacency(n, [(u, v) for u, v, _ in links], directed=False)
    if oracle:
        def many(starts):
            reports = [layers(n, g.__getitem__, [x]) for x in starts]
            return [min(report.get(v, n) for report in reports) for v in range(1, n + 1)]
        dp, dq = many(left), many(right)
    else:
        dp_map, dq_map = bfs(g, left), bfs(g, right)
        dp = [dp_map.get(v, n) for v in range(1, n + 1)]
        dq = [dq_map.get(v, n) for v in range(1, n + 1)]
    if i == 0:
        return sum(x < y for x, y in zip(dp, dq))
    if i == 1:
        return sum(x == y < n for x, y in zip(dp, dq))
    if i == 2:
        return sum(x < n and y < n for x, y in zip(dp, dq))
    if i == 3:
        return sum(min(x, y) == n for x, y in zip(dp, dq))
    return max((abs(x - y) for x, y in zip(dp, dq) if x < n and y < n), default=-1)


def returnable(raw, i, oracle=False):
    n, s, t, k, a, links = read(raw)
    enabled = [(u, v) for u, v, c in links if (
        c >= k if i == 0 else
        a[u] != k if i == 1 else
        a[v] != k if i == 2 else
        c == a[v] if i == 3 else c + a[u] <= 3
    )]
    forward = adjacency(n, enabled)
    backward = adjacency(n, [(v, u) for u, v in enabled])
    if oracle:
        reach = set(layers(n, forward.__getitem__, [s]))
        back = {u for u in range(1, n + 1) if t in layers(n, forward.__getitem__, [u])}
    else:
        reach = set(bfs(forward, [s]))
        back = set(bfs(backward, [t]))
    if i == 0:
        return len(reach & back)
    if i == 1:
        return len(reach - back)
    if i == 2:
        return len(back - reach)
    if i == 3:
        return len(reach ^ back)
    return sum(a[v] for v in reach & back)


def corridor(raw, i, oracle=False):
    n, s, t, k, a, links = read(raw)
    if oracle and n > 12:
        return None
    chosen = [(u, v) for u, v, c in links if (
        c != k if i == 0 else c >= k if i == 1 else a[u] == a[v] or c == k if i == 2
        else a[v] != k if i == 3 else a[u] != k
    )]
    g = adjacency(n, chosen)
    if oracle:
        ds = layers(n, g.__getitem__, [s])
        if t not in ds:
            return -1
        complete = []
        stack = [(s,)]
        while stack:
            path = stack.pop()
            if path[-1] == t:
                complete.append(path)
            elif len(path) <= ds[t]:
                stack.extend(
                    path + (v,) for v in g[path[-1]] if ds.get(v) == len(path)
                )
        if i == 0:
            return len({v for p in complete for v in p})
        if i == 1:
            return len(set.intersection(*(set(p) for p in complete)))
        if i == 2:
            return len({edge for p in complete for edge in zip(p, p[1:])})
        if i == 3:
            return len(complete) % 1000000007
        return max(sum(a[v] for v in p) for p in complete)
    ds = bfs(g, [s])
    if t not in ds:
        return -1
    dt = bfs(adjacency(n, [(v, u) for u, v in chosen]), [t])
    active = {v for v in ds if v in dt and ds[v] + dt[v] == ds[t]}
    if i == 0:
        return len(active)
    if i == 1:
        count = {}
        for v in active:
            count[ds[v]] = count.get(ds[v], 0) + 1
        return sum(num == 1 for num in count.values())
    if i == 2:
        return sum(u in active and v in active and ds[v] == ds[u] + 1 for u, v in chosen)
    report = {s: 1 if i == 3 else a[s]}
    for u in sorted(active, key=ds.get):
        for v in g[u]:
            if v not in active or ds[v] != ds[u] + 1:
                continue
            if i == 3:
                report[v] = (report.get(v, 0) + report[u]) % 1000000007
            else:
                report[v] = max(report.get(v, 0), report[u] + a[v])
    return report[t]


def route_order(raw, i, oracle=False):
    n, s, t, k, a, links = read(raw)
    if oracle and n > 12:
        return None
    allowed = [(u, v, c) for u, v, c in links if (
        c != k if i == 0 else a[u] != a[v] if i == 1 else c == a[v] if i == 2
        else c + a[u] >= k if i == 3 else c + a[v] <= k + 3
    )]
    g = [[] for _ in range(n + 1)]
    for u, v, c in allowed:
        rank = (v,) if i == 0 else (-v,) if i == 1 else (a[v], v) if i == 2 else (c, v) if i == 3 else (-c, a[v], v)
        g[u].append((rank, v))
    if oracle:
        paths = [((), (s,))]
        for _ in range(n):
            arrived = [p for p in paths if p[1][-1] == t]
            if arrived:
                return list(min(arrived)[1])
            paths = [
                (rank + (next_rank,), seq + (v,)) for rank, seq in paths
                for next_rank, v in g[seq[-1]] if v not in seq
            ]
            if not paths:
                break
        return [-1]
    reverse = adjacency(n, [(v, u) for u, v, _ in allowed])
    ds = bfs(reverse, [t])
    if s not in ds:
        return [-1]
    path = [s]
    while path[-1] != t:
        u = path[-1]
        path.append(min((rank, v) for rank, v in g[u] if ds.get(v) == ds[u] - 1)[1])
    return path


def condensed(raw, i, oracle=False):
    n, s, t, k, a, links = read(raw)
    approved = [(u, v) for u, v, c in links if (
        c <= k if i == 0 else c != k if i == 1 else a[u] == a[v] or c == k if i == 2
        else c != a[v] if i == 3 else c == a[u] or a[v] == k
    )]
    g = adjacency(n, approved)
    ids = [0] * (n + 1)
    if oracle:
        report = {v: layers(n, g.__getitem__, [v]) for v in range(1, n + 1)}
        for u in range(1, n + 1):
            ids[u] = min(v for v in report[u] if u in report[v])
    else:
        reverse = adjacency(n, [(v, u) for u, v in approved])
        visited, done = set(), []
        for v in range(1, n + 1):
            if v in visited:
                continue
            visited.add(v)
            stack = [(v, iter(g[v]))]
            while stack:
                u, neighbors = stack[-1]
                other = next(neighbors, 0)
                if not other:
                    done.append(u)
                    stack.pop()
                elif other not in visited:
                    visited.add(other)
                    stack.append((other, iter(g[other])))
        for v in reversed(done):
            if ids[v]:
                continue
            ids[v] = v
            stack = [v]
            while stack:
                for u in reverse[stack.pop()]:
                    if not ids[u]:
                        ids[u] = v
                        stack.append(u)
    sizes = Counter(ids[1:])
    arcs = {(ids[u], ids[v]) for u, v in approved if ids[u] != ids[v]}
    if i == 0:
        return len(sizes)
    if i == 1:
        return max(sizes.values())
    if i == 2:
        return len(sizes.keys() - {v for _, v in arcs})
    if i == 3:
        return len(sizes.keys() - {u for u, _ in arcs})
    return int(ids[s] == ids[t])


def ordering(raw, i, oracle=False):
    n, _, _, k, a, links = read(raw)
    selected = [(u, v) for u, v, c in links if (
        c != k if i == 0 else c >= k if i == 1 else a[u] != a[v] if i == 2 else
        c + a[v] >= k if i == 3 else c % 2 == a[u] % 2
    )]
    def rank(v):
        return (v,) if i == 0 else (a[v], v) if i == 1 else (-a[v], v) if i == 2 else (
            (-v,) if i == 3 else (abs(a[v] - k), -v)
        )
    if oracle:
        pending = set(range(1, n + 1))
        result = []
        while pending:
            blocked = {v for u, v in selected if u in pending}
            options = pending - blocked
            if not options:
                return [-1]
            choice = min(options, key=rank)
            pending.remove(choice)
            result.append(choice)
        return result
    g = adjacency(n, selected)
    need = [0] * (n + 1)
    for _, v in selected:
        need[v] += 1
    queue = []
    for v in range(1, n + 1):
        if not need[v]:
            heappush(queue, (rank(v), v))
    result = []
    while queue:
        _, u = heappop(queue)
        result.append(u)
        for v in g[u]:
            need[v] -= 1
            if not need[v]:
                heappush(queue, (rank(v), v))
    return result if len(result) == n else [-1]


def state_report(raw, level, i, oracle=False):
    n, s, t, k, a, links = read(raw)
    arc = [[] for _ in range(n + 1)]
    for u, v, c in links:
        arc[u].append((v, c))
    initial = (s, t, 0) if level == 15 else (s, 0, 0)

    def step(state):
        u, x, y = state
        if level == 15:
            for v, c in arc[u]:
                for w, d in arc[x]:
                    if v != w and (v, w) != (x, u) and (
                        c == d if i == 0 else c != d if i == 1 else
                        a[v] == a[w] if i == 2 else (c + d) % 4 == k
                    ):
                        yield v, w, 0
            return
        for v, c in arc[u]:
            if level == 11:
                if (
                    c != (x + k) % 4 if i == 0 else
                    a[v] != x if i == 1 else
                    c == x or a[v] == k if i == 2 else
                    (a[u] + c) % 4 != x
                ):
                    yield v, (x + 1) % 4, 0
            elif level == 12:
                if (
                    y == 0 or c != x if i == 0 else
                    y == 0 or c > x if i == 1 else
                    y == 0 or (c + x) % 2 == k % 2 if i == 2 else
                    y == 0 or c == (x + 1) % 4
                ):
                    yield v, c, 1
            elif level == 13:
                flag = (c == k if i == 0 else a[v] == k if i == 1 else c == a[v] if i == 2 else c != a[u])
                used = x + flag
                if used <= 3 and (i != 3 or not (flag and y)):
                    yield v, used, int(flag)
            else:
                mask = x | 1 << ((c if i < 2 else a[v]) % 2)
                if (
                    i == 0 or i == 2 or i == 1 and (u == s and x == 0 or c % 2 != y)
                    or i == 3 and (u == s and x == 0 or a[v] % 2 != y)
                ):
                    yield v, mask, (c if i < 2 else a[v]) % 2

    def arrived(state):
        u, x, _ = state
        if level == 15:
            return (u, x) == (t, s)
        return u == t and (x == k if level == 13 else x == 3 if level == 14 else True)

    if oracle:
        front, seen, took = {initial}, {initial}, 0
        while front:
            if any(arrived(state) for state in front):
                return took
            front = {target for source in front for target in step(source)} - seen
            seen |= front
            took += 1
        return -1
    queue = deque([(initial, 0)])
    seen = {initial}
    while queue:
        state, took = queue.popleft()
        if arrived(state):
            return took
        for target in step(state):
            if target not in seen:
                seen.add(target)
                queue.append((target, took + 1))
    return -1


SPECS = (
    ("incidence", "관측 탑의 계기판에는 여러 단말 사이의 방향 통로가 기록됩니다. 통로의 시작과 끝은 서로 바뀌지 않습니다.",
     "frequency graph hash-set", "출발점에서 나가는 통로와 들어오는 통로를 다른 집합으로 정리합니다.", "인접 집합을 만든 뒤 규칙에 맞는 정점만 셉니다. 중복 경로로 한 정점이 두 번 도달해도 정점은 한 번만 셉니다.", local, (
         ("두 번 울리는 종탑", "S로부터 통로가 나가고 그 정점에서도 S로 통로가 돌아오는 경우만 남깁니다.", "남긴 정점 수를 출력하세요."),
         ("고요한 발신판", "S에서 나가는 통로만 있고 상대가 S로 곧장 답하지 않는 정점 중 표식 K인 것만 표시합니다.", "표시 수를 출력하세요."),
         ("중계가 필요한 호출", "S에서 통로를 정확히 두 번 거쳐 도착하지만 S에서 직접 닿지 않는 정점만 기록합니다. S 자신은 제외합니다.", "기록한 서로 다른 정점 수를 출력하세요."),
         ("같은 곳을 듣는 안테나", "S와 T가 바로 통로를 내보내는 정점 목록에서 두 목록에 모두 있는 정점만 표시합니다.", "표시 수를 출력하세요."),
         ("분기판의 양쪽 이름", "v에서 S와 T 양쪽으로 직행하는 통로가 모두 있으면 v를 분기판 후보에 넣습니다.", "후보 정점 수를 출력하세요."),
     )),
    ("signal", "접으면 형태가 바뀌는 진열 지도에는 단방향 이동선만 남습니다. 인쇄된 정점 표식과 통로 신호는 이동해도 변하지 않습니다.",
     "bfs graph", "출발 전에 이동 허용 조건을 통로마다 붙입니다.", "허용된 통로만 인접 목록에 넣고 S에서 탐색합니다. 비어 있는 인접 목록도 정상입니다. S는 한 번도 움직이지 않아도 방문한 것으로 저장한 다음 마지막에 제외합니다.", filtered, (
         ("닫힌 전시장 우편함", "도착 정점의 표식이 K이면 그 통로를 쓸 수 없습니다.", "S에서 도달하는 다른 정점 수를 출력하세요."),
         ("농도층이 오르는 복도", "출발 정점 표식 이하로 내려가지 않는 통로만 통과합니다. 같은 표식으로 갈 수 있습니다.", "출발점을 뺀 도달 정점 수를 출력하세요."),
         ("접점 신호 맞추기", "통로 신호가 출발 정점 표식과 같을 때만 사용할 수 있습니다.", "S를 제외한 사용 가능 정점 수를 출력하세요."),
         ("수신판의 금지 눈금", "통로 신호가 도착 정점 표식과 같으면 도착 정점이 신호를 받지 않습니다.", "신호가 S에서 도달할 수 있는 다른 정점 수를 출력하세요."),
         ("회전 숫자 표지판", "출발 정점 표식과 통로 신호의 합을 4로 나눈 나머지가 도착 정점 표식과 일치해야 합니다.", "S 자신을 빼고 도달할 수 있는 정점 수를 출력하세요."),
     )),
    ("island", "제본 작업대의 구멍을 양방향 실로 연결합니다. 검사에서 거절한 실은 연결 전체에서 제거합니다.",
     "bfs graph", "검사를 통과한 실의 양쪽에서 이동 가능해야 합니다.", "양방향 인접 목록을 만든 뒤 방문하지 않은 정점에서 탐색해 연결 요소를 하나씩 분리합니다. 요소별 크기나 포함 정점을 결과 규칙에 적용합니다.", islands, (
         ("압력 한도 안의 제본 묶음", "신호가 K 이하인 실만 사용합니다.", "가장 큰 연결 요소의 정점 수를 출력하세요."),
         ("같은 잉크를 쓰는 구멍", "양 끝의 표식이 같은 실만 보존합니다.", "자기 정점 하나로만 된 연결 요소의 수를 출력하세요."),
         ("엇갈린 잉크의 교대 묶음", "서로 다른 표식 사이의 실만 묶습니다.", "서로 도달 가능한 서로 다른 정점의 순서 없는 쌍 수를 출력하세요."),
         ("짝수 판의 봉합 범위", "두 끝의 표식과 실 신호를 더해 짝수인 경우만 연결합니다.", "S를 포함하는 연결 요소의 크기를 출력하세요."),
         ("겹친 염료를 자르는 실", "실 신호가 양 끝 중 하나의 표식과 같으면 제거합니다.", "S에서 T로 갈 수 있으면 1, 없으면 0을 출력하세요."),
     )),
    ("distance", "분실 표본을 찾는 수색대는 열린 방향 통로를 한 번 지나가는 데 한 차례를 씁니다.",
     "bfs queue graph", "먼저 방문한 거리를 큐에 넣으면 그 정점의 최단 이동 횟수가 고정됩니다.", "판정에 맞는 통로를 남긴 뒤 S에서 너비 우선 탐색을 합니다. 미방문 정점과 이동 횟수가 0인 시작점은 구분해서 계산합니다.", distance_report, (
         ("한 차례씩 번지는 교대 기록", "통로 신호 K를 가진 통로를 닫습니다. 남은 통로에서 시작점까지의 거리는 0입니다.", "최단 횟수가 정확히 K인 정점 수를 출력하세요."),
         ("표본 도착점까지의 확인 도장", "신호 K인 통로나 두 표식이 같은 정점을 잇는 통로를 엽니다.", "S에서 T까지 최소 이동 횟수를 출력하세요. 불가능하면 -1입니다."),
         ("폐쇄 창고를 피해 끝까지", "T에는 절대로 들어갈 수 없습니다. T로 들어가는 통로를 전부 닫습니다.", "도달하는 정점의 최단 횟수 중 최댓값을 출력하세요."),
         ("복구반의 색상 점검 목록", "출발 표식보다 도착 표식이 작아지는 통로는 쓰지 않습니다. T와 같은 표식을 가진 정점만 목록에 넣을 수 있습니다.", "최단 횟수가 K+1 이내이고 목록에 들어갈 정점 수를 출력하세요."),
         ("빈칸을 한 줄로 세는 보고서", "양 끝 중 큰 표식 이하의 신호를 가진 통로만 남깁니다. 방문 가능 정점의 비용은 거리, 방문 불가 정점의 비용은 1입니다.", "모든 정점 비용의 합을 출력하세요."),
     )),
    ("dispatch", "두 색 종이를 양방향 자료함에 각자 전달합니다. 한 번의 이동은 한 차례이며 초기에 놓인 종이는 같은 시각에 출발합니다.",
     "bfs queue graph", "각 색의 최초 공급점을 해당 색 큐의 거리 0으로 모두 넣습니다.", "두 색의 최단 전달 시각을 따로 계산하고 미도달을 가장 늦은 값으로 취급합니다. 동시 도달을 셀 때 미도달끼리 같은 경우는 제외합니다.", competition, (
         ("먼저 닿은 청색 안내", "청색은 S와 표식 K인 모든 함에서, 적색은 T에서 시작합니다.", "청색이 먼저 닿는 함 수를 출력하세요."),
         ("두 색 종이가 만난 칸", "청색은 S, 적색은 T와 표식 K인 모든 함에서 시작합니다.", "두 색이 같은 시각에 실제로 도달하는 함 수를 출력하세요."),
         ("경계 표식의 중복 배달", "청색은 S 및 표식이 K보다 작은 함에, 적색은 T 및 K보다 큰 함에 미리 놓습니다.", "두 색 모두 결국 도착하는 함 수를 출력하세요."),
         ("잠긴 채로 남은 투입구", "청색은 S, 적색은 T에서 시작합니다. 신호 K인 통로는 양쪽에서 쓸 수 없습니다.", "어느 색도 도달하지 않는 함 수를 출력하세요."),
         ("표식이 다른 쪽의 시차", "청색은 S, 적색은 T에서 시작합니다. 표식이 같은 함끼리 연결하는 통로는 닫습니다.", "두 색이 모두 닿는 함에서 최초 시각 차의 최댓값을 출력하세요. 그런 함이 없으면 -1입니다."),
     )),
    ("direction", "극지 관측망은 출발용 방향 통로를 사용합니다. S에서 들어갈 수 있는 곳과 T를 찾아갈 수 있는 곳을 별도로 확인합니다.",
     "bfs graph", "T를 찾아갈 수 있는 곳은 통로를 뒤집어 T에서 탐색하면 구할 수 있습니다.", "허용된 통로로 S에서 탐색한 집합과 반대 방향에서 T로부터 탐색한 집합을 구합니다. 시작점 자신도 방문에 포함하고 결과 규칙에 맞게 집합을 비교합니다.", returnable, (
         ("두 관측소의 통과 후보", "신호가 K 이상인 통로만 승인합니다.", "S에서 닿으며 T에도 갈 수 있는 정점 수를 출력하세요."),
         ("발신 뒤 빠져나오지 못한 곳", "표식 K인 곳에서 나가는 통로를 전부 차단합니다.", "S에서 갈 수 있지만 T로는 못 가는 정점 수를 출력하세요."),
         ("회수는 되지만 방문하지 못한 곳", "표식 K인 곳으로 들어가는 통로를 전부 차단합니다.", "T로 갈 수 있지만 S에서는 못 가는 정점 수를 출력하세요."),
         ("한 조사 목록에만 오른 정점", "신호와 도착 정점 표식이 같은 통로만 엽니다.", "S에서 방문 가능과 T로 이동 가능 중 정확히 하나에 해당하는 정점 수를 출력하세요."),
         ("두 조사에 함께 오른 곳의 표식", "통로 신호와 출발 정점 표식의 합이 3 이하일 때만 진입합니다.", "S에서 닿고 T로도 갈 수 있는 정점의 표식 합을 출력하세요."),
     )),
    ("minimum-corridor", "지원단은 사용 조건을 통과한 단방향 통로만 지나고 S에서 T까지 이동 횟수를 최소화합니다.",
     "bfs dynamic-programming graph", "최소 경로에 올라갈 정점은 양 끝에서 그 정점까지의 거리를 더해 확인합니다.", "정방향과 역방향 탐색으로 최단 경로에 쓰이는 정점을 남깁니다. 허용된 정점과 거리 층을 확인해 통계나 점화식을 계산합니다.", corridor, (
         ("최선 경로가 지나는 침상", "신호 K인 통로는 사용할 수 없습니다.", "최단 경로 중 하나 이상이 지나는 서로 다른 정점 수를 출력하세요. 길이 없으면 -1입니다."),
         ("빼면 최선이 깨지는 위치", "신호 K 이상만 사용할 수 있습니다.", "모든 최단 경로가 반드시 지나는 정점 수를 출력하세요. 길이 없으면 -1입니다."),
         ("최소 이동용 연결선 보관", "두 정점 표식이 같거나 신호가 K이면 통과할 수 있습니다.", "최단 경로에 쓸 수 있는 서로 다른 방향 통로 수를 출력하세요. 길이 없으면 -1입니다."),
         ("기록마다 다른 최소 여정", "도착 표식이 K인 통로는 쓰지 않습니다.", "정점 순서가 다른 최단 경로 수를 1,000,000,007로 나눈 나머지를 출력하세요. 길이 없으면 -1입니다."),
         ("최선 경로의 표식 최대량", "출발 표식이 K인 통로는 쓰지 않습니다. 표식 합에 S와 T의 표식도 넣습니다.", "최단 경로의 정점 표식 합 중 최대를 출력하세요. 길이 없으면 -1입니다."),
     )),
    ("route-rank", "도면을 옮기는 작업자는 S에서 T까지 방향 통로로 이동합니다. 최소 횟수 경로가 여러 개이면 각 이동의 비교 키를 순서대로 비교해 가장 작은 경로를 고릅니다.",
     "bfs sorting graph", "도착점까지 남은 최단 거리가 한 번에 하나씩 감소하는 후속 통로만 후보입니다.", "역방향 탐색으로 T까지 남은 거리를 기록합니다. 현재 정점에서 최소 횟수를 유지하는 통로만 추린 뒤 비교 키가 가장 작은 것을 고르면 전체 경로의 앞부분부터 확정됩니다.", route_order, (
         ("접힌 도면의 작은 번호 우선", "신호 K 통로를 닫습니다. 비교 키는 도착 정점 번호입니다.", "S와 T를 포함한 선택 정점 번호를 한 줄에 출력하세요. 불가능하면 -1입니다."),
         ("큰 번호를 선호하는 연필선", "표식이 같은 정점끼리 연결하는 통로를 닫습니다. 비교 키는 도착 정점 번호에 -1을 곱한 값입니다.", "선택한 정점 순서를 출력하세요. 길이 없으면 -1입니다."),
         ("신호를 확인하는 검수자", "도착 표식과 신호가 같은 통로만 사용합니다. 비교 키는 도착 정점 표식, 정점 번호의 순서쌍입니다.", "선택 정점을 이동 순서대로 출력하세요. 갈 수 없으면 -1입니다."),
         ("낮은 신호에 먼저 남긴 선", "신호와 출발 표식의 합이 K 미만이면 금지합니다. 비교 키는 신호와 도착 정점 번호입니다.", "선택된 정점 순서를 출력하세요. 불가능하면 -1입니다."),
         ("신호 다음에 읽는 도착 표식", "신호와 도착 표식의 합이 K+3 이하인 통로만 사용합니다. 비교 키는 음의 신호, 도착 표식, 도착 번호 순입니다.", "선택 경로의 모든 정점 번호를 출력하세요. 없으면 -1입니다."),
     )),
    ("mutual", "팽팽한 도르래 연결은 신호 방향을 바꾸지 못합니다. 두 정점 모두 서로에게 갈 수 있다면 같은 묶음으로 보며 정점 자신은 홀로 묶음이 될 수 있습니다.",
     "scc dfs graph", "먼저 방향 그래프에서 끝나는 순서를 기록한 뒤 반대로 탐색합니다.", "허용 간선만 사용해 강한 연결 요소를 구합니다. 요소 안의 통로는 축약 그래프에 넣지 않습니다. 요소 크기와 축약 간선의 시작·끝을 확인해 필요한 값을 얻습니다.", condensed, (
         ("회전 신호의 주고받기 묶음", "신호가 K를 넘는 연결을 제거합니다.", "서로 도달하는 정점 묶음의 개수를 출력하세요."),
         ("닫혀 돌아오는 가장 큰 연결판", "신호가 K와 같은 연결을 제거합니다.", "가장 큰 강한 연결 요소의 정점 수를 출력하세요."),
         ("다른 묶음의 입력이 없는 도르래", "두 끝의 표식이 같거나 신호가 K인 연결만 둡니다.", "다른 묶음에서 들어오는 연결이 없는 묶음 수를 출력하세요."),
         ("출력이 묶음을 못 벗어나는 방", "신호가 도착 정점 표식과 같은 연결을 제거합니다.", "다른 묶음으로 나가는 연결이 없는 묶음 수를 출력하세요."),
         ("서로에게 되감기는 두 손잡이", "연결 신호가 출발 정점 표식과 같거나 도착 정점 표식이 K이면 둡니다.", "S와 T가 서로에게 도달하면 1, 아니면 0을 출력하세요."),
     )),
    ("schedule", "공방 예약표에서 u→v 통로는 u 작업이 v보다 먼저 끝나야 한다는 뜻입니다. 검사 조건으로 간선을 거른 뒤 지금 가능한 작업을 규칙순으로 택합니다.",
     "topological-sort heap graph", "남은 선행 작업 수가 0인 작업만 대기열에 넣습니다.", "진입 차수를 유지하고 각 규칙의 우선순위를 힙에 반영합니다. 모든 정점을 꺼내기 전에 가능한 작업이 없으면 의존 관계에 순환이 있는 것입니다.", ordering, (
         ("동판 번호가 정하는 인쇄 순번", "신호 K인 통로는 무시합니다. 가능한 작업 중 정점 번호가 가장 작은 것을 고릅니다.", "순번대로 N개 번호를 출력하세요. 불가능하면 -1입니다."),
         ("염료 군별 작업 시작 순서", "신호가 K 이상인 통로만 남깁니다. 가능한 작업의 표식이 작은 것부터, 같은 표식이면 번호가 작은 것부터 택합니다.", "정한 작업 순서를 출력하세요. 불가능하면 -1입니다."),
         ("빛이 밝은 타일부터 배치", "표식이 같은 정점 간 통로는 무시합니다. 가능한 작업 중 표식이 큰 것, 같으면 번호가 작은 것을 택합니다.", "정점 번호를 작업 순서대로 출력하세요. 불가능하면 -1입니다."),
         ("큰 번호가 먼저 쓰는 건조대", "신호와 도착 표식의 합이 K 이상인 통로만 규칙으로 삼습니다. 선택 가능 작업 중 번호가 큰 것을 고릅니다.", "모든 작업의 순서를 출력하세요. 불가능하면 -1입니다."),
         ("기준 표식에서 가까운 판화 순서", "신호와 선행 작업 표식의 짝홀이 같은 통로만 남깁니다. 가능 작업의 표식과 K의 차가 절댓값 기준으로 작을수록 먼저 하고, 같으면 큰 번호를 먼저 합니다.", "정점 번호를 작업 순서대로 출력하세요. 불가능하면 -1입니다."),
     )),
)


STATE_SPECS = (
    ("phase", "네 상태가 순환하는 이동판은 S에서 상태 0으로 시작합니다. 이동할 때마다 상태에 1을 더하고 4로 나눈 나머지로 바꿉니다. 조건을 확인할 때는 이동 이전 상태를 사용하며 대기는 없습니다.", (
        ("정비판의 막힌 신호 위상", "통로 신호가 현재 상태에 K를 더하고 4로 나눈 나머지와 같으면 통과하지 못합니다."),
        ("표식과 맞물리지 않는 순환판", "도착 정점의 표식이 현재 상태와 같으면 통과하지 못합니다."),
        ("두 가지 통과 허가가 있는 점검로", "통로 신호가 현재 상태와 같거나 도착 정점 표식이 K이면 통과합니다."),
        ("발신 표식까지 고려하는 순환판", "출발 표식과 통로 신호의 합을 4로 나눈 나머지가 현재 상태와 같으면 금지합니다."),
    )),
    ("memory", "온실의 추적기는 바로 전에 사용한 통로 신호를 기억합니다. 첫 이동은 자유롭고 각 이동 직후 기억을 그 통로의 신호로 바꿉니다.", (
        ("반복음을 끊는 왕복 통로", "이후에는 직전과 같은 신호를 연속 사용할 수 없습니다."),
        ("높아지는 음을 남기는 통로", "이후에는 직전 신호보다 큰 신호만 사용할 수 있습니다."),
        ("짝홀 반응을 기록하는 통로", "이후에는 직전 신호와 새 신호의 합을 2로 나눈 나머지가 K를 2로 나눈 나머지와 같아야 합니다."),
        ("되감아 잇는 네 칸 음계", "이후에는 직전 신호에 1을 더하고 4로 나눈 나머지와 새 신호가 같아야 합니다."),
    )),
    ("counter", "계류지 실험은 표시가 켜진 이동을 셉니다. 같은 정점을 재방문할 수 있습니다. T에 도착하면서 누적 표시가 정확히 K개여야 성공이며 최대 3개까지만 허용합니다.", (
        ("문턱 신호의 정확한 횟수", "통로 신호가 K이면 그 이동의 표시를 켭니다."),
        ("표식에 반응하는 입구 장치", "도착 정점의 표식이 K이면 그 이동의 표시를 켭니다."),
        ("접점이 맞는 횟수 기록", "통로 신호와 도착 정점 표식이 같을 때 표시를 켭니다."),
        ("연속 경보가 금지된 계류지", "출발 정점 표식과 통로 신호가 다르면 표시를 켭니다. 표시가 켜진 이동을 연달아 할 수 없습니다."),
    )),
    ("two-stamps", "점검표에는 짝수 도장과 홀수 도장이 필요합니다. 도장을 이미 받았어도 다시 찍어도 됩니다. S에서 도장 없이 출발하며 T에 둘 다 들고 도착해야 합니다.", (
        ("방향 통로의 짝홀 견본", "이동에 사용한 통로 신호의 짝홀 도장을 받습니다."),
        ("번갈아 얻는 통로 도장", "통로 신호의 짝홀 도장을 받습니다. 첫 이동 이후에는 방금 받은 도장과 같은 짝홀의 통로를 연속 사용할 수 없습니다."),
        ("정점에서 찍는 홀수와 짝수", "통로 이용 후 도착한 정점의 표식으로 짝홀 도장을 받습니다. S에서 처음 출발할 때는 받지 않습니다."),
        ("같은 색을 연속 금지한 도장집", "각 도착점의 표식으로 짝홀 도장을 받습니다. 첫 이동 이후 직전 도장과 같은 짝홀 표식으로 이동할 수 없습니다."),
    )),
    ("paired-motion", "두 작업자가 S와 T에서 동시에 출발해 자리를 바꿉니다. 한 차례에 둘 다 하나의 방향 통로를 반드시 지납니다. 같은 정점에 동시에 도착하거나 서로의 직전 위치를 한 차례에 맞바꿀 수 없습니다.", (
        ("동일한 음에 맞춰 걷는 두 사람", "두 통로의 신호가 같을 때만 함께 이동할 수 있습니다."),
        ("다른 음을 택하는 두 작업자", "두 통로의 신호가 서로 달라야 같이 움직입니다."),
        ("같은 표식에 도착하는 안내인", "서로 다른 두 도착 정점의 표식이 같아야 합니다."),
        ("두 신호로 맞춘 교대 눈금", "두 통로 신호의 합을 4로 나눈 나머지가 K여야 합니다."),
    )),
)


def build():
    pack = BankPack("graph-traversal")
    stress = {4: 48, 5: 48, 6: 42, 7: 51, 8: 44, 9: 56, 10: 64}
    # Closing the only link to vertices 4, 5, and 6 leaves all three unserved.
    dispatch_cases = {3: [encode((6, 4, 1, 3, 2), [(1, 2, 0), (2, 4, 2), (4, 5, 1), (5, 6, 3)],
                                 [1, 2, 3, 0, 1, 2])]}
    for level, (family, rule, tags, hint, explanation, solve, variants) in enumerate(SPECS, 1):
        limit = 100 if level in stress else 20
        fixture = (
            (lambda rng, n, kind: network(rng, min(n, limit), kind, undirected=True))
            if level in (3, 5) else
            (lambda rng, n, kind: network(rng, min(n, limit), kind, dag=kind in (1, 4)))
            if level == 10 else
            (lambda rng, n, kind: network(rng, min(n, limit), kind))
        )
        instruction = "통로는 양방향이며 u<v로 입력됩니다." if level in (3, 5) else "통로는 u에서 v로 향합니다."
        register(pack, level, "walk-" + family, variants, rule,
                 f"{FORMAT} 2≤N≤{limit}, 0≤M≤4N. {instruction}",
                 tags, hint, explanation, solve, lambda raw, i, solve=solve: solve(raw, i, True), fixture,
                 hard=stress.get(level, 0), extra_tests=dispatch_cases if family == "dispatch" else None)
    for level, (family, rule, alternatives) in enumerate(STATE_SPECS, 11):
        variants = tuple((title, condition, "목표를 이루는 최소 이동 차례를 출력하세요. 불가능하면 -1입니다.")
                         for title, condition in alternatives)
        goal = "임무는 두 작업자가 각각 상대의 시작 위치에 도달하는 것입니다." if level == 15 else "임무는 조건을 지키며 T에 도착하는 것입니다."
        register(pack, level, "walk-" + family, variants, f"{rule} {goal}",
                 f"{FORMAT} 2≤N≤100, 0≤M≤4N. 통로는 u에서 v로 향합니다.",
                 "bfs state-space-search queue graph",
                 "같은 정점이라도 이전 이동 기록이 다르면 앞으로 선택할 수 있는 통로가 다릅니다.",
                 "현재 위치와 다음 이동에 필요한 기록을 한 상태로 방문 처리합니다. 주어진 이동 조건에 맞는 상태만 큐에 넣습니다. 모든 이동이 한 차례이므로 처음 성공 상태가 꺼내질 때의 거리가 답입니다.",
                 lambda raw, i, level=level: state_report(raw, level, i),
                 lambda raw, i, level=level: state_report(raw, level, i, True),
                 network, hard=30)
    return pack.problems
