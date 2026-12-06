"""59편 빨간 불빛과 밤눈(nightcamp·retina·spectrum·adapt·redroom), 60편 GPS 교란(gpssky·navscreen·gpsfix·pntback).
f(t, a) → 270x480 RGB. 화면: 본문 95~345 (위는 태그·챕터 제목, 아래는 자막).
59편: 원리 설명용 개략 그림(실제 망막 세포 모양·비율, 실제 곡선 수치와 다름).
60편: 원리 설명용 개략 그림(실제 위성 배치·항법 장비 화면과 다름)."""
import math, random
from PIL import Image, ImageDraw
import ui
from ui import W, H, INK, CREAM, GOLD, RED, CYAN, HUD, F11, FB11
from kit import clamp, ease, eout
from kit_43_44 import chip_c, frame, arrow
from kit_23_24 import note
from kit_3_4 import person, draw_jet
from kit_39_40 import sat

ROD, ROD_PALE = (150, 70, 160), (196, 180, 200)
CONE = (230, 170, 80)
REDL = (255, 60, 50)

def mix(c1, c2, p):
    p = clamp(p); return tuple(int(c1[i] + (c2[i] - c1[i]) * p) for i in range(3))

def keyval(keys, t, default=1.0):
    if not keys: return default
    if t <= keys[0][0]: return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1: return v0 + (v1 - v0) * ease((t - t0) / max(1e-6, t1 - t0))
    return keys[-1][1]

def dim(im, k):
    """k=1 그대로, 0 거의 깜깜"""
    if k >= 0.999: return im
    return Image.blend(Image.new("RGB", im.size, (2, 3, 6)), im, 0.12 + 0.88 * clamp(k))

# ================= 59편: 빨간 불빛과 밤눈 =================
def nightcamp(t, a):
    """밤 훈련장 옆모습: 천막·나무·별, 가운데 사람이 손전등을 듦.
    args: light=red|white|off, on_t, off_t(불 끔), vis[[t,0~1]](주변이 보이는 정도 = 밤눈), top, foot"""
    im = ui.grad((8, 10, 24), (22, 28, 44)); d = ImageDraw.Draw(im); rnd = random.Random(9)
    for k in range(70):
        x, y = rnd.randint(0, W), rnd.randint(96, 250)
        if (k + int(t * 3)) % 11: d.point((x, y), fill=CREAM if k % 5 else GOLD)
    GY = 292
    pts = [(0, GY)] + [(x, GY - 18 - 10 * math.sin(x / 30) - 6 * math.sin(x / 11)) for x in range(0, W + 10, 10)] + [(W, GY)]
    d.polygon(pts + [(W, H), (0, H)], fill=(24, 34, 26))
    d.rectangle([0, GY, W, H], fill=(30, 40, 28))
    for x in (22, 46, 228, 250):  # 나무
        d.polygon([(x, GY - 52), (x - 12, GY - 8), (x + 12, GY - 8)], fill=(28, 52, 34), outline=(18, 30, 20))
        d.rectangle([x - 2, GY - 8, x + 2, GY], fill=(50, 38, 28))
    d.polygon([(166, GY), (200, GY - 34), (234, GY)], fill=(70, 80, 50), outline=(40, 46, 30))  # 천막
    d.polygon([(194, GY), (200, GY - 18), (206, GY)], fill=(20, 22, 16))
    vis = keyval(a.get("vis"), t, 1.0)
    im = dim(im, vis); d = ImageDraw.Draw(im)
    # 사람 + 손전등
    px, py = 100, GY + 2
    person(d, px, py, c=(90, 100, 60), sc=2.2)
    lt = a.get("light", "red"); on = t >= a.get("on_t", 0.0) and t < a.get("off_t", 99)
    hx, hy = px + 8, py - 26
    d.rectangle([hx - 2, hy - 2, hx + 6, hy + 2], fill=(60, 60, 60), outline=INK)
    if lt != "off" and on:
        c = REDL if lt == "red" else (255, 255, 236)
        cone = Image.new("RGBA", (W, H), (0, 0, 0, 0)); cd = ImageDraw.Draw(cone)
        cd.polygon([(hx + 6, hy - 2), (hx + 120, hy + 30), (hx + 90, py + 12), (hx + 6, hy + 2)], fill=c + ((70 if lt == "red" else 120),))
        cd.ellipse([hx + 60, py - 4, hx + 130, py + 14], fill=c + ((110 if lt == "red" else 170),))
        im.paste(cone, (0, 0), cone); d = ImageDraw.Draw(im)
        d.rectangle([hx + 5, hy - 2, hx + 7, hy + 2], fill=c)
        if lt == "white" and t - a.get("on_t", 0) < 0.25:
            im = ui.flash(im, (hx + 8, hy), 40, t - a.get("on_t", 0)); d = ImageDraw.Draw(im)
    frame(d, a)
    return im

