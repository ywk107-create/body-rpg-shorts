"""장면 라이브러리 v2: 도입(상황형) + 본문(설명형). 모든 함수 f(t, ctx) -> Image
ctx: {"region": "leg"/"arm"/..., "hero": fn, ...}"""
import math, random
from PIL import Image, ImageDraw
import lib, anim, entries2 as E2, extras as X
from lib import text, tw, box, W, H
from anim import ease, eout, ein, clamp, tiles, dither, zoom, INK, CREAM, GOLD, WARN

SKIN, SKIN_D, HAIR, SHIRT, SHIRT_D = lib.SKIN, lib.SKIN_D, lib.HAIR, lib.SHIRT, lib.SHIRT_D
PANTS = (58, 66, 44); SHOE = (40, 36, 30)
tip = E2.tip

# ---------------- 전신 측면 캐릭터 ----------------
def limb(d, a, b, w, c):
    d.line([a, b], fill=c, width=w)
    r = w // 2; d.ellipse([b[0] - r, b[1] - r, b[0] + r, b[1] + r], fill=c); d.ellipse([a[0] - r, a[1] - r, a[0] + r, a[1] + r], fill=c)

def vec(p, ang, L):  # ang: 수직 위 기준 시계방향(도)
    r = math.radians(ang); return (p[0] + math.sin(r) * L, p[1] - math.cos(r) * L)

def figure(d, ankle, shin, thigh, torso, arm_up=None, arm=(160, 20), face="neutral", foot_roll=0, tired=False):
    """측면(오른쪽 바라봄). shin/thigh/torso: 각 분절의 '아래→위' 방향 각도"""
    knee = vec(ankle, shin, 30); hip = vec(knee, thigh, 32); sh = vec(hip, torso, 36)
    toe = (ankle[0] + 12 * math.cos(math.radians(foot_roll)), ankle[1] + 12 * math.sin(math.radians(foot_roll)))
    d.line([ankle, toe], fill=SHOE, width=6)
    limb(d, ankle, knee, 9, PANTS); limb(d, knee, hip, 11, PANTS)
    limb(d, hip, sh, 14, SHIRT)
    elbow = vec(sh, arm[0], 18); hand = vec(elbow, arm[1], 16)
    limb(d, sh, elbow, 6, SHIRT_D); limb(d, elbow, hand, 5, SKIN)
    head = vec(sh, torso, 13)
    d.ellipse([head[0] - 10, head[1] - 10, head[0] + 10, head[1] + 10], fill=SKIN)
    d.pieslice([head[0] - 11, head[1] - 12, head[0] + 11, head[1] + 8], 180, 360, fill=HAIR)
    ex, ey = head[0] + 5, head[1] + 1
    if face == "strain": d.line([ex - 2, ey - 1, ex + 2, ey + 1], fill=INK); d.line([head[0] + 4, head[1] + 6, head[0] + 8, head[1] + 6], fill=INK)
    elif face == "pain": d.line([ex - 2, ey - 2, ex + 2, ey + 1], fill=INK); d.ellipse([head[0] + 5, head[1] + 4, head[0] + 9, head[1] + 8], fill=(120, 40, 50))
    else: d.rectangle([ex, ey - 1, ex + 1, ey + 1], fill=INK)
    if tired: d.line([ex - 1, ey + 2, ex + 2, ey + 2], fill=(150, 110, 160))
    return dict(knee=knee, hip=hip, sh=sh, head=head, hand=hand, ankle=ankle)

