from collections import deque

from .authoring import Pack, grid, matrix

pack = Pack("graph-traversal")


def graph(n, edges, directed=False):
    g=[[] for _ in range(n+1)]
    for a,b in edges:
        g[a].append(b)
        if not directed:
            g[b].append(a)
    return g


def dist(g, sources):
    d=[-1]*len(g)
    q=deque(sources)
    for a in sources:
        d[a]=0
    while q:
        a=q.popleft()
        for b in g[a]:
            if d[b]<0:
                d[b]=d[a]+1
                q.append(b)
    return d


def handoff(s):
    (n,_),*edges=matrix(s)
    g=graph(n,edges,True)
    accepted=[set(neighbors) for neighbors in g]
    return sum(a in accepted[b] for a,b in edges)//2, sum(not x for x in g[1:])


pack.add("mutual-handshake", "봉사소의 양방향 호출", "graph hash-set", "방향 연결과 상호 연결의 차이",
    "두 봉사소 사이 호출은 방향이 있습니다. 양쪽이 서로 호출하는 두 곳을 짝지어 셉니다. 다른 곳으로 호출을 한 번도 보내지 않은 봉사소 수도 구합니다.",
    "첫 줄에 N,M, 다음 M줄에 호출자와 수신자 번호가 주어집니다. 번호는 1~N이며 자기 호출과 중복 방향은 없습니다. 1≤N≤2,000, 0≤M≤2,500입니다.",
    "상호 호출을 하는 순서 없는 쌍 수와 호출을 보내지 않는 봉사소 수를 출력하세요.",
    "A가 B를 호출해도 반대 방향은 따로 알아봐야 합니다.",
    "각 정점의 이웃을 집합으로 만듭니다. 각 방향 연결을 보며 역방향을 확인하고 상호 연결 집계는 2로 나눕니다. 평균 O(N+M).", handoff,
    "5 4\n1 2\n2 1\n2 3\n4 2","1 2",
    ["1 0","3 2\n1 2\n2 3","4 4\n1 4\n4 1\n2 3\n3 2"])


def rounds(s):
    (n,_,src,k),*edges=matrix(s)
    d=dist(graph(n,edges),[src])[1:]
    return d.count(k),d.count(-1)


pack.add("poster-rumor", "행사 포스터가 닿은 순번", "bfs graph queue", "거리 층과 도달 불가 분리",
    "한 안내소가 포스터를 받고 0회차에 게시합니다. 직통으로 연결된 안내소는 이 사실을 다음 회차에 전달받습니다. 이미 알던 안내소는 다시 세지 않습니다.",
    "첫 줄에 안내소 수 N, 양방향 연결 수 M, 처음 안내소 S, 회차 K가 주어집니다. 다음 M줄에 연결 양 끝 번호가 주어집니다. 1≤N≤2,000, 0≤M≤2,000, 1≤S≤N, 0≤K≤N입니다.",
    "K회차에 처음 안내받은 곳의 수와 끝까지 안내받지 못한 곳의 수를 출력하세요.",
    "최초 통지 시점은 S로부터 간선 개수가 가장 적은 거리입니다.",
    "큐로 BFS를 하고 최초 방문 층을 저장합니다. 거리 K와 미방문을 따로 셉니다. O(N+M).", rounds,
    "6 4 2 2\n1 2\n2 3\n3 4\n4 5","1 1", ["1 0 1 0","4 3 1 2\n1 2\n1 3\n1 4","4 2 2 1\n1 2\n1 3"])


def fence(s):
    a=s.splitlines()[1:]
    h,w=len(a),len(a[0])
    reserved=set()
    count=0
    for i in range(h):
        for j in range(w):
            if a[i][j]!='.' and (i,j) not in reserved:
                count+=1
                todo=[(i,j)]
                reserved.add((i,j))
                while todo:
                    y,x=todo.pop()
                    for v,z in ((y-1,x),(y+1,x),(y,x-1),(y,x+1)):
                        if 0<=v<h and 0<=z<w and a[v][z]==a[y][x] and (v,z) not in reserved:
                            todo.append((v,z))
                            reserved.add((v,z))
    perimeter=0
    for y,x in reserved:
        perimeter+=sum(not(0<=v<h and 0<=z<w) or a[v][z]!=a[y][x]
                       for v,z in ((y-1,x),(y+1,x),(y,x-1),(y,x+1)))
    return count,perimeter


