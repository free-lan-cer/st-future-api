"""Small, stateless planning prompts. No free text, images or raw readings."""

import re

from basis import GODS, InputError

# Try, continue, observe, reflect. The goal and wording remain the user's own.
AREAS = {
    "work": (
        "맡아 보고 싶은 일 하나를 골라 실제 하루에 어떤 일을 하는지 찾아봐요.",
        "이번 주 작업 하나를 골라 내가 바꾼 점을 전후 두 줄로 남겨요.",
        "지금 하는 일과 원하는 일의 시간·역할·보상을 같은 기준으로 비교해요.",
        "어떤 일을 할 때 시간을 들인 만큼 보람이 남았나요?",
    ),
    "money": (
        "최근 일주일 지출에서 계속 쓰고 싶은 항목 하나에 표시해요.",
        "계획한 금액과 실제로 쓴 금액의 차이가 큰 항목 하나를 확인해요.",
        "이번 달 꼭 필요한 지출과 미룰 수 있는 지출을 나눠 봐요.",
        "줄여도 생활에 불편이 없었던 비용이 있었나요?",
    ),
    "care": (
        "일상에서 마음이 편해지는 활동 하나에 오늘 10분을 내어 줘요.",
        "이미 하는 일 하나에 쉬는 시간을 붙여 이틀만 이어 가요.",
        "하루 중 기운이 남는 시간과 쉽게 지치는 시간을 한 번씩 기록해요.",
        "다음 날에도 무리 없이 다시 하고 싶은 건 무엇인가요?",
    ),
    "people": (
        "함께 있을 때 편안했던 순간을 하나 떠올리고 그 이유를 적어 봐요.",
        "서로 동의한 작은 약속 하나를 지키고 두 사람 모두 편했는지 돌아봐요.",
        "내가 바라는 것과 상대가 직접 말한 것을 한 줄씩 나눠 적어요.",
        "서로 원한 만큼만 시간을 쓰고 거절할 여지도 있었나요?",
    ),
    "learn": (
        "궁금한 질문 하나를 적고 답을 찾을 자료 한 개만 골라요.",
        "배운 내용 하나를 자료를 덮고 세 문장으로 다시 설명해 봐요.",
        "이미 아는 부분과 설명이 막히는 부분을 나눠 다음 질문을 정해요.",
        "처음에는 어려웠지만 이제 예를 들어 설명할 수 있는 건 뭔가요?",
    ),
    "create": (
        "떠오른 장면을 한 컷, 한 문장, 한 소절 중 편한 형태로 남겨요.",
        "미완성인 부분 한 곳을 골라 다른 사람이 볼 수 있는 초안으로 마무리해요.",
        "지금 만든 것을 다시 보고 꼭 살릴 부분 하나에 표시해요.",
        "다시 만들고 싶을 만큼 즐거웠던 부분은 어디였나요?",
    ),
    "travel": (
        "가 보고 싶은 곳 한 곳을 고르고 그곳에서 보낼 반나절을 그려 봐요.",
        "이동 시간과 쉬는 시간을 모두 넣어 하루 동선을 그려 봐요.",
        "쓸 수 있는 시간과 비용 안에서 가능한 장소 두 곳을 비교해요.",
        "이 경험에서 일상으로 가져오고 싶은 장면이 있나요?",
    ),
    "life": (
        "원하는 일상이 이미 찾아왔다고 상상하고 그날 아침의 장면을 적어요.",
        "이번 주 한 번 더 해 보고 싶은 일을 달력의 빈칸에 넣어요.",
        "지난주에 여유가 생겼던 날을 떠올리고 어떤 조건이 달랐는지 적어요.",
        "다시 해 보고 싶은 순간과 덜어 내고 싶은 부담은 무엇인가요?",
    ),
}
STYLES = {
    "비견": "내가 순서를 결정할 수 있는 부분부터 골라 봐요.",
    "겁재": "혼자 할 부분과 함께하면 더 쉬운 부분을 나눠 봐요.",
    "식신": "익숙한 방식으로 한 번 끝내고 다음에 한 곳만 다듬어요.",
    "상관": "늘 하던 순서에서 불편했던 절차 하나를 바꿔 봐요.",
    "편재": "떠오른 방법 중 지금 가진 도구로 가능한 것부터 해 봐요.",
    "정재": "시간이나 비용의 상한을 먼저 적고 그 안에서 해 봐요.",
    "편관": "가장 부담되는 지점에 멈출 기준을 정해 둬요.",
    "정관": "어디까지 하면 끝인지 한 문장으로 써 두면 편해요.",
    "편인": "익숙한 답을 잠시 접어 두고 전혀 다른 예를 찾아봐요.",
    "정인": "도움이 됐던 사례를 골라 내 말로 다시 정리해 봐요.",
}
MOTIFS = {
    "begin": "완성도보다 한 번 시도했을 때 알게 되는 것에 주목해요.",
    "build": "이미 효과가 있었던 방식을 한 번 더 쓸 수 있을지 봐요.",
    "connect": "도움이 필요하다면 서로 부담 없는 범위가 어디까지인지 생각해요.",
    "review": "직접 확인한 내용과 내 추측을 따로 적어 봐요.",
    "protect": "요청이나 거절이 있었다면 그 선을 지키고 내 몫만 정해요.",
    "wait": "기다리는 동안 확인할 수 있는 사실만 모아 봐요.",
    "leave": "이미 들인 시간 때문에 계속 붙잡고 있는 부분이 있는지 봐요.",
    "heal": "쉬고 난 뒤에도 같은 방향이 좋은지 다시 생각해 봐요.",
}
PREFERENCES = {
    "E": "말로 먼저 풀어 보고",
    "I": "혼자 떠올려 보고",
    "S": "최근의 구체적인 장면을",
    "N": "앞으로 가능한 모습을",
    "T": "들인 시간과 얻은 변화를",
    "F": "내 마음과 주변에 미친 영향을",
    "J": "언제 다시 볼지 날짜를 정해 둬요.",
    "P": "한번 해 본 뒤 다음 방법을 골라도 좋아요.",
}


