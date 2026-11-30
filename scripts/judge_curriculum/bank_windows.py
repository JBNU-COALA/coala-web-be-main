"""Two-channel ledgers with independent scoring rules and window constraints."""

from bisect import bisect_left, bisect_right
from collections import Counter, deque
from dataclasses import dataclass
from itertools import accumulate
from random import Random

from .authoring import BankPack, matrix, rows


@dataclass(frozen=True)
class Channel:
    key: str
    title: str
    rule: str
    score: object


CHANNELS = (
    Channel("net", "상쇄 기록", "그날의 순량은 a에서 b를 뺀 값입니다.", lambda a,b,pa,pb:a-b),
    Channel("work", "교차 시편", "두 계기의 값 a,b를 곱한 값이 그날의 순량입니다.", lambda a,b,pa,pb:a*b),
    Channel("louder", "우세 방향", "절댓값이 더 큰 계기의 값을 순량으로 씁니다. 같으면 먼저 기록한 a를 씁니다.",
            lambda a,b,pa,pb:a if abs(a)>=abs(b) else b),
    Channel("drift", "교정 잔차", "그날의 순량은 오늘의 차이 a−b에서 직전 날의 차이를 뺀 값입니다. 첫날의 직전 차이는 0입니다.",
            lambda a,b,pa,pb:(a-b)-(pa-pb)),
    Channel("switch", "반대 신호", "두 값의 부호가 정반대이면 순량은 a+b입니다. 하나라도 0이거나 부호가 같으면 0입니다.",
            lambda a,b,pa,pb:a+b if a*b<0 else 0),
)
EXTRAS = {1,3,5,6,7,9,11,13,14,15}