pack.add("green-roof-boundary", "옥상 녹지의 접한 테두리", "dfs matrix", "군락의 내부 이동 조건과 경계 길이",
    "지도에 A와 B 두 종류의 녹지가 있습니다. 같은 글자가 상하좌우로 이어지면 한 구역입니다. 빈 칸, 다른 종류, 지도 밖과 접한 각 변은 해당 녹지의 테두리로 셉니다.",
    "첫 줄에 H,W, 다음 H줄에 A, B, .으로 이루어진 폭 W의 지도가 주어집니다. 1≤H,W≤80입니다.",
    "녹지 구역 수와 각 구역 테두리 길이의 합을 출력하세요.",
    "A와 B가 맞닿은 변은 각 구역에서 자기 테두리로 한 번씩 셉니다.",
    "미방문 녹지마다 같은 글자 이웃으로 DFS를 합니다. 각 녹지 칸에서 같은 글자 이웃이 아닌 방향만 테두리에 더합니다. O(HW).", fence,
    grid(["ABA","A.."]),"3 14",[grid(["."]),grid(["AB"]),grid(["AAA","A.A","AAA"])])


def courier(s):
    (n,_,src,end),*edges=matrix(s)
    a=dist(graph(n,edges,True),[src])
    b=dist(graph(n,edges,True),[end])
    return a[end], b[src]


pack.add("two-way-delivery-test", "편도 골목의 왕복 배달 검사", "bfs graph", "방향 그래프에서 시작점을 바꿔 거리 비교",
    "한 번의 골목 이동은 1입니다. 배송 거점에서 목적지로 갈 때와 목적지에서 거점으로 돌아갈 때의 최소 이동 횟수를 각각 구하세요. 골목은 일부만 반대쪽으로 이어집니다.",
    "첫 줄에 N,M,S,T, 다음 M줄에 출발점과 도착점이 주어집니다. 번호는 1~N, 1≤N≤2,000, 0≤M≤3,000입니다.",
    "가는 거리와 돌아오는 거리를 출력하세요. 갈 수 없는 방향은 -1입니다.",
    "원래 그래프 그대로 시작점을 T로 바꾸면 돌아오는 경로를 찾을 수 있습니다.",
    "S와 T에서 각각 방향 그래프의 BFS를 실행합니다. 전체 O(N+M).", courier,
    "4 4 1 4\n1 2\n2 4\n4 3\n3 2","2 -1",
    ["1 0 1 1","2 1 1 2\n2 1","3 3 1 3\n1 2\n2 3\n3 1"])


def contest(s):
    (n,m,q),*data=matrix(s)
    g=graph(n,data[:m])
    out=[]
    for a,b in data[m:]:
        da=dist(g,[a])
        db=dist(g,[b])
        out.append(sum(x>=0 and (y<0 or x<y) for x,y in zip(da[1:],db[1:])))
    return out


pack.add("trail-first-aid", "숲길 구조팀의 선착 담당", "bfs graph queue", "복수 출발점의 거리와 미도달 규칙 비교",
    "두 구조팀이 서로 다른 지점에서 출발합니다. 간선을 지나가는 데 한 회차가 걸립니다. 어느 곳에 첫째 팀이 더 빨리 도착하면 담당입니다. 둘째 팀만 닿지 못하는 곳은 첫째 팀이 도착할 수 있을 때만 담당이며, 동률은 맡지 않습니다.",
    "첫 줄에 N,M,Q, 다음 M줄에 양방향 길, 이어 Q줄에 두 팀의 출발점이 주어집니다. 2≤N≤500, 0≤M≤700, 1≤Q≤30이고 번호는 1~N입니다. 한 질의에서 두 출발점은 다릅니다.",
    "질의 순서대로 첫째 팀 담당 수를 출력하세요.",
    "미방문 값 -1은 가까운 거리를 뜻하지 않습니다.",
    "질의마다 두 출발점에서 BFS를 실행합니다. 첫째 거리 유효 여부를 먼저 검사한 뒤 둘째 거리와 비교합니다. O(Q(N+M)).", contest,
    "6 3 2\n1 2\n2 3\n4 5\n1 3\n4 1","1 2",
    ["2 0 1\n2 1","3 2 1\n1 2\n2 3\n1 2","4 2 2\n1 2\n2 3\n1 4\n4 1"])


def gates(s):
    (n,_,k),*data=matrix(s)
    src=data[0]
    g=graph(n,data[1:])
    count=[0]*(k+1)
    for d in dist(g,src)[1:]:
        if 0<=d<=k:
            count[d]+=1
    return count


