from collections import deque
from heapq import heappop, heappush
from math import inf

from .authoring import Pack, matrix

pack=Pack("shortest-path")


def network(n,edges,reverse=False):
    g=[[] for _ in range(n+1)]
    for a,b,w in edges:
        if reverse:
            a,b=b,a
        g[a].append((b,w))
    return g


def dijkstra(g,starts):
    d=[inf]*len(g)
    heap=[]
    for u,cost in starts:
        if cost<d[u]:
            d[u]=cost
            heappush(heap,(cost,u))
    while heap:
        c,u=heappop(heap)
        if c!=d[u]:
            continue
        for v,w in g[u]:
            new=c+w
            if new<d[v]:
                d[v]=new
                heappush(heap,(new,v))
    return d


def signed_cost(x):
    return -1 if x==inf else x


def pickups(s):
    (n,_,src,k),prices,*e=matrix(s)
    d=dijkstra(network(n,e),[(src,0)])
    best=min((t+p,i) for i,(t,p) in enumerate(zip(d[1:],prices),1) if i!=src and p<=k) if any(i!=src and p<=k for i,p in enumerate(prices,1)) else (inf,0)
    return (-1,0) if best[0]==inf else best


pack.add("first-ink-pickup", "인쇄용 잉크의 구매처 선택", "dijkstra graph heap", "최단 거리 뒤 구매 한도와 동률 적용",
    "인쇄소 S에서 다른 판매점 한 곳으로 가 잉크를 삽니다. 잉크 가격 자체는 K 이하여야 합니다. 이동비와 잉크 가격의 합을 최소화합니다. 이동 중 지나간 곳에서는 사지 않습니다.",
    "첫 줄에 N,M,S,K, 둘째 줄에 각 장소의 가격 N개, 다음 M줄에 방향 도로의 출발, 도착, 비용이 주어집니다. 1≤N≤1,000, 0≤M≤2,000, 0≤가격, 비용,K≤10⁹, 장소는 1~N입니다.",
    "최소 총비용과 판매점 번호를 출력하세요. 총비용 동률이면 번호가 작은 곳입니다. 가능한 곳이 없으면 -1 0입니다.",
    "이동비는 한 번의 최단 거리 탐색으로 모든 판매점에 대해 얻을 수 있습니다.",
    "S에서 다익스트라를 한 뒤 가격 제한을 만족하는 도달 가능한 판매점을 순회합니다. 각 거리와 가격의 합으로 동률까지 비교합니다. O(N+M log(M+1)).", pickups,
    "4 4 1 8\n0 4 8 1\n1 2 6\n1 3 1\n3 2 1\n2 4 7","6 2",
    ["1 0 1 5\n0","3 1 1 9\n0 4 6\n2 3 1","3 2 1 5\n0 3 4\n1 2 2\n1 3 1"])


def checkpoint(s):
    (n,_,src,mark,end),*e=matrix(s)
    g=network(n,e)
    return signed_cost(dijkstra(g,[(src,0)])[mark]+dijkstra(g,[(mark,0)])[end])


pack.add("pottery-inspection-stop", "도자기 운송의 검수 경유", "dijkstra graph", "필수 경유지를 기준으로 거리를 합성",
    "출발지에서 도자기를 싣고 종료 지점까지 갑니다. 반드시 지정된 검수 지점을 방문해야 합니다. 같은 지점을 여러 번 지날 수 있으며 검수에는 시간이 들지 않습니다.",
    "첫 줄에 N,M,S,P,T, 다음 M줄에 방향 도로의 출발, 도착, 시간 W가 주어집니다. 1≤N≤1,000, 0≤M≤2,000, 번호는 1~N, 0≤W≤10⁹입니다.",
    "검수를 포함하는 최소 시간을 출력하세요. 불가능하면 -1입니다.",
    "P를 처음 지나는 지점에서 경로를 두 조각으로 나눌 수 있습니다.",
    "S에서 P와 P에서 T까지 다익스트라 거리의 합을 구합니다. 한쪽이라도 갈 수 없으면 불가능합니다. O(N+M log(M+1)).", checkpoint,
    "4 5 1 3 4\n1 4 1\n1 2 3\n2 3 4\n3 4 2\n1 3 13","9",
    ["1 0 1 1 1","3 1 1 2 3\n1 2 5","3 3 1 3 1\n1 2 0\n2 3 4\n3 1 8"])


