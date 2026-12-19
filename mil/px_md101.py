"""MD101 극초음속이란 (픽셀 v2, 35초) → out/MD101/MD101.mp4 + contact.png
사용: python mil/px_md101.py [--preview]   (먼저 assets_px_hyper.py로 hx_34·hx_side를 out/MD101/3d에 렌더)
흐름: 0초부터 날아드는 시험기 + 간판(마하 5) → 마하 1→5 카운터, 충격파 각이 좁아짐(원리) → 코끝으로 줌인 단면:
공기 분자가 눌려 달아오르고 쪼개져 플라스마 → 전파가 막혀 교신이 끊김 → 2004년 X-43A(B-52에서 떨어져 로켓 가속, 마하 9.6) → 대비 숫자.
사실은 NASA·서울신문·Al Jazeera(로이터)·기네스·CU Boulder·Scientific American 원문 2곳 이상 확인된 것만.
카메라·입자 30fps, 오브젝트 12fps 스텝. 공통 부품(px.py)은 다른 세션이 동시에 고치고 있어 이 편 전용 부품은 여기 둔다."""
import math, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px
from px import (W, H, INK, NIGHT, STEEL, CREAM, GOLD, SEA, HAZE, DECKR, GLASSR, HOT, panel, screw, text, big, sign, tag, leader,
                seg, out_back, in_out, out_cubic, in_cubic, step, clamp, chip, dotted, arc_pts, point_on, burst, draw_parts,
                smoke, star, oval_shadow)
FPS, T = 30, 35.0
SRC, OUT = "out/MD101/3d", "out/MD101"
SPACE = (INK, (14, 18, 30), (26, 34, 52))         # 성층권 밤하늘
PLASMA = ((90, 60, 120), (170, 120, 210), (236, 214, 250))  # 전기 띤 기체(보라)
RAMPS = [((170, 173, 178), STEEL), ((236, 236, 232), CREAM), ((111, 114, 117), (INK, DECKR[0], DECKR[1])), ((63, 63, 66), (INK, INK, DECKR[0]))]

def shot(n):
    t, sh = px.toon(Image.open(f"{SRC}/{n}_lit.png"), Image.open(f"{SRC}/{n}_alb.png"), RAMPS)
    return t, json.load(open(f"{SRC}/{n}_anchors.json"))
