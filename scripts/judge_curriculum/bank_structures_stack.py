"""Linear structure exercises with progressively richer state transitions."""

from collections import deque

from .authoring import BankPack, ints, matrix, rows
from .bank_structures_support import emit
from . import bank_structures_stack_advanced as advanced, bank_structures_stack_extra as extra


def values(rng, n, low=-7, high=12):
    return [rng.randint(low, high) for _ in range(n)]


def sequence(rng, lower=-7, upper=12):
    return rows([values(rng, n := rng.randint(5, 25), lower, upper)], n)


def raw_stream(resolve):
    def solve(text):
        stack = []
        for value in ints(text)[1:]:
            while stack:
                new = resolve(stack[-1], value)
                if new is False:
                    break
                stack.pop()
                if new is None:
                    break
                value = new
            else:
                stack.append(value)
                continue
            if new is False:
                stack.append(value)
        return stack_output(stack)

    def oracle(text):
        a = ints(text)[1:]
        i = 1
        while i < len(a):
            result = resolve(a[i-1], a[i])
            if result is False:
                i += 1
            else:
                a[i-1:i+1] = [] if result is None else [result]
                i = max(1, i-1)
        return stack_output(a)
    return solve, oracle


def stack_output(a):
    return [len(a), *a]


def add_streams(pack):
    programs = [
        ("redacted-pair", "점자함의 중복점 지우기", "같은 수 두 장",
         "두 장 모두를 즉시 빼냅니다.", lambda a,b: None if a==b else False),
        ("absorb-spark", "불씨보다 큰 방열 타일", "두 장의 부호는 다르고 위에 있던 수의 절댓값이 새 수 이상인 두 장",
         "두 장을 모두 없앱니다. 부호가 같거나 순서가 반대이면 그대로 둡니다.", lambda a,b: None if a*b<0 and abs(a)>=abs(b) else False),
        ("odd-rivets", "두 홀수 리벳의 재용접", "두 수가 모두 홀수인 두 장",
         "두 장을 하나로 합쳐 두 수의 합을 새 맨 위 수로 둡니다.", lambda a,b: a+b if a%2 and b%2 else False),
        ("lead-prism", "반대 극성 프리즘의 잔량", "곱이 음수인 두 장",
         "합이 0이면 모두 없앱니다. 그 외에는 그 합을 새 맨 위에 두고 다시 검사합니다.", lambda a,b: (a+b or None) if a*b<0 else False),
        ("equal-dial-merge", "같은 눈금의 파동 추첨기", "양수이고 눈금이 서로 같은 두 장",
         "두 장을 없애고 그 수보다 1 큰 장을 맨 위에 올립니다. 새 장 때문에 다시 반응할 수 있습니다.", lambda a,b: a+1 if a==b and a>0 else False),
    ]
    for level,(slug,title,predicate,effect,resolve) in enumerate(programs,1):
        solve, oracle = raw_stream(resolve)
        emit(pack, level, "bank-stack-"+slug, title, "stack simulation",
             "맨 위 두 항목의 국소 반응",
             f"{predicate}이 쌓인 장의 맨 위 두 자리를 차지하면 반응합니다. {effect} "
             "카드를 한 장씩 맨 위에 넣으며, 매번 맨 위 두 장에 반응이 일어나는 동안 먼저 정리한 후 다음 장을 넣습니다.",
             "첫 줄에 카드 수 N, 둘째 줄에 아래부터 넣을 정수 N개가 주어집니다. 1≤N≤3,000, 각 입력값의 절댓값은 20 이하입니다.",
             "남은 장 수에 이어 아래부터 위까지의 수를 공백으로 구분해 출력하세요.",
             "검사할 수 있는 장은 항상 현재 맨 위 두 장입니다.",
             "맨 위 두 장을 스택의 끝에서 비교합니다. 합치는 반응에 새로 생긴 값은 다시 맨 위의 비교 대상으로 쓰면 됩니다. 반응마다 장 수가 줄어 O(N)입니다.",
             solve, lambda text, test=oracle: None if ints(text)[0] > 200 else test(text),
             sequence, edges=("1\n0", "5\n0 0 0 0 0", "8\n1 1 2 2 3 -1 -2 -3"),
             stress=rows([[1, 1, 2, 2, -1, -3]*495],2970))


