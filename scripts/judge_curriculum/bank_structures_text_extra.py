"""Border-link queries and cross-checkable text grammar variants."""

from .authoring import rows
from .bank_structures_support import emit
from .bank_structures_text_middle import pi_table, word, z_table


def borders(mode,text,slow=False):
    t,count,*lines=text.splitlines()
    n=len(t)
    results=[]
    if not slow:
        direct=[0,*pi_table(t)]
        height=[0]*(n+1)
        total=[0]*(n+1)
        for i,b in enumerate(direct[1:],1):
            height[i]=height[b]+1
            total[i]=total[b]+i
        steps=[direct]
        for _ in range(n.bit_length()-1):
            previous=steps[-1]
            steps.append([previous[previous[i]] for i in range(n+1)])
        def climb(a,k):
            if k>=height[a]:
                return 0
            for bit,jump in enumerate(steps):
                if (k>>bit)&1:
                    a=jump[a]
            return a
    for row in lines:
        end,k=map(int,row.split())
        if slow:
            prefix=t[:end]
            chain=[i for i in range(end-1,0,-1) if prefix.startswith(prefix[-i:])]
            if mode==0: result=chain[k-1] if 1<=k<=len(chain) else 0
            elif mode==1: result=max((v for v in chain if v<=k),default=0)
            elif mode==2: result=sum(v>=k for v in chain)
            elif mode==3: result=sum(v for v in chain if v<=k)
            else: result=sum(chain[:k])
        else:
            start=direct[end]
            if mode==0:
                result=climb(start,k-1)
            elif mode==4:
                result=total[start]-total[climb(start,k)]
            else:
                upper=start
                def valid(value):
                    return value>k if mode in (1,3) else value>=k
                if valid(upper):
                    for jump in reversed(steps):
                        if valid(jump[upper]):
                            upper=jump[upper]
                    upper=direct[upper]
                if mode==1: result=upper
                elif mode==2: result=height[start]-height[upper]
                else: result=total[upper]
        results.append(result)
    return results


def border_input(rng):
    t=word(rng,10,55)
    q=rng.randint(6,16)
    return t+"\n"+rows([(rng.randint(1,len(t)),rng.randint(1,len(t))) for _ in range(q)])


def add_borders(pack):
    modes=[
        ("ranked-border-hinge","중첩 고리대의 지정 순번","공통 가장자리 길이들을 큰 순서로 모았을 때 K번째 길이를 출력하세요. 없으면 0입니다."),
        ("limited-width-overlap","금속 틀에 맞는 최대 접합부","K 이하의 가장 긴 공통 가장자리 길이를 출력하세요. 없으면 0입니다."),
        ("strong-border-count","기준 이상 접합부의 개수","K 이상인 공통 가장자리 길이 수를 출력하세요."),
        ("short-edge-sum","짧은 접합부의 전체 폭","K 이하 공통 가장자리 길이의 합을 출력하세요."),
        ("retained-edge-meter","긴 가장자리부터 모은 측정 합","길이가 큰 순으로 최대 K개의 공통 가장자리를 골라 길이 합을 출력하세요. 모자라면 있는 것을 모두 쓰고, 하나도 없으면 0입니다."),
    ]
    stress="a"*2200+"\n420\n"+"\n".join(f"{2200-i} {i+1}" for i in range(420))
    for i,(slug,title,out) in enumerate(modes):
        emit(pack,11+i,"bank-text-"+slug,title,"kmp binary-lifting","실패 링크의 조상을 조건에 맞게 찾기",
             "문자열 앞에서 L개를 잘라 놓고 봅니다. 그 조각에서 길이가 1 이상 L 미만인 맨 앞부분과 맨 뒷부분이 같으면 공통 가장자리라고 합니다. "
             f"길이가 다른 가장자리는 개별 후보입니다. 두 부분은 겹쳐도 됩니다. {out}",
             "첫 줄에 길이 N인 소문자 문자열, 둘째 줄에 Q, 이후 Q줄에 L,K가 나옵니다. 1≤N≤3,000, 1≤Q≤700, 1≤L≤N, 1≤K≤N입니다.",
             "질의 결과를 순서대로 공백으로 구분해 출력하세요.",
             "가장 긴 고유 가장자리의 가장자리도 원래 조각의 가장자리입니다.",
             "접두 함수에서 각 접두부의 바로 아래 후보 길이를 얻습니다. 길이가 내려가는 연결을 이진 리프팅으로 건너가며 순번이나 경계를 찾습니다. "
             "길이 합과 깊이를 미리 계산하면 두 노드의 차로 여러 후보를 한꺼번에 집계합니다. O((N+Q) log N).",
             lambda s,m=i:borders(m,s),lambda s,m=i:borders(m,s,True) if len(s)<400 else None,border_input,
             edges=("a\n2\n1 1\n1 1","aaaaaaa\n4\n7 2\n7 7\n4 1\n1 1","abcab\n3\n5 1\n5 2\n4 2"),stress=stress)


