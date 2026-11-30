from collections import Counter, deque
from itertools import accumulate

from .authoring import Pack, array, ints, matrix

pack = Pack("prefix-window")


def gallery(s):
    n,q,*data=ints(s)
    counts=[0,*accumulate(x%2==0 for x in data[:n])]
    a=data[n:]
    return [counts[r]-counts[l-1] for l,r in zip(a[::2],a[1::2])]


pack.add("gallery-even-hours", "화랑 조명의 짝수 기록", "prefix-sum array", "조건을 0과 1로 바꿔 집계",
    "화랑은 각 시간대에 조명이 짝수 밝기로 설정되었는지 조사합니다. 여러 시간대 구간을 각각 질의합니다.",
    "첫 줄에 기록 수 N과 질의 수 Q, 둘째 줄에 밝기 N개, 다음 Q줄에 1≤L≤R≤N이 주어집니다. 1≤N≤5,000, 1≤Q≤2,000, |밝기|≤10⁹입니다.",
    "질의마다 밝기가 짝수인 시간대 수를 출력하세요.", "짝수인 위치에만 1을 쓰세요.",
    "짝수 여부의 누적합을 만들고 각 질의에서 양 끝 누적합의 차를 구합니다. O(N+Q).", gallery,
    "6 3\n1 2 -4 5 0 7\n1 6\n2 3\n4 4","3 2 0",
    ["1 1\n0\n1 1","3 2\n-3 -1 1\n1 3\n2 2","4 2\n2 4 6 8\n1 1\n2 4"])


def fuse(s):
    n,q,*data=ints(s)
    p=[0,*accumulate(data[:n])]
    return [p[-1]-(p[r]-p[l-1]) for l,r in zip(data[n::2],data[n+1::2])]


pack.add("removed-rehearsal-block", "예행연습에서 도려낸 구간", "prefix-sum array", "전체에서 제외 구간을 빠르게 빼기",
    "편집본마다 연속한 장면 구간을 통째로 제외합니다. 유지한 장면의 점수 합이 필요합니다. 편집본들은 서로 독립입니다.",
    "첫 줄에 N과 Q, 둘째 줄에 부호 있는 점수 N개, 다음 Q줄에 제외할 양 끝 L,R이 주어집니다. 1≤N≤5,000, 1≤Q≤2,000, 1≤L≤R≤N, |점수|≤10⁹입니다.",
    "각 편집본의 점수 합을 출력하세요.", "유지한 부분이 두 덩어리일 수 있습니다.",
    "원본 전체에서 제외한 합만 뺍니다. 누적합으로 제외 구간은 O(1)에 구하므로 O(N+Q).", fuse,
    "5 3\n9 -2 4 7 -5\n2 4\n1 5\n4 5","4 0 11",
    ["1 1\n3000\n1 1","3 2\n-7 -4 -1\n1 1\n2 2","4 2\n1000000000 1000000000 1000000000 1000000000\n1 1\n4 4"])


def kiln(s):
    (_,k,t),a=matrix(s)
    p=[0,*accumulate(a)]
    return sum(p[i+k]-p[i]>=t for i in range(len(a)-k+1))


pack.add("kiln-stable-spans", "가마의 연속 관찰 합격표", "sliding-window prefix-sum", "고정 길이 모든 구간을 검사",
    "가마에서 연속 K회의 표본을 한 묶음으로 봅니다. 그 점수 합이 T 이상이면 합격입니다. 시작 시점이 다른 묶음은 서로 겹쳐도 따로 검사합니다.",
    "첫 줄에 N,K,T, 둘째 줄에 점수 N개가 주어집니다. 1≤K≤N≤8,000, |T|≤10¹³, |점수|≤10⁹입니다.",
    "합격 묶음 수를 출력하세요.", "창이 한 칸 움직이면 하나를 빼고 하나를 더합니다.",
    "누적합 차이나 고정 창의 순차 갱신으로 각 묶음 합을 구합니다. 모든 가능한 시작점에 O(1)씩 사용합니다. O(N).", kiln,
    "6 3 8\n2 1 5 -2 4 7","2",
    ["1 1 1\n0","4 1 0\n-3 0 1 -1","5 5 -1\n1 -1 1 -1 1",array([1,-1]*3000,6000,3000,0)])


