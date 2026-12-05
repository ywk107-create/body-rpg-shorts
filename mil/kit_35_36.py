"""35편(야간투시경)·36편(방탄헬멧) 그림. 교과서 수준 개념도(실제 비율·성능 아님, 특정 장비 아님).
라벨·문구는 args로 받음. f(t, a) → 270x480 RGB"""
import math, random
import numpy as np
from PIL import Image, ImageDraw
import ui
from ui import W, H, INK, CREAM, GOLD, RED, CYAN, HUD, F11, FB11
from kit import clamp, ease, eout
from kit_33_34 import chip_c, foot, top, GRAY

PHOS = (120, 255, 120); ELEC = (110, 200, 230); LIGHT = (250, 230, 150)

# ---------------- 야간 풍경(눈·증폭·열영상) ----------------
def _scene(t):
    """밝기판(L)과 온도판(L). 사람·사슴·차 = 따뜻함"""
    L = Image.new("L", (W, H), 0); T = Image.new("L", (W, H), 0)
    l, h = ImageDraw.Draw(L), ImageDraw.Draw(T)
    for y in range(0, 232): l.line([0, y, W, y], fill=int(70 + 40 * y / 232)); h.line([0, y, W, y], fill=18)
    rnd = random.Random(3)
    for _ in range(46): l.point((rnd.randrange(W), rnd.randrange(100, 200)), fill=210)
    l.ellipse([196, 130, 222, 156], fill=240)
    ridge = [(0, 232), (30, 206), (70, 222), (120, 192), (170, 220), (220, 200), (270, 216), (270, 250), (0, 250)]
    l.polygon(ridge, fill=58); h.polygon(ridge, fill=34)
    l.rectangle([0, 240, W, H], fill=84); h.rectangle([0, 240, W, H], fill=46)
    for _ in range(260):
        x, y = rnd.randrange(W), rnd.randrange(242, 340); l.line([x, y, x + 2, y - 2], fill=110); h.point((x, y), fill=54)
    for x, s in ((26, 1.0), (52, 0.75), (246, 1.1)):
        for dr, v in ((l, 44), (h, 40)):
            dr.rectangle([x - 2, 270 - 20 * s, x + 2, 270], fill=v)
            for k in range(3):
                y = 270 - 20 * s - k * 17 * s; w = (22 - k * 5) * s
                dr.polygon([(x - w, y), (x + w, y), (x, y - 26 * s)], fill=v)
    # 사람(천천히 걸음)
    px = 74 + t * 4; sw = math.sin(t * 5) * 5
    for dr, v, v2 in ((l, 150, 40), (h, 235, 205)):
        dr.ellipse([px - 6, 232, px + 6, 245], fill=v)
        dr.polygon([(px - 9, 246), (px + 9, 246), (px + 7, 276), (px - 7, 276)], fill=v if dr is h else v2 + 80)
        dr.line([px - 3, 276, px - 4 - sw, 300], fill=v2, width=5); dr.line([px + 3, 276, px + 4 + sw, 300], fill=v2, width=5)
    # 사슴
    for dr, v in ((l, 140), (h, 222)):
        dr.ellipse([174, 262, 214, 282], fill=v); dr.polygon([(208, 268), (220, 246), (228, 250), (216, 276)], fill=v)
        dr.ellipse([216, 240, 232, 252], fill=v)
        for x in (179, 187, 203, 210): dr.line([x, 278, x, 300], fill=v - 20, width=3)
        dr.line([221, 241, 217, 230], fill=v - 40); dr.line([227, 241, 232, 231], fill=v - 40)
    # 세워 둔 차(엔진 쪽이 뜨거움)
    for dr, body, hood, wheel in ((l, 142, 142, 30), (h, 80, 250, 130)):
        dr.rectangle([112, 306, 176, 326], fill=body); dr.polygon([(122, 306), (130, 294), (156, 294), (160, 306)], fill=body)
        dr.rectangle([160, 308, 176, 322], fill=hood)
        for x in (124, 164): dr.ellipse([x - 7, 320, x + 7, 334], fill=wheel)
    return np.asarray(L, float), np.asarray(T, float)

