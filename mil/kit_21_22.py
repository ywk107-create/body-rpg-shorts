"""21편(긴급발진)·22편(다층 미사일 방어) 원리 그림. 모두 개념도(실제 위치·비율·성능 아님).
f(t, a) → 270x480 RGB"""
import math, random
from PIL import Image, ImageDraw
import ui
from ui import W, H, INK, CREAM, GOLD, RED, CYAN, HUD, F11, FB11
from kit import clamp, ease, eout, col

GRAY = (110, 116, 120); DARK = (14, 20, 26)

def base(c=DARK, grid=None):
    im = Image.new("RGB", (W, H), c); d = ImageDraw.Draw(im)
    if grid:
        for x in range(0, W, 24): d.line([x, 0, x, H], fill=grid)
        for y in range(0, H, 24): d.line([0, y, W, y], fill=grid)
    return im, d

def center(d, y, s, c=CREAM, f=FB11): ui.ktext(d, ((W - f.getlength(s)) / 2, y), s, c, f)

def chip_c(d, x, y, s, c):
    w = FB11.getlength(s) + 12; ui.chip(d, (clamp(x - w / 2, 4, W - w - 4), y), s, c)

def jet(d, x, y, ang, c, s=1.0):
    """위에서 본 전투기. ang=0이면 위(북)쪽"""
    pts = [(0, -12), (2, -5), (3, 0), (11, 6), (11, 8), (3, 6), (2, 9), (6, 12), (0, 11), (-6, 12), (-2, 9), (-3, 6), (-11, 8), (-11, 6), (-3, 0), (-2, -5)]
    ca, sa = math.cos(ang), math.sin(ang)
    d.polygon([(x + (px * ca - py * sa) * s, y + (px * sa + py * ca) * s) for px, py in pts], fill=c, outline=INK)

# ---------------- 레이더 화면(식별구역 개념도) ----------------
def scope(t, a):
    """args: t0, t1(미식별 항적 이동), alarm_t, jets_t(우리 편 출발), zone_text, air_text, unk_text, jet_text, foot"""
    im, d = base((8, 22, 18), (16, 40, 32)); cx, cy = 135, 330
    for r in (60, 120, 180, 240): d.arc([cx - r, cy - r, cx + r, cy + r], 180, 360, fill=(30, 74, 56))
    sw = math.radians(180 + (t * 80) % 180)
    d.line([cx, cy, cx + 240 * math.cos(sw), cy + 240 * math.sin(sw)], fill=(80, 190, 120))
    for r, c in ((172, GOLD), (92, CYAN)):  # 바깥=식별구역, 안=영공
        for g in range(200, 341, 7): d.arc([cx - r, cy - r, cx + r, cy + r], g, g + 4, fill=c, width=2)
    ui.ktext(d, (14, 214), a.get("zone_text", "식별구역"), GOLD, FB11)
    ui.ktext(d, (cx - FB11.getlength(a.get("air_text", "영공")) / 2, 268), a.get("air_text", "영공"), CYAN, FB11)
    t0, t1 = a.get("t0", 0.2), a.get("t1", 4.0); k = clamp((t - t0) / (t1 - t0))
    ux, uy = 228 - 58 * k, 112 + 70 * k; at = a.get("alarm_t")
    hot = at is not None and t >= at
    for i in range(1, 6): d.point((ux + i * 7, uy - i * 8.4), fill=(150, 110, 90))
    d.rectangle([ux - 3, uy - 3, ux + 3, uy + 3], fill=RED if hot else CREAM)
    if hot:
        r = 8 + ((t - at) * 26) % 18; d.ellipse([ux - r, uy - r, ux + r, uy + r], outline=RED)
        if int((t - at) * 4) % 2 == 0: chip_c(d, 56, 112, "ALERT", RED)
    chip_c(d, ux - 6, uy + 12, a.get("unk_text", "미식별 항적"), RED if hot else CREAM)
    jt = a.get("jets_t")
    if jt is not None and t >= jt:
        j = ease(clamp((t - jt) / 2.2))
        for o in (-9, 9):
            x, y = 96 + (ux - 24 - 96) * j + o, 322 + (uy + 36 - 322) * j + o * 0.5
            jet(d, x, y, math.atan2(ux - 96, 322 - uy), HUD, 0.7)
        ui.ktext(d, (30, 300), a.get("jet_text", "아군 전투기"), HUD, FB11)
    ui.ktext(d, (8, 338), a.get("foot", "개념도 · 실제 구역선 아님"), GRAY, F11)
    return im