def validate(data):
    if not isinstance(data, dict) or data.keys() - {"area", "state", "saju", "tarot", "mbti"}:
        raise InputError("목표 분야와 진행 상태, 선택한 분류만 보내 주세요.")
    if not isinstance(data.get("area"), str) or data["area"] not in AREAS:
        raise InputError("목표 분야를 확인해 주세요.")
    if data.get("state") not in ("plan", "active", "pause", "done"):
        raise InputError("진행 상태를 확인해 주세요.")
    if "saju" in data:
        saju = data["saju"]
        if (
            not isinstance(saju, dict)
            or set(saju) not in ({"upper", "lower"}, {"upper", "lower", "period"})
            or any(g not in GODS for g in saju.values())
        ):
            raise InputError("월주와 선택한 운의 십성을 확인해 주세요.")
    if "tarot" in data and (not isinstance(data["tarot"], str) or data["tarot"] not in MOTIFS):
        raise InputError("타로의 해석 주제를 확인해 주세요.")
    if "mbti" in data:
        m = data["mbti"]
        if (
            not isinstance(m, dict)
            or set(m) != {"type", "frame"}
            or m["frame"] not in ("now", "past", "unknown")
            or not isinstance(m["type"], str)
            or not re.fullmatch("[EIX][SNX][TFX][JPX]", m["type"])
        ):
            raise InputError("검사 시점과 선호 방향을 확인해 주세요.")


def preference(test):
    if test["frame"] == "past":
        return "어릴 때 시간 가는 줄 모르고 했던 일에서 지금도 즐거운 부분이 있나요?"
    if test["frame"] == "unknown":
        return "예전에 검사했을 때 편했던 방식이 지금도 잘 맞는지 먼저 떠올려 봐요."
    e, s, t, j = test["type"]
    parts = []
    if e != "X" or s != "X":
        parts.append(
            (PREFERENCES[e] + " " if e != "X" else "")
            + PREFERENCES.get(s, "원하는 변화를")
            + " 한 줄로 적어요."
        )
    if t != "X":
        parts.append(PREFERENCES[t] + " 돌아봐요.")
    if j != "X":
        parts.append(PREFERENCES[j])
    return " ".join(parts) or "선호가 비슷하게 나왔어요. 두 방식을 번갈아 써 보고 더 편한 쪽을 남겨요."