def journal(mode, text, replay=False):
    (_,c),*events = matrix(text)
    stack = []
    snapshots = []
    dropped = 0
    for op, x in events:
        if op == 1:
            old = sum(stack) if replay else total(stack)
            value = x
            if mode == 1 and old+x<0:
                dropped += 1
                continue
            if mode == 2 and len(stack)==c:
                dropped += 1
                continue
            if mode == 3 and stack:
                value += (stack[-1] if replay else stack[-1][0])
            if mode == 4 and stack:
                value -= abs(stack[-1] if replay else stack[-1][0])
            stack.append(value if replay else (value,old+value))
        else:
            k=x
            if mode==4 and k>len(stack):
                dropped += 1
            elif k:
                del stack[max(0,len(stack)-k):]
        snapshots.append(sum(stack) if replay else total(stack))
    return [len(stack), sum(stack) if replay else total(stack), dropped, max([0,*snapshots])]


def total(stack):
    return stack[-1][1] if stack else 0


def ledger_input(rng):
    n=rng.randint(8,26)
    return rows([(rng.choice((1,1,1,2)),rng.randint(0,5)) if i%4==0 else
                 (1,rng.randint(-7,9)) if i%4!=3 else (2,rng.randint(0,6)) for i in range(n)],
                n,rng.randint(1,8))


def add_ledgers(pack):
    modes = [
        ("failure-log-recall","계측 이력의 일괄 회수",
         "기재는 적힌 수를 맨 위에 넣습니다. 회수는 위에서부터 K개를 지우되 부족하면 전부 지웁니다."),
        ("stability-floor","음압 기록 제로선",
         "기재로 넣었을 때 남은 값들의 합이 음수이면 이번 기재만 거절합니다. 회수는 위에서부터 K개를 지우되 부족하면 전부 지웁니다. 회수로 합이 음수가 되는 상황은 허용합니다."),
        ("slot-cap-log","비상 수납대의 기록 상한",
         "장수 한도 C에 이미 닿았을 때의 기재는 거절합니다. 회수는 위에서 K개를 지우되 부족하면 전부 지웁니다."),
        ("cumulative-signature","연속 모형의 누적 서명",
         "기재는 주어진 수에 직전 맨 위 수를 더해 새 값으로 넣습니다. 비어 있으면 받은 수를 그대로 넣습니다. 회수는 위에서 K개를 지우되 부족하면 전부 지웁니다."),
        ("inspection-charge","복구 라벨의 정정 비용",
         "기재는 주어진 수에서 현재 맨 위 수의 절댓값을 뺀 새 값으로 넣습니다. 비면 받은 값 그대로입니다. K장보다 남은 장이 적으면 회수 전체를 거절합니다."),
    ]
    for idx,(slug,title,rule) in enumerate(modes):
        emit(pack, idx+1, "bank-stack-"+slug, title, "stack prefix-sum",
             "회수 전후의 기록 상태 복원", rule,
             "첫 줄에 명령 수 Q와 C가 주어집니다. 이어 Q줄에 1 X(기재), 2 K(회수)가 나옵니다. "
             "1≤Q≤3,000, 1≤C≤Q, |X|≤20, 0≤K≤Q입니다.",
             "남은 장수, 그 합, 거절한 명령 수, 관찰한 최대 합을 출력하세요. 처음의 합 0도 최대 후보입니다.",
             "스택 각 항목에 그 깊이까지의 합을 같이 적을 수 있습니다.",
             "값과 그 위치까지의 합을 같이 넣으면 뒤를 잘라 냈을 때 마지막 항목만 읽어 합을 복구합니다. "
             "실제로 지우는 항목마다 이전에 한 번은 삽입이 있었으므로 시간은 O(Q)입니다.",
             lambda s, mode=idx: journal(mode,s), lambda s, mode=idx: journal(mode,s,True),
             ledger_input, edges=("1 1\n2 1","2 1\n1 10\n1 -20","3 1\n1 8\n2 2\n1 0"))


