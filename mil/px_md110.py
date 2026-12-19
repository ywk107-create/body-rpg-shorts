"""MD110 1951 지평리 전투 (그날의 기록, 픽셀 v2, 35초) → out/MD110/MD110.mp4 + contact.png
사용: python mil/px_md110.py [--preview]
흐름: 0초 밤 분지 마을, 둘레 능선에 불빛이 하나씩 + 간판(사흘) → 상황판 지도: 미 23연대·프랑스대대·한국군, 사방에서 다가오는 화살표,
마을을 둥글게 감싼 원형 진지 → 진지로 줌인 → 참호 단면(조명탄·포탄) → 지도: 2월 15일 기병연대 전차가 포위를 뚫고, 중공군은 북으로
→ 새벽 분지(첫 전술적 성공·전환점) → 기념관·추모비 + 대비 숫자 한 줄. 그날의 기록이라 게임 효과음·점수 연출 없음, 차분한 배경음.
사실: 한국민족문화대백과(지평리전투)·국가보훈부(영문 Key Battles·French Battalion)·뉴시스(2025-11-30)·주한미군(DVIDS 2026-02-10)·
아시아경제(2020-03-31)·보안뉴스(2017-07-22) 중 2곳 이상. 병력·사상자 수, 방어선 길이는 출처마다 달라 뺌.
부대 상징·깃발은 그리지 않는다(사람·전차는 실루엣, 지도는 개략). 카메라·불빛 30fps, 물체 12fps 스텝."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px
from px import (W, H, S, INK, NIGHT, STEEL, CREAM, GOLD, OLIVE, panel, screw, text, big, sign, tag, leader,
                seg, out_back, in_out, out_cubic, in_cubic, step, clamp, chip, dotted, burst, draw_parts, smoke, star, oval_shadow, sprite)
FPS, T = 30, 35.0
OUT = "out/MD110"
SKY = (INK, (16, 20, 32), (32, 38, 56))           # 밤하늘
HILL = ((20, 24, 22), (36, 42, 36), (58, 66, 54))   # 능선
EARTH = ((40, 30, 22), (70, 54, 38), (104, 84, 60)) # 흙·모래주머니
RED = ((110, 26, 22), (190, 44, 34), (236, 96, 72))
PAPER = ((120, 112, 86), (170, 160, 124), (206, 196, 160))  # 상황판 지도
_YS, _XS = np.mgrid[0:H, 0:W]

def paste(im, spr, x, y): im.paste(spr, (int(x), int(y)), spr); return im

# ---------------- 1) 분지 마을 (밤/새벽) ----------------
RIDGE_B = [(0, 250), (40, 214), (90, 230), (140, 196), (200, 222), (250, 190), (300, 216), (360, 200), (360, 330), (0, 330)]
RIDGE_M = [(0, 300), (60, 270), (120, 292), (180, 262), (240, 290), (300, 266), (360, 286), (360, 380), (0, 380)]
FIRES = [(40, 222), (95, 232), (140, 202), (205, 224), (250, 196), (305, 218), (345, 206), (20, 290), (70, 276), (180, 268), (290, 272), (340, 284)]
def basin(t, dawn=False):
    im = px.canvas(SKY[1]); im = px.dither(im, [0, 0, W, 120], SKY[0], 0.5)
    if dawn: im = px.dither(im, [0, 140, W, 260], GOLD[0], 0.25); im = px.dither(im, [0, 190, W, 260], CREAM[0], 0.2)
    else: im = px.dither(im, [0, 150, W, 260], SKY[2], 0.3)
    d = ImageDraw.Draw(im); r_ = np.random.RandomState(3)
    if not dawn:
        for _ in range(50): d.point((r_.randint(0, W), r_.randint(0, 170)), fill=CREAM[0])
    d.polygon(RIDGE_B, fill=HILL[0], outline=INK); d.line(RIDGE_B[:8], fill=HILL[1])
    d.polygon(RIDGE_M, fill=HILL[1], outline=INK); d.line(RIDGE_M[:7], fill=HILL[2])
    im = px.dither(im, [0, 300, W, 380], HILL[0], 0.3); d = ImageDraw.Draw(im)
    d.rectangle([0, 370, W, H], fill=EARTH[0]); im = px.dither(im, [0, 370, W, 420], HILL[1], 0.5); d = ImageDraw.Draw(im)
    # 마을: 지붕 낮은 집들(중경)
    for i, (x, y, w_) in enumerate(((70, 372, 46), (128, 366, 54), (196, 374, 44), (250, 364, 58), (160, 390, 50), (230, 396, 46), (96, 398, 40))):
        hs = sprite(w_ + 8, 34, [(("r", (4, 14, w_ + 2, 33)), EARTH), ([(0, 16), (w_ // 2 + 4, 0), (w_ + 7, 16)], HILL if dawn else (INK, HILL[1], HILL[2]))], sh=3)
        im = paste(im, hs, x - w_ // 2, y - 30); d = ImageDraw.Draw(im)
        if not dawn and i % 2 == 0: d.rectangle([x - 4, y - 10, x + 2, y - 5], fill=GOLD[0])
    # 둘레 능선 불빛(밤, 12fps로 하나씩, 30fps 깜박)
    if not dawn:
        n = int(clamp(seg(step(t), 0.2, 2.2)) * len(FIRES))
        for k, (x, y) in enumerate(FIRES[:n]):
            f = 2 + int(1.5 * (1 + math.sin(t * 11 + k * 1.7))); d.rectangle([x - f, y - f, x + f, y + 1], fill=RED[1] if k % 2 else GOLD[1]); d.point((x, y - f), fill=GOLD[2])
    else:
        im = smoke(im, [(-1, 110 + k * 60, 300 - k * 10, 6, 30, 4, -60, 40) for k in range(4)], 1.0 + (t % 10) * 0.05, HILL[2])
    return im

def fg_trench(im, t, dawn=False):
    """전경: 화면 아래를 가로지르는 모래주머니 벽 + 왼쪽에 크게 잘린 병사 뒷모습(실루엣, 표식 없음)"""
    d = ImageDraw.Draw(im); y = 520
    for row in range(3):
        for k in range(-1, 9):
            x = k * 46 + (row % 2) * 23; yy = y + row * 22
            sb = sprite(50, 26, [(("e", (0, 0, 48, 24)), EARTH)], sh=4); im = paste(im, sb, x, yy)
    sx, sy = 10, 380   # 병사 실루엣(철모·어깨)
    sol = sprite(150, 230, [(("e", (40, 0, 120, 56)), (INK, HILL[1], HILL[2])), ([(8, 230), (20, 80), (60, 52), (110, 52), (146, 86), (150, 230)], (INK, HILL[0], HILL[1]))], sh=6)
    im = paste(im, sol, sx - 40, sy); d = ImageDraw.Draw(im)
    if not dawn: d.line([sx + 90, sy + 120, sx + 210, sy + 70], fill=STEEL[1], width=4); d.line([sx + 90, sy + 122, sx + 210, sy + 72], fill=INK)
    return im

def flare(im, t, t0, x0, y0):
    """조명탄: 천천히 내려오며 흔들림(30fps), 둘레를 금빛 디더로 밝힘"""
    u = t - t0
    if u < 0 or u > 6: return im
    x = x0 + 10 * math.sin(u * 1.8); y = y0 + u * 14
    im = px.dither_mask(im, ((_XS - x) ** 2 + (_YS - y) ** 2 < 90 ** 2) & (_YS < 380), GOLD[0], 0.18 * (1 - u / 6) + 0.05)
    d = ImageDraw.Draw(im); d.line([x, y - 18, x, y - 4], fill=STEEL[2]); d.chord([x - 8, y - 26, x + 8, y - 12], 180, 360, fill=CREAM[1], outline=INK)
    star(d, x, y, 5 + (int(t * 30) % 2), (GOLD[1], GOLD[2], CREAM[2])); return im

def hook(t):
    im = basin(t); im = flare(im, t, 1.2, 250, 60); return fg_trench(im, t)

def ov_hook(o, t):
    ts = step(t); y = int(-6 * (1 - out_back(seg(ts, 0.0, 0.3))))
    s = sign(o, [70, 14 + y, 290, 120 + y], "사방이 포위된 마을")
    if ts < 1.6: big(o, (180, 80 + y), "?", CREAM[0], scale=3)
    else: big(o, (180, 80 + y), "사흘", GOLD[1], scale=2)
    if ts >= 2.8: chip(o, (W - 14, 128), "1951년 2월 13~15일", ramp=STEEL, anchor="r")

# ---------------- 2) 상황판 지도 ----------------
C = (180, 330); RING = 92
def board_bg():
    im = px.canvas(NIGHT[0]); im = px.dither(im, [0, 0, W, H], NIGHT[1], 0.4); d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 18, 130, 342, 560
    d.rectangle([x0 + 5, y0 + 6, x1 + 5, y1 + 6], fill=INK); panel(d, [x0 - 6, y0 - 6, x1 + 6, y1 + 6], (INK, EARTH[1], EARTH[2]), bevel=2)
    panel(d, [x0, y0, x1, y1], PAPER, bevel=2)
    for sx, sy in ((x0 + 4, y0 + 4), (x1 - 4, y0 + 4), (x0 + 4, y1 - 4), (x1 - 4, y1 - 4)): screw(d, sx, sy)
    for cx, cy, n in ((70, 200, 4), (300, 210, 5), (60, 470, 4), (300, 470, 4), (180, 170, 3), (190, 520, 3)):  # 둘레 산 등고선
        for k in range(n): rx, ry = 14 + k * 11, 10 + k * 8; d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=OLIVE[0] if k % 2 else OLIVE[1])
    d.line([(180, 560), (176, 420), (180, 330), (190, 240), (200, 130)], fill=PAPER[0], width=3)      # 남북 길
    d.line([(18, 340), (110, 334), (180, 330), (260, 326), (342, 318)], fill=PAPER[0], width=3)       # 동서 길
    for x, y in ((170, 320), (184, 324), (176, 338), (192, 336), (164, 334)): d.rectangle([x - 3, y - 3, x + 3, y + 3], fill=EARTH[1], outline=INK)  # 마을
    text(d, (180, 346), "지평리", INK, px.FB11, "mt")
    d.polygon([(318, 150), (324, 138), (330, 150)], fill=INK); text(d, (324, 152), "N", INK, px.F11, "mt")
    return im
BOARD = board_bg()
DIRS = [-90, -45, 0, 45, 90, 135, 180, 225]
def arrow(d, ang, r0, r1, c=RED):
    a = math.radians(ang); ux, uy = math.cos(a), math.sin(a); x0, y0 = C[0] + ux * r0, C[1] + uy * r0; x1, y1 = C[0] + ux * r1, C[1] + uy * r1
    vx, vy = -uy, ux; d.line([x0, y0, x1, y1], fill=c[1], width=5); d.line([x0, y0, x1, y1], fill=c[2], width=1)
    d.polygon([(x1 - ux * 2 + vx * 8, y1 - uy * 2 + vy * 8), (x1 + ux * 12, y1 + uy * 12), (x1 - ux * 2 - vx * 8, y1 - uy * 2 - vy * 8)], fill=c[1], outline=INK)

def tank(d, x, y):
    d.rectangle([x - 9, y - 3, x + 9, y + 4], fill=OLIVE[1], outline=INK); d.rectangle([x - 4, y - 7, x + 4, y - 3], fill=OLIVE[2], outline=INK); d.line([x, y - 5, x, y - 15], fill=INK, width=2)

def mapscene(t, phase):
    im = BOARD.copy(); d = ImageDraw.Draw(im); ts = step(t)
    if phase == 1:
        if ts >= 5.8:  # 지키는 쪽 명판(지시선)
            leader(d, [176, 330, 100, 250]); tag(im, (30, 236), "미 23연대")
            d = ImageDraw.Draw(im)
        if ts >= 6.4: leader(d, [186, 334, 270, 260]); tag(im, (334, 246), "프랑스대대", anchor="r"); d = ImageDraw.Draw(im)
        if ts >= 7.0: leader(d, [180, 340, 150, 500]); tag(im, (40, 500), "한국군도 함께"); d = ImageDraw.Draw(im)
        for k, ang in enumerate(DIRS):  # 사방에서 다가오는 화살표(12fps로 하나씩)
            t0 = 8.0 + k * 0.22
            if ts >= t0: u = out_back(seg(ts, t0, t0 + 0.4)); arrow(d, ang, 160 - 14 * u, 136 - 30 * u)
        if ts >= 10.6:  # 원형 진지가 그려짐
            u = in_out(seg(ts, 10.6, 11.6)); pts = [(C[0] + math.cos(math.radians(-90 + 360 * i / 60)) * RING, C[1] + math.sin(math.radians(-90 + 360 * i / 60)) * RING) for i in range(61)]
            dotted(d, pts, u, GOLD[1], 4, 2); dotted(d, [(x + 1, y + 1) for x, y in pts], u, INK, 4, 2)
            if ts >= 11.6: leader(d, [C[0] + RING * 0.7, C[1] + RING * 0.7, 300, 520]); tag(im, (334, 520), "원형 진지", ramp=GOLD, anchor="r")
    else:
        pts = [(C[0] + math.cos(math.radians(-90 + 6 * i)) * RING, C[1] + math.sin(math.radians(-90 + 6 * i)) * RING) for i in range(61)]
        dotted(d, pts, 1.0, GOLD[1], 4, 2)
        ret = seg(ts, 18.8, 20.4)  # 북으로 물러남
        for k, ang in enumerate(DIRS):
            if ret <= 0: arrow(d, ang, 146, 106)
            else:
                a_ = -90; base = 110 + 160 * in_cubic(ret); off = math.radians(ang)
                bx, by = C[0] + math.cos(off) * 120, C[1] + math.sin(off) * 120 - 220 * in_cubic(ret)
                if by > 120: d.line([bx, by + 26, bx, by], fill=RED[1], width=5); d.polygon([(bx - 8, by + 2), (bx, by - 12), (bx + 8, by + 2)], fill=RED[1], outline=INK)
        u = in_out(seg(ts, 16.2, 18.2))  # 남쪽에서 올라오는 전차 행렬(12fps)
        road = [(180, 560), (176, 420), (180, 330)]
        for k in range(5):
            q = u - k * 0.06
            if q > 0: x, y, _ = px.point_on(road, q * 0.85); tank(d, x, y)
        if ts >= 16.2: dotted(d, road, u * 0.85, GOLD[2], 3, 3, -t * 20)
        if ts >= 17.0: leader(d, [176, 470, 260, 470]); tag(im, (334, 462), "기병연대 전차", ramp=GOLD, anchor="r")
        if 18.2 <= t < 18.4: star(d, 178, 420, 20, GOLD)
    return im

def ov_map1(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 5.4, 5.8)))
    if ts < 8.0: s = sign(o, [14, 14 + y, 346, 96 + y], "누가 지켰나"); text(s, (180, 54 + y), "미군·프랑스군·한국군", INK, px.FB11, "mt")
    elif ts < 10.6:
        y = int(-150 + 150 * out_back(seg(ts, 8.0, 8.4))); s = sign(o, [70, 14 + y, 290, 116 + y], "다가온 중공군")
        bx = big(o, (160, 76 + y), "4배", RED[1], scale=2); text(s, (bx[2] + 4, bx[3] - 16), "이상", INK, px.FB11)
    else:
        y = int(-150 + 150 * out_back(seg(ts, 10.6, 11.0))); s = sign(o, [14, 14 + y, 346, 96 + y], "마을을 둥글게"); text(s, (180, 54 + y), "사방을 막는 원형 진지", INK, px.FB11, "mt")
def ov_map2(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 16.0, 16.4)))
    s = sign(o, [70, 14 + y, 290, 116 + y], "포위가 풀린 날"); big(o, (180, 76 + y), "2월 15일", GOLD[1], scale=2)

# ---------------- 3) 참호 단면 (13.2~16초) ----------------
HIT = 14.8
PARTS = burst(7, HIT, 40, 300, 318, 120, -90, 70, g=160, life=1.0)
def trench(t):
    im = px.canvas(SKY[1]); im = px.dither(im, [0, 0, W, 160], SKY[0], 0.5); d = ImageDraw.Draw(im)
    d.polygon([(0, 300), (80, 250), (170, 280), (260, 240), (360, 270), (360, 320), (0, 320)], fill=HILL[0], outline=INK)
    im = flare(im, t, 12.8, 120, 40); d = ImageDraw.Draw(im)
    gy = 320; d.rectangle([0, gy, W, H], fill=EARTH[1]); d.line([0, gy, W, gy], fill=EARTH[2])
    for k, y in enumerate(range(gy + 40, H, 50)): im = px.dither(im, [0, y, W, y + 24], EARTH[0], 0.5)   # 흙 층
    d = ImageDraw.Draw(im)
    tx0, tx1, ty = 90, 270, 470
    d.polygon([(tx0, gy), (tx1, gy), (tx1 - 10, ty), (tx0 + 10, ty)], fill=NIGHT[0], outline=INK)       # 참호(단면)
    d.line([tx0 + 1, gy + 1, tx0 + 11, ty - 1], fill=EARTH[0], width=3); d.line([tx1 - 1, gy + 1, tx1 - 11, ty - 1], fill=EARTH[0], width=3)
    for k in range(5):  # 바닥 널빤지
        d.rectangle([tx0 + 14 + k * 32, ty - 8, tx0 + 40 + k * 32, ty - 2], fill=EARTH[2], outline=INK)
    for side, xs in ((0, range(tx0 - 70, tx0 + 6, 24)), (1, range(tx1 - 6, tx1 + 70, 24))):  # 모래주머니
        for r in range(2):
            for x in xs:
                sb = sprite(28, 16, [(("e", (0, 0, 26, 14)), EARTH)], sh=3); im = paste(im, sb, x + (r % 2) * 10, gy - 14 - r * 11)
    d = ImageDraw.Draw(im); ts = step(t)
    for k, x in enumerate((140, 210)):  # 참호 속 병사 실루엣(12fps로 고개를 숙임)
        duck = 10 if HIT - 0.1 <= ts < HIT + 0.6 else 0
        sp = sprite(52, 110, [(("e", (10, 0, 44, 26)), (INK, HILL[1], HILL[2])), ([(2, 110), (8, 30), (24, 22), (32, 22), (48, 34), (50, 110)], (INK, HILL[0], HILL[1]))], sh=4)
        im = paste(im, sp, x - 26, gy - 54 + duck); d = ImageDraw.Draw(im)
        if not duck: d.line([x + 8, gy - 30, x + 64, gy - 42], fill=STEEL[1], width=3)
    if ts >= HIT:  # 진지 앞에 떨어진 포탄
        im = smoke(im, [(HIT, 300, 314, 8, 40, 6, -40, 1.6), (HIT + 0.1, 320, 316, 6, 30, 10, -50, 1.4)], t, HILL[2])
        d = ImageDraw.Draw(im); draw_parts(d, PARTS, t, EARTH)
        if HIT <= t < HIT + 0.12: star(d, 300, 316, 30, GOLD)
    if ts >= 13.8:
        leader(d, [180, 400, 300, 400], GOLD[1]); tag(im, (340, 392), "참호", anchor="r"); d = ImageDraw.Draw(im)
        leader(d, [60, gy - 20, 40, 240]); tag(im, (16, 226), "모래주머니")
    return im

def ov_trench(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 13.2, 13.6)))
    s = sign(o, [14, 14 + y, 346, 96 + y], "진지 속, 사흘 밤낮"); text(s, (180, 54 + y), "밤마다 조명탄 아래에서", INK, px.FB11, "mt")

# ---------------- 4) 새벽 (21.4~27초) ----------------
def dawnscene(t):
    im = basin(t, dawn=True); return fg_trench(im, t, dawn=True)
def ov_dawn(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 21.4, 21.8)))
    if ts < 24.2:
        s = sign(o, [14, 14 + y, 346, 96 + y], "중공군에 맞서 미군이 거둔"); text(s, (180, 54 + y), "첫 전술적 성공", INK, px.FB11, "mt")
    else:
        y = int(-150 + 150 * out_back(seg(ts, 24.2, 24.6))); s = sign(o, [14, 14 + y, 346, 96 + y], "그 뒤"); text(s, (180, 54 + y), "전쟁의 흐름을 바꾼 전환점", INK, px.FB11, "mt")

# ---------------- 5) 기념관·추모비 (27~35초) ----------------
def memorial(t):
    im = px.canvas(SKY[1]); im = px.dither(im, [0, 0, W, 140], SKY[0], 0.5); im = px.dither(im, [0, 200, W, 330], GOLD[0], 0.2); d = ImageDraw.Draw(im)
    d.polygon([(0, 300), (70, 262), (150, 290), (240, 256), (360, 284), (360, 340), (0, 340)], fill=HILL[0], outline=INK)
    d.rectangle([0, 340, W, H], fill=HILL[1]); im = px.dither(im, [0, 340, W, 380], HILL[0], 0.5); d = ImageDraw.Draw(im)
    hall = sprite(200, 90, [(("r", (0, 26, 198, 88)), (STEEL[0], STEEL[1], STEEL[2])), ([(0, 28), (20, 6), (178, 6), (198, 28)], (INK, HILL[1], HILL[2]))], sh=5)
    im = paste(im, hall, 140, 262); d = ImageDraw.Draw(im)
    for x in range(156, 330, 26): d.rectangle([x, 300, x + 12, 330], fill=GOLD[0] if int(t * 2) % 7 else GOLD[1], outline=INK)   # 창 불빛
    im = oval_shadow(im, 92, 470, 60, 8, 0.6)
    mon = sprite(60, 190, [([(8, 189), (16, 10), (30, 0), (44, 10), (52, 189)], (STEEL[0], CREAM[0], CREAM[1])), (("r", (0, 170, 59, 189)), STEEL)], sh=5)
    im = paste(im, mon, 62, 284); d = ImageDraw.Draw(im)
    ts = step(t)
    for k in range(int(seg(ts, 28.0, 30.0) * 7)):  # 놓이는 흰 꽃(12fps로 하나씩)
        x = 60 + k * 9; d.ellipse([x, 462, x + 7, 469], fill=CREAM[2], outline=INK); d.point((x + 3, 465), fill=GOLD[1])
    for k in range(6):  # 전경: 크게 잘린 소나무 가지
        x = 300 + k * 12; d.polygon([(W, 380 + k * 18), (x - 30, 400 + k * 18), (W, 410 + k * 18)], fill=OLIVE[0] if k % 2 else HILL[2], outline=INK)
    d.line([W, 370, 260, 470], fill=EARTH[0], width=6)
    if ts >= 28.4: leader(d, [92, 300, 40, 230]); tag(im, (16, 214), "추모비"); d = ImageDraw.Draw(im); leader(d, [240, 280, 270, 230]); tag(im, (344, 214), "전투 기념관", anchor="r")
    return im

def ov_mem(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 27.0, 27.4)))
    s = sign(o, [14, 14 + y, 346, 96 + y], "경기 양평 지평리, 지금"); text(s, (180, 54 + y), "그날을 기억하는 자리", INK, px.FB11, "mt")
    if ts >= 30.4:
        u = out_back(seg(ts, 30.4, 30.9)); yy = int(520 + 60 * (1 - u))
        s2 = sign(o, [14, yy, 346, yy + 46], None, chains=False); text(s2, (180, yy + 16), "1951. 2. 13 ~ 15, 포위 속 사흘", INK, px.FB11, "mt")

# ---------------- 타임라인 ----------------
CAPS = [(0, 2.6, "사방이 포위된 마을, 사흘을 버텼다", "사흘"), (2.6, 5.4, "1951년 2월 13일, 경기 양평 지평리", "2월 13일"),
        (5.4, 8.0, "미 23연대와 프랑스대대, 한국군도 함께", "프랑스대대"), (8.0, 10.6, "4배 이상의 중공군이 사방을 에워쌌다", "사방"),
        (10.6, 13.2, "마을을 둥글게 감싼 원형 진지", "원형 진지"), (13.2, 16.0, "사흘 밤낮, 진지를 지켜냈다", "사흘 밤낮"),
        (16.0, 18.8, "2월 15일, 기병연대 전차가 포위를 뚫었다", "2월 15일"), (18.8, 21.4, "중공군은 북으로 물러났다", "북으로"),
        (21.4, 24.2, "중공군에 맞서 미군이 거둔 첫 전술적 성공", "첫"), (24.2, 27.0, "전쟁의 흐름을 바꾼 전환점이 됐다", "전환점"),
        (27.0, 30.4, "지금 그 자리엔 기념관이 서 있다", "기념관"), (30.4, 32.8, "사흘을 버틴 모든 이를 기억합니다", "기억"),
        (32.8, T, "지평리 전투, 들어본 적 있나요?", "지평리 전투")]
SHAKES = [(HIT, 2)]
SFX = [(0.0, "whoosh_soft")] + [(0.2 + k * 0.17, "tick") for k in range(12)] + [(1.2, "whoosh_rise"), (1.6, "blip_soft"), (2.8, "blip_soft"), (5.2, "whoosh_soft"), (5.4, "pop_low")] + \
      [(5.8, "blip_soft"), (6.4, "blip_soft"), (7.0, "blip_soft")] + [(8.0 + k * 0.22, "tick") for k in range(8)] + [(10.6, "whoosh_soft"), (11.6, "blip_soft"), (12.0, "whoosh_rise")] + \
      [(12.8, "whoosh_rise"), (13.8, "blip_soft"), (HIT, "boom"), (15.8, "whoosh_soft")] + [(16.2 + k * 0.4, "clank") for k in range(5)] + [(18.2, "blip_soft"), (18.8, "whoosh_soft")] + \
      [(21.2, "whoosh_soft"), (21.4, "blip_soft"), (24.2, "blip_soft"), (26.8, "whoosh_soft"), (28.4, "blip_soft"), (30.4, "blip_soft")]
SILENT = [(HIT - 0.2, HIT)]

ZIN = (12.0, 13.2)
def scene_at(t):
    if t < 5.4:
        z = 1.0 + 0.06 * in_out(seg(t, 0, 5.4)); return hook(t), 180, 330 - 20 * in_out(seg(t, 0, 5.4)), z, ov_hook
    if t < ZIN[0]:
        z = 1.04 - 0.04 * out_cubic(seg(t, 5.4, 6.2)) + 0.04 * in_out(seg(t, 8.0, 10.6)); return mapscene(t, 1), 180, 340, z, ov_map1
    if t < ZIN[1]:  # 원형 진지의 남쪽 가장자리로 파고듦(연속 줌) — 지도·화살표가 화면을 채움
        u = in_cubic(seg(t, ZIN[0], ZIN[1])); ex, ey = C[0], C[1] + RING
        return mapscene(t, 1), 180 + (ex - 180) * u, 340 + (ey - 340) * u, 1.04 + 4.2 * u, ov_map1
    if t < 16.0:
        z = 1 + 0.8 * (1 - out_cubic(seg(t, ZIN[1], ZIN[1] + 0.7))) + 0.04 * seg(t, 14.0, 16.0); return trench(t), 180, 340, z, ov_trench
    if t < 21.4:
        z = 1.05 - 0.05 * out_cubic(seg(t, 16.0, 16.8)) + 0.05 * in_out(seg(t, 18.8, 21.4)); return mapscene(t, 2), 180, 360 - 30 * in_out(seg(t, 18.8, 21.4)), z, ov_map2
    if t < 27.0:
        z = 1.08 - 0.06 * in_out(seg(t, 21.4, 27.0)); return dawnscene(t), 180, 300, z, ov_dawn
    z = 1.0 + 0.05 * in_out(seg(t, 27.0, T)); return memorial(t), 180 - 40 * in_out(seg(t, 27.0, T)), 340, z, ov_mem

def overlay(out, t, fn):
    """간판·칩: 카메라 줌·흔들림과 무관하게 화면에 고정(줌으로 글자가 잘리지 않게)"""
    h = Image.new("RGB", (W, H), (255, 0, 255)); fn(h, t)
    key = (np.asarray(h) == (255, 0, 255)).all(-1); O = np.asarray(out).copy(); U = np.asarray(px.up(h))
    K = np.repeat(np.repeat(~key, S, 0), S, 1); O[K] = U[K]; return Image.fromarray(O)

BOUNDS = [(5.1, 5.4), (12.9, 13.2), (15.7, 16.0), (21.1, 21.4), (26.6, 27.0)]
def frame(t):
    im, cx, cy, z, ov = scene_at(t); out = px.cam(im, cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: nim, ncx, ncy, nz, _ = scene_at(b + 0.001); out = px.dissolve(out, px.cam(nim, ncx, ncy, nz), seg(t, a, b))
    out = px.shake(out, t, SHAKES); out = overlay(out, t, ov); return px.hud(out, t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD110", SFX, SILENT, only=[0, 2, 5, 7, 9.5, 11.8, 12.8, 14.9, 17.5, 20, 23, 26, 29, 34.9])
    else: px.render_video(frame, T, OUT, "MD110", SFX, SILENT, bgm="heal2"); print("done")