def rod_cell(d, x, y0, y1, pig=1.0, glow=0.0):
    """막대세포(길쭉한 막대). pig=로돕신 색소 남은 정도"""
    c = mix(ROD_PALE, ROD, pig)
    if glow > 0: d.rectangle([x - 5, y0 - 3, x + 5, y1 + 3], fill=mix((20, 16, 34), (200, 200, 255), glow * 0.5))
    d.rectangle([x - 3, y0, x + 3, y0 + (y1 - y0) * 0.55], fill=c, outline=INK)
    d.rectangle([x - 2, y0 + (y1 - y0) * 0.55, x + 2, y1], fill=(170, 150, 140), outline=INK)
    d.ellipse([x - 3, y1 - 2, x + 3, y1 + 4], fill=(120, 100, 96), outline=INK)

def cone_cell(d, x, y0, y1, glow=0.0):
    """원뿔세포(끝이 뾰족한 원뿔)"""
    ym = y0 + (y1 - y0) * 0.45
    if glow > 0: d.ellipse([x - 12, y0 - 2, x + 12, ym + 10], fill=mix((20, 16, 34), (255, 220, 140), glow * 0.6))
    d.polygon([(x, y0 + 8), (x - 6, ym), (x + 6, ym)], fill=mix(CONE, (255, 240, 180), glow), outline=INK)
    d.rectangle([x - 3, ym, x + 3, y1], fill=(170, 150, 140), outline=INK)
    d.ellipse([x - 4, y1 - 2, x + 4, y1 + 5], fill=(120, 100, 96), outline=INK)

def retina(t, a):
    """망막 확대 단면(개략): 위에서 빛이 들어오고 막대세포(보라)·원뿔세포(주황)가 늘어섬.
    mode=parts(이름표)|cone(밝은 빛: 원뿔세포만 반짝)|rod(희미한 빛 점: 막대세포가 반짝)|bleach(흰 빛 → 막대 색소 바램, t0)|red(빨간 빛: 원뿔만 반응, 막대 색 그대로, t0).
    args: rod_text, cone_text, light_text, pig_text, top, foot"""
    im = ui.grad((16, 12, 28), (34, 22, 40)); d = ImageDraw.Draw(im)
    mode = a.get("mode", "parts"); t0 = a.get("t0", 0.6)
    Y0, Y1 = 196, 300
    d.rectangle([0, Y1 + 6, W, Y1 + 22], fill=(80, 40, 40))  # 아래 바탕층
    xs = list(range(20, W - 10, 18)); kinds = ["c" if i % 4 == 2 else "r" for i in range(len(xs))]
    # 빛
    lc = None
    if mode == "cone": lc = (255, 250, 230)
    elif mode == "rod": lc = (200, 210, 255)
    elif mode == "bleach": lc = (255, 255, 240) if t >= t0 else None
    elif mode == "red": lc = REDL if t >= t0 else None
    if lc:
        if mode == "rod":
            r = random.Random(int(t * 6))
            for k in range(10):
                x = r.uniform(10, W - 10); y = 128 + ((t * 120 + k * 37) % 62)
                d.rectangle([x, y, x + 1, y + 2], fill=lc)
        else:
            for x in range(14, W, 22):
                yy = 128 + ((t * 140 + x) % 56)
                d.line([x, yy, x, yy + 12], fill=lc, width=2)
            d.rectangle([0, 122, W, 125], fill=lc)
    p = clamp((t - t0) / 1.4)
    for x, k in zip(xs, kinds):
        if k == "r":
            pig, gl = 1.0, 0.0
            if mode == "bleach": pig = 1 - p
            if mode == "rod": gl = 0.5 + 0.5 * math.sin(t * 6 + x)
            if mode == "bleach" and t >= t0: gl = max(0, 1 - (t - t0) * 2)
            rod_cell(d, x, Y0, Y1, pig, gl)
        else:
            gl = 0.0
            if mode == "cone" or (mode == "red" and t >= t0): gl = 0.6 + 0.4 * math.sin(t * 6 + x)
            cone_cell(d, x, Y0 + 14, Y1, gl)
    if mode == "parts" or a.get("rod_text"):
        if t >= a.get("rod_t", 0.4): note(d, 10, 166, a.get("rod_text", "막대세포"), (210, 160, 230)); d.line([42, 180, 38, Y0], fill=(210, 160, 230))
    if mode == "parts" or a.get("cone_text"):
        if t >= a.get("cone_t", 1.0): note(d, 150, 166, a.get("cone_text", "원뿔세포"), CONE); d.line([164, 180, xs[6], Y0 + 14], fill=CONE)
    if a.get("light_text") and lc: note(d, 6, 130, a["light_text"], lc if lc != REDL else (255, 140, 120))
    if a.get("pig_text") and t >= t0 + 0.8: chip_c(d, 146, a["pig_text"], (210, 160, 230))
    if not a.get("foot"): a = dict(a, foot="개략도 · 실제 모양·비율과 다름")
    frame(d, a)
    return im

