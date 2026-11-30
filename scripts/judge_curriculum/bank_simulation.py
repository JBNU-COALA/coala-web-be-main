"""State machines with independent command, boundary, and clock rules."""

from dataclasses import dataclass
from itertools import groupby
from random import Random

from .authoring import BankPack, matrix, rows


@dataclass(frozen=True)
class Model:
    slug: str
    title: str
    situation: str
    command: str
    delta: object


MODELS = (
    Model("pedal-cue", "페달을 함께 누르는 연습판",
          "연습판은 두 페달 입력을 받아 손잡이 위치를 움직입니다.",
          "두 페달 값 a,b의 합만큼 움직입니다.", lambda x,f,a,b,c:a+b),
    Model("balanced-ink", "잉크 눈금의 중심 복귀",
          "두 버튼을 차례로 읽어 잉크 분배기의 현재 눈금을 조정합니다.",
          "현재 눈금이 C의 절반 이하이면 a, 그보다 크면 −b만큼 움직입니다.",
          lambda x,f,a,b,c:a if 2*x<=c else -b),
    Model("signed-dimmer", "반전 스위치가 달린 조광 장치",
          "신호판은 위치 외에 반전 스위치 상태를 보존합니다.",
          "a<0이면 스위치를 반전하고 이동하지 않습니다. 그 외에는 스위치가 꺼져 있으면 a+b, 켜져 있으면 a−b만큼 이동합니다.",
          lambda x,f,a,b,c:(0,1-f) if a<0 else (a-b if f else a+b,f)),
    Model("counterbalance", "두 눈금 사이의 균형 추",
          "균형 추는 입력의 두 눈금 중 현재 위치와 가까운 튜닝 값을 먼저 따릅니다.",
          "a,b 중 현재 위치와 더 가까운 값을 목표로 합니다. 같은 거리면 작은 값을 고릅니다. 목표 위치까지의 차이만큼 움직입니다.",
          lambda x,f,a,b,c:min((a,b),key=lambda p:(abs(p-x),p))-x),
    Model("odd-mix", "혼색기의 교대 결합비",
          "혼색 장치가 이전 위치에 따라 두 색소 명령을 합성합니다.",
          "현재 위치가 짝수이면 a−b, 홀수이면 a+b만큼 움직입니다. 명령 후 위치가 다음 결합비를 정합니다.",
          lambda x,f,a,b,c:a+b if x%2 else a-b),
    Model("glass-trays", "유리 트레이의 늦게 모인 조정표",
          "서로 다른 운용자가 보내는 선반 조정표를 한 장부에서 정리합니다.",
          "한 시각 기록의 a를 모두 더한 뒤 이동으로 사용합니다. b는 장부의 점검값입니다.",
          lambda x,f,a,b,c:a),
    Model("mixed-antenna", "겹쳐 도착한 안테나 조율",
          "같은 시각에 도착한 조율 기록은 장치에 한 번만 반영됩니다.",
          "먼저 같은 시각에 기록된 a의 최댓값과 b의 최솟값을 구해 그 차이만큼 이동합니다.",
          lambda x,f,a,b,c:a-b),
    Model("snow-fence", "제설 울타리의 우선 조정표",
          "울타리의 조정 기회는 한 시각에 한 번뿐입니다.",
          "기록마다 a는 제안 이동량, b는 우선도입니다. 같은 시각에는 b가 가장 높은 기록의 a를 쓰고, 동률이면 a가 작은 것을 씁니다.",
          lambda x,f,a,b,c:a),
    Model("exhibit-brake", "전시 회전판의 선행 제동",
          "한 시각에 보낸 회전 명령과 제동 명령이 한꺼번에 도착합니다.",
          "시각마다 a의 합만큼 먼저 이동하고, 조정까지 끝낸 위치를 기준으로 b의 합을 반영합니다. 앞 위치가 C의 절반을 초과하면 b를 더하고, 그 외에는 뺍니다.",
          lambda x,f,a,b,c:a if 2*x>c else -a),
    Model("mute-theater", "무음 신호가 상쇄된 조정부",
          "무대 조정부의 한 시각 기록에는 시계 방향과 반시계 방향의 요구가 섞여 있습니다.",
          "같은 시각의 a 합과 b 합을 구합니다. 합 둘의 부호가 서로 반대라면 스위치를 반전합니다. 스위치가 꺼져 있으면 a 합, 켜져 있으면 b 합만큼 이동합니다.",
          lambda x,f,a,b,c:(b if f^int(a*b<0) else a, f^int(a*b<0))),
    Model("repeated-mount", "반복되는 유리 거치대 지시",
          "거치대 조정 목록을 처음부터 끝까지 R번 실행합니다. 한 회차의 끝 상태는 다음 회차의 시작 상태입니다.",
          "각 명령에서 a+b를 더하되, 현재 눈금이 0이면 a만 사용합니다.", lambda x,f,a,b,c:a if x==0 else a+b),
    Model("wet-print", "습판 인쇄의 건조 순환",
          "같은 건조 작업표를 R번 이어서 실행합니다.",
          "b가 음수이면 반전 스위치를 바꾼 뒤 이동합니다. 스위치가 켜져 있으면 a의 반대 방향, 꺼져 있으면 a 방향으로 이동합니다.",
          lambda x,f,a,b,c:(-a if f^int(b<0) else a, f^int(b<0))),
    Model("sweeping-shutter", "빛막이의 튕김 기록",
          "광량 시험표를 R회 실행합니다. 앞 회차의 위치와 스위치가 그대로 이어집니다.",
          "a가 현재 위치보다 작으면 스위치를 켜고 그 외에는 끕니다. 켜져 있으면 b−a만큼, 꺼져 있으면 a+b만큼 이동합니다.",
          lambda x,f,a,b,c:(b-a if a<x else a+b,int(a<x))),
    Model("frost-vent", "결빙 환기구의 두 번 반응",
          "결빙 시험에서 같은 작업표를 R회 반복합니다. 한 명령에 두 번의 이동이 일어날 수 있습니다.",
          "먼저 a만큼 이동해 규칙에 따라 위치를 확정합니다. 그 결과 위치가 짝수이면 추가로 b만큼, 홀수이면 −b만큼 이동합니다.",
          lambda x,f,a,b,c:a if x%2==0 else -a),
    Model("returning-loom", "직조기의 구간별 반복 조정",
          "조정표를 R번 실행합니다. 조정이 끝나면 위치와 스위치는 초기화하지 않습니다.",
          "입력 한 행의 a와 b를 차례대로 이동합니다. 첫 이동 뒤 위치가 0이면 스위치를 반전합니다. 두 번째 이동은 스위치가 켜져 있을 때 −b, 아니면 b입니다.",
          lambda x,f,a,b,c:(-a if f else a,f)),
)