pack.add("magnet-gate-arrivals", "자석 표찰이 퍼진 층", "bfs graph queue", "다중 시작 거리의 분포 계산",
    "여러 지점에서 동시에 자석 표찰을 발급합니다. 다음 분마다 이미 표찰이 있는 지점의 모든 이웃이 표찰을 받습니다. 한 지점의 발급은 처음 한 번만 기록합니다.",
    "첫 줄에 N,M,K, 둘째 줄에 서로 다른 최초 발급 지점 번호가 하나 이상 주어집니다. 이어 M줄에 양방향 연결이 주어집니다. 1≤N≤2,000, 0≤M≤2,000, 0≤K≤1,000, 번호는 1~N입니다.",
    "0분부터 K분까지 매 분에 처음 발급받은 지점 수를 출력하세요.",
    "모든 최초 지점을 같은 층으로 큐에 넣습니다.",
    "거리 0에서 다중 시작 BFS를 합니다. 저장한 최초 거리가 0~K에 속할 때만 해당 칸의 수를 늘립니다. O(N+M+K).", gates,
    "7 5 3\n1 7\n1 2\n2 3\n3 4\n4 5\n5 7","2 2 2 0",
    ["1 0 3\n1","4 0 1\n1 3","5 4 0\n2 5\n1 2\n2 3\n3 4\n4 5"])


def switches(s):
    (n,_,src,end),*edges=matrix(s)
    g=[[] for _ in range(n+1)]
    for a,b,c in edges:
        g[a].append((b,c))
        g[b].append((a,c))
    q=deque([(src,2,0)])
    seen={(src,2)}
    while q:
        a,t,d=q.popleft()
        if a==end:
            return d
        for b,c in g[a]:
            if c!=t and (b,c) not in seen:
                seen.add((b,c))
                q.append((b,c,d+1))
    return -1


pack.add("quiet-loud-doors", "서로 다른 소리 문을 잇는 길", "bfs state-space-search graph", "도착 정점과 직전 간선 종류 함께 저장",
    "통로 문은 잔잔한 소리 또는 큰 소리를 냅니다. 같은 종류의 문을 연달아 통과할 수 없습니다. 처음에는 어떤 문으로 시작해도 됩니다.",
    "첫 줄에 N,M,S,T, 이어 M줄에 양방향 연결의 끝점 두 개와 소리 종류 0 또는 1이 주어집니다. 1≤N≤2,000, 0≤M≤2,000, 번호는 1~N입니다.",
    "목적지까지 최소 문 통과 수를 출력하세요. 불가능하면 -1입니다.",
    "같은 정점에 조용한 문으로 들어온 경우와 큰 소리 문으로 들어온 경우는 다음 선택이 다릅니다.",
    "상태를 (정점, 직전 종류)로 확장합니다. 다른 종류로만 간선을 따라가며 각 상태의 첫 방문을 기록합니다. O(N+M).", switches,
    "5 4 1 5\n1 2 0\n2 5 0\n1 3 1\n3 2 0","-1",
    ["1 0 1 1","2 1 1 2\n1 2 1","4 4 1 4\n1 3 0\n3 4 1\n1 2 1\n2 3 0"])


def convey(s):
    (n,_,k),*edges=matrix(s)
    g=graph(n,edges)
    d=dist(g,[1])
    path_count=[0]*(n+1)
    path_count[1]=1
    for u in sorted(range(1,n+1),key=d.__getitem__):
        if d[u]<0:
            continue
        for v in g[u]:
            if d[v]==d[u]+1:
                path_count[v]=(path_count[v]+path_count[u])%k
    return d[n],path_count[n]%k


pack.add("menu-route-counts", "체험장에서의 최단 스탬프 순서", "bfs graph dynamic-programming", "거리 층을 따라 최단 경로 가짓수 전파",
    "체험 구역 1에서 최종 구역 N까지 최단 이동을 계획합니다. 이동 수가 같은 최단 계획이라도 방문한 번호의 순서가 다르면 다른 계획입니다.",
    "첫 줄에 N,M,P, 다음 M줄에 양방향 연결이 주어집니다. 1≤N≤2,000, 0≤M≤3,000, 2≤P≤10⁹입니다. 자기 연결과 중복 연결은 없습니다.",
    "최단 이동 수와 최단 경로 수를 P로 나눈 나머지를 출력하세요. 도착할 수 없으면 -1 0입니다.",
    "같은 거리의 정점끼리 이동하면 최단 경로에 포함되지 않습니다.",
    "BFS로 거리 층을 구한 뒤 d가 정확히 1 증가하는 간선으로만 경로 수를 누적합니다. BFS 발견 순서를 쓰면 O(N+M)입니다.", convey,
    "5 5 99\n1 2\n1 3\n2 4\n3 4\n4 5","3 2",
    ["1 0 3","3 1 7\n1 2","4 4 2\n1 2\n1 3\n2 4\n3 4"])