def lanes(s):
    (_, k),a,b=matrix(s)
    wins=0
    best=0
    track=0
    for i, (x,y) in enumerate(zip(a,b)):
        track+=x-y
        if i>=k:
            track-=a[i-k]-b[i-k]
        if i>=k-1:
            wins+=track>0
            best=max(best,abs(track))
    return wins,best


pack.add("rowing-lane-pair", "두 조정 레인의 구간 대결", "sliding-window array", "두 배열의 차이를 하나의 창으로",
    "같은 횟수만큼 페달을 밟은 두 레인의 점수열이 있습니다. 각 K회 구간에서 두 레인의 합을 비교합니다. A가 더 높은 구간 수와 두 합의 최대 점수 차를 구하세요.",
    "첫 줄에 N,K, 다음 두 줄에 각 레인 점수 N개가 주어집니다. 1≤K≤N≤5,000, 0≤점수≤10⁹입니다.",
    "A가 이긴 구간 수와 가장 큰 절대 차이를 출력하세요.", "회차별 A−B만 관리해도 구간 승패를 알 수 있습니다.",
    "차이에 대해 길이 K의 고정 창을 움직이며 양수 및 절댓값 최댓값을 집계합니다. O(N).", lanes,
    "5 2\n7 0 1 5 0\n3 4 2 2 8","1 5",
    ["1 1\n3\n3","3 3\n0 0 0\n2 3 4","4 2\n1 5 9 9\n7 8 0 0"])


def maps(s):
    (h,w,q),*data=matrix(s)
    p=[[0]*(w+1) for _ in range(h+1)]
    for i in range(1,h+1):
        for j in range(1,w+1):
            p[i][j]=data[i-1][j-1]+p[i-1][j]+p[i][j-1]-p[i-1][j-1]
    return [p[c][d]-p[a-1][d]-p[c][b-1]+p[a-1][b-1] for a,b,c,d in data[h:]]


pack.add("seedbed-rectangle", "종자판의 표본 직사각형", "prefix-sum matrix", "직사각형에서 겹친 부분 복원",
    "모판의 각 칸에 발아 수를 적었습니다. 여러 모서리 쌍으로 정해지는 직사각형 표본 영역에서 발아 수의 합을 찾습니다.",
    "첫 줄에 H,W,Q, 다음 H줄에 W개의 발아 수, 이후 Q줄에 위쪽 행, 왼쪽 열, 아래쪽 행, 오른쪽 열을 1부터 세어 줍니다. 1≤H,W≤70, 1≤Q≤1,000, 0≤발아 수≤10⁶입니다.",
    "질의마다 양 끝을 포함하는 합을 출력하세요.", "왼쪽·위쪽을 빼면 왼쪽 위 모서리가 두 번 빠집니다.",
    "2차원 누적합을 만들고 큰 원점 직사각형에서 바깥의 두 띠를 뺀 뒤 겹쳐 뺀 작은 직사각형을 더합니다. O(HW+Q).", maps,
    "3 3 3\n1 3 4\n0 2 0\n5 6 1\n1 1 2 2\n2 2 3 3\n3 1 3 3","6 9 12",
    ["1 1 1\n9\n1 1 1 1","2 2 2\n0 1\n1 0\n1 1 2 2\n2 2 2 2","1 4 2\n9 2 0 2\n1 2 1 4\n1 4 1 4"])


def balanced(s):
    n,limit,*a=ints(s)
    best=l=cur=0
    for r,x in enumerate(a):
        cur+=x
        while cur>limit:
            cur-=a[l]
            l+=1
        best+=r-l+1
    return best


