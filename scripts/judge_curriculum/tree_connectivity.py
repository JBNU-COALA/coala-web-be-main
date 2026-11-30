from .authoring import Pack, ints, matrix

pack=Pack("tree-connectivity")


class Groups:
    def __init__(self,n):
        self.p=list(range(n+1))
        self.size=[1]*(n+1)

    def root(self,x):
        while self.p[x]!=x:
            self.p[x]=self.p[self.p[x]]
            x=self.p[x]
        return x

    def join(self,x,y):
        a,b=self.root(x),self.root(y)
        if a==b:
            return a,0
        if self.size[a]<self.size[b]:
            a,b=b,a
        self.p[b]=a
        self.size[a]+=self.size[b]
        return a,b


def rooted(n,edges,start=1):
    g=[[] for _ in range(n+1)]
    for a,b,*weights in edges:
        w=weights[0] if weights else 1
        g[a].append((b,w))
        g[b].append((a,w))
    parent=[0]*(n+1)
    weight=[0]*(n+1)
    depth=[0]*(n+1)
    order=[start]
    for a in order:
        for b,w in g[a]:
            if b!=parent[a]:
                parent[b]=a
                weight[b]=w
                depth[b]=depth[a]+1
                order.append(b)
    return order,parent,weight,depth


def bunk(s):
    n,*p=ints(s)
    children=[0]*(n+1)
    for x in p:
        children[x]+=1
    return children[1:].count(0),max(children)


pack.add("branching-dens", "굴 입구의 나뉘는 갈래", "tree array", "루트 트리에서 자식과 잎 구분",
    "굴 구조가 나무 형태입니다. 한 굴방에서 직접 갈라지는 방이 하나도 없으면 끝방으로 부릅니다. 갈라짐이 가장 많은 방의 직접 갈래 수가 궁금합니다.",
    "첫 줄에 N, 이후 2번부터 N번까지 각 방의 부모 번호 N−1개가 공백으로 주어집니다. N=1이면 부모 번호가 없습니다. 1≤N≤3,000이며 루트는 1입니다.",
    "끝방 수와 한 방의 최대 직접 갈래 수를 출력하세요.",
    "부모 목록에 등장한 횟수가 그 방의 자식 수입니다.",
    "번호별 등장 빈도를 셉니다. 0회인 번호는 잎이고 최댓값은 최대 갈래입니다. O(N).", bunk,
    "6\n1 1 2 2 4","3 2", ["1","3\n1 2","5\n1 1 1 1"])


def trees(s):
    (n,q),weights,*a=matrix(s)
    order,p,_,_=rooted(n,a[:n-1])
    gets=[0]+weights[:]
    for u in reversed(order[1:]):
        gets[p[u]]+=gets[u]
    return [gets[i] for i in a[-1]]


pack.add("grafting-site-sums", "접붙인 가지 아래의 무게", "tree tree-dp", "자식부터 루트까지 부분 트리 합",
    "1번 가지가 뿌리입니다. 각 가지에 무게가 있고, 가지 하나를 고르면 거기서 시작하는 아래쪽 전체의 무게를 구합니다. 해당 가지도 포함합니다.",
    "첫 줄에 N,Q, 둘째 줄에 가지 무게 N개, 다음 N−1줄에 트리 연결, 마지막에 질의 번호 Q개가 주어집니다. 1≤N,Q≤2,000, |무게|≤10⁹입니다.",
    "질의의 부분 트리 무게를 순서대로 출력하세요.",
    "부모보다 자식의 집계가 먼저 끝나야 합니다.",
    "1에서 탐색해 부모와 방문 순서를 기록하고 역순으로 자기 값을 부모에 더합니다. 한 번 만든 값을 질의마다 읽습니다. O(N+Q).", trees,
    "5 3\n7 -2 3 4 5\n1 2\n1 3\n2 4\n4 5\n2 1 3","7 17 3",
    ["1 1\n-9\n1","2 2\n1 7\n2 1\n2 1","4 3\n0 1 0 0\n1 2\n1 3\n2 4\n4 2 1"])


def labels(s):
    (n,src),colors,*a=matrix(s)
    order,_,_,depth=rooted(n,a,src)
    total=sum(depth[i]%2==0 and colors[i-1] for i in order)
    far=max(depth[i] for i in order if colors[i-1]) if any(colors) else -1
    return total,far


