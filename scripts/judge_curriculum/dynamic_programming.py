from math import inf

from .authoring import Pack, array, ints, matrix

pack=Pack("dynamic-programming")


def pots(s):
    a=ints(s)[1:]
    b=[0]+[inf]*len(a)
    for i,x in enumerate(a,1):
        b[i]=b[i-1]+x
        if i>=2:
            b[i]=min(b[i],b[i-2]+2*x)
    return b[-1]


pack.add("radish-row-cost", "두 포기를 함께 솎는 이랑", "dynamic-programming array", "한 칸 또는 두 칸을 덮는 최소 비용",
    "이랑을 왼쪽부터 비웁니다. 마지막 위치 i의 한 포기만 솎으면 기록된 비용 Aᵢ, 마지막 두 포기를 함께 솎으면 오른쪽 포기 비용의 두 배가 듭니다.",
    "첫 줄에 N, 둘째 줄에 비용 N개가 주어집니다. 1≤N≤6,000, 0≤비용≤10⁹입니다. 첫 포기는 반드시 혼자 솎거나 두 번째와 함께 솎습니다.",
    "모든 포기를 솎는 최소 비용을 출력하세요.", "마지막 작업의 크기만 결정하면 앞의 상태를 재사용할 수 있습니다.",
    "i번째까지의 최소 비용은 D[i−1]+Aᵢ와 i≥2일 때 D[i−2]+2Aᵢ 중 작습니다. D[0]=0입니다. O(N).", pots,
    "5\n7 2 8 1 4","10", ["1\n8","2\n9 1","4\n0 0 0 0"])


def shelf(s):
    (_, mod), allowed=matrix(s)
    a=[1,0,0]
    for i,gate in enumerate(allowed,1):
        a[i%3]=(a[(i-1)%3]+a[(i-3)%3])%mod if gate and i>=3 else a[(i-1)%3] if gate else 0
    return a[len(allowed)%3]


pack.add("foam-stack-route", "폼 블록의 착지 순서", "dynamic-programming array", "금지 위치가 있는 점화식과 나머지",
    "0번 발판에서 시작해 매번 번호가 1 또는 3 증가한 발판으로 움직입니다. 닫힌 발판에는 착지할 수 없고 건너뛰는 것은 가능합니다.",
    "첫 줄에 목표 번호 N과 P, 둘째 줄에 발판 1~N의 열림 여부가 0 또는 1로 주어집니다. 1≤N≤12,000, 2≤P≤10⁹입니다.",
    "N에 도착하는 순서 수를 P로 나눈 나머지를 출력하세요.", "닫힌 발판에서 끝나는 경로 수는 항상 0입니다.",
    "열린 i에는 i−1, i−3에서 도착합니다. 두 수를 더해 P로 줄입니다. 0의 경로 수는 1, 음수 위치는 0입니다. 시간 O(N), 세 칸으로 공간 O(1).", shelf,
    "6 100\n1 0 1 1 0 1","1", ["1 2\n0","1 2\n1","6 2\n1 1 1 1 1 1"])


def signs(s):
    _, *a=matrix(s)
    old=[0,0,0]
    for row in a:
        old=[v+max(old[(i+1)%3],old[(i+2)%3]) for i,v in enumerate(row)]
    return max(old)


pack.add("painted-sign-sequence", "삼색 표지판의 연속 게시", "dynamic-programming", "마지막 선택에 따라 다음 후보 비교",
    "하루에 색 하나의 표지판을 겁니다. 앞날과 같은 색을 걸 수 없으며 색마다 날짜별 효과 점수가 다릅니다.",
    "첫 줄에 날짜 수 N, 다음 N줄에 세 색의 점수가 같은 순서로 주어집니다. 1≤N≤1,000, |점수|≤10⁹입니다.",
    "매일 게시했을 때 최대 합계 점수를 출력하세요.", "전날 고른 색을 알아야 오늘의 후보를 정할 수 있습니다.",
    "오늘 색 c로 끝나는 최적값은 오늘 효과와 전날 다른 두 색 상태의 최대를 더한 값입니다. 전날 상태를 덮어쓰기 전에 오늘의 세 상태를 모두 구합니다. O(N).", signs,
    "3\n3 9 2\n10 9 1\n9 3 2","22", ["1\n-7 -8 -1","2\n1 2 100\n1 2 100","4\n0 0 0\n0 0 0\n0 0 0\n0 0 0"])