# ---------------- 비상대기실 / 주기장 ----------------
def pilot(d, x, y, run=0.0, sit=False):
    suit, dk = (96, 112, 70), (66, 78, 50)
    if sit:
        d.rectangle([x - 5, y - 26, x + 5, y - 10], fill=suit); d.rectangle([x - 5, y - 10, x + 14, y - 5], fill=dk)
        d.rectangle([x + 9, y - 5, x + 14, y + 6], fill=dk); hy = y - 32
    else:
        sw = math.sin(run) * 7 if run else 0
        for s in (-1, 1): d.line([x, y - 12, x + s * (3 + sw * s), y + 6], fill=dk, width=4)
        d.rectangle([x - 5, y - 28, x + 5, y - 11], fill=suit)
        d.line([x, y - 25, x - 8 - sw / 2, y - 15], fill=suit, width=3); d.line([x, y - 25, x + 8 + sw / 2, y - 15], fill=suit, width=3)
        hy = y - 34
    d.ellipse([x - 5, hy - 5, x + 5, hy + 5], fill=(224, 180, 140), outline=INK); d.rectangle([x - 5, hy - 6, x + 5, hy - 3], fill=(60, 44, 34))

def alertroom(t, a):
    """args: ring_t(벨 울림), run_t(뛰어나감), clock_text, chip, foot"""
    im, d = base((34, 36, 44)); G = 300
    d.rectangle([0, G, W, H], fill=(52, 44, 38)); d.line([0, G, W, G], fill=(92, 80, 66), width=2)
    rt, go = a.get("ring_t", 1.2), a.get("run_t", 2.2); ring = t >= rt
    d.rectangle([20, 128, 92, 186], fill=(20, 28, 52), outline=(130, 120, 100), width=3)  # 창
    for i in range(12): d.point((26 + (i * 37) % 60, 134 + (i * 23) % 46), fill=CREAM)
    on = ring and int((t - rt) * 6) % 2 == 0
    d.rectangle([122, 122, 148, 140], fill=RED if on else (110, 40, 36), outline=INK)
    if ring:
        for i in range(3):
            r = 18 + ((t - rt) * 40 + i * 16) % 48; d.arc([135 - r, 131 - r, 135 + r, 131 + r], 20, 160, fill=RED)
        chip_c(d, 135, 170, a.get("chip", "비상벨!"), RED)
    d.rectangle([210, 186, 258, G], fill=(12, 14, 20) if t >= go else (86, 70, 54), outline=(150, 128, 100), width=3)  # 문
    for i, x0 in enumerate((52, 104, )):
        d.rectangle([x0 - 14, G - 12, x0 + 16, G - 6], fill=(120, 94, 64)); d.rectangle([x0 - 14, G - 36, x0 - 9, G + 4], fill=(120, 94, 64))
        k = clamp((t - go - i * 0.25) / 1.5)
        if t < rt + 0.2 + i * 0.1: pilot(d, x0, G - 6, sit=True)
        elif k < 1: pilot(d, x0 + (232 - x0) * k, G + 4, run=(t * 14 + i) if k > 0 else 0)
    center(d, 322, a.get("foot", "비상대기실"), GRAY)
    return im

def apron(t, a):
    """주기장: 정비사·조종사가 전투기로. args: steps[{text,t}], foot"""
    im, d = base((26, 34, 58)); G = 300
    for i in range(40): d.point(((i * 73) % W, 100 + (i * 41) % 110), fill=(170, 180, 200))
    d.pieslice([-30, 130, 300, 420], 180, 360, fill=(58, 62, 68), outline=(110, 114, 120))  # 격납고
    d.pieslice([2, 158, 268, 392], 180, 360, fill=(30, 32, 38))
    d.rectangle([0, 275, W, H], fill=(50, 52, 56)); d.line([0, 275, W, 275], fill=(100, 102, 108))
    c, dk = (150, 156, 162), (100, 106, 114)
    d.polygon([(52, 240), (72, 233), (190, 233), (232, 243), (190, 251), (70, 251)], fill=c, outline=INK)  # 기체
    d.polygon([(70, 234), (64, 196), (82, 196), (104, 234)], fill=dk, outline=INK)
    d.polygon([(110, 246), (150, 246), (122, 260), (100, 260)], fill=dk, outline=INK)
    d.pieslice([158, 222, 198, 246], 180, 360, fill=(40, 70, 96), outline=INK)
    for x in (112, 186):
        d.line([x, 251, x, 272], fill=dk, width=3); d.ellipse([x - 6, 267, x + 6, 279], fill=INK, outline=GRAY)
    for y in range(240, 290, 9): d.line([166, y, 180, y], fill=GOLD)
    d.line([166, 236, 166, 290], fill=GOLD); d.line([180, 236, 180, 290], fill=GOLD)
    k = clamp(t / 1.4)
    if k < 1: pilot(d, 262 - 89 * k, 292, run=t * 14)
    else: pilot(d, 173, 292 - 40 * ease(clamp((t - 1.6) / 1.4)))
    pilot(d, 44 + 6 * math.sin(t * 3), 302, run=t * 5)
    if t > 3.0 and int(t * 8) % 2 == 0: d.polygon([(52, 237), (30, 242), (52, 248)], fill=(255, 170, 70))
    y = 104
    for s in a.get("steps", []):
        if t >= s["t"]: chip_c(d, 200, y, s["text"], GOLD); y += 18
    center(d, 322, a.get("foot", ""), GRAY)
    return im

