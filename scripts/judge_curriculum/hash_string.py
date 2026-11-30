from collections import Counter, defaultdict, deque

from .authoring import Pack, ints

pack = Pack("hash-string")


def marks(s):
    values = s.split()[1:]
    last = {}
    count = maximum = 0
    for i, x in enumerate(values):
        if x in last:
            count += 1
            maximum = max(maximum, i-last[x])
        last[x] = i
    return count, maximum


pack.add("repeated-seal", "흔적을 남긴 봉인 표식", "hash-map frequency", "키마다 직전 위치 기억하기",
    "봉인 표식을 차례대로 확인합니다. 같은 표식이 앞에 이미 있었다면 재등장으로 셉니다. 재등장 거리는 바로 앞에서 같은 표식이 찍힌 자리와 현재 자리의 차이입니다.",
    "첫 줄에 N, 둘째 줄에 표식 N개가 주어집니다. 1≤N≤3,000이며 표식은 길이 1~6의 영문 소문자입니다.",
    "재등장 횟수와 그 거리의 최댓값을 출력하세요. 재등장이 없으면 0 0을 출력하세요.",
    "첫 위치와 마지막 위치 중 무엇이 필요한지 구분하세요.", "각 표식을 본 직후 위치를 덮어씁니다. 갱신 전의 위치로 간격을 계산합니다. 평균 O(N).", marks,
    "7\nab xy ab zz ab xy ab", "4 4",
    ["1\nq", "4\nz z z z", "4\nm n o m"])


def ribbon(s):
    a,b = s.split()
    best = run = mismatches = 0
    for x,y in zip(a,b):
        if x == y or x == "?" or y == "?":
            run += 1
            best = max(best,run)
        else:
            mismatches += 1
            run = 0
    return mismatches,best


pack.add("ribbon-proof", "쌍으로 온 리본 교정지", "string-parsing array", "조건부 문자 비교와 일치 구간 세기",
    "두 리본의 같은 위치를 비교합니다. 글자가 같거나 둘 중 하나라도 물음표이면 호환됩니다. 물음표마다 서로 다른 글자를 뜻해도 됩니다.",
    "두 줄에 같은 길이 N인 리본 문자열이 하나씩 주어집니다. 문자는 영문 소문자 또는 ?이며 1≤N≤12,000입니다.",
    "호환되지 않는 칸 수와 호환이 끊기지 않는 최장 연속 구간 길이를 출력하세요.",
    "물음표가 있는 칸의 선택은 다른 칸에 영향을 주지 않습니다.", "같은 위치끼리 호환 여부를 판정합니다. 호환이면 현재 길이를 늘리고 아니면 길이를 0으로 되돌립니다. O(N).", ribbon,
    "ab?z?c\naxbzbd", "2 3",
    ["a\nb", "?\nz", "aaa???\n??abbb"])


def pin(s):
    k,a = s.split()
    k = int(k)
    at = Counter(a[i:i+k] for i in range(len(a)-k+1))
    word = min(at, key=lambda p:(-at[p],p))
    return word, at[word]


pack.add("tagline-fragments", "프로젝터 자막의 반복 조각", "hash-map frequency", "겹치는 짧은 부분 문자열의 빈도와 동률",
    "자막 안에서 정확히 K글자로 연속한 모든 조각을 뽑습니다. 같은 조각이 겹쳐 등장해도 시작 위치가 다르면 별개로 셉니다. 최빈 조각이 여러 개면 사전순으로 첫 조각을 고릅니다.",
    "첫 줄에 K, 둘째 줄에 길이 N인 영문 소문자 자막이 주어집니다. 1≤K≤min(8,N), 1≤N≤10,000입니다.",
    "가장 자주 등장한 조각과 등장 횟수를 출력하세요.",
    "한 칸씩 옮기면서 K글자를 키로 저장하세요.", "조각마다 횟수를 해시 맵에 더합니다. 최대 횟수와 사전순 동률 조건으로 키를 순회합니다. 평균 O(NK).", pin,
    "2\nbababac", "ba 3",
    ["1\ndbcb", "4\naaaa", "2\nazby", "8\n"+"ab"*5000])


def badge(s):
    k, _, *a = s.split()
    k = int(k)
    groups = defaultdict(set)
    for word in a:
        groups[word[:k]].add(word[k:])
    key = min(groups,key=lambda key:(-len(groups[key]),key))
    return key, len(groups[key])


