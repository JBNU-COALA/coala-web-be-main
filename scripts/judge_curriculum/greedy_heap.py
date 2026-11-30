from heapq import heapify, heappop, heappush

from .authoring import Pack, ints, matrix

pack = Pack("greedy-heap")


def rations(s):
    _,money,*fees=ints(s)
    count=0
    for f in sorted(fees):
        if f>money:
            break
        money-=f
        count+=1
    return count,money


pack.add("seed-packet-budget", "초록 장터의 씨앗 봉지", "greedy sorting", "최대 구매 수에 최소 지출 동률 처리",
    "예산을 넘지 않게 씨앗 봉지를 삽니다. 최대한 많은 봉지를 사되 같은 수를 살 수 있다면 돈을 가장 많이 남깁니다.",
    "첫 줄에 N과 예산 B, 둘째 줄에 봉지 가격 N개가 주어집니다. 1≤N≤4,000, 0≤B≤10¹³, 0≤가격≤10⁹입니다.",
    "구매 수와 남은 돈을 출력하세요.", "각 개수에서 최소 지출은 싼 가격의 앞부분입니다.",
    "오름차순으로 가격을 정렬하고 예산이 되는 동안 삽니다. 다른 구매 목록의 비싼 항목을 싼 항목으로 바꿔도 물량은 그대로입니다. O(N log N).", rations,
    "5 10\n5 2 8 1 3", "3 4", ["1 0\n1","4 0\n0 1 0 0","4 4\n8 4 2 1"])


def breaks(s):
    (_,k),a,links=matrix(s)
    gaps=[(y-x,may_remove) for x,y,may_remove in zip(a,a[1:],links)]
    removable=sorted((gap for gap,allowed in gaps if allowed), reverse=True)
    return sum(gap for gap,_ in gaps)-sum(removable[:k-1]) if len(removable)>=k-1 else -1


pack.add("corridor-sound-check", "복도 마이크의 분리 녹음", "greedy sorting", "가장 큰 연결 비용부터 없애기",
    "일직선 위 녹음 지점을 K개의 비어 있지 않은 연속 묶음으로 나눕니다. 일부 인접 지점은 같은 채널에서 녹음해야 해서 그 사이를 끊을 수 없습니다. 한 묶음의 케이블 길이는 첫 지점에서 끝 지점까지의 거리입니다.",
    "첫 줄에 N,K, 둘째 줄에 비감소 좌표 N개, 셋째 줄에 각 간격을 끊을 수 있는지 0 또는 1로 나타낸 N−1개의 값이 주어집니다. 2≤N≤5,000, 1≤K≤N, |좌표|≤10⁹입니다.",
    "필요한 케이블 길이 합의 최솟값을 출력하세요. K묶음을 만들 수 없다면 -1입니다.", "묶음을 끊은 간격은 전체 길이에서 빠집니다.",
    "끊을 수 있는 간격 중 큰 것 K−1개를 고릅니다. 가용 간격이 부족하면 원하는 묶음 수를 만들 수 없습니다. O(N log N).", breaks,
    "5 3\n2 3 8 9 17\n1 0 1 1","6", ["2 1\n-3 -3\n0","4 3\n0 4 4 5\n1 0 0","4 4\n1 5 9 10\n1 1 1"])


def pump(s):
    p=[]
    out=[]
    for i,(op,val) in enumerate(matrix(s)[1:],1):
        if op==1:
            heappush(p,(-val,i))
        else:
            out.append(heappop(p)[1] if p and -p[0][0]>=val else -1)
    return out


pack.add("pressure-inspection", "우선 점검할 압력 보고서", "heap simulation", "점수가 같은 작업을 보존하며 최댓값 유지",
    "검토 요청마다 지금 검토할 최소 점수가 있습니다. 미처리 보고서 중 최고 점수가 그 기준 이상일 때 한 건만 검토합니다. 같은 점수면 먼저 접수된 건을 택합니다. 기준을 만족할 보고서가 없으면 그대로 둡니다.",
    "첫 줄에 명령 수 N, 이어 N줄에 1 P(점수 P 접수) 또는 2 P(최소 점수 P로 검토)가 주어집니다. 1≤N≤3,000, 0≤P≤10⁹이고 검토 요청은 하나 이상입니다.",
    "검토한 보고서의 접수 명령 번호를 요청 순서대로 출력하세요. 처리하지 못했다면 -1입니다. 명령 번호는 1부터입니다.",
    "가장 높은 점수가 기준을 넘지 못하면 어느 보고서도 뺄 수 없습니다.",
    "점수를 내림차순, 명령 번호를 오름차순으로 비교하는 힙을 사용합니다. 기준을 만족할 때만 맨 위를 제거합니다. O(N log N).", pump,
    "6\n2 0\n1 7\n1 7\n1 4\n2 8\n2 0", "-1 -1 2", ["1\n2 0","3\n1 0\n2 0\n2 0","4\n1 8\n2 0\n1 9\n2 0"])


