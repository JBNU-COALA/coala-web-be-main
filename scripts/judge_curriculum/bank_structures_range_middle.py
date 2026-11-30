"""Online range exercises using Fenwick trees and compact segment summaries."""

from bisect import bisect_left, bisect_right

from .authoring import matrix, rows
from .bank_structures_support import emit


class Fenwick:
    def __init__(self,n):
        self.tree=[0]*(n+1)

    def add(self,i,d):
        while i<len(self.tree):
            self.tree[i]+=d
            i+=i&-i

    def sum(self,i):
        value=0
        while i:
            value+=self.tree[i]
            i-=i&-i
        return value

    def kth(self,order):
        at=0
        for power in reversed(range((len(self.tree)-1).bit_length())):
            step=1<<power
            p=at+step
            if p<len(self.tree) and self.tree[p]<order:
                order-=self.tree[p]
                at=p
        return at+1


class SegTree:
    def __init__(self,data,merge):
        k=1<<(len(data)-1).bit_length()
        self.k=k
        self.merge=merge
        self.values=[None]*(2*k)
        self.values[k:k+len(data)]=data
        for i in range(k-1,0,-1):
            self.values[i]=self.both(self.values[2*i],self.values[2*i+1])

    def both(self,a,b):
        return b if a is None else a if b is None else self.merge(a,b)

    def replace(self,i,x):
        p=self.k+i
        self.values[p]=x
        while p>1:
            p//=2
            self.values[p]=self.both(self.values[2*p],self.values[2*p+1])

    def query(self,l,r):
        x=y=None
        l+=self.k
        r+=self.k
        while l<r:
            if l%2:
                x=self.both(x,self.values[l])
                l+=1
            if r%2:
                r-=1
                y=self.both(self.values[r],y)
            l//=2
            r//=2
        return self.both(x,y)


def point_input(rng):
    n,q=rng.randint(5,19),rng.randint(6,17)
    ops=[(2,1,n,0)]
    for _ in range(q-1):
        l=rng.randint(1,n)
        ops.append((rng.randint(1,2),l,rng.randint(l,n),rng.randint(-7,7)))
    return rows([[rng.randint(-8,9) for _ in range(n)],*ops],n,q)


def changed(mode,previous,x):
    if mode==0: return x
    if mode==1: return previous+x
    if mode==2: return min(previous,x)
    if mode==3: return -previous+x
    return max(previous,abs(x))


def measured(mode,i,value):
    if mode==0: return value*value
    if mode==1: return int(value>0)
    if mode==2: return value*i
    if mode==3: return value if i%2 else -value
    return max(0,value)


def point_metric(mode,text,slow=False):
    (n,_),a,*ops=matrix(text)
    a=[0,*a]
    data=Fenwick(n)
    if not slow:
        for i in range(1,n+1):
            data.add(i,measured(mode,i,a[i]))
    result=[]
    for t,l,r,x in ops:
        if t==1:
            z=changed(mode,a[l],x)
            if not slow:
                data.add(l,measured(mode,l,z)-measured(mode,l,a[l]))
            a[l]=z
        elif slow:
            result.append(sum(measured(mode,i,a[i]) for i in range(l,r+1)))
        else:
            result.append(data.sum(r)-data.sum(l-1))
    return result or [0]