def staging(mode, text, model=deque):
    (_, c), *ops = matrix(text)
    q = model()
    shipped = rejected = signature = 0
    for t,(op,x) in enumerate(ops,1):
        if op==1:
            if mode==2 and len(q)==c:
                rejected += 1
                continue
            q.append((x,t))
        elif not q:
            rejected += 1
        else:
            if mode==0:
                count=min(len(q),x)
                side=False
            elif mode==1:
                count=x if len(q)>=x else 0
                side=False
            elif mode==2:
                count=min(len(q),x)
                side=x%2==1
            elif mode==3:
                head=q[0][0]
                count=min(len(q),x+int(head>0))
                side=False
            else:
                count=min(len(q),x)
                side=q[0][0]<0
            if not count and x:
                rejected += 1
            for _ in range(count):
                if side:
                    v,at=q.pop()
                elif model is list:
                    v,at=q.pop(0)
                else:
                    v,at=q.popleft()
                shipped+=1
                signature+=v*(t-at+1) if mode>=3 else v
    return [shipped, rejected, signature, len(q)]


def queue_input(rng):
    n=rng.randint(8,26)
    c=rng.randint(1,min(9,n))
    return rows([(1,rng.randint(-6,10)) if rng.randrange(3) else (2,rng.randint(0,8))
                 for _ in range(n)],n,c)


def add_staging(pack):
    modes=[
        ("lunch-bay","도시락 검사대의 소량 반출","K개까지 앞에서 꺼내고, 부족하면 있는 만큼 꺼냅니다."),
        ("reel-pallet","필름 상자의 완전한 묶음","K개가 모두 있을 때만 앞에서 K개를 꺼냅니다. 부족하면 실패로 셉니다."),
        ("ferry-bollard","수문 양쪽의 결속 줄","한도 C만큼 이미 차면 새 항목을 넣지 않습니다. K가 홀수면 뒤에서, 짝수면 앞에서 있는 만큼 K개까지 꺼냅니다."),
        ("tag-weighted-dwell","소품 창구의 체류 점수","맨 앞 값이 양수이면 K+1개까지, 그 외에는 K개까지 앞에서 꺼냅니다."),
        ("snow-barrier-line","눈막이 창고의 출입 방향","맨 앞 값이 음수이면 뒤에서, 그 외에는 앞에서 K개까지 꺼냅니다. 방향은 요청 시작에 한 번만 정합니다."),
    ]
    for i,(slug,title,condition) in enumerate(modes):
        score="각 반출 점수는 그 값에 (반출 명령 번호−접수 명령 번호+1)을 곱합니다." if i>=3 else "각 반출 점수는 그 값입니다."
        emit(pack,i+1,"bank-queue-"+slug,title,"queue simulation" if i in (0,1,3) else "deque simulation",
             "접수 순서와 반출 방향을 구분",
             f"접수는 대기열 뒤에 붙습니다. 반출 요청이 오면 {condition} 빈 줄에서의 반출은 K가 0이어도 실패입니다. {score}",
             "첫 줄에 Q와 C, 다음 Q줄에 1 X(접수 값) 또는 2 K(반출 수)가 주어집니다. 명령 번호는 1부터 셉니다. 1≤Q≤3,000, 1≤C≤Q, |X|≤20, 0≤K≤Q입니다.",
             "꺼낸 개수, 실패한 요청 수, 반출 점수 합, 남은 개수를 출력하세요.",
             "항목의 값과 접수 시각을 한 쌍으로 보관합니다.",
             "필요한 방향을 결정해 큐나 덱에서 꺼냅니다. 한 항목은 최대 한 번 들어오고 한 번 나가므로 전체 O(Q)입니다.",
             lambda s,m=i: staging(m,s), lambda s,m=i: staging(m,s,list),queue_input,
             edges=("1 1\n2 0","3 1\n1 -6\n1 2\n2 2","3 2\n1 0\n2 0\n2 1"))