# One problem family per level. Eligible intervals change across the families
# independently of the measurement rule and title.
LESSONS = (
    ("opening-runs", "관측 수첩의 처음 몇 날", "k l",
     "처음 날에서 시작해 K일 이상 이어지는 모든 기록을 살핍니다. 순량 합이 L 이상인 기록 수를 구하세요.",
     "조건에 맞는 기록 수", "처음 1일부터 끝날만 움직이며 합을 이어서 계산합니다. O(N)."),
    ("mean-cut", "저수지의 두 구간 경계", "l",
     "연속 기록을 두 비어 있지 않은 부분으로 나눕니다. 앞부분 합에서 뒷부분 합을 뺀 값이 L에 가장 가까운 경계를 찾습니다. 동률이면 앞부분이 짧은 쪽입니다.",
     "앞부분의 길이와 L과의 절대 차이", "전체 합과 앞부분 합을 이용해 차를 2×앞부분 합−전체 합으로 계산합니다. O(N)."),
    ("fixed-stack", "검사일 사이의 정해진 관측 폭", "k l h",
     "연속한 정확히 K일의 합이 L 이상 H 이하인 구간을 셉니다. 두 구간이 겹쳐도 각각 셉니다.",
     "조건에 맞는 구간 수", "인접한 길이 K 구간은 빠지는 날과 들어오는 날이 각각 하나입니다. O(N)."),
    ("ring-crates", "순환 운송로의 재검 시작점", "k",
     "하루씩 기록하되 마지막 날 다음에는 다시 첫날 기록을 씁니다. 서로 다른 출발일에서 연속 K일을 확인해 합이 가장 작은 출발일을 찾습니다. 동률이면 처음 번호가 작은 날입니다.",
     "최소 합과 1부터 센 출발일", "원래 길이가 넘는 인덱스를 원형으로 해석하며 길이 K의 고정 창을 갱신합니다. O(N)."),
    ("overlap-score", "겹쳐 방송된 녹음의 중복 정산", "k",
     "방송은 모든 시작 위치에서 정확히 K일 동안 이어집니다. 방송마다 순량 합에 출발일 번호를 곱해 점수를 얻습니다. 전체 방송의 점수를 더합니다.",
     "전체 점수 합", "각 고정 길이 구간합을 구해 1부터 센 시작 인덱스를 곱합니다. O(N)."),
    ("labor-limit", "수리 기사들의 한도 안 일정", "h",
     "하루 비용은 순량의 절댓값입니다. 비용 합이 H 이하인 비어 있지 않은 연속 일정 수를 구하세요.",
     "일정 수", "비용이 음수가 아니므로 오른쪽을 늘릴 때 한도를 넘는 만큼 왼쪽만 줄입니다. 유효한 가장 왼쪽이 l이면 현재 오른쪽 r까지 r−l+1개입니다. O(N)."),
    ("two-meters", "두 계량기를 함께 지키는 처리 구간", "l h",
     "하루의 처리 비용은 순량의 절댓값이고 별도 마모량은 b의 절댓값입니다. 두 총량이 각각 L, H 이하여야 합니다. 가능한 가장 긴 비어 있지 않은 일정의 길이를 구합니다.",
     "가장 긴 길이, 없으면 0", "각 창에서 두 종류의 합을 함께 관리합니다. 어느 하나라도 한도를 넘으면 왼쪽을 움직입니다. O(N)."),
    ("resupply-run", "보급차의 최단 회수 보고", "k l",
     "하루 회수량은 순량의 절댓값입니다. K일 이상 이어지고 회수 합이 L 이상인 일정 중 가장 짧은 것을 찾습니다. 동률이면 먼저 시작한 일정입니다.",
     "길이와 1부터 센 시작일, 없으면 0 0", "길이와 합이 모두 하한을 만족하면 왼쪽을 움직여 짧은 후보를 확인합니다. 회수량이 음수가 아니므로 각 끝점은 한 번씩만 움직입니다. O(N)."),
    ("badge-cost", "색인 표찰을 달아 모은 기록", "k h",
     "순량이 양수인 날에만 표찰을 붙입니다. 비어 있지 않은 연속 일정에서 정확히 K개의 표찰을 모으며, 순량 절댓값의 합은 H를 넘지 않아야 합니다.",
     "유효 일정 수", "표찰 수 최대 K인 일정과 최대 K−1인 일정을 각각 예산 조건과 함께 투 포인터로 셉니다. 두 수를 뺍니다. O(N)."),
    ("two-patrols", "사이를 비워 두는 두 점검 일정", "k l",
     "각각 정확히 K일의 일정 두 개를 선택합니다. 두 일정 사이에 검사하지 않는 날이 L일 이상 있어야 합니다. 두 일정의 순량 합의 합을 최대화합니다.",
     "최대 합, 두 일정을 만들 수 없으면 NONE", "오른쪽 일정마다 앞에서 이미 끝난 K일 일정 중 조건을 만족하는 최댓값을 갱신해 조합합니다. 두 구간합은 누적합으로 구합니다. O(N)."),
    ("signed-log", "교환 장부의 남아야 할 차액", "k l",
     "K일 이상 이어지고 순량 합이 정확히 L인 비어 있지 않은 연속 기록을 모두 셉니다.",
     "조건에 맞는 기록 수", "현재가 r일 직후라면 r−K까지의 누적합만 빈도표에 넣습니다. 현재 누적합에서 L을 뺀 값이 나온 횟수를 더합니다. 평균 O(N)."),
    ("shifts-in-band", "조립대의 보정 가능한 길이 띠", "k l h",
     "K일 이상 이어지는 연속 작업의 순량 합이 L과 H 사이에 있는 경우를 셉니다.",
     "조건에 맞는 작업 수", "누적합을 좌표 압축합니다. 각 끝점에서 최소 K일을 충족하는 시작 누적합만 펜윅 트리에 삽입합니다. 합이 [현재−H, 현재−L]인 개수를 범위 질의합니다. O(N log N)."),
    ("week-ticks", "여러 주기를 채우는 정산 창", "k l",
     "정산 일정은 K일의 양의 배수 길이여야 합니다. 순량 합이 정확히 L인 일정을 모두 셉니다.",
     "정산 일정 수", "두 누적합 인덱스가 같은 나머지일 때 두 인덱스의 차가 K의 배수입니다. (인덱스 나머지, 누적합)을 묶어 빈도표에 저장합니다. 평균 O(N)."),
    ("inspection-floor", "최초 검사 기간을 지키는 회수", "k l",
     "정상 검사로 인정받으려면 K일 이상 연속으로 검사하고 순량 합이 L 이상이어야 합니다. 가장 짧은 검사 계획을 고릅니다. 길이가 같으면 시작이 빠른 계획입니다.",
     "최소 길이와 시작일, 없으면 0 0", "끝점 r마다 r−K 위치만 새 시작 후보로 덱에 넣습니다. 누적합의 단조 덱에서 더 최근이며 더 작은 누적합이 기존 후보를 지배합니다. 조건을 처음 달성한 후보를 앞에서 제거하며 길이를 평가합니다. O(N)."),
    ("dual-ledger-cap", "두 장부를 동시에 맞추는 승인", "l h",
     "순량 합이 정확히 L이고 보조 계기 b의 절댓값 합이 H 이하인 비어 있지 않은 연속 기록을 셉니다. 순량은 음수로 돌아갈 수 있습니다.",
     "승인 가능한 기록 수", "보조 계기 합으로만 투 포인터를 움직입니다. 그 창 안의 가능한 시작 누적합들을 해시 맵에 두고 현재 누적합에서 L을 뺀 값의 빈도를 더합니다. 평균 O(N)."),
)


