"""Intermediate exercises for prefix matching and word statistics."""

from collections import Counter, defaultdict

from .authoring import rows
from .bank_structures_support import emit


def word(rng, lo=1, hi=6, alphabet="abc"):
    return "".join(rng.choices(alphabet,k=rng.randint(lo,hi)))


def pi_table(t):
    pi=[0]*len(t)
    for i,c in enumerate(t[1:],1):
        j=pi[i-1]
        while j and t[j]!=c:
            j=pi[j-1]
        pi[i]=j+(t[j]==c)
    return pi


def occurrences(t,p):
    pi=pi_table(p)
    state=0
    out=[]
    for i,c in enumerate(t):
        while state and p[state]!=c:
            state=pi[state-1]
        state+=p[state]==c
        if state==len(p):
            out.append(i+1-len(p))
            state=pi[state-1]
    return out


def match_metric(mode,s,slow=False):
    p,t=s.split()
    hits=[i for i in range(len(t)) if t.startswith(p,i)] if slow else occurrences(t,p)
    k=len(p)
    if mode==0: return [len(hits), hits[-1]+1 if hits else 0]
    if mode==1: return sum(hits[i]+k>hits[i+1] for i in range(len(hits)-1))
    if mode==2:
        return union_measure(hits,k)
    if mode==3:
        if slow:
            best=[0]*(len(hits)+1)
            for i,start in enumerate(hits):
                best[i+1]=max(best[i],1+max((best[j+1] for j in range(i) if hits[j]+k<=start),default=0))
            return best[-1]
        count=end=0
        for start in hits:
            if start>=end:
                count+=1
                end=start+k
        return count
    return sum((i+1)%2==0 for i in hits),sum((i+1+k-1)%2==0 for i in hits)


def union_measure(hits,k):
    total=0
    end=0
    for i in hits:
        total+=i+k-max(i,end)
        end=i+k
    return total


def match_input(rng):
    p=word(rng,1,7)
    t=word(rng,14,50)
    if rng.randrange(2):
        t=t[:5]+p+t[5:]+p+p
    return f"{p}\n{t}"


def add_matches(pack):
    modes=[
        ("ocean-trace-last-return","마지막 연안 신호의 위치","모든 일치 횟수와 가장 마지막 일치의 시작 번호를 출력하세요. 일치가 없으면 0 0입니다."),
        ("overlapping-ink-strikes","겹쳐 찍힌 인장의 연결 횟수","일치 위치를 시작 번호순으로 정렬할 때, 이웃한 두 일치 구간이 한 칸 이상 겹치는 곳의 수를 출력하세요."),
        ("shelter-text-coverage","그늘 표식의 총 덮인 칸","일치 구간들의 합집합이 차지하는 칸 수를 출력하세요. 같은 칸이 여러 구간에 들어 있어도 한 번만 셉니다."),
        ("separate-reflection-blinks","떨어져 보인 반사 신호","서로 겹치지 않도록 일치 구간을 최대한 많이 골랐을 때 그 개수를 출력하세요. 앞 구간의 마지막 다음 칸에서 새 구간이 시작하는 것은 허용합니다."),
        ("parity-inspection-ends","양끝 홀짝이 갈리는 검사표","짝수 위치에서 시작한 일치 수와 짝수 위치에서 끝난 일치 수를 출력하세요. 위치는 1부터입니다."),
    ]
    for i,(slug,title,out) in enumerate(modes):
        emit(pack,6+i,"bank-text-"+slug,title,"kmp string-parsing","겹칠 수 있는 일치 구간의 위치 활용",
             f"짧은 검사 문구가 긴 원문에 연속해서 나타나는 위치를 모두 찾습니다. 이미 일치한 구간과 겹치는 시작 위치도 검사합니다. {out}",
             "첫 줄에 검사 문구, 둘째 줄에 원문이 나옵니다. 각각 길이 1 이상 2,000 이하, 길이 1 이상 10,000 이하인 소문자 문자열입니다.",
             "규칙에 따른 계산 결과를 공백으로 구분해 출력하세요.","일치 뒤에 상태를 0으로만 되돌리면 겹친 일치를 놓칠 수 있습니다.",
             "문구의 접두사와 접미사가 같은 길이를 전처리한 뒤 원문을 한 번 진행합니다. 발견한 위치는 정렬되어 있으므로 이웃 관계나 합집합 길이도 선형으로 계산합니다. 서로 안 겹치게 많이 고를 때는 남은 구간 중 가장 빨리 끝나는 것을 선택합니다. O(N+M).",
             lambda s,m=i:match_metric(m,s),lambda s,m=i:match_metric(m,s,True) if len(s)<200 else None,match_input,
             edges=("a\nb","aa\naaaaa","ab\nababab","abcd\nabc"),
             stress="a"*1500+"\n"+"a"*9000)