pack.add("branching-signage", "새 기점에서 센 짝수 층", "tree bfs", "루트를 바꾼 깊이와 표시 조건",
    "안내 트리에서 이번 점검의 출발점을 정합니다. 표지가 있는 정점 중 출발점에서의 깊이가 짝수인 곳을 셉니다. 출발점 깊이는 0입니다.",
    "첫 줄에 N과 출발점 S, 둘째 줄에 표지 여부 N개(0 또는 1), 다음 N−1줄에 연결이 주어집니다. 1≤N≤2,500, 번호는 1~N입니다.",
    "짝수 층의 표지 수와 표지가 있는 모든 곳 중 가장 먼 깊이를 출력하세요. 표지가 하나도 없으면 둘째 값은 -1입니다.",
    "새 출발점이 이전에 번호 1이라고 가정하지 마세요.",
    "S를 기준으로 트리를 탐색해 깊이를 계산합니다. 표지 여부와 깊이의 짝홀로 집계합니다. O(N).", labels,
    "5 4\n1 0 1 1 1\n1 2\n1 3\n2 4\n4 5","2 3",
    ["1 1\n0","2 2\n1 0\n1 2","3 2\n1 1 1\n1 2\n2 3"])


def measures(s):
    (n,_),*a=matrix(s)
    order,p,w,d=rooted(n,a[:n-1])
    out=[]
    for x,y in a[n-1:]:
        value=0
        while x!=y:
            if d[x]<d[y]:
                x,y=y,x
            value+=w[x]
            x=p[x]
        out.append(value)
    return out


pack.add("wall-clamp-tension", "벽면 버팀목의 연결 비용", "tree dfs", "더 깊은 쪽을 올려 공통 조상 만나기",
    "버팀목 사이 구조가 트리입니다. 두 고정점 사이 유일한 경로에서 연결 장치의 고정 비용 합을 구합니다. 음수 비용도 있을 수 있습니다.",
    "첫 줄에 N,Q, 다음 N−1줄에 연결 끝점과 비용, 다음 Q줄에 두 고정점이 주어집니다. 1≤N≤600, 1≤Q≤400, |비용|≤10⁹, 번호는 1~N입니다.",
    "각 질의의 비용을 출력하세요.",
    "두 조상 경로를 함께 올려 처음 만난 정점까지만 더하세요.",
    "깊이가 더 깊은 쪽을 부모로 한 칸 올리며 지나는 간선 비용을 더합니다. 깊이가 같아도 정점이 다르면 한쪽을 올립니다. O(N+NQ).", measures,
    "5 3\n1 2 9\n2 3 -2\n1 4 4\n4 5 1\n3 5\n2 3\n2 2","12 -2 0",
    ["1 1\n1 1","2 2\n1 2 -9\n1 1\n1 2","4 2\n1 2 9\n2 3 3\n3 4 2\n2 4\n4 1"])


def corridor(s):
    (n,_),loads,*edges=matrix(s)
    _,_,_,depth=rooted(n,edges)
    groups=[0,0]
    for i,v in enumerate(loads,1):
        groups[depth[i]%2]+=v
    return max(groups),min(groups)


pack.add("alternating-orchard-light", "과수원의 번갈아 켜는 전구", "tree bfs", "트리의 두 교대 집합과 합 비교",
    "연결된 전구들은 서로 다른 날에 켜야 합니다. 날은 첫날과 둘째 날만 있고 각 전구는 한 날에 켜집니다. 전구마다 소비량이 다릅니다.",
    "첫 줄에 N과 N−1, 둘째 줄에 소비량 N개, 다음 N−1줄에 트리 연결이 주어집니다. 1≤N≤2,000, 0≤소비량≤10⁹입니다.",
    "두 날의 소비량 합을 큰 날부터 출력하세요.",
    "연결된 트리에서는 루트의 날을 정하는 순간 다른 모든 날이 결정됩니다.",
    "루트 깊이 짝홀로 그룹을 나눕니다. 루트의 날을 바꾸면 두 총합의 순서만 바뀌므로 큰 합을 먼저 출력합니다. O(N).", corridor,
    "5 4\n3 2 7 4 5\n1 2\n1 3\n3 4\n4 5","14 7",
    ["1 0\n0","2 1\n7 4\n1 2","3 2\n7 0 7\n1 2\n2 3"])


def cells(s):
    (n,_),values,*ops=matrix(s)
    d=Groups(n)
    weights=[0]+values[:]
    output=[]
    for u,v in ops:
        a,b=d.join(u,v)
        if b:
            weights[a]+=weights[b]
        output.append(weights[a])
    return output