def add_points(pack):
    modes=[
        ("indexed-motor-square","견인 모터의 제곱 출력을 보정","값을 X로 바꿉니다.","제곱합"),
        ("prosperous-pots-count","화분 선반의 양수 수확","기존 값에 X를 더합니다.","값이 양수인 칸 수"),
        ("limited-ink-reference","프레스 상한을 낮춘 가중 지표","기존 값과 X 중 작은 값으로 바꿉니다.","각 칸의 번호와 값을 곱해 더한 합"),
        ("reflected-check-row","반사 후의 홀짝 전력","기존 값 v를 X−v로 바꿉니다.","홀수 번호의 값 합에서 짝수 번호의 값 합을 뺀 차"),
        ("nondecreasing-locker-audit","높게 잠근 검사함의 유효 점수","기존 값과 |X| 중 큰 값으로 바꿉니다.","양수인 값만 합한 수"),
    ]
    for i,(slug,title,modify,out) in enumerate(modes):
        emit(pack,6+i,"bank-range-"+slug,title,"fenwick-tree array","한 칸 수정으로 바뀐 집계 기여분 계산",
             f"배열 값은 시간이 지나며 고칩니다. 갱신은 L번 칸 하나에 적용해 {modify} 읽기는 L부터 R까지의 {out}을 구합니다.",
             "첫 줄에 N,Q, 둘째 줄에 초기값 N개, 이어 Q줄에 1 L R X(갱신, R은 무시) 또는 2 L R X(질의, X는 무시)가 나옵니다. 1≤N,Q≤2,500, 1≤L≤R≤N, |초기값|,|X|≤10⁶입니다.",
             "질의 결과를 순서대로 출력하세요. 질의가 없으면 0입니다.",
             "질의에 들어갈 각 위치의 기여량은 그 위치의 값만 알면 계산됩니다.",
             "그 위치의 새 기여량에서 기존 기여량을 빼 펜윅 트리에 점 갱신합니다. 질의에는 접두 합 두 개의 차를 씁니다. O((N+Q) log N).",
             lambda s,m=i:point_metric(m,s),lambda s,m=i:point_metric(m,s,True) if max(matrix(s)[0])<100 else None,
             point_input,edges=("1 1\n-9\n2 1 1 0","2 2\n5 -4\n1 1 2 -1\n2 1 2 0","3 2\n-2 6 1\n1 2 2 -6\n2 2 3 0"))


def range_input(rng):
    n,q=rng.randint(3,24),rng.randint(7,17)
    ops=[(2,1,n,0)]
    for _ in range(q-1):
        l=rng.randint(1,n)
        ops.append((rng.randint(1,2),l,rng.randint(l,n),rng.randint(-4,6)))
    return rows(ops,n,q)


def delta_commands(mode,text,slow=False):
    (n,_),*ops=matrix(text)
    fen=[Fenwick(n+1) for _ in range(3)]
    a=[0]*(n+1)
    def delta(bit,l,r,x):
        bit.add(l,x)
        bit.add(r+1,-x)
    out=[]
    for t,l,r,x in ops:
        if t==1:
            if slow:
                for i in range(l,r+1):
                    a[i]+=(x if mode<2 else x if mode==2 and i%2 or mode==3 and (i-l)%2==0
                           else -x if mode==3 else x*(i-l+1) if mode==4 else 0)
            elif mode<=2:
                delta(fen[0],l,r,x)
            elif mode==3:
                delta(fen[0],l,r,x if l%2 else -x)
            else:
                delta(fen[0],l,r,x)
                delta(fen[1],l,r,x*(1-l))
        else:
            def point(i):
                if slow: return a[i]
                v=fen[0].sum(i)
                if mode<2: return v
                if mode==2: return v if i%2 else 0
                if mode==3: return v if i%2 else -v
                return v*i+fen[1].sum(i)
            if mode==0: out.append(point(l))
            elif mode==1: out.append(point(l)-point(r))
            elif mode==2: out.append(point(l)+point(r))
            elif mode==3: out.append(abs(point(l)-point(r)))
            else: out.extend((point(l),point(r)))
    return out or [0]


def add_difference(pack):
    modes=[
        ("point-heating-log","온실 난방의 한 자리 검사","구간 모든 값에 X를 더합니다.","L 위치의 값"),
        ("unequal-buoy-flags","두 부표의 누적 신호 차","구간 모든 값에 X를 더합니다.","L의 값에서 R 값을 뺀 차"),
        ("odd-copper-output","홀수 도선의 두 끝 전류","구간의 홀수 번호 칸에만 X를 더합니다.","L의 값과 R의 값의 합"),
        ("reversing-lamp-test","교차 부호로 보정하는 조도계","L은 X를, 다음 칸에는 −X를 더하면서 번갈아 더합니다.","L 값과 R 값의 차의 절댓값"),
        ("online-progressive-coil","점진 도금을 확인한 두 자리","L에서부터 X,2X,3X를 차례로 R까지 더합니다.","L의 값과 R의 값을 따로"),
    ]
    for i,(slug,title,update,out) in enumerate(modes):
        emit(pack,6+i,"bank-range-"+slug,title,"difference-array fenwick-tree","구간 갱신과 점 질의를 온라인으로 처리",
             f"각 위치는 0으로 시작합니다. 갱신 명령이 오면 {update} 측정은 그때 상태의 {out} 읽습니다.",
             "첫 줄에 N,Q, 이어 Q줄에 1 L R X(갱신) 또는 2 L R X(질의, X는 무시)가 나옵니다. 1≤N,Q≤2,500, 1≤L≤R≤N, |X|≤10⁶입니다.",
             "질의 결과를 순서대로 출력하세요. 질의가 없으면 0입니다.",
             "한 칸의 현재 값은 변화량 배열에서 그 번호까지의 접두 합과 연결됩니다.",
             "구간 갱신에서 차분의 두 끝을 펜윅 트리에서 변경합니다. 홀짝 부호는 갱신 시작 위치의 홀짝에서 결정할 수 있고 "
             "등차는 기울기와 절편의 두 차분 트리로 유지합니다. 각 명령에 O(log N).",
             lambda s,m=i:delta_commands(m,s),lambda s,m=i:delta_commands(m,s,True) if max(matrix(s)[0])<100 else None,
             range_input,edges=("1 1\n2 1 1 0","2 2\n1 1 2 -4\n2 1 2 0","3 3\n1 2 3 5\n2 2 3 0\n2 1 1 0"))


