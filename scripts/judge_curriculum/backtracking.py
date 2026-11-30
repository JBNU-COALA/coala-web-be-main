from collections import Counter
from functools import cache
from itertools import combinations, permutations
from math import inf

from .authoring import Pack, array, ints, matrix

pack=Pack("backtracking")


def stone(s):
    (_,target),a=matrix(s)
    best=min((abs(x+y-target), i+1, j+1)
             for i,x in enumerate(a) for j,y in enumerate(a[i+1:],i+1))
    return best


pack.add("stone-tone-duet", "두 울림돌의 목표 화음", "exhaustive array", "두 선택과 원래 번호 동률",
    "서로 다른 울림돌 둘을 골라 두 음의 합이 목표에 가장 가깝게 합니다. 차이가 같다면 먼저 작은 돌 번호, 다음으로 큰 돌 번호가 작은 쌍을 고릅니다.",
    "첫 줄에 N,T, 둘째 줄에 N개의 음값이 주어집니다. 번호는 1부터, 2≤N≤400, |T|,|값|≤10⁹입니다.",
    "목표와의 절대 차이, 돌 번호 두 개를 오름차순으로 출력하세요.",
    "작은 번호 i를 정하고 더 큰 j만 확인하면 중복해서 세지 않습니다.",
    "모든 i<j를 확인합니다. 비교 후보를 (차이,i,j)로 두면 동률 조건이 그대로 반영됩니다. O(N²).",stone,
    "4 14\n3 8 10 4","0 3 4",["2 0\n9 -9","4 6\n3 3 3 3","4 -6\n-8 -2 1 2"])


def trays(s):
    (_,target),a=matrix(s)
    best,count=inf,0
    for x,y,z in combinations(a,3):
        cost=x+y+z
        if target<=cost<best:
            best,count=cost,1
        elif cost==best:
            count+=1
    return (best,count) if count else (-1,0)


pack.add("sensor-three-readings", "서로 다른 세 센서의 확인량", "exhaustive array", "세 가지 선택의 최적값과 그 가짓수",
    "한 번의 검교정에 서로 다른 센서 세 대를 씁니다. 세 센서 수치 합이 최소 기준 이상이어야 하고, 통과하는 합 중 가장 작은 합을 쓰려고 합니다. 값이 같더라도 별개 장비입니다.",
    "첫 줄에 N과 기준 T, 둘째 줄에 수치 N개를 줍니다. 3≤N≤130, |T|,|수치|≤10⁹입니다.",
    "기준을 만족하는 최소 합과 그 합을 내는 세 대의 조합 수를 출력하세요. 없으면 -1 0입니다.",
    "더 작은 유효 합을 발견하면 이전에 세던 조합 수를 새로 시작합니다.",
    "번호 i<j<k를 모두 방문합니다. 기준 이상일 때 새 최적 합이면 1로 시작하고 기존 최적 합이면 하나 더합니다. O(N³).",trays,
    "5 9\n2 2 3 4 5","9 3",["3 0\n1 2 3","3 8\n1 2 3","4 -5\n-2 -2 -2 -2"])


def baffles(s):
    n,k,p,*a=ints(s)
    count=0
    for group in combinations(a,k):
        code=0
        for i in group:
            code^=i
        count+=code==p
    return count


pack.add("wind-baffle-letters", "차풍판의 대칭 색띠", "exhaustive bitmask", "제한 개수 부분집합의 XOR 합",
    "차풍판을 정확히 K개 고릅니다. 차풍판마다 색띠 네 종류의 표시가 비트로 주어집니다. 선택한 판에서 홀수 번 나타난 색띠들만 모았을 때 지정된 패턴과 같아야 합니다.",
    "첫 줄에 N,K,P, 둘째 줄에 부호 없는 마스크 N개가 주어집니다. 1≤K≤N≤15이고 마스크와 P는 0~15입니다.",
    "조건을 만족하는 차풍판 조합 수를 출력하세요.",
    "색마다 홀짝을 XOR로 한 번에 반영할 수 있습니다.",
    "크기 K인 부분집합을 모두 시험해 각 마스크의 XOR를 구합니다. 중복 마스크도 서로 다른 입력 판입니다. O(K·C(N,K)).",baffles,
    "5 2 3\n1 2 3 0 2","3",["1 1 0\n0","3 3 0\n1 2 3","4 2 0\n7 7 7 7"])


def lantern(s):
    (n,k),a,marked=matrix(s)
    possible=0
    for ords in permutations(range(n),k):
        if all((a[x]<a[y])==bool(t) and a[x]!=a[y] for x,y,t in zip(ords,ords[1:],marked)):
            possible+=1
    return possible