def coils(s):
    (_,limit),*records=matrix(s)
    savings=sorted((hi-lo for lo,hi in records),reverse=True)
    power=sum(hi for lo,hi in records)
    count=0
    for saving in savings:
        if power<=limit:
            break
        power-=saving
        count+=1
    return count if power<=limit else -1


pack.add("observatory-eco-switch", "관측 기기의 절전 전환", "greedy sorting", "차이가 가장 큰 상태 전환부터 적용",
    "관측 기기마다 일반 전력과 절전 전력이 있습니다. 처음에는 전부 일반 모드입니다. 총 전력을 허용치 이하로 만들기 위해 가장 적은 수의 기기를 절전으로 바꾸려 합니다.",
    "첫 줄에 N, 허용치 W, 다음 N줄에 절전 전력 L과 일반 전력 H가 주어집니다. 1≤N≤2,000, 0≤L≤H≤10⁹, 0≤W≤10¹³입니다.",
    "바꿀 기기 수의 최솟값을 출력하세요. 불가능하면 -1입니다.", "절전으로 바꿨을 때 줄어드는 차이를 비교하세요.",
    "일반 전력 총합에서 감소량을 큰 것부터 뺍니다. 바꾸는 기기 수가 고정되면 가장 큰 감소량들의 합이 최대입니다. O(N log N).", coils,
    "4 13\n1 5\n8 9\n0 4\n1 2","2",
    ["1 0\n1 5","2 99\n0 5\n1 9","4 4\n1 2\n1 2\n1 2\n1 2"])


def quilts(s):
    a=ints(s)[1:]
    heapify(a)
    total=0
    largest=0
    while len(a)>1:
        length=heappop(a)+heappop(a)
        total+=length
        largest=max(largest,length)
        heappush(a,length)
    return total,largest


pack.add("quilt-heat", "누비 천의 이음 작업량", "greedy heap", "두 최솟값을 반복해서 결합",
    "두 천을 잇는 데에는 두 길이의 합만큼 열이 듭니다. 이어 붙인 천 역시 그 길이로 나중에 사용합니다. 한 장만 남을 때까지 이어 붙입니다.",
    "첫 줄에 천 수 N, 둘째 줄에 길이 N개가 주어집니다. 1≤N≤4,000, 1≤길이≤10⁹입니다.",
    "최소 총 열과 그 과정에서 한 번의 이음에 사용한 최대 열을 출력하세요. 이음이 없다면 0 0입니다.",
    "이음 횟수가 잦은 위치에 무거운 천이 들어가면 총 열이 늘어납니다.",
    "두 최소 길이를 최소 힙에서 뽑습니다. 최적 병합 트리의 가장 깊은 형제 위치에 두 가장 짧은 천을 두도록 교환할 수 있습니다. 둘을 합쳐 반복합니다. O(N log N).", quilts,
    "4\n1 5 2 3","20 11", ["1\n6","2\n1000000000 1000000000","5\n3 3 3 3 3"])


def riders(s):
    (_,spent),*data=matrix(s)
    loaded=[]
    weight=0
    for mass,threshold in sorted(data,key=lambda x:x[1]):
        heappush(loaded,-mass)
        weight+=mass
        if weight>threshold+spent:
            weight+=heappop(loaded)
    return len(loaded),weight


pack.add("hatch-load-plan", "굴절 통로를 지나는 장비", "greedy heap sorting", "가장 무거운 장비를 교환해 추가 공간 확보",
    "장비가 허용 마감값 T 순으로 통로를 지나갑니다. 들고 갈 장비들을 그 순서로 하나씩 더할 때, 각 순간의 누적 무게는 방금 더한 장비의 허용값에 완충량 C를 더한 값 이하여야 합니다.",
    "첫 줄에 N과 C, 다음 N줄에 무게 W와 허용값 T가 주어집니다. 1≤N≤2,000, 1≤W≤10⁹, 0≤T,C≤10⁹입니다.",
    "가능한 최대 장비 수와 그 수에서의 최소 총 무게를 출력하세요.", "허용값 순서로 보고 무게 합이 한도를 넘으면 가장 무거운 장비를 포기합니다.",
    "장비를 넣고 접두사의 한도를 넘으면 최대 힙에서 가장 무거운 장비를 제거합니다. 같은 수를 가져갈 두 부분 일정에서는 누적 무게가 작은 쪽이 이후의 모든 한도에 유리합니다. O(N log N).", riders,
    "5 1\n4 4\n2 4\n3 6\n2 5\n9 8","3 7",
    ["1 0\n6 5","2 0\n3 5\n2 5","4 1\n5 4\n1 4\n2 4\n1 7"])


