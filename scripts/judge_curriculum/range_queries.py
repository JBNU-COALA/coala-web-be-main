from bisect import bisect_left, bisect_right
from itertools import accumulate

from .authoring import Pack, matrix

pack=Pack("range-queries")


def rug(s):
    (n,_),*ops=matrix(s)
    delta=[0]*(n+1)
    for a,b,w in ops:
        delta[a-1]+=w
        delta[b]-=w
    values=list(accumulate(delta))[:n]
    m=max(values)
    return m,values.index(m)+1


pack.add("heating-rug-controls", "열선 양탄자의 최대 온기", "difference-array prefix-sum array", "구간 변화 경계를 모으고 최대 위치 선택",
    "센서가 양탄자를 연속 범위씩 덥히거나 식힙니다. 처음 점수는 모두 0입니다. 모든 조작이 끝나면 온기 점수가 가장 높은 자리와 위치를 찾습니다.",
    "첫 줄에 자리 수 N과 조작 수 M, 다음 M줄에 1≤L≤R≤N과 부호 있는 변화량이 주어집니다. 1≤N≤10,000, 0≤M≤2,000, |변화량|≤10⁹입니다.",
    "최대 점수와 그 점수가 처음 나오는 자리 번호를 출력하세요.",
    "R 다음 위치에 반대 변화를 기록하세요.",
    "차분 배열에서 양 경계만 갱신하고 한 번 누적합니다. 가장 큰 값을 처음 만나는 자리 번호를 기록합니다. O(N+M).",rug,
    "5 3\n1 3 -2\n2 4 5\n4 5 -6","3 2",["1 0","2 1\n1 2 -9","4 1\n2 3 8"])


def shoreline(s):
    (n,_),*ops=matrix(s)
    diff=[0]*(n+1)
    for l,r in ops:
        if l<=r:
            diff[l-1]+=1
            diff[r]-=1
        else:
            diff[l-1]+=1
            diff[0]+=1
            diff[r]-=1
    a=list(accumulate(diff))[:n]
    return sum(x%2 for x in a)


pack.add("buoy-inspection-ring", "원형 부표의 홀짝 점검", "difference-array prefix-sum array", "경계를 넘는 갱신을 둘로 나누기",
    "1번부터 N번까지 물길을 따라 원형으로 부표가 있습니다. 보고서 L,R은 L에서 시작해 번호가 증가하는 방향으로 R을 포함할 때까지 본 부표들을 나타냅니다. 방문을 홀수 번 받은 부표를 다시 점검합니다.",
    "첫 줄에 N,M, 다음 M줄에 L,R이 주어집니다. 1≤N≤12,000, 0≤M≤2,500, 1≤L,R≤N입니다. 다음 번호는 N에서 1로 돌아갑니다. L=R이면 한 부표만 방문합니다.",
    "다시 점검할 부표의 수를 출력하세요.",
    "L>R이면 배열에서 양 끝 두 범위로 나뉩니다.",
    "일반 범위는 시작에 더하고 끝 다음에 뺍니다. 감기는 범위는 [L,N], [1,R]로 나눕니다. 누적 방문 수의 홀짝을 셉니다. O(N+M).",shoreline,
    "6 3\n5 2\n2 4\n6 6","4",["1 0","1 2\n1 1\n1 1","4 1\n4 3"])


def billboard(s):
    (h,w,_),*ops=matrix(s)
    d=[[0]*(w+1) for _ in range(h+1)]
    for a,b,c,e,x in ops:
        d[a-1][b-1]+=x
        d[c][b-1]-=x
        d[a-1][e]-=x
        d[c][e]+=x
    count=0
    for i in range(h):
        for j in range(w):
            if i:
                d[i][j]+=d[i-1][j]
            if j:
                d[i][j]+=d[i][j-1]
            if i and j:
                d[i][j]-=d[i-1][j-1]
            count+=d[i][j]>0
    return count


