"""MD129 훈련기에 무기를 4.5톤? T-50에서 태어난 경공격기 FA-50 (병기 해부, 픽셀 v2, 34초) → out/MD129/MD129.mp4 + contact.png
사용: python mil/px_md129.py [--preview]   (3D: out/3d_stock/fa50_34·fa50_fly, assets_px_stock.py)
흐름: 0초 해 질 녘 하늘, 무장을 단 FA-50 비행(간판 4.5t 카운터, 앞쪽은 편대기 조종석 틀) → 격납고의 같은 기체(뼈대 = T-50, 앞뒤 2인승)
→ 전술 격자 상황판 연표(2002.8 T-50 첫 비행·2005 공군) → 격납고: 장비 ▶ 체크 목록이 하나씩 켜짐 → 코끝으로 줌인 = 레이더 단면
(안테나가 고개를 돌리고 레이더 화면에 아군 초록·미식별 빨강) → 기관포·레이더 경보수신기 → 야간투시·데이터링크(아군 표지로 파동)
→ 카트의 JDAM이 날개 아래로 철컥(squash) → 무장 게이지 4.5t → 연표(2011 첫 비행·2013 1호기·2014.10 원주 전력화 도장, F-5 대체)
→ 마지막: 하늘 + T-50 훈련기 / FA-50 경공격기 카드.
사실: 위키백과(영 KAI T-50·한 T-50 골든이글·한 FA-50) + 메트로신문·시대일보(2014.10.30 전력화) + YTN(2013.1.31) 중 2곳 이상 일치한 것만.
기체는 비축 3D 샷(공개 사진 수준 단순화, 실제 제원 아님), 무장·격납고·레이더 단면은 개략 그림. 간판·칩은 카메라 뒤 고정층."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px
from px import (W, H, S, INK, NIGHT, STEEL, CREAM, GOLD, OLIVE, GLASSR, DECKR, panel, screw, text, big, sign, tag, leader,
                seg, out_back, in_out, out_cubic, in_cubic, step, clamp, chip, burst, draw_parts, star, oval_shadow, dotted, sprite)
FPS, T = 30, 34.0
SRC, OUT = "out/3d_stock", "out/MD129"
JET = ((70, 76, 84), (124, 130, 138), (176, 182, 188))      # 회색 기체
DUSK = ((30, 26, 40), (70, 56, 70), (168, 106, 74))         # 해 질 녘 하늘
RIDGE = ((18, 20, 24), (34, 36, 42), (56, 58, 64))          # 먼 산
TAC = ((10, 20, 18), (22, 40, 36), (44, 78, 66))            # 전술 격자
RED = ((110, 26, 22), (190, 44, 34), (236, 96, 72))
ALLY = ((30, 70, 40), (56, 130, 70), (120, 190, 120))
RAMPS = [((124, 129, 134), JET), ((149, 153, 158), JET), ((48, 63, 75), GLASSR), ((48, 48, 48), (INK, INK, DECKR[0]))]
_YS, _XS = np.mgrid[0:H, 0:W]

def shot(n):
    t, sh = px.toon(Image.open(f"{SRC}/{n}_lit.png"), Image.open(f"{SRC}/{n}_alb.png"), RAMPS)
    return t, sh, json.load(open(f"{SRC}/{n}_anchors.json"))
J34, JFLY = shot("fa50_34"), shot("fa50_fly")
def paste(im, spr, x, y): im.paste(spr, (int(x), int(y)), spr); return im

# ---- 무장 스프라이트 (개략) ----
JDAM = sprite(56, 16, [([(2, 4), (40, 3), (50, 8), (40, 13), (2, 12)], OLIVE), ([(0, 1), (8, 4), (8, 12), (0, 15)], STEEL),
                       (("r", (40, 5, 46, 11)), STEEL)], sh=2)
PYLON = sprite(14, 10, [([(0, 0), (14, 0), (10, 9), (4, 9)], JET)], sh=2)

# ---------------- 1) 하늘 (0~2.8초, 31~34초) ----------------
def sky_bg():
    im = px.canvas(DUSK[1]); im = px.dither(im, [0, 0, W, 170], DUSK[0], 0.55); im = px.dither(im, [0, 300, W, 420], DUSK[2], 0.3); d = ImageDraw.Draw(im)
    d.ellipse([40, 360, 96, 416], fill=DUSK[2], outline=INK)                       # 지는 해
    for k, (y0, c) in enumerate(((410, RIDGE[2]), (440, RIDGE[1]), (480, RIDGE[0]))):
        pts = [(0, H)] + [(x, y0 - 26 * abs(math.sin(x / (50 + 20 * k) + k)) - (x * (7 + k)) % 11) for x in range(0, W + 12, 12)] + [(W, H)]
        d.polygon(pts, fill=c, outline=INK)
    d.polygon([(150, H), (190, 500), (206, 500), (250, H)], fill=STEEL[0], outline=INK)  # 먼 활주로
    for y in range(510, 600, 14): d.line([198, y, 198, y + 6], fill=CREAM[0])
    return im
SKY = sky_bg()
CLOUDS = [(x, y, w) for x, y, w in ((20, 120, 70), (200, 90, 90), (120, 200, 60), (300, 230, 80), (60, 270, 50))]

def canopy_frame(d):
    """전경: 편대기 조종석 틀(크게 잘린 실루엣)"""
    d.polygon([(0, 140), (36, 150), (52, 640), (0, 640)], fill=INK); d.polygon([(0, 150), (28, 156), (40, 640), (0, 640)], fill=NIGHT[1])
    d.line([28, 156, 40, 640], fill=NIGHT[2])
    d.polygon([(W, 470), (W - 120, 640), (W, 640)], fill=INK); d.polygon([(W, 490), (W - 104, 640), (W, 640)], fill=NIGHT[1])

def sky(t, armed=True):
    ts = step(t); im = SKY.copy(); d = ImageDraw.Draw(im)
    for k, (x, y, w) in enumerate(CLOUDS):                                         # 구름은 30fps로 흘러감(속도감)
        xx = (x - t * (90 + 30 * k)) % (W + 160) - 80
        for j in range(3): d.ellipse([xx + j * w // 3, y - 8 + (j % 2) * 4, xx + j * w // 3 + w // 2, y + 10], fill=DUSK[2] if k % 2 else CREAM[0], outline=INK)
    bob = 2 * math.sin(ts * 3)
    pl, _, a = JFLY; x0, y0 = 14, -30 + bob
    if armed:
        for bx in (118, 176):
            paste(im, PYLON, x0 + bx + 18, y0 + 332); paste(im, JDAM, x0 + bx, y0 + 338)
    paste(im, pl, x0, y0); d = ImageDraw.Draw(im)
    for k in range(5):                                                             # 배기 열기 점(30fps)
        xx = x0 + 28 - k * 9 - (t * 60) % 9; d.rectangle([xx, y0 + 286 + (k % 2), xx + 3, y0 + 288 + (k % 2)], fill=DUSK[2] if k % 2 else GOLD[0])
    canopy_frame(d)
    return im

def ov_sky(o, t):
    ts = step(t)
    if ts < 2.8:
        y = int(-6 * (1 - out_back(seg(ts, 0.0, 0.3))))
        s = sign(o, [60, 14 + y, 300, 122 + y], "훈련기에서 나온 경공격기")
        n = 4.5 * out_cubic(seg(ts, 0.3, 1.5)); big(o, (164, 82 + y), f"{n:.1f}", GOLD[1] if n >= 4.5 else CREAM[0], scale=2)
        text(s, (210, 78 + y), "t", INK, px.FB11); text(s, (110, 78 + y), "무장", INK, px.FB11, "ra")
        if ts >= 1.6: chip(o, (W - 14, 134), "최대 무장 · 2014년 발표", ramp=STEEL, anchor="r")
    else:
        ts = step(t); u = out_back(seg(ts, 31.0, 31.5)); yy = int(14 - 220 * (1 - u))
        s = sign(o, [14, yy, 346, yy + 150], "같은 몸, 다른 임무")
        text(s, (34, yy + 44), "T-50", INK, px.FB22); text(s, (130, yy + 52), "초음속 고등훈련기", INK, px.FB11)
        text(s, (34, yy + 92), "FA-50", GOLD[0], px.FB22); text(s, (130, yy + 100), "경공격기", INK, px.FB11)
        d = ImageDraw.Draw(o)
        if ts >= 32.0:   # 도장
            k = 1.0 if ts >= 32.0 + 2 / 12 else 1.25; sx, sy = 280, yy + 104
            w_, h_ = int(84 * k), int(26 * k); d.rectangle([sx - w_ // 2, sy - h_ // 2, sx + w_ // 2, sy + h_ // 2], outline=RED[1], width=2)
            d.rectangle([sx - w_ // 2 + 4, sy - h_ // 2 + 4, sx + w_ // 2 - 4, sy + h_ // 2 - 4], outline=RED[1]); text(d, (sx, sy), "무장 추가", RED[1], px.FB11, "mm")

# ---------------- 2) 격납고 (2.8~5.6초, 8.4~25.2초) ----------------
DX, DY = 4, 66            # 기체 위치(접지선 y≈441)
GY = 442
def A(k, dx=0, dy=0): x, y = J34[2][k]; return (x + DX + dx, y + DY + dy)
def hangar_bg():
    im = px.canvas(NIGHT[1]); d = ImageDraw.Draw(im)
    for x in range(-20, W + 40, 60):                                               # 지붕 트러스
        d.line([x, 14, x + 30, 60], fill=STEEL[0], width=3); d.line([x + 60, 14, x + 30, 60], fill=STEEL[0], width=3)
    d.rectangle([0, 58, W, 64], fill=STEEL[0], outline=INK)
    for x in (70, 180, 290):                                                       # 천장 등
        d.polygon([(x - 14, 64), (x + 14, 64), (x + 8, 72), (x - 8, 72)], fill=CREAM[1], outline=INK)
    im = px.dither(im, [0, 64, W, 120], NIGHT[2], 0.3); d = ImageDraw.Draw(im)
    panel(d, [196, 120, 346, 232], TAC)                                            # 벽 상황판(전술 격자)
    for x in range(204, 344, 12): d.line([x, 124, x, 228], fill=TAC[0])
    for y in range(128, 230, 12): d.line([198, y, 344, y], fill=TAC[0])
    for k, (x, y) in enumerate(((230, 150), (262, 190), (300, 160))): d.rectangle([x - 5, y - 4, x + 5, y + 4], fill=ALLY[1], outline=INK)
    d.polygon([(322, 204), (328, 210), (322, 216), (316, 210)], fill=RED[1], outline=INK)
    panel(d, [14, 130, 120, 168], (OLIVE[0], OLIVE[1], OLIVE[2])); text(d, (67, 142), "정비 구역", CREAM[2], px.FB11, "mt")
    d.rectangle([0, GY, W, H], fill=NIGHT[2]); d.line([0, GY, W, GY], fill=INK)
    im = px.dither(im, [0, GY, W, GY + 40], NIGHT[1], 0.35); d = ImageDraw.Draw(im)
    for x in range(-40, W, 80): d.polygon([(x, H), (x + 30, GY + 4), (x + 38, GY + 4), (x + 14, H)], fill=GOLD[0])   # 바닥 안전선
    im = px.dither(im, [0, GY + 4, W, H], NIGHT[2], 0.5)
    return im
HANGAR = hangar_bg()

def props(d, im):
    # 소화기(왼쪽 벽), 사다리(오른쪽), 고임목
    d.rectangle([20, 380, 34, 430], fill=RED[1], outline=INK); d.rectangle([22, 382, 25, 428], fill=RED[2]); d.rectangle([24, 372, 30, 380], fill=STEEL[1], outline=INK)
    for x in (318, 346): d.line([x, 300, x - 6, GY], fill=INK, width=5); d.line([x, 300, x - 6, GY], fill=GOLD[1], width=3)
    for y in range(316, GY, 22): d.line([316 - (y - 300) * 6 // 142, y, 344 - (y - 300) * 6 // 142, y], fill=GOLD[1], width=2)
    for cx in (A("nose", -76, 0)[0], 124, 172): d.polygon([(cx - 8, GY), (cx - 2, GY - 7), (cx + 4, GY - 7), (cx + 10, GY)], fill=GOLD[1], outline=INK)
    return im

BOMB_T = 20.4             # 폭탄이 날개 아래에 걸리는 순간
def cart(im, t, loaded):
    """무장 운반 카트(앞 오른쪽, 크게 잘린 전경) + 그 위 JDAM"""
    d = ImageDraw.Draw(im); x, y = 214, 520
    d.rectangle([x, y, x + 170, y + 18], fill=OLIVE[1], outline=INK); d.line([x + 2, y + 2, x + 168, y + 2], fill=OLIVE[2])
    for wx in (x + 24, x + 120): d.ellipse([wx - 14, y + 12, wx + 14, y + 40], fill=INK); d.ellipse([wx - 8, y + 18, wx + 8, y + 34], fill=STEEL[1], outline=INK)
    d.line([x, y + 8, x - 40, y + 70], fill=INK, width=5); d.line([x, y + 8, x - 40, y + 70], fill=GOLD[0], width=3)
    if not loaded:
        for k in range(2):
            big_ = JDAM.resize((JDAM.width * 2, JDAM.height * 2), Image.NEAREST); paste(im, big_, x + 14 + k * 10, y - 30 - k * 26)
    return im

def hangar(t):
    ts = step(t); im = HANGAR.copy(); d = ImageDraw.Draw(im)
    im = props(d, im)
    pl, sh, _ = J34; m = np.zeros((H, W), bool); h_, w_ = min(sh.shape[0], H - DY), min(sh.shape[1], W - DX); m[DY:DY + h_, DX:DX + w_] = sh[:h_, :w_]
    im = px.dither_mask(im, m, INK, 0.6); im = oval_shadow(im, 190, GY + 2, 150, 8, 0.6)
    # 날개 아래 무장(폭탄이 올라가 걸림, 걸리는 순간 squash)
    if ts >= 19.6:
        u = out_cubic(seg(ts, 19.6, BOMB_T)); sq = 0.75 if BOMB_T <= ts < BOMB_T + 2 / 12 else 1.0
        for k, bx in enumerate((62, 178)):
            tx, ty = bx + DX, 330 + DY + 4; sx_, sy_ = 230 + k * 10, 490 - k * 26
            x, y = sx_ + (tx - sx_) * u, sy_ + (ty - sy_) * u
            paste(im, PYLON, tx + 18, ty - 7)
            b = JDAM if sq == 1.0 else JDAM.resize((JDAM.width, int(JDAM.height * sq)), Image.NEAREST)
            paste(im, b, x, y + (JDAM.height - b.height))
    paste(im, pl, DX, DY); d = ImageDraw.Draw(im)
    im = cart(im, t, ts >= 19.6); d = ImageDraw.Draw(im)
    # 정비 공구함(전경, 왼쪽 아래 크게 잘림)
    panel(d, [-20, 540, 120, 660], (RED[0], RED[1], RED[2])); d.rectangle([-20, 560, 120, 564], fill=INK); d.rectangle([30, 530, 70, 540], fill=STEEL[1], outline=INK)
    # 라벨
    nx, ny = A("nose"); cx, cy = A("cockpit")
    if 3.4 <= ts < 5.6:
        leader(d, [cx - 30, cy + 6, 150, 250]); tag(im, (100, 236), "앞뒤 2인승"); d = ImageDraw.Draw(im)
    if 14.0 <= ts < 16.8:
        leader(d, [cx - 20, cy + 26, 140, 250]); tag(im, (60, 236), "20mm 기관포"); d = ImageDraw.Draw(im)
        if ts >= 15.0:
            tx, ty = A("tail", 30, -50); leader(d, [tx, ty, 60, 200]); tag(im, (14, 186), "레이더 경보수신기"); d = ImageDraw.Draw(im)
            for r in (6, 12, 18):   # 경보: 들어오는 전파
                if int(t * 6) % 3 >= r // 6 - 1: d.arc([tx - r, ty - r, tx + r, ty + r], 200, 340, fill=RED[2])
    if 16.8 <= ts < 19.6:
        leader(d, [cx, cy, 140, 250]); tag(im, (70, 236), "야간투시장비"); d = ImageDraw.Draw(im)
        ax, ay = cx + 40, cy - 4                                                     # 데이터링크: 아군 표지로 파동
        u = seg(ts, 17.4, 18.4)
        for k, (ux, uy) in enumerate(((230, 150), (262, 190), (300, 160))):
            if u > 0: dotted(d, [(ax, ay), (ux, uy)], u, c=ALLY[2], phase=t * 8)
            if u >= 1 and int(t * 4) % 2 == 0: d.rectangle([ux - 7, uy - 6, ux + 7, uy + 6], outline=ALLY[2])
        if ts >= 18.2: tag(im, (196, 236), "데이터링크", ramp=ALLY); d = ImageDraw.Draw(im)
    if BOMB_T <= ts < 22.4:
        leader(d, [78 + DX + 20, 410, 70, 480]); tag(im, (24, 480), "JDAM(개략)"); d = ImageDraw.Draw(im)
    if BOMB_T <= t < BOMB_T + 0.3: draw_parts(d, burst(11, BOMB_T, 10, 110, 402, 60, -90, 80, g=120, life=0.3), t, GOLD)
    return im

CHECK = [("레이더", 11.2), ("기관포", 14.0), ("경보수신기", 15.0), ("야간투시", 16.8), ("데이터링크", 18.2), ("정밀유도폭탄", BOMB_T)]
def ov_hangar(o, t):
    ts = step(t)
    if ts < 5.6:
        y = int(-150 + 150 * out_back(seg(ts, 2.8, 3.2)))
        s = sign(o, [50, 14 + y, 310, 96 + y], "뼈대는 같은 비행기"); text(s, (180, 54 + y), "초음속 고등훈련기 T-50", GOLD[0], px.FB11, "mt")
        return
    if ts < 22.4:
        y = int(-150 + 150 * out_back(seg(ts, 8.4, 8.8)))
        s = sign(o, [50, 14 + y, 310, 96 + y], "같은 몸체에 하나씩 더한 것"); text(s, (180, 54 + y), "T-50 + 장비 = FA-50", INK, px.FB11, "mt")
        # ▶ 체크 목록(작전 문서 카드, 왼쪽 중간)
        if ts >= 9.0:
            u = out_back(seg(ts, 9.0, 9.4)); x0 = int(-180 + 194 * u)
            Y0 = 448; d = ImageDraw.Draw(o); d.rectangle([x0 + 3, Y0 + 3, x0 + 130 + 3, Y0 + 22 + 20 * len(CHECK) + 3], fill=INK)
            panel(d, [x0, Y0, x0 + 130, Y0 + 22 + 20 * len(CHECK)], CREAM); px.brackets(d, [x0, Y0, x0 + 130, Y0 + 22 + 20 * len(CHECK)], GOLD[1])
            text(d, (x0 + 65, Y0 + 4), "더한 장비", INK, px.FB11, "mt")
            for k, (nm, t0) in enumerate(CHECK):
                on = ts >= t0; yy = Y0 + 24 + k * 20
                d.rectangle([x0 + 8, yy + 1, x0 + 18, yy + 11], fill=GOLD[1] if on else CREAM[0], outline=INK)
                if on: text(d, (x0 + 9, yy - 1), "▶", INK, px.FB11)
                text(d, (x0 + 24, yy), nm, INK if on else CREAM[0], px.FB11)
        return
    y = int(-150 + 150 * out_back(seg(ts, 22.4, 22.8)))                              # 4.5t 게이지
    s = sign(o, [40, 14 + y, 320, 132 + y], "날개·동체 아래 무장, 최대")
    n = 4.5 * out_cubic(seg(ts, 22.7, 23.9)); big(o, (150, 74 + y), f"{n:.1f}", GOLD[1] if n >= 4.5 else CREAM[0], scale=2)
    text(s, (196, 70 + y), "t", INK, px.FB11); text(s, (110, 70 + y), "약", INK, px.FB11, "ra")
    d = ImageDraw.Draw(o); panel(d, [60, 106 + y, 300, 120 + y], NIGHT)
    d.rectangle([62, 108 + y, 62 + int(236 * n / 4.5), 118 + y], fill=GOLD[1])
    for k in range(1, 5): d.line([62 + 236 * k // 4.5, 106 + y, 62 + 236 * k // 4.5, 110 + y], fill=INK)
    if ts >= 24.0: chip(o, (W - 14, 144), "2014년 전력화 때 발표", ramp=STEEL, anchor="r")

# ---------------- 3) 코끝 레이더 단면 (11.2~14초) ----------------
def grid_bg():
    im = px.canvas((14, 22, 30)); d = ImageDraw.Draw(im)
    for x in range(0, W, 20): d.line([x, 0, x, H], fill=(22, 36, 48) if x % 100 else (36, 58, 72))
    for y in range(0, H, 20): d.line([0, y, W, y], fill=(22, 36, 48) if y % 100 else (36, 58, 72))
    return im
GRID = grid_bg()
def radar(t):
    ts = step(t); im = GRID.copy(); d = ImageDraw.Draw(im)
    cy = 250
    d.polygon([(-10, cy - 84), (150, cy - 84), (350, cy - 6), (350, cy + 6), (150, cy + 84), (-10, cy + 84)], fill=JET[1], outline=INK)   # 코 바깥
    d.polygon([(150, cy - 76), (336, cy - 4), (336, cy + 4), (150, cy + 76)], fill=NIGHT[0], outline=INK)                                # 레이돔 안(단면)
    im = px.dither(im, [-10, cy + 50, 150, cy + 84], JET[0], 0.5); d = ImageDraw.Draw(im)
    d.line([-10, cy - 82, 150, cy - 82], fill=JET[2])
    d.rectangle([120, cy - 60, 150, cy + 60], fill=STEEL[0], outline=INK)                                                                # 격벽
    a = math.radians(24 * math.sin(ts * 2.4))                                                                                            # 안테나가 고개를 돌림(12fps)
    px_, py_ = 170, cy; hx, hy = 54 * math.sin(a), 54 * math.cos(a)
    d.line([150, cy, px_, py_], fill=STEEL[2], width=5)
    d.polygon([(px_ + hx - 4, py_ - hy), (px_ + hx + 6, py_ - hy), (px_ - hx + 6, py_ + hy), (px_ - hx - 4, py_ + hy)], fill=STEEL[2], outline=INK)
    for k in range(3):                                                                                                                   # 전파(30fps)
        r = ((t * 140 + k * 50) % 150) + 20
        d.arc([px_ - r, py_ - r, px_ + r, py_ + r], -30 + math.degrees(a), 30 + math.degrees(a), fill=GOLD[2] if k == 0 else GOLD[0], width=2)
    # 레이더 화면(아래): 아군 초록 · 미식별 빨강
    sx, sy, R = 180, 456, 92
    d.ellipse([sx - R - 6, sy - R - 6, sx + R + 6, sy + R + 6], fill=STEEL[1], outline=INK); d.ellipse([sx - R, sy - R, sx + R, sy + R], fill=TAC[0], outline=INK)
    for r in (30, 60, 90): d.ellipse([sx - r, sy - r, sx + r, sy + r], outline=TAC[1])
    d.line([sx - R, sy, sx + R, sy], fill=TAC[1]); d.line([sx, sy - R, sx, sy + R], fill=TAC[1])
    sw = t * 2.2
    for k in range(10): q = sw - k * 0.05; d.line([sx, sy, sx + math.cos(q) * R, sy + math.sin(q) * R], fill=TAC[2] if k == 0 else TAC[1])
    for (bx, by, c) in ((40, -40, ALLY), (-50, 20, ALLY), (60, 50, RED)):
        if ts >= 12.2:
            if c is ALLY: d.rectangle([sx + bx - 5, sy + by - 4, sx + bx + 5, sy + by + 4], fill=c[1], outline=INK)
            else: d.polygon([(sx + bx, sy + by - 6), (sx + bx + 6, sy + by), (sx + bx, sy + by + 6), (sx + bx - 6, sy + by)], fill=c[1], outline=INK)
    if ts >= 11.8: leader(d, [px_ + 6, py_ - 50, 260, 150]); tag(im, (W - 10, 136), "레이더 안테나", anchor="r"); d = ImageDraw.Draw(im)
    if ts >= 12.6:
        leader(d, [sx + 60, sy + 50, 300, 572]); tag(im, (W - 8, 568), "미식별", ramp=(RED[1], RED[2], CREAM[2]), anchor="r"); d = ImageDraw.Draw(im)
        leader(d, [sx - 50, sy + 20, 40, 572]); tag(im, (8, 568), "아군", ramp=ALLY); d = ImageDraw.Draw(im)
    # 전경: 크게 잘린 조종석 앞 유리 틀(위 왼쪽)
    d.polygon([(-10, 120), (90, 140), (60, 168), (-10, 160)], fill=GLASSR[1], outline=INK); d.line([0, 124, 86, 142], fill=GLASSR[2])
    return im

def ov_radar(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 11.2, 11.6)))
    s = sign(o, [50, 14 + y, 310, 96 + y], "코끝을 열어 보면"); text(s, (180, 54 + y), "레이더가 들어 있다 (개략)", INK, px.FB11, "mt")

# ---------------- 4) 상황판 연표 (5.6~8.4초, 25.2~31초) ----------------
ROWS = [("2002.8", "T-50 첫 비행", 5.9, False), ("2005", "T-50 공군 배치", 6.8, False),
        ("2011", "FA-50 첫 비행", 25.5, True), ("2013.8", "FA-50 1호기", 26.4, True), ("2014.10", "원주에서 전력화", 28.3, True)]
STAMP = 29.0
def board_bg():
    im = px.canvas(NIGHT[0]); d = ImageDraw.Draw(im)
    im = px.dither(im, [0, 0, W, H], NIGHT[1], 0.4); d = ImageDraw.Draw(im)
    panel(d, [16, 150, 344, 470], STEEL, bevel=2); d.rectangle([24, 158, 336, 462], fill=TAC[0])
    for x in range(24, 336, 16): d.line([x, 158, x, 462], fill=TAC[1])
    for y in range(158, 462, 16): d.line([24, y, 336, y], fill=TAC[1])
    d.line([80, 170, 80, 450], fill=TAC[2], width=2)
    for x in (60, 300): d.rectangle([x - 3, 144, x + 3, 152], fill=STEEL[2], outline=INK)
    d.rectangle([0, 480, W, H], fill=DECKR[1]); im = px.dither(im, [0, 480, W, 520], DECKR[0], 0.4); d = ImageDraw.Draw(im)   # 책상
    return im
BOARD = board_bg()
def board(t):
    ts = step(t); im = BOARD.copy(); d = ImageDraw.Draw(im)
    for k, (yr, s_, t0, late) in enumerate(ROWS):
        if ts < t0 or (late and ts < 25.2): continue
        u = out_back(seg(ts, t0, t0 + 0.3)); y = 182 + k * 56; x = int(92 - 40 * (1 - u))
        d.ellipse([74, y - 2, 86, y + 10], fill=GOLD[1] if late else ALLY[1], outline=INK)
        panel(d, [x, y - 6, 326, y + 20], CREAM if late else (ALLY[0], ALLY[1], ALLY[2])); text(d, (x + 6, y - 2), yr, INK, px.FB11)
        text(d, (x + 76, y - 2), s_, INK, px.FB11)
    if ts >= STAMP:     # 전력화 도장 + F-5 대체
        k = 1.0 if ts >= STAMP + 2 / 12 else 1.3; sx, sy = 250, 432
        w_, h_ = int(120 * k), int(26 * k); d.rectangle([sx - w_ // 2, sy - h_ // 2, sx + w_ // 2, sy + h_ // 2], outline=RED[1], width=2)
        d.rectangle([sx - w_ // 2 + 4, sy - h_ // 2 + 4, sx + w_ // 2 - 4, sy + h_ // 2 - 4], outline=RED[1]); text(d, (sx, sy), "낡은 F-5 대체", RED[2], px.FB11, "mm")
    # 소품: 책상 위 모형 비행기·머그컵·지시봉(전경)
    small = JFLY[0].crop((20, 250, 330, 345)).resize((124, 38), Image.NEAREST); paste(im, small, 30, 492)
    d.rectangle([290, 490, 318, 526], fill=CREAM[1], outline=INK); d.arc([312, 496, 330, 516], 270, 90, fill=INK, width=3); d.line([292, 492, 316, 492], fill=CREAM[2])
    last = max([k for k, (_, _, t0, late) in enumerate(ROWS) if ts >= t0 and not (late and ts < 25.2)] or [0])
    tip = (318, 182 + last * 56 + 8 + 2 * math.sin(ts * 3))                       # 지시봉: 마지막 줄 오른쪽 끝을 가리킴
    for w_, c in ((7, INK), (4, GOLD[0])): d.line([W + 30, 640, tip[0], tip[1]], fill=c, width=w_)
    return im

def ov_board(o, t):
    ts = step(t)
    if ts < 8.4:
        y = int(-150 + 150 * out_back(seg(ts, 5.6, 6.0)))
        s = sign(o, [60, 14 + y, 300, 118 + y], "T-50 첫 비행")
        big(o, (180, 80 + y), "2002", GOLD[1], scale=2); text(s, (240, 76 + y), ".8", INK, px.FB11)
    elif ts < 28.0:
        y = int(-150 + 150 * out_back(seg(ts, 25.2, 25.6)))
        s = sign(o, [50, 14 + y, 310, 96 + y], "FA-50의 시작"); text(s, (180, 54 + y), "2011년 첫 비행 → 2013년 1호기", INK, px.FB11, "mt")
    else:
        y = int(-150 + 150 * out_back(seg(ts, 28.0, 28.4)))
        s = sign(o, [60, 14 + y, 300, 118 + y], "원주 공군기지 전력화")
        big(o, (180, 80 + y), "2014", GOLD[1], scale=2); text(s, (240, 76 + y), ".10", INK, px.FB11)

# ---------------- 타임라인 ----------------
CAPS = [(b["t"][0], b["t"][1], b["caption"], b["hl"]) for b in json.load(open("mil/specs/MD129.json", encoding="utf-8"))["beats"]]
SHAKES = [(BOMB_T, 3), (STAMP, 2)]
SFX = [(0.0, "whoosh_rise"), (0.3, "radar_ping")] + [(0.4 + i * 0.1, "tick") for i in range(11)] + [(1.5, "coin_get"), (1.6, "blip"), (2.8, "whoosh_soft"),
       (3.2, "pop_low"), (3.4, "blip"), (5.6, "pop_low")] + [(5.9, "clank"), (6.8, "clank"), (8.4, "pop_low"), (9.0, "whoosh_soft")] + \
      [(10.6, "whoosh_rise"), (11.2, "lock_beep"), (11.8, "blip"), (12.2, "radar_ping"), (12.6, "blip"), (14.0, "clank"), (15.0, "alarm_2tone"),
       (16.8, "blip"), (17.4, "zap"), (18.2, "coin_get"), (19.6, "whoosh_soft"), (BOMB_T, "clank"), (BOMB_T + 0.02, "hit_crunch"), (22.4, "pop_low")] + \
      [(22.7 + i * 0.1, "tick") for i in range(12)] + [(23.9, "coin_get"), (25.2, "pop_low"), (25.5, "clank"), (26.4, "clank"), (28.0, "pop_low"),
       (28.3, "clank"), (STAMP, "hit_crunch"), (31.0, "whoosh_rise"), (32.0, "lock_beep"), (32.2, "jingle_up")]
SILENT = [(BOMB_T - 0.2, BOMB_T), (STAMP - 0.2, STAMP)]

ZIN = (10.6, 11.2)
def scene_at(t):
    if t < 2.8: return sky(t), 180, 300, 1.0 + 0.05 * in_out(seg(t, 0, 2.8)), ov_sky
    if t < 5.6: return hangar(t), 180, 330, 1.04 - 0.04 * in_out(seg(t, 2.8, 5.6)), ov_hangar
    if t < 8.4: return board(t), 180, 320, 1.0 + 0.05 * in_out(seg(t, 5.6, 8.4)), ov_board
    if t < ZIN[0]: return hangar(t), 180, 340, 1.0 + 0.04 * in_out(seg(t, 8.4, 10.6)), ov_hangar
    if t < ZIN[1]:     # 코끝으로 파고듦(연속 줌)
        u = in_cubic(seg(t, ZIN[0], ZIN[1])); nx, ny = A("nose", -14, 0)
        return hangar(t), 180 + (nx - 180) * u, 340 + (ny - 340) * u, 1.04 + 4.5 * u, ov_hangar
    if t < 14.0:
        return radar(t), 180, 330, 1 + 0.5 * (1 - out_cubic(seg(t, ZIN[1], ZIN[1] + 0.7))), ov_radar
    if t < 22.4: return hangar(t), 180, 340, 1.0 + 0.03 * in_out(seg(t, 14.0, 22.4)), ov_hangar
    if t < 25.2: return hangar(t), 180, 380, 1.03 + 0.04 * in_out(seg(t, 22.4, 25.2)), ov_hangar
    if t < 31.0: return board(t), 180, 320, 1.0 + 0.04 * in_out(seg(t, 25.2, 31.0)), ov_board
    return sky(t), 180, 300, 1.05 - 0.05 * out_cubic(seg(t, 31.0, 32.0)), ov_sky

def overlay(out, t, fn):
    h = Image.new("RGB", (W, H), (255, 0, 255)); fn(h, t)
    key = (np.asarray(h) == (255, 0, 255)).all(-1); O = np.asarray(out).copy(); U = np.asarray(px.up(h))
    K = np.repeat(np.repeat(~key, S, 0), S, 1); O[K] = U[K]; return Image.fromarray(O)

BOUNDS = [(2.5, 2.8), (5.3, 5.6), (8.1, 8.4), (13.7, 14.0), (24.9, 25.2), (30.7, 31.0)]
def frame(t):
    im, cx, cy, z, ov = scene_at(t); out = px.cam(px.limit(im, 18), cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: nim, ncx, ncy, nz, _ = scene_at(b + 0.001); out = px.dissolve(out, px.cam(px.limit(nim, 18), ncx, ncy, nz), seg(t, a, b))
    out = px.shake(out, t, SHAKES); out = overlay(out, t, ov); return px.hud(out, t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD129", SFX, SILENT, only=[1.8, 4.2, 7.6, 10.0, 12.8, 15.6, 18.6, 21.0, 24.2, 27.4, 30.0, 33.4])
    else: px.render_video(frame, T, OUT, "MD129", SFX, SILENT, bgm="battle"); print("done")