def spectrum(t, a):
    """가시광선 파장 띠(400~700nm) + 막대세포 감도 곡선(개략). 곡선이 draw[t0,t1]에 그려지고 red_t에 빨강 구간 강조.
    args: peak_text, red_text, red_t, top, foot"""
    im = ui.grad((14, 16, 26), (26, 28, 40)); d = ImageDraw.Draw(im)
    X0, X1, BY = 26, 236, 284
    def xof(nm): return X0 + (nm - 400) / 300 * (X1 - X0)
    for x in range(X0, X1):
        nm = 400 + (x - X0) / (X1 - X0) * 300
        if nm < 440: c = (110, 40, 200)
        elif nm < 490: c = mix((60, 80, 230), (40, 170, 230), (nm - 440) / 50)
        elif nm < 560: c = mix((40, 200, 120), (180, 220, 40), (nm - 490) / 70)
        elif nm < 600: c = mix((240, 220, 40), (250, 140, 30), (nm - 560) / 40)
        else: c = mix((250, 90, 30), (200, 20, 20), (nm - 600) / 100)
        d.line([x, BY, x, BY + 14], fill=c)
    for nm in (400, 500, 600, 700):
        note(d, xof(nm) - 12, BY + 18, f"{nm}nm", (190, 190, 180))
    # 곡선: 498nm 정점, 640nm 이후 0
    t0, t1 = a.get("draw", [0.3, 2.0]); p = clamp((t - t0) / (t1 - t0))
    def sens(nm):
        if nm >= 640: return 0.0
        return math.exp(-((nm - 498) / 52) ** 2) * (1 if nm < 600 else (640 - nm) / 40)
    pts = []
    for x in range(X0, int(X0 + (X1 - X0) * p) + 1, 2):
        nm = 400 + (x - X0) / (X1 - X0) * 300; pts.append((x, BY - 8 - 112 * sens(nm)))
    if len(pts) > 1: d.line(pts, fill=(210, 160, 230), width=2)
    note(d, X0, 124, a.get("curve_text", "막대세포가 느끼는 정도"), (210, 160, 230))
    if p >= 0.35:
        px = xof(498); d.line([px, BY - 122, px, BY], fill=(120, 110, 140))
        note(d, px + 6, BY - 128, a.get("peak_text", "498nm"), CREAM)
    rt = a.get("red_t", 99)
    if t >= rt:
        k = ease((t - rt) / 0.5); x0 = xof(640)
        if int(t * 4) % 2 or k < 1: d.rectangle([x0, BY - 130, X1, BY + 15], outline=REDL)
        d.line([x0, BY - 130, x0, BY + 15], fill=REDL)
        if a.get("red_text"): note(d, x0 - 12, BY - 148, a["red_text"], (255, 140, 120))
    frame(d, a)
    return im

