"""MD102 1950 장진호 전투 (그날의 기록, 픽셀 v2, 35초) → out/MD102/MD102.mp4 + contact.png
사용: python mil/px_md102.py [--preview]
흐름: 0초부터 눈보라 속 산길 행렬 + 간판(영하 30도 아래) → 지도: 포위, 유담리→하갈우리→고토리, 바다까지 100km 넘는 산길
→ 지도 속 고개로 줌인 → 골짜기 단면: 끊긴 다리, 수송기가 떨어뜨린 조립교, 공병이 잇고 행렬이 건넘 → 지도: 12월 11일 함흥 지역 도착 → 흥남 철수로
→ 새벽 눈길(추모) + 대비 숫자 한 줄. 그날의 기록이라 게임 효과음·점수 연출 없음, 차분한 배경음.
사실은 보훈부 유엔참전용사 아카이브·정책브리핑(국방일보, 군사편찬연구소)·한국민족문화대백과·연합뉴스(뉴데일리 전재)·세계일보·미 공군 박물관 원문 2곳 이상만.
부대 상징·깃발은 그리지 않는다(사람·차량은 실루엣). 카메라·눈 30fps, 행렬·물체 12fps 스텝."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px
from px import (W, H, INK, NIGHT, STEEL, CREAM, GOLD, SEA, HAZE, DECKR, OLIVE, panel, screw, text, big, sign, tag, leader,
                seg, out_back, in_out, out_cubic, in_cubic, step, clamp, chip, dotted, point_on, burst, draw_parts, smoke, oval_shadow)
FPS, T = 30, 35.0
OUT = "out/MD102"
SNOW = ((112, 124, 138), (182, 192, 200), (234, 238, 240))
SKYN = (INK, (18, 22, 34), (34, 42, 60))       # 눈 오는 밤하늘
ROCK = ((26, 28, 34), (52, 56, 64), (86, 92, 100))
MAPG = ((40, 46, 40), (66, 76, 62), (98, 108, 88))   # 지도 산지
_YS, _XS = np.mgrid[0:H, 0:W]

# ---------------- 공통: 눈·능선·실루엣 ----------------
RS = np.random.RandomState(4)
FLAKES = [(RS.uniform(0, W), RS.uniform(0, H), RS.uniform(0.6, 1.4), RS.choice([1, 1, 2])) for _ in range(150)]
def snow(d, t, wind=60, fall=70, k=1.0, near=False):
    for i, (x0, y0, v, sz) in enumerate(FLAKES[:int(len(FLAKES) * k)]):
        s_ = sz + (1 if near and i % 7 == 0 else 0)
        x = (x0 + t * wind * v + 8 * math.sin(t * 2 + i)) % (W + 10) - 5; y = (y0 + t * fall * v) % (H + 10) - 5
        c = SNOW[2] if v > 1.1 else SNOW[1]; d.rectangle([x, y, x + s_ - 1, y + s_ - 1], fill=c)

def ridge(im, base, amp, seed, ramp, cap=True, step_=10):
    """능선: 3단 명암 산(왼쪽 비탈 밝게) + 눈 덮인 꼭대기 디더"""
    r = np.random.RandomState(seed); xs = list(range(-step_, W + step_ * 2, step_)); ys = []; y = base
    for _ in xs: y = clamp(y + r.uniform(-amp, amp), base - amp * 3, base + amp); ys.append(y)
    pts = list(zip(xs, ys)) + [(W + 20, H), (-20, H)]; d = ImageDraw.Draw(im); d.polygon(pts, fill=ramp[1], outline=INK)
    m = Image.new("L", (W, H)); ImageDraw.Draw(m).polygon(pts, fill=255); M = np.asarray(m) > 0
    top = np.array([np.interp(x, xs, ys) for x in range(W)])
    slope = np.gradient(top)
    near = _YS < top[None, :] + 34; far = _YS > top[None, :] + 60
    lit = M & near & (slope[None, :] > 0.3); im = px.dither_mask(im, lit, ramp[2], 0.5)
    dark = M & near & (slope[None, :] < -0.3); im = px.dither_mask(im, dark, ramp[0], 0.6)
    im = px.dither_mask(im, M & far, ramp[0], 0.4)
    if cap:
        capm = M & (_YS < top[None, :] + 10); im = px.dither_mask(im, capm, SNOW[1], 0.8); im = px.dither_mask(im, capm & (_YS < top[None, :] + 4), SNOW[2], 0.7)
    d = ImageDraw.Draw(im); d.line(list(zip(xs, ys)), fill=INK); return im, top

def truck(d, x, y, s=1.0, snow_=True):
    """6·25 때 트럭 실루엣(외형 단순화): 짐칸 덮개 + 운전실 + 바퀴, 3단 명암 + 지붕 눈"""
    S = lambda v: v * s
    panel(d, [x, y - S(30), x + S(46), y - S(8)], OLIVE, bevel=1)
    d.rectangle([x + S(48), y - S(24), x + S(66), y - S(8)], fill=OLIVE[1], outline=INK); d.rectangle([x + S(52), y - S(21), x + S(60), y - S(14)], fill=NIGHT[1])
    d.polygon([(x + S(66), y - S(16)), (x + S(74), y - S(14)), (x + S(74), y - S(8)), (x + S(66), y - S(8))], fill=OLIVE[0], outline=INK)
    d.rectangle([x - 1, y - S(10), x + S(74), y - S(6)], fill=INK)
    for wx in (x + S(12), x + S(30), x + S(60)): d.ellipse([wx - S(6), y - S(10), wx + S(6), y + S(2)], fill=INK); d.point((wx, y - S(4)), fill=STEEL[1])
    if snow_: d.rectangle([x + 1, y - S(31), x + S(45), y - S(29)], fill=SNOW[2]); d.rectangle([x + S(49), y - S(25), x + S(65), y - S(24)], fill=SNOW[2])
    d.point((x + S(73), y - S(12)), fill=GOLD[2])  # 어두운 전조등

def walker(d, x, y, ph, s=1.0, c=NIGHT[1]):
    """걷는 사람 실루엣(12fps 2동작), 짐·철모 둥근 머리"""
    S = lambda v: int(v * s); a = 1 if ph % 2 else -1
    d.ellipse([x - S(3), y - S(26), x + S(3), y - S(20)], fill=c, outline=INK)
    d.polygon([(x - S(4), y - S(20)), (x + S(4), y - S(20)), (x + S(5), y - S(9)), (x - S(5), y - S(9))], fill=c, outline=INK)
    d.rectangle([x - S(8), y - S(19), x - S(3), y - S(11)], fill=OLIVE[0], outline=INK)  # 등짐
    d.line([x - S(2), y - S(9), x - S(2) - a * S(3), y], fill=INK, width=max(1, S(2))); d.line([x + S(2), y - S(9), x + S(2) + a * S(3), y], fill=INK, width=max(1, S(2)))
    d.line([x - S(1), y - S(27), x + S(1), y - S(27)], fill=SNOW[2])

def pine(d, x, y, h, ramp=OLIVE, snowy=True):
    for k in range(4):
        w = h * (0.45 - k * 0.09); yy = y - h * k * 0.22
        d.polygon([(x - w, yy), (x, yy - h * 0.38), (x + w, yy)], fill=ramp[0] if k % 2 else ramp[1], outline=INK)
        if snowy: d.line([(x - w * 0.6, yy - h * 0.12), (x, yy - h * 0.36), (x + w * 0.3, yy - h * 0.22)], fill=SNOW[2], width=2)
    d.rectangle([x - 2, y, x + 2, y + h * 0.12], fill=INK)

def thermo_neg(im, x, y, h, u):
    """온도계 명판(내려가는 수은): 위 0도, 아래 영하. u=0→1이면 수은이 내려감"""
    d = ImageDraw.Draw(im); d.rectangle([x + 3, y + 3, x + 37, y + h + 3], fill=INK); panel(d, [x, y, x + 34, y + h], STEEL, bevel=2)
    screw(d, x + 5, y + 5); screw(d, x + 29, y + 5); d.rectangle([x + 13, y + 14, x + 21, y + h - 20], fill=INK)
    lv = int((h - 40) * (1 - 0.9 * clamp(u))); d.rectangle([x + 14, y + h - 20 - lv, x + 20, y + h - 20], fill=SNOW[1]); d.line([x + 15, y + h - 20 - lv, x + 15, y + h - 20], fill=SNOW[2])
    d.ellipse([x + 9, y + h - 24, x + 25, y + h - 8], fill=SNOW[1], outline=INK)
    for k in range(6): yy = y + 16 + k * (h - 40) // 5; d.line([x + 23, yy, x + 28, yy], fill=INK)
    text(d, (x + 30, y + 10), "0", INK, px.F11, "ra")

# ---------------- 1) 눈보라 산길 행렬 + 간판 ----------------
def night_bg(seed=1):
    im = px.canvas(SKYN[0]); im = px.dither(im, [0, 0, W, 400], SKYN[1], 0.6); im = px.dither(im, [0, 200, W, 400], SKYN[2], 0.3)
    im, _ = ridge(im, 250, 16, seed, ROCK); im, _ = ridge(im, 330, 12, seed + 1, (ROCK[0], ROCK[1], SNOW[0]))
    return im
BG1 = night_bg(1)
def road_scene(im, t, y0=470, ts=None, n=6, go=True, start=-40):
    """비탈길(오른쪽 아래로 살짝) + 눈 덮인 길섶 + 행렬(트럭·걷는 사람)"""
    d = ImageDraw.Draw(im); ts = step(t) if ts is None else ts
    d.polygon([(0, y0 - 18), (W, y0 - 6), (W, y0 + 26), (0, y0 + 14)], fill=SNOW[1], outline=INK)
    im = px.dither(im, [0, y0 + 2, W, y0 + 28], SNOW[0], 0.5); d = ImageDraw.Draw(im)
    for x in range(0, W, 24): d.line([x, y0 + 4 + x * 0.03, x + 10, y0 + 5 + x * 0.03], fill=SNOW[0])  # 바퀴 자국
    d.polygon([(0, y0 + 14), (W, y0 + 26), (W, H), (0, H)], fill=ROCK[1], outline=INK); im = px.dither(im, [0, y0 + 20, W, H], ROCK[0], 0.5); d = ImageDraw.Draw(im)
    for px_, h in ((30, 70), (96, 54), (300, 80)): pine(d, px_, y0 - 20, h)
    off = (ts * 22) % 120 if go else 0
    for k in range(n):
        x = start + k * 120 + off - 120; yy = y0 + 4 + x * 0.034
        im = oval_shadow(im, x + 36, yy + 2, 40, 3, 0.7); d = ImageDraw.Draw(im); truck(d, x, yy)
        for j in range(2): walker(d, x + 88 + j * 14, yy + 2, int(ts * 4) + j + k, 1.0)
    return im

def ep1(t):
    im = BG1.copy(); ts = step(t); im = road_scene(im, t)
    d = ImageDraw.Draw(im); snow(d, t, 90, 80, 1.0)
    d.polygon([(-10, -10), (120, -10), (90, 20), (40, 40), (-10, 70)], fill=OLIVE[0], outline=INK)  # 전경: 크게 잘린 눈 덮인 가지(위 왼쪽)
    d.line([(-10, 60), (40, 34), (88, 16), (118, -8)], fill=SNOW[2], width=3); d.line([(-10, 66), (40, 40)], fill=SNOW[1], width=2)
    d.polygon([(250, H), (300, 560), (360, 548), (360, H)], fill=ROCK[1], outline=INK); d.polygon([(260, 590), (300, 564), (360, 552), (360, 560), (300, 572)], fill=SNOW[2])  # 전경 바위
    u = out_cubic(seg(t, 0.0, 1.8)); thermo_neg(im, 286, 210, 150, 0.4 + 0.6 * u)
    y = int(-18 + 18 * out_back(seg(ts, 0.0, 0.34)))
    s = sign(im, [20, 30 + y, 290, 168 + y], "1950 장진호")
    text(s, (64, 90 + y), "영하", INK, px.FB22, "mm"); n = int(round(12 + 18 * u)); bx = big(im, (166, 100 + y), f"{n}", (150, 170, 190), scale=3)
    text(s, (bx[2] + 6, bx[3] - 16), "도 아래" if t >= 1.8 else "도", INK, px.FB11)
    if t >= 2.6: text(s, (155, 150 + y), "11월 27일, 포위된 산길", INK, px.FB11, "mt")
    return im

# ---------------- 2) 지도: 포위와 철수로 ----------------
P = {"유담리": (92, 236), "하갈우리": (196, 286), "고토리": (196, 364), "황초령": (204, 404), "함흥": (232, 508), "흥남": (270, 538)}
ROUTE = [P["유담리"], (130, 262), (164, 280), P["하갈우리"], (192, 326), P["고토리"], P["황초령"], (214, 448), P["함흥"], (252, 524), P["흥남"]]
def mapboard():
    im = px.canvas(NIGHT[0]); d = ImageDraw.Draw(im)
    for y in range(0, H, 40):  # 뒤 벽: 판자
        panel(d, [0, y, W, y + 39], NIGHT, bevel=1)
    d.rectangle([14, 150, 350, 584], fill=INK); panel(d, [10, 146, 346, 580], STEEL, bevel=2)
    for sx, sy in ((16, 152), (340, 152), (16, 574), (340, 574)): screw(d, sx, sy)
    x0, y0, x1, y1 = 20, 156, 336, 570; d.rectangle([x0, y0, x1, y1], fill=MAPG[1])
    im = px.dither(im, [x0, y0, x1, y1], MAPG[0], 0.3); r = np.random.RandomState(8)
    for k in range(26):  # 등고선 덩어리(산)
        cx, cy, rr = r.randint(x0, x1), r.randint(y0, y1 - 60), r.randint(14, 40)
        for j, c in enumerate((MAPG[0], MAPG[2], SNOW[0])):
            m = ((_XS - cx) ** 2 + ((_YS - cy) * 1.3) ** 2 < (rr * (1 - j * 0.3)) ** 2) & (_XS > x0) & (_XS < x1) & (_YS > y0) & (_YS < y1)
            im = px.dither_mask(im, m, c, 0.45 + j * 0.15)
    d = ImageDraw.Draw(im)
    d.polygon([(x1, 470), (300, 520), (284, y1), (x1, y1)], fill=SEA[1], outline=INK); im = px.dither(im, [284, 500, x1, y1], SEA[2], 0.2); d = ImageDraw.Draw(im)  # 동해
    lake = [(150, 176), (176, 190), (190, 220), (184, 250), (196, 276), (186, 280), (170, 254), (150, 236), (130, 214), (128, 190)]
    d.polygon(lake, fill=SEA[1], outline=INK); d.line(lake[:4], fill=SEA[2], width=2)
    text(d, (160, 214), "장진호", CREAM[2], px.FB11, "mm")
    d.line([(x0, y0), (x1, y0)], fill=STEEL[2])
    return im
BG2 = mapboard()
def arrows_in(im, t, t0):
    """회색 빗금 화살표(포위해 들어오는 방향, 부대 상징 없이)"""
    d = ImageDraw.Draw(im)
    for k, (sx, sy, ex, ey) in enumerate(((30, 190, 76, 222), (40, 310, 84, 256), (320, 230, 214, 272), (316, 330, 214, 300), (120, 420, 180, 372))):
        u = out_cubic(seg(t, t0 + k * 0.12, t0 + 0.8 + k * 0.12))
        if u <= 0: continue
        x, y = sx + (ex - sx) * u, sy + (ey - sy) * u; a = math.atan2(ey - sy, ex - sx)
        d.line([sx, sy, x, y], fill=HAZE[2], width=4); d.line([sx, sy, x, y], fill=HAZE[1], width=2)
        d.polygon([(x + math.cos(a) * 8, y + math.sin(a) * 8), (x + math.cos(a + 2.4) * 8, y + math.sin(a + 2.4) * 8), (x + math.cos(a - 2.4) * 8, y + math.sin(a - 2.4) * 8)], fill=HAZE[2], outline=INK)

def place(im, nm, on=True, side="r"):
    d = ImageDraw.Draw(im); x, y = P[nm]; d.rectangle([x - 3, y - 3, x + 3, y + 3], fill=GOLD[1] if on else CREAM[0], outline=INK)
    tag(im, (x + 8, y - 8) if side == "r" else (x - 8, y - 8), nm, on=on, anchor="l" if side == "r" else "r")

def mapscene(t, u_route, t_arrow, labels, extra=None):
    im = BG2.copy(); d = ImageDraw.Draw(im)
    arrows_in(im, t, t_arrow)
    dotted(d, ROUTE, u_route, GOLD[1], 3, 2, t * 12 if u_route >= 1 else 0)
    if u_route > 0: x, y, _ = point_on(ROUTE, u_route); d.rectangle([x - 4, y - 4, x + 4, y + 4], fill=GOLD[2], outline=INK)
    for nm, on, side in labels: place(im, nm, on, side)
    d = ImageDraw.Draw(im); snow(d, t, 40, 50, 0.35)
    # 전경: 크게 잘린 나침반(아래 왼쪽) + 연필(아래 오른쪽)
    d.ellipse([-50, 560, 70, 680], fill=INK); d.ellipse([-46, 564, 66, 676], fill=STEEL[1]); d.ellipse([-36, 574, 56, 666], fill=CREAM[1], outline=INK)
    d.polygon([(10, 584), (16, 620), (4, 620)], fill=GOLD[1], outline=INK); d.polygon([(10, 656), (16, 620), (4, 620)], fill=STEEL[0], outline=INK)
    d.polygon([(300, H), (370, 588), (380, 600), (318, H)], fill=GOLD[1], outline=INK); d.line([(304, H - 2), (372, 592)], fill=GOLD[2])
    if extra: extra(im, t)
    return im

def ep2(t):
    ts = step(t); ur = out_cubic(seg(t, 8.0, 10.4)) * 0.62
    labs = [("유담리", ts >= 8.0, "l"), ("하갈우리", ts >= 8.8, "r"), ("고토리", ts >= 9.6, "r")] + ([("흥남", ts >= 10.6, "r")] if ts >= 10.6 else [])
    def ex(im, t):
        if ts >= 6.0: d = ImageDraw.Draw(im); leader(d, [300, 240, 300, 196], HAZE[2]); tag(im, (W - 12, 180), "중공군 제9병단", on=False, anchor="r")
        if ts >= 10.6:
            d = ImageDraw.Draw(im); dotted(d, ROUTE, 1.0, CREAM[1], 1, 3); chip(im, (112, 470), "바다까지 100km 넘게", anchor="m")
    im = mapscene(t, ur, 5.6, labs, ex)
    y = int(-160 + 160 * out_back(seg(ts, 5.4, 5.8)))
    s = sign(im, [36, 22 + y, 324, 126 + y], "미 해병 1사단")
    text(s, (180, 60 + y), "포위 속 철수로", INK, px.FB22, "mt")
    return im

# ---------------- 3) 골짜기 단면: 끊긴 다리 → 하늘에서 온 조립교 ----------------
GX0, GX1, GY = 150, 230, 420     # 골짜기 양쪽 끝 x, 길 높이
def gorge_bg():
    im = px.canvas(SKYN[0]); im = px.dither(im, [0, 0, W, 360], SKYN[1], 0.6); im = px.dither(im, [0, 160, W, 360], SKYN[2], 0.25)
    im, _ = ridge(im, 200, 14, 21, ROCK); d = ImageDraw.Draw(im)
    left = [(-20, GY), (GX0, GY), (GX0 + 6, GY + 30), (GX0 - 4, GY + 90), (GX0 + 10, H), (-20, H)]
    right = [(GX1, GY), (W + 20, GY - 4), (W + 20, H), (GX1 - 14, H), (GX1 + 2, GY + 70), (GX1 - 6, GY + 24)]
    for poly in (left, right):
        d.polygon(poly, fill=ROCK[1], outline=INK)
    m = Image.new("L", (W, H)); md = ImageDraw.Draw(m); md.polygon(left, fill=255); md.polygon(right, fill=255); M = np.asarray(m) > 0
    im = px.dither_mask(im, M & (_YS > GY + 40), ROCK[0], 0.6); im = px.dither_mask(im, M & (_YS < GY + 14), SNOW[1], 0.9); d = ImageDraw.Draw(im)
    d.line([(-20, GY), (GX0, GY)], fill=SNOW[2], width=2); d.line([(GX1, GY), (W + 20, GY - 4)], fill=SNOW[2], width=2)
    im = px.dither(im, [GX0 + 10, GY + 40, GX1 - 10, H], INK, 0.6); d = ImageDraw.Draw(im)  # 깊은 골짜기 어둠
    for x in (GX0 - 2, GX1 - 12): d.rectangle([x, GY - 2, x + 14, GY + 22], fill=HAZE[0], outline=INK); d.line([x + 1, GY - 1, x + 13, GY - 1], fill=HAZE[1])  # 끊긴 다리 기둥
    d.polygon([(GX0 + 12, GY), (GX0 + 22, GY + 6), (GX0 + 18, GY + 14), (GX0 + 12, GY + 10)], fill=HAZE[0], outline=INK)  # 부서진 끝
    d.polygon([(GX1 - 12, GY), (GX1 - 22, GY + 8), (GX1 - 14, GY + 16)], fill=HAZE[0], outline=INK)
    for x, h in ((20, 70), (300, 64), (340, 90)): pine(d, x, GY - 2 if x < GX0 else GY - 6, h)
    return im
BG3 = gorge_bg()
DROPS = [(16.0, 100, 0), (16.25, 116, 1), (16.5, 132, 2)]   # (투하 시각, x, 번호)
LAND = 18.0
def section(d, x, y, w=40, ang=0):
    d.rectangle([x - w // 2, y - 4, x + w // 2, y + 4], fill=STEEL[1], outline=INK); d.line([x - w // 2 + 1, y - 3, x + w // 2 - 1, y - 3], fill=STEEL[2])
    for k in range(-w // 2 + 4, w // 2, 8): d.line([x + k, y - 3, x + k, y + 3], fill=STEEL[0])
def chute(d, x, y, sway):
    cx = x + sway; d.chord([cx - 22, y - 50, cx + 22, y - 14], 180, 360, fill=CREAM[1], outline=INK); d.line([cx - 22, y - 32, cx + 22, y - 32], fill=INK)
    d.chord([cx - 22, y - 50, cx - 4, y - 14], 180, 360, fill=CREAM[2]); d.chord([cx + 6, y - 50, cx + 22, y - 14], 180, 360, fill=CREAM[0])
    for ox in (-20, -8, 8, 20): d.line([cx + ox, y - 32, x, y - 4], fill=CREAM[0])
def plane(d, x, y):
    """전경: 쌍동 수송기 실루엣(외형 단순화), 아래에서 올려다봄"""
    d.polygon([(x - 260, y - 4), (x + 260, y - 14), (x + 262, y + 6), (x - 260, y + 16)], fill=HAZE[0], outline=INK); d.line([(x - 258, y - 1), (x + 258, y - 11)], fill=HAZE[1], width=2)
    for bx_ in (x - 70, x + 70):
        d.rounded_rectangle([bx_ - 12, y - 60, bx_ + 12, y + 70], radius=8, fill=HAZE[1], outline=INK); d.line([bx_ - 8, y - 56, bx_ - 8, y + 66], fill=HAZE[2])
        d.ellipse([bx_ - 26, y - 70, bx_ + 26, y - 62], fill=INK)  # 프로펠러 원
    d.rounded_rectangle([x - 44, y - 40, x + 44, y + 40], radius=12, fill=HAZE[1], outline=INK); d.rectangle([x - 40, y + 22, x + 40, y + 36], fill=INK)
    d.rectangle([x - 90, y + 68, x + 90, y + 76], fill=HAZE[0], outline=INK)  # 꼬리 수평판

def ep3(t):
    im = BG3.copy(); d = ImageDraw.Draw(im); ts = step(t)
    # 멈춘 행렬(왼쪽 길 위)
    for k in range(3):
        x = -170 + k * 76; im = oval_shadow(im, x + 36, GY + 2, 36, 3, 0.7); d = ImageDraw.Draw(im); truck(d, x, GY)
    walker(d, 62, GY, int(ts * 4)); walker(d, 76, GY, int(ts * 4) + 1)
    built = [b for b in range(3) if ts >= 19.0 + b * 0.5]
    for t0, x, k in DROPS:
        if t < t0: continue
        if ts < LAND:
            u = seg(ts, t0, LAND); yy = 120 + (GY - 6 - k * 8 - 120) * u; sw = int(6 * math.sin(ts * 3 + k)); section(d, x + sw, int(yy)); chute(d, x + sw, int(yy), 0)
        elif k not in built:
            v = seg(ts, 18.6, 19.0 + k * 0.5); section(d, int(x + (GX0 + 20 + k * 20 - x) * v), int(GY - 6 - k * 8 * (1 - v)), 20)
            if ts < 18.3: d.polygon([(x - 22, GY - 10), (x + 26, GY - 12), (x + 30, GY - 4), (x - 20, GY - 4)], fill=CREAM[0], outline=INK)  # 내려앉은 낙하산
    for b in built:  # 놓인 다리 판(골짜기를 잇는다)
        x = GX0 + 10 + b * 20; d.rectangle([x, GY - 4, x + 20, GY + 4], fill=STEEL[1], outline=INK); d.line([x + 1, GY - 3, x + 19, GY - 3], fill=STEEL[2])
    if len(built) == 3: d.line([GX0 + 10, GY + 5, GX0 + 70, GY + 5], fill=GOLD[1])
    if ts >= LAND:
        draw_parts(d, SNOWB, t, SNOW, streak=False)
    if 15.4 <= t < 17.4:  # 수송기 통과(전경, 위로 크게 잘림)
        u = seg(t, 15.4, 17.4); plane(d, int(-200 + 760 * u), 40)
    snow(d, t, 70, 60, 0.8)
    if 13.6 <= ts < 18.2: leader(d, [GX0 + 20, GY + 8, 110, 520], GOLD[1] if ts < 15.8 else NIGHT[2]); tag(im, (110, 520), "끊긴 다리", on=ts < 15.8, anchor="r")
    if 16.6 <= ts < LAND: leader(d, [130, 200, 230, 180]); tag(im, (230, 172), "조립교 조각")
    if ts >= 19.8: d = ImageDraw.Draw(im); leader(d, [190, GY - 4, 230, 500]); tag(im, (262, 500), "하늘에서 온 다리", anchor="r")
    y = int(-160 + 160 * out_back(seg(ts, 13.2, 13.6)))
    if t < 15.4 or t >= 17.6:
        bx_ = [40, 200 + y, 320, 290 + y] if ts < 18.6 else [84, 240, 296, 310]; cy_ = 236 + y if ts < 18.6 else 274
        s = sign(im, bx_, "고갯길 다리" if ts < 18.6 else "공병이 이어 놓자", chains=False)
        text(s, (190 if ts >= 18.6 else 180, cy_), "끊겼다" if ts < 15.8 else "하늘에서 내려온 다리" if ts < 18.6 else "길이 다시 열렸다", INK, px.FB22 if ts < 15.8 else px.FB11, "mt")
    return im
SNOWB = [b for i, (t0, x, k) in enumerate(DROPS) for b in burst(70 + i, LAND, 10, x, GY - 8, 60, -90, 70, 120, 0.6)]

def ep4(t):  # 행렬이 다리를 건넌다 (골짜기 단면 계속)
    im = BG3.copy(); d = ImageDraw.Draw(im); ts = step(t)
    for b in range(3): x = GX0 + 10 + b * 20; d.rectangle([x, GY - 4, x + 20, GY + 4], fill=STEEL[1], outline=INK); d.line([x + 1, GY - 3, x + 19, GY - 3], fill=STEEL[2])
    off = (ts - 21.4) * 34
    for k in range(4):
        x = int(-160 + k * 90 + off); yy = GY - (4 if x > GX0 else 0)
        im = oval_shadow(im, x + 36, yy + 2, 36, 3, 0.7); d = ImageDraw.Draw(im); truck(d, x, yy)
        walker(d, x - 14, yy, int(ts * 4) + k)
    snow(d, t, 70, 60, 0.8)
    y = int(-160 + 160 * out_back(seg(ts, 21.4, 21.8)))
    s = sign(im, [76, 226 + y, 304, 300 + y], "고갯길을 지나", chains=False); text(s, (190, 262 + y), "차량과 장비가 건넜다", INK, px.FB11, "mt")
    return im

def ep5(t):  # 지도: 12월 11일 함흥 지역 → 흥남 철수로
    ts = step(t); ur = 0.62 + 0.38 * out_cubic(seg(t, 24.0, 26.0))
    labs = [("유담리", False, "l"), ("하갈우리", False, "r"), ("고토리", False, "r"), ("함흥", ts >= 25.6, "l"), ("흥남", ts >= 26.8, "l")]
    def ex(im, t):
        if ts >= 26.8:  # 흥남 항구 쪽 고리(철수로 이어짐) — 배는 그리지 않음(MD30과 장면 겹침 금지)
            d = ImageDraw.Draw(im); x, y = P["흥남"]; r = int(10 + 8 * ((t * 1.2) % 1)); d.ellipse([x - r, y - r, x + r, y + r], outline=GOLD[2], width=2)
    im = mapscene(t, ur, -10, labs, ex)
    y = int(-160 + 160 * out_back(seg(ts, 24.0, 24.4)))
    s = sign(im, [36, 22 + y, 324, 132 + y], "함흥 지역 도착")
    n = int(round(1 + 10 * out_cubic(seg(t, 24.2, 25.4)))); bx = big(im, (136, 84 + y), f"12.{n}", GOLD[1], scale=2); text(s, (bx[2] + 4, bx[3] - 14), "1950", INK, px.FB11)
    if ts >= 26.8: text(s, (180, 114 + y), "→ 흥남 철수로 이어졌다", INK, px.FB11, "mt")
    return im

# ---------------- 5) 새벽 눈길 (추모) ----------------
def dawn_bg():
    im = px.canvas(SKYN[1]); im = px.dither(im, [0, 120, W, 360], SKYN[2], 0.5); im = px.dither(im, [0, 250, W, 360], GOLD[0], 0.18)
    im, _ = ridge(im, 270, 14, 31, ROCK); im, _ = ridge(im, 350, 10, 33, (ROCK[0], ROCK[1], SNOW[0]))
    d = ImageDraw.Draw(im); d.polygon([(0, 440), (W, 420), (W, H), (0, H)], fill=SNOW[1], outline=INK); im = px.dither(im, [0, 470, W, H], SNOW[0], 0.35); d = ImageDraw.Draw(im)
    d.polygon([(170, 430), (200, 428), (300, H), (90, H)], fill=SNOW[0]); im = px.dither(im, [100, 440, 290, H], SNOW[2], 0.15); d = ImageDraw.Draw(im)  # 눈길
    for k in range(14): y = 440 + k * 14; x = 186 + (k % 2) * 8 + k * 2; d.ellipse([x - 2, y, x + 2, y + 3], fill=ROCK[2])  # 발자국
    for x, h in ((26, 90), (64, 60), (320, 100), (288, 64)): pine(d, x, 440 if x < 180 else 424, h)
    d.rectangle([236, 400, 242, 452], fill=DECKR[1], outline=INK); panel(d, [220, 392, 266, 412], DECKR, bevel=1)  # 나무 길표지(글 없음)
    d.line([221, 393, 265, 393], fill=SNOW[2]); im = oval_shadow(im, 240, 454, 16, 3, 0.6)
    return im
BG6 = dawn_bg()
def ep6(t):
    im = BG6.copy(); d = ImageDraw.Draw(im); ts = step(t); snow(d, t, 30, 40, 0.6, near=True)
    d.polygon([(W + 10, -10), (230, -10), (270, 30), (320, 46), (W + 10, 70)], fill=OLIVE[0], outline=INK); d.line([(240, -4), (276, 26), (322, 40), (W + 10, 60)], fill=SNOW[2], width=3)  # 전경 가지(오른쪽 위)
    y = int(-160 + 160 * out_back(seg(ts, 29.6, 30.0)))
    s = sign(im, [30, 70 + y, 330, 190 + y], "1950.11.27 ~ 12.11")
    n = int(round(2 * out_cubic(seg(t, 29.8, 30.6)))); bx = big(im, (150, 128 + y), f"{n}", GOLD[1], scale=3); text(s, (bx[2] + 6, bx[3] - 16), "주", INK, px.FB11)
    text(s, (244, 120 + y), "얼어붙은 산길", INK, px.FB11, "mt")
    if ts >= 31.4:  # 대비 숫자 한 줄
        u = out_back(seg(ts, 31.4, 31.9)); yy = int(536 + 60 * (1 - u))
        s2 = sign(im, [10, yy, 350, yy + 40], None, chains=False); text(s2, (180, yy + 13), "영하 30도 아래 · 100km 넘는 산길 · 2주", INK, px.FB11, "mt")
    return im

# ---------------- 타임라인 ----------------
CAPS = [(0, 2.6, "영하 30도 아래, 포위된 산길", "영하 30도"), (2.6, 5.4, "1950년 11월 27일, 장진호", "11월 27일"),
        (5.4, 8.0, "미 해병 1사단이 중공군에 포위됐다", "포위"), (8.0, 10.6, "유담리→하갈우리→고토리", "하갈우리"),
        (10.6, 13.2, "바다까지 100km 넘는 산길", "100km"), (13.2, 15.8, "그런데 고갯길 다리가 끊겼다", "끊겼다"),
        (15.8, 18.6, "수송기가 하늘에서 다리를 떨어뜨렸다", "하늘에서"), (18.6, 21.4, "공병이 이어 놓자 길이 열렸다", "길이 열렸다"),
        (21.4, 24.0, "차량과 장비가 건너 내려왔다", "건너"), (24.0, 26.8, "12월 11일, 함흥 지역에 도착", "12월 11일"),
        (26.8, 29.6, "이 시간이 흥남 철수로 이어졌다", "흥남 철수"), (29.6, 32.4, "얼어붙은 2주가 지켜낸 길", "2주"),
        (32.4, T, "장진호, 들어본 적 있나요?", "장진호")]
SHAKES = [(LAND, 2)]
SFX = [(0.0, "whoosh_soft")] + [(0.1 + i * 0.055, "tick") for i in range(30)] + [(1.8, "clank"), (2.6, "blip_soft"),
       (5.4, "pop_low"), (5.6, "whoosh_soft"), (8.0, "blip_soft"), (8.8, "blip_soft"), (9.6, "blip_soft"), (10.6, "blip_soft"), (11.4, "whoosh_soft"),
       (13.2, "pop_low"), (13.6, "blip_soft"), (15.4, "whoosh_rise"), (16.0, "pop_low"), (16.25, "pop_low"), (16.5, "pop_low"), (LAND, "boom"),
       (19.0, "clank"), (19.5, "clank"), (20.0, "clank"), (21.4, "pop_low"), (24.0, "pop_low")] + [(24.2 + i * 0.1, "tick") for i in range(11)] + \
      [(25.6, "blip_soft"), (26.8, "blip_soft"), (29.6, "pop_low"), (31.4, "whoosh_soft")]
SILENT = [(LAND - 0.2, LAND)]

def scene_at(t):
    if t < 5.4:
        z = 1.12 - 0.12 * out_cubic(seg(t, 0, 1.8)) + 0.04 * in_out(seg(t, 2.6, 5.4)); return ep1(t), 150 + 40 * seg(t, 0, 5.4), 300 + 20 * out_cubic(seg(t, 0, 1.8)), z
    if t < 13.2:  # 끝에서 지도 속 황초령으로 파고듦(연속 줌)
        x, y = P["황초령"]; u = in_out(seg(t, 11.6, 13.2)); z = 1.06 - 0.06 * out_cubic(seg(t, 5.4, 6.4)) + 4.0 * in_cubic(seg(t, 11.6, 13.2))
        return ep2(t), 180 + (x - 180) * u, 320 + (y - 320) * u, z
    if t < 21.4:
        a = 1 - out_cubic(seg(t, 13.2, 14.0)); b = in_out(seg(t, 18.2, 19.2))
        z = 1.0 + 1.6 * a + 0.8 * b; return ep3(t), 180 + (GX0 + 40 - 180) * a + 10 * b, 320 + (GY - 60 - 320) * a + 80 * b, z
    if t < 24.0:
        z = 1.6 - 0.2 * in_out(seg(t, 21.4, 24.0)); return ep4(t), 190 + 20 * seg(t, 21.4, 24.0), 400, z
    if t < 29.6:
        z = 1.1 - 0.1 * out_cubic(seg(t, 24.0, 25.0)) + 0.05 * seg(t, 26.8, 29.6); return ep5(t), 180, 340, z
    z = 1.08 - 0.08 * out_cubic(seg(t, 29.6, 31.0)); return ep6(t), 180, 320 - 10 * seg(t, 29.6, T), z

BOUNDS = [(5.1, 5.4), (21.1, 21.4), (23.7, 24.0), (29.3, 29.6)]
def frame(t):
    im, cx, cy, z = scene_at(t); out = px.cam(im, cx, cy, z)
    for a, b in BOUNDS + [(13.05, 13.2)]:
        if a <= t < b: nim, ncx, ncy, nz = scene_at(b + 0.001); out = px.dissolve(out, px.cam(nim, ncx, ncy, nz), seg(t, a, b))
    return px.hud(px.shake(out, t, SHAKES), t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD102", SFX, SILENT, only=[0, 2, 5, 7, 10, 12.5, 14, 16.8, 18.2, 20.5, 22.5, 25, 27.5, 31, 34.9])
    else: px.render_video(frame, T, OUT, "MD102", SFX, SILENT, bgm="requiem"); print("done")
