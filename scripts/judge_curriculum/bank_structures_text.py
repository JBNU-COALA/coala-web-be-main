"""Text exercises on grouping, indexes, matching, and language decomposition."""

from collections import Counter, defaultdict, deque

from .authoring import BankPack, rows
from .bank_structures_support import emit
from . import bank_structures_text_advanced as advanced
from . import bank_structures_text_extra as extra
from . import bank_structures_text_middle as middle


def word(rng, low=1, high=6, alphabet="abcdn"):
    return "".join(rng.choices(alphabet, k=rng.randint(low, high)))


def sig(mode,s):
    if mode in (0,1):
        return s
    if mode==2:
        return min(s,s[::-1])
    if mode==3:
        return tuple((ord(c)-ord(s[0]))%26 for c in s)
    return tuple(sorted(Counter(s).values()))


def pair_qualify(mode,a,b):
    return (a==b if mode==0 else a!=b if mode==1 else (a+b)%2==0 if mode==2
            else b>=a if mode==3 else (a+b)%4==0)


def pair_table(mode,text,slow):
    items=[(s,int(t)) for s,t in (part.split() for part in text.splitlines()[1:])]
    if slow:
        return sum(
            sig(mode,s)==sig(mode,t) and pair_qualify(mode,a,b)
            for i,(s,a) in enumerate(items) for t,b in items[i+1:]
        )
    table=defaultdict(lambda:[0]*8)
    count=0
    for s,b in items:
        old=table[sig(mode,s)]
        count+=sum(amount for a,amount in enumerate(old) if pair_qualify(mode,a,b))
        old[b]+=1
    return count


def pair_input(rng):
    pool=[word(rng) for _ in range(4)]
    n=rng.randint(7,26)
    return rows([(rng.choice(pool),rng.randrange(8)) for _ in range(n)])


def add_pairs(pack):
    variants=[
        ("shared-seal-tray","같은 건조판에 놓인 봉인","문자열과 숫자 표식이 모두 같습니다."),
        ("different-shelf-seals","다른 선반의 포장 대조","문자열은 같지만 숫자 표식이 달라야 합니다."),
        ("mirrored-passports","거울 여권의 자리 짝 맞추기","문자열을 그대로 읽거나 뒤집어 맞출 수 있고 두 표식의 합이 짝수여야 합니다."),
        ("ascending-wheel-codes","문자 바퀴의 등차 이동","두 문자열의 모든 글자에 같은 이동량을 적용해 일치시킬 수 있어야 합니다. 알파벳 z 다음은 a입니다. 먼저 들어온 표식이 나중 표식 이하여야 합니다."),
        ("typographic-frequency-shape","활자 빈도 모양이 같은 주조판","문자열에서 나타난 글자별 양의 빈도를 오름차순으로 나열했을 때 두 수열이 같고 표식 합이 4의 배수여야 합니다."),
    ]
    for i,(slug,title,rule) in enumerate(variants):
        emit(pack,i+1,"bank-text-"+slug,title,"hash-map frequency","등가 키를 만들고 표식 조건으로 후보를 나누기",
             f"기록 두 개를 고르는 양식입니다. {rule} 모든 기록에는 입력 순서가 있고 같은 줄이 반복되어도 각각 다른 기록입니다.",
             "첫 줄에 N, 다음 N줄에 소문자 문자열과 0 이상 7 이하 숫자 표식이 나옵니다. 1≤N≤3,000, 각 문자열 길이는 1 이상 12 이하입니다.",
             "서로 다른 두 기록 중 조건을 만족하는 순서 없는 짝의 수를 출력하세요.",
             "먼저 문자열의 대표 키를 고르고 표식별로 몇 번 나왔는지 저장하세요.",
             "동치 조건의 대표 키로 목록을 묶습니다. 각 키마다 여덟 개 표식별 빈도만 보관하면 새 기록과 짝지을 수 있는 이전 기록들을 상수 시간에 셀 수 있습니다. "
             "문자열 정규화 비용을 포함해 길이 상한이 고정되어 있을 때 O(N)입니다.",
             lambda s,m=i:pair_table(m,s,False),lambda s,m=i:pair_table(m,s,True) if int(s.split()[0])<70 else None,
             pair_input,edges=("1\na 3","4\naba 1\naba 4\naba 3\nbaa 7","5\naab 1\nbbc 1\ncdd 3\nzza 7\naba 5"),
             stress=rows([("abc",1),("cba",7),("ddd",2)]*730))