def adapt(t, a):
    """밤눈 적응 그래프(개략): 가로 어둠 속 시간(0~30분), 세로 밤눈 감도. 곡선이 draw[t0,t1]에 차오름.
    mode=plain|flash(flash_t: 흰 빛 번쩍 → 곡선이 바닥으로 떨어짐)|red(빨간 빛 켜도 곡선 그대로, red_t).
    args: x_text, y_text, end_text, flash_text, red_text, top, foot"""
    im = ui.grad((12, 14, 26), (24, 26, 40)); d = ImageDraw.Draw(im)
    X0, X1, Y0, Y1 = 40, 236, 136, 290
    d.line([X0, Y1, X1, Y1], fill=CREAM); d.line([X0, Y0, X0, Y1], fill=CREAM)
    for m in (0, 10, 20, 30):
        x = X0 + (X1 - X0) * m / 30; d.line([x, Y1, x, Y1 + 3], fill=CREAM); note(d, x - 8, Y1 + 6, f"{m}분", (190, 190, 180))
    note(d, X1 - 80, Y1 + 22, a.get("x_text", "어둠 속 시간"), (190, 190, 180))
    note(d, X0 - 4, Y0 - 22, a.get("y_text", "밤눈(감도)"), (210, 160, 230))
    mode = a.get("mode", "plain"); t0, t1 = a.get("draw", [0.3, 2.8])
    def curve(q): return 1 - math.exp(-q * 3.2) * 0.98
    p = clamp((t - t0) / (t1 - t0))
    ft = a.get("flash_t", 99); drop = mode == "flash" and t >= ft
    pf = clamp((ft - t0) / (t1 - t0)) if mode == "flash" else 1
    pts = []
    for i in range(0, 61):
        q = i / 60
        if q > p: break
        if drop and q > pf: break
        pts.append((X0 + (X1 - X0) * q, Y1 - (Y1 - Y0) * curve(q)))
    if len(pts) > 1: d.line(pts, fill=(210, 160, 230), width=2)
    if pts: d.ellipse([pts[-1][0] - 3, pts[-1][1] - 3, pts[-1][0] + 3, pts[-1][1] + 3], fill=CREAM)
    if drop:
        k = eout((t - ft) / 0.4); xq = X0 + (X1 - X0) * pf; yq = Y1 - (Y1 - Y0) * curve(pf)
        yy = yq + (Y1 - 4 - yq) * k
        d.line([xq, yq, xq, yy], fill=(255, 255, 230), width=2); d.ellipse([xq - 3, yy - 3, xq + 3, yy + 3], fill=(255, 255, 230))
        if t - ft < 0.3: im = ui.flash(im, (int(xq), int(yq)), 30, t - ft); d = ImageDraw.Draw(im)
        if a.get("flash_text") and t >= ft + 0.4: note(d, xq + 8, Y1 - 40, a["flash_text"], (255, 255, 230))
    if mode == "red" and t >= a.get("red_t", 99):
        x = X0 + (X1 - X0) * min(p, 1); d.rectangle([X0, Y0, x, Y1], outline=None)
        d.line([X0 + 2, Y1 - 3, x, Y1 - 3], fill=REDL, width=3)
        if a.get("red_text"): note(d, X0 + 10, Y1 - 24, a["red_text"], (255, 140, 120))
    if p >= 1 and a.get("end_text") and not drop: note(d, X1 - 90, Y0 - 4, a["end_text"], GOLD)
    if not a.get("foot"): a = dict(a, foot="개념도 · 실제 곡선과 다름")
    frame(d, a)
    return im

def redroom(t, a):
    """붉은 조명 속 실내(개략). mode=sub(잠수함 지휘실: 잠망경·계기판)|pilot(조종사 옆얼굴 + 빨간 렌즈 고글, 창밖 밤 활주로).
    args: chip, chip_t, top, foot"""
    mode = a.get("mode", "sub")
    if mode == "sub":
        im = ui.grad((40, 6, 8), (80, 14, 14)); d = ImageDraw.Draw(im)
        d.rectangle([0, 300, W, H], fill=(30, 6, 8))
        for i in range(4):  # 계기판
            x = 10 + i * 64; d.rectangle([x, 200, x + 56, 300], fill=(60, 12, 14), outline=(120, 30, 30))
            for k in range(3):
                bl = (int(t * 3) + i + k) % 4 == 0
                d.rectangle([x + 8 + k * 16, 216, x + 18 + k * 16, 222], fill=(255, 90, 70) if bl else (140, 30, 28))
            d.ellipse([x + 14, 236, x + 42, 264], outline=(200, 60, 50)); an = t * 0.8 + i
            d.line([x + 28, 250, x + 28 + 10 * math.cos(an), 250 + 10 * math.sin(an)], fill=(255, 120, 90))
        d.rectangle([128, 110, 142, 196], fill=(90, 20, 20), outline=(160, 40, 40))  # 잠망경
        d.rectangle([118, 176, 152, 196], fill=(110, 24, 24), outline=(180, 50, 50))
        person(d, 108, 300, c=(70, 20, 20), sc=2.4)
        for x in (60, 210):
            d.ellipse([x - 6, 102, x + 6, 112], fill=(255, 70, 60))
    else:
        im = ui.grad((6, 8, 20), (18, 22, 40)); d = ImageDraw.Draw(im); rnd = random.Random(4)
        for k in range(40): d.point((rnd.randint(0, W), rnd.randint(96, 220)), fill=CREAM)
        for i in range(8):  # 활주로 불빛
            x = 20 + i * 32; d.rectangle([x, 286, x + 3, 288], fill=GOLD if (i + int(t * 4)) % 2 else (180, 140, 60))
        d.rectangle([0, 292, W, H], fill=(16, 18, 16))
        # 조종사 옆얼굴(오른쪽 봄)
        cx, cy = 120, 210
        d.ellipse([cx - 40, cy - 46, cx + 40, cy + 40], fill=(70, 74, 70), outline=INK)  # 헬멧
        d.rectangle([cx - 10, cy + 20, cx + 30, cy + 70], fill=(80, 86, 60), outline=INK)
        d.polygon([(cx + 20, cy - 10), (cx + 46, cy - 4), (cx + 44, cy + 24), (cx + 18, cy + 28)], fill=(220, 184, 150), outline=INK)
        d.rectangle([cx + 14, cy - 10, cx + 50, cy + 4], fill=(40, 40, 40), outline=INK)  # 고글 테
        g = 0.7 + 0.3 * math.sin(t * 3)
        d.rectangle([cx + 22, cy - 7, cx + 48, cy + 1], fill=mix((120, 20, 20), REDL, g))
        d.line([cx - 36, cy - 4, cx + 14, cy - 4], fill=(40, 40, 40), width=3)
    if a.get("chip") and t >= a.get("chip_t", 0.8): chip_c(d, 314, a["chip"], (255, 140, 120))
    if not a.get("foot"): a = dict(a, foot="개략도")
    frame(d, a)
    return im

