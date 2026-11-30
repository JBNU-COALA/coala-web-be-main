"""Range exercise bank organized by index representation and update cost."""

from itertools import accumulate

from .authoring import BankPack, matrix, rows
from .bank_structures_support import emit
from . import bank_structures_range_middle as middle
from . import bank_structures_range_advanced as advanced
from . import bank_structures_range_offline as offline


def interval_input(rng,initial=False):
    n,q=rng.randint(4,28),rng.randint(5,15)
    ops=[]
    for _ in range(q):
        l=rng.randint(1,n)
        ops.append((l,rng.randint(l,n),rng.randint(-5,7)))
    if initial:
        ops.insert(0,[rng.randint(-6,6) for _ in range(n)])
    return rows(ops,n,q)


def query_input(rng):
    n,q=rng.randint(6,24),rng.randint(5,15)
    a=[rng.randint(-9,9) for _ in range(n)]
    rs=[]
    for _ in range(q):
        lo=rng.randint(1,n)
        rs.append((lo,rng.randint(lo,n)))
    return rows([a,*rs],n,q)


def heat(mode,text,slow=False):
    (n,q),*data=matrix(text)
    active=[0]*(n+2)
    if slow:
        for l,r,x in data:
            for i in range(l,r+1):
                if mode==0:
                    v=x
                elif mode==1:
                    v=x if (i-l)%2==0 else 0
                elif mode==2:
                    v=x*(-1 if (i-l)%2 else 1)
                elif mode==3:
                    v=x*(i-l+1)
                else:
                    v=x*(min(i-l,r-i)+1)
                active[i]+=v
    else:
        diffs=[[[0]*(n+3) for _ in range(2)] for _ in range(2)]
        def save(group,lo,hi,a,b):
            diffs[group][0][lo]+=a
            diffs[group][0][hi+1]-=a
            diffs[group][1][lo]+=b
            diffs[group][1][hi+1]-=b
        for l,r,x in data:
            for group in (0,1):
                if mode==0:
                    save(group,l,r,0,x)
                elif mode==1:
                    if l%2==group:
                        save(group,l,r,0,x)
                elif mode==2:
                    save(group,l,r,0,x if l%2==group else -x)
                elif mode==3:
                    save(group,l,r,x,x*(1-l))
                else:
                    m=(l+r)//2
                    save(group,l,m,x,x*(1-l))
                    if m<r:
                        save(group,m+1,r,-x,x*(r+1))
        totals=[[list(accumulate(a)),list(accumulate(b))] for a,b in diffs]
        for i in range(1,n+1):
            slope,offset=totals[i%2]
            active[i]=slope[i]*i+offset[i]
    return [sum(active),sum(i*a for i,a in enumerate(active))]


def add_heat(pack):
    variants=[
        ("uniform-surface-warming","한꺼번에 데운 축열 바닥","범위의 모든 칸에 X를 더합니다."),
        ("aligned-treadle-coverage","한 칸 건너 밟는 가설 판","L부터 시작해 두 칸마다 X를 더합니다. 즉 L,L+2처럼 번호가 이어집니다."),
        ("checker-copper-charges","맞물린 극판의 교차 전하","L번 칸에 X를, 그다음 칸에 −X를 더하며 두 값을 R까지 번갈아 사용합니다."),
        ("repair-tape-graded-coat","보수 테이프의 편향 도장","L번 칸에 X를 더하고 R까지 한 칸 갈 때마다 더하는 양이 X만큼 증가합니다."),
        ("tent-wall-graded-coat","두 끝에서 안으로 쌓는 천막 도장","각 칸의 추가량은 X×(두 끝 L,R 중 가까운 쪽까지의 거리+1)입니다."),
    ]
    for i,(slug,title,operation) in enumerate(variants):
        emit(pack,i+1,"bank-range-"+slug,title,"difference-array array","넓은 갱신을 경계 사건으로 변환",
             f"모든 칸의 값은 0에서 시작합니다. 작업 한 건에 양끝 L,R과 기본 양 X가 정해집니다. {operation} 여러 작업의 변화량은 서로 더합니다.",
             "첫 줄에 N,Q, 다음 Q줄에 L R X가 나옵니다. 1≤N≤6,000, 1≤Q≤3,000, 1≤L≤R≤N, |X|≤10⁶입니다.",
             "모든 칸의 값의 합과 각 1부터 센 칸의 번호에 그 값을 곱해 더한 합을 순서대로 출력하세요.",
             "작업이 시작하거나 그만 적용되는 경계에만 변화량을 미리 표시하세요.",
             "홀수·짝수 번호의 갱신을 따로 기록할 수 있습니다. 위치에 비례하는 양은 기울기와 절편으로 분리하고 가운데에서 기울기가 바뀌면 구간을 쪼갭니다. "
             "각 계수의 차분 배열을 누적하면 번호마다 최종 값을 얻습니다. O(N+Q).",
             lambda s,m=i:heat(m,s),lambda s,m=i:heat(m,s,True) if max(matrix(s)[0])<100 else None,
             interval_input,edges=("1 1\n1 1 -9","5 2\n1 5 3\n2 3 -5","7 3\n1 7 3\n3 7 1\n4 4 7"),
             stress=rows([(1,5000,3),(2500,5000,-1),(2500,2500,3)]*600,5000,1800))