def prefix_records(mode,s,slow=False):
    lines=s.splitlines()
    n,q=map(int,lines[0].split())
    stock=lines[1:1+n]
    prefs=[{}]
    sizes=[0]
    lengths=[0]
    first=[0]
    latest=[0]
    finishes=[0]
    def insert(t,index):
        at=0
        for c in t:
            nxt=prefs[at].get(c)
            if nxt is None:
                nxt=len(prefs)
                prefs[at][c]=nxt
                prefs.append({})
                sizes.append(0)
                lengths.append(0)
                first.append(0)
                latest.append(0)
                finishes.append(0)
            at=nxt
            sizes[at]+=1
            lengths[at]+=len(t)
            if first[at]==0:
                first[at]=index
            latest[at]=index
        finishes[at]+=1
    if not slow:
        for i,t in enumerate(stock,1):
            insert(t[::-1] if mode in (1,3) else t,i)
    out=[]
    for t in lines[1+n:]:
        if slow:
            ids=[i for i,x in enumerate(stock) if (x.endswith(t) if mode in (1,3) else x.startswith(t))]
            if mode in (0,1): out.append(len(ids))
            elif mode==2: out.append(sum(len(stock[i])-len(t) for i in ids))
            elif mode==3: out.extend([ids[0]+1,ids[-1]+1] if ids else [0,0])
            else:
                extensions={stock[i][len(t)] for i in ids if len(stock[i])>len(t)}
                out.extend([len(extensions),sum(len(stock[i])==len(t) for i in ids)])
        else:
            at=0
            for c in reversed(t) if mode in (1,3) else t:
                at=prefs[at].get(c,-1)
                if at<0:
                    break
            if at<0:
                out.extend((0,0) if mode in (3,4) else (0,))
            elif mode in (0,1): out.append(sizes[at])
            elif mode==2: out.append(lengths[at]-sizes[at]*len(t))
            elif mode==3: out.extend((first[at],latest[at]))
            else: out.extend((len(prefs[at]),finishes[at]))
    return out


def prefix_input(rng):
    n,q=rng.randint(6,15),rng.randint(4,12)
    words=[word(rng,1,8) for _ in range(n)]
    queries=[]
    for _ in range(q):
        base=rng.choice(words)
        queries.append(rng.choice([word(rng,1,4),base[:rng.randint(1,len(base))],base[-rng.randint(1,len(base)):]]))
    return rows([*words,*queries],n,q)


def add_prefixes(pack):
    modes=[
        ("greenhouse-prefix-labels","발아표의 같은 앞꼬리","질의가 맨 앞에 오는 등록어의 수를 출력하세요."),
        ("suffix-storage-count","뒷줄 표찰의 보관 수","질의를 맨 뒤에 두는 등록어의 수를 출력하세요."),
        ("post-engraving-length","각인 이후 이어진 길이","질의로 시작하는 등록어에서 질의 부분을 뺀 길이를 합해 출력하세요."),
        ("suffix-registration-span","뒷부분이 같은 최초·최후 봉인","질의로 끝나는 등록어들의 첫 등록 번호와 마지막 등록 번호를 출력하세요. 없으면 0 0입니다."),
        ("prefix-branch-types","분류표의 다음 글자 갈래","질의로 시작하는 등록어 중 질의 바로 다음에 올 수 있는 서로 다른 글자 수와 질의와 정확히 같은 등록어 수를 출력하세요."),
    ]
    for i,(slug,title,out) in enumerate(modes):
        emit(pack,6+i,"bank-text-"+slug,title,"trie string-parsing","접두·접미 분기에서 필요한 집계 유지",
             f"등록어 대장에 단어가 도착 순으로 기록되어 있습니다. 첫 번호는 1이고 내용이 같아도 등록 행은 독립입니다. 각 질의의 검색 범위와 처리 방법은 다음과 같습니다. {out}",
             "첫 줄에 N,Q, 다음 N줄에 등록어, 이어 Q줄에 질의 단어가 나옵니다. 1≤N,Q≤500이며 단어는 길이 1 이상 20 이하의 소문자입니다.",
             "각 질의 결과를 순서대로 공백으로 구분해 출력하세요.",
             "뒷부분이 필요할 때는 글자의 순서를 뒤집으면 앞부분 문제가 됩니다.",
             "등록어를 트라이에 넣으며 방문한 노드에 그 단어의 정보를 누적합니다. 질의로 걸어간 끝 노드가 후보 집합을 나타냅니다. "
             "필요한 경우 노드에서 전체 등록 번호 범위나 길이 합, 끝나는 횟수와 자식 수를 보관할 수 있습니다.",
             lambda s,m=i:prefix_records(m,s),lambda s,m=i:prefix_records(m,s,True),prefix_input,
             edges=("1 1\na\na","3 2\na\nab\nba\na\nb","4 3\nabc\nabc\nabd\nabc\nab\nabc\nbb"))