# ================= 60편: GPS 교란 =================
SATS = [(40, 146), (104, 132), (170, 136), (232, 150)]

def sea_ship(d, x, y):
    d.polygon([(x - 22, y - 6), (x + 22, y - 6), (x + 28, y - 10), (x + 18, y + 4), (x - 20, y + 4)], fill=(150, 156, 160), outline=INK)
    d.rectangle([x - 8, y - 16, x + 8, y - 6], fill=(200, 200, 196), outline=INK)
    d.line([x, y - 16, x, y - 24], fill=CREAM); d.rectangle([x - 2, y - 26, x + 2, y - 24], fill=GOLD)

def dline(d, p0, p1, c, prog=1.0, seg=10, phase=0.0, fade=False):
    n = 24
    for i in range(n):
        if (i + int(phase)) % 2: continue
        q0, q1 = i / n, (i + 1) / n
        if q1 > prog: break
        cc = mix(c, (40, 50, 70), q0 * 0.85) if fade else c
        d.line([(p0[0] + (p1[0] - p0[0]) * q0, p0[1] + (p1[1] - p0[1]) * q0), (p0[0] + (p1[0] - p0[0]) * q1, p0[1] + (p1[1] - p0[1]) * q1)], fill=cc, width=1 if fade and q0 > 0.5 else 2)