# ================= 도입(상황) 장면 =================
def hook_gym_squat(t, ctx):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, H], fill=(70, 78, 52))
    for x in range(0, W, 30): d.rectangle([x, 60, x + 1, 268], fill=(84, 92, 62))  # 벽 패널
    d.rectangle([22, 70, 26, 190], fill=(46, 50, 36)); d.rectangle([150, 70, 154, 190], fill=(46, 50, 36))  # 랙
    d.rectangle([0, 190, W, H], fill=(52, 46, 38))
    for x in range(0, W, 12): d.line([x, 190, x - 6, H], fill=(60, 54, 44))
    rep = (t * 0.55) % 1; s = (1 - math.cos(rep * 2 * math.pi)) / 2  # 0 선 자세 → 1 앉은 자세
    f = figure(d, (82, 186), 0 + 32 * s, 0 - 88 * s, 0 + 38 * s, arm=(150, 10), face="strain" if s > 0.5 else "neutral")
    bx, by = f["sh"][0] - 2, f["sh"][1] - 2
    d.rectangle([bx - 62, by - 1, bx + 62, by + 1], fill=(200, 200, 190))  # 바벨
    for px in (bx - 54, bx + 50): d.rectangle([px, by - 14, px + 5, by + 14], fill=(40, 40, 46))
    if s > 0.6:  # 허벅지 강조 (스쿼트 = 대퇴사두근)
        mx = (f["knee"][0] + f["hip"][0]) / 2; my = (f["knee"][1] + f["hip"][1]) / 2
        if int(t * 8) % 2 == 0: d.ellipse([mx - 10, my - 8, mx + 10, my + 8], outline=GOLD, width=2)
    reps = int(t * 0.55 + 0.5)
    box(d, 118, 48, 58, 14); text(d, 122, 52, "REP %d" % min(10, reps + 1), GOLD)
    return im

def hook_bed_night(t, ctx):
    im = Image.new("RGB", (W, H), (24, 26, 44)); d = ImageDraw.Draw(im)
    d.rectangle([100, 70, 160, 130], fill=(40, 46, 80)); d.rectangle([128, 70, 131, 130], fill=(24, 26, 44)); d.rectangle([100, 98, 160, 100], fill=(24, 26, 44))
    d.ellipse([140, 76, 154, 90], fill=(240, 230, 170)); d.ellipse([136, 74, 150, 88], fill=(40, 46, 80))  # 초승달
    d.rectangle([10, 160, 170, 192], fill=(70, 60, 90)); d.rectangle([10, 150, 170, 164], fill=(150, 150, 190))  # 침대
    d.ellipse([18, 136, 54, 156], fill=(230, 230, 240))  # 베개
    d.ellipse([28, 130, 50, 152], fill=SKIN); d.pieslice([26, 126, 52, 148], 180, 360, fill=HAIR)
    blink = int(t * 2.3) % 5 == 0
    if not blink: d.rectangle([42, 139, 44, 141], fill=INK)   # 눈 뜨고 있음
    else: d.line([41, 140, 45, 140], fill=INK)
    d.line([40, 144, 46, 145], fill=(150, 110, 160))  # 다크서클
    # 디지털 시계
    mins = int(t * 20)
    box(d, 20, 70, 66, 22, INK, (90, 90, 130)); text(d, 26, 74, "03:%02d" % min(59, mins), WARN, 2)
    for k in range(3):  # 뒤척임 표시
        if int(t * 3 + k) % 3 == 0: d.line([60 + k * 8, 132 - k * 2, 64 + k * 8, 130 - k * 2], fill=CREAM)
    return im

def hook_sneeze(t, ctx):
    im = anim.scene0(min(t, 2.5), panel=False)
    return zoom(im, 96, 140, 1 + 0.25 * ease(clamp(t / 2.5)))

def hook_ankle_trip(t, ctx):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); tiles(d)
    for k in range(6):  # 계단
        x0 = k * 30; y0 = 90 + k * 22
        d.rectangle([x0, y0, W, y0 + 22], fill=(120, 116, 100)); d.line([x0, y0, W, y0], fill=(170, 166, 140))
    T = 1.4
    if t < T:
        ph = t / T; x = 40 + ph * 60
        sw = math.sin(ph * math.pi * 3)
        f = figure(d, (x, 112 + ph * 44), 10 * sw, -6 * sw, 6, arm=(180 - 20 * sw, -10))
    else:
        roll = min(40, (t - T) * 260)
        f = figure(d, (100, 156), -18, -10, 18, arm=(120, 60), face="pain", foot_roll=roll)
        if t - T < 0.6:
            for k in range(8):
                a = k * math.pi / 4; r = 10 + (t - T) * 40
                d.line([100 + math.cos(a) * r, 158 + math.sin(a) * r, 100 + math.cos(a) * (r + 6), 158 + math.sin(a) * (r + 6)], fill=WARN)
        anim.popnum(d, 112, 110, "-25", anim.HPR, t - T)
    if T <= t < T + 0.25:
        r = random.Random(int(t * 100)); im = im.transform(im.size, Image.AFFINE, (1, 0, r.randint(-3, 3), 0, 1, r.randint(-3, 3)), fillcolor=anim.OL2)
    return im

