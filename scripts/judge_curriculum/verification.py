"""Local differential checks for the more stateful reference solvers."""

from itertools import combinations, permutations, product
from random import Random

from . import backtracking as bt
from . import dynamic_programming as dp
from . import graph_traversal as graph
from . import greedy_heap as gh
from . import hash_string as hs
from . import prefix_window as pw
from . import range_queries as rq
from . import shortest_path as sp
from . import simulation as sim
from . import sort_search as ss
from . import stack_queue as sq
from . import tree_connectivity as tree
from .authoring import array, line, rows


def simulate(rng):
    n = rng.randint(1, 12)
    events = [(rng.randint(0, 5), rng.randint(1, 2), rng.randint(1, 4)) for _ in range(n)]
    events.sort(key=lambda event: event[0])
    body = [(t, op, key, rng.randint(1, 5) if op == 1 else 0) for t, op, key in events]
    stored = {}
    collected = peak = 0
    for t, op, key, ttl in body:
        stored = {key: expiry for key, expiry in stored.items() if t < expiry}
        if op == 1:
            stored[key] = t + ttl
        elif key in stored:
            collected += 1
            del stored[key]
        peak = max(peak, len(stored))
    assert sim.parcels(rows(body)) == (collected, peak)
    n = rng.randint(1, 6)
    phases = [(rng.randint(1, 4), rng.randint(0, 3)) for _ in range(n)]
    if not any(count for _, count in phases):
        phases[-1] = (phases[-1][0], 1)
    goals = [rng.randint(1, 35) for _ in range(5)]
    expected = []
    for goal in goals:
        time = 0
        while goal > 0:
            for span, output in phases:
                time += span
                goal -= output
                if goal <= 0:
                    break
        expected.append(time)
    assert sim.shuttle(rows([*phases, goals], n, len(goals))) == expected


def strings(rng):
    text = "".join(rng.choices("abc", k=rng.randint(1, 30)))
    words = ["".join(rng.choices("abc", k=rng.randint(1, 5))) for _ in range(10)]
    hits = [sum(text[:i+1].endswith(word) for word in words) for i in range(len(text))]
    assert hs.masks(rows([*words, text], len(words))) == (sum(x > 0 for x in hits), sum(hits))
    key = "".join(rng.choices("ab", k=rng.randint(1, 4)))
    matches = [i for i in range(len(text)) if text.startswith(key, i)]
    maximum = rng.randint(0, len(text))
    expected = sum(j-i <= maximum for i,j in combinations(matches,2))
    assert hs.watermark(f"{text}\n{key}\n{maximum}") == expected


def stack_and_queue(rng):
    left = 1
    body = []
    values = []
    expected = []
    for i in range(1, 14):
        left = rng.randint(left, i)
        value = rng.randint(0, 5)
        values.append(value)
        body.append((left, value))
        window = values[left-1:]
        lowest = min(window)
        expected.append(f"{lowest} {window.count(lowest)}")
    assert sq.remount(rows(body)) == "\n".join(expected)
    data = rng.choices(range(5), k=20)
    expected = 0
    for i, value in enumerate(data):
        smaller = [j for j in range(i) if data[j] < value]
        larger = [j for j in range(i) if data[j] > value]
        if smaller and larger:
            expected += i - max(smaller[-1], larger[-1])
    assert sq.stencils(array(data)) == expected


def order(rng):
    capacity = rng.randint(1, 12)
    a = rng.choices(range(1, capacity+1), k=rng.randint(1, 5))
    b = rng.choices(range(1, capacity+1), k=rng.randint(1, 5))
    matches = max(sum(a[i]+b[j] <= capacity for i,j in zip(idxs,js))
                  for idxs in combinations(range(len(a)),min(len(a),len(b)))
                  for js in permutations(range(len(b)),len(idxs)))
    assert ss.elevator(rows([a,b],len(a),len(b),capacity)) == len(a)+len(b)-matches
    nums = rng.choices(range(-5, 6), k=18)
    raw = array(nums, len(nums), rng.randint(0, 6))
    assert line(ss.ballots(raw)) == ss.ballots_oracle(raw)


def windows(rng):
    n = rng.randint(1, 25)
    costs = rng.choices(range(4), k=n)
    subjects = rng.choices(range(5), k=n)
    k,lo,hi = rng.randint(1,n), rng.randint(0,8), rng.randint(8,16)
    expected = sum(len(set(subjects[i:j]))==k and lo<=sum(costs[i:j])<=hi
                   for i in range(n) for j in range(i+1,n+1))
    assert pw.nested(rows([subjects,costs],n,k,lo,hi)) == expected
    data = rng.choices(range(-10,11), k=n)
    raw = array(data,n,rng.randint(1,16))
    assert line(pw.min_time(raw)) == pw.time_oracle(raw)