def gpssky(t, a):
    """옆에서 본 하늘(개략): 위에 GPS 위성 4개, 아래 바다 위 배가 신호를 받음.
    mode=normal(신호 점선)|alt(고도 자 + alt_text)|weak(신호가 내려올수록 흐려짐 + weak_text)|jam(jam_t부터 왼쪽 송신기가 붉은 잡음 링, 신호가 묻힘)|spoof(spoof_t부터 가짜 신호(주황) + 배의 '유령' 위치가 옆으로 감).
    args: alt_text, weak_text, jam_text, spoof_text, rx_text, top, foot"""
    im = ui.grad((6, 8, 22), (30, 44, 76)); d = ImageDraw.Draw(im); rnd = random.Random(2)
    for k in range(40): d.point((rnd.randint(0, W), rnd.randint(96, 200)), fill=(180, 180, 200))
    mode = a.get("mode", "normal"); SY = 290
    d.rectangle([0, SY, W, H], fill=(20, 50, 80))
    for k in range(6): d.line([0, SY + 6 + k * 8, W, SY + 6 + k * 8], fill=(30, 66, 100))
    sx, sy = 150, SY - 2
    for i, (x, y) in enumerate(SATS): sat(d, x, y)
    jam = mode == "jam" and t >= a.get("jam_t", 0.8)
    sp = mode == "spoof" and t >= a.get("spoof_t", 0.8)
    ph = t * 10
    for i, (x, y) in enumerate(SATS):
        if jam:
            k = clamp((t - a.get("jam_t", 0.8)) / 0.8)
            dline(d, (x, y + 4), (sx, sy - 24), mix(HUD, (50, 70, 60), k), 1.0, phase=ph, fade=True)
        else:
            dline(d, (x, y + 4), (sx, sy - 24), HUD, 1.0, phase=ph, fade=(mode == "weak"))
    sea_ship(d, sx, sy)
    if mode == "alt":
        d.line([258, 150, 258, SY], fill=CREAM)
        for y in (150, SY): d.line([252, y, 264, y], fill=CREAM)
        if a.get("alt_text"): note(d, 170, 204, a["alt_text"], GOLD)
    if mode == "weak" and a.get("weak_text") and t >= 0.8: note(d, 20, 250, a["weak_text"], CREAM)
    if mode == "jam":
        tx, ty = 26, SY - 30
        d.polygon([(tx - 10, SY), (tx, ty), (tx + 10, SY)], outline=(200, 80, 70)); d.line([tx - 5, SY - 15, tx + 5, SY - 15], fill=(200, 80, 70))
        d.ellipse([tx - 3, ty - 3, tx + 3, ty + 3], fill=REDL)
        if jam:
            for k in range(5):
                r = ((t - a.get("jam_t", 0.8)) * 70 + k * 30) % 150 + 4
                rr = random.Random(k + int(t * 8))
                for g in range(0, 360, 12):
                    an = math.radians(g); x = tx + r * math.cos(an); y = ty - abs(r * math.sin(an)) * 0.9
                    if y < SY: d.rectangle([x, y, x + 1, y + 1], fill=mix(REDL, (60, 20, 20), r / 160) if rr.random() > 0.3 else (120, 40, 40))
            if t >= a.get("jam_t", 0.8) + 0.8:
                d.line([sx - 8, sy - 34, sx + 8, sy - 18], fill=REDL, width=2); d.line([sx + 8, sy - 34, sx - 8, sy - 18], fill=REDL, width=2)
            if a.get("jam_text"): note(d, 8, SY + 12, a["jam_text"], (255, 140, 120))
    if mode == "spoof":
        tx, ty = 246, SY - 30
        d.polygon([(tx - 10, SY), (tx, ty), (tx + 10, SY)], outline=(230, 150, 60)); d.ellipse([tx - 3, ty - 3, tx + 3, ty + 3], fill=(250, 160, 60))
        if sp:
            k = clamp((t - a.get("spoof_t", 0.8)) / 1.6)
            for j in range(3): dline(d, (tx, ty), (sx + 6, sy - 24), (250, 160, 60), 1.0, phase=ph + j)
            gx = sx - 80 * ease(k)
            if k > 0.1:
                d.rectangle([gx - 8, sy - 40, gx + 8, sy - 24], outline=(250, 160, 60))
                note(d, gx - 14, sy - 58, a.get("ghost_text", "화면 속 내 위치"), (250, 180, 90))
            if a.get("spoof_text"): note(d, 140, SY + 12, a["spoof_text"], (250, 180, 90))
    if a.get("rx_text"): note(d, sx + 30, sy - 22, a["rx_text"], CREAM)
    if not a.get("foot"): a = dict(a, foot="개략도 · 실제 배치와 다름")
    frame(d, a)
    return im

def coast(pr):
    return [pr(200, 96), pr(270, 96), pr(270, 300), pr(236, 300), pr(214, 262), pr(226, 220), pr(196, 180), pr(204, 130)]

def navscreen(t, a):
    """배 항법 화면(개략): 바다·해안선, 내 배 삼각형이 항적을 남기며 감.
    mode=ok|jump(jump_t에 내 위치가 육지 위로 튐 + '?')|lost(lost_t부터 위치 표시가 사라지고 '위치 신호 없음' 깜빡).
    args: status_text, lost_text, top, foot"""
    im = Image.new("RGB", (W, H), (10, 12, 16)); d = ImageDraw.Draw(im)
    d.rectangle([10, 104, W - 10, 322], fill=(26, 28, 32), outline=(90, 94, 100), width=2)
    X0, Y0, X1, Y1 = 16, 110, W - 16, 300
    d.rectangle([X0, Y0, X1, Y1], fill=(18, 58, 96))
    for x in range(X0, X1, 24): d.line([x, Y0, x, Y1], fill=(28, 70, 110))
    for y in range(Y0, Y1, 24): d.line([X0, y, X1, y], fill=(28, 70, 110))
    land = [(196, Y0), (X1, Y0), (X1, Y1), (236, Y1), (214, 262), (226, 220), (196, 180), (204, 140)]
    d.polygon(land, fill=(190, 170, 110), outline=(120, 100, 60))
    d.polygon([(X0, 250), (60, 240), (80, 270), (X0, Y1)], fill=(190, 170, 110), outline=(120, 100, 60))
    mode = a.get("mode", "ok")
    def pos(tt): return (60 + tt * 18, 220 - tt * 10)
    x, y = pos(min(t, 5))
    for k in range(0, 12):  # 항적
        q = t - k * 0.35
        if q < 0: break
        px, py = pos(min(q, 5)); d.rectangle([px - 1, py - 1, px + 1, py + 1], fill=(200, 220, 240))
    jt = a.get("jump_t", 99); lt = a.get("lost_t", 99)
    st = a.get("status_text", "GPS 수신 양호"); sc = HUD
    if mode == "jump" and t >= jt:
        k = eout((t - jt) / 0.3); x, y = x + (226 - x) * k, y + (166 - y) * k
        st, sc = a.get("bad_text", "위치 이상?"), (250, 160, 60)
    show = True
    if mode == "lost" and t >= lt:
        show = False; st, sc = a.get("lost_text", "위치 신호 없음"), REDL
    if show:
        d.polygon([(x + 7, y), (x - 5, y - 5), (x - 5, y + 5)], fill=CREAM, outline=INK)
    elif int(t * 3) % 2:
        d.polygon([(x + 7, y), (x - 5, y - 5), (x - 5, y + 5)], outline=(120, 120, 120))
    if mode == "jump" and t >= jt + 0.3 and int(t * 4) % 2: d.text((x + 8, y - 16), "?", font=FB11, fill=(250, 160, 60))
    blink = sc != HUD and int(t * 3) % 2 == 0
    if not blink: ui.chip(d, (20, 302), st, sc)
    note(d, 180, 304, a.get("brand", "항법 화면"), (150, 150, 150))
    if not a.get("foot"): a = dict(a, foot="개략도 · 실제 장비 화면 아님")
    frame(d, a)
    return im

