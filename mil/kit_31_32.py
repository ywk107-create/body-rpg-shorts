"""31편 CS가스(gasroom·csdust·trpa1·canister)·32편 깔깔이(kalkal·fabric·quilt·fillvs·bigtext) 원리 그림. f(t, a) → 270x480 RGB
화면: 본문 95~345 (위는 태그·챕터 제목, 아래는 자막)"""
import math
import numpy as np
from PIL import Image, ImageDraw
import ui
from ui import W, H, INK, CREAM, GOLD, RED, CYAN, HUD, F11, FB11, FB22
from kit import clamp, ease, eout, col, center_text
from kit_23_24 import noise, big, note, PAL, pattern

SKIN, SKIN_D = (214, 168, 128), (176, 128, 96)
OLIVE, OLIVE_D = (84, 96, 56), (58, 66, 38)
SMOKE = np.array((226, 230, 222), np.float32)
TEAR = (120, 200, 240)
_cache = {}

def cloud(w, h, seed):
    k = ("cloud", w, h, seed)
    if k not in _cache: _cache[k] = noise(w, h, 100, seed) + 0.2 * noise(w, h, 30, seed + 1)
    return _cache[k]

def haze(im, t, dens, seed=3, drift=8):
    """흰 연기 덮기. dens 0~1"""
    if dens <= 0: return im
    n = cloud(W + 200, H + 60, seed); ox = int(t * drift) % 200; oy = int(t * 3) % 60
    v = n[oy:oy + H, ox:ox + W]
    a = (0.42 + 0.22 * np.clip((v - 0.6) * 2.0, -1, 1)) * dens
    a = np.clip(np.round(a * 8) / 8, 0, 0.75)  # 픽셀아트 계단
    arr = np.asarray(im).astype(np.float32)
    arr = arr * (1 - a[..., None]) + SMOKE * a[..., None]
    return Image.fromarray(arr.astype(np.uint8))

def chip_c(d, y, s, c=CYAN):
    w = FB11.getlength(s) + 12; ui.chip(d, ((W - w) / 2, y), s, c)

# ---------------- 31편: 가스실 사람 ----------------
def person(d, t, mask=False, tears=0.0, leak=False, cough=False, cx=135, cy=228):
    # 어깨·몸
    d.polygon([(cx - 100, 345), (cx - 84, 292), (cx - 40, 276), (cx + 40, 276), (cx + 84, 292), (cx + 100, 345)], fill=INK)
    d.polygon([(cx - 96, 345), (cx - 81, 295), (cx - 38, 280), (cx + 38, 280), (cx + 81, 295), (cx + 96, 345)], fill=OLIVE)
    d.line([cx, 282, cx, 345], fill=OLIVE_D, width=2)
    d.rectangle([cx - 18, 262, cx + 18, 284], fill=SKIN_D)  # 목
    d.ellipse([cx - 46, cy - 52, cx + 46, cy + 52], fill=INK); d.ellipse([cx - 44, cy - 50, cx + 44, cy + 50], fill=SKIN)
    d.ellipse([cx - 50, cy - 62, cx + 50, cy - 4], fill=INK); d.chord([cx - 48, cy - 60, cx + 48, cy - 6], 180, 360, fill=OLIVE)  # 철모
    d.rectangle([cx - 50, cy - 34, cx + 50, cy - 29], fill=OLIVE_D)
    if mask:
        d.ellipse([cx - 42, cy - 30, cx + 42, cy + 56], fill=INK); d.ellipse([cx - 40, cy - 28, cx + 40, cy + 54], fill=(52, 56, 50))
        for ex in (-18, 18):  # 렌즈
            d.ellipse([cx + ex - 14, cy - 12, cx + ex + 14, cy + 14], fill=INK)
            d.ellipse([cx + ex - 12, cy - 10, cx + ex + 12, cy + 12], fill=(96, 136, 146))
            d.line([cx + ex - 6, cy - 6, cx + ex - 1, cy - 9], fill=(200, 230, 236), width=2)
        d.ellipse([cx - 10, cy + 24, cx + 10, cy + 44], fill=INK); d.ellipse([cx - 8, cy + 26, cx + 8, cy + 42], fill=(80, 84, 78))
        for k in range(3): d.line([cx - 5, cy + 30 + k * 4, cx + 5, cy + 30 + k * 4], fill=INK)
        # 정화통 (왼뺨)
        d.polygon([(cx - 30, cy + 26), (cx - 62, cy + 44), (cx - 52, cy + 66), (cx - 22, cy + 46)], fill=INK)
        d.polygon([(cx - 30, cy + 29), (cx - 59, cy + 45), (cx - 51, cy + 62), (cx - 24, cy + 46)], fill=(70, 80, 56))
        d.line([cx - 50, cy + 44, cx - 42, cy + 60], fill=OLIVE_D, width=2)
        if leak and int(t * 4) % 2:
            d.rectangle([cx + 33, cy + 2, cx + 41, cy + 14], outline=RED, width=2)
    else:
        sq = 1 if tears > 0 else 0
        for ex in (-18, 18):
            if sq:  # 질끈 감은 눈 + 붉은 기
                d.ellipse([cx + ex - 12, cy - 6, cx + ex + 12, cy + 8], fill=(214, 120, 104))
                d.line([cx + ex - 9, cy + 1, cx + ex + 9, cy + 1], fill=INK, width=2)
                d.line([cx + ex - 9, cy - 4, cx + ex - 2, cy + 1], fill=INK)
                d.line([cx + ex + 9, cy - 4, cx + ex + 2, cy + 1], fill=INK)
            else:
                d.rectangle([cx + ex - 5, cy - 3, cx + ex + 5, cy + 5], fill=INK); d.rectangle([cx + ex - 3, cy - 2, cx + ex - 1, cy], fill=CREAM)
        d.polygon([(cx, cy + 4), (cx - 7, cy + 22), (cx + 7, cy + 22)], fill=SKIN_D)
        if cough: d.ellipse([cx - 10, cy + 30, cx + 10, cy + 42], fill=INK)
        else: d.line([cx - 10, cy + 36, cx + 10, cy + 36], fill=INK, width=2)
        if tears > 0:
            for i, ex in enumerate((-22, 22, -14, 14)):  # 눈물 방울 흘러내림
                p = ((t * 0.9 + i * 0.37) % 1.0)
                y = cy + 8 + p * 46 * tears; x = cx + ex + (-4 if ex < 0 else 4) * p
                d.rectangle([x - 2, y - 3, x + 2, y + 3], fill=TEAR); d.rectangle([x - 1, y - 2, x, y - 1], fill=(220, 244, 255))
            for i in range(2):  # 콧물
                p = ((t * 0.6 + i * 0.5) % 1.0)
                d.rectangle([cx - 5 + i * 8, cy + 22, cx - 3 + i * 8, cy + 22 + p * 12 * tears], fill=(170, 220, 236))
        if cough and int(t * 3) % 2:
            for k in range(3): d.line([cx + 22 + k * 6, cy + 34 - k * 4, cx + 30 + k * 8, cy + 28 - k * 6], fill=CREAM, width=2)

