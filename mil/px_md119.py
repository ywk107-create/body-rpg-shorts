"""MD119 연평도 (픽셀 v2, 34초, 최전방 지도) → out/MD119/MD119.mp4 + contact.png
사용: python mil/px_md119.py [--preview]
흐름: 0초 해 질 녘 연평도 앞바다, 배에서 어린 참조기를 푼다(간판 25만 마리) → 호스 끝 물속으로 줌인한 단면: 길이 9cm 안팎,
2013년부터 이어 온 방류 → 목표는 조기 파시 → 옛 파시 상상도(바다 위 시장, 봄 조기철 전국에서 배가 몰림, 가장 큰 파시)
→ 조기가 사라지자 파시도 끊김 → 지금은 꽃게잡이 → 다시 바다 + 대비 + 질문.
사실: 한국민족문화대백과(연평도), 서울신문(2002-07-05·2004-07-15·2017-06-13), 인천시 수산자원연구소 보도자료(2024-08-08), 아이뉴스24(2023-08-03),
경기일보(2010-11-30)에서 2곳 이상 일치한 값만. 거리·면적·인구·배 척수·조기가 사라진 해는 출처끼리 달라 뺐다.
섬·배·파시는 개략 그림(파시 장면은 상상도). NLL·포격전(MD13·MD16·MD44)·부대 이야기는 다루지 않는다. 간판·칩은 카메라 뒤 고정층."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px
from px import (W, H, S, INK, NIGHT, STEEL, CREAM, GOLD, SEA, panel, text, big, sign, tag, leader,
                seg, out_back, in_out, out_cubic, in_cubic, step, clamp, chip, star, oval_shadow, sprite, burst, draw_parts)
import px_md111 as M1
FPS, T = 30, 34.0
OUT = "out/MD119"
DUSK = M1.DUSK
WOOD = ((52, 36, 24), (96, 68, 42), (146, 108, 66))     # 갑판·나무 상자
RED = ((110, 26, 22), (190, 44, 34), (236, 96, 72))      # 꽃게
_YS, _XS = np.mgrid[0:H, 0:W]
def paste(im, spr, x, y): im.paste(spr, (int(x), int(y)), spr); return im

# ---------------- 부품 ----------------
def boat_spr(s=1.0, ramp=STEEL):
    """옆에서 본 작은 어선(개략): 선체·조타실·창·돛대. s=크기 배율"""
    P = lambda pts: [(x * s, y * s) for x, y in pts]
    R = lambda b: tuple(v * s for v in b)
    return sprite(int(170 * s) + 2, int(96 * s) + 2, [
        (P([(150, 24), (156, 24), (156, 62), (150, 62)]), STEEL),                    # 돛대
        (P([(0, 58), (170, 58), (156, 92), (14, 92)]), ramp),                         # 선체
        (("r", R((96, 26, 146, 60))), CREAM),                                         # 조타실
        (("r", R((104, 32, 138, 44))), (INK, SEA[1], SEA[2])),                        # 창
        (P([(0, 58), (170, 58), (168, 64), (2, 64)]), GOLD),                          # 뱃전 띠
    ], sh=max(2, int(4 * s)))
BOAT = boat_spr(1.0); BOAT_H = boat_spr(1.75); BOAT_M = boat_spr(0.62); BOAT_S = boat_spr(0.38); BOAT_W = boat_spr(0.62, WOOD); BOAT_WS = boat_spr(0.38, WOOD)
FISH = sprite(16, 9, [(("e", (2, 1, 13, 8)), GOLD), ([(0, 1), (4, 4), (0, 8)], GOLD)], sh=2)
FISH_L = px.mirror(FISH)
BIGFISH = sprite(150, 64, [(("e", (24, 6, 140, 58)), GOLD), ([(0, 4), (34, 32), (0, 60)], GOLD), ([(70, 6), (96, 0), (104, 10)], GOLD),
                           (("e", (118, 20, 128, 30)), (INK, INK, CREAM[2]))], sh=6)
CRAB = sprite(96, 60, [([(4, 30), (14, 44), (24, 34)], RED), ([(92, 30), (82, 44), (72, 34)], RED),
                       (("e", (2, 10, 26, 30)), RED), (("e", (70, 10, 94, 30)), RED),        # 집게
                       ([(18, 46), (6, 58), (22, 50)], RED), ([(78, 46), (90, 58), (74, 50)], RED),
                       (("e", (18, 22, 78, 56)), RED), (("e", (36, 16, 44, 26)), (INK, INK, CREAM[2])), (("e", (52, 16, 60, 26)), (INK, INK, CREAM[2]))], sh=5)

def islands(d, hy, s=1.0, x0=0):
    """수평선 위 두 섬: 왼쪽 큰 섬(대연평도) + 오른쪽 작은 삿갓 섬(소연평도)"""
    big_ = [(x0 - 20, hy), (x0 + 20, hy - 26 * s), (x0 + 70, hy - 40 * s), (x0 + 120, hy - 30 * s), (x0 + 170, hy - 36 * s), (x0 + 220, hy - 14 * s), (x0 + 240, hy)]
    d.polygon(big_, fill=NIGHT[1], outline=INK); d.line(big_[1:5], fill=NIGHT[2])
    for k in range(6): d.point((x0 + 40 + k * 28, hy - 6), fill=GOLD[2] if k % 2 else GOLD[1])   # 마을 불빛
    sm = [(x0 + 268, hy), (x0 + 300, hy - 46 * s), (x0 + 332, hy)]
    d.polygon(sm, fill=NIGHT[1], outline=INK); d.line(sm[:2], fill=NIGHT[2])

def hose_fish(d, x0, y0, x1, y1, t, n=26, t0=0.0):
    """호스 끝에서 물로 쏟아지는 어린 조기(30fps 입자)"""
    d.line([x0, y0, (x0 + x1) / 2, y0 + 8, x1, y1], fill=INK, width=4); d.line([x0, y0 - 1, (x0 + x1) / 2, y0 + 7, x1, y1 - 1], fill=GOLD[0], width=2)
    r = np.random.RandomState(3)
    for k in range(n):
        ph = (t * 1.6 + k / n) % 1.0
        if t < t0: continue
        x = x1 + r.uniform(-3, 3) + ph * r.uniform(2, 10); y = y1 + ph * ph * 40
        d.rectangle([x, y, x + 2, y + 1], fill=GOLD[2] if k % 3 else CREAM[2])

# ---------------- 1) 0~5.2초: 연평도 앞바다, 어린 조기를 푼다 ----------------
HY1, YW1 = 300, 440
def hook(t, hose=True):
    ts = step(t); im = M1.sky_sea(HY1, seed=19); d = ImageDraw.Draw(im)
    islands(d, HY1, 1.0, 20)
    M1.gulls(d, t, [(60, 180), (110, 200), (280, 160)])
    px.waves(d, HY1, t, speed=9)
    im = M1.buoy(im, 20, 404, t)
    bob = 2 * math.sin(ts * 2.4)
    im = oval_shadow(im, 168, YW1 + 2, 150, 7, 0.6); paste(im, BOAT_H, 18, YW1 - 145 + bob); d = ImageDraw.Draw(im)
    for x in range(30, 310, 6): d.point((x + int(ts * 12) % 6, YW1 + 2), fill=CREAM[2])   # 접지선 물거품
    d.rectangle([0, YW1 + 5, W, YW1 + 6], fill=SEA[2])
    if hose: hose_fish(d, 300, YW1 - 52 + bob, 330, YW1 + 2, t, t0=0.2)
    im = M1.fg_rail(im, t); d = ImageDraw.Draw(im)
    for k, x in enumerate((24, 70)):                                          # 전경 소품: 물통 2개
        y = 520 - k * 4; d.rectangle([x, y, x + 38, y + 34], fill=STEEL[1], outline=INK); d.line([x + 2, y + 2, x + 2, y + 32], fill=STEEL[2]); d.rectangle([x + 28, y + 2, x + 36, y + 32], fill=STEEL[0])
        d.ellipse([x, y - 4, x + 38, y + 6], fill=SEA[1], outline=INK)
        for j in range(3): d.point((x + 10 + j * 8, y), fill=GOLD[2])
    return im

def ov_hook(o, t):
    ts = step(t); y = int(-8 * (1 - out_back(seg(ts, 0.0, 0.3))))
    s = sign(o, [14, 18 + y, 210, 120 + y], "어린 참조기")
    n = 25 if ts >= 1.2 else int(25 * seg(ts, 0.2, 1.2))
    if ts < 0.2: big(o, (100, 78 + y), "?", CREAM[0], scale=3); return
    bx = big(o, (88, 78 + y), f"{n}만", GOLD[1] if ts >= 1.2 else CREAM[0], scale=2); text(s, (bx[2] + 4, bx[3] - 22), "마리", INK, px.FB11)
    if ts >= 2.6:  # 개략 위치 카드: 인천에서 서북쪽
        d = ImageDraw.Draw(o); bx0, by0 = 232, 18; panel(d, [bx0, by0, 346, by0 + 100], (NIGHT[0], SEA[1], SEA[2]), bevel=2)
        d.polygon([(bx0 + 60, by0 + 70), (bx0 + 80, by0 + 50), (bx0 + 112, by0 + 46), (bx0 + 112, by0 + 98), (bx0 + 70, by0 + 98)], fill=NIGHT[2], outline=INK)  # 육지(개략)
        d.ellipse([bx0 + 82, by0 + 74, bx0 + 88, by0 + 80], fill=CREAM[2], outline=INK); text(d, (bx0 + 92, by0 + 82), "인천", CREAM[2], px.FB11)
        u = seg(ts, 2.6, 3.4); ex, ey = bx0 + 84 - 56 * u, by0 + 76 - 44 * u
        d.line([bx0 + 84, by0 + 76, ex, ey], fill=GOLD[1], width=2)
        if u >= 1: d.ellipse([bx0 + 24, by0 + 28, bx0 + 32, by0 + 34], fill=GOLD[2], outline=INK); text(d, (bx0 + 8, by0 + 8), "연평도", GOLD[2], px.FB11)
        if ts >= 3.6: chip(o, (W - 14, 128), "인천에서 서북쪽", ramp=STEEL, anchor="r")
        if ts >= 4.0: chip(o, (W - 14, 148), "옹진군 대·소연평도", anchor="r")

# ---------------- 2) 5.2~11초: 물속 단면 — 9cm 안팎, 2013년부터 ----------------
YS2 = 170
FISHES = [(np.random.RandomState(k).uniform(0, 1), np.random.RandomState(k + 50).uniform(0, 1), k) for k in range(34)]
def section(t):
    ts = step(t); im = px.canvas(DUSK[0]); im = px.dither(im, [0, 0, W, YS2], DUSK[1], 0.5); d = ImageDraw.Draw(im)
    paste(im, boat_spr(1.6), 40, YS2 - 150 + 8)                          # 배 밑바닥(위가 잘림)
    d = ImageDraw.Draw(im); d.rectangle([0, YS2, W, H], fill=SEA[1])
    for y0, c, dn in ((YS2 + 80, SEA[0], 0.35), (YS2 + 220, SEA[0], 0.75), (YS2 + 330, INK, 0.25)): im = px.dither(im, [0, y0, W, H], c, dn)
    d = ImageDraw.Draw(im)
    for x in range(0, W, 2):
        yy = YS2 + int(2 * math.sin(x * 0.12 + t * 4)); d.line([x, yy, x + 1, yy], fill=CREAM[2]); d.point((x, yy + 2), fill=SEA[2])
    # 해저(모래·돌·해초)
    bed = [(0, H)] + [(x, 560 + 8 * math.sin(x * 0.04)) for x in range(0, W + 1, 8)] + [(W, H)]
    d.polygon(bed, fill=NIGHT[2], outline=INK); im = px.dither(im, [0, 572, W, H], NIGHT[1], 0.55); d = ImageDraw.Draw(im)
    for x in (30, 120, 250, 330):
        sw = 2 * math.sin(ts * 3 + x); d.line([x, 562, x + sw, 540], fill=GOLD[0], width=2); d.line([x + 4, 562, x + 4 - sw, 548], fill=GOLD[0], width=2)
    for x, r_ in ((80, 10), (200, 14), (300, 8)): d.ellipse([x - r_, 556 - r_ // 2, x + r_, 566], fill=STEEL[1], outline=INK); d.arc([x - r_ + 2, 556 - r_ // 2 + 2, x + r_, 566], 200, 290, fill=STEEL[2])
    # 호스 끝 + 쏟아진 어린 조기 떼(12fps로 퍼짐)
    hx, hy = 220, YS2 + 24
    d.line([210, YS2 - 30, hx, hy], fill=INK, width=6); d.line([211, YS2 - 30, hx + 1, hy], fill=GOLD[0], width=2)
    k_ = 1.0 + 0.6 * seg(ts, 8.0, 10.6)
    for a, b, k in FISHES[: int(18 + 16 * seg(ts, 8.0, 10.0))]:
        u = (ts * 0.12 + a) % 1.0; ang = (b - 0.5) * 2.6 + math.sin(ts * 2 + k) * 0.2
        x = hx + math.sin(ang) * 150 * u * k_; y = hy + 20 + abs(math.cos(ang)) * 230 * u + 6 * math.sin(ts * 4 + k)
        paste(im, FISH if math.sin(ang) > 0 else FISH_L, x - 8, y - 4)
    # 확대한 한 마리 + 자(9cm)
    if ts >= 6.0:
        u = out_back(seg(ts, 6.0, 6.4)); cx, cy = 140, 360
        d = ImageDraw.Draw(im); d.ellipse([cx - 92 * u, cy - 62 * u, cx + 92 * u, cy + 62 * u], fill=SEA[2], outline=INK)
        im = px.dither_mask(im, ((_XS - cx) ** 2 + (_YS - cy) ** 2 < (60 * u) ** 2) & (_YS > cy + 20), SEA[1], 0.5)
        if u > 0.9:
            paste(im, BIGFISH, cx - 76, cy - 40); d = ImageDraw.Draw(im)
            u2 = seg(ts, 6.6, 7.4); x0, x1 = cx - 66, cx - 66 + 136 * u2
            d.rectangle([cx - 68, cy + 30, cx + 72, cy + 38], fill=CREAM[1], outline=INK)
            for j in range(10): d.line([cx - 66 + j * 15, cy + 30, cx - 66 + j * 15, cy + (34 if j % 5 else 36)], fill=INK)
            d.line([x0, cy + 26, x1, cy + 26], fill=GOLD[2], width=2)
            if 7.4 <= t < 7.55: star(d, x1, cy + 26, 12, GOLD)
            d.ellipse([cx - 92, cy - 62, cx + 92, cy + 62], outline=INK); d.arc([cx - 90, cy - 60, cx + 90, cy + 60], 200, 290, fill=CREAM[2])
        leader(d, [cx + 60, cy - 50, 230, 240]); tag(im, (230, 232), "어린 참조기")
    return im

def ov_section(o, t):
    ts = step(t)
    if ts < 8.0:
        y = int(-150 + 150 * out_back(seg(ts, 5.4, 5.8))); s = sign(o, [150, 18 + y, 346, 118 + y], "한 마리 길이")
        if ts < 6.6: big(o, (248, 80 + y), "?", CREAM[0], scale=3); return
        n = 9 if ts >= 7.4 else int(9 * seg(ts, 6.6, 7.4)); bx = big(o, (226, 80 + y), f"{n}", GOLD[1] if ts >= 7.4 else CREAM[0], scale=2)
        text(s, (bx[2] + 4, bx[3] - 40), "cm", INK, px.FB22); text(s, (bx[2] + 4, bx[3] - 16), "안팎", INK, px.FB11)
    else:
        y = int(-150 + 150 * out_back(seg(ts, 8.0, 8.4))); s = sign(o, [150, 18 + y, 346, 118 + y], "방류 시작")
        yr = 2013 if ts >= 8.8 else int(2000 + 13 * seg(ts, 8.0, 8.8)); bx = big(o, (232, 80 + y), f"{yr}", GOLD[1] if ts >= 8.8 else CREAM[0], scale=2)
        text(s, (bx[2] - 2, bx[3] - 14), "년", INK, px.FB11)
        if ts >= 9.6: chip(o, (14, 130), "인천시·옹진군 연평도 해역")

# ---------------- 3) 11~24초: 옛 조기 파시(상상도) ----------------
HY3 = 318
ROWS = [(372, BOAT_WS, [(-10, 0.0), (52, 15.0), (110, 17.8), (170, 0.0), (232, 18.4), (292, 16.2), (340, 19.0)]),
        (430, BOAT_W, [(-30, 0.0), (60, 14.8), (150, 0.0), (244, 18.0), (320, 19.6)])]
def pasi(t, empty=0.0):
    """empty 0→1: 배가 떠나고 상자가 비고 등불이 꺼진다"""
    ts = step(t); im = px.canvas(DUSK[0]); d = ImageDraw.Draw(im)
    for y0, y1, c, dn in ((HY3 - 200, HY3, DUSK[1], 0.35), (HY3 - 120, HY3, DUSK[1], 0.8), (HY3 - 50, HY3, DUSK[2], 0.45)): im = px.dither(im, [0, y0, W, y1], c, dn)
    d = ImageDraw.Draw(im); r = np.random.RandomState(7)
    for _ in range(30): d.point((r.randint(0, W), r.randint(0, HY3 - 160)), fill=CREAM[0])
    islands(d, HY3, 1.3, 0)
    d.rectangle([0, HY3, W, H], fill=SEA[1]); d.line([0, HY3, W, HY3], fill=DUSK[2]); im = px.dither(im, [0, HY3 + 1, W, HY3 + 40], DUSK[1], 0.3); d = ImageDraw.Draw(im)
    px.waves(d, HY3, t, speed=7)
    for yw, spr, lst in ROWS:
        for k, (x, tin) in enumerate(lst):
            if tin and ts < tin: continue                                      # 늦게 오는 배는 tin초에 들어옴
            dx = -80 * (1 - out_cubic(seg(ts, tin, tin + 1.0))) if tin else 0
            dx += (W + 60) * in_cubic(clamp(empty * 1.4 - k * 0.08)) * (1 if k % 2 else -1)
            bob = 1.5 * math.sin(ts * 2 + k); bx, by = x + dx, yw - spr.height + bob
            im = oval_shadow(im, bx + spr.width / 2, yw + 1, spr.width / 2, 3, 0.5); paste(im, spr, bx, by); d = ImageDraw.Draw(im)
            if empty < 0.5:  # 등불(12fps 깜박)
                lx, ly = bx + spr.width * 0.9, by + 4
                d.rectangle([lx - 1, ly, lx + 2, ly + 3], fill=GOLD[2] if int(ts * 6 + k) % 3 else GOLD[1], outline=INK)
            for j in range(3):                                                 # 뱃전 위 조기 상자
                if empty < 0.3:
                    cx_ = bx + 6 + j * spr.width * 0.14; cy_ = by + spr.height * 0.55
                    d.rectangle([cx_, cy_, cx_ + spr.width * 0.12, cy_ + 5], fill=WOOD[1], outline=INK); d.point((cx_ + 3, cy_ + 1), fill=GOLD[2])
    # 전경: 크게 잘린 나무 상자 더미(조기 가득 → 비어 감) + 등불 기둥
    d = ImageDraw.Draw(im)
    for k, (x, y, w_) in enumerate(((-20, 520, 150), (110, 548, 140), (230, 530, 150))):
        panel(d, [x, y, x + w_, H + 10], WOOD, bevel=2); d.line([x + 4, y + 26, x + w_ - 4, y + 26], fill=WOOD[0], width=2)
        nfish = int(10 * (1 - clamp(empty * 1.6 - k * 0.2)))
        for j in range(nfish): paste(im, FISH if j % 2 else FISH_L, x + 8 + (j * 13) % (w_ - 24), y - 6 + (j % 3) * 4)
        d = ImageDraw.Draw(im)
    d.rectangle([322, 200, 332, 530], fill=WOOD[0], outline=INK); d.line([324, 202, 324, 528], fill=WOOD[1])
    if empty < 0.6:
        d.rectangle([310, 214, 344, 244], fill=GOLD[1] if int(ts * 4) % 2 else GOLD[2], outline=INK); d.line([312, 216, 312, 242], fill=GOLD[2])
    else: d.rectangle([310, 214, 344, 244], fill=NIGHT[2], outline=INK)
    if ts >= 15.0 and empty == 0:
        leader(d, [96, 402, 70, 470]); tag(im, (16, 470), "배 위의 시장")
    return im

def ov_pasi(o, t):
    ts = step(t)
    if ts < 14.4:
        y = int(-150 + 150 * out_back(seg(ts, 11.0, 11.4))); s = sign(o, [14, 18 + y, 210, 118 + y], "목표")
        text(s, (112, 46 + y), "사라진 '조기 파시'", INK, px.FB11, "mt"); text(s, (112, 66 + y), "되살리기", INK, px.FB22, "mt")
    elif ts < 21.0:
        y = int(-150 + 150 * out_back(seg(ts, 14.4, 14.8))); s = sign(o, [14, 18 + y, 210, 118 + y], "파시(波市)")
        text(s, (112, 48 + y), "고기 떼 따라", INK, px.FB11, "mt"); text(s, (112, 68 + y), "바다 위 시장", INK, px.FB22, "mt")
        if ts >= 17.6:
            n = min(12, int(3 + 9 * seg(ts, 17.6, 19.8))); chip(o, (14, 130), "봄 조기철 · 전국에서")
            d = ImageDraw.Draw(o)
            for k in range(n): d.polygon([(16 + k * 15, 160), (28 + k * 15, 160), (26 + k * 15, 166), (18 + k * 15, 166)], fill=CREAM[1], outline=INK); d.line([24 + k * 15, 152, 24 + k * 15, 160], fill=CREAM[1])
    else:
        y = int(-150 + 150 * out_back(seg(ts, 21.0, 21.25), 3.0)); s = sign(o, [14, 18 + y, 210, 118 + y], "한때 우리나라")
        text(s, (112, 66 + y), "가장 큰 파시", INK, px.FB22, "mt")
    chip(o, (W - 14, 26), "옛 모습 상상도", ramp=STEEL, anchor="r")

# ---------------- 4) 24~27초: 조기가 사라지고 파시도 끊김 ----------------
def gone(t): return pasi(t, empty=in_out(seg(step(t), 24.2, 26.4)))
def ov_gone(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 24.0, 24.4))); s = sign(o, [14, 18 + y, 210, 118 + y], "조기가 사라지자")
    text(s, (112, 66 + y), "파시도 끊겼다", INK, px.FB22, "mt")
    v = 1 - in_out(seg(ts, 24.4, 26.4)); d = ImageDraw.Draw(o); x0, y0 = 30, 146   # 조기 게이지(줄어듦)
    panel(d, [x0, y0, 346, y0 + 26], (NIGHT[0], NIGHT[1], NIGHT[2]), bevel=1); d.rectangle([x0 + 4, y0 + 5, x0 + 4 + 106 * v, y0 + 21], fill=GOLD[1] if v > 0.3 else GOLD[0])
    text(d, (x0, y0 - 16), "조기", CREAM[2], px.FB11)

# ---------------- 5) 27~30초: 지금은 꽃게잡이 ----------------
def crab(t):
    ts = step(t); im = M1.sky_sea(250, seed=23); d = ImageDraw.Draw(im); islands(d, 250, 1.2, 10); px.waves(d, 250, t, speed=9)
    # 갑판(나무)
    d.polygon([(0, 380), (W, 360), (W, H), (0, H)], fill=WOOD[1], outline=INK)
    for k in range(7): y = 392 + k * 34; d.line([0, y, W, y - 18], fill=WOOD[0], width=2); d.line([0, y + 2, W, y - 16], fill=WOOD[2])
    im = px.dither(im, [0, 520, W, H], WOOD[0], 0.4); d = ImageDraw.Draw(im)
    # 통발(그물 원통) 2개 + 밧줄 뭉치
    for cx, cy, rw in ((90, 430, 70), (262, 418, 56)):
        d.ellipse([cx - rw, cy - 30, cx + rw, cy + 30], fill=SEA[0], outline=INK)
        for k in range(-rw + 10, rw, 12): d.line([cx + k, cy - 28, cx + k, cy + 28], fill=STEEL[1])
        d.arc([cx - rw, cy - 30, cx + rw, cy + 30], 180, 360, fill=STEEL[2], width=2); d.ellipse([cx + rw - 18, cy - 14, cx + rw + 4, cy + 14], fill=STEEL[0], outline=INK)
    d.ellipse([250, 540, 340, 580], fill=GOLD[0], outline=INK); d.arc([258, 544, 332, 572], 180, 360, fill=GOLD[1])
    # 꽃게(12fps 옆걸음)
    x = 120 + 30 * math.sin(ts * 1.4); y = 500 + (2 if int(ts * 6) % 2 else 0)
    im = oval_shadow(im, x + 48, y + 58, 46, 5, 0.6); paste(im, CRAB, x, y)
    d = ImageDraw.Draw(im); leader(d, [x + 80, y + 10, 270, 470]); tag(im, (W - 10, 462), "꽃게", anchor="r")
    return im

def ov_crab(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 27.0, 27.4))); s = sign(o, [14, 18 + y, 210, 118 + y], "지금 섬의 큰 벌이")
    text(s, (112, 66 + y), "꽃게잡이", INK, px.FB22, "mt")

# ---------------- 6) 30~34초: 다시 바다 — 대비 ----------------
def ov_end(o, t):
    ts = step(t); u = out_back(seg(ts, 30.2, 30.7)); yy = int(18 - 140 * (1 - u))
    s = sign(o, [14, yy, 346, yy + 96], "연평도 바다")
    text(s, (90, yy + 46), "그때", INK, px.FB11, "mt"); text(s, (90, yy + 62), "조기 파시", INK, px.FB22, "mt")
    d_ = ImageDraw.Draw(o); d_.line([164, yy + 70, 196, yy + 70], fill=INK, width=3); d_.polygon([(200, yy + 70), (192, yy + 64), (192, yy + 76)], fill=INK)
    text(s, (268, yy + 46), "지금", INK, px.FB11, "mt"); text(s, (268, yy + 62), "꽃게", GOLD[0], px.FB22, "mt")
    if ts >= 31.2: chip(o, (14, yy + 104), "2013년부터 어린 조기 방류")

# ---------------- 타임라인 ----------------
CAPS = [(0, 2.6, "섬 앞바다에 어린 조기 25만 마리를?", "25만 마리"), (2.6, 5.2, "인천 서북쪽 바다, 옹진군 연평도", "연평도"),
        (5.2, 8.0, "길이 9cm 안팎, 어린 참조기 방류", "9cm"), (8.0, 11.0, "2013년부터 이어 온 일이다", "2013년부터"),
        (11.0, 14.4, "목표는 사라진 '조기 파시' 되살리기", "조기 파시"), (14.4, 17.6, "파시, 고기 떼 따라 바다 위에 선 시장", "바다 위"),
        (17.6, 21.0, "봄 조기철이면 전국에서 배가 몰려왔다", "전국"), (21.0, 24.0, "한때 우리나라에서 가장 큰 조기 파시", "가장 큰"),
        (24.0, 27.0, "조기가 사라지자 파시도 끊겼다", "끊겼다"), (27.0, 30.0, "지금 섬의 큰 벌이는 꽃게잡이", "꽃게잡이"),
        (30.0, T, "조기의 섬, 다시 돌아올 수 있을까요?", "조기의 섬")]
STAMP = 21.0
SHAKES = [(1.2, 2), (7.4, 2), (STAMP, 3), (27.4, 2)]
SFX = [(0.0, "whoosh_soft"), (0.05, "pop_low")] + [(0.2 + i * 0.1, "tick") for i in range(10)] + [(1.2, "clank"), (2.6, "blip"), (3.4, "blip_soft"), (3.6, "blip"), (4.0, "blip_soft"), (4.2, "whoosh_rise"),
       (5.2, "pop_low"), (5.4, "whoosh_soft"), (6.0, "pop_8bit")] + [(6.6 + i * 0.09, "tick") for i in range(9)] + [(7.4, "coin_get"),
       (8.0, "pop_low")] + [(8.05 + i * 0.06, "tick") for i in range(13)] + [(8.8, "clank"), (9.6, "blip"), (10.8, "whoosh_soft"), (11.0, "pop_low"),
       (14.4, "pop_low"), (15.0, "pop_8bit"), (15.0, "whoosh_soft"), (17.6, "blip"), (17.8, "whoosh_soft"), (18.4, "whoosh_soft"), (19.0, "whoosh_soft"), (STAMP, "hit_crunch"), (STAMP + 0.02, "boom"),
       (23.8, "whoosh_soft"), (24.0, "pop_low"), (24.6, "buzz_down"), (26.8, "whoosh_soft"), (27.0, "pop_low"), (27.4, "clank"), (27.6, "pop_8bit"), (29.8, "whoosh_soft"), (30.2, "pop_low"), (30.7, "jingle_up"), (31.2, "blip")]
SILENT = [(STAMP - 0.2, STAMP)]

ZIN = (4.2, 5.2)
def scene_at(t):
    if t < ZIN[0]:
        z = 1.0 + 0.08 * in_out(seg(t, 0, ZIN[0])); return hook(t), 180, 380, z, ov_hook
    if t < ZIN[1]:  # 호스 끝이 물에 닿는 곳으로 파고듦(연속 줌 → 물속 단면)
        u = in_cubic(seg(t, ZIN[0], ZIN[1])); return hook(t), 180 + 150 * u, 380 + 62 * u, 1.08 + 2.6 * u, ov_hook
    if t < 11.0:
        z = 1.0 + 0.6 * (1 - out_cubic(seg(t, ZIN[1], ZIN[1] + 0.8))) + 0.06 * in_out(seg(t, 8.0, 10.8)); return section(t), 190, 330, z, ov_section
    if t < 24.0:
        z = 1.1 - 0.1 * out_cubic(seg(t, 11.0, 12.0)) + 0.06 * in_out(seg(t, 17.6, 20.8)) - 0.04 * in_out(seg(t, 21.0, 21.6)); return pasi(t), 180, 360, z, ov_pasi
    if t < 27.0:
        z = 1.0 + 0.05 * in_out(seg(t, 24.0, 27.0)); return gone(t), 180, 360, z, ov_gone
    if t < 30.0:
        z = 1.12 - 0.12 * out_cubic(seg(t, 27.0, 27.8)) + 0.04 * in_out(seg(t, 28.0, 30.0)); return crab(t), 180, 420, z, ov_crab
    z = 1.1 - 0.1 * out_cubic(seg(t, 30.0, 31.0)); return hook(t, hose=False), 180, 380, z, ov_end

def overlay(out, t, fn):
    """간판·칩: 카메라 줌·흔들림과 무관하게 화면에 고정(줌으로 글자가 잘리지 않게)"""
    h = Image.new("RGB", (W, H), (255, 0, 255)); fn(h, t)
    key = (np.asarray(h) == (255, 0, 255)).all(-1); O = np.asarray(out).copy(); U = np.asarray(px.up(h))
    K = np.repeat(np.repeat(~key, S, 0), S, 1); O[K] = U[K]; return Image.fromarray(O)

BOUNDS = [(10.7, 11.0), (23.7, 24.0), (26.7, 27.0), (29.7, 30.0)]
def frame(t):
    im, cx, cy, z, ov = scene_at(t); out = px.cam(px.limit(im), cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: nim, ncx, ncy, nz, _ = scene_at(b + 0.001); out = px.dissolve(out, px.cam(px.limit(nim), ncx, ncy, nz), seg(t, a, b))
    out = px.shake(out, t, SHAKES); out = overlay(out, t, ov); return px.hud(out, t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD119", SFX, SILENT, only=[0, 2, 4.8, 5.6, 7.6, 9.5, 12.5, 16, 19.5, 22, 25.5, 28.5, 33.9])
    else: px.render_video(frame, T, OUT, "MD119", SFX, SILENT, bgm="daily2"); print("done")
