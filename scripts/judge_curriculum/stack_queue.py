from collections import Counter, deque

from .authoring import Pack, array, ints, matrix

pack = Pack("stack-queue")


def glaze(s):
    stack = []
    dropped = 0
    for a in ints(s)[1:]:
        if stack and stack[-1]+a==0:
            stack.pop()
            dropped+=1
        else:
            stack.append(a)
    return dropped,sum(stack)


pack.add("glaze-tokens", "유약 온도가 지운 토큰", "stack", "스택의 최근 값과 새 값의 상쇄",
    "토큰에 부호 있는 온도가 적혀 있습니다. 새 토큰을 놓을 때 맨 위 토큰과 온도 합이 0이면 두 장을 바로 치웁니다. 그 외에는 새 토큰을 맨 위에 얹습니다. 두 장을 치운 뒤 추가 상쇄는 하지 않습니다.",
    "첫 줄에 N, 둘째 줄에 온도 N개가 주어집니다. 1≤N≤4,000, 1≤|온도|≤10⁹입니다.",
    "상쇄 횟수와 남은 토큰 온도 합을 출력하세요.",
    "상쇄 조건은 배열의 마지막에 남아 있는 토큰에만 적용됩니다.",
    "스택 맨 위와 후보의 합으로 연산을 결정합니다. 마지막에 스택을 합산합니다. 시간과 공간 O(N).", glaze,
    "6\n3 2 -2 -3 8 -5", "2 3", ["1\n8", "5\n1 1 -1 -1 -1", "4\n-2 -2 -2 -2"])


def parcels(s):
    a=deque()
    bills=[]
    for op,x in matrix(s)[1:]:
        if op==1:
            a.append(x)
        elif len(a)>=x:
            bills.append(sum(a.popleft() for _ in range(x)))
        else:
            bills.append(-1)
    return bills+[len(a)]


pack.add("dispatch-lot", "묶음으로 나가는 우편물", "queue simulation", "FIFO 묶음 검사와 전체 실패 처리",
    "우편물은 받은 순서대로 보냅니다. 발송 요청이 K개일 때 K개 이상 쌓여 있으면 앞에서 K개를 보내고 무게 합을 적습니다. 부족하면 하나도 보내지 않고 -1을 적습니다.",
    "첫 줄에 명령 수 N, 다음 N줄에 연산과 값이 주어집니다. 1 W는 무게 W의 접수, 2 K는 K개 발송입니다. 1≤N≤3,000, 1≤W≤10⁹, 1≤K≤N입니다.",
    "발송 요청의 결과를 순서대로 출력한 뒤 남은 우편물 수를 덧붙이세요. 값들은 공백으로 구분합니다.",
    "큐 길이를 검사하고 나서 꺼내기 시작하세요.",
    "덱의 뒤에 접수하고 성공할 때만 앞에서 꺼냅니다. 전체 꺼내기 횟수는 전체 접수 횟수 이하여서 O(N)입니다.", parcels,
    "6\n1 5\n1 7\n2 3\n1 9\n2 2\n1 1", "-1 12 2",
    ["1\n2 1", "2\n1 8\n1 9", "4\n1 5\n2 1\n2 1\n1 9"])


def frame(s):
    _,*events=s.splitlines()
    parents=[]
    longest=best=bad=0
    for e in events:
        x, v=e.split()
        v=int(v)
        if x=="O":
            parents.append(v)
            best=max(best,len(parents))
        elif parents and parents[-1]==v:
            parents.pop()
            longest+=1
        else:
            bad+=1
    return longest, bad, best


pack.add("envelope-latches", "겹쳐 닫는 표본 봉투", "stack simulation", "종류 일치와 실패 후 스택 상태",
    "표본 봉투를 차례대로 엽니다. 닫으라는 봉투가 현재 가장 최근에 연 봉투와 같은 번호일 때만 닫히며, 실패하면 열린 순서는 그대로입니다. 같은 번호 봉투를 여러 번 열 수 있습니다.",
    "첫 줄에 명령 수 N, 다음 N줄에 연산 문자와 번호가 주어집니다. O는 열기, C는 닫기입니다. 1≤N≤3,000, 1≤번호≤10⁹입니다.",
    "정상적으로 닫힌 횟수, 닫기 실패 횟수, 동시에 열렸던 최대 봉투 수를 출력하세요.",
    "닫기 실패가 발생하면 스택을 건드리지 않습니다.",
    "닫기 요청과 최상단 봉투 번호가 같을 때만 제거합니다. 삽입 직후의 스택 크기로 최대 깊이를 구합니다. O(N).", frame,
    "7\nO 2\nO 2\nC 1\nO 9\nC 9\nC 2\nC 9", "2 2 3",
    ["1\nC 1", "4\nO 5\nO 5\nC 5\nC 5", "3\nO 8\nO 9\nC 8"])