def gasroom(t, a):
    """가스실(연기) 속 사람. args: mode=nomask|mask|leak|out, dens(연기 0~1), smoke_t, tears_t, cough, chip, chip_t, chip_color"""
    mode = a.get("mode", "nomask")
    if mode == "out":
        im = ui.grad((96, 140, 176), (180, 200, 190)); d = ImageDraw.Draw(im)
        for i in range(5):  # 바람 줄
            x = (t * 90 + i * 70) % (W + 80) - 60; y = 110 + i * 34
            d.line([x, y, x + 40, y], fill=(236, 244, 246), width=2); d.line([x + 46, y, x + 52, y], fill=(236, 244, 246), width=2)
    else:
        im = ui.grad((40, 46, 40), (70, 76, 64)); d = ImageDraw.Draw(im)
        for x in range(0, W, 30): d.line([x, 90, x, 345], fill=(52, 58, 50))  # 벽 줄눈
        d.rectangle([0, 330, W, 345], fill=(34, 38, 32))
    tt = t - a.get("tears_t", 0.8)
    tears = 0 if mode != "nomask" or tt < 0 else clamp(tt / 0.8)
    if mode == "out": tears = a.get("tears", 0.3)
    person(d, t, mask=mode in ("mask", "leak"), tears=tears, leak=mode == "leak", cough=a.get("cough", False) and tt > 0)
    if mode != "out":
        dens = a.get("dens", 0.7) * clamp((t - a.get("smoke_t", 0)) / 0.8 + (0.3 if a.get("smoke_t", 0) <= 0 else 0))
        im = haze(im, t, dens); d = ImageDraw.Draw(im)
    if mode == "leak" and t > 0.6:  # 틈으로 스며드는 연기
        for k in range(4):
            p = (t * 1.2 + k * 0.25) % 1
            x = 210 - p * 32; y = 236 - 6 * math.sin(p * 6 + k)
            d.rectangle([x - 2, y - 2, x + 2, y + 2], fill=(236, 238, 230))
    if a.get("chip") and t > a.get("chip_t", 0.6):
        chip_c(d, 100, a["chip"], col(a.get("chip_color", "cyan")))
    return im