def passes(s):
    (_, _, mod),*a=matrix(s)
    w=len(a[0])
    all_paths=[0]*w
    repaired=[0]*w
    for i,row in enumerate(a):
        for j,c in enumerate(row):
            u=all_paths[j]+(all_paths[j-1] if j else 0)
            v=repaired[j]+(repaired[j-1] if j else 0)
            if not i and not j:
                u=1
            if c:
                all_paths[j],repaired[j]=0,u%mod
            else:
                all_paths[j],repaired[j]=u%mod,v%mod
    return all_paths[-1],repaired[-1]


pack.add("tiles-under-repair", "밑판 한 장을 고치는 전시 통로", "dynamic-programming matrix", "장애물 사용 이전과 이후 상태 분리",
    "전시장 왼쪽 위에서 오른쪽 아래로 오른쪽 또는 아래로만 이동합니다. 깨진 판을 하루에 한 장만 고칠 수 있고 경로에서 깨진 칸에 들어갈 때 이 수리를 사용합니다.",
    "첫 줄에 H,W,P, 다음 H줄에 0(정상) 또는 1(깨짐)으로 된 W개의 정수가 주어집니다. 1≤H,W≤80, 2≤P≤10⁹이며 시작 칸과 도착 칸은 정상입니다.",
    "수리를 사용하지 않은 경로 수와 정확히 한 번 사용한 경로 수를 각각 P로 나눈 나머지를 출력하세요.",
    "깨진 칸을 지나면 수리를 안 쓴 경로가 한 번 쓴 경로로 바뀝니다.",
    "위와 왼쪽에서 두 종류의 경로 수를 받아옵니다. 정상 칸에서는 상태를 유지하고, 깨진 칸에서는 미사용 상태만 사용 상태로 옮깁니다. O(HW).", passes,
    "3 3 100\n0 0 0\n0 1 0\n0 0 0","2 4",
    ["1 1 7\n0","1 4 20\n0 1 1 0","2 2 2\n0 0\n0 0"])


def tins(s):
    (_,limit),*records=matrix(s)
    dp=[0]+[-inf]*limit
    for w,p in records:
        for j in range(w,limit+1):
            dp[j]=max(dp[j],dp[j-w]+p)
    val=max(dp)
    return val,dp.index(val)


pack.add("print-ink-bottles", "잉크 진열의 남는 선반 폭", "knapsack dynamic-programming", "반복 가능한 선택과 최소 자원 동률",
    "잉크 상자 규격마다 선반 폭과 효과 점수가 정해져 있습니다. 원하는 만큼 같은 규격을 놓을 수 있습니다. 효과 합을 최대화하되 동률이면 차지하는 폭이 가장 작은 배치를 고릅니다.",
    "첫 줄에 규격 수 N과 총 폭 L, 다음 N줄에 폭과 점수가 주어집니다. 1≤N≤100, 0≤L≤2,000, 1≤폭≤2,000, 0≤점수≤10⁸입니다.",
    "최대 효과와 그때의 최소 사용 폭을 출력하세요.",
    "같은 종류를 이미 고른 상태에서 한 번 더 선택할 수 있어야 합니다.",
    "정확한 사용 폭별 최댓값을 저장합니다. 규격마다 폭 인덱스를 오름차순으로 갱신하면 현재 규격을 반복 사용합니다. 최고 값이 처음 나오는 폭을 반환합니다. O(NL).", tins,
    "3 8\n5 11\n2 5\n3 7","20 8",
    ["1 0\n2 10","2 6\n3 4\n2 4","3 5\n1 0\n2 0\n3 0"])