# ---------------- 요격 접근(위에서 본 개념도) ----------------
def intercept(t, a):
    """args: mode=join(뒤에서 접근)|radio(경고방송)|block(앞을 가로질러 항로 유도)|home(귀환), unk_text, us_text, bubble, foot"""
    im, d = base((44, 84, 120)); m = a.get("mode", "join")
    for i in range(14):
        x, y = (i * 83) % 300 - 20, (i * 57 + t * 46) % 300 + 90
        d.ellipse([x, y, x + 34, y + 9], fill=(74, 114, 148))
    ux, uy = 135, 190; ang = 0.0
    if m == "block": ang = 0.7 * ease(clamp((t - 2.0) / 1.8))
    if m == "home": uy = 190 - 90 * ease(clamp(t / 4))
    jet(d, ux + 40 * ang, uy, ang, (190, 80, 70), 2.0)
    chip_c(d, ux, uy - 46, a.get("unk_text", "미식별기"), RED)
    if m == "join":
        k = ease(clamp(t / 3.0)); p = [(60 + 18 * k, 420 - 205 * k, 0.0), (225 - 22 * k, 440 - 195 * k, 0.0)]
    elif m == "radio":
        p = [(76, 214, 0.0), (206, 246, 0.0)]
        for i in range(3):
            r = 12 + (t * 36 + i * 15) % 46; d.arc([76 - r, 214 - r, 76 + r, 214 + r], 300, 380, fill=CREAM, width=2)
    elif m == "block":
        k = ease(clamp(t / 2.4)); p = [(40 + 120 * k, 260 - 140 * k, 0.8 * k + 0.1), (214 + 20 * ang, 250, ang)]
    else:
        k = ease(clamp(t / 3.5)); p = [(80 - 30 * k, 230 + 90 * k, -2.6 * k), (200 - 10 * k, 255 + 90 * k, -2.6 * k)]
    for x, y, g in p: jet(d, x, y, g, (196, 204, 212), 1.5)
    q = p[1] if m == "block" else p[0]  # 차단 비행은 위쪽 기체가 상대 라벨과 겹침
    chip_c(d, q[0], q[1] + 24, a.get("us_text", "아군"), HUD)
    if a.get("bubble") and t > 0.5: chip_c(d, 135, 292, a["bubble"], CREAM)
    ui.ktext(d, (8, 338), a.get("foot", "개념도"), (180, 200, 214), F11)
    return im

# ---------------- 고도별 방어층 ----------------
GY = 316

