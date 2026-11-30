"""Stack and deque problems based on dominance spans, histories, and lazy views."""

from collections import defaultdict, deque
from itertools import accumulate

from .authoring import ints, matrix, rows
from .bank_structures_support import emit


def spans(mode,text,slow=False):
    n,*a=ints(text)
    def left(i,j):
        if mode==0: return a[j]>=a[i]
        if mode==1: return a[j]<=a[i]
        if mode==2: return a[j]>=a[i]
        if mode==3: return a[j]>=a[i] and j%2==i%2
        return a[j]<a[i]
    def right(i,j):
        if mode==0: return a[j]>=a[i]
        if mode==1: return a[j]<a[i]
        if mode==2: return a[j]>a[i]
        if mode==3: return a[j]>=a[i] and j%2==i%2
        return a[j]>a[i]
    def bounding(function, order, missing, backwards):
        output=[missing]*n
        groups=defaultdict(list)
        for i in order:
            if slow:
                space=range(i+1,n) if backwards else range(i-1,-1,-1)
                output[i]=next((j for j in space if function(i,j)),missing)
            else:
                while groups[i%2 if mode==3 else 0] and not function(i,groups[i%2 if mode==3 else 0][-1]):
                    groups[i%2 if mode==3 else 0].pop()
                stack=groups[i%2 if mode==3 else 0]
                if stack:
                    output[i]=stack[-1]
                stack.append(i)
        return output
    lo=bounding(left,range(n),-1,False)
    hi=bounding(right,range(n-1,-1,-1),n,True)
    if mode in (0,3):
        score,position=max((v*(hi[i]-lo[i]-1),-i-1) for i,v in enumerate(a))
        return [score,-position]
    if mode in (1,4):
        return sum(v*(i-lo[i])*(hi[i]-i) for i,v in enumerate(a))
    def numbers(lower,upper,parity):
        return (upper-parity)//2-(lower-1-parity)//2
    return sum(
        v*sum(numbers(lo[i]+1,i,t)*numbers(i,hi[i]-1,1-t) for t in (0,1))
        for i,v in enumerate(a)
    )


def span_input(rng):
    n=rng.randint(6,26)
    return rows([[rng.randint(0,17) for _ in range(n)]],n)


