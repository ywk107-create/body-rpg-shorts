"""MD107 대포병탐지레이더-II (픽셀 v2, 34초, 병기 해부) → out/MD107/MD107.mp4 + contact.png
사용: python mil/px_md107.py [--preview]   (먼저 assets_px_radar.py로 rd_34·rd_side를 out/MD107/3d에 렌더)
흐름: 0초 밤 골짜기, 레이더 빔이 날아오는 포탄을 잡음 → 옆 단면: 포물선 궤도를 재고 거꾸로 따라가 쏜 곳(원점) → 좌표 자동 전송
→ 레이더 판으로 줌인 → 판 단면: 송수신 모듈이 판을 돌리지 않고 전파 방향을 바꿈 → 탐지거리 비교(아서-K 약 40km / 60km 넘게) + 2018년 첫 전력화.
사실은 아시아경제·코리아타임스·시대신문·세계일보·LIG넥스원 논문(한국전자파학회지) 2곳 이상 확인된 것만. 배치 지역·동시 표적 수·사업비는 뺌.
간판·칩 글자는 카메라 줌 뒤 화면 고정층(overlay)에 그려 줌으로 잘리지 않게 한다. 카메라·입자 30fps, 물체 12fps 스텝."""
import math, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px
from px import (W, H, S, INK, NIGHT, STEEL, CREAM, GOLD, OLIVE, SEA, HAZE, DECKR, GLASSR, panel, screw, text, big, sign, tag, leader,
                seg, out_back, in_out, out_cubic, in_cubic, step, clamp, chip, dotted, arc_pts, point_on, burst, draw_parts, star, sprite)
FPS, T = 30, 34.0
SRC, OUT = "out/MD107/3d", "out/MD107"
HILL = ((18, 24, 18), (32, 42, 30), (54, 66, 46))      # 밤 능선·풀
SKY = (INK, (16, 20, 28), (30, 38, 50))                 # 밤하늘
RED = ((110, 26, 22), (190, 44, 34), (236, 96, 72))
RAMPS = [((111, 123, 84), OLIVE), ((56, 56, 52), (INK, INK, DECKR[0])), ((170, 172, 168), STEEL), ((149, 153, 155), STEEL), ((63, 89, 105), GLASSR)]