pack.add("pixel-board-brush", "발광판의 사각 붓질", "difference-array prefix-sum matrix", "직사각형 갱신의 네 모서리",
    "처음 밝기가 0인 발광판에 사각 붓질을 합니다. 범위 안의 모든 픽셀 밝기가 같은 양만큼 변합니다. 양수 밝기 픽셀만 보이게 됩니다.",
    "첫 줄에 H,W,Q, 이후 Q줄에 위 행 a, 왼쪽 열 b, 아래 행 c, 오른쪽 열 d, 변화량 D가 주어집니다. 경계를 포함하고 번호는 1부터입니다. 1≤H,W≤80, 0≤Q≤1,000, |D|≤10⁹입니다.",
    "마지막에 보이는 픽셀 수를 출력하세요.",
    "한 축에서 켜는 경계와 끄는 경계를 두 축에 적용하세요.",
    "왼쪽 위와 오른쪽 아래 바깥 대각에 D, 나머지 모서리 바깥에 −D를 둡니다. 2차원 누적을 적용하면 각 칸 최종 밝기가 복원됩니다. O(HW+Q).",billboard,
    "3 4 2\n1 1 2 3 4\n2 2 3 4 -4","4",
    ["1 1 0","1 1 2\n1 1 1 1 5\n1 1 1 1 -3","2 2 3\n1 1 2 2 -1\n1 2 2 2 1\n2 2 2 2 1"])


def dashes(s):
    (n,_),*ops=matrix(s)
    d=[0]*(n+2)
    step=[0]*(n+2)
    for a,b,start,slope in ops:
        d[a-1]+=start-(a-1)*slope
        d[b]-=start-(a-1)*slope
        step[a-1]+=slope
        step[b]-=slope
    values=[c+i*m for i,(c,m) in enumerate(zip(accumulate(d),accumulate(step))) if i<n]
    return max(values),sum(values)


pack.add("ramp-lane-markers", "실내 경사로의 점진 보정", "difference-array prefix-sum array", "등차 증가 구간을 기울기와 절편으로 나누기",
    "경사로 센서 점수는 모두 0입니다. 조정 하나가 L부터 R까지 덧셈을 하지만 L에는 A, 다음 칸에는 A+D, 그다음에는 A+2D만큼 더합니다.",
    "첫 줄에 N,M, 다음 M줄에 L,R,A,D가 주어집니다. 1≤N≤8,000, 0≤M≤1,300, 1≤L≤R≤N, |A|,|D|≤10⁸입니다.",
    "최종 점수 최댓값과 모든 최종 점수 합을 출력하세요.",
    "번호 i에서 A+(i−L)D는 일차식입니다.",
    "기울기 D와 절편 A−LD를 독립적으로 구간 갱신합니다. 두 차분 배열을 누적해 위치마다 일차식을 복원합니다. O(N+M).",dashes,
    "5 2\n1 3 2 1\n2 5 1 -1","4 7",
    ["1 0","2 1\n1 2 -2 -3","3 2\n2 2 9 100\n2 3 -1 8"])


class Fenwick:
    def __init__(self,n):
        self.tree=[0]*(n+1)

    def add(self,i,x):
        while i<len(self.tree):
            self.tree[i]+=x
            i+=i&-i

    def prefix(self,i):
        total=0
        while i:
            total+=self.tree[i]
            i-=i&-i
        return total

    def kth(self,k):
        i=0
        step=1<<(len(self.tree).bit_length()-1)
        while step:
            j=i+step
            if j<len(self.tree) and self.tree[j]<k:
                i=j
                k-=self.tree[j]
            step>>=1
        return i+1


def dots(s):
    (n,_),*ops=matrix(s)
    f=Fenwick(n+1)
    out=[]
    for op,a,b,x in ops:
        if op==1:
            f.add(a,x)
            f.add(b+1,-x)
        else:
            out.append(f.prefix(a)-f.prefix(b))
    return out


pack.add("screen-pixel-contrast", "두 화면 지점의 밝기 차", "difference-array fenwick-tree", "온라인 구간 갱신을 점 조회로 복원",
    "모니터의 점 밝기는 모두 0에서 시작합니다. 한 범위를 밝게 또는 어둡게 만들 수 있으며, 변화를 반영한 즉시 두 지점의 밝기 차를 질의합니다.",
    "첫 줄에 N,Q, 다음 Q줄에 1 L R D(구간에 D 더하기) 또는 2 A B 0(두 지점 차)이 주어집니다. 1≤N≤50,000, 1≤Q≤1,500, |D|≤10⁹입니다. 질의가 하나 이상입니다.",
    "A의 밝기에서 B의 밝기를 뺀 값을 질의마다 출력하세요.",
    "차분 배열이 계속 바뀌므로 갱신한 뒤 누적값을 빠르게 읽어야 합니다.",
    "차분값을 펜윅 트리에 저장합니다. 구간 갱신은 두 점의 변경으로, 각 밝기는 해당 위치까지 누적합 질의로 처리합니다. O(N+Q log N).",dots,
    "5 5\n1 2 4 5\n2 2 5 0\n1 1 5 -3\n2 4 1 0\n2 3 2 0","5 5 0",
    ["1 1\n2 1 1 0","3 3\n1 1 2 7\n1 2 3 -2\n2 3 1 0","4 2\n1 3 4 5\n2 3 4 0"])