def _green(L, t, gain=1.5, noise=22):
    rs = np.random.RandomState(int(t * 15) + 5)
    v = np.clip(L * gain + rs.randn(H, W) * noise, 0, 255) / 255
    rgb = np.stack([v * 110, v * 255, v * 110], -1)
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))

_HOT = np.array([[8, 8, 34], [48, 20, 90], [150, 30, 110], [230, 80, 40], [250, 190, 40], [255, 250, 220]], float)
def _heat(T):
    x = np.clip(T / 255, 0, 1) * 5; i = np.minimum(x.astype(int), 4); f = (x - i)[..., None]
    return Image.fromarray((_HOT[i] * (1 - f) + _HOT[i + 1] * f).astype(np.uint8))

def _dim(L, k):
    return Image.fromarray(np.clip(np.stack([L * k * 0.8, L * k * 0.9, L * k * 1.2], -1), 0, 255).astype(np.uint8))

def _goggle(im, box=(6, 104, 264, 338)):
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse([box[0] - 20, box[1] - 14, box[2] + 20, box[3] + 22], fill=255)
    out = Image.new("RGB", (W, H), (4, 6, 4)); out.paste(im, (0, 0), m); return out

def nv(t, a):
    """야간 풍경. args: mode=dark|green|reveal|nolight|glare|thermal|split, t0, ir_t, ir_text, top, foot, chips[left,right]"""
    L, T = _scene(t); mode = a.get("mode", "green"); t0 = a.get("t0", 0.5)
    if mode == "dark": im = _dim(L, 0.22)
    elif mode == "green": im = _goggle(_green(L, t))
    elif mode == "reveal":
        im = _dim(L, 0.22); p = ease((t - t0) / 0.7)
        if p > 0:
            g = _goggle(_green(L, t)); r = int(230 * p) + 2
            m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse([135 - r, 230 - r, 135 + r, 230 + r], fill=255)
            im.paste(g, (0, 0), m)
    elif mode == "nolight":
        ir = a.get("ir_t", 2.2)
        if t < ir: im = _goggle(_green(L * 0.02, t, 1.0, 14))
        else:
            yy, xx = np.mgrid[0:H, 0:W]
            spot = np.clip(1.35 - np.hypot((xx - 135) / 95, (yy - 270) / 80), 0, 1) * ease((t - ir) / 0.5)
            im = _goggle(_green(L * spot, t, 1.6, 16))
    elif mode == "glare":
        gated = t > a.get("t0", 1.4); on = (int(t * 12) % 2 == 0)
        yy, xx = np.mgrid[0:H, 0:W]; d2 = np.hypot(xx - 190, yy - 210)
        lamp = np.clip(1 - d2 / (62 if gated else 170), 0, 1) ** 1.2 * 330 * ease((t - 0.3) / 0.3)
        im = _goggle(_green(L * (0.8 if gated else 1) + lamp, t, 1.4, 20))
    elif mode == "thermal": im = _heat(T)
    else:  # split
        im = _goggle(_green(L, t)); th = _heat(T)
        x = int(W - (W / 2) * eout((t - 0.2) / 0.7)); im.paste(th.crop((x - 0, 0, W, H)), (x, 0))
        ImageDraw.Draw(im).line([x, 100, x, 340], fill=CREAM, width=2)
    d = ImageDraw.Draw(im)
    if mode == "nolight" and t > a.get("ir_t", 2.2) and a.get("ir_text"): chip_c(d, 135, 318, a["ir_text"], RED)
    if mode == "glare" and t > a.get("t0", 1.4) and a.get("gate_text"):
        chip_c(d, 135, 318, a["gate_text"], GOLD)
    if a.get("chips"):
        chip_c(d, 66, 318, a["chips"][0], HUD)
        if t > 0.8: chip_c(d, 204, 318, a["chips"][1], GOLD)
    top(d, a.get("top")); foot(d, a.get("foot"))
    return im