def layers(t, a):
    """args: bands[{y0,y1,name,alt,sys,color,t,state(on|dim)}], missile{t0,t1,stop(0~1, 요격 위치)}, shots[{t,at(0~1),hit}], gap(층 사이 문구), foot"""
    im, d = base((14, 18, 36))
    for i in range(30): d.point(((i * 67) % W, 100 + (i * 29) % 120), fill=(120, 128, 156))
    for b in a.get("bands", []):
        bt = b.get("t", 0)
        if t < bt: continue
        c = col(b.get("color", "cyan")) if isinstance(b.get("color", "cyan"), str) else b["color"]
        if b.get("state") == "dim": c = GRAY
        k = eout(clamp((t - bt) / 0.4)); y0, y1 = b["y0"], b["y1"]
        d.rectangle([6, y0, 6 + 258 * k, y1], fill=tuple(int(v * 0.22 + 14) for v in c), outline=c)
        if k >= 1:
            ui.ktext(d, (13, y0 + 5), b["name"], c, FB11); ui.ktext(d, (13, y0 + 20), b.get("alt", ""), CREAM, F11)
            if b.get("sys"): ui.ktext(d, (13, y0 + 37), b["sys"], CREAM, FB11)
    d.polygon([(0, GY), (40, GY - 8), (90, GY), (150, GY - 5), (220, GY + 2), (W, GY - 6), (W, H), (0, H)], fill=(40, 48, 34))
    d.rectangle([118, GY - 14, 152, GY - 2], fill=(150, 150, 140), outline=INK)
    ms = a.get("missile")
    if ms:
        path = lambda s: (262 - 127 * s, 104 + 198 * s ** 1.25)
        k = clamp((t - ms.get("t0", 0)) / (ms.get("t1", 4) - ms.get("t0", 0))); s = min(k, ms.get("stop", 1.0))
        done = k >= ms.get("stop", 1.0) and ms.get("stop", 1.0) < 1
        for i in range(int(s * 40)): d.point(path(i / 40), fill=(220, 110, 90))
        x, y = path(s)
        if not done: d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=RED, outline=CREAM)
        for sh in a.get("shots", []):
            hx, hy = path(sh["at"]); st = sh["t"]
            if not sh.get("hit"): hx -= 20; hy -= 6
            if t < st - 0.8: continue
            j = clamp((t - st + 0.8) / 0.8); x, y = 135 + (hx - 135) * j, GY - 14 + (hy - GY + 14) * j
            d.line([135 + (x - 135) * 0.35, GY - 14 + (y - GY + 14) * 0.35, x, y], fill=(150, 200, 220))
            if j < 1: d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=CYAN)
            elif sh.get("hit"):
                r = 4 + min(t - st, 0.5) * 34
                if t - st < 0.9:
                    d.ellipse([hx - r, hy - r, hx + r, hy + r], fill=(255, 150, 60)); d.ellipse([hx - r / 2, hy - r / 2, hx + r / 2, hy + r / 2], fill=(255, 236, 150))
                chip_c(d, hx + 30, hy - 26, "요격", GOLD)
            else: chip_c(d, hx - 8, hy - 18, "빗나감", GRAY)
    ui.ktext(d, (8, 338), a.get("foot", "개념도 · 높이는 대략"), GRAY, F11)
    return im

# ---------------- 여러 번 쏘면: 가정 계산 ----------------
def odds(t, a):
    """args: stages[{label,left(100발 중 남는 수),t}], top, foot"""
    im, d = base((16, 20, 28), (24, 30, 40))
    stages = a.get("stages", []); cur = [s for s in stages if t >= s.get("t", 0)]
    left = cur[-1]["left"] if cur else 100; label = cur[-1]["label"] if cur else ""
    center(d, 106, a.get("top", "가정: 날아오는 100발"), CREAM)
    order = list(range(100)); random.Random(22).shuffle(order); alive = set(order[:left])
    for i in range(100):
        x, y = 54 + (i % 10) * 17, 128 + (i // 10) * 15
        if i in alive: d.polygon([(x, y + 9), (x - 3, y + 2), (x - 3, y - 2), (x + 3, y - 2), (x + 3, y + 2)], fill=RED)
        else: d.line([x - 2, y + 2, x + 2, y + 6], fill=(60, 90, 80)); d.line([x + 2, y + 2, x - 2, y + 6], fill=(60, 90, 80))
    chip_c(d, 135, 284, label, GOLD)
    center(d, 306, f"뚫고 지나가는 수: {left}", RED)
    ui.ktext(d, (8, 338), a.get("foot", "이해용 가정값 · 실제 성능 아님"), GRAY, F11)
    return im

KIT = {
    "scope":     (scope, [], set(), "레이더 화면(식별구역·영공 개념도). args: t0,t1,alarm_t,jets_t,zone_text,air_text,unk_text,jet_text,foot"),
    "alertroom": (alertroom, [], set(), "비상대기실: 벨→조종사 뛰어나감. args: ring_t, run_t, chip, foot"),
    "apron":     (apron, [], set(), "주기장: 조종사가 사다리로 탑승. args: steps[{text,t}], foot"),
    "intercept": (intercept, [], set(), "위에서 본 요격 접근. args: mode=join|radio|block|home, unk_text, us_text, bubble, foot"),
    "layers":    (layers, [], set(), "고도별 방어층. args: bands[{y0,y1,name,alt,sys,color,t,state}], missile{t0,t1,stop}, shots[{t,at,hit}], foot"),
    "odds":      (odds, [], set(), "100발 가정 계산 점 그림. args: stages[{label,left,t}], top, foot"),
}