def passes2(s):
    (_,limit),*a=matrix(s)
    d=[0]*(limit+1)
    for price,gain,extra in a:
        new=d[:]
        for j in range(limit+1):
            if j>=price:
                new[j]=max(new[j],d[j-price]+gain)
            if j>=price+1:
                new[j]=max(new[j],d[j-price-1]+gain+extra)
        d=new
    return d[-1]


pack.add("booth-panel-options", "부스마다 고르는 전시 패널", "knapsack dynamic-programming", "그룹 안에서 하나만 선택하는 예산 DP",
    "부스마다 패널을 달지 않거나, 보급형, 확장형 중 하나를 고릅니다. 확장형은 보급형보다 비용 1을 더 내며 대신 추가 효과를 얻습니다.",
    "첫 줄에 부스 수 N과 예산 B, 다음 N줄에 보급형 비용, 보급형 효과, 확장 추가 효과가 주어집니다. 1≤N≤120, 0≤B≤2,000, 1≤비용≤2,001, 각 효과의 절댓값≤10⁹입니다.",
    "전체 비용을 넘기지 않는 최대 효과 합을 출력하세요.",
    "한 부스의 두 후보를 각각 그 부스를 아직 고르지 않은 표에서 계산하세요.",
    "이전 부스까지만 사용한 표를 읽으며 지나치기, 보급형, 확장형을 비교합니다. 같은 표를 읽고 쓰면 중복 선택을 허용할 수 있어 새 표에 기록합니다. O(NB).", passes2,
    "3 5\n2 4 8\n2 5 -7\n1 3 1","17",
    ["1 0\n1 100 100","2 3\n1 -1 -1\n2 -2 -2","2 2\n1 0 4\n1 5 0"])


def scripts(s):
    a,b=s.split()
    dp=[0]*(len(b)+1)
    for x in a:
        diag=0
        for j,y in enumerate(b,1):
            before=dp[j]
            best=max(dp[j],dp[j-1])
            if x==y:
                best=max(best,diag+(ord(x)-64))
            dp[j]=best
            diag=before
    return dp[-1]


pack.add("etched-caption-compromise", "두 판의 재조합 자막", "dynamic-programming string-parsing", "문자마다 다른 점수의 공통 부분 수열",
    "두 판의 글자 일부를 지워 같은 자막을 만듭니다. 남기는 글자의 순서는 바꿀 수 없습니다. A의 점수는 1, B는 2처럼 Z까지 증가합니다.",
    "두 줄에 영문 대문자 자막 하나씩 주어집니다. 각 길이는 1~500입니다.",
    "두 판에서 공통으로 남길 자막의 최대 점수를 출력하세요.",
    "가장 긴 자막보다 무거운 글자를 남긴 더 짧은 자막이 유리할 수 있습니다.",
    "접두어 두 길이의 최적값에서 한쪽 끝을 지우거나 같은 글자를 맞춰 남기는 경우를 비교합니다. 맞춘 경우 대각 상태에 글자 점수를 더합니다. O(NM).", scripts,
    "ZABC\nABCZ","26", ["A\nZ","AAAA\nAA","AZZA\nZAZA"])


def cut(s):
    _,x=matrix(s)
    n=len(x)
    dp=[[0]*n for _ in x]
    for k in range(2,n+1):
        for i in range(n-k+1):
            j=i+k-1
            dp[i][j]=min(dp[i][m]+dp[m+1][j]+abs(x[m]-x[m+1])+k for m in range(i,j))
    return dp[0][-1]


pack.add("sound-cut-cost", "여러 컷으로 분리하는 녹음지", "interval-dp dynamic-programming", "쪼개지는 구간 길이에 따른 재귀 비용",
    "길게 이어진 녹음지를 한 컷씩 잘라 전부 분리합니다. 길이 k인 조각의 값 x와 y가 접한 곳을 자르면 k+|x−y|가 듭니다. 두 조각으로 나뉜 뒤에는 각자 따로 자릅니다.",
    "첫 줄에 N, 둘째 줄에 현재 녹음값 N개가 순서대로 주어집니다. 1≤N≤100, |값|≤10⁹입니다.",
    "전부 한 장씩 자르는 최소 비용을 출력하세요.",
    "어떤 경계를 처음 자르는지가 남은 두 길이를 결정합니다.",
    "길이 1의 비용은 0입니다. 구간마다 첫 절단점 후보를 모두 확인하고 왼쪽·오른쪽 최소값에 이번 비용을 더합니다. 길이가 짧은 것부터 채우면 O(N³)입니다.", cut,
    "3\n3 1 4","10", ["1\n0","2\n-1000000000 1000000000","4\n7 7 7 7"])


