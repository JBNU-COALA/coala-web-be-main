from bisect import bisect_left
from collections import Counter, defaultdict
from heapq import heappop, heappush
from itertools import accumulate

from .authoring import Pack, ints, matrix

pack = Pack("simulation")


def dial(s):
    lines = matrix(s)
    _, m, forbidden = lines[0]
    x = stopped = 0
    for delta in lines[1]:
        y = (x + delta) % m
        if y == forbidden:
            stopped += 1
        else:
            x = y
    return x, stopped


pack.add("rotary-stopper", "회전 손잡이의 금지 눈금", "simulation", "순환 상태와 되돌림",
    "손잡이는 0에서 시작합니다. 명령값만큼 돌아가면 새 눈금에 닿습니다. 그 눈금이 F라면 손잡이는 직전 위치에 그대로 남습니다. 돌면서 F를 지나치는 것은 상관없습니다.",
    "첫 줄에 명령 수 N, 눈금 수 M, 금지 눈금 F가 주어집니다. 눈금 범위는 0~M−1입니다. 둘째 줄에 부호 있는 이동량 N개가 주어집니다. 1≤N≤2,000, 2≤M≤10⁹, 1≤F<M, 이동량의 절댓값≤10⁹입니다.",
    "마지막 눈금과 제자리로 돌아간 횟수를 출력하세요.", "음수 방향도 눈금 범위 안으로 보정하세요.",
    "나머지 연산으로 후보 눈금을 먼저 구합니다. 후보가 F면 횟수만 늘리고, 그 외에는 현재 눈금을 후보로 바꿉니다. 시간 O(N).", dial,
    "5 7 3\n3 -1 4 5 -9", "2 2", ["1 2 1\n-1", "4 5 2\n2 2 2 0", "4 5 3\n7 -4 0 12"])


def soil(s):
    (_, moisture, limit), *days = matrix(s)
    streak = longest = 0
    for rain, loss in days:
        moisture = max(0, moisture + rain - loss)
        streak = streak + 1 if moisture >= limit else 0
        longest = max(longest, streak)
    return moisture, longest


pack.add("roof-soil", "옥상 화분의 적정 주간", "simulation array", "누적 상태와 연속 길이 갱신",
    "옥상 화분의 매일 물 변화는 강수량에서 증발량을 뺀 값입니다. 이 값을 더해 화분의 물이 음수가 되면 0으로 기록합니다. 하루 마지막 물이 기준 이상이면 그 날을 적정일로 셉니다.",
    "첫 줄에 일수 N, 초기 물 S, 적정 기준 K가 주어집니다. 이후 N줄에 강수량과 증발량이 주어집니다. 1≤N≤2,000이며 나머지 입력은 0 이상 10⁹ 이하입니다.",
    "마지막 물의 양과 가장 길게 연속한 적정일 수를 출력하세요.", "하루의 변화량을 반영한 직후 적정 여부를 판정하세요.",
    "현재 물의 양을 먼저 갱신합니다. 기준을 만족하면 연속 길이를 하나 늘리고 아니면 0으로 바꿉니다. 현재 길이와 역대 최대를 구분합니다. 시간 O(N).", soil,
    "4 1 3\n4 2\n0 2\n6 1\n0 1", "5 2",
    ["1 0 0\n0 9", "4 0 3\n1 0\n1 0\n1 0\n1 0", "5 1 4\n5 0\n1 0\n0 9\n5 0\n0 9"])


def labels(s):
    (_, capacity), *commands = matrix(s)
    slots = set()
    refused = 0
    for op, label in commands:
        if op == 1 and label not in slots and len(slots) < capacity:
            slots.add(label)
        elif op == 2 and label in slots:
            slots.remove(label)
        else:
            refused += 1
    return len(slots), sum(slots), refused


pack.add("tag-wall", "반납 표찰을 다는 벽", "simulation hash-set", "여러 유효 조건을 사건별로 검사하기",
    "벽에 숫자 표찰을 답니다. 이미 벽에 있는 번호를 다시 달거나 공간이 가득 찬 상태에서 달 수는 없습니다. 걸려 있지 않은 표찰을 떼는 요청도 실패입니다. 실패한 요청은 벽 상태에 영향을 주지 않습니다.",
    "첫 줄에 요청 수 N과 벽 용량 C가 주어집니다. 다음 N줄에 연산과 번호가 주어집니다. 1은 달기, 2는 떼기입니다. 1≤N≤2,000, 0≤C≤N, 1≤번호≤10⁹입니다.",
    "최종 표찰 수, 최종 표찰 번호의 합, 실패한 요청 수를 출력하세요.", "용량과 번호의 존재 여부를 따로 검사하세요.",
    "현재 번호 집합을 유지합니다. 연산별로 허용 조건을 확인하고 성공할 때만 삽입 또는 삭제합니다. 해시 집합의 평균 시간 기준 O(N).", labels,
    "6 2\n1 8\n1 8\n1 3\n1 4\n2 8\n1 6", "2 9 2",
    ["2 0\n1 1\n2 1", "4 1\n2 2\n1 2\n2 2\n2 2", "4 4\n1 1000000000\n1 999999999\n1 999999998\n1 999999997"])


