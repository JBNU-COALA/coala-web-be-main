"""Original greedy allocation, scheduling, and heap exercises."""

from bisect import bisect_left, bisect_right
from functools import cache
from heapq import heappop, heappush
from itertools import combinations

from .authoring import BankPack
from .bank_optimization_common import publish, vocabulary_count


POLICIES = (
    ("offset", "보정값 장부", "표기값 a에 추가분 b를 더한 뒤 검사 차감분 c를 뺀 값",
     lambda a, b, c: a + b - c),
    ("paired", "짝 부품 규정", "두 칸 a, b를 짝지어 쓸 수 있는 수 min(a,b)에 독립 부품 c를 더한 값",
     lambda a, b, c: min(a, b) + c),
    ("recovery", "회수품 재검사", "더 큰 표기값 max(a,b)에서 c를 뺀 뒤 0과 비교해 큰 값",
     lambda a, b, c: max(0, max(a, b) - c)),
    ("loss", "손실량 감사", "a에서 b와 c의 차이 |b-c|를 뺀 값",
     lambda a, b, c: a - abs(b - c)),
    ("duplicate", "복제 부품 계약", "c가 짝수면 a와 b를 합하고, 홀수면 a와 b 중 큰 값",
     lambda a, b, c: a + b if c % 2 == 0 else max(a, b)),
)


def batches(data):
    return [[data[i] for i in selected]
            for k in range(len(data) + 1) for selected in combinations(range(len(data)), k)]


def gain_collection(level, kind):
    convert = POLICIES[kind][3]

    def gains(data):
        return [(convert(a, b, c), group) for a, b, c, group in data]

    def solver(header, data):
        _, k, limit = header
        ordered = sorted(gains(data), reverse=True)
        if level == 1:
            return sum(max(0, x) for x, _ in ordered[:k])
        if level == 2:
            total = 0
            if not k:
                return (0, 0)
            for i, (x, _) in enumerate(ordered, 1):
                if x <= 0:
                    break
                total += x
                if total >= k:
                    return (i, total)
            return (-1, -1)
        counts = [0, 0]
        best = used = 0
        for value, group in ordered:
            if value > 0 and counts[group] < (k, limit)[group]:
                best += value
                used += 1
                counts[group] += 1
        return (best, used)

    def oracle(header, data):
        _, k, limit = header
        candidates = batches(gains(data))
        if level == 1:
            return max(sum(x for x, _ in candidate) for candidate in candidates if len(candidate) <= k)
        if level == 2:
            feasible = [(-len(candidate), sum(x for x, _ in candidate)) for candidate in candidates
                        if sum(x for x, _ in candidate) >= k]
            if not feasible:
                return (-1, -1)
            count, total = max(feasible)
            return (-count, total)
        best, neg = max((sum(x for x, _ in candidate), -len(candidate)) for candidate in candidates
                        if sum(g == 0 for _, g in candidate) <= k and sum(g == 1 for _, g in candidate) <= limit)
        return (best, -neg)

    def cases(rng, n):
        k = rng.randint(0, n * 8 if level == 2 else n)
        m = rng.randint(0, n) if level == 3 else 0
        return (n, k, m), [(rng.randrange(22), rng.randrange(22), rng.randrange(22), rng.randrange(2))
                          for _ in range(n)]

    return solver, oracle, cases


