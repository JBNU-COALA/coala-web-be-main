"""Ordering and monotone feasibility exercises over a new set of calibration rules."""

from bisect import bisect_left, bisect_right
from dataclasses import dataclass
from heapq import heappop, heappush
from itertools import accumulate, combinations
from random import Random

from .authoring import BankPack, matrix, rows


@dataclass(frozen=True)
class Gauge:
    code: str
    title: str
    description: str
    score: object


GAUGES = (
    Gauge("lower-bound", "낮은 눈금", "보정값으로 두 눈금 a,b 중 더 작은 값을 씁니다.", min),
    Gauge("imbalance", "두 눈금의 편차", "보정값은 두 눈금의 차이 절댓값입니다.", lambda a,b:abs(a-b)),
    Gauge("opposite-angle", "다른 쪽 오차", "보정값은 a의 제곱에서 b의 제곱을 뺀 값입니다.", lambda a,b:a*a-b*b),
    Gauge("cross-strength", "교차 보정", "보정값은 a×b이며, 음수도 유효한 값입니다.", lambda a,b:a*b),
    Gauge("paired-reserve", "맞물린 잔량", "a와 b가 같은 부호이면 a+b를, 그 외에는 절댓값이 큰 눈금을 보정값으로 씁니다. 0은 양수 쪽으로 분류합니다. 동률이면 b입니다.",
          lambda a,b:a+b if (a>=0)==(b>=0) else a if abs(a)>abs(b) else b),
)
EXTRAS={1,2,4,5,6,8,9,11,13,15}
LESSONS=(
 ("supply-orders","대여 시편의 시험 순서","", "보정값 오름차순으로 시편을 시험합니다. 동률이면 b가 큰 시편을 먼저 두고, 그래도 같으면 먼저 접수한 시편을 둡니다.",
  "시험할 시편의 번호를 순서대로 출력하세요.","시편마다 (보정값, −b, 번호)를 만들어 정렬합니다. O(N log N)."),
 ("tier-ribbons","전시 표지의 겹치지 않는 순위","t", "보정값이 자기보다 T를 초과하여 낮은 시편의 수에 1을 더한 값을 순위로 삼습니다.",
  "입력 순서대로 모든 순위를 출력하세요.","보정값을 정렬하면 자기 보정값−T 미만인 값의 개수는 하한 탐색으로 구합니다. O(N log N)."),
 ("instrument-pick","동률을 가르는 예비 장비","t", "보정값이 목표 T에 가까운 장비를 고릅니다. 동률이면 a,b의 합이 큰 장비, 그래도 같으면 번호가 작은 장비를 고릅니다.",
  "선택한 번호와 목표까지의 차이 절댓값을 출력하세요.","(목표까지 차이, −(a+b), 번호)를 최소화합니다. 목표가 하나이므로 전체를 한 번만 살펴도 됩니다. O(N)."),
 ("bracket-groups","접수대에서 나뉜 등간격 칸","t", "보정값 오름차순으로 줄을 세웁니다. 이웃한 두 기록 간 차가 T보다 크면 다음 묶음으로 넘어갑니다. 같은 값의 기록도 각각 한 자리입니다.",
  "묶음 수와 가장 작은 묶음의 크기를 출력하세요.","정렬 후 직전 값과 차가 T보다 큰 지점이 새 묶음의 시작입니다. 묶음이 끝날 때 크기를 비교합니다. O(N log N)."),
 ("matching-batch","한 장에 붙는 표본 묶음","k", "서로 다른 K개 기록을 골랐을 때 가장 작은 보정값과 가장 큰 보정값의 차이가 폭입니다. 폭이 작아야 하며 동률이면 선택한 최솟값이 더 작아야 합니다.",
  "최소 폭과 그 폭을 얻는 가장 작은 왼쪽 값을 출력하세요.","정렬된 기록의 K개 연속 창만 검사합니다. 어떤 K개를 골라도 그 최솟값부터 K개를 연속 선택한 폭은 더 크지 않습니다. O(N log N)."),
 ("quantile-shelf","서고 교환 표본의 유효 순서","k l h", "보정값이 L 이상 H 이하인 시편만 남깁니다. 보정값 순서로 K번째 시편의 보정값과, 그 시편과 같은 보정값을 가진 유효 시편 수를 찾습니다. 같은 보정값도 모두 별개 자리입니다.",
  "K번째 보정값과 동률 수를 출력하세요. 유효 시편이 모자라면 NONE을 출력합니다.","정렬 후 L의 하한, H의 상한으로 구간을 잡습니다. K번째가 있다면 그 값의 하한과 상한의 차를 구합니다. O(N log N)."),
 ("unlike-terminals","서로 다른 단자 계열의 조합","t", "a가 음수인 시편 한 개와 a가 0 이상인 시편 한 개를 골라 조립합니다. 두 보정값의 합이 T 이하인 조합을 셉니다.",
  "유효 조합 수를 출력하세요.","두 계열을 분리합니다. 한쪽을 정렬하고 다른 쪽 값마다 T−값 이하의 개수를 상한으로 구합니다. O(N log N)."),
 ("clips-between","두 고정부의 합과 거리","k t", "서로 다른 고정부 두 개를 골랐을 때 보정값의 합이 T를 넘지 않고, 차이 절댓값이 K 이하이면 같은 받침대를 쓸 수 있습니다.",
  "순서 없는 유효 쌍 수를 출력하세요.","정렬한 뒤 왼쪽 값 x마다 그 뒤에서 min(T−x,x+K) 이하인 후보만 셉니다. O(N log N)."),
 ("binding-capacity","따로 준비하는 묶음마다 필요한 용량","k", "입력 순서를 지켜 연속 묶음 최대 K개로 나눕니다. 각 밀봉 묶음에 내부 보정값의 절댓값 합을 담고, 가장 큰 b의 절댓값만큼 별도 완충재를 둡니다.",
  "모든 묶음이 쓸 수 있는 공통 용량의 최솟값을 출력하세요.","고정 용량에서 길게 담을 수 있는 접두사를 반복해 묶음 수를 최소화합니다. 합과 최대 절댓값은 한 원소를 넣을 때 모두 감소하지 않습니다. O(N log C)."),
 ("bench-lag","한 번씩 늦게 시작하는 접수기","k", "시편마다 전용 접수기가 있습니다. 접수기는 |a|일에 첫 표를 내고 이후 보정값의 절댓값+1일마다 표를 한 장 냅니다. 각 접수기는 표를 계속 냅니다.",
  "모든 접수기의 총 발행 수가 처음으로 K장 이상이 되는 날을 출력하세요.","날짜 d에 접수기별 발행 장수를 식으로 계산합니다. 총 발행이 K에 도달하는 첫 날짜를 이분 탐색합니다. O(N log D)."),
 ("spread-rank","신호 사이 간격 등수","k", "b가 홀수인 시편 하나와 짝수인 시편 하나를 골라 보정값의 차이 절댓값을 구합니다. 모든 유효 쌍의 차이를 나열해 오름차순으로 놓습니다. 같은 차이도 서로 다른 쌍마다 한 자리씩 차지합니다.",
  "K번째 간격을 출력하세요. 유효 쌍이 모자라면 NONE입니다.","두 계열을 정렬합니다. 폭 d 이하인 간격을 세려면 한 계열의 x마다 다른 계열에서 [x−d,x+d]에 들어오는 범위를 양쪽 투 포인터로 갱신합니다. 개수가 K 이상인 최초 폭을 이분 탐색합니다. O(N log N+N log D)."),
 ("priority-distance","검수 순서가 뒤집혀 생긴 지연점","t", "원본 접수 순서에서 b의 홀짝이 서로 다르고 앞의 보정값이 뒤의 보정값보다 T를 초과해 크면 지연 상황입니다. 그 두 시편의 원래 번호 차이만큼 지연점을 더합니다.",
  "총 지연점을 출력하세요.","b의 홀짝마다 이전 보정값의 빈도와 인덱스 합을 좌표 압축한 펜윅 트리에 저장합니다. 반대 계열의 후보가 c개이고 그 번호 합이 s라면 현재 i에서 추가 점수가 ci−s입니다. O(N log N)."),
 ("release-quota","절삭 한도로 확정한 적재 승인","t", "각 장비에 보정값 절댓값만큼 요청량이 있습니다. 공통 상한 C를 적용하여 min(C, 요청량)만 승인합니다. 승인 총량이 T 이상이 되는 상한 중 가장 작은 것을 사용합니다.",
  "최소 상한과 그때 승인 총량을 출력하세요. 모든 요청을 받아도 부족하면 NONE입니다.","정렬된 절댓값과 누적합으로 한도 이하 요청과 상한을 적용한 요청을 나눕니다. 승인 총량이 충분해지는 최초 상한을 찾습니다. O(N log N+log N·log C)."),
 ("paired-calipers","떨어진 작업대 두 곳의 호환 검사","k", "a가 음수인 작업대와 그 외 작업대에서 하나씩 골라 쌍을 만듭니다. 작업대는 한 쌍에만 들어갑니다. 두 보정값 차이의 절댓값 이하를 허용 폭으로 잡아야 그 쌍을 승인합니다.",
  "K쌍을 만들 수 있는 최소 허용 폭을 출력하세요. 작업대 부족이면 -1입니다.","양 계열을 정렬합니다. 폭 d로 두 맨 앞의 간격을 검사해 호환이면 짝짓고, 실패하면 더 작은 값의 작업대를 버립니다. 이 판정의 단조성을 이분 탐색에 사용합니다. O(N log N+N log D)."),
 ("curator-hours","개방 구간 안에서 나누어 끝내는 검수","", "각 시편은 a,b의 절댓값 중 작은 것+1일에 열리고 큰 것+1일에 닫힙니다. 닫히는 날에도 처리할 수 있습니다. 보정값 절댓값만큼의 작업량이 있으며 날마다 여러 시편에 분배하고 중단했던 시편을 이어서 처리할 수 있습니다.",
  "모든 시편을 기한 안에 완료하는 데 필요한 하루 작업량 한도의 최솟값을 출력하세요.","한도 후보마다 날이 지나며 열린 시편을 넣고 마감이 가장 빠른 시편부터 해당 날의 한도를 사용합니다. 그 날 마감한 시편이 남으면 한도가 부족합니다. 가능한 첫 한도를 이분 탐색합니다."),
)

