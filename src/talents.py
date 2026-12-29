"""Talent hypotheses from explicit stems, hidden roots and their positions."""

from basis import HIDDEN, god

RULES = [
    (
        "상관패인",
        ("상관", "정인"),
        "의문을 지식으로 다듬는 힘",
        "기존 설명의 빈틈을 찾아 공부와 검증으로 대안을 만드는 모습이에요.",
        "문제 분석, 연구, 편집, 설계처럼 질문을 근거 있는 설명으로 바꾸는 활동에서 살펴볼 수 있어요.",
        "생각을 검증하는 인성이 표현을 완전히 막지 않아야 해요. 완벽히 알 때까지 발표를 미루는지 돌아봐요.",
    ),
    (
        "식신생재",
        ("식신", "정재", "편재"),
        "익힌 기술을 쓸모로 잇는 힘",
        "반복해서 만든 결과가 누군가의 필요를 채우는 모습이에요.",
        "제작, 교육, 운영처럼 품질을 유지하며 결과를 전달하는 활동을 시험해 봐요.",
        "만드는 시간과 관리 비용을 감당할 뿌리가 필요해요. 수익이 자동으로 생긴다는 뜻은 없어요.",
    ),
    (
        "상관생재",
        ("상관", "정재", "편재"),
        "새로운 방법을 가치로 바꾸는 힘",
        "불편을 발견하고 개선해 사람들에게 필요한 형태로 제시하는 모습이에요.",
        "기획, 제안, 서비스 개선에서 실제로 달라지는 점을 작게 보여 줘요.",
        "새로움에 반응이 있어도 유지할 수 있는 비용과 품질을 확인해요.",
    ),
    (
        "관인상생",
        ("정관", "정인", "편인"),
        "기준을 배우며 신뢰를 쌓는 힘",
        "외부의 요구를 지식과 절차로 이해해 안정적으로 수행하는 모습이에요.",
        "문서화, 교육, 품질 관리, 전문 지식이 필요한 조정 업무에서 확인해 봐요.",
        "책임을 감당할 지원과 권한이 있어야 해요. 규칙을 익히는 일이 내 판단을 대신하지 않게 살펴요.",
    ),
    (
        "살인상생",
        ("편관", "정인", "편인"),
        "어려운 요구를 전문성으로 푸는 힘",
        "압박을 바로 떠안기보다 자료와 도움을 거쳐 해결하는 모습이에요.",
        "장애 대응, 조사, 난도가 높은 문제의 원인 분석에서 작은 경험을 쌓아 봐요.",
        "관살의 압력이 지식과 지원으로 이어지는지 봐야 해요. 긴장을 잘 견딘다는 이유로 과로를 맡지 않아요.",
    ),
    (
        "식신제살",
        ("식신", "편관"),
        "숙련된 방법으로 난제를 다루는 힘",
        "만들고 익힌 기술로 까다로운 조건을 다루는 모습이에요.",
        "문제를 재현하고 절차나 도구로 해결하는 활동에서 살펴봐요.",
        "식신과 일간이 감당할 힘이 필요해요. 두 십성이 있다는 이유만으로 제살이 성립했다고 확정하지 않아요.",
    ),
    (
        "재생관",
        ("정재", "정관"),
        "성과를 책임과 신뢰로 잇는 힘",
        "관리한 자원과 결과를 약속 이행으로 이어 가는 모습이에요.",
        "예산, 일정, 납기와 역할을 함께 조율하는 활동에서 확인해 봐요.",
        "성과가 커질수록 책임도 늘 수 있어요. 역할에 맞는 보상과 권한을 함께 봐요.",
    ),
]


def talents(natal):
    dm = natal["일주"][0]
    found = {}
    for position, p in natal.items():
        if position != "일주":
            found.setdefault(god(dm, p[0]), []).append((f"{position} 천간 {p[0]}", True))
        for c in HIDDEN[p[1]]:
            found.setdefault(god(dm, c), []).append((f"{position} {p[1]} 속 {c}", False))
    rows = []
    for name, required, title, text, practice, condition in RULES:
        first, *others = required
        # 생재 and 인성 variants require one of the alternatives.
        second = next((g for g in others if g in found), None)
        if first not in found or second is None:
            continue
        pairs = [(first, found[first]), (second, found[second])]
        visible = all(any(shown for _, shown in values) for _, values in pairs)
        evidence = [g + " · " + ", ".join(v for v, _ in values) for g, values in pairs]
        rows.append(
            {
                "name": name,
                "title": title,
                "text": text,
                "practice": practice,
                "condition": condition,
                "status": "천간에 함께 드러난 조합" if visible else "지장간까지 포함한 잠재 조합",
                "evidence": evidence,
                "visible": visible,
            }
        )
    rows.sort(key=lambda x: not x["visible"])
    return rows
