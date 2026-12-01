"""Input contract checks, kept separate from both answer implementations."""
import re


def validate(kind, text):
    lines = text.strip().splitlines()
    words = text.split()
    def integers(items):
        assert all(re.fullmatch(r"-?\d+", item) for item in items), (kind, "integer syntax")
        return list(map(int, items))
    def bounded(values, low, high):
        assert all(low <= value <= high for value in values), (kind, "value bounds")
    def numeric_lines():
        return [integers(line.split()) for line in lines]
    def sized_array(max_n=1000, low=-10**9, high=10**9, header_size=1):
        rows = numeric_lines()
        assert len(rows) >= 2 and len(rows[0]) == header_size, (kind, "array header")
        n = rows[0][0]
        assert 1 <= n <= max_n and len(rows[1]) == n, (kind, "array length")
        bounded(rows[1], low, high)
        return rows, n
    def graph(header_size, directed=False, weight=None):
        rows = numeric_lines()
        assert len(rows[0]) == header_size
        n, m, *extra = rows[0]
        assert 1 <= n <= (8 if kind == "topological" else 30)
        assert 0 <= m <= n * (n - 1) // (1 if directed else 2)
        assert len(rows) == m + 1
        bounded(extra, 1, n)
        seen = set()
        for edge in rows[1:]:
            assert len(edge) == (3 if weight is not None else 2)
            a, b = edge[:2]
            bounded((a, b), 1, n)
            assert a != b
            key = (a, b) if directed else tuple(sorted((a, b)))
            assert key not in seen
            seen.add(key)
            if weight is not None:
                bounded(edge[2:], 0, weight)
    if kind in {"add", "compare", "median", "product", "division", "ceiling", "inside", "sum-range", "clock", "digit-sum", "table", "coins", "stairs", "permutations", "queens"}:
        values = integers(words)
        sizes = {"add": 2, "compare": 2, "median": 3, "product": 3, "division": 2, "ceiling": 2, "inside": 3, "sum-range": 2, "permutations": 2}
        assert len(lines) == 1 and len(values) == sizes.get(kind, 1)
        if kind in {"add", "compare", "median", "inside"}:
            bounded(values, -10**9, 10**9)
            if kind == "inside":
                assert values[1] <= values[2]
        elif kind in {"product", "table"}:
            bounded(values, -1000, 1000)
        elif kind in {"division", "ceiling"}:
            bounded(values[:1], 0, 10**9)
            bounded(values[1:], 1, 10**9)
        elif kind == "sum-range":
            bounded(values, -10000, 10000)
            assert values[0] <= values[1]
        elif kind == "permutations":
            n, k = values
            assert 1 <= n <= 7 and 1 <= k <= min(n, 4)
        elif kind == "queens":
            bounded(values, 1, 10)
        else:
            bounded(values, 0, {"clock": 10**9, "digit-sum": 10**18, "coins": 10000, "stairs": 40}[kind])
        return
    if kind in {"first-unique", "brackets"}:
        assert len(lines) == 1 and 1 <= len(lines[0]) <= 1000
        assert re.fullmatch("[a-z]+" if kind == "first-unique" else r"[()[\]]+", lines[0])
        return
    if kind in {"word-winner", "anagram-groups"}:
        assert len(lines[0].split()) == 1
        n = integers(lines[:1])[0]
        assert 1 <= n <= 1000 and len(lines) == n + 1
        assert all(re.fullmatch("[a-z]{1,30}", line) for line in lines[1:])
        return
    if kind == "queue":
        q = integers(lines[:1])[0]
        assert 1 <= q <= 1000 and len(lines) == q + 1 and "POP" in lines[1:]
        for line in lines[1:]:
            if line != "POP":
                parts = line.split()
                assert len(parts) == 2 and parts[0] == "PUSH"
                bounded(integers(parts[1:]), -10**6, 10**6)
        return
    if kind in {"transpose", "rectangle-sum", "components", "grid-walk"}:
        header = integers(lines[0].split())
        assert len(header) == {"transpose": 2, "rectangle-sum": 3, "components": 2, "grid-walk": 4}[kind]
        n, m = header[:2]
        bounded((n, m), 1, 30)
        board = lines[1:n + 1]
        assert len(board) == n
        if kind in {"components", "grid-walk"}:
            allowed = {"0", "1"} if kind == "components" else {".", "#"}
            assert all(len(line) == m and set(line) <= allowed for line in board)
            if kind == "grid-walk":
                r, c = header[2:]
                assert 1 <= r <= n and 1 <= c <= m and board[r - 1][c - 1] == "."
                assert len(lines) == n + 2 and 1 <= len(lines[-1]) <= 1000
                assert set(lines[-1]) <= set("UDLR")
            else:
                assert len(lines) == n + 1
        else:
            for line in board:
                values = integers(line.split())
                assert len(values) == m
                bounded(values, -1000, 1000)
            if kind == "rectangle-sum":
                q = header[2]
                assert 1 <= q <= 1000 and len(lines) == n + q + 1
                for line in lines[n + 1:]:
                    r1, c1, r2, c2 = integers(line.split())
                    assert 1 <= r1 <= r2 <= n and 1 <= c1 <= c2 <= m
            else:
                assert len(lines) == n + 1
        return
    if kind in {"degrees", "reachable", "topological", "hops", "weighted", "zero-one", "via"}:
        directed = kind in {"topological", "weighted", "zero-one", "via"}
        header_size = 5 if kind == "via" else 4 if kind in {"weighted", "zero-one"} else 3 if kind in {"reachable", "hops"} else 2
        graph(header_size, directed, 1 if kind == "zero-one" else 1000 if kind in {"weighted", "via"} else None)
        return
    if kind == "meetings":
        rows = numeric_lines()
        assert len(rows[0]) == 1
        n = rows[0][0]
        assert 1 <= n <= 12 and len(rows) == n + 1
        for start, end in rows[1:]:
            assert 0 <= start < end <= 1000
        return
    if kind == "connectivity":
        rows = numeric_lines()
        n, q = rows[0]
        assert 1 <= n <= 1000 and 1 <= q <= 1000 and len(rows) == q + 1
        assert any(row[0] == 2 for row in rows[1:])
        for operation, a, b in rows[1:]:
            assert operation in (1, 2)
            bounded((a, b), 1, n)
        return
    if kind in {"depths", "subtree", "tree-distance"}:
        rows, n = sized_array(200, 0, 200, 2 if kind == "tree-distance" else 1)
        assert rows[1][0] == 0
        assert all(1 <= parent < node for node, parent in enumerate(rows[1][1:], 2))
        if kind == "subtree":
            assert len(rows) == 3 and len(rows[2]) == n
            bounded(rows[2], -10**6, 10**6)
        elif kind == "tree-distance":
            q = rows[0][1]
            assert 1 <= q <= 1000 and len(rows) == q + 2
            for a, b in rows[2:]:
                bounded((a, b), 1, n)
        else:
            assert len(rows) == 2
        return
    if kind in {"membership", "range-count", "range-sum", "range-min", "assign-sum", "range-add", "kth-on"}:
        low, high = (0, 1) if kind == "kth-on" else (-10**6, 10**6) if kind == "range-add" else (-10**9, 10**9)
        rows, n = sized_array(low=low, high=high, header_size=2)
        q = rows[0][1]
        assert 1 <= q <= 1000
        if kind == "membership":
            assert len(rows) == 3 and len(rows[2]) == q
            bounded(rows[2], -10**9, 10**9)
            return
        assert len(rows) == q + 2
        if kind in {"assign-sum", "range-add", "kth-on"}:
            assert any(row[0] == 2 for row in rows[2:])
        for operation in rows[2:]:
            if kind == "range-count":
                left, right = operation
                bounded(operation, -10**9, 10**9)
                assert left <= right
            elif kind in {"range-sum", "range-min"}:
                left, right = operation
                assert 1 <= left <= right <= n
            elif kind == "assign-sum":
                code, a, b = operation
                assert code in (1, 2) and 1 <= a <= n
                assert abs(b) <= 10**9 if code == 1 else a <= b <= n
            elif kind == "range-add":
                assert operation[0] in (1, 2)
                if operation[0] == 1:
                    _, left, right, delta = operation
                    assert 1 <= left <= right <= n and abs(delta) <= 10**6
                else:
                    _, index = operation
                    assert 1 <= index <= n
            else:
                code, value = operation
                assert code in (1, 2) and 1 <= value <= n
        return
    limits = {
        "array-sum": (1000, -10**9, 10**9), "first-min": (1000, -10**9, 10**9),
        "rotate": (1000, -10**9, 10**9), "distinct": (1000, -10**9, 10**9),
        "undo": (1000, 0, 10**6), "next-greater": (1000, 0, 10**9),
        "sort": (1000, -10**9, 10**9), "rank": (1000, -10**9, 10**9),
        "window-max": (1000, -10**6, 10**6), "budget-window": (200, 0, 10**6),
        "stream-top": (1000, -10**6, 10**6), "merge": (7, 0, 1000),
        "coin-dp": (10, 1, 100), "nonadjacent": (200, -10**6, 10**6),
        "lis": (1000, -10**9, 10**9), "pair-sum": (1000, -10**6, 10**6),
        "subset-sum": (18, -100, 100),
    }
    assert kind in limits, (kind, "missing input contract")
    two = kind in {"rotate", "window-max", "budget-window", "stream-top", "coin-dp", "pair-sum", "subset-sum"}
    rows, n = sized_array(*limits[kind], header_size=2 if two else 1)
    assert len(rows) == 2
    if two:
        extra = rows[0][1]
        if kind in {"window-max", "stream-top"}:
            assert 1 <= extra <= n
        elif kind == "coin-dp":
            assert 0 <= extra <= 1000 and len(set(rows[1])) == n
        elif kind == "rotate":
            assert 0 <= extra <= 10**9
        elif kind == "budget-window":
            assert 0 <= extra <= 10**6
        else:
            assert abs(extra) <= (100 if kind == "subset-sum" else 10**6)