def gates(s):
    (_, cap), *commands = matrix(s)
    inside = waiting = missed = 0
    for arrivals, departures in commands:
        missed += max(0, departures - inside)
        inside = max(0, inside - departures)
        waiting += arrivals
        enter = min(waiting, cap - inside)
        inside += enter
        waiting -= enter
    return inside, waiting, missed


pack.add("quiet-room-door", "방음실 문 앞의 대기", "simulation", "사건 순서와 두 상태의 상호작용",
    "방음실은 비어 있고 앞에 대기자도 없습니다. 매 회차에는 먼저 안에서 요청된 수만큼 퇴실시키고, 퇴실 인원이 부족하면 차이를 기록합니다. 이어 새 방문객이 대기열에 합류합니다. 그 뒤 빈 자리만큼 대기자가 입실합니다.",
    "첫 줄에 회차 수 N과 방 인원 한도 C가 주어집니다. 다음 N줄씩 새 방문객 수와 요청 퇴실 인원이 주어집니다. 1≤N≤2,000이며 인원은 0 이상 10⁹ 이하입니다.",
    "마지막 실내 인원, 대기 인원, 충족하지 못한 퇴실 인원의 총합을 출력하세요.", "이번에 입실한 방문객은 이번 회차의 퇴실 대상이 아닙니다.",
    "실내와 대기 인원을 따로 보관합니다. 퇴실, 합류, 입실을 세 단계로 나누며 갱신합니다. 누적값에 64비트 정수가 필요할 수 있습니다. 시간 O(N).", gates,
    "3 3\n4 2\n2 2\n0 4", "1 0 3",
    ["1 0\n5 1", "3 2\n2 0\n1 0\n1 2", "4 1\n2 1\n0 2\n0 2\n0 2"])


def meters(s):
    _, k, *flat = ints(s)
    current = Counter()
    doubled = Counter()
    for device, delta in zip(flat[::2], flat[1::2]):
        current[device] = max(0, current[device] + delta)
        if current[device] >= k:
            doubled[device] += 1
            current[device] -= k
    return sum(doubled.values()), sum(current.values())


pack.add("meter-reset", "독립 계량기의 경보 기록", "simulation hash-map", "독립 장치 상태와 발동 뒤 잔여량",
    "계량기마다 값이 0에서 시작합니다. 기록이 오면 해당 계량기만 변화량을 더하고 음수가 되면 0으로 바꿉니다. 갱신 후 값이 K 이상이면 경보가 한 번 울리고 K를 뺍니다. 한 기록에서 경보는 한 번만 울립니다.",
    "첫 줄에 기록 수 N과 K, 다음 N줄에 계량기 번호와 변화량이 주어집니다. 1≤N≤2,000, 1≤K, 번호≤10⁹, 변화량의 절댓값≤10⁹입니다.",
    "경보 총횟수와 마지막 계량기 값의 합을 출력하세요.", "변화량이 큰 기록도 경보 판정은 한 번입니다.",
    "계량기 번호를 키로 상태를 관리합니다. 갱신 후 기준을 넘은 경우 전체 횟수를 늘리고 해당 계량기에서 K를 뺍니다. 해시 맵으로 평균 O(N).", meters,
    "5 5\n1 12\n2 4\n1 -1\n3 -9\n2 1", "3 1",
    ["1 1\n99 12", "3 4\n1 12\n2 -3\n1 0", "4 5\n1 5\n1 5\n2 5\n2 -3"])


def cranes(s):
    events = [(t, priority, boxes) for t, priority, boxes in matrix(s)[1:]]
    stock = rejected = peak = 0
    for _, op, x in sorted(events):
        if op == 0:
            real = min(stock, x)
            stock -= real
            rejected += x - real
        else:
            stock += x
            peak = max(peak, stock)
    return peak, rejected