def broadcast(s):
    (n,_),dur,*edges=matrix(s)
    g=graph(n,edges,True)
    count=[0]*(n+1)
    finishes=[0]+dur[:]
    for u,v in edges:
        count[v]+=1
    q=deque(i for i in range(1,n+1) if not count[i])
    visited=0
    while q:
        here=q.popleft()
        visited+=1
        for v in g[here]:
            finishes[v]=max(finishes[v],finishes[here]+dur[v-1])
            count[v]-=1
            if count[v]==0:
                q.append(v)
    return max(finishes) if visited==n else -1


pack.add("relay-rehearsal", "합동 중계의 선행 준비", "topological-sort dynamic-programming graph", "진입차수와 경로 최대 종료를 같이 갱신",
    "중계 준비 작업은 선행 작업이 모두 끝나면 즉시 시작할 수 있습니다. 선행 관계가 없는 작업은 동시에 진행할 수 있습니다. 모두 끝나는 시각을 구하세요.",
    "첫 줄에 N,M, 둘째 줄에 작업 시간 N개, 다음 M줄에 먼저 끝나야 할 작업과 이후 작업이 주어집니다. 번호는 1~N, 1≤N≤2,000, 0≤M≤3,000, 1≤시간≤10⁹입니다.",
    "최초 전체 완료 시각을 출력하세요. 선행 관계에 순환이 있어 완수할 수 없으면 -1입니다.",
    "시간을 더해 갈 작업은 모든 선행 작업이 처리된 뒤 큐에 들어갑니다.",
    "위상 정렬하면서 각 후속 작업의 완료 후보를 선행 완료+자기 시간으로 갱신합니다. 전체 방문 수가 부족하면 순환입니다. O(N+M).", broadcast,
    "4 3\n2 4 1 3\n1 3\n2 3\n3 4","8",
    ["1 0\n9","3 3\n2 3 4\n1 2\n2 3\n3 1","4 1\n1 9 2 5\n1 3"])


def the_key(s):
    (n,_,src,end,mask),*edges=matrix(s)
    g=[[] for _ in range(n+1)]
    for a,b,require,toggle in edges:
        g[a].append((b,require,toggle))
    q=deque([(src,mask,0)])
    seen={(src,mask)}
    while q:
        a,m,d=q.popleft()
        if a==end and not m:
            return d
        for b,r,t in g[a]:
            if m&r==r and (b,m^t) not in seen:
                seen.add((b,m^t))
                q.append((b,m^t,d+1))
    return -1


pack.add("signal-board-pass", "신호판 상태를 맞추는 통과", "bfs bitmask state-space-search graph", "출입 조건과 상태 변환을 분리한 확장 BFS",
    "세 개 신호등의 켜짐 상태를 가지고 통로를 지납니다. 통로는 요구 신호들이 모두 켜져 있어야 들어갈 수 있습니다. 지나면서 지정된 신호들의 상태가 반전됩니다. T에 도착하더라도 세 신호가 전부 꺼져 있어야 마칩니다.",
    "첫 줄에 N,M,S,T,초기 마스크, 이어 M줄에 방향 간선의 출발, 도착, 요구 마스크, 반전 마스크가 주어집니다. 1≤N≤1,000, 0≤M≤2,000, 번호는 1~N, 마스크는 0~7입니다.",
    "최소 통과 횟수를 출력하세요. 불가능하면 -1입니다.",
    "문 통과 가능 여부는 반전시키기 이전의 상태로 검사해야 합니다.",
    "정점과 3비트 상태를 방문 키로 둡니다. 요구 조건은 AND, 통과 뒤 반전은 XOR로 처리합니다. T에서 마스크가 0인 첫 BFS 상태가 답입니다. O(8(N+M)).", the_key,
    "4 4 1 4 3\n1 4 0 0\n1 2 1 1\n2 3 2 2\n3 4 0 0","3",
    ["1 0 1 1 0","1 0 1 1 1","2 2 1 2 7\n1 2 7 3\n2 2 4 4"])


