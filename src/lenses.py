"""Translate a month-centered pattern and the elemental images into questions, not predictions."""

from basis import GROUPS, HIDDEN, KSTEMS, STEMS, god, role

IMAGES = dict(
    zip(
        STEMS,
        [
            (
                "곧게 자라는 나무",
                "멀리 내다보고 기준을 세울 때 힘이 나나요? 줄기가 굵어지는 속도와 가지가 늘어나는 속도를 맞춰 보세요.",
            ),
            (
                "주변을 타고 뻗는 덩굴",
                "사람이나 환경에 맞춰 길을 찾는 편인가요? 적응하는 중에도 내가 뻗고 싶은 방향을 남겨 두세요.",
            ),
            (
                "넓은 곳을 비추는 햇빛",
                "전체가 보이도록 설명하는 일이 편한가요? 누구에게 얼마나 비출지를 고르는 것도 중요해요.",
            ),
            (
                "가까운 곳을 밝히는 등불",
                "한 사람이나 한 작업에 오래 집중할 때 보람을 느끼나요? 불을 이어 갈 연료와 쉴 시간도 챙겨요.",
            ),
            (
                "길의 기준이 되는 산",
                "일의 큰 틀을 맡을 때 안정감을 느끼나요? 묵직하게 지킬 것과 바꿔도 될 것을 가려 보세요.",
            ),
            (
                "씨앗을 키우는 밭",
                "손을 자주 보태서 작은 변화를 키우는 과정이 즐거운가요? 돌볼 곳을 정해야 땅도 쉴 수 있어요.",
            ),
            (
                "형태를 잡아 가는 쇠",
                "복잡한 상황에 결론을 내릴 때 편한가요? 판단을 내리기 전에 다른 선택지 하나를 더 들어 보세요.",
            ),
            (
                "세공하는 금속",
                "작은 차이를 잡아내고 다듬는 데 만족을 느끼나요? 어디까지 다듬으면 충분할지 먼저 정해 봐요.",
            ),
            (
                "여러 물길을 받아들이는 강",
                "떨어져 있던 정보를 연결할 때 신이 나나요? 이번에 닿고 싶은 곳 하나를 먼저 짚어 보세요.",
            ),
            (
                "틈으로 스며드는 비",
                "조용히 관찰하다가 필요한 순간에 돕는 편인가요? 내게 필요한 도움도 말해 봐요.",
            ),
        ],
    )
)
APTITUDES = {
    "비견": (
        "독립적인 선택",
        "방법을 직접 설계하고 결과를 책임지는 일",
        "혼자 해결할 일과 함께 검토할 일을 나눠요.",
    ),
    "겁재": (
        "사람을 모으는 추진력",
        "각자의 강점을 연결하는 섭외·협업",
        "기여한 만큼 인정받을 기준을 미리 정해요.",
    ),
    "식신": (
        "다듬고 완성하는 끈기",
        "반복할수록 품질이 좋아지는 제작·교육",
        "꾸준함을 지킬 수 있는 속도인지 살펴요.",
    ),
    "상관": (
        "관행에 질문하는 감각",
        "문제를 찾아 대안을 보여 주는 기획·개선",
        "지적하기 전에 상대가 바라는 결과를 물어보세요.",
    ),
    "편재": (
        "가능성을 빠르게 탐색하는 감각",
        "여러 제안을 비교하고 사람과 자원을 배치하는 일",
        "재미가 사라진 뒤에도 맡을 몫을 계산해 봐요.",
    ),
    "정재": (
        "쌓인 것을 관리하는 감각",
        "자원과 일정을 조율하는 운영·관리",
        "성과가 늦게 보이는 탐구에도 여백을 남겨요.",
    ),
    "편관": (
        "난도 높은 문제에 집중하는 힘",
        "제약 속에서 우선순위를 정하는 현장 대응",
        "긴장 없이도 지속할 수 있는 환경인지 살펴요.",
    ),
    "정관": (
        "약속을 지키며 신뢰를 쌓는 태도",
        "기준을 합의하고 절차를 운영하는 조정·관리",
        "늘어난 책임만큼 결정 권한도 있는지 확인해요.",
    ),
    "편인": (
        "다른 각도로 읽어 내는 호기심",
        "낯선 자료를 파고들어 원인을 찾는 조사·연구",
        "탐구가 즐겁다면 결과물로 만들지 않고 즐겨도 좋아요.",
    ),
    "정인": (
        "차근차근 이해하고 정리하는 힘",
        "경험을 체계화해 전달하는 기록·교육",
        "준비가 길어질 때는 작은 적용으로 이해를 확인해요.",
    ),
}
PATTERN = {
    "비겁": ("자율성", "함께 내는 성과를 어떻게 나눌지, 각자 정할 권한이 있는지 살펴요."),
    "식상": (
        "표현과 생산",
        "하고 싶은 말과 실제로 필요한 결과를 맞추고, 표현한 뒤 다시 채울 여력을 봐요.",
    ),
    "재성": ("관리와 결실", "눈앞의 보상과 그것을 감당하는 데 드는 시간을 한 쌍으로 봐요."),
    "관성": ("역할과 책임", "맡은 책임에 필요한 지식과 도움을 얻을 수 있는지 봐요."),
    "인성": ("학습과 보호", "받아들인 지식과 지원이 내 결정이나 표현으로 이어지는지 살펴요."),
}


