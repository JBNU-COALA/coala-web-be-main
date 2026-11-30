"""Advanced text problems with automata, prefix links, and lexicographic indexes."""

from collections import deque
from functools import cache

from .authoring import rows
from .bank_structures_support import emit
from .bank_structures_text_middle import pi_table, word


def alarm(mode,text,slow=False):
    n,*all_lines=text.splitlines()
    t=all_lines[-1]
    pats=[(w,int(v)) for w,v in map(str.split,all_lines[:-1])]
    stats=[]
    if slow:
        for end in range(len(t)):
            hits=[(len(p),v) for p,v in pats if t[:end+1].endswith(p)]
            sizes=[k for k,v in hits]
            stats.append((len(hits),sum(v for k,v in hits),min(sizes,default=0),max(sizes,default=0)))
    else:
        go=[{}]
        fails=[0]
        nodes=[(0,0,0,0)]
        for p,w in pats:
            at=0
            for c in p:
                nx=go[at].get(c)
                if nx is None:
                    nx=len(go)
                    go[at][c]=nx
                    go.append({})
                    fails.append(0)
                    nodes.append((0,0,0,0))
                at=nx
            a,b,_,_=nodes[at]
            nodes[at]=(a+1,b+w,len(p),len(p))
        q=deque(go[0].values())
        while q:
            at=q.popleft()
            link=fails[at]
            a,b,l,r=nodes[at]
            ac,bc,lc,rc=nodes[link]
            nodes[at]=(a+ac,b+bc,min(l,lc) if l and lc else max(l,lc),max(r,rc))
            for c,nx in go[at].items():
                f=link
                while f and c not in go[f]:
                    f=fails[f]
                fails[nx]=go[f].get(c,0)
                q.append(nx)
        at=0
        for c in t:
            while at and c not in go[at]:
                at=fails[at]
            at=go[at].get(c,0)
            stats.append(nodes[at])
    if mode==0: return [sum(c for c,_,_,_ in stats),sum(w for _,w,_,_ in stats)]
    if mode==1: return sum(y-x for _,_,x,y in stats)
    if mode==2: return sum(w*(-1 if i%2==0 else 1) for i,(_,w,_,_) in enumerate(stats))
    if mode==4: return sum(x!=y for _,_,x,y in stats),sum(w for _,w,x,y in stats if x!=y)
    if slow:
        marks=set()
        for i,(_,_,_,length) in enumerate(stats):
            marks.update(range(i-length+1,i+1))
        return len(marks)
    diff=[0]*(len(t)+1)
    for i,(_,_,_,length) in enumerate(stats):
        if length:
            diff[i-length+1]+=1
            diff[i+1]-=1
    total=active=0
    for x in diff[:-1]:
        active+=x
        total+=active>0
    return total


def alarm_input(rng):
    p=word(rng,1,6)
    stock=[(word(rng,1,6),rng.randint(-7,9)) for _ in range(rng.randint(4,16))]
    stock.extend([(p,1),(p[-1],-3)])
    return rows([*stock,word(rng,14,50)+p],len(stock))