def matching(level, kind):
    convert = POLICIES[kind][3]

    def split(header, data):
        _, m = header
        loads = sorted(a for a, _, _ in data[:m])
        bounds = [(max(0, convert(a, b, c)), max(1, c)) for a, b, c in data[m:]]
        return loads, [(lower, lower + width) for lower, width in bounds]

    def solver(header, data):
        loads, requests = split(header, data)
        requests.sort()
        used = index = surplus = 0
        if level in (4, 5):
            for low, _ in requests:
                index = bisect_left(loads, low, index)
                if index == len(loads):
                    break
                used += 1
                surplus += loads[index] - low
                index += 1
            if level == 4:
                return used
            return surplus if used == len(requests) else -1
        deadlines = []
        for load in loads:
            while index < len(requests) and requests[index][0] <= load:
                heappush(deadlines, requests[index][1])
                index += 1
            while deadlines and deadlines[0] < load:
                heappop(deadlines)
            if deadlines:
                heappop(deadlines)
                used += 1
        return used

    def oracle(header, data):
        loads, requests = split(header, data)

        @cache
        def assign(i, used):
            if i == len(requests):
                return 0
            low, high = requests[i]
            best = 10**9 if level == 5 else assign(i + 1, used)
            for j, load in enumerate(loads):
                if used & (1 << j) or load < low or (level == 6 and load > high):
                    continue
                nxt = assign(i + 1, used | (1 << j))
                if level == 5:
                    best = min(best, nxt + load - low)
                else:
                    best = max(best, nxt + 1)
            return best

        answer = assign(0, 0)
        return -1 if answer >= 10**9 else answer

    def cases(rng, n):
        m = max(1, n - 1 + rng.randrange(3))
        requests = [(rng.randrange(19), rng.randrange(10), rng.randrange(10)) for _ in range(n)]
        return (n, m), [(rng.randrange(30), 0, 0) for _ in range(m)] + requests

    return solver, oracle, cases


def schedules(level, kind):
    convert = POLICIES[kind][3]

    def timeline(header, data):
        n, _ = header
        intervals = [(s, s + 1 + max(0, convert(a, b, c))) for s, a, b, c in data[:n]]
        return intervals, [row[0] for row in data[n:]]

    def solver(header, data):
        _, limit = header
        intervals, points = timeline(header, data)
        if level == 7:
            boundary = -1
            count = 0
            for start, end in sorted(intervals, key=lambda it: it[1]):
                if start >= boundary:
                    count += 1
                    boundary = end
            return count
        if level == 8:
            points.sort()
            index = used = interval = 0
            farthest = -1
            intervals.sort()
            while index < len(points):
                point = points[index]
                while interval < len(intervals) and intervals[interval][0] <= point:
                    farthest = max(farthest, intervals[interval][1])
                    interval += 1
                if farthest <= point:
                    return -1
                used += 1
                index = bisect_left(points, farthest, index)
            return used
        ends, latest = [], []
        active = set()
        accepted = 0
        for i, (start, end) in enumerate(sorted(intervals)):
            while ends and ends[0][0] <= start:
                active.discard(heappop(ends)[1])
            heappush(ends, (end, i))
            heappush(latest, (-end, i))
            active.add(i)
            accepted += 1
            if len(active) > limit:
                while latest[0][1] not in active:
                    heappop(latest)
                active.remove(heappop(latest)[1])
                accepted -= 1
        return accepted

    def oracle(header, data):
        _, limit = header
        intervals, points = timeline(header, data)
        options = batches(intervals)
        if level == 8:
            feasible = [len(take) for take in options if all(any(s <= p < e for s, e in take) for p in points)]
            return min(feasible, default=-1)
        width = 1 if level == 7 else limit
        return max(len(take) for take in options
                   if all(sum(s <= p < e for s, e in take) <= width for p, _ in take))

    def cases(rng, n):
        limit = 0 if level == 7 else rng.randint(1, min(4, n + 1))
        jobs = [(rng.randrange(25), rng.randrange(12), rng.randrange(8), rng.randrange(7)) for _ in range(n)]
        if level == 8:
            for _ in range(limit):
                i = rng.randrange(n)
                t, a, b, c = jobs[i]
                x = t + rng.randrange(1 + max(0, convert(a, b, c)))
                jobs.append((x if rng.randrange(5) else x + 20, 0, 0, 0))
        return (n, limit), jobs

    return solver, oracle, cases


