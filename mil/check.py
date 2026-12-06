"""밀리도트 대본 검수기 — 렌더 전에 실행 (make.py가 자동 호출). 오류가 있으면 렌더 안 함.
python mil/check.py mil/specs/E01.json [더 많은 파일 또는 폴더]

대본 = 에피소드 1개 = JSON 1개:
{
  "id": "E01", "series": "원리 과학", "sub": "사출좌석", "title": "사출좌석, 0.1초 동안 일어나는 일",
  "beats": [
    {"scene": "bars", "title": "챕터 제목", "args": {...장면별 인자: python mil/scenes.py},
     "caption": "자막 1줄(약 22자)", "hl": "강조어",
     "dur": 3.4,                       # 최소 길이(초). 생략 시 자막 읽기 시간으로 자동
     "labels": [{"text": "0.1초", "at": [x, y], "t": 0.5, "until": 3.0, "color": "gold", "to": [ax, ay], "num": 1}],
                                       # 화면 라벨. to가 있으면 지시선(콜아웃). 좌표는 270x480 기준
     "fx": {...},                      # mil/fx.py 형식 (grade·weather·particles·camera·slowmo·flash), 필요한 장면만
     "auto_fx": false,                 # 자동 연출(첫 비트 펀치 줌, boom·hit_crunch 흔들림+번쩍) 끄기. 보통 생략
     "bgm": "stealth", "sfx": [[0.3, "blip"]], "trans": "dither"}   # 모두 생략 가능
  ],
  "sources": ["출처1", "출처2"], "note": "고정댓글 안내문", "tags": ["#밀리도트"],
  "verified": "2026-12-05 전 문장 원문 대조",   # 사실 확인 완료 기록. 없으면 렌더 안 함
  "post": {"yt_title": "유튜브 제목(생략 시 title)", "body": "영상 설명 본문(여러 줄)",
           "insta": "인스타 캡션(생략 시 body)", "question": "댓글 유도 질문"}
}"""
import sys, os, json, glob
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
import ui, fx as FX, scenes as SC

FPS = 30; TR = 0.35
DUR_MIN, DUR_MAX = 40.0, 80.0  # 2026-12-05 사용자 결정: 40~80초, 내용에 맞게 자연스럽게
SERIES = ["병기 해부", "원리 과학", "그날의 기록", "군대 공감 원리", "방어망 시뮬레이션", "최전방 지도", "비교·랭킹"]
BGM = {"siren", "stealth2", "stealth3", "daily2", "daily3", "heal2", "heal3", "battle2", "daily", "warning", "stealth", "battle", "boss", "heal", "clear", "levelup"}
SFX = {"blip_soft", "tick", "pop_low", "whoosh_soft", "whoosh_rise", "zap", "hit_crunch", "pop_8bit", "jingle_up", "buzz_down", "coin_get", "alarm_2tone", "blip",
       "fanfare_short", "boom", "launch_roar", "radar_ping", "lock_beep"}
TRANS = {"flash", "push", "iris", "dither"}
COLORS = {"gold": ui.GOLD, "red": ui.RED, "cyan": ui.CYAN, "hud": ui.HUD, "cream": ui.CREAM}
FX_KEYS = {"grade", "weather", "particles", "camera", "slowmo", "flash"}
BEAT_MAX = 6.0  # 시청 유지: 화면 변화 없는 긴 비트 금지
WEATHER = {"snow", "rain", "fog", "ash"}
PARTICLES = {"dust", "sparks", "debris", "embers", "shockring"}

# "그날의 기록"(실제 희생이 있었던 사건)에서 금지: 게임식 연출
MEMORIAL = "그날의 기록"
MEMORIAL_BAN_BGM = {"battle", "boss", "levelup", "clear", "warning"}
MEMORIAL_BAN_SFX = {"pop_low", "coin_get", "jingle_up", "fanfare_short", "pop_8bit", "lock_beep", "hit_crunch"}
MEMORIAL_BAN_WORDS = ["HIT", "KILL", "LOCK", "CLEAR", "LEVEL", "SCORE", "COMBO", "WIN", "점수", "격파", "전과", "명중", "섬멸", "승리!"]

