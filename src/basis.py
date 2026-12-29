"""Calendar-independent facts. The client resolves Korean time, solar terms and decade boundaries."""

import math

import pysaju as ps

STEMS = "甲乙丙丁戊己庚辛壬癸"
BRANCHES = "子丑寅卯辰巳午未申酉戌亥"
KSTEMS = "갑을병정무기경신임계"
KBRANCHES = "자축인묘진사오미신유술해"
ELEMENTS = "목화토금수"
GROUPS = ("비겁", "식상", "재성", "관성", "인성")
GODS = ["비견", "겁재", "식신", "상관", "편재", "정재", "편관", "정관", "편인", "정인"]
# Main qi first, using the same hidden-stem convention as the web chart.
HIDDEN = dict(
    zip(
        BRANCHES,
        [
            "癸",
            "己癸辛",
            "甲丙戊",
            "乙",
            "戊乙癸",
            "丙戊庚",
            "丁己",
            "己丁乙",
            "庚壬戊",
            "辛",
            "戊辛丁",
            "壬甲",
        ],
    )
)
SHARES = {1: (1,), 2: (0.7, 0.3), 3: (0.6, 0.3, 0.1)}
WEIGHTS = {
    "연주": (10, 12),
    "월주": (12, 30),
    "일주": (0, 14),
    "시주": (10, 12),
    "대운": (8, 12),
    "세운": (6, 8),
    "월운": (3, 5),
}
NATAL = ("연주", "월주", "일주", "시주")
LUCK = ("대운", "세운", "월운")
# Non-physical, ordinal climate indices. Ordering starts with 子.
HEAT = (-3, -2, -1, 0, 0, 2, 3, 2, 1, 0, -1, -2)
MOIST = (1, 2, 0, 0, 1, 0, -1, -2, -1, -2, -2, 1)


class InputError(ValueError):
    pass


def pair(n):
    return STEMS[n % 10] + BRANCHES[n % 12]


CYCLE = frozenset(pair(i) for i in range(60))


def parse(data):
    if not isinstance(data, dict) or set(data) - {"chart", "year", "month", "decade"}:
        raise InputError("chart, year, month, decade만 입력해 주세요.")
    chart, year = data.get("chart"), data.get("year")
    month, decade = data.get("month"), data.get("decade")
    if not isinstance(chart, list) or len(chart) not in (3, 4):
        raise InputError("연주·월주·일주 순으로 입력하고 시간은 알 때만 추가해 주세요.")
    if type(year) is not int or not 1900 <= year <= 2162:
        raise InputError("분석 연도는 1900~2162년이에요.")
    if month is not None and (type(month) is not int or not 1 <= month <= 12):
        raise InputError("월은 1~12 사이의 정수로 입력해 주세요.")
    if any(
        not isinstance(p, str) or p not in CYCLE for p in chart + ([] if decade is None else [decade])
    ):
        raise InputError("각 기둥은 육십갑자의 한자 두 글자로 입력해 주세요.")
    natal = dict(zip(NATAL, chart))
    # An optional month denotes the interval AFTER that Gregorian month's jie.
    # January is still inside the previous spring-to-spring year.
    solar_year = year - int(month == 1)
    periods = {"대운": decade} if decade else {}
    periods["세운"] = pair(solar_year - 4)
    if month:
        periods["월운"] = pair((solar_year - 4) * 12 + 2 + (month - 2) % 12)
    return natal, periods, solar_year


def pillar(pair):
    return ps.Pillar(KSTEMS[STEMS.index(pair[0])], KBRANCHES[BRANCHES.index(pair[1])])


def element(stem):
    return STEMS.index(stem) // 2


def role(dm, stem):
    return (element(stem) - element(dm)) % 5


def god(dm, stem):
    return GODS[role(dm, stem) * 2 + (STEMS.index(stem) - STEMS.index(dm)) % 2]


def describe(dm, label, p):
    main = HIDDEN[p[1]][0]
    return {
        "label": label,
        "pillar": p,
        "upper": god(dm, p[0]),
        "lower": god(dm, main),
        "hidden": [{"stem": c, "god": god(dm, c)} for c in HIDDEN[p[1]]],
    }


def snapshot(positions):
    dm = positions["일주"][0]
    values = [0.0] * 5
    soil = 0
    for name, p in positions.items():
        upper, lower = WEIGHTS[name]
        values[element(p[0])] += upper
        hidden = HIDDEN[p[1]]
        for stem, share in zip(hidden, SHARES[len(hidden)]):
            values[element(stem)] += lower * share
        soil += (int(p[1] in "辰丑") - int(p[1] in "未戌")) * (lower / 12 if name in LUCK else 1)
    ratios = [100 * x / sum(values) for x in values]
    groups = {g: ratios[(element(dm) + i) % 5] for i, g in enumerate(GROUPS)}
    support = math.floor(groups["비겁"] + groups["인성"] + 0.5)
    level = (
        "신약"
        if support < 35
        else "신약 쪽"
        if support < 45
        else "중화권"
        if support <= 55
        else "신강 쪽"
        if support <= 65
        else "신강"
    )
    birth = BRANCHES.index(positions["월주"][1])
    heat = HEAT[birth] + (ratios[1] - ratios[4]) / 15
    damp = MOIST[birth] + (ratios[4] - ratios[1]) / 20 + soil * 0.6
    if "월운" in positions:
        current = BRANCHES.index(positions["월운"][1])
        heat += HEAT[current] * 0.4
        damp += MOIST[current] * 0.4
    heat_label = "한기" if heat <= -1 else "열기" if heat >= 1 else "한열 균형"
    damp_label = "건조" if damp <= -1 else "습윤" if damp >= 1 else "조습 균형"
    return {
        "support": support,
        "level": level,
        "groups": {k: round(v, 1) for k, v in groups.items()},
        "heat": round(heat, 2),
        "moisture": round(damp, 2),
        "climate": heat_label + " · " + damp_label,
    }


def references(natal, pillars):
    dm = natal["일주"][0]
    roots, visible = [], []
    for label, p in natal.items():
        for c in HIDDEN[p[1]]:
            if element(c) == element(dm):
                roots.append(f"{label} {p[1]} 속 {c}")
            if any(q[0] == c for n, q in natal.items() if n != "일주"):
                visible.append(f"{label} {p[1]} 속 {c}({god(dm, c)})")
    climate = ps.get_climate_yongsin(pillars)
    result = {
        "roots": roots,
        "revealed": visible,
        "climateStems": list(climate.stems),
        "climateElements": list(climate.elements),
        "present": list(climate.revealed),
        "seasonLead": climate.from_season_lead,
        "gains": None,
        "pattern": None,
        "balance": [],
    }
    if len(natal) == 4:
        s = ps.get_day_master_strength(pillars)
        result["gains"] = {
            "level": s.level,
            "득령": s.in_season,
            "득지": s.on_day_branch,
            "득세": s.with_support,
        }
        result["balance"] = list(ps.get_balance_yongsin(pillars).elements)
        g = ps.get_gyeokguk(pillars)
        result["pattern"] = {
            "name": g.name,
            "source": {
                "main": "본기",
                "revealed": "투출",
                "prosperity": "건록 자리",
                "blade": "양인 자리",
            }[g.reason],
            "stem": g.stem,
            "main": ps.get_gyeokguk(pillars, source="main").name,
        }
    return result
