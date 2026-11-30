"""Advanced range problems with lazy composition and offline sweeps."""

from dataclasses import dataclass, replace

from .authoring import matrix, rows
from .bank_structures_support import emit
from .bank_structures_range_middle import Fenwick, point_input


class Lazy:
    def __init__(self,data,merge,apply,compose,identity):
        self.n=len(data)
        self.merge=merge
        self.apply=apply
        self.compose=compose
        self.tags=[identity]*(4*self.n)
        self.nodes=[None]*(4*self.n)
        self.identity=identity
        def build(i,l,r):
            if l+1==r:
                self.nodes[i]=data[l]
            else:
                mid=(l+r)//2
                build(2*i,l,mid)
                build(2*i+1,mid,r)
                self.nodes[i]=merge(self.nodes[2*i],self.nodes[2*i+1])
        build(1,0,len(data))

    def mark(self,i,tag):
        self.nodes[i]=self.apply(self.nodes[i],tag)
        self.tags[i]=self.compose(self.tags[i],tag)

    def visit(self,ql,qr,tag=None):
        def walk(i,l,r):
            if ql<=l and r<=qr:
                if tag is not None:
                    self.mark(i,tag)
                return self.nodes[i]
            if self.tags[i]!=self.identity:
                self.mark(2*i,self.tags[i])
                self.mark(2*i+1,self.tags[i])
                self.tags[i]=self.identity
            mid=(l+r)//2
            x=walk(2*i,l,mid) if mid>ql else None
            y=walk(2*i+1,mid,r) if mid<qr else None
            if tag is not None:
                self.nodes[i]=self.merge(self.nodes[2*i],self.nodes[2*i+1])
            return y if x is None else x if y is None else self.merge(x,y)
        return walk(1,0,self.n)


def layer(mode,text,slow=False):
    (_,q),a,*ops=matrix(text)
    def action(x):
        if mode==0: return 0,x
        if mode in (1,4): return 1,x
        if mode==2: return -1,x
        return (0,x) if x%2 else (-1,x)
    def merge(a,b):
        return a[0]+b[0],a[1]+b[1],a[2]+b[2],min(a[3],b[3]),max(a[4],b[4])
    def apply_summary(s,action):
        size,total,squared,bottom,top=s
        p,b=action
        if p==-1:
            bottom,top=b-top,b-bottom
        else:
            bottom,top=p*bottom+b,p*top+b
        return size,p*total+size*b,p*p*squared+2*p*b*total+size*b*b,bottom,top
    def compose(old,new):
        p,b=new
        return p*old[0],p*old[1]+b
    tree=Lazy([(1,v,v*v,v,v) for v in a],merge,apply_summary,compose,(1,0))
    out=[]
    for op,l,r,x in ops:
        if op==1:
            t=action(x)
            if slow:
                a[l-1:r]=[t[0]*z+t[1] for z in a[l-1:r]]
            else:
                tree.visit(l-1,r,t)
        else:
            if slow:
                block=a[l-1:r]
                summary=len(block),sum(block),sum(v*v for v in block),min(block),max(block)
            else:
                summary=tree.visit(l-1,r)
            size,total,squares,bottom,top=summary
            if mode==0: out.append(total)
            elif mode==1: out.append(squares)
            elif mode==2: out.extend((bottom,top))
            elif mode==3: out.extend((total,squares))
            else: out.append(squares-2*x*total+size*x*x)
    return out or [0]