def routes(s):
    (n,_,start,end),*e=matrix(s)
    g=network(n,e)
    h=[(0,0,start)]
    best=[(inf,inf)]*(n+1)
    best[start]=(0,0)
    while h:
        price,k,u=heappop(h)
        if best[u]!=(price,k):
            continue
        if u==end:
            return price,k
        for v,w in g[u]:
            if (price+w,k+1)<best[v]:
                best[v]=price+w,k+1
                heappush(h,(price+w,k+1,v))
    return -1,0


pack.add("lighthouse-relays", "등대 순회전의 최소 중계", "dijkstra graph heap", "비용과 간선 수의 우선순위 쌍",
    "등대 사이 중계 비용을 최소화합니다. 비용이 같은 경로 중에서는 중계에 사용한 방향 연결 수가 가장 적은 것을 고릅니다.",
    "첫 줄에 N,M,S,T, 이어 M줄에 출발·도착 번호와 비용이 주어집니다. 1≤N≤1,000, 0≤M≤2,000, 번호는 1~N, 0≤비용≤10⁹입니다.",
    "최소 비용과 그때의 최소 연결 수를 출력하세요. 불가능하면 -1 0입니다.",
    "힙과 거리 배열 모두에서 같은 사전식 기준을 사용하세요.",
    "거리 대신 (비용, 연결 수)를 비교합니다. 한 연결을 늘리면 연결 수가 1 늘어나고 비용도 줄지 않으므로 다익스트라 확정 성질이 유지됩니다. O(N+M log(M+1)).", routes,
    "4 4 1 4\n1 2 0\n2 4 5\n1 4 5\n2 1 0","5 1",
    ["1 0 1 1","2 1 1 2\n2 1 5","3 3 1 3\n1 3 9\n1 2 0\n2 3 0"])


def door(s):
    (n,m,k),*data=matrix(s)
    sources=data[m:]
    values=dijkstra(network(n,data[:m]),sources)
    return [signed_cost(x) for x in values[1:]]


pack.add("field-sound-starts", "잔향 기록기의 시차 있는 발신", "dijkstra graph heap", "비용이 다른 다중 시작 상태",
    "몇 발신점이 서로 다른 시각에 신호를 보냅니다. 신호는 방향 링크를 지나 각 링크 시간만큼 늦어집니다. 한 기록점이 실제로 신호를 처음 받는 시각을 모두 구하세요.",
    "첫 줄에 N,M,K, 다음 M줄에 출발, 도착, 소요 시간, 이어 K줄에 발신점과 첫 발신 시각이 주어집니다. 1≤N≤1,000, 0≤M≤2,000, 1≤K≤N, 발신점은 서로 다릅니다. 시각과 시간은 0~10⁹입니다.",
    "1번부터 가장 이른 수신 시각을 출력하세요. 수신 불가는 -1입니다.",
    "한 발신점의 첫 발신보다 다른 곳에서 도착한 신호가 더 빠를 수 있습니다.",
    "각 발신점을 자기 발신 시각과 함께 힙에 넣습니다. 이는 새로운 가상 시작점에서 발신 시각을 비용으로 하는 링크를 만든 것과 같습니다. 다익스트라로 O(N+(M+K) log(M+K+1)).", door,
    "5 4 2\n1 2 1\n2 3 5\n4 3 2\n3 1 2\n1 6\n4 1","5 6 3 1 -1",
    ["1 0 1\n1 8","3 0 2\n1 0\n2 2","3 3 1\n1 2 0\n2 1 0\n2 3 0\n1 9"])


