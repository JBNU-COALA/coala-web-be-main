"""Deterministic graph fixtures and shared authoring helpers."""

from collections import deque
from random import Random
from zlib import crc32

from .authoring import line


def tokens(text):
    return iter(map(int, text.split()))


def encode(header, edges, *rows):
    return "\n".join(map(line, [header, *rows, *edges]))


def sample_cases(first, make, seed, hard=0):
    """Use empty/sparse, cyclic, dense, and optionally performance-sized inputs."""
    rng = Random(seed)
    seen = {first.strip()}
    cases = []
    for i, n in enumerate((2, 5, 8, 10, hard) if hard else (2, 5, 8, 10)):
        while True:
            case = make(rng, n, i)
            if case.strip() not in seen:
                seen.add(case.strip())
                cases.append(case)
                break
    return cases


def edges(rng, n, kind, *, undirected=False, max_degree=4):
    """Emit unique links without loops. Forests and DAGs are made by the callers."""
    if kind == 0:
        return []
    if kind == 1:
        return [(i, i + 1) for i in range(1, n)]
    result = set()
    upper = min(n * max_degree, n * (n - 1) // (2 if undirected else 1))
    while len(result) < upper:
        a, b = rng.sample(range(1, n + 1), 2)
        result.add(tuple(sorted((a, b))) if undirected else (a, b))
    return sorted(result)


def bfs(g, sources):
    distance = {v: 0 for v in sources}
    queue = deque(sources)
    while queue:
        u = queue.popleft()
        for v in g[u]:
            if v not in distance:
                distance[v] = distance[u] + 1
                queue.append(v)
    return distance


def layers(n, neighbors, sources):
    """Independent breadth result by bulk propagation of exact frontiers."""
    front = set(sources)
    seen = {v: 0 for v in front}
    for depth in range(1, n):
        front = {b for a in front for b in neighbors(a)} - seen.keys()
        if not front:
            break
        seen.update((v, depth) for v in front)
    return seen


def render(value):
    return line(value) if isinstance(value, (tuple, list)) else value


def register(pack, level, family, variants, rule, input_format, tags, hint, explanation, solve, oracle, make,
             *, hard=0, extra_tests=None):
    """Attach variants whose implemented selection or state transitions differ."""
    for index, (title, requirement, output) in enumerate(variants):
        key = crc32(f"{family}/{level}/{index}".encode("ascii"))
        examples = [make(Random(key + attempt), 4, kind) for attempt, kind in enumerate((2, 2, 1, 1, 2))]
        example = next((candidate for candidate in examples if
                        str(render(solve(candidate, index))) not in ("0", "-1", "-1 -1", "NONE", "UNBOUNDED")),
                       examples[0])
        tests = sample_cases(example, make, key * 97, hard)
        if extra_tests:
            tests.extend(extra_tests.get(index, ()))
        pack.add(
            level, f"bank-{family}-{index + 1}", title, tags,
            requirement, f"{rule}\n\n{requirement}", input_format, output,
            hint, explanation, lambda raw, i=index: render(solve(raw, i)), example, None, tests,
            oracle=lambda raw, i=index: render(oracle(raw, i)),
        )
