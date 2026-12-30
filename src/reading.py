"""Compose independent calculations, comparison views and everyday guidance."""

import pysaju as ps

from basis import (
    GROUPS,
    HIDDEN,
    describe,
    god,
    parse,
    pillar,
    references,
    role,
    snapshot,
)
from guidance import advice, movement
from lenses import profile, viewpoints
from links import JOINS, TENSION, connections, stores
from practice import focus_for
from timing import timing
from star_estimate import estimate
from spirits_view import spirits_view


def synthesis(natal, periods, base, current, links, refs):
    dm = natal["일주"][0]
    focus = list(periods)[-1]
    focus_pillar = periods[focus]
    support = current["support"]
    delta = support - base["support"]
    additions = {}
    for label, p in periods.items():
        for c in (p[0], HIDDEN[p[1]][0]):
            additions[GROUPS[role(dm, c)]] = f"{label} {c}({god(dm, c)})"
    groups = current["groups"]
    featured = max(GROUPS, key=lambda k: groups[k] - base["groups"][k])

    def reason(key):
        return additions.get(key, f"{key} {base['groups'][key]:g} → {groups[key]:g}%")

    evidence = [f"{focus} {focus_pillar}"]
    if "식상" in additions and ("재성" in additions or groups["재성"] >= 20):
        evidence.extend([reason("식상"), reason("재성")])
        title = "만드는 힘과 감당할 몫"
        text = "기술이나 표현을 누군가에게 쓸모 있는 결과로 이어 보는 식상생재의 실마리가 있어요."
    elif "관성" in additions and ("인성" in additions or groups["인성"] >= 20):
        evidence.extend([reason("관성"), reason("인성")])
        title = "책임을 배움으로 이어 가기"
        text = "요구받은 일을 해내는 과정에서 지식과 지원을 얻는 관인상생의 가능성을 살펴요."
    elif "식상" in additions and "관성" in additions:
        evidence.extend([reason("식상"), reason("관성")])
        title = "내 방식과 외부 기준의 접점"
        text = "표현하는 힘과 통제하는 힘이 함께 보여요. 익숙한 규칙을 바꾸려면 먼저 그 규칙이 지키던 가치를 확인해요."
    else:
        evidence.append(reason(featured))
        title, text = {
            "비겁": (
                "함께할 일과 내 몫",
                "스스로 선택하는 힘과 사람에게 기대는 힘을 함께 볼 때예요. 도움을 받은 만큼 결정권도 어디까지 나눌지 정해요.",
            ),
            "식상": (
                "생각을 밖으로 꺼내기",
                "배운 것을 설명하거나 손으로 만들어 볼 때예요. 남에게 보여 주기 전에 스스로 만족하는 기준도 남겨요.",
            ),
            "재성": (
                "지켜 낼 수 있는 결실",
                "눈앞의 기회에 더해 관리할 시간과 수고를 함께 따져 봐요. 큰 제안이 꼭 많이 남는 제안은 아니에요.",
            ),
            "관성": (
                "책임의 경계 정하기",
                "외부의 기대가 선명할수록 내가 받아들일 기준을 세우는 일이 중요해져요.",
            ),
            "인성": (
                "다시 채울 수 있는 기반",
                "찾아보고 정리하는 시간이 힘을 보탤 수 있어요. 익힌 것을 꼭 성과로 증명해야 할 필요는 없어요.",
            ),
        }[featured]
    if support < 45:
        text += (
            " 받쳐 주는 뿌리가 있어도 밖으로 쓰는 힘이 더 커요. 양을 늘리기 전에 회복할 틈을 남겨요."
            if refs["roots"]
            else " 밖으로 쓰는 힘이 더 커서 혼자 떠안을 범위를 먼저 정해요."
        )
    elif support > 55:
        text += " 배움과 협력으로 힘을 얻는 쪽이 더 커요. 준비한 것을 작게 실험해 반응을 확인해요."
    else:
        text += " 나를 돕는 힘과 쓰는 힘이 비슷해서 실제 일정과 피로를 기준으로 속도를 조절해요."
    evidence.append(f"비겁·인성 {delta:+d}%p" if delta else "비겁·인성 비중 유지")
    relevant = [r for r in links if r["scope"] == focus]
    joint = next(
        (
            (a, b)
            for a in relevant
            if a["kind"] in JOINS
            for b in links
            if b["kind"] in TENSION
            and a["kind"].startswith("천간") == b["kind"].startswith("천간")
            and set(a["positions"]) & set(b["positions"])
        ),
        None,
    )
    if joint:
        evidence.extend(l["label"] for l in joint)
        shared = next(k for k in joint[0]["positions"] if k in joint[1]["positions"])
        text += f" {shared}에 연결과 긴장이 함께 보여요({joint[0]['kind']}·{joint[1]['kind']}). 함께할 목표를 정하되 서로 바꿀 수 없는 조건도 말해 두세요."
    return {"title": title, "text": text, "evidence": evidence}


def personality_view(pillars, natal, periods, links):
    model = estimate(natal, periods)
    for step in model["stages"]:
        # Recompute in the selected scope. Later combinations must not alter earlier ones.
        included = {k: v for k, v in periods.items() if k in step["weights"]}
        scoped = links if included == periods else connections(pillars, natal, included)
        step["relations"] = [
            {k: r[k] for k in ("label", "reading", "scope")}
            for r in scoped if r["kind"] in JOINS + TENSION
        ]
    return model


def read(data):
    natal, periods, solar_year = parse(data)
    cls = ps.FourPillars if len(natal) == 4 else ps.ThreePillars
    pillars = cls(*(pillar(p) for p in natal.values()))
    dm = natal["일주"][0]
    refs = references(natal, pillars)
    timeline = [
        {
            "label": "원국",
            "pillar": "",
            "title": "태어난 계절과 뿌리",
            "gods": "",
            "text": "",
            "state": snapshot(natal),
        }
    ]
    positions = natal.copy()
    for label, p in periods.items():
        positions[label] = p
        timeline.append({**movement(dm, label, p), "state": snapshot(positions)})
    base, now = timeline[0]["state"], timeline[-1]["state"]
    links = connections(pillars, natal, periods)
    notes = []
    if len(natal) < 4:
        notes.append("시주가 빠져 있어요. 강약과 뿌리, 시주에 걸리는 관계는 달라질 수 있어요.")
    if "대운" not in periods:
        notes.append("대운이 지정되지 않아 해당 단계는 제외했어요.")
    if data.get("month") == 1:
        notes.append("1월 소한 이후는 입춘 전이어서 전년도 세운과 그 연도의 대운 기준을 적용해요.")
    plan = timing(timeline, links)
    topics = advice(natal, periods, base, now, links, plan)
    focus_for(timeline, topics)
    return {
        "period": {"year": data["year"], "month": data.get("month"), "solarYear": solar_year, **periods},
        "pillars": [describe(dm, k, p) for k, p in positions.items()],
        "spirits": spirits_view(pillars, natal, periods),
        "profile": profile(natal, base),
        "references": refs,
        "timeline": timeline,
        "overview": synthesis(natal, periods, base, now, links, refs),
        "views": viewpoints(natal, refs, base, now),
        "relations": links,
        "stores": stores(positions),
        "topics": topics,
        "timing": plan,
        "personality": personality_view(pillars, natal, periods, links),
        "notes": notes,
        "notice": "전통 명리의 상징을 생활에 비춰 보는 해석이에요. 비중은 사건의 확률이 아니며 실제 여건과 상대의 의사를 먼저 살펴요.",
    }
