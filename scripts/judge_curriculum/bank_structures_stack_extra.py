"""Cross-structure exercises with mixed endpoint and history rules."""

from collections import deque

from .authoring import ints, matrix, rows
from .bank_structures_support import emit


def dock(mode,text,slow=False):
    (_,budget),*ops=matrix(text)
    lanes=[[] if slow else deque() for _ in range(2)]
    scores=[]
    for t,(op,v) in enumerate(ops,1):
        if op in (1,2):
            lanes[op-1].append((v,t))
            continue
        a,b=lanes
        if not a and not b:
            scores.append(0)
            continue
        if mode==0:
            selected=int(not a)
        elif mode==1:
            selected=int(not a or bool(b) and b[-1][0]<a[0][0])
        elif mode==2:
            selected=int(not a or bool(b) and t-b[-1][1]>=budget>t-a[0][1])
        elif mode==3:
            selected=int(not a or bool(b) and (abs(b[-1][0]-v),b[-1][1])<(abs(a[0][0]-v),a[0][1]))
        else:
            selected=int(not a or bool(b) and b[-1][0]%2==v%2 and a[0][0]%2!=v%2)
        q=lanes[selected]
        value,origin=(q.pop() if selected else q.pop(0) if slow else q.popleft())
        scores.append(value*(t-origin) if mode==3 else value)
    return [*scores,*map(len,lanes)]


def dock_input(rng):
    q=rng.randint(8,32)
    return rows([(rng.randint(1,3),rng.randint(-8,8)) for _ in range(q)],q,rng.randint(1,8))


def add_docks(pack):
    modes=[
        (1,"one-first-crane","양편 작업대의 지정 우선순위","왼쪽에 항목이 있으면 언제나 왼쪽, 아니면 오른쪽입니다."),
        (3,"lighter-crate-picker","교차 하역의 가벼운 쪽","선택할 수 있는 두 끝 중 값이 작은 쪽을 고릅니다. 같으면 왼쪽입니다."),
        (5,"priority-aging-slip","대기표의 시간 경보","오른쪽 후보만 C개 명령 이상 기다렸을 때만 오른쪽으로 바꾸고, 그 외에는 왼쪽입니다. 한쪽만 비어 있으면 다른 쪽을 씁니다."),
        (6,"ticket-distance-audit","두 통로의 목표 눈금 회수","두 끝 중 이번 번호 V와 값 차가 작은 후보를 고릅니다. 같으면 접수가 빨랐던 후보를 고릅니다."),
        (7,"dock-ink-parity","양방향 표식의 홀짝 우선","두 후보 중 오른쪽만 이번 번호 V와 홀짝이 같으면 오른쪽, 그 외에는 왼쪽입니다."),
    ]
    for i,(level,slug,title,rule) in enumerate(modes):
        score="꺼낸 값×(수거 명령 번호−접수 명령 번호)" if i==3 else "꺼낸 값"
        emit(pack,level,"bank-mixed-"+slug,title,"stack queue","두 끝 접근 방식과 우선순위",
             f"양쪽 작업대에 항목이 순서대로 들어옵니다. 수거에서 왼쪽 후보는 가장 일찍 접수된 항목, 오른쪽 후보는 가장 최근에 접수된 항목입니다. {rule} "
             "한쪽만 남아 있다면 그쪽에서 꺼냅니다.",
             "첫 줄에 Q,C가 주어집니다. 다음 Q줄에 1 X(왼쪽 접수), 2 X(오른쪽 접수), 3 V(수거)가 나옵니다. 1≤Q≤2,500, 1≤C≤Q, |X|와 |V|는 10⁸ 이하입니다.",
             f"수거마다 {score}을 출력하고, 양쪽이 비었으면 0입니다. 끝에 왼쪽과 오른쪽에 남은 개수를 출력하세요.",
             "왼쪽 접수 이력에서 볼 항목과 오른쪽 접수 이력에서 볼 항목은 반대쪽 끝에 있습니다.",
             "왼쪽을 FIFO 큐로, 오른쪽을 스택으로 관리합니다. 후보를 하나씩 읽어 우선순위를 결정하고 한쪽만 수정하면 명령마다 O(1)입니다.",
             lambda s,m=i:dock(m,s),lambda s,m=i:dock(m,s,True),dock_input,
             edges=("1 1\n3 0","4 1\n1 8\n2 8\n3 3\n3 3","6 2\n1 -8\n1 9\n2 9\n3 9\n3 -8\n3 7"))