def double(s):
    first,*ops=s.splitlines()
    x=deque()
    flipped=False
    for raw in ops:
        op,v=ints(raw)
        if op==3:
            flipped=not flipped
        elif (op==1)^flipped:
            x.appendleft(v)
        else:
            x.append(v)
    return list(reversed(x)) if flipped else list(x)


pack.add("reversible-rack", "돌려 쓰는 표본 걸이", "deque simulation", "논리적 앞뒤와 물리 저장 방향 분리",
    "걸이는 빈 상태로 시작합니다. 앞이나 뒤의 끝에 표본을 붙일 수 있습니다. 걸이를 뒤집으면 전체 순서가 역순이 되며 이후 앞과 뒤는 뒤집힌 상태를 기준으로 합니다.",
    "첫 줄에 명령 수 N, 다음 N줄에 연산과 정수 x가 주어집니다. 1 x는 앞에 붙이기, 2 x는 뒤에 붙이기, 3 0은 뒤집기입니다. 1≤N≤3,000, 1≤표본 번호≤10⁹이며 표본이 하나 이상 들어옵니다.",
    "마지막 기준에서 앞부터 표본 번호를 출력하세요.",
    "실제 뒤집기는 미루고 어느 쪽이 앞인지만 기억하세요.",
    "덱과 방향 표시를 사용합니다. 뒤집을 때는 방향만 바꾸고 새 표본의 삽입 위치를 선택합니다. 마지막에 필요한 방향으로 순회합니다. O(N).", double,
    "6\n1 8\n2 5\n3 0\n1 7\n3 0\n2 2", "8 5 7 2",
    ["1\n1 5", "4\n3 0\n2 1\n1 2\n3 0", "4\n2 2\n2 6\n3 0\n3 0"])


def badges(s):
    (_,max_skip),*commands=matrix(s)
    q=deque()
    result=[]
    for op,x in commands:
        if op==1:
            q.append((x,0))
        elif q:
            at, skips=q.popleft()
            if at!=x and skips<max_skip:
                q.append((at,skips+1))
            else:
                result.append(at)
    return result+[len(q)]


pack.add("recheck-line", "복구 검수대의 재검 순번", "queue simulation", "큐 항목에 누적 이력을 함께 저장",
    "검수대에서는 항상 맨 앞 제품을 확인합니다. 당일 승인 코드와 일치하면 완료합니다. 다르면 그 제품을 맨 뒤로 보내지만, 이미 K번 맨 뒤로 보낸 제품은 다음 검수에서 결과와 관계없이 완료합니다. 대기 중인 제품이 없으면 검수는 지나갑니다.",
    "첫 줄에 명령 수 N과 K, 다음 N줄에 1 코드(접수) 또는 2 코드(검수)가 주어집니다. 1≤N≤2,500, 0≤K≤N, 1≤코드≤10⁹입니다.",
    "완료된 제품 코드들을 완료 순서대로 출력하고 마지막에 남은 제품 수를 출력하세요.",
    "같은 코드 제품도 서로 다른 재검 횟수를 가질 수 있습니다.",
    "큐에 코드와 재검 횟수 쌍을 넣습니다. 한 검수는 앞에서 한 제품만 처리합니다. 전체 시간 O(N).", badges,
    "7 1\n1 7\n1 3\n2 1\n2 3\n2 9\n2 9\n1 4", "3 7 1",
    ["1 0\n2 1", "4 0\n1 5\n1 7\n2 8\n2 6", "5 2\n1 2\n2 1\n2 2\n1 4\n2 1"])


def booths(s):
    lines=matrix(s)
    a,b=map(deque,lines[1:3])
    output=[]
    for take, count in lines[3:]:
        src,dst=(a,b) if take==1 else (b,a)
        to_move=max(0,min(count,len(src)-1))
        for _ in range(to_move):
            dst.append(src.popleft())
        output.append(src.popleft() if src else -1)
    return output+[len(a),len(b)]