def deque_work(mode, text, model=deque):
    (_,cap),*ops=matrix(text)
    q=model()
    reads=[]
    def left():
        return q.pop(0) if model is list else q.popleft()
    def front(x):
        if model is list:
            q.insert(0,x)
        else:
            q.appendleft(x)
    for op,x in ops:
        if op<=2:
            if op==1:
                front(x)
            else:
                q.append(x)
            if mode in (2,4) and len(q)>cap:
                if mode==4:
                    if abs(q[0])>abs(q[-1]):
                        left()
                    else:
                        q.pop()
                elif op==1:
                    q.pop()
                else:
                    left()
        elif op==3:
            if not q:
                reads.append(0)
                continue
            if mode==0:
                reads.append(left())
            elif mode==1:
                reads.append(q.pop() if x%2 else left())
            elif mode==2:
                reads.append(q.pop() if q[0]>q[-1] else left())
            elif mode==3:
                front(q.pop())
                reads.append(q[0])
            else:
                reads.append(q[0]+q[-1] if len(q)>1 else q[0])
    return [*reads, len(q), *q]


def deque_input(rng):
    q=rng.randint(8,26)
    seq=[(1,rng.randint(-5,10)),(3,1)]
    seq.extend((rng.choice((1,2,3)),rng.randint(-7,10)) for _ in range(q-2))
    return rows(seq,q,rng.randint(1,5))


def add_deque(pack):
    modes=[
        ("two-slot-unload","조각 공방의 양쪽 투입구","수거는 앞을 꺼냅니다."),
        ("forked-sleigh","번호가 고르는 썰매 출구","수거 값이 홀수면 뒤, 짝수면 앞에서 꺼냅니다."),
        ("cached-cassette","카세트 벨트의 작은 끝","C개를 초과한 투입에서는 넣은 쪽과 반대 끝을 제거합니다. 수거는 양 끝 값을 비교해 작은 쪽을 꺼내고, 같으면 앞입니다."),
        ("carousel-label","순환 고리의 첫 표식","수거 대신 뒤의 항목을 앞으로 옮기고 새 앞의 값을 적습니다."),
        ("minimal-ends","진열선의 무거운 가장자리","C개를 초과하면 양 끝 절댓값이 큰 쪽을 없애고 같으면 뒤를 없앱니다. 조회에서는 두 끝의 합을 적되 하나만 남았으면 그 값만 적습니다. 조회는 상태를 바꾸지 않습니다."),
    ]
    for i,(slug,title,rule) in enumerate(modes):
        emit(pack,i+1,"bank-deque-"+slug,title,"deque simulation","앞뒤에 다른 규칙 적용",
             "항목을 넣는 입구가 앞과 뒤에 하나씩 있으며 지정된 끝으로 바로 보냅니다. "+rule,
             "첫 줄에 Q,C, 다음 Q줄에 명령과 정수가 나옵니다. 1은 앞 삽입, 2는 뒤 삽입, 3은 수거 또는 조회입니다. 1≤Q≤3,000, 1≤C≤Q, |정수|≤20입니다.",
             "명령 3 결과를 순서대로 적고 마지막에 남은 수와 앞부터 남은 값을 이어 출력하세요. 빈 덱의 명령 3 결과는 0입니다.",
             "어느 끝에서 접근할지 매 명령마다 정합니다.",
             "양 끝 삽입과 제거를 모두 지원하는 덱을 사용합니다. 제거 판단에는 많아도 양 끝 값만 필요하고 질의당 O(1)입니다.",
             lambda s,m=i:deque_work(m,s), lambda s,m=i:deque_work(m,s,list),deque_input,
             edges=("1 1\n3 0","4 1\n2 2\n1 -3\n3 2\n3 1","3 2\n1 -9\n2 9\n3 1"))


