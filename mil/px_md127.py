"""MD127 크레모아는 왜 한쪽으로만 터질까 (병기 해부, 픽셀 v2, 34초) → out/MD127/MD127.mp4 + contact.png
사용: python mil/px_md127.py [--preview]
흐름: 0초 전술 격자(위에서 본 지도) 위 크레모아 표지에서 60도 부채꼴이 열림(간판 60°) → 둥근 폭발물은 사방(360°)으로 퍼지는 고리
→ 해 질 녘 풀밭, 다리를 편 크레모아 정면(휜 상자·'FRONT TOWARD ENEMY'·격발선·전경 격발기) → 윗면으로 줌인 = 위에서 자른 단면
(뒤 폭약 층 · 앞 강철 구슬 층, 휜 띠) → 0.2초 무음 뒤 폭약이 터지며 구슬이 휜 면을 따라 바깥으로 = 60도 부채꼴(▶ 단계 목록)
→ 전술 격자: 50m 앞에서 폭 약 50m(높이 약 2m 카드) → 격발선 약 30m 뒤 아군 표지(초록)에서 격발기 → 다시 정면: 앞면 글씨 = 놓는 방향
→ 마지막 카드(둥근 폭발물 360° / 크레모아 60°) + '앞면 = 적 쪽' 도장.
사실: 미 육군 교범 FM 23-23(archive.org 전문)·위키백과(Claymore mine 영·한) 중 2곳 이상 일치한 것만. 지뢰·격발기·풀밭은 개략 그림.
간판·칩은 카메라 뒤 고정층(overlay)에 그린다. 카메라·입자 30fps, 물체 12fps 스텝."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px
from px import (W, H, S, INK, NIGHT, STEEL, CREAM, GOLD, OLIVE, panel, screw, text, big, sign, tag, leader,
                seg, out_back, in_out, out_cubic, in_cubic, step, clamp, chip, burst, draw_parts, star, oval_shadow, dotted)
FPS, T = 30, 34.0
OUT = "out/MD127"
TAC = ((10, 20, 18), (22, 40, 36), (44, 78, 66))          # 전술 격자 바탕
GRASS = ((24, 34, 18), (46, 64, 30), (84, 108, 50))       # 풀밭
DUSK = ((26, 24, 34), (60, 50, 60), (150, 98, 70))        # 해 질 녘 하늘
C4 = ((150, 144, 120), (204, 198, 172), (236, 232, 214))  # 폭약 층(흰 반죽)
RED = ((110, 26, 22), (190, 44, 34), (236, 96, 72))       # 도장·적 방향
ALLY = ((30, 70, 40), (56, 130, 70), (120, 190, 120))     # 아군 표지(초록)
_YS, _XS = np.mgrid[0:H, 0:W]

# ---------------- 1) 전술 격자: 위에서 본 지도 (0~5.6초, 22.4~28초) ----------------
MX, MY, PPM = 180, 430, 4          # 지뢰 위치, 1m = 4px
def tac_bg():
    im = px.canvas(TAC[0]); d = ImageDraw.Draw(im)
    for x in range(0, W, 20): d.line([x, 0, x, H], fill=TAC[1] if x % 100 != 80 else TAC[2])
    for y in range(10, H, 20): d.line([0, y, W, y], fill=TAC[1] if y % 100 != 30 else TAC[2])
    im = px.dither(im, [0, 0, W, H], TAC[0], 0.25); d = ImageDraw.Draw(im)
    for m in (10, 20, 30, 40, 50):   # 거리 고리(레이더처럼)
        r = m * PPM; d.arc([MX - r, MY - r, MX + r, MY + r], 200, 340, fill=TAC[2])
        text(d, (MX + int(r * 0.5) + 4, MY - int(r * 0.87) - 6), f"{m}m", TAC[2], px.F11)
    # 전경: 크게 잘린 각도기(왼쪽 아래) + 자(오른쪽 아래)
    d.pieslice([-120, 470, 160, 750], 180, 360, fill=CREAM[1], outline=INK); d.pieslice([-70, 520, 110, 700], 180, 360, fill=TAC[0], outline=INK)
    for a in range(180, 361, 10):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); L = 14 if a % 30 == 0 else 7
        d.line([20 + ca * 140, 610 + sa * 140, 20 + ca * (140 - L), 610 + sa * (140 - L)], fill=INK)
    im = px.dither(im, [0, 560, 170, H], CREAM[0], 0.35); d = ImageDraw.Draw(im)
    d.polygon([(220, H), (W + 10, 520), (W + 10, 560), (262, H)], fill=STEEL[1], outline=INK)
    for k in range(10): x = 240 + k * 12; d.line([x, H - 6 - k * 7, x + 6, H - 10 - k * 7], fill=INK)
    return im
TACI = tac_bg()

def fan_mask(cx, cy, r0, r1, half):
    dx, dy = _XS - cx, cy - _YS; rr = np.hypot(dx, dy); ang = np.degrees(np.arctan2(dx, np.maximum(dy, 1e-6)))
    return (rr >= r0) & (rr < r1) & (np.abs(ang) <= half) & (dy > 0)

def mine_icon(d, x, y, s=1.0):
    """위에서 본 크레모아 표지: 휜 띠(앞이 위)"""
    pts = [(x + (k - 6) * 3 * s, y - 4 * s * math.cos((k - 6) / 6 * 1.0)) for k in range(13)]
    d.line(pts, fill=INK, width=int(7 * s)); d.line(pts, fill=OLIVE[2], width=int(4 * s))

def unit(d, x, y, ramp=ALLY):
    d.rectangle([x - 11, y - 8, x + 11, y + 8], fill=ramp[1], outline=INK); d.rectangle([x - 9, y - 6, x + 9, y - 5], fill=ramp[2])

def tac(t):
    ts = step(t); im = TACI.copy(); d = ImageDraw.Draw(im)
    for x in range(MX - 30, MX + 31, 60): d.polygon([(x - 6, 40), (x + 6, 40), (x, 28)], fill=RED[1], outline=INK)  # 적 방향(위)
    text(d, (MX, 46), "적 방향", RED[2], px.FB11, "mt")
    if ts < 2.8:                                     # 60도 부채꼴이 열림
        half = 30 * out_back(seg(ts, 0.3, 1.4), 1.2); r1 = 50 * PPM * out_cubic(seg(ts, 0.2, 1.2))
        im = px.dither_mask(im, fan_mask(MX, MY, 6, r1, half), GOLD[1], 0.45); d = ImageDraw.Draw(im)
        for sg in (-1, 1):
            a = math.radians(half * sg); d.line([MX, MY, MX + math.sin(a) * r1, MY - math.cos(a) * r1], fill=GOLD[2])
        r_ = np.random.RandomState(3)
        for k in range(40):   # 구슬 점(12fps)
            a = math.radians(r_.uniform(-half, half)); rr = r1 * r_.uniform(0.3, 1.0)
            d.rectangle([MX + math.sin(a) * rr - 1, MY - math.cos(a) * rr - 1, MX + math.sin(a) * rr + 1, MY - math.cos(a) * rr + 1], fill=GOLD[2])
    elif ts < 5.6:                                   # 둥근 폭발물: 사방 고리
        cx, cy = MX, 300
        for k in range(3):
            u = seg(ts, 3.0 + k * 0.5, 4.4 + k * 0.5)
            if u <= 0: continue
            r = 20 + 130 * out_cubic(u); d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=CREAM[2] if k == 0 else CREAM[0], width=2)
        im = px.dither_mask(im, (np.hypot(_XS - cx, _YS - cy) < 20 + 130 * out_cubic(seg(ts, 3.0, 4.4))), CREAM[0], 0.25); d = ImageDraw.Draw(im)
        d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=STEEL[1], outline=INK); d.ellipse([cx - 8, cy - 9, cx - 2, cy - 3], fill=STEEL[2])
        for k in range(16):
            a = 2 * math.pi * k / 16; rr = 20 + 130 * out_cubic(seg(ts, 3.0, 4.4))
            if rr > 24: d.rectangle([cx + math.cos(a) * rr - 2, cy + math.sin(a) * rr - 2, cx + math.cos(a) * rr + 2, cy + math.sin(a) * rr + 2], fill=CREAM[2], outline=INK)
        if ts >= 3.8: leader(d, [cx + 100, cy + 100, 300, 470]); tag(im, (W - 10, 470), "사방으로", anchor="r"); d = ImageDraw.Draw(im)
    else:                                            # 22.4~28: 실제 거리로 보기
        im = px.dither_mask(im, fan_mask(MX, MY, 6, 50 * PPM, 30), GOLD[1], 0.32); d = ImageDraw.Draw(im)
        for sg in (-1, 1): a = math.radians(30 * sg); d.line([MX, MY, MX + math.sin(a) * 200, MY - math.cos(a) * 200], fill=GOLD[2])
        y50 = MY - 50 * PPM; hw = 25 * PPM * out_cubic(seg(ts, 22.8, 23.6))
        if hw > 1:
            d.line([MX - hw, y50, MX + hw, y50], fill=GOLD[2], width=3)
            for sx in (-1, 1): d.line([MX + sx * hw, y50 - 6, MX + sx * hw, y50 + 6], fill=GOLD[2], width=2)
        if 23.6 <= ts < 25.2: leader(d, [MX + 60, y50, 300, 130]); tag(im, (W - 10, 124), "폭 약 50m", anchor="r"); d = ImageDraw.Draw(im)
        if ts >= 25.2:                               # 격발선 약 30m 뒤 → 아군 표지
            u = out_cubic(seg(ts, 25.3, 26.3)); wy = MY + 30 * PPM * u
            dotted(d, [(MX, MY + 4), (MX + 10, MY + 40), (MX - 6, MY + 80), (MX, MY + 120)], u, c=CREAM[1])
            if u >= 1: unit(d, MX, MY + 128); leader(d, [MX + 14, MY + 128, 280, MY + 128]); tag(im, (W - 10, MY + 120), "격발기", anchor="r"); d = ImageDraw.Draw(im)
            if ts >= 26.3: leader(d, [MX - 6, MY + 60, 60, MY + 60]); tag(im, (10, MY + 52), "선 약 30m"); d = ImageDraw.Draw(im)
    mine_icon(d, MX, MY, 1.4)
    return im

def ov_tac(o, t):
    ts = step(t)
    if ts < 2.8:
        y = int(-6 * (1 - out_back(seg(ts, 0.0, 0.3))))
        s = sign(o, [60, 14 + y, 300, 118 + y], "강철 구슬 수백 개, 퍼지는 각도")
        n = int(60 * out_cubic(seg(ts, 0.3, 1.4))); big(o, (176, 80 + y), f"{n}", GOLD[1] if n >= 60 else CREAM[0], scale=2)
        text(s, (204, 62 + y), "°", INK, px.FB11)
        if ts >= 1.6: chip(o, (W - 14, 130), "위에서 본 지도 · 개략", ramp=STEEL, anchor="r")
    elif ts < 5.6:
        y = int(-150 + 150 * out_back(seg(ts, 2.8, 3.2)))
        s = sign(o, [70, 14 + y, 290, 96 + y], "공처럼 둥근 폭발물은"); text(s, (180, 54 + y), "사방 360°로 퍼진다", INK, px.FB11, "mt")
    elif ts < 25.2:
        y = int(-150 + 150 * out_back(seg(ts, 22.4, 22.8)))
        s = sign(o, [50, 14 + y, 310, 110 + y], "50m 앞에서 퍼진 폭")
        big(o, (130, 72 + y), "50", GOLD[1], scale=2); text(s, (156, 66 + y), "m", INK, px.FB11)
        text(s, (196, 50 + y), "높이 약 2m", INK, px.FB11); text(s, (196, 70 + y), "폭 약 50m", GOLD[0], px.FB11)
    else:
        y = int(-150 + 150 * out_back(seg(ts, 25.2, 25.6)))
        s = sign(o, [50, 14 + y, 310, 96 + y], "누르는 사람이 터뜨린다"); text(s, (180, 54 + y), "선 끝 격발기를 손으로", INK, px.FB11, "mt")

# ---------------- 2) 해 질 녘 풀밭, 크레모아 정면 (5.6~11.2초, 28~34초) ----------------
CX0, CX1, CYT, CYB = 52, 308, 262, 384     # 앞면 상자
def field_bg():
    im = px.canvas(DUSK[1]); im = px.dither(im, [0, 0, W, 120], DUSK[0], 0.55); im = px.dither(im, [0, 200, W, 300], DUSK[2], 0.25); d = ImageDraw.Draw(im)
    d.ellipse([250, 210, 300, 260], fill=DUSK[2], outline=INK)                               # 지는 해
    tree = [(0, 300)] + [(x, 268 - (18 if (x // 20) % 2 else 6) - (x * 7 % 13)) for x in range(0, W + 20, 20)] + [(W, 300)]
    d.polygon(tree, fill=GRASS[0], outline=INK)
    for x in range(20, W, 70): d.rectangle([x, 286, x + 4, 330], fill=STEEL[0], outline=INK)  # 먼 울타리 말뚝
    d.line([0, 296, W, 296], fill=STEEL[1]); d.line([0, 312, W, 312], fill=STEEL[1])
    d.rectangle([0, 320, W, H], fill=GRASS[1]); im = px.dither(im, [0, 320, W, 380], GRASS[0], 0.4); im = px.dither(im, [0, 470, W, H], GRASS[2], 0.18); d = ImageDraw.Draw(im)
    r_ = np.random.RandomState(7)
    for k in range(70):
        x, y = r_.randint(0, W), r_.randint(330, H); h = r_.randint(4, 12)
        d.line([x, y, x - 2, y - h], fill=GRASS[2] if y > 420 else GRASS[0]); d.line([x + 2, y, x + 3, y - h + 2], fill=GRASS[0])
    return im
FIELD = field_bg()

def claymore(im, t, glow=False):
    d = ImageDraw.Draw(im)
    im = oval_shadow(im, 180, 452, 150, 10, 0.7); d = ImageDraw.Draw(im)
    for lx in (96, 264):   # 가위 다리 두 쌍
        for sx in (-1, 1): d.line([lx, CYB - 4, lx + sx * 22, 452], fill=INK, width=5); d.line([lx, CYB - 4, lx + sx * 22, 452], fill=STEEL[1], width=3)
        d.rectangle([lx - 4, CYB - 8, lx + 4, CYB + 2], fill=STEEL[0], outline=INK)
    top = [(x, CYT - 14 + 10 * ((x - 180) / 128) ** 2) for x in range(CX0, CX1 + 1, 8)]           # 윗면(휜 띠, 앞으로 볼록)
    edge = [(x, CYT + 8 - 8 * ((x - 180) / 128) ** 2) for x in range(CX1, CX0 - 1, -8)]
    d.polygon(top + edge, fill=OLIVE[2], outline=INK)
    face = [(x, CYT + 8 - 8 * ((x - 180) / 128) ** 2) for x in range(CX0, CX1 + 1, 8)] + [(CX1, CYB), (CX0, CYB)]
    d.polygon(face, fill=OLIVE[1], outline=INK)
    im = px.dither(im, [CX0 + 1, CYB - 26, CX1 - 1, CYB - 1], OLIVE[0], 0.5); d = ImageDraw.Draw(im)
    d.line([CX0 + 2, CYT + 4, CX0 + 2, CYB - 2], fill=OLIVE[2]); d.line([CX1 - 2, CYT + 4, CX1 - 2, CYB - 2], fill=OLIVE[0], width=2)
    c = GOLD[2] if glow else OLIVE[2]
    for s_, yy in (("FRONT TOWARD", 300), ("ENEMY", 322)):
        text(d, (181, yy + 1), s_, OLIVE[0], px.FB11, "mt"); text(d, (180, yy), s_, c, px.FB11, "mt")
    for cx in (140, 220):   # 기폭관 구멍 마개(위)
        d.rectangle([cx - 8, CYT - 26, cx + 8, CYT - 14], fill=OLIVE[0], outline=INK); d.rectangle([cx - 6, CYT - 30, cx + 6, CYT - 26], fill=OLIVE[1], outline=INK)
    d.rectangle([176, CYT - 24, 184, CYT - 10], fill=STEEL[0], outline=INK)                    # 가늠 홈
    wire = [(220, CYT - 30), (240, CYT - 60), (300, CYT - 50), (330, 420), (300, 520), (W + 10, 560)]   # 격발선
    d.line(wire, fill=INK, width=3); d.line(wire, fill=STEEL[2], width=1)
    return im

def clacker(d, x, y):
    """전경: 크게 잘린 격발기(손으로 쥐고 누르는 상자 + 손잡이)"""
    d.rounded_rectangle([x, y, x + 150, y + 70], 8, fill=OLIVE[1], outline=INK); d.rectangle([x + 4, y + 52, x + 146, y + 66], fill=OLIVE[0])
    d.line([x + 6, y + 4, x + 140, y + 4], fill=OLIVE[2])
    d.polygon([(x + 20, y - 4), (x + 140, y - 26), (x + 146, y - 14), (x + 30, y + 8)], fill=STEEL[1], outline=INK)
    d.rectangle([x + 150, y + 26, x + 170, y + 40], fill=STEEL[0], outline=INK)

def field(t):
    ts = step(t); im = FIELD.copy()
    glow = ts >= 28.0 and int(t * 4) % 2 == 0
    im = claymore(im, t, glow); d = ImageDraw.Draw(im)
    # 소품: 탄띠 가방(오른쪽), 선 감개(왼쪽)
    d.rounded_rectangle([280, 440, 352, 490], 6, fill=OLIVE[0], outline=INK); d.line([284, 450, 348, 450], fill=OLIVE[1]); d.rectangle([306, 430, 326, 446], fill=OLIVE[1], outline=INK)
    d.ellipse([10, 430, 64, 470], fill=ALLY[0], outline=INK); d.ellipse([26, 442, 48, 458], fill=STEEL[1], outline=INK)
    clacker(d, -60, 520)
    if 6.4 <= ts < 8.4:
        leader(d, [CX1 - 30, CYT - 4, 300, 150]); tag(im, (W - 10, 140), "살짝 휜 상자", anchor="r"); d = ImageDraw.Draw(im)
        if ts >= 7.0: leader(d, [96 - 20, 440, 40, 500]); tag(im, (10, 500), "가위 다리"); d = ImageDraw.Draw(im)
    if 7.4 <= ts < 11.2 and ts >= 7.4:
        leader(d, [300, 520, 310, 540]); tag(im, (W - 40, 540), "격발선", anchor="r"); d = ImageDraw.Draw(im)
    if 9.0 <= ts < 11.2: leader(d, [130, 306, 60, 200]); tag(im, (34, 186), "앞면 = 적 쪽"); d = ImageDraw.Draw(im)
    if ts >= 28.6 and ts < 31.0:   # 앞쪽(적 방향) 화살
        u = out_cubic(seg(ts, 28.6, 29.2))
        for k, ax in enumerate((120, 180, 240)):
            yb = 250 - 30 * u - k % 2 * 6; d.line([ax, 250, ax, yb - 40 * u], fill=RED[1], width=3); d.polygon([(ax - 7, yb - 40 * u), (ax + 7, yb - 40 * u), (ax, yb - 40 * u - 10)], fill=RED[1], outline=INK)
    return im

def ov_field(o, t):
    ts = step(t)
    if ts < 8.4:
        y = int(-150 + 150 * out_back(seg(ts, 5.6, 6.0)))
        s = sign(o, [60, 14 + y, 300, 96 + y], "크레모아는"); text(s, (180, 54 + y), "살짝 휜 상자 하나", INK, px.FB11, "mt")
    elif ts < 11.2:
        y = int(-150 + 150 * out_back(seg(ts, 8.4, 8.8)))
        s = sign(o, [40, 14 + y, 320, 96 + y], "앞면에 새겨진 글씨"); text(s, (180, 54 + y), "FRONT TOWARD ENEMY", GOLD[0], px.FB11, "mt")
    elif ts < 31.0:
        y = int(-150 + 150 * out_back(seg(ts, 28.0, 28.4)))
        s = sign(o, [50, 14 + y, 310, 96 + y], "그래서 가장 중요한 것"); text(s, (180, 54 + y), "앞면을 어느 쪽에 두느냐", INK, px.FB11, "mt")
    else: ov_end(o, t)

# ---------------- 3) 위에서 자른 단면 (11.2~22.4초) ----------------
OX, OY = 180, 760       # 휜 띠의 중심(아래) → 바깥(위)이 앞면
RB0, RB1, RF1 = 274, 292, 312   # 폭약 안쪽·폭약/구슬 경계·앞면
BOOM = 17.0
def grid_bg():
    im = px.canvas((14, 22, 30)); d = ImageDraw.Draw(im)
    for x in range(0, W, 20): d.line([x, 0, x, H], fill=(22, 36, 48) if x % 100 else (36, 58, 72))
    for y in range(0, H, 20): d.line([0, y, W, y], fill=(22, 36, 48) if y % 100 else (36, 58, 72))
    for x in range(0, W, 100):
        for y in range(0, H, 100): d.line([x - 3, y, x + 3, y], fill=GOLD[0]); d.line([x, y - 3, x, y + 3], fill=GOLD[0])
    return im
GRID = grid_bg()
BALLS = []
for i in range(5):
    r = RB1 + 3 + i * 4
    for k in range(-14, 15): BALLS.append((math.radians(k * 2.05 + (i % 2) * 1.0), r))

def band(d, r0, r1, ramp, half=30, outline=True):
    a = [math.radians(x) for x in np.linspace(-half, half, 31)]
    outer = [(OX + math.sin(q) * r1, OY - math.cos(q) * r1) for q in a]; inner = [(OX + math.sin(q) * r0, OY - math.cos(q) * r0) for q in a[::-1]]
    d.polygon(outer + inner, fill=ramp[1], outline=INK if outline else None)
    d.line(outer[1:-1], fill=ramp[2])

def section(t):
    ts = step(t); im = GRID.copy(); d = ImageDraw.Draw(im)
    boom = ts >= BOOM
    # 앞쪽(적 방향) 표시
    for x in (120, 240): d.polygon([(x - 6, 150), (x + 6, 150), (x, 138)], fill=RED[1], outline=INK)
    if boom and ts >= BOOM + 0.2: band(d, RB0 - 6, RF1 + 4, (INK, NIGHT[2], STEEL[1]))   # 터진 뒤 빈 자리
    if not boom or ts < BOOM + 0.2:
        band(d, RB0 - 6, RF1 + 4, OLIVE)                      # 케이스
        u = out_back(seg(ts, 11.5, 11.9)); band(d, RB0, RB0 + (RB1 - RB0) * u, C4) if u > 0 else None
        im = px.dither_mask(im, (np.hypot(_XS - OX, _YS - OY) < RB1) & (np.hypot(_XS - OX, _YS - OY) > RB0 + 3), C4[0], 0.15) if u >= 1 else im; d = ImageDraw.Draw(im)
        if ts >= 11.9: band(d, RB1, RF1, (OLIVE[0], (60, 66, 46), OLIVE[1]))   # 플라스틱 매트릭스
        n = int(len(BALLS) * seg(ts, 12.0, 12.8))
        for q, r in BALLS[:n]:
            x, y = OX + math.sin(q) * r, OY - math.cos(q) * r; d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=STEEL[2], outline=INK)
    if boom:
        if t < BOOM + 0.15: star(d, OX, OY - RB0 + 4, 46, (CREAM[0], CREAM[1], CREAM[2]))
        u = (t - BOOM)                                        # 구슬이 휜 면의 바깥 방향으로(30fps)
        for j, (q, r) in enumerate(BALLS):
            rr = min(r + 520 * u * (0.9 + 0.1 * ((j * 7) % 5) / 4), 560 + (j % 5) * 8); x, y = OX + math.sin(q) * rr, OY - math.cos(q) * rr
            if y < 150: continue
            d.line([x - math.sin(q) * 8, y + math.cos(q) * 8, x, y], fill=GOLD[0]); d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=GOLD[2], outline=INK)
        im = px.smoke(im, [(BOOM, OX, OY - RB0 + 10, 10, 70, 0, 20, 1.4)], t, NIGHT[2], STEEL[1]); d = ImageDraw.Draw(im)
        draw_parts(d, burst(5, BOOM, 18, OX, OY - RB0, 140, 90, 70, g=200, life=0.8), t, (OLIVE[0], OLIVE[1], OLIVE[2]))
        if ts >= 19.6:   # 60도 각도 표시
            for sg in (-1, 1):
                a = math.radians(30 * sg); dotted(d, [(OX + math.sin(a) * RF1, OY - math.cos(a) * RF1), (OX + math.sin(a) * 600, OY - math.cos(a) * 600)], 1.0, c=GOLD[1])
            rr = 540; d.arc([OX - rr, OY - rr, OX + rr, OY + rr], 240, 300, fill=GOLD[2], width=2)
    # 라벨
    if 12.2 <= ts < 14.0:
        leader(d, [OX + 120, OY - 290, 300, 470]); tag(im, (W - 10, 470), "폭약 (뒤)", anchor="r"); d = ImageDraw.Draw(im)
        if ts >= 12.8: leader(d, [OX - 100, OY - 300, 50, 200]); tag(im, (10, 186), "강철 구슬 (앞)"); d = ImageDraw.Draw(im)
    if 14.0 <= ts < 16.8: leader(d, [OX, OY - 282, 180, 520]); tag(im, (180 - 40, 520), "C4 폭약"); d = ImageDraw.Draw(im)
    # 전경: 크게 잘린 측정 자(아래)
    d.rectangle([-4, 560, W + 4, H], fill=CREAM[1], outline=INK); d.line([0, 562, W, 562], fill=CREAM[2])
    for k in range(0, W, 10): d.line([k, 562, k, 568 if k % 50 else 576], fill=INK)
    im = px.dither(im, [0, 590, W, H], CREAM[0], 0.4)
    return im

def ov_sec(o, t):
    ts = step(t)
    if ts < 14.0:
        y = int(-150 + 150 * out_back(seg(ts, 11.2, 11.6)))
        s = sign(o, [50, 14 + y, 310, 96 + y], "위에서 잘라 보면"); text(s, (180, 54 + y), "뒤엔 폭약, 앞엔 강철 구슬", INK, px.FB11, "mt")
    elif ts < 16.8:
        y = int(-150 + 150 * out_back(seg(ts, 14.0, 14.4)))
        s = sign(o, [60, 14 + y, 300, 112 + y], "뒤쪽 폭약은 C4")
        n = 0.68 * out_cubic(seg(ts, 14.3, 15.2)); big(o, (160, 78 + y), f"{n:.2f}", GOLD[1] if n >= 0.68 else CREAM[0], scale=2)
        text(s, (212, 74 + y), "kg", INK, px.FB11); text(s, (110, 74 + y), "약", INK, px.FB11, "ra")
    elif ts < 19.6:
        y = int(-150 + 150 * out_back(seg(ts, 16.8, 17.2)))
        s = sign(o, [50, 14 + y, 310, 96 + y], "터지는 순간"); text(s, (180, 54 + y), "폭약이 구슬을 앞으로 민다", INK, px.FB11, "mt")
    else:   # ▶ 단계 목록
        y = int(-170 + 170 * out_back(seg(ts, 19.6, 20.0)))
        s = sign(o, [40, 14 + y, 320, 124 + y], "한쪽으로만 가는 순서")
        for k, s_ in enumerate(("▶ 뒤쪽 폭약이 터진다", "▶ 구슬이 앞으로 밀린다", "▶ 휜 면 따라 60도로")):
            if ts >= 19.8 + k * 0.4: text(s, (84, 44 + y + k * 24), s_, INK if k < 2 else GOLD[0], px.FB11)
        if ts >= 21.0: chip(o, (W - 14, 134), "부채꼴 60°", anchor="r")

# ---------------- 4) 마지막 카드 (31~34초) ----------------
def ov_end(o, t):
    ts = step(t); u = out_back(seg(ts, 31.0, 31.5)); yy = int(14 - 220 * (1 - u))
    s = sign(o, [14, yy, 346, yy + 170], "같은 폭약, 다른 모양")
    text(s, (34, yy + 50), "공처럼 둥근 폭발물", INK, px.FB11); big(o, (262, yy + 56), "360°", CREAM[0], scale=2)
    text(s, (34, yy + 104), "휜 상자 크레모아", INK, px.FB11); big(o, (262, yy + 110), "60°", GOLD[1], scale=2)
    d = ImageDraw.Draw(o)
    if ts >= 32.0:   # 도장
        k = 1.0 if ts >= 32.0 + 2 / 12 else 1.25; sx, sy = 98, yy + 142
        w_, h_ = int(112 * k), int(26 * k); d.rectangle([sx - w_ // 2, sy - h_ // 2, sx + w_ // 2, sy + h_ // 2], outline=RED[1], width=2)
        d.rectangle([sx - w_ // 2 + 4, sy - h_ // 2 + 4, sx + w_ // 2 - 4, sy + h_ // 2 - 4], outline=RED[1]); text(d, (sx, sy), "앞면 = 적 쪽", RED[1], px.FB11, "mm")

# ---------------- 타임라인 ----------------
CAPS = [(0, 2.8, "강철 구슬 수백 개가 60도로만 날아간다?", "60도"), (2.8, 5.6, "둥근 폭발물은 사방으로 퍼지는데", "사방"),
        (5.6, 8.4, "크레모아는 살짝 휜 상자 하나다", "휜 상자"), (8.4, 11.2, "앞면 글씨는 'FRONT TOWARD ENEMY'", "FRONT"),
        (11.2, 14.0, "잘라 보면 뒤에 폭약, 앞에 강철 구슬", "강철 구슬"), (14.0, 16.8, "뒤쪽 폭약은 C4 약 0.68kg", "0.68kg"),
        (16.8, 19.6, "터지면 폭약이 구슬을 앞으로 밀어낸다", "앞으로"), (19.6, 22.4, "휜 앞면을 따라 60도 부채꼴로 퍼진다", "60도"),
        (22.4, 25.2, "50m 앞에서 폭 약 50m, 높이 약 2m", "50m"), (25.2, 28.0, "약 30m 선 끝 격발기를 눌러 터뜨린다", "30m"),
        (28.0, 31.0, "그래서 놓는 방향이 가장 중요하다", "방향"), (31.0, T, "'FRONT TOWARD ENEMY', 본 적 있나요?", "본 적")]
SHAKES = [(BOOM, 3), (BOOM + 0.1, 2)]
SFX = [(0.0, "whoosh_rise"), (0.3, "radar_ping")] + [(0.4 + i * 0.1, "tick") for i in range(10)] + [(1.4, "lock_beep"), (1.6, "blip"), (2.8, "pop_low"),
       (3.0, "pop_8bit"), (3.5, "pop_8bit"), (4.0, "pop_8bit"), (5.6, "whoosh_soft"), (6.0, "pop_low"), (6.4, "blip"), (7.0, "blip"), (7.4, "blip"),
       (8.4, "pop_low"), (9.0, "blip"), (10.6, "whoosh_rise"), (11.2, "pop_low"), (11.5, "clank")] + [(12.0 + i * 0.1, "tick") for i in range(8)] + \
      [(14.0, "pop_low")] + [(14.3 + i * 0.1, "tick") for i in range(9)] + [(15.2, "coin_get"), (16.8, "pop_low"), (BOOM, "boom"), (BOOM + 0.02, "hit_crunch"),
       (19.6, "pop_low"), (19.8, "blip"), (20.2, "blip"), (20.6, "blip"), (21.0, "coin_get"), (22.4, "whoosh_soft"), (22.8, "radar_ping"), (23.6, "blip"),
       (25.2, "pop_low"), (25.3, "whoosh_soft"), (26.3, "blip"), (28.0, "whoosh_soft"), (28.6, "lock_beep"), (31.0, "clank"), (32.0, "lock_beep"), (32.2, "jingle_up")]
SILENT = [(BOOM - 0.2, BOOM)]

ZIN = (10.6, 11.2)
def scene_at(t):
    if t < 5.6:
        return tac(t), 180, 330, 1.0 + 0.05 * in_out(seg(t, 0, 5.6)), ov_tac
    if t < ZIN[0]:
        return field(t), 180, 330, 1.0 + 0.05 * in_out(seg(t, 5.6, 8.4)) + 0.08 * in_out(seg(t, 8.4, 10.0)), ov_field
    if t < ZIN[1]:   # 윗면으로 파고듦(연속 줌)
        u = in_cubic(seg(t, ZIN[0], ZIN[1])); return field(t), 180, 330 + (CYT - 20 - 330) * u, 1.13 + 4.0 * u, ov_field
    if t < 22.4:
        z = 1 + 0.5 * (1 - out_cubic(seg(t, ZIN[1], ZIN[1] + 0.8))) + 0.05 * in_out(seg(t, 12.0, 16.8)) - 0.05 * out_cubic(seg(t, BOOM, BOOM + 0.6))
        return section(t), 180, 360, z, ov_sec
    if t < 28.0:
        return tac(t), 180, 340 + 30 * in_out(seg(t, 25.2, 26.2)), 1.0 + 0.04 * in_out(seg(t, 22.4, 28.0)), ov_tac
    return field(t), 180, 330, 1.06 - 0.06 * out_cubic(seg(t, 31.0, 32.0)), ov_field

def overlay(out, t, fn):
    """간판·칩: 카메라 줌·흔들림과 무관하게 화면에 고정(줌으로 글자가 잘리지 않게)"""
    h = Image.new("RGB", (W, H), (255, 0, 255)); fn(h, t)
    key = (np.asarray(h) == (255, 0, 255)).all(-1); O = np.asarray(out).copy(); U = np.asarray(px.up(h))
    K = np.repeat(np.repeat(~key, S, 0), S, 1); O[K] = U[K]; return Image.fromarray(O)

BOUNDS = [(5.3, 5.6), (22.1, 22.4), (27.7, 28.0)]
def frame(t):
    im, cx, cy, z, ov = scene_at(t); out = px.cam(px.limit(im, 18), cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: nim, ncx, ncy, nz, _ = scene_at(b + 0.001); out = px.dissolve(out, px.cam(px.limit(nim, 18), ncx, ncy, nz), seg(t, a, b))
    out = px.shake(out, t, SHAKES); out = overlay(out, t, ov); return px.hud(out, t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD127", SFX, SILENT, only=[0.2, 1.8, 4.2, 6.8, 9.6, 12.6, 15.4, 17.3, 20.8, 23.9, 26.8, 29.5, 33.5])
    else: px.render_video(frame, T, OUT, "MD127", SFX, SILENT, bgm="battle2"); print("done")