POLICIES = (
    ("buffer", "완충턱", "후보 위치가 범위 밖이면 가까운 끝점에 멈춥니다."),
    ("latch", "고정쇠", "후보 위치가 범위 밖이면 이동을 무효로 하고 출발 위치에 남깁니다."),
    ("coil", "원형 트랙", "범위 밖 후보는 C+1칸 간격의 나머지로 위치를 정합니다."),
    ("spring", "되튐 레일", "끝점에 닿을 때마다 방향을 바꾸고 나머지 거리를 이어서 갑니다."),
    ("return", "기준핀", "범위 밖 후보는 출발 위치와 무관하게 기준 눈금 X로 보냅니다."),
)
EXTRAS = {1,2,4,6,7,9,11,12,13,15}


def landing(x, delta, cap, home, kind):
    value=x+delta
    if 0<=value<=cap:
        return value
    if kind==0:
        return max(0,min(value,cap))
    if kind==1:
        return x
    if kind==2:
        return value%(cap+1)
    if kind==3:
        period=value%(2*cap)
        return min(period,2*cap-period)
    return home


def unit_landing(x, delta, cap, home, kind):
    step=1 if delta>=0 else -1
    origin=x
    for _ in range(abs(delta)):
        target=x+step
        if target<0 or target>cap:
            if kind==0:
                return x
            if kind==1:
                return origin
            if kind==2:
                target=cap if target<0 else 0
            if kind==3:
                step=-step
                target=x+step
            if kind==4:
                return home
        x=target
    return x


def timed_runs(data, level, scanning=False):
    if scanning:
        groups=[(t,[(a,b) for key,a,b in data if key==t])
                for t in range(max(row[0] for row in data)+1)]
    else:
        groups=[(t,[(a,b) for _,a,b in parts]) for t,parts in
                groupby(sorted(data,key=lambda x:x[0]),key=lambda x:x[0])]
    for _, group in groups:
        if not group:
            continue
        if level==7:
            yield max(a for a,b in group), min(b for a,b in group)
        elif level==8:
            yield min(group,key=lambda x:(-x[1],x[0]))
        else:
            yield sum(a for a,b in group),sum(b for a,b in group)