pack.add("crane-timeline", "하역장의 뒤섞인 작업표", "sorting event-sweep simulation", "동시 사건의 우선순위를 포함해 정렬",
    "하역장은 처음에 비어 있습니다. 작업표는 시간순이 아닙니다. 같은 시각에는 반출부터 처리한 뒤 전부 반입합니다. 반출할 짐이 모자라면 있는 양만 반출하고 부족량은 다음 작업에 넘어가지 않습니다.",
    "첫 줄에 작업 수 N이 주어집니다. 이어 N줄에 시각 t, 연산 종류, 짐 수가 주어집니다. 0은 반출, 1은 반입입니다. 1≤N≤2,000이며 시각과 짐 수는 0 이상 10⁹ 이하입니다.",
    "역대 최대 적재량과 반출 부족량의 합을 출력하세요.", "같은 시각 안에서 작업 종류까지 비교 기준에 넣으세요.",
    "시각을 첫 키, 종류를 둘째 키로 정렬합니다. 같은 종류끼리는 어떤 순서로 처리해도 전체 결과가 같습니다. 시간 O(N log N).", cranes,
    "5\n7 1 8\n1 1 5\n7 0 7\n7 0 3\n9 0 2", "8 5",
    ["1\n0 0 6", "3\n2 0 4\n2 1 3\n2 1 4", "4\n0 1 5\n1 1 7\n0 0 3\n2 0 1"])


def stamps(s):
    (_, lifetime), *commands = matrix(s)
    expires = {}
    answer = 0
    for t, op, person in commands:
        if op == 1:
            expires[person] = t + lifetime
        elif expires.pop(person, -1) > t:
            answer += 1
    return answer


pack.add("vanishing-stamp", "사라지는 잉크 도장", "simulation hash-map", "개별 만료 경계와 소모 연산",
    "발급 요청은 이용자에게 시각 t부터 t+K 직전까지 유효한 도장 한 장을 부여합니다. 이미 발급한 도장이 있으면 새 것으로 교체합니다. 제시 요청은 유효한 도장을 한 장 소모하면 성공하며, 만료 경계인 t+K에 제시하면 실패합니다.",
    "첫 줄에 요청 수 N과 수명 K, 이어 N줄에 시각 t, 연산, 이용자 번호가 주어집니다. 1은 발급, 2는 제시입니다. 시각은 비감소하며, 같은 시각은 입력 순서입니다. 1≤N≤2,000, 1≤K≤10⁹, 0≤t≤10⁹, 1≤번호≤10⁹입니다.",
    "성공한 제시 횟수를 출력하세요.", "발급 시각 대신 만료 시각을 저장하면 비교가 한 번입니다.",
    "이용자별 만료 시각을 덮어씁니다. 제시할 때 항목을 지우고 종료 시각보다 엄격히 이른지를 비교합니다. 해시 맵으로 평균 O(N).", stamps,
    "6 3\n0 1 7\n1 1 8\n3 2 7\n3 2 8\n3 2 8\n3 2 4", "1",
    ["1 10\n0 2 1", "3 1\n1 1 5\n1 2 5\n1 2 5", "4 3\n0 1 2\n2 1 2\n3 2 2\n3 2 2"])


def charging(s):
    _, capacity, *raw = ints(s)
    stations = []
    last = 0
    longest = 0
    for t, duration in sorted(zip(raw[::2], raw[1::2])):
        if len(stations) == capacity:
            t0 = heappop(stations)
        else:
            t0 = 0
        start = max(t,t0)
        finish = start + duration
        heappush(stations, finish)
        last = max(last, finish)
        longest = max(longest, start-t)
    return last, longest


pack.add("charging-docks", "이동 배터리의 충전 접수", "simulation heap", "여러 설비의 가용 시각을 우선순위로 관리",
    "충전기에 배터리를 꽂으면 정해진 시간 뒤에 자동으로 반납됩니다. 모두 사용 중이면 가장 먼저 비는 충전기에서 시작합니다. 접수 시각이 같으면 필요한 충전 시간이 짧은 배터리부터 처리합니다.",
    "첫 줄에 배터리 수 N과 충전기 수 C가 주어집니다. 다음 N줄에 시각과 충전 시간이 순서 없이 주어집니다. 1≤C≤N≤2,000, 0≤시각≤10⁹, 1≤충전 시간≤10⁹입니다.",
    "가장 늦은 반납 시각과 배터리 한 개의 최장 대기 시간을 출력하세요.", "접수 순서와 충전기가 비는 순서를 각각 관리하세요.",
    "접수 시각, 충전 시간 순으로 정렬합니다. 빈 충전기가 더 없다면 힙에서 가장 이른 완료를 꺼냅니다. 시작 시각은 접수 시각과 그 완료 시각 중 큰 값입니다. 시간 O(N log N).", charging,
    "4 2\n0 6\n0 2\n2 5\n3 2", "8 3",
    ["1 1\n6 4", "3 3\n0 7\n1 2\n0 3", "4 1\n5 3\n0 4\n0 1\n1 4"])