def greedy(rng):
    n,k = rng.randint(1,8),rng.randint(1,3)
    segments = [(rng.randrange(5),0,i) for i in range(1,n+1)]
    segments = [(a,rng.randint(a+1,8),i) for a,_,i in segments]
    expected = max(len(group) for length in range(n+1) for group in combinations(segments,length)
                   if all(sum(a<=t<b for a,b,_ in group)<=k for t in range(9)))
    assert gh.stage(rows(segments,n,k)) == expected
    energy,reserve = rng.randint(0,12),rng.randint(0,6)
    legs = [(rng.randint(0,8),rng.randint(0,8)) for _ in range(n)]
    expected = n+1
    for choices in product((False,True), repeat=n):
        remaining = energy
        feasible = True
        for use,(cost,amount) in zip(choices,legs):
            remaining -= cost
            if remaining<0:
                feasible=False
                break
            if use:
                remaining+=amount
        if feasible and remaining>=reserve:
            expected = min(expected,sum(choices))
    assert gh.winch(rows(legs,n,energy,reserve)) == (expected if expected<=n else -1)


def make_graph(rng, weights=False):
    n = rng.randint(1, 8)
    pairs = [(a,b) for a in range(1,n+1) for b in range(1,n+1) if rng.randrange(3)==0]
    return n, [(*edge,rng.randint(0,8)) for edge in pairs] if weights else pairs


def graphs(rng):
    n,edges = make_graph(rng)
    reach = [{i} for i in range(n+1)]
    for a,b in edges:
        reach[a].add(b)
    for _ in range(n):
        for u in range(1,n+1):
            reach[u] |= set().union(*(reach[x] for x in reach[u]))
    comps = {frozenset(u for u in reach[v] if v in reach[u]) for v in range(1,n+1)}
    entries = sum(not any(a not in g and b in g for a,b in edges) for g in comps)
    assert graph.schools(rows(edges,n,len(edges))) == (entries,max(map(len,comps)))


def shortest(rng):
    n,edges = make_graph(rng, weights=True)
    qs = [(a,b) for a in range(1,n+1) for b in range(1,n+1)]
    expected = []
    for a,b in qs:
        for limit in sorted({0,*(w for _,_,w in edges)}):
            seen = {a}
            for _ in range(n):
                seen.update(v for u,v,w in edges if u in seen and w<=limit)
            if b in seen:
                expected.append(limit)
                break
        else:
            expected.append(-1)
    assert sp.lab(rows([*edges,*qs],n,len(edges),len(qs))) == expected


def dynamic(rng):
    data = rng.choices(range(-7,9),k=rng.randint(1,7))
    cost = rng.randint(0,7)
    expected = []
    for directions in product((0,1), repeat=len(data)):
        copies = data[:]
        gain = 0
        last = directions[0]
        for t,side in enumerate(directions,1):
            gain += t*copies.pop(-1 if side else 0) - (cost if side!=last else 0)
            last = side
        expected.append(gain)
    assert dp.crane(array(data,len(data),cost)) == max(expected)
    n = rng.randint(1,6)
    cells = [(rng.randint(-4,6),rng.randint(-4,6)) for _ in range(n)]
    edges = [(rng.randrange(i)+1,i+1) for i in range(1,n)]
    expected = max(sum(cells[i][c-1] for i,c in enumerate(config) if c)
                   for config in product(range(3),repeat=n)
                   if all(not config[a-1] or config[a-1]!=config[b-1] for a,b in edges))
    assert dp.lawn(rows([*zip(*cells),*edges],n,n-1)) == expected


def trees(rng):
    n = rng.randint(1, 7)
    rules = [(rng.randint(1,n),rng.randint(1,n),rng.randrange(2)) for _ in range(10)]
    possible = list(product((0,1),repeat=n))
    expected = 0
    for i,(a,b,bit) in enumerate(rules,1):
        possible = [v for v in possible if v[a-1]^v[b-1]==bit]
        if not possible:
            expected=i
            break
    assert tree.polarity(rows(rules,n,len(rules))) == expected


def range_structures(rng):
    n = rng.randint(1,20)
    bands = [(l,rng.randint(l,n)) for l in rng.choices(range(1,n+1),k=12)]
    ops = [(rng.randint(1,2),a,b) for a,b in bands]+[(2,1,n)]
    raw = rows(ops,n,len(ops))
    assert rq.lamps(raw) == rq.lamp_oracle(raw)
    changes = [(a,b,rng.randint(0,10),rng.randint(0,10)) for a,b in bands]
    raw = rows(changes,n,len(changes))
    assert line(rq.shift_section(raw)) == rq.section_oracle(raw)


def backtracking(rng):
    n = rng.randint(1,9)
    k = rng.randint(0,n)
    data = rng.choices(range(6),k=n)
    target = rng.randint(0,15)
    expected = sum(sum(data[i] for i in ids)==target and
                   all(a+1<b for a,b in zip(ids,ids[1:]))
                   for ids in combinations(range(n),k))
    assert bt.instruments(array(data,n,target,k)) == expected
    data = rng.choices(range(1,5),k=rng.randint(1,7))
    limit = rng.randint(max(data),8)
    expected = 0
    for arrangement in set(permutations(data)):
        if any(a==b for a,b in zip(arrangement,arrangement[1:])):
            continue
        running = 0
        for x in arrangement:
            running+=x
            if running>limit:
                break
            if running==limit:
                running=0
        else:
            expected+=running==0
    assert bt.chambers(array(data,len(data),limit)) == expected


def verify_randomized():
    rng = Random(614029)
    checks = (simulate, strings, stack_and_queue, order, windows, greedy, graphs,
              shortest, dynamic, trees, range_structures, backtracking)
    for check in checks:
        for _ in range(50):
            check(rng)
    return len(checks)*50
