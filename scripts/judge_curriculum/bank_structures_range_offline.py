"""Threshold sweeps and rectangular online range measurements."""

from .authoring import matrix, rows
from .bank_structures_support import emit
from .bank_structures_range_middle import Fenwick


def threshold(mode,text,slow=False):
    (n,q),a,*asks=matrix(text)
    def strength(v): return abs(v) if mode==2 else v
    def rule(i,v): return i*v if mode==4 else v
    def summary(count,value):
        if mode==0: return [count]
        if mode==1: return [value]
        return [count,value]
    if slow:
        out=[]
        for l,r,k in asks:
            pairs=[(i,a[i-1]) for i in range(l,r+1) if (i%2 or mode!=3) and strength(a[i-1])<=k]
            out.extend(summary(len(pairs),sum(rule(i,v) for i,v in pairs)))
        return out
    sorted_positions=sorted((strength(v),i,v) for i,v in enumerate(a,1) if (i%2 or mode!=3))
    grouped=sorted((k,l,r,i) for i,(l,r,k) in enumerate(asks))
    count=Fenwick(n)
    value=Fenwick(n)
    answers=[None]*q
    cursor=0
    for k,l,r,i in grouped:
        while cursor<len(sorted_positions) and sorted_positions[cursor][0]<=k:
            _,position,v=sorted_positions[cursor]
            count.add(position,1)
            value.add(position,rule(position,v))
            cursor+=1
        answers[i]=summary(count.sum(r)-count.sum(l-1),value.sum(r)-value.sum(l-1))
    return [v for item in answers for v in item]


def threshold_input(rng):
    n,q=rng.randint(5,22),rng.randint(5,13)
    asks=[]
    for _ in range(q):
        l=rng.randint(1,n)
        asks.append((l,rng.randint(l,n),rng.randint(-8,12)))
    return rows([[rng.randint(-9,9) for _ in range(n)],*asks],n,q)


def add_offline(pack):
    modes=[
        ("inbound-gate-cutoff","가로축에 놓인 통과 계수","K 이하인 값을 통과시켜 통과한 칸 수를 읽습니다."),
        ("kept-salinity-strength","염분 상한 안의 총신호","K 이하인 값을 통과시켜 통과한 값의 합을 읽습니다."),
        ("absolute-threshold-wave","허용 진폭 이내의 신호만 남기기","절댓값이 K 이하인 값을 통과시킵니다. 통과한 칸 수와 부호를 유지한 값의 합을 읽습니다."),
        ("only-odd-gauge-threshold","홀수 위치만 보이는 상한 검사","번호가 홀수이고 값이 K 이하인 칸을 통과시킵니다. 통과한 칸 수와 값의 합을 읽습니다."),
        ("weighted-threshold-lineup","기준 이하 봉우리의 번호 가중치","값이 K 이하인 칸을 통과시킵니다. 통과한 칸 수와 각 칸의 1부터 센 번호에 그 값을 곱해 더한 합을 읽습니다."),
    ]
    for i,(slug,title,rule) in enumerate(modes):
        emit(pack,11+i,"bank-range-"+slug,title,"offline-queries fenwick-tree sorting","값과 좌표의 처리 순서를 분리",
             f"각 질의는 지정 구간 [L,R]의 상태를 별개로 검사합니다. {rule} 원래 값은 그대로 유지합니다.",
             "첫 줄에 N,Q, 둘째 줄에 값 N개, 이어 Q줄에 L R K가 나옵니다. 1≤N,Q≤2,500, 1≤L≤R≤N, |값|,|K|≤10⁶입니다.",
             "각 질의 결과를 원래 순서대로 출력하세요.",
             "상한이 작은 질의부터 처리하면 이미 통과한 후보를 제거할 필요가 없습니다.",
             "각 위치를 통과 여부를 결정하는 기준값으로 정렬하고 질의도 상한순으로 정렬합니다. "
             "새로 통과하는 좌표의 개수와 필요한 합을 펜윅 트리에 넣고, 질의 구간을 접두 합 차로 읽습니다. 답은 원래 질의 순서로 돌려놓습니다. O((N+Q) log(N+Q)).",
             lambda s,m=i:threshold(m,s),lambda s,m=i:threshold(m,s,True) if max(matrix(s)[0])<100 else None,
             threshold_input,edges=("1 1\n-5\n1 1 -5","4 3\n8 0 -2 1\n1 4 0\n2 4 9\n1 1 0","6 2\n1 1 -5 9 0 -4\n2 6 1\n1 6 -5"),
             stress=rows([[i%9-4 for i in range(2100)],*[(1,2100,3),(10,1800,-6),(7,1980,0)]*400],2100,1200))