def ngram_key(mode,token):
    if mode==0:
        return token
    if mode==1:
        return min(token,token[::-1])
    if mode==2:
        return token[::2]
    if mode==3:
        return tuple(a==b for a,b in zip(token,token[1:]))
    return tuple(ord(b)-ord(a) for a,b in zip(token,token[1:]))


def stamps(mode,text,slow=False):
    k,token=text.split()
    k=int(k)
    keys=[ngram_key(mode,token[i:i+k]) for i in range(len(token)-k+1)]
    if slow:
        seen=[]
        counts=[]
        for i,key in enumerate(keys):
            if key not in seen:
                seen.append(key)
                counts.append((keys.count(key),i))
        amount,at=max(counts,key=lambda x:(x[0],-x[1]))
    else:
        counts=Counter(keys)
        at=min(range(len(keys)),key=lambda i:(-counts[keys[i]],i))
        amount=counts[keys[at]]
    return [amount,at+1]


def stamp_input(rng):
    return f"{rng.randint(1,7)}\n{word(rng,12,42,'abcc')}"


def add_stamps(pack):
    variants=[
        ("lane-stamp-frequency","종이 띠의 최다 스탬프","길이 K의 연속 글자 전체"),
        ("mirror-stamp-count","양면 스탬프의 같은 자국","길이 K 글자와 그 역순 중 사전순으로 앞선 문자열"),
        ("striped-type-register","줄무늬 몰드의 홀수 자국","길이 K 구간의 첫 글자부터 한 칸 건너 읽은 문자열"),
        ("neighbor-change-strip","천공 띠에서 반복되는 변환 모양","구간에서 붙어 있는 두 글자가 같은지 차례대로 나타낸 참·거짓 수열"),
        ("pitch-offset-stamp","같은 변위의 음정 조각","인접한 두 글자마다 뒤 글자의 알파벳 번호에서 앞 글자 번호를 뺀 수열(a=0, z=25)"),
    ]
    for i,(slug,title,key) in enumerate(variants):
        emit(pack,i+1,"bank-text-"+slug,title,"hash-map string-parsing","겹치는 문자열을 목적에 맞게 정규화",
             f"길이가 K인 모든 연속 구간의 대표 자국을 만듭니다. 대표 자국은 {key}입니다. "
             "구간끼리 겹쳐도 개별 자국을 남깁니다.",
             "첫 줄에 K, 둘째 줄에 길이 N의 소문자 문자열이 나옵니다. 1≤K≤min(N,10), 1≤N≤3,000입니다.",
             "가장 자주 나타나는 대표 자국의 빈도와 그 자국이 처음 시작한 1부터의 위치를 출력하세요. 빈도가 같으면 먼저 시작한 자국을 고르세요.",
             "대표 자국이 빈 수열일 수도 있습니다.",
             "길이 K의 구간을 한 칸씩 진행하며 대표 자국을 키로 저장하고 빈도를 셉니다. 첫 위치를 보존하면 동률을 해결합니다. O(NK).",
             lambda s,m=i:stamps(m,s),lambda s,m=i:stamps(m,s,True) if len(s)<80 else None,stamp_input,
             edges=("1\nz","2\naaaaaa","3\nabczyxabc"),
             stress="8\n"+"abcbaa"*500)


def bag_key(mode,s):
    if mode in (0,2):
        return sig(mode,s)
    if mode==1:
        return s[0]
    if mode==3:
        return "".join(sorted(s))
    counts=Counter(s)
    return frozenset(letter for letter,count in counts.items() if count%2)