def beat_durs(spec):
    """렌더와 같은 계산: 비트 길이 = max(dur, 자막 읽기시간+0.3) + 슬로모 연장, 비트 사이 전환 TR"""
    out = []
    for b in spec["beats"]:
        base = max(b.get("dur", 0), ui.read_time(b.get("caption", "")) + 0.3)
        out.append(base + FX.slowmo_extra((b.get("fx") or {}).get("slowmo")))
    return out

def total_len(spec):
    ds = beat_durs(spec); tn = int(TR * FPS) / FPS
    return sum(round(d * FPS) / FPS for d in ds) + tn * (len(ds) - 1)

def check_fx(f, where, E):
    for k in f:
        if k not in FX_KEYS: E.append(f"{where}: 모르는 효과 '{k}' (가능: {sorted(FX_KEYS)})")
    if f.get("grade") and f["grade"] not in FX.GRADES: E.append(f"{where}: 색보정 '{f['grade']}' 없음 (가능: {sorted(FX.GRADES)})")
    if f.get("weather") and f["weather"] not in WEATHER: E.append(f"{where}: 날씨 '{f['weather']}' 없음 (가능: {sorted(WEATHER)})")
    for p in f.get("particles", []):
        if p.get("type") not in PARTICLES: E.append(f"{where}: 파티클 '{p.get('type')}' 없음 (가능: {sorted(PARTICLES)})")
        if "at" not in p or "xy" not in p: E.append(f"{where}: 파티클에 at·xy 필요")
    sm = f.get("slowmo")
    if sm and not (len(sm) == 3 and sm[0] < sm[1] and 0 < sm[2] < 1): E.append(f"{where}: slowmo는 [시작, 끝, 배속(0~1)]")