def read(text, level, channel):
    h,a,b=matrix(text)
    options=dict(zip(LESSONS[level-1][2].split(),h[1:]))
    p=[(0,0),*zip(a,b)]
    values=[channel.score(x,y,px,py) for (px,py),(x,y) in zip(p,p[1:])]
    return values,b,options


def prefix(a):
    return list(accumulate(a,initial=0))


def solve(text,level,channel):
    a,b,q=read(text,level,channel)
    n=len(a)
    k,l,h=[q.get(x,0) for x in ("k","l","h")]
    p=prefix(a)
    if level==1:
        return sum(x>=l for x in p[k:])
    if level==2:
        gap,at=min((abs(2*p[i]-p[-1]-l),i) for i in range(1,n))
        return at,gap
    if level==3:
        return sum(l<=p[i+k]-p[i]<=h for i in range(n-k+1))
    if level==4:
        p=prefix(a+a[:k-1])
        return min((p[i+k]-p[i],i+1) for i in range(n))
    if level==5:
        return sum((i+1)*(p[i+k]-p[i]) for i in range(n-k+1))
    if level in (6,7,9):
        def scan(max_flags):
            if max_flags<0:
                return 0
            left=cost=wear=flags=count=widest=0
            for i,x in enumerate(a):
                cost+=abs(x)
                wear+=abs(b[i])
                flags+=x>0
                limit=l if level==7 else h
                while cost>limit or (level==7 and wear>h) or flags>max_flags:
                    cost-=abs(a[left])
                    wear-=abs(b[left])
                    flags-=a[left]>0
                    left+=1
                length=i-left+1
                widest=max(widest,length)
                count+=length
            return widest if level==7 else count
        return scan(k)-scan(k-1) if level==9 else scan(n)
    if level==8:
        left=0
        value=0
        best=(n+1,0)
        for right,x in enumerate(a):
            value+=abs(x)
            while right-left+1>=k and value>=l:
                best=min(best,(right-left+1,left+1))
                value-=abs(a[left])
                left+=1
        return best if best[0]<=n else (0,0)
    if level==10:
        best=None
        first=None
        for i in range(k+l,n-k+1):
            j=i-k-l
            score=p[j+k]-p[j]
            first=score if first is None else max(first,score)
            candidate=first+p[i+k]-p[i]
            best=candidate if best is None else max(best,candidate)
        return best if best is not None else "NONE"
    if level==11:
        seen=Counter()
        total=0
        for r in range(k,n+1):
            seen[p[r-k]]+=1
            total+=seen[p[r]-l]
        return total
    if level==12:
        values=sorted(set(p))
        count=[0]*(len(values)+1)
        def upto(i):
            total=0
            while i:
                total+=count[i]
                i-=i&-i
            return total
        total=0
        for r in range(k,n+1):
            i=bisect_left(values,p[r-k])+1
            while i<len(count):
                count[i]+=1
                i+=i&-i
            total+=upto(bisect_right(values,p[r]-l))-upto(bisect_left(values,p[r]-h))
        return total
    if level==13:
        seen=Counter()
        total=0
        for i,x in enumerate(p):
            total+=seen[i%k,x-l]
            seen[i%k,x]+=1
        return total
    if level==14:
        candidates=deque()
        best=(n+1,0)
        for r in range(k,n+1):
            j=r-k
            while candidates and p[candidates[-1]]>=p[j]:
                candidates.pop()
            candidates.append(j)
            while candidates and p[r]-p[candidates[0]]>=l:
                i=candidates.popleft()
                best=min(best,(r-i,i+1))
        return best if best[0]<=n else (0,0)
    left=wear=total=0
    seen=Counter()
    for r,x in enumerate(b):
        wear+=abs(x)
        seen[p[r]]+=1
        while wear>h:
            seen[p[left]]-=1
            wear-=abs(b[left])
            left+=1
        total+=seen[p[r+1]-l]
    return total