pack.add("fitting-room-lines", "두 수선 창구의 줄 옮기기", "queue simulation", "두 FIFO 사이 묶음 이송의 순서",
    "수선 창구 두 곳에 대기자가 있습니다. 담당 창구에서 앞 K명을 다른 창구 뒤로 넘긴 뒤 다음 한 명을 접수합니다. 대기자가 K명 이하라면 마지막 한 사람은 원래 창구에 남겨 접수합니다. 대기자가 없으면 -1을 기록합니다.",
    "첫 줄에 두 줄의 초기 인원 A, B와 회차 수 Q가 주어집니다. 둘째 줄과 셋째 줄에 각 줄의 번호가 순서대로 주어집니다. 이어 Q줄에 담당 창구 번호 1 또는 2와 K가 주어집니다. 1≤A,B≤500, 1≤Q≤500, 0≤K≤A+B이며 번호는 1~10⁹입니다.",
    "접수한 번호들을 순서대로 출력하고 마지막에 각 창구의 남은 인원을 차례대로 출력하세요.",
    "넘기는 횟수에는 원래 창구에 한 사람을 남긴다는 조건이 필요합니다.",
    "두 큐를 만들고 앞에서 꺼낸 순서대로 상대의 뒤에 넣습니다. Q회 중 실제 옮긴 전체 인원 R에 대해 O(A+B+Q+R).", booths,
    "3 2 3\n1 2 3\n4 5\n1 1\n2 2\n1 5", "2 1 5 0 2",
    ["1 1 2\n12\n9\n1 2\n1 2", "2 1 1\n2 3\n6\n1 0", "1 3 2\n1\n90 80 70\n2 4\n1 3"])


def glaze_min(s):
    runs=[]
    mins=[]
    result=[]
    for instruction,x in matrix(s)[1:]:
        if instruction==1:
            runs.append(x)
            mins.append(min(x,mins[-1]) if mins else x)
        elif instruction==2:
            take=min(x,len(runs))
            if take:
                del runs[-take:]
                del mins[-take:]
        else:
            result.append(mins[-1] if mins else -1)
    return result


pack.add("paint-layer-minimum", "도막을 걷어낸 뒤의 두께", "stack", "스택 깊이에 따라 되살아나는 이전 최솟값",
    "판 위에 두께가 다른 도막을 한 겹씩 바릅니다. 맨 위에서 지정한 겹 수만큼 걷어낼 수 있습니다. 겹 수가 모자라면 전부 걷어냅니다. 각 질의는 남아 있는 겹 가운데 최소 두께를 묻습니다.",
    "첫 줄에 명령 수 N, 다음 N줄에 1 x(두께 x 추가), 2 k(위에서 k겹 제거), 3 0(질의)이 주어집니다. 1≤N≤3,000, 1≤x≤10⁹, 1≤k≤N이고 질의는 하나 이상입니다.",
    "질의마다 최소 두께를 출력하고 판이 비어 있으면 -1을 출력하세요.",
    "한 겹을 올릴 당시 그 아래까지의 최솟값도 함께 보관하세요.",
    "스택의 각 깊이에 그 깊이까지의 최솟값을 저장합니다. 위에서 제거하면 이전 최솟값이 다시 맨 위가 됩니다. 모든 겹은 최대 한 번씩 삽입·삭제되어 O(N)입니다.", glaze_min,
    "8\n1 8\n1 2\n1 9\n3 0\n2 2\n3 0\n2 7\n3 0", "2 8 -1",
    ["1\n3 0", "4\n1 2\n1 2\n2 1\n3 0", "5\n1 7\n1 3\n2 5\n1 10\n3 0"])


def changes(s):
    stack=[]
    pairs=distance=0
    for i,x in enumerate(ints(s)[1:]):
        while stack and stack[-1][0]<x:
            _,j=stack.pop()
            pairs+=1
            distance+=i-j
        stack.append((x,i))
    return pairs,distance