# ================= 본문(설명) 장면 =================
def sc_invade(t, ctx): return anim.scene1(min(t, 2.9))
def sc_battle(t, ctx): return anim.scene2(min(t, 3.9))

TEARS = [(40, 120), (96, 160), (130, 210), (60, 240), (120, 110), (84, 200)]
def sc_microtear(t, ctx):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); E2._lvl_fascicle(d, t)
    load = 0.5 + 0.5 * math.sin(t * 6)
    im = im.transform(im.size, Image.AFFINE, (1, 0, 0, 0, 1 + 0.03 * load, -4 * load), fillcolor=(120, 30, 40))  # 하중에 눌림
    d = ImageDraw.Draw(im)
    for k, (x, y) in enumerate(TEARS):
        if t > 0.4 + k * 0.35:
            d.line([x - 9, y - 4, x - 2, y + 3, x + 3, y - 2, x + 9, y + 4], fill=INK, width=2)
            d.line([x - 9, y - 4, x - 2, y + 3, x + 3, y - 2, x + 9, y + 4], fill=WARN, width=1)
    box(d, 104, 66, 70, 14); text(d, 108, 70, "LOAD", CREAM)
    for k in range(4): d.rectangle([134 + k * 8, 71, 139 + k * 8, 75], fill=WARN if load * 4 > k else (64, 68, 50))
    if t > 0.8: tip(d, 8, 92, "MICRO TEAR", WARN, CREAM)
    return im

def sc_rebuild(t, ctx):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); E2._lvl_fascicle(d, t)
    for k, (x, y) in enumerate(TEARS):
        p = clamp((t - 0.3 - k * 0.25) / 1.2)
        if p < 1:
            c = tuple(int(WARN[i] + ((120, 210, 120)[i] - WARN[i]) * p) for i in range(3))
            d.line([x - 9, y - 4, x - 2, y + 3, x + 3, y - 2, x + 9, y + 4], fill=c, width=2)
        else:
            d.ellipse([x - 10, y - 10, x + 10, y + 10], outline=(120, 210, 120), width=2)
        sx = x + (1 - eout(clamp((t - k * 0.2) / 0.8))) * 60  # 위성세포/재료 이동
        d.ellipse([sx - 3, y - 14, sx + 3, y - 8], fill=GOLD)
    if t > 0.6: tip(d, 8, 92, "PROTEIN SYNTH UP", (120, 210, 120), INK)
    return im

def lift(im, dy=70, fill=(101, 111, 69)):
    return im.transform(im.size, Image.AFFINE, (1, 0, 0, 0, 1, dy), fillcolor=fill)

def sc_inflame(t, ctx): return lift(_inflame(t, ctx))
def _scan_lift(t):
    im = lift(E2.scan(min(t, 2.8), label=False)); d = ImageDraw.Draw(im)
    box(d, 4, 66, 84, 14); text(d, 8, 70, "SCAN %d%%" % int(clamp(t / 1.6) * 100), GOLD); return im
def _inflame(t, ctx):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); tiles(d); E2._leg(d, True)
    sw = eout(clamp(t / 1.5))
    ov = Image.new("RGB", (W, H), (230, 70, 70)); m = Image.new("L", (W, H), 0)
    r = int(14 + 18 * sw); ImageDraw.Draw(m).ellipse([114 - r, 230 - r, 114 + r, 230 + r], fill=int(90 + 30 * math.sin(t * 5)))
    im.paste(ov, (0, 0), m); d = ImageDraw.Draw(im)
    d.line([(104, 214), (124, 238)], fill=WARN if int(t * 6) % 2 else CREAM, width=3)
    for i, x in enumerate((60, 140, 100)):
        p = eout(clamp((t - 0.5 - i * 0.3) / 0.8)); lib.neut(d, int(x + (114 - x) * p * 0.7), int(300 + (236 - 300) * p))
    tip(d, 8, 160, "SWELLING", WARN, CREAM)
    return im