def collector(mode,text,slow=False):
    ops=[line.split() for line in text.splitlines()[1:]]
    groups=defaultdict(deque)
    lengths=Counter()
    frequencies=Counter()
    items=[]
    output=[]
    for op,s in ops:
        key=bag_key(mode,s)
        if slow:
            indices=[i for i,t in enumerate(items) if bag_key(mode,t)==key]
            if op=="A":
                items.append(s)
            elif op=="D":
                if indices:
                    items.pop(indices[0] if mode==1 else indices[-1])
            else:
                values=[items[i] for i in indices]
                output.extend(shelf_output(mode,values,s))
        else:
            current=groups[key]
            if op=="A":
                current.append(s)
                lengths[key]+=len(s)
                frequencies[s]+=1
            elif op=="D":
                if current:
                    removed=current.popleft() if mode==1 else current.pop()
                    lengths[key]-=len(removed)
                    frequencies[removed]-=1
            else:
                if mode==3:
                    output.append(lengths[key])
                elif mode==4:
                    output.extend((frequencies[s],len(current)))
                else:
                    output.extend(shelf_output(mode,current,s))
    return output+(["EMPTY"] if not output else [])


def shelf_output(mode,current,s):
    if mode==0:
        return [len(current)]
    if mode==1:
        return [len(current[0]) if current else 0]
    if mode==2:
        return [current[-1] if current else "-"]
    if mode==3:
        return [sum(len(x) for x in current)]
    return [sum(x==s for x in current),len(current)]


def bag_input(rng):
    words=[word(rng) for _ in range(5)]
    items=[(rng.choice(("A","A","D","Q")),rng.choice(words)) for _ in range(rng.randint(8,28))]
    items.append(("Q",rng.choice(words)))
    return rows(items)


def add_bags(pack):
    variants=[
        ("exact-name-archive","정확히 같은 제목 보관함","완전히 같은 단어","항상 가장 나중 등록을 지웁니다.","남은 개수"),
        ("first-letter-register","머리글자별 기다리는 신청서","첫 글자가 같은 단어","가장 먼저 등록한 것을 지웁니다.","가장 먼저 들어온 단어의 길이(없으면 0)"),
        ("mirror-token-cubby","뒤집힌 토큰의 원래 표기","한 단어를 그대로 두거나 뒤집었을 때 같은 단어","가장 나중 등록을 지웁니다.","가장 나중에 등록된 원래 단어(없으면 - 기호)"),
        ("sort-key-label-store","정렬되는 글자 상자의 총길이","글자를 정렬한 결과가 같은 단어","가장 나중 등록을 지웁니다.","남은 단어 길이의 합"),
        ("parity-term-ledger","홀수 횟수 글자의 대장","홀수 번 등장한 글자 집합이 같은 단어","가장 나중 등록을 지웁니다.","정확히 일치하는 항목 수와 묶음 전체 항목 수"),
    ]
    for i,(slug,title,group,delete,out) in enumerate(variants):
        emit(pack,i+1,"bank-text-"+slug,title,"hash-map string-parsing","문자열 원본과 묶음 키를 따로 보존",
             f"{group}끼리 하나의 묶음으로 보관합니다. 등록은 해당 묶음 끝에 원래 단어를 넣습니다. "
             f"삭제는 주어진 단어의 묶음에서 {delete} 비어 있으면 삭제하지 않습니다. 질의는 해당 묶음 상태를 읽습니다.",
             "첫 줄에 Q, 다음 Q줄에 A 단어(등록), D 단어(삭제), Q 단어(질의)가 나옵니다. 1≤Q≤1,000, 단어는 길이 1 이상 12 이하 소문자입니다.",
             f"질의마다 {out}를 순서대로 공백으로 구분해 출력하세요. 질의가 없으면 EMPTY입니다.",
             "검색용 대표 키와 조회할 때 보여 줄 원래 단어를 분리하세요.",
             "해시 맵에서 대표 키로 묶음을 찾습니다. 묶음 안에는 원래 단어와 도착 순서를 유지합니다. "
             "빈도나 총 길이는 삽입·삭제 때 함께 갱신해 질의에서 전체를 읽지 않아도 됩니다.",
             lambda s,m=i:collector(m,s),lambda s,m=i:collector(m,s,True),bag_input,
             edges=("1\nD z","4\nA bba\nA abb\nQ abb\nQ zz","5\nA ab\nA ab\nD ab\nQ ab\nQ ba"))