def add_alarms(pack):
    modes=[
        ("weighted-finish-cues","공명 신호의 가중 종료점","나타난 모든 일치의 수와 가중치 총합을 출력하세요."),
        ("multi-lapel-length","겹쳐 끝난 두 길이의 간격","각 끝 위치에서 가장 긴 일치와 가장 짧은 일치의 길이 차를 더합니다. 그 위치에서 일치가 없으면 0을 더합니다. 총합을 출력하세요."),
        ("alternating-end-audit","홀짝 줄의 경보 가중치","각 일치의 끝 번호가 짝수면 그 가중치를 더하고 홀수면 그 가중치를 뺍니다. 총합을 출력하세요."),
        ("multiple-lamp-coverage","경보 음영이 차지한 칸","하나 이상의 일치가 덮는 원문 위치의 수를 출력하세요."),
        ("mixed-length-gate","서로 다른 길이가 닫힌 출입구","서로 다른 두 길이 이상의 일치가 끝난 위치의 수와 그 위치에서 끝난 모든 일치 가중치의 합을 출력하세요."),
    ]
    for i,(slug,title,out) in enumerate(modes):
        emit(pack,11+i,"bank-text-"+slug,title,"aho-corasick trie","실패 링크에서 접미 패턴의 통계를 누적",
             "교정하려는 원문에 경보 문구들이 나타납니다. 연속해서 완전히 일치할 때만 경보가 됩니다. "
             f"겹친 구간도 놓치지 않으며 같은 문구를 가진 다른 경보 행은 별개입니다. 끝 위치는 1부터입니다. {out}",
             "첫 줄에 문구 수 P, 이어 P줄에 문구와 부호 있는 가중치, 마지막 줄에 원문이 나옵니다. 1≤P≤500, 문구 길이는 1 이상 15 이하, 원문 길이는 1 이상 12,000 이하, |가중치|≤10⁶입니다. 사용하는 글자는 소문자입니다.",
             "규칙에 따라 집계값을 공백으로 구분해 출력하세요.","현재 트라이 상태에서 일치하는 더 짧은 접미 문구도 합쳐야 합니다.",
             "아호 코라식의 실패 링크를 너비 순서로 계산하고 링크를 따라 이미 집계된 패턴 수, 합과 길이 경계를 합칩니다. "
             "덮인 위치만 세는 문제에서는 각 끝에서 최장 문구 구간으로 차분 갱신합니다. 입력 길이에 선형입니다.",
             lambda s,m=i:alarm(m,s),lambda s,m=i:alarm(m,s,True) if len(s)<160 else None,alarm_input,
             edges=("1\nz -4\nzzzz","4\na 1\naa -2\na 3\naaa 4\naaaaa","2\nab 3\ncd 4\nccccc"),
             stress="4\na 1\naa -9\naaaaa 5\nab 5\n"+"aaaaab"*1600)


def suffixes(t):
    order=list(range(len(t)))
    rank=list(map(ord,t))
    k=1
    n=len(t)
    while k<n:
        def key(i):
            return rank[i],rank[i+k] if i+k<n else -1
        order.sort(key=key)
        new=[0]*n
        for a,b in zip(order,order[1:]):
            new[b]=new[a]+(key(a)!=key(b))
        rank=new
        if rank[order[-1]]==n-1:
            break
        k*=2
    order_of=[0]*n
    for j,i in enumerate(order):
        order_of[i]=j
    prev=[0]*n
    carry=0
    for i in range(n):
        j=order_of[i]
        if j:
            k=order[j-1]
            while i+carry<n and k+carry<n and t[i+carry]==t[k+carry]:
                carry+=1
            prev[j]=carry
            carry=max(0,carry-1)
        else:
            carry=0
    return order,prev


def subwords(mode,text,slow=False):
    t,k=text.split()
    k=int(k)
    n=len(t)
    if mode in (0,1,2,4):
        a=lambda i:i%2==0
        b=lambda i:i%2==1
    else:
        a=lambda i:i<n//2
        b=lambda i:i>=n//2
    low=k if mode in (1,3) else 1
    high=k if mode==4 else n
    if slow:
        def member(valid):
            return {t[i:i+j] for i in range(n) if valid(i) for j in range(low,min(n-i,high)+1)}
        return len(member(a)) if mode==0 else len(member(b)) if mode==1 else len(member(a)&member(b))
    order,lcp=suffixes(t)
    def member(valid):
        count=0
        used=False
        overlap=n
        for i,common in zip(order,lcp):
            overlap=min(overlap,common)
            if valid(i):
                count+=max(0,min(n-i,high)-max(low-1,overlap if used else 0))
                used=True
                overlap=n
        return count
    if mode==0: return member(a)
    if mode==1: return member(b)
    return member(a)+member(b)-member(lambda _:True)


def suffix_input(rng):
    t=word(rng,8,25)
    return f"{t}\n{rng.randint(1,len(t))}"