def gpsfix(t, a):
    """위성 거리 원으로 위치 잡기(개념도): 위성이 차례로 나타나며 거리 원을 그리고 원들이 한 점에서 만남.
    args: start, gap, n(4), count_text('위성 {n}개'), fix_text, top, foot"""
    im = ui.grad((8, 12, 26), (20, 28, 52)); d = ImageDraw.Draw(im)
    P = (140, 236)
    S = [(56, 176), (218, 166), (66, 300), (232, 290)]
    st, gap, n = a.get("start", 0.4), a.get("gap", 0.8), a.get("n", 4)
    shown = 0
    for i in range(n):
        ti = st + i * gap
        if t < ti: break
        shown += 1; sx, sy = S[i]; R = math.hypot(P[0] - sx, P[1] - sy)
        k = eout((t - ti) / 0.6); r = R * k
        c = [HUD, CYAN, GOLD, (210, 160, 230)][i]
        d.ellipse([sx - r, sy - r, sx + r, sy + r], outline=c)
        sat(d, sx, sy)
    if shown:
        ui.chip(d, (10, 110), a.get("count_text", "위성 {n}개").format(n=shown), HUD)
    if shown >= n and t >= st + (n - 1) * gap + 0.7:
        bl = int(t * 4) % 2
        d.ellipse([P[0] - 5, P[1] - 5, P[0] + 5, P[1] + 5], fill=CREAM if bl else GOLD, outline=INK)
        if a.get("fix_text"): note(d, P[0] + 10, P[1] - 6, a["fix_text"], GOLD)
    if not a.get("foot"): a = dict(a, foot="개념도 · 실제 계산 방식은 더 복잡함")
    frame(d, a)
    return im