pack.add("bubble-rupture", "기포막을 깨는 다음 압력", "monotonic-stack", "팝을 일으킨 위치의 통계 누적",
    "압력 기록마다 막이 하나 생깁니다. 이후 자기 기록보다 압력이 엄격히 높은 첫 기록에서 막이 깨집니다. 끝까지 더 높은 기록을 만나지 못한 막은 통계에서 제외합니다.",
    "첫 줄에 N, 둘째 줄에 압력 N개가 주어집니다. 1≤N≤9,000이고 값은 0 이상 10⁸ 이하입니다.",
    "깨진 막 수와 각 막이 생긴 위치부터 깨진 위치까지 간격의 합을 출력하세요.",
    "같은 압력은 막을 깨지 않습니다.",
    "아직 깨지지 않은 막을 압력이 감소하는 스택에 보관합니다. 새 압력보다 작은 막을 꺼내며 현재 인덱스와 저장 인덱스의 차를 더합니다. O(N).", changes,
    "6\n4 4 2 3 8 1", "4 9",
    ["1\n0", "3\n2 2 2", "5\n5 1 2 3 4", array([0]*8000+[1])])


def winds(s):
    (_,k), a=matrix(s)
    lo,hi=deque(),deque()
    swings=0
    for i,x in enumerate(a):
        if lo and lo[0]<=i-k:
            lo.popleft()
        if hi and hi[0]<=i-k:
            hi.popleft()
        while lo and a[lo[-1]]>=x:
            lo.pop()
        while hi and a[hi[-1]]<=x:
            hi.pop()
        lo.append(i)
        hi.append(i)
        if i+1>=k:
            swings+=a[hi[0]]-a[lo[0]]
    return swings


def wind_oracle(s):
    (_,k),a=matrix(s)
    if len(a)>40:
        return None
    return sum(max(a[i:i+k])-min(a[i:i+k]) for i in range(len(a)-k+1))


pack.add("sail-stretch", "돛 시험 구간의 풍속 편차", "monotonic-deque sliding-window", "고정 창의 최소와 최대 동시 유지",
    "K회 연속 관측마다 최고 풍속에서 최저 풍속을 뺀 값을 편차로 적습니다. 가능한 모든 시작 위치에 대한 편차의 합을 구하세요.",
    "첫 줄에 N, K, 둘째 줄에 풍속 N개가 주어집니다. 1≤K≤N≤12,000, 0≤풍속≤10⁸입니다.",
    "모든 길이 K 구간의 편차 합을 출력하세요.",
    "최소 후보 덱과 최대 후보 덱의 앞이 현재 답입니다.",
    "값이 단조인 인덱스 덱 두 개를 유지합니다. 창 밖에 나간 후보는 앞에서, 새 값에 밀린 후보는 뒤에서 뺍니다. 각 위치를 덱마다 최대 한 번씩 넣고 꺼내므로 O(N).", winds,
    "6 3\n1 5 3 4 9 2", "19",
    ["1 1\n40", "4 4\n9 9 0 7", "5 1\n9 2 8 1 2", array([1,9]*4500,9000,4500)], oracle=wind_oracle)


def ribbon(s):
    lines=matrix(s)
    d=deque()
    offset=0
    reverse=False
    sum_total=0
    for op,x in lines[1:]:
        if op==1:
            (d.appendleft if reverse else d.append)(x-offset)
        elif op==2:
            offset+=x
        elif op==3:
            reverse=not reverse
        elif d:
            sum_total+=(d.pop() if reverse else d.popleft())+offset
    return sum_total, len(d)


pack.add("twisting-ribbon", "온도 눈금 리본의 뒤집기", "deque simulation", "방향 반전과 전체 덧셈을 모두 지연",
    "리본 끝에 온도 태그를 붙입니다. 기준 보정을 하면 현재 태그들의 온도가 같은 양만큼 바뀝니다. 리본을 뒤집으면 앞뒤가 바뀝니다. 앞쪽 태그를 떼었다면 그때의 온도를 장부에 적습니다. 없으면 아무것도 하지 않습니다.",
    "첫 줄에 명령 수 N, 다음 N줄에 1 x(현재 뒤에 온도 x 붙임), 2 d(달린 모든 태그에 d를 더함), 3 0(뒤집음), 4 0(현재 앞에서 제거)이 주어집니다. 1≤N≤2,000이며 x와 d의 절댓값은 10⁹ 이하입니다.",
    "떼어 낸 태그 온도의 총합과 남은 태그 수를 출력하세요.",
    "기준 보정 이전에 붙은 것과 이후에 붙은 것을 구별할 수 있도록 저장하세요.",
    "전체 덧셈 누적값을 보관해 x에서 그 누적값을 뺀 수를 저장합니다. 제거할 때 현재 누적을 더합니다. 방향은 불리언 값으로 유지합니다. 전체 O(N).", ribbon,
    "8\n1 5\n1 8\n2 4\n3 0\n4 0\n1 10\n2 -1\n4 0", "20 1",
    ["1\n4 0", "4\n2 -50\n1 3\n4 0\n3 0", "5\n1 1\n2 10\n1 3\n4 0\n4 0"])