def graphs(s):
    _,*ops=matrix(s)
    vals=sorted({a for op,a,b in ops if op==1})
    f=Fenwick(len(vals))
    out=[]
    for op,a,b in ops:
        if op==1:
            f.add(bisect_left(vals,a)+1,b)
        else:
            out.append(f.prefix(bisect_right(vals,b))-f.prefix(bisect_left(vals,a)))
    return out


pack.add("hill-sensor-coverage", "언덕 좌표에 놓인 센서 읽기", "coordinate-compression fenwick-tree", "희소 좌표의 삽입과 범위 빈도",
    "언덕은 고도를 따라 숫자 좌표로 표시합니다. 같은 좌표에 여러 센서를 놓을 수 있습니다. 질의 범위 안에서 현재 작동 중인 센서 개수를 구합니다. 한 번 설치된 센서는 사라지지 않습니다.",
    "첫 줄에 Q, 다음 Q줄에 1 x d(좌표 x에 d대 설치) 또는 2 L R(범위 질의)이 주어집니다. 1≤Q≤2,000, |좌표|≤10⁹, 1≤d≤10⁹, L≤R입니다. 질의는 하나 이상입니다.",
    "각 질의의 센서 수를 출력하세요.",
    "설치 좌표만 정렬해 압축하면 질의의 좌표가 없더라도 하한과 상한을 찾을 수 있습니다.",
    "설치에 쓰이는 좌표를 모아 정렬합니다. 대응 인덱스에서 펜윅을 갱신하고 [L,R]의 양쪽 이분 탐색 위치로 누적합 차를 구합니다. O(Q log Q).",graphs,
    "5\n2 0 9\n1 7 3\n1 -2 5\n2 -2 6\n2 0 7","0 5 3",
    ["1\n2 -1 1","3\n1 0 7\n2 1 9\n2 0 0","4\n1 3 9\n1 3 10\n2 2 3\n2 4 5"])


def tickets(s):
    (n,_),*ops=matrix(s)
    f=Fenwick(n)
    out=[]
    for op,a,b in ops:
        if op==1:
            f.add(a,b)
        else:
            available=f.prefix(n)
            out.append(f.kth(a) if 1<=a<=available else 0)
    return out


pack.add("numbered-ticket-rack", "번호별 티켓 더미의 위치", "fenwick-tree binary-lifting", "빈도가 변하는 배열에서 누적 순위 찾기",
    "번호마다 티켓 더미가 있습니다. 발행하면 해당 번호 더미에 장수가 늘어납니다. 번호순으로 펼치면 K번째 티켓은 어느 더미에 있는지 질의합니다.",
    "첫 줄에 N,Q, 다음 Q줄에 1 i d(번호 i에 d장 추가) 또는 2 K 0(순위 질의)이 주어집니다. 1≤N≤20,000, 1≤Q≤1,800, 1≤d≤10⁹, 1≤K≤10¹³입니다. 질의가 하나 이상입니다.",
    "번호를 출력하세요. 발행량보다 큰 순위는 0입니다.",
    "누적 티켓 개수는 감소하지 않습니다.",
    "펜윅 트리에서 2의 거듭제곱 길이 구간을 큰 것부터 건너뜁니다. 누적합이 K 미만인 최초 끝의 다음 위치가 답입니다. 갱신과 질의 모두 O(log N).",tickets,
    "5 6\n2 1 0\n1 2 4\n1 5 2\n2 4 0\n2 5 0\n2 7 0","0 2 5 0",
    ["1 1\n2 1 0","1 2\n1 1 1000000000\n2 1000000000 0","8 4\n1 3 1\n1 8 1\n2 1 0\n2 2 0"])