def dispatch(level, kind):
    convert = POLICIES[kind][3]

    def solver(header, data):
        if level == 10:
            events = sorted((t, 1 + max(0, convert(a, b, c)), i) for i, (t, a, b, c) in enumerate(data))
            waiting = []
            now = index = total = largest = 0
            while index < len(events) or waiting:
                if not waiting:
                    now = max(now, events[index][0])
                while index < len(events) and events[index][0] <= now:
                    t, duration, i = events[index]
                    heappush(waiting, (duration, t, i))
                    index += 1
                duration, t, _ = heappop(waiting)
                largest = max(largest, now - t)
                now += duration
                total += now - t
            return (total, largest)
        if level == 11:
            chosen = []
            for t, a, b, c in sorted(data):
                value = convert(a, b, c)
                if value > 0:
                    heappush(chosen, value)
                    if len(chosen) > t:
                        heappop(chosen)
            return (sum(chosen), len(chosen))
        best = []
        proposals = {}
        executed = score = 0
        for command, number, a, b, c in data:
            if command == 2:
                proposals.pop(number, None)
                continue
            if command == 1:
                value = convert(a, b, c)
                proposals[number] = value
                heappush(best, (-value, number))
                continue
            while best and proposals.get(best[0][1]) != -best[0][0]:
                heappop(best)
            if best:
                _, i = heappop(best)
                score += proposals.pop(i)
                executed += 1
        return (executed, score)

    def oracle(header, data):
        if level == 10:
            tasks = [(t, 1 + max(0, convert(a, b, c)), i) for i, (t, a, b, c) in enumerate(data)]
            now = total = largest = 0
            while tasks:
                now = max(now, min(task[0] for task in tasks))
                task = min((item for item in tasks if item[0] <= now), key=lambda it: (it[1], it[0], it[2]))
                tasks.remove(task)
                t, duration, _ = task
                largest = max(largest, now - t)
                now += duration
                total += now - t
            return (total, largest)
        if level == 11:
            options = []
            for chosen in batches(data):
                if all(i <= t for i, (t, _, _, _) in enumerate(sorted(chosen), 1)):
                    options.append((sum(convert(a,b,c) for _, a, b, c in chosen), -len(chosen)))
            best, neg = max(options)
            return (best, -neg)
        current = {}
        log = []
        for command, number, a, b, c in data:
            if command == 1:
                current[number] = (a, b, c)
            elif command == 2:
                current.pop(number, None)
            elif current:
                i = min(current, key=lambda j: (-convert(*current[j]), j))
                log.append(convert(*current.pop(i)))
        return (len(log), sum(log))

    def cases(rng, n):
        if level == 12:
            result = [(1, 1, rng.randrange(12), 2, 1),
                      (1, 1, rng.randrange(12), 1, 3), (1, 2, 0, 7, 3)]
            result += [(rng.randrange(1, 4), rng.randrange(1, 6), rng.randrange(12),
                        rng.randrange(11), rng.randrange(8)) for _ in range(n)]
            result.append((3, 0, 0, 0, 0))
            return (len(result),), result
        bound = 25 if level == 10 else n + 1
        return (n,), [(rng.randrange(bound), rng.randrange(22), rng.randrange(18), rng.randrange(12))
                      for _ in range(n)]

    return solver, oracle, cases


