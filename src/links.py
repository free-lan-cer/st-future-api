"""Read ties in their positions. Never turn a combination into transformed elements."""

from itertools import combinations

import pysaju as ps

from basis import ELEMENTS, HIDDEN, LUCK, NATAL, element, god, pillar, role

POSITIONS = dict(zip(("year", "month", "day", "hour"), NATAL))
STEM_LINKS = ("천간합", "천간충")
JOINS = ("천간합", "육합", "반합", "삼합", "방합")
TENSION = ("천간충", "충", "형", "파", "해")
READINGS = {
    "천간합": "두 역할을 한 과제로 묶으면 집중하기 쉬워도 한쪽이 다른 쪽에 매일 수 있어요.",
    "천간충": "겉으로 내세우는 두 기준이 맞서요. 둘 다 지킬 수 없는 상황에서 무엇을 먼저 지킬지 정해 보세요.",
    "육합": "서로 맞춰 갈 여지가 있어요. 오래 이어 갈 약속이라면 각자 양보할 수 있는 범위를 확인해요.",
    "삼합": "세 자리가 한 방향으로 모여요. 여럿이 목표를 공유할 때 빠진 역할이 없는지 살펴보세요.",
    "반합": "세 자리 중 중심 글자를 포함한 둘만 만나요. 아직 없는 여건을 이미 갖춘 것으로 보지 않아요.",
    "방합": "한 계절의 세 글자가 모여요. 한 가지 방식에 익숙할수록 다른 관점도 들어 보세요.",
    "충": "서로 다른 속도나 방향이 부딪히는 모습이에요. 유지할 부분과 옮길 부분을 구분해 보세요.",
    "형": "서로 기대하는 기준이 빡빡해질 수 있어요. 같은 실수를 줄이는 절차를 점검해 보세요.",
    "파": "잘 맞던 방식에도 작은 틈이 생길 수 있어요. 시간·비용·역할 중 빠뜨린 조건을 확인해요.",
    "해": "말하지 않은 전제가 엇갈리기 쉬운 모습이에요. 짐작한 부분은 질문으로 돌려보세요.",
    "반복": "익숙한 주제를 다른 조건에서 다시 다룬다는 비유예요. 과거 사건이 그대로 되풀이된다는 뜻은 없어요.",
}
STORES = {
    "辰": (
        "수고",
        "늦봄의 습토",
        "물이 스며든 밭",
        "흩어진 자료와 경험 중 아직 쓸 수 있는 것을 모아 보세요.",
    ),
    "戌": (
        "화고",
        "늦가을의 조토",
        "불씨를 간직한 마른 땅",
        "마감이 지난 일에서 남길 성과와 정리할 책임을 가려 보세요.",
    ),
    "丑": (
        "금고",
        "늦겨울의 습토",
        "얼어 있는 흙 속의 광물",
        "묵혀 둔 기술이나 약속을 꺼내 쓸 조건부터 확인해요.",
    ),
    "未": (
        "목고",
        "늦여름의 조토",
        "열기를 품은 밭의 뿌리",
        "자라난 일 가운데 계속 돌볼 수 있는 만큼을 골라 보세요.",
    ),
}


def stores(positions):
    dm = positions["일주"][0]
    rows = []
    for branch, (store, season, image, action) in STORES.items():
        names = [name for name, p in positions.items() if p[1] == branch]
        if not names:
            continue
        inside = " · ".join(c + " " + god(dm, c) for c in HIDDEN[branch])
        rows.append(
            {
                "branch": branch,
                "positions": names,
                "store": store,
                "season": season,
                "hidden": inside,
                "image": image,
                "action": action,
            }
        )
    return rows


