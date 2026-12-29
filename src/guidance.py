"""A finite, inspectable rule set. Prioritize a relevant tension, keeping both sides visible."""

from basis import GROUPS, HIDDEN, god, role
from links import JOINS, TENSION

THEMES = {
    "비견": ("내가 결정할 범위", "스스로 정할 일 하나를 고르고, 같이 결정할 일은 먼저 물어보세요."),
    "겁재": ("함께 쓰는 자원", "시간이나 비용을 함께 쓰기 전에 각자 맡을 몫부터 정해요."),
    "식신": ("손에 익은 일의 완성", "해 오던 일 하나를 부담 없이 마칠 크기로 줄여 보세요."),
    "상관": ("익숙한 방법의 개선", "불편한 점을 하나 골라 다른 방법을 짧게 시험해 보세요."),
    "편재": ("새로운 선택지", "새로 열린 선택지 하나를 기존 약속과 나란히 놓고 비교해요."),
    "정재": ("꾸준히 남기는 성과", "유지할 수 있는 속도와 실제로 남는 몫을 함께 기록해요."),
    "편관": ("까다로운 과제", "가장 급한 일 하나와 다른 사람에게 도움받을 일을 나눠요."),
    "정관": ("약속과 역할", "서로 기대하는 역할을 한 문장씩 맞춰 보세요."),
    "편인": ("낯선 관점의 탐색", "익숙한 문제를 다른 방식으로 풀어 본 사람의 사례를 찾아봐요."),
    "정인": ("배움과 회복", "부족한 자료나 도움을 하나 정해 구체적으로 요청해요."),
}
FLOW = (
    "겉으로 향하는 관심과 생활 속 과제가 비슷해요. 한곳에 힘을 모으되 다른 필요도 챙겨요.",
    "시작한 일을 다음 단계로 넘기는 데 초점을 둬요.",
    "계획이 실제 여건에 무리를 주지 않는지 확인해요.",
    "현실의 제약에 맞춰 처음 정한 속도를 바꿔도 괜찮아요.",
    "눈에 잘 띄지 않는 준비가 하고 싶은 일을 뒷받침하는 모습이에요.",
)


def movement(dm, label, p):
    a, b = p[0], HIDDEN[p[1]][0]
    top, bottom = god(dm, a), god(dm, b)
    first, step = THEMES[top]
    second = THEMES[bottom][0]
    title = first if first == second else first + " · " + second
    return {
        "label": label,
        "pillar": p,
        "title": title,
        "gods": f"{top} · {bottom}",
        "text": FLOW[(role(dm, b) - role(dm, a)) % 5] + " " + step,
    }