def lawn(s):
    (n,_),first,second,*edges=matrix(s)
    g=[[] for _ in range(n)]
    for a,b in edges:
        g[a-1].append(b-1)
        g[b-1].append(a-1)
    org=[0]
    parent=[-1]*n
    for u in org:
        for v in g[u]:
            if v!=parent[u]:
                parent[v]=u
                org.append(v)
    best=[[0,a,b] for a,b in zip(first,second)]
    for u in reversed(org[1:]):
        p=parent[u]
        off,a,b=best[u]
        best[p][0]+=max(off,a,b)
        best[p][1]+=max(off,b)
        best[p][2]+=max(off,a)
    return max(best[0])


pack.add("vineyard-signal-poles", "포도밭 지지대의 간섭 피하기", "tree-dp dynamic-programming tree", "자식 부분 트리의 호환 상태 합산",
    "지지대마다 송신기를 달지 않거나, 채널 A 또는 B의 송신기를 답니다. 같은 채널의 송신기를 직접 연결된 두 곳에 달면 서로 방해합니다. 어느 채널을 달았는지에 따라 각 지지대의 효과가 달라집니다.",
    "첫 줄에 N과 연결 수 N−1, 둘째 줄에 A의 효과 N개, 셋째 줄에 B의 효과 N개, 이어 N−1줄에 연결 양 끝 번호가 주어집니다. 1≤N≤1,500, |효과|≤10⁹, 번호는 1~N입니다.",
    "설치 효과 합의 최댓값을 출력하세요. 아무 데도 달지 않을 수 있습니다.",
    "부모가 쓰는 채널을 알면 자식의 세 가지 선택 중 허용 대안이 정해집니다.",
    "미설치, A, B를 상태로 둡니다. 자식마다 같은 채널을 제외한 나머지의 최댓값을 해당 부모 상태에 합산합니다. 루트의 세 상태 중 큰 값이 답입니다. O(N).", lawn,
    "5 4\n5 9 1 3 4\n4 2 3 8 6\n1 2\n1 3\n2 4\n2 5","28",
    ["1 0\n-3\n-5","2 1\n9 9\n6 1\n1 2","4 3\n1 5 3 9\n4 0 9 7\n1 2\n2 3\n3 4"])


def crane(s):
    (_,fee),a=matrix(s)
    n=len(a)
    dp=[[(0,0)]*n for _ in a]
    for k in range(1,n+1):
        for l in range(n-k+1):
            r=l+k-1
            t=n-k+1
            left=(dp[l+1][r][0] if l<r else 0)+t*a[l]
            right=(dp[l][r-1][1] if l<r else 0)+t*a[r]
            dp[l][r]=max(left,right-fee),max(left-fee,right)
    return max(dp[0][-1])


pack.add("closing-display-removal", "철거 순서가 바꾸는 진열 점수", "interval-dp dynamic-programming", "남은 구간에서 현재 작업 차례 추론",
    "진열장은 양쪽 끝의 표본만 빼낼 수 있습니다. t번째 제거는 표본 점수에 t를 곱해 장부에 더합니다. 바로 전과 다른 쪽을 택하면 손잡이를 옮기는 비용 C를 뺍니다. 첫 선택에는 비용이 없고, 표본이 하나만 남으면 어느 쪽으로도 꺼낼 수 있습니다.",
    "첫 줄에 N,C, 둘째 줄에 왼쪽부터 점수 N개를 줍니다. 1≤N≤450, 0≤C≤10⁹, |점수|≤10⁹입니다.",
    "가능한 최대 장부 점수를 출력하세요.",
    "남은 길이에서 작업 차례를 구하고 직전의 손잡이 위치를 따로 기억하세요.",
    "남은 양 끝과 직전 방향을 상태로 합니다. 양쪽을 선택할 때 필요한 전환 비용을 빼고, N−길이+1번째 점수를 더합니다. 첫 단계의 이전 방향은 자유롭게 정해도 됩니다. O(N²).", crane,
    "4 4\n5 1 9 2","47", ["1 9\n-9","2 1\n3 3","4 5\n-3 -2 -9 -8"])