def inspected(mode,text,slow=False):
    (_,h),*ops=matrix(text)
    stack=[]
    score=peak=denied=0
    for t,(op,k) in enumerate(ops,1):
        if op==1:
            stack.append((k,t))
            if mode==3 and len(stack)>h:
                denied+=1
                stack.pop()
            peak=max(peak,max((len(stack),0)))
            continue
        if not stack:
            denied+=1
            continue
        v, entered=stack[-1]
        wait=t-entered
        accept=(v==k if mode==0 else v%h==k%h if mode==1 else abs(v-k)<=h and wait<=h
                if mode==2 else k>=v if mode==3 else k>=v and wait%h==0)
        if accept:
            if slow:
                del stack[len(stack)-1:]
            else:
                stack.pop()
            score += (v-k)*wait if mode==4 else wait
        else:
            denied+=1
    return [denied,peak,score,len(stack)]


def inspected_oracle(mode,text):
    (_,h),*ops=matrix(text)
    open_tasks={}
    peak=denied=score=0
    for t,(op,k) in enumerate(ops,1):
        if op==1:
            if mode==3 and len(open_tasks)==h:
                denied+=1
            else:
                open_tasks[t]=k
            peak=max(peak,len(open_tasks))
        elif open_tasks:
            last=max(open_tasks)
            v=open_tasks[last]
            length=t-last
            pass_checks=((v==k),(v-k)%h==0,abs(v-k)<=h and length<=h,k>=v,k>=v and length%h==0)
            if pass_checks[mode]:
                del open_tasks[last]
                score+=length*(v-k) if mode==4 else length
            else:
                denied+=1
        else:
            denied+=1
    return [denied,peak,score,len(open_tasks)]


def check_input(rng):
    q=rng.randint(10,34)
    return rows([(rng.choice((1,1,2)),rng.randint(-8,9)) for _ in range(q)],q,rng.randint(1,6))


def add_inspections(pack):
    modes=[
        ("clean-stencil-cover","판화 검수표의 맞물린 원본","마감 표식은 맨 위에 열린 작업 번호와 정확히 같아야 합니다."),
        ("residue-thread","실타래 송장의 잔여 기호","마감 번호와 최근에 열린 번호를 H로 나눈 나머지가 같아야 합니다."),
        ("finish-before-humidity","습도 창이 닫히기 전의 작업","번호 차의 절댓값과 경과 명령 수가 각각 H 이하여야 마감합니다."),
        ("limited-mold-nesting","겹쳐 넣는 주물 검사판","동시 작업 수가 H에 닿으면 새 작업을 열지 않습니다. 마감 번호는 열린 번호 이상이어야 합니다."),
        ("periodic-crate-review","보관함의 원형 점검표","마감 번호가 열린 번호 이상이고 경과 명령 수가 H의 배수일 때만 닫습니다."),
    ]
    for i,(slug,title,condition) in enumerate(modes):
        score="닫힌 작업마다 (열림 번호−마감 번호)×경과 명령 수를 더합니다." if i==4 else "닫힌 작업마다 경과 명령 수를 더합니다."
        emit(pack,6+i,"bank-stack-"+slug,title,"stack simulation","유효 조건과 최근 열린 작업의 이력",
             f"작업은 이어서 열 수 있고 마감 요청은 가장 최근에 열린 미완료 작업 하나만 검사합니다. {condition} {score} "
             "열린 작업이 없거나 조건에 안 맞는 마감은 상태를 유지하고 실패로 셉니다. 제한으로 열지 못한 요청도 실패입니다.",
             "첫 줄에 Q와 H, 다음 Q줄에 1 X(열기) 또는 2 X(마감)가 주어집니다. 1≤Q≤2,500, 1≤H≤Q, |X|≤100입니다. 경과 명령 수는 두 명령 번호 차입니다.",
             "실패 수, 최대 동시 진행 수, 점수 합, 남은 작업 수를 출력하세요.",
             "열린 순서와 열린 명령 번호를 한 쌍으로 기억하세요.",
             "스택의 끝에서 최근 열린 작업을 조회하고 조건을 검사합니다. 성공할 때만 제거하며 관측 최대를 갱신합니다. O(Q)입니다.",
             lambda s,m=i:inspected(m,s),lambda s,m=i:inspected_oracle(m,s),check_input,
             edges=("1 1\n2 0","3 3\n1 6\n1 4\n2 6","4 1\n1 5\n2 5\n1 2\n2 3"))