def add_suffixes(pack):
    modes=[
        ("odd-slot-subword-library","홀수 홈에서 출발하는 조각","홀수 번호에서 시작하는 서로 다른 비어 있지 않은 부분 문자열"),
        ("long-even-inlays","짝수 홈의 긴 각인","짝수 번호에서 시작하는 길이가 K 이상인 서로 다른 부분 문자열"),
        ("shared-rail-word-pieces","두 인쇄 레일 모두에서 나온 조각","홀수 시작 위치와 짝수 시작 위치에 모두 등장하는 서로 다른 비어 있지 않은 부분 문자열"),
        ("half-start-coincidence","접힌 원고 양쪽의 큰 공통 조각","앞쪽 floor(N/2)개 위치 중 하나와 나머지 뒷쪽 위치 중 하나에서 각각 시작하는 길이 K 이상의 서로 다른 부분 문자열"),
        ("short-pairs-across-rails","두 줄에 나란히 걸리는 짧은 글귀","홀수 위치와 짝수 위치 모두에 등장하며 길이가 K 이하인 서로 다른 비어 있지 않은 부분 문자열"),
    ]
    for i,(slug,title,scope) in enumerate(modes):
        emit(pack,11+i,"bank-text-"+slug,title,"suffix-array string-parsing","선택한 시작점의 접미사를 정렬하고 새 접두사 계산",
             f"문자열 하나에서 {scope}을 모읍니다. 시작점은 첫 글자부터 1번입니다. 위치가 달라도 내용이 같으면 하나로 봅니다.",
             "첫 줄에 길이 N인 소문자 문자열, 둘째 줄에 K가 나옵니다. 1≤N≤3,500, 1≤K≤N입니다.",
             "조건에 맞는 서로 다른 부분 문자열 수를 출력하세요.",
             "두 접미사 사이에서 겹치는 앞부분은 두 번 셀 필요가 없습니다.",
             "접미사 배열과 이웃 공통 접두사 길이(LCP)를 만듭니다. 허용된 시작점만 골랐을 때 이웃하게 된 두 접미사의 LCP는 원 배열 사이 구간의 LCP 최솟값입니다. "
             "앞선 접미사에 없는 새 접두사 길이만 셉니다. 두 집합에 모두 있는 문자열은 두 수의 합에서 합집합 수를 빼면 됩니다. 배증 정렬로 O(N log²N).",
             lambda s,m=i:subwords(m,s),lambda s,m=i:subwords(m,s,True) if len(s)<65 else None,suffix_input,
             edges=("x\n1","aaaaaa\n3","abacaba\n4","baaaaac\n7"),
             stress="abac"*800+"\n200")


def paragraphs(mode,text,slow=False):
    n,*parts=text.splitlines()
    line=parts[-1]
    vocab=[(w,int(c),int(g)) for w,c,g in map(str.split,parts[:-1])]
    mod=1000000007
    huge=10**18
    graph=[]
    root={}
    for w,c,g in vocab:
        node=root
        for ch in w:
            node=node.setdefault(ch,{})
        node.setdefault(None,[]).append((len(w),c,g))
    for i in range(len(line)):
        if slow:
            graph.append([(len(w),c,g) for w,c,g in vocab if line.startswith(w,i)])
        else:
            hits=[]
            node=root
            for ch in line[i:i+12]:
                node=node.get(ch)
                if node is None:
                    break
                hits.extend(node.get(None,()))
            graph.append(hits)
    def base():
        return (0,1)
    def settle(plans):
        best,ways=huge,0
        for cost,count in plans:
            if mode in (0,2,4):
                ways=(ways+count)%mod
                if count: best=0
            elif cost<best:
                best,ways=cost,count
            elif cost==best:
                ways=(ways+count)%mod
        return best,ways
    def optional(plans,previous):
        for length,c,g,data in plans:
            if mode==2 and previous==g:
                continue
            if mode==4 and previous>=0 and previous!=g:
                continue
            cost,ways=data
            if cost!=huge:
                yield cost+(c if mode==1 else 1),ways
    if slow:
        @cache
        def dp(i,prev):
            if i==len(line):
                return base()
            return settle(optional(((length,c,g,dp(i+length,g)) for length,c,g in graph[i]),prev))
        best,ways=dp(0,-1)
    else:
        dp=[[(huge,0)]*3 for _ in line]+[[base()]*3]
        for i in range(len(line)-1,-1,-1):
            for prev in (-1,0,1):
                dp[i][prev]=settle(optional(((length,c,g,dp[i+length][g]) for length,c,g in graph[i]),prev))
        best,ways=dp[0][-1]
    if mode in (0,2,4): return ways
    if mode==1: return -1 if best==huge else best
    return [-1,0] if best==huge else [best,ways]