def shot(n, k=1):
    t, sh = px.toon(Image.open(f"{SRC}/{n}_lit.png"), Image.open(f"{SRC}/{n}_alb.png"), RAMPS)
    a = json.load(open(f"{SRC}/{n}_anchors.json"))
    if k > 1:
        t = t.resize((t.width // k, t.height // k), Image.NEAREST); sh = np.asarray(Image.fromarray(sh).resize((t.width, t.height), Image.NEAREST))
        a = {q: (x // k, y // k) for q, (x, y) in a.items()}
    return t, sh, a
R34, RSIDE = shot("rd_34"), shot("rd_side", 2)
def put(im, s, dx, dy, dn=0.6):
    """툰 장비 + 바닥 그림자(디더)를 (dx,dy)만큼 옮겨 붙임"""
    t, sh, _ = s; m = np.zeros((H, W), bool); h_, w_ = sh.shape
    x0, y0 = int(dx), int(dy); xs0, ys0 = max(0, -x0), max(0, -y0); xs1, ys1 = min(w_, W - x0), min(h_, H - y0)
    if xs1 > xs0 and ys1 > ys0: m[y0 + ys0:y0 + ys1, x0 + xs0:x0 + xs1] = sh[ys0:ys1, xs0:xs1]
    im = px.dither_mask(im, m, INK, dn); im.paste(t, (x0, y0), t); return im
def A(s, k, dx, dy): x, y = s[2][k]; return (x + dx, y + dy)
def paste(im, spr, x, y): im.paste(spr, (int(x), int(y)), spr); return im

# ---------------- 배경: 밤 골짜기(별 + 능선 3겹 + 땅) ----------------
def valley(gy=470, seed=4):
    im = px.canvas(SKY[0]); im = px.dither(im, [0, 0, W, gy], SKY[1], 0.5); im = px.dither(im, [0, gy - 200, W, gy], SKY[1], 1.0)
    im = px.dither(im, [0, gy - 120, W, gy], SKY[2], 0.3); d = ImageDraw.Draw(im); r = np.random.RandomState(seed)
    for _ in range(70):
        x, y = r.randint(0, W), r.randint(0, gy - 160); d.point((x, y), fill=CREAM[2] if r.rand() < 0.2 else CREAM[0])
    d.ellipse([292, 50, 312, 70], fill=CREAM[1], outline=INK); d.chord([292, 50, 312, 70], 300, 120, fill=CREAM[2])
    for k, (base, amp, col) in enumerate(((gy - 150, 40, SKY[2]), (gy - 95, 34, HILL[0]), (gy - 45, 22, HILL[1]))):
        pts = [(0, gy)] + [(x, base - amp * (0.5 + 0.5 * math.sin(x / (38 + k * 14) + seed + k * 2.1)) - 8 * math.sin(x / 9.0 + k)) for x in range(0, W + 9, 9)] + [(W, gy)]
        d.polygon(pts, fill=col, outline=INK)
        if k == 2: im = px.dither(im, [0, base - amp, W, gy], HILL[0], 0.25); d = ImageDraw.Draw(im)
    d.rectangle([0, gy, W, H], fill=HILL[1]); d.line([0, gy, W, gy], fill=INK)
    im = px.dither(im, [0, gy + 1, W, H], HILL[0], 0.45); d = ImageDraw.Draw(im)
    for k in range(6): x = 20 + k * 63; d.line([x, gy + 30 + (k % 3) * 25, x + 14, gy + 30 + (k % 3) * 25], fill=HILL[2])  # 땅 결
    for x in (34, 320): d.line([x, gy - 2, x, gy - 40], fill=STEEL[0], width=3); d.line([x - 8, gy - 40, x + 8, gy - 40], fill=STEEL[0], width=2)  # 먼 전봇대(소품)
    return im

def fg_sandbags(im):
    """전경: 아래 왼쪽 크게 잘린 모래주머니 더미 + 오른쪽 풀(소품)"""
    bags = [(("e", (-30 + k * 62, 586 - (k % 2) * 30, 50 + k * 62, 640 - (k % 2) * 30)), OLIVE) for k in range(3)]
    spr = sprite(220, 110, [(("e", (x0 + 30, y0 - 560, x1 + 30, y1 - 560)), rp) for (_, (x0, y0, x1, y1)), rp in bags], sh=6)
    im = paste(im, spr, -40, 540); d = ImageDraw.Draw(im)
    for k in range(9): x = 290 + k * 8; d.polygon([(x, 640), (x + 3, 560 + (k * 13) % 40), (x + 6, 640)], fill=HILL[2] if k % 2 else HILL[1], outline=INK)
    return im

def shell(d, x, y, ang, L=14):
    """날아오는 포탄(옆모습): 몸통 + 뾰족한 앞"""
    px.rocket2d(d, x, y, L, 5, ang, STEEL)

BG1 = valley(470)

# ---------------- 1) 0~5초: 레이더 빔이 포탄을 잡는다 ----------------
D1 = (40, 52)                    # rd_34를 옮길 양(트럭 바닥 ≈ y 490)
PATH1 = arc_pts((-30, 300), (420, 430), 210, 60)
LOCK = 2.0
def hook(t, zoom_in=False):
    im = BG1.copy(); ts = step(t)
    im = put(im, R34, *D1); d = ImageDraw.Draw(im); fx, fy = A(R34, "face", *D1)
    u = 0.12 + 0.55 * seg(ts, 0, 4.0) if t < 15 else 0.6
    sx, sy, sa = point_on(PATH1, u)
    # 빔(부채꼴, 디더): 잡기 전엔 하늘을 훑고, 잡은 뒤엔 포탄을 따라감
    if t < LOCK: ang = math.radians(-160 + 30 * math.sin(ts * 3.2))
    else: ang = math.atan2(sy - fy, sx - fx)
    wd = math.radians(9 if t >= LOCK else 14); L = 420
    m = Image.new("L", (W, H)); ImageDraw.Draw(m).polygon([(fx, fy), (fx + math.cos(ang - wd) * L, fy + math.sin(ang - wd) * L), (fx + math.cos(ang + wd) * L, fy + math.sin(ang + wd) * L)], fill=255)
    im = px.dither_mask(im, np.asarray(m) > 0, SEA[2] if t < LOCK else GOLD[0], 0.22 + 0.08 * ((int(t * 30) % 4) == 0)); d = ImageDraw.Draw(im)
    if not zoom_in:
        # 지나온 궤적(점선) + 잡은 뒤 거꾸로 늘어나는 점선
        dotted(d, PATH1, u, CREAM[0], 2, 4, t * 30)
        if t >= LOCK + 0.2:
            back = 1 - out_cubic(seg(t, LOCK + 0.2, 4.2))
            dotted(d, [point_on(PATH1, u * k / 30)[:2] for k in range(31)], 1.0 - back, GOLD[1], 3, 3, -t * 20)
        shell(d, sx, sy, sa)
        if LOCK <= t < LOCK + 0.15: star(d, sx, sy, 22, GOLD)
        if t >= LOCK:  # 잠금 표시 네모(30fps로 조여듦)
            r_ = int(14 + 10 * (1 - out_back(seg(t, LOCK, LOCK + 0.3), 2.5)))
            for a, b in (((-1, -1), (-1, 1)), ((1, -1), (1, 1))):
                for sy_ in (-1, 1):
                    d.line([sx + a[0] * r_, sy + sy_ * r_, sx + a[0] * (r_ - 6), sy + sy_ * r_], fill=GOLD[2]); d.line([sx + a[0] * r_, sy + sy_ * r_, sx + a[0] * r_, sy + sy_ * (r_ - 6)], fill=GOLD[2])
    return fg_sandbags(im)

def ov_hook(o, t):
    ts = step(t); y = int(-6 * (1 - out_back(seg(ts, 0.0, 0.3))))  # 0초부터 간판이 보임(질문+핵심 숫자)
    s = sign(o, [150, 18 + y, 346, 126 + y], "탐지 거리")
    n = 60; bx = big(o, (226, 82 + y), f"{n}", GOLD[1], scale=2)
    text(s, (bx[2] + 4, bx[3] - 26), "km", INK, px.FB11); text(s, (bx[2] + 4, bx[3] - 13), "넘게", INK, px.FB11)
    if t >= LOCK: chip(o, (14, 140), "포탄 포착", ramp=RED)
    if ts >= 2.6: chip(o, (14, 160), "대포병탐지레이더-II")
    if ts >= 3.4: chip(o, (14, 180), "2011~2017 국내 개발", ramp=STEEL)

# ---------------- 2) 5~15.8초: 옆에서 본 포물선 → 거꾸로 → 원점 ----------------
GY2 = 480
def profile_bg():
    im = px.canvas(SKY[0]); im = px.dither(im, [0, 0, W, GY2], SKY[1], 0.6); im = px.dither(im, [0, GY2 - 160, W, GY2], SKY[2], 0.25); d = ImageDraw.Draw(im)
    r = np.random.RandomState(9)
    for _ in range(50): d.point((r.randint(0, W), r.randint(0, 300)), fill=CREAM[0])
    far = [(0, GY2)] + [(x, GY2 - 70 - 18 * math.sin(x / 31.0) - 6 * math.sin(x / 7.0)) for x in range(0, W + 6, 6)] + [(W, GY2)]
    d.polygon(far, fill=SKY[2], outline=INK)
    # 왼쪽 능선(쏜 포를 가림) + 땅
    ridge = [(0, GY2)] + [(x, GY2 - 110 * math.exp(-((x - 120) / 55.0) ** 2) - 4 * math.sin(x / 5.0)) for x in range(0, 260, 4)] + [(260, GY2)]
    d.polygon(ridge, fill=HILL[1], outline=INK); im = px.dither(im, [0, GY2 - 110, 200, GY2], HILL[0], 0.3); d = ImageDraw.Draw(im)
    d.rectangle([0, GY2, W, H], fill=HILL[0]); d.line([0, GY2, W, GY2], fill=INK); im = px.dither(im, [0, GY2 + 1, W, H], HILL[1], 0.3)
    d = ImageDraw.Draw(im)
    for k in range(5): x = 10 + k * 75; d.ellipse([x, GY2 - 10, x + 24, GY2 + 2], fill=HILL[2], outline=INK)  # 덤불(소품)
    return im
BG2 = profile_bg()
GUN = (40, GY2)
def gun(im, x, y):
    """쏜 포(개략 실루엣): 포가 + 바퀴 + 위로 든 포신"""
    spr = sprite(60, 40, [([(4, 34), (20, 20), (44, 20), (56, 34)], STEEL), ([(26, 22), (52, 0), (56, 4), (32, 26)], STEEL), (("e", (14, 24, 30, 40)), (INK, NIGHT[1], NIGHT[2]))], sh=3)
    return paste(im, spr, x - 26, y - 40)
D2 = (195, GY2 - RSIDE[2]["gnd"][1] + 2)
PATH2 = arc_pts((GUN[0] + 26, GY2 - 38), (215, GY2 - 2), 330, 80)
SEEN = (0.30, 0.62)               # 레이더가 보는 구간(능선 위)
MEAS = [0.34, 0.42, 0.50, 0.58]   # 측정점(개략)
XHIT = 12.4
def profile(t):
    im = BG2.copy(); ts = step(t)
    im = gun(im, *GUN)
    # 능선 앞부분을 다시 그려 포를 가림
    d = ImageDraw.Draw(im)
    ridge = [(60, GY2)] + [(x, GY2 - 110 * math.exp(-((x - 120) / 55.0) ** 2) - 4 * math.sin(x / 5.0)) for x in range(60, 260, 4)] + [(260, GY2)]
    d.polygon(ridge, fill=HILL[1], outline=INK); im = px.dither_mask(im, _poly_mask(ridge), HILL[0], 0.3)
    im = put(im, RSIDE, *D2, dn=0.7); d = ImageDraw.Draw(im); fx, fy = A(RSIDE, "face", *D2)
    u = seg(ts, 5.0, 7.4) * 0.66
    dotted(d, PATH2, min(u, 0.66), CREAM[0], 2, 4, t * 30)
    if t < 15.8:
        sx, sy, sa = point_on(PATH2, min(u, 0.66)); shell(d, sx, sy, sa, 12)
    # 측정: 레이더 → 점마다 빔 선 + 점 찍기(12fps 순서)
    for i, mu in enumerate(MEAS):
        tt = 7.8 + i * 0.55
        if ts >= tt:
            x, y, _ = point_on(PATH2, mu)
            if ts < tt + 0.35: d.line([fx, fy, x, y], fill=GOLD[1])
            d.rectangle([x - 3, y - 3, x + 3, y + 3], fill=GOLD[1], outline=INK); text(d, (x + 6, y - 14), str(i + 1), GOLD[2], px.FB11)
    # 거꾸로: 첫 측정점에서 포까지 점선이 자람
    if ts >= 10.4:
        g = out_cubic(seg(ts, 10.4, 12.2)); a = MEAS[0]
        dotted(d, [point_on(PATH2, a * (1 - k / 40))[:2] for k in range(41)], g, GOLD[1], 4, 3, -t * 24)
    if ts >= XHIT:  # 원점 표시(쾅: 크게 → 제자리)
        k = out_back(seg(ts, XHIT, XHIT + 0.25), 3.0); r_ = int(30 - 14 * k); sq = 0.7 if XHIT <= ts < XHIT + 0.17 else 1.0
        x, y = GUN[0], GUN[1] - 22
        for w_, c in ((5, INK), (3, RED[1])):
            d.line([x - r_, y - r_ * sq, x + r_, y + r_ * sq], fill=c, width=w_); d.line([x - r_, y + r_ * sq, x + r_, y - r_ * sq], fill=c, width=w_)
        if XHIT <= t < XHIT + 0.15: star(d, x, y, 34, RED)
        draw_parts(d, HITP, t, RED)
    if ts >= 13.4:  # 좌표 자동 전송: 레이더 → 오른쪽 아군 포병(화면 밖)으로 신호 칸이 흐름(30fps)
        for k in range(4):
            q = ((t - 13.4) * 1.4 + k * 0.25) % 1.0; x = fx + 40 + q * (W - fx - 40); y = fy - 60 - 40 * math.sin(q * math.pi)
            d.rectangle([x - 4, y - 3, x + 4, y + 3], fill=GOLD[2], outline=INK)
    if ts >= 7.8:
        d = ImageDraw.Draw(im); leader(d, [fx - 2, fy, 300, 380]); tag(im, (300, 366), "레이더", anchor="l" if False else "r")
    if ts >= 12.8: d = ImageDraw.Draw(im); leader(d, [GUN[0] + 4, GUN[1] - 30, 70, 330]); tag(im, (56, 314), "쏜 곳(원점)")
    return im
HITP = burst(11, XHIT, 22, GUN[0], GUN[1] - 22, 110, -90, 80, 160, 0.8)
def _poly_mask(pts):
    m = Image.new("L", (W, H)); ImageDraw.Draw(m).polygon(pts, fill=255); return np.asarray(m) > 0

def ov_profile(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 5.0, 5.4)))
    s = sign(o, [196, 18 + y, 346, 118 + y], "쏜 곳은?")
    if ts < XHIT: big(o, (271, 76 + y), "?", GOLD[1] if ts >= 10.4 else CREAM[0], scale=3)
    else: big(o, (271, 76 + y), "찾음", GOLD[1], scale=2)
    if ts >= 7.8: chip(o, (14, 140), "날아오는 길을 잰다")
    if ts >= 10.4: chip(o, (14, 160), "궤도 역추적", ramp=RED)
    if ts >= 13.6: chip(o, (W - 14, 140), "좌표 → 아군 포병 자동 전송", anchor="r")

# ---------------- 3) 15.8~25.6초: 레이더 판으로 줌 → 판 단면(송수신 모듈) ----------------
ZIN = (15.8, 17.6)
def section(t):
    im = px.canvas(NIGHT[0]); im = px.dither(im, [0, 0, W, H], NIGHT[1], 0.35); d = ImageDraw.Draw(im); ts = step(t)
    for x in range(0, W, 24): d.line([x, 0, x, 440], fill=NIGHT[1])   # 뒤 격자(배경)
    # 판 단면(아래): 겉판 + 모듈 8칸 + 뒤 기판 + 받침
    py = 470; N = 8; sp = 40; x0 = 180 - sp * (N - 1) / 2
    panel(d, [10, py + 30, 350, py + 70], (INK, DECKR[0], DECKR[1]), bevel=2)
    panel(d, [10, py + 70, 350, py + 96], OLIVE, bevel=2)
    for x in (40, 320): panel(d, [x - 8, py + 96, x + 8, 640], STEEL, bevel=1)  # 받침 기둥(전경까지 이어짐)
    for i in range(N):
        x = x0 + i * sp; panel(d, [x - 15, py, x + 15, py + 30], GOLD if i % 2 == 0 else (GOLD[0], GOLD[1], GOLD[2]), bevel=1)
        d.rectangle([x - 6, py + 8, x + 6, py + 20], fill=INK); d.point((x - 4, py + 10), fill=GOLD[2])
    for x in (16, 344): screw(d, x, py + 40); screw(d, x, py + 84)
    # 빔 방향(각): 18.4초까진 위, 21.6초부터 좌우로 바뀜(12fps)
    if ts < 21.6: th = 0.0
    else: th = math.radians(32) * math.sin((ts - 21.6) * 1.7)
    c = 150.0; per = 0.55
    dl = [i * sp * math.sin(th) / c for i in range(N)]; mn = min(dl); dl = [x - mn for x in dl]
    if ts >= 17.9:
        for p in range(8):
            tb = 17.9 + p * per
            for i in range(N):
                r_ = c * (t - tb - dl[i])
                if 4 < r_ < 300:
                    x = x0 + i * sp; col = SEA[2] if r_ < 150 else SEA[1]
                    d.arc([x - r_, py - r_, x + r_, py + r_], 180, 360, fill=col)
        # 전파 방향 화살표(빔 중심 방향)
        L = 170; ax, ay = 180 + math.sin(th) * L, py - math.cos(th) * L
        d.line([180, py - 6, ax, ay], fill=INK, width=5); d.line([180, py - 6, ax, ay], fill=GOLD[1], width=3)
        hx = [(ax + math.sin(th) * 12, ay - math.cos(th) * 12), (ax + math.cos(th) * 8, ay + math.sin(th) * 8), (ax - math.cos(th) * 8, ay - math.sin(th) * 8)]
        d.polygon(hx, fill=GOLD[1], outline=INK)
    if ts >= 18.6:
        leader(d, [x0 + sp * 6, py + 4, 300, 420]); tag(im, (300, 404), "송수신 모듈", anchor="r")
    if ts >= 19.2: d = ImageDraw.Draw(im); leader(d, [100, py + 50, 60, 560]); tag(im, (40, 556), "판은 고정")
    return im

def ov_section(o, t):
    ts = step(t)
    if ts >= ZIN[0]:
        y = int(-150 + 150 * out_back(seg(ts, ZIN[0], ZIN[0] + 0.4)))
        s = sign(o, [14, 18 + y, 210, 92 + y], "비결은 판")
        text(s, (112, 54 + y), "능동위상배열", INK, px.FB11, "mt")
    if ts >= 21.6:  # 빔 방향 게이지(바늘)
        y = int(-150 + 150 * out_back(seg(ts, 21.6, 22.0)))
        s = sign(o, [222, 18 + y, 346, 118 + y], "전파 방향")
        th = math.radians(32) * math.sin((ts - 21.6) * 1.7); cx, cy = 284, 104 + y
        s.pieslice([cx - 40, cy - 40, cx + 40, cy + 40], 200, 340, fill=CREAM[0], outline=INK)
        for a in range(210, 340, 20): aa = math.radians(a); s.line([cx + math.cos(aa) * 30, cy + math.sin(aa) * 30, cx + math.cos(aa) * 38, cy + math.sin(aa) * 38], fill=INK)
        aa = math.radians(-90) + th; s.line([cx, cy, cx + math.cos(aa) * 34, cy + math.sin(aa) * 34], fill=RED[1], width=3); s.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=INK)
    if ts >= 19.0: chip(o, (14, 104), "판을 돌리지 않고 훑는다", ramp=STEEL)

# ---------------- 4) 25.6~34초: 탐지거리 비교 ----------------
BG4 = valley(500, seed=7)
def compare(t):
    im = BG4.copy(); ts = step(t)
    im = put(im, RSIDE, 190, 500 - RSIDE[2]["gnd"][1] + 2, dn=0.7); d = ImageDraw.Draw(im)
    # 거리 게이지판(중경 위 큰 판): 눈금 0~70km, 막대 2개
    bx0, bx1, by0, by1 = 14, 346, 170, 352; panel(d, [bx0 + 3, by0 + 3, bx1 + 3, by1 + 3], (INK, INK, INK), ink=False)
    panel(d, [bx0, by0, bx1, by1], STEEL, bevel=2); panel(d, [bx0 + 5, by0 + 5, bx1 - 5, by1 - 5], (INK, NIGHT[1], NIGHT[2]), bevel=1)
    for sx, sy in ((bx0 + 8, by0 + 8), (bx1 - 8, by0 + 8), (bx0 + 8, by1 - 8), (bx1 - 8, by1 - 8)): screw(d, sx, sy)
    X0, K = 40, 4.0  # 1km = 4px
    for km in range(0, 71, 10):
        x = X0 + km * K; d.line([x, by1 - 38, x, by1 - 30], fill=CREAM[0]); text(d, (x, by1 - 26), str(km), CREAM[0], px.FB11, "mt")
    a = out_back(seg(ts, 26.0, 27.2), 1.4); b = out_back(seg(ts, 28.8, 30.2), 1.4)
    text(d, (X0, by0 + 16), "아서-K(수입)", CREAM[1], px.FB11)
    if a > 0: panel(d, [X0, by0 + 34, X0 + max(4, 40 * K * a), by0 + 58], STEEL, bevel=1)
    text(d, (X0, by0 + 72), "대포병탐지레이더-II", GOLD[2], px.FB11)
    if b > 0:
        xe = X0 + max(4, 60 * K * b); panel(d, [X0, by0 + 90, xe, by0 + 114], GOLD, bevel=1)
        if ts >= 30.2: d.polygon([(xe + 2, by0 + 88), (xe + 16, by0 + 102), (xe + 2, by0 + 116)], fill=GOLD[1], outline=INK)  # 그 너머(넘게)
        if 30.2 <= t < 30.35: star(d, xe, by0 + 102, 24, GOLD)
    return fg_sandbags(im)

def ov_compare(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 25.6, 26.0)))
    s = sign(o, [70, 18 + y, 290, 140 + y], "탐지 거리 비교")
    if ts < 28.8:
        n = 40 if ts >= 27.2 else int(40 * seg(ts, 26.0, 27.2)); bx = big(o, (170, 90 + y), f"{n}", CREAM[0] if n else CREAM[0], scale=2)
        text(s, (bx[2] + 4, bx[3] - 14), "km", INK, px.FB11); text(s, (bx[0] - 4, bx[3] - 14), "약", INK, px.FB11, "ra")
    else:
        n = 60 if ts >= 30.2 else 40 + int(20 * seg(ts, 28.8, 30.2)); bx = big(o, (170, 90 + y), f"{n}", GOLD[1], scale=2)
        text(s, (bx[2] + 4, bx[3] - 26), "km", INK, px.FB11); text(s, (bx[2] + 4, bx[3] - 13), "넘게", INK, px.FB11)
    if ts >= 30.4: chip(o, (W - 14, 362), "2018년 첫 전력화", anchor="r")
    if ts >= 31.4:
        u = out_back(seg(ts, 31.4, 31.9)); yy = int(536 + 60 * (1 - u))
        s2 = sign(o, [14, yy, 346, yy + 40], None, chains=False); text(s2, (180, yy + 13), "약 40km  →  60km 넘게", INK, px.FB11, "mt")