class SegTree:
    def __init__(self,values,identity,merge):
        self.n=1<<(len(values)-1).bit_length()
        self.identity=identity
        self.merge=merge
        self.data=[identity]*(self.n*2)
        self.data[self.n:self.n+len(values)]=values
        for i in range(self.n-1,0,-1):
            self.data[i]=merge(self.data[i*2],self.data[i*2+1])

    def get(self,i):
        return self.data[self.n+i]

    def put(self,i,value):
        j=self.n+i
        self.data[j]=value
        j//=2
        while j:
            self.data[j]=self.merge(self.data[j*2],self.data[j*2+1])
            j//=2

    def interval(self,l,r):
        l+=self.n
        r+=self.n
        a=b=self.identity
        while l<r:
            if l%2:
                a=self.merge(a,self.data[l])
                l+=1
            if r%2:
                r-=1
                b=self.merge(self.data[r],b)
            l//=2
            r//=2
        return self.merge(a,b)


def weights(s):
    (_,q),a,*ops=matrix(s)
    t=SegTree([(x,i+1) for i,x in enumerate(a)],(10**20,0),min)
    out=[]
    for op,l,r in ops:
        if op==1:
            t.put(l-1,(r,l))
        else:
            x,j=t.interval(l-1,r)
            out.append(f"{x} {j}")
    return "\n".join(out)


pack.add("dimmer-bank-lowest", "조광기 묶음의 최저 출력", "segment-tree", "구간 최솟값과 동률 위치를 함께 병합",
    "조광기의 출력을 하나씩 바꾸고, 지정 묶음에서 가장 낮은 출력과 그 출력을 갖는 첫 조광기를 확인합니다.",
    "첫 줄에 N,Q, 둘째 줄에 출력 N개, 다음 Q줄에 1 i x(출력을 x로 설정) 또는 2 L R(묶음 질의)이 주어집니다. 1≤N,Q≤1,700, |출력|≤10⁹이며 질의가 하나 이상입니다.",
    "각 질의의 최소 출력과 해당 위치 번호를 출력하세요.",
    "출력과 위치 쌍에서 앞의 값을 우선 비교합니다.",
    "세그먼트 트리의 노드에 최소 (출력, 위치)를 저장합니다. 점 변경과 구간 질의 모두 왼쪽·오른쪽 결과를 같은 기준으로 비교합니다. O(N+Q log N).",weights,
    "5 4\n7 2 3 2 9\n2 1 5\n1 2 8\n2 1 5\n2 5 5","2 2\n2 4\n9 5",
    ["1 1\n-5\n2 1 1","2 3\n4 4\n1 2 -7\n2 2 2\n2 1 2","4 2\n0 1 2 3\n2 1 2\n2 3 4"])


def fenwick_pair(s):
    (n,_),*ops=matrix(s)
    a,b=Fenwick(n+1),Fenwick(n+1)
    def put(i,x):
        a.add(i,x)
        b.add(i,x*(i-1))
    def prefix(i):
        return i*a.prefix(i)-b.prefix(i)
    out=[]
    for op,l,r,x in ops:
        if op==1:
            put(l,x)
            put(r+1,-x)
        else:
            out.append(prefix(r)-prefix(l-1))
    return out


pack.add("rental-floor-bonuses", "공유 작업장의 층별 지원금", "fenwick-tree difference-array prefix-sum", "두 종류 차분 누적으로 구간 합 관리",
    "작업장 지원금은 처음에 0입니다. 연속한 층에 같은 지원액을 추가하거나 일부 환수한 뒤 현재 지정 구간의 지원금 합을 계산합니다.",
    "첫 줄에 층 수 N과 명령 수 Q, 다음 Q줄에 1 L R D 또는 2 L R 0이 주어집니다. 번호는 1부터, 1≤N≤60,000, 1≤Q≤1,800, |D|≤10⁷, 질의가 하나 이상입니다.",
    "2 명령마다 L층부터 R층까지의 현재 합을 출력하세요.",
    "차분값이 c[j]라면 i까지의 전체 합에 c[j]가 몇 번 들어가는지 세어 보세요.",
    "차분 c의 누적과 (j−1)c[j]의 누적을 두 펜윅 트리로 관리합니다. i까지의 합은 i·sum(c)−sum((j−1)c[j])입니다. O(N+Q log N).",fenwick_pair,
    "5 4\n1 2 4 6\n2 1 5 0\n1 3 5 -2\n2 3 5 0","18 6",
    ["1 1\n2 1 1 0","2 3\n1 1 2 8\n1 2 2 -10\n2 1 2 0","5 2\n1 1 5 -5\n2 1 1 0"])