def add_spans(pack):
    modes=[
        ("beacon-clear-arc","봉화대의 가려지지 않는 통로",
         "각 봉화대 양쪽에서 현재 높이 이상의 가장 가까운 봉화대를 경계로 삼습니다. 경계 사이에서 자신을 포함해 가려지지 않은 칸 수에 높이를 곱합니다.",
         "최대 점수와 그 점수를 내는 가장 작은 번호를 출력하세요."),
        ("prior-min-owner","유리 하중의 첫 최저 담당",
         "모든 연속 구간을 한 번씩 봅니다. 구간의 최저 높이가 여러 번 나오면 가장 왼쪽 봉화대가 그 구간을 맡습니다.",
         "모든 봉화대에 대해 (자신이 맡은 구간 수)×(자신의 높이)를 합해 출력하세요."),
        ("even-peak-owner","짝길이 점검의 첫 최고점",
         "길이가 짝수인 연속 구간만 봅니다. 각 구간에서는 최고 높이의 가장 왼쪽 봉화대가 대표입니다.",
         "각 구간 대표의 높이를 모두 합해 출력하세요."),
        ("parity-lantern-shadow","교차 배치 등대의 그림자",
         "봉화대를 앞과 뒤 양쪽에서 가리는 것은 높이 이상이며 번호의 홀짝이 자신의 번호와 같은 봉화대뿐입니다. 양쪽의 가장 가까운 경계 사이에 있는 칸 수에 높이를 곱합니다. 자신의 칸은 포함되며 다른 종류의 칸도 모두 셉니다.",
         "최대 점수와 그 점수를 내는 가장 작은 번호를 출력하세요."),
        ("opposed-sight-ends","관찰판 위아래의 비대칭 광선",
         "각 봉화대의 왼쪽 경계는 더 낮은 가장 가까운 봉화대, 오른쪽 경계는 더 높은 가장 가까운 봉화대입니다. 그 경계에 닿지 않고 자신을 포함하는 연속 구간마다 자신의 높이만큼 얻습니다. 같은 구간이라도 서로 다른 봉화대가 점수를 받을 수 있습니다.",
         "모든 봉화대의 점수를 합해 출력하세요."),
    ]
    for i,(slug,title,rule,out) in enumerate(modes):
        hint=[
            "양옆의 첫 경계 사이를 세세요.",
            "같은 높이를 한 구간에서 두 번 대표로 세지 않도록 양쪽 부등식을 다르게 정합니다.",
            "양 끝 번호의 홀짝이 다를 때만 길이가 짝수입니다.",
            "홀수 번호와 짝수 번호마다 별개의 후보 스택을 쓸 수 있습니다.",
            "왼쪽이 찾는 높이 조건과 오른쪽이 찾는 높이 조건은 독립입니다.",
        ][i]
        explanation=[
            "왼쪽과 오른쪽에서 높이가 현재보다 낮은 것을 팝하는 단조 스택을 씁니다. 두 경계를 각각 구하면 각 봉화대의 점수는 O(1)에 계산됩니다.",
            "왼쪽 경계는 작거나 같은 첫 높이, 오른쪽 경계는 엄격히 작은 첫 높이입니다. 같은 높이 중 앞선 것을 우선하는 규칙입니다. 양쪽의 가능한 끝점 개수 곱을 높이에 곱합니다.",
            "왼쪽에 크거나 같은 경계, 오른쪽에 엄격히 큰 경계를 둡니다. 그 사이에서 대표를 포함하는 구간의 양 끝 홀짝이 서로 다른 조합만 곱해서 셉니다.",
            "두 번의 단조 스택 순회에서 번호 홀짝별 스택을 분리해 경계를 구합니다. 너비 계산 시 원래 번호 차이를 쓰므로 다른 종류 칸도 셉니다.",
            "왼쪽 순회와 오른쪽 역순회에서 요구 조건에 맞지 않는 스택 뒤쪽을 따로 제거합니다. 각 봉화대가 허용하는 양 끝 선택 개수 곱을 높이에 곱합니다.",
        ][i]
        emit(pack,11+i,"bank-stack-"+slug,title,"monotonic-stack array","양쪽 경계가 정의하는 포함 구간",
             rule+" 한쪽에서 경계가 없으면 그쪽 배열 끝을 넘지 않는 범위까지 가능합니다.",
             "첫 줄에 N, 둘째 줄에 1번부터의 높이 N개가 나옵니다. 1≤N≤4,000, 0≤높이≤10⁶입니다.",out,hint,
             explanation+" 스택 삽입과 제거 총 O(N)입니다.",
             lambda s,m=i:spans(m,s),lambda s,m=i:spans(m,s,True) if ints(s)[0]<100 else None,
             span_input,edges=("1\n5","6\n8 8 8 8 8 8","6\n3 5 0 5 1 4"),
             stress=rows([[i%10 for i in range(3500)]],3500))


def lazy(mode,text,slow=False):
    nums=matrix(text)[1:]
    q=[] if slow else deque()
    sign=1
    offset=0
    flipped=False
    def value(x):
        return x if slow else sign*x+offset
    def ends():
        return (q[-1],q[0]) if flipped else (q[0],q[-1])
    def take(back):
        at_end=back^flipped
        return q.pop() if at_end else q.pop(0) if slow else q.popleft()
    output=[]
    for op,x in nums:
        if op==1:
            stored=x if slow else sign*(x-offset)
            if flipped:
                q.appendleft(stored)
            else:
                q.append(stored)
        elif op==2:
            if slow:
                q.reverse()
            else:
                flipped=not flipped
        elif op==3:
            multiplier,increment=((-1,x) if mode in (0,2,4) else (1,x)) if x%2==0 else (
                                    (-1,x) if mode in (1,3,4) else (1,x))
            if slow:
                q=[multiplier*v+increment for v in q]
            else:
                sign*=multiplier
                offset=multiplier*offset+increment
        elif not q:
            output.append(0)
        else:
            a,b=map(value,ends())
            if mode==0:
                back=abs(a-x)>abs(b-x)
            elif mode==1:
                back=a>=b
            elif mode==2:
                back=(a>=x and b<x)
            elif mode==3:
                back=abs(a)<abs(b) or abs(a)==abs(b) and b<a
            else:
                back=(a%2!=x%2 and b%2==x%2)
            removed=value(take(back))
            output.append(removed if mode<4 else removed*x)
    logical=reversed(q) if flipped else q
    return [*output, len(q), *map(value,logical)]


def lazy_input(rng):
    q=rng.randint(9,26)
    return rows([(rng.randint(1,4),rng.randint(-12,12)) for _ in range(q)])