pack.add("shadow-screen-sequence", "그림자막의 오르내림 각본", "exhaustive backtracking", "조합에서 순열로 확장하고 인접 비교",
    "크기가 있는 막 K장을 서로 겹치지 않게 빌려 상영 순서대로 놓습니다. 이웃한 두 막의 크기가 커져야 하는지 작아져야 하는지 각본에 적혀 있습니다. 같은 크기의 막은 이웃할 수 없습니다.",
    "첫 줄에 N,K, 둘째 줄에 N개 막의 크기, 셋째 줄에 K−1개의 지시(1 증가, 0 감소)가 주어집니다. 2≤K≤N≤8, 1≤크기≤10⁹입니다.",
    "입력 번호를 기준으로 서로 다른 가능한 순서 수를 출력하세요.",
    "다음 막을 붙였을 때 마지막 막과의 관계만 먼저 확인하면 됩니다.",
    "사용한 막을 기록하고 다음 자리를 채웁니다. 직전 크기와 각본 조건을 어기는 가지를 제외합니다. 최악에는 길이 K의 순열을 확인합니다.",lantern,
    "4 3\n1 3 3 5\n1 0","6",
    ["2 2\n3 3\n1","2 2\n1 2\n0","4 3\n2 3 4 5\n0 0"])


def tiles(s):
    (h,w,l),*a=matrix(s)
    def visit(i,j,left,seen,cost):
        if left==1:
            return cost
        best=-inf
        for y,x in ((i-1,j),(i+1,j),(i,j-1),(i,j+1)):
            if 0<=y<h and 0<=x<w and not seen>>(y*w+x)&1:
                best=max(best, visit(y,x,left-1,seen|(1<<(y*w+x)),cost+a[y][x]))
        return best
    return max(visit(i,j,l,1<<(i*w+j),a[i][j]) for i in range(h) for j in range(w))


pack.add("glow-tile-route", "야광 타일의 한 번뿐인 발걸음", "backtracking bitmask matrix", "되돌아올 수 없는 짧은 격자 경로",
    "어느 타일에서든 출발해 상하좌우로 이동합니다. 정확히 L개의 서로 다른 타일을 밟고 각 타일의 야광 점수를 얻습니다. 같은 타일을 다시 밟을 수 없습니다.",
    "첫 줄에 H,W,L, 다음 H줄에 W개 점수가 주어집니다. 1≤H,W≤6, 1≤L≤min(7,H×W), |점수|≤10⁸입니다.",
    "밟은 타일 점수의 최대 합을 출력하세요.",
    "위치만 같은 두 경로라도 지나온 타일이 다르면 다음 선택이 달라집니다.",
    "시작 칸마다 DFS를 하고 경로 내 방문 여부를 상태로 둡니다. 다음 칸에서 선택하고 재귀가 끝날 때만 되돌립니다. 시간 상한 O(HW·4·3ᴸ⁻¹).",tiles,
    "2 3 3\n1 9 1\n1 -5 8","18",
    ["1 1 1\n-40","1 4 3\n8 -3 5 1","2 2 4\n-1 3\n5 4"])


def instruments(s):
    (_,total,k),a=matrix(s)
    count=0
    def dfs(i,v,l):
        nonlocal count
        if i>=len(a):
            count+=v==0 and l==0
            return
        if v<0 or l<0 or l>len(a)-i:
            return
        dfs(i+1,v,l)
        if l:
            dfs(i+2,v-a[i],l-1)
    dfs(0,total,k)
    return count


pack.add("soundproof-calibration-sites", "서로 떨어진 시험 마개", "backtracking pruning", "인접 금지와 남은 목표로 부분집합 탐색",
    "방음판에 마개 N개가 한 줄로 설치되어 있습니다. 지정한 크기 K만큼 마개를 열지만 붙어 있는 두 마개를 같이 열면 안 됩니다. 열린 마개들의 눈금 합을 정확히 T로 맞춥니다.",
    "첫 줄에 N,T,K, 둘째 줄에 눈금 N개가 주어집니다. 1≤N≤20, 0≤K≤N, 0≤T≤10⁹, 0≤눈금≤10⁷입니다.",
    "조건을 만족하는 마개 집합 수를 출력하세요.",
    "마개를 열었으면 바로 오른쪽은 이번 경로에서 검사할 필요가 없습니다.",
    "열거나 건너뛰는 재귀를 만들고, 열었을 때 다음 인덱스를 둘 늘립니다. 눈금이 음이 아니므로 목표가 음수가 되거나 남은 자리가 부족하면 멈춥니다. 최악 O(2ᴺ).",instruments,
    "6 6 2\n2 2 4 2 4 4","6",
    ["1 0 0\n5","1 0 1\n0","4 2 2\n1 1 1 1"])