def frontier(level, kind):
    convert = POLICIES[kind][3]

    def solver(header, data):
        if level == 13:
            planned = []
            total = 0
            for due, a, b, c in sorted(data):
                duration = 1 + max(0, convert(a, b, c))
                heappush(planned, -duration)
                total += duration
                if total > due:
                    total += heappop(planned)
            return (len(planned), total)
        if level == 14:
            _, finish, reach = header
            station = 0
            reserves = []
            count = 0
            while reach < finish:
                while station < len(data) and data[station][0] <= reach:
                    _, a, b, c = data[station]
                    fuel = max(0, convert(a, b, c))
                    if fuel:
                        heappush(reserves, -fuel)
                    station += 1
                if not reserves:
                    return -1
                reach -= heappop(reserves)
                count += 1
            return count
        n, _, k = header
        heights = [row[0] for row in data[:n]]
        intervals = sorted((l, min(n, l + 1 + max(0, convert(a, b, c))))
                           for l, a, b, c in data[n:])

        def feasible(target):
            ends = []
            ending = [0] * (n + 1)
            active = used = index = 0
            for i, current in enumerate(heights):
                active -= ending[i]
                while index < len(intervals) and intervals[index][0] <= i:
                    heappush(ends, -intervals[index][1])
                    index += 1
                while current + active < target:
                    if used == k or not ends or -ends[0] <= i:
                        return False
                    finish = -heappop(ends)
                    ending[finish] += 1
                    active += 1
                    used += 1
            return True

        low, high = min(heights), min(heights) + k
        while low < high:
            mid = (low + high + 1) // 2
            if feasible(mid):
                low = mid
            else:
                high = mid - 1
        return low

    def oracle(header, data):
        if level == 13:
            best = (0, 0)
            for taken in batches(data):
                t = 0
                for due, a, b, c in sorted(taken):
                    t += 1 + max(0, convert(a, b, c))
                    if t > due:
                        break
                else:
                    best = max(best, (len(taken), -t))
            return (best[0], -best[1])
        if level == 14:
            _, end, start = header
            best = len(data) + 1
            for take in batches(data):
                reach = start
                for position, a, b, c in take:
                    if position > reach:
                        break
                    reach += max(0, convert(a, b, c))
                if reach >= end:
                    best = min(best, len(take))
            return best if best <= len(data) else -1
        n, _, k = header
        heights = [row[0] for row in data[:n]]
        return max(min(height + sum(l <= i < l + 1 + max(0, convert(a,b,c)) for l,a,b,c in chosen)
                       for i, height in enumerate(heights))
                   for chosen in batches(data[n:]) if len(chosen) <= k)

    def cases(rng, n):
        if level == 13:
            return (n,), [(rng.randrange(35), rng.randrange(15), rng.randrange(10), rng.randrange(10))
                          for _ in range(n)]
        if level == 14:
            positions = sorted(rng.sample(range(5 * n + 5), n))
            return (n, 5*n+4, rng.randrange(5*n+5)), [
                (p, rng.randrange(20), rng.randrange(11), rng.randrange(9)) for p in positions]
        columns = min(160, max(1, n // 2)) if n > 12 else min(10, n + 2)
        m = n if n > 12 else min(n, 6)
        return (columns, m, rng.randrange(m + 1)), [
            (rng.randrange(6), 0, 0, 0) for _ in range(columns)
        ] + [(rng.randrange(columns), rng.randrange(4), rng.randrange(3), rng.randrange(3)) for _ in range(m)]

    return solver, oracle, cases


STAGES = (
    ("select", "기록실의 증분 선택", "greedy sorting", gain_collection,
     "회의실 게시판에 개선 후보를 모았습니다. 최대 K개를 골라 개별 증가량의 합을 최대로 높입니다. 기존 설비를 유지하면 증가량은 0입니다.",
     "첫 줄은 후보 수 N, 선택 한도 K, 예약값 0입니다. 다음 N줄은 후보별 a b c g입니다. g는 0 또는 1이며 이 작업에서는 사용하지 않습니다. 1 ≤ N ≤ 200, 0 ≤ K ≤ N입니다.",
     "최대 증가량 하나를 출력합니다.", "선택을 미루면 음수나 0의 후보에 자리를 쓰지 않아도 됩니다.",
     "증가량을 큰 값부터 정렬해 양수인 앞 K개의 합을 구합니다. 어떤 최적안의 후보를 더 큰 미선택 후보와 바꿔도 나빠지지 않습니다. O(N log N)입니다."),
    ("target", "야외 제본소의 회복선", "greedy sorting", gain_collection,
     "제본 작업의 개선 후보를 골라 일일 순이익을 K 이상 올립니다. 먼저 후보 수를 최소화하고, 그 수가 같다면 순이익 증가량이 가장 큰 안을 고릅니다.",
     "첫 줄은 N K 0입니다. 다음 N줄은 a b c g입니다. g는 0 또는 1이며 여기서는 사용하지 않습니다. 1 ≤ N ≤ 200, 0 ≤ K ≤ 10⁹입니다.",
     "최소 후보 수와 그 수로 얻는 최대 증가량을 출력합니다. 목표에 도달할 수 없으면 -1 -1입니다.",
     "후보 수를 고정하면 얻을 수 있는 최대 증가량에 주목하세요.",
     "증가량 내림차순의 접두 합을 계산합니다. 처음 K 이상이 되는 위치가 최소 개수이고, 그 접두 합이 같은 개수에서의 최대 증가량입니다. O(N log N)입니다."),
    ("quota", "보수반의 구획별 상한", "greedy sorting", gain_collection,
     "서로 다른 두 보수반에 작업을 배정합니다. 작업의 배정 구획은 바꿀 수 없습니다. 첫 구획은 K개, 둘째 구획은 L개만큼 맡을 수 있습니다. 전체 순증을 최대화하며 동률이면 작업이 적은 편을 선택합니다.",
     "첫 줄은 N K L입니다. 다음 N줄은 a b c g이고 g는 구획 0 또는 1입니다. 1 ≤ N ≤ 200, 0 ≤ K,L ≤ N입니다.",
     "최대 순증과 최소 작업 수를 출력합니다.", "두 구획의 여유를 서로 대신 쓸 수 없습니다.",
     "양수 증가량을 큰 순서로 보면서 구획별 한도 전까지만 반영합니다. 양수만 채우면 최대 합에서 개수도 최소가 됩니다. O(N log N)입니다."),
    ("lend", "장비 빌림의 안전선", "greedy sorting binary-search", matching,
     "실험실이 서로 다른 크기의 단말을 빌려줍니다. 요청자의 하한 이상인 단말 하나를 그 요청에 배정할 수 있고, 하나의 단말은 한 번만 사용합니다.",
     "첫 줄은 요청 수 N과 단말 수 M입니다. 다음 M줄은 단말 용량과 0 0입니다. 이후 N줄은 요청의 a b c입니다. 1 ≤ N,M ≤ 280이며 용량은 0 이상 100 이하입니다.",
     "충족 가능한 최대 요청 수를 출력합니다.", "가장 작은 하한을 가진 요청부터 작은 단말을 대응해 보세요.",
     "요청과 단말을 각각 정렬합니다. 현재 요청의 하한을 넘는 가장 작은 미사용 단말을 줍니다. 더 큰 요청의 선택지를 남기는 교환이 가능합니다. O((N+M)log(N+M))입니다."),
    ("spare", "모두 입실하는 전시실", "greedy sorting binary-search", matching,
     "사전 등록한 전시단은 모두 입실해야 합니다. 한 전시단에 방 하나를 배정하고 방을 공유할 수 없습니다. 방의 정원이 전시단 하한을 넘긴 만큼 빈 준비석 비용이 듭니다.",
     "첫 줄은 전시단 수 N과 방 수 M입니다. 다음 M줄은 방 정원과 0 0입니다. 이후 N줄은 전시단의 a b c입니다. 1 ≤ N,M ≤ 280이며 정원은 0 이상 100 이하입니다.",
     "모두 배정했을 때의 최소 준비석 수를 출력합니다. 불가능하면 -1입니다.",
     "큰 방을 아껴 두는 것과 빈 자리를 줄이는 것이 같은 선택인지 확인하세요.",
     "하한이 낮은 전시단부터 조건을 만족하는 가장 작은 방을 배정합니다. 이미 필요한 하한들의 합은 고정되어 있으므로 방 정원 총합을 최소화하면 됩니다. O((N+M)log(N+M))입니다."),
    ("slots", "수위별 부표 교환", "greedy heap sorting", matching,
     "교환 가능한 부표는 수위가 각각 다릅니다. 신청서의 허용 범위를 벗어난 부표는 배정할 수 없습니다. 범위의 폭은 신청서 마지막 수 또는 1 중 큰 값입니다.",
     "첫 줄은 신청 수 N과 부표 수 M입니다. 다음 M줄은 수위와 0 0입니다. 이후 N줄은 신청서의 a b c입니다. 1 ≤ N,M ≤ 280이며 수위는 0 이상 100 이하입니다.",
     "배정 가능한 최대 신청 수를 출력합니다.", "지금 수위에 배정할 수 있는 신청 중 수위 상한이 가장 작은 것을 선택하세요.",
     "수위 오름차순으로 부표를 고려합니다. 하한에 도달한 신청을 상한 기준 최소 힙에 넣고 만료한 신청을 제거합니다. 아직 가능한 신청 중 상한이 가장 작은 것부터 배정합니다. O((N+M)log(N+M))입니다."),
    ("quiet", "다락방의 작업 시간표", "greedy sorting", schedules,
     "한 다락방을 빌려 여러 수리 예약을 완수합니다. 예약은 원하는 시각에만 시작할 수 있으며 끝난 즉시 자리가 비지만, 중간에 멈춘 작업은 완수로 세지 않습니다.",
     "첫 줄은 N과 0입니다. 다음 N줄은 시작 시각 s와 값 a b c입니다. 1 ≤ N ≤ 220, 0 ≤ s ≤ 10⁶입니다.",
     "서로 겹치지 않게 잡을 수 있는 최대 예약 수를 출력합니다.", "시작 시각뿐 아니라 각 예약이 끝나는 시각을 따로 계산하세요.",
     "끝나는 순으로 예약을 정렬한 뒤, 완료 시각 이후에 시작하는 최초 예약을 선택합니다. 먼저 끝나는 예약은 그 뒤의 가능성을 줄이지 않습니다. O(N log N)입니다."),
    ("sample-times", "한밤의 조도 측정점", "greedy sorting binary-search", schedules,
     "조명을 켜기로 제안된 구간 일부만 승인할 수 있습니다. 밤에 지정한 모든 측정 시각에는 승인된 조명 하나 이상이 켜져 있어야 합니다. 각 조명은 종료 시각에 꺼진 상태입니다.",
     "첫 줄은 구간 수 N과 측정점 수 K입니다. 다음 N줄은 시작 시각 s와 값 a b c, 이어 K줄은 측정 시각과 0 0 0입니다. 1 ≤ N,K ≤ 220이고 시각은 0 이상 10⁶ 이하입니다.",
     "모든 측정 시각을 덮는 최소 승인 수를 출력합니다. 덮을 수 없으면 -1입니다.", "아직 덮지 못한 첫 측정 시각에서 어떤 구간을 선택할지 정하세요.",
     "현재 첫 측정점에 이미 시작한 구간 중 끝이 가장 늦은 것을 고릅니다. 그 구간보다 짧은 선택은 뒤쪽 측정점을 더 덮을 수 없습니다. 승인한 구간 끝으로 측정점을 넘깁니다. O((N+K)log(N+K))입니다."),
    ("parallel", "공동 화로의 동시 예약", "greedy heap sorting", schedules,
     "화로의 자리 K개를 여러 도예 모임에 나눕니다. 한 모임을 승인하면 시작부터 끝 직전까지 자리 하나를 사용합니다. 승인한 모임 수를 최대로 만들되 남은 모임에는 자리를 배정하지 않습니다.",
     "첫 줄은 N K입니다. 다음 N줄은 시작 시각 s와 값 a b c입니다. 1 ≤ N ≤ 220, 1 ≤ K ≤ N+1, 0 ≤ s ≤ 10⁶입니다.",
     "최대 승인 수를 출력합니다.", "자리 한도를 넘은 순간에는 현재 수리하던 예약 중 하나만 취소하면 됩니다.",
     "시작 순으로 예약을 확인합니다. 동시에 K개를 넘으면 종료가 가장 늦은 예약을 뺍니다. 일찍 비는 자리를 남기는 교환은 이후 배정을 줄이지 않습니다. 두 힙으로 만료와 최댓값을 관리하면 O(N log N)입니다."),
    ("delays", "보관실 복구 대기표", "heap simulation sorting", dispatch,
     "보관실 복구 요청은 시각 t에 도착합니다. 처리기를 비울 때 대기 중 작업의 소요 시간이 가장 짧은 작업부터 처리합니다. 동률이면 도착이 빠른 작업, 다시 동률이면 입력 순서입니다. 시작한 작업을 중단하지 않습니다.",
     "첫 줄은 N입니다. 다음 N줄은 t a b c입니다. 1 ≤ N ≤ 280, 0 ≤ t ≤ 10⁶입니다.",
     "모든 완료 시각에서 각자 도착 시각을 뺀 값들의 합과, 가장 긴 순수 대기 시간을 출력합니다.",
     "처리할 작업이 없으면 다음 도착 시각으로 시간을 옮겨야 합니다.",
     "이벤트를 도착 순으로 정렬하고 아직 처리 전인 도착 작업을 힙에 넣습니다. 작업을 하나 처리할 때 완료 시각과 대기 시간 통계를 각각 갱신합니다. O(N log N)입니다."),
    ("drops", "새벽 배치의 납품점수", "greedy heap sorting", dispatch,
     "어느 날에 납품 후보 하나만 완료할 수 있습니다. 첫날은 1일이고 품목마다 가능한 마지막 날 t가 다릅니다. 선택한 납품 점수 합을 최대로 만들고 동률이면 납품 건수를 줄입니다.",
     "첫 줄은 N입니다. 다음 N줄은 마지막 날 t와 값 a b c입니다. 1 ≤ N ≤ 280, 0 ≤ t ≤ 10⁶입니다.",
     "최대 점수 합과 그 점수에서의 최소 납품 건수를 출력합니다.", "마감일을 넘기는 순간 어떤 품목을 포기하면 점수 손실이 가장 작나요?",
     "양수인 점수만 이른 마감부터 최소 힙에 넣습니다. 힙 크기가 현재 마감일을 넘으면 점수 최솟값을 뺍니다. 힙의 합과 크기가 결과입니다. O(N log N)입니다."),
    ("active", "수리함 제안의 교체 기록", "heap hash-map simulation", dispatch,
     "수리 제안을 추가하거나 취소할 수 있습니다. 같은 번호로 다시 제출된 제안은 이전 기록 전체를 교체합니다. 배정 명령이 들어오면 점수가 가장 큰 제안을 제거하고 실행합니다. 동률이면 번호가 가장 작고, 남은 제안이 없으면 배정을 넘깁니다.",
     "첫 줄은 명령 수 N입니다. 다음 N줄은 op id a b c입니다. op=1은 교체 또는 등록, 2는 취소, 3은 배정입니다. 1 ≤ N ≤ 280, 0 ≤ id ≤ 10⁶입니다. 취소와 배정에서 a b c는 무시합니다.",
     "실행 횟수와 실행을 마친 제안 점수의 합을 출력합니다.", "힙에 이전 제안이 남을 수 있습니다. 현재 번호별 기록과 비교해 보세요.",
     "번호별 현재 점수와 후보 힙을 함께 관리합니다. 힙 맨 앞이 현재 점수와 맞지 않으면 버립니다. 같은 점수의 오래된 항목은 결과에 영향을 주지 않으며, 실행 뒤에는 번호를 삭제합니다. O(N log N)입니다."),
    ("duration", "복제판의 장기 마감", "greedy heap sorting", frontier,
     "한 기계가 복제 주문을 처리합니다. 각 주문의 마감 시각과 실제 처리 시간이 주어지고 작업끼리 끼워 넣을 수 없습니다. 0시부터 시작해 가능한 한 많이 완료하고, 동률이면 기계의 가동 시간을 최소화합니다.",
     "첫 줄은 N입니다. 다음 N줄은 마감 t와 a b c입니다. 1 ≤ N ≤ 280, 0 ≤ t ≤ 10⁶입니다.",
     "완료한 최대 주문 수와 최소 가동 시간을 출력합니다.", "마감 위반이 생기면 완료 후보에서 가동 시간이 가장 긴 작업을 빼 보세요.",
     "마감일로 정렬하고 시간을 누적합니다. 마감을 넘을 때 최대 힙에서 가장 긴 작업을 제외합니다. 같은 개수에서 누적 시간이 작은 상태가 다음 마감에도 유리합니다. O(N log N)입니다."),
    ("fuel", "무인 카트의 교체 계획", "greedy heap", frontier,
     "무인 카트는 거리당 에너지 1을 쓰며 출발할 때 S만큼을 갖고 있습니다. 지나간 교체소에서 받은 예비 전지를 필요할 때 끼울 수 있습니다. 교체소에서 예비 전지를 하나씩만 받을 수 있고 저장량에는 제한이 없습니다.",
     "첫 줄은 교체소 수 N, 목적지 거리 D, 처음 에너지 S입니다. 다음 N줄은 위치와 a b c입니다. 위치는 오름차순이며 0 ≤ 위치 < D입니다. 1 ≤ N ≤ 280, 0 ≤ S ≤ D ≤ 10⁶입니다.",
     "목적지에 도달하는 최소 교체 횟수를 출력합니다. 불가능하면 -1입니다.", "아직 도달하지 못한 교체소의 전지는 사용할 수 없습니다.",
     "현 에너지로 도달 가능한 교체소의 예비량을 최대 힙에 넣습니다. 목표에 모자랄 때 가장 큰 예비 전지를 사용하면, 한 번의 교체로 닿는 거리가 줄지 않습니다. O(N log N)입니다."),
    ("floor", "해풍 차단막의 최소 보호량", "greedy heap parametric-search", frontier,
     "요청을 승인하면 연속한 길가 칸의 보호량이 한 칸마다 1 증가합니다. 요청은 각각 한 번만 승인하며, 승인할 수 있는 수는 K개 이하입니다. 가장 낮은 보호량을 가능한 한 끌어올립니다.",
     "첫 줄은 칸 수 N, 요청 수 M, 한도 K입니다. 다음 N줄은 초기 보호량과 0 0 0입니다. 그 뒤 M줄은 시작 칸 l과 a b c입니다. 1 ≤ N,M ≤ 250, 0 ≤ K ≤ M, 0 ≤ l < N이며 초기 보호량은 0 이상 100 이하입니다.",
     "가능한 최대의 최저 보호량을 출력합니다.", "최저 보호량 목표를 고정하면 가장 멀리 가는 요청을 고르는 문제가 됩니다.",
     "목표 높이를 이분 탐색합니다. 왼쪽부터 검사하며 부족한 곳에서 사용 가능한 요청 중 끝이 가장 먼 요청을 고릅니다. 같은 한 번으로 뒤까지 더 많이 돕는 선택입니다. O((N+M)log M log(K+1))입니다."),
)


def build():
    pack = BankPack("greedy-heap")
    for level, (key, label, tags, factory, story, inp, out, hint, explanation) in enumerate(STAGES, 1):
        for i, (policy, title, formula, _) in enumerate(POLICIES[:vocabulary_count(level)]):
            solver, oracle, cases = factory(level, i)
            if level <= 3:
                rule = f"{story}\n\n{title}을 적용합니다. 한 후보의 순증은 {formula}입니다."
            elif level <= 6:
                extra = " 상한은 하한에 범위 폭을 더한 값이며 양 끝을 허용합니다." if level == 6 else ""
                rule = f"{story}\n\n{title}에 따라 하한은 {formula}과 0 중 큰 값입니다.{extra}"
            elif level <= 9:
                rule = f"{story}\n\n{title}에서 끝 시각은 시작 시각에 1과 {formula}을 0 이상으로 제한한 값을 더한 수입니다."
            elif level == 10 or level == 13:
                rule = f"{story}\n\n{title}에 따라 소요 시간은 1에 {formula}을 0 이상으로 제한한 값을 더한 수입니다."
            elif level == 11 or level == 12:
                rule = f"{story}\n\n{title}에서 제안이나 납품의 점수는 {formula}입니다."
            elif level == 14:
                rule = f"{story}\n\n{title}에 따라 한 전지의 에너지는 {formula}과 0 중 큰 값입니다."
            else:
                rule = f"{story}\n\n{title}에서 요청의 구간 길이는 1에 {formula}을 0 이상으로 제한한 값을 더한 수입니다. 마지막 칸을 넘는 부분은 잘라냅니다."
            publish(pack, level, f"bank-greedy-{key}-{policy}", f"{label} · {title}", tags, hint, rule,
                    inp + " 모든 a b c는 0 이상 40 이하입니다.", out, hint, explanation, solver, oracle,
                    cases, large_case=lambda rng: cases(rng, 200 if level != 12 else 192))
    return pack.problems