def meeting(s):
    (n,_,home),rent,*e=matrix(s)
    forward=dijkstra(network(n,e),[(home,0)])
    back=dijkstra(network(n,e,True),[(home,0)])
    c,i=min((forward[i]+back[i]+rent[i-1],i) for i in range(1,n+1) if i!=home)
    return (c,i) if c<inf else (-1,0)


pack.add("theater-return-quote", "소극장 후보의 왕복 견적", "dijkstra graph heap", "원점으로 돌아오는 비용을 역방향 그래프에서 구하기",
    "창고 S에서 공연장을 들렀다가 같은 창고로 돌아옵니다. 공연장 대관료와 방향 길의 이동비를 모두 합쳐 최소인 공연장을 골라야 합니다.",
    "첫 줄에 N,M,S, 둘째 줄에 각 장소의 대관료 N개, 이어 M줄에 방향 도로의 양 끝과 비용이 주어집니다. 2≤N≤1,000, 0≤M≤2,000, 번호는 1~N, 비용과 대관료는 0~10⁹입니다.",
    "창고를 제외한 공연장 중 최소 비용과 그 번호를 출력하세요. 동률이면 번호가 작은 곳입니다. 왕복 가능한 곳이 없으면 -1 0입니다.",
    "모든 장소에서 창고까지 비용을 찾기 위해 장소마다 탐색할 필요는 없습니다.",
    "간선을 뒤집고 S에서 거리 탐색하면 원래 방향의 왕복 중 귀로가 됩니다. 정방향 비용과 대관료를 더해 비교합니다. O(N+M log(M+1)).", meeting,
    "4 5 2\n8 0 2 3\n2 1 4\n1 2 4\n2 3 5\n3 2 1\n2 4 0","8 3",
    ["2 0 1\n0 8","2 2 2\n5 0\n1 2 0\n2 1 0","3 4 1\n0 1 2\n1 2 1\n2 1 9\n1 3 1\n3 1 1"])


def crossing(s):
    (n,_,a,b),*e=matrix(s)
    d=[inf]*(n+1)
    d[a]=0
    q=deque([(0,a)])
    g=network(n,e)
    while q:
        cost,u=q.popleft()
        if cost!=d[u]:
            continue
        for v,w in g[u]:
            if cost+w<d[v]:
                d[v]=cost+w
                (q.append if w else q.appendleft)((d[v],v))
    return signed_cost(d[b])


pack.add("marsh-guide-boards", "습지 안내판을 세우는 순찰", "zero-one-bfs deque graph", "이동 횟수와 유료 이동 수 분리",
    "습지 구간을 지나려면 일부 길에 새 안내판을 한 장 설치해야 합니다. 한 번의 이동에 필요한 새 안내판은 0장 또는 1장입니다. 출구에 이르는 동안 설치하는 안내판 수를 최소화하세요.",
    "첫 줄에 N,M,S,T, 다음 M줄에 방향 길의 출발, 도착, 필요한 안내판 수 0 또는 1이 주어집니다. 1≤N≤2,000, 0≤M≤3,000, 번호는 1~N입니다.",
    "최소 설치 수를 출력하세요. 도착할 수 없으면 -1입니다.",
    "이동 횟수가 늘더라도 표지 없는 연결만 타면 비용은 그대로입니다.",
    "다음 비용이 줄어들면 0인 연결은 덱 앞, 1인 연결은 덱 뒤에 넣습니다. 이 거리에서 최신인 항목만 처리합니다. O(N+M).", crossing,
    "5 5 1 5\n1 5 1\n1 2 0\n2 3 0\n3 4 0\n4 5 0","0",
    ["1 0 1 1","2 1 1 2\n2 1 1","4 4 1 4\n1 2 0\n2 3 1\n3 4 1\n1 3 1"])


def ramps(s):
    (n,_,start,end),*e=matrix(s)
    d=[inf]*(n+1)
    d[start]=0
    g=network(n,e)
    q=[(0,start)]
    while q:
        now,u=heappop(q)
        if now!=d[u]:
            continue
        for v,w in g[u]:
            travel=now+((-now)%w)+1
            if travel<d[v]:
                d[v]=travel
                heappush(q,(travel,v))
    return signed_cost(d[end])