# ---------------- 영상증폭관 단면 ----------------
def tube(t, a):
    """영상증폭관 세로 단면(빛 위→아래). args: stage=0 광음극|1 채널판|2 형광면|3 전체, names{cathode,mcp,screen}, top, foot"""
    im = ui.grad((10, 14, 20), (24, 28, 30)); d = ImageDraw.Draw(im); st = a.get("stage", 3)
    d.rectangle([40, 138, 190, 318], fill=(18, 22, 30), outline=(110, 116, 128), width=2)
    nm = a.get("names", {})
    Y = {"cathode": 164, "mcp": 214, "screen": 292}
    on = lambda k: st == 3 or {"cathode": 0, "mcp": 1, "screen": 2}[k] == st
    c = (150, 110, 190) if on("cathode") else (80, 64, 100)
    d.rectangle([44, Y["cathode"], 186, Y["cathode"] + 7], fill=c, outline=INK)
    c = (190, 160, 90) if on("mcp") else (100, 88, 58)
    d.rectangle([44, Y["mcp"], 186, Y["mcp"] + 26], fill=c, outline=INK)
    for x in range(50, 186, 8): d.line([x, Y["mcp"] + 1, x + 5, Y["mcp"] + 25], fill=(40, 30, 16), width=2)
    c = (90, 220, 100) if on("screen") else (44, 100, 56)
    d.rectangle([44, Y["screen"], 186, Y["screen"] + 9], fill=c, outline=INK)
    rnd = random.Random(7)
    for i in range(5):  # 들어오는 빛
        x = 62 + i * 27; p = (t * 0.9 + i * 0.23) % 1
        y = 134 + p * 30; d.line([x, y - 7, x, y], fill=LIGHT, width=2)
    for i in range(5):  # 광음극→채널판 전자
        x = 62 + i * 27; p = (t * 1.1 + i * 0.31) % 1
        y = 173 + p * 38; d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=ELEC)
    for i in range(46):  # 불어난 전자
        x = 56 + rnd.random() * 118; p = (t * 1.3 + rnd.random()) % 1
        y = 242 + p * 48; xx = x + (rnd.random() - 0.5) * 8 * p
        d.rectangle([xx, y, xx + 1, y + 1], fill=ELEC)
    for i in range(14):  # 형광면 아래 초록빛
        x = 54 + i * 9.5; p = (t * 1.0 + i * 0.37) % 1
        y = 303 + p * 24; d.line([x, y, x, y + 5], fill=PHOS, width=2)
    for k, dflt, col, dy in (("cathode", "광음극", (200, 160, 240), 4), ("mcp", "채널판", GOLD, 13), ("screen", "형광면", HUD, 4)):
        if on(k):
            y = Y[k] + dy; d.line([188, y, 196, y], fill=col); ui.chip(d, (197, y - 8), nm.get(k, dflt), col)
    ui.ktext(d, (46, 142), "빛 ↓", LIGHT, F11)
    ui.ktext(d, (46, 188), "전자", ELEC, F11)
    top(d, a.get("top")); foot(d, a.get("foot"))
    return im

# ---------------- 채널 하나 확대 ----------------
def mcp(t, a):
    """마이크로채널판 관 하나 확대: 전자가 벽에 부딪힐 때마다 늘어남. args: t0, step(충돌 간격), top, foot, count_text"""
    im = ui.grad((12, 14, 20), (30, 26, 20)); d = ImageDraw.Draw(im)
    x0, x1, ya, yb = 84, 186, 134, 322
    d.rectangle([44, ya, x0, yb], fill=(120, 100, 62), outline=INK); d.rectangle([x1, ya, 226, yb], fill=(120, 100, 62), outline=INK)
    d.rectangle([x0, ya, x1, yb], fill=(14, 16, 24))
    t0, step = a.get("t0", 0.4), a.get("step", 0.55)
    pts = [(135, ya - 8), (x0, 168), (x1, 204), (x0, 240), (x1, 276), (135, 322)]
    rnd = random.Random(11)
    def path(s, jx, jy):
        i = min(int(s), len(pts) - 2); f = clamp(s - i)
        (ax, ay), (bx, by) = pts[i], pts[i + 1]
        return clamp(ax + (bx - ax) * f + jx * math.sin(f * math.pi), x0 + 2, x1 - 2), ay + (by - ay) * f + jy * math.sin(f * math.pi)
    s = max(0, (t - t0) / step)
    if s > len(pts) - 1: s = (s - (len(pts) - 1)) % (len(pts) - 1)
    seg = int(min(s, len(pts) - 2))
    for k in range(1, seg + 1):
        x, y = pts[k]; r = 5
        d.ellipse([x - r, y - r, x + r, y + r], outline=GOLD)
    n = 2 ** seg
    for i in range(n):
        jx = (rnd.random() - 0.5) * 46 if i else 0; jy = (rnd.random() - 0.5) * 26 if i else 0
        x, y = path(s, jx, jy); d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=ELEC)
    if a.get("count_text"): chip_c(d, 135, 306, a["count_text"], GOLD)
    ui.ktext(d, (52, 140), "관 벽", CREAM, F11)
    top(d, a.get("top")); foot(d, a.get("foot"))
    return im