def sc_hypnogram(t, ctx):
    """수면 단계 그래프: 4시간에서 알람으로 끊김 → 뒤쪽 렘수면 손실"""
    im = Image.new("RGB", (W, H), (24, 26, 44)); d = ImageDraw.Draw(im)
    box(d, 6, 64, 168, 124, (30, 34, 56), (90, 90, 130))
    levels = {"W": 74, "REM": 90, "N1": 106, "N2": 122, "N3": 150}
    for k, y in levels.items(): text(d, 10, y - 3, k, (150, 150, 190))
    # 8시간 패턴 (뒤로 갈수록 깊은잠↓ 렘↑)
    pat = ["W", "N1", "N2", "N3", "N3", "N2", "REM", "N2", "N3", "N2", "REM", "N2", "N2", "REM", "REM", "N2", "N2", "REM", "REM", "N1", "REM", "REM", "N1", "W"]
    x0, x1 = 34, 166; dx = (x1 - x0) / len(pat)
    cut = int(len(pat) * 0.5)  # 4시간
    prog = clamp(t / 2.0)
    for i, s in enumerate(pat[:-1]):
        xa, xb = x0 + i * dx, x0 + (i + 1) * dx
        if i / len(pat) > prog: break
        lost = i >= cut
        c = (80, 80, 110) if lost else ((230, 120, 200) if s == "REM" else CREAM)
        d.line([xa, levels[s], xb, levels[s]], fill=c, width=2); d.line([xb, levels[s], xb, levels[pat[i + 1]]], fill=c)
    ax = x0 + cut * dx
    if prog > 0.5:
        d.line([ax, 70, ax, 182], fill=WARN)
        box(d, int(ax) - 22, 166, 44, 13, WARN, CREAM); text(d, int(ax) - 18, 169, "ALARM", CREAM)
        if t > 1.4: tip(d, int(ax) + 4, 72, "LOST REM", (230, 120, 200), INK)
    text(d, 34, 172, "0H", (150, 150, 190)); text(d, 150, 172, "8H", (150, 150, 190))
    return im

def sc_tired_day(t, ctx):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); tiles(d)
    d.rectangle([0, 210, W, 240], fill=(110, 90, 70)); d.rectangle([0, 240, W, H], fill=(80, 66, 52))  # 책상
    d.rectangle([118, 160, 168, 208], fill=(40, 44, 50)); d.rectangle([122, 164, 164, 200], fill=(90, 120, 140))  # 모니터
    d.rectangle([30, 196, 44, 210], fill=CREAM); d.rectangle([44, 199, 47, 205], fill=CREAM)  # 커피
    nod = max(0, math.sin(t * 2.2)) * 10
    cx, cy = 80, 150 + nod
    d.rectangle([52, 190, 108, 240], fill=SHIRT)
    d.ellipse([cx - 22, cy - 26, cx + 22, cy + 22], fill=SKIN); d.pieslice([cx - 24, cy - 30, cx + 24, cy + 6], 180, 360, fill=HAIR)
    for ex in (cx - 9, cx + 9):
        d.line([ex - 4, cy - 2, ex + 4, cy - 2], fill=INK)  # 반쯤 감긴 눈
        d.arc([ex - 5, cy - 1, ex + 5, cy + 5], 20, 160, fill=(150, 110, 160))  # 다크서클
    d.ellipse([cx - 4, cy + 8, cx + 4, cy + 14], fill=(120, 40, 50)) if int(t * 1.5) % 3 == 0 else d.line([cx - 4, cy + 11, cx + 4, cy + 11], fill=INK)
    debuffs = [("FOCUS -30%", 0.3), ("REACTION SLOW", 1.0), ("HUNGER UP", 1.7)]
    for i, (s, t0) in enumerate(debuffs):
        if t > t0:
            p = eout(clamp((t - t0) / 0.3)); x = int(-120 + 128 * p)
            box(d, x, 92 + i * 17, tw(s) + 20, 14, (60, 20, 22), WARN); lib.ic_virus if False else None
            d.polygon([(x + 4, 96 + i * 17), (x + 10, 96 + i * 17), (x + 7, 101 + i * 17)], fill=WARN); text(d, x + 14, 96 + i * 17, s, CREAM)
    return im

def _brain(d, t):
    d.rectangle([0, 0, W, H], fill=(26, 28, 46)); rnd = random.Random(4)
    for _ in range(14):
        x, y = rnd.randint(14, 166), rnd.randint(80, 290)
        for _ in range(3):
            a = rnd.uniform(0, 6.28); d.line([x, y, x + math.cos(a) * 26, y + math.sin(a) * 26], fill=(80, 84, 130))
        d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(160, 150, 210))