def runner(data, level, kind, oracle=False):
    header,*records=matrix(data)
    n,cap,home=header[:3]
    repeat=header[3] if level>=11 else 1
    if oracle and (len(records)>40 or any(line[0]>120 for line in records) and 6<=level<=10):
        return None
    command=MODELS[level-1].delta
    step=unit_landing if oracle else landing
    commands=list(timed_runs(records,level,oracle)) if 6<=level<=10 else records

    def period(state):
        position,switch=state
        rejected=0

        def move(delta):
            nonlocal position,rejected
            rejected+=not 0<=position+delta<=cap
            position=step(position,delta,cap,home,kind)

        for a,b in commands:
            if level==9:
                move(a)
                move(b if 2*position>cap else -b)
            elif level==14:
                move(a)
                move(b if position%2==0 else -b)
            elif level==15:
                move(a)
                if position==0:
                    switch=1-switch
                move(-b if switch else b)
            else:
                delta=command(position,switch,a,b,cap)
                if isinstance(delta,tuple):
                    delta,switch=delta
                move(delta)
        return (position,switch),rejected

    current=(home,0)
    total=0
    if oracle and repeat>100:
        # Compose whole-program transitions by squaring, including the report increments.
        table={state:period(state) for state in
               ((i,f) for i in range(cap+1) for f in range(2))}
        while repeat:
            if repeat&1:
                current,added=table[current]
                total+=added
            table={a:(table[b][0],x+table[b][1]) for a,(b,x) in table.items()}
            repeat//=2
    else:
        seen={}
        completed=0
        while completed<repeat:
            if not oracle and current in seen:
                last,before=seen[current]
                jumps=(repeat-completed)//(completed-last)
                if jumps:
                    total+=(total-before)*jumps
                    completed+=(completed-last)*jumps
                    continue
            seen[current]=completed,total
            current,added=period(current)
            completed+=1
            total+=added
    return current[0],total


def make_cases(level):
    rng=Random(21_901+level)
    def test(n,cap,home,repeat, pattern=None):
        ordered=[(rng.randint(-6,7),rng.randint(-6,7)) for _ in range(n)] if pattern is None else pattern
        if 6<=level<=10:
            ordered=[(rng.randrange(min(8,n)),a,b) for a,b in ordered]
        return rows(ordered,n,cap,home,*([repeat] if level>=11 else []))
    cases=[
        test(8,7,3,7),
        test(1,1,0,1,[(0,0)]),
        test(4,5,4,5,[(7,-6),(-6,7),(-5,-5),(6,5)]),
        test(29,8,2,36),
        test(24,6,4,10**12-53),
    ]
    if 6<=level<=10:
        cases.append(rows([(10**9,7,4),(10**9,-5,1),(0,4,3),(1,-2,2)],4,7,3))
    return cases


def build():
    pack=BankPack("simulation")
    for level,model in enumerate(MODELS,1):
        common=make_cases(level)
        for kind,(slug,policy,rule) in enumerate(POLICIES[:5 if level in EXTRAS else 4]):
            timed=6<=level<=10
            repeated=level>=11
            if timed:
                input_rule="첫 줄에 N C X, 다음 N줄에 시각 t와 명령값 a b가 주어집니다. 0≤t≤10⁹이며 기록은 시간순이 아닐 수 있습니다."
                approach="기록을 시각으로 정렬해 같은 시각을 모으고, 묶음의 명령을 순서에 맞게 적용합니다. 시간 O(N log N)."
                tag="simulation event-sweep sorting"
            elif repeated:
                input_rule="첫 줄에 N C X R, 다음 N줄에 명령값 a b가 주어집니다. 1≤R≤10¹²입니다."
                approach="한 회차의 시작 상태는 위치와 스위치로 결정됩니다. 같은 상태를 다시 보면 그 사이의 회차 수와 범위 초과 횟수를 통째로 건너뜁니다. 시간 O(NC)."
                tag="simulation cycle-skipping"
            else:
                input_rule="첫 줄에 N C X, 다음 N줄에 명령값 a b가 실행 순서대로 주어집니다."
                approach="이전의 위치와 스위치를 보관합니다. 각 이동의 후보값을 구하고 조정 직전에 범위 초과 여부를 셉니다. 시간 O(N)."
                tag="simulation"
            input_rule+=" 1≤N≤1,000, 1≤C≤30, 0≤X≤C, −9≤a,b≤9입니다."
            hint=("스위치와 위치를 둘 다 같은 상태의 기준으로 쓰세요." if repeated else
                  "횟수를 셀 후보 위치와 다음 명령이 보는 확정 위치를 구분하세요.")
            pack.add(level, f"bank-sim-{model.slug}-{slug}", f"{model.title} · {policy}", tag,
                     f"{model.title}에서 {policy}의 상태 갱신",
                     f"{model.situation} 처음 위치는 X이고 스위치는 꺼져 있습니다. {model.command} "
                     f"이 장치에는 {policy} 방식의 범위 조정이 있습니다. 범위는 정수 0부터 C까지입니다. {rule}",
                     input_rule, "마지막 위치와, 범위 조정을 하기 전 후보가 범위 밖이었던 이동의 총횟수를 출력하세요.",
                     hint, approach+f" 후보 조정은 다음 규칙을 따릅니다. {rule}",
                     lambda text,level=level,kind=kind:runner(text,level,kind),
                     common[0],None,common[1:],
                     oracle=lambda text,level=level,kind=kind:runner(text,level,kind,True))
    return pack.problems