def static(mode,text,slow=False):
    (n,q),a,*asks=matrix(text)
    marks=[(
        x if mode==0 else abs(x) if mode==1 else x*((-1)**i) if mode==2
        else x*x if mode==3 else x*i
    ) for i,x in enumerate(a,1)]
    pref=list(accumulate(marks,initial=0))
    a_pref=list(accumulate(a,initial=0))
    out=[]
    for l,r in asks:
        if slow:
            block=a[l-1:r]
            if mode==0: val=sum(block)
            elif mode==1: val=sum(map(abs,block))
            elif mode==2: val=sum(x if j%2==0 else -x for j,x in enumerate(block))
            elif mode==3: val=sum(x*x for x in block)
            else: val=sum(j*x for j,x in enumerate(block,1))
        else:
            val=pref[r]-pref[l-1]
            if mode==2 and l%2:
                val=-val
            if mode==4:
                val-=(l-1)*(a_pref[r]-a_pref[l-1])
        out.append(val)
    return out


def add_static(pack):
    variants=[
        ("tally-coop-squares","협동 작업표의 계량 읽기","구간 안의 값의 합"),
        ("unbalanced-torque-rounds","방향을 떼고 본 회전량","구간 안의 값마다 부호를 떼어 더한 합"),
        ("travelling-signed-band","첫 칸부터 번갈아 읽는 점검선","앞에서부터 더하기와 빼기를 번갈아 적용한 합"),
        ("squared-panel-scope","제곱으로 재는 압력판","각 값을 제곱해서 더한 합"),
        ("local-ruler-weight","연속판마다 새로 채우는 눈금","구간의 첫 칸을 1로 다시 번호 매겼을 때 값에 그 새 번호를 곱해 더한 합"),
    ]
    for i,(slug,title,quantity) in enumerate(variants):
        emit(pack,i+1,"bank-range-"+slug,title,"prefix-sum array","구간식에 필요한 접두 합을 만들기",
             f"일렬로 놓인 측정값에 대해 양끝을 포함한 구간 질의가 들어옵니다. 각 질의에서는 {quantity}을 계산합니다. 원래 값은 변하지 않습니다.",
             "첫 줄에 N,Q, 둘째 줄에 값 N개, 다음 Q줄에 L R이 나옵니다. 1≤N,Q≤3,000, 1≤L≤R≤N, |값|≤10⁶입니다.",
             "질의 결과를 순서대로 출력하세요.","부호, 제곱, 원래 위치 가중치처럼 미리 계산할 항목을 분리하세요.",
             "각 칸을 적절히 변환한 뒤 접두 합을 만들면 구간의 합을 접두 합 차로 구합니다. "
             "질의 시작점을 기준으로 부호나 가중치를 바꾸는 경우에는 마지막에 시작 번호에 따른 보정을 합니다. O(N+Q).",
             lambda s,m=i:static(m,s),lambda s,m=i:static(m,s,True) if max(matrix(s)[0])<100 else None,
             query_input,edges=("1 1\n-5\n1 1","4 3\n4 0 -6 4\n1 4\n2 4\n3 3","6 2\n1 0 -5 1 4 -9\n1 3\n4 6"))


def commands(mode,text,slow=False):
    (n,q),a,*ops=matrix(text)
    out=[]
    for op,l,r,x in ops:
        if op==1:
            if slow:
                if mode==3:
                    delta=1 if x%2 else -1
                    a=[a[l-1+(i+delta-(l-1))%(r-l+1)] if l-1<=i<r else v for i,v in enumerate(a)]
                else:
                    def mutate(i,v):
                        inside=l-1<=i<r
                        if not inside: return v
                        if mode==0: return x
                        if mode==1: return v+(x if (i+1)%2 else 0)
                        if mode==2: return min(v,x)
                        return min(abs(x),max(-abs(x),v))
                    a=[mutate(i,v) for i,v in enumerate(a)]
            else:
                if mode==3:
                    segment=a[l-1:r]
                    a[l-1:r]=segment[1:]+segment[:1] if x%2 else segment[-1:]+segment[:-1]
                else:
                    for i in range(l-1,r):
                        if mode==0:
                            a[i]=x
                        elif mode==1:
                            if (i+1)%2: a[i]+=x
                        elif mode==2:
                            a[i]=min(x,a[i])
                        else:
                            a[i]=min(abs(x),max(-abs(x),a[i]))
        else:
            if slow:
                block=[v for i,v in enumerate(a,1) if l<=i<=r]
            else:
                block=a[l-1:r]
            value=(sum(block) if mode<2 else max(block) if mode==2 else block[0]-block[-1]
                   if mode==3 else sum(abs(y)==abs(x) for y in block))
            out.append(value)
    return [*out,sum(a)]


