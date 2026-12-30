"""Explain the incremental change, separately from the underlying chart and the longer cycle."""

from basis import GROUPS
from links import JOINS, TENSION

# Row = strongest natal group, column = largest positive change over the preceding layer.
TRANSITIONS = {
    "비겁": {
        "비겁": "직접 결정하는 강점이 한층 드러나요. 혼자 정해도 되는 일과 함께 정할 일을 먼저 가려 보세요.",
        "식상": "머릿속에 두었던 내 방식을 다른 사람이 볼 수 있게 꺼내기 좋은 흐름이에요.",
        "재성": "내 방식대로 해 온 일에 얼마의 시간과 비용이 드는지 따져 볼 때예요.",
        "관성": "내가 원하는 방식과 주변에서 기대하는 역할 사이에 조율이 필요할 수 있어요.",
        "인성": "혼자 풀던 문제에 다른 사람의 경험을 빌려 오면 막힌 지점을 찾기 쉬워요.",
    },
    "식상": {
        "비겁": "직접 만들고 표현하던 일에서 어디까지 내가 정할지, 누구와 나눌지가 중요해져요.",
        "식상": "아이디어가 많을수록 끝까지 보여 줄 한 가지를 고르는 게 더 중요해져요.",
        "재성": "만들고 보여 주는 강점을 실제 쓰임과 보상으로 연결해 볼 때예요.",
        "관성": "자유롭게 시도하던 방식에 마감이나 평가 기준을 맞춰 볼 때예요.",
        "인성": "계속 만들어 내느라 미뤘던 공부나 휴식이 다음 작업에 도움이 될 수 있어요.",
    },
    "재성": {
        "비겁": "혼자 관리하던 돈과 일정을 나누려면 각자의 결정권과 부담도 함께 정해야 해요.",
        "식상": "쓰임새와 비용을 잘 따지는 강점에, 직접 만들고 보여 주는 힘이 더해져요.",
        "재성": "관리할 일이 늘어날 때예요. 챙길 항목을 더 늘리기 전에 남는 시간부터 살펴요.",
        "관성": "시간과 비용을 챙기는 데서 한발 더 나아가 누가 어디까지 책임질지 정하는 게 중요해져요.",
        "인성": "당장 쓸모를 따지느라 미룬 배움과 휴식에 시간을 내 볼 만해요.",
    },
    "관성": {
        "비겁": "주어진 역할을 잘 해내려면 내 판단으로 바꿀 수 있는 범위도 필요해져요.",
        "식상": "지켜야 할 기준은 익숙한 편이에요. 그 안에서 내 방식으로 개선할 여지를 찾아봐요.",
        "재성": "책임을 다하는 데 쓴 시간과 실제로 돌아온 보상을 나란히 볼 때예요.",
        "관성": "약속을 지키려는 마음에 다른 사람의 책임까지 떠맡고 있지는 않은지 살펴봐요.",
        "인성": "까다로운 역할을 혼자 감당하기보다 교육이나 경험자의 지원을 활용하기 좋아요.",
    },
    "인성": {
        "비겁": "충분히 알아본 문제라면 다른 사람의 답을 더 찾기 전에 내 기준을 세워 봐요.",
        "식상": "깊이 익힌 것을 직접 써 보거나 설명하면서 내 것으로 만들기 좋은 흐름이에요.",
        "재성": "오랫동안 배워 온 것 가운데 실제 생활에 쓸 수 있는 부분을 골라 볼 때예요.",
        "관성": "준비해 온 지식을 마감이나 역할이 분명한 일에 적용해 보기 좋아요.",
        "인성": "더 깊이 알아볼 여유를 살리되, 답이 필요한 일에는 조사할 기한도 정해 둬요.",
    },
}

# Each pair is a smaller and a wider version of the same experiment.
ACTIONS = {
    "비견": ("혼자 정할 수 있는 한 단계만 골라 끝내고 나머지는 도움을 청해요.", "방법과 일정 중 하나를 직접 정해 보고 전보다 빨라진 부분을 기록해요."),
    "겁재": ("함께할 일이 생기면 내가 맡을 수 있는 시간부터 말해요.", "잘하는 일이 다른 사람과 한 건을 나눠 맡고 각자 들인 시간을 비교해요."),
    "식신": ("새 작업을 더 받기 전에 하던 것 하나를 완성해 실제로 쓸 사람에게 보여줘요.", "이미 완성한 것을 다른 사람도 써 보게 하고 다시 찾는 부분만 다듬어요."),
    "상관": ("가장 자주 막히는 한 단계만 바꾸고 전후의 차이를 적어 봐요.", "바꿔 본 방법을 한 사람에게 공유하고 그 사람도 시간을 아꼈는지 물어봐요."),
    "편재": ("새 제안은 준비비와 수정 시간까지 빼고도 남는 한 건만 검토해요.", "관심 있는 제안 두 개의 비용과 준비 시간을 같은 기준으로 비교해요."),
    "정재": ("다음 입금 전까지 나갈 돈을 적고 미룰 수 있는 지출 한 건을 골라요.", "지난 두 달의 고정비를 비교하고 자주 쓰는 서비스만 남겨 봐요."),
    "편관": ("급한 요청을 하나 더 받기 전에 어느 마감을 옮겨도 되는지 먼저 물어봐요.", "어려운 과제 하나를 정하고, 막히면 누구에게 언제 도움을 청할지 정해요."),
    "정관": ("추가 역할을 제안받으면 기존 업무 중 넘길 일부터 합의해요.", "책임질 결과와 직접 결정할 수 있는 조건을 한 줄씩 써서 서로 확인해요."),
    "편인": ("자료를 더 찾기 전에 가장 궁금한 한 가지를 적고 사례 하나만 확인해요.", "풀리지 않던 문제에 다른 분야의 방법을 한 번 적용하고 차이를 기록해요."),
    "정인": ("혼자 공부할 분량을 줄이고 막힌 부분 하나만 경험자에게 물어봐요.", "배운 방법을 자료 없이 써 보고 다른 사람에게 한 번 설명해 봐요."),
}