def hall(s):
    (_, cap), *data = matrix(s)
    events = []
    for t, dur, group in data:
        events.extend([(t, 1, group), (t+dur, 0, group)])
    room = lost = minutes = 0
    prev = 0
    for t, enters, count in sorted(events):
        if room >= cap:
            minutes += t - prev
        prev = t
        room += count if enters else -count
        if enters:
            lost = max(lost, room - cap)
    return minutes, lost


pack.add("safe-gallery", "수장고의 밀집 시간 계측", "event-sweep sorting simulation", "경계 시각과 시간 폭을 동시에 처리",
    "팀마다 입실해 일정 시간 머뭅니다. 입실 시각은 포함하고 퇴실 시각은 포함하지 않습니다. 같은 시각에 나가는 사람은 들어오는 사람과 겹치지 않습니다. 관리는 입실을 제한하지 않고 권장 인원 이상인 시간과 최대 초과 인원을 기록합니다.",
    "첫 줄에 팀 수 N과 권장 인원 K, 이어 N줄에 입실 시각 t, 체류 시간 d, 팀원 수 w가 주어집니다. 1≤N≤2,000, 1≤K,d,w≤10⁹, 0≤t≤10⁹입니다.",
    "K명 이상이 머문 시간의 총합과 최대 초과 인원을 출력하세요. 초과한 적이 없으면 둘째 값은 0입니다.", "사건 사이에는 인원수가 변하지 않습니다.",
    "각 팀을 시작과 끝 사건으로 나눕니다. 다음 사건 직전까지 지난 인원이 K 이상이었다면 시간 차를 더합니다. 끝 사건을 먼저 처리하면 같은 시각의 거짓 중첩을 피할 수 있습니다. 시간 O(N log N).", hall,
    "3 3\n0 3 2\n1 3 2\n4 2 3", "4 1",
    ["1 2\n0 1 1", "2 2\n1 2 2\n3 3 3", "4 5\n6 3 1\n0 1 6\n0 1 7\n1 3 4"])


def shuttle(s):
    (_, _), *data = matrix(s)
    phases, goals = data[:-1], data[-1]
    amount = list(accumulate(w for _,w in phases))
    time = list(accumulate(t for t,_ in phases))
    answers=[]
    for goal in goals:
        rounds=(goal-1)//amount[-1]
        remaining=goal-rounds*amount[-1]
        finish=bisect_left(amount,remaining)
        answers.append(rounds*time[-1]+time[finish])
    return answers


pack.add("tide-mill", "조력 실험기의 반복 공정", "simulation cycle-skipping binary-search prefix-sum", "반복을 건너뛴 뒤 생산 정체까지 포함한 최초 시각",
    "실험기는 단계 목록을 끝없이 반복합니다. 한 단계가 끝나는 순간에만 완성품을 기록합니다. 실험 보고서의 목표량들은 나열 순서와 무관하게 처음 전원을 켠 시점부터 각각 계산합니다.",
    "첫 줄에 단계 수 N과 질의 수 Q, 다음 N줄에 단계 길이와 완성량, 마지막 줄에 목표량 Q개가 주어집니다. 1≤N,Q≤1,000, 1≤목표량≤10¹⁵, 1≤길이≤100, 0≤완성량≤10⁹입니다. 한 주기의 완성량 합은 양수입니다.",
    "각 목표량 이상을 처음 완성한 시각을 질의 순서대로 출력하세요.", "목표를 이미 달성한 주기까지 건너뛰면 앞 시점을 놓칩니다. 주기 안에서도 같은 생산량에 해당하는 단계가 여러 개일 수 있습니다.",
    "한 주기의 생산량을 W로 두고 목표 G마다 (G−1)//W주기를 건너뜁니다. 남은 목표 이상이 처음 나오는 누적 생산량의 하한을 찾아 그 단계까지의 시간을 더합니다. O(N+Q log N).", shuttle,
    "3 4\n2 0\n5 4\n1 3\n10 4 7 8", "15 7 8 15",
    ["1 1\n100 1\n1000000000000000", "3 2\n2 7\n2 0\n3 0\n7 8", "3 2\n8 0\n1 8\n9 0\n8 9"])