def command_input(rng):
    n,q=rng.randint(4,20),rng.randint(6,22)
    a=[rng.randint(-8,9) for _ in range(n)]
    ops=[]
    for _ in range(q):
        l=rng.randint(1,n)
        ops.append((rng.randint(1,2),l,rng.randint(l,n),rng.randint(-5,8)))
    return rows([a,*ops],n,q)


def add_commands(pack):
    variants=[
        ("direct-cover-boards","정해진 값으로 덮는 접시 줄","구간 안을 전부 X로 바꿉니다.","값들을 더합니다."),
        ("odd-track-work","홀수 번호 선반의 이동량","구간 안에서 번호가 홀수인 칸에만 X를 더합니다.","값들을 모두 더합니다."),
        ("lowered-heat-plate","도금판의 상한 줄이기","구간의 각 값에 대하여 X보다 높으면 X로 낮춥니다.","가장 큰 값을 읽습니다."),
        ("rotate-housing-labels","통조림 띠 조각의 한 칸 회전","X가 홀수면 [L,R]의 안에서 모든 값을 왼쪽으로 한 칸씩 옮기고 첫 값이 끝으로 갑니다. 짝수면 그 반대로 옮깁니다.","왼쪽 끝에서 오른쪽 끝의 값을 뺍니다."),
        ("bounded-board-stops","보정 눈금의 위아래 제한","구간 안의 값을 −|X| 이상 |X| 이하가 되도록 범위를 벗어난 값만 더 가까운 끝값으로 맞춥니다.","절댓값이 |X|인 값의 수를 셉니다."),
    ]
    for i,(slug,title,change,query) in enumerate(variants):
        emit(pack,i+1,"bank-range-"+slug,title,"array simulation","포함 구간을 수정한 뒤 이어지는 질의",
             f"띠의 상태를 명령 순서대로 유지합니다. 갱신에서는 {change} 질의에서는 {query} 양 끝 칸도 구간에 포함합니다.",
             "첫 줄에 N,Q, 둘째 줄에 초기값 N개, 이어 Q줄에 1 L R X(갱신) 또는 2 L R X(질의)가 나옵니다. 1≤N≤180, 1≤Q≤360, 1≤L≤R≤N, |값|,|X|≤10⁶입니다.",
             "모든 질의 결과를 순서대로 쓰고 마지막에 최종 배열 값의 합을 출력하세요.",
             "번호는 1부터지만 배열의 첫 칸은 보통 인덱스 0입니다.",
             "갱신과 질의를 각각 지정 구간의 직접 순회로 처리합니다. 회전 갱신은 다른 값을 덮기 전에 한쪽 끝을 보존합니다. O(NQ).",
             lambda s,m=i:commands(m,s),lambda s,m=i:commands(m,s,True),command_input,
             edges=("1 1\n-6\n2 1 1 6","3 3\n5 7 -7\n1 1 3 -4\n2 2 3 -4\n1 2 2 0","4 2\n1 4 -1 1\n1 1 4 1\n2 1 4 2"))


def edges_in_range(mode,text,slow=False):
    (n,q),a,*asks=matrix(text)
    def value(x,y):
        if mode==0: return int(x!=y)
        if mode==1: return max(0,y-x)
        if mode==2: return int(x%2!=y%2)
        if mode==3: return x*y if x*y<0 else 0
        return abs(y-x) if x>=y else 0
    scores=[value(x,y) for x,y in zip(a,a[1:])]
    p=list(accumulate(scores,initial=0))
    return [sum(value(x,y) for x,y in zip(a[l-1:r-1],a[l:r])) if slow
            else p[r-1]-p[l-1] for l,r in asks]