def combine(data):
    """Resolve specific tensions between selected lenses without inferring a result."""
    if data["state"] in ("pause", "done"):
        return ""
    s = data.get("saju", {})
    god = s.get("period", s.get("lower"))
    motif = data.get("tarot")
    test = data.get("mbti", {})
    code = test["type"] if test.get("frame") == "now" else "XXXX"
    if motif in ("protect", "wait", "leave", "heal"):
        if god in ("겁재", "편재", "상관") or "E" in code:
            return "누군가와 함께하고 싶어도 지금은 제안을 보내기 전에 내가 감당할 수 있는 몫부터 적어 봐요."
        if "J" in code or god in ("정관", "정재"):
            return "완료할 날짜 대신, 다시 살펴볼 날짜 하나만 달력에 표시해요."
        return ""
    if motif == "review" and ("N" in code or god in ("편인", "편재")):
        return "새로 떠오른 가능성 옆에 실제로 확인한 근거를 하나씩 붙여 봐요. 빈칸은 다음에 알아볼 질문이에요."
    if (motif == "connect" or god == "겁재") and "I" in code:
        return "혼자 초안을 먼저 적고, 의견이 필요한 한 부분만 편한 사람 한 명에게 물어봐요."
    if motif == "begin" and (god in ("정재", "정관", "정인") or "J" in code):
        return "시작 전에 준비를 어디까지 할지 정해요. 준비가 끝나면 그날 바로 한 번 시험해 봐요."
    if motif == "build" and (god in ("편인", "상관", "편재") or "P" in code):
        return "큰 틀은 지난번과 같게 두고, 궁금했던 방법 하나만 바꿔서 차이를 살펴요."
    if god in ("식신", "정관", "정재") and "P" in code:
        return "끝났다고 볼 기준 하나만 정하고 순서와 방법은 그날 골라도 돼요."
    if god in ("편인", "상관") and "S" in code:
        return "최근 직접 겪은 불편 하나를 고르고, 익숙한 방식과 새 방법을 한 번씩 비교해 봐요."
    if god in ("비견", "정인", "편인") and "E" in code:
        return "먼저 소리 내어 설명한 다음, 말하다 발견한 질문 하나를 혼자 더 파고들어 봐요."
    return ""


def plan(data):
    validate(data)
    start, keep, observe, review = AREAS[data["area"]]
    state, motif = data["state"], data.get("tarot")
    # An explicit pause or completion takes precedence over symbolic cues.
    if state == "done":
        label, action = "이룬 뒤 돌아보기", "여기까지 오는 데 가장 도움이 된 행동을 한 가지 기록해요."
    elif state == "pause":
        label, action = "잠시 쉬어 가기", "부담이 줄어들려면 무엇이 달라져야 하는지 적고 다시 볼 날만 정해요."
    elif motif in ("protect", "wait", "leave", "heal", "review"):
        label, action = "결정 전 확인", observe
    elif state == "active" or motif == "build":
        label, action = "이어 가는 방법", keep
    else:
        label, action = "작은 시작", start

    lenses = []
    if "saju" in data:
        s = data["saju"]
        gods = list(dict.fromkeys([s["lower"], s["upper"]]))
        if "period" in s:
            gods = list(dict.fromkeys([s["period"], *gods]))
        lenses.append({"source": "saju", "text": " ".join(STYLES[g] for g in gods[:2])})
    if "mbti" in data:
        lenses.append({"source": "mbti", "text": preference(data["mbti"])})
    if motif:
        lenses.append({"source": "tarot", "text": MOTIFS[motif]})
    return {
        "label": label,
        "action": action,
        "review": review,
        "lenses": lenses if state not in ("pause", "done") else [],
        "combination": combine(data),
    }
