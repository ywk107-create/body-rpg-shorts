"""MD124 콜드 런치 (픽셀 v2, 34초, 원리 과학) → out/MD124/MD124.mp4 + contact.png
사용: python mil/px_md124.py [--preview]
흐름: 0초 밤 들판, 발사 차량의 세운 발사관에서 미사일이 불 없이 튀어 올라 공중에서 점화(간판: 점화 위치) → 발사관 속으로 줌인
→ 핫 런치 단면(함정 갑판 아래 발사관 안에서 점화, 배기 2,700℃ 넘음) → 그 불꽃이 발사관·갑판을 달굼, 고장 나면 발사관이 망가질 수도
→ 콜드 런치 단면(바닥 가스발생기가 밀어냄 ▶ 관 밖에서 점화) → 잠수함: 물 밖까지 밀어 올린 뒤 점화, 대형 탄도미사일 대부분
→ 대비 카드(관 안 점화 vs 관 밖 점화, 대신 장치가 복잡) + 질문.
사실: 미국 특허 US7398721(록히드 마틴, 핫 런치 배기 5,000°F 넘음·콜드 런치 정의·장치가 많아지는 단점), 위키백과 'Vertical launching system'·'수직발사장치'
(열 발사/냉 발사 정의, 고장 미사일이 발사관을 망가뜨릴 수 있음, 현대 ICBM·SLBM 대부분 냉 발사), 'UGM-133 Trident II'(가스→냉각수→증기로 밀어 올린 뒤 수면 위 점화),
'S-300'(발사관에서 튕겨 낸 뒤 모터 점화). 특정 한국 무기·배치·수량은 다루지 않는다. 발사대·함정·잠수함은 개략 그림. 간판·칩은 카메라 뒤 고정층."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px
from px import (W, H, S, INK, NIGHT, OLIVE, STEEL, CREAM, GOLD, SEA, HAZE, DECKR, panel, text, big, sign, tag, leader,
                seg, out_back, in_out, out_cubic, in_cubic, step, clamp, chip, oval_shadow, sprite, burst, draw_parts)
FPS, T = 30, 34.0
OUT = "out/MD124"
SKY = (INK, (18, 22, 36), (36, 42, 64))
RED = ((110, 26, 22), (190, 44, 34), (236, 96, 72))
GAS = (STEEL[1], CREAM[0], CREAM[2])
_YS, _XS = np.mgrid[0:H, 0:W]
def paste(im, spr, x, y): im.paste(spr, (int(x), int(y)), spr); return im

# ---------------- 부품 ----------------
def msl_spr(w, L):
    """세운 미사일(개략): 원뿔 머리·몸통 띠·꼬리 날개 4장 중 2장"""
    c = w // 2
    return sprite(w + 16, L + 2, [
        ([(0, L), (8, L - 34), (8, L)], STEEL), ([(w + 16, L), (w + 8, L - 34), (w + 8, L)], STEEL),
        ([(8, int(w * 1.4)), (8 + c, 0), (w + 8, int(w * 1.4)), (w + 8, L), (8, L)], CREAM),
        (("r", (8, int(w * 1.4), w + 8, int(w * 1.4) + 5)), GOLD), (("r", (8, L - 14, w + 8, L)), STEEL),
    ], sh=3)
MSL = msl_spr(20, 150); MSL_B = msl_spr(44, 300); MSL_M = msl_spr(36, 230)

def flame(d, cx, y, w, L, t):
    """아래로 뿜는 불꽃(12fps 깜박)"""
    k = 0.8 + 0.2 * math.sin(step(t) * 40)
    d.polygon([(cx - w, y), (cx, y + L * k), (cx + w, y)], fill=GOLD[1], outline=INK); d.polygon([(cx - w * 0.5, y), (cx, y + L * k * 0.6), (cx + w * 0.5, y)], fill=GOLD[2])

def sky_ground(hy=470, seed=2):
    im = px.canvas(SKY[0]); im = px.dither(im, [0, 120, W, hy], SKY[1], 0.5); im = px.dither(im, [0, hy - 110, W, hy], SKY[2], 0.35); d = ImageDraw.Draw(im)
    r = np.random.RandomState(seed)
    for _ in range(50): d.point((r.randint(0, W), r.randint(16, hy - 120)), fill=CREAM[0] if r.rand() < 0.7 else CREAM[2])
    hills = [(0, hy)] + [(x, hy - 30 - 18 * math.sin(x * 0.02 + seed)) for x in range(0, W + 1, 20)] + [(W, hy)]
    d.polygon(hills, fill=NIGHT[1], outline=INK); d.line(hills[1:-1], fill=NIGHT[2])
    for x in (20, 60, 300, 336):   # 나무 실루엣
        d.polygon([(x, hy - 10), (x + 10, hy - 52), (x + 20, hy - 10)], fill=NIGHT[0], outline=INK)
    d.rectangle([0, hy, W, H], fill=NIGHT[2]); im = px.dither(im, [0, hy + 20, W, H], NIGHT[1], 0.6); d = ImageDraw.Draw(im); d.line([0, hy, W, hy], fill=STEEL[1])
    return im

# ---------------- 1) 0~5.2초: 밤 들판, 불 없이 튀어 오른 뒤 공중 점화 ----------------
HY1 = 470; TX = 258                 # 발사관 가운데 x
TUBE = (TX - 22, 250, TX + 22, 430)  # 세운 발사관
POP, IGN = 0.5, 1.5
def launcher(d, t):
    d.rectangle([30, 400, 330, 444], fill=OLIVE[1], outline=INK); d.line([31, 401, 329, 401], fill=OLIVE[2]); d.rectangle([30, 436, 330, 444], fill=OLIVE[0])
    d.rectangle([40, 360, 120, 404], fill=OLIVE[1], outline=INK); d.rectangle([48, 368, 84, 384], fill=SEA[1], outline=INK); d.line([49, 369, 83, 369], fill=SEA[2])  # 운전실
    for x in (70, 130, 190, 290): d.ellipse([x - 20, 428, x + 20, 468], fill=NIGHT[0], outline=INK); d.ellipse([x - 8, 440, x + 8, 456], fill=STEEL[1], outline=INK)
    d.polygon([(TX - 40, 430), (TX - 20, 400), (TX + 40, 400), (TX + 40, 430)], fill=OLIVE[0], outline=INK)            # 세움 받침
    panel(d, list(TUBE), OLIVE, bevel=2); d.rectangle([TUBE[0], TUBE[1], TUBE[2], TUBE[1] + 6], fill=STEEL[1], outline=INK)
    for y in range(TUBE[1] + 30, TUBE[3], 40): d.line([TUBE[0] + 2, y, TUBE[2] - 2, y], fill=OLIVE[0])
    if t >= POP: d.rectangle([TUBE[0] + 5, TUBE[1] + 1, TUBE[2] - 5, TUBE[1] + 5], fill=NIGHT[0], outline=INK)   # 열린 관 입구

def hook(t, msl=True):
    ts = step(t); im = sky_ground(HY1); im = oval_shadow(im, 180, HY1 + 2, 160, 8, 0.7); d = ImageDraw.Draw(im); launcher(d, t)
    if msl and ts >= POP:
        u = seg(ts, POP, IGN); top = TUBE[1] - 160 * out_cubic(u) - (0 if ts < IGN else 900 * in_cubic(seg(ts, IGN, IGN + 1.6)))
        by = top + MSL.height
        if ts >= IGN and by > -40: flame(d, TX, by, 9, 46, t)
        paste(im, MSL, TX - MSL.width // 2, top); d = ImageDraw.Draw(im)
    if msl:
        im = px.smoke(im, [(POP + k * 0.04, TX + (k - 3) * 9, TUBE[1] - 6, 6, 30, (k - 3) * 10, -18, 1.8) for k in range(7)], t, c=CREAM[0], c2=CREAM[2])
        if ts >= IGN: im = px.smoke(im, [(IGN + k * 0.12, TX, TUBE[1] - 200 - k * 60 * (k < 6), 6, 22, 0, 10, 1.6) for k in range(6)], t, c=STEEL[1])
    d = ImageDraw.Draw(im)
    for x in (10, 336): d.rectangle([x, 300, x + 3, 470], fill=STEEL[1], outline=INK)    # 안테나 기둥(소품)
    # 전경: 모래주머니 더미(크게 잘림)
    for k, (x, y) in enumerate(((-30, 540), (50, 552), (130, 546), (210, 556), (290, 542), (10, 580), (100, 588), (200, 584), (300, 590))):
        d.rounded_rectangle([x, y, x + 96, y + 40], 10, fill=OLIVE[0], outline=INK); d.line([x + 8, y + 4, x + 86, y + 4], fill=OLIVE[1])
    return im

def ov_hook(o, t):
    ts = step(t); y = int(-8 * (1 - out_back(seg(ts, 0.0, 0.3))))
    s = sign(o, [14, 18 + y, 212, 118 + y], "엔진에 불이 붙는 곳")
    if ts < IGN: big(o, (113, 76 + y), "?", CREAM[0], scale=3)
    else: text(s, (113, 56 + y), "발사관 밖", GOLD[0], px.FB22, "mt"); text(s, (113, 84 + y), "공중에서", INK, px.FB11, "mt")
    if ts >= 2.6:
        y2 = int(-140 * (1 - out_back(seg(ts, 2.6, 3.0)))); s2 = sign(o, [220, 18 + y2, 346, 118 + y2], "이름")
        text(s2, (283, 52 + y2), "콜드", INK, px.FB22, "mt"); text(s2, (283, 80 + y2), "런치", INK, px.FB22, "mt")
    if ts >= 3.4: chip(o, (14, 130), "Cold launch · 냉발사")

# ---------------- 2) 5.2~17초: 핫 런치 단면(함정 갑판 아래 발사관) ----------------
DECK = 170; CELL = (126, DECK, 234, 560)     # 발사관 안쪽
UP = (250, DECK, 282, 560)                     # 배기 통로
IGN2, LEAVE = 5.9, 6.8
def hot(t):
    ts = step(t); im = px.canvas(DECKR[0]); d = ImageDraw.Draw(im)
    im = px.dither(im, [0, 0, W, DECK], SKY[1], 0.6); d = ImageDraw.Draw(im)      # 갑판 위 밤하늘
    d.rectangle([0, DECK - 6, W, DECK + 6], fill=HAZE[1], outline=INK); d.line([0, DECK - 5, W, DECK - 5], fill=HAZE[2])
    for x in range(0, W, 30): d.rectangle([x, DECK - 34, x + 3, DECK - 6], fill=STEEL[1], outline=INK)   # 갑판 난간
    d.line([0, DECK - 34, W, DECK - 34], fill=STEEL[2], width=2)
    # 배 안쪽 벽(리벳) + 옆 발사관(다른 미사일)
    for y in range(DECK + 20, H, 26):
        for x in range(8, W, 26): d.point((x, y), fill=DECKR[2])
    for x0 in (14, 296):
        panel(d, [x0, DECK + 6, x0 + 56, 560], HAZE, bevel=2); d.rectangle([x0 + 6, DECK + 30, x0 + 50, 540], fill=DECKR[0], outline=INK)
        paste(im, MSL_M.resize((40, 200), Image.NEAREST), x0 + 8, 330); d = ImageDraw.Draw(im)
    # 발사관 벽·배기 통로(뜨거워지면 금색·빨강 디더)
    heat = seg(ts, 6.2, 8.0) if ts < 14.0 else 1.0
    panel(d, [CELL[0] - 10, DECK + 6, CELL[2] + 10, 572], HAZE, bevel=2); d.rectangle(CELL, fill=DECKR[0], outline=INK)
    panel(d, [UP[0] - 6, DECK + 6, UP[2] + 6, 572], HAZE, bevel=1); d.rectangle(UP, fill=DECKR[0], outline=INK)
    d.rectangle([CELL[0], 560, UP[2], 580], fill=DECKR[0], outline=INK)        # 바닥 배기실(통로로 이어짐)
    if 11.0 <= ts < 14.0 or ts >= 14.0:
        g = seg(ts, 11.0, 12.6) if ts < 14.0 else seg(ts, 14.6, 16.0)
        for box in ([CELL[0] - 10, DECK + 6, CELL[0], 572], [CELL[2], DECK + 6, CELL[2] + 10, 572], [UP[0] - 6, DECK + 6, UP[2] + 6, 572], [0, DECK - 6, W, DECK + 6]):
            im = px.dither(im, box, RED[1], 0.25 + 0.5 * g); im = px.dither(im, box, GOLD[1], 0.25 * g)
        d = ImageDraw.Draw(im)
        for k in range(5):   # 열 아지랑이(12fps)
            x = 40 + k * 70; yy = DECK - 40 - (int(ts * 12) * 3 + k * 7) % 30; d.line([x, yy, x + 4, yy - 6, x, yy - 12], fill=GOLD[0])
    # 미사일
    if ts < 11.0:
        my = 556 - MSL_B.height - (0 if ts < LEAVE else 900 * in_cubic(seg(ts, LEAVE, LEAVE + 1.2)))
        if ts >= IGN2:
            flame(d, (CELL[0] + CELL[2]) // 2, my + MSL_B.height, 18, 40, t)
            v = seg(ts, IGN2, IGN2 + 0.5); d.rectangle([CELL[0] + 2, 560, CELL[0] + 2 + (UP[2] - CELL[0] - 4) * v, 578], fill=GOLD[1])   # 배기실 → 통로
            if v >= 1:
                hy_ = 576 - (576 - DECK) * seg(ts, IGN2 + 0.5, IGN2 + 1.0); d.rectangle([UP[0] + 2, hy_, UP[2] - 2, 576], fill=GOLD[1]); im = px.dither(im, [UP[0] + 2, hy_, UP[2] - 2, 576], GOLD[2], 0.4)
                d = ImageDraw.Draw(im)
                if ts < 9.5: draw_parts(d, burst(3, IGN2 + 1.0, 24, (UP[0] + UP[2]) / 2, DECK - 8, 120, -90, 30, g=40, life=1.2), t, (STEEL[1], GOLD[1], GOLD[2]))
        paste(im, MSL_B, (CELL[0] + CELL[2]) // 2 - MSL_B.width // 2, my); d = ImageDraw.Draw(im)
        if ts >= LEAVE: im = px.smoke(im, [(LEAVE + k * 0.1, 180 + (k - 4) * 12, DECK - 10, 8, 34, (k - 4) * 10, -16, 2.2) for k in range(9)], t, c=STEEL[1], c2=CREAM[0])
    elif ts >= 14.0:   # 고장: 관 안에서 불붙은 채 멈춤
        my = 556 - MSL_B.height - 20 * out_back(seg(ts, 14.2, 14.5))
        flame(d, (CELL[0] + CELL[2]) // 2, my + MSL_B.height, 18, 30, t)
        paste(im, MSL_B, (CELL[0] + CELL[2]) // 2 - MSL_B.width // 2, my); d = ImageDraw.Draw(im)
        n = int(6 * seg(ts, 15.0, 16.4))
        for k in range(n):   # 관 벽 금
            x = CELL[0] - 4 if k % 2 else CELL[2] + 4; y0 = 300 + k * 40
            d.line([x, y0, x + (6 if k % 2 else -6), y0 + 10, x, y0 + 20, x + (4 if k % 2 else -4), y0 + 28], fill=INK, width=2)
        if int(ts * 4) % 2: d.rectangle([CELL[0] - 10, DECK - 16, CELL[2] + 10, DECK - 8], fill=RED[1], outline=INK)    # 경고등
    # 전경: 크게 잘린 갑판 장비(왼쪽 아래)
    d.polygon([(0, H), (0, 590), (90, 582), (120, H)], fill=HAZE[0], outline=INK); d.line([2, 592, 88, 584], fill=HAZE[2])
    d.polygon([(W, H), (W, 600), (300, 596), (280, H)], fill=HAZE[0], outline=INK)
    return im

def ov_hot(o, t):
    ts = step(t)
    if ts < 8.0:
        y = int(-150 + 150 * out_back(seg(ts, 5.2, 5.6))); s = sign(o, [14, 18 + y, 212, 112 + y], "보통 방식")
        text(s, (113, 52 + y), "핫 런치", INK, px.FB22, "mt")
        if ts >= IGN2: chip(o, (W - 14, 26), "관 안에서 점화", ramp=RED, anchor="r")
    elif ts < 11.0:
        y = int(-150 + 150 * out_back(seg(ts, 8.0, 8.4))); s = sign(o, [14, 18 + y, 212, 118 + y], "배기 불꽃 온도")
        n = 2700 if ts >= 9.4 else int(2700 * seg(ts, 8.4, 9.4)); bx = big(o, (104, 78 + y), f"{n:,}", GOLD[0] if ts >= 9.4 else INK, scale=2)
        text(s, (bx[2] + 2, bx[3] - 22), "℃", INK, px.FB22)
        if ts >= 9.4: text(s, (113, 100 + y), "넘게", INK, px.FB11, "mt")
        if ts >= 9.8: chip(o, (W - 14, 26), "5,000°F 이상", ramp=STEEL, anchor="r")
    elif ts < 14.0:
        y = int(-150 + 150 * out_back(seg(ts, 11.0, 11.4))); s = sign(o, [14, 18 + y, 212, 112 + y], "그 불꽃이")
        text(s, (113, 52 + y), "관·갑판을 달군다", INK, px.FB11, "mt"); text(s, (113, 72 + y), "배기 통로 필요", INK, px.FB11, "mt")
    else:
        y = int(-150 + 150 * out_back(seg(ts, 14.0, 14.4))); s = sign(o, [14, 18 + y, 212, 112 + y], "엔진이 고장 나면")
        text(s, (113, 52 + y), "발사관 손상", RED[1], px.FB22, "mt")
        if ts >= 15.0: chip(o, (W - 14, 26), "! 관 안에 갇힌 불꽃", ramp=RED, anchor="r")

# ---------------- 3) 17~24초: 콜드 런치 단면 ----------------
CT = (140, 300, 220, 560)    # 발사관 안쪽
GEN, OUTT, IGN3 = 17.6, 19.2, 20.2
def cold(t):
    ts = step(t); im = sky_ground(560, seed=5); d = ImageDraw.Draw(im)
    # 발사관 단면 + 받침대
    panel(d, [CT[0] - 12, CT[1], CT[2] + 12, 600], OLIVE, bevel=2); d.rectangle(CT, fill=NIGHT[0], outline=INK)
    d.polygon([(CT[0] - 60, 600), (CT[0] - 12, 540), (CT[2] + 12, 540), (CT[2] + 60, 600)], fill=OLIVE[0], outline=INK)
    gy = 520; panel(d, [CT[0] + 6, gy, CT[2] - 6, 556], STEEL, bevel=1); d.rectangle([CT[0] + 30, gy + 8, CT[2] - 30, gy + 24], fill=GOLD[0] if ts < GEN else GOLD[2], outline=INK)  # 가스발생기
    # 가스(크림 디더)가 피스톤 아래를 채움
    rise = 0.0 if ts < GEN else (CT[1] - 120) * 0 + 300 * in_out(seg(ts, GEN + 0.2, OUTT + 0.4))
    py = 510 - min(rise, 210)                                                  # 피스톤(받침판) 위치: 관 끝에서 멈춤
    if ts >= GEN:
        m = (_XS > CT[0]) & (_XS < CT[2]) & (_YS > py) & (_YS < gy)
        im = px.dither_mask(im, m, CREAM[0], 0.8); im = px.dither_mask(im, m & (_YS < py + 40), CREAM[2], 0.5); d = ImageDraw.Draw(im)
        for k in range(8):   # 가스 화살표(30fps)
            yy = gy - ((t - GEN) * 160 + k * 20) % max(20, gy - py); d.line([CT[0] + 12 + k * 7, yy, CT[0] + 12 + k * 7, yy - 6], fill=INK)
    d.rectangle([CT[0] + 1, py - 6, CT[2] - 1, py], fill=STEEL[2], outline=INK)
    # 미사일: 관 끝까지 밀려 나간 뒤 관성으로 조금 더 오르고, 점화
    if ts < OUTT + 0.4: my = py - 6 - MSL_M.height
    else:
        u = seg(ts, OUTT + 0.4, IGN3); my = 300 - 6 - MSL_M.height - 60 * out_cubic(u) - (0 if ts < IGN3 else 800 * in_cubic(seg(ts, IGN3, IGN3 + 1.4)))
    if ts >= IGN3: flame(d, (CT[0] + CT[2]) // 2, my + MSL_M.height, 14, 44, t)
    paste(im, MSL_M, (CT[0] + CT[2]) // 2 - MSL_M.width // 2, my); d = ImageDraw.Draw(im)
    if ts >= OUTT + 0.2: im = px.smoke(im, [(OUTT + 0.2 + k * 0.05, 180 + (k - 3) * 10, CT[1] - 4, 6, 26, (k - 3) * 12, -10, 1.6) for k in range(7)], t, c=CREAM[0])
    d = ImageDraw.Draw(im)
    leader(d, [CT[2] - 10, gy + 16, 290, 470]); tag(im, (W - 8, 462), "가스발생기", anchor="r")
    # 전경: 잘린 발사 차량 옆판(오른쪽)·사다리(왼쪽)
    d.polygon([(W, 560), (300, 566), (290, H), (W, H)], fill=OLIVE[0], outline=INK); d.line([302, 568, W, 562], fill=OLIVE[2])
    for y in range(470, H, 20): d.line([20, y, 50, y], fill=STEEL[1], width=2)
    d.line([20, 460, 20, H], fill=STEEL[2], width=3); d.line([50, 460, 50, H], fill=STEEL[2], width=3)
    return im

def ov_cold(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 17.0, 17.4)))
    s = sign(o, [14, 18 + y, 212, 112 + y], "콜드 런치 순서")
    d = ImageDraw.Draw(o)
    for k, (s_, t0) in enumerate((("가스발생기 작동", GEN), ("가스가 밀어냄", GEN + 0.4), ("관 밖에서 점화", IGN3))):
        on = ts >= t0; c = INK if on else CREAM[0]
        text(d, (30, 48 + y + k * 20), ("▶ " if on else "· ") + s_, GOLD[0] if on and k == 2 else c, px.FB11)

# ---------------- 4) 24~30초: 잠수함 — 물 밖에서 점화 ----------------
SURF = 310; SUBY = 500
OUT4, BREACH, IGN4 = 24.3, 25.5, 26.0
SUB = sprite(520, 110, [(("e", (0, 10, 520, 110)), DECKR), (("r", (150, 0, 250, 40)), DECKR), (("r", (196, 4, 236, 12)), STEEL)], sh=6)
def sub(t):
    ts = step(t); im = px.canvas(SKY[0]); im = px.dither(im, [0, 60, W, SURF], SKY[1], 0.5); im = px.dither(im, [0, SURF - 50, W, SURF], SKY[2], 0.4); d = ImageDraw.Draw(im)
    d.rectangle([0, SURF, W, H], fill=SEA[1]); im = px.dither(im, [0, SURF + 60, W, H], SEA[0], 0.5); im = px.dither(im, [0, SURF + 240, W, H], INK, 0.35); d = ImageDraw.Draw(im)
    for x in range(0, W, 2): yy = SURF + int(2 * math.sin(x * 0.1 + t * 3)); d.line([x, yy, x + 1, yy], fill=CREAM[2])
    for k in range(18): r_ = np.random.RandomState(k); d.point((r_.randint(0, W), (r_.randint(SURF + 10, H) - int(ts * 20)) % (H - SURF) + SURF), fill=SEA[2])
    # 잠수함(크게, 좌우가 잘림) + 열린 발사관 뚜껑
    paste(im, SUB, -40, SUBY); d = ImageDraw.Draw(im); hx = 120
    d.rectangle([hx, SUBY + 4, hx + 40, SUBY + 14], fill=NIGHT[0], outline=INK); d.polygon([(hx + 40, SUBY + 4), (hx + 58, SUBY - 14), (hx + 62, SUBY - 10), (hx + 44, SUBY + 6)], fill=STEEL[1], outline=INK)
    cx = hx + 20
    if ts >= OUT4:
        u = seg(ts, OUT4, BREACH)
        top = (SUBY - 20) + ((SURF - 10 - MSL.height) - (SUBY - 20)) * in_out(u) - (0 if ts < IGN4 else 900 * in_cubic(seg(ts, IGN4, IGN4 + 1.6)))
        for k in range(14):   # 증기·가스 거품 줄(아래로 남음)
            by = SUBY - ((ts - OUT4) * 140 + k * 18) % max(30, SUBY - max(top + MSL.height, SURF + 4))
            if by > SURF + 4: d.ellipse([cx - 3 + (k % 3) * 3, by - 3, cx + 2 + (k % 3) * 3, by + 2], outline=CREAM[2])
        if ts >= IGN4: flame(d, cx, top + MSL.height, 9, 40, t)
        paste(im, MSL, cx - MSL.width // 2, top); d = ImageDraw.Draw(im)
        if ts >= BREACH: draw_parts(d, burst(8, BREACH, 30, cx, SURF, 140, -90, 50, g=260, life=1.0), t, (SEA[2], CREAM[1], CREAM[2]))
        if ts >= IGN4: im = px.smoke(im, [(IGN4 + k * 0.1, cx, SURF - 20 - k * 30, 8, 28, (k % 3 - 1) * 8, -6, 2.4) for k in range(7)], t, c=STEEL[1], c2=CREAM[0])
    d = ImageDraw.Draw(im); leader(d, [hx + 50, SUBY - 8, 250, 400]); tag(im, (W - 10, 392), "잠수함 발사관", anchor="r")
    # 전경: 바닷속 해초 실루엣
    for x in (10, 40, 300, 340):
        sw = 4 * math.sin(ts * 2 + x); d.line([x, H, x + sw, 560], fill=NIGHT[1], width=6); d.line([x + 1, H, x + sw + 1, 566], fill=NIGHT[2], width=2)
    return im

def ov_sub(o, t):
    ts = step(t)
    if ts < 27.0:
        y = int(-150 + 150 * out_back(seg(ts, 24.0, 24.4))); s = sign(o, [14, 18 + y, 212, 112 + y], "잠수함 미사일")
        text(s, (113, 50 + y), "물 밖에서 점화", INK, px.FB22, "mt")
        if ts >= OUT4 + 0.3: chip(o, (W - 14, 26), "가스 + 냉각수 → 증기", ramp=STEEL, anchor="r")
    else:
        y = int(-150 + 150 * out_back(seg(ts, 27.0, 27.4))); s = sign(o, [14, 18 + y, 212, 112 + y], "대형 탄도미사일")
        text(s, (113, 50 + y), "대부분 콜드", INK, px.FB22, "mt")
        if ts >= 27.6: chip(o, (W - 14, 26), "ICBM · SLBM", anchor="r")

# ---------------- 5) 30~34초: 대비 ----------------
def ov_end(o, t):
    ts = step(t); u = out_back(seg(ts, 30.2, 30.7)); yy = int(18 - 140 * (1 - u))
    s = sign(o, [14, yy, 346, yy + 100], "불을 언제 켜나")
    text(s, (95, yy + 40), "핫 런치", INK, px.FB11, "mt"); text(s, (95, yy + 58), "관 안에서", RED[1], px.FB22, "mt")
    text(s, (265, yy + 40), "콜드 런치", INK, px.FB11, "mt"); text(s, (265, yy + 58), "관 밖에서", GOLD[0], px.FB22, "mt")
    d = ImageDraw.Draw(o); d.line([180, yy + 34, 180, yy + 90], fill=CREAM[0], width=2)
    if ts >= 31.2: chip(o, (W - 14, yy + 108), "대신 장치가 더 많고 복잡", ramp=STEEL, anchor="r")

# ---------------- 타임라인 ----------------
CAPS = [(0, 2.6, "미사일이 불도 안 켜고 튀어 오른다?", "불도 안 켜고"), (2.6, 5.2, "이름은 '콜드 런치', 차가운 발사", "콜드 런치"),
        (5.2, 8.0, "보통은 발사관 안에서 엔진을 켠다", "발사관 안"), (8.0, 11.0, "이때 배기 불꽃은 2,700℃가 넘는다", "2,700℃"),
        (11.0, 14.0, "그 불꽃이 발사관과 갑판을 달군다", "달군다"), (14.0, 17.0, "엔진이 고장 나면 발사관이 망가질 수도", "망가질 수도"),
        (17.0, 20.5, "콜드 런치는 가스의 힘으로 먼저 밀어낸다", "가스의 힘"), (20.5, 24.0, "엔진은 발사관을 빠져나온 뒤에 켠다", "빠져나온 뒤"),
        (24.0, 27.0, "잠수함 미사일은 물 밖에서 점화한다", "물 밖"), (27.0, 30.0, "요즘 대형 탄도미사일 대부분이 이 방식", "대부분"),
        (30.0, T, "불을 켜는 순간, 여러분이라면 어느 쪽?", "어느 쪽")]
SHAKES = [(IGN, 2), (IGN2, 3), (15.0, 2), (IGN3, 2), (BREACH, 2), (IGN4, 2)]
SFX = [(0.0, "whoosh_soft"), (POP, "pop_low"), (POP + 0.05, "whoosh_rise"), (IGN, "launch_roar"), (2.6, "pop_8bit"), (3.4, "blip"), (4.2, "whoosh_rise"),
       (5.2, "pop_low"), (IGN2, "launch_roar"), (LEAVE, "whoosh_rise"), (8.0, "pop_low")] + [(8.4 + i * 0.1, "tick") for i in range(10)] + [(9.4, "coin_get"), (9.8, "blip"),
       (11.0, "pop_low"), (11.4, "buzz_down"), (14.0, "pop_low"), (14.2, "zap"), (15.0, "alarm_2tone"), (16.8, "whoosh_soft"),
       (17.0, "pop_low"), (GEN, "clank"), (GEN + 0.2, "whoosh_rise"), (OUTT + 0.2, "pop_low"), (IGN3, "launch_roar"), (23.8, "whoosh_soft"),
       (24.0, "pop_low"), (OUT4, "whoosh_soft"), (BREACH, "pop_8bit"), (IGN4, "launch_roar"), (27.0, "pop_low"), (27.6, "blip"), (29.8, "whoosh_soft"), (30.2, "pop_low"), (30.7, "jingle_up"), (31.2, "blip")]
SILENT = [(IGN - 0.2, IGN), (IGN2 - 0.2, IGN2), (IGN3 - 0.2, IGN3)]

ZIN = (4.2, 5.2)
def scene_at(t):
    if t < ZIN[0]:
        z = 1.0 + 0.06 * in_out(seg(t, 0, ZIN[0])); return hook(t), 180, 360, z, ov_hook
    if t < ZIN[1]:   # 빈 발사관 입구로 파고들어 → 발사관 단면
        u = in_cubic(seg(t, ZIN[0], ZIN[1])); return hook(t), 180 + (TX - 180) * u, 360 + (TUBE[1] + 3 - 360) * u, 1.06 + 5.0 * u, ov_hook
    if t < 17.0:
        z = 1.0 + 0.5 * (1 - out_cubic(seg(t, ZIN[1], ZIN[1] + 0.8))) + 0.06 * in_out(seg(t, 14.0, 16.8)); return hot(t), 180, 360, z, ov_hot
    if t < 24.0:
        z = 1.08 - 0.08 * out_cubic(seg(t, 17.0, 17.8)); return cold(t), 180, 360 if t < OUTT else 360 - 40 * in_out(seg(t, OUTT, IGN3)), z, ov_cold
    if t < 30.0:
        z = 1.0 + 0.05 * in_out(seg(t, 24.0, 30.0)); return sub(t), 180, 330, z, ov_sub
    z = 1.06 - 0.06 * out_cubic(seg(t, 30.0, 31.0)); return hook(t, msl=False), 180, 360, z, ov_end

def overlay(out, t, fn):
    """간판·칩: 카메라 줌·흔들림과 무관하게 화면에 고정"""
    h = Image.new("RGB", (W, H), (255, 0, 255)); fn(h, t)
    key = (np.asarray(h) == (255, 0, 255)).all(-1); O = np.asarray(out).copy(); U = np.asarray(px.up(h))
    K = np.repeat(np.repeat(~key, S, 0), S, 1); O[K] = U[K]; return Image.fromarray(O)

BOUNDS = [(16.7, 17.0), (23.7, 24.0), (29.7, 30.0)]
def frame(t):
    im, cx, cy, z, ov = scene_at(t); out = px.cam(px.limit(im), cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: nim, ncx, ncy, nz, _ = scene_at(b + 0.001); out = px.dissolve(out, px.cam(px.limit(nim), ncx, ncy, nz), seg(t, a, b))
    out = px.shake(out, t, SHAKES); out = overlay(out, t, ov); return px.hud(out, t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD124", SFX, SILENT, only=[0.3, 1.2, 2.2, 4.0, 6.4, 9.8, 12.5, 15.8, 18.4, 20.6, 22.0, 25.2, 26.6, 28.5, 33.9])
    else: px.render_video(frame, T, OUT, "MD124", SFX, SILENT, bgm="daily3"); print("done")