def study(s):
    (_,q),a,*ops=matrix(s)
    def merge(x,y):
        return (x[0]+y[0],max(x[1],x[0]+y[1]),max(y[2],y[0]+x[2]),max(x[3],y[3],x[2]+y[1]))
    def mono(x):
        return x,max(0,x),max(0,x),max(0,x)
    seg=SegTree([mono(x) for x in a],(0,0,0,0),merge)
    out=[]
    for op,l,r in ops:
        if op==1:
            seg.put(l-1,mono(r))
        else:
            out.append(seg.interval(l-1,r)[3])
    return out


pack.add("after-shift-streak", "교대장 점수의 회복 구간", "segment-tree divide-conquer", "순서에 민감한 구간 정보를 병합",
    "교대마다 평가 편차가 생깁니다. 편차 하나를 수정할 수 있습니다. 보고서에 지정한 범위 안에서 가장 점수가 높은 연속 구간을 골라 합을 적습니다. 범위 안에서 아무것도 고르지 않아도 됩니다.",
    "첫 줄에 N,Q, 둘째 줄에 편차 N개, 다음 Q줄에 1 i v(편차 변경) 또는 2 L R(보고서)입니다. 1≤N,Q≤2,000, |편차|≤10⁹이며 질의가 하나 이상입니다.",
    "각 보고서의 가능한 최대 합을 출력하세요.",
    "경계를 가로지르는 후보는 왼쪽 접미사와 오른쪽 접두사로 만들어집니다.",
    "노드에 전체 합, 최대 접두사, 최대 접미사, 최대 내부 연속 구간을 둡니다. 순서를 유지하며 경계 후보와 자식 내부 후보를 비교합니다. O(N+Q log N).",study,
    "5 5\n4 -7 3 -2 6\n2 1 5\n2 2 4\n1 2 5\n2 1 4\n2 4 4","7 3 12 0",
    ["1 1\n-4\n2 1 1","3 3\n3 -3 3\n2 1 3\n1 2 -1\n2 1 3","3 2\n1000000000 1000000000 1000000000\n2 1 3\n2 1 1"])


def lamps(s):
    (n,_),*ops=matrix(s)
    stats=[(0,0,0,0)]*(4*n)
    flip=[False]*(4*n)
    def merge(x,y):
        if x is None:
            return y
        if y is None:
            return x
        return x[0]+y[0],x[1]+y[1]+(x[3]!=y[2]),x[2],y[3]
    def apply(i,span):
        count,edges,first,last=stats[i]
        stats[i]=span-count,edges,1-first,1-last
        flip[i]=not flip[i]
    def recur(i,a,b,l,r,toggle):
        if not(a<r and l<b):
            return None
        if l<=a and b<=r:
            if toggle:
                apply(i,b-a)
            return stats[i]
        mid=(a+b)//2
        if flip[i]:
            apply(i*2,mid-a)
            apply(i*2+1,b-mid)
            flip[i]=False
        x=recur(i*2,a,mid,l,r,toggle)
        y=recur(i*2+1,mid,b,l,r,toggle)
        stats[i]=merge(stats[i*2],stats[i*2+1])
        return merge(x,y)
    out=[]
    for op,a,b in ops:
        if op==1:
            recur(1,0,n,a-1,b,True)
        else:
            count,edges,_,_=recur(1,0,n,a-1,b,False)
            out.append(f"{count} {edges}")
    return "\n".join(out)


def lamp_oracle(s):
    (n,_),*ops=matrix(s)
    if n*len(ops)>10000:
        return None
    a=[0]*n
    out=[]
    for op,l,r in ops:
        if op==1:
            a[l-1:r]=[1-x for x in a[l-1:r]]
        else:
            part=a[l-1:r]
            out.append(f"{sum(part)} {sum(x!=y for x,y in zip(part,part[1:]))}")
    return "\n".join(out)