def charges(mode,s,slow):
    t=s.strip()
    translate=(
        lambda c: 1 if c=="a" else -1 if c=="b" else 0,
        lambda c: 1 if c in "ac" else -1,
        lambda c: (1,0) if c=="a" else (0,1) if c=="b" else (-1,-1),
        lambda c: (1,0) if c=="a" else (0,1) if c=="b" else (0,0),
        lambda c: 2 if c=="c" else -1,
    )[mode]
    n=len(t)
    count=0
    best=0
    if slow:
        for i in range(n):
            f=Counter()
            for j in range(i,n):
                f[t[j]]+=1
                cond=(f["a"]==f["b"] if mode==0 else f["a"]+f["c"]==f["b"]
                      if mode==1 else f["a"]==f["b"]==f["c"] if mode==2
                      else f["a"]%2==f["b"]%2==0 if mode==3
                      else 2*f["c"]==f["a"]+f["b"])
                if cond:
                    count+=1
                    best=max(best,j-i+1)
    else:
        state=(0,0) if mode in (2,3) else 0
        table=Counter({state:1})
        first={state:0}
        for i,c in enumerate(t,1):
            d=translate(c)
            if mode in (2,3):
                state=tuple(x+y for x,y in zip(state,d))
                if mode==3: state=tuple(x%2 for x in state)
            else:
                state+=d
            count+=table[state]
            table[state]+=1
            first.setdefault(state,i)
            best=max(best,i-first[state])
    return [count,best]


def add_charges(pack):
    modes=[
        ("balanced-ink-ports","같은 급액 횟수의 잉크 띠","a 횟수와 b 횟수가 같아야 합니다. c는 이 조건에 영향을 주지 않습니다."),
        ("double-port-ratio","두 포트와 한 후속 밸브","a와 c의 횟수 합이 b 횟수와 같아야 합니다."),
        ("three-letter-settlement","삼색 표시의 균등 구간","a,b,c 세 글자의 횟수가 모두 같아야 합니다."),
        ("paired-trace-tokens","모두 짝으로 남은 추적 토큰","a와 b 각각의 횟수가 모두 짝수여야 합니다. c는 자유입니다."),
        ("carbon-offset-statistics","탄소 보정의 두 배 표시","c 횟수의 두 배가 a와 b의 횟수 합과 같아야 합니다."),
    ]
    for i,(slug,title,rule) in enumerate(modes):
        emit(pack,6+i,"bank-text-"+slug,title,"hash-map prefix-sum","접두 상태의 차를 이용한 구간 집계",
             f"연속한 측정 기록이 주어집니다. 하나 이상의 기록을 연속으로 선택해 정산합니다. {rule}",
             "길이 1 이상 12,000 이하의 문자열이 한 줄에 나옵니다. 각 글자는 a,b,c 중 하나입니다.",
             "유효한 구간 수와 가장 긴 유효 구간의 길이를 출력하세요. 없으면 0 0입니다.",
             "두 접두부의 상태가 같으면 그 중간 구간에서 상태 변화가 상쇄됩니다.",
             "각 글자를 가중치나 벡터 한 칸으로 바꿔 접두 상태를 누적합니다. 홀짝 조건은 좌표별 나머지를 저장합니다. "
             "같은 상태의 이전 출현 수를 더하고 가장 처음 출현한 위치로 최대 길이를 구합니다. 기대 O(N).",
             lambda s,m=i:charges(m,s,False),lambda s,m=i:charges(m,s,True) if len(s)<80 else None,
             lambda rng:word(rng,8,47),edges=("c","aabbcc","abababa"),stress="abccab"*1700)