# ---------------- 31편: CS 입자 확대 ----------------
def csdust(t, a):
    """돋보기 속 CS 고체 입자. args: tag(위 칩), lens_text, t0(돋보기 열림), n, wet(점막에 닿아 녹아듦 연출)"""
    im = ui.grad((40, 46, 40), (70, 76, 64)); im = haze(im, t, 0.75); d = ImageDraw.Draw(im)
    cx, cy, R = 135, 222, int(96 * eout((t - a.get("t0", 0.2)) / 0.5))
    if R > 4:
        lens = Image.new("RGB", (2 * R, 2 * R), (22, 26, 24)); ld = ImageDraw.Draw(lens)
        rs = np.random.RandomState(7)
        for i in range(a.get("n", 46)):
            bx, by = rs.rand() * 2 * R, rs.rand() * 2 * R; s = 2 + int(rs.rand() * 4)
            x = bx + 6 * math.sin(t * 1.3 + i); y = (by + t * 9 * (0.5 + rs.rand())) % (2 * R)
            if a.get("wet") and y > 1.4 * R:  # 아래 물막에 닿으면 녹아 사라짐
                continue
            ld.rectangle([x, y, x + s, y + s], fill=(238, 236, 214)); ld.rectangle([x + s - 1, y + s - 1, x + s, y + s], fill=(170, 168, 140))
        if a.get("wet"):
            ld.rectangle([0, int(1.4 * R), 2 * R, 2 * R], fill=(70, 130, 170))
            for k in range(8): ld.line([k * R / 4, 1.4 * R + 3 * math.sin(t * 3 + k), k * R / 4 + 14, 1.4 * R], fill=(150, 210, 240))
        m = Image.new("L", (2 * R, 2 * R), 0); ImageDraw.Draw(m).ellipse([0, 0, 2 * R - 1, 2 * R - 1], fill=255)
        im.paste(lens, (cx - R, cy - R), m); d = ImageDraw.Draw(im)
        d.ellipse([cx - R - 3, cy - R - 3, cx + R + 3, cy + R + 3], outline=INK, width=3)
        d.ellipse([cx - R - 1, cy - R - 1, cx + R + 1, cy + R + 1], outline=(196, 200, 186), width=2)
        if R > 80: d.line([cx + 66, cy + 66, cx + 104, cy + 104], fill=INK, width=9); d.line([cx + 66, cy + 66, cx + 102, cy + 102], fill=(120, 96, 64), width=5)
        if a.get("lens_text") and t > 0.9: note(d, cx - R + 14, cy + R - 30, a["lens_text"], GOLD)
    if a.get("tag") and t > 0.5: chip_c(d, 100, a["tag"], GOLD)
    return im

# ---------------- 31편: TRPA1 센서 ----------------
NERVE = [(135, 214), (135, 262), (150, 288), (196, 306), (250, 318), (272, 322)]

def along(pts, p):
    segs = [math.dist(a, b) for a, b in zip(pts, pts[1:])]; L = sum(segs) * clamp(p)
    for (a_, b_), s in zip(zip(pts, pts[1:]), segs):
        if L <= s: k = L / s; return (a_[0] + (b_[0] - a_[0]) * k, a_[1] + (b_[1] - a_[1]) * k)
        L -= s
    return pts[-1]

def icon(d, kind, x, y):
    if kind == "wasabi":
        d.ellipse([x - 18, y - 10, x + 18, y + 12], fill=INK); d.ellipse([x - 16, y - 8, x + 16, y + 10], fill=(120, 176, 70))
        d.ellipse([x - 8, y - 18, x + 10, y], fill=INK); d.ellipse([x - 6, y - 16, x + 8, y - 2], fill=(150, 200, 90))
    elif kind == "mustard":
        d.rectangle([x - 9, y - 18, x + 9, y + 14], fill=INK); d.rectangle([x - 7, y - 16, x + 7, y + 12], fill=(236, 196, 52))
        d.rectangle([x - 4, y - 24, x + 4, y - 16], fill=INK); d.rectangle([x - 3, y - 23, x + 3, y - 17], fill=RED)
    else:  # cs 입자 무더기
        for i, (dx, dy) in enumerate(((-8, 0), (2, -6), (8, 4), (-2, 8), (12, -4))):
            d.rectangle([x + dx - 3, y + dy - 3, x + dx + 3, y + dy + 3], fill=INK); d.rectangle([x + dx - 2, y + dy - 2, x + dx + 2, y + dy + 2], fill=(238, 236, 214))

def trpa1(t, a):
    """눈·코 점막 신경 끝의 TRPA1 센서(이온 통로) 확대 단면.
    args: mode=closed|open|signal, agent=cs|wasabi, open_t, sig_t, chan_text, nerve_text, top_text, icons[[kind,label]], pain_text"""
    mode = a.get("mode", "closed"); agent = a.get("agent", "cs")
    im = ui.grad((26, 30, 34), (40, 44, 50)); d = ImageDraw.Draw(im)
    d.rectangle([0, 202, W, 345], fill=(150, 84, 80))
    rs = np.random.RandomState(4)
    for i in range(40):  # 세포 무늬
        x, y = rs.rand() * W, 214 + rs.rand() * 126
        d.ellipse([x - 9, y - 6, x + 9, y + 6], outline=(130, 70, 68))
    d.rectangle([0, 196, W, 204], fill=(120, 170, 200))  # 눈물막·점막 표면
    d.line([0, 204, W, 204], fill=CREAM)
    # 신경
    d.line(NERVE, fill=INK, width=7); d.line(NERVE, fill=(236, 210, 96), width=4)
    for bx, by, ex, ey in ((135, 240, 104, 224), (150, 288, 132, 320), (196, 306, 210, 334)):
        d.line([bx, by, ex, ey], fill=INK, width=4); d.line([bx, by, ex, ey], fill=(236, 210, 96), width=2)
    op = 0.0
    if mode in ("open", "signal"): op = eout((t - a.get("open_t", 1.2)) / 0.4) if mode == "open" else 1.0
    gap = 1 + 8 * op
    for s in (-1, 1):  # 통로 기둥
        x0 = 135 + s * gap
        d.rectangle([min(x0, x0 + s * 12) - 1, 186, max(x0, x0 + s * 12) + 1, 218], fill=INK)
        d.rectangle([min(x0, x0 + s * 12), 187, max(x0, x0 + s * 12), 217], fill=(164, 104, 206))
    # 자극 물질 입자
    pc = {"cs": (238, 236, 214), "wasabi": (140, 200, 80)}.get(agent, (238, 236, 214))
    if mode != "closed":
        for i in range(10):
            ph = ((t * 0.8 + i * 0.13) % 1.3)
            x = 40 + i * 22 + 8 * math.sin(i * 2.1 + t)
            y = 96 + ph * 90
            if y > 186: x = 135 + (x - 135) * clamp(1 - (y - 186) / 6); y = min(y, 190)
            d.rectangle([x - 3, y - 3, x + 3, y + 3], fill=INK); d.rectangle([x - 2, y - 2, x + 2, y + 2], fill=pc)
    if op > 0.5:  # 이온이 통로로 들어감
        for i in range(5):
            p = (t * 1.6 + i * 0.2) % 1
            y = 186 + p * 40
            d.text((131, y - 6), "+", font=FB11, fill=CYAN, fontmode="1")
    if a.get("chan_text") and t > 0.4: ui.callout(d, (147, 196), (186, 156), a["chan_text"], GOLD)
    if a.get("nerve_text") and t > 0.8: ui.callout(d, (118, 232), (14, 252), a["nerve_text"], (236, 210, 96))
    if mode == "signal":
        st = a.get("sig_t", 0.4)
        for k in range(3):
            p = (t - st - k * 0.35) / 0.9
            if 0 <= p <= 1:
                x, y = along(NERVE, p); d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=GOLD); d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=CREAM)
        if t > st + 1.0 and a.get("pain_text"):
            w = FB11.getlength(a["pain_text"]) + 12; c = RED if int(t * 5) % 2 else GOLD
            ui.chip(d, (W - w - 10, 270), a["pain_text"], c)
    icons = a.get("icons", [])
    for i, (kind, label) in enumerate(icons):
        it = 0.2 + i * 0.4
        if t < it: continue
        x = 60 + i * 150 if len(icons) == 2 else 135; y = 128 + int((1 - eout((t - it) / 0.3)) * 10)
        icon(d, kind, x, y); note(d, x + 22, y - 6, label, CREAM)
    if a.get("top_text") and not icons and t > 0.2: chip_c(d, 100, a["top_text"], CYAN)
    return im