HX, HS = shot("hx_34"), shot("hx_side")
def A(s, k, dx=0, dy=0): x, y = s[1][k]; return (x + dx, y + dy)
def paste(im, s, dx, dy): im.paste(s[0], (int(dx), int(dy)), s[0]); return im
def small(s, k):
    t = s[0]; t2 = t.resize((t.width // k, t.height // k), Image.NEAREST); return (t2, {a: (x // k, y // k) for a, (x, y) in s[1].items()})
HXS = small(HX, 3)

# ---------------- 배경: 높은 하늘 + 지구 가장자리 + 구름층 ----------------
_YS, _XS = np.mgrid[0:H, 0:W]
def sky(limb=470, seed=3, stars=90):
    im = px.canvas(SPACE[0]); im = px.dither(im, [0, 0, W, limb], SPACE[1], 0.5); im = px.dither(im, [0, limb - 150, W, limb], SPACE[1], 0.9)
    im = px.dither(im, [0, limb - 60, W, limb], SPACE[2], 0.45); d = ImageDraw.Draw(im); r = np.random.RandomState(seed)
    for _ in range(stars):
        x, y = r.randint(0, W), r.randint(0, limb - 40); c = CREAM[2] if r.rand() < 0.2 else CREAM[0]; d.point((x, y), fill=c)
        if r.rand() < 0.08: d.point((x + 1, y), fill=c); d.point((x - 1, y), fill=c); d.point((x, y + 1), fill=c); d.point((x, y - 1), fill=c)
    R_ = 1500; cy = limb + R_; earth = (_XS - W / 2) ** 2 + (_YS - cy) ** 2 < R_ * R_
    a = np.asarray(im).copy(); a[earth] = SEA[1]; im = Image.fromarray(a)
    rim = earth & ~((_XS - W / 2) ** 2 + (_YS - cy - 3) ** 2 < R_ * R_); a = np.asarray(im).copy(); a[rim] = GOLD[0]; im = Image.fromarray(a)
    glow = ((_XS - W / 2) ** 2 + (_YS - cy) ** 2 < (R_ + 10) ** 2) & ~earth; im = px.dither_mask(im, glow, SEA[2], 0.5)
    im = px.dither_mask(im, earth & (_YS > limb + 30), SEA[0], 0.5); d = ImageDraw.Draw(im)
    for k in range(7):  # 아래 구름층(멀리)
        y = limb + 22 + k * k * 5
        for x in range(-20, W + 40, 34 + k * 8): d.ellipse([x + (k % 2) * 17, y, x + 30 + k * 10 + (k % 2) * 17, y + 5 + k], fill=HAZE[0])
    return im

def cloud(d, x, y, w, ramp=HAZE):
    """3단 명암 구름 덩어리: 외곽선 → 그림자 → 기본 → 하이라이트"""
    bl = [(x + w * a, y + w * b, w * c) for a, b, c in ((0, 0.1, 0.32), (0.3, -0.1, 0.4), (0.65, 0.05, 0.34), (0.95, 0.15, 0.26), (0.45, 0.2, 0.36))]
    for cx, cy, r in bl: d.ellipse([cx - r - 1, cy - r - 1, cx + r + 1, cy + r + 1], fill=INK)
    for cx, cy, r in bl: d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=ramp[0])
    for cx, cy, r in bl: d.ellipse([cx - r, cy - r - 2, cx + r - 2, cy + r - 5], fill=ramp[1])
    for cx, cy, r in bl[:3]: d.ellipse([cx - r * 0.6, cy - r * 0.8, cx + r * 0.2, cy - r * 0.2], fill=ramp[2])

def clouds_fg(im, t, speed=520, y0=560):
    """전경: 화면 아래를 크게 잘린 구름이 빠르게 지나감(30fps)"""
    d = ImageDraw.Draw(im)
    for k, (w, dy) in enumerate(((150, 20), (110, -10), (180, 34))):
        x = W + 60 - ((t * speed + k * 300) % (W + 420)); cloud(d, x, y0 + dy, w)
    return im

def speedlines(d, t, n=9, y0=150, y1=520, v=900, c=SPACE[2]):
    r = np.random.RandomState(7)
    for k in range(n):
        y = r.randint(y0, y1); L = r.randint(20, 60); x = W - ((t * v * (0.6 + r.rand()) + r.randint(0, W)) % (W + 80))
        d.line([x, y, x + L, y], fill=c)

def shock(im, nx, ny, M, L=320, tail=None):
    """코끝에서 뒤로 퍼지는 충격파(마하 원뿔) 두 줄: 반각 = asin(1/M). 줄 안쪽은 눌린 공기(디더)"""
    a = math.asin(1 / max(1.0, M)); ux, uy = -math.cos(a), math.sin(a)
    p1 = (nx + ux * L, ny - uy * L); p2 = (nx + ux * L, ny + uy * L)
    m = Image.new("L", (W, H)); ImageDraw.Draw(m).polygon([(nx, ny), p1, p2], fill=255); mm = np.asarray(m) > 0
    im = px.dither_mask(im, mm, SPACE[2], 0.35); d = ImageDraw.Draw(im)
    for p in (p1, p2):
        d.line([(nx, ny), p], fill=CREAM[2], width=2); d.line([(nx - 3, ny), (p[0] - 3, p[1])], fill=CREAM[0], width=1)
    return im

def heat(im, x, y, r, k, t):
    """코끝 열: 겹친 디더 원(바깥 짙은 금색 → 안쪽 흰색). k=0~1 세기, 30fps로 일렁임"""
    if k <= 0: return im
    j = 1 + 0.08 * math.sin(t * 40)
    for rr, c, dn in ((r * 1.0, GOLD[0], 0.5), (r * 0.65, GOLD[1], 0.65), (r * 0.35, GOLD[2], 0.8)):
        rr *= j * (0.5 + 0.5 * k); im = px.dither_mask(im, (_XS - x) ** 2 + (_YS - y) ** 2 < rr * rr, c, dn * k)
    return im

def thermo(im, x, y, h, u, label="온도"):
    """온도계 명판: 금속 틀 + 유리관 + 차오르는 수은(3단) + 눈금"""
    d = ImageDraw.Draw(im); d.rectangle([x + 3, y + 3, x + 33, y + h + 3], fill=INK); panel(d, [x, y, x + 30, y + h], STEEL, bevel=2)
    screw(d, x + 5, y + 5); screw(d, x + 25, y + 5); d.rectangle([x + 11, y + 14, x + 19, y + h - 20], fill=INK)
    lv = int((h - 40) * clamp(u)); d.rectangle([x + 12, y + h - 20 - lv, x + 18, y + h - 20], fill=GOLD[1]); d.line([x + 13, y + h - 20 - lv, x + 13, y + h - 20], fill=GOLD[2])
    d.ellipse([x + 7, y + h - 24, x + 23, y + h - 8], fill=GOLD[1], outline=INK); d.point((x + 11, y + h - 20), fill=GOLD[2])
    for k in range(6): yy = y + 16 + k * (h - 40) // 5; d.line([x + 21, yy, x + 25, yy], fill=INK)
    text(d, (x + 15, y + h + 6), label, CREAM[1], px.FB11, "mt")

def bars(im, x, y, n, label="교신"):
    d = ImageDraw.Draw(im); d.rectangle([x + 3, y + 3, x + 73, y + 47], fill=INK); panel(d, [x, y, x + 70, y + 44], STEEL, bevel=2)
    d.rectangle([x + 6, y + 6, x + 64, y + 38], fill=INK)
    for k in range(4):
        hh = 6 + k * 6; c = GOLD[1] if k < n else NIGHT[1]; d.rectangle([x + 10 + k * 13, y + 34 - hh, x + 18 + k * 13, y + 34], fill=c)
        if k < n: d.line([x + 10 + k * 13, y + 34 - hh, x + 18 + k * 13, y + 34 - hh], fill=GOLD[2])
    text(d, (x + 35, y + 48), label, CREAM[1], px.FB11, "mt")

def dish(d, x, y, t):
    """전경 지상 안테나(크게 잘림): 받침 + 접시 + 급전부"""
    d.polygon([(x - 50, H), (x - 10, y + 40), (x + 10, y + 40), (x + 50, H)], fill=DECKR[0], outline=INK); d.line([(x - 8, y + 42), (x - 44, H)], fill=DECKR[2])
    d.ellipse([x - 110, y - 70, x + 70, y + 60], fill=INK); d.chord([x - 106, y - 66, x + 66, y + 56], 200, 380, fill=HAZE[1]); d.chord([x - 106, y - 66, x + 66, y + 56], 20, 200, fill=HAZE[0])
    d.arc([x - 96, y - 56, x + 40, y + 40], 200, 290, fill=HAZE[2], width=3)
    d.line([(x - 20, y - 4), (x + 40, y - 70)], fill=STEEL[1], width=3); d.rectangle([x + 36, y - 78, x + 48, y - 66], fill=GOLD[1] if int(t * 6) % 2 else GOLD[0], outline=INK)

def b52(d, x, y):
    """전경: 화면 위를 크게 잘린 대형 폭격기(외형 단순화) 날개·엔진·동체"""
    d.polygon([(x - 400, y - 30), (x + 420, y - 46), (x + 440, y - 24), (x - 400, y + 4)], fill=HAZE[1], outline=INK)  # 동체
    d.line([(x - 400, y - 26), (x + 420, y - 42)], fill=HAZE[2], width=2); d.line([(x - 400, y + 1), (x + 436, y - 26)], fill=HAZE[0], width=3)
    d.polygon([(x - 30, y - 10), (x + 120, y - 14), (x - 120, y + 110), (x - 260, y + 112)], fill=HAZE[0], outline=INK)  # 앞쪽으로 뻗은 날개
    d.line([(x + 110, y - 12), (x - 130, y + 106)], fill=HAZE[1], width=2)
    for k, (ex, ey) in enumerate(((x + 40, y + 24), (x - 70, y + 76))):
        for s in (0, 16):
            d.rounded_rectangle([ex - 34 + s, ey - 6 + s // 3, ex + 24 + s, ey + 6 + s // 3], radius=5, fill=DECKR[1], outline=INK)
            d.ellipse([ex + 18 + s, ey - 5 + s // 3, ex + 26 + s, ey + 5 + s // 3], fill=INK)
    d.rectangle([x + 4, y + 2, x + 12, y + 30], fill=DECKR[0], outline=INK)  # 날개 밑 걸이(파일런)

def stack(d, x, y, ang, burn=0.0, t=0.0, L=130, D=14):
    """부스터 로켓(흰 몸통 + 삼각 날개) 앞에 시험기를 단 묶음, 회전각 ang"""
    ca, sa = math.cos(ang), math.sin(ang); P = lambda a, b: (x + a * ca - b * sa, y + a * sa + b * ca); r = D / 2
    if burn > 0:
        fl = L * (0.35 + 0.15 * math.sin(t * 50)) * burn
        d.polygon([P(-L / 2, -r), P(-L / 2 - fl, 0), P(-L / 2, r)], fill=GOLD[1]); d.polygon([P(-L / 2, -r * 0.5), P(-L / 2 - fl * 0.55, 0), P(-L / 2, r * 0.5)], fill=GOLD[2])
    d.polygon([P(-L / 2, -r), P(L / 2, -r), P(L / 2, r), P(-L / 2, r)], fill=CREAM[1], outline=INK); d.line([P(-L / 2 + 2, -r + 2), P(L / 2 - 2, -r + 2)], fill=CREAM[2])
    d.line([P(-L / 2 + 2, r - 2), P(L / 2 - 2, r - 2)], fill=CREAM[0], width=2)
    d.polygon([P(-L * 0.1, r), P(L * 0.12, r), P(-L * 0.28, r + 16)], fill=CREAM[0], outline=INK)  # 삼각 날개
    d.polygon([P(-L / 2, -r), P(-L / 2 - 6, -r - 9), P(-L / 2 + 8, -r)], fill=DECKR[1], outline=INK)
    d.polygon([P(L / 2, -r + 2), P(L / 2 + 44, 0), P(L / 2, r)], fill=DECKR[1], outline=INK); d.line([P(L / 2 + 2, -r + 3), P(L / 2 + 40, -1)], fill=STEEL[2])  # 시험기
    d.polygon([P(L / 2 + 4, -r + 2), P(L / 2 + 14, -r - 6), P(L / 2 + 18, -r + 2)], fill=DECKR[0], outline=INK)
    return P(L / 2 + 44, 0), P(-L / 2, 0)

def counter_plate(im, box, title, val, fmt="{:.1f}", unit=None):
    s = sign(im, box, title); x0, y0, x1, y1 = box
    bx = big(im, ((x0 + x1) // 2 - (12 if unit else 0), (y0 + y1) // 2 + 8), fmt.format(val), GOLD[1], scale=2)
    if unit: text(s, (bx[2] + 4, bx[3] - 14), unit, INK, px.FB11)
    return s

# ---------------- 1) 0초부터 날아드는 시험기 + 간판 ----------------
BG1 = sky(480, 3)
def hook(t):
    im = BG1.copy(); d = ImageDraw.Draw(im); ts = step(t)
    speedlines(d, t, 12, 180, 470)
    vx = int(-150 + 150 * out_cubic(seg(ts, 0.0, 1.4)) + 14 * seg(ts, 1.4, 5.0)); vy = int(40 + 2 * math.sin(ts * 5))
    nose = A(HX, "nose", vx, vy); M = 1 + 4.0 * out_cubic(seg(t, 0.2, 1.8))
    im = shock(im, nose[0], nose[1], max(M, 2.2), 260); im = paste(im, HX, vx, vy); im = heat(im, nose[0], nose[1], 22, seg(t, 0.8, 2.0), t)
    im = clouds_fg(im, t); d = ImageDraw.Draw(im)
    y = int(-18 + 18 * out_back(seg(ts, 0.0, 0.34)))
    s = sign(im, [26, 30 + y, 334, 168 + y], "음속의 몇 배부터 '극초음속'?")
    text(s, (66, 82 + y), "마하", INK, px.FB22, "mm"); bx = big(im, (176, 96 + y), f"{M:.1f}" if t < 1.8 else "5", GOLD[1], scale=3)
    if t >= 1.8: text(s, (bx[2] + 6, bx[3] - 16), "이상", INK, px.FB11)
    if t > 2.4: text(s, (180, 146 + y), "공기가 플라스마로 변하는 속도", INK, px.FB11, "mt")
    if t >= 3.0: d = ImageDraw.Draw(im); leader(d, [nose[0] - 8, nose[1] + 10, nose[0] - 40, nose[1] + 60]); tag(im, (nose[0] - 40, nose[1] + 60), "코끝 열", anchor="r")
    return im

# ---------------- 2) 마하 1 → 5: 충격파 각이 좁아진다 ----------------
BG2 = sky(500, 5, 70)
def ladder(im, x, y, h, M):
    """속도 사다리 명판: 아음속·초음속·극초음속 칸 + 마하 눈금 + 움직이는 화살표"""
    d = ImageDraw.Draw(im); d.rectangle([x + 3, y + 3, x + 87, y + h + 3], fill=INK); panel(d, [x, y, x + 84, y + h], STEEL, bevel=2)
    for sx, sy in ((x + 5, y + 5), (x + 79, y + 5), (x + 5, y + h - 5), (x + 79, y + h - 5)): screw(d, sx, sy)
    top, bot = y + 14, y + h - 14; mm = lambda m: bot - (bot - top) * clamp(m / 7)
    for a, b, rp, nm in ((0, 1, NIGHT, "아음속"), (1, 5, SEA, "초음속"), (5, 7, GOLD, "극초음속")):
        panel(d, [x + 10, int(mm(b)), x + 44, int(mm(a))], rp, bevel=1)
        text(d, (x + 47, int((mm(a) + mm(b)) / 2) - 6), nm if nm != "극초음속" else "극초", CREAM[2] if rp is GOLD else CREAM[1], px.F11)
    for m in (1, 5): d.line([x + 8, mm(m), x + 46, mm(m)], fill=INK, width=2); text(d, (x + 27, mm(m) - 13), f"{m}", INK if m == 5 else CREAM[2], px.FB11, "mt")
    yy = mm(M); d.polygon([(x + 6, yy), (x - 8, yy - 7), (x - 8, yy + 7)], fill=GOLD[2], outline=INK)

def principle(t):
    im = BG2.copy(); d = ImageDraw.Draw(im); ts = step(t)
    M = 1 + 4.0 * in_out(seg(t, 5.6, 9.6)); speedlines(d, t, int(4 + M * 3), 160, 480, 300 + M * 160)
    vy = int(30 + 2 * math.sin(ts * 5)); dx = -38
    nose = A(HS, "nose", dx, vy); im = shock(im, nose[0], nose[1], max(M, 1.3), 380); im = paste(im, HS, dx, vy)
    im = heat(im, nose[0], nose[1], 18, seg(t, 8.6, 10.0), t); im = clouds_fg(im, t, 200 + M * 90)
    ladder(im, 268, 380, 170, M)
    y = int(-150 + 150 * out_back(seg(ts, 5.0, 5.4)))
    s = sign(im, [20, 26 + y, 250, 146 + y], "속도"); text(s, (62, 80 + y), "마하", INK, px.FB22, "mm")
    big(im, (150, 92 + y), f"{M:.1f}", GOLD[1], scale=3)
    kmh = 1220 * M; lab = "시속 약 1,220km" if M < 1.05 else "시속 약 6,100km" if M > 4.95 else f"시속 약 {int(round(kmh, -1)):,}km"
    chip(im, (135, 130 + y), lab, anchor="m")
    d = ImageDraw.Draw(im); a = math.asin(1 / M); p = (nose[0] - math.cos(a) * 120, nose[1] - math.sin(a) * 120)
    leader(d, [int(p[0]), int(p[1]), int(p[0]) - 10, 200]); tag(im, (int(p[0]) - 10, 184), "충격파", anchor="r")
    if t >= 9.6:
        u = out_back(seg(ts, 9.6, 10.0)); d = ImageDraw.Draw(im); r = int(18 + 10 * (1 - u))
        for sx in (-1, 1):
            for sy in (-1, 1): cx, cy = nose[0] + sx * r, nose[1] + sy * r; d.line([cx, cy, cx - sx * 6, cy], fill=GOLD[2], width=2); d.line([cx, cy, cx, cy - sy * 6], fill=GOLD[2], width=2)
    return im

# ---------------- 3) 코끝 단면: 분자가 눌리고, 달아오르고, 쪼개진다 ----------------
BG3 = px.dither(px.dither(px.canvas(SPACE[0]), [0, 0, W, H], SPACE[1], 0.5), [0, 200, W, 470], SPACE[2], 0.15)
NX, NY = 120, 330               # 확대한 코끝 위치(코는 오른쪽을 향함)
def shock_x(y): return NX + 34 + ((y - NY) / 9.0) ** 2 * 0.9 if abs(y - NY) < 200 else None   # 코 앞에 떠 있는 휜 충격파
RNG = np.random.RandomState(11)
MOLS = [(RNG.uniform(0, 1), RNG.uniform(160, 500), RNG.uniform(0.7, 1.3)) for _ in range(46)]
def nose_big(d):
    """확대한 쐐기 코(2D, 3단 명암): 위·아래 면 + 앞전 흰 띠"""
    d.polygon([(NX, NY), (-20, NY - 120), (-20, NY + 70)], fill=STEEL[1], outline=INK)
    d.polygon([(NX, NY), (-20, NY - 120), (-20, NY - 96)], fill=STEEL[2]); d.polygon([(NX, NY), (-20, NY + 46), (-20, NY + 70)], fill=STEEL[0])
    d.line([(NX, NY), (-20, NY - 120)], fill=INK, width=2); d.polygon([(NX - 2, NY - 4), (NX + 6, NY), (NX - 2, NY + 4)], fill=CREAM[2], outline=INK)
    for k in range(4): d.line([(NX - 30 - k * 26, NY - 6 - k * 4), (NX - 30 - k * 26, NY + 4 + k * 3)], fill=STEEL[0])  # 판 이음새

def cut(t):
    im = BG3.copy(); d = ImageDraw.Draw(im); ts = step(t)
    hk = seg(t, 12.6, 15.0); sp = seg(t, 14.6, 16.4); pl = seg(t, 15.6, 18.0)
    # 플라스마 막(코를 감싼 보라 띠) — 아래에 깔고 그 위에 코
    if pl > 0:
        band = np.zeros((H, W), bool)
        for y in range(NY - 200, NY + 200):
            sx = shock_x(y)
            if sx is None: continue
            if not (-118 < y - NY < 68): continue
            x0 = int(NX - (abs(y - NY) * 1.15)) if y < NY else int(NX - (abs(y - NY) * 2.0)); band[y, max(0, x0 - 6):int(sx)] = True
        im = px.dither_mask(im, band, PLASMA[0], 0.55 * pl); im = px.dither_mask(im, band & ((_XS - NX) ** 2 + (_YS - NY) ** 2 < (80 * pl) ** 2), PLASMA[1], 0.5 * pl)
        im = px.dither_mask(im, (_XS - NX - 12) ** 2 + (_YS - NY) ** 2 < (26 * pl) ** 2, PLASMA[2], 0.6 * pl)
    im = heat(im, NX + 8, NY, 50, hk * (1 - 0.5 * pl), t); d = ImageDraw.Draw(im)
    pts = [(shock_x(y), y) for y in range(NY - 190, NY + 191, 4)]; d.line(pts, fill=CREAM[2], width=2); d.line([(x + 3, y) for x, y in pts], fill=CREAM[0])
    nose_big(d)
    for i, (u0, y, v) in enumerate(MOLS):  # 오른쪽에서 왼쪽으로 흘러오는 공기 분자(점 두 개 = 분자, 하나 = 쪼개진 원자)
        x = W + 20 - ((t * 140 * v + u0 * (W + 60)) % (W + 60)); sx = shock_x(y)
        if sx is None: continue
        inside = x < sx
        if inside:  # 충격파 뒤: 느려지고 코 표면을 따라 미끄러짐
            x = sx - (sx - x) * 0.35; y = y + (y - NY) * 0.08 * (sx - x) / 20
        hot = inside and hk > 0.2; c = GOLD[2] if hot else CREAM[1]
        split = inside and sp > (i % 5) / 5.0
        if x < NX + 2 and abs(y - NY) < (NX + 2 - x) * 0.9: continue  # 코 안쪽은 그리지 않음
        jx = int(math.sin(t * 50 + i) * 2) if hot else 0
        if split:
            d.rectangle([x - 1 + jx - 3, y - 1, x + 1 + jx - 3, y + 1], fill=c); d.rectangle([x - 1 + jx + 3, y - 2, x + 1 + jx + 3, y], fill=c)
            if pl > (i % 3) / 3.0: d.point((x + jx, y + 4), fill=PLASMA[2]); d.point((x + jx + 6, y - 4), fill=PLASMA[2])  # 떨어져 나온 전자
        else:
            d.rectangle([x - 3, y - 1, x - 1, y + 1], fill=c, outline=None); d.rectangle([x + 1, y - 1, x + 3, y + 1], fill=c); d.point((x, y), fill=c)
    thermo(im, 18, 470, 110, 0.15 + 0.85 * out_cubic(hk), "공기 온도")
    d = ImageDraw.Draw(im)
    if ts >= 13.0: leader(d, [shock_x(NY - 90) + 2, NY - 90, 250, 210], GOLD[1] if ts < 14.6 else NIGHT[2]); tag(im, (250, 194), "충격파: 공기가 눌림", on=ts < 14.6)
    if ts >= 15.0: leader(d, [NX + 30, NY + 40, 230, 430], GOLD[1] if ts < 17.4 else NIGHT[2]); tag(im, (180, 430), "분자가 쪼개짐", on=ts < 17.4)
    if ts >= 17.4: leader(d, [NX - 20, NY - 70, 70, 196]); tag(im, (16, 180), "플라스마: 전기 띤 기체")
    y = int(-150 + 150 * out_back(seg(ts, 12.0, 12.4)))
    s = sign(im, [40, 26 + y, 320, 126 + y], "코끝을 잘라 보면")
    text(s, (180, 64 + y), "공기 → 열 → 플라스마" if ts >= 15.6 else "공기 → 열" if ts >= 13.6 else "공기", INK, px.FB22, "mt")
    return im

# ---------------- 4) 플라스마 막이 전파를 막는다 ----------------
BG4 = sky(440, 9, 60)
WAVES = [20.2 + k * 0.55 for k in range(9)]
def blackout(t):
    im = BG4.copy(); d = ImageDraw.Draw(im); ts = step(t)
    vx, vy = -4, int(-60 + 2 * math.sin(ts * 5)); nose = A(HX, "nose", vx, vy); top = A(HX, "top", vx, vy)
    cx, cy = (nose[0] + A(HX, "tail", vx, vy)[0]) / 2, top[1] + 22; rx, ry = 170, 56
    shell = ((_XS - cx) / rx) ** 2 + ((_YS - cy) / ry) ** 2 < 1
    k = 0.7 + 0.15 * math.sin(t * 30)
    im = px.dither_mask(im, shell, PLASMA[0], 0.6 * k); im = px.dither_mask(im, shell & (((_XS - cx) / (rx * 0.92)) ** 2 + ((_YS - cy) / (ry * 0.85)) ** 2 > 1), PLASMA[1], 0.7)
    im = shock(im, nose[0], nose[1], 6.5, 300); im = paste(im, HX, vx, vy); im = heat(im, nose[0], nose[1], 26, 1.0, t)
    d = ImageDraw.Draw(im); speedlines(d, t, 10, 120, 420)
    ox, oy = 70, 520  # 안테나 급전부 쪽에서 위로 퍼지는 전파 고리
    for t0 in WAVES:
        u = t - t0
        if u < 0: continue
        r = 40 + u * 300; hit = math.dist((ox, oy), (cx, cy + ry)) - 10
        if r < hit: d.arc([ox - r, oy - r, ox + r, oy + r], 250, 330, fill=GOLD[2] if u < 0.15 else GOLD[1], width=2)
        elif r < hit + 30:  # 막에 닿아 번쩍하고 사라짐(통과 못 함)
            bx_, by_ = cx - 50, cy + ry - 4; d.line([bx_ - 16, by_, bx_ + 16, by_], fill=PLASMA[2], width=2); d.point((bx_, by_ - 3), fill=CREAM[2])
    dish(d, ox, oy + 40, t)
    n = 4 if t < 21.2 else 3 if t < 21.9 else 2 if t < 22.6 else 1 if t < 23.0 else 0
    bars(im, 272, 470, n)
    if n == 0 and int(t * 4) % 2: chip(im, (308, 440), "교신 끊김", anchor="m")
    d = ImageDraw.Draw(im); leader(d, [int(cx + rx - 20), int(cy - 30), 300, 180]); tag(im, (W - 10, 164), "플라스마 막", anchor="r")
    y = int(-150 + 150 * out_back(seg(ts, 20.0, 20.4)))
    s = sign(im, [40, 26 + y, 320, 120 + y], "전파가 못 지나간다"); text(s, (180, 62 + y), "잠깐 교신 두절", INK, px.FB22, "mt")
    return im

# ---------------- 5) 2004년 X-43A: B-52에서 떨어져 로켓으로, 마하 9.6 ----------------
BG5 = sky(520, 13, 80)
REL, IGN, SEP = 26.0, 27.0, 29.6
SMK5 = [(IGN + i * 0.06, 0, 0, 6, 26 + i * 2, -40, 10, 1.6) for i in range(10)]
def x43(t):
    im = BG5.copy(); d = ImageDraw.Draw(im); ts = step(t)
    bx = int(250 - 60 * seg(t, 25.4, 27.6))  # 폭격기는 천천히 왼쪽으로 빠짐
    if t < SEP:
        if ts < REL: sx, sy, ang, burn = bx + 40, 84 + 30 + 8, 0.0, 0.0
        elif ts < IGN: u = seg(ts, REL, IGN); sx, sy, ang, burn = bx + 40 - 30 * u, 122 + 90 * u * u, math.radians(6 * u), 0.0
        else:
            u = seg(t, IGN, SEP); sx = bx + 10 + 330 * in_cubic(u); sy = 212 - 120 * in_cubic(u) + 6 * math.sin(t * 40) * (t < IGN + 0.2)
            ang = math.radians(6 - 22 * out_cubic(seg(t, IGN, IGN + 0.8))); burn = out_back(seg(t, IGN, IGN + 0.2))
        if ts >= IGN: im = smoke(im, [(t0, sx - 80 - i * 20, sy + 20 + i * 4, r0, r1, vx, vy, life) for i, (t0, _, _, r0, r1, vx, vy, life) in enumerate(SMK5)], t, SPACE[2], CREAM[0]); d = ImageDraw.Draw(im)
        tip, tail = stack(d, sx, sy, ang, burn, t)
        if IGN <= t < IGN + 0.2: star(d, tail[0], tail[1], 34)
    else:  # 분리 후 시험기 단독 비행(가운데로 들어와 머묾), 배 밑 엔진 불꽃
        u = out_cubic(seg(ts, SEP, SEP + 0.8)); vx = int(-220 + 190 * u + 8 * seg(ts, SEP + 0.8, T)); vy = int(40 + 2 * math.sin(ts * 5))
        nose = A(HX, "nose", vx, vy); noz = A(HX, "noz", vx, vy); M = 6.0 + 3.6 * out_cubic(seg(t, SEP, 31.8))
        im = shock(im, nose[0], nose[1], M, 320)
        fl = 26 + 6 * math.sin(t * 60); d = ImageDraw.Draw(im)
        d.polygon([(noz[0], noz[1] - 4), (noz[0] - fl, noz[1] + 2), (noz[0], noz[1] + 6)], fill=GOLD[1], outline=None); d.polygon([(noz[0], noz[1] - 1), (noz[0] - fl * 0.5, noz[1] + 2), (noz[0], noz[1] + 4)], fill=GOLD[2])
        im = paste(im, HX, vx, vy); im = heat(im, nose[0], nose[1], 22, 1.0, t)
        if t < SEP + 0.6:  # 떨어져 나가는 빈 부스터
            u2 = seg(t, SEP, SEP + 0.6); d = ImageDraw.Draw(im); stack(d, 120 - 160 * u2, 120 + 140 * u2 * u2, math.radians(-16 + 60 * u2), 0, t, 130, 14)
        if ts >= SEP + 1.0:
            d = ImageDraw.Draw(im); b = A(HX, "belly", vx, vy); leader(d, [b[0], b[1] + 4, 300, 430]); tag(im, (350, 430), "스크램제트 엔진", anchor="r")
    d = ImageDraw.Draw(im); speedlines(d, t, 10 if t >= IGN else 3, 160, 500, 900 if t >= IGN else 200)
    b52(d, bx, 84 + int(2 * math.sin(ts * 2)))
    im = clouds_fg(im, t, 520 if t >= IGN else 120, 580)
    y = int(300 - 300 * out_back(seg(ts, 25.4, 25.8)))
    Mv = 0.0 if t < IGN else 6.0 * out_cubic(seg(t, IGN, SEP)) if t < SEP else 6.0 + 3.6 * out_cubic(seg(t, SEP, 31.8))
    s = sign(im, [10, 400 + y, 206, 512 + y], "2004년 무인기 X-43A", chains=False)
    text(s, (52, 446 + y), "마하", INK, px.FB22, "mm"); big(im, (142, 456 + y), f"{Mv:.1f}", GOLD[1], scale=2)
    if ts >= 31.8: text(s, (108, 490 + y), "시속 1만km 넘게", INK, px.FB11, "mt")
    if ts >= 32.6:  # 대비 숫자 한 줄
        u = out_back(seg(ts, 32.6, 33.1)); yy = int(536 + 60 * (1 - u))
        s2 = sign(im, [10, yy, 350, yy + 40], None, chains=False); text(s2, (180, yy + 13), "마하 1 시속 약 1,220km → 마하 9.6", INK, px.FB11, "mt")
    return im

# ---------------- 타임라인 ----------------
CAPS = [(0, 2.6, "마하 5를 넘으면 공기가 변한다?", "마하 5"), (2.6, 5.0, "음속의 5배부터 '극초음속'", "5배"),
        (5.0, 7.6, "마하 1은 시속 약 1,220km", "1,220km"), (7.6, 10.0, "마하 5면 시속 약 6,100km", "6,100km"),
        (10.0, 12.0, "빨라질수록 충격파는 뒤로 눕는다", "충격파"), (12.0, 14.6, "앞쪽 공기가 눌려 달아오르고", "달아오르고"),
        (14.6, 17.4, "분자가 쪼개져 플라스마가 된다", "플라스마"), (17.4, 20.0, "기체를 감싼 전기 띤 기체층", "전기"),
        (20.0, 22.6, "이 막이 전파를 막아", "전파"), (22.6, 25.4, "잠깐 교신이 끊기기도 한다", "끊기기도"),
        (25.4, 27.8, "2004년, 무인 시험기 X-43A", "X-43A"), (27.8, 30.4, "B-52에서 떨어져 로켓으로 가속", "로켓"),
        (30.4, 32.6, "스크램제트로 마하 9.6", "마하 9.6"), (32.6, T, "다음 기록은 마하 몇일까?", "마하 몇")]
SHAKES = [(IGN, 3), (SEP, 2)]
SFX = [(0.0, "whoosh_rise"), (0.05, "pop_low")] + [(0.2 + i * 0.08, "tick") for i in range(20)] + [(1.8, "clank"), (2.6, "blip"), (3.0, "blip_soft"),
       (5.0, "pop_low"), (5.2, "whoosh_soft")] + [(5.6 + i * 0.2, "tick") for i in range(20)] + [(9.6, "lock_beep"), (10.0, "whoosh_rise"),
       (12.0, "pop_low"), (12.6, "zap"), (13.0, "blip"), (14.6, "zap"), (15.0, "blip"), (15.6, "zap"), (17.4, "blip"), (20.0, "pop_low")] + \
      [(w, "radar_ping") for w in WAVES[:5]] + [(23.0, "buzz_down"), (25.4, "pop_low"), (25.6, "whoosh_soft"), (REL, "clank"),
       (IGN, "launch_roar"), (IGN + 0.02, "boom")] + [(IGN + 0.1 + i * 0.12, "tick") for i in range(20)] + [(SEP, "clank"), (SEP + 0.05, "whoosh_rise"),
       (30.6, "blip"), (31.8, "coin_get"), (32.6, "jingle_up")]
SILENT = [(IGN - 0.2, IGN)]

def scene_at(t):
    if t < 5.0:
        z = 1.12 - 0.12 * out_cubic(seg(t, 0, 1.6)) + 0.05 * in_out(seg(t, 2.6, 5.0)); return hook(t), 180 + 20 * seg(t, 0, 5), 286 + 34 * out_cubic(seg(t, 0, 1.6)), z
    if t < 12.0:  # 끝에서 코끝으로 파고듦(연속 줌)
        n = A(HS, "nose", -38, 30); u = in_out(seg(t, 10.2, 12.0))
        z = 1.08 - 0.08 * out_cubic(seg(t, 5.0, 5.8)) + 4.0 * in_cubic(seg(t, 10.2, 12.0)); return principle(t), 180 + (n[0] - 180) * u, 320 + (n[1] - 320) * u, z
    if t < 20.0:
        z = 1.0 + 1.4 * (1 - out_cubic(seg(t, 12.0, 12.8))) + 0.05 * seg(t, 15.6, 20.0); return cut(t), NX + (180 - NX) * out_cubic(seg(t, 12.0, 12.8)), NY, z
    if t < 25.4:
        z = 1.12 - 0.12 * out_cubic(seg(t, 20.0, 21.0)) + 0.06 * seg(t, 22.6, 25.4); return blackout(t), 180, 330, z
    z = 1.0 + 0.12 * out_cubic(seg(t, IGN, IGN + 1.0)) - 0.12 * out_cubic(seg(t, SEP, SEP + 1.0)); return x43(t), 180, 320, z

BOUNDS = [(4.7, 5.0), (19.7, 20.0), (25.1, 25.4)]
def frame(t):
    im, cx, cy, z = scene_at(t); out = px.cam(im, cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: nim, ncx, ncy, nz = scene_at(b + 0.001); out = px.dissolve(out, px.cam(nim, ncx, ncy, nz), seg(t, a, b))
    if 11.85 <= t < 12.0: nim, ncx, ncy, nz = scene_at(12.001); out = px.dissolve(out, px.cam(nim, ncx, ncy, nz), seg(t, 11.85, 12.0))
    return px.hud(px.shake(out, t, SHAKES), t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD101", SFX, SILENT, only=[0, 2, 16, 19, 25.6, 26.5, 27.1, 28.5, 31, 34.9])
    else: px.render_video(frame, T, OUT, "MD101", SFX, SILENT, bgm="stealth"); print("done")