def chambers(s):
    n,goal,*a=ints(s)
    out=0
    def fill(remaining, counts, last, depth):
        nonlocal out
        if depth==n:
            out+=remaining==goal
            return
        for x in counts:
            if counts[x] and x!=last and x<=remaining:
                counts[x]-=1
                nxt=remaining-x
                fill(goal if nxt==0 else nxt,counts,x,depth+1)
                counts[x]+=1
    if sum(a)%goal:
        return 0
    fill(goal,Counter(a),-1,0)
    return out


pack.add("alternating-packing-orders", "길이가 같은 칸막이의 적재 순서", "backtracking pruning hash-map", "중복 재료를 개수로 처리하는 제약 열거",
    "마루 자재를 한 줄로 놓고, 앞에서부터 길이 합이 W인 상자마다 끊습니다. 한 자재를 쪼갤 수 없고 같은 길이 자재가 연속할 수 없습니다. 상자 경계를 사이에 두고 인접해도 이 조건을 적용합니다. 동일 길이 자재끼리 교환해도 같은 적재 순서입니다.",
    "첫 줄에 N,W, 둘째 줄에 자재 길이 N개가 주어집니다. 1≤N≤9, 1≤각 길이≤W≤10⁸입니다.",
    "모든 자재를 정확히 채운 상자에 넣는 서로 다른 적재 순서 수를 출력하세요.",
    "길이가 같은 재료를 서로 다른 후보로 분기하지 않도록 종류별 개수를 두세요.",
    "각 길이의 남은 개수, 현재 상자의 남은 길이와 직전 선택을 가지고 DFS를 합니다. 가득 차면 다음 상자로 넘어갑니다. 길이는 양수라 같은 순서의 상자 경계는 유일합니다. 최악 O(N!).",chambers,
    "4 3\n1 1 2 2","2",
    ["1 5\n5","3 4\n3 2 2","6 4\n1 1 2 2 3 3"])


def licenses(s):
    (n,c),masses,*pairs=matrix(s)
    neighbors=[0]*n
    for x,y in pairs:
        neighbors[x-1]|=1<<(y-1)
        neighbors[y-1]|=1<<(x-1)
    p=[0]*(n+1)
    for i in range(n-1,-1,-1):
        p[i]=p[i+1]+max(0,masses[i])
    best=0
    def fill(i, banned, room, points):
        nonlocal best
        best=max(best,points)
        if i==n or room==0 or points+p[i]<=best:
            return
        if not (banned>>i&1):
            fill(i+1,banned|neighbors[i],room-1,points+masses[i])
        fill(i+1,banned,room,points)
    fill(0,0,c,0)
    return best


pack.add("making-fair-stall-picks", "작업 박람회 부스의 충돌 안내", "backtracking pruning bitmask graph", "금지 집합과 낙관적 상한으로 가지치기",
    "부스마다 점수가 있고, 두 부스를 동시에 열 수 없다는 조합들이 있습니다. 최대 C개 부스를 열되 같은 금지 조합에 포함된 둘을 동시에 열지 않습니다.",
    "첫 줄에 N,C, 둘째 줄에 N개 점수, 이어 끝까지 각 줄에 충돌하는 두 부스 번호 한 쌍이 주어집니다. 1≤N≤20, 0≤C≤N, |점수|≤10⁸입니다. 충돌은 최대 N(N−1)/2개이며 번호는 1~N입니다.",
    "열 수 있는 부스 점수 합의 최댓값을 출력하세요.",
    "이미 고른 부스의 이웃은 앞으로 선택할 수 없습니다.",
    "선택 시 충돌 비트를 금지 마스크에 OR합니다. 남은 양수 점수를 전부 얻어도 현재 최적값을 못 넘으면 중단합니다. 최악 O(2ᴺ).",licenses,
    "5 3\n5 8 7 8 9\n1 3\n2 5\n4 5","23",
    ["1 0\n100","2 2\n-4 -5","4 4\n20 20 21 22\n1 2\n2 3\n1 3\n2 4"])


def parcels(s):
    (_,t,c),a=matrix(s)
    half=len(a)//2
    def split(values):
        totals=[Counter() for _ in range(len(values)+1)]
        for k in range(len(totals)):
            for seq in combinations(values,k):
                totals[k][sum(seq)]+=1
        return totals
    left,right=split(a[:half]),split(a[half:])
    count=0
    for k,x in enumerate(left):
        if 0<=c-k<len(right):
            count+=sum(f*right[c-k][t-v] for v,f in x.items())
    return count