class Plane:
    def __init__(self,h,w):
        self.h=h+1
        self.w=w+1
        self.data=[[0]*(w+2) for _ in range(h+2)]

    def update(self,r,c,v):
        while r<=self.h:
            column=c
            while column<=self.w:
                self.data[r][column]+=v
                column+=column&-column
            r+=r&-r

    def read(self,r,c):
        count=0
        while r:
            column=c
            while column:
                count+=self.data[r][column]
                column-=column&-column
            r-=r&-r
        return count

    def rectangle(self,a,b,c,d,v):
        self.update(a,b,v)
        self.update(c+1,b,-v)
        self.update(a,d+1,-v)
        self.update(c+1,d+1,v)


def rectangles(mode,text,slow=False):
    (h,w,_),*ops=matrix(text)
    out=[]
    if slow:
        data=[[0]*(w+1) for _ in range(h+1)]
    else:
        layers=[Plane(h,w) for _ in range(4 if mode in (2,4) else 2 if mode in (1,3) else 1)]
    def nth(r,c):
        if slow: return data[r][c]
        if mode==1: return layers[0].read(r,c) if (r+c)%2==0 else layers[1].read(r,c)
        if mode==2: return layers[0].read(r,c)+r*layers[1].read(r,c)+c*layers[2].read(r,c)+r*c*layers[3].read(r,c)
        if mode==3: return layers[0].read(r,c)+r*layers[1].read(r,c)
        if mode==4: return layers[0].read(r,c)+r*layers[1].read(r,c)+c*layers[2].read(r,c)
        return layers[0].read(r,c)
    for op,a,b,c,d,x in ops:
        if op==1:
            if slow:
                for r in range(a,c+1):
                    for j in range(b,d+1):
                        if mode==0:
                            v=x
                        elif mode==1:
                            v=x if (r+j-a-b)%2==0 else -x
                        elif mode==2:
                            v=x*(r-a+1)*(j-b+1)
                        elif mode==3:
                            v=(r-a+1)*x
                        else:
                            v=(r-a+j-b+1)*x
                        data[r][j]+=v
            else:
                if mode==1:
                    amount=x if (a+b)%2==0 else -x
                    coefficients=[amount,-amount]
                elif mode==2:
                    coefficients=[x*(1-a)*(1-b),x*(1-b),x*(1-a),x]
                elif mode==3:
                    coefficients=[x*(1-a),x]
                elif mode==4:
                    coefficients=[x*(1-a-b),x,x]
                else:
                    coefficients=[x]
                for plane,v in zip(layers,coefficients):
                    plane.rectangle(a,b,c,d,v)
        else:
            if mode in (0,3):
                out.append(nth(a,b))
            elif mode==1:
                out.append(nth(a,b)-nth(c,d))
            elif mode==2:
                out.extend((nth(a,b),nth(c,d)))
            else:
                out.append(nth(a,b)+nth(c,d)-nth(a,d)-nth(c,b))
    return out or [0]