pack.add("visors-shade-toggle", "관람창의 차광 필름 전환", "segment-tree lazy-propagation", "반전 후 개수와 경계를 따로 관리",
    "관람창마다 투명 상태에서 시작하는 차광 필름이 있습니다. 실행 명령은 연속 창들의 상태를 모두 반대로 바꿉니다. 관측 명령은 범위 안에서 차광된 창 수와, 이웃한 두 창의 상태가 달라지는 경계 수를 조사합니다.",
    "첫 줄에 N,Q, 이어 Q줄에 1 L R(뒤집기) 또는 2 L R(관측)이 주어집니다. 1≤N≤50,000, 1≤Q≤2,000, 1≤L≤R≤N이며 관측이 하나 이상입니다.",
    "각 관측의 차광 수와 상태가 다른 내부 경계 수를 한 줄에 출력하세요.",
    "두 창을 모두 뒤집어도 둘 사이의 같고 다름은 변하지 않습니다.",
    "차광 수, 구간 양 끝 상태, 내부 경계 수를 노드에 둡니다. 병합 시 두 노드의 맞닿는 상태도 비교합니다. 전체 반전에는 양 끝과 차광 수만 바뀌고 내부 경계 수는 그대로입니다. 부분 겹침에서 지연 반전을 전파합니다. O(N+Q log N).",lamps,
    "6 6\n1 2 5\n2 1 6\n1 4 6\n2 1 6\n1 1 6\n2 4 6","4 2\n3 3\n2 1",
    ["1 1\n2 1 1","1 3\n1 1 1\n1 1 1\n2 1 1","3 4\n1 1 3\n2 2 3\n1 2 2\n2 1 3",
     "50000 2000\n"+"1 1 50000\n1 2 49999\n2 1 50000\n2 2 49999\n"*500],oracle=lamp_oracle)


def shift_section(s):
    (n,_),*ops=matrix(s)
    total=[0]*(4*n)
    mul=[1]*(4*n)
    add=[0]*(4*n)
    mod=1_000_000_007
    def apply(i,span,a,b):
        total[i]=(a*total[i]+span*b)%mod
        mul[i]=a*mul[i]%mod
        add[i]=(a*add[i]+b)%mod
    def rec(i,lo,hi,l,r,a,b):
        if hi<=l or r<=lo:
            return 0
        if l<=lo and hi<=r:
            apply(i,hi-lo,a,b)
            return total[i]
        m=(lo+hi)//2
        if mul[i]!=1 or add[i]:
            apply(i*2,m-lo,mul[i],add[i])
            apply(i*2+1,hi-m,mul[i],add[i])
            mul[i],add[i]=1,0
        ans=rec(i*2,lo,m,l,r,a,b)+rec(i*2+1,m,hi,l,r,a,b)
        total[i]=(total[i*2]+total[i*2+1])%mod
        return ans%mod
    return [rec(1,0,n,l-1,r,a,b) for l,r,a,b in ops]


def section_oracle(s):
    (n,_),*ops=matrix(s)
    if n*len(ops)>12000:
        return None
    v=[0]*n
    out=[]
    for l,r,a,b in ops:
        v[l-1:r]=[(a*x+b)%1_000_000_007 for x in v[l-1:r]]
        out.append(sum(v[l-1:r])%1_000_000_007)
    return " ".join(map(str,out))


pack.add("thermal-panel-affine", "열판의 배율과 기준점 조정", "segment-tree lazy-propagation", "교환되지 않는 구간 변환을 순서대로 합성",
    "열판 N곳의 점수는 0에서 시작합니다. 한 회차는 범위 안 모든 기존 점수 x를 A×x+B로 바꾸고, 변경한 범위의 새 점수 합을 보고합니다. 모든 계산은 1,000,000,007로 나눈 나머지를 사용합니다.",
    "첫 줄에 N,Q, 다음 Q줄에 L R A B가 주어집니다. 1≤N≤40,000, 1≤Q≤1,500, 1≤L≤R≤N, 0≤A,B≤10⁹입니다.",
    "각 회차의 변경 직후 그 범위 합을 출력하세요.",
    "먼저 x→ax+b, 나중에 x→cx+d라면 합성 순서에 따라 결과가 달라집니다.",
    "길이 k의 노드에서 현재 합 S는 AS+kB가 됩니다. 기존 지연식 ax+b에 새 A,B를 적용해 (Aa)x+(Ab+B)로 저장합니다. 부분 갱신에서 이 순서로 전파합니다. 한 회차 O(log N).",shift_section,
    "4 4\n1 4 0 3\n2 4 2 1\n3 4 0 5\n1 3 1 0","12 21 10 15",
    ["1 1\n1 1 2 8","2 3\n1 2 1 5\n1 2 3 0\n2 2 1 9","2 2\n1 2 0 1000000000\n1 2 1000000000 1000000000",
     "25000 1200\n"+"1 25000 2 3\n2 24999 3 4\n"*600],oracle=section_oracle)
