"""Reference solutions for the separately authored foundation expansion."""
from bisect import bisect_left, bisect_right
from collections import Counter, deque
from heapq import heappop, heappush, heapify
from math import inf


def ints(text):
    return list(map(int, text.split()))


def array(text):
    values = ints(text)
    return values[1:1 + values[0]]


def graph(text, weighted=False):
    lines = [ints(line) for line in text.splitlines()]
    n, m, *extra = lines[0]
    return n, lines[1:1 + m], extra


def distances(n, edges, start, weighted=False):
    neighbors = [[] for _ in range(n + 1)]
    for edge in edges:
        a, b = edge[:2]
        weight = edge[2] if weighted else 1
        neighbors[a].append((b, weight))
    result = [inf] * (n + 1)
    result[start] = 0
    heap = [(0, start)]
    while heap:
        cost, node = heappop(heap)
        if cost != result[node]:
            continue
        for other, weight in neighbors[node]:
            candidate = cost + weight
            if candidate < result[other]:
                result[other] = candidate
                heappush(heap, (candidate, other))
    return result


class Fenwick:
    def __init__(self, n):
        self.tree = [0] * (n + 1)

    def add(self, i, delta):
        while i < len(self.tree):
            self.tree[i] += delta
            i += i & -i

    def total(self, i):
        result = 0
        while i:
            result += self.tree[i]
            i -= i & -i
        return result

    def kth(self, k):
        index = 0
        bit = 1 << (len(self.tree).bit_length() - 1)
        while bit:
            candidate = index + bit
            if candidate < len(self.tree) and self.tree[candidate] < k:
                k -= self.tree[candidate]
                index = candidate
            bit >>= 1
        return index + 1


