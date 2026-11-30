from bisect import bisect_left, bisect_right
from .authoring import Pack, array, matrix

pack = Pack("sort-search")


def mail(s):
    (_,pivot),a=matrix(s)
    return sorted(a,key=lambda x:(abs(x-pivot),x))


pack.add("postmark-center", "기준 날짜에 가까운 소인", "sorting", "변환한 키와 동률 기준 사용",
    "같은 상자의 소인을 기준 날짜와 가까운 것부터 검수합니다. 앞·뒤 거리만 같으면 오래된 날짜를 먼저 봅니다.",
    "첫 줄에 N, 기준 날짜 T, 둘째 줄에 N개의 날짜가 주어집니다. N은 1~2,000이고 날짜와 T의 절댓값은 10⁹ 이하입니다.",
    "검수 순서로 날짜를 출력하세요.", "가까움은 날짜 차이의 절댓값입니다.", "키 (|x−T|, x)로 정렬합니다. 시간 O(N log N).", mail,
    "5 10\n14 7 10 12 8", "10 8 12 7 14", ["1 -1\n9", "4 0\n-1 -1 1 1", "6 5\n8 7 6 5 4 3"])


def census(s):
    _,a=matrix(s)
    sorted_a=sorted(a)
    return [bisect_left(sorted_a,x)+1 for x in a]


pack.add("flock-place", "철새 수첩의 관측 순위", "sorting binary-search array", "동률 순위를 원래 순서로 되돌리기",
    "낮은 고도 기록부터 순위를 매깁니다. 같은 고도는 같은 순위이고, 다음에 더 높은 고도의 순위에는 이전 동률 기록도 각각 반영됩니다.",
    "첫 줄에 N, 둘째 줄에 관측 고도 N개가 있습니다. 1≤N≤5,000, |고도|≤10⁸입니다.",
    "입력 순서대로 순위를 출력하세요. 가장 낮은 고도는 1위입니다.",
    "순위는 자신보다 작은 원소 개수에 1을 더한 값입니다.",
    "복사 배열을 정렬한 뒤 각 원소의 하한 인덱스를 찾습니다. 동률의 모든 원소에는 같은 하한이 적용됩니다. O(N log N).", census,
    "6\n5 2 5 7 1 2", "4 2 4 6 1 2", ["1\n0", "4\n3 3 3 3", "4\n9 8 7 6"])


def cluster(s):
    (_,gap),a=matrix(s)
    a.sort()
    groups=[1]
    for x,y in zip(a,a[1:]):
        if y-x>gap:
            groups.append(1)
        else:
            groups[-1]+=1
    return len(groups),max(groups)


pack.add("marker-islands", "활주로 표식의 간격 묶음", "sorting array", "정렬 후 간격을 기준으로 연속 묶기",
    "직선상에 표식이 흩어져 있습니다. 거리 K 이내인 두 표식은 묶을 수 있고 같은 묶음에 연결된 표식들은 함께 셉니다. 같은 위치의 여러 표식도 각각 하나입니다.",
    "첫 줄에 N, K, 둘째 줄에 좌표 N개가 있습니다. 1≤N≤4,000, 0≤K≤10⁹, |좌표|≤10⁹입니다.",
    "묶음 수와 가장 큰 묶음에 들어간 표식 수를 출력하세요.",
    "정렬 뒤 이웃 간격이 K 이하인지는 그 양쪽이 나뉘는지 결정합니다.",
    "좌표를 정렬합니다. 인접한 표식 사이가 K보다 클 때만 새 묶음을 시작합니다. O(N log N).", cluster,
    "7 2\n5 1 3 10 12 12 20", "3 3", ["1 0\n5", "5 0\n3 8 5 3 8", "5 5\n20 5 15 10 0"])


def lines(s):
    (_, _),a,queries=matrix(s)
    a.sort()
    out=[]
    for x in queries:
        i=bisect_left(a,x)
        y=min(a[max(0,i-1):min(len(a),i+1)],key=lambda y:(abs(y-x),y))
        out.append(y)
    return out