# ---------------- 탄환 ----------------
def _bullet(d, x, y, flat=0.0, s=1.0, c=(206, 150, 90)):
    """왼쪽→오른쪽. (x,y)=앞끝. flat 0=뾰족 → 1=납작하게 퍼짐"""
    f = clamp(flat); h = (7 + 11 * f) * s; L = (24 - 13 * f) * s; nose = (10 * (1 - f)) * s
    d.polygon([(x - L, y - 7 * s), (x - nose, y - h), (x, y - h * (0.25 + 0.75 * f)), (x, y + h * (0.25 + 0.75 * f)),
               (x - nose, y + h), (x - L, y + 7 * s)], fill=c, outline=INK)

# ---------------- 섬유 직물(정면) ----------------
def weave(t, a):
    """아라미드 직물 정면. args: mode=plain|catch, t0(닿는 때), top, foot, chip, chip_t"""
    im = ui.grad((20, 20, 24), (40, 34, 24)); d = ImageDraw.Draw(im)
    mode = a.get("mode", "plain"); t0 = a.get("t0", 1.0)
    cx, cy = 135, 226; hit = mode == "catch" and t > t0
    p = ease((t - t0) / 1.4) if hit else 0
    xs = list(range(27, 250, 13)); ys = list(range(135, 322, 13))
    def pull(x, y):
        if not hit: return x, y
        r = math.hypot(x - cx, y - cy); k = math.exp(-r / 38) * 11 * eout((t - t0) / 0.25)
        return x - (x - cx) / (r + 1) * k, y - (y - cy) / (r + 1) * k
    def thread(pts, along, main):
        col = (214, 178, 74)
        if hit:
            near = max(0, 1 - abs(main) / 34)
            if near > 0:
                for i in range(len(pts) - 1):
                    reach = abs(along[i]) < p * 130
                    c = tuple(int(col[j] + ((255, 110, 60)[j] - col[j]) * near) for j in range(3)) if reach else col
                    d.line([pts[i], pts[i + 1]], fill=c, width=4)
                return
        d.line(pts, fill=col, width=4)
    fine = list(range(27, 251, 6))
    for y in ys: thread([pull(x, y) for x in fine], [x - cx for x in fine], y - cy)
    fy = list(range(135, 323, 6))
    for x in xs: thread([pull(x, y) for y in fy], [y - cy for y in fy], x - cx)
    for i, x in enumerate(xs):
        for j, y in enumerate(ys):
            if (i + j) % 2:
                px, py = pull(x, y); d.rectangle([px - 2, py - 4, px + 2, py + 4], fill=(240, 208, 104))
    if mode == "catch":
        if not hit:
            r = 26 - 18 * clamp(t / t0)
        else: r = 9 + 3 * eout((t - t0) / 0.3)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(188, 136, 84), outline=INK, width=2)
        if hit:
            for k in range(8):
                an = k * math.pi / 4 + math.pi / 8; r0 = 18 + p * 50; r1 = r0 + 14
                if p < 0.98: d.line([cx + math.cos(an) * r0, cy + math.sin(an) * r0, cx + math.cos(an) * r1, cy + math.sin(an) * r1], fill=CREAM, width=2)
    if a.get("chip") and t > a.get("chip_t", 1.6): chip_c(d, 135, 327, a["chip"], GOLD)
    top(d, a.get("top")); foot(d, a.get("foot"))
    return im