pack.add("clockwork-footbridges", "정각에 열리는 공중 연결로", "dijkstra graph", "도착 시각에 따라 달라지는 간선 비용",
    "연결로마다 출입문이 주기 P의 배수 시각에만 열립니다. 해당 시각에 출발하면 1분 후 반대편에 닿습니다. 각 지점에서 원하는 만큼 기다릴 수 있습니다.",
    "첫 줄에 N,M,S,T, 다음 M줄에 연결로의 방향 양 끝과 주기 P가 주어집니다. 1≤N≤1,000, 0≤M≤2,000, 1≤P≤10⁹이며 번호는 1~N입니다. S에는 시각 0에 있습니다.",
    "T에 닿는 가장 빠른 시각을 출력하세요. 불가능하면 -1입니다.",
    "시각이 이미 P의 배수면 기다릴 시간은 0입니다.",
    "정점까지의 최초 도착 시각으로 가장 빠른 탑승을 계산합니다. 더 일찍 도착한 사람은 기다려 늦은 사람의 모든 선택을 흉내 낼 수 있으므로 다익스트라를 적용할 수 있습니다. O(N+M log(M+1)).", ramps,
    "5 5 1 5\n1 2 10\n2 5 6\n1 3 20\n3 4 2\n4 5 1","4",
    ["1 0 1 1","3 1 1 3\n1 2 2","3 2 1 3\n1 2 3\n2 3 1000000000"])


def docks(s):
    (n,_,start,end,delay),*e=matrix(s)
    g=[[] for _ in range(n+1)]
    for u,v,w,c in e:
        g[u].append((v,w,c))
    d={(start,2):0}
    pq=[(0,start,2)]
    while pq:
        cost,u,p=heappop(pq)
        if cost!=d[u,p]:
            continue
        if u==end:
            return cost
        for v,w,c in g[u]:
            new=cost+w+(delay if p<2 and p!=c else 0)
            if new<d.get((v,c),inf):
                d[v,c]=new
                heappush(pq,(new,v,c))
    return -1


pack.add("old-city-towpath", "구시가 운하의 운송 방식 전환", "dijkstra graph heap state-space-search", "운송 방식 전환 비용을 상태에 포함",
    "각 운하 연결은 두 가지 방식 중 하나를 사용합니다. 직전과 다른 방식의 간선을 지나기 시작하면 변환 시간 P가 더 걸립니다. 첫 연결은 변환 시간이 없습니다.",
    "첫 줄에 N,M,S,T,P, 이후 M줄에 출발, 도착, 기본 시간, 방식 0 또는 1이 주어집니다. 1≤N≤1,000, 0≤M≤2,000, 0≤시간,P≤10⁹이고 번호는 1~N입니다.",
    "가능한 최소 시간을 출력하세요. 불가능하면 -1입니다.",
    "같은 부두에서 다른 방식으로 도착한 비용을 섞으면 안 됩니다.",
    "정점을 직전 방식으로 나눠서 다익스트라를 합니다. 최초 상태에는 아직 방식이 없다는 표시를 둡니다. O(N+M log(M+1)).", docks,
    "4 5 1 4 7\n1 2 1 0\n2 4 1 1\n1 3 5 1\n3 4 1 1\n1 4 12 0","6",
    ["1 0 1 1 0","2 1 2 1 1\n1 2 5 0","3 3 1 3 100\n1 2 1 0\n1 2 9 1\n2 3 1 1"])


