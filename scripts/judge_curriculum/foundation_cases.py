"""Deterministic boundary and randomized inputs for the foundation expansion."""
from random import Random


def row(values):
    return " ".join(map(str, values))


def array(values, *header):
    return row(header or [len(values)]) + "\n" + row(values)


BOUNDARIES = {
    "add": ["0 0", "-1000000000 -1000000000", "1000000000 1000000000", "-8 8"],
    "product": ["0 1000 -1000", "-1000 -1000 -1000", "1000 1000 1000", "-1 -1 1"],
    "division": ["0 1", "1000000000 1", "999999999 1000000000", "1000000000 1000000000"],
    "clock": ["0", "59", "60", "3599", "3600", "1000000000"],
    "ceiling": ["0 1", "1 1000000000", "1000000000 1", "1000000000 999999999"],
    "compare": ["0 0", "-1000000000 1000000000", "1000000000 -1000000000", "-1 -1"],
    "median": ["-1000000000 0 1000000000", "8 8 -7", "-4 -4 -4", "9 -2 -2"],
    "inside": ["0 0 0", "-1 0 0", "-1000000000 -1000000000 1000000000", "1000000000 -1000000000 1000000000"],
    "sum-range": ["0 0", "-10000 10000", "10000 10000", "-10000 -10000"],
    "digit-sum": ["0", "10", "1000000000000000000", "999999999999999999"],
    "table": ["0", "1", "-1000", "1000"],
    "array-sum": ["1\n-1000000000", "2\n1000000000 1000000000", array([1000000000] * 1000), array([-7, 0, 7])],
    "first-min": ["1\n0", "5\n3 1 1 2 1", "4\n4 3 2 1", array([0] * 1000)],
    "rotate": ["1 1000000000\n5", "4 0\n1 2 3 4", "4 4\n1 2 3 4", "4 5\n1 2 3 4"],
    "transpose": ["1 1\n-7", "1 4\n1 2 3 4", "4 1\n1\n2\n3\n4", "2 2\n0 0\n0 0"],
    "grid-walk": ["1 1 1 1\n.\nUDLR", "2 2 1 1\n.#\n##\nRRDDLLUU", "1 4 1 2\n....\nRRRLLL", "3 1 2 1\n.\n.\n.\nUUDDDUU"],
    "distinct": ["1\n0", "5\n7 7 7 7 7", "4\n-1 0 1 2", array(range(1000))],
    "first-unique": ["a", "aaaa", "abacb", "a" * 999 + "z"],
    "word-winner": ["1\nz", "4\nz\na\nz\na", "3\naa\na\naaa", "5\nz\nz\nz\na\na"],
    "anagram-groups": ["1\na", "4\nab\nba\naabb\nbbaa", "3\na\naa\naaa", "3\na\na\na"],
    "undo": ["1\n0", "5\n0 0 3 0 0", "4\n1 2 3 4", "4\n8 0 9 0"],
    "queue": ["1\nPOP", "3\nPOP\nPUSH 0\nPOP", "4\nPUSH 1\nPUSH 2\nPOP\nPOP", "4\nPUSH -1\nPOP\nPOP\nPOP"],
    "brackets": ["(", ")", "[]", "([)]", "(" * 500 + ")" * 500],
    "next-greater": ["1\n0", "4\n3 3 3 3", "4\n4 3 2 1", "5\n1 2 1 3 2"],
    "sort": ["1\n-1000000000", "4\n3 3 3 3", "4\n4 3 2 1", array(range(999, -1, -1))],
    "rank": ["1\n7", "4\n9 9 2 2", "4\n1 2 3 4", "5\n-7 -7 -7 -7 -7"],
    "membership": ["1 2\n0\n0 1", "3 3\n4 4 4\n3 4 5", "3 2\n-5 0 9\n-6 10", "2 1\n-1000000000 1000000000\n1000000000"],
    "range-count": ["1 2\n0\n0 0\n1 1", "3 2\n2 2 2\n2 2\n-1 1", "2 1\n-1000000000 1000000000\n-1000000000 1000000000", "3 1\n1 2 3\n8 9"],
    "range-sum": ["1 1\n-4\n1 1", "3 2\n-3 0 3\n1 3\n2 2", "2 1\n1000000000 1000000000\n1 2", "4 2\n1 2 3 4\n1 1\n4 4"],
    "window-max": ["1 1\n-9", "3 3\n-3 -2 -1", "4 1\n-8 -2 -7 -2", "5 2\n1 -9 5 5 -2"],
    "budget-window": ["1 0\n1", "4 0\n0 0 0 0", "4 2\n3 3 3 3", "5 3\n1 0 1 0 1"],
    "rectangle-sum": ["1 1 1\n-4\n1 1 1 1", "1 3 2\n-1 0 1\n1 1 1 3\n1 2 1 2", "2 1 1\n4\n-4\n1 1 2 1", "2 2 2\n1 2\n3 4\n2 2 2 2\n1 1 2 2"],
    "coins": ["0", "1", "49", "10000"],
    "meetings": ["1\n0 1", "3\n0 1\n1 2\n2 3", "3\n0 4\n1 3\n2 4", "3\n0 2\n0 2\n0 2"],
    "stream-top": ["1 1\n-5", "4 4\n-3 -2 -1 0", "4 1\n3 3 2 8", "4 2\n-9 -2 -4 -1"],
    "merge": ["1\n0", "4\n0 0 0 0", "2\n7 9", "5\n1 1 1 1 10"],
    "degrees": ["1 0", "4 0", "3 3\n1 2\n1 3\n2 3", "4 3\n1 2\n1 3\n1 4"],
    "reachable": ["1 0 1", "4 0 2", "4 2 1\n1 2\n3 4", "3 3 2\n1 2\n2 3\n1 3"],
    "components": ["1 1\n0", "1 1\n1", "2 2\n10\n01", "2 3\n111\n111"],
    "topological": ["1 0", "4 0", "2 2\n1 2\n2 1", "4 3\n4 2\n4 3\n2 1"],
    "hops": ["1 0 1", "4 0 3", "4 2 1\n1 2\n2 3", "3 3 2\n1 2\n1 3\n2 3"],
    "weighted": ["1 0 1 1", "2 0 1 2", "3 3 1 3\n1 3 7\n1 2 1\n2 3 2", "3 3 1 3\n1 2 0\n2 1 0\n2 3 0"],
    "zero-one": ["1 0 1 1", "2 0 1 2", "3 3 1 3\n1 3 1\n1 2 0\n2 3 0", "3 2 3 1\n1 2 0\n2 3 1"],
    "via": ["1 0 1 1 1", "3 1 1 2 3\n1 3 1", "3 3 1 2 1\n1 2 3\n2 1 4\n2 3 1", "3 2 1 1 3\n1 2 0\n2 3 0"],
    "stairs": ["0", "1", "2", "40"],
    "coin-dp": ["1 0\n7", "1 8\n3", "2 6\n1 3", "3 6\n1 3 4"],
    "nonadjacent": ["1\n-8", "4\n-1 -2 -3 -4", "5\n5 1 1 5 1", "4\n0 0 0 0"],
    "lis": ["1\n0", "4\n2 2 2 2", "4\n4 3 2 1", "5\n1 3 2 4 5"],
    "depths": ["1\n0", "4\n0 1 1 1", "5\n0 1 2 3 4", "5\n0 1 1 2 2"],
    "subtree": ["1\n0\n-9", "3\n0 1 1\n0 -2 2", "4\n0 1 2 3\n1 2 3 4", "4\n0 1 1 1\n-1 -2 -3 -4"],
    "connectivity": ["1 1\n2 1 1", "2 3\n2 1 2\n1 1 2\n2 1 2", "3 4\n1 1 2\n1 2 1\n2 1 3\n2 2 2", "4 4\n1 1 2\n1 3 4\n1 2 3\n2 1 4"],
    "tree-distance": ["1 1\n0\n1 1", "4 2\n0 1 1 1\n2 3\n1 4", "4 2\n0 1 2 3\n1 4\n2 2", "5 2\n0 1 1 2 2\n4 5\n3 5"],
    "assign-sum": ["1 3\n1\n2 1 1\n1 1 -4\n2 1 1", "2 3\n1 2\n1 1 1\n1 1 1\n2 1 2", "2 2\n1000000000 1000000000\n2 1 2\n2 2 2", "3 3\n0 0 0\n1 3 7\n2 1 2\n2 3 3"],
    "range-add": ["1 3\n5\n2 1\n1 1 1 -5\n2 1", "3 3\n0 0 0\n1 1 3 2\n2 1\n2 3", "3 4\n1 2 3\n1 2 2 -7\n2 1\n2 2\n2 3", "2 3\n4 4\n1 1 2 0\n1 1 2 -1\n2 2"],
    "range-min": ["1 1\n-4\n1 1", "4 2\n2 2 2 2\n1 4\n2 2", "4 2\n-5 0 1 -7\n1 3\n2 4", "2 1\n1000000000 -1000000000\n1 2"],
    "kth-on": ["1 3\n0\n2 1\n1 1\n2 1", "3 3\n1 1 1\n2 3\n1 2\n2 3", "3 2\n0 0 0\n2 1\n2 3", "2 4\n1 0\n1 1\n1 1\n2 1\n2 2"],
    "pair-sum": ["1 2\n1", "4 0\n0 0 0 0", "4 3\n1 2 1 2", "3 -3\n-1 -2 3"],
    "subset-sum": ["1 0\n1", "4 0\n0 0 0 0", "3 0\n-1 0 1", "3 99\n1 2 3"],
    "permutations": ["1 1", "3 1", "3 3", "7 4"],
    "queens": [str(n) for n in range(1, 11)],
}