pack.add("festival-samples", "축제 시식대의 가능한 방문 묶음", "sliding-window two-pointers", "한 오른쪽 끝에서 가능한 모든 시작 위치 개수",
    "시식대가 한 줄로 이어집니다. 연속해서 한 곳 이상 방문할 때 비용 합이 예산 이하면 방문 묶음으로 기록합니다. 양 끝이 다르면 다른 묶음입니다.",
    "첫 줄에 N과 예산 B, 둘째 줄에 비용 N개가 주어집니다. 1≤N≤10,000, 0≤B≤10¹³, 0≤비용≤10⁹입니다.",
    "가능한 묶음 수를 출력하세요.", "유효한 가장 왼쪽 시작점부터 오른쪽 끝까지 모든 시작점이 가능합니다.",
    "합이 예산을 넘을 동안 왼쪽 끝을 줄입니다. 오른쪽 r에 대해 최소 유효 왼쪽 l로부터 r−l+1개를 더합니다. 비용이 음수가 아니므로 왼쪽은 다시 돌아가지 않습니다. O(N).", balanced,
    "5 3\n2 1 4 0 3","6",
    ["1 0\n9","3 0\n0 0 0","4 2\n1 1 1 1",array([0]*9500,9500,0)])


def vouchers(s):
    a=s.split()[1]
    first={}
    mask=0
    first[0]=-1
    ans=0
    for i,x in enumerate(a):
        mask^=1<<(ord(x)-65)
        ans=max(ans,i-first.setdefault(mask,i))
    return ans


pack.add("paired-strobe-colors", "짝수 번 깜박인 무대 조명", "prefix-sum hash-map bitmask", "같은 누적 짝홀 상태 사이 구간",
    "조명 기록은 네 색으로 이어집니다. 구간 안에서 각 색이 나타난 횟수가 모두 짝수일 때 검증을 통과합니다. 0회 나타난 색도 짝수입니다.",
    "첫 줄에 N, 둘째 줄에 A,B,C,D로 된 길이 N의 문자열이 주어집니다. 1≤N≤25,000입니다.",
    "통과한 연속 구간의 최대 길이를 출력하세요. 없다면 0입니다.", "각 색에 필요한 것은 정확한 개수가 아니라 짝수 여부입니다.",
    "접두어마다 4개 색의 짝홀을 비트로 관리합니다. 같은 마스크 두 위치 사이에는 각 색이 짝수 번 나타납니다. 최초 위치를 보관하면 가장 긴 구간을 얻습니다. O(N).", vouchers,
    "7\nABACBCC","6",
    ["1\nD","4\nABCD","6\nDDDDAA","24000\n"+"ABCD"*6000])


def cart(s):
    (_, target),a=matrix(s)
    p=[0,*accumulate(a)]
    earliest={}
    out=None
    for i,v in enumerate(p):
        if v-target in earliest:
            candidate=(i-earliest[v-target], -earliest[v-target]-1)
            out=max(out,candidate) if out else candidate
        earliest.setdefault(v,i)
    return (out[0],-out[1]) if out else (0,0)


pack.add("cart-energy-balance", "운반 카트의 목표 에너지 구간", "prefix-sum hash-map", "음수가 있는 정확한 합의 최장 구간",
    "내리막 충전과 오르막 소비를 모두 부호 있는 변화량으로 기록합니다. 합이 정확히 E인 연속한 비어 있지 않은 구간에서 가장 긴 것을 찾습니다. 길이가 같으면 시작 번호가 작은 구간을 고릅니다.",
    "첫 줄에 N,E, 둘째 줄에 변화량 N개가 주어집니다. 1≤N≤10,000, |E|≤10¹³, |변화량|≤10⁹입니다.",
    "길이와 1부터 센 시작 번호를 출력하세요. 없다면 0 0입니다.", "현재 누적합에서 E를 뺀 값이 나왔던 최초 위치를 찾으세요.",
    "현재 위치보다 앞선 누적합만 조회한 뒤, 현재 누적합의 첫 인덱스를 기록합니다. 음수가 있어도 두 누적합의 차는 항상 구간합입니다. 평균 O(N).", cart,
    "7 3\n2 4 -3 -1 1 6 -3","5 1",
    ["1 0\n10","3 0\n0 0 0","6 4\n1 3 9 1 3 4",array([2,-1]*4000,8000,4000)])


