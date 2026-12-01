"""Independent, deliberately simple calculations for every new problem case.

No production solver or optimized data structure is imported here.
"""
from collections import deque
from functools import lru_cache
from itertools import combinations, permutations
from math import comb, inf, prod


def numbers(text):
    return [int(value) for value in text.split()]


def all_pairs(n, edges, undirected=False):
    distance = [[inf] * n for _ in range(n)]
    for i in range(n):
        distance[i][i] = 0
    for edge in edges:
        a, b = edge[:2]
        weight = edge[2] if len(edge) == 3 else 1
        distance[a - 1][b - 1] = min(distance[a - 1][b - 1], weight)
        if undirected:
            distance[b - 1][a - 1] = min(distance[b - 1][a - 1], weight)
    for middle in range(n):
        for a in range(n):
            for b in range(n):
                distance[a][b] = min(distance[a][b], distance[a][middle] + distance[middle][b])
    return distance


def oracle(kind, text):
    if kind == "add":
        return sum(numbers(text))
    if kind == "product":
        return prod(numbers(text))
    if kind == "division":
        a, b = numbers(text)
        quotient = a // b
        return quotient, a - quotient * b
    if kind == "clock":
        seconds = int(text)
        hours, rest = divmod(seconds, 3600)
        return hours, *divmod(rest, 60)
    if kind == "ceiling":
        n, capacity = numbers(text)
        return n // capacity + int(n % capacity != 0)
    if kind == "compare":
        a, b = numbers(text)
        return {False: "LESS", True: "GREATER"}[a > b] if a != b else "EQUAL"
    if kind == "median":
        values = numbers(text)
        return sum(values) - min(values) - max(values)
    if kind == "inside":
        value, left, right = numbers(text)
        return "NO" if value < left or value > right else "YES"
    if kind == "sum-range":
        a, b = numbers(text)
        return sum(range(a, b + 1))
    if kind == "digit-sum":
        return sum(map(int, text.strip()))
    if kind == "table":
        value, result, current = int(text), [], 0
        for _ in range(9):
            current += value
            result.append(current)
        return result
    if kind == "array-sum":
        total = 0
        for value in numbers(text)[1:]:
            total += value
        return total
    if kind == "first-min":
        values = numbers(text)[1:]
        return min((value, i) for i, value in enumerate(values, 1))[1]
    if kind == "rotate":
        n, k, *values = numbers(text)
        return [values[(i - k) % n] for i in range(n)]
    if kind == "transpose":
        board = [numbers(line) for line in text.splitlines()[1:]]
        return "\n".join(" ".join(map(str, column)) for column in zip(*board))
    if kind == "grid-walk":
        lines = text.splitlines()
        n, m, row, column = numbers(lines[0])
        open_cells = {(r + 1, c + 1) for r, line in enumerate(lines[1:n + 1])
                      for c, char in enumerate(line) if char == "."}
        trace = [(row, column)]
        for command in lines[n + 1]:
            row, column = trace[-1]
            if command == "U":
                row -= 1
            elif command == "D":
                row += 1
            elif command == "L":
                column -= 1
            else:
                column += 1
            trace.append((row, column) if (row, column) in open_cells else trace[-1])
        return *trace[-1], len(set(trace))
    if kind == "distinct":
        values = sorted(numbers(text)[1:])
        return 1 + sum(a != b for a, b in zip(values, values[1:]))
    if kind == "first-unique":
        word = text.strip()
        return next((i + 1 for i, char in enumerate(word) if word.find(char) == word.rfind(char)), -1)
    if kind == "word-winner":
        words = text.split()[1:]
        choices = [(words.count(word), word) for word in set(words)]
        maximum = max(count for count, _ in choices)
        return f"{min(word for count, word in choices if count == maximum)} {maximum}"
    if kind == "anagram-groups":
        representatives = []
        for word in text.split()[1:]:
            signature = tuple(word.count(chr(97 + i)) for i in range(26))
            if signature not in representatives:
                representatives.append(signature)
        return len(representatives)
    if kind == "undo":
        values = numbers(text)[1:]
        removed, answer = 0, 0
        # Read backward: each zero cancels the nearest still-uncancelled positive value.
        for value in reversed(values):
            if value == 0:
                removed += 1
            elif removed:
                removed -= 1
            else:
                answer += value
        return answer
    if kind == "queue":
        sequence, front, output = [], 0, []
        for line in text.splitlines()[1:]:
            if line.startswith("PUSH "):
                sequence.append(int(line.split()[1]))
            else:
                output.append(sequence[front] if front < len(sequence) else -1)
                front += front < len(sequence)
        return output
    if kind == "brackets":
        word = text.strip()
        while True:
            reduced = word.replace("()", "").replace("[]", "")
            if reduced == word:
                return "YES" if not reduced else "NO"
            word = reduced
    if kind == "next-greater":
        values = numbers(text)[1:]
        return [next((other for other in values[i + 1:] if other > value), -1)
                for i, value in enumerate(values)]
    if kind == "sort":
        values = numbers(text)[1:]
        # Insertion sort is independent of the library sort used by the solution.
        result = []
        for value in values:
            index = 0
            while index < len(result) and result[index] <= value:
                index += 1
            result.insert(index, value)
        return result
    if kind == "rank":
        values = numbers(text)[1:]
        return [1 + sum(other > value for other in values) for value in values]
    if kind == "membership":
        lines = text.splitlines()
        present = set(numbers(lines[1]))
        return [int(value in present) for value in numbers(lines[2])]
    if kind == "range-count":
        lines = text.splitlines()
        values = numbers(lines[1])
        return [sum(left <= value <= right for value in values) for left, right in map(numbers, lines[2:])]
    if kind in {"range-sum", "range-min"}:
        lines = text.splitlines()
        values = numbers(lines[1])
        operation = sum if kind == "range-sum" else min
        return [operation(values[left - 1:right]) for left, right in map(numbers, lines[2:])]
    if kind == "window-max":
        n, k, *values = numbers(text)
        return max(sum(values[start:start + k]) for start in range(n - k + 1))
    if kind == "budget-window":
        n, budget, *values = numbers(text)
        return max([0] + [end - start for start in range(n) for end in range(start + 1, n + 1)
                          if sum(values[start:end]) <= budget])
    if kind == "rectangle-sum":
        lines = [numbers(line) for line in text.splitlines()]
        n, m, q = lines[0]
        return [sum(lines[row][column - 1] for row in range(a, c + 1) for column in range(b, d + 1))
                for a, b, c, d in lines[n + 1:]]
    if kind == "coins":
        amount = int(text)
        best = [0] + [amount + 1] * amount
        for value in range(1, amount + 1):
            best[value] = 1 + min(best[value - coin] for coin in (1, 5, 10, 50) if coin <= value)
        return best[amount]
    if kind == "meetings":
        intervals = [tuple(numbers(line)) for line in text.splitlines()[1:]]
        answer = 0
        for count in range(len(intervals) + 1):
            for chosen in combinations(intervals, count):
                ordered = sorted(chosen)
                if all(a[1] <= b[0] for a, b in zip(ordered, ordered[1:])):
                    answer = max(answer, count)
        return answer
    if kind == "stream-top":
        n, k, *values = numbers(text)
        return [sum(sorted(values[:length], reverse=True)[:k]) for length in range(1, n + 1)]
    if kind == "merge":
        @lru_cache(None)
        def minimum(values):
            if len(values) <= 1:
                return 0
            return min(values[i] + values[j] + minimum(tuple(sorted(
                (values[i] + values[j],) + tuple(value for index, value in enumerate(values) if index not in (i, j)))))
                for i in range(len(values)) for j in range(i + 1, len(values)))
        return minimum(tuple(sorted(numbers(text)[1:])))
    if kind in {"degrees", "reachable", "topological", "hops", "weighted", "zero-one", "via"}:
        lines = [numbers(line) for line in text.splitlines()]
        n, m, *extra = lines[0]
        edges = lines[1:]
        if kind == "degrees":
            return [sum(node in edge for edge in edges) for node in range(1, n + 1)]
        if kind == "topological":
            for order in permutations(range(1, n + 1)):
                positions = {node: i for i, node in enumerate(order)}
                if all(positions[a] < positions[b] for a, b in edges):
                    return order
            return 0
        distance = all_pairs(n, edges, undirected=kind in {"reachable", "hops"})
        if kind == "reachable":
            return sum(value < inf for value in distance[extra[0] - 1])
        if kind == "hops":
            return [-1 if value == inf else value for value in distance[extra[0] - 1]]
        if kind == "via":
            start, middle, end = (node - 1 for node in extra)
            value = distance[start][middle] + distance[middle][end]
        else:
            start, end = (node - 1 for node in extra)
            value = distance[start][end]
        return -1 if value == inf else value
    if kind == "components":
        lines = text.splitlines()
        remaining = {(row, col) for row, line in enumerate(lines[1:]) for col, value in enumerate(line) if value == "1"}
        sizes = []
        while remaining:
            component = {remaining.pop()}
            while True:
                extra = {cell for cell in remaining if any(abs(cell[0] - old[0]) + abs(cell[1] - old[1]) == 1
                                                          for old in component)}
                if not extra:
                    break
                component |= extra
                remaining -= extra
            sizes.append(len(component))
        return len(sizes), max(sizes, default=0)
    if kind == "stairs":
        n = int(text)
        return sum(comb(n - double, double) for double in range(n // 2 + 1))
    if kind == "coin-dp":
        n, target, *coins = numbers(text)
        queue, seen = deque([(0, 0)]), {0}
        while queue:
            amount, steps = queue.popleft()
            if amount == target:
                return steps
            for coin in coins:
                if amount + coin <= target and amount + coin not in seen:
                    seen.add(amount + coin)
                    queue.append((amount + coin, steps + 1))
        return -1
    if kind == "nonadjacent":
        values = numbers(text)[1:]
        @lru_cache(None)
        def best(i):
            if i >= len(values):
                return 0
            return max(best(i + 1), values[i] + best(i + 2))
        return best(0)
    if kind == "lis":
        values = numbers(text)[1:]
        lengths = [1] * len(values)
        for i, value in enumerate(values):
            for j in range(i):
                if values[j] < value:
                    lengths[i] = max(lengths[i], lengths[j] + 1)
        return max(lengths)
    if kind in {"depths", "subtree", "tree-distance"}:
        lines = [numbers(line) for line in text.splitlines()]
        n = lines[0][0]
        parents = [0] + lines[1]
        ancestors = []
        for start in range(1, n + 1):
            path, node = [], start
            while node:
                path.append(node)
                node = parents[node]
            ancestors.append(path)
        if kind == "depths":
            return [len(path) - 1 for path in ancestors]
        if kind == "subtree":
            return [sum(value for value, path in zip(lines[2], ancestors) if node in path)
                    for node in range(1, n + 1)]
        return [min(ancestors[a - 1].index(common) + ancestors[b - 1].index(common)
                    for common in set(ancestors[a - 1]) & set(ancestors[b - 1])) for a, b in lines[2:]]
    if kind == "connectivity":
        lines = [numbers(line) for line in text.splitlines()]
        groups = [{node} for node in range(1, lines[0][0] + 1)]
        result = []
        for operation, a, b in lines[1:]:
            first = next(group for group in groups if a in group)
            second = next(group for group in groups if b in group)
            if operation == 1 and first is not second:
                first |= second
                groups.remove(second)
            elif operation == 2:
                result.append("YES" if first is second else "NO")
        return "\n".join(result)
    if kind in {"assign-sum", "range-add", "kth-on"}:
        lines = [numbers(line) for line in text.splitlines()]
        values = lines[1][:]
        output = []
        for operation in lines[2:]:
            if kind == "assign-sum":
                code, a, b = operation
                if code == 1:
                    values[a - 1] = b
                else:
                    output.append(sum(values[a - 1:b]))
            elif kind == "range-add":
                if operation[0] == 1:
                    _, left, right, delta = operation
                    for i in range(left - 1, right):
                        values[i] += delta
                else:
                    output.append(values[operation[1] - 1])
            else:
                code, value = operation
                if code == 1:
                    values[value - 1] = 1 - values[value - 1]
                else:
                    active = [i for i, enabled in enumerate(values, 1) if enabled]
                    output.append(active[value - 1] if value <= len(active) else -1)
        return output
    if kind == "pair-sum":
        n, target, *values = numbers(text)
        counts, answer = {}, 0
        for value in values:
            answer += counts.get(target - value, 0)
            counts[value] = counts.get(value, 0) + 1
        return answer
    if kind == "subset-sum":
        n, target, *values = numbers(text)
        middle = n // 2
        def sums(items):
            result = [0]
            for value in items:
                result += [old + value for old in result]
            return result
        counts = {}
        for value in sums(values[:middle]):
            counts[value] = counts.get(value, 0) + 1
        return sum(counts.get(target - value, 0) for value in sums(values[middle:]))
    if kind == "permutations":
        n, k = numbers(text)
        return "\n".join(" ".join(map(str, row)) for row in permutations(range(1, n + 1), k))
    if kind == "queens":
        n = int(text)
        positions = []
        def place():
            row = len(positions)
            if row == n:
                return 1
            result = 0
            for column in range(n):
                if all(column != previous and abs(column - previous) != row - old_row
                       for old_row, previous in enumerate(positions)):
                    positions.append(column)
                    result += place()
                    positions.pop()
            return result
        return place()
    raise ValueError(kind)