# ---------------- 타임라인 ----------------
CAPS = [(0, 2.6, "날아온 포탄으로 쏜 포를 찾는다?", "포탄"), (2.6, 5.0, "대포병탐지레이더-II, 2017년 국내 개발", "2017년"),
        (5.0, 7.6, "포탄은 포물선을 그리며 날아온다", "포물선"), (7.6, 10.4, "레이더가 날아오는 길을 잰다", "잰다"),
        (10.4, 13.4, "그 궤도를 거꾸로 따라가면", "거꾸로"), (13.4, 15.8, "쏜 곳 좌표를 아군 포병에 자동 전송", "자동"),
        (15.8, 18.4, "비결은 평평한 판, 능동위상배열", "능동위상배열"), (18.4, 21.6, "작은 송수신 모듈이 판 가득", "송수신 모듈"),
        (21.6, 25.6, "판은 그대로, 전파 방향만 바꾼다", "방향만"), (25.6, 28.8, "전에 쓰던 수입 레이더는 약 40km", "40km"),
        (28.8, 31.4, "이건 60km 넘게, 2018년 첫 전력화", "60km"), (31.4, T, "포탄이 날아온 길이 곧 쏜 곳이다", "쏜 곳")]
SHAKES = [(LOCK, 3), (XHIT, 3), (30.2, 2)]
SFX = [(0.0, "whoosh_soft"), (0.05, "pop_low")] + [(0.1 + i * 0.15, "tick") for i in range(6)] + [(0.4, "radar_ping"), (1.2, "radar_ping")] + \
      [(LOCK, "lock_beep"), (LOCK, "hit_crunch"), (2.6, "blip"), (3.4, "blip_soft"), (4.8, "whoosh_soft"), (5.0, "pop_low"), (5.2, "whoosh_rise")] + \
      [(7.8 + i * 0.55, "blip") for i in range(4)] + [(10.4, "whoosh_soft"), (11.0, "radar_ping"), (XHIT, "hit_crunch"), (XHIT + 0.02, "boom"), (13.6, "pop_8bit")] + \
      [(13.8 + i * 0.35, "blip_soft") for i in range(5)] + [(15.8, "whoosh_rise"), (17.6, "zap"), (17.9, "pop_low")] + \
      [(17.9 + p * 0.55, "radar_ping") for p in range(0, 14, 2)] + [(18.6, "pop_8bit"), (19.2, "clank"), (21.6, "pop_low")] + \
      [(25.4, "whoosh_soft"), (25.6, "pop_low")] + [(26.0 + i * 0.12, "tick") for i in range(10)] + [(27.2, "clank")] + \
      [(28.8 + i * 0.1, "tick") for i in range(14)] + [(30.2, "coin_get"), (30.4, "blip"), (31.4, "pop_low"), (31.9, "jingle_up")]
