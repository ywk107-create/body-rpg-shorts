"""MD126 강화에서 고성까지 510km, DMZ 평화의 길 (최전방 지도, 픽셀 v2, 34초) → out/MD126/MD126.mp4 + contact.png
사용: python mil/px_md126.py [--preview]
흐름: 0초 새벽 능선 철책 옆 산길을 걷는 사람 + 크게 잘린 이정표(510km 카운터) → 이정표 속 작은 지도로 줌인
→ 전술 격자 위 접경 개략 지도: 휴전선(빨간 점선) 남쪽으로 강화→고성 길이 그려지고 km 카운터, 시·군 10곳 아군 초록 표지가 차례로
→ 고성 바닷가: 해안 철책 옆길을 걷는 사람들, 2019.4.27 카드 → 한반도 남쪽 둘레 개략 지도: 해파랑·남파랑·서해랑길 위로
DMZ 구간이 마지막으로 이어져 한 바퀴(2024.9.23, 약 4,500km) → 다시 산길, 테마노선 사전 신청(▶ 목록) → 마지막 카드 + 도장.
사실: 두루누비·정책브리핑·문체부 보도자료·서울신문·아시아경제·뉴데일리·헤럴드경제·ANN 중 2곳 이상 일치한 것만. 지도는 개략(좌표 단순화).
간판·칩은 카메라 뒤 고정층(overlay)에 그린다. 카메라·입자 30fps, 물체 12fps 스텝."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px
from px import (W, H, S, INK, NIGHT, STEEL, CREAM, GOLD, OLIVE, panel, screw, text, big, sign, tag, leader,
                seg, out_back, in_out, out_cubic, in_cubic, step, clamp, chip, star, oval_shadow, sprite)
FPS, T = 30, 34.0
OUT = "out/MD126"
TEAL = ((14, 22, 30), (22, 36, 48), (36, 58, 72))          # 전술 격자 바탕·새벽 하늘
SEAR = ((16, 34, 52), (34, 70, 98), (90, 140, 170))        # 바다
LAND = ((36, 44, 28), (58, 70, 40), (92, 106, 62))         # 땅(지도)
GREEN = ((24, 70, 40), (60, 160, 84), (150, 230, 160))     # 아군 표지
RED = ((110, 26, 22), (190, 44, 34), (236, 96, 72))        # 휴전선·도장
SAND = ((92, 78, 52), (150, 130, 92), (206, 190, 146))     # 모래·흙길
DAWN = ((96, 60, 40), (170, 104, 60), (236, 170, 96))      # 새벽 노을
_YS, _XS = np.mgrid[0:H, 0:W]

def paste(im, spr, x, y): im.paste(spr, (int(x), int(y)), spr); return im

def stamp(d, sx, sy, s, k=1.0, w0=112, h0=26):
    w_, h_ = int(w0 * k), int(h0 * k)
    d.rectangle([sx - w_ // 2, sy - h_ // 2, sx + w_ // 2, sy + h_ // 2], outline=RED[1], width=2)
    d.rectangle([sx - w_ // 2 + 4, sy - h_ // 2 + 4, sx + w_ // 2 - 4, sy + h_ // 2 - 4], outline=RED[1]); text(d, (sx, sy), s, RED[1], px.FB11, "mm")

def dashed(d, pts, c, on=5, off=4, w=2):
    acc = 0.0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0); s_ = 0.0
        while s_ < L:
            ph = (acc + s_) % (on + off); seglen = min((on - ph) if ph < on else (on + off - ph), L - s_)
            if ph < on:
                a, b = s_ / L, (s_ + seglen) / L; d.line([x0 + (x1 - x0) * a, y0 + (y1 - y0) * a, x0 + (x1 - x0) * b, y0 + (y1 - y0) * b], fill=c, width=w)
            s_ += max(seglen, 0.5)
        acc += L

def partial(pts, u):
    """꺾은선을 길이 비율 u만큼 잘라 돌려준다"""
    Ls = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]; tot = sum(Ls); want = tot * clamp(u); out = [pts[0]]
    for (a, b), L in zip(zip(pts, pts[1:]), Ls):
        if want >= L: out.append(b); want -= L
        else:
            if L > 0: out.append((a[0] + (b[0] - a[0]) * want / L, a[1] + (b[1] - a[1]) * want / L))
            break
    return out

# ---- 걷는 사람(옆모습, 배낭) 2프레임 ----
def hiker(pose):
    leg = [((14, 56), (22, 56), (30, 88), (22, 88)), ((14, 56), (22, 56), (12, 88), (4, 88))] if pose else \
          [((14, 56), (22, 56), (20, 88), (12, 88)), ((14, 56), (22, 56), (20, 88), (12, 88))]
    parts = [(list(leg[1]), ((30, 34, 30), (54, 60, 50), (84, 92, 76))),
             (("r", (2, 20, 14, 52)), OLIVE),                                    # 배낭
             ([(12, 18), (26, 18), (28, 58), (12, 58)], ((40, 52, 64), (64, 84, 104), (104, 128, 150))),   # 몸통(겉옷)
             (list(leg[0]), ((30, 34, 30), (54, 60, 50), (84, 92, 76))),
             (("e", (13, 2, 29, 18)), ((150, 104, 76), (196, 146, 108), (230, 190, 150))),   # 머리
             (("r", (12, 0, 30, 6)), ((110, 26, 22), (190, 44, 34), (236, 96, 72)))]          # 모자
    return sprite(36, 92, parts)
HIK = [hiker(0), hiker(1)]
SMALL = [h.resize((18, 46), Image.NEAREST) for h in HIK]

# ---------------- 1) 새벽 산길 (0~5.4, 28~31초) ----------------
def ridge(seed, y0, amp, n=9):
    r_ = np.random.RandomState(seed); xs = np.linspace(-20, W + 20, n); return [(x, y0 + r_.uniform(-amp, amp)) for x in xs]

FENCE = [(0, 318), (80, 300), (160, 306), (240, 290), (W, 296)]
def fence_y(x):
    for (x0, y0), (x1, y1) in zip(FENCE, FENCE[1:]):
        if x0 <= x <= x1: return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return FENCE[-1][1]

def trail_bg():
    im = px.canvas(TEAL[0]); im = px.dither(im, [0, 150, W, 250], DAWN[0], 0.35); im = px.dither(im, [0, 200, W, 250], DAWN[1], 0.3); d = ImageDraw.Draw(im)
    d.ellipse([230, 214, 270, 254], fill=DAWN[2], outline=DAWN[0])
    for k, (sd, y0, amp, c) in enumerate(((3, 236, 14, TEAL[1]), (5, 268, 18, NIGHT[1]), (8, 300, 10, NIGHT[2]))):
        pts = ridge(sd, y0, amp); d.polygon(pts + [(W + 20, H), (-20, H)], fill=c, outline=INK)
    # 먼 초소 실루엣
    d.rectangle([292, 250, 308, 270], fill=NIGHT[0], outline=INK); d.polygon([(288, 250), (312, 250), (300, 242)], fill=NIGHT[0], outline=INK)
    # 철책(능선을 따라)
    for x in range(0, W + 1, 16):
        y = fence_y(x); d.line([x, y, x, y - 26], fill=STEEL[1], width=2); d.point((x - 1, y - 26), fill=STEEL[2])
    for k in range(4): d.line([(x, fence_y(x) - 6 - k * 6) for x in range(0, W + 1, 16)], fill=STEEL[0] if k % 2 else STEEL[1])
    for x in range(8, W, 16):
        y = fence_y(x) - 27
        for j in range(3): d.ellipse([x - 4 + j * 3, y - 3, x + j * 3, y + 1], outline=STEEL[2])   # 윤형 철조망
    # 리본(길 표지)
    for x in (64, 176, 272): y = fence_y(x) - 18; d.polygon([(x + 1, y), (x + 9, y + 3), (x + 1, y + 7)], fill=GOLD[1], outline=INK)
    # 흙길: 아래에서 철책 옆으로
    d.polygon([(110, H), (250, H), (238, 460), (226, 360), (200, 330), (176, 330), (190, 370), (180, 460)], fill=SAND[1], outline=INK)
    im = px.dither(im, [100, 470, 260, H], SAND[0], 0.3); d = ImageDraw.Draw(im)
    d.line([(184, 340), (196, 400), (200, 470), (186, 560)], fill=SAND[2])
    # 풀 덤불
    r_ = np.random.RandomState(4)
    for _ in range(40):
        x, y = r_.randint(0, W), r_.randint(330, 600)
        if 170 < x < 260 and y < 600: continue
        d.line([x, y, x - 2, y - 6], fill=OLIVE[2]); d.line([x, y, x + 3, y - 5], fill=OLIVE[1])
    return im
TRAIL = trail_bg()

def trail(t, gate=False):
    ts = step(t); im = TRAIL.copy(); d = ImageDraw.Draw(im)
    # 걷는 사람: 길을 따라 멀어짐(12fps 다리 2프레임)
    u = seg(t, 0, 5.4) if not gate else seg(t, 28.0, 31.0)
    y = 520 - 120 * u; x = 196 + 8 * u; sc = 1.0 - 0.45 * u; f = HIK[int(ts * 6) % 2]
    spr = f.resize((max(8, int(36 * sc * 1.5)), max(20, int(92 * sc * 1.5))), Image.NEAREST)
    im = oval_shadow(im, x, y + 2, spr.width * 0.7, 4, 0.6); paste(im, spr, x - spr.width // 2, y - spr.height); d = ImageDraw.Draw(im)
    if gate:   # 테마노선 출입문(철문) + 안내판
        panel(d, [214, 300, 222, 344], STEEL); panel(d, [250, 296, 258, 340], STEEL)
        for k in range(5): d.line([224 + k * 6, 304, 224 + k * 6, 338], fill=STEEL[1])
        d.line([222, 306, 250, 304], fill=STEEL[2], width=2); d.rectangle([228, 314, 244, 326], fill=GOLD[1], outline=INK)
        if ts >= 28.6: leader(d, [236, 320, 300, 420]); tag(im, (W - 10, 420), "테마노선 입구", anchor="r"); d = ImageDraw.Draw(im)
    # 전경: 크게 잘린 이정표(왼쪽) — 판 안에 작은 지도
    d.rectangle([60, 330, 76, H], fill=SAND[0], outline=INK); d.line([62, 332, 62, H], fill=SAND[1])
    panel(d, [-8, 360, 150, 470], SAND, bevel=2)
    d.rectangle([4, 372, 138, 458], fill=TEAL[0], outline=INK)
    for x in range(4, 138, 10): d.line([x, 372, x, 458], fill=TEAL[1])
    d.polygon([(4, 458), (4, 420), (30, 412), (60, 404), (90, 396), (120, 388), (138, 380), (138, 458)], fill=LAND[1], outline=INK)
    dashed(d, [(4, 406), (40, 396), (80, 386), (120, 380), (138, 372)], RED[1], 3, 3, 1)
    d.line([(10, 430), (40, 422), (70, 414), (100, 410), (130, 400)], fill=GOLD[2], width=2)
    for sx, sy in ((2, 366), (144, 366), (2, 464), (144, 464)): screw(d, sx, sy)
    d.rectangle([-8, 476, 120, 498], fill=SAND[1], outline=INK); text(d, (6, 481), "DMZ 평화의 길", INK, px.FB11)
    d.polygon([(120, 476), (138, 487), (120, 498)], fill=SAND[1], outline=INK)
    return im

def ov_trail(o, t):
    ts = step(t)
    if ts < 2.6:
        y = int(-6 * (1 - out_back(seg(ts, 0.0, 0.3))))
        s = sign(o, [60, 14 + y, 300, 120 + y], "강화에서 고성까지")
        n = int(510 * out_cubic(seg(ts, 0.3, 1.4))); bx = big(o, (170, 80 + y), str(n), GOLD[1] if n >= 510 else CREAM[0], scale=2)
        text(s, (bx[2] + 4, bx[3] - 16), "km", INK, px.FB11)
        if ts >= 1.6: chip(o, (W - 14, 132), "걷는 길", ramp=GOLD, anchor="r")
    elif ts < 5.4:
        y = int(-150 + 150 * out_back(seg(ts, 2.6, 3.0)))
        s = sign(o, [40, 14 + y, 320, 96 + y], "휴전선과 가까운 땅을 잇는 길"); text(s, (180, 54 + y), "DMZ 평화의 길", GOLD[0], px.FB11, "mt")
    else:
        y = int(-170 + 170 * out_back(seg(ts, 28.0, 28.4)))
        s = sign(o, [40, 14 + y, 320, 124 + y], "테마노선 12개 구간")
        for k, s_ in enumerate(("▶ 누리집·두루누비 앱", "▶ 미리 신청해야 걷는다")):
            if ts >= 28.4 + k * 0.4: text(s, (80, 44 + y + k * 28), s_, INK if k == 0 else GOLD[0], px.FB11)
        if ts >= 29.4: chip(o, (W - 14, 134), "2026년 운영은 11.30 종료", ramp=STEEL, anchor="r")

# ---------------- 2) 접경 개략 지도 (5.4~13.8, 31~34초) ----------------
def P(lon, lat): return ((lon - 126.2) * 138, 230 + (38.85 - lat) * 174)
MDL = [P(*p) for p in ((126.05, 37.74), (126.68, 37.77), (126.68, 37.96), (127.0, 38.02), (127.2, 38.25), (127.5, 38.3), (127.9, 38.3), (128.1, 38.33), (128.3, 38.55), (128.37, 38.62))]
TOWNS = [("강화", 126.45, 37.72, "b"), ("김포", 126.64, 37.66, "b"), ("고양", 126.84, 37.64, "b"), ("파주", 126.80, 37.86, "a"), ("연천", 127.07, 38.06, "a"),
         ("철원", 127.31, 38.15, "b"), ("화천", 127.71, 38.10, "b"), ("양구", 127.99, 38.11, "a"), ("인제", 128.17, 38.07, "b"), ("고성", 128.47, 38.38, "b")]
TP = [P(lo, la) for _, lo, la, _ in TOWNS]
ROUTE = [TP[0], TP[1], TP[2], TP[3], TP[4], TP[5], TP[6], TP[7], TP[8], TP[9]]
EAST = [P(*p) for p in ((128.32, 39.0), (128.47, 38.45), (128.6, 38.2), (128.78, 37.9), (128.95, 37.5))]

def grid_bg():
    im = px.canvas(TEAL[0]); d = ImageDraw.Draw(im)
    for x in range(0, W, 20): d.line([x, 0, x, H], fill=TEAL[1] if x % 100 else TEAL[2])
    for y in range(0, H, 20): d.line([0, y, W, y], fill=TEAL[1] if y % 100 else TEAL[2])
    # 땅: 바다(서쪽·동쪽) 빼고 전부
    x_w = P(126.22, 38)[0]
    land = [(x_w, 140), (EAST[0][0], 140)] + EAST + [(EAST[-1][0], 540), (x_w, 540)]
    d.polygon(land, fill=LAND[1], outline=INK)
    est = [P(126.22, 37.86), P(126.7, 37.78), P(126.6, 37.7), P(126.22, 37.58)]; d.polygon(est, fill=TEAL[0], outline=INK)   # 한강 하구
    gx, gy = P(126.45, 37.7); d.ellipse([gx - 15, gy - 13, gx + 15, gy + 13], fill=LAND[1], outline=INK)      # 강화도(개략)
    im = px.dither(im, [0, 140, W, 540], LAND[0], 0.18)
    # 휴전선 북쪽은 어둡게(디더)
    m = Image.new("L", (W, H)); ImageDraw.Draw(m).polygon([(0, 140), (W, 140)] + [(W, MDL[-1][1])] + MDL[::-1] + [(0, MDL[0][1])], fill=255)
    im = px.dither_mask(im, np.asarray(m) > 0, INK, 0.45); d = ImageDraw.Draw(im)
    for x in range(0, W, 100):
        for y in range(0, H, 100): d.line([x - 3, y, x + 3, y], fill=GREEN[2]); d.line([x, y - 3, x, y + 3], fill=GREEN[2])
    dashed(d, MDL, RED[1], 5, 4, 2)
    text(d, (24, 152), "서해", SEAR[2], px.FB11); text(d, (322, 470), "동해", SEAR[2], px.FB11)
    return im
MAP = grid_bg()

COMPASS = sprite(90, 90, [(("e", (0, 0, 89, 89)), STEEL), (("e", (8, 8, 81, 81)), CREAM)])
def map_scene(t, end=False):
    ts = step(t); im = MAP.copy(); d = ImageDraw.Draw(im)
    if not end and ts < 5.6: u = 0
    else: u = 1.0 if end else in_out(seg(ts, 5.6, 8.0))
    pts = partial(ROUTE, u)
    if len(pts) > 1:
        d.line(pts, fill=INK, width=5); d.line(pts, fill=GOLD[1], width=3)
        for k in range(len(pts) - 1): d.line([pts[k], pts[k + 1]], fill=GOLD[2], width=1)
        hx, hy = pts[-1]
        if not end and u < 1: paste(im, SMALL[int(ts * 6) % 2], hx - 9, hy - 46); d = ImageDraw.Draw(im)
    if ts >= 7.0 and not end: leader(d, [MDL[5][0], MDL[5][1], 200, 190]); tag(im, (190, 178), "휴전선(개략)"); d = ImageDraw.Draw(im)
    for i, (nm, lo, la, pos) in enumerate(TOWNS):
        a0 = 8.4 + i * 0.25 if i < 5 else 11.2 + (i - 5) * 0.25
        if not end and ts < a0: continue
        x, y = TP[i]; k = 1.0 + (0.5 * (1 - out_back(seg(ts, a0, a0 + 0.25))) if not end else 0)
        r_ = 5 * k; d.rectangle([x - r_, y - r_, x + r_, y + r_], fill=GREEN[1], outline=INK); d.rectangle([x - r_ + 2, y - r_ + 2, x - 1, y - 1], fill=GREEN[2])
        ty = y + 9 if pos == "b" else y - 22
        if nm == "파주": text(d, (x - 6, ty), nm, CREAM[2], px.FB11, "ra")
        elif nm == "강화": text(d, (x - 4, ty + 2), nm, CREAM[2], px.FB11, "ma")
        else: text(d, (x, ty), nm, CREAM[2], px.FB11, "ma")
    # 전경: 크게 잘린 나침반(오른쪽 아래)·지도 접힌 모서리(왼쪽 아래)
    paste(im, COMPASS, 300, 560); d = ImageDraw.Draw(im); d.line([345, 605, 352, 572], fill=RED[1], width=3); d.line([345, 605, 338, 636], fill=STEEL[1], width=3)
    d.polygon([(0, 560), (70, 600), (60, H), (0, H)], fill=CREAM[1], outline=INK); d.line([(2, 564), (66, 600)], fill=CREAM[2])
    im = px.dither(im, [0, 600, 60, H], CREAM[0], 0.4)
    return im

def ov_map(o, t):
    ts = step(t)
    if ts < 8.2:
        y = int(-150 + 150 * out_back(seg(ts, 5.4, 5.8)))
        s = sign(o, [60, 14 + y, 300, 120 + y], "서쪽 끝 → 동쪽 끝")
        n = int(510 * in_out(seg(ts, 5.6, 8.0))); bx = big(o, (170, 80 + y), str(n), GOLD[1] if n >= 510 else CREAM[0], scale=2); text(s, (bx[2] + 4, bx[3] - 16), "km", INK, px.FB11)
    elif ts < 11.0:
        y = int(-150 + 150 * out_back(seg(ts, 8.2, 8.6)))
        s = sign(o, [40, 14 + y, 320, 120 + y], "코스 35개 · 시·군 10곳")
        n = min(5, int(seg(ts, 8.4, 9.65) * 5.999)); big(o, (180, 82 + y), f"{n}/10", GOLD[1] if n else CREAM[0], scale=2)
    else:
        y = int(-150 + 150 * out_back(seg(ts, 11.0, 11.4)))
        s = sign(o, [40, 14 + y, 320, 120 + y], "인천·경기 → 강원")
        n = 5 + min(5, int(seg(ts, 11.2, 12.45) * 5.999)); big(o, (180, 82 + y), f"{n}/10", GOLD[1] if n == 10 else CREAM[0], scale=2)

# ---------------- 3) 고성 바닷가 (13.8~19.4초) ----------------
def coast_bg():
    im = px.canvas(TEAL[1]); im = px.dither(im, [0, 120, W, 200], DAWN[0], 0.3); d = ImageDraw.Draw(im)
    d.rectangle([0, 200, W, 330], fill=SEAR[1]); im = px.dither(im, [0, 200, W, 240], SEAR[0], 0.4); d = ImageDraw.Draw(im)
    # 왼쪽 언덕 위 전망대 건물(개략)
    d.polygon([(-10, 330), (-10, 210), (40, 190), (110, 204), (150, 250), (170, 330)], fill=NIGHT[2], outline=INK)
    panel(d, [20, 150, 92, 196], STEEL, bevel=1); d.rectangle([12, 144, 100, 150], fill=STEEL[2], outline=INK)
    for x in range(28, 90, 12): d.rectangle([x, 160, x + 7, 170], fill=SEAR[2], outline=INK)
    # 모래사장(대각선) + 파도선
    d.polygon([(0, 330), (W, 260), (W, H), (0, H)], fill=SAND[1], outline=INK)
    im = px.dither(im, [0, 300, W, 360], SAND[2], 0.2); im = px.dither(im, [0, 540, W, H], SAND[0], 0.4)
    return im
COAST = coast_bg()

def coast_fence_y(x): return 352 - (x / W) * 74

def coast(t):
    ts = step(t); im = COAST.copy(); d = ImageDraw.Draw(im)
    for k in range(3):   # 파도
        off = (t * 14 + k * 40) % 80
        d.line([(x, 300 - (x / W) * 66 + k * 8 + math.sin((x + off) / 12) * 2) for x in range(0, W + 1, 6)], fill=SEAR[2] if k == 0 else CREAM[2])
    # 해안 철책: 바다와 모래 사이를 따라
    for x in range(0, W + 1, 14):
        y = coast_fence_y(x); d.line([x, y, x, y - 30], fill=STEEL[1], width=2)
    for k in range(4): d.line([(x, coast_fence_y(x) - 6 - k * 7) for x in range(0, W + 1, 14)], fill=STEEL[2] if k % 2 else STEEL[1])
    # 걷는 사람들: 철책 옆길을 오른쪽 위로
    for j in range(4):
        u = seg(t, 13.8 + j * 0.4, 19.4 + j * 0.4); x = -20 + j * -34 + 330 * u + 60; y = coast_fence_y(x) + 40 + j % 2 * 6
        sc = 0.8; f = HIK[(int(ts * 6) + j) % 2]; spr = f.resize((int(36 * sc), int(92 * sc)), Image.NEAREST)
        if -30 < x < W + 30: im = oval_shadow(im, x, y + 1, 14, 3, 0.6); paste(im, spr, x - spr.width // 2, y - spr.height); d = ImageDraw.Draw(im)
    if ts >= 14.4 and ts < 16.6: leader(d, [56, 172, 150, 120 + 30]); tag(im, (150, 140), "고성 · 개략 그림"); d = ImageDraw.Draw(im)
    if ts >= 16.8: leader(d, [260, coast_fence_y(260) - 20, 300, 160 + 10]); tag(im, (W - 10, 156), "해안 철책", anchor="r"); d = ImageDraw.Draw(im)
    # 전경: 크게 잘린 철책 기둥·철조망(오른쪽 아래) + 갯풀
    d.rectangle([300, 420, 322, H], fill=STEEL[1], outline=INK); d.line([302, 422, 302, H], fill=STEEL[2])
    for k in range(4): d.line([200, 470 + k * 30, W, 440 + k * 30], fill=STEEL[0], width=2)
    for x in range(210, W, 14):
        for k in range(2): d.ellipse([x - 6, 452 + k * 60 - 6 - (x - 200) * 0.16, x + 6, 452 + k * 60 + 6 - (x - 200) * 0.16], outline=STEEL[2])
    for x in range(0, 200, 9): d.line([x, H, x + 3, H - 18 - (x * 7) % 14], fill=OLIVE[2]); d.line([x + 4, H, x + 2, H - 12], fill=OLIVE[1])
    return im

def ov_coast(o, t):
    ts = step(t)
    if ts < 16.6:
        y = int(-150 + 150 * out_back(seg(ts, 13.8, 14.2)))
        s = sign(o, [60, 14 + y, 300, 120 + y], "처음 열린 곳: 고성")
        big(o, (180, 80 + y), "4.27", GOLD[1], scale=2); text(s, (250, 74 + y), "2019년", INK, px.FB11)
    else:
        y = int(-150 + 150 * out_back(seg(ts, 16.6, 17.0)))
        s = sign(o, [50, 14 + y, 310, 96 + y], "바닷가 철책 옆길"); text(s, (180, 54 + y), "처음으로 일반인에게 열렸다", INK, px.FB11, "mt")

# ---------------- 4) 한반도 남쪽 둘레 (19.4~28.0초) ----------------
def Q(lon, lat): return (20 + (lon - 125.9) * 84, 156 + (38.75 - lat) * 92)
EASTC = [Q(*p) for p in ((128.37, 38.62), (128.47, 38.45), (128.6, 38.2), (128.9, 37.75), (129.1, 37.5), (129.35, 37.1), (129.45, 36.5), (129.55, 36.05), (129.4, 35.5), (129.2, 35.2), (129.05, 35.1))]
SOUTHC = [Q(*p) for p in ((129.05, 35.1), (128.6, 34.9), (128.4, 34.85), (128.0, 34.85), (127.7, 34.7), (127.4, 34.6), (127.0, 34.5), (126.53, 34.3))]
WESTC = [Q(*p) for p in ((126.53, 34.3), (126.4, 34.6), (126.3, 35.0), (126.45, 35.4), (126.55, 35.95), (126.5, 36.4), (126.2, 36.75), (126.4, 37.0), (126.75, 37.0), (126.6, 37.4), (126.45, 37.72))]
DMZR = [Q(lo, la) for _, lo, la, _ in TOWNS]
NORTH = [Q(*p) for p in ((126.68, 37.77), (126.68, 37.96), (127.0, 38.02), (127.2, 38.25), (127.5, 38.3), (127.9, 38.3), (128.1, 38.33), (128.3, 38.55), (128.37, 38.62))]
SK = WESTC[-1:] + NORTH + EASTC[1:] + SOUTHC[1:] + WESTC[1:]
TRAILS = [("해파랑길", EASTC[::-1], SEAR, (318, 330)), ("남파랑길", SOUTHC, GREEN, (210, 536)), ("서해랑길", WESTC, ((150, 136, 104), (214, 202, 168), (240, 232, 204)), (20, 420)),
          ("DMZ 평화의 길", DMZR, GOLD, (110, 196))]

def pen_bg():
    im = px.canvas(TEAL[0]); d = ImageDraw.Draw(im)
    for x in range(0, W, 20): d.line([x, 0, x, H], fill=TEAL[1] if x % 100 else TEAL[2])
    for y in range(0, H, 20): d.line([0, y, W, y], fill=TEAL[1] if y % 100 else TEAL[2])
    d.polygon(SK, fill=LAND[1], outline=INK)
    m = Image.new("L", (W, H)); ImageDraw.Draw(m).polygon(SK, fill=255); im = px.dither_mask(im, np.asarray(m) > 0, LAND[0], 0.2); d = ImageDraw.Draw(im)
    dashed(d, NORTH, RED[1], 4, 3, 2)
    for x in range(0, W, 100):
        for y in range(0, H, 100): d.line([x - 3, y, x + 3, y], fill=GREEN[2]); d.line([x, y - 3, x, y + 3], fill=GREEN[2])
    return im
PEN = pen_bg()

def pen(t):
    ts = step(t); im = PEN.copy(); d = ImageDraw.Draw(im)
    for k, (nm, pts, rp, lp) in enumerate(TRAILS):
        if k < 3: u = 1.0
        else: u = in_out(seg(ts, 19.8, 21.4))
        p_ = partial(pts, u)
        if len(p_) > 1:
            d.line(p_, fill=INK, width=5); d.line(p_, fill=rp[1], width=3)
        if ts >= 22.4 + k * 0.5 and ts < 25.0:
            x, y = lp; w_ = int(px.FB11.getlength(nm)) + 10
            if x + w_ > W - 4: x = W - 4 - w_
            d.rectangle([x, y, x + w_, y + 15], fill=NIGHT[1], outline=INK); d.rectangle([x, y, x + 2, y + 15], fill=rp[1]); text(d, (x + 6, y + 2), nm, rp[2], px.FB11)
    if ts >= 25.0:   # 한 바퀴: 금색 점이 둘레를 돈다
        loop = DMZR + EASTC[1:] + SOUTHC[1:] + WESTC[1:]
        for j in range(4):
            x, y = partial(loop, ((t - 25.0) * 0.35 + j * 0.25) % 1.0)[-1]; d.rectangle([x - 3, y - 3, x + 3, y + 3], fill=GOLD[2], outline=INK)
    gx, gy = DMZR[-1]
    if ts >= 21.4 and ts < 22.2:   # 마지막 연결: 고성 통일전망대에서
        if t < 21.6: star(d, gx, gy, 22)
        leader(d, [gx, gy, 300, 150]); tag(im, (W - 8, 140), "고성 통일전망대", anchor="r"); d = ImageDraw.Draw(im)
    # 전경: 크게 잘린 배낭 어깨끈(오른쪽 아래) + 전투화 끝(왼쪽 아래)
    d.polygon([(290, H), (310, 540), (360, 520), (360, H)], fill=OLIVE[1], outline=INK); d.rectangle([318, 560, 352, 580], fill=STEEL[1], outline=INK)
    d.line([(312, 548), (358, 528)], fill=OLIVE[2], width=2)
    return im

def ov_pen(o, t):
    ts = step(t)
    if ts < 22.2:
        y = int(-150 + 150 * out_back(seg(ts, 19.4, 19.8)))
        s = sign(o, [60, 14 + y, 300, 96 + y], "2024년 9월 23일"); text(s, (180, 54 + y), "마지막으로 DMZ 구간이 이어짐", INK, px.FB11, "mt")
    elif ts < 25.0:
        y = int(-150 + 150 * out_back(seg(ts, 22.2, 22.6)))
        s = sign(o, [60, 14 + y, 300, 96 + y], "네 길이 한 바퀴로"); text(s, (180, 54 + y), "바다 셋 + 접경 하나", INK, px.FB11, "mt")
    else:
        y = int(-150 + 150 * out_back(seg(ts, 25.0, 25.4)))
        s = sign(o, [50, 14 + y, 310, 120 + y], "코리아둘레길")
        n = int(4500 * out_cubic(seg(ts, 25.4, 26.6))) // 10 * 10; bx = big(o, (176, 82 + y), f"{n:,}", GOLD[1] if n >= 4500 else CREAM[0], scale=2)
        text(s, (bx[2] + 4, bx[3] - 16), "km", INK, px.FB11); text(s, (bx[0] - 4, bx[3] - 16), "약", INK, px.FB11, "ra")

# ---------------- 5) 마지막 카드 (31~34초) ----------------
def ov_end(o, t):
    ts = step(t); u = out_back(seg(ts, 31.0, 31.5)); yy = int(14 - 220 * (1 - u))
    s = sign(o, [14, yy, 346, yy + 170], "걸어서 잇는 둘레")
    text(s, (34, yy + 50), "DMZ 평화의 길", INK, px.FB11); bx = big(o, (244, yy + 56), "510", GOLD[1], scale=2); text(s, (bx[2] + 2, bx[3] - 14), "km", INK, px.FB11)
    text(s, (34, yy + 104), "코리아둘레길", INK, px.FB11); bx = big(o, (244, yy + 110), "4,500", CREAM[0], scale=2)
    text(s, (bx[0] - 4, bx[3] - 14), "약", INK, px.FB11, "ra"); text(s, (bx[2] + 2, bx[3] - 14), "km", INK, px.FB11)
    d = ImageDraw.Draw(o)
    if ts >= 32.0: stamp(d, 100, yy + 146, "4개 길 연결", 1.0 if ts >= 32.0 + 2 / 12 else 1.25)

# ---------------- 타임라인 ----------------
CAPS = [(0, 2.6, "강화에서 고성까지 걷는 길이 510km?", "510km"), (2.6, 5.4, "휴전선과 가까운 땅을 잇는 'DMZ 평화의 길'", "DMZ 평화의 길"),
        (5.4, 8.2, "서쪽 끝 강화에서 동쪽 끝 고성까지 이어진다", "고성"), (8.2, 11.0, "코스는 35개, 지나는 시·군은 10곳", "35개"),
        (11.0, 13.8, "인천·경기를 지나 강원 철원부터 고성까지", "강원"), (13.8, 16.6, "첫 구간은 2019년 4월 27일 고성에서 열렸다", "2019년"),
        (16.6, 19.4, "바닷가 철책 옆길이 처음 일반인에게 열렸다", "처음"), (19.4, 22.2, "2024년 9월 23일, DMZ 구간까지 이어졌다", "9월 23일"),
        (22.2, 25.0, "해파랑·남파랑·서해랑길과 한 바퀴로 연결", "한 바퀴"), (25.0, 28.0, "그렇게 완성된 코리아둘레길, 약 4,500km", "약 4,500km"),
        (28.0, 31.0, "테마노선 12개 구간은 미리 신청해야 걷는다", "미리 신청"), (31.0, T, "510km 중 어느 구간을 걸어 보고 싶나요?", "어느 구간")]
SHAKES = [(1.4, 2), (21.4, 3), (32.0, 2)]
SFX = [(0.0, "whoosh_rise")] + [(0.3 + i * 0.1, "tick") for i in range(11)] + [(1.4, "lock_beep"), (1.6, "blip"), (2.6, "pop_low"), (4.6, "whoosh_rise"),
       (5.4, "pop_low")] + [(5.6 + i * 0.2, "tick") for i in range(12)] + [(8.0, "lock_beep"), (8.2, "pop_low")] + [(8.4 + i * 0.25, "pop_8bit") for i in range(5)] + \
      [(11.0, "pop_low")] + [(11.2 + i * 0.25, "pop_8bit") for i in range(5)] + [(12.5, "coin_get"), (13.8, "whoosh_soft"), (14.0, "pop_low"), (14.4, "blip"),
       (16.6, "pop_low"), (16.8, "blip"), (19.4, "pop_low"), (19.8, "whoosh_soft"), (21.4, "clank"), (21.42, "jingle_up"), (22.2, "pop_low"),
       (22.4, "blip"), (22.9, "blip"), (23.4, "blip"), (23.9, "blip"), (25.0, "pop_low")] + [(25.4 + i * 0.1, "tick") for i in range(12)] + \
      [(26.6, "coin_get"), (28.0, "pop_low"), (28.4, "blip"), (28.8, "blip"), (29.4, "blip"), (31.0, "clank"), (32.0, "lock_beep"), (32.2, "jingle_up")]
SILENT = [(21.2, 21.4)]

ZIN = (4.6, 5.4)
BCX, BCY = 70, 415    # 이정표 속 작은 지도 가운데
def scene_at(t):
    if t < ZIN[0]:
        return trail(t), 180, 360, 1.0 + 0.05 * in_out(seg(t, 0, 4.6)), ov_trail
    if t < ZIN[1]:
        u = in_cubic(seg(t, ZIN[0], ZIN[1])); return trail(t), 180 + (BCX - 180) * u, 360 + (BCY - 360) * u, 1.05 + 4.0 * u, ov_trail
    if t < 13.8:
        z = 1.0 + 0.6 * (1 - out_cubic(seg(t, ZIN[1], ZIN[1] + 0.8))) + 0.04 * in_out(seg(t, 8.2, 13.8)); return map_scene(t), 180, 360, z, ov_map
    if t < 19.4:
        return coast(t), 180, 330, 1.0 + 0.05 * in_out(seg(t, 13.8, 19.4)), ov_coast
    if t < 28.0:
        z = 1.0 + 0.06 * in_out(seg(t, 19.4, 21.4)) - 0.06 * out_cubic(seg(t, 21.4, 22.4)); return pen(t), 180, 340, z, ov_pen
    if t < 31.0:
        return trail(t, gate=True), 180, 360, 1.0 + 0.05 * in_out(seg(t, 28.0, 31.0)), ov_trail
    return map_scene(t, end=True), 180, 360, 1.0, ov_end

def overlay(out, t, fn):
    """간판·칩: 카메라 줌·흔들림과 무관하게 화면에 고정(줌으로 글자가 잘리지 않게)"""
    h = Image.new("RGB", (W, H), (255, 0, 255)); fn(h, t)
    key = (np.asarray(h) == (255, 0, 255)).all(-1); O = np.asarray(out).copy(); U = np.asarray(px.up(h))
    K = np.repeat(np.repeat(~key, S, 0), S, 1); O[K] = U[K]; return Image.fromarray(O)

BOUNDS = [(13.5, 13.8), (19.1, 19.4), (27.7, 28.0), (30.7, 31.0)]
def frame(t):
    im, cx, cy, z, ov = scene_at(t); out = px.cam(px.limit(im, 18), cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: nim, ncx, ncy, nz, _ = scene_at(b + 0.001); out = px.dissolve(out, px.cam(px.limit(nim, 18), ncx, ncy, nz), seg(t, a, b))
    out = px.shake(out, t, SHAKES); out = overlay(out, t, ov); return px.hud(out, t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD126", SFX, SILENT, only=[0.2, 2, 4.0, 5.0, 7.0, 10.0, 13.0, 15.0, 18.0, 21.0, 23.8, 27.0, 29.8, 33.5])
    else: px.render_video(frame, T, OUT, "MD126", SFX, SILENT, bgm="heal2"); print("done")