# ---------------- 31편: 정화통 단면 ----------------
L1, L2 = (78, 122), (134, 204)

def canister(t, a):
    """정화통 단면(공기 왼→오). args: hl=none|filter|carbon, zoom(활성탄 확대 돋보기), l1, l2, in_text, out_text, tag, zoom_text"""
    im = ui.bg_grid(); d = ImageDraw.Draw(im); hl = a.get("hl", "none")
    y0, y1 = 170, 290
    d.rounded_rectangle([24, y0 - 6, 226, y1 + 6], 10, fill=INK); d.rounded_rectangle([28, y0 - 2, 222, y1 + 2], 8, fill=(74, 84, 60))
    d.rectangle([32, y0 + 4, 218, y1 - 4], fill=(28, 32, 26))
    # 섬유 필터
    fc = (230, 222, 190) if hl in ("none", "filter") else (110, 106, 92)
    d.rectangle([L1[0], y0 + 4, L1[1], y1 - 4], fill=(60, 58, 50))
    rs = np.random.RandomState(2)
    for i in range(46):
        x, y = L1[0] + rs.rand() * (L1[1] - L1[0]), y0 + 6 + rs.rand() * (y1 - y0 - 12)
        ang = rs.rand() * math.pi; ln = 6 + rs.rand() * 10
        d.line([x, y, x + ln * math.cos(ang), y + ln * math.sin(ang)], fill=fc)
    # 활성탄 알갱이
    gc = (60, 60, 64) if hl in ("none", "carbon") else (40, 40, 42)
    for i in range(70):
        x, y = L2[0] + 4 + rs.rand() * (L2[1] - L2[0] - 8), y0 + 8 + rs.rand() * (y1 - y0 - 16); r = 4 + rs.rand() * 4
        d.ellipse([x - r, y - r, x + r, y + r], fill=INK); d.ellipse([x - r + 1, y - r + 1, x + r - 1, y + r - 1], fill=gc)
        d.rectangle([x - 1, y - 1, x, y], fill=(20, 20, 22))
    for name, (xa, xb), key in ((a.get("l1", "섬유 필터"), L1, "filter"), (a.get("l2", "활성탄"), L2, "carbon")):
        on = hl in ("none", key); c = GOLD if on else (120, 120, 100)
        ui.ktext(d, ((xa + xb - FB11.getlength(name)) / 2, y1 + 10), name, c, FB11)
        if hl == key and int(t * 3) % 2: d.rectangle([xa - 2, y0 + 2, xb + 2, y1 - 2], outline=GOLD, width=2)
    # 흐름: 가루(흰)는 섬유 필터에서, 가스 분자(분홍)는 활성탄에서 멈춘다
    rs = np.random.RandomState(9)
    for i in range(36):
        kind = "dust" if i % 2 == 0 else "gas"
        st = rs.rand() * 3.0; y = y0 + 12 + rs.rand() * (y1 - y0 - 24)
        stop = L1[0] + 4 + rs.rand() * (L1[1] - L1[0] - 8) if kind == "dust" else L2[0] + 6 + rs.rand() * (L2[1] - L2[0] - 12)
        ph = (t - st) % 3.0 if t > st else -1
        if ph < 0: continue
        x = min(4 + ph * 60, stop)
        if kind == "dust": d.rectangle([x - 2, y - 2, x + 2, y + 2], fill=(244, 242, 220))
        else: d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(236, 120, 170))
    # 들어오는/나가는 공기
    for k in range(3):
        p = (t * 1.1 + k / 3) % 1; y = 196 + k * 34
        d.line([232 + p * 20, y, 244 + p * 20, y], fill=CYAN, width=2); d.polygon([(246 + p * 20, y - 4), (252 + p * 20, y), (246 + p * 20, y + 4)], fill=CYAN)
    if a.get("in_text"): note(d, 6, y0 - 28, a["in_text"], CREAM)
    if a.get("out_text"): note(d, W - 8 - F11.getlength(a["out_text"]) - 6, y0 - 28, a["out_text"], CYAN)
    if a.get("zoom") and t > 0.6:  # 활성탄 알갱이 속 구멍 확대
        R = int(56 * eout((t - 0.6) / 0.4)); cx, cy = 168, 154
        if R > 6:
            lens = Image.new("RGB", (2 * R, 2 * R), (52, 52, 56)); ld = ImageDraw.Draw(lens); rr = np.random.RandomState(5)
            for i in range(26):
                x, y = rr.rand() * 2 * R, rr.rand() * 2 * R; s = 6 + rr.rand() * 12
                ld.ellipse([x - s, y - s * 0.6, x + s, y + s * 0.6], fill=(18, 18, 20))
            for i in range(18):
                x, y = rr.rand() * 2 * R, rr.rand() * 2 * R; pt = (t - 1.0 - i * 0.08)
                if pt > 0: ld.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(236, 120, 170))
            m = Image.new("L", (2 * R, 2 * R), 0); ImageDraw.Draw(m).ellipse([0, 0, 2 * R - 1, 2 * R - 1], fill=255)
            d.line([cx, cy + R, 168, 210], fill=GOLD, width=1)
            im.paste(lens, (cx - R, cy - R), m); d = ImageDraw.Draw(im)
            d.ellipse([cx - R - 2, cy - R - 2, cx + R + 2, cy + R + 2], outline=GOLD, width=2)
            if a.get("zoom_text") and t > 1.4: note(d, 8, 104, a["zoom_text"], GOLD)
    elif a.get("tag") and t > 0.4: chip_c(d, 104, a["tag"], GOLD)
    return im