def add_layers(pack):
    modes=[
        ("oven-batch-overwrite","밀폐로의 구간 온도 덮기","각 값을 X로 바꿉니다.","현재 값의 합을 구합니다."),
        ("variance-from-shifts","구간 보정 뒤의 제곱 전력","각 값에 X를 더합니다.","현재 값들의 제곱합을 구합니다."),
        ("glass-line-reflections","거울축이 다른 반사 구간","각 값 v를 X−v로 바꿉니다.","최솟값과 최댓값을 구합니다."),
        ("two-mode-channel-program","채널의 홀짝 판정 보정","X가 홀수면 값을 X로 바꾸고, 짝수면 v를 X−v로 반사합니다.","값의 합과 제곱합을 함께 읽습니다."),
        ("cost-to-calibration-target","보정 목표선까지의 편차 제곱","각 값에 X를 더합니다.","각 값 v와 목표 X의 편차 제곱 (v−X)²의 합을 구합니다."),
    ]
    for i,(slug,title,work,read) in enumerate(modes):
        emit(pack,11+i,"bank-range-"+slug,title,"segment-tree lazy-propagation","구간 변경을 함수 합성으로 한꺼번에 적용",
             f"배열의 일부를 거듭 교정합니다. 1번 작업은 구간 전체에서 {work} 2번 작업은 구간의 상태를 바꾸지 않고 {read}",
             "첫 줄에 N,Q, 둘째 줄에 초기값 N개, 이어 Q줄에 T L R X가 나옵니다. T는 1(교정) 또는 2(측정)입니다. 1≤N≤1,800, 1≤Q≤2,000, 1≤L≤R≤N, |초기값|,|X|≤10⁴입니다.",
             "측정 결과를 순서대로 출력하세요. 측정이 없으면 0입니다.",
             "정해진 구간을 다시 고칠 수 있으므로 나중 작업이 먼저 기록한 변환 뒤에 적용됩니다.",
             "세그먼트 트리 노드는 길이 m과 합 S, 제곱합 T 또는 양 극값을 유지합니다. v↦av+b이면 새 합은 aS+mb, 새 제곱합은 a²T+2abS+mb²입니다. "
             "변환이 감소하면 최솟값과 최댓값이 바뀌는 순서에도 주의합니다. O(N+Q log N).",
             lambda s,m=i:layer(m,s),lambda s,m=i:layer(m,s,True) if max(matrix(s)[0])<100 else None,
             point_input,edges=("1 1\n-8\n2 1 1 5","2 3\n6 -2\n1 1 2 5\n1 1 1 -6\n2 1 2 0","3 2\n1 1 1\n1 1 3 7\n2 2 3 -4"),
             stress=rows([[1]*1500,*[(1,1,1500,2),(1,30,1400,-7),(2,40,1480,3)]*500],1500,1500))


@dataclass(frozen=True)
class Runs:
    length: int
    left: int
    right: int
    ep: int
    es: int
    ap: int
    ass: int
    eq: int
    alternating: int
    changes: int
    count: int
    best_zero: int
    best_one: int


def bit_runs(b):
    return Runs(1,b,b,1,1,1,1,1,1,0,1,int(not b),b)


def glue(a,b):
    same=a.right==b.left
    ea=a.es+b.ep if same else 0
    alt=a.ass+b.ap if not same else 0
    return Runs(
        a.length+b.length,a.left,b.right,
        a.ep+b.ep if a.ep==a.length and same else a.ep,
        b.es+a.es if b.es==b.length and same else b.es,
        a.ap+b.ap if a.ap==a.length and not same else a.ap,
        b.ass+a.ass if b.ass==b.length and not same else b.ass,
        max(a.eq,b.eq,ea),max(a.alternating,b.alternating,alt),
        a.changes+b.changes+int(not same),a.count+b.count+(a.es*b.ep if same else 0),
        max(a.best_zero,b.best_zero,ea if a.right==0 else 0),
        max(a.best_one,b.best_one,ea if a.right==1 else 0),
    )


def complement(node,flip):
    if not flip:
        return node
    return replace(node,left=1-node.left,right=1-node.right,best_zero=node.best_one,best_one=node.best_zero)