def oracle(text,level,channel):
    a,b,q=read(text,level,channel)
    n=len(a)
    if n>38:
        return None
    k,l,h=[q.get(x,0) for x in ("k","l","h")]
    if level==1:
        return sum(sum(a[:i])>=l for i in range(k,n+1))
    if level==2:
        d,i=min((abs(sum(a[:i])-sum(a[i:])-l),i) for i in range(1,n))
        return i,d
    if level==4:
        return min((sum(a[(i+j)%n] for j in range(k)),i+1) for i in range(n))
    if level==10:
        values=[sum(a[i:i+k])+sum(a[j:j+k]) for i in range(n-k+1)
                for j in range(i+k+l,n-k+1)]
        return max(values,default="NONE")
    record=[]
    for i in range(n):
        for j in range(i+1,n+1):
            part=a[i:j]
            signed=sum(part)
            abs_total=sum(map(abs,part))
            aux=sum(map(abs,b[i:j]))
            length=j-i
            eligible=(
                l<=signed<=h and length==k if level==3 else
                length==k if level==5 else
                abs_total<=h if level==6 else
                abs_total<=l and aux<=h if level==7 else
                length>=k and abs_total>=l if level==8 else
                sum(x>0 for x in part)==k and abs_total<=h if level==9 else
                length>=k and signed==l if level==11 else
                length>=k and l<=signed<=h if level==12 else
                length%k==0 and signed==l if level==13 else
                length>=k and signed>=l if level==14 else
                aux<=h and signed==l
            )
            if eligible:
                record.append((length,i+1,signed))
    if level==5:
        return sum(i*value for _,i,value in record)
    if level==7:
        return max((length for length,_,_ in record),default=0)
    if level in (8,14):
        return min(((length,i) for length,i,_ in record),default=(0,0))
    return len(record)


def fixtures(level):
    rng=Random(811_077+level)
    keys=LESSONS[level-1][2].split()
    def make(n,k,l,h,a=None,b=None):
        x=a if a is not None else rng.choices(range(-9,10),k=n)
        y=b if b is not None else rng.choices(range(-9,10),k=n)
        params={"k":k,"l":l,"h":h}
        return rows([x,y],n,*(params[x] for x in keys))
    tests = [
        make(9,2,3,18),make(2,1,0,0,[0,0],[0,0]),
        make(7,3,4,7),make(11,3,0,13),make(21,6,1,20),
        make(1650,139,3,30,[1,-3,2]*550,[2,0,-4]*550),
    ]
    if level==8:
        tests.extend((make(7,2,38,30,[3,-6,2,9,6,4,2],[2,2,4,1,-6,9,9]),
                      make(6,3,86,30,[3,-6,2,9,6,4],[2,2,4,1,-6,9]),
                      make(4,2,13,30,[6,8,3,3],[6,8,3,3])))
    if level==9:
        tests.append(make(2,1,0,2,[4,0],[-2,0]))
    return tests


def build():
    pack=BankPack("prefix-window")
    for level,(slug,title,keys,rule,output,guide) in enumerate(LESSONS,1):
        common=fixtures(level)
        for channel in CHANNELS[:5 if level in EXTRAS else 4]:
            keys_upper=" ".join(keys.upper().split())
            basic="첫 줄에 N "+keys_upper+", 다음 두 줄에 각각 a와 b의 기록 N개가 차례로 주어집니다. 2≤N≤4,000, −9≤a,b≤9입니다."
            if "k" in keys.split():
                basic+=" 1≤K≤N입니다."
            if "l" in keys.split():
                basic+=" 0≤L≤10⁶입니다." if level in (7,8,10) else " −10⁶≤L≤10⁶입니다."
            if "h" in keys.split():
                basic+=" L≤H≤10⁶입니다." if level in (3,12) else " 0≤H≤10⁶입니다."
            tags=("prefix-sum" if level<=5 or level==10 else
                  "two-pointers sliding-window" if level<=9 else "prefix-sum fenwick-tree" if level==12 else
                  "prefix-sum monotonic-deque" if level==14 else "prefix-sum hash-map")
            pack.add(level,f"bank-window-{slug}-{channel.key}",f"{title} · {channel.title}",tags,
                     f"{title}에서 {channel.title}을 구간 합과 결합",
                     f"두 계기의 하루 기록을 날짜순으로 읽습니다. {channel.rule} {rule}",basic,
                     f"출력할 항목은 {output}입니다.","먼저 하루 기록을 순량으로 바꾼 뒤 구간의 조건을 확인하세요.",guide,
                     lambda text,level=level,channel=channel:solve(text,level,channel),
                     common[0],None,common[1:],
                     oracle=lambda text,level=level,channel=channel:oracle(text,level,channel))
    return pack.problems