def solve(kind, text):
    if kind == "add":
        a, b = ints(text)
        return a + b
    if kind == "product":
        a, b, c = ints(text)
        return a * b * c
    if kind == "division":
        a, b = ints(text)
        return divmod(a, b)
    if kind == "clock":
        seconds = int(text)
        return seconds // 3600, seconds // 60 % 60, seconds % 60
    if kind == "ceiling":
        n, capacity = ints(text)
        return (n + capacity - 1) // capacity
    if kind == "compare":
        a, b = ints(text)
        return "LESS" if a < b else "GREATER" if a > b else "EQUAL"
    if kind == "median":
        return sorted(ints(text))[1]
    if kind == "inside":
        x, left, right = ints(text)
        return "YES" if left <= x <= right else "NO"
    if kind == "sum-range":
        left, right = ints(text)
        return (left + right) * (right - left + 1) // 2
    if kind == "digit-sum":
        n = int(text)
        result = 0
        while n:
            result += n % 10
            n //= 10
        return result
    if kind == "table":
        n = int(text)
        return "\n".join(str(n * i) for i in range(1, 10))
    if kind == "array-sum":
        return sum(array(text))
    if kind == "first-min":
        values = array(text)
        best = 0
        for i in range(1, len(values)):
            if values[i] < values[best]:
                best = i
        return best + 1
    if kind == "rotate":
        n, k, *values = ints(text)
        k %= n
        return values[-k:] + values[:-k] if k else values
    if kind == "transpose":
        lines = [ints(line) for line in text.splitlines()]
        n, m = lines[0]
        return "\n".join(" ".join(str(lines[i + 1][j]) for i in range(n)) for j in range(m))
    if kind == "grid-walk":
        lines = text.splitlines()
        n, m, row, column = ints(lines[0])
        board, commands = lines[1:n + 1], lines[n + 1]
        row -= 1
        column -= 1
        moves = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}
        visited = {(row, column)}
        for command in commands:
            dr, dc = moves[command]
            nr, nc = row + dr, column + dc
            if 0 <= nr < n and 0 <= nc < m and board[nr][nc] == ".":
                row, column = nr, nc
                visited.add((row, column))
        return row + 1, column + 1, len(visited)
    if kind == "distinct":
        return len(set(array(text)))
    if kind == "first-unique":
        word = text.strip()
        frequencies = Counter(word)
        return next((i for i, char in enumerate(word, 1) if frequencies[char] == 1), -1)
    if kind == "word-winner":
        words = text.split()[1:]
        frequencies = Counter(words)
        word = min(frequencies, key=lambda value: (-frequencies[value], value))
        return f"{word} {frequencies[word]}"
    if kind == "anagram-groups":
        return len({"".join(sorted(word)) for word in text.split()[1:]})
    if kind == "undo":
        stack = []
        for value in array(text):
            if value:
                stack.append(value)
            elif stack:
                stack.pop()
        return sum(stack)
    if kind == "queue":
        queue = deque()
        output = []
        for command in text.splitlines()[1:]:
            parts = command.split()
            if parts[0] == "PUSH":
                queue.append(int(parts[1]))
            else:
                output.append(queue.popleft() if queue else -1)
        return "\n".join(map(str, output))
    if kind == "brackets":
        stack = []
        for char in text.strip():
            if char in "([":
                stack.append(char)
            elif not stack or stack.pop() != (")" == char and "(" or "["):
                return "NO"
        return "NO" if stack else "YES"
    if kind == "next-greater":
        values = array(text)
        result = [-1] * len(values)
        stack = []
        for i, value in enumerate(values):
            while stack and values[stack[-1]] < value:
                result[stack.pop()] = value
            stack.append(i)
        return result
    if kind == "sort":
        return sorted(array(text))
    if kind == "rank":
        values = array(text)
        ordered = sorted(values, reverse=True)
        ranks = {}
        for i, value in enumerate(ordered, 1):
            ranks.setdefault(value, i)
        return [ranks[value] for value in values]
    if kind == "membership":
        lines = text.splitlines()
        values, queries = sorted(ints(lines[1])), ints(lines[2])
        return "\n".join(str(int((index := bisect_left(values, value)) < len(values) and values[index] == value))
                         for value in queries)
    if kind == "range-count":
        lines = text.splitlines()
        values = sorted(ints(lines[1]))
        return "\n".join(str(bisect_right(values, right) - bisect_left(values, left))
                         for left, right in map(ints, lines[2:]))
    if kind == "range-sum":
        lines = text.splitlines()
        prefix = [0]
        for value in ints(lines[1]):
            prefix.append(prefix[-1] + value)
        return "\n".join(str(prefix[right] - prefix[left - 1]) for left, right in map(ints, lines[2:]))
    if kind == "window-max":
        n, k, *values = ints(text)
        current = answer = sum(values[:k])
        for i in range(k, n):
            current += values[i] - values[i - k]
            answer = max(answer, current)
        return answer
    if kind == "budget-window":
        n, budget, *values = ints(text)
        current = left = answer = 0
        for right, value in enumerate(values):
            current += value
            while current > budget and left <= right:
                current -= values[left]
                left += 1
            answer = max(answer, right - left + 1)
        return answer
    if kind == "rectangle-sum":
        lines = [ints(line) for line in text.splitlines()]
        n, m, q = lines[0]
        prefix = [[0] * (m + 1) for _ in range(n + 1)]
        for i in range(1, n + 1):
            for j in range(1, m + 1):
                prefix[i][j] = lines[i][j - 1] + prefix[i - 1][j] + prefix[i][j - 1] - prefix[i - 1][j - 1]
        return "\n".join(str(prefix[c][d] - prefix[a - 1][d] - prefix[c][b - 1] + prefix[a - 1][b - 1])
                         for a, b, c, d in lines[n + 1:])
    if kind == "coins":
        amount = int(text)
        result = 0
        for coin in (50, 10, 5, 1):
            count, amount = divmod(amount, coin)
            result += count
        return result
    if kind == "meetings":
        intervals = [ints(line) for line in text.splitlines()[1:]]
        last = -1
        result = 0
        for start, end in sorted(intervals, key=lambda pair: (pair[1], pair[0])):
            if start >= last:
                result += 1
                last = end
        return result
    if kind == "stream-top":
        n, k, *values = ints(text)
        heap, total, output = [], 0, []
        for value in values:
            heappush(heap, value)
            total += value
            if len(heap) > k:
                total -= heappop(heap)
            output.append(total)
        return "\n".join(map(str, output))
    if kind == "merge":
        heap = array(text)
        heapify(heap)
        result = 0
        while len(heap) > 1:
            cost = heappop(heap) + heappop(heap)
            result += cost
            heappush(heap, cost)
        return result
    if kind == "degrees":
        n, edges, _ = graph(text)
        degree = [0] * n
        for a, b in edges:
            degree[a - 1] += 1
            degree[b - 1] += 1
        return degree
    if kind == "reachable":
        n, edges, extra = graph(text)
        start = extra[0]
        neighbors = [[] for _ in range(n + 1)]
        for a, b in edges:
            neighbors[a].append(b)
            neighbors[b].append(a)
        seen, queue = {start}, deque([start])
        while queue:
            for node in neighbors[queue.popleft()]:
                if node not in seen:
                    seen.add(node)
                    queue.append(node)
        return len(seen)
    if kind == "components":
        lines = text.splitlines()
        n, m = ints(lines[0])
        seen, sizes = set(), []
        for row in range(n):
            for column in range(m):
                if lines[row + 1][column] != "1" or (row, column) in seen:
                    continue
                seen.add((row, column))
                queue, size = deque([(row, column)]), 0
                while queue:
                    r, c = queue.popleft()
                    size += 1
                    for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                        if 0 <= nr < n and 0 <= nc < m and lines[nr + 1][nc] == "1" and (nr, nc) not in seen:
                            seen.add((nr, nc))
                            queue.append((nr, nc))
                sizes.append(size)
        return len(sizes), max(sizes, default=0)
    if kind == "topological":
        n, edges, _ = graph(text)
        neighbors, degree = [[] for _ in range(n + 1)], [0] * (n + 1)
        for a, b in edges:
            neighbors[a].append(b)
            degree[b] += 1
        heap = [node for node in range(1, n + 1) if not degree[node]]
        heapify(heap)
        result = []
        while heap:
            node = heappop(heap)
            result.append(node)
            for other in neighbors[node]:
                degree[other] -= 1
                if not degree[other]:
                    heappush(heap, other)
        return result if len(result) == n else 0
    if kind == "hops":
        n, edges, extra = graph(text)
        neighbors = [[] for _ in range(n + 1)]
        for a, b in edges:
            neighbors[a].append(b)
            neighbors[b].append(a)
        distance = [-1] * (n + 1)
        distance[extra[0]] = 0
        queue = deque([extra[0]])
        while queue:
            node = queue.popleft()
            for other in neighbors[node]:
                if distance[other] == -1:
                    distance[other] = distance[node] + 1
                    queue.append(other)
        return distance[1:]
    if kind == "weighted":
        n, edges, extra = graph(text, True)
        value = distances(n, edges, extra[0], True)[extra[1]]
        return -1 if value == inf else value
    if kind == "zero-one":
        n, edges, extra = graph(text, True)
        start, target = extra
        neighbors = [[] for _ in range(n + 1)]
        for a, b, weight in edges:
            neighbors[a].append((b, weight))
        distance = [inf] * (n + 1)
        distance[start] = 0
        queue = deque([start])
        while queue:
            node = queue.popleft()
            for other, weight in neighbors[node]:
                if distance[node] + weight < distance[other]:
                    distance[other] = distance[node] + weight
                    (queue.append if weight else queue.appendleft)(other)
        return -1 if distance[target] == inf else distance[target]
    if kind == "via":
        n, edges, extra = graph(text, True)
        start, via, target = extra
        value = distances(n, edges, start, True)[via] + distances(n, edges, via, True)[target]
        return -1 if value == inf else value
    if kind == "stairs":
        previous, current = 1, 1
        for _ in range(int(text)):
            previous, current = current, previous + current
        return previous
    if kind == "coin-dp":
        n, target, *coins = ints(text)
        best = [0] + [target + 1] * target
        for value in range(1, target + 1):
            for coin in coins:
                if coin <= value:
                    best[value] = min(best[value], best[value - coin] + 1)
        return best[target] if best[target] <= target else -1
    if kind == "nonadjacent":
        skip = take = 0
        for value in array(text):
            skip, take = max(skip, take), skip + value
        return max(skip, take)
    if kind == "lis":
        tails = []
        for value in array(text):
            index = bisect_left(tails, value)
            if index == len(tails):
                tails.append(value)
            else:
                tails[index] = value
        return len(tails)
    if kind in {"depths", "subtree", "tree-distance"}:
        lines = [ints(line) for line in text.splitlines()]
        n = lines[0][0]
        parents = [0] + lines[1]
        children = [[] for _ in range(n + 1)]
        for node in range(2, n + 1):
            children[parents[node]].append(node)
        order, depth = [1], [0] * (n + 1)
        for node in order:
            for child in children[node]:
                depth[child] = depth[node] + 1
                order.append(child)
        if kind == "depths":
            return depth[1:]
        if kind == "subtree":
            totals = [0] + lines[2]
            for node in reversed(order[1:]):
                totals[parents[node]] += totals[node]
            return totals[1:]
        levels = n.bit_length()
        jump = [parents]
        for _ in range(1, levels):
            jump.append([jump[-1][jump[-1][node]] for node in range(n + 1)])
        output = []
        for a, b in lines[2:]:
            original = depth[a] + depth[b]
            if depth[a] < depth[b]:
                a, b = b, a
            difference = depth[a] - depth[b]
            for level in range(levels):
                if difference >> level & 1:
                    a = jump[level][a]
            if a != b:
                for level in reversed(range(levels)):
                    if jump[level][a] != jump[level][b]:
                        a, b = jump[level][a], jump[level][b]
                a = parents[a]
            output.append(original - 2 * depth[a])
        return "\n".join(map(str, output))
    if kind == "connectivity":
        lines = [ints(line) for line in text.splitlines()]
        n, q = lines[0]
        parent, size = list(range(n + 1)), [1] * (n + 1)
        def root(a):
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a
        output = []
        for operation, a, b in lines[1:]:
            a, b = root(a), root(b)
            if operation == 1 and a != b:
                if size[a] < size[b]:
                    a, b = b, a
                parent[b] = a
                size[a] += size[b]
            elif operation == 2:
                output.append("YES" if a == b else "NO")
        return "\n".join(output)
    if kind == "assign-sum":
        lines = [ints(line) for line in text.splitlines()]
        n, q = lines[0]
        values = [0] + lines[1]
        bit = Fenwick(n)
        for i, value in enumerate(values[1:], 1):
            bit.add(i, value)
        output = []
        for operation, a, b in lines[2:]:
            if operation == 1:
                bit.add(a, b - values[a])
                values[a] = b
            else:
                output.append(bit.total(b) - bit.total(a - 1))
        return "\n".join(map(str, output))
    if kind == "range-add":
        lines = [ints(line) for line in text.splitlines()]
        n, q = lines[0]
        values = [0] + lines[1]
        bit = Fenwick(n)
        output = []
        for operation in lines[2:]:
            if operation[0] == 1:
                _, left, right, delta = operation
                bit.add(left, delta)
                bit.add(right + 1, -delta)
            else:
                index = operation[1]
                output.append(values[index] + bit.total(index))
        return "\n".join(map(str, output))
    if kind == "range-min":
        lines = [ints(line) for line in text.splitlines()]
        n, q = lines[0]
        levels = [lines[1]]
        width = 1
        while width * 2 <= n:
            previous = levels[-1]
            levels.append([min(previous[i], previous[i + width]) for i in range(n - 2 * width + 1)])
            width *= 2
        output = []
        for left, right in lines[2:]:
            level = (right - left + 1).bit_length() - 1
            output.append(min(levels[level][left - 1], levels[level][right - (1 << level)]))
        return "\n".join(map(str, output))
    if kind == "kth-on":
        lines = [ints(line) for line in text.splitlines()]
        n, q = lines[0]
        values = [0] + lines[1]
        bit = Fenwick(n)
        for i, value in enumerate(values[1:], 1):
            bit.add(i, value)
        output = []
        for operation, value in lines[2:]:
            if operation == 1:
                bit.add(value, 1 - 2 * values[value])
                values[value] ^= 1
            else:
                output.append(bit.kth(value) if bit.total(n) >= value else -1)
        return "\n".join(map(str, output))
    if kind == "pair-sum":
        n, target, *values = ints(text)
        result = 0
        for i in range(n):
            for j in range(i + 1, n):
                result += values[i] + values[j] == target
        return result
    if kind == "subset-sum":
        n, target, *values = ints(text)
        result = 0
        def visit(i, total):
            nonlocal result
            if i == n:
                result += total == target
                return
            visit(i + 1, total)
            visit(i + 1, total + values[i])
        visit(0, 0)
        return result
    if kind == "permutations":
        n, k = ints(text)
        used, chosen, result = set(), [], []
        def visit():
            if len(chosen) == k:
                result.append(" ".join(map(str, chosen)))
                return
            for value in range(1, n + 1):
                if value not in used:
                    used.add(value)
                    chosen.append(value)
                    visit()
                    chosen.pop()
                    used.remove(value)
        visit()
        return "\n".join(result)
    if kind == "queens":
        n = int(text)
        mask = (1 << n) - 1
        def visit(columns, left, right):
            if columns == mask:
                return 1
            available = mask & ~(columns | left | right)
            result = 0
            while available:
                bit = available & -available
                available -= bit
                result += visit(columns | bit, (left | bit) << 1, (right | bit) >> 1)
            return result
        return visit(0, 0, 0)
    raise ValueError(kind)