SILENT = [(LOCK - 0.2, LOCK), (XHIT - 0.2, XHIT), (30.0, 30.2)]

def scene_at(t):
    if t < 5.0:
        z = 1.0 + 0.10 * in_out(seg(t, 0, 5.0)); return hook(t), 170, 330 - 20 * in_out(seg(t, 0, 5.0)), z, ov_hook
    if t < 15.8:
        z = 1.12 - 0.12 * out_cubic(seg(t, 5.0, 6.0)) + 0.06 * in_out(seg(t, 10.4, 12.4)) - 0.06 * in_out(seg(t, 13.4, 15.0))
        cx = 180 - 30 * in_out(seg(t, 10.4, 12.4)) + 30 * in_out(seg(t, 13.4, 15.0)); return profile(t), cx, 330, z, ov_profile
    if t < ZIN[1]:  # 레이더 판으로 파고듦(연속 줌)
        u = in_cubic(seg(t, ZIN[0], ZIN[1])); fx, fy = A(R34, "face", *D1)
        return hook(t, True), 180 + (fx - 180) * u, 320 + (fy - 320) * u, 1.0 + 6.0 * u, ov_section
    if t < 25.6:
        z = 1 + 1.2 * (1 - out_cubic(seg(t, ZIN[1], ZIN[1] + 0.8))) + 0.04 * seg(t, 19.0, 25.6); return section(t), 180, 360, z, ov_section
    z = 1.06 - 0.06 * out_cubic(seg(t, 25.6, 26.6)) + 0.04 * in_out(seg(t, 31.0, T)); return compare(t), 180, 320, z, ov_compare