def aquarium(s):
    (_,cool),*events=matrix(s)
    waiting=[]
    best=last=unserved=0
    for t,dead in sorted(events):
        while waiting and waiting[0][0]<t:
            heappop(waiting)
            unserved+=1
        if dead>=t:
            heappush(waiting,(dead,t))
        # All assignments are performed only at inspection appointments.
        if t>=last and waiting:
            _,ready=heappop(waiting)
            last=t+cool
            best=max(best,t-ready)
    return len(waiting)+unserved,best


pack.add("aquarium-specimen-clock", "수족관 검체의 검사 차례", "heap greedy simulation", "만료와 검사 가능 시각의 이중 조건",
    "검체가 도착할 때마다 그 시각에 만료가 지나간 검체를 버립니다. 검사기가 쉴 차례가 끝나 있다면, 이번 검체를 포함해 대기 중인 것 중 만료가 가장 이른 검체 하나를 검사합니다. 동률이면 더 일찍 온 검체를 선택합니다. 검사기는 다음 C시간 동안 대기해야 합니다. 도착 시각이 아니면 검사를 시작하지 않습니다.",
    "첫 줄에 N,C, 다음 N줄에 도착 시각 t와 마지막 검사 가능 시각 d가 주어집니다. 1≤N≤2,000, 1≤C≤10⁹, 0≤t≤d≤10⁹이며 t는 모두 다릅니다.",
    "끝까지 검사되지 않은 검체 수와 실제 검사한 검체의 최장 대기 시간을 출력하세요. 검사가 없다면 대기는 0입니다.",
    "만료와 도착 시각이 같으면 그때 검사할 수 있습니다.",
    "도착 순으로 진행하면서 만료와 접수 시각을 키로 사용하는 힙을 갱신합니다. 검사기의 다음 가능 시각을 따로 관리합니다. O(N log N).", aquarium,
    "5 4\n0 8\n2 9\n1 2\n4 7\n8 11","2 6",
    ["1 10\n100 100","3 5\n0 0\n2 4\n5 5","4 2\n0 9\n1 99\n2 2\n4 9"])


def credit(s):
    (_,cap),*items=matrix(s)
    dp=[0]+[-10**30]*cap
    for gain,decay in sorted(items,key=lambda x:-x[1]):
        for j in range(cap,0,-1):
            dp[j]=max(dp[j],dp[j-1]+gain-decay*(j-1))
    return max(dp)


pack.add("flower-market-order", "시드는 꽃의 장터 진열 순서", "greedy sorting dynamic-programming", "교환 논증으로 방문 순서를 고정한 뒤 선택 최적화",
    "꽃을 하나씩 하루에 하나만 진열합니다. 첫 진열은 0일이고 이후 하루씩 이어집니다. 꽃의 점수는 초기 점수에서 진열 날짜×하루 감소량을 뺀 값입니다. 최대 K송이를 뽑아 순서를 정합니다.",
    "첫 줄에 N,K, 다음 N줄에 초기 점수 G와 하루 감소량 D가 주어집니다. 1≤K≤N≤120, 0≤G,D≤10⁹입니다.",
    "진열 점수 합의 최댓값을 출력하세요. 한 송이도 고르지 않아도 됩니다.",
    "고른 꽃의 순서만 바꾸어 감소량의 영향이 큰 꽃을 언제 놓을지 생각하세요.",
    "감소량이 큰 꽃을 앞에 두도록 역전된 두 꽃의 순서를 바꾸면 손해가 줄어듭니다. 이 순서로 각 꽃을 건너뛰거나 j번째로 놓는 배낭형 DP를 하면 O(N log N+NK)입니다.", credit,
    "4 2\n7 1\n8 5\n4 0\n9 7","15",
    ["1 1\n9 99","3 3\n2 5\n1 7\n2 9","4 2\n0 0\n0 0\n0 0\n0 0"])