def frame_words(mode,text,slow=False):
    _,*lines=text.splitlines()
    candidates=[tuple(row.split()) for row in lines]
    def metric(i,a,b):
        if mode==0:
            return a==b[::-1]
        if mode==1:
            return len(a)==len(b) and all(x!=y for x,y in zip(a,b))
        if mode==2:
            return len(a)==len(b) and sum(x!=y for x,y in zip(a,b))==1
        if mode==3:
            return a.count(b[0])==b.count(a[0])
        return sorted(set(a))==sorted(set(b)) and len(a)%2!=len(b)%2
    hits=[]
    for i,(a,b) in enumerate(candidates,1):
        if slow:
            match=metric(i,a,b)
        elif mode==0:
            match=len(a)==len(b) and all(a[j]==b[-j-1] for j in range(len(a)))
        elif mode in (1,2):
            match=len(a)==len(b) and sum(x==y for x,y in zip(a,b))==(0 if mode==1 else len(a)-1)
        elif mode==3:
            match=sum(x==b[0] for x in a)==sum(y==a[0] for y in b)
        else:
            match=set(a)==set(b) and (len(a)+len(b))%2==1
        if match:
            hits.append(i)
    return [len(hits),*hits]


def frame_input(rng):
    result=[]
    for _ in range(rng.randint(8,22)):
        a=word(rng,1,10)
        if rng.randrange(3)==0:
            b=a[::-1]
        elif rng.randrange(3)==0:
            b=a[:-1]+rng.choice("abc")
        else:
            b=word(rng,1,10)
        result.append((a,b))
    return rows(result)


def add_frames(pack):
    modes=[
        (1,"proofed-letter-reflection","되비친 조각의 대조판","두 번째 조각을 뒤집으면 첫 조각과 완전히 같습니다."),
        (2,"no-shared-columns","모두 다른 글자 칸의 필름","두 조각 길이가 같고 같은 번호의 글자가 한 곳도 같지 않습니다."),
        (3,"single-letter-printer-defect","한 칸짜리 타자 결함","두 조각 길이가 같고 글자가 다른 칸이 정확히 하나입니다."),
        (4,"reciprocal-head-letters","서로의 머리글자를 세는 교환표","첫 조각 안의 두 번째 머리글자 수와 두 번째 조각 안의 첫 번째 머리글자 수가 같습니다."),
        (5,"same-alphabet-different-length-parity","글자 종류를 맞춘 어긋난 판면","두 조각에 들어 있는 글자 종류 집합은 같고 길이의 홀짝은 서로 다릅니다."),
    ]
    for i,(level,slug,title,rule) in enumerate(modes):
        emit(pack,level,"bank-text-"+slug,title,"hash-set string-parsing",
             "문자열의 관계를 위치나 집합으로 해석",
             f"인쇄소의 교정 행에는 두 조각이 나란히 놓입니다. 한 행이 통과하려면 다음 조건을 만족해야 합니다. {rule}",
             "첫 줄에 Q, 이어 Q줄에 소문자 단어 두 개가 나옵니다. 1≤Q≤1,500이며 각 단어 길이는 1 이상 20 이하입니다.",
             "통과한 행 수를 쓰고 이어서 통과한 행 번호를 입력 순서대로 출력하세요. 첫 행은 1번입니다.",
             "다른 길이를 가진 두 단어에도 조건을 잘 적용하세요.",
             "각 행을 독립 처리합니다. 위치 대조는 주어진 방향으로 읽고, 집합 조건은 글자의 존재 여부만 기록합니다. 총 시간은 전체 단어 길이에 비례합니다.",
             lambda s,m=i:frame_words(m,s),lambda s,m=i:frame_words(m,s,True),frame_input,
             edges=("1\nz z","4\nabc cba\nabc vbc\nabc cccc\naabaa aa","3\nxyyx yx\nx y\nabab bba"))