def transfer(mode,text,model=deque):
    (_, c), *ops=matrix(text)
    waiting=model()
    ready=model()
    total=moved=rejected=0
    def take(q):
        return q.pop(0) if model is list else q.popleft()
    for t,(op,v) in enumerate(ops,1):
        if op==1:
            waiting.append((v,t))
        elif op==2:
            count=min(len(waiting),v)
            if mode==2:
                count=min(count,c-len(ready))
            if mode==3 and waiting and t-waiting[0][1]<c:
                count=0
            if mode==4 and waiting and waiting[0][0]%2==1:
                count=min(count,c)
            for _ in range(count):
                value,at=take(waiting)
                ready.append((value,t if mode==1 else at))
                moved+=1
        elif ready:
            value,at=take(ready)
            if mode==4 and value<0:
                waiting.append((value+abs(v),t))
            else:
                total+=value*(t-at) if mode in (1,3) else value
        else:
            rejected+=1
    return [moved,rejected,total,len(waiting),len(ready)]


def conveyor(rng):
    q=rng.randint(10,32)
    pairs=[]
    for _ in range(q):
        op=rng.choice((1,1,2,3))
        v=rng.randint(-6,8) if op==1 else rng.randint(0,7)
        pairs.append((op,v))
    return rows(pairs,q,rng.randint(1,4))


def add_transfers(pack):
    modes=[
        ("staged-newspaper","신문 묶음의 분리 배출","대기 줄에서 최대 K개를 준비 줄로 옮깁니다. 배출한 항목의 값이 점수입니다."),
        ("gift-wrap-clock","포장대의 체류 시간","대기 줄에서 최대 K개를 준비 줄로 옮깁니다. 배출 점수는 값×(배출 번호−이동 번호)입니다."),
        ("limited-ready-ramp","남는 칸만 쓰는 출고 경사로","대기 줄에서 최대 K개를 움직이되 준비 줄 한도 C를 넘지 않습니다. 배출한 항목의 값이 점수입니다."),
        ("tempering-hold","도자기 숙성대의 첫 검사","대기 줄의 맨 앞이 접수된 뒤 C개 명령 이상 지났을 때만 최대 K개를 나이와 관계없이 옮깁니다. 배출 점수는 값×(배출 번호−접수 번호)입니다."),
        ("looping-print-rejects","재교정되는 음수 인쇄표","대기 줄의 맨 앞 값이 홀수이면 한도 K와 C 중 작은 수만큼 옮기고, 짝수이면 K개까지 옮깁니다. 배출 시 음수 항목은 값에 명령의 V를 더해 새 항목으로 대기 줄 뒤에 다시 넣으며 점수 0입니다. 그 외에는 배출 값이 점수입니다."),
    ]
    for i,(slug,title,condition) in enumerate(modes):
        emit(pack,6+i,"bank-queue-"+slug,title,"queue simulation","두 대기열 사이의 상태 갱신",
             f"대기 줄과 준비 줄을 운영합니다. 모든 삽입은 뒤에, 꺼내기는 앞에서 합니다. {condition} 옮기는 도중 대기 줄이 비면 중지합니다.",
             "첫 줄에 Q와 C, 이어 Q줄에 1 X(대기 접수), 2 K(이동), 3 V(준비 줄에서 하나 배출)가 주어집니다. "
             "명령 번호는 1부터입니다. 1≤Q≤1,500, 1≤C≤Q, |X|≤100, 0≤K≤Q, 0≤V≤100입니다.",
             "옮긴 횟수, 빈 준비 줄에서 배출을 요청한 횟수, 점수 합, 대기 수와 준비 수를 출력하세요.",
             "준비 줄에서 읽는 순서는 대기 시점과 다를 수 있지만 각 이동은 앞에서 하나씩입니다.",
             "두 큐를 두고 이동과 배출 시 항목의 값과 타임스탬프를 갱신합니다. 시간은 실제 이동 수 M에 대해 O(Q+M)입니다.",
             lambda s,m=i:transfer(m,s),lambda s,m=i:transfer(m,s,list),conveyor,
             edges=("1 1\n3 0","4 1\n1 -2\n2 1\n3 4\n3 0","6 2\n1 8\n1 -5\n2 2\n3 0\n2 2\n3 3"))