def stage(s):
    (_,limit),*records=matrix(s)
    total=0
    earliest, latest = [], []
    active=set()
    for a,b,identifier in sorted(records):
        while earliest and earliest[0][0]<=a:
            active.discard(heappop(earliest)[1])
        active.add(identifier)
        heappush(earliest,(b,identifier))
        heappush(latest,(-b,identifier))
        total+=1
        if len(active)>limit:
            while latest[0][1] not in active:
                heappop(latest)
            active.remove(heappop(latest)[1])
            total-=1
    return total


pack.add("rehearsal-lockers", "합주단 보관실의 시간 배정", "greedy heap sorting", "동시 사용 한도에서 더 이른 종료로 교체",
    "각 팀은 연속된 하나의 시간 구간에 보관 칸 한 곳을 쓰려고 합니다. 끝나는 시각에는 그 칸을 다른 팀이 시작할 수 있습니다. 한 팀을 선택하면 전체 구간 동안 비워 두어야 합니다.",
    "첫 줄에 N과 보관 칸 수 K, 다음 N줄에 시작 s, 종료 e와 접수 번호가 주어집니다. 1≤K≤N≤2,000, 0≤s<e≤10⁹이며 접수 번호는 1~N의 서로 다른 수입니다.",
    "모든 요청 중 받아들일 수 있는 최대 팀 수를 출력하세요.",
    "새 팀이 들어갈 때 너무 많이 겹치면 가장 늦게 끝나는 것을 빼는 편이 낫습니다.",
    "시작 시각 정렬 뒤 종료된 팀들을 제거합니다. K개가 사용 중일 때는 신규 팀을 포함해 종료가 가장 늦은 한 팀을 포기합니다. 더 빨리 자리가 비는 선택이 이후 요청을 제한하지 않습니다. 양끝을 꺼낼 수 있게 두 힙과 지연 삭제를 쓰면 O(N log N)입니다.", stage,
    "5 2\n0 9 1\n0 4 2\n1 2 3\n4 7 4\n6 8 5","4",
    ["1 1\n0 1 1","3 1\n0 9 1\n1 3 2\n3 4 3","3 3\n1 6 1\n1 6 2\n1 6 3"])


def service(s):
    (_,k,loss),*data=matrix(s)
    profit=0
    available=[]
    i=0
    items=sorted(data)
    for used in range(k):
        while i<len(items) and items[i][0]<=profit:
            heappush(available,-items[i][1])
            i+=1
        if not available or -available[0]<=used*loss:
            break
        profit+=-heappop(available)-used*loss
    else:
        used=k
    return profit,used


pack.add("community-radio-upgrades", "마을 방송국의 장비 개방", "greedy heap sorting", "기준 통과 후보를 갱신하고 보상 최대 선택",
    "방송국 신뢰도는 0에서 출발합니다. 개선안마다 필요한 신뢰도와 기본 보상이 다릅니다. 이전에 i개를 시행했다면 이번 보상에서 i×D를 할인하고, 음수는 0으로 바꿉니다. 매번 현재 신뢰도로 조건을 충족하는 미사용 개선안만 시행할 수 있습니다.",
    "첫 줄에 N,K,D, 다음 N줄에 최소 신뢰도 R과 기본 보상 P가 주어집니다. 1≤K≤N≤2,000, 0≤R,P,D≤10⁹이며 K번까지 시행할 수 있습니다.",
    "최대 신뢰도와 이를 얻는 데 필요한 최소 시행 횟수를 출력하세요.",
    "같은 시점의 할인량은 개선안마다 같습니다.",
    "새로 열린 개선안을 최대 힙에 넣습니다. 현재 보상이 가장 큰 안을 먼저 쓰면 낮은 보상의 안과 순서를 바꿔도, 두 안을 시행한 뒤의 신뢰도가 줄지 않습니다. 높은 보상으로 조건도 더 빨리 엽니다. 최고 순보상이 0이면 이후 할인은 더 커지므로 멈춥니다. O(N log N).", service,
    "5 3 1\n0 2\n0 3\n3 10\n12 4\n40 99","14 3",
    ["1 1 0\n1 9","1 1 2\n0 0","5 4 2\n0 2\n1 0\n2 8\n3 1\n4 40"])


def winch(s):
    (_,energy,reserve),*segments=matrix(s)
    heap=[]
    used=0
    for cost,spare in [*segments,(reserve,0)]:
        energy-=cost
        while energy<0 and heap:
            energy-=heappop(heap)
            used+=1
        if energy<0:
            return -1
        heappush(heap,-spare)
    return used