pack.add("badge-family", "입장 배지의 글자 묶음", "hash-map hash-set string-parsing", "접두어별 고유한 접미어 집합",
    "배지 코드는 앞 K글자가 계열명이고 나머지가 개인 표식입니다. 같은 계열에서 같은 개인 표식이 거듭 나타나도 한 명입니다. 가장 사람이 많은 계열을 찾으세요.",
    "첫 줄에 K와 코드 수 N, 둘째 줄에 코드 N개가 주어집니다. 1≤K≤5, 1≤N≤1,000이고 각 코드는 길이 K+1~8의 영문 소문자입니다.",
    "최대 인원 계열명과 인원 수를 출력하세요. 동률이면 계열명이 사전순으로 작은 것을 고릅니다.",
    "계열표와 계열 내부 개인 표식 집합을 따로 둡니다.", "코드를 K번째에서 잘라 맵의 키와 집합의 원소로 씁니다. 집합 크기의 최대를 고릅니다. 최대 코드 길이 L에서 평균 O(NL).", badge,
    "2 6\nabx abx aby cdx cdz cda", "cd 3",
    ["1 1\nab", "1 5\nba bb aa ab ab", "2 4\nxyabc xyab xzac xzab"])


def reflected(s):
    _, *a = s.split()
    groups = Counter(min(word,word[::-1]) for word in a)
    return len(groups), sum(n*(n-1)//2 for n in groups.values())


pack.add("mirror-shelf", "거울 서가의 통행 암호", "hash-map string-parsing", "대칭이 있는 표기의 대표값",
    "서가 입구의 암호 글줄은 반대편에서 보면 순서가 뒤집힙니다. 두 표기는 그대로 같거나 하나를 뒤집어 같다면 같은 암호입니다. 어떤 두 입구가 같은 암호인지도 셉니다.",
    "첫 줄에 입구 수 N, 둘째 줄에 암호 N개가 주어집니다. 1≤N≤2,000이며 암호는 길이 1~10의 영문 소문자입니다.",
    "서로 다른 암호 수와 같은 암호를 쓰는 두 입구의 쌍 수를 출력하세요. 순서만 다른 쌍은 한 번 셉니다.",
    "글줄과 뒤집은 글줄 중 사전순으로 앞선 쪽을 대표값으로 삼으세요.",
    "어느 방향으로 읽더라도 두 후보 집합이 같으므로 대표값도 같습니다. 빈도가 f이면 그 그룹은 f(f−1)/2쌍을 만듭니다. 평균 O(NL).", reflected,
    "6\ncat tac aba aba act dog", "4 2",
    ["1\nx", "3\nab ba ab", "4\nxyz zyx xzy yzx"])


def rhythm(s):
    _, *a = s.split()
    patterns = Counter()
    for word in a:
        seen = {}
        key = tuple(seen.setdefault(c,len(seen)) for c in word)
        patterns[key] += 1
    return max(patterns.values())


pack.add("typewriter-rhythm", "타자기의 낯선 자판 배열", "hash-map string-parsing", "첫 등장 순번으로 반복 구조 정규화",
    "타자기마다 키에 적힌 문자가 달라 같은 손놀림을 서로 다른 글줄로 옮깁니다. 두 글줄의 길이가 같고 어느 두 위치의 글자가 같다는 관계가 양쪽에서 모두 같으면 같은 손놀림입니다.",
    "첫 줄에 N, 둘째 줄에 글줄 N개가 주어집니다. 1≤N≤2,000이고 각 글줄은 길이 1~10의 영문 소문자입니다.",
    "하나의 손놀림으로 설명할 수 있는 글줄 수의 최댓값을 출력하세요.",
    "글줄에서 처음 본 문자를 없던 번호로 바꾸세요.",
    "첫 등장 순서대로 0, 1, …를 부여한 번호열이 같은지를 비교합니다. 글자 이름이 달라도 같은 위치 관계라면 번호열이 일치합니다. 평균 O(NL).", rhythm,
    "6\naba xyzm mim bbc pqp fff", "3",
    ["1\nab", "3\na b c", "5\nxyyx sffs twww abab hhh"])


def aliases(s):
    _, *commands = s.splitlines()
    frequencies = Counter()
    result = []
    for raw in commands:
        op, a, b = raw.split()
        key = (a,b)
        if op == "+":
            frequencies[key] += 1
        elif op == "-":
            frequencies[key] = max(0, frequencies[key]-1)
        else:
            result.append(str(frequencies[key]-frequencies[b,a]))
    return "\n".join(result)


pack.add("coded-traffic", "두 호출 부호 사이의 통화 장부", "hash-map frequency", "순서 있는 복합 키를 상태 변화와 함께 사용",
    "관제는 보낸 쪽과 받은 쪽을 구별해 미확인 통화 횟수를 기록합니다. +는 방향 통화를 하나 추가하고, -는 해당 방향만 하나 확인 처리합니다. 없을 때 확인 처리를 해도 0입니다. ?는 한 방향에서 반대 방향의 횟수를 뺀 값을 묻습니다.",
    "첫 줄에 명령 수 N, 다음 N줄에 연산과 서로 다른 호출 부호 두 개가 주어집니다. 1≤N≤2,000, 부호는 길이 1~5의 영문 소문자이고 ?가 하나 이상 있습니다.",
    "각 질의의 부호 있는 차이를 한 줄에 하나씩 출력하세요.",
    "문자열을 단순히 이어 붙이면 (a, bc)와 (ab, c)가 겹칠 수 있습니다.", "순서가 있는 두 값의 쌍을 해시 키로 사용합니다. 질의에는 순방향과 역방향을 각각 찾아 뺍니다. 평균 O(NL).", aliases,
    "6\n+ a bc\n+ b a\n? a b\n- a b\n? a bc\n? ab c", "-1\n1\n0",
    ["1\n? x y", "4\n+ a b\n- a b\n- a b\n? a b", "5\n+ a b\n+ b a\n+ a b\n? a b\n? b a"])


def transcripts(s):
    lines = s.splitlines()
    n, _ = ints(lines[0])
    root = {}
    for word in lines[1:n+1]:
        node = root
        for c in word:
            node = node.setdefault(c, {})
            node[None] = node.get(None,0)+1
    out = []
    for q in lines[n+1:]:
        node = root
        last = size = 0
        for i,c in enumerate(q,1):
            if c not in node:
                break
            node = node[c]
            last, size = i,node[None]
        out.append(f"{last} {size}")
    return "\n".join(out)


pack.add("archive-finder", "음성 기록의 가장 긴 자동완성", "trie string-parsing", "접두어 깊이와 서브트리 통과 빈도",
    "검색 문장을 앞에서부터 읽습니다. 보관 제목 하나 이상이 그 문장의 접두어로 시작하는 동안 더 입력할 수 있습니다. 읽을 수 있었던 최장 길이에서 후보 제목이 몇 개였는지 표시합니다. 중복 제목은 개별 기록입니다.",
    "첫 줄에 제목 수 N과 질의 수 Q, 다음 N줄에 제목, 이후 Q줄에 질의가 주어집니다. 1≤N,Q≤1,000이며 모든 문자열은 길이 1~12의 영문 소문자입니다.",
    "질의마다 유효한 최대 접두어 길이와 그때 후보 수를 출력하세요. 한 글자도 유효하지 않으면 0 0입니다.",
    "트라이에 제목을 넣으면서 노드가 몇 번 통과되었는지 셀 수 있습니다.",
    "제목을 삽입할 때 지난 각 노드에 통과 횟수를 더합니다. 질의는 글자 방향으로 계속 이동하고 마지막 유효 노드의 깊이와 통과 수를 반환합니다. 시간은 입력 문자열 길이의 합에 비례합니다.", transcripts,
    "4 3\nare\nart\nart\nax\nartist\narc\nz", "3 2\n2 3\n0 0",
    ["1 1\nx\nx", "3 2\na\naa\naaa\naaaa\nab", "2 2\nxyz\nxyz\nxy\nxz"])


def occurrences(a, pattern):
    pi = [0]*len(pattern)
    length = 0
    for i in range(1,len(pattern)):
        while length and pattern[length]!=pattern[i]:
            length = pi[length-1]
        if pattern[length]==pattern[i]:
            length += 1
        pi[i] = length
    length = 0
    for i,c in enumerate(a):
        while length and pattern[length]!=c:
            length = pi[length-1]
        if pattern[length]==c:
            length += 1
        if length==len(pattern):
            yield i-length+1
            length = pi[length-1]


def watermark(s):
    a,p,k = s.split()
    k = int(k)
    positions = list(occurrences(a,p))
    count = 0
    j = 0
    for i,x in enumerate(positions):
        while positions[j]+k < x:
            j += 1
        count += i-j
    return count


pack.add("watermark-pairs", "두 번 도착한 음원 워터마크", "kmp two-pointers", "문자열 일치 지점과 거리 제한 쌍",
    "음원에서 같은 워터마크가 여러 번 시작됩니다. 시작 지점이 다른 두 검출 위치를 잡았을 때, 시작점 사이가 K칸 이하인 순서 없는 쌍을 셉니다. 검출 구간이 겹쳐도 인정합니다.",
    "첫 줄에 길이 N의 음원 코드, 둘째 줄에 길이 M의 워터마크, 셋째 줄에 K가 주어집니다. 두 문자열은 영문 소문자이며 1≤N≤16,000, 1≤M≤4,000, 0≤K≤N입니다.",
    "조건에 맞는 두 검출 위치 쌍의 수를 출력하세요.",
    "일치의 시작점만 모은 다음 움직이는 왼쪽 경계를 쓰세요.",
    "KMP에서 한 번 일치해도 실패 함수로 다음 겹침을 이어갑니다. 시작점이 오름차순으로 모이므로 각 오른쪽 위치에서 간격이 K를 넘는 왼쪽 위치만 제외합니다. O(N+M).", watermark,
    "abababa\naba\n2", "2",
    ["a\na\n0", "aaaaaa\naa\n3", "abc\nzz\n2", "a"*12000+"\n"+"a"*3000+"\n4000"])


def cribs(s):
    pattern, records = s.split()
    combined = pattern + "#" + records
    z = [0]*len(combined)
    l = r = 0
    for i in range(1,len(combined)):
        if i<r:
            z[i] = min(r-i,z[i-l])
        while i+z[i]<len(combined) and combined[z[i]]==combined[i+z[i]]:
            z[i] += 1
        if i+z[i]>r:
            l,r=i,i+z[i]
    values = z[len(pattern)+1:]
    longest = max(values)
    return longest, values.count(longest)


pack.add("chorus-cues", "합창 리허설의 앞부분 단서", "z-function string-parsing", "모든 위치의 접두 일치 길이를 한 번에 계산",
    "연습 신호와 녹음 코드가 있습니다. 녹음의 시작 위치 하나를 고르고 거기서부터 신호 앞부분을 얼마나 길게 따라가는지 셉니다. 녹음이 끝나는 곳에서도 일치가 끝납니다.",
    "첫 줄에 신호, 둘째 줄에 녹음 코드가 주어집니다. 영문 소문자 문자열이며 각 길이는 1~12,000입니다.",
    "가능한 최장 일치 길이와 그 길이를 얻는 녹음 시작 위치의 수를 출력하세요. 일치가 전혀 없으면 녹음의 모든 시작 위치를 셉니다.",
    "신호와 녹음 사이에 입력에 없는 구분자를 넣어 Z 값을 구하세요.",
    "신호#녹음의 Z 값을 구합니다. 녹음 위치에 해당하는 Z 값만 모으면 비교하는 접두어는 항상 신호로 시작하고 신호보다 길어질 수 없습니다. O(N+M).", cribs,
    "aaaaab\naaaacaaaaa", "5 1",
    ["x\nyyy", "ab\nababab", "abcdef\nabc", "a"*12000+"\n"+"a"*11999+"b"])


def masks(s):
    lines = s.splitlines()
    words, stream = lines[1:-1], lines[-1]
    edges = [{}]
    failure, hits = [0],[0]
    for word in words:
        node = 0
        for c in word:
            if c not in edges[node]:
                edges[node][c] = len(edges)
                edges.append({})
                failure.append(0)
                hits.append(0)
            node = edges[node][c]
        hits[node]+=1
    q = deque(edges[0].values())
    while q:
        node = q.popleft()
        hits[node]+=hits[failure[node]]
        for c,dest in edges[node].items():
            f = failure[node]
            while f and c not in edges[f]:
                f = failure[f]
            failure[dest]=edges[f].get(c,0)
            q.append(dest)
    node = qualifying = total = 0
    for c in stream:
        while node and c not in edges[node]:
            node = failure[node]
        node=edges[node].get(c,0)
        qualifying+=hits[node]>0
        total+=hits[node]
    return qualifying,total


pack.add("caption-alerts", "생방송 자막 알림의 종료점", "aho-corasick trie queue", "여러 패턴의 종료점 수와 일치 횟수 분리",
    "경보 사전에 있는 하나 이상의 표현이 끝나는 자막 위치에는 표시를 남깁니다. 한 위치에서 여러 표현이 동시에 끝나면 표시는 하나만 남기되 총 검출 건수에는 각각 더합니다. 동일한 표현이 여러 사전 행에 있으면 각 행이 독립된 경보입니다.",
    "첫 줄에 사전 크기 N, 다음 N줄에 표현, 마지막 줄에 자막이 주어집니다. 모두 영문 소문자입니다. 1≤N≤1,000, 표현 하나의 길이는 1~15, 자막 길이는 1~10,000입니다.",
    "표시한 위치 수와 총 검출 건수를 출력하세요.",
    "실패 링크에서 끝난 패턴도 같은 위치의 검출입니다.",
    "아호 코라식 트라이를 만들고 실패 링크를 BFS로 구합니다. 각 상태에 해당 접미어에서 끝나는 패턴의 수를 누적합니다. 자막을 한 번 읽으며 그 수와 0보다 큰지를 각각 합산합니다.", masks,
    "4\na\nba\naba\na\nababa", "3 10",
    ["1\nz\naaa", "3\na\naa\naaa\naaaa", "2\nab\nb\nabab", "5\na\naa\naaa\naaaa\naaaaa\n"+"a"*10000])


def signature(s):
    a = s.strip()
    n = len(a)
    sa = list(range(n))
    ranks = [ord(c) for c in a]
    k = 1
    while k<n:
        key=lambda i:(ranks[i],ranks[i+k] if i+k<n else -1)
        sa.sort(key=key)
        nxt=[0]*n
        for a0,b in zip(sa,sa[1:]):
            nxt[b]=nxt[a0]+(key(a0)!=key(b))
        ranks=nxt
        if ranks[sa[-1]]==n-1:
            break
        k*=2
    rank=[0]*n
    for i,j in enumerate(sa):
        rank[j]=i
    h=0
    length=0
    best_rank=n
    for i in range(n):
        j=rank[i]
        if j==0:
            h=0
            continue
        prev=sa[j-1]
        while i+h<n and prev+h<n and a[i+h]==a[prev+h]:
            h+=1
        if (i-prev)%2 and h and (h>length or (h==length and j<best_rank)):
            length=h
            best_rank=j
        h=max(h-1,0)
    if not length:
        return "0 -"
    first=sa[best_rank]
    return f"{length} {a[first:first+length]}"


def signature_oracle(s):
    a=s.strip()
    if len(a)>60:
        return None
    good=[a[i:j] for i in range(len(a)) for j in range(i+1,len(a)+1)
          if any(a.startswith(a[i:j],other) for other in range(i+1,len(a),2))]
    p=min(good,key=lambda item:(-len(item),item),default="")
    return f"{len(p)} {p or '-'}"


pack.add("signal-identical", "동판의 겹쳐 새긴 서명", "suffix-array string-parsing", "인접 접미사에서 출발 칸 부류가 교차하는 경계 찾기",
    "동판은 홀수 칸과 짝수 칸을 번갈아 다른 도구로 새깁니다. 서로 다른 도구로 시작하고 완전히 같은 글자로 이어지는 서명 두 개를 찾습니다. 두 서명이 서로 겹쳐도 됩니다. 여러 최장 서명이 있으면 사전순으로 앞서는 것을 고릅니다.",
    "길이 N인 영문 소문자 글줄이 한 줄에 주어집니다. 1≤N≤12,000입니다.",
    "가장 긴 반복 서명의 길이와 그 서명을 출력하세요. 없으면 0 -를 출력하세요.",
    "접미사를 사전순으로 세우면 공통 접두어를 공유하는 접미사들이 모입니다.",
    "배증법으로 접미사 배열을 만들고 인접 LCP를 계산합니다. 같은 접두어를 공유하는 연속 구간에 홀수·짝수 위치가 둘 다 있으면 인접한 두 접미사의 홀짝이 다른 경계가 적어도 하나 있습니다. 그 경계들의 최대 LCP만 고릅니다. 비교 정렬 배증은 O(N log²N).", signature,
    "cabbacabb", "4 cabb", ["x", "abcdef", "zzzz", "cabcaabc", "abc"*3000], oracle=signature_oracle)
