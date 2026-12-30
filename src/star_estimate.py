"""A symbolic translation, deliberately independent of the questionnaire."""

from collections import Counter

from basis import HIDDEN, SHARES, WEIGHTS, god
from personality_items import AXES

# Illustrative coordinates for E, S, T, J. No fitted parameters.
# Axis relevance separates cognition/recharging from resources/task organisation.
RELEVANCE = {
    "비겁": (1.5, 0.6, 0.6, 0.6),
    "식상": (1.0, 1.2, 0.6, 0.7),
    "재성": (0.6, 0.6, 1.1, 1.3),
    "관성": (0.6, 0.7, 1.2, 1.4),
    "인성": (2.5, 3.0, 0.7, 0.6),
}
GROUP = {g: group for group, gods in {
    "비겁": ("비견", "겁재"), "식상": ("식신", "상관"),
    "재성": ("편재", "정재"), "관성": ("편관", "정관"),
    "인성": ("편인", "정인"),
}.items() for g in gods}

SYMBOLS = {
    "비견": ((28, 55, 60, 50), "스스로 기준을 세우고 혼자 결정하는 모습"),
    "겁재": ((80, 53, 48, 30), "여럿과 어울리며 기회를 먼저 잡는 모습"),
    "식신": ((45, 78, 33, 54), "직접 손으로 익히고 주변을 챙기는 모습"),
    "상관": ((72, 22, 62, 18), "새로운 생각을 말로 꺼내고 관행에 질문하는 모습"),
    "편재": ((82, 55, 56, 20), "사람을 만나며 상황에 따라 방향을 바꾸는 모습"),
    "정재": ((42, 87, 64, 86), "시간과 비용을 따져 계획대로 운영하는 모습"),
    "편관": ((60, 62, 82, 70), "압박이 있을 때 기준을 정하고 결단하는 모습"),
    "정관": ((51, 66, 64, 90), "약속과 절차를 분명히 하고 책임지는 모습"),
    "편인": ((15, 12, 58, 30), "혼자 탐구하며 뜻밖의 연결을 찾는 모습"),
    "정인": ((25, 34, 22, 64), "차분히 맥락을 읽고 상대의 입장을 헤아리는 모습"),
}


def component(dm, positions, label, context=None):
    context = context or positions
    exposed = {p[0] for k, p in context.items() if k != "일주"}
    rooted = {c for p in context.values() for c in HIDDEN[p[1]]}
    def activation(c):
        return 1.25 if c in exposed and c in rooted else 1.0
    factors = Counter()
    main_only = Counter()
    rows = []
    for name, pillar in positions.items():
        stem, branch = WEIGHTS[name]
        # A visible month stem describes the habitual mental stance as well as the month branch.
        if name == "월주":
            stem = 24
        stem *= activation(pillar[0])
        upper_god = god(dm, pillar[0]) if stem else "일간"
        if stem:
            factors[upper_god] += stem
            main_only[upper_god] += stem
        hidden = HIDDEN[pillar[1]]
        allocation = [share * activation(item)
                      for item, share in zip(hidden, SHARES[len(hidden)])]
        share_total = sum(allocation)
        main_only[god(dm, hidden[0])] += branch
        row = {"name": name, "pillar": pillar, "upper": upper_god,
               "stemWeight": stem, "branchWeight": branch,
               "activated": activation(pillar[0]) > 1, "hidden": []}
        for item, share in zip(hidden, (v / share_total for v in allocation)):
            symbol = god(dm, item)
            factors[symbol] += branch * share
            row["hidden"].append({"stem": item, "god": symbol, "percent": round(share * 100, 1),
                                  "activated": activation(item) > 1,
                                  "weight": round(branch * share, 2)})
        rows.append(row)
    total = sum(factors.values())
    def coordinates(distribution):
        return [
            sum(SYMBOLS[g][0][i] * value * RELEVANCE[GROUP[g]][i]
                for g, value in distribution.items()) /
            sum(value * RELEVANCE[GROUP[g]][i] for g, value in distribution.items())
            for i in range(len(AXES))
        ]
    axis_evidence = []
    for i, pair in enumerate(AXES):
        effective = {g: v * RELEVANCE[GROUP[g]][i] for g, v in factors.items()}
        denom = sum(effective.values())
        axis_evidence.append({"pair": pair, "gods": [
            {"god": g, "percent": round(v / denom * 100, 1),
             "coordinate": SYMBOLS[g][0][i], "relevance": RELEVANCE[GROUP[g]][i]}
            for g, v in sorted(effective.items(), key=lambda kv: -kv[1])
        ]})
    # Include ties rather than arbitrarily selecting one symbol.
    main = [g for g, value in factors.items() if value == max(factors.values())]
    return {"label": label, "pillar": positions.get(label, ""), "scores": coordinates(factors),
            "mainOnly": coordinates(main_only), "axisEvidence": axis_evidence, "rows": rows, "total": round(total, 2),
            "dominant": "·".join(main), "note": ", ".join(SYMBOLS[g][1] for g in main)}


def stage(key, label, sources, weights):
    def blend(field):
        return [round(sum(s[field][i] * weights[s["label"]] for s in sources) / 100, 1)
                for i in range(len(AXES))]
    scores = blend("scores")
    code = "".join(pair[0] if score > 50 else pair[1] if score < 50 else "X"
                   for pair, score in zip(AXES, scores))
    return {"key": key, "label": label, "type": code, "weights": weights, "scores": scores,
            "mainOnly": blend("mainOnly")}


def estimate(natal, periods):
    dm = natal["일주"][0]
    sources = [component(dm, natal, "원국")]
    weights = {"원국": 100}
    stages = [stage("base", "원국", sources, weights)]
    for label, key, share in (("대운", "decade", 25), ("세운", "year", 10)):
        if label in periods:
            sources.append(component(dm, {label: periods[label]}, label, natal))
            weights = {**weights, "원국": weights["원국"] - share, label: share}
            title = "세운까지 반영" if label == "세운" and "대운" in weights else label + " 반영"
            stages.append(stage(key, title, sources, weights))
    for source in sources:
        source.pop("mainOnly")
        source["scores"] = [round(v, 1) for v in source["scores"]]
    return {"stages": stages, "sources": sources, "method": "axis-context-v2"}