def random_case(kind, rng):
    def values(n, lo=-20, hi=20):
        return [rng.randint(lo, hi) for _ in range(n)]

    def intervals(n, limit):
        return [sorted([rng.randint(1, limit), rng.randint(1, limit)]) for _ in range(n)]

    n = rng.randint(1, 14)
    if kind in {"add", "compare"}:
        return row(values(2, -10**9, 10**9))
    if kind in {"product", "median"}:
        return row(values(3, -1000, 1000))
    if kind in {"division", "ceiling"}:
        return row([rng.randint(0, 10**9), rng.randint(1, 10**9)])
    if kind == "clock":
        return str(rng.randint(0, 10**9))
    if kind == "inside":
        left, right = sorted(values(2))
        return row([rng.choice([left, right, rng.randint(-30, 30)]), left, right])
    if kind == "sum-range":
        return row(sorted(values(2, -10000, 10000)))
    if kind == "digit-sum":
        return str(rng.randint(0, 10**18))
    if kind == "table":
        return str(rng.randint(-1000, 1000))
    if kind in {"array-sum", "first-min", "distinct", "sort", "rank", "nonadjacent", "lis"}:
        return array(values(n))
    if kind in {"undo", "next-greater", "merge"}:
        return array(values(min(n, 7) if kind == "merge" else n, 0, 20))
    if kind in {"rotate", "window-max", "stream-top", "budget-window", "pair-sum", "subset-sum"}:
        k = rng.randint(0, 10**9) if kind == "rotate" else rng.randint(1, n)
        if kind == "budget-window":
            k = rng.randint(0, 30)
        if kind in {"pair-sum", "subset-sum"}:
            k = rng.randint(-30, 30)
        return array(values(n, 0 if kind == "budget-window" else -20, 20), n, k)
    if kind in {"transpose", "rectangle-sum", "components", "grid-walk"}:
        n, m = rng.randint(1, 6), rng.randint(1, 6)
        if kind == "components":
            return row([n, m]) + "\n" + "\n".join("".join(rng.choice("01") for _ in range(m)) for _ in range(n))
        if kind == "grid-walk":
            r, c = rng.randrange(n), rng.randrange(m)
            board = [[rng.choice("...#") for _ in range(m)] for _ in range(n)]
            board[r][c] = "."
            commands = "".join(rng.choice("UDLR") for _ in range(rng.randint(1, 50)))
            return row([n, m, r + 1, c + 1]) + "\n" + "\n".join(map("".join, board)) + "\n" + commands
        board = [values(m) for _ in range(n)]
        q = rng.randint(1, 12)
        header = [n, m, q] if kind == "rectangle-sum" else [n, m]
        result = row(header) + "\n" + "\n".join(map(row, board))
        if kind == "rectangle-sum":
            for _ in range(q):
                x1, x2 = intervals(1, n)[0]
                y1, y2 = intervals(1, m)[0]
                result += "\n" + row([x1, y1, x2, y2])
        return result
    if kind == "first-unique":
        return "".join(rng.choice("abcde") for _ in range(rng.randint(1, 40)))
    if kind in {"word-winner", "anagram-groups"}:
        words = ["".join(rng.choice("abc") for _ in range(rng.randint(1, 5))) for _ in range(n)]
        return str(n) + "\n" + "\n".join(words)
    if kind == "queue":
        operations = ["POP" if rng.randrange(2) else "PUSH " + str(rng.randint(-20, 20)) for _ in range(n)]
        operations.append("POP")
        return str(len(operations)) + "\n" + "\n".join(operations)
    if kind == "brackets":
        if rng.randrange(2):
            result = "()"
            for _ in range(rng.randint(0, 7)):
                result = rng.choice(["[" + result + "]", "(" + result + ")", result + "[]", "()" + result])
            return result
        return "".join(rng.choice("()[]") for _ in range(rng.randint(1, 30)))
    if kind in {"membership", "range-count", "range-sum", "range-min"}:
        q = rng.randint(1, 20)
        result = array(values(n), n, q)
        if kind == "membership":
            return result + "\n" + row(values(q))
        queries = [sorted(values(2)) for _ in range(q)] if kind == "range-count" else intervals(q, n)
        return result + "\n" + "\n".join(map(row, queries))
    if kind == "coins":
        return str(rng.randint(0, 10000))
    if kind == "meetings":
        meetings = []
        for _ in range(rng.randint(1, 10)):
            start = rng.randint(0, 20)
            meetings.append([start, start + rng.randint(1, 10)])
        return str(len(meetings)) + "\n" + "\n".join(map(row, meetings))
    if kind in {"degrees", "reachable", "topological", "hops", "weighted", "zero-one", "via"}:
        n = rng.randint(1, 6 if kind == "topological" else 12)
        directed = kind in {"topological", "weighted", "zero-one", "via"}
        edges = [[a, b] for a in range(1, n + 1) for b in range(1 if directed else a + 1, n + 1) if a != b and rng.random() < .22]
        if kind in {"weighted", "zero-one", "via"}:
            for edge in edges:
                edge.append(rng.randint(0, 1 if kind == "zero-one" else 20))
        extra = []
        if kind in {"reachable", "hops"}:
            extra = [rng.randint(1, n)]
        elif kind in {"weighted", "zero-one", "via"}:
            extra = [rng.randint(1, n) for _ in range(3 if kind == "via" else 2)]
        return row([n, len(edges), *extra]) + ("\n" + "\n".join(map(row, edges)) if edges else "")
    if kind == "stairs":
        return str(rng.randint(0, 40))
    if kind == "coin-dp":
        coins = sorted(rng.sample(range(1, 31), rng.randint(1, 8)))
        return array(coins, len(coins), rng.randint(0, 100))
    if kind in {"depths", "subtree", "tree-distance"}:
        parents = [0] + [rng.randint(1, i - 1) for i in range(2, n + 1)]
        q = rng.randint(1, 20)
        result = array(parents, n, q) if kind == "tree-distance" else array(parents)
        if kind == "subtree":
            result += "\n" + row(values(n))
        if kind == "tree-distance":
            result += "\n" + "\n".join(row([rng.randint(1, n), rng.randint(1, n)]) for _ in range(q))
        return result
    if kind == "connectivity":
        q = rng.randint(1, 30)
        operations = [[rng.randint(1, 2), rng.randint(1, n), rng.randint(1, n)] for _ in range(q)]
        operations[-1][0] = 2
        return row([n, q]) + "\n" + "\n".join(map(row, operations))
    if kind in {"assign-sum", "range-add", "kth-on"}:
        q = rng.randint(1, 30)
        initial = values(n, 0, 1) if kind == "kth-on" else values(n)
        operations = []
        for i in range(q):
            op = 2 if i == q - 1 else rng.randint(1, 2)
            left, right = intervals(1, n)[0]
            if kind == "kth-on":
                operations.append([op, rng.randint(1, n)])
            elif kind == "assign-sum":
                operations.append([op, left, rng.randint(-20, 20)] if op == 1 else [op, left, right])
            else:
                operations.append([op, left, right, rng.randint(-20, 20)] if op == 1 else [op, left])
        return array(initial, n, q) + "\n" + "\n".join(map(row, operations))
    if kind == "permutations":
        n = rng.randint(1, 7)
        return row([n, rng.randint(1, min(n, 4))])
    if kind == "queens":
        return str(rng.randint(1, 10))
    raise KeyError(kind)


def private_inputs(kind, sample):
    seen = {sample.strip()}
    inputs = []
    def add(value):
        value = value.strip()
        if value not in seen:
            seen.add(value)
            inputs.append(value)
    for value in BOUNDARIES[kind]:
        add(value)
    rng = Random("coala-foundations-20261201:" + kind)
    target = 9 if kind == "queens" else 16
    for _ in range(2000):
        if len(inputs) >= target:
            break
        add(random_case(kind, rng))
    assert 4 <= len(inputs) <= 20, (kind, len(inputs))
    return inputs
