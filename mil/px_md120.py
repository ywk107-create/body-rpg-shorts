"""MD120 한국형 3축 체계 (픽셀 v2, 34초, 방어망 시뮬레이션) → out/MD120/MD120.mp4 + contact.png
사용: python mil/px_md120.py [--preview]
흐름: 0초 밤 도시 앞에 기둥 세 개가 차례로 솟음(간판 3축) → 먼 언덕의 발사대로 줌인한 언덕 단면: 1축 킬체인(쏘기 전 징후 탐지 → 발사 원점 먼저 타격)
→ 밤하늘: 2축 KAMD(날아오는 미사일을 떨어지기 전에 공중에서 요격) → 3축 KMPR(공격받으면 대량 응징·보복, 작은 화살 하나에 큰 화살 여럿)
→ 시간 띠 상황판(발사 전·날아오는 중·공격받은 뒤) → 다시 기둥 세 개 위에 '억제' 지붕 + 질문.
사실: 한국민족문화대백과(한국형 3축체계, 2024-09 수정)·정책브리핑(2023-05-12, 2025-12-19)·YTN(2023-12-05)·서울신문(2022-07-22)·아주경제(2023-05-12)·CFR(2023-01-04) 중 2곳 이상.
발사대·미사일·요격미사일·화살은 실제 장비 모양이 아닌 개략 그림. 타격 대상(지휘부 등)·보유 무기·반응 시간·예산·도입 연도(출처끼리 2006/2009 등 다름)는 넣지 않는다.
층 개념(MD22)·LAMD(MD113)는 반복하지 않는다. 간판·칩은 카메라 뒤 고정층(overlay)에 그린다. 카메라·입자 30fps, 물체 12fps 스텝."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px
from px import (W, H, S, INK, NIGHT, STEEL, CREAM, GOLD, OLIVE, panel, text, big, sign, tag, leader, screw,
                seg, out_back, in_out, out_cubic, in_cubic, step, clamp, chip, star, oval_shadow, sprite, burst, draw_parts, dotted, smoke)
import px_md113 as M3
FPS, T = 30, 34.0
OUT = "out/MD120"
SKY = M3.SKY
RED = ((110, 26, 22), (190, 44, 34), (236, 96, 72))       # 위협(상대 미사일) 강조
EARTH = ((40, 30, 22), (70, 54, 38), (104, 84, 60))       # 언덕 흙(단면)
_YS, _XS = np.mgrid[0:H, 0:W]
def paste(im, spr, x, y): im.paste(spr, (int(x), int(y)), spr); return im

# ---------------- 부품 ----------------
PILLAR = sprite(78, 300, [(("r", (4, 20, 74, 300)), STEEL), (("r", (0, 0, 78, 24)), CREAM), (("r", (0, 286, 78, 300)), CREAM)], sh=6)
PX = [60, 180, 300]; PNAME = ["킬체인", "KAMD", "KMPR"]; PRISE = [0.3, 0.8, 1.3]
def pillars(im, t, base=470, roof=0.0, hi=None, sink=0.0):
    """기둥 세 개: PRISE초에 땅에서 솟아 overshoot(12fps). hi=강조할 기둥 번호. roof>0이면 위에 '억제' 지붕"""
    ts = step(t); d = ImageDraw.Draw(im)
    for k, x in enumerate(PX):
        u = out_back(seg(ts, PRISE[k], PRISE[k] + 0.45), 2.2) * (1 - in_cubic(sink)); h = int(300 * u)
        if h <= 2: continue
        im = oval_shadow(im, x, base + 2, 52, 6, 0.7)
        cr = PILLAR.crop((0, 0, 78, min(300, h))); paste(im, cr, x - 39, base - h); d = ImageDraw.Draw(im)
        if PRISE[k] <= ts < PRISE[k] + 0.17: d.rectangle([x - 50, base - 3, x + 50, base + 2], fill=STEEL[2])   # 착지 squash 먼지띠
        if h > 120:
            pl = [x - 34, base - h + 40, x + 34, base - h + 70]; panel(d, pl, GOLD if hi == k else CREAM, bevel=1)
            text(d, (x, base - h + 47), PNAME[k], INK, px.FB11, "mt"); text(d, (x, base - h + 80), f"{k + 1}축", CREAM[2] if hi != k else GOLD[2], px.FB22, "mt")
    if roof > 0:
        y = int(base - 300 - 40 * (1 - out_back(roof)))
        d.polygon([(10, y), (180, y - 46), (350, y), (350, y + 14), (10, y + 14)], fill=GOLD[1], outline=INK); d.line([14, y + 1, 180, y - 44], fill=GOLD[2], width=2)
        d.rectangle([10, y + 10, 350, y + 14], fill=GOLD[0]); text(d, (180, y - 22), "억제", INK, px.FB22, "mt")
    return im

def far_launcher(d, x, y, up=0.0):
    """먼 언덕 위 작은 발사 차량(개략): up 0→1이면 미사일이 선다"""
    d.rectangle([x - 14, y - 6, x + 14, y], fill=NIGHT[2], outline=INK); d.rectangle([x + 8, y - 10, x + 16, y - 6], fill=NIGHT[2], outline=INK)
    a = math.radians(10 + 75 * up); d.line([x - 8, y - 6, x - 8 + 22 * math.cos(a), y - 6 - 22 * math.sin(a)], fill=STEEL[2], width=3)

def hills(d, hy, seed=1, ramp=(INK, NIGHT[1], NIGHT[2])):
    r = np.random.RandomState(seed); pts = [(0, hy)] + [(x, hy - 20 - 30 * r.rand()) for x in range(0, W + 30, 30)] + [(W, hy)]
    d.polygon(pts, fill=ramp[1], outline=INK); d.line(pts[1:-1], fill=ramp[2])

# ---------------- 1) 0~5.2초: 밤 도시 앞 기둥 세 개 ----------------
LH = (120, 318)   # 먼 언덕 위 발사대(줌인 목표)
def hook(t, roof=0.0, hi=None):
    ts = step(t); im = M3.city(t, hy=470); d = ImageDraw.Draw(im)
    # 왼쪽 위 먼 언덕(도시 너머) + 발사대
    d.polygon([(60, 352), (90, 322), (120, 316), (150, 324), (180, 352)], fill=EARTH[1], outline=INK); d.line([(90, 322), (120, 316), (150, 324)], fill=EARTH[2], width=2)
    far_launcher(d, LH[0], LH[1], seg(ts, 2.6, 4.0))
    im = pillars(im, t, 470, roof, hi, seg(ts, 3.9, 4.4) if roof == 0 and t < 5.3 else 0.0); d = ImageDraw.Draw(im)
    for x in range(0, W, 10): d.point((x, 471), fill=STEEL[2])
    return M3.rooftop(im, t)

def ov_hook(o, t):
    ts = step(t); y = int(-8 * (1 - out_back(seg(ts, 0.0, 0.3))))
    s = sign(o, [14, 18 + y, 196, 118 + y], "미사일 위협에 대비")
    if ts < 1.3: big(o, (105, 78 + y), "?", CREAM[0], scale=3)
    else: bx = big(o, (90, 78 + y), "3", GOLD[1], scale=3); text(s, (bx[2] + 6, bx[3] - 26), "개의 축", INK, px.FB11)
    if ts >= 2.6: chip(o, (W - 14, 26), "한국형 3축 체계", anchor="r")
    if ts >= 3.2: chip(o, (W - 14, 46), "북한 핵·미사일 위협 대응", ramp=STEEL, anchor="r")

# ---------------- 2) 5.2~11.4초: 언덕 단면 — 1축 킬체인 ----------------
GY2 = 300; LX2, LY2 = 160, 430   # 지면 y, 발사 차량 위치(단면 안 공간)
STRIKE = 9.4
SMK = [(STRIKE + k * 0.05, LX2 + (k - 4) * 14, LY2 - 20, 6, 30, (k - 4) * 6, -24, 1.6) for k in range(9)]
def hill_cut(t):
    ts = step(t); im = px.canvas(SKY[1]); im = px.dither(im, [0, 0, W, 160], SKY[0], 0.5); d = ImageDraw.Draw(im)
    r = np.random.RandomState(9)
    for _ in range(40): d.point((r.randint(0, W), r.randint(0, 200)), fill=CREAM[0])
    hills(d, 250, 3)
    # 언덕 단면: 겉흙 → 속(디더 3층)
    top = [(0, GY2 + 10), (60, GY2 - 20), (180, GY2 - 40), (300, GY2 - 16), (W, GY2 + 4)]
    d.polygon(top + [(W, H), (0, H)], fill=EARTH[1], outline=INK); d.line(top, fill=EARTH[2], width=2)
    im = px.dither(im, [0, GY2 + 40, W, H], EARTH[0], 0.45); im = px.dither(im, [0, GY2 + 160, W, H], INK, 0.3); d = ImageDraw.Draw(im)
    for k in range(18):  # 돌
        x, y = r.randint(0, W), r.randint(GY2 + 30, H - 10); d.ellipse([x - 5, y - 3, x + 5, y + 3], fill=EARTH[2], outline=INK)
    # 속 공간(굴) + 바닥 + 입구
    cave = [(40, LY2 + 30), (40, LY2 - 70), (90, LY2 - 104), (250, LY2 - 104), (300, LY2 - 70), (300, LY2 + 30)]
    d.polygon(cave, fill=NIGHT[0], outline=INK); d.line(cave[1:5], fill=EARTH[0], width=3)
    d.rectangle([40, LY2 + 20, 300, LY2 + 30], fill=STEEL[0], outline=INK)
    for x in (70, 270): d.rectangle([x - 4, LY2 - 90, x + 4, LY2 + 20], fill=EARTH[0], outline=INK)            # 버팀 기둥
    d.line([80, LY2 - 96, 260, LY2 - 96], fill=EARTH[0], width=4)
    # 발사 차량(개략) + 미사일이 6.0초부터 섬(12fps)
    hit = ts >= STRIKE
    if not hit:
        im = oval_shadow(im, LX2 + 10, LY2 + 20, 90, 4, 0.7); paste(im, M3.TRUCK.resize((180, 67), Image.NEAREST), LX2 - 80, LY2 - 48); d = ImageDraw.Draw(im)
        a = math.radians(8 + 50 * out_back(seg(ts, 6.0, 7.2))); bx, by = LX2 - 60, LY2 - 30
        c, s_ = math.cos(a), math.sin(a)
        P = lambda u, v: (bx + u * c - v * s_, by - u * s_ - v * c)
        d.polygon([P(0, -5), P(120, -5), P(134, 0), P(120, 5), P(0, 5)], fill=STEEL[1], outline=INK); d.line([P(2, 3), P(118, 3)], fill=STEEL[2])
        d.polygon([P(100, -5), P(110, -5), P(110, 5), P(100, 5)], fill=RED[1])
    else:
        d.rectangle([LX2 - 70, LY2, LX2 + 90, LY2 + 20], fill=STEEL[0], outline=INK)                              # 남은 잔해(낮은 덩어리)
        for k in range(6): d.line([LX2 - 60 + k * 26, LY2, LX2 - 50 + k * 26, LY2 - 8], fill=NIGHT[2], width=3)
    # 위에서 내려다보는 감시 조준선(6.6초~) → 잠김(8.2초) → 위에서 화살 타격(9.4초)
    if 6.6 <= ts < STRIKE + 0.2:
        u = in_out(seg(ts, 6.6, 8.2)); sx, sy = LX2 + 120 * (1 - u), LY2 - 20 - 60 * (1 - u); rr = 30 - 10 * u
        col = GOLD[2] if ts >= 8.2 else CREAM[1]
        for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            d.line([sx + dx * rr, sy + dy * rr, sx + dx * (rr - 8), sy + dy * rr], fill=col, width=2); d.line([sx + dx * rr, sy + dy * rr, sx + dx * rr, sy + dy * (rr - 8)], fill=col, width=2)
        if ts >= 6.8: dotted(d, [(sx, 40), (sx, sy - rr)], 1.0, col, 3, 4, -t * 30)
    if 8.6 <= t < STRIKE:
        u = in_cubic(seg(t, 8.6, STRIKE)); ay = 20 + (LY2 - 40) * u
        d.polygon([(LX2 - 6, ay - 40), (LX2 + 6, ay - 40), (LX2 + 6, ay - 8), (LX2 + 14, ay - 8), (LX2, ay + 6), (LX2 - 14, ay - 8), (LX2 - 6, ay - 8)], fill=GOLD[1], outline=INK)
    if hit:
        k = t - STRIKE
        if k < 0.17: star(d, LX2, LY2 - 20, 60 if k < 0.09 else 42)
        im = smoke(im, SMK, t, NIGHT[2], STEEL[1]); d = ImageDraw.Draw(im); draw_parts(d, burst(5, STRIKE, 40, LX2, LY2 - 20, 220, -90, 120, 160, 1.0), t, GOLD)
    if 6.0 <= ts < STRIKE: leader(d, [LX2 + 30, LY2 - 70, 240, 200]); tag(im, (W - 12, 192), "발사 징후", anchor="r")
    if ts >= 7.2 and not hit: leader(d, [LX2 - 70, LY2 + 10, 40, 540]); tag(im, (16, 540), "발사 원점")
    # 전경: 크게 잘린 풀숲(왼·오른 아래)
    for x0, sgn in ((0, 1), (W, -1)):
        d.polygon([(x0, H), (x0, 520), (x0 + sgn * 40, 548), (x0 + sgn * 70, 530), (x0 + sgn * 90, H)], fill=OLIVE[0], outline=INK)
        for k in range(6): d.line([x0 + sgn * (10 + k * 12), H, x0 + sgn * (14 + k * 12), 540 + (k % 3) * 8], fill=OLIVE[1], width=2)
    return im

def timebar(o, k, y=128, x0=14):
    """시간 띠 칩: 발사 전 · 날아오는 중 · 공격받은 뒤 (k번째 강조)"""
    lab = ["발사 전", "날아오는 중", "공격받은 뒤"]; x = x0
    for i, s_ in enumerate(lab):
        b = chip(o, (x, y), s_, ramp=GOLD if i == k else STEEL); x = b[2] + 6

def ov_kill(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 5.4, 5.8)))
    if ts < 8.2: s = sign(o, [14, 18 + y, 210, 118 + y], "1축 킬체인"); text(s, (112, 66 + y), "쏘기 전에", INK, px.FB22, "mt")
    else:
        y = int(-150 + 150 * out_back(seg(ts, 8.2, 8.6))); s = sign(o, [14, 18 + y, 210, 118 + y], "징후를 찾아"); text(s, (112, 66 + y), "먼저 타격", INK, px.FB22, "mt")
    timebar(o, 0)

# ---------------- 3) 11.4~17.6초: 밤하늘 — 2축 KAMD ----------------
HIT = 15.0
MPATH = px.arc_pts((-30, 150), (300, 560), 120, 60)
def sky_scene(t):
    ts = step(t); im = M3.city(t, hy=500); d = ImageDraw.Draw(im)
    for k in range(3):
        x = (k * 150 - t * 24) % 480 - 60; y = 110 + k * 80; d.ellipse([x, y, x + 120, y + 22], fill=SKY[2], outline=INK); d.arc([x + 8, y + 2, x + 100, y + 14], 190, 330, fill=STEEL[1])
    hp = px.point_on(MPATH, 0.6)[:2]
    if t < HIT:
        u = 0.6 * seg(t, 11.6, HIT); dotted(d, MPATH, u, RED[0], 3, 3, t * 40); x, y, a = px.point_on(MPATH, u)
        px.rocket2d(d, x, y, 46, 11, a, ramp=STEEL, flame=True, t=t); d.point((x + math.cos(a) * 22, y + math.sin(a) * 22), fill=RED[2])
        if ts >= 12.2: leader(d, [x - 8, y + 10, 120, 300]); tag(im, (60, 296), "날아오는 미사일")
    # 요격미사일: 오른쪽 아래 발사대에서 솟아 hp에서 만남
    bx, by = 300, 520
    if 13.4 <= t < HIT:
        u = in_out(seg(t, 13.4, HIT)); ctrl = (bx - 10, by - 260)
        pts = [((1 - k) ** 2 * bx + 2 * (1 - k) * k * ctrl[0] + k * k * hp[0], (1 - k) ** 2 * by + 2 * (1 - k) * k * ctrl[1] + k * k * hp[1]) for k in (j / 30 for j in range(31))]
        dotted(d, pts, u, CREAM[0], 4, 2); x, y, a = px.point_on(pts, u); px.rocket2d(d, x, y, 40, 9, a, ramp=CREAM, flame=True, t=t)
        im = smoke(im, [(13.4 + k * 0.08, bx, by - 10, 4, 22, -14, -8, 1.2) for k in range(6)], t, STEEL[1], STEEL[2]); d = ImageDraw.Draw(im)
        if ts >= 13.6: leader(d, [x + 10, y, 330, 380]); tag(im, (W - 10, 372), "요격미사일", anchor="r")
    if t >= HIT:
        k = t - HIT
        if k < 0.17: star(d, hp[0], hp[1], 64 if k < 0.09 else 44)
        im = smoke(im, [(HIT, hp[0], hp[1], 10, 70, 0, 12, 1.6), (HIT, hp[0] - 20, hp[1] + 10, 6, 44, -20, 18, 1.6)], t, NIGHT[2], STEEL[1]); d = ImageDraw.Draw(im)
        draw_parts(d, burst(7, HIT, 44, hp[0], hp[1], 210, 0, 180, g=120, life=1.1), t, GOLD)
    # 발사대(개략) — 오른쪽 아래
    im = oval_shadow(im, bx, by + 22, 50, 5, 0.7); d = ImageDraw.Draw(im)
    M3.launcher_box(d, bx - 40, by + 16, math.radians(70), L=70, Hh=30)
    d.rectangle([bx - 54, by + 14, bx + 34, by + 24], fill=STEEL[1], outline=INK)
    # 전경: 크게 잘린 빌딩 옥상 실루엣
    d.polygon([(0, H), (0, 548), (70, 548), (70, 506), (130, 506), (130, 560), (220, 560), (220, 540), (W, 540), (W, H)], fill=NIGHT[0], outline=INK)
    for x in range(8, 64, 12): d.rectangle([x, 560, x + 4, 566], fill=GOLD[0])
    d.line([100, 506, 100, 460], fill=NIGHT[2], width=2); d.rectangle([97, 454, 103, 460], fill=GOLD[1] if int(t * 2) % 2 else NIGHT[2], outline=INK)
    return im

def ov_kamd(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 11.4, 11.8)))
    if ts < 14.6: s = sign(o, [14, 18 + y, 210, 118 + y], "2축 KAMD"); text(s, (112, 66 + y), "공중에서 요격", INK, px.FB22, "mt")
    else:
        y = int(-150 + 150 * out_back(seg(ts, 14.6, 15.0))); s = sign(o, [14, 18 + y, 210, 118 + y], "땅에 닿기 전에"); text(s, (112, 66 + y), "맞혀 떨어뜨린다", INK, px.FB22, "mt")
    timebar(o, 1)

# ---------------- 4) 17.6~24.4초: 3축 KMPR — 작은 화살 하나, 큰 화살 여럿 ----------------
ARR = 21.0
BACK = [(ARR + k * 0.18, 300 - k * 8, 520 - k * 10, 30 + k * 34) for k in range(7)]   # (출발, x, y, 도착 x)
def kmpr(t):
    ts = step(t); im = px.canvas(SKY[1]); im = px.dither(im, [0, 0, W, 200], SKY[0], 0.5); im = px.dither(im, [0, 300, W, 440], SKY[2], 0.3); d = ImageDraw.Draw(im)
    r = np.random.RandomState(13)
    for _ in range(40): d.point((r.randint(0, W), r.randint(0, 240)), fill=CREAM[0])
    hills(d, 440, 5); d.rectangle([0, 440, W, H], fill=NIGHT[0]); d.line([0, 440, W, 440], fill=NIGHT[2])
    # 오른쪽 도시(작게) — 먼저 맞는 쪽
    for k, (x, w_, h_) in enumerate(((250, 30, 80), (282, 26, 120), (310, 40, 90))):
        d.rectangle([x, 440 - h_, x + w_, 440], fill=NIGHT[1], outline=INK); d.line([x + 1, 441 - h_, x + 1, 440], fill=NIGHT[2])
        for yy in range(448 - h_, 436, 10): d.rectangle([x + 6, yy, x + 8, yy + 3], fill=GOLD[0])
    # 1) 작은 빨간 화살(공격): 왼쪽 → 도시 (18.0~19.4)
    if ts >= 18.0:
        u = seg(t, 18.0, 19.4); pts = px.arc_pts((20, 330), (290, 400), 90, 40); dotted(d, pts, u, RED[1], 3, 3)
        if u < 1: x, y, a = px.point_on(pts, u); px.rocket2d(d, x, y, 26, 7, a, ramp=STEEL, flame=True, t=t)
        elif ts < 19.6: star(d, 290, 400, 22, (RED[0], RED[1], RED[2]))
        if ts >= 19.6: im = smoke(im, [(19.4, 290, 390, 6, 30, 0, -14, 2.0)], t, NIGHT[2]); d = ImageDraw.Draw(im)
    # 2) 큰 금색 화살 여럿(응징·보복): 오른쪽 → 왼쪽 언덕 너머 (21.0~)
    for k, (t0, x0, y0, x1) in enumerate(BACK):
        if t < t0: continue
        pts = px.arc_pts((x0, y0), (x1, 430), 170 - k * 6, 40); u = seg(t, t0, t0 + 1.4); dotted(d, pts, u, GOLD[1], 4, 2)
        x, y, a = px.point_on(pts, u)
        if u < 1: px.rocket2d(d, x, y, 40, 11, a, ramp=GOLD, flame=True, t=t)
        elif t < t0 + 1.55: star(d, x1, 434, 16)
        else: d.rectangle([x1 - 8, 430, x1 + 8, 436], fill=GOLD[0], outline=INK)       # 언덕 너머 불빛 자국(세부 없음)
    # 전경: 크게 잘린 철조망 기둥·모래주머니(소품 3)
    d.rectangle([0, 560, W, H], fill=EARTH[0], outline=INK)
    for k in range(5): d.ellipse([k * 76 - 10, 538, k * 76 + 70, 574], fill=EARTH[1], outline=INK); d.arc([k * 76 - 6, 540, k * 76 + 60, 566], 190, 300, fill=EARTH[2])
    for x in (30, 330): d.rectangle([x - 5, 420, x + 5, 560], fill=EARTH[0], outline=INK); d.line([x - 3, 422, x - 3, 558], fill=EARTH[2])
    for yy in (450, 480, 510): d.line([30, yy, 330, yy + 6], fill=STEEL[1]); [d.line([x, yy - 3 + (x - 30) * 6 / 300, x + 4, yy + 3 + (x - 30) * 6 / 300], fill=STEEL[2]) for x in range(40, 330, 24)]
    if ts >= 18.4: leader(d, [140, 330, 120, 260]); tag(im, (60, 246), "공격", ramp=(RED[0], RED[1], RED[2]))
    if ts >= ARR + 0.6: leader(d, [220, 300, 250, 240]); tag(im, (W - 14, 226), "대량 응징·보복", ramp=GOLD, anchor="r")
    return im

def ov_kmpr(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 17.6, 18.0)))
    if ts < ARR: s = sign(o, [14, 18 + y, 210, 118 + y], "3축 KMPR"); text(s, (112, 66 + y), "공격받으면", INK, px.FB22, "mt")
    else:
        y = int(-150 + 150 * out_back(seg(ts, ARR, ARR + 0.25), 3.0)); s = sign(o, [14, 18 + y, 210, 118 + y], "공격하면")
        text(s, (112, 66 + y), "더 크게 돌려받는다", INK, px.FB11, "mt")
    timebar(o, 2)

# ---------------- 5) 24.4~27.6초: 시간 띠 상황판 ----------------
def board(t):
    ts = step(t); im = px.canvas(NIGHT[0]); im = px.dither(im, [0, 0, W, H], NIGHT[1], 0.35); d = ImageDraw.Draw(im)
    panel(d, [14, 150, 346, 470], STEEL, bevel=3); panel(d, [24, 160, 336, 460], (NIGHT[0], SKY[1], SKY[2]), bevel=1)
    for sx, sy in ((20, 156), (340, 156), (20, 464), (340, 464)): screw(d, sx, sy)
    for x in range(34, 330, 20): d.line([x, 164, x, 456], fill=SKY[0])
    # 시간 화살 띠
    y = 300; d.rectangle([34, y - 6, 316, y + 6], fill=CREAM[0], outline=INK); d.polygon([(316, y - 14), (330, y), (316, y + 14)], fill=CREAM[0], outline=INK)
    xs = [80, 180, 280]; lab = ["발사 전", "날아오는 중", "공격받은 뒤"]
    for k, x in enumerate(xs):
        on = ts >= 24.6 + k * 0.7
        d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=GOLD[1] if on else NIGHT[2], outline=INK)
        if on:
            text(d, (x, y + 18), lab[k], CREAM[2], px.FB11, "mt"); text(d, (x, y - 70), PNAME[k], GOLD[2], px.FB11, "mt"); text(d, (x, y - 52), f"{k + 1}축", CREAM[1], px.FB22, "mt")
            if k == 0: far_launcher(d, x, y - 84, 0.6)
            if k == 1: px.rocket2d(d, x, y - 90, 26, 7, -0.4, ramp=STEEL)
            if k == 2: star(d, x, y - 94, 10, (RED[0], RED[1], RED[2]))
    u = seg(ts, 24.6, 26.4); mx = 40 + 260 * u; d.polygon([(mx, y + 44), (mx - 8, y + 58), (mx + 8, y + 58)], fill=GOLD[2], outline=INK)   # 지시 화살촉
    text(d, (180, 420), "막는 두 축 · 되갚는 한 축", CREAM[1], px.FB11, "mt")
    # 전경: 책상 끝·지시봉·종이 뭉치·시계(소품)
    d.rectangle([0, 520, W, H], fill=EARTH[1], outline=INK); d.line([0, 521, W, 521], fill=EARTH[2], width=2); im = px.dither(im, [0, 540, W, H], EARTH[0], 0.5); d = ImageDraw.Draw(im)
    d.line([40, 560, 220, 500], fill=CREAM[1], width=4); d.line([40, 562, 220, 502], fill=INK)
    for k in range(3): d.rectangle([250 + k * 4, 540 - k * 6, 330 + k * 4, 556 - k * 6], fill=CREAM[1 if k % 2 else 2], outline=INK)
    d.ellipse([290, 60, 340, 110], fill=CREAM[1], outline=INK); d.line([315, 85, 315, 66], fill=INK, width=2); d.line([315, 85, 315 + 14 * math.cos(ts), 85 + 14 * math.sin(ts)], fill=INK)
    return im

def ov_board(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 24.4, 24.8))); s = sign(o, [14, 18 + y, 260, 118 + y], "언제 움직이나")
    text(s, (137, 66 + y), "세 개의 시간", INK, px.FB22, "mt")

# ---------------- 6) 27.6~34초: 기둥 위 '억제' 지붕 ----------------
def ending(t): return hook(max(t, 2.0) if t < 27.6 else t, roof=seg(step(t), 27.8, 28.4))
def ov_end(o, t):
    ts = step(t)
    if ts < 30.6:
        y = int(-150 + 150 * out_back(seg(ts, 27.6, 28.0))); s = sign(o, [14, 18 + y, 230, 118 + y], "세 축의 목표")
        text(s, (122, 46 + y), "처음부터 못 쏘게", INK, px.FB11, "mt"); text(s, (122, 66 + y), "억제", GOLD[0], px.FB22, "mt")
    else:
        u = out_back(seg(ts, 30.6, 31.1)); yy = int(18 - 140 * (1 - u)); s = sign(o, [14, yy, 346, yy + 96], "한국형 3축 체계")
        text(s, (100, yy + 44), "막는 두 축", INK, px.FB11, "mt"); text(s, (100, yy + 62), "킬체인·KAMD", INK, px.FB11, "mt")
        text(s, (180, yy + 52), "+", INK, px.FB22, "mt"); text(s, (262, yy + 44), "되갚는 한 축", INK, px.FB11, "mt"); text(s, (262, yy + 62), "KMPR", GOLD[0], px.FB22, "mt")

# ---------------- 타임라인 ----------------
CAPS = [(0, 2.6, "미사일 위협에 대비하는 세 개의 축?", "세 개의 축"), (2.6, 5.2, "킬체인·KAMD·KMPR, 한국형 3축 체계", "3축 체계"),
        (5.2, 8.2, "1축 킬체인: 쏘기 전에 징후를 찾는다", "쏘기 전에"), (8.2, 11.4, "발사 원점을 먼저 타격하는 개념", "먼저 타격"),
        (11.4, 14.6, "2축 KAMD: 날아오면 공중에서 요격", "공중에서"), (14.6, 17.6, "땅에 떨어지기 전에 맞혀 떨어뜨린다", "떨어지기 전에"),
        (17.6, 21.0, "3축 KMPR: 공격받으면 대량 응징·보복", "대량 응징·보복"), (21.0, 24.4, "공격하면 더 크게 돌려받는다는 경고", "더 크게"),
        (24.4, 27.6, "발사 전·날아오는 중·공격받은 뒤", "날아오는 중"), (27.6, 30.6, "목표는 처음부터 못 쏘게 하는 '억제'", "억제"),
        (30.6, T, "세 축 중 가장 어려운 건 무엇일까요?", "가장 어려운")]
SHAKES = [(PRISE[0], 2), (PRISE[1], 2), (PRISE[2], 2), (STRIKE, 3), (HIT, 3), (19.4, 2), (ARR + 1.4, 2), (28.4, 2)]
SFX = [(0.0, "whoosh_soft")] + [(p, "clank") for p in PRISE] + [(1.32, "coin_get"), (2.6, "blip"), (3.2, "blip_soft"), (4.2, "whoosh_rise"),
       (5.2, "pop_low"), (5.4, "whoosh_soft"), (6.0, "zap"), (6.6, "radar_ping"), (7.4, "radar_ping"), (8.2, "lock_beep"), (8.6, "whoosh_rise"), (STRIKE, "hit_crunch"), (STRIKE + 0.02, "boom"),
       (11.2, "whoosh_soft"), (11.4, "pop_low"), (11.6, "whoosh_soft"), (12.2, "pop_8bit"), (13.4, "launch_roar"), (13.6, "pop_8bit"), (HIT, "boom"), (HIT + 0.02, "hit_crunch"),
       (17.4, "whoosh_soft"), (17.6, "pop_low"), (18.0, "whoosh_soft"), (18.4, "pop_8bit"), (19.4, "hit_crunch")] + [(t0, "whoosh_rise" if k == 0 else "whoosh_soft") for k, (t0, *_) in enumerate(BACK)] + \
      [(ARR, "pop_low"), (ARR + 1.4, "boom"), (21.8, "pop_8bit"), (24.2, "whoosh_soft"), (24.4, "pop_low")] + [(24.6 + k * 0.7, "blip") for k in range(3)] + \
      [(27.4, "whoosh_soft"), (27.6, "pop_low"), (28.4, "clank"), (28.42, "coin_get"), (30.6, "pop_low"), (31.1, "jingle_up")]
SILENT = [(STRIKE - 0.2, STRIKE), (HIT - 0.2, HIT), (19.2, 19.4)]

ZIN = (4.2, 5.2)
def scene_at(t):
    if t < ZIN[0]:
        z = 1.0 + 0.08 * in_out(seg(t, 0, ZIN[0])); return hook(t), 180, 360, z, ov_hook
    if t < ZIN[1]:  # 먼 언덕 위 발사대로 파고듦(연속 줌 → 언덕 단면)
        u = in_cubic(seg(t, ZIN[0], ZIN[1])); return hook(t), 180 - 60 * u, 360 - 42 * u, 1.08 + 3.4 * u, ov_hook
    if t < 11.4:
        z = 1.0 + 0.6 * (1 - out_cubic(seg(t, ZIN[1], ZIN[1] + 0.8))) + 0.08 * in_out(seg(t, 8.2, 9.3)) - 0.08 * in_out(seg(t, 9.6, 11.0))
        return hill_cut(t), 180, 360, z, ov_kill
    if t < 17.6:
        z = 1.1 - 0.1 * out_cubic(seg(t, 11.4, 12.4)) + 0.08 * in_out(seg(t, 13.4, 14.8)) - 0.08 * in_out(seg(t, 15.4, 17.0)); return sky_scene(t), 180, 360, z, ov_kamd
    if t < 24.4:
        z = 1.06 - 0.06 * out_cubic(seg(t, 17.6, 18.4)) + 0.05 * in_out(seg(t, ARR, 23.0)); return kmpr(t), 180, 360, z, ov_kmpr
    if t < 27.6:
        z = 1.08 - 0.08 * out_cubic(seg(t, 24.4, 25.2)); return board(t), 180, 320, z, ov_board
    z = 1.12 - 0.12 * out_cubic(seg(t, 27.6, 28.6)) + 0.04 * in_out(seg(t, 30.6, T)); return ending(t), 180, 360, z, ov_end

def overlay(out, t, fn):
    """간판·칩: 카메라 줌·흔들림과 무관하게 화면에 고정(줌으로 글자가 잘리지 않게)"""
    h = Image.new("RGB", (W, H), (255, 0, 255)); fn(h, t)
    key = (np.asarray(h) == (255, 0, 255)).all(-1); O = np.asarray(out).copy(); U = np.asarray(px.up(h))
    K = np.repeat(np.repeat(~key, S, 0), S, 1); O[K] = U[K]; return Image.fromarray(O)

BOUNDS = [(11.1, 11.4), (17.3, 17.6), (24.1, 24.4), (27.3, 27.6)]
def frame(t):
    im, cx, cy, z, ov = scene_at(t); out = px.cam(px.limit(im), cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: nim, ncx, ncy, nz, _ = scene_at(b + 0.001); out = px.dissolve(out, px.cam(px.limit(nim), ncx, ncy, nz), seg(t, a, b))
    out = px.shake(out, t, SHAKES); out = overlay(out, t, ov); return px.hud(out, t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD120", SFX, SILENT, only=[0, 2, 4.8, 5.6, 7.6, 9.5, 13.8, 15.1, 18.8, 22.5, 26.5, 29, 33.9])
    else: px.render_video(frame, T, OUT, "MD120", SFX, SILENT, bgm="stealth"); print("done")