def segment_input(rng):
    vocab=[(word(rng,1,7),rng.randint(-6,10),rng.randrange(2)) for _ in range(rng.randint(4,14))]
    line="".join(rng.choice(vocab)[0] for _ in range(rng.randint(2,6)))
    return rows([*vocab,line],len(vocab))


def add_paragraphs(pack):
    modes=[
        ("decode-rag-editions","원고 조각의 연결 방법","제약 없이 등록 조각을 이어 붙이는 경우의 수를 출력하세요."),
        ("cheapest-typographic-plan","낡은 활동지의 복원 단가","이어 붙인 등록 조각의 비용 합의 최솟값을 출력하세요. 불가능하면 -1입니다."),
        ("opposed-ink-bands","검정·빨강 밴드의 교대 복원","연이어 쓰는 두 조각의 밴드 번호가 서로 다른 경우의 수를 출력하세요."),
        ("shortest-restoration-cuts","가장 적은 조각으로 복원한 대장","사용할 조각 수의 최솟값과 그 수만큼 쓸 때 가능한 경우의 수를 출력하세요. 불가능하면 -1 0입니다."),
        ("exclusive-ink-continuation","한 밴드로만 이어 붙이는 악보","선택한 등록 조각들의 밴드 번호가 처음부터 끝까지 모두 같은 경우의 수를 출력하세요."),
    ]
    for i,(slug,title,out) in enumerate(modes):
        emit(pack,11+i,"bank-text-"+slug,title,"trie dynamic-programming","일치한 단어를 경계로 다음 상태 갱신",
             f"등록된 조각들을 앞에서부터 이어 붙여 목표 문자열 전체를 빈칸 없이 만듭니다. 등록 행은 서로 다른 것으로 취급하며 한 행을 여러 번 쓸 수 있습니다. {out}",
             "첫 줄에 N, 다음 N줄에 조각, 부호 있는 비용, 밴드 번호(0 또는 1)가 나오고 마지막 줄에 목표 문자열이 나옵니다. "
             "1≤N≤300, 조각 길이는 1 이상 12 이하, 목표 길이는 1 이상 2,000 이하, |비용|≤10⁶입니다. 문자열은 소문자입니다.",
             "규칙에 따른 결과를 출력하세요. 경우의 수는 1,000,000,007로 나눈 나머지입니다.",
             "현재 위치에서 붙일 수 있는 조각 목록을 트라이로 찾을 수 있습니다.",
             "목표 위치마다 트라이를 따라가며 일치한 조각의 다음 위치를 구합니다. 뒤부터 동적 계획법을 적용합니다. "
             "밴드 조건이 있을 때 직전 밴드에 따라 허용 전이를 분리하고, 최적 조각 수가 같을 때만 경우의 수를 합칩니다.",
             lambda s,m=i:paragraphs(m,s),lambda s,m=i:paragraphs(m,s,True) if len(s)<280 else None,segment_input,
             edges=("1\nz -7 1\nzzz","3\na 2 0\na 3 1\naa 1 0\naaaa","2\na 2 0\nb 1 1\nx"),
             stress="5\na 2 0\naa 1 1\naa -1 0\naaa 4 0\naaaa 4 1\n"+"a"*1800)