def add_edges(pack):
    variants=[
        ("edge-tone-changes","접힌 테두리의 글자 교대","값이 달라지면 1, 같으면 0"),
        ("total-ascent-climbs","고갯마루의 누적 상승량","오른쪽 값이 더 크면 차이, 아니면 0"),
        ("parity-switch-seams","이음선의 반대 홀짝","두 값의 홀짝이 다르면 1, 같으면 0"),
        ("negative-mold-pairing","서로 다른 부호의 접합 점수","부호가 반대이면 두 값의 곱, 그 외에는 0"),
        ("falling-step-debt","내려간 이음의 총 낙차","오른쪽 값이 작거나 같으면 두 값의 차의 절댓값, 아니면 0"),
    ]
    for i,(slug,title,move) in enumerate(variants):
        emit(pack,i+1,"bank-range-"+slug,title,"prefix-sum array","질의가 셀 내부 이음만 고르기",
             f"서로 붙은 값 두 개 사이에 이음 하나가 있습니다. 이음의 점수는 {move}입니다. 질의로 주어진 구간의 안에 두 끝이 모두 들어오는 이음만 봅니다.",
             "첫 줄에 N,Q, 둘째 줄에 부호 있는 값 N개, 다음 Q줄에 L R이 나옵니다. 1≤N,Q≤2,500, 1≤L≤R≤N, |값|≤10⁵입니다.",
             "각 질의에서 선택된 이음 점수 합을 출력하세요. 한 칸짜리 구간은 0입니다.",
             "N개 칸에는 N−1개의 이음이 있습니다. 구간의 마지막 칸 오른쪽 이음은 포함하지 않습니다.",
             "이음 점수를 별도 배열에 기록하고 그 접두 합 차로 계산합니다. [L,R]의 점수는 앞에서 R−1번째 이음까지의 합에서 L−1번째 이음까지의 합을 뺀 값입니다. O(N+Q).",
             lambda s,m=i:edges_in_range(m,s),lambda s,m=i:edges_in_range(m,s,True) if max(matrix(s)[0])<100 else None,
             query_input,edges=("1 1\n7\n1 1","4 2\n-2 6 0 2\n1 4\n2 4","5 1\n-4 4 -4 4 0\n2 5"))


def sort_band(mode,text,slow):
    (n,q),a,*asks=matrix(text)
    answers=[]
    for l,r,k in asks:
        segment=a[l-1:r]
        if slow:
            freq={v:segment.count(v) for v in set(segment)}
            at=[v for v in sorted(freq) for _ in range(freq[v])]
        else:
            at=sorted(segment)
        if mode==0:
            answers.append(at[0])
        elif mode==1:
            answers.append(at[-1]-at[0])
        elif mode==2:
            answers.append(at[(len(at)-1)//2])
        elif mode==3:
            answers.append(sum(at[:min(k,len(at))]))
        else:
            answers.append(at[-min(k,len(at))])
    return answers


def band_input(rng):
    text=query_input(rng)
    lines=text.splitlines()
    return "\n".join([*lines[:2],*(s+" "+str(rng.randint(1,9)) for s in lines[2:])])


def add_bands(pack):
    modes=[
        ("minimum-stored-ink","인쇄 구간에서 가장 가벼운 잉크","최솟값"),
        ("pressure-band-stretch","누름 폭의 최저·최고 낙차","최댓값에서 최솟값을 뺀 차"),
        ("median-prototype-value","견본 묶음의 낮은 중앙값","값이 짝수 개일 때 가운데 둘 중 작은 값인 중앙값"),
        ("small-sample-calibration","가벼운 검사물 묶음의 총량","낮은 값부터 K번째까지의 합"),
        ("ranked-surface-height","상단부터 내린 표면 눈금","높은 값부터 K번째 값"),
    ]
    for i,(slug,title,target) in enumerate(modes):
        emit(pack,i+1,"bank-range-"+slug,title,"array sorting","구간을 하나의 정렬 대상 집합으로 읽기",
             f"검수표에 적힌 양끝 사이의 값만 떼어 봅니다. 구간의 {target}을 읽습니다. 입력에 같은 값이 여러 번 나오면 나온 횟수대로 셉니다. K가 구간 길이보다 큰 규칙에서는 길이를 K 대신 사용합니다.",
             "첫 줄에 N,Q, 둘째 줄에 값 N개, 다음 Q줄에 L R K가 나옵니다. 1≤N,Q≤180, 1≤L≤R≤N, 1≤K≤180, |값|≤10⁶입니다.",
             "각 질의 결과를 순서대로 출력하세요.","범위 밖의 값은 정렬 순위에 끼어들면 안 됩니다.",
             "질의마다 해당 구간 값만 복사합니다. 범위와 최솟값은 직접 읽어도 되며, 순위나 여러 낮은 값이 필요하면 복사본을 정렬합니다. 상한 O(QN log N).",
             lambda s,m=i:sort_band(m,s,False),lambda s,m=i:sort_band(m,s,True),
             band_input,edges=("1 1\n-7\n1 1 10","5 2\n1 1 3 -1 7\n1 3 3\n3 5 2","4 1\n8 8 0 0\n1 4 2"))


def build():
    pack=BankPack("range-queries")
    for family in (add_heat,add_static,add_commands,add_edges,add_bands,
                   middle.add_points,middle.add_difference,middle.add_sparse,middle.add_segments,
                   middle.add_index_register,advanced.add_layers,advanced.add_junctions,
                   offline.add_offline,offline.add_rectangles):
        family(pack)
    return pack.problems