# ---------------- 32편: 깔깔이 ----------------
JKT = {"khaki": ((150, 142, 84), (118, 110, 62)), "brown": ((126, 92, 58), (96, 68, 42)), "yellow": ((196, 170, 86), (156, 132, 60))}

def jacket(im, cx, cy, s, color="khaki", t=0):
    """앞에서 본 깔깔이(누빔 무늬). s=배율"""
    w, h = int(150 * s), int(170 * s)
    m = Image.new("L", (w + 2 * int(40 * s), h + 4), 0); md = ImageDraw.Draw(m); ox = int(40 * s)
    md.polygon([(ox + w * 0.18, 4), (ox + w * 0.82, 4), (ox + w, h * 0.16), (ox + w + 34 * s, h * 0.84), (ox + w + 12 * s, h * 0.9),
                (ox + w * 0.96, h * 0.4), (ox + w * 0.94, h), (ox + w * 0.06, h), (ox + w * 0.04, h * 0.4), (ox - 12 * s, h * 0.9),
                (ox - 34 * s, h * 0.84), (ox, h * 0.16)], fill=255)
    W_, H_ = m.size
    if color == "digital":
        body = Image.fromarray(PAL[pattern("digital", W_, H_, seed=8, s=0.35 * s)]); dark = (44, 38, 30)
    else:
        c, dark = JKT.get(color, JKT["khaki"]); body = Image.new("RGB", (W_, H_), c)
    bd = ImageDraw.Draw(body); step = max(6, int(14 * s))
    for k in range(-H_, W_ + H_, step):  # 마름모 누빔선
        bd.line([k, 0, k + H_, H_], fill=dark); bd.line([k, 0, k - H_, H_], fill=dark)
    bd.line([W_ // 2, int(h * 0.1), W_ // 2, H_], fill=INK, width=max(1, int(2 * s)))  # 앞여밈
    for k in range(5): bd.rectangle([W_ // 2 + 3, int(h * 0.18 + k * h * 0.17), W_ // 2 + 3 + max(2, int(4 * s)), int(h * 0.18 + k * h * 0.17) + max(2, int(4 * s))], fill=INK)
    bd.polygon([(ox + w * 0.18, 4), (W_ // 2, h * 0.16), (ox + w * 0.82, 4)], fill=dark)  # 목둘레
    x0, y0 = int(cx - W_ / 2), int(cy - H_ / 2)
    out = Image.new("L", m.size, 0); out.paste(m.filter(__import__("PIL.ImageFilter", fromlist=["x"]).MaxFilter(3)), (0, 0))
    im.paste(Image.new("RGB", m.size, INK), (x0, y0), out); im.paste(body, (x0, y0), m)

def kalkal(t, a):
    """깔깔이 한 벌(누빔·눈·입김) 또는 색 변천. args: color=khaki|brown|yellow|digital, items[{color,label,t}](여러 벌 차례로), chip, chip_t, snow"""
    im = ui.grad((22, 28, 44), (52, 60, 80)); d = ImageDraw.Draw(im)
    items = a.get("items")
    if items:
        n = len(items)
        for i, it in enumerate(items):
            if t < it.get("t", 0.3 + i * 0.7): continue
            p = eout((t - it.get("t", 0.3 + i * 0.7)) / 0.35); cx = int(W * (i + 0.5) / n); cy = 224 + int((1 - p) * 14)
            jacket(im, cx, cy, 0.4, it.get("color", "khaki")); d = ImageDraw.Draw(im)
            s = it.get("label", ""); ui.ktext(d, (cx - FB11.getlength(s) / 2, 280), s, GOLD if it.get("hi") else CREAM, FB11)
            if i < n - 1 and t > it.get("t", 0.3 + i * 0.7) + 0.4:
                ax = int(W * (i + 1) / n); d.polygon([(ax - 4, 220), (ax + 4, 226), (ax - 4, 232)], fill=GOLD)
    else:
        jacket(im, 135, 228 + int(2 * math.sin(t * 2)), 1.0, a.get("color", "khaki")); d = ImageDraw.Draw(im)
    if a.get("chip") and t > a.get("chip_t", 0.5): chip_c(d, 100, a["chip"], col(a.get("chip_color", "gold")))
    return im

# ---------------- 32편: 옷 단면 (몸 아래, 바깥 위) ----------------
def batting(d, x0, x1, y0, y1, seed=1, wet=0.0, t=0, air=False):
    d.rectangle([x0, y0, x1, y1], fill=(46, 58, 66))
    rs = np.random.RandomState(seed)
    if wet > 0: d.rectangle([x0, y0, x1, y0 + (y1 - y0) * wet], fill=(48, 104, 160))
    for i in range(int((x1 - x0) * (y1 - y0) / 60)):  # 섬유
        x, y = x0 + rs.rand() * (x1 - x0), y0 + rs.rand() * (y1 - y0)
        ang = rs.rand() * math.pi; ln = 6 + rs.rand() * 12
        d.line([x, y, clamp(x + ln * math.cos(ang), x0, x1), clamp(y + ln * math.sin(ang) * 0.5, y0, y1)], fill=(228, 226, 214))
    if air:  # 갇힌 공기 칸 깜빡
        for i in range(14):
            x, y = x0 + 10 + rs.rand() * (x1 - x0 - 20), y0 + 6 + rs.rand() * (y1 - y0 - 12)
            if wet and y < y0 + (y1 - y0) * wet: continue
            if (int(t * 3) + i) % 3: d.ellipse([x - 4, y - 3, x + 4, y + 3], outline=CYAN)

def heat_arrows(d, t, x0, x1, ybot, ytop, speed=1.0, fade_at=None, n=5, seed=0):
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        p = ((t * 0.55 * speed + i * 0.21 + seed) % 1.0)
        y = ybot - p * (ybot - ytop)
        if fade_at is not None and y < fade_at: continue
        c = (240, 120, 60) if p < 0.5 else (230, 170, 90)
        d.line([x, y + 12, x, y], fill=c, width=3); d.polygon([(x - 5, y + 2), (x, y - 5), (x + 5, y + 2)], fill=c)

def fabric(t, a):
    """옷 단면: 아래 몸 → 안감·솜·겉감 → 위 찬 공기.
    args: mode=parts|air|heat|stack|wet, labels{outer,fill,inner}, split(heat: 왼 없음/오른 있음), left_text, right_text,
          layers[{name,t}](stack), wet_t, tag"""
    mode = a.get("mode", "parts")
    im = ui.grad((60, 90, 130), (40, 56, 80)); d = ImageDraw.Draw(im)
    for i in range(10):  # 바깥 찬 공기 눈송이
        x = (i * 31 + t * 12) % W; y = 96 + (i * 17 + t * 20) % 80
        d.rectangle([x, y, x + 1, y + 1], fill=(220, 236, 250))
    d.rectangle([0, 310, W, 345], fill=(210, 140, 110)); d.rectangle([0, 310, W, 312], fill=(180, 110, 86))
    ui.ktext(d, (8, 322), a.get("body_text", "몸 (체온)"), INK, FB11, None)
    lb = a.get("labels", {})
    if mode == "stack":
        lays = a.get("layers", [{"name": "속옷"}, {"name": "깔깔이"}, {"name": "겉옷"}]); y = 310
        for i, L in enumerate(lays):
            lt = L.get("t", 0.3 + i * 0.8)
            if t < lt: break
            th = L.get("h", 26); p = eout((t - lt) / 0.35); top = y - th - 8
            yy = top - (1 - p) * 30
            if L.get("fill"): batting(d, 0, W, yy + 3, yy + th - 3, seed=i + 3, t=t, air=True)
            else: d.rectangle([0, yy, W, yy + th], fill=col(L.get("color", "olive")))
            d.rectangle([0, yy, W, yy + 2], fill=INK)
            if p >= 1:  # 층 사이 공기 틈
                d.rectangle([0, yy + th, W, y], fill=(66, 110, 140))
                if (int(t * 3) + i) % 2: ui.ktext(d, (186, yy + th, ), "공기", CYAN, F11, None)
            note(d, 8, yy + th / 2 - 7, L["name"], CREAM)
            y = top
        heat_arrows(d, t, 30, 160, 308, y, speed=0.4, fade_at=y + 10, n=3)
        if a.get("tag") and t > 0.3: chip_c(d, 100, a["tag"], GOLD)
        return im
    split = a.get("split")
    xa = 135 if split else 0
    wet = clamp((t - a.get("wet_t", 0.6)) / 1.6) if mode == "wet" else 0
    d.rectangle([xa, 294, W, 306], fill=(120, 130, 90))  # 안감
    batting(d, xa, W, 222, 294, wet=wet, t=t, air=mode in ("air", "wet"))
    d.rectangle([xa, 212, W, 222], fill=(150, 142, 84))  # 겉감
    d.line([xa, 212, W, 212], fill=INK)
    if split:
        d.line([135, 96, 135, 310], fill=INK, width=2)
        heat_arrows(d, t, 10, 125, 308, 110, speed=1.4, n=3)
        heat_arrows(d, t, 145, 260, 308, 110, speed=0.35, fade_at=250, n=3, seed=0.4)
        if a.get("left_text"): note(d, 10, 100, a["left_text"], RED)
        if a.get("right_text"): note(d, 146, 100, a["right_text"], CYAN)
    elif mode == "heat":
        heat_arrows(d, t, 20, 250, 308, 120, speed=0.35, fade_at=250, n=5)
    elif mode == "wet":
        heat_arrows(d, t, 20, 250, 308, 110, speed=0.35 + 1.0 * wet, fade_at=None if wet > 0.6 else 250, n=5)
    if mode == "parts":
        for k, (key, y, dflt) in enumerate((("outer", 217, "겉감"), ("fill", 258, "솜"), ("inner", 300, "안감"))):
            if t > 0.4 + k * 0.6: ui.callout(d, (150, y), (200, (178, 250, 300)[k] - 8), lb.get(key, dflt), GOLD)
    if mode == "air" and t > 0.6 and a.get("air_text"): ui.callout(d, (120, 250), (14, 160), a["air_text"], CYAN)
    if a.get("tag") and t > 0.3: chip_c(d, 104, a["tag"], col(a.get("tag_color", "gold")))
    return im

# ---------------- 32편: 누빔 ----------------
def quilt(t, a):
    """원단 확대: 마름모 누빔선이 박히고 칸마다 솜이 볼록. args: color, sew[t0,t1], chip, cell"""
    im = ui.bg_grid(); d = ImageDraw.Draw(im)
    c, dark = JKT.get(a.get("color", "khaki"), JKT["khaki"]); cell = a.get("cell", 36)
    x0, y0, x1, y1 = 18, 104, 252, 334
    d.rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], fill=INK); d.rectangle([x0, y0, x1, y1], fill=c)
    s0, s1 = a.get("sew", [0.3, 2.6]); p = clamp((t - s0) / max(0.1, s1 - s0))
    hi = tuple(min(255, v + 26) for v in c)
    if p > 0.2:  # 볼록한 칸 하이라이트
        for gx in range(x0 - cell, x1 + cell, cell):
            for gy in range(y0 - cell, y1 + cell, cell):
                for ox, oy in ((0, 0), (cell / 2, cell / 2)):
                    cx, cy = gx + ox, gy + oy
                    if x0 + 4 < cx < x1 - 4 and y0 + 4 < cy < y1 - 4:
                        r = cell * 0.18 * clamp((p - 0.2) / 0.5)
                        d.ellipse([cx - r, cy - r * 0.7, cx + r, cy + r * 0.7], fill=hi)
    n = int((x1 - x0 + y1 - y0) / cell) + 2
    lines = []
    for k in range(-n, n + 1):
        lines.append(((x0 + k * cell, y0), 1)); lines.append(((x0 + k * cell, y0), -1))
    shown = int(len(lines) * p)
    for i, ((sx, sy), sgn) in enumerate(lines[:shown + 1]):
        L = (y1 - y0) * (1 if i < shown else (len(lines) * p - shown))
        for j in range(0, int(L), 5):  # 바늘땀 점선
            xa, ya = sx + sgn * j, sy + j
            xb, yb = sx + sgn * min(j + 3, L), sy + min(j + 3, L)
            if x0 <= xa <= x1 and x0 <= xb <= x1: d.line([xa, ya, xb, yb], fill=dark, width=2)
    if 0 < p < 1:  # 바늘
        (sx, sy), sgn = lines[min(shown, len(lines) - 1)]; L = (y1 - y0) * (len(lines) * p - shown)
        nx, ny = sx + sgn * L, sy + L
        if x0 <= nx <= x1: d.line([nx, ny, nx + 6, ny - 18], fill=(200, 204, 210), width=2)
    if a.get("chip") and t > a.get("chip_t", 0.4): chip_c(d, 110, a["chip"], GOLD)
    return im

# ---------------- 32편: 깃털 vs 솜 ----------------
def feather(d, x, y, s=1.0, c=CREAM):
    d.line([x, y + 18 * s, x, y - 18 * s], fill=INK, width=3)
    for k in range(-14, 16, 3):
        w = (16 - abs(k)) * 0.7 * s
        d.line([x - w, y + k * s - 3, x, y + k * s], fill=c, width=2); d.line([x + w, y + k * s - 3, x, y + k * s], fill=c, width=2)
    d.line([x, y + 20 * s, x, y - 16 * s], fill=(200, 190, 160))

def pad(d, x, y):
    d.rectangle([x - 26, y - 14, x + 26, y + 14], fill=INK); d.rectangle([x - 24, y - 12, x + 24, y + 12], fill=(236, 234, 222))
    for k in range(-20, 22, 6): d.line([x + k, y - 10, x + k + 4, y + 10], fill=(200, 196, 184))

def fillvs(t, a):
    """깃털 vs 패딩 솜 비교. args: left{title,rows[[글,good]]}, right{title,rows}, t0, gap, verdict, verdict_t, fly(깃털 빠져 날림)"""
    im = ui.bg_grid(); d = ImageDraw.Draw(im)
    L, R = a.get("left", {}), a.get("right", {})
    d.line([135, 98, 135, 336], fill=(70, 78, 50), width=2)
    feather(d, 68, 140); pad(d, 202, 140)
    for side, x, info in ((0, 68, L), (1, 202, R)):
        s = info.get("title", ""); ui.ktext(d, (x - FB11.getlength(s) / 2, 168), s, GOLD, FB11)
        for i, (txt, good) in enumerate(info.get("rows", [])):
            rt = a.get("t0", 0.5) + (i * 2 + side) * a.get("gap", 0.35)
            if t < rt: continue
            y = 196 + i * 30; c = HUD if good else RED
            d.rectangle([x - 60, y, x + 60, y + 22], fill=INK)
            d.text((x - 56, y + 5), "O" if good else "X", font=FB11, fill=c, fontmode="1")
            ui.ktext(d, (x - 44, y + 5), txt, CREAM, F11, None)
    if a.get("fly"):
        for i in range(4):
            p = (t * 0.5 + i * 0.25) % 1
            fx, fy = 68 + 50 * math.sin(i * 2 + p * 4), 140 - p * 50
            d.line([fx - 4, fy, fx + 4, fy - 2], fill=CREAM, width=2)
    if a.get("verdict") and t > a.get("verdict_t", 2.5): chip_c(d, 316, a["verdict"], GOLD)
    return im

# ---------------- 큰 글자 카드 (소수점·단위 그대로) ----------------
def bigtext(t, a):
    """큰 글자(카운트 없이). args: text, top, sub, sub2, color, bg=grid|dark"""
    im = ui.bg_grid() if a.get("bg", "grid") == "grid" else ui.grad((14, 16, 30), (30, 34, 22)); d = ImageDraw.Draw(im)
    if a.get("top"): center_text(d, 150, a["top"], CREAM, FB11)
    p = eout((t - 0.2) / 0.3)
    if p > 0:
        c = col(a.get("color", "gold")); w = big(im, W / 2, 190 + (1 - p) * 10, a.get("text", ""), c, 2)
        d = ImageDraw.Draw(im)
        if p >= 1 and int(t * 4) % 2: d.rectangle([(W - w) // 2 - 6, 186, (W + w) // 2 + 6, 248], outline=c)
    if a.get("sub") and t > 0.8: center_text(d, 262, a["sub"], (152, 162, 100), F11)
    if a.get("sub2") and t > 1.2: center_text(d, 280, a["sub2"], (152, 162, 100), F11)
    return im

KIT = {
    "gasroom": (gasroom, [], set(), "가스실(흰 연기) 속 철모 쓴 사람 상반신. args: mode=nomask(눈물·콧물)|mask(방독면)|leak(방독면 틈 빨간 깜빡+연기 스밈)|out(밖, 바람), dens, smoke_t, tears_t, cough, chip, chip_t, chip_color"),
    "csdust": (csdust, [], set(), "연기 속 돋보기: CS 고체 입자. args: tag, lens_text, t0, n, wet(아래 물막에 닿아 녹아듦)"),
    "trpa1": (trpa1, [], set(), "점막 신경 끝 TRPA1 통로 단면. args: mode=closed|open(open_t에 통로 열림, 이온 +)|signal(신경 따라 신호, pain_text), agent=cs|wasabi, chan_text, nerve_text, top_text, icons[[wasabi|mustard|cs, 이름]]"),
    "canister": (canister, [], set(), "방독면 정화통 단면: 가루는 섬유 필터, 가스 분자는 활성탄에서 멈춤. args: hl=none|filter|carbon, zoom(활성탄 구멍 돋보기)+zoom_text, l1, l2, in_text, out_text, tag"),
    "kalkal": (kalkal, [], set(), "깔깔이(누빔 내피) 앞모습 또는 색 변천. args: color=khaki|brown|yellow|digital, items[{color,label,t,hi}], chip, chip_t"),
    "fabric": (fabric, [], set(), "옷 단면(아래 몸→안감·솜·겉감→위 찬 공기). args: mode=parts(labels{outer,fill,inner})|air(air_text)|heat(split: 왼 없음/오른 있음, left_text, right_text)|stack(layers[{name,t,h,fill,color}])|wet(wet_t), tag"),
    "quilt": (quilt, [], set(), "원단 확대: 마름모 누빔선이 박히며 칸이 볼록. args: color, sew[t0,t1], chip, cell"),
    "fillvs": (fillvs, [], set(), "깃털 vs 패딩 솜 O/X 비교. args: left/right{title,rows[[글,good]]}, t0, gap, verdict, verdict_t, fly"),
    "bigtext": (bigtext, [], set(), "큰 글자 카드(소수점 그대로, 카운트 없음). args: text, top, sub, sub2, color, bg"),
}