# ---------------- 여러 겹 단면 ----------------
def layers(t, a):
    """겹친 섬유층 단면에 탄이 박힘. args: mode=flatten|spread, t0, dur, top, foot, chip, chip_t"""
    im = ui.grad((16, 20, 28), (34, 32, 30)); d = ImageDraw.Draw(im)
    mode = a.get("mode", "flatten"); t0, dur = a.get("t0", 0.4), a.get("dur", 1.8)
    p = eout((t - t0) / dur); cy = 226; X0, n, gap = 120, 9, 12
    tip = 20 + (X0 - 20) * clamp(t / t0) + p * 52 if t >= 0 else 20
    flat = clamp((tip - X0) / 52)
    for i in range(n):
        x = X0 + i * gap
        push = max(0, tip - x) if tip > x else 0
        wid = 30 + i * 9
        broken = i < 3 and push > 8
        pts = []
        for y in range(136, 321, 4):
            k = math.exp(-((y - cy) / wid) ** 2)
            pts.append((x + push * k * (0.95 if not broken else 0.8), y))
        col = (214, 178, 74)
        if broken:
            for seg in (pts[:len(pts) // 2 - 2], pts[len(pts) // 2 + 2:]): d.line(seg, fill=col, width=5)
        else: d.line(pts, fill=col, width=5)
        if mode == "spread" and push > 1:
            span = min(80, (t - t0) * 60 - i * 5)
            if span > 6:
                for sgn in (-1, 1):
                    y1 = cy + sgn * span
                    d.line([x + push * math.exp(-(span / wid) ** 2) - 2, y1 - 5, x + push * math.exp(-(span / wid) ** 2) - 2, y1 + 5], fill=(255, 96, 56), width=7)
    _bullet(d, tip, cy, flat, 1.1)
    if mode == "spread" and p > 0.3:
        for sgn in (-1, 1):
            y = cy + sgn * 52
            d.line([246, cy + sgn * 20, 246, y + sgn * 24], fill=CREAM, width=2)
            d.polygon([(241, y + sgn * 22), (251, y + sgn * 22), (246, y + sgn * 32)], fill=CREAM)
    if a.get("chip") and t > a.get("chip_t", 1.8): chip_c(d, 135, 322, a["chip"], GOLD)
    top(d, a.get("top")); foot(d, a.get("foot"))
    return im

# ---------------- 헬멧 옆모습 ----------------
def _head(d, x, y, s=1.0):
    P = lambda pts: [(x + px * s, y + py * s) for px, py in pts]
    d.polygon(P([(-46, -4), (46, -4), (52, 16), (46, 22), (50, 34), (40, 40), (38, 56), (16, 62), (14, 86), (-30, 86), (-30, 52), (-48, 30)]), fill=(70, 60, 54), outline=INK)
    d.ellipse([x + 30 * s, y + 8 * s, x + 36 * s, y + 13 * s], fill=INK)

def _helmet(d, x, y, s=1.0, c=(104, 116, 66)):
    P = lambda pts: [(x + px * s, y + py * s) for px, py in pts]
    dome = [(math.cos(math.radians(a)) * 66, -math.sin(math.radians(a)) * 66) for a in range(0, 181, 10)]
    d.polygon(P(dome + [(-68, 24), (-46, 28), (-30, 4), (40, 2), (66, 8)]), fill=c, outline=INK)
    d.arc([x - 56 * s, y - 56 * s, x + 56 * s, y + 56 * s], 205, 285, fill=(150, 164, 100), width=3)
    d.line(P([(-20, 8), (6, 54), (30, 6)]), fill=(46, 50, 34), width=3)

def helmet(t, a):
    """머리 + 방탄헬멧 옆모습. args: mode=still|hit|frag, t0(맞는 때), chip, chip_t, top, foot"""
    im = ui.grad((22, 28, 44), (60, 56, 48)); d = ImageDraw.Draw(im)
    mode = a.get("mode", "hit"); t0 = a.get("t0", 0.8)
    x, y = 112, 224
    sh = 0
    if mode == "hit" and 0 < t - t0 < 0.3: sh = -3 * math.sin((t - t0) * 60)
    d.ellipse([x - 78, 318, x + 70, 330], fill=(36, 34, 30))
    _head(d, x + sh, y, 1.0); _helmet(d, x + sh, y, 1.0)
    hx, hy = x + 58, y - 32
    if mode == "hit":
        if t < t0:
            bx = 300 - (300 - hx) * clamp(t / t0)
            for k in range(1, 5): d.line([bx + 24 + k * 12, hy, bx + 30 + k * 12, hy], fill=(200, 200, 190))
            im2 = Image.new("RGB", (60, 40)); d2 = ImageDraw.Draw(im2); _bullet(d2, 44, 20, 0)
            fl = im2.transpose(Image.FLIP_LEFT_RIGHT); m = fl.convert("L").point(lambda v: 255 if v else 0)
            im.paste(fl, (int(bx) - 16, hy - 20), m)
        else:
            d.ellipse([hx - 5, hy - 14, hx + 7, hy + 14], fill=(188, 136, 84), outline=INK)
            q = t - t0
            if q < 0.5:
                for k in range(10):
                    an = -1.4 + k * 0.31; r0 = 12 + q * 90
                    d.line([hx + math.cos(an) * r0, hy + math.sin(an) * r0, hx + math.cos(an) * (r0 + 10), hy + math.sin(an) * (r0 + 10)], fill=GOLD, width=2)
            for i in range(2):
                r = 18 + ((t - t0) * 40 + i * 20) % 40
                d.arc([hx - r, hy - r, hx + r, hy + r], 130, 250, fill=(255, 160, 90))
    if mode == "frag":
        rnd = random.Random(5)
        for i in range(16):
            ang = -1.15 + rnd.random() * 1.2; dist = 70 + rnd.random() * 20
            sx, sy = x + math.cos(ang) * 190, y - 10 + math.sin(ang) * 150
            ex, ey = x + math.cos(ang) * 68, y + math.sin(ang) * 66
            p = ((t * 0.9 + rnd.random()) % 1.35)
            if p < 1:
                px, py = sx + (ex - sx) * p, sy + (ey - sy) * p
                if 104 < py < 336 and px < W + 6:
                    d.polygon([(px - 3, py), (px + 1, py - 3), (px + 4, py + 1), (px, py + 3)], fill=(180, 184, 190), outline=INK)
                    d.line([px + 5, py - 2, px + 14, py - 6], fill=(150, 140, 120))
            elif p < 1.15: d.ellipse([ex - 4, ey - 4, ex + 4, ey + 4], outline=GOLD)
    if a.get("chip") and t > a.get("chip_t", 1.4): chip_c(d, 135, 318, a["chip"], GOLD)
    top(d, a.get("top")); foot(d, a.get("foot"))
    return im

# ---------------- 후면 변형 ----------------
def dent(t, a):
    """헬멧 껍데기 단면: 뚫리지 않아도 안쪽으로 들어옴. args: pad(완충재), t0, depth_text, pad_text, top, foot"""
    im = ui.grad((16, 20, 28), (40, 30, 28)); d = ImageDraw.Draw(im)
    t0 = a.get("t0", 0.8); pad = a.get("pad", False); cy = 226
    p = eout((t - t0) / 0.45); depth = p * (30 if pad else 42) * (1 - 0.12 * ease((t - t0 - 0.6) / 0.8))
    ys = range(138, 321, 3); k = lambda y: math.exp(-((y - cy) / 30) ** 2)
    # 머리
    d.rectangle([188, 138, 232, 320], fill=(196, 150, 122), outline=INK)
    d.line([194, 138, 194, 320], fill=(230, 214, 190), width=7)
    if pad:
        for y0 in (146, 196, 242, 286):
            q = depth * k(y0 + 14) * 0.75
            d.rectangle([150 + q, y0, 187, y0 + 30], fill=(80, 130, 160), outline=INK)
    outer = [(108 + depth * k(y), y) for y in ys]; inner = [(138 + depth * k(y), y) for y in ys]
    d.polygon(outer + inner[::-1], fill=(104, 116, 66), outline=INK)
    for off in (6, 12, 18, 24): d.line([(x + off, y) for x, y in outer], fill=(160, 150, 80))
    tip = 20 + 88 * clamp(t / t0) if t < t0 else 108 + depth
    _bullet(d, tip, cy, ease((t - t0) / 0.25), 1.05)
    if depth > 8:
        x = 138 + depth
        d.line([138, 188, x, 188], fill=RED, width=2); d.line([138, 181, 138, 195], fill=RED); d.line([x, 181, x, 195], fill=RED)
        if a.get("depth_text"): chip_c(d, 92, 144, a["depth_text"], RED)
    if pad and a.get("pad_text") and t > t0 + 0.5: chip_c(d, 160, 322, a["pad_text"], CYAN)
    ui.ktext(d, (58, 300), "껍데기", CREAM, F11); ui.ktext(d, (204, 300), "머리", INK, FB11, shadow=(230, 200, 180))
    top(d, a.get("top")); foot(d, a.get("foot"))
    return im

# ---------------- 방탄판(세라믹+섬유) ----------------
def plate(t, a):
    """방탄판 단면: 단단한 세라믹이 탄을 깨뜨리고 뒤 섬유가 받침. args: t0, hl=ceramic|fiber|both, names[세라믹,섬유], top, foot, chip, chip_t"""
    im = ui.grad((18, 20, 26), (36, 32, 28)); d = ImageDraw.Draw(im)
    t0 = a.get("t0", 0.9); cy = 226; q = t - t0; p = eout(q / 0.5)
    d.rectangle([108, 142, 142, 312], fill=(186, 190, 196), outline=INK)
    ys = range(142, 313, 3); bul = lambda y: math.exp(-((y - cy) / 34) ** 2) * p * 20
    for i in range(5): d.line([(147 + i * 8 + bul(y) * (1 - i * 0.08), y) for y in ys], fill=(214, 178, 74), width=5)
    if q <= 0:
        tip = 22 + 86 * clamp(t / t0); _bullet(d, tip, cy, 0, 1.1, (150, 156, 164))
    else:
        d.polygon([(108, cy - 22), (108 + 22 * p, cy), (108, cy + 22)], fill=(40, 40, 46))
        rnd = random.Random(2)
        for i in range(11):
            an = -1.45 + i * 0.29 + rnd.random() * 0.12; L = (30 + rnd.random() * 48) * p
            x, y = 110, cy; pts = [(x, y)]
            for s in range(1, 4):
                pts.append((clamp(110 + math.cos(an) * L * s / 3 * 0.55, 109, 141), cy + math.sin(an) * L * s / 3 + rnd.randrange(-3, 4)))
            d.line(pts, fill=INK)
        for i in range(14):
            an = math.pi + (rnd.random() - 0.5) * 2.4; r = 8 + eout(q / 0.9) * (20 + rnd.random() * 60)
            x, y = 108 + math.cos(an) * r, cy + math.sin(an) * r
            c = (188, 136, 84) if i % 2 else (210, 214, 220)
            d.polygon([(x - 3, y), (x, y - 3), (x + 3, y + 1), (x, y + 3)], fill=c, outline=INK)
    nm = a.get("names", ["세라믹", "섬유 받침"]); hl = a.get("hl", "both")
    if hl in ("ceramic", "both"): chip_c(d, 100, 136, nm[0], CREAM)
    if hl in ("fiber", "both"): chip_c(d, 200, 136, nm[1], GOLD)
    if a.get("chip") and t > a.get("chip_t", 1.6): chip_c(d, 135, 320, a["chip"], GOLD)
    top(d, a.get("top")); foot(d, a.get("foot"))
    return im

KIT = {
    "nv": (nv, [], set(), "야간 풍경(사람·사슴·차). args: mode=dark|green|reveal|nolight(ir_t,ir_text)|glare(t0,gate_text)|thermal|split, chips[좌,우], top, foot"),
    "tube": (tube, [], set(), "영상증폭관 단면: 빛→광음극→채널판→형광면. args: stage=0|1|2|3(전체), names{cathode,mcp,screen}, top, foot"),
    "mcp": (mcp, [], set(), "채널 하나 확대: 벽 충돌마다 전자 2배(개념). args: t0, step, count_text, top, foot"),
    "weave": (weave, [], set(), "섬유 직물 정면. args: mode=plain|catch(t0), chip, chip_t, top, foot"),
    "layers": (layers, [], set(), "겹친 섬유층 단면에 탄. args: mode=flatten|spread, t0, dur, chip, chip_t, top, foot"),
    "helmet": (helmet, [], set(), "머리+방탄헬멧 옆모습. args: mode=still|hit|frag, t0, chip, chip_t, top, foot"),
    "dent": (dent, [], set(), "껍데기 후면 변형 단면. args: pad, t0, depth_text, pad_text, top, foot"),
    "plate": (plate, [], set(), "방탄판 단면(세라믹+섬유). args: t0, hl=ceramic|fiber|both, names[2], chip, chip_t, top, foot"),
}