def cabinets(s):
    (_, nops), *data = matrix(s)
    state = defaultdict(int)
    peak = 0
    # Sum all simultaneous transfers before applying a nonnegative floor.
    events = sorted(data)
    group = Counter()
    now = events[0][0]
    for t, at, delta in events + [(10**12, 0, 0)]:
        if t != now:
            for key, amount in group.items():
                state[key] = max(0, state[key] + amount)
                peak = max(peak, state[key])
            group.clear()
            now = t
        group[at] += delta
    return sum(state.values()), peak


pack.add("warehouse-snapshot", "창고 센서의 동시 보정", "event-sweep hash-map simulation", "동시 갱신을 집계해 희소 상태에 적용",
    "창고 센서는 나중에 합쳐지는 보정 기록을 보냅니다. 같은 시간 같은 칸에 도착한 보정량은 합쳐서 한 번만 적용합니다. 음수가 되면 0으로 보정합니다. 기록이 아예 없는 칸의 수량은 계속 0입니다.",
    "첫 줄에 칸 수 C와 기록 수 N이 주어집니다. 다음 N줄에 시각, 칸 번호, 보정량이 순서 없이 주어집니다. 1≤C≤10⁹, 1≤N≤2,000, 0≤시각≤10⁹, 1≤칸≤C, 보정량의 절댓값≤10⁹입니다.",
    "마지막 모든 칸 수량의 합과 보정이 끝난 시점들에서 한 칸에 저장됐던 역대 최댓값을 출력하세요.", "같은 시각 묶음의 보정량을 모두 더하기 전에는 음수 보정을 하지 마세요.",
    "시각별로 정렬하고 같은 시각에서 칸마다 보정량을 누적합니다. 그 묶음이 끝날 때만 칸 상태에 적용합니다. 해시 맵으로 기록된 칸만 관리합니다. 시간 O(N log N).", cabinets,
    "3 5\n2 1 5\n1 1 -6\n1 1 3\n1 2 2\n2 1 -2", "5 3",
    ["999999999 1\n0 999999999 -7", "2 4\n1 1 8\n1 1 -8\n2 1 2\n2 2 5", "1 3\n3 1 -7\n1 1 10\n2 1 4"])


def parcels(s):
    _, *events = matrix(s)
    current = {}
    expiry = []
    received = maximum = 0
    for i,(t, op, parcel, lifetime) in enumerate(events):
        while expiry and expiry[0][0] <= t:
            _, generation, key = heappop(expiry)
            if current.get(key) == generation:
                del current[key]
        if op == 1:
            current[parcel] = i
            heappush(expiry,(t+lifetime,i,parcel))
        elif parcel in current:
            del current[parcel]
            received += 1
        maximum = max(maximum,len(current))
    return received, maximum


pack.add("parcel-reissue", "공방 택배의 보관 기한 연장", "simulation heap hash-map", "지연 사건과 현재 세대의 일치 검사",
    "택배를 접수할 때 물건마다 보관 시간을 정합니다. 번호가 같으면 새 택배로 교체하며 보관 기한도 다시 정합니다. 수령은 해당 번호가 아직 보관 중일 때만 성공합니다. 매 사건 직전, 그 시각까지 기한이 끝난 물건을 모두 내보냅니다.",
    "첫 줄에 사건 수 N, 다음 N줄에 시각 t, 연산, 택배 번호, 보관 시간 K가 주어집니다. 1은 접수이며 1≤K≤10⁹, 2는 수령이며 K=0입니다. 시각은 비감소하며 같은 시각은 입력 순서입니다. 1≤N≤2,000, 1≤번호≤10⁹, 0≤t≤10⁹입니다.",
    "수령 성공 횟수와 어느 사건 직후라도 동시에 보관했던 최대 택배 수를 출력하세요.", "이전 택배의 만료 알림이 같은 번호의 새 물건을 지우면 안 됩니다.",
    "만료 시각, 접수 순번, 번호를 최소 힙에 담습니다. 힙의 오래된 기록은 현재 접수 순번과 일치할 때만 맵에서 지웁니다. 수령도 맵을 갱신하며 힙은 건드리지 않습니다. 각 사건을 최대 한 번 넣고 빼므로 시간 O(N log N).", parcels,
    "6\n0 1 3 4\n1 1 8 3\n2 1 3 8\n4 2 3 0\n5 2 8 0\n6 2 3 0", "1 2",
    ["1\n8 2 7 0", "4\n1 1 6 2\n1 2 6 0\n2 1 6 6\n3 2 6 0",
     "5\n0 1 1 9\n0 1 2 1\n1 1 2 1\n1 1 3 1\n1 2 1 0", "5\n0 1 3 100\n1 1 3 1\n2 1 4 2\n2 2 3 0\n3 2 4 0"])
