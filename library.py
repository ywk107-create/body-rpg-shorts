"""몸속 RPG — 연출 라이브러리 / 카테고리 / 사운드 정의 (데이터만)"""

# 진입 연출: tags.struct = 들어가는 구조, tags.event = 어울리는 사건
ENTRIES = {
    "tunnel":     dict(name="터널 비행",   struct={"tube"},            event={"invade", "absorb"},          sec=3.5, built=True),
    "canyon":     dict(name="협곡 다이브", struct={"gap"},             event={"damage", "invade"},          sec=3.5, built=True),
    "layer_drop": dict(name="지층 낙하",   struct={"layer"},           event={"damage", "heal"},            sec=3.0, built=True),
    "mag_zoom":   dict(name="배율 줌 스택", struct={"tissue", "cell"},  event={"growth", "damage", "heal"},  sec=3.0, built=True),
    "scan":       dict(name="스캔 투시",   struct={"joint", "bone", "tissue"}, event={"damage", "growth"},   sec=2.5, built=True),
    "impact":     dict(name="충격 컷인",   struct={"joint", "bone", "layer"},  event={"damage"},             sec=2.0, built=True),
    "body_map":   dict(name="몸 지도 이동", struct={"system"},          event={"absorb"},                    sec=3.5, built=True),
    "eeg_rail":   dict(name="뇌파 레일",   struct={"brain"},           event={"sleep"},                     sec=3.5, built=True),
}

# 컷 사이 전환
TRANSITIONS = {
    "push":   dict(name="슬라이드 푸시", use={"time_skip"},          built=True),
    "iris":   dict(name="원형 닫힘",     use={"result", "stage"},    built=True),
    "dither": dict(name="픽셀 디졸브",   use={"place"},              built=True),
    "zoom":   dict(name="다이브 줌",     use={"place"},              built=True),
    "split":  dict(name="비교 분할",     use={"compare"},            built=True),
}

# 카테고리 = 커버 색 + 기본 진입 성향
CATEGORIES = {
    "exercise":   dict(ko="운동", en="exercise",     color="#5FAE5A", prefer=["mag_zoom", "scan"]),
    "diet":       dict(ko="식단", en="diet",     color="#E8A23A", prefer=["body_map", "tunnel"]),
    "supplement": dict(ko="영양제", en="supplements",   color="#C9A227", prefer=["body_map", "tunnel"]),
    "sleep":      dict(ko="숙면", en="sleep",     color="#3E4C8A", prefer=["eeg_rail", "mag_zoom"]),
    "injury":     dict(ko="부상", en="injury",     color="#D64A3A", prefer=["impact", "scan", "layer_drop"]),
    "wound":      dict(ko="상처", en="wound",     color="#B8336A", prefer=["canyon", "layer_drop"]),
    "illness":    dict(ko="질병", en="illness",     color="#7A8F4E", prefer=["tunnel", "mag_zoom"]),
}

# 연출/이벤트별 칩튠 효과음 세트 (코드 합성 예정)
SFX = {
    "entry": "whoosh_rise", "flash": "zap", "damage": "hit_crunch", "ko": "pop_8bit",
    "levelup": "jingle_up", "debuff": "buzz_down", "item": "coin_get", "warning": "alarm_2tone",
    "typewriter": "blip", "clear": "fanfare_short",
}

EVIDENCE = {"S": "다수 대규모 연구로 확립", "A": "일관된 근거", "B": "제한적 근거", "C": "근거 약함/혼재"}
STATS = ["STR", "END", "VIT", "IMM", "FOC", "REC"]  # 근력/지구력/체력/면역/집중/회복

# 국면별 BGM (칩튠, 코드 합성 → 자체 저작권). loop=루프곡, stinger=짧은 효과곡
BGM = {
    "daily":   dict(ko="일상/도입",    bpm=110, mood="밝은 장조, 가벼운 아르페지오", loop=True),
    "warning": dict(ko="경고/침입",    bpm=140, mood="반음 하강, 경보 리듬",         loop=True),
    "stealth": dict(ko="잠입/진행",    bpm=96,  mood="단조 베이스 워킹, 긴장 유지",   loop=True),
    "battle":  dict(ko="전투",         bpm=160, mood="빠른 드럼+리드 멜로디",         loop=True),
    "boss":    dict(ko="보스전",       bpm=150, mood="무거운 저음, 2부작 클라이맥스",  loop=True),
    "heal":    dict(ko="회복/수면",    bpm=72,  mood="느린 삼각파 패드",              loop=True),
    "clear":   dict(ko="클리어",       bpm=0,   mood="2초 팡파레",                   loop=False),
    "levelup": dict(ko="레벨업/아이템", bpm=0,   mood="1초 상승 징글",                loop=False),
}

# 진입 연출별 사용 가능한 부위 (None = 무관)
ENTRY_REGIONS = {"mag_zoom": {"leg", "arm"}, "scan": {"ankle", "leg"}, "impact": {"ankle", "leg"},
                 "tunnel": {"nose", "mouth"}, "eeg_rail": {"brain"}, "canyon": {"skin"}, "layer_drop": {"skin"}, "body_map": None}