def bisect_answer(lo,hi,ok):
    while lo<hi:
        mid=(lo+hi)//2
        if ok(mid):
            hi=mid
        else:
            lo=mid+1
    return lo


def read(text,level,gauge):
    h,*pairs=matrix(text)
    params=dict(zip(LESSONS[level-1][2].split(),h[1:]))
    values=[gauge.score(a,b) for a,b in pairs]
    return pairs,values,[params.get(key,0) for key in ("k","l","h","t")]


def solve(text,level,gauge):
    paired,values,(k,l,h,t)=read(text,level,gauge)
    n=len(values)
    if level==1:
        return [i+1 for i in sorted(range(n),key=lambda i:(values[i],-paired[i][1],i))]
    if level==3:
        distance,_,at=min((abs(x-t),-sum(paired[i]),i+1) for i,x in enumerate(values))
        return at,distance
    if level in (7,14):
        a=sorted(x for x,(y,z) in zip(values,paired) if y<0)
        b=sorted(x for x,(y,z) in zip(values,paired) if y>=0)
        if level==7:
            return sum(bisect_right(b,t-x) for x in a)
        if min(len(a),len(b))<k:
            return -1
        def fits(d):
            i=j=count=0
            while i<len(a) and j<len(b):
                if abs(a[i]-b[j])<=d:
                    i+=1
                    j+=1
                    count+=1
                elif a[i]<b[j]:
                    i+=1
                else:
                    j+=1
            return count>=k
        return bisect_answer(0,max(values)-min(values),fits)
    if level==9:
        overhead=[abs(b) for _,b in paired]
        members=list(zip(map(abs,values),overhead))
        def fits(cap):
            opened=1
            weight=extra=0
            for x,z in members:
                if weight+x+max(extra,z)>cap:
                    opened+=1
                    weight=extra=0
                weight+=x
                extra=max(extra,z)
            return opened<=k
        return bisect_answer(max(x+z for x,z in members),sum(x for x,z in members)+max(overhead),fits)
    if level==10:
        periods=[abs(x)+1 for x in values]
        start=[abs(a) for a,b in paired]
        return bisect_answer(0,min(s+(k-1)*p for s,p in zip(start,periods)),
                             lambda day:sum((day-s)//p+1 for s,p in zip(start,periods) if day>=s)>=k)
    if level==12:
        levels=sorted(set(values))
        counts=[[0]*(len(levels)+1) for _ in range(2)]
        positions=[[0]*(len(levels)+1) for _ in range(2)]
        count_total=[0,0]
        position_total=[0,0]
        score=0
        for i,x in enumerate(values):
            group=paired[i][1]%2
            other=1-group
            at=bisect_right(levels,x+t)
            count=idx=0
            while at:
                count+=counts[other][at]
                idx+=positions[other][at]
                at-=at&-at
            score+=i*(count_total[other]-count)-(position_total[other]-idx)
            count_total[group]+=1
            position_total[group]+=i
            at=bisect_left(levels,x)+1
            while at<len(levels)+1:
                counts[group][at]+=1
                positions[group][at]+=i
                at+=at&-at
        return score
    if level==15:
        jobs=sorted((min(abs(a),abs(b))+1,max(abs(a),abs(b))+1,abs(x))
                    for (a,b),x in zip(paired,values) if x)
        def works(cap):
            heap=[]
            i=0
            for day in range(1,10):
                while i<len(jobs) and jobs[i][0]<=day:
                    _,ending,cost=jobs[i]
                    heappush(heap,(ending,cost))
                    i+=1
                budget=cap
                while budget and heap:
                    ending,cost=heappop(heap)
                    if cost>budget:
                        heappush(heap,(ending,cost-budget))
                        budget=0
                    else:
                        budget-=cost
                if heap and heap[0][0]<=day:
                    return False
            return not heap
        return bisect_answer(0,sum(map(abs,values)),works)
    order=sorted(values)
    if level==2:
        return [1+bisect_left(order,x-t) for x in values]
    if level==4:
        sizes=[1]
        for a,b in zip(order,order[1:]):
            if b-a>t:
                sizes.append(1)
            else:
                sizes[-1]+=1
        return len(sizes),min(sizes)
    if level==5:
        return min((order[i+k-1]-order[i],order[i]) for i in range(n-k+1))
    if level==6:
        first=bisect_left(order,l)
        after=bisect_right(order,h)
        if after-first<k:
            return "NONE"
        x=order[first+k-1]
        return x,bisect_right(order,x)-bisect_left(order,x)
    if level==8:
        return sum(bisect_right(order,min(t-x,x+k),i+1)-i-1 for i,x in enumerate(order))
    if level==11:
        even=sorted(x for x,pair in zip(values,paired) if pair[1]%2==0)
        odd=sorted(x for x,pair in zip(values,paired) if pair[1]%2==1)
        if len(even)*len(odd)<k:
            return "NONE"
        def fits(d):
            total=left=right=0
            for x in even:
                while left<len(odd) and odd[left]<x-d:
                    left+=1
                while right<len(odd) and odd[right]<=x+d:
                    right+=1
                total+=right-left
            return total>=k
        return bisect_answer(0,order[-1]-order[0],fits)
    p=list(accumulate(sorted(map(abs,values)),initial=0))
    amounts=sorted(map(abs,values))
    if p[-1]<t:
        return "NONE"
    def accepted(c):
        i=bisect_right(amounts,c)
        return p[i]+c*(n-i)
    result=bisect_answer(0,amounts[-1],lambda c:accepted(c)>=t)
    return result,accepted(result)


def oracle(text,level,gauge):
    paired,a,(k,l,h,t)=read(text,level,gauge)
    n=len(a)
    if n>65:
        return None
    if level==1:
        first=sorted(range(n),key=lambda i:paired[i][1],reverse=True)
        return [x+1 for x in sorted(first,key=a.__getitem__)]
    if level==2:
        return [1+sum(x<y-t for x in a) for y in a]
    if level==3:
        d=min(abs(x-t) for x in a)
        group=[(sum(paired[i]),-i) for i,x in enumerate(a) if abs(x-t)==d]
        return 1-max(group)[1],d
    if level==4:
        # Connect the original unordered records by pairwise eligible links.
        unused=set(range(n))
        sizes=[]
        while unused:
            active=[unused.pop()]
            for i in active:
                for j in list(unused):
                    if abs(a[i]-a[j])<=t:
                        unused.remove(j)
                        active.append(j)
            sizes.append(len(active))
        return len(sizes),min(sizes)
    if level==5:
        if n>17:
            return None
        return min((max(g)-min(g),min(g)) for g in combinations(a,k))
    if level==6:
        valid=sorted(x for x in a if l<=x<=h)
        return (valid[k-1],valid.count(valid[k-1])) if len(valid)>=k else "NONE"
    if level==7:
        return sum(a[i]+a[j]<=t for i in range(n) for j in range(n)
                   if paired[i][0]<0<=paired[j][0])
    if level==8:
        return sum(x+y<=t and abs(x-y)<=k for x,y in combinations(a,2))
    if level==9:
        dp=[0]+[10**10]*n
        for _ in range(k):
            nxt=dp[:]
            for first in range(n):
                weight=extra=0
                for at in range(first,n):
                    weight+=abs(a[at])
                    extra=max(extra,abs(paired[at][1]))
                    nxt[at+1]=min(nxt[at+1],max(dp[first],weight+extra))
            dp=nxt
        return dp[-1]
    if level==10:
        queue=[(abs(x),i) for i,(x,y) in enumerate(paired)]
        from heapq import heapify
        heapify(queue)
        for _ in range(k):
            day,i=heappop(queue)
            heappush(queue,(day+abs(a[i])+1,i))
        return day
    if level==11:
        valid=sorted(abs(a[i]-a[j]) for i,j in combinations(range(n),2)
                     if (paired[i][1]-paired[j][1])%2)
        return valid[k-1] if len(valid)>=k else "NONE"
    if level==12:
        return sum(j-i for i,x in enumerate(a) for j in range(i+1,n)
                   if x-a[j]>t and (paired[i][1]-paired[j][1])%2)
    if level==13:
        for upper in range(max(map(abs,a))+1):
            count=sum(min(upper,abs(x)) for x in a)
            if count>=t:
                return upper,count
        return "NONE"
    if level==14:
        u=[x for x,p in zip(a,paired) if p[0]<0]
        v=[x for x,p in zip(a,paired) if p[0]>=0]
        if min(len(u),len(v))<k:
            return -1
        def enough(d):
            used={}
            def attach(i,visited):
                for j,x in enumerate(v):
                    if abs(x-u[i])<=d and j not in visited:
                        visited.add(j)
                        if j not in used or attach(used[j],visited):
                            used[j]=i
                            return True
                return False
            return sum(attach(i,set()) for i in range(len(u)))>=k
        return next(d for d in sorted({abs(x-y) for x in u for y in v}) if enough(d))
    # A block of days must have enough capacity for every job confined to that block.
    answer=0
    for early in range(1,10):
        for late in range(early,10):
            work=sum(abs(x) for (a0,b0),x in zip(paired,a)
                     if min(abs(a0),abs(b0))+1>=early and max(abs(a0),abs(b0))+1<=late)
            days=late-early+1
            answer=max(answer,(work+days-1)//days)
    return answer


def make_cases(level):
    rng=Random(21_095+level)
    keys=LESSONS[level-1][2].split()
    def make(n,k,l,h,t,pattern=None):
        data=pattern if pattern is not None else [(rng.randint(-8,8),rng.randint(-8,8)) for _ in range(n)]
        args={"k":k,"l":l,"h":h,"t":t}
        return rows(data,n,*(args[x] for x in keys))
    tests=[
        make(7,3,-5,20,4),make(2,1,0,0,0,[(0,0),(0,0)]),
        make(7,2,-4,8,6),make(8,3,0,0,0,[(-1,1),(0,1),(1,0),(-1,-1)]*2),
        make(13,5,2,25,8),
        make(1700,750,-9,20,8,[(-7,5),(5,-3)]*850),
    ]
    if level==10:
        tests.append(make(5,60,0,0,0,[(2,7),(3,6),(7,7),(5,-1),(4,0)]))
    if level==11:
        tests.append(make(6,9,0,0,0,[(-4,3),(4,4),(-6,5),(-1,4),(5,1),(8,4)]))
    return tests


def build():
    tags=("sorting","sorting binary-search","sorting","sorting","sorting sliding-window",
          "sorting binary-search","sorting binary-search","sorting binary-search",
          "greedy parametric-search","parametric-search","sorting two-pointers parametric-search",
          "coordinate-compression fenwick-tree","prefix-sum sorting parametric-search",
          "sorting two-pointers parametric-search","greedy heap parametric-search")
    pack=BankPack("sort-search")
    for level,(slug,title,keys,rule,out,guide) in enumerate(LESSONS,1):
        common=make_cases(level)
        for gauge in GAUGES[:5 if level in EXTRAS else 4]:
            header=" ".join(("N",*keys.upper().split()))
            constraints=" 2≤N≤3,000, −8≤a,b≤8입니다. 번호는 입력 순서대로 1부터입니다."
            if "k" in keys.split():
                constraints+=(
                    " 1≤K≤10⁸입니다." if level==10 else " 1≤K≤N(N−1)/2입니다." if level==11 else
                    " 0≤K≤100입니다." if level==8 else " 1≤K≤N입니다.")
            if "t" in keys.split():
                constraints+=" 0≤T≤10⁹입니다." if level in (2,4,12,13) else " −10⁹≤T≤10⁹입니다."
            if "l" in keys.split():
                constraints+=" −10⁹≤L≤H≤10⁹입니다."
            pack.add(level,f"bank-sort-{slug}-{gauge.code}",f"{title} · {gauge.title}",tags[level-1],
                     f"{gauge.title}을 사용해 {title} 해결하기",
                     f"입력에 적힌 시편마다 두 가지 정수 눈금이 있습니다. {gauge.description} {rule}",
                     f"첫 줄에 {header}, 다음 N줄에 두 눈금 a,b가 주어집니다."+constraints,
                     out,"먼저 각 시편의 보정값을 계산하세요.",guide,
                     lambda text,level=level,gauge=gauge:solve(text,level,gauge),
                     common[0],None,common[1:],
                     oracle=lambda text,level=level,gauge=gauge:oracle(text,level,gauge))
    return pack.problems