def add_lazy(pack):
    modes=[
        ("temperature-reflection","온도판의 거울 교정","교정값이 짝수면 X−v, 홀수면 v+X로 바꿉니다.",
         "수거는 양 끝 중 X에 가까운 쪽을 꺼냅니다. 거리가 같으면 앞입니다."),
        ("odd-reverse-chart","검침판의 홀수 반사","교정값이 홀수면 X−v, 짝수면 v+X로 바꿉니다.",
         "수거는 양 끝의 값이 작은 쪽을 꺼냅니다. 같으면 뒤입니다."),
        ("threshold-switch-end","두 경계의 통과 기준","교정값이 짝수면 X−v, 홀수면 v+X로 바꿉니다.",
         "앞이 X 이상이고 뒤가 X 미만이면 뒤를 꺼냅니다. 그 외에는 앞입니다."),
        ("etching-negative-rim","표식판 테두리의 절댓값","교정값이 홀수면 X−v, 짝수면 v+X로 바꿉니다.",
         "절댓값이 큰 끝을 꺼냅니다. 절댓값이 같으면 더 작은 값 쪽, 값도 같으면 앞입니다."),
        ("ratio-parity-collector","대칭 눈금 회수기의 검사점","모든 교정은 X−v로 바꿉니다.",
         "앞과 X의 홀짝이 다르고 뒤와 X의 홀짝이 같으면 뒤를 꺼냅니다. 그 외에는 앞입니다."),
    ]
    for i,(slug,title,transform,remove) in enumerate(modes):
        output="수거한 값" if i<4 else "수거한 값에 요청값 X를 곱한 결과"
        emit(pack,11+i,"bank-deque-"+slug,title,"deque simulation","저장 순서와 일괄 반사·이동을 분리",
             f"줄의 값을 뒤에 추가할 수 있고, 앞뒤를 뒤집을 수도 있습니다. 한 번의 교정은 현재 줄 전체에 적용합니다. {transform} {remove}",
             "첫 줄에 Q, 다음 Q줄에 1 X(뒤 삽입), 2 X(뒤집기), 3 X(교정), 4 X(수거)가 나옵니다. 뒤집기에서 X는 사용하지 않습니다. 1≤Q≤3,000, |X|≤10⁶입니다.",
             f"명령 4마다 {output}를 적으세요. 빈 줄이면 0입니다. 마지막에 남은 개수와 앞부터의 값도 이어 출력하세요.",
             "오프셋 하나만 유지하면 부호가 바뀌는 교정을 다룰 수 없습니다.",
             "덱의 물리 방향과 논리 방향을 플래그 하나로 구분합니다. 값 변환 v=s·저장값+b는 s가 ±1이므로 삽입 시 역변환할 수 있고, 반사나 이동을 s,b에 합성하면 지연 처리됩니다. O(Q).",
             lambda s,m=i:lazy(m,s),lambda s,m=i:lazy(m,s,True) if ints(s)[0]<100 else None,lazy_input,
             edges=("1\n4 0","5\n1 -3\n1 5\n3 -2\n2 0\n4 1","4\n3 0\n3 1\n1 -5\n4 -1"),
             stress=rows([(1,1),(3,0),(2,0),(4,-1)]*500))


def cargo_score(mode,text,slow=False):
    (n,l,u,fee),a=matrix(text)
    changes=[-x if mode==1 else x-fee if mode==3 else x for x in a]
    p=list(accumulate(changes,initial=0))
    q=[deque(),deque()]
    best=None
    def eligible(j):
        return mode!=4 or a[j]<0
    def group(t, end=False):
        if mode in (0,1,3):
            return 0
        return (t%2) ^ int(end and mode==4)
    for r in range(l,n+1):
        g=group(r,True)
        if slow:
            js=[j for j in range(max(0,r-u),r-l+1) if eligible(j) and group(j)==g]
            if not js:
                continue
            j=min(js,key=lambda j:(p[j],j))
        else:
            j=r-l
            if eligible(j):
                line=q[group(j)]
                while line and p[line[-1]]>p[j]:
                    line.pop()
                line.append(j)
            line=q[g]
            while line and line[0]<r-u:
                line.popleft()
            if not line:
                continue
            j=line[0]
        candidate=(p[r]-p[j],-j-1,-r)
        best=candidate if best is None else max(best,candidate)
    if best is None:
        return ["NONE"]
    x,j,r=best
    return [-x if mode==1 else x,-j,-r]