def parcel_oracle(s):
    (_,t,k),a=matrix(s)
    if len(a)>16:
        return None
    return sum(sum(x)==t for x in combinations(a,k))


pack.add("package-scales-match", "표본 봉투의 정원과 정확한 무게", "meet-in-the-middle exhaustive hash-map", "원소 수까지 나눠 두 절반의 부분집합 결합",
    "서로 다른 표본 봉투 가운데 정확히 C개를 골라 전체 무게가 T가 되게 합니다. 같은 무게라도 서로 다른 봉투입니다. 검사 후 보정된 값은 음수가 될 수 있습니다.",
    "첫 줄에 N,T,C, 둘째 줄에 보정 무게 N개가 있습니다. 1≤N≤34, 0≤C≤N, |T|≤10¹², |무게|≤10⁹입니다.",
    "조건에 맞는 봉투 집합 수를 출력하세요.",
    "왼쪽에서 k개로 총합 x를 얻었다면 오른쪽에서는 C−k개, T−x를 찾습니다.",
    "봉투를 반으로 나눠 양쪽의 부분집합을 (개수, 합)별로 집계합니다. 대응하는 그룹의 빈도를 곱해 더합니다. 재귀 누적 사용 시 평균 O(2ᴺᐟ²).",parcels,
    "6 7 3\n1 2 2 4 6 -1","4",
    ["1 0 0\n10","4 0 2\n0 0 0 0","3 1 2\n-5 2 -3",array([0]*34,34,0,17)],oracle=parcel_oracle)


def keys(s):
    (n,m,limit),types,*raw=matrix(s)
    special=sum(1<<i for i,x in enumerate(types) if x)
    allowed=[]
    for row in raw:
        mask=0
        for i,x in enumerate(row):
            if x:
                mask|=1<<i
        allowed.append(mask)
    @cache
    def dfs(pending,taken):
        used=(special&taken).bit_count()
        if used>limit or used+pending.bit_count()<limit:
            return 0
        if not pending:
            return 1
        i=min((j for j in range(n) if pending>>j&1),key=lambda j:(allowed[j]&~taken).bit_count())
        avail=allowed[i]&~taken
        count=0
        while avail:
            bit=avail&-avail
            avail-=bit
            count+=dfs(pending^(1<<i),taken|bit)
        return count
    return dfs((1<<n)-1,0)


pack.add("cabinet-spare-keys", "공구 캐비닛의 예비 열쇠 짝", "backtracking pruning bitmask", "가장 선택지가 적은 대상부터 배정",
    "캐비닛마다 맞는 예비 열쇠를 하나씩 맡깁니다. 한 열쇠는 한 캐비닛에만 맡길 수 있습니다. 사용한 열쇠 중 정확히 R개가 야간 담당용 열쇠여야 합니다.",
    "첫 줄에 캐비닛 수 N, 열쇠 수 M과 R, 둘째 줄에 열쇠별 야간 담당용 여부가 주어집니다. 다음 N줄에 캐비닛마다 각 열쇠가 맞는지 주어집니다. 여부는 0 또는 1이고 1≤N≤M≤10, 0≤R≤N입니다.",
    "모든 캐비닛에 조건대로 열쇠를 배정하는 경우의 수를 출력하세요.",
    "후보 열쇠가 적은 캐비닛부터 두고, 남은 자리 수로 야간 열쇠 정원을 채울 수 있는지 확인하세요.",
    "남은 캐비닛 집합과 이미 쓴 열쇠 집합을 비트로 관리합니다. 야간 열쇠를 너무 많이 썼거나 남은 자리를 다 써도 부족하면 멈춥니다. 같은 두 집합에서 미래의 배정 수는 같으므로 결과를 메모할 수 있습니다.",keys,
    "3 4 1\n0 0 1 0\n1 1 0 0\n1 0 0 0\n0 1 1 1","1",
    ["1 1 0\n0\n0","2 2 0\n0 0\n1 1\n1 1","3 3 1\n0 1 1\n1 0 0\n1 0 0\n0 1 1",
     "10 10 5\n1 0 1 0 1 0 1 0 1 0\n"+("1 "*9+"1\n")*10])


