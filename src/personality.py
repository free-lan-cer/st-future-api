"""My Star's own questionnaire. Results describe the balance of these answers only."""

from collections import Counter

from basis import InputError
import personality_items as legacy
import scenarios
import scenarios_v3 as current
from personality_items import AXES
from personality_profiles import PORTRAITS


def questionnaire(revision=current.REVISION):
    if revision == legacy.REVISION:
        items = [{"id": key, "text": text} for key, *_, text in legacy.ITEMS]
    elif revision in (scenarios.REVISION, current.REVISION):
        bank = current if revision == current.REVISION else scenarios
        items = [{"id": key, "text": text, "a": a, "b": b}
                 for key, _, _, _, text, a, b in bank.ITEMS]
    else:
        raise InputError("지원하지 않는 검사 버전이에요.")
    return {"revision": revision, "items": items}


def percent(total, units):
    # Integer totals preserve exact ties, including mirrored A/B responses.
    return (500 + round(total * 500 / (3 * units))) / 10


def tie_preference(pair, facets, answers):
    # A tie in strength need not imply equal breadth or frequency. Preserve the 50% bar.
    choices = [(answers[k], s) for k, axis, _, s, *_ in current.ITEMS if axis == pair]
    if max(Counter(v for v, _ in choices).values()) >= 0.85 * len(choices):
        return "X", ""
    for side, multiplier in zip(pair, (1, -1)):
        broad = [f["name"] for f in facets if (f["score"] - 50) * multiplier > 0]
        if len(broad) >= 3:
            return side, f"강도는 동점이지만 5개 주제 중 {len(broad)}개에서 {side} 쪽이 앞서 대표 글자로 표시했어요."
    for side, multiplier in zip(pair, (1, -1)):
        count = sum(v * s * multiplier > 0 for v, s in choices)
        if count >= 13:
            return side, f"강도는 동점이지만 25문항 중 {count}번 {side} 쪽을 골라 대표 글자로 표시했어요."
    return "X", ""


def score_axis(pair, answers, bank):
    facets = []
    total = units = 0
    has_response = False
    for index, (name, left, right, _) in enumerate(bank.BLOCKS[pair]):
        part = [(answers[key], sign) for key, axis, group, sign, *_ in bank.ITEMS
                if axis == pair and group == index]
        # Five paired items: each presentation direction gets six units (3x2 or 2x3).
        # The legacy statements have exactly three of each, so their scores are unchanged.
        counts = Counter(sign for _, sign in part)
        value = sum(answer * sign * (6 // counts[sign]) for answer, sign in part)
        total += value
        units += 12
        has_response |= any(answer != 0 for answer, _ in part)
        pct = percent(value, 12)
        facets.append({"name": name, "score": pct, "text": left if pct > 50 else right if pct < 50
                       else "두 방식이 비슷하게 나타났어요"})
    score = percent(total, units)
    high = max(facets, key=lambda x: x["score"])
    low = min(facets, key=lambda x: x["score"])
    strongest = max(facets, key=lambda x: abs(x["score"]-50))
    if (bank is not legacy and pair == "SN" and facets[0]["score"] <= 40
            and facets[4]["score"] >= 60):
        note = ("처음에는 전체 그림을 잡고, 실행할 때는 지금 쓸 수 있는 방법을 먼저 찾아요. "
                "큰 흐름을 읽는 시선과 구체적인 쓰임을 따지는 습관이 함께 보여요.")
    elif high["score"] >= 60 and low["score"] <= 40:
        note = f'{high["text"]}. 한편 {low["text"]}. 상황에 따라 다른 쪽이 드러나는 축이에요.'
    elif not has_response:
        note = "모든 답이 중간이에요. 당시의 구체적인 장면을 떠올리면 차이를 찾기 쉬워요."
    elif score == 50:
        note = "양쪽 답이 서로 균형을 이뤘어요. 아래에서 어떤 상황에 어느 쪽을 골랐는지 살펴봐요."
    else:
        note = strongest["text"] + "."
        if abs(score - 50) <= 5:
            note += " 이 축의 전체 응답은 양쪽이 가까워요."
    letter = pair[0] if score > 50 else pair[1] if score < 50 else "X"
    reason = ""
    if score == 50 and bank is current:
        letter, reason = tie_preference(pair, facets, answers)
    return {"pair": pair, "score": score, "letter": letter, "tieReason": reason,
            "near": abs(score - 50) <= 5, "facets": facets, "note": note}


def portrait(code):
    title, talent, social, watch, try_it = PORTRAITS[code]
    return {"type": code, "title": title, "talent": talent, "social": social,
            "watch": watch, "experiment": try_it}


def assess(data):
    if not isinstance(data, dict) or set(data) != {"revision", "answers"}:
        raise InputError("검사 버전과 응답만 보내 주세요.")
    if data["revision"] == current.REVISION:
        bank = current
    elif data["revision"] == scenarios.REVISION:
        bank = scenarios
    elif data["revision"] == legacy.REVISION:
        bank = legacy
    else:
        raise InputError("문항 버전이 달라졌어요. 페이지를 새로 열어 주세요.")
    answers = data["answers"]
    if not isinstance(answers, dict) or set(answers) != {row[0] for row in bank.ITEMS}:
        raise InputError(f"{len(bank.ITEMS)}문항에 모두 답했는지 확인해 주세요.")
    if any(type(v) is not int or not -3 <= v <= 3 for v in answers.values()):
        raise InputError("각 응답은 -3에서 3 사이의 정수여야 해요.")
    axes = [score_axis(pair, answers, bank) for pair in AXES]
    code = "".join(a["letter"] for a in axes)
    counts = Counter(answers.values())
    flags = []
    if len(counts) == 1:
        flags.append("모든 문항에 같은 답을 골랐어요. 서로 반대되는 문항이 상쇄돼 네 축 모두 구분하기 어려워요.")
    elif counts[0] >= len(bank.ITEMS) // 2:
        flags.append("중간을 고른 문항이 절반 이상이에요. 유형보다 답이 뚜렷했던 상황부터 살펴봐요.")
    elif max(counts.values()) >= len(bank.ITEMS) * 0.85:
        flags.append("대부분 같은 답을 골랐어요. 반대 방향의 문항에도 같은 답을 의도했는지 살펴봐요.")
    if "X" in code:
        flags.append("점수가 같은 축은 양쪽 글자를 함께 표시해요. 상황별 응답에서 차이를 살펴보세요.")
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
        "revision": bank.REVISION, "type": code, "axes": axes, "flags": flags,
        "portrait": portrait(code) if code in PORTRAITS else None,
        "alternatives": candidates, "neutral": counts[0],
    }