def check(spec):
    E, Wn = [], []
    for k in ("id", "series", "sub", "title", "beats", "sources", "note"):
        if not spec.get(k): E.append(f"'{k}' 없음")
    if not spec.get("beats") or not spec.get("series"): return E, Wn, 0.0
    series = spec["series"]; memorial = series == MEMORIAL
    if series not in SERIES: E.append(f"시리즈 '{series}' 없음 (가능: {SERIES})")
    beats = spec["beats"]
    if not 8 <= len(beats) <= 18: Wn.append(f"비트 {len(beats)}개 → 40~80초면 보통 8~18개")
    durs = beat_durs(spec); c0 = beats[0].get("caption", "")
    if not any(ch.isdigit() for ch in c0) and "?" not in c0: Wn.append(f"첫 비트(후킹): 자막에 숫자나 질문이 없음 → 큰 숫자·질문으로 시작: {c0}")
    for i, b in enumerate(beats):
        if durs[i] > BEAT_MAX and not b.get("labels") and not (b.get("fx") or {}).get("camera"):
            Wn.append(f"비트{i + 1}: {durs[i]:.1f}초 동안 라벨·카메라 변화 없음 → 둘로 나누거나 labels/camera 추가")
    for i, b in enumerate(beats):
        w = f"비트{i + 1}"; sc = b.get("scene")
        if sc not in SC.SCENES: E.append(f"{w}: 없는 장면 '{sc}' (목록: python mil/scenes.py)"); continue
        miss = SC.missing_shots(sc)
        if miss: E.append(f"{w}: 장면 '{sc}'에 3D 샷 없음 {miss} → 먼저 python mil/assets_bpy.py 로 렌더")
        if b.get("title"):
            if not SC.takes_args(sc): Wn.append(f"{w}: '{sc}'는 챕터 제목이 그림에 고정된 예시 장면 → title이 겹침")
            if ui.FB22.getlength(b["title"]) > ui.W - 40: E.append(f"{w}: 챕터 제목이 너무 김 → 8자 안팎으로: {b['title']}")
        if SC.takes_args(sc) and not miss:  # 시험 렌더로 args 오류를 미리 잡음
            try:
                fn = SC.frame_fn(sc, b.get("args"), b.get("title"), i + 1)
                for tt in (0.0, 1.0, 3.0): fn(tt)
            except Exception as ex: E.append(f"{w}: 장면 '{sc}' args 오류 → {type(ex).__name__}: {ex}")
        cap = b.get("caption", "")
        if not cap: Wn.append(f"{w}: 자막 없음")
        elif len(ui.wrap(cap)) > 1: E.append(f"{w}: 자막이 1줄 초과 ({len(cap)}자) → 줄이기: {cap}")
        if b.get("hl") and b["hl"] not in cap: Wn.append(f"{w}: 강조어 '{b['hl']}'가 자막에 없음")
        if b.get("bgm") and b["bgm"] not in BGM: E.append(f"{w}: BGM '{b['bgm']}' 없음 (가능: {sorted(BGM)})")
        for s in b.get("sfx", []):
            if len(s) != 2 or s[1] not in SFX: E.append(f"{w}: 효과음 {s} 잘못됨 → [초, 이름] (가능: {sorted(SFX)})")
        if b.get("trans") and b["trans"] not in TRANS: E.append(f"{w}: 전환 '{b['trans']}' 없음 (가능: {sorted(TRANS)})")
        for lb in b.get("labels", []):
            if not lb.get("text") or not lb.get("at"): E.append(f"{w}: 라벨에 text·at 필요 {lb}")
            if lb.get("color", "gold") not in COLORS: E.append(f"{w}: 라벨 색 '{lb.get('color')}' 없음 (가능: {sorted(COLORS)})")
        check_fx(b.get("fx") or {}, w, E)
        if memorial:
            if "game" in SC.SCENES[sc][2]: E.append(f"{w}: 그날의 기록에 게임식 장면 '{sc}' 사용 금지")
            if b.get("bgm") in MEMORIAL_BAN_BGM: E.append(f"{w}: 그날의 기록에 BGM '{b['bgm']}' 금지 (heal 등 차분한 곡)")
            for s in b.get("sfx", []):
                if len(s) == 2 and s[1] in MEMORIAL_BAN_SFX: E.append(f"{w}: 그날의 기록에 효과음 '{s[1]}' 금지")
            texts = [cap] + [lb.get("text", "") for lb in b.get("labels", [])]
            for word in MEMORIAL_BAN_WORDS:
                if any(word in t for t in texts): E.append(f"{w}: 그날의 기록에 게임식 문구 '{word}' 금지")
            if (b.get("fx") or {}).get("flash"): E.append(f"{w}: 그날의 기록에 화면 번쩍(flash) 금지")
            if (b.get("fx") or {}).get("grade") not in (None, "archive"): Wn.append(f"{w}: 그날의 기록은 archive 색보정 권장")
    if any(not str(s).strip() for s in spec["sources"]): E.append("빈 출처 항목")
    if not spec.get("verified"): E.append("사실 확인 안 됨 → 자막·라벨·업로드 글의 사실을 원문 출처로 확인·수정한 뒤 \"verified\": \"YYYY-MM-DD 확인 방법\" 기록 (CLAUDE.md 사실 확인)")
    post = spec.get("post") or {}
    if not post.get("body"): E.append("업로드 글(post.body) 없음 → 영상 설명 본문 작성")
    if not post.get("question"): Wn.append("참여 질문(post.question) 없음 → 댓글 유도 질문 권장")
    if memorial and post.get("question"): Wn.append("그날의 기록 질문은 추모 톤인지 확인 (가벼운 퀴즈·순위 질문 금지)")
    total = total_len(spec)
    if not DUR_MIN <= total <= DUR_MAX: E.append(f"길이 {total:.1f}초 → {DUR_MIN:.0f}~{DUR_MAX:.0f}초 범위 밖 (자막·dur 조정)")
    return E, Wn, total

def spec_files(args):
    out = []
    for a in args:
        if os.path.isdir(a): out += sorted(f for f in glob.glob(f"{a}/*.json") if not os.path.basename(f).startswith("_"))
        else: out.append(a)
    return out

def load(path):
    with open(path, encoding="utf-8") as f: return json.load(f)

if __name__ == "__main__":
    bad = 0
    for p in spec_files(sys.argv[1:] or [f"{HERE}/specs"]):
        s = load(p); e, w, t = check(s); bad += bool(e)
        print(f"[{s.get('id', p)}] {t:.1f}s  오류 {len(e)} / 경고 {len(w)}")
        for x in e: print("  ✗", x)
        for x in w: print("  △", x)
    sys.exit(1 if bad else 0)