def roof(s):
    _,_,k=ints(s.splitlines()[0])
    a=s.splitlines()[1:]
    h,w=len(a),len(a[0])
    mask=sum(1<<(i*w+j) for i in range(h) for j in range(w) if a[i][j]==".")
    def fill(left, single):
        if left.bit_count()<single or (left.bit_count()-single)%2:
            return 0
        if not left:
            return 1
        first=left&-left
        i,j=divmod(first.bit_length()-1,w)
        left^=first
        ans=fill(left,single-1) if single else 0
        for valid,b in ((j+1<w,first<<1),(i+1<h,first<<w)):
            if valid and left&b:
                ans+=fill(left^b,single)
        return ans
    return fill(mask,k)


pack.add("patchwork-roof-panels", "채광 지붕의 남겨 둔 한 칸", "backtracking bitmask matrix pruning", "첫 빈칸을 기준으로 정확 덮기",
    "지붕의 남은 칸을 두 칸짜리 수평·수직 판으로 덮습니다. 지정한 K칸에는 그 판 대신 한 칸짜리 채광창을 놓습니다. 막힌 칸은 건드리지 않고 모든 빈 칸을 한 번씩만 덮습니다.",
    "첫 줄에 H,W,K, 다음 H줄에 빈 칸 .과 막힌 칸 #으로 된 지붕이 주어집니다. 1≤H,W≤5, 0≤K≤5입니다.",
    "서로 다른 덮개 배치 수를 출력하세요.",
    "여러 순서로 같은 배치를 세지 않으려면 항상 가장 앞 빈칸을 먼저 처리하세요.",
    "첫 빈칸을 정하고 채광창, 오른쪽 판, 아래 판을 시험합니다. 남은 빈칸 수에서 남은 창 수를 뺀 값이 음수나 홀수면 중단합니다. 모든 유효 배치는 첫 빈칸의 방식이 유일합니다.",roof,
    "2 3 2\n...\n.#.","0",
    ["1 1 1\n.","1 1 0\n#","2 2 0\n..\n..","2 3 2\n...\n..."])


def carriers(s):
    (_,size,fragile),*records=matrix(s)
    records.sort(reverse=True)
    best=len(records)
    bins=[]
    def explore(i):
        nonlocal best
        if i==len(records):
            best=min(best,len(bins))
            return
        if len(bins)>=best:
            return
        x,hit=records[i]
        seen=set()
        for j,(w,p) in enumerate(bins):
            if (w,p) in seen or w+x>size or p+hit>fragile:
                continue
            seen.add((w,p))
            bins[j]=(w+x,p+hit)
            explore(i+1)
            bins[j]=(w,p)
        bins.append((x,hit))
        explore(i+1)
        bins.pop()
    explore(0)
    return best


def carrier_oracle(s):
    (_,size,fragile),*a=matrix(s)
    n=len(a)
    if n>8:
        return None
    lists=[]
    for mask in range(1,1<<n):
        parts=[a[i] for i in range(n) if mask>>i&1]
        if sum(x for x,_ in parts)<=size and sum(p for _,p in parts)<=fragile:
            lists.append(mask)
    d=[0]+[n]*(2**n-1)
    for m in range(1,2**n):
        d[m]=min((d[m^x]+1 for x in lists if m&x==x),default=n)
    return d[-1]


pack.add("specimen-two-limits", "표본 운반함의 이중 한도", "backtracking pruning", "자원 두 종류와 동일한 함의 대칭 제거",
    "박물관 표본마다 무게가 있고 민감한 표본인지 표시됩니다. 운반함 하나가 견디는 총 무게와 민감한 표본 수에 각각 상한이 있습니다. 번호 없는 함을 필요한 만큼 쓸 수 있습니다.",
    "첫 줄에 N, 무게 한도 W와 민감 표본 한도 P, 다음 N줄에 무게와 민감 여부 0 또는 1이 주어집니다. 1≤N≤12, 1≤무게≤W≤10⁸, 1≤P≤N입니다.",
    "모든 표본을 나눠 담는 최소 운반함 수를 출력하세요.",
    "두 함의 현재 무게와 민감 표본 수가 모두 같으면 한쪽에 넣는 경우만 봐도 됩니다.",
    "무거운 표본부터 기존 함 또는 새 함에 넣습니다. 두 자원의 한도를 모두 검사하고 상태가 같은 함에는 한 번만 분기합니다. 사용 함 수가 이미 최적값 이상이면 중단합니다.",carriers,
    "5 10 1\n6 1\n4 1\n5 0\n5 1\n4 0","3",
    ["1 10 1\n9 1","3 7 3\n7 0\n7 1\n7 0","4 15 1\n1 1\n1 1\n1 1\n1 1",
     "12 8 3\n"+"3 1\n1 0\n"*6],oracle=carrier_oracle)