def advice(natal, periods, base, now, links):
    dm = natal["일주"][0]
    # Most specific interval first. Do not let a recurring decade signal hide a new month.
    triggers = []
    for label, p in reversed(periods.items()):
        for c in (p[0], HIDDEN[p[1]][0]):
            triggers.append((GROUPS[role(dm, c)], god(dm, c), f"{label} {p}의 {c}({god(dm, c)})"))
    active = [l for l in links if l["scope"] != "원국"]
    scopes = list(periods)
    active.sort(key=lambda l: scopes.index(l["scope"]), reverse=True)

    def involved(position, kinds):
        return next(
            (l["label"] for l in active if position in l["positions"] and l["kind"] in kinds), None
        )

    def find(*groups):
        return next((s for t, _, s in triggers if t in groups), None)

    def has(g):
        return any(name == g for _, name, _ in triggers)

    def share(group):
        return f"{group} {base['groups'][group]:g} → {now['groups'][group]:g}%"

    def card(key, name, title, opening, cost, action, *evidence):
        return {
            "key": key,
            "name": name,
            "title": title,
            "opportunity": opening,
            "caution": cost,
            "action": action,
            "evidence": list(dict.fromkeys(s for s in evidence if s)),
        }

    support = now["support"]
    strained = support < 45 or support <= base["support"] - 5
    recovered = support >= 45 and support >= base["support"] + 3
    hot = now["heat"] >= 1 and now["moisture"] <= -1
    cold = now["heat"] <= -1 and now["moisture"] >= 1
    signal = triggers[0][2]
    source = find("인성")
    resource = find("재성")
    voice = find("식상")
    peer = find("비겁")
    duty = find("관성")
    bridge = voice and (resource or now["groups"]["재성"] >= 20)
    monthly_shock = involved("월주", TENSION)
    daily_shock = involved("일주", TENSION)
    daily_join = involved("일주", JOINS)
    repeats = involved("일주", ("반복",))
    backing = f"비겁·인성 {base['support']} → {support}%"
    # Work. The month pillar is read as an environment, never an actual employer.
    if monthly_shock:
        job = card(
            "work",
            "직업",
            "일하는 방식부터 조정하기",
            "업무가 자주 꼬이는 지점을 찾으면 역할을 다시 나눌 실마리가 생겨요.",
            "불편함이 사람 때문인지, 일정이나 책임 범위 때문인지 섞이기 쉬워요.",
            "최근에 반복된 요청 한 건을 골라 담당자와 완료 기준을 다시 정해 보세요.",
            monthly_shock,
            duty or voice or signal,
            backing,
        )
    elif duty and voice:
        job = card(
            "work",
            "직업",
            "기준 안에서 실력 보여 주기",
            "까다로운 요구에 내 방식으로 답해 볼 여지가 있어요.",
            "방법을 바꾸자는 말이 기존 약속을 바꾸자는 뜻으로 들릴 수 있어요.",
            "반드시 지켜야 할 조건 하나를 확인한 뒤 작은 시안을 먼저 보여 주세요.",
            duty,
            voice,
            backing,
        )
    elif duty:
        job = card(
            "work",
            "직업",
            "책임에 맞는 지원 확보하기",
            "절차나 지식을 익혀 새 역할에 적응하기 좋아요."
            if source
            else "내가 맡을 범위를 분명히 해 신뢰를 쌓을 만해요.",
            "권한이 그대로인데 책임만 커지면 여유가 빨리 줄어요.",
            "일을 더 받기 전 무엇을 내려놓을지 합의해요."
            if strained
            else "이 역할에서 직접 결정할 수 있는 항목을 물어보세요.",
            duty,
            source,
            backing,
        )
    elif voice or resource:
        job = card(
            "work",
            "직업",
            "완성의 기준을 정하기",
            "활용할 사람이 원하는 모양에 맞춰 이미 가진 기술을 다듬어 봐요."
            if bridge
            else "일의 쓸모를 실제로 써 본 사람에게 확인해 볼 만해요.",
            "반응이 좋아도 새 일을 계속 더하면 마무리가 밀릴 수 있어요.",
            "진행 중인 한 건을 끝내고 쉬는 시간을 확보해요."
            if strained
            else "작은 결과물 하나를 보여 주고 실제로 쓰인 부분을 물어봐요.",
            voice,
            resource,
            backing,
        )
    else:
        job = card(
            "work",
            "직업",
            "배운 것을 내 방식으로 익히기",
            "동료의 경험이나 참고 자료를 빌려 혼자 막힌 문제를 풀어 볼 수 있어요.",
            "준비를 더 해야 한다는 마음이 실제 시도를 늦출 수 있어요.",
            "예전에 막혔던 한 가지를 다시 해 보고 전보다 쉬워졌는지 확인해요.",
            source,
            peer,
            share("인성"),
        )
    # Money. Wealth denotes resources to handle, not the sign of a return.
    if resource and peer:
        money = card(
            "money",
            "금전",
            "함께 쓸 돈의 경계",
            "공동 비용을 나누거나 가지고 있는 자원을 함께 쓰는 방법을 찾기 좋아요.",
            "친한 사이일수록 기여한 몫과 돌려받을 몫을 다르게 생각하기 쉬워요.",
            "함께 지출할 일이 생기면 금액·정산일·빠질 조건을 짧게 남겨요.",
            resource,
            peer,
            share("재성"),
        )
    elif bridge:
        money = card(
            "money",
            "금전",
            "결실과 수고를 함께 보기",
            "익힌 것을 다른 사람이 실제로 쓰는 형태로 바꿔 볼 만해요.",
            "식상생재의 연결에서도 시간과 재료가 더 들면 손에 남는 몫은 적을 수 있어요.",
            "지난 작업 한 건의 보상에서 비용을 빼고 들인 시간까지 적어 봐요."
            if strained
            else "제안 하나에 필요한 시간과 비용을 계산하고 실제 요청이 있는지 확인해요.",
            voice,
            resource,
            share("재성"),
            backing,
        )
    elif resource:
        money = card(
            "money",
            "금전",
            "조건을 비교할 여유" if has("편재") else "반복되는 돈의 흐름",
            "서로 다른 제안의 조건을 나란히 비교해 볼 만해요."
            if has("편재")
            else "매달 들어오고 나가는 돈의 시점을 맞추는 데 집중해 봐요.",
            "한 번 들어오는 금액이 크더라도 뒤따르는 비용과 수고는 길어질 수 있어요.",
            "새로 드는 고정비와 해지 조건을 먼저 적어 봐요.",
            resource,
            share("재성"),
            backing,
        )
    else:
        money = card(
            "money",
            "금전",
            "지금 가진 자원의 쓰임",
            "쓰지 않는 서비스나 이미 가진 도구를 확인하면 추가 지출을 줄일 여지가 있어요.",
            "준비나 관계를 유지하는 데 드는 자잘한 비용이 빠지기 쉬워요.",
            "지난달의 반복 결제 중 실제로 잘 쓴 것 하나와 거의 안 쓴 것 하나를 찾아봐요.",
            signal,
            share("재성"),
            backing,
        )
    # Relationships. Distinguish branch from stem and avoid predictions about another person.
    close = next(
        (
            l["label"]
            for l in active
            if "일주" in l["positions"] and l["kind"] in ("육합", "삼합", "반합", "방합")
        ),
        None,
    )
    if daily_shock and daily_join:
        love = card(
            "love",
            "연애·관계",
            "가까워지는 속도 맞추기",
            "함께하고 싶은 마음과 각자의 생활을 지키고 싶은 마음을 같이 말해 볼 만해요.",
            "잘 맞는 부분이 있다고 모든 약속에 동의했다고 여기면 엇갈릴 수 있어요.",
            "원하는 만남의 빈도와 혼자 쉬고 싶은 시간을 한 가지씩 말해 봐요.",
            daily_join,
            daily_shock,
        )
    elif daily_shock:
        love = card(
            "love",
            "연애·관계",
            "다른 생활 리듬 살피기",
            "서운했던 순간을 구체적으로 말하면 서로의 기대를 이해할 기회가 돼요.",
            "연락 간격만으로 마음이 식었다고 단정하기 쉬워요.",
            "관찰한 행동과 내 해석을 분리한 뒤 편한 연락 방식을 물어보세요.",
            daily_shock,
            repeats or signal,
        )
    elif daily_join or repeats:
        love = card(
            "love",
            "연애·관계",
            "편안한 접점 만들기",
            "자주 가는 곳이나 익숙한 관심사에서 대화를 시작해 볼 만해요.",
            "익숙함이나 끌림만으로 관계의 방향을 정하면 상대의 선택이 빠져요.",
            "같이 해 보고 싶은 짧은 활동을 제안하고 거절할 여지도 남겨요.",
            close or daily_join,
            repeats,
            signal,
        )
    else:
        love = card(
            "love",
            "연애·관계",
            "내가 편안한 대화의 방식",
            "마음에 든 점을 구체적으로 표현해 보세요."
            if voice
            else "한 사람의 이야기를 천천히 듣는 자리가 잘 맞을 수 있어요.",
            "대화가 잠시 끊겨도 분위기를 혼자 책임지려 하면 쉽게 지쳐요.",
            "다음 만남에서 답을 준비하기 전에 상대가 더 얘기하고 싶은지 물어봐요.",
            voice or source or peer or signal,
            share("식상"),
        )
    revision = involved("월주", ("파", "해", "충", "형")) or involved("시주", ("파", "해", "충", "형"))
    if revision or (voice and duty):
        docs = card(
            "docs",
            "문서·계약",
            "말과 글이 달라지는 곳",
            "바뀐 조건이 반영됐는지 확인하면 나중에 다시 설명할 일을 줄일 수 있어요.",
            "구두로 합의한 수정 사항이 마지막 파일에서 누락되기 쉬워요.",
            "최신본과 직전 버전을 열고 금액·기한·업무 범위가 바뀐 줄을 표시해요.",
            revision,
            duty,
            voice or signal,
        )
    elif source or duty:
        docs = card(
            "docs",
            "문서·계약",
            "확인 가능한 근거 갖추기",
            "자료를 모아 심사나 제출 조건에 맞춰 정리하기 좋아요."
            if source and duty
            else "흩어진 기록을 한곳에 모으면 요청에 빠르게 답할 수 있어요.",
            "내용이 맞아도 제출 형식이나 유효 기간이 다르면 다시 준비해야 해요.",
            "제출처가 요구한 항목과 내 파일명을 한 줄씩 짝지어 확인해요.",
            source,
            duty,
            share("인성"),
        )
    else:
        docs = card(
            "docs",
            "문서·계약",
            "약속을 한 장으로 남기기",
            "비용과 결과를 함께 적어 두면 서로 다른 기대를 일찍 발견할 수 있어요.",
            "맡을 일을 적어도 변경 요청을 누가 결정할지는 빠지기 쉬워요.",
            "완료 기준과 수정 가능한 횟수를 짧은 문장으로 남겨 보세요.",
            resource or peer or signal,
            share("관성"),
        )
    if hot:
        rhythm = (
            "열이 오를 때 속도 조절하기",
            "집중할 일을 골라 짧게 몰입하는 방식이 어울려요.",
            "계속 달리면 일을 넘겨받거나 쉬어 갈 틈이 줄어요.",
            "일정 하나를 끝낸 뒤 바로 다음 약속을 넣기 전에 쉴 시간을 비워 보세요.",
        )
    elif cold:
        rhythm = (
            "준비를 작은 시작으로 옮기기",
            "조용히 자료를 정리하며 방향을 고르기 좋아요.",
            "조건을 모두 갖추려다 첫 시도를 미룰 수 있어요.",
            "지금 가진 도구로 10분만 시도하고 이어 갈지 결정해요.",
        )
    elif strained:
        rhythm = (
            "감당할 수 있는 분량",
            "이미 시작한 일을 간추리면 마무리할 여유가 생겨요.",
            "남들이 하는 속도를 그대로 따라가면 내 기준이 흐려질 수 있어요.",
            "이번 주에 미뤄도 되는 일 하나를 골라 여백을 남겨요.",
        )
    else:
        rhythm = (
            "다시 손에 익힐 기회" if recovered else "내게 맞는 속도 찾기",
            "관심 있던 일을 부담 없는 크기로 시험해 볼 만해요.",
            "시간이 비었다고 전부 새 약속으로 채우면 다음 선택이 어려워져요.",
            "한 번 해 본 뒤 즐거움과 피로 중 어느 쪽이 오래가는지 살펴요.",
        )
    rest = card("pace", "생활·회복", *rhythm, backing, base["climate"] + " → " + now["climate"], signal)
    return [job, money, love, docs, rest]