pack.add("laser-calibration", "레이저 반사판의 가장 가까운 각", "sorting binary-search", "하한의 양옆 후보와 범위 밖 질의",
    "반사판마다 고정 각도가 적혀 있습니다. 요구 각도에 가장 가까운 반사판을 선택하고, 거리가 같으면 각도가 작은 쪽을 택합니다.",
    "첫 줄에 N과 Q, 둘째 줄에 각도 N개, 셋째 줄에 요구 각도 Q개가 있습니다. 1≤N,Q≤2,000, 각도의 절댓값≤10⁹입니다.",
    "각 요구에 선택한 각도를 입력 질의 순서대로 출력하세요.",
    "요구 각도가 배열 처음보다 작거나 끝보다 클 수 있습니다.",
    "정렬된 배열에서 x 이상의 첫 위치와 바로 전 위치만 비교합니다. 배열에 들어가는 후보만 비용을 비교합니다. O((N+Q) log N).", lines,
    "4 4\n9 3 20 7\n5 19 -1 22", "3 20 3 20", ["1 2\n12\n11 30", "4 3\n7 7 9 9\n7 8 9", "2 2\n0 -8\n-4 -9"])


def band(s):
    (_,k),a=matrix(s)
    a.sort()
    return min(a[i+k-1]-a[i] for i in range(len(a)-k+1))


pack.add("bell-tone-band", "같이 울리는 종의 음역 폭", "sorting sliding-window", "정렬에서 연속한 K개로 후보 줄이기",
    "종 가운데 정확히 K개를 고릅니다. 가장 높은 음과 가장 낮은 음의 차이가 작을수록 조화롭습니다. 같은 음을 가진 서로 다른 종을 함께 골라도 됩니다.",
    "첫 줄에 N, K, 둘째 줄에 음높이 N개가 있습니다. 1≤K≤N≤5,000, |음높이|≤10⁹입니다.",
    "만들 수 있는 최소 폭을 출력하세요.",
    "선택한 최소와 최대 사이에 고르지 않은 종이 있어도 후보를 바꿀 수 있습니다.",
    "정렬 후 K개 연속 구간을 확인합니다. 어떤 선택의 양끝 사이에는 최소 K개가 있어 그 안의 K개 연속 구간이 더 넓지 않습니다. O(N log N).", band,
    "6 3\n30 5 11 10 13 50", "3", ["2 1\n5 -5", "4 4\n-4 0 10 6", "5 3\n10 9 10 10 8"])


def films(s):
    (_,target),a=matrix(s)
    a.sort()
    pairs=0
    for i,x in enumerate(a):
        pairs+=len(a)-bisect_left(a,target-x,i+1)
    return pairs


pack.add("double-film-exposure", "두 장 감광판의 최소 노출", "sorting binary-search", "각 원소 뒤에서 임계 파트너 수 구하기",
    "두 장 감광판의 노출값을 더합니다. 합이 T 이상인 서로 다른 판의 순서 없는 쌍 수를 구하세요. 음의 노출값도 가능합니다.",
    "첫 줄에 N, T, 둘째 줄에 노출값 N개가 주어집니다. 1≤N≤6,000, |T|, |노출값|≤10⁹입니다.",
    "유효한 쌍 수를 출력하세요.",
    "작은 인덱스를 하나 고정하면 오른쪽에서 찾아야 할 기준이 정해집니다.",
    "정렬된 뒤쪽 구간에서 T−x의 하한을 구합니다. 그 위치부터 배열 끝까지 더하면 중복 없이 셀 수 있습니다. O(N log N).", films,
    "5 5\n-2 1 4 5 9", "7", ["1 -40\n4", "4 0\n0 0 0 0", "4 6\n1 1 2 2", array([1,2]*3000,6000,3)])