def timing(timeline, links):
    natal = timeline[0]["state"]
    prior, current = timeline[-2:]
    now = current["state"]
    delta = {g: round(now["groups"][g] - prior["state"]["groups"][g], 1) for g in GROUPS}
    roots = [g for g in GROUPS if natal["groups"][g] == max(natal["groups"].values())]
    gains = [g for g in GROUPS if delta[g] == max(delta.values()) and delta[g] > 0]
    scope = current["label"]
    involved = [r for r in links if r["scope"] == scope]
    friction = [r for r in involved if r["kind"] in TENSION]
    joins = [r for r in involved if r["kind"] in JOINS]
    # Require a common pre-existing position on the same layer (stem or branch).
    mixed = next(((a, b) for a in joins for b in friction
                  if a["kind"].startswith("천간") == b["kind"].startswith("천간")
                  and (set(a["positions"]) & set(b["positions"])) - {scope}), None)
    change = now["support"] - prior["state"]["support"]
    active = current["gods"].split(" · ")[0]
    evidence = [
        "원국 " + "·".join(roots) + f" {natal['groups'][roots[0]]:g}%",
        *[f"{prior['label']} → {scope} 반영 {g} {delta[g]:+g}%p" for g in gains],
        f"비겁·인성 {prior['state']['support']} → {now['support']}%",
        now["climate"],
    ]
    if len(roots) == len(gains) == 1:
        explanation = TRANSITIONS[roots[0]][gains[0]]
    else:
        explanation = "한 가지 방향으로 좁히기 어려워요. 두 가지를 한꺼번에 바꾸지 말고 하나씩 시험해 차이를 살펴요."
    store = next((r for r in friction if r["kind"] == "충" and set(r["chars"]) <= set("辰戌丑未")), None)
    if mixed:
        evidence.extend(r["label"] for r in mixed)
        caution = "함께할 뜻이 맞아도 시간이나 비용을 다르게 생각할 수 있어요. 시작 전에 서로 바꿀 수 없는 조건을 말해 봐요."
    elif store:
        evidence.append(store["label"])
        caution = "미뤄 둔 일을 다시 시작하면 예전 약속도 따라올 수 있어요. 새로 쓸 시간과 비용을 먼저 확인해요."
    else:
        caution = ""
    # Compare like-for-like layers. Low support and recovery can coexist.
    if now["climate"] == "열기 · 건조":
        mode, check = "짧게 집중", "한 번 끝낸 뒤 바로 다음 일을 잡지 말고 쉬어 봐요. 다음 날에도 여유가 남으면 같은 분량을 이어가요."
    elif now["climate"] == "한기 · 습윤":
        mode, check = "작게 시작", "준비만 길어진다면 10분만 해 봐요. 어디서 막히는지 알게 됐다면 그 부분만 보완해요."
    elif now["support"] < 45 or change <= -4 or now["support"] - natal["support"] <= -5:
        mode = "분량 조절"
        check = ("전보다 여유가 조금 생겨도 밀린 일을 한꺼번에 채우지 마세요. " if change >= 3 else "")
        check += "두 번 연속 쉬는 시간을 줄여야 했다면 새로 맡을 일의 범위부터 줄여요."
    elif mixed:
        mode, check = "조건 확인", "서로 합의한 범위와 일정이 실제로 지켜지면 그때 다음 단계로 넘어가요."
    elif change >= 3 or now["support"] >= 55:
        mode, check = "한 단계 넓히기", "혼자서 두 번 무리 없이 해냈다면 다른 사람과도 시험해 봐요. 수정이 더 많아지면 원래 범위로 돌아와요."
    else:
        mode, check = "속도 유지", "같은 분량을 한 번 더 해 본 뒤 들인 시간과 만족도를 비교해요. 수고만 늘었다면 방식을 바꿔 봐요."
    small = mode in ("분량 조절", "짧게 집중", "작게 시작") or bool(mixed)
    return {
        "scope": scope,
        "explanation": explanation,
        "mode": mode,
        "action": ACTIONS[active][0] if small else ACTIONS[active][1] if mode == "한 단계 넓히기" else "",
        "check": check,
        "caution": caution,
        "evidence": evidence,
    }
