"""MD111 이어도 해양과학기지 (픽셀 v2, 34초, 최전방 지도) → out/MD111/MD111.mp4 + contact.png
사용: python mil/px_md111.py [--preview]
흐름: 0초 해 질 녘 바다 위 철탑(간판 마라도에서 149km) → 물속으로 줌인한 단면: 섬이 아니라 수면 아래 4.6m 암초
→ 옆에서 본 전체 높이: 수심 40m 바닥 + 물 위 36m = 76m, 3,400t, 2003년 6월 → 태풍 속 무인 자동 관측, 위성으로 전송
→ 지도: 태풍이 육지에 닿기 8~12시간 전에 먼저 만남 → 마지막 대비 숫자 + 질문.
사실: 국립해양조사원(KHOA) 기지 소개, 서울신문(2004-08-05·2004-10-25·2011-12-30), 경기일보(2012-03-13), 파이낸셜뉴스(2026-06-11)에서 2곳 이상 일치한 값만.
기지 모양은 개략 그림(다리 4개 철탑 + 2층 갑판 + 헬기 착륙장 + 관측 돛대). 간판·칩은 카메라 뒤 고정층(overlay)에 그린다."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px
from px import (W, H, S, INK, NIGHT, STEEL, CREAM, GOLD, SEA, panel, screw, text, big, sign, tag, leader,
                seg, out_back, in_out, out_cubic, in_cubic, step, clamp, chip, dotted, star, oval_shadow, sprite)
FPS, T = 30, 34.0
OUT = "out/MD111"
DUSK = ((40, 30, 44), (92, 58, 60), (168, 96, 64))    # 해 질 녘 하늘(보랏빛 → 주황 띠)
RED = GOLD                                            # 기지 도장 줄·경고등(색 수를 줄이려고 금색 램프 공유)
DEEP = (INK, SEA[0], SEA[1])                          # 깊은 물(단면)
_YS, _XS = np.mgrid[0:H, 0:W]

def paste(im, spr, x, y): im.paste(spr, (int(x), int(y)), spr); return im

# ---------------- 기지(개략) ----------------
def station(im, cx, yw, yd, w, t, yb=None, storm=0.0):
    """옆에서 본 기지: 다리(yd→yb, 없으면 물 높이 yw까지) + X 버팀대 + 2층 갑판 + 헬기 착륙장 + 돛대(풍속계·접시 안테나).
    yw=수면 y, yd=갑판 아래 y, w=갑판 너비. 풍속계는 12fps 스텝으로 돈다(storm이 크면 빨리)."""
    d = ImageDraw.Draw(im); ts = step(t); hw = w / 2; yb_ = yb if yb is not None else yw + 6
    legs = [cx - hw * 0.78, cx - hw * 0.30, cx + hw * 0.30, cx + hw * 0.78]
    sp = (yb_ - yd) * 0.06   # 아래로 갈수록 살짝 벌어짐
    for k, lx in enumerate(legs):
        dx = -sp if k == 0 else sp if k == 3 else 0
        d.polygon([(lx - 4, yd), (lx + 4, yd), (lx + 4 + dx, yb_), (lx - 4 + dx, yb_)], fill=STEEL[1], outline=INK)
        d.line([lx - 3, yd + 1, lx - 3 + dx, yb_ - 1], fill=STEEL[2]); d.line([lx + 3, yd + 1, lx + 3 + dx, yb_ - 1], fill=STEEL[0])
    n = max(2, int((yb_ - yd) / 46))
    for i in range(n):  # X 버팀대(바깥 다리 사이)
        ya, yb2 = yd + (yb_ - yd) * i / n, yd + (yb_ - yd) * (i + 1) / n
        xa0, xa1 = legs[0] - sp * i / n, legs[3] + sp * i / n; xb0, xb1 = legs[0] - sp * (i + 1) / n, legs[3] + sp * (i + 1) / n
        d.line([xa0, ya, xb1, yb2], fill=STEEL[0], width=2); d.line([xa1, ya, xb0, yb2], fill=STEEL[0], width=2)
        d.line([xb0, yb2, xb1, yb2], fill=STEEL[1], width=2)
    # 갑판 2층
    h1 = w * 0.17; h2 = w * 0.14
    panel(d, [cx - hw, yd - h1, cx + hw, yd], STEEL, bevel=2)
    d.rectangle([cx - hw, yd - 6, cx + hw, yd - 3], fill=RED[1])
    for k in range(6):
        x = cx - hw + 10 + k * (w - 20) / 6; d.rectangle([x, yd - h1 + 6, x + w / 10, yd - h1 + 6 + h1 * 0.35], fill=SEA[0], outline=INK); d.point((x + 2, yd - h1 + 8), fill=SEA[2])
    panel(d, [cx - hw * 0.8, yd - h1 - h2, cx + hw * 0.5, yd - h1], CREAM, bevel=2)
    for k in range(4):
        x = cx - hw * 0.8 + 8 + k * w * 0.15; d.rectangle([x, yd - h1 - h2 + 6, x + w * 0.08, yd - h1 - 8], fill=SEA[0], outline=INK)
    # 헬기 착륙장(갑판 위 판) + H
    yh = yd - h1 - h2; d.polygon([(cx - hw * 0.95, yh), (cx + hw * 0.65, yh), (cx + hw * 0.6, yh - 6), (cx - hw * 0.9, yh - 6)], fill=STEEL[2], outline=INK)
    d.line([cx - hw * 0.9 + 2, yh - 5, cx + hw * 0.6 - 2, yh - 5], fill=GOLD[1])
    # 난간
    for x in range(int(cx - hw), int(cx + hw), 7): d.line([x, yd - h1, x, yd - h1 - 5], fill=STEEL[0])
    d.line([cx - hw, yd - h1 - 5, cx + hw * 0.5, yd - h1 - 5], fill=STEEL[2])
    # 돛대 + 풍속계 + 접시 안테나 + 경고등
    mx = cx + hw * 0.78; top = yh - w * 0.42
    d.rectangle([mx - 2, top, mx + 2, yd - h1], fill=STEEL[1], outline=INK)
    for yy in range(int(top) + 6, int(yd - h1), 10): d.line([mx - 4, yy, mx + 4, yy + 6], fill=STEEL[0])
    rate = 4 + 18 * storm; a = ts * rate
    for k in range(3):
        g = a + k * 2.094; d.line([mx, top - 6, mx + math.cos(g) * 9, top - 6 + math.sin(g) * 3], fill=CREAM[2], width=2)
    d.rectangle([mx - 2, top - 8, mx + 2, top - 4], fill=INK)
    dx_, dy_ = mx - w * 0.14, top + w * 0.1
    d.chord([dx_ - 12, dy_ - 12, dx_ + 12, dy_ + 12], 90, 270, fill=CREAM[1], outline=INK); d.line([dx_, dy_, dx_ - 16, dy_], fill=STEEL[2])
    d.line([dx_ + 1, dy_, mx - 2, dy_], fill=STEEL[1], width=2)
    if int(ts * 2) % 2: d.rectangle([mx - 2, top - 14, mx + 2, top - 10], fill=RED[2], outline=INK)
    return im

def foam(d, xs, yw, t):
    """다리가 물에 닿는 곳의 흰 거품(접지선 역할)"""
    for k, x in enumerate(xs):
        o = int(step(t) * 12 + k * 3) % 6
        d.line([x - 10 + o % 3, yw + 1, x + 10 - o % 3, yw + 1], fill=CREAM[2]); d.line([x - 6, yw + 3, x + 6 + o % 2, yw + 3], fill=SEA[2])

# ---------------- 배경·전경 ----------------
def sky_sea(hy, seed=3):
    """해 질 녘 하늘 3단 디더 + 구름 띠 + 수평선(섬 없음: 149km 먼바다) + 물"""
    im = px.canvas(DUSK[0]); d = ImageDraw.Draw(im)
    for y0, y1, c, dn in ((hy - 200, hy, DUSK[1], 0.3), (hy - 120, hy, DUSK[1], 0.75), (hy - 50, hy, DUSK[2], 0.4), (hy - 16, hy, DUSK[2], 0.8)):
        im = px.dither(im, [0, y0, W, y1], c, dn)
    d = ImageDraw.Draw(im); r = np.random.RandomState(seed)
    for _ in range(5):  # 길쭉한 구름(외곽선 + 아랫면 그림자)
        x, y, w_ = r.randint(-40, 300), r.randint(40, hy - 90), r.randint(70, 140)
        d.ellipse([x, y, x + w_, y + 14], fill=DUSK[1], outline=INK); d.line([x + 8, y + 3, x + w_ - 20, y + 3], fill=DUSK[2]); d.line([x + 10, y + 11, x + w_ - 8, y + 11], fill=DUSK[0])
    for _ in range(40): d.point((r.randint(0, W), r.randint(0, hy - 150)), fill=CREAM[0])
    d.rectangle([0, hy, W, H], fill=SEA[1]); d.line([0, hy, W, hy], fill=DUSK[2])
    im = px.dither(im, [0, hy + 1, W, hy + 30], DUSK[1], 0.25); im = px.dither(im, [0, hy + 30, W, H], SEA[0], 0.2)
    return im

def gulls(d, t, pts):
    for k, (x, y) in enumerate(pts):
        f = 3 if int(step(t) * 4 + k) % 2 else -1; x = x + step(t) * 6 % W
        d.line([x - 6, y + f, x, y], fill=INK, width=2); d.line([x, y, x + 6, y + f], fill=INK, width=2)

def buoy(im, x, y, t):
    bob = 2 * math.sin(step(t) * 3); s = sprite(20, 30, [(("r", (4, 8, 15, 26)), RED), (("r", (6, 0, 13, 8)), STEEL)], sh=3)
    im = paste(im, s, x, y + bob); d = ImageDraw.Draw(im); d.line([x, y + 26 + bob, x + 20, y + 26 + bob], fill=CREAM[2]); return im

def fg_rail(im, t):
    """전경: 관측선 갑판 난간과 큰 물마루가 화면 아래 가장자리를 크게 가림"""
    d = ImageDraw.Draw(im); rock = 3 * math.sin(t * 1.4)
    yb = 556 + rock
    d.polygon([(0, H), (0, yb + 10), (W, yb - 10), (W, H)], fill=NIGHT[1], outline=INK)       # 갑판 끝
    d.line([0, yb + 11, W, yb - 9], fill=NIGHT[2])
    for x in range(-4, W + 20, 36):
        y_ = yb + 10 - 20 * x / W
        d.rectangle([x, y_ - 64, x + 5, y_], fill=STEEL[1], outline=INK); d.line([x + 1, y_ - 63, x + 1, y_ - 1], fill=STEEL[2])
    d.line([0, yb - 54, W, yb - 74], fill=STEEL[2], width=4); d.line([0, yb - 50, W, yb - 70], fill=INK)
    d.line([0, yb - 28, W, yb - 48], fill=STEEL[1], width=2)
    # 밧줄 뭉치(소품)
    d.ellipse([270, yb - 24, 330, yb - 4], fill=GOLD[0], outline=INK); d.arc([276, yb - 22, 324, yb - 8], 180, 360, fill=GOLD[1])
    return im

# ---------------- 1) 0~5.2초: 바다 위 철탑, 마라도에서 149km ----------------
HY1, YW1 = 300, 432
def hook(t):
    im = sky_sea(HY1); d = ImageDraw.Draw(im)
    gulls(d, t, [(40, 170), (80, 190), (300, 150)])
    px.waves(d, HY1, t, speed=10)
    im = buoy(im, 50, 396, t); im = oval_shadow(im, 190, YW1 + 6, 140, 10, 0.5)
    im = station(im, 190, YW1, 330, 250, t); d = ImageDraw.Draw(im)
    foam(d, [190 - 125 * 0.78, 190 - 125 * 0.3, 190 + 125 * 0.3, 190 + 125 * 0.78], YW1, t)
    d.rectangle([0, YW1 + 4, W, YW1 + 5], fill=SEA[2])
    return fg_rail(im, t)

def ov_hook(o, t):
    ts = step(t); y = int(-8 * (1 - out_back(seg(ts, 0.0, 0.3))))
    s = sign(o, [14, 18 + y, 196, 118 + y], "마라도에서")
    if ts < 0.5: big(o, (105, 76 + y), "?", CREAM[0], scale=3)   # 처음엔 물음표 → 숫자 굴러감
    else:
        n = 149 if ts >= 1.2 else int(100 + 49 * seg(ts, 0.5, 1.2))
        bx = big(o, (88, 76 + y), f"{n}", GOLD[1] if ts >= 1.2 else CREAM[0], scale=3); text(s, (bx[2] + 4, bx[3] - 20), "km", INK, px.FB22)
    if ts >= 2.6: chip(o, (W - 14, 26), "이어도 해양과학기지", anchor="r")
    if ts >= 3.2: chip(o, (W - 14, 46), "남서쪽 먼바다", ramp=STEEL, anchor="r")

# ---------------- 2) 5.2~11초: 물속 단면 — 섬이 아니라 수면 아래 4.6m 암초 ----------------
YS2, PXM = 150, 10.5           # 수면 y, 1m = 10.5px
def seabed_y(x):
    """해저 윤곽: 왼쪽에 솟은 암초(정상 4.6m), 오른쪽은 수심 40m 바닥"""
    peak = YS2 + 4.6 * PXM; floor_ = YS2 + 40 * PXM
    u = abs(x - 96) / 150.0
    return min(floor_, peak + (floor_ - peak) * (u ** 1.3)) if x < 260 else floor_
def section(t, show_gauge=True):
    ts = step(t); im = px.canvas(DUSK[0]); im = px.dither(im, [0, 0, W, YS2], DUSK[1], 0.5); d = ImageDraw.Draw(im)
    d.rectangle([0, YS2, W, H], fill=SEA[1])
    for k, (y0, c, dn) in enumerate(((YS2 + 60, SEA[0], 0.3), (YS2 + 180, SEA[0], 0.7), (YS2 + 300, INK, 0.25))):
        im = px.dither(im, [0, y0, W, H], c, dn)
    d = ImageDraw.Draw(im)
    for x in range(0, W, 2):  # 물결 수면(30fps)
        yy = YS2 + int(2 * math.sin(x * 0.12 + t * 4)); d.line([x, yy, x + 1, yy], fill=CREAM[2]); d.point((x, yy + 2), fill=SEA[2])
    # 해저·암초 (3단: 기본 NIGHT[2], 그림자 디더, 위쪽 하이라이트)
    pts = [(0, H)] + [(x, seabed_y(x)) for x in range(0, W + 1, 6)] + [(W, H)]
    d.polygon(pts, fill=NIGHT[2], outline=INK)
    m = np.zeros((H, W), bool)
    for x in range(W): m[int(seabed_y(x)) + 10:, x] = True
    im = px.dither_mask(im, m, NIGHT[1], 0.55); im = px.dither_mask(im, m & (_YS > YS2 + 40 * PXM + 20), INK, 0.4); d = ImageDraw.Draw(im)
    for x in range(0, W, 3): d.point((x, seabed_y(x) + 1), fill=STEEL[2])
    # 해초·물고기(소품, 12fps)
    for x in (40, 150, 200, 300, 340):
        yb = seabed_y(x); sw = 2 * math.sin(ts * 3 + x)
        d.line([x, yb, x + sw, yb - 16], fill=GOLD[0], width=2); d.line([x + 3, yb, x + 3 - sw, yb - 11], fill=GOLD[0], width=2)
    for k in range(3):
        fx = (60 + k * 110 + ts * (14 + k * 5)) % (W + 40) - 20; fy = YS2 + 120 + k * 70
        d.polygon([(fx, fy), (fx + 12, fy - 4), (fx + 16, fy), (fx + 12, fy + 4)], fill=STEEL[2], outline=INK); d.polygon([(fx, fy), (fx - 5, fy - 4), (fx - 5, fy + 4)], fill=STEEL[1], outline=INK)
    # 기지 다리(오른쪽, 바닥 40m에 섬) — 갑판은 화면 위로 잘림
    im = station(im, 270, YS2, YS2 - 66, 150, t, yb=YS2 + 40 * PXM); d = ImageDraw.Draw(im)
    foam(d, [270 - 75 * 0.78, 270 - 75 * 0.3, 270 + 75 * 0.3, 270 + 75 * 0.78], YS2, t)
    # 암초 강조 + 4.6m 브래킷
    pk = (96, YS2 + 4.6 * PXM)
    if ts >= 6.0:
        d = ImageDraw.Draw(im); leader(d, [pk[0] + 20, pk[1] + 30, 150, 300]); tag(im, (150, 292), "물속 암초")
    if ts >= 8.0 and show_gauge:
        u = out_back(seg(ts, 8.0, 8.6)); yy = YS2 + (pk[1] - YS2) * min(1, u)
        d = ImageDraw.Draw(im); d.line([pk[0] - 40, YS2, pk[0] - 40, yy], fill=GOLD[2], width=2)
        for y_ in (YS2, yy): d.line([pk[0] - 46, y_, pk[0] - 34, y_], fill=GOLD[2], width=2)
        if 8.6 <= t < 8.75: star(d, pk[0], pk[1], 16, GOLD)
    if ts >= 9.0:
        d = ImageDraw.Draw(im); leader(d, [270 - 75 * 0.78 - 4, YS2 + 40 * PXM - 6, 200, 520]); tag(im, (196, 512), "수심 40m 바닥", anchor="r")
    # 수심 눈금(왼쪽 끝)
    for m_ in range(0, 41, 5):
        y_ = YS2 + m_ * PXM; d.line([0, y_, 6 if m_ % 10 else 10, y_], fill=CREAM[0])
    return im

def ov_section(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 5.4, 5.8)))
    if ts < 8.0:
        s = sign(o, [150, 18 + y, 346, 96 + y], "발밑을 잘라 보면"); text(s, (248, 56 + y), "섬이 아니다", INK, px.FB11, "mt")
    else:
        y = int(-150 + 150 * out_back(seg(ts, 8.0, 8.4)))
        s = sign(o, [150, 18 + y, 346, 118 + y], "가장 얕은 곳")
        n = 4.6 if ts >= 8.6 else 4.6 * seg(ts, 8.0, 8.6); bx = big(o, (212, 80 + y), f"{n:.1f}", GOLD[1], scale=2)
        text(s, (bx[2] + 4, bx[3] - 40), "m", INK, px.FB22); text(s, (bx[2] + 4, bx[3] - 16), "수면 아래", INK, px.FB11)

# ---------------- 3) 11~17초: 옆에서 본 전체 — 40m + 36m = 76m, 3,400t ----------------
YW3, K3 = 316, 6.2              # 수면 y, 1m = 6.2px → 바닥 y=564, 꼭대기 y≈93
def elevation(t):
    ts = step(t); im = sky_sea(YW3, seed=8); d = ImageDraw.Draw(im)
    yb = YW3 + 40 * K3; yt = YW3 - 36 * K3
    im = px.dither(im, [0, YW3 + 40, W, yb], SEA[0], 0.5); d = ImageDraw.Draw(im)
    d.rectangle([0, yb, W, H], fill=NIGHT[2], outline=INK); im = px.dither(im, [0, yb + 6, W, H], NIGHT[1], 0.6); d = ImageDraw.Draw(im)
    for x in range(0, W, 3): d.point((x, yb + 1), fill=STEEL[2])
    px.waves(d, YW3, t, speed=8)
    for x in range(0, W, 2): d.point((x, YW3), fill=CREAM[2])
    # 기지: 꼭대기(돛대 끝)가 yt가 되게 크기를 맞춤. station()에서 top = yh - w*0.42, yh = yd - h1 - h2
    w = 150; yd = yt + w * 0.42 + w * 0.31 + 14
    im = oval_shadow(im, 236, yb + 2, 90, 6, 0.7); im = station(im, 236, YW3, yd, w, t, yb=yb); d = ImageDraw.Draw(im)
    foam(d, [236 - 75 * 0.78, 236 - 75 * 0.3, 236 + 75 * 0.3, 236 + 75 * 0.78], YW3, t)
    # 높이 자(왼쪽): 물 아래 40m(먼저) → 물 위 36m
    gx = 132
    u1 = out_cubic(seg(ts, 11.4, 12.4)); u2 = out_cubic(seg(ts, 12.6, 13.6))
    if u1 > 0:
        d.rectangle([gx - 4, YW3, gx + 4, YW3 + (yb - YW3) * u1], fill=SEA[2], outline=INK)
        for m_ in range(0, int(40 * u1) + 1, 10): d.line([gx - 8, YW3 + m_ * K3, gx - 4, YW3 + m_ * K3], fill=CREAM[2])
    if u2 > 0:
        d.rectangle([gx - 4, YW3 - (YW3 - yt) * u2, gx + 4, YW3], fill=GOLD[1], outline=INK)
        for m_ in range(0, int(36 * u2) + 1, 10): d.line([gx - 8, YW3 - m_ * K3, gx - 4, YW3 - m_ * K3], fill=CREAM[2])
    if ts >= 12.4: tag(im, (gx - 10, YW3 + 120), "물 아래 40m", anchor="r", ramp=(SEA[0], SEA[2], CREAM[2]))
    if ts >= 13.6: tag(im, (gx - 10, YW3 - 120), "물 위 36m", anchor="r", ramp=GOLD)
    d = ImageDraw.Draw(im)
    if 13.6 <= t < 13.75: star(d, gx, yt, 18, GOLD)
    # 3,400t 도장(14.6초): 쾅 내려앉음(squash)
    if ts >= 14.6:
        k = out_back(seg(ts, 14.6, 14.85), 3.0); sc = 1.6 - 0.6 * k; sq = 0.8 if 14.6 <= ts < 14.77 else 1.0
        w_, h_ = int(112 * sc), int(40 * sc * sq); st = sprite(w_ + 2, h_ + 2, [(("r", (0, 0, w_, h_)), GOLD)], sh=3).rotate(-6, expand=True)
        im = paste(im, st, 72 - st.width // 2, 524 - st.height // 2); d = ImageDraw.Draw(im); text(d, (72, 516), "3,400t", INK, px.FB11, "mt")
        if 14.6 <= t < 14.75: star(d, 72, 524, 30, GOLD)
    return im

def ov_elev(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 11.0, 11.4)))
    s = sign(o, [14, 18 + y, 140, 112 + y], "전체 높이")
    n = 76 if ts >= 13.6 else int(40 * seg(ts, 11.4, 12.4) + 36 * seg(ts, 12.6, 13.6))
    bx = big(o, (66, 72 + y), f"{n}", GOLD[1] if ts >= 13.6 else CREAM[0], scale=2); text(s, (bx[2] + 3, bx[3] - 22), "m", INK, px.FB22)
    if ts >= 15.0: chip(o, (14, 124), "2003년 6월 설치")

# ---------------- 4) 17~24초: 태풍 속 무인 자동 관측 → 위성으로 ----------------
def typhoon(d, cx, cy, r, t, cols):
    """나선 팔 3개(30fps로 회전) + 눈"""
    for k in range(3):
        pts = [(cx + math.cos(a + t * 1.6 + k * 2.094) * r * (a / 5.5), cy + math.sin(a + t * 1.6 + k * 2.094) * r * (a / 5.5) * 0.55) for a in np.linspace(0.4, 5.5, 26)]
        d.line(pts, fill=cols[k % len(cols)], width=6 - k)
    d.ellipse([cx - 8, cy - 5, cx + 8, cy + 5], fill=INK)

HY4, YW4 = 290, 438
def storm(t):
    ts = step(t); im = sky_sea(HY4, seed=11); im = px.dither(im, [0, 0, W, HY4], NIGHT[1], 0.6); d = ImageDraw.Draw(im)
    typhoon(d, 260, 190, 150, t, (NIGHT[2], STEEL[1], CREAM[0]))
    # 위성(오른쪽 위) + 신호 점선(12fps)
    sx, sy = 300, 70
    d.rectangle([sx - 7, sy - 6, sx + 7, sy + 6], fill=GOLD[1], outline=INK); d.rectangle([sx - 30, sy - 4, sx - 9, sy + 4], fill=SEA[2], outline=INK); d.rectangle([sx + 9, sy - 4, sx + 30, sy + 4], fill=SEA[2], outline=INK)
    st = 0.6 + 0.4 * seg(ts, 17.0, 18.5)
    for k in range(int(st * 3)):  # 높은 물결(기지 뒤)
        y_ = HY4 + 20 + k * 22; d.line([(x, y_ + 6 * math.sin(x * 0.05 + t * 3 + k)) for x in range(0, W + 1, 8)], fill=SEA[2], width=2)
    px.waves(d, HY4, t, speed=26)
    im = oval_shadow(im, 180, YW4 + 6, 140, 10, 0.5); im = station(im, 180, YW4, 336, 250, t, storm=st); d = ImageDraw.Draw(im)
    foam(d, [180 - 125 * 0.78, 180 - 125 * 0.3, 180 + 125 * 0.3, 180 + 125 * 0.78], YW4, t)
    # 비(30fps 사선)
    r = np.random.RandomState(4)
    for _ in range(70):
        x, y = r.randint(0, W), r.randint(0, H); y = (y + t * 420) % H; x = (x - t * 160) % W
        d.line([x, y, x - 4, y + 10], fill=STEEL[2] if r.rand() < 0.5 else CREAM[0])
    # 관측 라벨: 바람·파도·기압·수온 (하나씩)
    mx = 180 + 125 * 0.78; top = 336 - 250 * 0.17 - 250 * 0.14 - 250 * 0.42
    labs = [(17.4, [mx + 6, top - 6, 300, top - 30], (316, top - 40), "바람"), (18.0, [120, YW4 + 10, 70, 470], (44, 470), "파도"),
            (18.6, [100, 300, 70, 250], (44, 240), "기압"), (19.2, [250, YW4 + 20, 290, 480], (316, 476), "수온")]
    for t0, ln, xy, s in labs:
        if ts >= t0: d = ImageDraw.Draw(im); leader(d, ln); tag(im, xy, s, anchor="r" if xy[0] > 200 else "l")
    if ts >= 20.4:  # 접시 안테나 → 위성 신호
        dx_, dy_ = mx - 250 * 0.14, top + 250 * 0.1; d = ImageDraw.Draw(im)
        dotted(d, [(dx_, dy_ - 10), (sx, sy + 8)], seg(ts, 20.4, 21.2), GOLD[2], 4, 3, -t * 30)
        if ts >= 21.2:
            for k in range(3):
                rr = 8 + ((ts * 24 + k * 8) % 24); d.arc([sx - rr, sy - rr, sx + rr, sy + rr], 200, 340, fill=GOLD[1])
    return fg_rail(im, t)

def ov_storm(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 17.0, 17.4)))
    if ts < 20.4:
        s = sign(o, [14, 18 + y, 196, 96 + y], "태풍이 지나는 길목"); text(s, (105, 56 + y), "사람 없이 자동 관측", INK, px.FB11, "mt")
    else:
        y = int(-150 + 150 * out_back(seg(ts, 20.4, 20.8)))
        s = sign(o, [14, 18 + y, 196, 96 + y], "관측 자료는"); text(s, (105, 56 + y), "위성으로 육지에", INK, px.FB11, "mt")

# ---------------- 5) 24~29.6초: 지도 — 육지에 닿기 8~12시간 전 ----------------
MAPC = ((24, 40, 34), (44, 66, 52), (80, 104, 74))   # 지도 위 육지
IE, JJ = (96, 520), (236, 372)                       # 이어도·제주(개략 위치)
def mapview(t):
    ts = step(t); im = px.canvas(SEA[0]); im = px.dither(im, [0, 0, W, H], SEA[1], 0.45); d = ImageDraw.Draw(im)
    for x in range(0, W, 40): d.line([x, 0, x, H], fill=SEA[1])
    for y in range(0, H, 40): d.line([0, y, W, y], fill=SEA[1])
    # 한반도 남부 해안(개략)·제주
    coast = [(60, -10), (70, 60), (40, 120), (90, 150), (80, 200), (130, 230), (150, 196), (190, 240), (240, 220), (280, 250), (330, 210), (370, 190), (370, -10)]
    d.polygon(coast, fill=MAPC[1], outline=INK); d.line(coast[:8], fill=MAPC[2]); im = px.dither(im, [40, 150, W, 250], MAPC[0], 0.35); d = ImageDraw.Draw(im)
    for k, (ix, iy) in enumerate(((110, 262), (200, 272), (300, 268), (60, 240))): d.ellipse([ix - 6 - k, iy - 3, ix + 6 + k, iy + 3], fill=MAPC[1], outline=INK)  # 남해 섬들
    d.ellipse([JJ[0] - 62, JJ[1] - 22, JJ[0] + 62, JJ[1] + 22], fill=MAPC[1], outline=INK); d.arc([JJ[0] - 58, JJ[1] - 18, JJ[0] + 50, JJ[1] + 14], 190, 300, fill=MAPC[2], width=2)
    im = px.dither(im, [JJ[0] - 50, JJ[1] + 4, JJ[0] + 60, JJ[1] + 22], MAPC[0], 0.5); d = ImageDraw.Draw(im)
    d.ellipse([JJ[0] - 8, JJ[1] - 6, JJ[0] + 8, JJ[1] + 4], fill=MAPC[2], outline=INK)  # 한라산
    d.ellipse([JJ[0] - 24, JJ[1] + 30, JJ[0] - 18, JJ[1] + 35], fill=MAPC[1], outline=INK)  # 마라도(점)
    # 소품: 나침반 장미(왼쪽 위)·축척 막대·지도 핀
    rx, ry = 52, 330; d.ellipse([rx - 22, ry - 22, rx + 22, ry + 22], outline=CREAM[0])
    d.polygon([(rx, ry - 26), (rx - 6, ry), (rx + 6, ry)], fill=CREAM[2], outline=INK); d.polygon([(rx, ry + 26), (rx - 6, ry), (rx + 6, ry)], fill=CREAM[0], outline=INK)
    d.polygon([(rx - 22, ry), (rx, ry - 5), (rx, ry + 5)], fill=CREAM[0], outline=INK); d.polygon([(rx + 22, ry), (rx, ry - 5), (rx, ry + 5)], fill=CREAM[0], outline=INK); text(d, (rx, ry - 42), "N", CREAM[2], px.FB11, "mt")
    for k in range(4): d.rectangle([220 + k * 26, 560, 246 + k * 26, 566], fill=CREAM[1] if k % 2 else INK, outline=INK)
    d.ellipse([JJ[0] + 40, JJ[1] - 52, JJ[0] + 52, JJ[1] - 40], fill=GOLD[1], outline=INK); d.line([JJ[0] + 46, JJ[1] - 40, JJ[0] + 46, JJ[1] - 26], fill=INK, width=2)
    # 이어도 기지 표시(작은 철탑 아이콘)
    d.rectangle([IE[0] - 6, IE[1] - 10, IE[0] + 6, IE[1] - 4], fill=CREAM[1], outline=INK); d.line([IE[0] - 5, IE[1] - 4, IE[0] - 7, IE[1] + 6], fill=STEEL[2], width=2); d.line([IE[0] + 5, IE[1] - 4, IE[0] + 7, IE[1] + 6], fill=STEEL[2], width=2)
    # 마라도→이어도 거리 점선
    dotted(d, [(JJ[0] - 15, JJ[1] + 24), IE], 1.0, CREAM[0], 3, 4)
    # 태풍: 남쪽에서 올라와 이어도(25.2초)를 지나 제주 쪽으로
    u = in_out(seg(ts, 24.2, 28.8)); p0, p1, p2 = (20, 700), IE, (250, 330)
    if u < 0.35: q = u / 0.35; cx, cy = p0[0] + (p1[0] - p0[0]) * q, p0[1] + (p1[1] - p0[1]) * q
    else: q = (u - 0.35) / 0.65; cx, cy = p1[0] + (p2[0] - p1[0]) * q, p1[1] + (p2[1] - p1[1]) * q
    typhoon(d, cx, cy, 70, t, (CREAM[0], STEEL[2], CREAM[2]))
    if 25.6 <= t < 25.8: star(d, IE[0], IE[1], 22, GOLD)
    if ts >= 25.8:  # 기지에서 육지로 알림(점선 흐름)
        dotted(d, [IE, (200, 236)], seg(ts, 25.8, 26.6), GOLD[1], 4, 3, -t * 30)
    d = ImageDraw.Draw(im); leader(d, [IE[0] + 8, IE[1] - 6, 160, 470]); tag(im, (160, 462), "이어도 기지")
    d = ImageDraw.Draw(im); leader(d, [JJ[0] + 50, JJ[1] + 10, 310, 420]); tag(im, (W - 8, 420), "제주", anchor="r")
    return im

def ov_map(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 24.0, 24.4)))
    s = sign(o, [150, 18 + y, 346, 118 + y], "육지에 닿기")
    bx = big(o, (226, 78 + y), "8~12", GOLD[1] if ts >= 25.6 else CREAM[0], scale=2); text(s, (bx[2] + 3, bx[3] - 26), "시간", INK, px.FB11); text(s, (bx[2] + 3, bx[3] - 13), "전", INK, px.FB11)
    chip(o, (14, 124 if ts < 24.4 else 124), "지도는 개략 그림", ramp=STEEL)

# ---------------- 6) 29.6~34초: 다시 바다 — 대비 숫자 ----------------
def ending(t):
    return hook(t)

def ov_end(o, t):
    ts = step(t); u = out_back(seg(ts, 29.8, 30.3)); yy = int(18 - 140 * (1 - u))
    s = sign(o, [14, yy, 346, yy + 96], "이어도는 섬이 아니다")
    bx = big(o, (96, yy + 60), "4.6", CREAM[0], scale=2); text(s, (bx[2] + 2, bx[3] - 18), "m 아래", INK, px.FB11)
    d_ = ImageDraw.Draw(o); d_.line([164, yy + 60, 196, yy + 60], fill=INK, width=3); d_.polygon([(160, yy + 60), (168, yy + 54), (168, yy + 66)], fill=INK); d_.polygon([(200, yy + 60), (192, yy + 54), (192, yy + 66)], fill=INK)
    bx = big(o, (250, yy + 60), "76", GOLD[1], scale=2); text(s, (bx[2] + 2, bx[3] - 18), "m 기지", INK, px.FB11)

# ---------------- 타임라인 ----------------
CAPS = [(0, 2.6, "바다 위 철탑, 그런데 발밑에 섬이 없다?", "섬이 없다"), (2.6, 5.2, "마라도에서 149km, 이어도 해양과학기지", "149km"),
        (5.2, 8.0, "이어도는 섬이 아니라 물속 암초다", "물속 암초"), (8.0, 11.0, "가장 얕은 곳도 수면 아래 4.6m", "4.6m"),
        (11.0, 14.6, "수심 40m 바닥부터 높이 76m 철탑", "76m"), (14.6, 17.0, "무게 3,400t, 2003년 6월에 세웠다", "3,400t"),
        (17.0, 20.4, "태풍이 지나는 길목에서 무인 자동 관측", "무인 자동 관측"), (20.4, 24.0, "바람·파도·수온 자료를 위성으로 보낸다", "위성"),
        (24.0, 26.8, "태풍이 육지에 닿기 8~12시간 전", "8~12시간 전"), (26.8, 29.6, "이곳이 먼저 태풍을 만나 알린다", "먼저"),
        (29.6, T, "태풍 뉴스 속 이어도, 섬인 줄 알았나요?", "섬인 줄")]
SHAKES = [(8.6, 2), (13.6, 2), (14.6, 3), (25.6, 2)]
SFX = [(0.0, "whoosh_soft"), (0.05, "pop_low")] + [(0.2 + i * 0.1, "tick") for i in range(10)] + [(1.2, "clank"), (2.6, "blip"), (3.2, "blip_soft"), (4.2, "whoosh_rise"), (5.2, "pop_low"), (5.4, "whoosh_soft"), (6.0, "pop_8bit")] + \
      [(8.0, "pop_low")] + [(8.05 + i * 0.1, "tick") for i in range(5)] + [(8.6, "hit_crunch"), (9.0, "pop_8bit"), (10.8, "whoosh_soft"), (11.0, "pop_low")] + \
      [(11.4 + i * 0.25, "tick") for i in range(4)] + [(12.4, "blip")] + [(12.6 + i * 0.25, "tick") for i in range(4)] + [(13.6, "clank"), (13.62, "coin_get"), (14.6, "hit_crunch"), (14.62, "boom"), (15.0, "blip")] + \
      [(16.8, "whoosh_soft"), (17.0, "pop_low"), (17.4, "radar_ping"), (18.0, "pop_8bit"), (18.6, "pop_8bit"), (19.2, "pop_8bit"), (20.4, "pop_low"), (20.6, "zap"), (21.2, "radar_ping"), (22.4, "radar_ping")] + \
      [(23.8, "whoosh_soft"), (24.0, "pop_low"), (25.6, "hit_crunch"), (25.8, "lock_beep"), (26.6, "blip"), (28.0, "blip_soft"), (29.4, "whoosh_soft"), (29.8, "pop_low"), (30.3, "jingle_up")]
SILENT = [(8.4, 8.6), (14.4, 14.6), (25.4, 25.6)]

ZIN = (4.2, 5.2)
def scene_at(t):
    if t < ZIN[0]:
        z = 1.0 + 0.08 * in_out(seg(t, 0, ZIN[0])); return hook(t), 190, 380, z, ov_hook
    if t < ZIN[1]:  # 다리가 물에 닿는 곳으로 파고듦(연속 줌 → 물속 단면)
        u = in_cubic(seg(t, ZIN[0], ZIN[1])); return hook(t), 190 + 40 * u, 380 + 52 * u, 1.08 + 2.4 * u, ov_hook
    if t < 11.0:
        z = 1.0 + 0.6 * (1 - out_cubic(seg(t, ZIN[1], ZIN[1] + 0.8))) + 0.1 * in_out(seg(t, 8.0, 9.0)) - 0.1 * in_out(seg(t, 10.2, 11.0))
        return section(t), 180 - 60 * in_out(seg(t, 8.0, 9.0)) * (1 - in_out(seg(t, 10.2, 11.0))), 320 - 80 * in_out(seg(t, 8.0, 9.0)) * (1 - in_out(seg(t, 10.2, 11.0))), z, ov_section
    if t < 17.0:
        z = 1.08 - 0.08 * out_cubic(seg(t, 11.0, 12.0)) + 0.06 * in_out(seg(t, 14.4, 16.8)); return elevation(t), 180, 330, z, ov_elev
    if t < 24.0:
        z = 1.1 - 0.1 * out_cubic(seg(t, 17.0, 18.0)) + 0.08 * in_out(seg(t, 20.4, 22.4)); return storm(t), 180, 260 - 60 * in_out(seg(t, 20.4, 22.4)), z, ov_storm
    if t < 29.6:
        z = 1.06 - 0.06 * out_cubic(seg(t, 24.0, 24.8)) + 0.05 * in_out(seg(t, 26.6, 29.4)); return mapview(t), 180, 330, z, ov_map
    z = 1.12 - 0.12 * out_cubic(seg(t, 29.6, 30.6)) + 0.04 * in_out(seg(t, 31.0, T)); return ending(t), 190, 380, z, ov_end

def overlay(out, t, fn):
    """간판·칩: 카메라 줌·흔들림과 무관하게 화면에 고정(줌으로 글자가 잘리지 않게)"""
    h = Image.new("RGB", (W, H), (255, 0, 255)); fn(h, t)
    key = (np.asarray(h) == (255, 0, 255)).all(-1); O = np.asarray(out).copy(); U = np.asarray(px.up(h))
    K = np.repeat(np.repeat(~key, S, 0), S, 1); O[K] = U[K]; return Image.fromarray(O)

BOUNDS = [(4.9, 5.2), (10.7, 11.0), (16.7, 17.0), (23.7, 24.0), (29.3, 29.6)]
def frame(t):
    im, cx, cy, z, ov = scene_at(t); out = px.cam(im, cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: nim, ncx, ncy, nz, _ = scene_at(b + 0.001); out = px.dissolve(out, px.cam(nim, ncx, ncy, nz), seg(t, a, b))
    out = px.shake(out, t, SHAKES); out = overlay(out, t, ov); return px.hud(out, t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD111", SFX, SILENT, only=[0, 2, 4.8, 5, 7, 9.5, 13, 15.5, 19.5, 22, 26.5, 31, 33.9])
    else: px.render_video(frame, T, OUT, "MD111", SFX, SILENT, bgm="stealth2"); print("done")