def elevator(s):
    (na,nb,cap),a,b=matrix(s)
    a.sort()
    b.sort()
    i,j=0,len(b)-1
    paired=0
    while i<len(a) and j>=0:
        if a[i]+b[j]<=cap:
            i+=1
            paired+=1
        j-=1
    return na+nb-paired


pack.add("scenery-elevator", "무대 장치 운반 승강기", "sorting two-pointers greedy", "최중량 원소와 남은 최경량 원소 비교",
    "승강기에는 서로 다른 파트의 장치를 한 대씩 함께 실을 수 있습니다. 같은 파트 장치 둘이나 용량을 넘기는 조합은 같이 탈 수 없습니다. 혼자 타는 것도 가능합니다.",
    "첫 줄에 무대 파트 장치 수 A, 음향 파트 장치 수 B, 용량 C가 주어집니다. 다음 두 줄에 각 파트의 무게가 주어집니다. 1≤A,B≤2,500, 1≤무게≤C≤10⁹입니다.",
    "모든 장치를 옮기는 최소 운행 수를 출력하세요.",
    "음향의 가장 무거운 장치가 무대의 가장 가벼운 것과도 못 타면 누구와도 못 탑니다.",
    "두 목록을 정렬합니다. 가장 무거운 음향 장치가 무대의 가벼운 것과 실리면 그 조로 고정합니다. 그 무대 장치가 기존 배치에서 더 가벼운 음향 장치와 실렸다면 두 조를 바꿔도 수가 줄지 않습니다. O((A+B) log(A+B)).", elevator,
    "3 3 10\n8 3 6\n2 5 5", "4", ["1 1 10\n10\n1", "2 2 3\n2 2\n2 2", "3 1 10\n1 9 1\n9"])