def junctions(mode,text,slow=False):
    _,string,*events=text.splitlines()
    a=list(map(int,string))
    tree=None if slow else Lazy(list(map(bit_runs,a)),glue,complement,lambda x,y:x^y,0)
    out=[]
    for typ,l,r in (map(int,x.split()) for x in events):
        if typ==1:
            if slow: a[l-1:r]=[1-v for v in a[l-1:r]]
            else: tree.visit(l-1,r,1)
        elif slow:
            vals=a[l-1:r]
            spans=[vals[i:j] for i in range(len(vals)) for j in range(i+1,len(vals)+1)] if mode!=1 else []
            eq=[b for b in spans if len(set(b))==1]
            if mode==0: out.append(max(map(len,eq),default=0))
            elif mode==1: out.append(sum(x!=y for x,y in zip(vals,vals[1:])))
            elif mode==2: out.append(max(len(block) for block in spans if all(x!=y for x,y in zip(block,block[1:]))))
            elif mode==3: out.append(len(eq))
            else: out.append(max((len(block) for block in eq if block[0]),default=0))
        else:
            summary=tree.visit(l-1,r)
            out.append((summary.eq,summary.changes,summary.alternating,summary.count,summary.best_one)[mode])
    return out or [0]


def junction_input(rng):
    n,q=rng.randint(4,19),rng.randint(5,14)
    ops=[]
    for _ in range(q):
        l=rng.randint(1,n)
        ops.append((rng.randint(1,2),l,rng.randint(l,n)))
    return rows(["".join(rng.choices("0011",k=n)),*ops],n,q)


def add_junctions(pack):
    modes=[
        ("two-color-continuous-length","두 색 판의 가장 긴 같은 색길","같은 색만 이어진 최장 구간 길이"),
        ("hinge-change-observer","색 전환을 세는 장벽 검사","붙었으면서 서로 다른 색인 경계 수"),
        ("opposite-pole-run","번갈아 켜지는 표지의 최장길","서로 이웃한 색이 모두 다른 최장 연속 구간 길이"),
        ("monochrome-packet-total","같은 색으로 자를 수 있는 조각 수","모든 칸 색이 같은 비어 있지 않은 연속 구간의 수"),
        ("lit-run-corridor","켜진 불빛만 모은 점등길","색 1만으로 이어진 최장 구간 길이, 전부 0이면 0"),
    ]
    for i,(slug,title,measure) in enumerate(modes):
        emit(pack,11+i,"bank-range-"+slug,title,"segment-tree lazy-propagation","붙은 두 구간의 양끝 관계로 요약 병합",
             f"두 색 띠를 통째로 뒤집으면 구간의 각 0이 1로, 1이 0으로 바뀝니다. 관찰에서는 지정한 구간 안의 {measure}을 기록합니다.",
             "첫 줄에 N,Q, 둘째 줄에 길이 N인 0·1 문자열, 다음 Q줄에 1 L R(반전) 또는 2 L R(관찰)이 나옵니다. 1≤N≤3,000, 1≤Q≤2,500, 1≤L≤R≤N입니다.",
             "관찰 결과를 순서대로 출력하세요. 관찰이 없으면 0입니다.",
             "두 정리 결과를 합칠 때 사이 경계의 색이 같은지 확인합니다.",
             "세그먼트 트리 노드에 첫 색·끝 색과 양끝에서 뻗은 구간 길이를 기록합니다. 두 노드를 합칠 때 연결이 되면 경계를 통과하는 길이는 두 길이의 합이고, "
             "가능한 구간 수는 두 길이의 곱만큼 추가됩니다. 전체 뒤집기는 내부 길이와 교대 관계를 유지하며 색 0·1을 교환합니다. O(N+Q log N).",
             lambda s,m=i:junctions(m,s),lambda s,m=i:junctions(m,s,True) if int(s.split()[0])<50 else None,
             junction_input,edges=("1 2\n1\n1 1 1\n2 1 1","4 3\n0010\n2 1 4\n1 2 3\n2 2 4","5 2\n01010\n1 1 2\n2 1 5"),
             stress=rows(["10"*1300,*[(1,1,2600),(1,51,2000),(2,24,2510)]*500],2600,1500))