def overlay(out, t, fn):
    """간판·칩: 카메라 줌·흔들림과 무관하게 화면에 고정(줌으로 글자가 잘리지 않게)"""
    h = Image.new("RGB", (W, H), (255, 0, 255)); fn(h, t)
    key = (np.asarray(h) == (255, 0, 255)).all(-1); O = np.asarray(out).copy(); U = np.asarray(px.up(h))
    K = np.repeat(np.repeat(~key, S, 0), S, 1); O[K] = U[K]; return Image.fromarray(O)

BOUNDS = [(4.7, 5.0), (15.5, 15.8), (17.3, 17.6), (25.3, 25.6)]
def frame(t):
    im, cx, cy, z, ov = scene_at(t); out = px.cam(im, cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: nim, ncx, ncy, nz, _ = scene_at(b + 0.001); out = px.dissolve(out, px.cam(nim, ncx, ncy, nz), seg(t, a, b))
    out = px.shake(out, t, SHAKES); out = overlay(out, t, ov); return px.hud(out, t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD107", SFX, SILENT, only=[0, 2.1, 5, 9.6, 12.5, 14.5, 17.0, 20, 24, 27.5, 33.9])
    else: px.render_video(frame, T, OUT, "MD107", SFX, SILENT, bgm="stealth2"); print("done")