def rectangle_input(rng):
    h,w,q=rng.randint(3,8),rng.randint(3,8),rng.randint(6,16)
    ops=[]
    for _ in range(q):
        a,b=rng.randint(1,h),rng.randint(1,w)
        ops.append((rng.randint(1,2),a,b,rng.randint(a,h),rng.randint(b,w),rng.randint(-6,7)))
    ops.append((2,1,1,h,w,0))
    return rows(ops,h,w,len(ops))


def add_rectangles(pack):
    modes=[
        ("rectangular-tray-adjustment","모판 직사각형의 현재 온도","영역의 모든 칸에 X를 더합니다.","왼쪽 위 칸의 값을 읽습니다."),
        ("checkerboard-signal-conductors","바둑판 부호의 대각 측정","왼쪽 위 칸에서 X, 그 칸과 행·열 거리 합의 홀짝이 다르면 −X, 같으면 X를 더합니다. 왼쪽 위에는 X를 한 번만 더합니다.","왼쪽 위 값에서 오른쪽 아래 값을 뺀 차를 읽습니다."),
        ("rectangular-scale-product","두 방향 거리가 곱해진 퇴적","각 칸에 X×(왼쪽 위에서 내려온 칸 수+1)×(오른쪽으로 간 칸 수+1)을 더합니다.","왼쪽 위와 오른쪽 아래의 값을 각각 읽습니다."),
        ("grid-shelf-step-coating","한 줄씩 두꺼워지는 적층판","각 칸에 X×(왼쪽 위에서 내려온 칸 수+1)을 더합니다.","왼쪽 위 칸의 값을 읽습니다."),
        ("slope-calibration-crosscheck","경사 보정판의 네 모서리 검사","각 칸에 X×(왼쪽 위에서 내려온 칸 수+오른쪽으로 간 칸 수+1)을 더합니다.","왼쪽 위와 오른쪽 아래 합에서 오른쪽 위와 왼쪽 아래 합을 뺀 차를 읽습니다."),
    ]
    for i,ix in enumerate((0,1,3,2,4)):
        slug,title,write,read=modes[ix]
        emit(pack,11+i,"bank-range-"+slug,title,"fenwick-tree difference-array matrix","이차원 경계 갱신과 측정 위치 복원",
             f"격자에 모든 값이 0으로 깔려 있습니다. 명령은 왼쪽 위와 오른쪽 아래가 지정한 직사각형을 씁니다. "
             f"칠할 때는 {write} 읽기에서는 {read} 값이 바뀌지 않습니다.",
             "첫 줄에 H,W,Q, 이어 Q줄에 T A B C D X가 나옵니다. (A,B)는 왼쪽 위, (C,D)는 오른쪽 아래입니다. "
             "T=1이면 칠하기, T=2이면 읽기이며 X가 무시됩니다. 1≤H,W≤90, 1≤Q≤1,200, 1≤A≤C≤H, 1≤B≤D≤W, |X|≤10⁴입니다.",
             "읽기 결과를 순서대로 출력하세요. 읽기가 없으면 0입니다.",
             "직사각형에 더하는 식이 행, 열, 행×열의 계수 합으로 쪼개집니다.",
             "계수별 이차원 차분을 유지하고 그 차분을 이차원 펜윅 트리에 저장합니다. "
             "각 직사각형은 네 꼭짓점만 갱신하고, 한 칸의 계수는 행·열 접두 합으로 복원합니다. 바둑판은 좌표의 홀짝을 따로 관리합니다. O(HW+Q log H log W).",
             lambda s,m=ix:rectangles(m,s),lambda s,m=ix:rectangles(m,s,True) if max(matrix(s)[0])<100 else None,
             rectangle_input,edges=("1 1 1\n2 1 1 1 1 0","2 2 2\n1 1 1 2 2 -7\n2 1 1 2 2 0","3 4 3\n1 2 2 3 4 2\n1 1 4 3 4 -3\n2 2 1 3 4 0"),
             stress=rows([(1,1,1,80,85,1),(1,10,15,70,75,-3),(2,10,20,80,81,0)]*360,80,85,1080))