def stencils(s):
    a=ints(s)[1:]
    increasing=[]
    decreasing=[]
    answer=0
    for i,x in enumerate(a):
        while increasing and a[increasing[-1]]>=x:
            increasing.pop()
        while decreasing and a[decreasing[-1]]<=x:
            decreasing.pop()
        j=increasing[-1] if increasing else -1
        k=decreasing[-1] if decreasing else -1
        if j!=-1 and k!=-1:
            answer+=i-max(j,k)
        increasing.append(i)
        decreasing.append(i)
    return answer


pack.add("stencil-witness", "판각 기록의 양쪽 증인", "monotonic-stack array", "두 종류의 엄격한 최근 조건 결합",
    "각 판각의 농도를 기록합니다. 현재보다 낮은 농도로 새긴 최근 기록과 현재보다 높은 농도로 새긴 최근 기록이 둘 다 있을 때만 증인 점수를 냅니다. 더 가까운 증인과 현재 사이의 위치 차이가 점수입니다.",
    "첫 줄에 기록 수 N, 둘째 줄에 농도 N개가 주어집니다. 1≤N≤10,000이고 농도는 0 이상 10⁸ 이하입니다.",
    "모든 판각의 증인 점수를 합해 출력하세요.",
    "가까운 작은 값과 가까운 큰 값은 서로 다른 스택에서 찾을 수 있습니다.",
    "현재와 같거나 큰 값을 하나의 스택에서 제거하고, 같거나 작은 값을 다른 스택에서 제거합니다. 둘의 맨 위 인덱스가 모두 있다면 더 큰 인덱스와의 간격을 더합니다. O(N).", stencils,
    "6\n4 1 7 4 4 6", "4",
    ["1\n0", "5\n1 2 3 4 5", "4\n5 1 3 3", array([5,1,5,2]*2400)])


def remount(s):
    q=deque()
    counts=Counter()
    out=[]
    for current,(k,v) in enumerate(matrix(s)[1:],1):
        while q and q[0][0]<k:
            counts[q.popleft()[1]]-=1
        while q and q[-1][1]>v:
            counts[q.pop()[1]]-=1
        q.append((current,v))
        counts[v]+=1
        lowest=q[0][1]
        out.append(f"{lowest} {counts[lowest]}")
    return "\n".join(out)


pack.add("rolling-splices", "타임라인의 점점 당기는 컷", "monotonic-deque sliding-window hash-map", "단조 경계에서 최솟값과 그 빈도 유지",
    "편집기가 장면을 끝에 붙일 때마다 재생 시작점도 지정합니다. 잘라 낸 앞부분을 되살릴 수 없어서 시작점은 오른쪽으로만 움직입니다. 현재 구간의 최저 밝기와 같은 최저 밝기를 가진 장면 수를 기록합니다.",
    "첫 줄에 장면 수 N, 다음 N줄에서 i번째 줄은 재생 시작점 L과 새 장면 밝기 V입니다. 1≤N≤3,000, 1≤L≤i, L은 비감소, 0≤V≤10⁸입니다.",
    "매 장면을 추가한 직후 최소 밝기와 그 밝기를 가진 장면 수를 한 줄에 출력하세요.",
    "밝기가 같은 후보는 가짓수를 세야 하므로 덱에 남깁니다.",
    "지난 시작점의 후보와 새 장면보다 밝은 후보를 덱 양끝에서 제거하고 빈도를 낮춥니다. 뒤에서 제거된 값이 다시 최저가 될 때까지는 그 자리보다 늦게 들어온 더 낮은 값이 같이 남으므로 복원할 필요가 없습니다. 평균 O(N).",
    remount, "5\n1 8\n1 4\n2 4\n3 9\n5 2", "8 1\n4 1\n4 2\n4 1\n2 1",
    ["1\n1 7", "4\n1 8\n2 8\n3 7\n4 6", "4\n1 7\n1 4\n1 2\n1 0", "2000\n"+"1 10\n"*2000])