def near_motif(mode,text,slow=False):
    p,t=text.split()
    n=len(t)
    m=len(p)
    if not slow:
        front=z_table(p+"#"+t)[m+1:]
        back=z_table(p[::-1]+"#"+t[::-1])[m+1:]
    out=[]
    for start in range(n-m+1):
        if slow:
            diff=[j for j,b in enumerate(p) if t[start+j]!=b]
            left,right=(diff[0],m-1-diff[-1]) if diff else (m,m)
        else:
            left=front[start]
            right=back[n-start-m]
        if mode==0:
            valid=left+right>=m-1
        elif mode==1:
            valid=left<m and left+right>=m-1
        elif mode==2:
            valid=left<m and left+right>=m-1 and left%2==0
        elif mode==3:
            valid=left==m or left+right>=m-2
        else:
            valid=left+right>=m-1 and (left==m or t[start+left]<p[left])
        if valid:
            out.append(start+1)
    return [len(out),*out]


def motif_input(rng):
    p=word(rng,1,9)
    return f"{p}\n{word(rng,14,40)}{p}{p[:-1]}a"


def add_near(pack):
    modes=[
        (6,"tolerant-focus-gate","한 칸을 허용하는 초점판","서로 다른 칸이 최대 하나인 구간"),
        (7,"exactly-one-missed-bell","정확히 한 음이 틀린 악보","서로 다른 칸이 정확히 하나인 구간"),
        (8,"odd-position-typo-audit","홀수 칸에만 허용된 오자","서로 다른 칸이 정확히 하나이고 그 칸이 구간 안에서 1부터 홀수 번호인 구간"),
        (9,"contiguous-two-corrections","붙은 두 글자의 필름 보정","모두 같거나 서로 다른 칸들이 한 칸 또는 서로 이웃한 두 칸 안에 모인 구간"),
        (10,"lower-type-restoration","작은 활자로만 틀린 교정선","모두 같거나 다른 칸이 정확히 하나이고 그 칸의 원문 글자가 기준 글자보다 사전순으로 작은 구간"),
    ]
    for i,(level,slug,title,rule) in enumerate(modes):
        emit(pack,level,"bank-text-"+slug,title,"z-function string-parsing","양쪽에서 맞는 길이로 불일치 범위를 압축",
             f"원문의 모든 길이 |P|짜리 연속 구간을 기준 조각 P와 대조합니다. 통과할 수 있는 곳은 {rule}입니다.",
             "첫 줄에 기준 조각 P, 둘째 줄에 원문 T가 나옵니다. 둘 다 소문자로 이루어지며 1≤|P|,|T|≤7,000입니다.",
             "통과한 구간 수를 먼저, 이어 각 구간의 1부터 센 시작 번호를 오름차순으로 출력하세요.",
             "틀린 부분의 맨 왼쪽과 맨 오른쪽만 알면 적용할 수 있는 규칙입니다.",
             "정방향 Z 배열로 일치하는 접두 길이, 뒤집은 문자열의 Z 배열로 일치하는 접미 길이를 얻습니다. "
             "두 값이 충분한지와 첫 불일치의 번호 또는 글자를 확인합니다. O(|P|+|T|).",
             lambda s,m=i:near_motif(m,s),lambda s,m=i:near_motif(m,s,True) if len(s)<140 else None,
             motif_input,edges=("z\na","a\nzazz","ab\nb","aba\naaaabacbc"),
             stress="a"*1500+"\n"+"a"*5000)