def sprint(s):
    (_,target),*machines=matrix(s)
    lo,hi=0,min(t+(target-1)*d for t,d in machines)
    while lo<hi:
        m=(lo+hi)//2
        count=sum((m-t)//d+1 for t,d in machines if m>=t)
        if count>=target:
            hi=m
        else:
            lo=m+1
    return lo


pack.add("mixed-nozzle-run", "분사 노즐의 첫 목표 시각", "binary-search parametric-search", "시차가 있는 생산량의 단조 판정",
    "노즐마다 첫 분사 시각과 이후 분사 주기가 다릅니다. 여러 노즐이 같은 시각에 분사하면 각각 한 번으로 기록합니다. 총 분사 횟수가 목표 Q에 도달하는 첫 시각을 구하세요.",
    "첫 줄에 노즐 수 N과 Q, 다음 N줄에 첫 시각 A와 주기 D가 있습니다. 1≤N≤1,000, 1≤Q≤10⁹, 0≤A≤10⁸, 1≤D≤10⁸입니다.",
    "최초 시각을 출력하세요.",
    "시각 T에 첫 분사를 끝낸 노즐만 세면 됩니다.",
    "각 노즐은 T≥A일 때 1+⌊(T−A)/D⌋번입니다. 합이 Q 이상이 되는 첫 시각을 이분 탐색합니다. 노즐 하나로 Q번 만드는 시각이 상한입니다. O(N log T).", sprint,
    "3 6\n0 4\n2 4\n3 9", "8", ["1 1\n0 9", "2 2\n9 1\n9 2", "1 1000000000\n100000000 100000000"])


def paper(s):
    (_,k),a=matrix(s)
    lo,hi=0,sum(a)//k
    while lo<hi:
        m=(lo+hi+1)//2
        if sum((x+1)//(m+1) for x in a)>=k:
            lo=m
        else:
            hi=m-1
    return lo


pack.add("liner-usable-length", "완충지의 공통 재단 길이", "parametric-search binary-search", "손실 간격을 반영한 최대 길이 탐색",
    "롤 하나에서 같은 길이의 조각을 여러 개 얻을 수 있습니다. 두 조각 사이마다 1칸은 칼날 여유로 버립니다. 첫 조각 앞이나 마지막 조각 뒤에는 여유가 필요 없습니다. 여러 롤에 걸쳐 총 K개 이상을 얻을 가장 긴 정수 길이를 구하세요.",
    "첫 줄에 롤 수 N, 조각 수 K, 둘째 줄에 길이 N개가 주어집니다. 1≤N≤4,000, 1≤K≤10⁹, 1≤길이≤10⁹입니다.",
    "가능한 최대 양의 길이를 출력하세요. 불가능하면 0입니다.",
    "끝에 1칸을 더 있다고 생각하면 조각마다 같은 길이를 쓰는 식이 됩니다.",
    "롤 길이 x에서 길이 L짜리는 ⌊(x+1)/(L+1)⌋개 나옵니다. 셀 수 있는 롤 전체 조각 수는 L이 커질수록 감소하므로 가능한 마지막 길이를 이분 탐색합니다. O(N log max L).", paper,
    "3 5\n10 8 7", "3", ["1 3\n2", "1 1\n1000000000", "2 4\n5 5", array([8]*4000,4000,9000)])


def chain(s):
    (_,k,anchor),a=matrix(s)
    lo,hi=0,max(a)-min(a)
    a.sort()
    center=bisect_left(a,anchor)
    pieces=(a[:center+1],a[center:])

    def available(gap):
        count=1
        for piece in pieces:
            last,end=piece[0],piece[-1]
            if end-last<gap:
                return 0
            for x in piece[1:-1]:
                if x-last>=gap and end-x>=gap:
                    last=x
                    count+=1
            count+=1
        return count

    while lo<hi:
        gap=(lo+hi+1)//2
        if available(gap)>=k:
            lo=gap
        else:
            hi=gap-1
    return lo


pack.add("wave-pool-sensors", "파동 수조의 센서 간 거리", "sorting parametric-search greedy", "그리디 배치를 매개변수 탐색의 결정 문제로",
    "수조 변을 따라 서로 다른 센서 후보 칸이 있습니다. 양 끝과 실험 기준점에는 반드시 센서를 붙입니다. 센서를 정확히 K개 붙여 인접한 센서들 사이의 최소 거리를 최대화합니다.",
    "첫 줄에 N,K,기준점 좌표 P, 둘째 줄에 서로 다른 정수 좌표 N개가 주어집니다. P는 양 끝이 아닌 후보입니다. 3≤K≤N≤5,000, |좌표|≤10⁹입니다.",
    "최대한 보장할 수 있는 최소 거리를 출력하세요.",
    "기준점을 지나며 양쪽 구간을 따로 세고, 구간 마지막의 필수 위치를 위해 공간을 남기세요.",
    "양 끝과 기준점으로 구간을 둘로 나눕니다. 간격이 D일 때 각 구간에서 왼쪽부터 가능한 첫 후보를 고르되 오른쪽 필수점과도 D 이상 떨어져야 합니다. 두 구간에서 배치한 수가 K 이상이면 중간 센서를 덜어낼 수 있습니다. 이 판정을 이분 탐색합니다. O(N log N+N log D).", chain,
    "6 4 11\n14 5 2 11 21 9", "3", ["3 3 0\n-1 8 0", "4 4 7\n7 11 5 2", "5 3 2\n1 2 20 21 24"])


def ballots(s):
    (_, threshold),a=matrix(s)
    values=sorted(set(a))
    count_bit=[0]*(len(values)+1)
    index_bit=[0]*(len(values)+1)
    count=distance=0
    for i,x in enumerate(a):
        j=bisect_left(values,x)+1
        at=bisect_right(values,x+threshold)
        earlier=earlier_indices=0
        while at:
            earlier+=count_bit[at]
            earlier_indices+=index_bit[at]
            at-=at&-at
        count+=i-earlier
        distance+=(i-earlier)*i-(i*(i-1)//2-earlier_indices)
        while j<len(count_bit):
            count_bit[j]+=1
            index_bit[j]+=i
            j+=j&-j
    return count,distance


def ballots_oracle(s):
    (_,threshold),a=matrix(s)
    if len(a)>100:
        return None
    gaps=[j-i for i in range(len(a)) for j in range(i+1,len(a)) if a[i]-a[j]>threshold]
    return f"{len(gaps)} {sum(gaps)}"


pack.add("counterflow-stamps", "창구를 역순으로 지난 서류", "coordinate-compression fenwick-tree sorting", "허용 차를 넘는 역순과 시간 간격 동시 누적",
    "서류를 통과 순서대로 기록합니다. 두 서류 중 앞 서류의 처리 우선값이 뒤 서류보다 T를 초과해 높으면 심각한 역전이라고 합니다. 역전마다 두 서류가 지나간 순번 차이를 지연점수로 기록합니다.",
    "첫 줄에 N,T, 둘째 줄에 통과 순서대로 우선값 N개가 주어집니다. 1≤N≤8,000, 0≤T≤10⁹, |우선값|≤10⁹입니다.",
    "심각한 역전 쌍 수와 지연점수 총합을 출력하세요.",
    "지금까지 나온 값 중 현재값+T보다 큰 위치들의 개수와 순번 합이 필요합니다.",
    "값을 좌표 압축해 앞쪽 서류의 빈도와 0부터 센 위치 합을 펜윅 트리 두 개에 보관합니다. i번째에서 조건을 만족하는 앞쪽 위치가 c개, 그 위치 합이 s면 ic−s를 더합니다. O(N log N).", ballots,
    "6 4\n8 2 8 1 2 5", "5 11", ["1 0\n7", "5 0\n4 4 4 4 4", "5 2\n10 9 8 7 6", array([8,1]*3500,7000,6)],oracle=ballots_oracle)


def fees(s):
    (_,_,k),a,b=matrix(s)
    b.sort()
    lo,hi=min(a)+b[0],max(a)+b[-1]
    while lo<hi:
        m=(lo+hi)//2
        total=sum(bisect_right(b,m-x) for x in a)
        if total>=k:
            hi=m
        else:
            lo=m+1
    return lo


def fees_oracle(s):
    (_,_,k),a,b=matrix(s)
    return sorted(x+y for x in a for y in b)[k-1] if len(a)*len(b)<1000 else None


pack.add("two-stage-fares", "환승표 묶음의 순위 가격", "parametric-search binary-search sorting", "곱 크기 조합의 순위를 값 영역에서 탐색",
    "첫 교통편 목록과 다음 교통편 목록에서 각각 한 장씩 고릅니다. 두 요금의 합이 묶음 가격입니다. 모든 서로 다른 선택을 가격 오름차순으로 놓았을 때 K번째 가격을 구하세요. 같은 가격도 각각 한 자리씩 차지합니다.",
    "첫 줄에 목록 크기 N, M과 K, 다음 두 줄에 목록별 요금이 주어집니다. 1≤N,M≤4,000, 1≤K≤N×M, 0≤요금≤10⁹입니다.",
    "K번째 가격을 출력하세요.",
    "가격 한도 하나를 정하면 첫 표마다 가능한 둘째 표의 수를 셀 수 있습니다.",
    "둘째 목록을 정렬한 뒤 한도 T에서 각 x마다 T−x 이하 표 수를 상한 탐색으로 구합니다. 유효한 조합 수가 K 이상인 첫 T가 답입니다. O(M log M+N log M·log V).", fees,
    "3 3 6\n1 3 3\n2 4 7", "7", ["1 1 1\n0\n0", "2 2 3\n1 1\n1 1", "2 4 8\n0 9\n0 2 4 7",
     "4000 4000 15999999\n"+"0 "*3999+"9\n"+"0 "*3999+"8"], oracle=fees_oracle)