def schools(s):
    (n,_),*edges=matrix(s)
    g=graph(n,edges,True)
    rg=graph(n,[(b,a) for a,b in edges],True)
    seen=set()
    order=[]
    for u in range(1,n+1):
        stack=[(u,False)]
        while stack:
            v,close=stack.pop()
            if close:
                order.append(v)
            elif v not in seen:
                seen.add(v)
                stack.append((v,True))
                stack.extend((w,False) for w in g[v])
    comp=[-1]*(n+1)
    sizes=[]
    for u in reversed(order):
        if comp[u]>=0:
            continue
        group=len(sizes)
        q=[u]
        comp[u]=group
        size=0
        while q:
            v=q.pop()
            size+=1
            for w in rg[v]:
                if comp[w]<0:
                    comp[w]=group
                    q.append(w)
        sizes.append(size)
    incoming={comp[b] for a,b in edges if comp[a]!=comp[b]}
    return len(sizes)-len(incoming), max(sizes)


pack.add("library-signal-islands", "도서관 알림망의 발신 거점", "scc dfs graph", "순환을 압축해 진입 없는 그룹 찾기",
    "각 도서관은 정해진 다른 곳에 알림을 보냅니다. 알림을 받은 곳도 방향 링크를 따라 재전송합니다. 직접 알림을 넣어야 할 거점 수의 최솟값과, 서로가 서로에게 닿는 최대 그룹의 크기가 필요합니다.",
    "첫 줄에 N,M, 이어 M줄에 출발·도착 번호가 주어집니다. 번호는 1~N, 1≤N≤2,000, 0≤M≤3,000입니다.",
    "필요한 초기 거점 수와 최대 그룹 크기를 출력하세요.",
    "상호 도달하는 곳들을 압축하면 순환 없는 방향 그래프가 됩니다.",
    "두 방향의 DFS로 강한 연결 요소를 찾습니다. 다른 요소에서 들어오는 간선이 없는 요소마다 시작이 하나 필요합니다. 나머지 요소는 그런 요소 중 하나에서 도달합니다. O(N+M).", schools,
    "7 7\n1 2\n2 1\n2 3\n3 4\n4 5\n5 3\n6 7","2 3",
    ["1 0","3 0","4 5\n1 2\n2 3\n3 1\n3 4\n4 1"])


def patrol(s):
    (n,m,k),*data=matrix(s)
    stamps=data[0]
    g=graph(n,data[1:m+1])
    full=(1<<k)-1
    start=1,stamps[0]
    q=deque([start])
    distance={start:0}
    ways={start:1}
    while q:
        current=q.popleft()
        u,mask=current
        d=distance[current]
        if u==n and mask==full:
            return d,ways[current]
        for v in g[u]:
            key=(v,mask|stamps[v-1])
            if key not in distance:
                distance[key]=d+1
                ways[key]=0
                q.append(key)
            if distance[key]==d+1:
                ways[key]=(ways[key]+ways[current])%1_000_000_007
    return -1,0


pack.add("campus-ink-passport", "공방 거리의 잉크 여권", "state-space-search bfs bitmask graph dynamic-programming", "확장 상태 그래프에서 최단 이동과 경로 수 세기",
    "1번 공방에서 출발하여 N번 공방으로 갑니다. 각 공방을 방문할 때 거기서 제공하는 색 도장을 모두 받습니다. 필요 색을 전부 모아야만 N번에서 퇴장할 수 있습니다. 지났던 공방을 다시 지나도 됩니다.",
    "첫 줄에 N,M,K, 둘째 줄에 각 공방이 제공하는 도장들의 비트마스크 N개, 이후 M줄에 양방향 길의 끝 번호 두 개가 주어집니다. 중복 길과 자기 연결은 없습니다. 1≤N≤700, 0≤M≤1,500, 1≤K≤7, 마스크는 0~2ᴷ−1입니다.",
    "최소 이동 수와 그 길이로 가능한 경로 수를 1,000,000,007로 나눈 나머지를 출력하세요. 방문한 공방 번호 순서로 경로를 구별합니다. 불가능하면 -1 0입니다.",
    "같은 도장 상태를 같은 최단 거리로 만드는 서로 다른 직전 상태가 있을 수 있습니다.",
    "정점과 도장 마스크를 상태로 BFS를 합니다. 이동 때 도착 공방의 마스크를 OR합니다. 이미 본 상태도 거리가 현재 거리+1이면 경우의 수를 더합니다. O((N+M)2ᴷ).", patrol,
    "5 4 3\n1 0 2 0 4\n1 2\n2 5\n2 3\n3 4","4 1",
    ["1 0 1\n0","1 0 1\n1","3 1 2\n1 0 2\n1 2","4 4 3\n0 3 4 0\n1 2\n2 3\n3 4\n1 4",
     "4 4 2\n1 0 0 2\n1 2\n1 3\n2 4\n3 4"])