def z_table(t):
    z=[0]*len(t)
    z[0]=len(t)
    left=right=0
    for i in range(1,len(t)):
        if i<right:
            z[i]=min(right-i,z[i-left])
        while i+z[i]<len(t) and t[z[i]]==t[i+z[i]]:
            z[i]+=1
        if i+z[i]>right:
            left,right=i,i+z[i]
    return z


def align(mode,s,slow=False):
    p,t,k=s.split()
    k=int(k)
    if slow:
        scores=[]
        for i in range(len(t)):
            count=0
            for a,b in zip(p,t[i:]):
                if a!=b: break
                count+=1
            scores.append(count)
    else:
        scores=z_table(p+"#"+t)[len(p)+1:]
    n=len(scores)
    if mode==0: return [max(scores),scores.index(max(scores))+1]
    if mode==1: return sum(x>=k for x in scores)
    if mode==2: return sum(min(x,k) for x in scores)
    if mode==3: return sum(x>=k and x==n-i for i,x in enumerate(scores))
    return sum(x>=k for i,x in enumerate(scores) if (i+1)%2==1), sum(x>=k for i,x in enumerate(scores) if (i+1)%2==0)


def alignment_input(rng):
    p=word(rng,2,9)
    t=word(rng,8,30)+p[:rng.randint(1,len(p))]
    return f"{p}\n{t}\n{rng.randint(1,len(p))}"


def add_alignments(pack):
    modes=[
        ("reference-motif-farthest","원본 도장의 가장 긴 맞물림","최대 일치 길이와 그 길이를 얻는 가장 작은 시작 번호를 출력하세요."),
        ("stencil-threshold-engrave","몰드가 견디는 중첩 두께","K 이상인 일치 길이를 얻는 시작점 수를 출력하세요."),
        ("capped-motif-credit","중첩 보상의 상한선","각 시작점에서 일치 길이와 K 중 작은 수를 얻습니다. 총점을 출력하세요."),
        ("full-tail-fastening","남은 꼬리까지 단단히 붙는 곳","일치가 원문 끝까지 끊기지 않고 그 길이가 K 이상인 시작점 수를 출력하세요."),
        ("odd-even-fit-compare","홀짝 인쇄 줄의 중첩 검사","일치 길이가 K 이상인 시작점 중 홀수 시작점 수와 짝수 시작점 수를 차례대로 출력하세요."),
    ]
    for i,(slug,title,out) in enumerate(modes):
        emit(pack,6+i,"bank-text-"+slug,title,"z-function string-parsing","모든 시작 좌표의 접두 일치 길이",
             "원문의 각 1부터 센 위치에서 원본 조각을 대 봅니다. 그 자리부터 두 글자가 같은 동안만 일치 길이를 늘립니다. "
             f"첫 불일치나 어느 한쪽의 끝에서 멈춥니다. {out}",
             "첫 줄에 원본 조각 P, 둘째 줄에 원문 T, 셋째 줄에 K가 나옵니다. P와 T는 길이 1 이상 7,000 이하의 소문자 문자열이며 1≤K≤|P|입니다.",
             "규칙에 따른 계산 결과를 공백으로 구분해 출력하세요.","두 문자열을 소문자가 아닌 구분자 하나로 연결하면 Z 배열을 사용할 수 있습니다.",
             "P와 T 사이에 입력에 없는 구분자를 넣습니다. Z 배열에서 T에 해당하는 값이 각 위치의 접두 일치 길이입니다. 그 길이들에 요구 조건을 적용합니다. O(|P|+|T|).",
             lambda s,m=i:align(m,s),lambda s,m=i:align(m,s,True) if len(s)<100 else None,alignment_input,
             edges=("a\nb\n1","aaa\naaaaaa\n2","ba\nababa\n1"),
             stress="a"*6000+"\n"+"a"*5500+"\n1234")
