"""My Star's own questionnaire. Results describe the balance of these answers only."""

from collections import Counter

from basis import InputError
from personality_items import AXES, BLOCKS, ITEMS, REVISION
from personality_profiles import PORTRAITS


def questionnaire():
    return {"revision": REVISION, "items": [{"id": key, "text": text} for key, *_, text in ITEMS]}


def percent(values):
    # Bipolar scale. Compute tenths exactly so reversing the answers mirrors the chart.
    return (500 + round(sum(values) * 500 / (3 * len(values)))) / 10


def score_axis(pair, answers):
    facets = []
    values = []
    for index, (name, left, right, _) in enumerate(BLOCKS[pair]):
        part = [answers[key] * sign for key, axis, group, sign, _ in ITEMS
                if axis == pair and group == index]
        values.extend(part)
        pct = percent(part)
        facets.append({"name": name, "score": pct, "text": left if pct > 50 else right if pct < 50
                       else "두 방식이 비슷하게 나타났어요"})
    score = percent(values)
    high = max(facets, key=lambda x: x["score"])
    low = min(facets, key=lambda x: x["score"])
    strongest = max(facets, key=lambda x: abs(x["score"]-50))
    if high["score"] >= 60 and low["score"] <= 40:
        note = f'{high["text"]}. 한편 {low["text"]}. 상황에 따라 다른 쪽이 드러나는 축이에요.'
    elif all(v == 0 for v in values):
        note = "모든 답이 중간이에요. 최근 한 달의 구체적인 장면을 떠올리면 차이를 찾기 쉬워요."
    elif score == 50:
        note = "양쪽 답이 서로 균형을 이뤘어요. 아래에서 어떤 상황에 어느 쪽을 골랐는지 살펴봐요."
    else:
        note = strongest["text"] + "."
        if abs(score - 50) <= 5:
            note += " 이 축의 전체 응답은 양쪽이 가까워요."
    return {"pair": pair, "score": score, "letter": pair[0] if score > 50 else pair[1] if score < 50 else "X",
            "near": abs(score - 50) <= 5, "facets": facets, "note": note}


def portrait(code):
    title, talent, social, watch, try_it = PORTRAITS[code]
    return {"type": code, "title": title, "talent": talent, "social": social,
            "watch": watch, "experiment": try_it}


def assess(data):
    if not isinstance(data, dict) or set(data) != {"revision", "answers"}:
        raise InputError("검사 버전과 응답만 보내 주세요.")
    if data["revision"] != REVISION:
        raise InputError("문항 버전이 달라졌어요. 페이지를 새로 열어 주세요.")
    answers = data["answers"]
    if not isinstance(answers, dict) or set(answers) != {row[0] for row in ITEMS}:
        raise InputError("96문항에 모두 답했는지 확인해 주세요.")
    if any(type(v) is not int or not -3 <= v <= 3 for v in answers.values()):
        raise InputError("각 응답은 -3에서 3 사이의 정수여야 해요.")
    axes = [score_axis(pair, answers) for pair in AXES]
    code = "".join(a["letter"] for a in axes)
    counts = Counter(answers.values())
    flags = []
    if len(counts) == 1:
        flags.append("모든 문항에 같은 답을 골랐어요. 서로 반대되는 문항이 상쇄돼 네 축 모두 구분하기 어려워요.")
    elif counts[0] >= len(ITEMS) // 2:
        flags.append("중간을 고른 문항이 절반 이상이에요. 유형보다 답이 뚜렷했던 상황부터 살펴봐요.")
    elif max(counts.values()) >= len(ITEMS) * 0.85:
        flags.append("대부분 같은 답을 골랐어요. 반대 방향의 문항에도 같은 답을 의도했는지 살펴봐요.")
    if "X" in code:
        flags.append("X는 점수가 같은 축이에요. 현재 응답만으로 어느 한쪽을 고르기 어려워요.")
    # Do not force a winner. Show a second portrait only if a single axis separates them.
    candidates = []
    if code.count("X") == 1:
        candidates = [portrait(code.replace("X", c)) for c in AXES[code.index("X")]]
    elif "X" not in code:
        closest = min(range(4), key=lambda i: abs(axes[i]["score"] - 50))
        if axes[closest]["near"]:
            other = AXES[closest].replace(code[closest], "")
            candidates.append(portrait(code[:closest] + other + code[closest+1:]))
    return {
        "revision": REVISION, "type": code, "axes": axes, "flags": flags,
        "portrait": portrait(code) if code in PORTRAITS else None,
        "alternatives": candidates, "neutral": counts[0],
    }