def cargo_input(rng):
    n=rng.randint(8,30)
    l=rng.randint(1,n//2)
    return rows([[rng.randint(-9,10) for _ in range(n)]],n,l,rng.randint(l,n),rng.randint(-3,4))


def add_cargo(pack):
    modes=[
        ("track-highest-reading","기록선의 제한 폭 최대합","합이 가장 큰 구간을 고릅니다."),
        ("cold-run-condenser","냉각 후 남은 최소 열량","합이 가장 작은 구간을 고릅니다."),
        ("paired-position-detectors","짝수 폭의 음성 감지","길이가 짝수인 구간 중 합이 가장 큰 구간을 고릅니다."),
        ("metered-coil-gain","폭마다 요금을 내는 권선","점수는 구간 합에서 길이×F를 뺀 값입니다. 점수가 가장 큰 구간을 고릅니다."),
        ("dark-trigger-interval","음수 촉발점의 홀수 탐색","첫 칸이 음수이며 길이가 홀수인 구간 중 합이 가장 큰 구간을 고릅니다."),
    ]
    for i,(slug,title,rule) in enumerate(modes):
        emit(pack,11+i,"bank-deque-"+slug,title,"monotonic-deque prefix-sum","길이 범위를 만족하는 누적합 후보",
             f"값들이 일정 순서로 놓여 있습니다. 길이가 L 이상 U 이하인 비어 있지 않은 구간만 후보입니다. {rule} "
             "동률이면 시작 번호, 그 뒤 끝 번호가 작은 구간을 고릅니다.",
             "첫 줄에 N,L,U,F, 둘째 줄에 값 N개가 나옵니다. 1≤L≤U≤N≤4,000, |F|와 각 값의 절댓값은 10⁸ 이하입니다.",
             "선택한 값 또는 점수, 1부터 센 양 끝 번호를 출력하세요. 허용할 수 있는 구간이 없으면 NONE입니다.",
             "끝이 r로 정해지면 시작 직전 누적합 인덱스의 범위가 [r−U,r−L]로 좁혀집니다.",
             "최소합은 원소 부호를 바꿔 최대합으로 처리합니다. 길이당 요금은 각각의 원소에서 빼면 됩니다. "
             "오른쪽 끝을 진행하며 새로 허용되는 시작 누적합 후보를 증가 덱에 넣습니다. 홀짝 조건이면 후보 덱을 둘로 나누고 시작값 조건은 삽입 때 검사합니다. O(N).",
             lambda s,m=i:cargo_score(m,s),lambda s,m=i:cargo_score(m,s,True) if ints(s)[0]<100 else None,cargo_input,
             edges=("1 1 1 0\n9","4 2 3 2\n1 -4 0 6","6 1 4 0\n0 0 0 0 0 0"),
             stress=rows([[1,-2,3,-1,1]*680],3400,10,2400,3))


def lineage(mode,text,slow=False):
    (_,),*ops=matrix(text)
    version=[()]
    size=len(ops)+1
    columns=size.bit_length()
    depth=[0]
    sums=[0]
    node_values=[0]
    jumps=[[0]*columns]
    joined={}
    result=[]
    roots=[0]
    def ascend(node,k):
        step=0
        while k:
            if k&1:
                node=jumps[node][step]
            step+=1
            k>>=1
        return node
    def common(a,b):
        if depth[a]<depth[b]:
            a,b=b,a
        a=ascend(a,depth[a]-depth[b])
        if a==b:
            return a
        for z in range(columns-1,-1,-1):
            if jumps[a][z]!=jumps[b][z]:
                a,b=jumps[a][z],jumps[b][z]
        return jumps[a][0]
    def add(node,x):
        if (node,x) in joined:
            return joined[node,x]
        new=len(depth)
        joined[node,x]=new
        depth.append(depth[node]+1)
        sums.append(sums[node]+(abs(x) if mode==4 else x))
        node_values.append(x)
        row=[node]
        for i in range(1,columns):
            row.append(jumps[row[-1]][i-1])
        jumps.append(row)
        return new
    for op,p,x in ops:
        if slow:
            current=version[p]
            if op==1:
                current=current+(x,)
                r=len(current) if mode==0 else sum(current)
            elif op==2:
                current=current[:max(0,len(current)-x)]
                r=len(current) if mode==0 else sum(current)
            else:
                other=version[x]
                if mode==0: r=len(current)-len(other)
                elif mode==1: r=sum(current)-sum(other)
                elif mode==2: r=current[-1]-other[-1] if current and other else 0
                else:
                    k=next((i for i,(a,b) in enumerate(zip(current,other)) if a!=b),min(len(current),len(other)))
                    r=k if mode==3 else sum(map(abs,current[k:]))+sum(map(abs,other[k:]))
            version.append(current)
        else:
            node=roots[p]
            if op==1:
                node=add(node,x)
                r=depth[node] if mode==0 else sums[node]
            elif op==2:
                node=ascend(node,min(x,depth[node]))
                r=depth[node] if mode==0 else sums[node]
            else:
                b=roots[x]
                if mode==0: r=depth[node]-depth[b]
                elif mode==1: r=sums[node]-sums[b]
                elif mode==2: r=node_values[node]-node_values[b] if node and b else 0
                else:
                    meet=common(node,b)
                    r=depth[meet] if mode==3 else sums[node]+sums[b]-2*sums[meet]
            roots.append(node)
        if slow and mode==4 and op<3:
            r=sum(map(abs,current))
        result.append(r)
    return result


def lineage_input(rng):
    n=rng.randint(8,24)
    items=[]
    for i in range(n):
        op=rng.choice((1,1,2,3))
        x=rng.randint(-4,5) if op==1 else rng.randint(0,n if op==2 else i)
        items.append((op,rng.randint(0,i),x))
    return rows(items)


def add_lineage(pack):
    modes=[
        ("branching-record-depth","기록지 분기의 깊이 차이","삽입과 회수에서 끝난 버전의 길이, 비교에서 P의 길이에서 X의 길이를 뺀 차"),
        ("branch-difference","복제 기록의 금액 차","삽입과 회수에서 끝난 버전의 합, 비교에서 P의 합에서 X의 합을 뺀 차"),
        ("clipped-branch-last","두 보관본의 마지막 각인","삽입과 회수에서 끝난 버전의 합, 비교에서 P의 마지막 값에서 X의 마지막 값을 뺀 차(어느 한쪽이라도 비면 0)"),
        ("reused-prefix-spine","같은 뿌리까지 남는 판본","삽입과 회수에서 끝난 버전의 합, 비교에서 두 버전의 값들이 처음부터 같은 구간의 길이"),
        ("unshared-prototype-paint","시제품 분기 뒤의 제거 비용","삽입과 회수에서 끝난 버전의 절댓값 합, 비교에서 처음부터 같은 구간은 제외하고 두 버전에 남은 값들의 절댓값 합"),
    ]
    stress=rows([(1,i-1,i%7) if i%4<3 else (3,i-1,i//2) for i in range(1,1901)])
    for i,(slug,title,out) in enumerate(modes):
        emit(pack,11+i,"bank-stack-"+slug,title,"stack binary-lifting","이전 버전을 보존하는 연결 스택",
             f"빈 버전 0에서 시작합니다. 매 명령은 이전 버전 P를 기반으로 새 번호의 버전을 만듭니다. 삽입은 값 하나를 뒤에 붙입니다. 회수는 뒤에서 K개를 지우며 모자라면 빈 버전입니다. 비교는 P의 상태를 그대로 복제합니다. 기록 기준은 {out}입니다.",
             "첫 줄에 Q, i번째 명령 줄에 1 P X(값 삽입), 2 P K(회수), 3 P X(두 버전 비교)가 나옵니다. 새 버전 번호가 i입니다. 1≤Q≤2,500, 0≤P<i, 삽입 |X|≤10⁸, 회수 0≤K≤Q, 비교 0≤X<i입니다.",
             "각 명령의 기록값을 순서대로 출력하세요.",
             "버전 전체를 복사하는 대신 마지막 노드 번호를 복사하세요.",
             "삽입할 때 마지막 노드를 부모로 하는 노드를 만들고 길이와 누적합을 저장합니다. 회수는 이진 리프팅으로 부모 쪽으로 올라갑니다. "
             "같은 (부모 노드,값)은 같은 노드를 재사용하면 동일한 값 접두부가 실제로 같은 노드입니다. 공통 접두부는 최소 공통 조상에 대응합니다. 시간과 공간 O(Q log Q).",
             lambda s,m=i:lineage(m,s),lambda s,m=i:lineage(m,s,True) if ints(s)[0]<100 else None,lineage_input,
             edges=("1\n3 0 0","3\n1 0 7\n1 0 7\n3 1 2","4\n1 0 2\n1 1 -5\n2 2 4\n3 2 3"),stress=stress)
