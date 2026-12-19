"""MD100 검독수리-B 운용 (+비룡-II) (픽셀 v2, 37초) → out/MD100/MD100.mp4 + contact.png
사용: python mil/px_md100.py [--preview]   (먼저 px_bpy.py로 pkmr_open·pkmr_side·pkmr_pod를 out/px99에 렌더)
흐름: 0~2초 간판(20km) → 달리며 실제 속도 발사 → 200톤급·약 40노트 → 발사대로 줌, 3발 연속 → 3표적 부채꼴
→ 큰 미사일(해성) vs 비룡 쓰임새 → 차량 탑재 비룡-II(2023 개발 계약) → 질문. 배경·부품은 px_md99와 같은 것을 씀."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image, ImageDraw
import px
from px import (W, H, INK, NIGHT, STEEL, CREAM, GOLD, SEA, HAZE, DECKR, GLASSR, panel, screw, text, big, sign, tag, leader,
                seg, out_back, in_out, out_cubic, in_cubic, step, clamp, chip, dotted, arc_pts, point_on, rocket2d, burst, draw_parts,
                smoke, star, oval_shadow, waves)
import px_md99 as M9
from px_md99 import paste, A, wave_fg, foam, boat_far
FPS, T = 30, 37.0
OUT = "out/MD100"
OPEN = M9.shot("pkmr_open"); SIDE, POD = M9.SIDE, M9.POD

def wake(im, x, y, t, L=140, side=1):
    """뒤로 퍼지는 항적(디더 V) + 흐르는 거품 줄"""
    m = (px._XS < x) & (px._XS > x - L) & (abs(px._YS - y) < 2 + (x - px._XS) * 0.12)
    im = px.dither_mask(im, m, CREAM[0], 0.45); d = ImageDraw.Draw(im)
    for k in range(8):
        u = ((t * 1.6 + k / 8) % 1.0); xx = x - u * L; w = 2 + u * L * 0.12
        d.line([xx, y - w, xx + 6, y - w], fill=CREAM[1]); d.line([xx, y + w, xx + 6, y + w], fill=CREAM[1])
    return im

# ---------------- 1) 달리며 발사 ----------------
HY1, ODX, ODY = 290, -16, 30
FIRE = 2.4
CELL = A(OPEN, "c5", ODX, ODY); TGT = (318, HY1 - 3)
PATH = arc_pts((CELL[0], CELL[1] - 4), TGT, 190, 60)
SPARK = burst(21, FIRE, 24, CELL[0], CELL[1], 160, -100, 40, 120, 0.6)
SMOKE = [(FIRE + i * 0.04, CELL[0] - i * 6, CELL[1] - 6 - i * 8, 6, 24 + i * 3, -36 - i * 4, -6, 1.6) for i in range(6)]
SPRAY = [b for i in range(12) for b in burst(30 + i, i * 0.5, 6, 350, 372, 70, -130, 30, 160, 0.7)]
BG1 = px.seascape(HY1, seed=5)

def run(t):
    im = BG1.copy(); d = ImageDraw.Draw(im); ts = step(t); waves(d, HY1, t, speed=40)
    boat_far(d, *TGT, 1.1)
    bob = int(round(2 * math.sin(ts * 3.1))); kick = 2 if FIRE <= ts < FIRE + 0.25 else 0
    st = A(OPEN, "stern", ODX, ODY + bob)
    im = wake(im, st[0] + 10, st[1] + 6, t, 120); im = paste(im, OPEN, ODX, ODY + bob + kick)
    im = foam(im, st[0], W, st[1] + 10, t, 0.4); d = ImageDraw.Draw(im)
    draw_parts(d, SPRAY, t % 6.0, (SEA[2], CREAM[1], CREAM[2]), streak=False)
    u = 0.55 * out_cubic(seg(t, FIRE, FIRE + 0.9)); full = seg(t, 3.4, 4.4)
    if t >= FIRE: dotted(d, PATH, max(u, full), GOLD[1], 3, 3, t * 20 if t > 4.4 else 0)
    if FIRE <= t < FIRE + 0.95:
        x, y, a = point_on(PATH, u); k = 1 - 0.6 * seg(t, FIRE, FIRE + 0.95); rocket2d(d, x, y, 22 * k, 5 * k, a, flame=True, t=t)
    if FIRE <= t < FIRE + 0.2: star(d, CELL[0], CELL[1] - 4, 30 * (1 - seg(t, FIRE, FIRE + 0.2) * 0.5))
    draw_parts(d, SPARK, t, GOLD); im = smoke(im, SMOKE, t, SEA[2], CREAM[0]); d = ImageDraw.Draw(im)
    if t >= 4.4:
        b = out_back(seg(t, 4.4, 4.7)); r = int(10 + 8 * (1 - b))
        for sx in (-1, 1):
            for sy in (-1, 1):
                cx, cy = TGT[0] + sx * r, TGT[1] + sy * r * 0.8; d.line([cx, cy, cx - sx * 4, cy], fill=GOLD[2]); d.line([cx, cy, cx, cy - sy * 4], fill=GOLD[2])
    if t >= 3.6: x, y, _ = point_on(PATH, 0.6); chip(im, (int(x) - 26, int(y) - 22), "약 20km")
    wave_fg(im, t)
    y = int(-8 + 8 * out_back(seg(ts, 0.0, 0.3)))
    s = sign(im, [30, 22 + y, 330, 152 + y], "검독수리-B급 고속정")
    n = 20; bx = big(im, (140, 84 + y), f"{n}", GOLD[1], scale=3); text(s, (bx[2] + 6, bx[3] - 16), "km", INK, px.FB11)
    text(s, (258, 68 + y), "고속정이", INK, px.FB11, "mt"); text(s, (258, 86 + y), "이만큼 밖을?", INK, px.FB11, "mt")
    if t > 1.5: text(s, (180, 130 + y), "작은 배에 단 유도로켓 '비룡'", INK, px.FB11, "mt")
    return im

# ---------------- 2) 200톤급 · 약 40노트 ----------------
HY2, SDY = 300, 44
BG2 = px.seascape(HY2, seed=7, moon=False)
SPRAY2 = [b for i in range(14) for b in burst(50 + i, i * 0.5, 6, 330, 384, 80, -120, 30, 160, 0.7)]
def gauge(im, cx, cy, r, v, vmax, label):
    """원형 속도계 명판: 눈금 + 바늘(오버슈트는 호출 쪽에서)"""
    d = ImageDraw.Draw(im); d.ellipse([cx - r + 3, cy - r + 3, cx + r + 3, cy + r + 3], fill=INK)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=STEEL[1], outline=INK); d.ellipse([cx - r + 4, cy - r + 4, cx + r - 4, cy + r - 4], fill=CREAM[1], outline=INK)
    d.arc([cx - r + 4, cy - r + 4, cx + r - 4, cy + r - 4], 200, 250, fill=CREAM[2], width=3)
    for k in range(9):
        a = math.radians(150 + 240 * k / 8); d.line([cx + math.cos(a) * (r - 8), cy + math.sin(a) * (r - 8), cx + math.cos(a) * (r - 16), cy + math.sin(a) * (r - 16)], fill=INK, width=2)
    d.arc([cx - r + 8, cy - r + 8, cx + r - 8, cy + r - 8], 150 + 240 * 0.8, 390, fill=GOLD[1], width=3)
    a = math.radians(150 + 240 * clamp(v / vmax, 0, 1.05)); d.line([cx, cy, cx + math.cos(a) * (r - 14), cy + math.sin(a) * (r - 14)], fill=GOLD[0], width=3)
    d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=INK); text(d, (cx, cy + 14), label, INK, px.FB11, "mt")
    for sx, sy in ((cx - r + 6, cy - r + 6), (cx + r - 6, cy - r + 6)): screw(d, sx, sy)

def specs(t):
    im = BG2.copy(); d = ImageDraw.Draw(im); ts = step(t); waves(d, HY2, t, speed=46)
    bob = int(round(2 * math.sin(ts * 3.1))); st = A(SIDE, "stern", 0, SDY + bob)
    im = wake(im, st[0] + 6, st[1] + 4, t, 80); im = paste(im, SIDE, 0, SDY + bob); im = foam(im, 28, 336, 396 + bob, t, 0.55); d = ImageDraw.Draw(im)
    draw_parts(d, SPRAY2, (t - 7) % 7.0, (SEA[2], CREAM[1], CREAM[2]), streak=False)
    for k in range(5): yy = 250 + k * 14; xx = W - ((t * 260 + k * 90) % (W + 60)); d.line([xx, yy, xx + 22, yy], fill=SEA[2])  # 속도선
    wave_fg(im, t)
    y = int(-140 + 140 * out_back(seg(ts, 7.0, 7.5)))
    s = sign(im, [14, 26 + y, 196, 150 + y], "배수량")
    n = int(200 * out_cubic(seg(t, 7.3, 8.3))); bx = big(im, (88, 88 + y), f"{n}", GOLD[1], scale=2); text(s, (bx[2] + 2, bx[3] - 14), "톤급", INK, px.FB11)
    text(s, (105, 126 + y), "길이 44m", INK, px.FB11, "mt")
    if ts >= 8.6:
        g = 40 * out_back(seg(ts, 8.8, 10.0), 2.4); yy = int(-160 + 160 * out_back(seg(ts, 8.6, 9.1)))
        d = ImageDraw.Draw(im)
        for cx_ in (250, 316): d.line([cx_, 0, cx_, 30 + yy], fill=STEEL[0], width=2)
        gauge(im, 278, 92 + yy, 62, g, 50, "노트"); big(im, (278, 76 + yy), f"{int(round(min(g, 40)))}", GOLD[0], scale=1)
        if ts >= 10.2: chip(im, (278, 166 + yy), "약 40노트 = 시속 약 74km", anchor="m")
    return im

# ---------------- 3) 발사대 근접: 3발 연속 ----------------
BG3 = px.seascape(250, seed=3, moon=False)
SALVO = [(14.8, "c5"), (15.05, "c6"), (15.3, "c9")]
SPK3 = [b for i, (t0, c) in enumerate(SALVO) for b in burst(60 + i, t0, 18, *A(POD, c, 0, 40), 200, -120, 45, 150, 0.6)]
SMK3 = [(t0 + j * 0.05, A(POD, c, 0, 40)[0] - j * 8, A(POD, c, 0, 40)[1] - 10 - j * 12, 8, 30 + j * 4, -40, -20, 1.8) for t0, c in SALVO for j in range(4)]
def salvo(t):
    im = BG3.copy(); d = ImageDraw.Draw(im); ts = step(t); waves(d, 250, t, speed=30)
    kick = 3 if any(t0 <= ts < t0 + 0.17 for t0, _ in SALVO) else 0
    im = paste(im, POD, 0, 40 + kick); d = ImageDraw.Draw(im)
    for i, (t0, c) in enumerate(SALVO):
        x, y = A(POD, c, 0, 40 + kick)
        if ts >= t0 - 0.6: d.rectangle([x - 24, y - 19, x + 24, y + 19], outline=GOLD[1] if int(t * 8) % 2 or ts >= t0 else GOLD[0], width=3)
        if t0 <= t < t0 + 0.18: star(d, x, y, 34 * (1 - seg(t, t0, t0 + 0.18) * 0.4))
        if t0 <= t < t0 + 0.6:  # 로켓이 위·왼쪽(화면 밖)으로 가속
            u = seg(t, t0, t0 + 0.6) ** 2; rx, ry = x - 260 * u, y - 360 * u; rocket2d(d, rx, ry, 60, 13, math.atan2(-360, -260), flame=True, t=t)
    draw_parts(d, SPK3, t, GOLD); im = smoke(im, SMK3, t, SEA[2], CREAM[0]); d = ImageDraw.Draw(im)
    for x in range(-10, W, 46): panel(d, [x, 520, x + 8, H], DECKR, bevel=1)
    d.rectangle([0, 520, W, 530], fill=DECKR[1], outline=INK); d.line([0, 522, W, 522], fill=DECKR[2])
    y = int(-160 + 160 * out_back(seg(ts, 14.0, 14.5)))
    s = sign(im, [50, 30 + y, 310, 146 + y], "한 번에")
    n = sum(1 for t0, _ in SALVO if t >= t0); bx = big(im, (160, 90 + y), f"{n}", GOLD[1], scale=3); text(s, (bx[2] + 6, bx[3] - 16), "발", INK, px.FB11)
    return im

# ---------------- 4) 3표적 부채꼴 ----------------
HY4 = 300; BG4 = px.seascape(HY4, seed=9)
SRC4 = (60, 430)
TG4 = [(150, HY4 + 4, "공기부양정"), (236, HY4 + 2, "고속정"), (318, HY4 + 6, "고속정")]
PATHS4 = [arc_pts(SRC4, (x, y), 150 + i * 30, 50) for i, (x, y, _) in enumerate(TG4)]
def hover(d, x, y, s=1.0, c=SEA[0]):
    d.rounded_rectangle([x - 14 * s, y - 2 * s, x + 14 * s, y + 5 * s], radius=int(3 * s), fill=c, outline=INK)
    d.rectangle([x - 6 * s, y - 8 * s, x + 5 * s, y - 2 * s], fill=c, outline=INK); d.ellipse([x - 16 * s, y - 12 * s, x - 8 * s, y - 2 * s], outline=INK, width=2)
def fan(t):
    im = BG4.copy(); d = ImageDraw.Draw(im); ts = step(t); waves(d, HY4, t)
    for i, (x, y, nm) in enumerate(TG4):
        jx = int(step(t, 12) * 6) % 3  # 다가오는 배(12fps로 끊어 움직임)
        (hover if i == 0 else boat_far)(d, x - jx, y, 1.3)
        im = px.dither(im, [x - jx + 16, y + 2, x - jx + 40, y + 5], CREAM[0], 0.4); d = ImageDraw.Draw(im)
    # 쏜 배(왼쪽 아래, 크게 잘린 함미) — 전경
    d.polygon([(-20, 420), (110, 420), (130, 470), (-20, 470)], fill=HAZE[1], outline=INK); d.line([(-20, 422), (108, 422)], fill=HAZE[2], width=2)
    d.rectangle([-20, 470, 140, 486], fill=HAZE[0], outline=INK); panel(d, [28, 384, 92, 420], HAZE, bevel=2)
    for r in range(2):
        for c in range(3): d.rectangle([34 + c * 20, 390 + r * 14, 48 + c * 20, 400 + r * 14], fill=INK if r * 3 + c > 2 else GOLD[0], outline=INK)
    im = px.dither(im, [0, 486, 170, 496], CREAM[0], 0.5); d = ImageDraw.Draw(im)
    for i, P in enumerate(PATHS4):
        u = out_cubic(seg(t, 19.2 + i * 0.15, 21.6 + i * 0.15))
        if u <= 0: continue
        dotted(d, P, u, GOLD[1], 3, 3, t * 20 if u >= 1 else 0)
        if u < 1: x, y, a = point_on(P, u); rocket2d(d, x, y, 14, 4, a, flame=True, t=t)
        else:
            x, y = TG4[i][:2]; b = out_back(seg(t, 21.6 + i * 0.15, 22.0 + i * 0.15)); r = int(12 + 8 * (1 - b))
            d.rectangle([x - r, y - r, x + r, y + int(r * 0.7)], outline=GOLD[2], width=2)
    if ts >= 22.2:
        for i, (x, y, nm) in enumerate(TG4):
            d = ImageDraw.Draw(im); leader(d, [x, y + 14, x, y + 44 + (i % 2) * 22], GOLD[1] if i == 0 else NIGHT[2]); tag(im, (x - 30, y + 44 + (i % 2) * 22), nm, on=i == 0)
    wave_fg(im, t)
    y = int(-160 + 160 * out_back(seg(ts, 21.4, 21.9)))
    s = sign(im, [40, 30 + y, 320, 150 + y], "여러 척이 오면")
    n = sum(1 for i in range(3) if t >= 21.6 + i * 0.15); bx = big(im, (150, 90 + y), f"{n}", GOLD[1], scale=3); text(s, (bx[2] + 6, bx[3] - 16), "표적 동시에", INK, px.FB11)
    return im

# ---------------- 5) 큰 미사일 vs 비룡: 쓰임새 ----------------
def ship_big(d, x, y, c=SEA[0]):
    d.polygon([(x - 70, y - 10), (x + 80, y - 10), (x + 66, y + 8), (x - 62, y + 8)], fill=c, outline=INK)
    d.rectangle([x - 30, y - 34, x + 26, y - 10], fill=c, outline=INK); d.rectangle([x - 10, y - 56, x + 4, y - 34], fill=c, outline=INK)
    d.rectangle([x + 40, y - 20, x + 56, y - 10], fill=c, outline=INK); d.line([x + 56, y - 16, x + 74, y - 18], fill=INK, width=2)
def usage(t):
    im = px.seascape(330, seed=11, moon=False); d = ImageDraw.Draw(im); ts = step(t); waves(d, 330, t)
    d.rectangle([178, 170, 182, 560], fill=INK); d.rectangle([179, 170, 180, 560], fill=STEEL[1])  # 가운데 칸막이 기둥
    ship_big(d, 92, 340, SEA[0])
    for i, (x, y) in enumerate(((228, 336), (276, 342), (322, 334))): (hover if i == 1 else boat_far)(d, x - int(step(t, 12) * 4) % 3, y, 1.3)
    # 왼쪽: 큰 미사일 1발(굵고 길게) / 오른쪽: 작은 로켓 3발 — 원인(무엇을 쏘나)→결과(무엇에 맞나)
    u = out_cubic(seg(t, 24.8, 26.0))
    if u > 0:
        P = arc_pts((30, 470), (92, 330), 60, 30); x, y, a = point_on(P, u); dotted(d, P, u, GOLD[1])
        if u < 1: rocket2d(d, x, y, 46, 10, a, flame=True, t=t)
        elif t < 26.3: star(d, x, y, 16)
    for i, (x2, y2) in enumerate(((228, 330), (276, 336), (322, 328))):
        v = out_cubic(seg(t, 26.4 + i * 0.12, 27.4 + i * 0.12))
        if v <= 0: continue
        P = arc_pts((210, 480), (x2, y2), 50 + i * 10, 30); x, y, a = point_on(P, v); dotted(d, P, v, GOLD[1])
        if v < 1: rocket2d(d, x, y, 18, 5, a, flame=True, t=t)
        elif t < 27.9 + i * 0.12: star(d, x, y, 9)
    if ts >= 25.2: d = ImageDraw.Draw(im); leader(d, [92, 380, 92, 420], GOLD[1] if ts < 26.4 else NIGHT[2]); tag(im, (30, 420), "해성: 큰 함대함 미사일", on=ts < 26.4)
    if ts >= 26.8: d = ImageDraw.Draw(im); leader(d, [276, 360, 276, 420]); tag(im, (W - 6, 420), "비룡: 작고 빠른 배 여럿", anchor="r")
    # 전경: 크게 잘린 파도 + 왼쪽 아래 발사관 덮개
    wave_fg(im, t)
    y = int(-160 + 160 * out_back(seg(ts, 24.0, 24.5)))
    s = sign(im, [24, 30 + y, 336, 140 + y], "무엇을 무엇에 쏘나")
    text(s, (100, 66 + y), "큰 배", INK, px.FB22, "mt"); text(s, (260, 66 + y), "작은 배 여럿", INK, px.FB22, "mt")
    text(s, (100, 104 + y), "미사일 1발", GOLD[0], px.FB11, "mt"); text(s, (260, 104 + y), "로켓 여러 발", GOLD[0], px.FB11, "mt")
    d2 = ImageDraw.Draw(im); d2.line([180, 60 + y, 180, 124 + y], fill=CREAM[0], width=2)
    return im

# ---------------- 6) 비룡-II: 차에 싣는다 ----------------
HY6 = 300; BG6 = px.seascape(HY6, seed=13)
def shore(im):
    d = ImageDraw.Draw(im)
    d.polygon([(0, 430), (120, 412), (260, 420), (W, 404), (W, H), (0, H)], fill=OLV[1], outline=INK)  # 해안 언덕
    d.line([(0, 432), (120, 414), (260, 422), (W, 406)], fill=OLV[2], width=2)
    d.rectangle([0, 470, W, 500], fill=NIGHT[1], outline=INK); [d.line([x, 485, x + 14, 485], fill=GOLD[0], width=2) for x in range(0, W, 30)]  # 해안 도로
    im = px.dither(im, [0, 500, W, H], INK, 0.3); d = ImageDraw.Draw(im)
    for x, h in ((20, 40), (338, 52)):  # 전경: 크게 잘린 갈대·풀
        for k in range(7): d.line([x + k * 3, H, x + k * 4 - 10, H - h - (k % 3) * 10], fill=OLV[0] if k % 2 else INK, width=2)
    return im
OLV = px.OLIVE
def truck(d, x, y, t, el):
    """차량 탑재 발사대(단순화한 개념 그림): 운전실 + 3축 + 들어 올리는 발사 상자"""
    panel(d, [x, y - 52, x + 268, y - 22], OLV, bevel=2)  # 적재함 틀
    panel(d, [x + 206, y - 92, x + 270, y - 22], OLV, bevel=2); d.polygon([(x + 240, y - 92), (x + 270, y - 70), (x + 270, y - 92)], fill=INK)
    d.rectangle([x + 214, y - 84, x + 248, y - 64], fill=GLASSR[1], outline=INK); d.line([x + 216, y - 82, x + 230, y - 82], fill=GLASSR[2])
    for wx in (x + 40, x + 90, x + 226):
        d.ellipse([wx - 18, y - 36, wx + 18, y], fill=INK); d.ellipse([wx - 8, y - 26, wx + 8, y - 10], fill=STEEL[1], outline=INK); d.point((wx - 3, y - 22), fill=STEEL[2])
    # 발사 상자: 뒤쪽 축을 중심으로 el(0~1)만큼 들림 (12fps 스텝으로 호출)
    a = math.radians(-30 * el); px0, py0 = x + 20, y - 54; L, Hh = 170, 52
    pts = [(0, 0), (L, 0), (L, -Hh), (0, -Hh)]; P = [(px0 + u * math.cos(a) - v * math.sin(a), py0 + u * math.sin(a) + v * math.cos(a)) for u, v in pts]
    d.polygon(P, fill=OLV[1], outline=INK); d.line([P[3], P[2]], fill=OLV[2], width=2)
    cx, cy = P[2]; ux, uy = (P[1][0] - P[2][0]) / Hh, (P[1][1] - P[2][1]) / Hh
    for r in range(2):
        for c in range(3): ox, oy = cx + ux * (8 + r * 22), cy + uy * (8 + r * 22); d.rectangle([ox - 12 - c * 0, oy - 1, ox - 2, oy + 12], fill=INK)
    d.line([(px0 + 60, py0), (px0 + 60 + 50 * math.cos(a) * el, py0 - 30 * el)], fill=STEEL[1], width=3)  # 유압 기둥
def truck_scene(t):
    im = BG6.copy(); d = ImageDraw.Draw(im); ts = step(t); waves(d, HY6, t)
    im = shore(im); im = oval_shadow(im, 180, 482, 150, 8, 0.65); d = ImageDraw.Draw(im)
    tx = int(-300 + 300 * out_cubic(seg(ts, 30.0, 31.4)))  # 왼쪽에서 들어와 멈춤
    el = out_back(seg(ts, 31.6, 32.6)); truck(d, 46 + tx, 480, t, el)
    if 31.4 <= ts < 31.6: px_ = 46 + tx; d.line([px_ + 270, 470, px_ + 280, 474], fill=STEEL[2])
    if ts >= 32.8:
        d = ImageDraw.Draw(im); leader(d, [150, 380, 120, 330]); tag(im, (120, 314), "차량 탑재", anchor="r")
        d = ImageDraw.Draw(im); leader(d, [262, 400, 300, 340], NIGHT[2] if ts >= 33.6 else GOLD[1]); tag(im, (W - 8, 324), "땅·바다 표적 겸용", on=ts >= 33.6, anchor="r")
    y = int(-160 + 160 * out_back(seg(ts, 30.0, 30.5)))
    s = sign(im, [30, 26 + y, 330, 156 + y], "후속형 비룡-II")
    n = int(2023 * out_cubic(seg(t, 30.3, 31.2))); bx = big(im, (130, 86 + y), f"{n}", GOLD[1], scale=2); text(s, (bx[2] + 4, bx[3] - 14), "년", INK, px.FB11)
    text(s, (264, 80 + y), "개발 계약", INK, px.FB11, "mt"); text(s, (180, 130 + y), "배에서 차로, 바다에서 땅까지", INK, px.FB11, "mt")
    if ts >= 34.6:  # 대비 숫자 한 줄
        u = out_back(seg(ts, 34.6, 35.1)); yy = int(530 + 60 * (1 - u))
        s2 = sign(im, [14, yy, 346, yy + 40], None, chains=False); text(s2, (180, yy + 13), "76mm 함포 1문 vs 비룡 12발·약 20km", INK, px.FB11, "mt")
    return im

# ---------------- 타임라인 ----------------
CAPS = [(0, 2.4, "고속정이 20km 밖을 때린다?", "20km"), (2.4, 4.6, "달리면서 쏜다, 실제 속도로", "실제 속도"),
        (4.6, 7.0, "이 배는 검독수리-B급 고속정", "검독수리-B"), (7.0, 9.6, "200톤급, 길이 44m", "200톤급"),
        (9.6, 12.8, "최대 약 40노트, 시속 약 74km", "약 40노트"), (12.8, 14.0, "무기는 배 뒤쪽에", "뒤쪽"),
        (14.0, 16.6, "12칸 발사대에서 연달아", "12칸"), (16.6, 19.0, "3발이 각자 다른 표적으로", "각자"),
        (19.0, 21.6, "작은 배가 여럿 몰려오면?", "여럿"), (21.6, 24.0, "3표적을 동시에 노린다", "3표적"),
        (24.0, 26.4, "큰 함대함 미사일은 큰 배에", "큰 배"), (26.4, 30.0, "작고 빠른 배 여럿엔 비룡", "비룡"),
        (30.0, 32.8, "후속형 비룡-II, 차에 싣는다", "비룡-II"), (32.8, 35.2, "2023년 개발 계약, 땅·바다 겸용", "2023년"),
        (35.2, T, "진짜 주무장은 함포? 비룡?", "주무장")]
SHAKES = [(FIRE, 3), (14.8, 2), (15.05, 2), (15.3, 3), (31.4, 2)]
SFX = [(0.0, "whoosh_soft"), (0.05, "pop_low")] + [(0.02 + i * 0.03, "tick") for i in range(20)] + \
      [(FIRE, "launch_roar"), (FIRE + 0.02, "boom"), (3.6, "blip"), (4.4, "lock_beep"), (6.6, "whoosh_rise"), (7.0, "pop_low")] + \
      [(7.3 + i * 0.05, "tick") for i in range(20)] + [(8.6, "clank"), (8.8, "whoosh_rise"), (10.2, "blip"), (12.8, "whoosh_rise"), (14.0, "pop_low"),
       (14.2, "lock_beep"), (14.8, "boom"), (15.05, "boom"), (15.3, "boom"), (14.8, "launch_roar"), (19.0, "pop_low"), (19.2, "whoosh_soft"),
       (21.6, "lock_beep"), (21.75, "lock_beep"), (21.9, "lock_beep"), (22.2, "blip"), (24.0, "pop_low"), (24.8, "launch_roar"), (25.2, "blip"),
       (26.0, "hit_crunch"), (26.4, "zap"), (27.4, "hit_crunch"), (26.8, "blip"), (29.6, "whoosh_soft"), (30.0, "pop_low")] + [(30.3 + i * 0.045, "tick") for i in range(20)] + \
      [(31.4, "clank"), (31.6, "whoosh_rise"), (32.6, "clank"), (32.8, "blip"), (33.6, "blip"), (34.6, "coin_get"), (35.2, "jingle_up")]
SILENT = [(FIRE - 0.2, FIRE), (14.6, 14.8)]

def scene_at(t):
    if t < 7.0:
        z = 1 + 0.05 * in_out(seg(t, 0, 2.4)) + 0.06 * in_out(seg(t, 4.6, 7.0)); return run(t), 180, 320, z
    if t < 14.0:  # 제원 → 함미 발사대로 파고듦
        c = A(SIDE, "c5", 0, SDY); u = in_out(seg(t, 12.8, 14.0))
        z = 1 + 0.4 * (1 - out_cubic(seg(t, 7.0, 7.8))) + 5.0 * in_cubic(seg(t, 12.8, 14.0))
        return specs(t), 180 + (c[0] - 180) * u, 320 + (c[1] - 320) * u, z
    if t < 19.0:
        z = 1 + 1.6 * (1 - out_cubic(seg(t, 14.0, 14.6))) + 0.06 * seg(t, 15.3, 19.0); return salvo(t), 180, 320, z
    if t < 24.0:
        z = 1.1 - 0.1 * out_cubic(seg(t, 19.0, 20.0)); return fan(t), 180, 320, z
    if t < 30.0:
        z = 1 + 0.05 * in_out(seg(t, 24.0, 30.0)); return usage(t), 180, 320, z
    z = 1.08 - 0.08 * out_cubic(seg(t, 30.0, 31.4)); return truck_scene(t), 180, 320, z

BOUNDS = [(6.7, 7.0), (13.7, 14.0), (18.7, 19.0), (23.7, 24.0), (29.7, 30.0)]
def frame(t):
    im, cx, cy, z = scene_at(t); out = px.cam(im, cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: nim, ncx, ncy, nz = scene_at(b + 0.001); out = px.dissolve(out, px.cam(nim, ncx, ncy, nz), seg(t, a, b))
    return px.hud(px.shake(out, t, SHAKES), t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD100", SFX, SILENT, only=[0, 2, 3.0, 5, 10, 11.5, 15.0, 17, 20, 22.6, 25.5, 28, 33.5, 36.9])
    else: px.render_video(frame, T, OUT, "MD100", SFX, SILENT, bgm="battle"); print("done")