def min_time(s):
    (_,k), a=matrix(s)
    p=[0,*accumulate(a)]
    queues=[deque(),deque()]
    best=(len(a)+1,0)
    for i,v in enumerate(p):
        q=queues[i%2]
        while q and v-p[q[0]]>=k:
            start=q.popleft()
            best=min(best,(i-start,start+1))
        while q and p[q[-1]]>=v:
            q.pop()
        q.append(i)
    return best if best[0]<=len(a) else (0,0)


def time_oracle(s):
    (_,k),a=matrix(s)
    if len(a)>60:
        return None
    length,start=min(((j-i,i+1) for i in range(len(a)) for j in range(i+2,len(a)+1,2)
                      if sum(a[i:j])>=k),default=(0,0))
    return f"{length} {start}"


pack.add("grain-recovery", "곡물 회수량의 최단 계획", "prefix-sum monotonic-deque", "음수 포함 구간에서 단조 후보 유지",
    "회수 작업마다 곡물량이 늘거나 줄어듭니다. 회수기는 두 작업을 한 교대에 맡기므로 선택할 연속 작업 수가 짝수여야 합니다. 합이 목표 K 이상이면서 가장 짧은 계획을 고르고, 동률이면 더 먼저 시작합니다.",
    "첫 줄에 N,K, 둘째 줄에 회수량 N개가 주어집니다. 1≤N≤10,000, 1≤K≤10¹³, |회수량|≤10⁹입니다.",
    "최소 양의 길이와 1부터 센 시작 번호를 출력하세요. 없다면 0 0입니다.",
    "구간 길이가 짝수라면 빼는 두 누적합 인덱스의 홀짝이 같습니다.",
    "누적합 인덱스의 홀짝마다 증가하는 덱을 둡니다. 현재와 같은 홀짝인 앞 후보가 K 차이를 충족하면 길이를 기록하고 제거합니다. 뒤에서 현재보다 크거나 같은 값의 후보도 제거합니다. O(N).", min_time,
    "6 6\n2 -2 4 -1 4 1","4 3",
    ["1 4\n3","1 4\n4","5 5\n4 -5 4 3 -7",array([2,-1]*4500,9000,4000)],oracle=time_oracle)


def two_bands(s):
    (h,w,k),*a=matrix(s)
    count=0
    for top in range(h):
        totals=[0]*w
        for bottom in range(top,h):
            prefix=0
            seen=Counter({0:1})
            for j,y in enumerate(a[bottom]):
                totals[j]+=y
                prefix+=totals[j]
                count+=seen[prefix-k]
                seen[prefix]+=1
    return count


pack.add("mosaic-zero-budget", "벽화 안료가 맞아떨어지는 틀", "prefix-sum hash-map matrix", "행의 양 끝을 고정해 2차원을 1차원으로 변환",
    "격자 벽화에서 각 칸의 안료 변경량을 기록했습니다. 직사각형으로 잘라 골랐을 때 변경량 합이 정확히 K인 영역의 수를 구하세요.",
    "첫 줄에 H,W,K, 다음 H줄에 변경량이 주어집니다. 1≤H,W≤65, |K|≤10⁹, |변경량|≤10⁶입니다.",
    "비어 있지 않은 유효 직사각형 수를 출력하세요.", "위·아래 행을 정하면 각 열의 합만 남습니다.",
    "위쪽 행마다 아래쪽 행을 늘리며 열 합을 갱신합니다. 열 합 배열에서 누적합 차가 K인 부분합 수를 해시 맵으로 셉니다. 평균 O(H²W).", two_bands,
    "2 3 2\n1 1 2\n0 -1 2","3",
    ["1 1 0\n0","1 4 0\n1 -1 1 -1","2 2 0\n0 0\n0 0","65 65 0\n"+("0 "*64+"0\n")*65])


def bands(s):
    (_,lo,hi),a=matrix(s)
    order=list(accumulate(a,initial=0))
    def count(p):
        if len(p)<=1:
            return 0,p
        mid=len(p)//2
        a,left=count(p[:mid])
        b,right=count(p[mid:])
        i=j=0
        total=a+b
        for x in left:
            while i<len(right) and right[i]-x<lo:
                i+=1
            while j<len(right) and right[j]-x<=hi:
                j+=1
            total+=j-i
        return total,sorted(left+right)
    return count(order)[0]