pack.add("linked-irrigation-pools", "이어 쓰는 관개 저장조", "disjoint-set array", "대표 노드가 바뀌는 집계 유지",
    "저장조를 서로 연 다음 해당 연결 구역의 물 양을 조회합니다. 동시에 여러 조가 연결될 수 있으며 기존 연결을 붙여도 물은 늘지 않습니다.",
    "첫 줄에 N,Q, 둘째 줄에 초기 수량 N개, 다음 Q줄에 연결할 저장조 두 번호가 주어집니다. 1≤N,Q≤2,500, 0≤수량≤10⁹, 번호는 1~N입니다.",
    "매 연결 직후 두 저장조가 속한 전체 연결 구역의 수량 합을 출력하세요.",
    "합은 루트에만 저장하고, 루트 변경을 병합 결과에서 확인하세요.",
    "유니온 파인드에서 다른 두 루트를 합칠 때만 두 합을 더합니다. 이미 같은 루트면 기존 합을 읽습니다. O((N+Q)α(N)).", cells,
    "5 4\n4 1 0 7 2\n1 2\n4 5\n2 5\n4 1","5 9 14 14",
    ["1 1\n7\n1 1","3 3\n0 0 0\n1 3\n2 3\n3 2","3 2\n1000000000 1000000000 1000000000\n1 2\n1 3"])


def rail(s):
    (n,m),fees,*edges=matrix(s)
    d=Groups(n)
    count=total=0
    for w,a,b in sorted((w+fees[a-1]+fees[b-1],a,b) for a,b,w in edges):
        if d.join(a,b)[1]:
            total+=w
            count+=1
    return total if count==n-1 else -1


pack.add("heat-conduit-construction", "열 배관의 두 끝 단열료", "mst disjoint-set sorting", "간선 선택 전 정점별 비용을 간선 가중치로",
    "모든 건물에 열이 통하도록 후보 배관을 고릅니다. 배관 하나의 비용은 배관의 기본비와 양끝 건물의 단열 설치비의 합입니다. 단열비는 선택된 배관마다 다시 부과됩니다.",
    "첫 줄에 N,M, 둘째 줄에 건물별 단열비 N개, 다음 M줄에 두 건물 번호와 기본비가 주어집니다. 1≤N≤1,200, 0≤M≤2,000, 0≤비용≤10⁹입니다.",
    "전부 연결하는 최소 비용을 출력하세요. 불가능하면 -1입니다.",
    "단열비는 건물당 한 번이 아니라 간선 양끝마다 듭니다.",
    "각 후보의 실제 가중치를 계산한 뒤 크루스칼로 다른 연결 요소만 이어 줍니다. N−1개 선택 가능 여부를 봅니다. O(N+M log M).", rail,
    "4 5\n1 8 0 2\n1 2 1\n1 3 2\n2 3 2\n3 4 3\n1 4 1","17",
    ["1 0\n5","2 0\n4 4","2 2\n10 7\n1 2 5\n1 2 3"])


def lift(parent):
    up=[parent]
    for _ in range(len(parent).bit_length()-1):
        up.append([up[-1][v] for v in up[-1]])
    return up


def climb(u,k,up):
    bit=0
    while k and u:
        if k&1:
            u=up[bit][u]
        k>>=1
        bit+=1
    return u


def invoice(s):
    (n,_),*data=matrix(s)
    pa=[0,0]+data[0]
    up=lift(pa)
    out=[]
    for u,k in data[1:]:
        x=climb(u,k,up) if k<n else 0
        out.append(x)
    return out


pack.add("family-frame-ancestors", "계보 액자의 세대 문의", "binary-lifting tree", "거듭제곱 거리로 여러 조상 질의 처리",
    "한 액자를 몇 세대 위의 조상 액자로 바꿀지 질의합니다. 0세대 위면 현재 액자이며, 등록된 계보 밖이라면 번호 0입니다.",
    "첫 줄에 N,Q, 둘째 줄에 2~N의 부모 N−1개, 이후 Q줄에 액자 번호와 세대 차 K가 주어집니다. 2≤N≤4,000, 1≤Q≤2,000, 루트 1, 0≤K≤10⁹입니다.",
    "각 질의의 조상 번호를 출력하세요.",
    "2의 거듭제곱만큼 건너가는 조상을 미리 계산하세요.",
    "U[j][i]를 i의 2ʲ번째 조상으로 둡니다. 두 번의 2ʲ−1 이동으로 다음 표를 채웁니다. 질의에서는 K의 비트만 따라갑니다. O((N+Q) log N).", invoice,
    "6 4\n1 2 2 3 4\n5 2\n6 2\n6 3\n3 0","2 2 1 3",
    ["2 1\n1\n1 9","3 2\n3 1\n2 2\n3 1","4 2\n1 1 1\n4 1\n4 9"])


