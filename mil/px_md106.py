"""MD106 방공식별구역(KADIZ) (픽셀 v2, 34초, 방어망 시뮬레이션) → out/MD106/MD106.mp4 + contact.png
사용: python mil/px_md106.py [--preview]
흐름: 0초 밤바다 하늘에 그어진 빛의 선 + 간판(약 6만6천㎢) → 선으로 줌인해 옆 단면(영공 / 더 바깥의 방공식별구역, 다가오는 비행기 식별)
→ 상황판 지도: 1951년 3월 미 태평양공군이 처음 그은 선, 이어도 하늘은 선 밖 → 2013년 12월 8일 발표·15일 적용,
이어도·마라도·홍도 남쪽까지, 남쪽 끝을 인천 비행정보구역에 맞춤(약 6만6천㎢) → 처음 하늘로 돌아와 '62년 만' + 질문.
사실은 정책브리핑(2013-12-09)·이투데이·경향신문 영문판·YTN·AFP·알자지라 원문 중 2곳 이상 확인된 것만. 지도와 선 위치는 개략.
장비가 없는 편이라 3D 대신 px.sprite(도형 → 3단 명암·디더·외곽선). 카메라·입자 30fps, 오브젝트 12fps 스텝. 편 전용 부품은 이 파일 안에."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px
from px import (W, H, INK, NIGHT, STEEL, CREAM, GOLD, SEA, HAZE, DECKR, OLIVE, panel, screw, text, big, sign, tag, leader,
                seg, out_back, in_out, out_cubic, in_cubic, step, clamp, chip, dotted, burst, draw_parts, smoke, star, oval_shadow, sprite)
FPS, T = 30, 34.0
OUT = "out/MD106"
SKY = (INK, (14, 20, 34), (28, 38, 60))                    # 밤하늘
LAND = ((26, 34, 24), (50, 62, 40), (86, 100, 62))         # 육지
PAPER = ((150, 140, 110), (196, 188, 156), (226, 220, 192))  # 지도 종이(바다)
RED = ((110, 26, 22), (190, 44, 34), (236, 96, 72))
_YS, _XS = np.mgrid[0:H, 0:W]

def paste(im, spr, x, y): im.paste(spr, (int(x), int(y)), spr); return im
def big_top(im, cx, ytop, s, c, scale=2):
    l, t, r, b = px.FB22.getbbox(s); h = (b - t + 2) * scale
    return big(im, (cx, ytop + h // 2), s, c, scale=scale)

# ---------------- 소품 스프라이트 ----------------
def airliner(w=300):
    """민항기 옆모습(왼쪽을 봄, 표식 없음) w x w*0.3"""
    k = w / 300; h = int(90 * k); P = lambda pts: [(x * k, y * k) for x, y in pts]
    parts = [(P([(236, 40), (292, 4), (300, 4), (290, 44)]), HAZE),                    # 꼬리날개
             (P([(20, 36), (40, 30), (270, 30), (300, 40), (270, 56), (40, 58), (14, 50), (10, 44)]), CREAM),  # 동체
             (P([(110, 52), (190, 52), (232, 86), (214, 86)]), HAZE),                  # 날개
             (("r", tuple(int(v * k) for v in (130, 62, 172, 76))), STEEL)]            # 엔진
    spr = sprite(w, h, parts); d = ImageDraw.Draw(spr)
    for x in range(56, 250, 14): d.rectangle([int(x * k), int(38 * k), int(x * k) + max(1, int(3 * k)), int(42 * k)], fill=INK + (255,))  # 창
    d.polygon(P([(14, 42), (26, 36), (30, 42)]), fill=INK + (255,))                    # 조종석 창
    return spr
JET, JETS = airliner(300), airliner(110)

def radar_dome(d, x, y, r):
    """해안 레이더 돔(3단 명암) + 받침"""
    d.rectangle([x - r * 0.7, y, x + r * 0.7, y + r * 0.9], fill=HAZE[0], outline=INK); d.line([x - r * 0.7 + 2, y + 2, x - r * 0.7 + 2, y + r * 0.9 - 2], fill=HAZE[1])
    d.pieslice([x - r, y - r, x + r, y + r], 180, 360, fill=INK); d.pieslice([x - r + 2, y - r + 2, x + r - 2, y + r - 2], 180, 360, fill=CREAM[0])
    d.pieslice([x - r + 2, y - r + 2, x + r - 6, y + r - 6], 180, 360, fill=CREAM[1]); d.pieslice([x - r * 0.7, y - r * 0.8, x, y], 200, 260, fill=CREAM[2])
    for g in (-0.5, 0, 0.5): d.line([x + g * r, y - r * math.sqrt(1 - g * g) + 2, x + g * r, y], fill=CREAM[0])

# ---------------- 1) 0초: 밤하늘에 그어진 빛의 선 + 간판 ----------------
def night_bg(hy=470, seed=5):
    im = px.canvas(SKY[0]); im = px.dither(im, [0, 0, W, hy], SKY[1], 0.6); im = px.dither(im, [0, hy - 140, W, hy], SKY[1], 1.0)
    im = px.dither(im, [0, hy - 50, W, hy], SKY[2], 0.4); d = ImageDraw.Draw(im); r = np.random.RandomState(seed)
    for _ in range(80):
        x, y = r.randint(0, W), r.randint(0, hy - 60); d.point((x, y), fill=CREAM[2] if r.rand() < 0.2 else CREAM[0])
    d.ellipse([46, 70, 70, 94], fill=CREAM[1], outline=INK); d.chord([46, 70, 70, 94], 300, 120, fill=CREAM[2])
    for x0, w, hh in ((-30, 140, 16), (200, 190, 22)):   # 먼 섬
        d.polygon([(x0, hy), (x0 + w * 0.3, hy - hh), (x0 + w * 0.7, hy - hh * 0.7), (x0 + w, hy)], fill=SEA[0], outline=INK)
    d.rectangle([0, hy, W, H], fill=SEA[1]); d.line([0, hy, W, hy], fill=SEA[2]); im = px.dither(im, [0, hy + 1, W, hy + 40], SEA[0], 0.35)
    return im
BG1 = night_bg()
LX = 250                                             # 빛의 선이 서 있는 x
def curtain(im, t, x=LX, y0=150, y1=470, k=1.0):
    """하늘에 세운 점선 장막: 세로 점선 기둥 + 바다에 비친 줄"""
    d = ImageDraw.Draw(im)
    for dx in (0, 6, 12):
        pts = [(x + dx, y1), (x + dx - 30, y0)]; dotted(d, pts, k, GOLD[1] if dx == 0 else GOLD[0], 4, 4, t * 30 + dx)
    im = px.dither(im, [x - 24, y0, x + 14, y1], GOLD[0], 0.12 * k); d = ImageDraw.Draw(im)
    for yy in range(y1 + 4, y1 + 60, 6): d.line([x - 6 + (yy % 12) - 3, yy, x + 10 + (yy % 12) - 3, yy], fill=GOLD[0])
    return im

def coast_fg(d, t):
    """전경: 왼쪽 아래 크게 잘린 해안 절벽 + 레이더 돔"""
    d.polygon([(-10, H), (-10, 500), (40, 486), (110, 500), (150, 540), (170, H)], fill=LAND[0], outline=INK)
    d.line([(-10, 501), (40, 487), (110, 501)], fill=LAND[2], width=2); d.polygon([(40, 490), (110, 502), (140, 536), (60, 520)], fill=LAND[1])
    radar_dome(d, 70, 486, 34)
    if int(t * 2) % 2: d.rectangle([68, 448, 72, 452], fill=RED[2], outline=INK)

def hook(t, closing=False):
    im = BG1.copy(); d = ImageDraw.Draw(im); px.waves(d, 470, t); ts = step(t)
    im = curtain(im, t, k=out_cubic(seg(t, 0.0, 1.2)) if not closing else 1.0); d = ImageDraw.Draw(im)
    jx = int(W + 20 - 300 * out_cubic(seg(ts, 0.0, 4.8))) if not closing else int(W - 40 - 280 * seg(ts, 29.0, 34.0))
    jy = 300 + int(2 * math.sin(ts * 3))
    im = oval_shadow(im, jx + 150, 520, 110, 5, 0.5)
    for k in range(3): d.line([jx + 300 + k * 10, jy + 40 + k * 4, jx + 340 + k * 30, jy + 40 + k * 4], fill=SKY[2])  # 지나간 공기 줄
    im = paste(im, JET, jx, jy); d = ImageDraw.Draw(im)
    if int(t * 3) % 2: d.rectangle([jx + 230, jy + 8, jx + 234, jy + 12], fill=RED[2])   # 꼬리 불빛
    coast_fg(d, t)
    if not closing:
        if ts >= 2.6: leader(d, [LX - 14, 260, 310, 214]); tag(im, (W - 10, 198), "방공식별구역 선", anchor="r")
        y = (int(-180 + 180 * out_back(seg(ts, 0.0, 0.3))) if t > 0 else 0) - int(240 * in_cubic(seg(t, 3.7, 4.0)))  # 줌 들어가기 전에 위로 빠짐
        x0, y0, x1, y1 = 20, 40 + y, 340, 196 + y
        s = sign(im, [x0, y0, x1, y1], "62년 만에 넓힌 하늘의 선")
        v = 66480 * out_cubic(seg(t, 0.1, 1.6)); lab = "6만6천" if t >= 1.6 else f"{int(v):,}"
        text(s, (x0 + 18, y0 + 60), "약", INK, px.FB22)
        bx = big_top(im, 186, y0 + 38, lab, GOLD[1], scale=2); text(s, (bx[2] + 4, bx[3] - 16), "㎢", INK, px.FB11)
        if ts >= 1.6: text(s, (180, y1 - 28), "2013년에 늘어난 넓이", INK, px.FB11, "mt")
    return im

# ---------------- 2) 옆 단면: 영공과 그보다 바깥의 방공식별구역 ----------------
BG2 = night_bg(500, 9)
EDGE_T, EDGE_K = 170, 336            # 영공 오른쪽 끝, 식별구역 오른쪽 끝(x)
SCAN, OK_ = 8.0, 9.4
def side(t):
    im = BG2.copy(); d = ImageDraw.Draw(im); px.waves(d, 500, t); ts = step(t)
    # 영공(올리브 디더) · 식별구역(금색 점선 테두리)
    im = px.dither(im, [0, 130, EDGE_T, 500], OLIVE[0], 0.35); d = ImageDraw.Draw(im)
    d.line([EDGE_T, 130, EDGE_T, 500], fill=OLIVE[2], width=2); d.line([0, 130, EDGE_T, 130], fill=OLIVE[2], width=2)
    k = 0.35 + 0.65 * out_cubic(seg(t, 5.0, 6.0))
    dotted(d, [(0, 100), (EDGE_K, 100), (EDGE_K, 500)], k, GOLD[1], 4, 3, t * 20)
    if k > 0.99: im = px.dither(im, [EDGE_T + 2, 102, EDGE_K, 500], GOLD[0], 0.1); d = ImageDraw.Draw(im)
    # 육지(왼쪽) + 레이더 돔 + 마을 불빛
    d.polygon([(0, 500), (0, 430), (60, 420), (120, 440), (150, 500)], fill=LAND[1], outline=INK); d.line([(0, 431), (60, 421), (120, 441)], fill=LAND[2], width=2)
    for x in (14, 30, 92, 104): d.rectangle([x, 450, x + 8, 468], fill=NIGHT[1], outline=INK); d.point((x + 3, 456), fill=GOLD[2])
    radar_dome(d, 60, 420, 20)
    # 다가오는 비행기(오른쪽 → 왼쪽)
    jx = int(W - 60 - 110 * out_cubic(seg(ts, 5.0, 9.0))); jy = 240 + int(2 * math.sin(ts * 3))
    im = oval_shadow(im, jx + 55, 530, 40, 3, 0.5); im = paste(im, JETS, jx, jy); d = ImageDraw.Draw(im)
    if SCAN <= t < SCAN + 1.6:  # 레이더 빔이 비행기를 쓸고 지나감
        u = (t - SCAN) / 1.6; ex, ey = jx + 50, jy + 16
        m = Image.new("L", (W, H)); ImageDraw.Draw(m).polygon([(60, 404), (ex - 20 + 40 * u, ey - 30), (ex + 20 + 40 * u, ey + 30)], fill=255)
        im = px.dither_mask(im, np.asarray(m) > 0, GOLD[2], 0.25); d = ImageDraw.Draw(im)
    if ts >= SCAN:
        b = (jx + 8, jy - 30); ok = ts >= OK_
        leader(d, [jx + 50, jy + 4, b[0] + 20, b[1] + 16]); tag(im, b, "식별 완료" if ok else "누구지?", ramp=GOLD if ok else CREAM)
    # 라벨
    leader(d, [EDGE_T - 30, 300, 40, 300 + 0], OLIVE[2]); tag(im, (14, 292), "영공", ramp=CREAM)
    if k > 0.99: leader(d, [EDGE_K - 10, 140, 300, 160]); tag(im, (W - 8, 152), "방공식별구역", anchor="r")
    if ts >= 10.0:  # 두 끝 사이 화살표 + 칩
        u = out_back(seg(ts, 10.0, 10.4)); y = 520 - int(14 * (1 - u)); d.line([EDGE_T, y, EDGE_K, y], fill=GOLD[2], width=2)
        for x, s_ in ((EDGE_T, 1), (EDGE_K, -1)): d.polygon([(x, y), (x + 8 * s_, y - 5), (x + 8 * s_, y + 5)], fill=GOLD[2])
        chip(im, ((EDGE_T + EDGE_K) // 2, 530), "영공 바깥까지", anchor="m")
    d = ImageDraw.Draw(im)
    for xx, w in ((180, 120), (300, 140)):                                          # 전경: 크게 잘린 파도 마루
        yy = 572 + int(4 * math.sin(t * 3 + xx)); d.polygon([(xx, H), (xx + w // 2, yy), (xx + w, H)], fill=SEA[1], outline=INK); d.line([xx + w // 2 - 18, yy + 10, xx + w // 2, yy + 1], fill=SEA[2], width=2)
    yy = int(-170 + 170 * out_back(seg(ts, 5.6, 5.95)))
    s = sign(im, [24, 24 + yy, 336, 100 + yy], "옆에서 잘라 보면", chains=False)
    text(s, (180, 58 + yy), "식별하려고 넓게 그은 구역", INK, px.FB11, "mt")
    return im

# ---------------- 3·4) 상황판 지도: 1951년의 선 → 2013년의 선 ----------------
MX0, MY0, MX1, MY1 = 34, 150, 326, 520                 # 지도 칸(화면)
LON0, LON1, LAT0, LAT1 = 123.5, 130.5, 29.8, 38.3
def g(lon, lat): return (MX0 + (lon - LON0) / (LON1 - LON0) * (MX1 - MX0), MY0 + (LAT1 - lat) / (LAT1 - LAT0) * (MY1 - MY0))
COAST = [(124.9, 38.3), (125.1, 38.0), (125.6, 37.8), (126.5, 37.6), (126.6, 37.0), (126.2, 36.8), (126.5, 36.4), (126.5, 35.9),
         (126.4, 35.4), (126.3, 34.9), (126.4, 34.4), (126.9, 34.3), (127.4, 34.5), (127.8, 34.7), (128.4, 34.8), (128.7, 35.0),
         (129.1, 35.1), (129.4, 35.5), (129.5, 36.0), (129.4, 36.5), (129.4, 37.0), (129.1, 37.6), (128.6, 38.3)]
OLD = [(123.5, 32.5), (125.5, 32.5), (126.0, 33.0), (127.3, 33.0), (128.6, 33.8), (130.5, 34.9)]    # 개략: 1951년 남쪽 선
NEW = [(123.5, 30.2), (125.3, 30.2), (127.5, 31.8), (129.2, 33.0), (130.5, 33.6)]                    # 개략: 2013년 남쪽 선
IEODO, MARADO, JEJU = (125.18, 32.12), (126.27, 33.12), (126.55, 33.38)
def board_bg():
    """어두운 상황실 벽(디더 판넬) + 상황판(금속 틀·나사) + 지도(종이 바다·올리브 땅·위경선)"""
    im = px.canvas(NIGHT[0]); d = ImageDraw.Draw(im)
    for x in range(0, W, 60): d.line([x, 0, x, H], fill=NIGHT[1])
    im = px.dither(im, [0, 0, W, 120], NIGHT[1], 0.4); d = ImageDraw.Draw(im)
    d.rectangle([MX0 - 14 + 4, MY0 - 14 + 4, MX1 + 14 + 4, MY1 + 14 + 4], fill=INK); panel(d, [MX0 - 14, MY0 - 14, MX1 + 14, MY1 + 14], STEEL, bevel=2)
    for sx, sy in ((MX0 - 8, MY0 - 8), (MX1 + 8, MY0 - 8), (MX0 - 8, MY1 + 8), (MX1 + 8, MY1 + 8)): screw(d, sx, sy)
    d.rectangle([MX0, MY0, MX1, MY1], fill=PAPER[1]); im = px.dither(im, [MX0, MY0, MX1, MY1], PAPER[0], 0.12); d = ImageDraw.Draw(im)
    for lon in range(124, 131): x = g(lon, 0)[0]; d.line([x, MY0, x, MY1], fill=PAPER[0])
    for lat in range(30, 39): y = g(0, lat)[1]; d.line([MX0, y, MX1, y], fill=PAPER[0])
    pts = [g(*p) for p in COAST] + [g(128.6, 38.3)]
    d.polygon(pts, fill=OLIVE[1], outline=INK); d.line(pts[:12], fill=OLIVE[2])
    im = px.dither_mask(im, np.zeros((H, W), bool), OLIVE[0], 0); d = ImageDraw.Draw(im)
    jx, jy = g(*JEJU); d.ellipse([jx - 17, jy - 7, jx + 17, jy + 7], fill=OLIVE[1], outline=INK); d.line([jx - 12, jy - 5, jx + 6, jy - 6], fill=OLIVE[2])
    mx, my = g(*MARADO); d.rectangle([mx - 1, my - 1, mx + 1, my + 1], fill=OLIVE[0], outline=INK)
    d.rectangle([MX0, MY0, MX0 + 2, MY1], fill=INK)
    text(d, (MX1 - 4, MY1 - 16), "선 위치는 개략", PAPER[0], px.F11, "ra")
    return im
BG3 = board_bg()

def desk_fg(d, t):
    """전경: 화면 아래 크게 잘린 책상 + 자·컴퍼스·스탠드 불빛"""
    d.polygon([(-10, H), (-10, 556), (W + 10, 548), (W + 10, H)], fill=DECKR[0], outline=INK); d.line([-10, 557, W + 10, 549], fill=DECKR[2], width=2)
    d.polygon([(30, 572), (190, 560), (192, 568), (32, 580)], fill=CREAM[1], outline=INK)            # 자
    for k in range(0, 160, 10): d.line([32 + k, 572 - k * 0.075, 32 + k, 576 - k * 0.075], fill=INK)
    d.line([250, 548, 232, 590], fill=STEEL[2], width=3); d.line([250, 548, 272, 590], fill=STEEL[1], width=3); d.ellipse([245, 542, 255, 552], fill=STEEL[2], outline=INK)  # 컴퍼스
    d.polygon([(318, 470), (346, 470), (360, 500), (304, 500)], fill=STEEL[1], outline=INK); d.line([332, 500, 332, 556], fill=STEEL[0], width=3)  # 스탠드
    im_glow = int(t * 6) % 2
    d.rectangle([314, 500, 350, 503], fill=GOLD[2] if im_glow else GOLD[1])

def calendar(im, x, y, top, num, stamp=0.0, label=""):
    """탁상 달력 명판: 위 띠(연·월) + 큰 날짜 + 붉은 도장(stamp 0~1)"""
    d = ImageDraw.Draw(im); d.rectangle([x + 3, y + 3, x + 83, y + 83], fill=INK); panel(d, [x, y, x + 80, y + 80], CREAM, bevel=1)
    d.rectangle([x, y, x + 80, y + 18], fill=RED[1], outline=INK); text(d, (x + 40, y + 3), top, CREAM[2], px.FB11, "mt")
    for k in (14, 66): d.rectangle([x + k - 2, y - 6, x + k + 2, y + 4], fill=STEEL[1], outline=INK)
    big(im, (x + 40, y + 50), num, INK, scale=2, shadow=CREAM[0])
    if stamp > 0:
        s = 1 + 0.6 * (1 - stamp); r = int(22 * s); cx, cy = x + 58, y + 62; d = ImageDraw.Draw(im)
        d.ellipse([cx - r, cy - r * 0.6, cx + r, cy + r * 0.6], outline=RED[2], width=2); text(d, (cx, cy - 6), label, RED[2], px.FB11, "mt")

def polyline_u(pts, u):
    """점 목록을 앞에서 u만큼만"""
    seglen = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]; tot = sum(seglen) * clamp(u); out = [pts[0]]; acc = 0
    for i, L in enumerate(seglen):
        if acc + L <= tot: out.append(pts[i + 1]); acc += L
        else:
            k = (tot - acc) / L if L else 0; out.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k)); break
    return out

def ieodo_mark(d, t, inside):
    x, y = g(*IEODO); c = GOLD[2] if inside else RED[2]
    d.rectangle([x - 2, y - 6, x + 2, y + 2], fill=STEEL[1], outline=INK); d.rectangle([x - 5, y - 9, x + 5, y - 6], fill=STEEL[2], outline=INK)  # 해양과학기지(작게)
    if int(t * 4) % 2: d.ellipse([x - 9, y - 12, x + 9, y + 6], outline=c)

OLDP, NEWP = [g(*p) for p in OLD], [g(*p) for p in NEW]
D1951, DANN, DEFF = 12.0, 19.4, 26.6
def mapscene(t):
    im = BG3.copy(); d = ImageDraw.Draw(im); ts = step(t)
    u_old = out_cubic(seg(t, 12.4, 14.4))
    if t >= 21.4:  # 넓어진 부분(옛 선과 새 선 사이) 금색 디더로 채워짐 — 서쪽부터 쓸어 감
        sw = MX0 + (MX1 - MX0) * in_out(seg(t, 21.4, 24.0)); m = Image.new("L", (W, H))
        ImageDraw.Draw(m).polygon(OLDP + NEWP[::-1], fill=255); mk = (np.asarray(m) > 0) & (_XS < sw)
        im = px.dither_mask(im, mk, GOLD[1], 0.35); d = ImageDraw.Draw(im)
    dotted(d, OLDP, u_old, RED[1] if t < 21.4 else NIGHT[2], 5, 3, 0)
    if t >= 21.4: d.line(polyline_u(NEWP, in_out(seg(t, 21.4, 24.0))), fill=GOLD[1], width=3); d.line(polyline_u(NEWP, in_out(seg(t, 21.4, 24.0))), fill=GOLD[2], width=1)
    ieodo_mark(d, t, t >= 23.0)
    d = ImageDraw.Draw(im)
    if ts >= 17.0:
        x, y = g(*IEODO); leader(d, [x, y + 4, 92, 470]); tag(im, (50, 470), "이어도", ramp=GOLD if ts >= 23.0 else CREAM)
    if ts >= 21.8:
        x, y = g(*MARADO); leader(d, [x + 2, y + 2, 250, 300]); tag(im, (250, 290), "마라도")
    if ts >= 24.0:
        x, y = NEWP[2]; leader(d, [int(x), int(y), 300, 430]); tag(im, (W - 12, 430), "비행정보구역 남쪽 끝", anchor="r")
    desk_fg(d, t)
    # 달력·간판
    if t < DANN:
        calendar(im, 260, 66, "1951", "3월", seg(ts, 13.0, 13.2), "첫 선")
        yy = int(-170 + 170 * out_back(seg(ts, D1951, D1951 + 0.35))) - int(200 * in_cubic(seg(t, 16.7, 17.0)))  # 줌 전에 위로 빠짐
        s = sign(im, [16, 30 + yy, 236, 120 + yy], "처음 그은 사람", chains=False)
        text(s, (126, 62 + yy), "미 태평양공군" if ts >= 14.6 else "1951년 3월", INK, px.FB22, "mt")
    else:
        top = "2013.12"; num = "8일" if t < DEFF else "15일"; st = seg(ts, 19.8, 20.0) if t < DEFF else seg(ts, DEFF, DEFF + 0.2)
        calendar(im, 260, 66, top, num, st, "발표" if t < DEFF else "적용")
        yy = int(-170 + 170 * out_back(seg(ts, DANN, DANN + 0.35)))
        x0, y0, x1, y1 = 12, 30 + yy, 246, 132 + yy
        s = sign(im, [x0, y0, x1, y1], "늘어난 넓이(약)", chains=False)
        v = 66480 * out_cubic(seg(t, 21.4, 24.0)); lab = f"{int(v):,}"
        bx = big_top(im, 120, y0 + 34, lab, GOLD[1], scale=2); text(s, (bx[2] + 2, bx[3] - 14), "㎢", INK, px.FB11)
    return im

# ---------------- 5) 처음 하늘로: 62년 만 ----------------
def closing(t):
    im = hook(t, closing=True); ts = step(t)
    yy = int(-200 + 200 * out_back(seg(ts, 29.0, 29.35)))
    x0, y0, x1, y1 = 30, 50 + yy, 330, 206 + yy
    s = sign(im, [x0, y0, x1, y1], "1951년 → 2013년")
    v = 62 * out_cubic(seg(t, 29.2, 30.4)); bx = big_top(im, 166, y0 + 34, f"{int(round(v))}", GOLD[1], scale=3)
    text(s, (bx[2] + 6, bx[3] - 16), "년 만", INK, px.FB11)
    if ts >= 30.4: text(s, (180, y1 - 28), "처음으로 넓힌 하늘의 선", INK, px.FB11, "mt")
    if ts >= 31.6:
        u = out_back(seg(ts, 31.6, 32.0)); y2 = int(226 + 60 * (1 - u)); s2 = sign(im, [20, y2, 340, y2 + 36], None, chains=False)
        text(s2, (180, y2 + 11), "영공이 아니라, 먼저 '확인하는' 구역", INK, px.FB11, "mt")
    return im

# ---------------- 타임라인 ----------------
CAPS = [(0, 2.6, "62년 만에 넓힌 하늘의 선?", "62년"), (2.6, 5.0, "한국방공식별구역, KADIZ", "KADIZ"),
        (5.0, 7.6, "영공에 닿기 전, 더 바깥에", "바깥"), (7.6, 10.0, "다가오는 항공기를 미리 식별하는 구역", "식별"),
        (10.0, 12.0, "영공 그 자체는 아니다", "아니다"), (12.0, 14.6, "처음 그은 건 1951년 3월", "1951년"),
        (14.6, 17.0, "6·25 전쟁 중 미 태평양공군이", "미 태평양공군"), (17.0, DANN, "그땐 이어도 하늘이 선 밖이었다", "이어도"),
        (DANN, 21.4, "2013년 12월 8일, 넓힌다고 발표", "12월 8일"), (21.4, 24.0, "이어도·마라도·홍도 남쪽 하늘까지", "이어도"),
        (24.0, DEFF, "남쪽 끝을 비행정보구역에 맞췄다", "비행정보구역"), (DEFF, 29.0, "15일부터 적용, 약 6만6천㎢ 늘었다", "6만6천㎢"),
        (29.0, 31.6, "1951년에 긋고 62년 만에 넓혔다", "62년"), (31.6, T, "영공과 방공식별구역, 차이 알았나요?", "차이")]
SFX = [(0.0, "pop_low"), (0.1, "whoosh_rise")] + [(0.1 + i * 0.075, "tick") for i in range(20)] + [(1.6, "clank"), (2.6, "blip"),
       (5.0, "pop_low"), (5.2, "zap"), (SCAN, "radar_ping"), (SCAN + 0.8, "radar_ping"), (OK_, "lock_beep"), (10.0, "blip"),
       (12.0, "pop_low"), (12.4, "whoosh_soft"), (13.0, "hit_crunch"), (14.6, "blip"), (17.0, "blip_soft"), (17.4, "alarm_2tone"),
       (DANN, "pop_low"), (19.8, "hit_crunch"), (21.4, "whoosh_rise")] + [(21.5 + i * 0.12, "tick") for i in range(20)] + \
      [(23.0, "coin_get"), (24.0, "blip"), (DEFF, "hit_crunch"), (29.0, "pop_low")] + [(29.2 + i * 0.1, "tick") for i in range(12)] + \
      [(30.4, "clank"), (31.6, "jingle_up")]
SILENT = [(12.8, 13.0), (19.6, 19.8), (DEFF - 0.2, DEFF)]
SHAKES = [(13.0, 2), (19.8, 2), (DEFF, 2)]

def scene_at(t):
    if t < 5.0:  # 끝에 빛의 선으로 파고듦
        u = in_out(seg(t, 4.0, 5.0)); z = 1.03 - 0.03 * out_cubic(seg(t, 0, 1.2)) + 1.6 * in_cubic(seg(t, 4.0, 5.0))
        return hook(t), 180 + (LX - 10 - 180) * u, 320 + (300 - 320) * u, z
    if t < 12.0:
        z = 1.0 + 0.3 * (1 - out_cubic(seg(t, 5.0, 5.7))); return side(t), 180 + 40 * (1 - out_cubic(seg(t, 5.0, 5.7))), 330, z
    if t < 29.0:  # 이어도 쪽으로 잠깐 다가갔다가(17~19.4) 다시 전체
        x, y = g(*IEODO); u = in_out(seg(t, 17.0, 17.8)) * (1 - in_out(seg(t, 18.7, 19.3)))
        u2 = 0.0
        z = 1.0 + 0.5 * max(u, u2); k = max(u, u2); return mapscene(t), 180 + (x + 40 - 180) * k, 320 + (y - 40 - 320) * k, z
    z = 1.03 - 0.03 * out_cubic(seg(t, 29.0, 30.0)); return closing(t), 180, 320, z

BOUNDS = [(11.7, 12.0), (28.7, 29.0)]
def frame(t):
    im, cx, cy, z = scene_at(t); out = px.cam(im, cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: nim, ncx, ncy, nz = scene_at(b + 0.001); out = px.dissolve(out, px.cam(nim, ncx, ncy, nz), seg(t, a, b))
    if 4.85 <= t < 5.0: nim, ncx, ncy, nz = scene_at(5.001); out = px.dissolve(out, px.cam(nim, ncx, ncy, nz), seg(t, 4.85, 5.0))
    return px.hud(px.shake(out, t, SHAKES), t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD106", SFX, SILENT, only=[0, 2, 4.5, 7, 9.6, 11, 13.5, 16, 18, 20.5, 23.5, 25, 27.5, 31, 33.9])
    else: px.render_video(frame, T, OUT, "MD106", SFX, SILENT, bgm="stealth2"); print("done")