pack.add("upland-winch-reserves", "임도 권양기의 안전 예비량", "greedy heap", "뒤늦게 알게 된 부족량을 이전의 큰 선택으로 보충",
    "권양기를 켠 채 임도 구간을 순서대로 지나갑니다. 각 구간을 지나려면 표시된 에너지가 들고, 끝에 있는 교환함을 이용하면 추가 전지를 받을 수 있습니다. 에너지는 전부 합쳐 저장할 수 있습니다. 마지막에 안전 검사로 예비 에너지를 남겨야 합니다.",
    "첫 줄에 구간 수 N, 초기 에너지 E, 남겨야 할 예비량 R, 다음 N줄에 구간 소모량과 그 끝 교환함의 추가량이 주어집니다. 1≤N≤2,000이며 모든 에너지 값은 0 이상 10⁹ 이하입니다.",
    "조건을 지키는 데 열어야 할 교환함 수의 최솟값을 출력하세요. 불가능하면 -1입니다.",
    "지나친 교환함을 실제로 다시 찾아가는 것이 아니라, 계획에서 그때 열었어야 했던 곳을 골라 보세요.",
    "구간을 따라 잔량을 빼고 부족해질 때마다 이미 닿았던 미사용 교환함 중 가장 큰 추가량을 고릅니다. 같은 수의 대안보다 에너지가 작아지지 않아 이후에도 유리합니다. 예비 검사는 마지막 소모 구간으로 처리합니다. O(N log N).", winch,
    "4 4 3\n3 8\n1 2\n5 5\n6 4","3",
    ["1 3 0\n4 100","1 3 5\n1 8","3 10 0\n2 5\n3 8\n4 0","4 3 4\n2 2\n1 0\n2 2\n1 3"])


def runway(s):
    (_,k,r),a,b,types=matrix(s)
    chosen=([],[])
    quota=(k-r,r)
    grip_sum=0
    score=-1
    for surface,grip,kind in sorted(zip(a,b,types),reverse=True):
        heap=chosen[kind]
        heappush(heap,grip)
        grip_sum+=grip
        if len(heap)>quota[kind]:
            grip_sum-=heappop(heap)
        if all(len(h)==cap for h,cap in zip(chosen,quota)):
            score=max(score,surface*grip_sum)
    return score


def runway_oracle(s):
    from itertools import combinations
    (_,k,r),a,b,types=matrix(s)
    if len(a)>12:
        return None
    return max((min(a[i] for i in c)*sum(b[i] for i in c) for c in combinations(range(len(a)),k)
                if sum(types[i] for i in c)==r),default=-1)


pack.add("rowing-crew-tuning", "노의 표면 등급과 손잡이 조합", "greedy heap sorting", "종류별 정원과 최소 등급의 곱을 함께 최적화",
    "노 K개를 세트로 조립합니다. 정확히 R개를 보강형으로 써야 합니다. 세트 점수는 선택한 노의 최저 표면 등급에 선택한 손잡이 점수 전체의 합을 곱한 값입니다.",
    "첫 줄에 N,K,R, 이어 각 노의 표면 등급, 손잡이 점수, 보강형 여부(0 또는 1)를 한 줄씩 총 세 줄에 줍니다. 각 줄은 노 번호순입니다. 1≤K≤N≤2,000, 0≤R≤K, 등급과 점수는 0~10⁶입니다.",
    "최대 점수를 출력하세요. 두 종류의 정원을 채울 수 없으면 -1입니다.",
    "표면 등급 하한을 정해 보강형과 일반형의 상위 손잡이 점수를 따로 유지하세요.",
    "표면 등급 내림차순으로 추가하고 두 유형의 최소 힙에 각각 R개와 K−R개의 상위 점수를 남깁니다. 두 정원이 꽉 찼을 때 합에 현재 등급을 곱합니다. 최적 세트의 최소 등급 시점에서 그 후보가 포함됩니다. O(N log N).", runway,
    "4 2 1\n5 3 3 2\n1 5 9 12\n0 0 1 1","42",
    ["1 1 0\n0\n9\n0","3 3 1\n10000 10000 10000\n10000 10000 10000\n0 0 0","4 2 2\n5 9 2 3\n7 2 9 1\n1 0 1 0",
     "1000 500 100\n"+"3 "*1000+"\n"+"9 "*1000+"\n"+"1 0 "*500],oracle=runway_oracle)