def bands_oracle(s):
    (_,lo,hi),a=matrix(s)
    if len(a)>50:
        return None
    p=list(accumulate(a,initial=0))
    return sum(lo<=p[j]-p[i]<=hi for i in range(len(a)) for j in range(i+1,len(a)+1))


pack.add("elevator-vibration-band", "승강대 떨림의 허용 띠", "prefix-sum divide-conquer two-pointers", "누적합의 위치 순서와 값 순서를 분리",
    "승강대의 부호 있는 떨림값을 연속 구간마다 더합니다. 그 합이 하한 L과 상한 U 사이인 모든 비어 있지 않은 구간을 셉니다.",
    "첫 줄에 N,L,U, 둘째 줄에 떨림값 N개가 주어집니다. 1≤N≤12,000, −10¹³≤L≤U≤10¹³, |떨림값|≤10⁹입니다.",
    "유효 구간 수를 출력하세요.", "시간 순서로 나눈 두 절반 사이에서는 왼쪽 누적합이 반드시 먼저입니다.",
    "누적합 인덱스로 분할합니다. 절반 각각의 답을 구하고, 정렬된 왼쪽 값 x에 대해 오른쪽의 [x+L,x+U]를 투 포인터로 셉니다. 정렬된 목록을 합쳐 상위에 넘깁니다. 표준 병합으로 O(N log N).", bands,
    "4 -1 2\n2 -3 4 -1","6",
    ["1 1 4\n0","1 0 0\n0","4 0 0\n0 0 0 0",array([1,-1]*5000,10000,-1,1)],oracle=bands_oracle)


def nested(s):
    (_,categories,lower,upper),a,b=matrix(s)
    def count(cap,budget):
        if cap<0 or budget<0:
            return 0
        curves=0
        best=0
        groups=Counter()
        left=0
        for right,(zone,fee) in enumerate(zip(a,b)):
            groups[zone]+=1
            curves+=fee
            while curves>budget or len(groups)>cap:
                groups[a[left]]-=1
                if not groups[a[left]]:
                    del groups[a[left]]
                curves-=b[left]
                left+=1
            best+=right-left+1
        return best
    return (count(categories,upper)-count(categories-1,upper)
            -count(categories,lower-1)+count(categories-1,lower-1))


pack.add("reading-room-series", "열람 캠페인의 주제 수 조건", "sliding-window two-pointers hash-map", "두 개의 단조 집계를 빼 정확한 조건 계산",
    "전시 운영진은 연속 일정에 관람비를 지원합니다. 지정된 최소 관람비부터 최대 관람비까지 사용해야 하며, 정확히 K개의 서로 다른 주제를 만나야 합니다. 비어 있지 않은 지원 가능 일정을 모두 셉니다.",
    "첫 줄에 N,K,최소 관람비 L, 최대 관람비 B가 주어집니다. 둘째 줄에 주제 번호 N개, 셋째 줄에 각 비용이 주어집니다. 1≤K≤N≤7,000, 0≤L≤B≤10¹³, 1≤번호≤10⁹, 0≤비용≤10⁹입니다.",
    "유효 일정 수를 출력하세요.",
    "정확한 종류와 비용 범위 조건을 두 방향의 누적 차로 표현하세요.",
    "F(k,b)를 종류 최대 k개, 비용 최대 b인 일정 수로 정의합니다. 투 포인터로 F를 네 번 구해 종류 K 유지와 비용 [L,B] 유지 조건을 포함·배제로 결합합니다. 평균 O(N).", nested,
    "5 2 4 5\n1 1 2 2 3\n1 2 2 0 1","4",
    ["1 1 0 0\n1\n1","1 1 0 0\n1\n0","4 1 2 5\n1 2 1 2\n1 1 1 1","6000 2 1000 4000\n"+"1 2 "*3000+"\n"+"1 "*6000])