def cap_route(s):
    (n,_,a,b,k),*e=matrix(s)
    g=network(n,e)
    d={(a,0,0):0}
    h=[(0,a,0,0)]
    while h:
        c,u,used,last=heappop(h)
        if d[u,used,last]!=c:
            continue
        if u==b:
            return c
        for v,w in g[u]:
            possibilities=[(used,0,c+w)]
            if used<k and not last:
                possibilities.append((used+1,1,c+w//2))
            for j,z,f in possibilities:
                if f<d.get((v,j,z),inf):
                    d[v,j,z]=f
                    heappush(h,(f,v,j,z))
    return -1


pack.add("nonadjacent-fare-passes", "연속 사용 금지 운행 쿠폰", "dijkstra graph state-space-search", "제한 횟수와 직전 할인 여부의 조합",
    "쿠폰은 방향 노선 한 번의 요금을 절반으로 내림합니다. K장까지 쓸 수 있지만 연달아 지나는 두 노선에는 쓸 수 없습니다. 노선을 여러 번 지나도 됩니다.",
    "첫 줄에 N,M,S,T,K, 다음 M줄에 방향 노선의 양 끝과 요금이 주어집니다. 1≤N≤600, 0≤M≤1,500, 0≤K≤8, 0≤요금≤10⁹입니다.",
    "최소 요금을 출력하세요. 도착 불가면 -1입니다.",
    "쿠폰을 같은 수만큼 써도 직전 간선이 할인이면 다음 선택이 다릅니다.",
    "정점, 이미 쓴 쿠폰 수, 바로 전에 할인했는지를 거리 배열로 관리합니다. 일반 간선은 직전 표시를 지우고, 할인 간선은 이전 표시가 없을 때만 엽니다. 확장 간선은 모두 음이 아니므로 다익스트라가 됩니다.", cap_route,
    "4 4 1 4 2\n1 2 8\n2 3 8\n3 4 10\n1 4 40","17",
    ["1 0 1 1 0","3 2 1 3 2\n1 2 9\n2 3 9","3 3 1 3 2\n1 2 11\n2 2 0\n2 3 11"])


def rebates(s):
    (n,_,start,end),*e=matrix(s)
    d=[inf]*(n+1)
    d[start]=0
    for _ in range(n-1):
        changed=False
        for u,v,w in e:
            if d[u]+w<d[v]:
                d[v]=d[u]+w
                changed=True
        if not changed:
            break
    edges=network(n,e)
    q=deque(v for u,v,w in e if d[u]+w<d[v])
    bad=set(q)
    while q:
        u=q.popleft()
        for v,_ in edges[u]:
            if v not in bad:
                bad.add(v)
                q.append(v)
    return "LOOP" if end in bad else "NONE" if d[end]==inf else d[end]


pack.add("repair-credit-circuit", "수리 부품 교환소의 적립 순환", "bellman-ford bfs graph", "목적지에 영향을 주는 음의 순환만 구분",
    "교환 경로의 이동 비용은 적립으로 음수가 될 수 있습니다. 반복 이동이 허용됩니다. 목적지까지 가는 비용을 얼마든지 낮출 수 있는 경우와 도착할 수 없는 경우를 구분하세요.",
    "첫 줄에 N,M,S,T, 다음 M줄에 방향 링크의 양 끝과 부호 있는 비용이 주어집니다. 1≤N≤400, 0≤M≤1,500, |비용|≤10⁸이고 번호는 1~N입니다.",
    "비용을 무한히 낮출 수 있으면 LOOP, 도착 불가면 NONE, 그 외에는 최소 비용 정수를 출력하세요.",
    "S에서 닿아도 T로 갈 수 없는 순환은 답에 영향을 주지 않습니다.",
    "벨만 포드로 N−1라운드를 실행합니다. 이후 여전히 개선되는 연결의 도착점들을 큐에 넣어 방향 도달성을 확인합니다. T가 그 안에 있으면 LOOP입니다. O(NM).", rebates,
    "5 5 1 5\n1 2 0\n2 3 0\n3 2 -1\n1 4 3\n4 5 5","8",
    ["1 0 1 1","2 0 1 2","4 4 1 4\n1 2 0\n2 3 -1\n3 2 0\n3 4 10"])


def lab(s):
    (n,m,q),*data=matrix(s)
    d=[[inf]*(n+1) for _ in range(n+1)]
    for i in range(1,n+1):
        d[i][i]=0
    for a,b,h in data[:m]:
        d[a][b]=min(d[a][b],h)
    for k in range(1,n+1):
        for a in range(1,n+1):
            for b in range(1,n+1):
                d[a][b]=min(d[a][b],max(d[a][k],d[k][b]))
    return [signed_cost(d[a][b]) for a,b in data[m:]]


pack.add("museum-humidity-limit", "박물관 이송의 습도 상한", "floyd-warshall graph matrix", "합 대신 최댓값을 최소화하는 모든 쌍 경로",
    "보관 상자를 옮길 때 지나간 통로 중 가장 습한 통로를 기준으로 포장 등급을 정합니다. 서로 다른 출발지와 도착지에서 필요한 포장 등급의 최솟값을 각각 구하세요.",
    "첫 줄에 N,M,Q, 이어 M줄에 방향 통로의 양 끝과 습도 H, 그다음 Q줄에 출발·도착이 주어집니다. 1≤N≤90, 0≤M≤2,000, 1≤Q≤800, 0≤H≤10⁹입니다.",
    "각 질의의 최소 최대 습도를 출력하세요. 같은 위치는 0, 갈 수 없으면 -1입니다.",
    "두 경로를 이어 붙일 때 필요한 포장 등급은 두 등급의 최대입니다.",
    "플로이드 워셜에서 덧셈을 max로 바꿉니다. 중간 정점마다 이전 등급과 경유 경로의 두 등급 중 큰 값을 비교합니다. O(N³+M+Q).", lab,
    "4 4 3\n1 4 9\n1 2 2\n2 3 5\n3 4 3\n1 4\n4 1\n3 3","5 -1 0",
    ["1 0 1\n1 1","2 2 2\n1 2 5\n1 2 3\n1 2\n2 1","3 3 1\n1 2 9\n2 3 1\n1 3 8\n1 3"])


def drones(s):
    (n,_,a,b,limit),*e=matrix(s)
    g=[[] for _ in range(n+1)]
    for u,v,t,w in e:
        g[u].append((v,t,w))
    best=[[inf]*(n+1) for _ in range(limit+1)]
    best[0][a]=0
    out=(inf,0)
    for t in range(limit+1):
        out=min(out,(best[t][b],t))
        for u,val in enumerate(best[t][1:],1):
            if val==inf:
                continue
            for v,dt,w in g[u]:
                if t+dt<=limit:
                    best[t+dt][v]=min(best[t+dt][v],val+w)
    return (-1,-1) if out[0]==inf else out


pack.add("storm-sample-dispatch", "폭풍 전 시료 운송", "dynamic-programming graph state-space-search", "시간 자원 위에서 비용 경로를 최적화",
    "시료를 제한 시간 안에 운송합니다. 각 방향 통로의 소요 시간과 비용은 별개입니다. 제한 안에서 비용이 가장 적은 계획을 고르고, 최소 비용이 같다면 더 빨리 도착하는 것을 고릅니다.",
    "첫 줄에 N,M,S,T,L, 이어 M줄에 방향 통로의 양 끝, 소요 시간, 비용을 줍니다. 1≤N≤350, 0≤M≤1,500, 0≤L≤300, 1≤시간≤300, 0≤비용≤10⁹입니다.",
    "최소 비용과 도착 시각을 출력하세요. 불가능하면 -1 -1입니다.",
    "같은 장소에서는 비용이 낮은 대신 시간이 늦은 경로가 더 좋다고 단정할 수 없습니다.",
    "시간을 하나의 차원으로 두고 정확히 t에 u에 도착한 최소 비용을 관리합니다. 연결 시간은 양수이므로 t를 증가시키며 갱신합니다. 최종 후보를 비용과 시간 순으로 비교합니다. O((N+M)(L+1)).", drones,
    "4 5 1 4 6\n1 4 3 15\n1 2 4 0\n2 4 3 0\n1 3 2 7\n3 4 2 7","14 4",
    ["1 0 1 1 0","2 1 1 2 3\n1 2 5 8","3 3 1 3 8\n1 3 8 5\n1 2 2 2\n2 3 2 3"])
