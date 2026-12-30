"""Keep auspicious-spirit interpretation attached to its documented calculation base."""

import pysaju as ps

from basis import pillar

NAMES = ("천을귀인", "문창", "월덕", "천덕", "월덕합", "천덕합", "금여")
LABELS = {"문창": "문창귀인", "월덕": "월덕귀인", "천덕": "천덕귀인",
          "월덕합": "월덕합", "천덕합": "천덕합", "금여": "금여"}
POSITIONS = dict(zip(("year", "month", "day", "hour"), ("연주", "월주", "일주", "시주")))


def spirits_view(pillars, natal, periods):
    calculated = {s.name: s for s in ps.find_spirits(
        pillars, extra={k: pillar(p) for k, p in periods.items()}, base="day",
        noble_geng="ox_goat", literary_xin="dog",
    )}
    positions = natal | periods
    rows = []
    for name in NAMES:
        base = "일간 " + natal["일주"][0] if name in ("천을귀인", "문창", "금여") else "월지 " + natal["월주"][1]
        found = calculated.get(name)
        slots = [POSITIONS.get(p, p) for p in found.positions] if found else []
        rows.append({"name": name, "label": LABELS.get(name, name), "basis": base,
                     "matches": [{"position": p, "pillar": positions[p],
                                  "scope": "원국" if p in natal else p} for p in slots]})
    return {"rows": rows, "rules": "일간 기준으로 천을·문창·금여를, 출생 월지 기준으로 천덕·월덕과 합을 찾아요. 庚의 천을은 丑·未, 辛의 문창은 戌을 쓰는 기준이에요. 학파에 따라 다른 표를 쓰기도 해요."}