def uphill(s):
    (n,_),weights,*data=matrix(s)
    order,p,w,depth=rooted(n,data[:n-1])
    sums=[0]*(n+1)
    for u in order:
        sums[u]=sums[p[u]]+weights[u-1]
    up=lift(p)
    out=[]
    for x,y in data[n-1:]:
        a,b=x,y
        if depth[a]<depth[b]:
            a,b=b,a
        a=climb(a,depth[a]-depth[b],up)
        if a!=b:
            for place in reversed(up):
                if place[a]!=place[b]:
                    a,b=place[a],place[b]
            a=p[a]
        out.append(sums[x]+sums[y]-2*sums[a]+weights[a-1])
    return out


pack.add("ropeway-toll-nodes", "삭도 경로의 정거장 처리량", "binary-lifting tree prefix-sum", "최소 공통 조상과 정점 단위 누적합",
    "트리 삭도에서 두 정거장 사이를 이동합니다. 시작과 끝을 포함해 지난 정거장의 검체 처리량을 모두 합합니다.",
    "첫 줄에 N,Q, 둘째 줄에 처리량 N개, 다음 N−1줄에 연결, 다음 Q줄에 두 정거장 번호가 주어집니다. 1≤N≤3,000, 1≤Q≤2,000, |처리량|≤10⁹입니다.",
    "질의마다 경로의 처리량 합을 출력하세요.",
    "두 루트 경로를 더하면 공통 조상까지의 값이 두 번 들어갑니다.",
    "이진 리프팅으로 깊이를 맞추고 가장 낮은 공통 조상 L을 구합니다. 정점 합은 S(a)+S(b)−2S(L)+w(L)입니다. O((N+Q) log N).", uphill,
    "5 3\n7 2 9 -2 4\n1 2\n1 3\n2 4\n2 5\n4 3\n4 5\n2 2","16 4 2",
    ["1 1\n-4\n1 1","2 1\n1000000000 1000000000\n1 2\n1 2","3 2\n1 3 5\n1 2\n2 3\n3 2\n1 3"])


def polarity(s):
    (n,_),*ops=matrix(s)
    parent=list(range(n+1))
    size=[1]*(n+1)
    diff=[0]*(n+1)
    def root(a):
        if a==parent[a]:
            return a,0
        old=parent[a]
        p,x=root(old)
        parent[a]=p
        diff[a]^=x
        return p,diff[a]
    for i,(u,v,mark) in enumerate(ops,1):
        a,x=root(u)
        b,y=root(v)
        if a==b:
            if x^y!=mark:
                return i
        else:
            if size[a]<size[b]:
                a,b=b,a
            parent[b]=a
            diff[b]=x^y^mark
            size[a]+=size[b]
    return 0


pack.add("badge-polarity-relations", "색 배지의 동일·반대 규약", "disjoint-set bitmask", "경로 압축에서 관계 정보까지 유지",
    "각 배지 뒷면은 두 색 중 하나입니다. 배송 기록 하나가 두 배지의 색이 같은지 반대인지 알려 줍니다. 지금까지의 모든 규약을 지킬 수 없는 일이 처음 생긴 시점을 찾습니다.",
    "첫 줄에 N,Q, 다음 Q줄에 번호 u,v와 같은 색 0 또는 다른 색 1이 주어집니다. 1≤N,Q≤3,000, 번호는 1~N입니다.",
    "처음 모순인 기록의 1부터 센 번호를 출력하세요. 모순이 없으면 0입니다.",
    "루트까지 같은 색인지 다른 색인지를 한 비트로 함께 유지하세요.",
    "노드와 부모의 색 XOR를 저장합니다. 경로 압축 때 두 XOR를 합칩니다. 같은 루트에서 관계가 다르면 모순이고 다른 루트면 입력 관계를 만족하는 XOR로 합칩니다. 거의 O(N+Q).", polarity,
    "4 4\n1 2 1\n2 3 0\n3 4 1\n1 4 1","4",
    ["1 1\n1 1 0","1 1\n1 1 1","4 4\n1 2 1\n1 3 1\n2 3 0\n3 4 0"])