def nearest_records(kind,text,slow=False):
    (n,d),a=matrix(text)
    right=kind in (2,4)
    indices=range(n-1,-1,-1) if right else range(n)
    def blockers(i,j):
        return (a[j]<a[i] if kind in (0,3) else a[j]>=a[i] if kind==1 else a[j]>a[i] if kind==2 else a[j]<=a[i])
    stack=[]
    output=[0]*n
    for i in indices:
        if slow:
            prev=range(i+1,n) if right else range(i-1,-1,-1)
            match=next((j for j in prev if blockers(i,j)),None)
        else:
            while stack and not blockers(i,stack[-1]):
                stack.pop()
            match=stack[-1] if stack else None
            stack.append(i)
        if match is not None and (kind<=2 or abs(match-i)<=d):
            output[i]=abs(match-i)
    return output


def indexed_input(rng):
    n=rng.randint(6,30)
    return rows([values(rng,n,0,12)],n,rng.randint(1,n))


def add_nearest(pack):
    modes=[
        ("lighter-incision","목판의 더 얕은 선","왼쪽에서 가장 가까운 엄격히 작은 값"),
        ("roof-bearing","이전 버팀대의 하중 표시","왼쪽에서 가장 가까운 크거나 같은 값"),
        ("spark-rise","오른쪽을 지나는 높은 불꽃","오른쪽에서 가장 가까운 엄격히 큰 값"),
        ("local-lamp-safety","옆 등불의 낮은 목격점","왼쪽 D칸 안에서 가장 가까운 엄격히 작은 값"),
        ("local-signal-return","근거리 되돌림 표지","오른쪽 D칸 안에서 가장 가까운 작거나 같은 값"),
    ]
    for i,(slug,title,condition) in enumerate(modes):
        emit(pack,6+i,"bank-deque-"+slug,title,"monotonic-stack array","비교 방향과 동률 조건으로 이전 후보 제거",
             f"각 눈금에는 값이 하나씩 있습니다. 눈금마다 {condition}을 찾습니다. 후보가 있으면 그 눈금과의 번호 차를 기록합니다.",
             "첫 줄에 N,D, 둘째 줄에 번호 1부터의 음이 아닌 값 N개가 주어집니다. 1≤D≤N≤4,000, 값은 10⁸ 이하입니다.",
             "눈금마다 번호 차를 입력 순서대로 출력하세요. 후보가 없으면 0입니다.",
             "필요한 방향의 끝에서 시작해 더 가까운 값에 눌리는 후보부터 버리세요.",
             "하나의 단조 스택에 인덱스를 넣으며 요구 부등식에 맞지 않는 값을 제거합니다. "
             "남은 맨 위가 가장 가깝습니다. 거리 한도가 있는 경우에는 맨 위의 거리만 확인합니다. O(N).",
             lambda s,m=i:nearest_records(m,s),lambda s,m=i:nearest_records(m,s,True) if ints(s)[0]<100 else None,indexed_input,
             edges=("1 1\n6","5 1\n5 5 5 5 5","6 3\n0 4 2 8 1 8"),
             stress=rows([[i%11 for i in range(3000)]],3000,2))