def anchored(mode,text,slow=False):
    (n,k),a=matrix(text)
    outs=[]
    dq=deque()
    for i,v in enumerate(a):
        if mode==3:
            x=v-v%4
        elif mode==4:
            x=v-i
        elif mode==1:
            x=abs(v)
        else:
            x=v
        if slow:
            candidates=[j for j in range(max(0,i-k),i) if (j%2!=i%2 or mode!=2)]
            if mode==4:
                best=max(candidates,key=lambda j:(a[j]-j,j),default=None)
            elif mode==3:
                best=max(candidates,key=lambda j:(a[j]-a[j]%4,j),default=None)
            elif mode==1:
                best=min(candidates,key=lambda j:(abs(a[j]),-j),default=None)
            else:
                best=max(candidates,key=lambda j:(a[j],j),default=None)
        else:
            if i==0:
                groups=[deque(),deque()]
            line=groups[1-i%2] if mode==2 else dq
            while line and line[0][0]<i-k:
                line.popleft()
            best=line[0][0] if line else None
            line=groups[i%2] if mode==2 else dq
            while line and (line[-1][1]>=x if mode==1 else line[-1][1]<=x):
                line.pop()
            line.append((i,x))
        if best is None:
            outs.append(0)
        elif mode==0:
            outs.append(v-a[best])
        elif mode==1:
            outs.append(i-best)
        elif mode==2:
            outs.append(v-a[best])
        elif mode==3:
            outs.append((i-best)*(v-a[best]))
        else:
            outs.append(v-a[best]-(i-best))
    return outs


def anchor_input(rng):
    n=rng.randint(5,21)
    return rows([[rng.randint(-15,15) for _ in range(n)]],n,rng.randint(1,n))


def add_anchors(pack):
    modes=[
        (8,"stairwell-anchor-difference","층별 기록의 이전 최고 차","후보 값이 제일 큰 위치를 선택하고 현재 값에서 후보 값을 뺍니다."),
        (10,"stable-vibration-match","가장 잔잔한 진동의 거리","후보 값의 절댓값이 제일 작은 위치를 선택하고 그 위치와의 거리 차를 냅니다."),
        (12,"opposite-mast-gauge","반대 편 기둥의 최고 기록","현재 번호와 홀짝이 다른 후보만 남겨 값이 최대인 위치를 고릅니다. 현재 값에서 그 값을 뺍니다."),
        (15,"bucketed-slope-score","눈금 등급별 반동 거리","각 후보 값을 4로 나누어 내림한 등급이 최고인 위치를 고릅니다. (현재 값−고른 값)×두 위치의 거리를 냅니다."),
        (14,"numbered-spur-counters","번호로 감쇠하는 카운터","(값−번호)가 최대인 후보를 고릅니다. (현재 값−고른 값)에서 두 위치의 거리를 뺍니다."),
    ]
    for i,(level,slug,title,rule) in enumerate(modes):
        emit(pack,level,"bank-deque-"+slug,title,"monotonic-deque sliding-window","현재 위치를 빼고 이전 후보만 비교",
             f"각 위치 i에 대해 i−K 이상 i 미만의 유효한 번호를 후보로 봅니다. {rule} 우선순위가 같으면 현재에 가까운 후보를 고릅니다.",
             "첫 줄에 N,K, 둘째 줄에 1번부터 순서대로 부호 있는 값 N개가 나옵니다. 1≤K≤N≤3,000, |값|≤10⁶입니다.",
             "위치마다 결과를 순서대로 출력하세요. 후보가 없다면 0입니다.",
             "현재 위치는 지금 고를 수 있는 후보가 아니므로 조회한 뒤 넣습니다.",
             "후보의 우선순위가 유지되는 덱을 두고 창 밖을 앞에서 뺍니다. 뒤에서 밀리는 후보는 우선순위가 같은 것도 제거하면 더 새 후보가 우선합니다. "
             "번호 홀짝이 필요하면 후보 덱을 두 개로 나눕니다. O(N).",
             lambda s,m=i:anchored(m,s),lambda s,m=i:anchored(m,s,True) if ints(s)[0]<100 else None,anchor_input,
             edges=("1 1\n0","5 4\n-8 -8 8 8 -8","6 2\n-1 -4 -3 6 1 6"),
             stress=rows([[1,-4,6,0,6,-3]*450],2700,2000))
