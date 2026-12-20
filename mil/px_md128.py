"""MD128 EMP 공격이란 (방어망 시뮬레이션, 픽셀 v2, 34초) → out/MD128/MD128.mp4 + contact.png
사용: python mil/px_md128.py [--preview]
흐름: 0초 밤 바닷가 마을, 수평선 너머 번쩍 → 가로등이 줄줄이 꺼짐(간판 약 300개) → 전술 격자 태평양 개략도(존스턴섬 ↔ 하와이, 1,000km 넘게)
→ 옆에서 본 하늘: 로켓이 고도 400km까지(눈금자 카운터) → 0.2초 무음 뒤 1.4메가톤 번쩍(스타피시 프라임) → 아래 공기로 줌인 =
감마선이 공기 분자에서 전자를 떼어냄 → 전자 흐름이 파동을 만듦 → 높이서 터져 넓은 땅을 한꺼번에 덮음(파형 카드: 1초도 안 되는 순간)
→ 다시 마을: 전선을 따라 힘이 달려감(긴 전선 = 안테나) → 가로등 꺼짐·도난경보기(▶ 목록) → 전화 끊김 → 마지막 대비 카드.
사실: 위키백과(Starfish Prime·Nuclear electromagnetic pulse)·OSTI(미 에너지부)·atomicarchive.com·IEEE Spectrum·nuclearweaponarchive.org 중 2곳 이상 일치한 것만.
마을·섬·로켓·지도는 개략 그림. 간판·칩은 카메라 뒤 고정층(overlay). 카메라·입자 30fps, 물체 12fps 스텝."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px
from px import (W, H, S, INK, NIGHT, STEEL, CREAM, GOLD, OLIVE, SEA, panel, screw, text, big, sign, tag, leader,
                seg, out_back, in_out, out_cubic, in_cubic, step, clamp, chip, burst, draw_parts, star, oval_shadow, dotted, rocket2d)
FPS, T = 30, 34.0
OUT = "out/MD128"
SKY = ((8, 12, 24), (18, 26, 46), (40, 54, 84))          # 밤하늘
TAC = ((10, 18, 28), (20, 36, 52), (40, 70, 96))         # 전술 격자(바다)
LAND = ((22, 28, 20), (40, 50, 34), (70, 82, 56))        # 섬·땅
HOUSE = ((30, 28, 30), (58, 54, 56), (92, 86, 84))
RED = ((110, 26, 22), (190, 44, 34), (236, 96, 72))
ZAP = ((120, 150, 200), (170, 200, 240), (230, 240, 255))  # 번쩍·감마선
_YS, _XS = np.mgrid[0:H, 0:W]
OFF = 1.3          # 훅: 가로등이 꺼지는 순간
OFF2 = 25.4        # 다시 마을: 꺼지는 순간
BOOM = 8.6

# ---------------- 1) 밤 바닷가 마을 (0~2.8초, 22.4~34초) ----------------
HZ = 286
POLES = [(318 - k * 62, 492 - k * 34, int(230 * 0.74 ** k)) for k in range(5)]   # (x, 밑동 y, 높이)
HOUSES = [(20, 420, 70, 48), (100, 404, 60, 40), (176, 392, 50, 34), (236, 384, 40, 28)]
def town_bg():
    im = px.canvas(SKY[1]); im = px.dither(im, [0, 0, W, 140], SKY[0], 0.6); im = px.dither(im, [0, 220, W, HZ], SKY[2], 0.2); d = ImageDraw.Draw(im)
    r_ = np.random.RandomState(2)
    for k in range(60): x, y = r_.randint(0, W), r_.randint(16, 220); d.point((x, y), fill=CREAM[2] if k % 4 == 0 else SKY[2])
    d.rectangle([0, HZ, W, 336], fill=SEA[1]); im = px.dither(im, [0, HZ, W, 336], SEA[0], 0.35); d = ImageDraw.Draw(im)
    for y in range(HZ + 6, 336, 8): d.line([r_.randint(0, 200), y, r_.randint(200, W), y], fill=SEA[2])
    d.polygon([(0, 340), (80, 330), (200, 336), (W, 326), (W, H), (0, H)], fill=LAND[1], outline=INK)
    im = px.dither(im, [0, 340, W, 400], LAND[0], 0.35); im = px.dither(im, [0, 520, W, H], LAND[2], 0.15); d = ImageDraw.Draw(im)
    d.polygon([(330, H), (210, 470), (250, 470), (W + 40, H)], fill=STEEL[0], outline=INK)   # 길
    for x, y, w_, h_ in HOUSES:
        d.polygon([(x - 4, y), (x + w_ // 2, y - h_ // 2), (x + w_ + 4, y)], fill=HOUSE[0], outline=INK)
        d.rectangle([x, y, x + w_, y + h_], fill=HOUSE[1], outline=INK); d.line([x + 1, y + 1, x + 1, y + h_ - 1], fill=HOUSE[2])
        for wx in range(x + 8, x + w_ - 8, 16): d.rectangle([wx, y + 8, wx + 7, y + 16], fill=CREAM[2], outline=INK)   # 집 창(불 켜짐)
    return im
TOWN = town_bg()

def palm(d, x, y):
    d.line([(x, H), (x + 10, y + 120), (x + 26, y + 40), (x + 40, y)], fill=INK, width=12); d.line([(x + 3, H), (x + 13, y + 120), (x + 29, y + 40)], fill=NIGHT[2], width=3)
    for a in (-160, -120, -60, -20, 20):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); tip = (x + 40 + ca * 80, y + sa * 30 + 30)
        d.polygon([(x + 40, y), (x + 40 + ca * 40, y + sa * 30 - 8), tip, (x + 40 + ca * 40, y + sa * 30 + 6)], fill=NIGHT[0], outline=INK)

def town(t):
    ts = step(t); im = TOWN.copy(); d = ImageDraw.Draw(im)
    if t < OFF + 0.4:   # 수평선 너머 번쩍(멀리)
        g = clamp(1 - abs(t - 0.6) / 0.6)
        if g > 0: im = px.dither_mask(im, ((_XS - 40) ** 2 / 9 + (_YS - HZ) ** 2 < (70 * g) ** 2) & (_YS < HZ), ZAP[1], 0.5 * g); d = ImageDraw.Draw(im)
    lit = not ((OFF <= ts < 22.4) or ts >= OFF2) or (OFF <= t < OFF + 0.15 and int(t * 30) % 2 == 0) or (OFF2 <= t < OFF2 + 0.15 and int(t * 30) % 2 == 0)
    tops = []
    for k, (x, by, h) in reversed(list(enumerate(POLES))):
        tx, ty = x, by - h; tops.append((tx, ty)); w_ = max(2, h // 40)
        if lit: im = px.dither_mask(im, (np.abs(_XS - (tx - h * 0.18)) < 3 + (_YS - ty) * 0.2) & (_YS > ty) & (_YS < by), GOLD[2], 0.16); d = ImageDraw.Draw(im)
        im = oval_shadow(im, x, by, 8 + h // 14, 3, 0.7); d = ImageDraw.Draw(im)
        d.rectangle([x - w_, ty, x + w_, by], fill=STEEL[0], outline=INK); d.line([x, ty + 2, x - h * 0.18, ty + 2], fill=STEEL[1], width=max(1, w_))
        lw = max(4, h // 12); lx = x - h * 0.18
        d.rectangle([lx - lw, ty, lx + lw, ty + lw // 2 + 2], fill=STEEL[1], outline=INK)
        d.rectangle([lx - lw + 1, ty + lw // 2 + 2, lx + lw - 1, ty + lw // 2 + 4], fill=GOLD[2] if lit else STEEL[0])
    tops = tops[::-1]
    for (x0, y0), (x1, y1) in zip(tops, tops[1:]):   # 전선(처짐)
        pts = [(x0 + (x1 - x0) * u, y0 + 6 + (y1 - y0) * u + 10 * math.sin(math.pi * u)) for u in np.linspace(0, 1, 12)]
        d.line(pts, fill=INK, width=2)
        if 22.4 <= ts < OFF2 + 0.3:   # 전선을 따라 달리는 힘(금색 덩어리)
            for j in range(3):
                u = ((t - 22.6) * 1.6 + j / 3) % 1; X, Y = x0 + (x1 - x0) * u, y0 + 6 + (y1 - y0) * u + 10 * math.sin(math.pi * u)
                d.rectangle([X - 3, Y - 3, X + 3, Y + 3], fill=GOLD[2], outline=INK)
    if 22.4 <= ts < 25.2 and ts >= 23.0: leader(d, [POLES[1][0] - 30, POLES[1][1] - POLES[1][2] + 14, 300, 140]); tag(im, (W - 10, 132), "긴 전선 = 안테나", anchor="r"); d = ImageDraw.Draw(im)
    if ts >= OFF2:   # 도난경보기
        bx, by_ = 130, 398; on = int(t * 6) % 2 == 0
        d.ellipse([bx - 8, by_ - 8, bx + 8, by_ + 8], fill=RED[1] if on else RED[0], outline=INK)
        if on:
            for r in (14, 22): d.arc([bx - r, by_ - r, bx + r, by_ + r], 200, 340, fill=RED[2]); d.arc([bx - r, by_ - r, bx + r, by_ + r], 20, 160, fill=RED[2])
        if 25.8 <= ts < 28.0: leader(d, [bx, by_ - 10, 60, 170]); tag(im, (10, 160), "도난경보기")
        d = ImageDraw.Draw(im)
    if ts >= 28.0:   # 전화 중계 탑(먼 언덕) + 끊김
        d.rectangle([250, 300, 254, 340], fill=STEEL[1], outline=INK); d.ellipse([244, 292, 262, 306], fill=STEEL[2], outline=INK)
        if int(t * 4) % 2 == 0: d.line([240, 284, 266, 310], fill=RED[1], width=3); d.line([266, 284, 240, 310], fill=RED[1], width=3)
        if 28.4 <= ts < 31.0: leader(d, [256, 290, 300, 180]); tag(im, (W - 10, 170), "전화 끊김", anchor="r"); d = ImageDraw.Draw(im)
    palm(d, -20, 360)
    d.rectangle([336, 120, 352, H], fill=STEEL[0], outline=INK); d.line([338, 120, 338, H], fill=STEEL[1])   # 전경 전봇대(크게 잘림)
    for y in (180, 300): d.rectangle([326, y, W, y + 8], fill=STEEL[1], outline=INK)
    return im

def ov_town(o, t):
    ts = step(t)
    if ts < 2.8:
        y = int(-6 * (1 - out_back(seg(ts, 0.0, 0.3))))
        s = sign(o, [60, 14 + y, 300, 118 + y], "1962년 하와이, 꺼진 가로등")
        n = int(300 * out_cubic(seg(ts, OFF, OFF + 1.0))); big(o, (180, 80 + y), f"{n}" if ts >= OFF else "?", GOLD[1] if n >= 300 else CREAM[0], scale=2)
        text(s, (226, 74 + y), "개", INK, px.FB11); text(s, (134, 74 + y), "약", INK, px.FB11, "ra")
        if ts >= 1.8: chip(o, (W - 14, 130), "1,000km 넘게 떨어진 폭발", anchor="r")
    elif ts < 25.2:
        y = int(-150 + 150 * out_back(seg(ts, 22.4, 22.8)))
        s = sign(o, [50, 14 + y, 310, 96 + y], "땅에서 받는 쪽은"); text(s, (180, 54 + y), "길게 늘어선 전선", INK, px.FB11, "mt")
    elif ts < 28.0:
        y = int(-170 + 170 * out_back(seg(ts, 25.2, 25.6)))
        s = sign(o, [40, 14 + y, 320, 124 + y], "그날 하와이에서")
        for k, s_ in enumerate(("▶ 가로등 약 300개 꺼짐", "▶ 도난경보기 울림", "▶ 전화 일부 끊김")):
            if ts >= 25.4 + k * 0.5 and (k < 2 or ts >= 26.6): text(s, (80, 44 + y + k * 24), s_, INK if k < 2 else GOLD[0], px.FB11)
    elif ts < 31.0:
        y = int(-150 + 150 * out_back(seg(ts, 28.0, 28.4)))
        s = sign(o, [50, 14 + y, 310, 96 + y], "폭발도 불길도 아닌"); text(s, (180, 54 + y), "보이지 않는 파동이 한 일", INK, px.FB11, "mt")
    else:
        u = out_back(seg(ts, 31.0, 31.5)); yy = int(14 - 220 * (1 - u))
        s = sign(o, [14, yy, 346, yy + 170], "폭발은 멀리, 영향은 넓게")
        text(s, (34, yy + 50), "폭발 지점까지", INK, px.FB11); big(o, (250, yy + 56), "1,000km+", CREAM[0], scale=1)
        text(s, (34, yy + 104), "꺼진 가로등", INK, px.FB11); big(o, (250, yy + 110), "약 300개", GOLD[1], scale=1)
        d = ImageDraw.Draw(o)
        if ts >= 32.0:
            k = 1.0 if ts >= 32.0 + 2 / 12 else 1.25; sx, sy = 104, yy + 142; w_, h_ = int(120 * k), int(26 * k)
            d.rectangle([sx - w_ // 2, sy - h_ // 2, sx + w_ // 2, sy + h_ // 2], outline=RED[1], width=2)
            d.rectangle([sx - w_ // 2 + 4, sy - h_ // 2 + 4, sx + w_ // 2 - 4, sy + h_ // 2 - 4], outline=RED[1]); text(d, (sx, sy), "1962.7.9 기록", RED[1], px.FB11, "mm")

# ---------------- 2) 태평양 개략도 (2.8~5.6초) ----------------
JX, JY, HX, HY = 70, 470, 290, 250
def map_bg():
    im = px.canvas(TAC[0]); d = ImageDraw.Draw(im)
    for x in range(0, W, 20): d.line([x, 0, x, H], fill=TAC[1] if x % 100 != 80 else TAC[2])
    for y in range(10, H, 20): d.line([0, y, W, y], fill=TAC[1] if y % 100 != 30 else TAC[2])
    im = px.dither(im, [0, 0, W, H], TAC[0], 0.2); d = ImageDraw.Draw(im)
    for r in (40, 80, 120): d.ellipse([JX - r, JY - r, JX + r, JY + r], outline=TAC[2])
    for (x, y, rx, ry) in ((HX - 70, HY - 26, 10, 7), (HX - 40, HY - 12, 9, 6), (HX - 10, HY, 12, 8), (HX + 14, HY + 10, 8, 6), (HX + 40, HY + 30, 22, 18)):
        d.ellipse([x - rx, y - ry, x + rx, y + ry], fill=LAND[2], outline=INK)            # 하와이 제도(개략)
    d.ellipse([JX - 4, JY - 3, JX + 4, JY + 3], fill=LAND[2], outline=INK)
    text(d, (HX, HY + 56), "하와이", CREAM[1], px.FB11, "mt"); text(d, (JX, JY + 14), "존스턴섬", CREAM[1], px.FB11, "mt")
    d.polygon([(330, 160), (336, 148), (342, 160)], fill=CREAM[1], outline=INK); text(d, (336, 162), "N", CREAM[1], px.F11, "mt")
    text(d, (10, 548), "태평양 · 개략도", TAC[2], px.F11)
    # 전경: 크게 잘린 상황판 테두리·자
    d.rectangle([-4, 566, W + 4, H], fill=STEEL[1], outline=INK); d.line([0, 568, W, 568], fill=STEEL[2])
    for k in range(0, W, 12): d.line([k, 568, k, 574 if k % 60 else 580], fill=INK)
    return im
MAP = map_bg()

def mapscene(t):
    ts = step(t); im = MAP.copy(); d = ImageDraw.Draw(im)
    u = in_out(seg(ts, 3.2, 4.4)); dotted(d, [(JX, JY), (HX - 10, HY + 4)], u, c=GOLD[1])
    if ts >= 3.0: star(d, JX, JY, 8 + 3 * (int(t * 6) % 2), (GOLD[0], GOLD[1], GOLD[2]))
    if ts >= 4.4: leader(d, [180, 360, 230, 430]); tag(im, (200, 430), "1,000km 넘게"); d = ImageDraw.Draw(im)
    return im

def ov_map(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 2.8, 3.2)))
    s = sign(o, [50, 14 + y, 310, 96 + y], "1962년 7월 9일"); text(s, (180, 54 + y), "태평양 존스턴섬 하늘 위", INK, px.FB11, "mt")
    if ts >= 4.6: chip(o, (W - 14, 112), "미국 핵실험", ramp=STEEL, anchor="r")

# ---------------- 3) 옆에서 본 하늘 (5.6~11.2초, 16.8~22.4초) ----------------
G0, KM = 540, 0.975       # 땅 높이(y), 1km = 0.975px
BX, BY = 180, int(G0 - 400 * KM)
def sky_bg(wide=False):
    im = px.canvas(SKY[0]); d = ImageDraw.Draw(im); r_ = np.random.RandomState(5)
    for k in range(90): x, y = r_.randint(0, W), r_.randint(14, 520); d.point((x, y), fill=CREAM[2] if k % 5 == 0 else SKY[2])
    R = 1500 if not wide else 700; cy = G0 + R
    m = (_XS - 180) ** 2 + (_YS - cy) ** 2
    im = px.dither_mask(im, (m < (R + 60) ** 2) & (m >= R * R), SKY[2], 0.35); im = px.dither_mask(im, (m < (R + 24) ** 2) & (m >= R * R), ZAP[0], 0.4)
    a = np.asarray(im).copy(); a[m < R * R] = SEA[1]; im = Image.fromarray(a)
    im = px.dither_mask(im, (m < R * R) & (m > (R - 30) ** 2), SEA[2], 0.3); d = ImageDraw.Draw(im)
    d.arc([180 - R, cy - R, 180 + R, cy + R], 180, 360, fill=INK, width=2)
    if not wide:   # 높이 눈금자(왼쪽)
        d.rectangle([4, BY - 10, 30, G0], fill=CREAM[1], outline=INK)
        for km in range(0, 401, 50):
            y = G0 - km * KM; d.line([22, y, 30, y], fill=INK) if km % 100 else (d.line([16, y, 30, y], fill=INK), text(d, (34, y), f"{km}", CREAM[1], px.F11, "lm"))
        text(d, (34, BY - 14), "km", CREAM[1], px.F11, "lm")
    return im
SKYI = sky_bg(); WIDE = sky_bg(True)

def sky(t):
    ts = step(t); im = SKYI.copy(); d = ImageDraw.Draw(im)
    d.ellipse([BX - 5, G0 - 4, BX + 5, G0 + 2], fill=LAND[2], outline=INK)              # 섬(작게)
    u = in_cubic(seg(t, 5.8, 7.8)); ry = G0 - (G0 - BY) * u
    if ts < BOOM:
        if u > 0:
            dotted(d, [(BX, G0 - 4), (BX, ry)], 1.0, c=CREAM[0]); rocket2d(d, BX, ry, 18, 6, -math.pi / 2, flame=True, t=t)
            d.line([16, ry, 46, ry], fill=GOLD[1], width=2)
    else:
        k = t - BOOM
        if k < 0.15: im = px.dither_mask(im, np.ones((H, W), bool), ZAP[2], 0.5); d = ImageDraw.Draw(im)
        star(d, BX, BY, 30 + 10 * (int(t * 12) % 2), (ZAP[0], ZAP[1], ZAP[2]))
        for j in range(3):
            r = 40 + 260 * ((k * 0.5 + j / 3) % 1); d.ellipse([BX - r, BY - r, BX + r, BY + r], outline=ZAP[1] if j == 0 else ZAP[0])
        draw_parts(d, burst(8, BOOM, 30, BX, BY, 160, 90, 180, g=0, life=1.6), t, (ZAP[0], ZAP[1], ZAP[2]))
    if 6.4 <= ts < BOOM: leader(d, [BX + 10, ry, 300, 300]); tag(im, (W - 10, 300), "로켓", anchor="r"); d = ImageDraw.Draw(im)
    return im

def ov_sky(o, t):
    ts = step(t)
    if ts < 8.4:
        y = int(-150 + 150 * out_back(seg(ts, 5.6, 6.0)))
        s = sign(o, [70, 14 + y, 290, 112 + y], "핵실험 높이")
        n = int(400 * in_cubic(seg(t, 5.8, 7.8))); big(o, (170, 78 + y), f"{n}", GOLD[1] if n >= 400 else CREAM[0], scale=2); text(s, (216, 72 + y), "km", INK, px.FB11)
    else:
        y = int(-150 + 150 * out_back(seg(ts, 8.4, 8.8)))
        s = sign(o, [50, 14 + y, 310, 112 + y], "스타피시 프라임")
        big(o, (150, 78 + y), "1.4", GOLD[1], scale=2); text(s, (184, 72 + y), "메가톤 핵실험", INK, px.FB11)

# ---------------- 4) 공기 속 확대 (11.2~16.8초) ----------------
def micro_bg():
    im = px.canvas((12, 18, 32)); d = ImageDraw.Draw(im)
    for x in range(0, W, 20): d.line([x, 0, x, H], fill=(20, 30, 50) if x % 100 else (34, 48, 74))
    for y in range(0, H, 20): d.line([0, y, W, y], fill=(20, 30, 50) if y % 100 else (34, 48, 74))
    return im
MICRO = micro_bg()
r_ = np.random.RandomState(9)
MOLS = [(r_.randint(40, 320), r_.randint(220, 520), r_.uniform(0, 3)) for _ in range(14)]
HITM = [(11.6 + 0.12 * i, MOLS[i]) for i in range(0, 14, 2)]

def micro(t):
    ts = step(t); im = MICRO.copy(); d = ImageDraw.Draw(im)
    for i, (t0, (mx, my, a)) in enumerate(HITM):   # 감마선: 위에서 비스듬히 내려와 분자에 닿음
        u = seg(t, t0 - 0.4, t0)
        if u > 0 and t < t0 + 0.5:
            sx, sy = mx - 90, my - 260; ex, ey = sx + (mx - sx) * u, sy + (my - sy) * u
            pts = [(sx + (ex - sx) * k / 8 + (4 if k % 2 else -4), sy + (ey - sy) * k / 8) for k in range(9)]; d.line(pts, fill=GOLD[1], width=2)
    for i, (mx, my, a) in enumerate(MOLS):
        ox, oy = math.cos(a) * 7, math.sin(a) * 7
        for sx in (-1, 1): d.ellipse([mx + sx * ox - 7, my + sx * oy - 7, mx + sx * ox + 7, my + sx * oy + 7], fill=STEEL[1], outline=INK); d.point((mx + sx * ox - 3, my + sx * oy - 3), fill=STEEL[2])
    for i, (t0, (mx, my, a)) in enumerate(HITM):   # 떨어져 나온 전자: 휘어지며 옆으로 흐름
        k = t - t0
        if k < 0: continue
        for j in range(5):
            q = k - j * 0.05
            if q < 0: continue
            ex, ey = mx + 120 * q, my + 30 * q - 40 * q * q
            if ex < W: d.rectangle([ex - 2, ey - 2, ex + 2, ey + 2], fill=ZAP[2] if j == 0 else ZAP[0])
    if ts >= 14.0:   # 전자 흐름이 만든 파동: 아래로 퍼지는 고리
        for j in range(4):
            r = 30 + 520 * ((t - 14.0) * 0.45 + j / 4) % 1 * 1.0
            rr = (r % 520) + 30
            im = px.dither_mask(im, (np.abs(np.hypot(_XS - 180, _YS - 120) - rr) < 7) & (_YS > 120), GOLD[1], 0.8)
        d = ImageDraw.Draw(im)
    if 11.6 <= ts < 14.0:
        leader(d, [MOLS[0][0] - 60, MOLS[0][1] - 180, 40, 160]); tag(im, (10, 150), "감마선"); d = ImageDraw.Draw(im)
        if ts >= 12.2: leader(d, [MOLS[3][0], MOLS[3][1] + 8, 120, 540]); tag(im, (100, 536), "공기 분자"); d = ImageDraw.Draw(im)
        if ts >= 12.8: leader(d, [min(W - 20, MOLS[0][0] + 120), MOLS[0][1] - 10, 300, 170]); tag(im, (W - 10, 160), "떨어진 전자", anchor="r"); d = ImageDraw.Draw(im)
    # 전경: 크게 잘린 측정 자
    d.rectangle([-4, 566, W + 4, H], fill=CREAM[1], outline=INK); d.line([0, 568, W, 568], fill=CREAM[2])
    for k in range(0, W, 10): d.line([k, 568, k, 574 if k % 50 else 582], fill=INK)
    im = px.dither(im, [0, 596, W, H], CREAM[0], 0.4)
    return im

def ov_micro(o, t):
    ts = step(t)
    if ts < 14.0:
        y = int(-150 + 150 * out_back(seg(ts, 11.2, 11.6)))
        s = sign(o, [50, 14 + y, 310, 96 + y], "높은 하늘의 공기 속"); text(s, (180, 54 + y), "감마선이 전자를 떼어낸다", INK, px.FB11, "mt")
    else:
        y = int(-150 + 150 * out_back(seg(ts, 14.0, 14.4)))
        s = sign(o, [50, 14 + y, 310, 96 + y], "흐르는 전자가 만든 것"); text(s, (180, 54 + y), "강한 전자기 파동", GOLD[0], px.FB11, "mt")

# ---------------- 5) 넓게 덮음 (16.8~22.4초) ----------------
WBY = 150
def cover(t):
    ts = step(t); im = WIDE.copy(); R, cy = 700, G0 + 700
    star(d := ImageDraw.Draw(im), 180, WBY, 14, (ZAP[0], ZAP[1], ZAP[2]))
    for j in range(3):   # 파동 고리
        r = 20 + 440 * ((t - 16.8) * 0.4 + j / 3) % 1
        im = px.dither_mask(im, (np.abs(np.hypot(_XS - 180, _YS - WBY) - r) < 4) & ((_XS - 180) ** 2 + (_YS - cy) ** 2 > R * R), ZAP[1], 0.5)
    u = out_cubic(seg(ts, 17.2, 18.6))                     # 덮이는 땅(지평선까지)
    half = math.radians(40 * u); ang = np.arctan2(_XS - 180, cy - _YS); m = (_XS - 180) ** 2 + (_YS - cy) ** 2
    im = px.dither_mask(im, (m < R * R) & (m > (R - 16) ** 2) & (np.abs(ang) < half), GOLD[1], 0.7); d = ImageDraw.Draw(im)
    for sg in (-1, 1):
        a = half * sg; gx, gy = 180 + math.sin(a) * R, cy - math.cos(a) * R
        if u > 0.05: dotted(d, [(180, WBY), (gx, gy)], 1.0, c=GOLD[2])
    if ts >= 18.8: d.ellipse([306, 556, 316, 564], fill=LAND[2], outline=INK); leader(d, [311, 556, 300, 470]); tag(im, (W - 10, 462), "하와이 쪽", anchor="r"); d = ImageDraw.Draw(im)
    return im

def ov_cover(o, t):
    ts = step(t)
    if ts < 19.6:
        y = int(-150 + 150 * out_back(seg(ts, 16.8, 17.2)))
        s = sign(o, [50, 14 + y, 310, 96 + y], "높은 곳에서 터지면"); text(s, (180, 54 + y), "넓은 땅을 한꺼번에", INK, px.FB11, "mt")
    else:
        y = int(-170 + 170 * out_back(seg(ts, 19.6, 20.0)))
        s = sign(o, [40, 14 + y, 320, 124 + y], "파동의 길이"); d = ImageDraw.Draw(o)
        x0, x1, base = 70, 300, 104 + y; d.line([x0, base, x1, base], fill=INK); d.line([x0, base, x0, 44 + y], fill=INK)
        u = seg(ts, 20.0, 21.0); pts = [(x0, base)]
        for k in range(1, 60):
            x = x0 + (x1 - x0) * k / 60
            if x > x0 + (x1 - x0) * u: break
            v = 1.0 if k == 2 else math.exp(-(k - 2) / 5) if k > 2 else 0.5
            pts.append((x, base - 52 * v))
        if len(pts) > 1: d.line(pts, fill=GOLD[0], width=2)
        if ts >= 21.0: text(s, (x1, 50 + y), "1초도 안 되는 순간", INK, px.FB11, "ra")

# ---------------- 타임라인 ----------------
CAPS = [(0, 2.8, "1,000km 넘게 떨어진 가로등이 꺼졌다?", "1,000km"), (2.8, 5.6, "1962년 7월 9일, 태평양 한가운데", "1962년"),
        (5.6, 8.4, "미국이 고도 400km에서 핵실험을 했다", "400km"), (8.4, 11.2, "이름은 스타피시 프라임, 1.4메가톤", "1.4메가톤"),
        (11.2, 14.0, "감마선이 높은 하늘 공기에서 전자를 떼어낸다", "전자"), (14.0, 16.8, "흐르는 전자가 강한 전자기 파동을 만든다", "파동"),
        (16.8, 19.6, "높이 터지면 넓은 땅을 한꺼번에 덮는다", "넓은 땅"), (19.6, 22.4, "1초도 안 되는 아주 짧은 순간이다", "1초"),
        (22.4, 25.2, "긴 전선이 안테나처럼 그 힘을 받는다", "안테나"), (25.2, 28.0, "가로등 약 300개가 꺼지고 경보기가 울렸다", "약 300개"),
        (28.0, 31.0, "전화도 한동안 끊겼다, 이것이 EMP", "EMP"), (31.0, T, "전기가 다 끊기면 뭘 먼저 챙길까요?", "뭘 먼저")]
SHAKES = [(BOOM, 3), (OFF2, 2)]
SFX = [(0.0, "whoosh_soft"), (0.5, "zap"), (OFF, "buzz_down"), (OFF + 0.05, "pop_low")] + [(OFF + i * 0.1, "tick") for i in range(10)] + [(1.8, "blip"),
       (2.8, "pop_low"), (3.0, "radar_ping"), (3.2, "whoosh_soft"), (4.4, "blip"), (4.6, "blip"), (5.6, "pop_low"), (5.8, "launch_roar")] + \
      [(6.0 + i * 0.2, "tick") for i in range(9)] + [(7.8, "lock_beep"), (BOOM, "boom"), (BOOM + 0.02, "zap"), (10.6, "whoosh_rise"), (11.2, "pop_low")] + \
      [(t0, "zap") for t0, _ in HITM] + [(12.2, "blip"), (12.8, "blip"), (14.0, "pop_low"), (14.1, "radar_ping"), (15.2, "radar_ping"), (16.8, "pop_low"), (17.2, "whoosh_rise"),
       (18.8, "blip"), (19.6, "pop_low"), (20.0, "radar_ping"), (21.0, "blip"), (22.4, "whoosh_soft"), (22.6, "zap"), (23.0, "blip"), (25.2, "pop_low"), (OFF2, "buzz_down"),
       (25.5, "alarm_2tone"), (26.4, "alarm_2tone"), (28.0, "whoosh_soft"), (28.4, "buzz_down"), (31.0, "clank"), (32.0, "lock_beep"), (32.2, "jingle_up")]
SILENT = [(BOOM - 0.2, BOOM), (OFF - 0.15, OFF)]

ZIN = (10.6, 11.2)
def scene_at(t):
    if t < 2.8: return town(t), 180, 330, 1.0 + 0.05 * in_out(seg(t, 0, 2.8)), ov_town
    if t < 5.6: return mapscene(t), 180, 360, 1.0 + 0.04 * in_out(seg(t, 2.8, 5.6)), ov_map
    if t < ZIN[0]: return sky(t), 180, 340 - 60 * in_out(seg(t, 5.8, 7.8)), 1.06, ov_sky
    if t < ZIN[1]:
        u = in_cubic(seg(t, ZIN[0], ZIN[1])); return sky(t), 180, 280 + 160 * u, 1.06 + 3.5 * u, ov_sky
    if t < 16.8:
        z = 1 + 0.5 * (1 - out_cubic(seg(t, ZIN[1], ZIN[1] + 0.8))) + 0.04 * in_out(seg(t, 12.0, 16.8)); return micro(t), 180, 360, z, ov_micro
    if t < 22.4: return cover(t), 180, 360, 1.0 + 0.04 * in_out(seg(t, 16.8, 22.4)), ov_cover
    return town(t), 180, 330 + 20 * in_out(seg(t, 22.4, 25.2)), 1.04 + 0.04 * in_out(seg(t, 25.2, 31.0)) - 0.08 * out_cubic(seg(t, 31.0, 32.0)), ov_town

def overlay(out, t, fn):
    """간판·칩: 카메라 줌·흔들림과 무관하게 화면에 고정(줌으로 글자가 잘리지 않게)"""
    h = Image.new("RGB", (W, H), (255, 0, 255)); fn(h, t)
    key = (np.asarray(h) == (255, 0, 255)).all(-1); O = np.asarray(out).copy(); U = np.asarray(px.up(h))
    K = np.repeat(np.repeat(~key, S, 0), S, 1); O[K] = U[K]; return Image.fromarray(O)

BOUNDS = [(2.5, 2.8), (5.3, 5.6), (16.5, 16.8), (22.1, 22.4)]
def frame(t):
    im, cx, cy, z, ov = scene_at(t); out = px.cam(px.limit(im, 18), cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: nim, ncx, ncy, nz, _ = scene_at(b + 0.001); out = px.dissolve(out, px.cam(px.limit(nim, 18), ncx, ncy, nz), seg(t, a, b))
    out = px.shake(out, t, SHAKES); out = overlay(out, t, ov); return px.hud(out, t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD128", SFX, SILENT, only=[0.3, 2.0, 4.8, 7.0, 9.0, 12.9, 15.5, 18.5, 21.5, 23.6, 26.8, 29.5, 33.5])
    else: px.render_video(frame, T, OUT, "MD128", SFX, SILENT, bgm="stealth2"); print("done")