def sparse_input(rng):
    n=rng.randint(8,24)
    ops=[(2,0,4,2)]
    for _ in range(n-1):
        l=rng.randint(-11,8)
        if rng.randrange(2):
            ops.append((1,l,l,rng.randint(1,5)))
        else:
            ops.append((2,l,rng.randint(l,15),rng.randint(1,6)))
    return rows(ops)


def sparse_metric(mode,text,slow=False):
    _,*events=matrix(text)
    vals=sorted({l for typ,l,r,x in events if typ==1})
    count=Fenwick(len(vals))
    value=Fenwick(len(vals))
    table={}
    out=[]
    for op,l,r,k in events:
        if op==1:
            if slow:
                table[l]=table.get(l,0)+k
            else:
                i=bisect_left(vals,l)+1
                count.add(i,k)
                value.add(i,k*l)
        elif slow:
            relevant=sorted(v for v,t in table.items() for _ in range(t) if l<=v<=r)
            if mode==0: out.append(len(relevant))
            elif mode==1: out.append(sum(relevant))
            elif mode==2: out.append(sum(v-l+1 for v in relevant))
            elif mode==3: out.append(relevant[k-1] if len(relevant)>=k else "NONE")
            else: out.append(relevant[-k] if len(relevant)>=k else "NONE")
        else:
            left=bisect_left(vals,l)
            right=bisect_right(vals,r)
            before=count.sum(left)
            tail=count.sum(right)
            if mode==0: out.append(tail-before)
            elif mode==1: out.append(value.sum(right)-value.sum(left))
            elif mode==2: out.append(value.sum(right)-value.sum(left)-(l-1)*(tail-before))
            elif tail-before<k: out.append("NONE")
            else: out.append(vals[count.kth(before+k if mode==3 else tail+1-k)-1])
    return out or [0]


def add_sparse(pack):
    modes=[
        ("reserved-inventory-slots","주소대의 범위별 입고 수","보급품 수"),
        ("sticker-address-weight","분산 보관소 주소의 가중합","각 주소와 적치 수를 곱해 더한 합"),
        ("walking-crate-distance","범위 첫 발판의 총 이동량","각 보급품 주소에서 L을 빼고 1을 더한 이동량의 합"),
        ("ascending-stamp-roll","주소 구간의 지정 낮은 순위","주소가 작은 것부터 K번째 보급품 주소"),
        ("descending-ink-route","역방향 출고함의 지정 순위","주소가 큰 것부터 K번째 보급품 주소"),
    ]
    for i,(slug,title,out) in enumerate(modes):
        emit(pack,6+i,"bank-range-"+slug,title,"coordinate-compression fenwick-tree","희소 좌표의 범위 빈도와 순위",
             f"주소마다 같은 보급품을 여러 개 놓을 수 있습니다. 입고는 물량만 더하며 조회는 [L,R]의 보급품으로 {out}을 계산합니다. "
             "같은 주소에서도 물품 하나마다 순서를 한 자리씩 차지합니다.",
             "첫 줄에 Q, 이어 Q줄에 1 L R K(주소 L에 K개 보급, R 무시) 또는 2 L R K(질의)가 나옵니다. 1≤Q≤2,000, −10⁸≤L≤R≤10⁸, 1≤K≤10⁶입니다.",
             "질의 결과를 순서대로 출력하세요. 순위가 물품 수를 넘으면 NONE입니다. 질의가 없으면 0입니다.",
             "실제로 입고가 발생할 주소만 압축해도 조회에는 충분합니다.",
             "입고 좌표를 압축하고 물량과 가중합을 펜윅 트리에 넣습니다. 범위 경계는 이분 탐색으로 얻고, "
             "범위 안의 순위는 전체 접두 빈도에서 몇 번째인지 계산해 펜윅 트리 위의 이진 탐색으로 찾습니다. O(Q log Q).",
             lambda s,m=i:sparse_metric(m,s),lambda s,m=i:sparse_metric(m,s,True) if matrix(s)[0][0]<100 else None,
             sparse_input,edges=("1\n2 0 0 1","4\n1 -5 -5 3\n1 0 0 2\n2 -5 0 3\n2 1 3 1","4\n1 1 1 1\n1 1 1 2\n2 1 1 3\n2 1 1 4"))