from talents import talents


def profile(natal, base):
    dm = natal["일주"][0]
    month = natal["월주"]
    image, question = IMAGES[dm]
    main = HIDDEN[month[1]][0]
    inner, outer = god(dm, main), god(dm, month[0])
    strength, work, caution = APTITUDES[inner]
    expression = APTITUDES[outer][0]
    different = inner != outer
    text = f"월지의 중심인 {main}({inner})에서 ‘{strength}’에 주목해요. "
    text += (
        f"월간 {month[0]}({outer})은 ‘{expression}’도 함께 보여 줘요."
        if different
        else f"월간 {month[0]}에도 같은 십성이 드러나요."
    )
    return {
        "strengths": list(dict.fromkeys([strength,expression])),
        "work": work,
        "watch": caution,
        "dayPillar": natal["일주"],
        "dayDescription": f"{natal['일주']} 일주는 일간 {dm}의 표현 방식과 일지 {natal['일주'][1]}의 생활 바탕을 함께 보는 자리예요. "
        + question,
        "dayGround": f"일지 {natal['일주'][1]}의 중심은 {HIDDEN[natal['일주'][1]][0]}({god(dm, HIDDEN[natal['일주'][1]][0])})이에요. "
        + APTITUDES[god(dm, HIDDEN[natal["일주"][1]][0])][2]
        + " 일주만으로 성격을 고정하지 않고 월주와 뿌리도 함께 봐요.",
        "talents": talents(natal),
        "image": dm + " · " + image,
        "question": question,
        "trait": text,
        "aptitude": f"{work}에서 이 강점을 시험해 볼 만해요. {caution}",
        "evidence": f"월지 {month[1]}의 본기 {main}({inner}) · 월간 {month[0]}({outer}) · 원국에서 비중이 큰 축은 {max(base['groups'], key=base['groups'].get)}",
    }


def viewpoints(natal, refs, base, now):
    dm = natal["일주"][0]
    g = refs["gains"]
    roots = ", ".join(refs["roots"]) or "알려진 지지에서 같은 오행을 찾지 못했어요"
    p = refs["pattern"]
    month = natal["월주"][1]
    group = GROUPS[role(dm, HIDDEN[month][0])]
    if p:
        if p["name"] in ("건록격", "월겁격", "양인격"):
            group = "비겁"
        else:
            group = GROUPS[role(dm, STEMS[KSTEMS.index(p["stem"])])]
        pattern = f"월지 {month} · {p['source']} 기준 {p['name']} 후보예요. "
        if p["main"] != p["name"]:
            pattern += f"본기를 우선하면 {p['main']}으로 달라져요. "
    else:
        pattern = "시주의 투출 여부를 모르므로 격국은 열어 두고 월지의 본기를 봐요. "
    theme, condition = PATTERN[group]
    pattern += f"‘{theme}’에 초점을 두고 {condition}"
    force = f"월령과 지장간의 비중을 반영한 원국은 {base['level']}이에요. "
    if g:
        attained = "·".join(k for k, v in g.items() if v is True) or "세 항목 모두 해당 없음"
        force += f"득령·득지·득세 방식은 {g['level']}({attained})으로 보고 억부 후보를 {'·'.join(refs['balance'])}에서 찾아요. "
        if not base["level"].startswith(g["level"]):
            force += "두 방식은 월지와 지장간을 반영하는 비율이 달라 강약을 한쪽으로 못 박기 어려워요. "
    else:
        force += "생시 미상이라 득령·득지·득세 종합과 억부 후보는 유보해요. "
    force += "통근 근거 · " + roots
    climate = f"궁통보감에서 살필 천간(일간 {dm}·월지 {month} 기준) · {'·'.join(refs['climateStems']) or '미정'}. "
    if refs["seasonLead"]:
        climate += "계절 대표값을 사용한 항목이에요. "
    climate += "원국 천간에 드러난 후보 · " + ("·".join(refs["present"]) or "없음") + ". "
    climate += (
        f"원국과 운을 비교하면 다음과 같이 달라져요. {base['climate']} → {now['climate']}. "
        if base["climate"] != now["climate"]
        else f"운을 겹쳐도 {now['climate']} 범위예요. "
    )
    if refs["balance"] and not set(refs["balance"]).intersection(refs["climateElements"]):
        climate += "온도·습도를 조절하는 후보와 일간의 힘을 조절하는 후보가 달라요. 한 오행을 모든 영역에 좋다고 보긴 어려워요."
    else:
        climate += "계절을 보완하는 후보가 보인다고 곧바로 생활 여건이 달라지는 것은 아니에요."
    return [
        {"name": "자평 · 월령과 격국", "text": pattern},
        {"name": "억부 · 힘과 뿌리", "text": force},
        {"name": "조후 · 온도와 습도", "text": climate},
    ]