def pntback(t, a):
    """위성 없이 위치 잡기(개략). mode=ins(상자 속 팽이(자이로)·가속도 화살표, 밖에서 오는 잡음이 튕겨남)|eloran(땅 위 송신탑에서 바다로 퍼지는 전파 → 배).
    args: box_text, noise_text, tower_text, ship_text, top, foot"""
    mode = a.get("mode", "ins")
    if mode == "ins":
        im = ui.grad((12, 14, 26), (26, 30, 46)); d = ImageDraw.Draw(im)
        cx, cy = 135, 222
        d.rectangle([cx - 60, cy - 50, cx + 60, cy + 50], fill=(40, 46, 56), outline=CREAM, width=2)
        an = t * 6  # 자이로
        d.ellipse([cx - 30, cy - 30, cx + 10, cy + 10], outline=CYAN, width=2)
        d.line([cx - 10 + 18 * math.cos(an), cy - 10 + 18 * math.sin(an) * 0.4, cx - 10 - 18 * math.cos(an), cy - 10 - 18 * math.sin(an) * 0.4], fill=CYAN, width=2)
        note(d, cx - 52, cy + 16, a.get("gyro_text", "자이로"), CYAN)
        L = 14 + 6 * math.sin(t * 3)
        arrow(d, cx + 26, cy - 10, cx + 26 + L, cy - 10, GOLD); arrow(d, cx + 26, cy - 10, cx + 26, cy - 10 - L, GOLD)
        note(d, cx + 14, cy + 16, a.get("acc_text", "가속도계"), GOLD)
        if a.get("box_text"): chip_c(d, 140, a["box_text"], CREAM)
        for k in range(6):  # 바깥 잡음이 상자에 튕겨남
            q = (t * 0.9 + k / 6) % 1.0; side = -1 if k % 2 else 1
            x = cx + side * (130 - 66 * q); y = cy - 40 + k * 16
            if q < 0.95: d.rectangle([x, y, x + 2, y + 2], fill=REDL)
        if a.get("noise_text") and t >= 0.8: note(d, 8, 300, a["noise_text"], (255, 140, 120))
    else:
        im = ui.grad((10, 16, 34), (40, 70, 100)); d = ImageDraw.Draw(im)
        SY = 282
        d.rectangle([0, SY, W, H], fill=(20, 50, 80))
        d.polygon([(0, SY - 20), (70, SY - 26), (96, SY), (0, SY)], fill=(60, 70, 50))
        d.rectangle([0, SY - 20, 96, SY], fill=(60, 70, 50))
        tx, ty = 40, 140  # 송신탑
        d.line([tx - 14, SY - 22, tx, ty], fill=(200, 60, 50), width=2); d.line([tx + 14, SY - 22, tx, ty], fill=(200, 60, 50), width=2)
        for yy in range(ty + 20, SY - 22, 22): d.line([tx - 14 * (yy - ty) / (SY - 22 - ty), yy, tx + 14 * (yy - ty) / (SY - 22 - ty), yy], fill=(200, 200, 200))
        d.ellipse([tx - 3, ty - 3, tx + 3, ty + 3], fill=GOLD)
        for k in range(4):
            r = (t * 50 + k * 42) % 168 + 6
            d.arc([tx - r, ty - r * 0.45, tx + r, ty + r * 0.45], -40, 40, fill=mix(GOLD, (40, 60, 80), r / 220), width=2)
        sea_ship(d, 200, SY - 2)
        if a.get("tower_text"): note(d, 8, 112, a["tower_text"], GOLD)
        if a.get("ship_text"): note(d, 160, SY + 10, a["ship_text"], CREAM)
    if not a.get("foot"): a = dict(a, foot="개략도")
    frame(d, a)
    return im

def _k(f, doc): return (f, [], set(), doc)

KIT = {
    "nightcamp": _k(nightcamp, "밤 훈련장(천막·나무·별) + 손전등 든 사람. args: light=red|white|off, on_t, off_t, vis[[t,0~1]](주변 보이는 정도=밤눈), top, foot"),
    "retina":    _k(retina, "망막 확대(개략): 막대세포(보라)·원뿔세포(주황). mode=parts|cone(밝은 빛)|rod(희미한 빛)|bleach(흰 빛→막대 색소 바램, t0)|red(빨간 빛: 원뿔만 반응, t0). args: rod_text, cone_text, rod_t, cone_t, light_text, pig_text, top, foot"),
    "spectrum":  _k(spectrum, "파장 띠 400~700nm + 막대세포 감도 곡선(498nm 정점, 640nm 이후 0). args: draw[t0,t1], curve_text, peak_text, red_t, red_text, top, foot"),
    "adapt":     _k(adapt, "밤눈 적응 그래프(0~30분). mode=plain|flash(flash_t 흰 빛→바닥)|red(red_t 빨간 빛 켜도 그대로). args: draw[t0,t1], x_text, y_text, end_text, flash_text, red_text, top, foot"),
    "redroom":   _k(redroom, "붉은 조명(개략): mode=sub(잠수함 지휘실)|pilot(조종사+빨간 렌즈 고글, 밤 활주로). args: chip, chip_t, top, foot"),
    "gpssky":    _k(gpssky, "하늘 옆모습: GPS 위성 4개→바다 위 배. mode=normal|alt(alt_text)|weak(weak_text)|jam(jam_t, jam_text: 붉은 잡음 링)|spoof(spoof_t, spoof_text, ghost_text: 가짜 신호+유령 위치), rx_text, top, foot"),
    "navscreen": _k(navscreen, "배 항법 화면(개략). mode=ok|jump(jump_t 위치가 육지로 튐, bad_text)|lost(lost_t 위치 사라짐, lost_text). args: status_text, brand, top, foot"),
    "gpsfix":    _k(gpsfix, "위성 거리 원이 한 점에서 만남(개념도). args: start, gap, n, count_text('위성 {n}개'), fix_text, top, foot"),
    "pntback":   _k(pntback, "위성 없이 위치 잡기(개략). mode=ins(자이로·가속도계 상자, 잡음 튕김: box_text, noise_text, gyro_text, acc_text)|eloran(땅 위 송신탑→배: tower_text, ship_text), top, foot"),
}