def levels(mode,text,slow=False):
    (n,_),a,*ops=matrix(text)
    def merge(x,y):
        return (min(x[0],y[0]), max(x[1],y[1]), x[2]+y[2],
                (x[3][0]+y[3][0],x[3][1]+y[3][1]),
                x[4]+y[4])
    def leaf(v):
        return (v,v,1,(int(v%2==0),int(v%2==1)),v)
    seg=SegTree(list(map(leaf,a)),merge)
    out=[]
    for op,l,r,x in ops:
        if op==1:
            a[l-1]=x
            if not slow:
                seg.replace(l-1,leaf(x))
        else:
            if slow:
                b=a[l-1:r]
                m,v,n,eo,s=min(b),max(b),len(b),(sum(t%2==0 for t in b),sum(t%2==1 for t in b)),sum(b)
            else:
                m,v,n,eo,s=seg.query(l-1,r)
            if mode==0: out.append(v)
            elif mode==1: out.extend((m,v))
            elif mode==2: out.append(v*n-s)
            elif mode==3: out.append(eo[1]*eo[0])
            else: out.append(n*(v+m)-2*s)
    return out or [0]


def add_segments(pack):
    modes=[
        ("stored-clamp-high","기준판 구간의 현재 최고치","구간 최댓값"),
        ("stripe-extrema-quote","두 끝까지의 조도 범위","최솟값과 최댓값"),
        ("eventual-equal-fill","가장 높은 틀에 맞춘 보충량","모든 칸을 그 구간의 최댓값으로 맞추는 데 추가하는 양"),
        ("cross-parity-pair-count","구간 안 홀짝 연결 수","짝수 값 하나와 홀수 값 하나를 고르는 순서 없는 짝의 수"),
        ("dual-bound-signed-skew","꼭대기와 바닥에 남은 작업 차","모든 칸을 최댓값으로 올릴 때의 추가량에서 모두 최솟값으로 내릴 때의 감소량을 뺀 차"),
    ]
    for i,(slug,title,out) in enumerate(modes):
        emit(pack,6+i,"bank-range-"+slug,title,"segment-tree array","여러 구간 통계를 함께 병합",
             f"점검용 배열에서 한 칸의 값을 바꿀 수 있습니다. 측정에서는 현재 상태를 기준으로 [L,R]의 {out}을 계산합니다. 측정은 값을 바꾸지 않습니다.",
             "첫 줄에 N,Q, 둘째 줄에 초기값 N개, 이어 Q줄에 1 L R X(L번 칸을 X로 설정, R 무시) 또는 2 L R X(질의, X 무시)가 나옵니다. 1≤N,Q≤2,500, 1≤L≤R≤N, |값|,|X|≤10⁶입니다.",
             "질의 결과를 순서대로 출력하세요. 질의가 없으면 0입니다.",
             "구간 길이, 최댓값, 합을 알면 한 칸씩 높이지 않고도 보충량을 구할 수 있습니다.",
             "세그먼트 트리에서 최솟값·최댓값·홀짝 개수·길이·합 등 필요한 부분만 관리합니다. "
             "두 하위 구간에서 각각 계산한 값으로 상위 노드를 만듭니다. 양 변화량은 최댓값×길이−합과 합−최솟값×길이입니다. O(N+Q log N).",
             lambda s,m=i:levels(m,s),lambda s,m=i:levels(m,s,True) if max(matrix(s)[0])<100 else None,
             point_input,edges=("1 1\n9\n2 1 1 0","3 2\n-5 -1 8\n1 1 3 2\n2 1 3 0","4 1\n8 8 8 8\n2 1 4 0"))