def radios(s):
    (n,k),*a=matrix(s)
    size=1<<n
    d=[0]*size
    for mask in range(1,size):
        pos=mask.bit_count()-1
        d[mask]=max(d[mask^(1<<j)]+a[j][pos]-(k if j==pos else 0)
                    for j in range(n) if mask>>j&1)
    return d[-1]


pack.add("listening-room-mic-slots", "청음실 채널 교정 순서", "bitmask-dp dynamic-programming bitmask", "배치 위치와 선택 집합을 연결",
    "청음 장비를 교정 슬롯에 하나씩 배치합니다. 장비와 슬롯의 조합마다 품질 점수가 있으며, 장비 번호와 슬롯 번호가 같으면 교차 시험을 하지 못해 K점이 감점됩니다.",
    "첫 줄에 N,K, 다음 N줄에 장비별 슬롯 1~N의 품질 점수가 주어집니다. 1≤N≤14, 0≤K≤10⁹, |품질|≤10⁹입니다.",
    "모든 슬롯을 채웠을 때 최대 점수를 출력하세요.",
    "지금까지 배치한 장비 집합을 알면 다음 슬롯 번호가 정해집니다.",
    "마스크의 비트 수가 현재까지 채운 슬롯 수입니다. 마스크에서 장비 하나를 마지막 슬롯에 둔 상태를 모두 비교합니다. O(N·2ᴺ).", radios,
    "3 5\n8 2 3\n5 9 2\n5 4 6","12", ["1 6\n4","2 10\n3 9\n8 2","3 9\n-7 -7 -7\n-7 -7 -7\n-7 -7 -7"])


def batteries(s):
    (_,k),a=matrix(s)
    n=len(a)
    p=[0]
    for x in a:
        p.append(p[-1]+x)
    d=[0]+[inf]*n
    for j in range(1,k+1):
        new=[inf]*(n+1)
        for r in range(j,n+1):
            new[r]=min(d[l]+(p[r]-p[l])**2 for l in range(j-1,r))
        d=new
    return d[-1]


def battery_oracle(s):
    from itertools import combinations
    (_, k), a=matrix(s)
    if len(a)>12:
        return None
    return min(sum(sum(a[x:y])**2 for x,y in zip((0,*cuts),(*cuts,len(a))))
               for cuts in combinations(range(1,len(a)),k-1))


pack.add("battery-freight-zones", "전지 운반조의 충격 제곱 비용", "dynamic-programming prefix-sum", "정확한 분할 수와 경계에 종속된 비용",
    "운반할 전지가 한 줄에 놓입니다. 입력 순서를 유지해 정확히 K개 조에 연속 구간으로 나눠 줍니다. 한 조의 위험값은 받은 무게 합의 제곱입니다. 모든 조에 전지가 하나 이상 필요합니다.",
    "첫 줄에 N,K, 둘째 줄에 무게 N개가 주어집니다. 1≤K≤min(N,35), N≤250, 0≤무게≤10⁵입니다.",
    "위험값 합의 최솟값을 출력하세요.",
    "마지막 조의 시작 위치를 하나 정하면 앞부분의 최적 분할을 재사용할 수 있습니다.",
    "앞 r개를 j조로 나눈 최소 비용을 관리합니다. 이전 경계 l을 모두 시험하고, 마지막 [l+1,r]의 제곱 비용은 누적합으로 구합니다. O(KN²), 이전 행만 두면 O(N) 공간입니다.", batteries,
    "5 2\n2 1 3 2 0","34", ["1 1\n5","3 3\n0 7 0","4 1\n0 0 0 0",array([2,1]*120,240,30)],oracle=battery_oracle)