def parse_run(mode,text,slow=False):
    source=text.strip()
    groups=[]
    if slow:
        start=0
        while start<len(source):
            end=start+1
            while end<len(source) and source[end]==source[start]:
                end+=1
            groups.append((source[start],end-start))
            start=end
    else:
        from itertools import groupby
        groups=[(c,sum(1 for _ in g)) for c,g in groupby(source)]
    if mode==0:
        return sum(k>1 for c,k in groups)
    if mode==1:
        return [sum(k%2 for c,k in groups), "".join(c for c,k in groups if k%2) or "-"]
    if mode==2:
        return [sum(groups[i][0]==groups[i+2][0] and groups[i+1][1]==1 for i in range(len(groups)-2))]
    if mode==3:
        return sum(k*groups[i+1][1] for i,(c,k) in enumerate(groups[:-1]) if c<groups[i+1][0])
    count=0
    by_letter=Counter()
    for c,k in groups:
        count+=k*by_letter[c]
        by_letter[c]+=k
    return count


def add_runs(pack):
    variants=[
        ("sustained-input-patches","끊어진 접점 기록의 연속 흔적","길이가 2 이상인 동일 글자 묶음 수를 출력하세요."),
        ("odd-correction-slip","홀수 인쇄 묶음의 남는 글자","묶음 길이가 홀수면 그 글자 하나를 남기고 짝수면 모두 없앱니다. 처음 묶음을 기준으로 한 번만 처리합니다. 남은 글자 수와 남은 문자열을 출력하세요. 비면 - 기호입니다."),
        ("one-gap-echo","한 글자 사이에 되돌아온 메아리","가운데 묶음 길이가 1이고 양옆 묶음의 글자가 같은 연속한 세 묶음의 수를 출력하세요."),
        ("rising-crease-pairs","오름 접힘 경계의 인쇄 쌍","붙은 두 묶음에서 왼쪽 글자가 오른쪽 글자보다 사전순으로 작으면 두 묶음의 길이 곱을 점수로 얻습니다. 총점을 출력하세요."),
        ("separated-letter-pairs","다른 묶음의 동일 타자 기록","글자는 같지만 처음 기준에서 서로 다른 묶음에 들어 있던 두 위치의 순서 없는 짝 수를 출력하세요."),
    ]
    for i,(slug,title,out) in enumerate(variants):
        emit(pack,i+1,"bank-text-"+slug,title,"string-parsing frequency","연속 묶음의 길이와 경계 해석",
             f"동일한 글자가 연속한 최대 구간마다 묶음 하나가 생깁니다. 같은 글자라도 다른 글자에 의해 끊기면 별도 묶음입니다. {out}",
             "첫 줄에 길이가 1 이상 8,000 이하인 영문 소문자 문자열이 나옵니다.",
             "규칙에 따른 결과를 공백으로 구분해 출력하세요.",
             "각 묶음을 글자와 길이 한 쌍으로 표현할 수 있습니다.",
             "문자열의 글자가 바뀔 때 이전 묶음을 확정합니다. 필요한 이웃 묶음만 보거나 앞선 묶음들의 글자별 길이 합을 해시 맵으로 누적합니다. O(N).",
             lambda s,m=i:parse_run(m,s),lambda s,m=i:parse_run(m,s,True),
             lambda rng:word(rng,12,62,"aabcc"),edges=("z","aaaaaaa","abaabcccax"),
             stress="abbacb"*1200)


def build():
    pack=BankPack("hash-string")
    for family in (add_pairs,add_stamps,add_bags,add_runs,middle.add_matches,middle.add_prefixes,
                   middle.add_charges,middle.add_alignments,advanced.add_alarms,advanced.add_suffixes,
                   advanced.add_paragraphs,extra.add_borders,extra.add_frames,extra.add_near):
        family(pack)
    return pack.problems