def windows(mode,text,slow=False):
    (n,radius),*data=matrix(text)
    qmin=deque()
    qmax=deque()
    base=0
    out=[]
    for i,(t,v) in enumerate(data):
        while data[base][0]<t-radius:
            base+=1
        if slow:
            vals=[item[1] for item in data[base:i+1]]
            bottom,top=min(vals),max(vals)
        else:
            while qmin and qmin[0]<base:
                qmin.popleft()
            while qmax and qmax[0]<base:
                qmax.popleft()
            while qmin and data[qmin[-1]][1]>=v:
                qmin.pop()
            while qmax and data[qmax[-1]][1]<=v:
                qmax.pop()
            qmin.append(i)
            qmax.append(i)
            bottom=data[qmin[0]][1]
            top=data[qmax[0]][1]
        out.append((bottom if mode==0 else top-bottom if mode==1 else v-bottom
                    if mode==2 else top+bottom+2*(i-base+1) if mode==3
                    else max(top-v,v-bottom)))
    return out


def window_input(rng):
    n=rng.randint(7,23)
    ts=sorted(values(rng,n,0,30))
    return rows(list(zip(ts,values(rng,n))),n,rng.randint(0,8))


def add_windows(pack):
    modes=[
        ("glaze-min-record","습기 기록기의 최저 시료","최저값"),
        ("sound-window-span","종소리 구간의 진폭","최고와 최저의 차"),
        ("flow-above-minimum","현재 수로의 최저점 비교","현재값에서 최저값을 뺀 값"),
        ("group-center-cost","충전 구역의 조정 점수","최고값과 최저값의 합에 기록 개수의 두 배를 더한 값"),
        ("swing-both-sides","양방향 진동 안전거리","현재값에서 최저값까지 거리와 현재값에서 최고값까지 거리 중 큰 값"),
    ]
    for i,(slug,title,metric) in enumerate(modes):
        emit(pack,6+i,"bank-deque-"+slug,title,"monotonic-deque sliding-window","시간 기준 창의 경계와 극값",
             f"시간 t의 기록을 받고 나면 그때까지 받은 기록 중 [t−D,t]에 찍힌 기록으로 {metric}을 계산합니다. 같은 시각에는 들어온 순서대로 한 건씩 처리합니다.",
             "첫 줄에 N,D, 다음 N줄에 시간과 값이 주어집니다. 1≤N≤3,000, 0≤D,시간≤10⁸, |값|≤10⁸입니다. 시각은 비감소합니다.",
             "매 기록의 결과를 공백으로 구분해 출력하세요.",
             "같은 시각의 다음 기록은 이번 창에 아직 없습니다.",
             "시각이 지난 인덱스를 덱 앞에서 버리고, 새 값으로 대체되는 뒤의 후보를 제거합니다. "
             "증가 덱 앞에 최저, 감소 덱 앞에 최고가 남습니다. 원본 윈도우 시작점으로 개수를 알아낼 수 있습니다. O(N).",
             lambda s,m=i:windows(m,s),lambda s,m=i:windows(m,s,True) if ints(s)[0]<100 else None,window_input,
             edges=("1 0\n0 6","3 0\n1 8\n1 -3\n2 1","4 2\n1 -2\n3 1\n3 1\n5 7"),
             stress=rows([(i,i%9) for i in range(2200)],2200,2000))


def build():
    pack=BankPack("stack-queue")
    for family in (add_streams,add_ledgers,add_staging,add_deque,add_inspections,add_transfers,
                   add_nearest,add_windows,advanced.add_spans,advanced.add_lazy,advanced.add_cargo,
                   advanced.add_lineage,extra.add_docks,extra.add_anchors):
        family(pack)
    return pack.problems