def registers(mode,text,slow=False):
    (n,_),*ops=matrix(text)
    data=[0]*(n+1)
    metric=Fenwick(n)
    out=[]
    def contribution(i,v):
        if mode in (0,1): return int(v!=0)
        if mode==2: return abs(v)
        if mode==3: return v if i%2 else -v
        return max(0,v)
    def save(i,v):
        if not slow:
            metric.add(i,contribution(i,v)-contribution(i,data[i]))
        data[i]=v
    for op,a,b in ops:
        if op==1:
            save(a,b)
        elif op==2:
            if mode in (0,3):
                save(b,data[a])
                save(a,0)
            elif mode in (1,4):
                tmp=data[a]
                save(a,data[b])
                save(b,tmp)
            else:
                save(b,data[b]+data[a])
                save(a,0)
        elif slow:
            out.append(sum(contribution(i,data[i]) for i in range(a,b+1)))
        else:
            out.append(metric.sum(b)-metric.sum(a-1))
    return out or [0]


def register_input(rng):
    n,q=rng.randint(4,17),rng.randint(7,20)
    ops=[(3,1,n)]
    for _ in range(q-1):
        a=rng.randint(1,n)
        typ=rng.randint(1,3)
        b=rng.randint(-7,7) if typ==1 else rng.choice([x for x in range(1,n+1) if x!=a]) if typ==2 else rng.randint(a,n)
        ops.append((typ,a,b))
    return rows(ops,n,q)


def add_index_register(pack):
    variants=[
        ("moving-panel-occupancy","활성 패널 수와 덮어 이동","A 값을 B로 옮기고 A를 0으로 만듭니다.","0이 아닌 칸 수"),
        ("swapped-terminal-occupancy","터미널 교환과 점유 조회","A와 B의 값을 서로 바꿉니다.","0이 아닌 칸 수"),
        ("fused-storage-registers","합쳐 옮긴 시약 용량","A 값을 B에 더하고 A를 0으로 만듭니다.","각 값의 절댓값 합"),
        ("ribbon-ledger-transfer","양극 대장 사이의 액수 이동","A 값을 B로 옮기고 A를 0으로 만듭니다.","홀수 번호 값 합에서 짝수 번호 값 합을 뺀 차"),
        ("swapped-calibration-gain","두 교정표의 위치 교환","A와 B의 값을 서로 바꿉니다.","양수만 더한 합"),
    ]
    for i,(slug,title,move,out) in enumerate(variants):
        emit(pack,6+i,"bank-range-"+slug,title,"fenwick-tree array","두 점이 바뀌는 갱신 뒤 구간 측정",
             f"초기값은 전부 0입니다. 금액이 기록되면 그 칸을 새 값으로 바꿉니다. 교환 또는 이동 요청에서는 {move} 측정은 양끝을 포함해 {out}을 계산합니다.",
             "첫 줄에 N,Q, 다음 Q줄에 1 A V(기록), 2 A B(교환 또는 이동), 3 A B(측정)가 나옵니다. 1≤N,Q≤2,500, 번호는 1부터이며 2의 두 번호는 다릅니다. 3은 A≤B, |V|≤10⁶입니다.",
             "측정 결과를 순서대로 출력하세요. 측정이 없으면 0입니다.",
             "한 요청에서 많아도 두 칸의 집계가 바뀝니다.",
             "두 칸에서 발생한 기여량 차이를 펜윅 트리에 반영합니다. 교환은 덮기 전에 두 값을 읽어 두고, 자료를 옮겼다면 원래 칸의 기여량도 갱신합니다. O(Q log N+N).",
             lambda s,m=i:registers(m,s),lambda s,m=i:registers(m,s,True) if max(matrix(s)[0])<100 else None,
             register_input,edges=("1 1\n3 1 1","2 4\n1 1 -5\n1 2 8\n2 1 2\n3 1 2","3 3\n1 2 7\n2 2 1\n3 1 1"))