def dissolve(s):
    (n,m,_),*data=matrix(s)
    links=data[:m]
    removed=set(data[m])
    d=Groups(n)
    for i,(a,b) in enumerate(links,1):
        if i not in removed:
            d.join(a,b)
    out=[]
    for i in reversed(data[m]):
        if d.root(1)==d.root(n):
            out.append(d.size[d.root(1)])
        else:
            out.append(0)
        d.join(*links[i-1])
    return list(reversed(out))


pack.add("tram-link-retirement", "폐선 순서대로 줄어드는 통근권", "offline-queries disjoint-set", "삭제 질의를 뒤집어 연결 복구",
    "전차 선로를 일정 순서로 하나씩 철거합니다. 매 철거 직후 1번 지점과 N번 지점이 연결되어 있다면 같은 통근권에 속한 지점 수를 구합니다.",
    "첫 줄에 N,M,Q, 다음 M줄에 각 선로의 양 끝, 마지막 줄에 철거할 서로 다른 선로 번호 Q개가 주어집니다. 1≤N,M≤3,000, 1≤Q≤M이고 번호는 표에 나온 순서대로 1부터입니다.",
    "매 철거 직후 끊겼으면 0, 이어져 있으면 연결 그룹 크기를 출력하세요.",
    "마지막 상태에서 시간을 거꾸로 돌리면 삭제는 삽입으로 바뀝니다.",
    "처음에는 철거하지 않은 모든 선로를 넣습니다. 철거 목록을 역순으로 보며 답을 읽은 뒤 해당 선로를 다시 연결합니다. 거의 O(N+M+Q).", dissolve,
    "5 6 3\n1 2\n2 5\n1 3\n3 4\n4 5\n2 3\n6 2 5","5 5 0",
    ["1 1 1\n1 1\n1","2 2 2\n1 2\n1 2\n1 2","4 3 2\n1 2\n2 3\n1 4\n2 3"])


def shelters(s):
    (n,_),pop,*edges=matrix(s)
    order,p,w,_=rooted(n,edges)
    size=[0]+pop[:]
    distance=[0]*(n+1)
    for u in reversed(order[1:]):
        size[p[u]]+=size[u]
        distance[p[u]]+=distance[u]+w[u]*size[u]
    full=size[1]
    for u in order[1:]:
        distance[u]=distance[p[u]]+w[u]*(full-2*size[u])
    answer,at=min((distance[i],i) for i in range(1,n+1))
    return at,answer


def shelter_oracle(s):
    (n,_),pop,*edges=matrix(s)
    if n>30:
        return None
    best=[]
    for start in range(1,n+1):
        order,p,w,_=rooted(n,edges,start)
        distance=[0]*(n+1)
        for u in order[1:]:
            distance[u]=distance[p[u]]+w[u]
        best.append((sum(d*c for d,c in zip(distance[1:],pop)),start))
    value,i=min(best)
    return f"{i} {value}"


pack.add("weighted-rescue-hub", "임시 피난소의 총 이동 부담", "tree-dp tree", "루트를 한 간선 옮길 때의 전체 변화량",
    "마을 연결이 트리입니다. 후보 마을 하나에 피난소를 놓습니다. 주민마다 자기 마을에서 피난소까지의 간선 거리 합을 이동 부담으로 냅니다.",
    "첫 줄에 N과 N−1, 둘째 줄에 주민 수 N개, 다음 N−1줄에 두 마을과 간선 거리 W가 주어집니다. 1≤N≤1,800, 0≤주민 수≤10⁵, 0≤W≤10⁶입니다.",
    "총 부담이 최소인 마을 번호와 부담 합을 출력하세요. 동률이면 작은 번호를 택합니다.",
    "부모에서 자식으로 옮기면 자식 쪽 주민은 가까워지고 나머지는 멀어집니다.",
    "먼저 자식부터 부분 트리 주민 수와 루트의 부담을 구합니다. 이후 부모에서 자식으로 이동할 때 거리 W×(전체 주민−2×자식 쪽 주민)를 더합니다. 두 번의 탐색으로 O(N).", shelters,
    "4 3\n1 2 7 1\n1 2 2\n2 3 4\n3 4 1","3 15",
    ["1 0\n9","2 1\n0 0\n1 2 9","3 2\n1 0 1\n1 2 4\n2 3 4"],oracle=shelter_oracle)