def connections(pillars, natal, periods):
    positions = natal | periods
    raw = ps.find_relations(pillars, extra={k: pillar(p) for k, p in periods.items()})
    records = [(r.kind, [POSITIONS.get(k, k) for k, _ in r.members], r.result) for r in raw]
    for a, b in combinations(positions, 2):
        if b in LUCK and positions[a][1] == positions[b][1]:
            records.append(("반복", [a, b], None))
    rows = []
    dm = natal["일주"][0]
    surface = [ELEMENTS[element(p[0])] for p in positions.values()]
    season = ELEMENTS[element(HIDDEN[natal["월주"][1]][0])]
    for kind, names, target in records:
        on_stem = kind in STEM_LINKS
        chars = "".join(positions[k][0 if on_stem else 1] for k in names)
        notes = []
        if kind == "천간합":
            a, b = chars
            pair_gods = ["일간" if k == "일주" else god(dm, positions[k][0]) for k in names]
            notes.append(" · ".join(pair_gods) + "의 연결이에요.")
            if "일주" not in names:
                meaning = {
                    (
                        0,
                        2,
                    ): "내 기준과 관리할 자원이 만나요. 함께 쓰는 비용은 누가 어디까지 결정할지 살펴요.",
                    (
                        0,
                        3,
                    ): "자율성과 책임을 맞춰 가는 모습이에요. 역할을 맡더라도 스스로 정할 부분을 남겨요.",
                    (1, 3): "자기 표현과 규칙을 한 자리에 놓고, 새 방법이 지켜야 할 기준부터 정해요.",
                    (
                        1,
                        4,
                    ): "배움과 표현을 엮는 모습이에요. 더 익힐 시간과 이미 아는 것을 내보일 시간을 나눠요.",
                    (
                        2,
                        4,
                    ): "현실의 성과와 배우고 쉬는 시간이 엮여요. 공부가 바로 보상으로 이어지지 않아도 괜찮아요.",
                }
                pair = tuple(sorted((role(dm, a), role(dm, b))))
                if pair in meaning:
                    notes.append(meaning[pair])
            else:
                notes.append("내 선택이 상대의 기대와 묶일 때, 동의한 것과 눈치로 따라간 것을 구분해요.")
            if any(sum(p[0] == c for p in positions.values()) > 1 for c in (a, b)):
                notes.append("같은 상대를 두고 합이 겹쳐 쟁합의 여지가 있어요. 한 가지 결론은 유보해요.")
            if all(k in natal for k in names) and abs(NATAL.index(names[0]) - NATAL.index(names[1])) > 1:
                notes.append("두 천간 사이에 다른 자리가 끼어 있어요.")
        if kind in JOINS:
            if target:
                evidence = "월지 본기와 같음" if target == season else "월지 본기와 다름"
                notes.append(
                    f"합의 방향은 {target}({evidence}, 같은 오행 천간 {'있음' if target in surface else '없음'}). 합화는 미정이에요."
                )
            if any(
                other in TENSION and (other in STEM_LINKS) == on_stem and set(names) & set(pos)
                for other, pos, _ in records
            ):
                notes.append("같은 자리에 긴장도 겹쳐요. 협력할 부분과 따로 정할 부분을 나눠요.")
        if kind == "형" and len(names) == 2:
            if chars[0] == chars[1]:
                notes.append(
                    "자형은 스스로 세운 기준이 지나치게 엄격하지 않은지 돌아보는 상징으로 봐요."
                )
            elif set(chars) != set("子卯"):
                notes.append("두 글자도 형으로 보는 기준이에요. 세 글자가 모인 형은 별도로 표시해요.")
        if kind == "충" and all(c in STORES for c in chars):
            notes.append(
                "습토와 조토가 만나는 묘고의 충이에요. 쌓아 둔 것을 꺼낼 때 드는 수고도 살펴요."
            )
        if kind == "반복" and positions[names[0]] == positions[names[1]]:
            notes.append("지지뿐 아니라 기둥 전체가 같아요.")
        rows.append(
            {
                "kind": kind,
                "positions": names,
                "chars": chars,
                "target": target,
                "label": "·".join(names) + " " + chars + " " + kind,
                "scope": next((k for k in reversed(LUCK) if k in names), "원국"),
                "reading": " ".join([READINGS[kind], *notes]),
            }
        )
    return rows
