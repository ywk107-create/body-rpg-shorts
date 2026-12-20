"""MD121 방탄유리의 원리 (원리 과학, 픽셀 v2, 34초) → out/MD121/MD121.mp4 + contact.png
사용: python mil/px_md121.py [--preview]
흐름: 0초 시험장 정면, 세운 유리판에 총알이 박히며 거미줄 금(약 3cm 간판) → 옆에서 본 보통 유리 한 장: 깨지며 총알이 지나감
→ 방탄유리 판이 들어오고 판 가장자리로 줌인 = 단면(전술 격자 위 유리·접착 막·폴리카보네이트 겹이 하나씩 쌓임)
→ 총알이 앞 유리에 닿는 순간(0.2초 무음, squash) 금 → 충격이 겹을 따라 옆으로 퍼짐(금색 디더 띠) → 뒤 플라스틱이 휨 → 파편이 막힘(▶ 단계 목록)
→ 다시 정면: 금이 가도 그대로, 뒤 표적에 구멍 없음 → 두께 막대 비교(약 3cm / 약 8~9cm) → 여러 발에 금이 번짐 → 마지막 카드 + '관통 없음' 도장.
사실: 위키백과(Bulletproof glass·방탄유리)·Explain That Stuff 중 2곳 이상 일치한 것만. 유리·총알·시험대는 특정 제품이 아닌 개략 그림.
간판·칩은 카메라 뒤 고정층(overlay)에 그린다. 카메라·입자 30fps, 물체 12fps 스텝."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px
from px import (W, H, S, INK, NIGHT, STEEL, CREAM, GOLD, panel, screw, text, big, sign, tag, leader,
                seg, out_back, in_out, out_cubic, in_cubic, step, clamp, chip, burst, draw_parts, star, oval_shadow, sprite)
FPS, T = 30, 34.0
OUT = "out/MD121"
GLASS = ((34, 58, 64), (66, 104, 110), (150, 196, 196))   # 유리(청록)
PCR = ((44, 48, 78), (88, 98, 146), (164, 176, 222))      # 폴리카보네이트(남보라)
FILM = ((120, 112, 70), (196, 184, 120), (236, 226, 170)) # 접착 막
SAND = ((62, 50, 34), (104, 86, 58), (146, 126, 88))      # 모래주머니·흙둑
RED = ((110, 26, 22), (190, 44, 34), (236, 96, 72))       # 도장
_YS, _XS = np.mgrid[0:H, 0:W]

def paste(im, spr, x, y): im.paste(spr, (int(x), int(y)), spr); return im

def crack(d, cx, cy, R, u, seed=1, n=11, c=GLASS[2], c2=CREAM[2], box=None):
    """거미줄 금: 방사선 n개 + 들쭉날쭉한 고리 2개. u(0~1)만큼 자람. box=(x0,y0,x1,y1)로 자름"""
    if u <= 0: return
    r_ = np.random.RandomState(seed); rays = []
    for k in range(n):
        a = 2 * math.pi * k / n + r_.uniform(-0.25, 0.25); L = R * r_.uniform(0.55, 1.0) * u; pts = [(cx, cy)]
        for j in range(1, 5):
            q = L * j / 4; a2 = a + r_.uniform(-0.12, 0.12); pts.append((cx + math.cos(a2) * q, cy + math.sin(a2) * q))
        if box: pts = [(clamp(x, box[0], box[2]), clamp(y, box[1], box[3])) for x, y in pts]
        rays.append(pts); d.line(pts, fill=c2 if k % 3 == 0 else c, width=1)
    for rr in (0.28, 0.58):
        if u < rr + 0.15: continue
        ring = [rays[k][2 if rr < 0.4 else 3] for k in range(n)]; d.line(ring + [ring[0]], fill=c, width=1)
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=c2, outline=INK)

def slug(d, cx, cy, r=6):
    """정면에서 본 박힌 총알(뭉개진 끝) — 개략"""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD[1], outline=INK); d.ellipse([cx - r + 2, cy - r + 2, cx, cy], fill=GOLD[2])
    for k in range(6):
        a = k * math.pi / 3; d.line([cx + math.cos(a) * r, cy + math.sin(a) * r, cx + math.cos(a) * (r + 3), cy + math.sin(a) * (r + 3)], fill=GOLD[0])

# ---------------- 1) 시험장 정면 (0~2.6초, 22~31초) ----------------
GX0, GY0, GX1, GY1 = 58, 162, 302, 488       # 유리 면
HITS = [(0.5, (176, 318), 74, 1), (28.4, (116, 230), 52, 3), (29.1, (238, 404), 58, 5), (29.7, (226, 236), 44, 7)]
def range_bg():
    im = px.canvas(NIGHT[1]); im = px.dither(im, [0, 0, W, 120], NIGHT[0], 0.5); d = ImageDraw.Draw(im)
    for y in range(40, 540, 26):                     # 시험장 벽 블록
        off = 0 if (y // 26) % 2 else 22
        for x in range(-off, W, 44): d.rectangle([x, y, x + 42, y + 24], outline=NIGHT[0])
    for x in range(12, W, 24): d.line([x, 120, x, 540], fill=NIGHT[2] if x % 72 == 12 else NIGHT[1])   # 전술 격자(측정용)
    for y in range(132, 540, 24): d.line([0, y, W, y], fill=NIGHT[2] if y % 72 == 60 else NIGHT[1])
    im = px.dither(im, [0, 120, W, 540], NIGHT[0], 0.18); d = ImageDraw.Draw(im)
    for lx in (40, 320):                             # 천장 조명 + 빛 고깔(디더)
        d.rectangle([lx - 16, 0, lx + 16, 14], fill=STEEL[1], outline=INK); d.rectangle([lx - 12, 14, lx + 12, 18], fill=CREAM[2], outline=INK)
        cone = (abs(_XS - lx) < 14 + (_YS - 18) * 0.45) & (_YS > 18) & (_YS < 300)
        im = px.dither_mask(im, cone, NIGHT[2], 0.22); d = ImageDraw.Draw(im)
    d.rectangle([0, 540, W, H], fill=STEEL[0]); d.line([0, 540, W, 540], fill=STEEL[1]); im = px.dither(im, [0, 541, W, 560], INK, 0.4); d = ImageDraw.Draw(im)
    # 유리 뒤 표적(멀리, 작게)
    d.rectangle([150, 250, 210, 350], fill=CREAM[1], outline=INK)
    for r in (24, 16, 8): d.ellipse([180 - r, 300 - r, 180 + r, 300 + r], outline=INK)
    d.rectangle([176, 350, 184, 400], fill=STEEL[1], outline=INK)
    return im
RANGE = range_bg()

def front(t, hits_upto=None):
    ts = step(t); im = RANGE.copy()
    im = oval_shadow(im, 180, 548, 150, 8, 0.7); d = ImageDraw.Draw(im)
    for lx in (84, 276): d.rectangle([lx - 5, GY1, lx + 5, 544], fill=STEEL[1], outline=INK); d.rectangle([lx - 22, 538, lx + 22, 548], fill=STEEL[0], outline=INK)
    # 유리: 뒤가 비치게 디더 + 대각선 반사
    im = px.dither(im, [GX0, GY0, GX1, GY1], GLASS[1], 0.45); im = px.dither(im, [GX0, GY0, GX1, GY0 + 60], GLASS[2], 0.10); d = ImageDraw.Draw(im)
    for k, w_ in ((0, 10), (1, 4)):
        x = GX0 + 40 + k * 30; d.polygon([(x, GY0), (x + w_, GY0), (x + w_ - 90, GY1), (x - 90, GY1)], fill=GLASS[2]) if x - 90 > GX0 else None
    d.polygon([(GX0 + 70, GY0), (GX0 + 80, GY0), (GX0 + 2, GY0 + 150), (GX0 + 2, GY0 + 130)], fill=GLASS[2])
    panel(d, [GX0 - 12, GY0 - 12, GX1 + 12, GY0], STEEL, bevel=1); panel(d, [GX0 - 12, GY1, GX1 + 12, GY1 + 12], STEEL, bevel=1)
    panel(d, [GX0 - 12, GY0 - 12, GX0, GY1 + 12], STEEL, bevel=1); panel(d, [GX1, GY0 - 12, GX1 + 12, GY1 + 12], STEEL, bevel=1)
    for sx, sy in ((GX0 - 6, GY0 - 6), (GX1 + 6, GY0 - 6), (GX0 - 6, GY1 + 6), (GX1 + 6, GY1 + 6)): screw(d, sx, sy)
    # 맞은 자국
    for t0, (cx, cy), R, sd in HITS:
        if ts < t0 or (hits_upto is not None and t0 > hits_upto): continue
        u = out_cubic(seg(ts, t0, t0 + 0.3)); crack(d, cx, cy, R, u, sd, box=(GX0, GY0, GX1, GY1)); slug(d, cx, cy)
        if t0 <= t < t0 + 0.12: star(d, cx, cy, 26, (CREAM[0], CREAM[1], CREAM[2]))
        draw_parts(d, burst(sd, t0, 14, cx, cy, 120, -90, 80, g=260, life=0.6), t, (GLASS[0], GLASS[1], GLASS[2]))   # 앞쪽 유리 가루
    if ts >= 22.6 and ts < 25.0:
        leader(d, [176 + 50, 318 - 40, 300, 130 + 10]); tag(im, (W - 10, 132), "금만 가고 그대로", anchor="r"); d = ImageDraw.Draw(im)
        leader(d, [210, 330, 330, 450]); tag(im, (W - 10, 446), "뒤 표적: 구멍 없음", anchor="r"); d = ImageDraw.Draw(im)
    # 전경: 크게 잘린 시험 총열 받침(왼쪽 아래) + 모래주머니(오른쪽 아래)
    d.polygon([(0, H), (0, 560), (60, 540), (130, 552), (150, 580), (90, H)], fill=STEEL[0], outline=INK)
    d.line([(4, 566), (60, 548), (126, 558)], fill=STEEL[1], width=2); d.rectangle([110, 540, 168, 556], fill=STEEL[1], outline=INK)
    for k, (x, y) in enumerate(((256, 586), (316, 580), (286, 612), (346, 612))):
        d.ellipse([x - 40, y - 18, x + 40, y + 18], fill=SAND[1], outline=INK); d.arc([x - 34, y - 14, x + 30, y + 10], 200, 300, fill=SAND[2])
    im = px.dither(im, [220, 600, W, H], SAND[0], 0.4)
    return im

def ov_front(o, t):
    ts = step(t)
    if ts < 2.6:
        y = int(-6 * (1 - out_back(seg(ts, 0.0, 0.3))))
        s = sign(o, [70, 14 + y, 290, 120 + y], "총알을 막는 유리, 두께")
        if ts < 0.5: bx = big(o, (176, 80 + y), "?", CREAM[0], scale=3)
        else:
            n = 3.0 * out_cubic(seg(ts, 0.5, 1.5)); bx = big(o, (170, 80 + y), f"{n:.1f}" if n < 3.0 else "3", GOLD[1] if n >= 3.0 else CREAM[0], scale=2)
            text(s, (bx[2] + 3, bx[3] - 26), "cm", INK, px.FB11); text(s, (bx[0] - 4, bx[3] - 13), "약", INK, px.FB11, "ra")
        if ts >= 1.6: chip(o, (W - 14, 130), "시험장 · 개략 그림", ramp=STEEL, anchor="r")
    elif ts < 25.0:
        y = int(-150 + 150 * out_back(seg(ts, 22.0, 22.4)))
        s = sign(o, [60, 14 + y, 300, 96 + y], "다시 정면에서 보면"); text(s, (180, 54 + y), "조각이 흩어지지 않는다", INK, px.FB11, "mt")
    elif ts < 28.0:
        y = int(-200 + 200 * out_back(seg(ts, 25.0, 25.4)))
        s = sign(o, [20, 14 + y, 340, 148 + y], "겹이 많을수록, 두꺼울수록")
        d = ImageDraw.Draw(o); grow = out_cubic(seg(ts, 25.4, 26.4))
        for k, (lb, cm, yy) in enumerate((("권총탄용", "약 3cm", 62), ("가장 두꺼운 것", "약 8~9cm", 102))):
            text(d, (34, yy + y), lb, INK, px.FB11); L = int((54 if k == 0 else 156) * (grow if k == 0 else out_cubic(seg(ts, 26.0, 27.0))))
            if L > 2:
                for j in range(0, L, 9): d.rectangle([128 + j, yy + y + 14, 128 + min(L, j + 7), yy + y + 26], fill=GLASS[1] if (j // 9) % 2 == 0 else PCR[1], outline=INK)
            text(d, (128 + L + 6 if k == 0 else 130, yy + y + (14 if k == 0 else -2)), cm, GOLD[0] if k else INK, px.FB11)
    else:
        y = int(-150 + 150 * out_back(seg(ts, 28.0, 28.4)))
        s = sign(o, [40, 14 + y, 320, 96 + y], "막는 총알이 정해져 있다"); text(s, (180, 54 + y), "등급을 넘으면 결국 뚫린다", INK, px.FB11, "mt")

# ---------------- 2) 옆에서 본 보통 유리 한 장 (2.6~5.2초) ----------------
PANE_X, BY = 200, 330
def side_bg():
    im = px.canvas(NIGHT[1]); im = px.dither(im, [0, 0, W, 200], NIGHT[0], 0.5); d = ImageDraw.Draw(im)
    for x in range(0, W, 24): d.line([x, 150, x, 470], fill=NIGHT[2] if x % 72 == 0 else NIGHT[1])
    for y in range(150, 470, 24): d.line([0, y, W, y], fill=NIGHT[2] if y % 72 == 6 else NIGHT[1])
    im = px.dither(im, [0, 150, W, 470], NIGHT[0], 0.2); d = ImageDraw.Draw(im)
    d.polygon([(290, 470), (318, 260), (360, 230), (360, 470)], fill=SAND[1], outline=INK)   # 흙둑(뒤 받이)
    im = px.dither(im, [290, 380, W, 470], SAND[0], 0.4); d = ImageDraw.Draw(im)
    d.rectangle([0, 470, W, H], fill=STEEL[0]); d.line([0, 470, W, 470], fill=STEEL[1]); im = px.dither(im, [0, 471, W, 500], INK, 0.4)
    return im
SIDE = side_bg()

def side(t):
    ts = step(t); im = SIDE.copy(); d = ImageDraw.Draw(im)
    # 시험 총열 받침(왼쪽, 크게 잘림)
    d.rectangle([-10, 300, 96, 362], fill=STEEL[1], outline=INK); d.rectangle([-10, 352, 96, 362], fill=STEEL[0]); d.line([-10, 302, 94, 302], fill=STEEL[2])
    d.rectangle([96, BY - 6, 140, BY + 6], fill=STEEL[0], outline=INK); d.rectangle([20, 362, 40, 470], fill=STEEL[0], outline=INK)
    im = oval_shadow(im, 40, 474, 60, 5, 0.7); im = oval_shadow(im, PANE_X, 474, 40, 4, 0.7); d = ImageDraw.Draw(im)
    d.rectangle([PANE_X - 26, 462, PANE_X + 26, 472], fill=STEEL[1], outline=INK)
    if ts < 4.0:   # 보통 유리 한 장
        broke = ts >= 3.05
        if not broke: d.rectangle([PANE_X - 2, 200, PANE_X + 2, 462], fill=GLASS[2], outline=INK)
        else:
            d.rectangle([PANE_X - 2, 380, PANE_X + 2, 462], fill=GLASS[2], outline=INK)
            d.polygon([(PANE_X - 2, 380), (PANE_X + 2, 380), (PANE_X + 2, 360), (PANE_X - 2, 372)], fill=GLASS[2], outline=INK)
            draw_parts(d, burst(11, 3.05, 40, PANE_X, BY, 260, 0, 55, g=420, life=1.2), t, (GLASS[0], GLASS[1], GLASS[2]))
        if 2.9 <= t < 3.05 or 3.05 <= t < 3.35:   # 총알: 왼→오른, 유리를 지나 흙둑까지
            x = 140 + (t - 2.9) / 0.45 * 180
            d.rectangle([x - 12, BY - 2, x, BY + 2], fill=GOLD[1], outline=INK); d.line([x - 40, BY, x - 14, BY], fill=CREAM[1])
        if 3.35 <= t < 3.7: im = px.smoke(im, [(3.35, 318, BY, 6, 26, 0, -10, 0.5)], t, SAND[2], SAND[1]); d = ImageDraw.Draw(im)
        if ts >= 2.8: leader(d, [PANE_X, 210, 250, 170]); tag(im, (W - 20, 162), "보통 유리 한 장", anchor="r")
    else:          # 방탄유리 판이 내려와 자리 잡음
        u = out_back(seg(ts, 4.0, 4.4)); top = int(200 - 300 * (1 - u))
        for k, (w_, rp) in enumerate(((6, GLASS), (1, FILM), (6, GLASS), (1, FILM), (6, GLASS), (1, FILM), (8, PCR))):
            x0 = PANE_X - 15 + sum(ww for ww, _ in ((6, 0), (1, 0), (6, 0), (1, 0), (6, 0), (1, 0), (8, 0))[:k])
            d.rectangle([x0, top, x0 + w_, top + 262], fill=rp[1])
        d.rectangle([PANE_X - 15, top, PANE_X + 15, top + 262], outline=INK)
        if ts >= 4.4: leader(d, [PANE_X + 15, 240, 250, 170]); tag(im, (W - 20, 162), "방탄유리", anchor="r")
    return im

def ov_side(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 2.6, 3.0)))
    s = sign(o, [70, 14 + y, 290, 96 + y], "보통 유리라면"); text(s, (180, 54 + y), "깨지며 그대로 뚫린다", INK, px.FB11, "mt")

# ---------------- 3) 단면 (5.2~22초) ----------------
LAY = [("g", 40), ("f", 6), ("g", 40), ("f", 6), ("g", 40), ("f", 6), ("p", 52)]
X0 = 92; LX = []
_x = X0
for k_, w_ in LAY: LX.append((k_, _x, _x + w_)); _x += w_
CY0, CY1, HY = 150, 540, 340       # 단면 위·아래(잘린 선), 총알 높이
RAMP = {"g": GLASS, "f": FILM, "p": PCR}
HIT2 = 11.6

def grid_bg():
    im = px.canvas((14, 22, 30)); d = ImageDraw.Draw(im)
    for x in range(0, W, 20): d.line([x, 0, x, H], fill=(22, 36, 48) if x % 100 else (36, 58, 72))
    for y in range(0, H, 20): d.line([0, y, W, y], fill=(22, 36, 48) if y % 100 else (36, 58, 72))
    for x in range(0, W, 100):
        for y in range(0, H, 100): d.line([x - 3, y, x + 3, y], fill=GLASS[2]); d.line([x, y - 3, x, y + 3], fill=GLASS[2])
    return im
GRID = grid_bg()

def jag(x0, x1, y, up, seed):
    r_ = np.random.RandomState(seed); pts = []
    for x in range(int(x0), int(x1) + 1, 4): pts.append((x, y + (r_.randint(-3, 4) if up else r_.randint(-3, 4))))
    return pts

def section(t):
    ts = step(t); im = GRID.copy(); d = ImageDraw.Draw(im)
    hit = ts >= HIT2
    # 층이 위에서 하나씩 내려와 쌓임(12fps, overshoot)
    bulge = 22 * out_back(seg(ts, 16.4, 17.2), 2.0) if ts >= 16.4 else 0
    for i, (k, x0, x1) in enumerate(LX):
        u = out_back(seg(ts, 5.3 + i * 0.25, 5.6 + i * 0.25), 1.6); dy = int(-420 * (1 - u))
        if u <= 0: continue
        rp = RAMP[k]; top = jag(x0, x1, CY0 + dy, True, i); bot = jag(x0, x1, CY1 + dy, False, i + 9)
        poly = top + bot[::-1]
        if k == "p" and bulge > 0:   # 뒤 플라스틱이 오른쪽으로 휨
            right = [(x1 + bulge * math.exp(-((y - HY) / 70) ** 2), y) for y in range(CY0 + dy, CY1 + dy + 1, 6)]
            poly = top[:-1] + right + bot[::-1][1:]
        d.polygon(poly, fill=rp[1], outline=INK)
        if k != "f":
            d.line([x0 + 2, CY0 + dy + 4, x0 + 2, CY1 + dy - 4], fill=rp[2]); d.line([x1 - 2, CY0 + dy + 4, x1 - 2, CY1 + dy - 4], fill=rp[0])
            im = px.dither(im, [x0 + 4, CY0 + dy + 4, x1 - 4, CY1 + dy - 4], rp[0], 0.12); d = ImageDraw.Draw(im)
    # 총알(옆모습): 10.8~11.6 날아옴 → 닿으면 납작해지며 멈춤
    if ts >= 10.8:
        gx = LX[0][1]
        if not hit:
            x = -30 + (gx + 2 - (-30)) * in_cubic(seg(t, 10.8, HIT2)); L, Hh = 34, 12
        else:
            k = out_back(seg(ts, HIT2, HIT2 + 0.3)); x = gx + 6; L, Hh = int(34 - 18 * k), int(12 + 10 * k)
        d.rectangle([x - L, HY - Hh // 2, x - Hh // 2, HY + Hh // 2], fill=GOLD[1], outline=INK)
        d.ellipse([x - Hh, HY - Hh // 2, x, HY + Hh // 2], fill=GOLD[1], outline=INK); d.line([x - L + 2, HY - Hh // 2 + 2, x - 4, HY - Hh // 2 + 2], fill=GOLD[2])
        if not hit: d.line([x - L - 40, HY, x - L - 4, HY], fill=CREAM[1])
    if hit:
        if t < HIT2 + 0.12: star(d, LX[0][1] + 4, HY, 30, (CREAM[0], CREAM[1], CREAM[2]))
        # 금: 앞 유리부터 뒤 유리 쪽으로 번짐(12fps)
        for i, (k, x0, x1) in enumerate(LX):
            if k != "g": continue
            u = seg(ts, HIT2 + i * 0.35, HIT2 + 0.6 + i * 0.35)
            if u <= 0: continue
            crack(d, x0 + 4, HY, 90 - i * 10, u, 20 + i, n=9, c=GLASS[2], c2=CREAM[2], box=(x0 + 1, CY0 + 2, x1 - 1, CY1 - 2))
        draw_parts(d, burst(31, HIT2, 22, LX[0][1], HY, 150, 180, 60, g=300, life=0.9), t, (GLASS[0], GLASS[1], GLASS[2]))
    # 충격이 옆으로 퍼짐: 각 층에서 위아래로 넓어지는 금색 디더 띠(13.6~16.4)
    if 13.6 <= ts < 19.4:
        for i, (k, x0, x1) in enumerate(LX):
            ext = 40 + 150 * out_cubic(seg(ts, 13.8 + i * 0.22, 15.2 + i * 0.22))
            if ext <= 40 and ts < 13.8 + i * 0.22: continue
            fade = 1 - seg(ts, 17.6, 19.4)
            m = (_XS >= x0) & (_XS <= x1 + (bulge if k == "p" else 0)) & (abs(_YS - HY) < ext)
            im = px.dither_mask(im, m, GOLD[1], 0.32 * fade * (1.0 - i * 0.07))
        d = ImageDraw.Draw(im)
        if ts < 16.4:
            for sy in (-1, 1):   # 위·아래 화살표
                ay = HY + sy * (60 + 70 * out_cubic(seg(ts, 13.8, 15.4)))
                d.line([300, HY + sy * 30, 300, ay], fill=GOLD[1], width=3); d.polygon([(292, ay), (308, ay), (300, ay + sy * 12)], fill=GOLD[1], outline=INK)
    # 파편: 뒤 유리에서 떨어진 조각이 플라스틱 앞에서 멈춤(19.4~)
    if ts >= 19.4:
        r_ = np.random.RandomState(41); px_x = LX[-1][1]
        for j in range(12):
            y0 = HY + r_.randint(-60, 60); u = out_cubic(seg(ts, 19.6 + j * 0.04, 20.2 + j * 0.04)); x = LX[-2][1] - 30 + (px_x - 4 - (LX[-2][1] - 30)) * u
            d.polygon([(x, y0), (x + 5, y0 - 3), (x + 6, y0 + 3), (x + 1, y0 + 4)], fill=GLASS[2], outline=INK)
        if ts >= 20.4:   # 안쪽 = 안전한 쪽: 표시
            d.rectangle([LX[-1][2] + 30, 300, LX[-1][2] + 58, 380], outline=GOLD[1]); text(d, (LX[-1][2] + 44, 386), "안쪽", GOLD[1], px.FB11, "mt")
    # 라벨(지시선 + 명판 하나씩)
    gx0, gx1 = LX[0][1], LX[0][2]; fx = LX[1][1]; pxx = LX[-1][1]
    if 8.0 <= ts < 10.8:
        leader(d, [(gx0 + gx1) // 2, 200, 40, 176]); tag(im, (10, 160), "유리") ; d = ImageDraw.Draw(im)
        if ts >= 8.6: leader(d, [fx + 3, 250, 300, 152]); tag(im, (W - 10, 136), "접착 막", anchor="r"); d = ImageDraw.Draw(im)
        if ts >= 9.2: leader(d, [pxx + 26, 470, 312, 520]); tag(im, (W - 10, 520), "폴리카보네이트", anchor="r"); d = ImageDraw.Draw(im)
        if ts >= 8.6:   # 접착 막 강조: 깜빡이는 테두리
            for k, x0, x1 in LX:
                if k == "f" and int(t * 6) % 2 == 0: d.rectangle([x0 - 1, CY0 + 4, x1 + 1, CY1 - 4], outline=GOLD[2])
    if 16.4 <= ts < 19.4 and ts >= 16.8: leader(d, [pxx + 52 + int(bulge), HY, 320, 470]); tag(im, (W - 10, 470), "휘면서 받는다", anchor="r"); d = ImageDraw.Draw(im)
    if 19.4 <= ts < 22.0 and ts >= 20.2: leader(d, [pxx + 2, HY - 40, 60, 500]); tag(im, (10, 496), "파편은 여기서 멈춤"); d = ImageDraw.Draw(im)
    # 전경: 크게 잘린 측정 자(아래)
    d.rectangle([-4, 584, W + 4, H], fill=CREAM[1], outline=INK); d.line([0, 586, W, 586], fill=CREAM[2])
    for k in range(0, W, 10): d.line([k, 586, k, 592 if k % 50 else 600], fill=INK)
    im = px.dither(im, [0, 610, W, H], CREAM[0], 0.4)
    return im

def ov_sec(o, t):
    ts = step(t)
    cards = [(5.2, "방탄유리를 잘라 보면", "유리 + 플라스틱 샌드위치"), (8.0, "겹 사이에 얇은 접착 막", "겹겹이 붙여 한 장으로"),
             (10.8, "① 앞 유리가 깨지며", "총알의 힘을 먼저 받는다"), (13.6, "② 충격이 옆으로 퍼진다", "여러 겹에 나눠서"),
             (16.4, "③ 뒤 플라스틱이 휜다", "남은 힘을 받아낸다")]
    if ts < 19.4:
        a, ttl, sub = ([c for c in cards if c[0] <= ts] or cards[:1])[-1]
        y = int(-150 + 150 * out_back(seg(ts, a, a + 0.4)))
        s = sign(o, [50, 14 + y, 310, 96 + y], ttl); text(s, (180, 54 + y), sub, INK, px.FB11, "mt")
    else:   # ▶ 단계 목록
        y = int(-170 + 170 * out_back(seg(ts, 19.4, 19.8)))
        s = sign(o, [40, 14 + y, 320, 124 + y], "총알이 멈추는 순서")
        for k, s_ in enumerate(("▶ 앞 유리가 깨진다", "▶ 겹을 따라 퍼진다", "▶ 뒤 층이 받아낸다")):
            if ts >= 19.6 + k * 0.4: text(s, (84, 40 + y + k * 26), s_, INK if k < 2 else GOLD[0], px.FB11)
        if ts >= 20.6: chip(o, (W - 14, 134), "맨 안쪽: 파편 막는 층", anchor="r")

# ---------------- 4) 마지막 카드 (31~34초) ----------------
def ov_end(o, t):
    ts = step(t); u = out_back(seg(ts, 31.0, 31.5)); yy = int(14 - 220 * (1 - u))
    s = sign(o, [14, yy, 346, yy + 170], "같은 총알, 다른 유리")
    text(s, (34, yy + 50), "보통 유리 한 장", INK, px.FB11); big(o, (250, yy + 56), "뚫림", CREAM[0], scale=2)
    text(s, (34, yy + 104), "겹친 유리 약 3cm", INK, px.FB11); big(o, (250, yy + 110), "멈춤", GOLD[1], scale=2)
    d = ImageDraw.Draw(o)
    if ts >= 32.0:   # 도장
        k = 1.0 if ts >= 32.0 + 2 / 12 else 1.25; sx, sy = 98, yy + 142
        w_, h_ = int(104 * k), int(26 * k); d.rectangle([sx - w_ // 2, sy - h_ // 2, sx + w_ // 2, sy + h_ // 2], outline=RED[1], width=2)
        d.rectangle([sx - w_ // 2 + 4, sy - h_ // 2 + 4, sx + w_ // 2 - 4, sy + h_ // 2 - 4], outline=RED[1]); text(d, (sx, sy), "관통 없음", RED[1], px.FB11, "mm")

# ---------------- 타임라인 ----------------
CAPS = [(0, 2.6, "총알을 막는 유리, 두께는 약 3cm", "약 3cm"), (2.6, 5.2, "보통 유리는 맞으면 그대로 뚫린다", "뚫린다"),
        (5.2, 8.0, "잘라 보면 유리와 플라스틱 샌드위치", "샌드위치"), (8.0, 10.8, "진짜 비밀은 겹 사이의 얇은 접착 막", "접착 막"),
        (10.8, 13.6, "총알이 오면 앞 유리가 먼저 깨지며 버틴다", "앞 유리"), (13.6, 16.4, "충격은 여러 겹을 따라 옆으로 퍼진다", "옆으로"),
        (16.4, 19.4, "뒤쪽 플라스틱이 휘면서 남은 힘을 받는다", "휘면서"), (19.4, 22.0, "맨 안쪽 층은 파편이 튀는 것까지 막는다", "파편"),
        (22.0, 25.0, "그래서 금이 가도 조각이 흩어지지 않는다", "흩어지지"), (25.0, 28.0, "겹이 많고 두꺼울수록 센 총알도 막는다", "두꺼울수록"),
        (28.0, 31.0, "그래도 '절대 안 뚫리는' 유리는 없다", "절대"), (31.0, T, "방탄유리, 어디서 본 적 있나요?", "어디서")]
SHAKES = [(0.5, 3), (3.05, 2), (HIT2, 3), (28.4, 2), (29.1, 2), (29.7, 2)]
SFX = [(0.0, "whoosh_rise"), (0.5, "hit_crunch"), (0.52, "clank")] + [(0.6 + i * 0.1, "tick") for i in range(9)] + [(1.6, "blip"), (2.6, "pop_low"), (2.9, "whoosh_soft"), (3.05, "zap"), (3.35, "pop_low"),
       (4.0, "whoosh_soft"), (4.4, "clank"), (4.6, "whoosh_rise"), (5.2, "pop_low")] + [(5.3 + i * 0.25, "pop_8bit") for i in range(7)] + \
      [(8.0, "pop_low"), (8.6, "blip"), (9.2, "blip"), (10.8, "pop_low"), (10.9, "whoosh_soft"), (HIT2, "hit_crunch"), (HIT2 + 0.02, "clank"), (13.6, "pop_low"), (13.8, "whoosh_rise"),
       (16.4, "pop_low"), (16.6, "buzz_down"), (19.4, "pop_low"), (19.6, "blip"), (20.0, "blip"), (20.4, "blip"), (20.6, "coin_get"), (21.8, "whoosh_soft"), (22.0, "pop_low"),
       (25.0, "pop_low"), (25.4, "blip"), (26.0, "blip"), (28.0, "pop_low"), (28.4, "hit_crunch"), (29.1, "hit_crunch"), (29.7, "hit_crunch"), (31.0, "clank"), (32.0, "lock_beep"), (32.2, "jingle_up")]
SILENT = [(0.3, 0.5), (HIT2 - 0.2, HIT2)]

ZIN = (4.4, 5.2)
def scene_at(t):
    if t < 2.6:
        z = 1.0 + 0.06 * in_out(seg(t, 0, 2.6)) + (0.04 if 0.5 <= t < 0.7 else 0); return front(t), 180, 330, z, ov_front
    if t < ZIN[0]:
        return side(t), 180, 330, 1.0 + 0.04 * in_out(seg(t, 2.6, ZIN[0])), ov_side
    if t < ZIN[1]:   # 방탄유리 판 단면으로 파고듦(연속 줌)
        u = in_cubic(seg(t, ZIN[0], ZIN[1])); return side(t), 180 + (PANE_X - 180) * u, 330, 1.04 + 4.0 * u, ov_side
    if t < 22.0:
        z = 1 + 0.5 * (1 - out_cubic(seg(t, ZIN[1], ZIN[1] + 0.8))) + 0.04 * in_out(seg(t, 8.0, 10.8)) - 0.04 * in_out(seg(t, 10.8, 11.4))
        cx = 180
        return section(t), cx, 340, z, ov_sec
    if t < 31.0:
        z = 1.0 + 0.04 * in_out(seg(t, 22.0, 28.0)); return front(t), 180, 330, z, ov_front
    return front(t), 180, 330, 1.04 - 0.04 * out_cubic(seg(t, 31.0, 32.0)), ov_end

def overlay(out, t, fn):
    """간판·칩: 카메라 줌·흔들림과 무관하게 화면에 고정(줌으로 글자가 잘리지 않게)"""
    h = Image.new("RGB", (W, H), (255, 0, 255)); fn(h, t)
    key = (np.asarray(h) == (255, 0, 255)).all(-1); O = np.asarray(out).copy(); U = np.asarray(px.up(h))
    K = np.repeat(np.repeat(~key, S, 0), S, 1); O[K] = U[K]; return Image.fromarray(O)

BOUNDS = [(2.3, 2.6), (21.7, 22.0)]
def frame(t):
    im, cx, cy, z, ov = scene_at(t); out = px.cam(px.limit(im, 18), cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: nim, ncx, ncy, nz, _ = scene_at(b + 0.001); out = px.dissolve(out, px.cam(px.limit(nim, 18), ncx, ncy, nz), seg(t, a, b))
    out = px.shake(out, t, SHAKES); out = overlay(out, t, ov); return px.hud(out, t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD121", SFX, SILENT, only=[0.2, 2, 3.2, 4.8, 6.5, 9.4, 12.2, 15, 17.8, 20.8, 23.5, 26.8, 29.9, 33.5])
    else: px.render_video(frame, T, OUT, "MD121", SFX, SILENT, bgm="daily3"); print("done")