def sc_brain_clean(t, ctx):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); _brain(d, t)
    rnd = random.Random(8)
    for k in range(40):
        ph = rnd.random(); x0 = rnd.randint(0, W); y = rnd.randint(80, 300)
        x = (x0 + t * 70) % (W + 20) - 10
        d.rectangle([int(x), y, int(x) + 4, y + 1], fill=(110, 170, 240))  # 뇌척수액 흐름
    for k in range(18):  # 노폐물이 쓸려 나감
        x = rnd.randint(10, 170) + t * 60 * (0.5 + rnd.random()); y = rnd.randint(80, 300)
        if x < W: d.rectangle([int(x), y, int(x) + 2, y + 2], fill=(200, 190, 110))
    tip(d, 8, 92, "CLEANUP (ANIMAL STUDY)", (110, 170, 240), INK)
    return im

def sc_regen(t, ctx):
    base = ctx.get("regen_base", "tissue")
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    if base == "fascicle": E2._lvl_fascicle(d, t)
    elif base == "leg": tiles(d); E2._leg(d, True)
    else: yc, yb, cy = anim.tissue(d, ()); anim.rbc(d, cy, t)
    im = Image.blend(im, Image.new("RGB", (W, H), (120, 210, 120)), 0.08 + 0.04 * math.sin(t * 6)); d = ImageDraw.Draw(im)
    rnd = random.Random(9)
    for k in range(18):
        ph = (t * 0.6 + rnd.random()) % 1; text(d, rnd.randint(10, 160), int(280 - ph * 200), "+", (150, 230, 140))
    tip(d, 8, 92, "REGEN", (120, 210, 120), INK)
    return im

def sc_compare(t, ctx):
    a = sc_rebuild(min(2.6, 0.6 + t), ctx); b = sc_rebuild(min(2.6, 0.2 + t * 0.4), ctx)
    return X.split(a, b, *ctx.get("compare", ("ENOUGH", "LOW")), t)

def sc_result(t, ctx):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); tiles(d); anim.player(d, 90, 150, ctx.get("result_face", "well"))
    s = ctx.get("banner", "CLEARED!")
    by = int(-30 + 96 * eout(clamp(t / 0.45))); box(d, 14, by, 152, 24, GOLD, INK); text(d, 90 - tw(s, 2) // 2, by + 5, s, INK, 2)
    return im

def sc_sheet(t, ctx): return X.stat_sheet(t, ctx["before"], ctx["after"], ctx.get("title_en", "").upper())
def sc_cliff(t, ctx): return X.continued(t, ctx["series"]["part"], ctx["series"]["of"], ctx.get("next_en", "NEXT").upper())
def sc_item(t, ctx):
    it = ctx["item"]; bg = E2.body_map(1.0)
    return X.item_card(bg, t, it.get("en", it["name"]).upper(), [tuple(e) for e in it.get("effects", [])], it.get("time", "-"), it["evidence"])

# 장면 레지스트리: 이름 → (함수, 최소길이, 역할, 필요한 부위 집합(None=무관))
SCENES = {
    "hook_gym_squat": (hook_gym_squat, 3.0, "hook", {"leg"}),
    "hook_bed_night": (hook_bed_night, 3.0, "hook", {"brain"}),
    "hook_sneeze": (hook_sneeze, 2.6, "hook", {"nose"}),
    "hook_ankle_trip": (hook_ankle_trip, 2.6, "hook", {"ankle", "leg"}),
    "invade": (sc_invade, 3.0, "conflict", {"nose"}),
    "battle": (sc_battle, 3.5, "conflict", None),
    "microtear": (sc_microtear, 3.0, "conflict", {"leg", "arm"}),
    "rebuild": (sc_rebuild, 3.0, "recovery", {"leg", "arm"}),
    "compare": (sc_compare, 2.8, "recovery", None),
    "inflame": (sc_inflame, 3.0, "conflict", {"ankle"}),
    "hypnogram": (sc_hypnogram, 3.0, "conflict", {"brain"}),
    "tired_day": (sc_tired_day, 3.0, "conflict", {"brain"}),
    "brain_clean": (sc_brain_clean, 3.0, "recovery", {"brain"}),
    "regen": (sc_regen, 2.6, "recovery", None),
    "scan_ankle": (lambda t, ctx: _scan_lift(t), 3.0, "conflict", {"ankle"}),
    "item": (sc_item, 2.4, "recovery", None),
    "result": (sc_result, 2.4, "result", None),
    "sheet": (sc_sheet, 2.6, "result", None),
    "cliff": (sc_cliff, 2.6, "cliff", None),
}
