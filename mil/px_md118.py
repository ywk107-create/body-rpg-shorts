"""MD118 낙하산은 어떻게 속도를 줄일까 (원리 과학, 픽셀 v2, 34초) → out/MD118/MD118.mp4 + contact.png
사용: python mil/px_md118.py [--preview]
흐름: 0초 구름 위 엎드린 자세로 떨어지는 사람 + 속도계 간판(시속 약 200km) → 몸 아래 공기로 줌인한 단면: 공기 알갱이가 몸을 밀어 올림,
무게 화살표(고정)와 공기 저항 화살표(속도 제곱으로 커짐), 속도 2배 → 저항 4배, 같아지면 더는 안 빨라짐(종단속도 그래프 평평)
→ 다시 밖: 낙하산이 펴짐(충격 전 0.2초 무음, squash & stretch) → 넓어진 면적, 낮은 속도에서 힘이 같아짐 → 해 질 녘 강하장: 군 강하용 둥근 낙하산
초속 약 6~7m, 새 낙하산 면적 28% 더 넓게·덜 흔들리게 → 착지 + 대비 한 줄.
사실: NASA Glenn(항력 방정식·종단속도), 위키백과(Terminal velocity·T-10·T-11), EBSCO Research Starters(Mathematics of skydiving),
미 육군(army.mil 2007·2012) 중 2곳 이상 일치한 것만. 낙하산·사람은 특정 장비가 아닌 개략 그림(표식 없음). 사출좌석·수송기 투하 순서는 다루지 않음(MD01·MD73).
간판·칩은 카메라 뒤 고정층(overlay)에 그린다. 카메라·입자 30fps, 물체 12fps 스텝."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px
from px import (W, H, S, INK, NIGHT, STEEL, CREAM, GOLD, OLIVE, panel, screw, text, big, sign, tag, leader,
                seg, out_back, in_out, out_cubic, in_cubic, step, clamp, chip, dotted, burst, draw_parts, star, oval_shadow, sprite)
FPS, T = 30, 34.0
OUT = "out/MD118"
SKY = ((26, 30, 52), (52, 58, 88), (104, 104, 128))    # 해 질 녘 높은 하늘
DUSK = ((120, 70, 52), (190, 112, 70), (236, 170, 104))  # 지평선 노을
FIELD = ((24, 32, 20), (44, 58, 32), (72, 90, 50))     # 들판
SKIN = ((92, 70, 56), (150, 112, 88), (196, 156, 124))
RED = ((110, 26, 22), (190, 44, 34), (236, 96, 72))
_YS, _XS = np.mgrid[0:H, 0:W]

def paste(im, spr, x, y): im.paste(spr, (int(x), int(y)), spr); return im

# ---------------- 사람(엎드린 자세, 아래에서 올려다봄) ----------------
SUIT = (INK, OLIVE[0], OLIVE[1])
DIVER = sprite(200, 150, [
    ([(70, 70), (8, 40), (2, 54), (64, 88)], SUIT), ([(130, 70), (192, 40), (198, 54), (136, 88)], SUIT),     # 팔
    ([(80, 100), (40, 146), (56, 150), (94, 112)], SUIT), ([(120, 100), (160, 146), (144, 150), (106, 112)], SUIT),  # 다리
    (("e", (66, 50, 134, 118)), SUIT),                                                                        # 몸통
    (("r", (84, 96, 116, 104)), (INK, STEEL[0], STEEL[1])),                                                   # 허리 끈
    (("e", (82, 14, 118, 56)), (INK, NIGHT[2], STEEL[1])),                                                    # 헬멧
    (("e", (88, 30, 112, 50)), GOLD), ], sh=4)                                                                 # 고글
DSMALL = DIVER.resize((100, 75), Image.NEAREST)

def canopy_spr(w, h, ramp=OLIVE, vent=True, cross=False):
    """둥근 낙하산(돔) 스프라이트. cross=True면 가장자리가 넓게 퍼진 모양(개략)"""
    if cross: pts = [(0, h * 0.82), (w * 0.08, h * 0.30), (w * 0.30, h * 0.04), (w * 0.70, h * 0.04), (w * 0.92, h * 0.30), (w, h * 0.82), (w * 0.80, h * 0.70), (w * 0.62, h), (w * 0.38, h), (w * 0.20, h * 0.70)]
    else: pts = [(0, h), (w * 0.04, h * 0.45), (w * 0.22, h * 0.10), (w * 0.5, 0), (w * 0.78, h * 0.10), (w * 0.96, h * 0.45), (w, h)]
    sp = sprite(w + 4, h + 4, [([(x + 2, y + 2) for x, y in pts], ramp)], sh=max(3, h // 6))
    d = ImageDraw.Draw(sp)
    for k in range(1, 6):  # 천 조각(gore) 솔기
        x = 2 + w * k / 6; d.line([w / 2 + 2, 4, x, h + 1], fill=ramp[0])
    return sp

# ---------------- 1) 구름 위 자유낙하 (0~5.2초, 16.4~22초) ----------------
def sky_bg(t, spd=1.0, seed=4):
    im = px.canvas(SKY[0]); im = px.dither(im, [0, 120, W, H], SKY[1], 0.4); im = px.dither(im, [0, 380, W, H], SKY[2], 0.3)
    d = ImageDraw.Draw(im); r = np.random.RandomState(seed)
    # 아래 먼 땅(밭 격자)이 천천히 커짐
    gy = 520; d.rectangle([0, gy, W, H], fill=FIELD[1])
    for k in range(-4, 12): x = 180 + (k * 50 - 180) * (1 + 0.04 * t); d.line([180 + (k * 50 - 180) * 0.6, gy, x, H], fill=FIELD[0])
    for y in (540, 568, 606): d.line([0, y, W, y], fill=FIELD[2] if y == 540 else FIELD[0])
    im = px.dither(im, [0, gy, W, gy + 20], SKY[2], 0.5); d = ImageDraw.Draw(im)
    # 구름 덩이: 위로 지나감(30fps, 낙하 속도만큼)
    for k in range(7):
        x = r.randint(-40, 320); y0 = r.randint(0, 800); w_ = r.randint(80, 150)
        y = (y0 - t * 260 * spd) % 900 - 160
        d.ellipse([x, y, x + w_, y + w_ * 0.4], fill=CREAM[0], outline=INK); d.ellipse([x + 10, y + 4, x + w_ - 20, y + w_ * 0.25], fill=CREAM[1])
        im = px.dither(im, [x, int(y + w_ * 0.28), x + w_, int(y + w_ * 0.4)], SKY[2], 0.5); d = ImageDraw.Draw(im)
    # 속도선(30fps)
    for k in range(26):
        x = r.randint(0, W); y = (r.randint(0, 700) - t * 900 * spd) % 700 - 30; L = 20 + 30 * spd
        d.line([x, y, x, y + L], fill=CREAM[1] if k % 3 else SKY[2])
    return im

HIT = 17.0
CX, CY = 180, 330
def freefall(t):
    ts = step(t); opened = t >= HIT
    spd = 1.0 if not opened else 0.15 + 0.85 * (1 - out_cubic(seg(t, HIT, HIT + 1.2)))
    im = sky_bg(t if not opened else HIT + (t - HIT) * 0.2, spd)
    wob = int(3 * math.sin(ts * 9)) if not opened else 0
    if opened:  # 낙하산: 펴지며 넘쳤다 제자리(squash & stretch)
        u = seg(ts, HIT, HIT + 0.5); k = out_back(u, 2.6)
        w_ = int(40 + 250 * k); h_ = int(30 + 110 * k * (1.25 if u < 0.25 else 1.0))
        cy = CY - 40 - int(150 * min(1, k)); cp = canopy_spr(max(20, w_), max(16, h_))
        d = ImageDraw.Draw(im)
        for sx in (0.04, 0.3, 0.7, 0.96): d.line([CX - w_ / 2 + w_ * sx, cy + h_, CX + (sx - 0.5) * 30, CY - 20], fill=CREAM[1])
        im = paste(im, cp, CX - cp.width / 2, cy)
    im = paste(im, DIVER, CX - 100, CY - 75 + wob)
    d = ImageDraw.Draw(im)
    if HIT <= t < HIT + 0.15: star(d, CX, CY - 120, 30, (CREAM[0], CREAM[1], CREAM[2]))
    if opened and ts >= 19.4:   # 면적 지시선
        leader(d, [CX + 110, CY - 150, 300, 160]); tag(im, (W - 10, 150), "넓어진 면적", anchor="r")
    if not opened and ts >= 2.6: leader(d, [CX - 70, CY - 30, 50, 200]); tag(im, (14, 186), "엎드린 자세")
    # 전경: 크게 잘린 구름 가장자리(위로 빠르게)
    fy = (-(t * 520 * spd)) % 1200 - 300
    d.ellipse([-120, fy, 140, fy + 120], fill=CREAM[1], outline=INK); d.ellipse([240, fy + 600, 480, fy + 720], fill=CREAM[1], outline=INK)
    im = px.dither(im, [0, int(fy + 80), 140, int(fy + 120)], CREAM[0], 0.5)
    return im

def ov_free(o, t):
    ts = step(t); y = int(-6 * (1 - out_back(seg(ts, 0.0, 0.3))))
    if ts < 16.4:
        s = sign(o, [80, 14 + y, 280, 120 + y], "떨어지는 속도")
        if ts < 0.3: bx = big(o, (170, 80 + y), "?", CREAM[0], scale=3)
        else:
            n = int(200 * out_cubic(seg(ts, 0.3, 1.6))); bx = big(o, (166, 80 + y), f"{n}", GOLD[1] if n == 200 else CREAM[0], scale=2)
        text(s, (bx[2] + 3, bx[3] - 26), "km/h", INK, px.FB11); text(s, (bx[2] + 3, bx[3] - 13), "약", INK, px.FB11)
        if ts >= 2.6: chip(o, (W - 14, 130), "펴면 시속 20km대", anchor="r")
    else:
        s = sign(o, [80, 14, 280, 120], "떨어지는 속도")
        if ts < HIT: n = 200
        else: n = int(200 - 178 * out_cubic(seg(ts, HIT, HIT + 1.4)))
        bx = big(o, (166, 80), f"{n}", GOLD[1] if ts >= HIT + 1.4 else CREAM[0], scale=2)
        text(s, (bx[2] + 3, bx[3] - 26), "km/h", INK, px.FB11); text(s, (bx[2] + 3, bx[3] - 13), "약", INK, px.FB11)

# ---------------- 2) 몸 아래 공기 단면 (5.2~16.4초) ----------------
def arrow_v(d, x, y0, y1, c, w=10):
    up = y1 < y0; d.rectangle([x - w // 2, min(y0, y1 + (8 if up else -8)), x + w // 2, max(y0, y1 + (8 if up else -8))], fill=c[1], outline=INK)
    d.line([x - w // 2 + 2, min(y0, y1), x - w // 2 + 2, max(y0, y1)], fill=c[2])
    tip = y1; d.polygon([(x - w - 4, tip + (14 if up else -14)), (x, tip), (x + w + 4, tip + (14 if up else -14))], fill=c[1], outline=INK)

def vfun(ts):
    """설명용 속도(0~1): 5.6초부터 빨라지다 12.4초 근처에서 평평(종단속도)"""
    u = seg(ts, 5.6, 12.4); return 1 - (1 - u) ** 2.2

def section(t):
    ts = step(t); im = px.canvas(SKY[0]); im = px.dither(im, [0, 0, W, H], SKY[1], 0.35); d = ImageDraw.Draw(im)
    v = vfun(ts)
    # 몸 아랫면(크게 잘린 실루엣, 위쪽) — 배·팔 일부
    d.polygon([(0, 0), (W, 0), (W, 150), (290, 176), (220, 196), (140, 198), (70, 182), (0, 160)], fill=OLIVE[1], outline=INK)
    im = px.dither(im, [0, 150, W, 200], OLIVE[0], 0.5); d = ImageDraw.Draw(im)
    d.line([(0, 162), (70, 184), (140, 200), (220, 198), (290, 178), (W, 152)], fill=INK, width=2)
    d.rectangle([120, 120, 240, 134], fill=STEEL[0], outline=INK); d.rectangle([170, 116, 190, 138], fill=STEEL[2], outline=INK)  # 버클(소품)
    # 공기 알갱이: 아래에서 위로 몰려와 몸에 부딪혀 옆으로 흩어짐. 속도·개수 ∝ v
    r = np.random.RandomState(6); n = 24 + int(40 * v)
    for i in range(n):
        x0 = r.uniform(30, 330); ph = r.uniform(0, 1); sp = 0.6 + 1.6 * v
        u = (ph + t * sp * 0.5) % 1.0; y = 620 - 430 * u
        x = x0 + (x0 - 180) * 0.6 * max(0, (u - 0.8) / 0.2)
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=CREAM[1], outline=INK); d.point((x - 1, y - 2), fill=CREAM[2])
        if v > 0.3: d.line([x, y + 6, x, y + 6 + 14 * v], fill=SKY[2])
    # 힘 화살표: 무게(아래, 고정), 공기 저항(위, v^2)
    drag = v * v
    arrow_v(d, 120, 210, 210 + 150, RED); arrow_v(d, 240, 360, 360 - 150 * drag, GOLD) if drag > 0.03 else None
    tag(im, (120, 384), "무게", anchor="l") if ts >= 6.0 else None
    if ts >= 6.4: tag(im, (W - 20, 384), "공기 저항", anchor="r")
    # 소품: 손목 고도계(왼쪽 아래)·그래프 판(오른쪽 아래)
    d = ImageDraw.Draw(im); gx, gy = 66, 520
    d.rounded_rectangle([gx - 34, gy - 34, gx + 34, gy + 34], 8, fill=STEEL[1], outline=INK); d.ellipse([gx - 26, gy - 26, gx + 26, gy + 26], fill=INK)
    for k in range(8): g = k * math.pi / 4; d.point((gx + math.sin(g) * 20, gy - math.cos(g) * 20), fill=CREAM[1])
    a = -t * 1.6; d.line([gx, gy, gx + math.sin(a) * 18, gy - math.cos(a) * 18], fill=GOLD[1], width=2)
    panel(d, [190, 440, 346, 588], STEEL, bevel=2); d.rectangle([200, 452, 336, 576], fill=INK)
    for sx, sy in ((194, 444), (342, 444), (194, 584), (342, 584)): screw(d, sx, sy)
    d.line([208, 568, 330, 568], fill=STEEL[1]); d.line([208, 568, 208, 460], fill=STEEL[1])
    pts = []; nn = int(40 * seg(ts, 5.6, 13.6))
    for k in range(nn + 1): q = k / 40; pts.append((208 + 120 * q, 566 - 96 * (1 - (1 - q) ** 2.2)))
    if len(pts) > 1: d.line(pts, fill=GOLD[1], width=2)
    text(d, (212, 456), "속도", CREAM[1], px.F11); text(d, (330, 570), "시간", CREAM[1], px.F11, "rb")
    if ts >= 12.4: d.line([208, 470, 330, 470], fill=CREAM[0]); text(d, (330, 474), "종단속도", CREAM[2], px.F11, "ra")
    if ts >= 10.8: im = px.dither_mask(im, ((_XS - 180) ** 2 + (_YS - 285) ** 2 < 70 ** 2), GOLD[0], 0.06 * (1 + math.sin(t * 6)))
    return im

def ov_sec(o, t):
    ts = step(t)
    if ts < 8.0:
        y = int(-150 + 150 * out_back(seg(ts, 5.2, 5.6)))
        s = sign(o, [60, 14 + y, 300, 96 + y], "몸 아래 공기를 잘라 보면"); text(s, (180, 54 + y), "빠를수록 세게 밀어 올린다", INK, px.FB11, "mt")
    elif ts < 10.8:
        y = int(-150 + 150 * out_back(seg(ts, 8.0, 8.4)))
        s = sign(o, [40, 14 + y, 320, 110 + y], "속도 2배면 공기 저항")
        big(o, (90, 70 + y), "×2", CREAM[0], scale=2); d_ = ImageDraw.Draw(o); d_.line([140, 70 + y, 190, 70 + y], fill=INK, width=3); d_.polygon([(196, 70 + y), (186, 63 + y), (186, 77 + y)], fill=INK)
        big(o, (250, 70 + y), "×4", GOLD[1] if ts >= 9.0 else CREAM[0], scale=2)
    elif ts < 13.6:
        y = int(-150 + 150 * out_back(seg(ts, 10.8, 11.2)))
        s = sign(o, [60, 14 + y, 300, 96 + y], "저항 = 무게가 되면"); text(s, (180, 54 + y), "더는 빨라지지 않는다", INK, px.FB11, "mt")
    else:
        y = int(-150 + 150 * out_back(seg(ts, 13.6, 14.0)))
        s = sign(o, [60, 14 + y, 300, 120 + y], "종단속도(엎드린 자세)")
        bx = big(o, (160, 80 + y), "200", GOLD[1], scale=2); text(s, (bx[2] + 3, bx[3] - 26), "km/h", INK, px.FB11); text(s, (bx[2] + 3, bx[3] - 13), "약", INK, px.FB11)

# ---------------- 3) 해 질 녘 강하장 (22~34초) ----------------
DOME = canopy_spr(110, 60); DOME_S = canopy_spr(70, 38); WIDE = canopy_spr(140, 66, ramp=(INK, OLIVE[1], OLIVE[2]), cross=True)
TROOP = sprite(30, 50, [([(3, 2), (8, 2), (11, 18), (7, 20)], SUIT), ([(27, 2), (22, 2), (19, 18), (23, 20)], SUIT),   # 들어 올린 팔
                        ([(10, 32), (14, 32), (13, 49), (8, 49)], SUIT), ([(16, 32), (20, 32), (22, 49), (17, 49)], SUIT),   # 다리
                        (("e", (9, 14, 21, 36)), SUIT), (("e", (10, 4, 20, 15)), (INK, NIGHT[2], STEEL[1])),                  # 몸통·헬멧
                        (("r", (10, 26, 20, 29)), (INK, STEEL[0], STEEL[1]))], sh=2)
def hanging(im, cp, cx, top, sway):
    d = ImageDraw.Draw(im); w_, h_ = cp.width, cp.height; py = top + h_ + 44
    for sx in (0.05, 0.35, 0.65, 0.95): d.line([cx - w_ / 2 + w_ * sx, top + h_ - 2, cx + sway, py], fill=CREAM[1])
    im = paste(im, cp, cx - w_ / 2, top); im = paste(im, TROOP, cx + sway - 15, py - 4); return im

def dropzone(t):
    ts = step(t); im = px.canvas(SKY[0]); im = px.dither(im, [0, 100, W, 360], SKY[1], 0.5)
    im = px.dither(im, [0, 300, W, 420], DUSK[0], 0.35); im = px.dither(im, [0, 370, W, 430], DUSK[1], 0.3); d = ImageDraw.Draw(im)
    d.chord([210, 380, 300, 470], 180, 360, fill=DUSK[2], outline=INK)   # 지는 해
    d.polygon([(0, 430), (60, 404), (130, 420), (200, 398), (280, 416), (360, 400), (360, 440), (0, 440)], fill=FIELD[0], outline=INK)  # 먼 산
    d.rectangle([0, 440, W, H], fill=FIELD[1]); im = px.dither(im, [0, 440, W, 470], FIELD[0], 0.5); im = px.dither(im, [0, 520, W, H], FIELD[2], 0.15); d = ImageDraw.Draw(im)
    # 소품: 풍향 자루·착지 표지판·먼 트럭 실루엣
    d.line([300, 520, 300, 456], fill=STEEL[1], width=3); fl = 3 * math.sin(t * 5)
    d.polygon([(300, 458), (342, 462 + fl), (340, 474 + fl), (300, 472)], fill=RED[1], outline=INK); d.line([316, 459, 316, 473], fill=CREAM[2], width=3)
    d.rectangle([30, 496, 92, 510], fill=CREAM[1], outline=INK); d.rectangle([56, 510, 64, 528], fill=STEEL[1], outline=INK)
    d.polygon([(110, 452), (150, 452), (156, 442), (176, 442), (182, 452), (186, 462), (110, 462)], fill=FIELD[0], outline=INK)
    for x in (122, 170): d.ellipse([x - 5, 458, x + 5, 468], fill=INK)
    # 내려오는 낙하산들(12fps로 내려옴, 30fps 흔들림)
    rate = 26
    for k, (x, y0, sp, ph) in enumerate(((70, 40, DOME_S, 0.0), (300, -20, DOME_S, 1.3), (250, 150, DOME_S, 2.1))):
        y = y0 + (ts - 22.0) * rate * 0.7; im = hanging(im, sp, x, y, 3 * math.sin(t * 1.4 + ph))
    lead = 200 + (ts - 22.0) * rate
    cp = DOME if ts < 25.0 else WIDE
    sway = 6 * math.sin(t * 1.6) if ts < 25.0 else 2 * math.sin(t * 1.6)
    if ts < 31.0: im = hanging(im, cp, 160, lead - 170, sway)
    else:  # 착지: 사람은 땅에, 낙하산은 천천히 꺼짐
        u = seg(ts, 31.0, 32.0); im = oval_shadow(im, 170, 556, 30, 5, 0.7)
        flat = canopy_spr(140, max(10, int(66 * (1 - u) + 10)), ramp=(INK, OLIVE[1], OLIVE[2]), cross=u < 0.5)
        im = paste(im, flat, 200, 556 - flat.height); im = paste(im, TROOP, 156, 512)
    d = ImageDraw.Draw(im)
    if 22.6 <= ts < 25.0: leader(d, [160, lead - 140, 90, 176]); tag(im, (20, 162), "둥근 낙하산")
    if 25.4 <= ts < 31.0: leader(d, [130, lead - 120, 60, 420]); tag(im, (14, 418), "더 넓은 덮개")
    # 전경: 크게 잘린 풀숲
    r = np.random.RandomState(8)
    for k in range(40):
        x = r.randint(-10, W + 10); h_ = r.randint(40, 110); sw = 4 * math.sin(t * 2 + k)
        d.polygon([(x - 6, H), (x + sw, H - h_), (x + 6, H)], fill=FIELD[0] if k % 2 else FIELD[2], outline=INK)
    return im

def ov_dz(o, t):
    ts = step(t)
    if ts < 25.0:
        y = int(-150 + 150 * out_back(seg(ts, 22.0, 22.4)))
        s = sign(o, [70, 14 + y, 290, 120 + y], "군 강하용, 1초에"); bx = big(o, (168, 80 + y), "6~7", GOLD[1], scale=2); text(s, (bx[2] + 3, bx[3] - 22), "m", INK, px.FB22)
        text(s, (bx[0] - 4, bx[3] - 13), "약", INK, px.FB11, "ra")
    elif ts < 31.0:
        y = int(-150 + 150 * out_back(seg(ts, 25.0, 25.4)))
        s = sign(o, [60, 14 + y, 300, 120 + y], "새 낙하산(미 육군 T-11)"); bx = big(o, (196, 76 + y), "+28%", GOLD[1], scale=2); text(s, (bx[0] - 6, bx[3] - 22), "면적", INK, px.FB22, "ra")
        if ts >= 28.0: chip(o, (W - 14, 560), "덜 흔들리게 설계", ramp=STEEL, anchor="r")
    else:
        u = out_back(seg(ts, 31.0, 31.5)); yy = int(14 - 200 * (1 - u))
        s = sign(o, [14, yy, 346, yy + 150], "같은 사람, 떨어지는 속도")
        big(o, (150, yy + 62), "약 200", CREAM[0], scale=2); text(s, (262, yy + 56), "km/h", INK, px.FB22, "lm"); text(s, (262, yy + 78), "자유낙하", INK, px.FB11, "lm")
        big(o, (150, yy + 120), "20~25", GOLD[1], scale=2); text(s, (262, yy + 114), "km/h", INK, px.FB22, "lm"); text(s, (262, yy + 136), "낙하산", INK, px.FB11, "lm")

# ---------------- 타임라인 ----------------
CAPS = [(0, 2.6, "시속 200km로 떨어지는 몸, 어떻게 멈출까?", "시속 200km"), (2.6, 5.2, "낙하산을 펴면 시속 20km대까지 느려진다", "20km대"),
        (5.2, 8.0, "떨어질수록 공기가 세게 밀어 올린다", "공기"), (8.0, 10.8, "속도가 2배면 공기 저항은 4배", "4배"),
        (10.8, 13.6, "저항이 무게와 같아지면 더 빨라지지 않는다", "같아지면"), (13.6, 16.4, "이게 종단속도, 엎드리면 시속 약 200km", "종단속도"),
        (16.4, 19.4, "낙하산이 펴지면 공기를 받는 면적이 커진다", "면적"), (19.4, 22.0, "넓을수록 낮은 속도에서 힘이 같아진다", "넓을수록"),
        (22.0, 25.0, "군 강하용 낙하산은 1초에 약 6~7m", "6~7m"), (25.0, 28.0, "새 낙하산은 면적을 28% 넓혀 더 천천히", "28%"),
        (28.0, 31.0, "펴질 때 덜 흔들리게도 설계됐다", "덜 흔들리게"), (31.0, T, "하늘에서 뛰어내린다면, 몇 초 만에 펴고 싶나요?", "몇 초")]
SHAKES = [(HIT, 3)]
SFX = [(0.0, "whoosh_rise"), (0.05, "pop_low")] + [(0.3 + i * 0.1, "tick") for i in range(13)] + [(1.6, "clank"), (2.6, "blip"), (4.2, "whoosh_rise"), (5.2, "pop_low"), (5.6, "whoosh_soft"), (6.0, "pop_8bit"), (6.4, "pop_8bit")] + \
      [(8.0, "pop_low"), (8.6, "blip"), (9.0, "coin_get"), (10.8, "pop_low"), (12.4, "lock_beep"), (13.6, "pop_low"), (14.0, "clank"), (16.2, "whoosh_rise")] + \
      [(HIT, "hit_crunch"), (HIT + 0.02, "whoosh_soft")] + [(HIT + 0.1 + i * 0.1, "tick") for i in range(12)] + [(19.4, "pop_8bit"), (21.8, "whoosh_soft"), (22.0, "pop_low"), (22.6, "pop_8bit")] + \
      [(25.0, "pop_low"), (25.4, "pop_8bit"), (28.0, "blip"), (31.0, "clank"), (31.5, "jingle_up")]
SILENT = [(HIT - 0.2, HIT)]

ZIN = (4.2, 5.2)
def scene_at(t):
    if t < ZIN[0]:
        z = 1.0 + 0.08 * in_out(seg(t, 0, ZIN[0])); return freefall(t), 180, 330, z, ov_free
    if t < ZIN[1]:  # 몸 아랫면으로 파고듦(연속 줌 → 공기 단면)
        u = in_cubic(seg(t, ZIN[0], ZIN[1])); return freefall(t), 180, 330 + 40 * u, 1.08 + 3.6 * u, ov_free
    if t < 16.4:
        z = 1 + 0.5 * (1 - out_cubic(seg(t, ZIN[1], ZIN[1] + 0.8))) + 0.06 * in_out(seg(t, 10.8, 13.6)); return section(t), 180, 320, z, ov_sec
    if t < 22.0:
        z = 1.12 - 0.12 * out_cubic(seg(t, HIT, HIT + 1.0)) if t >= HIT else 1.12; cy = 300 if t >= HIT else 330
        return freefall(t), 180, cy - 30 * out_cubic(seg(t, HIT, HIT + 1.0)), z, ov_free
    z = 1.0 + 0.06 * in_out(seg(t, 22.0, 31.0)) - 0.04 * out_cubic(seg(t, 31.0, 32.0)); return dropzone(t), 180, 330, z, ov_dz

def overlay(out, t, fn):
    """간판·칩: 카메라 줌·흔들림과 무관하게 화면에 고정(줌으로 글자가 잘리지 않게)"""
    h = Image.new("RGB", (W, H), (255, 0, 255)); fn(h, t)
    key = (np.asarray(h) == (255, 0, 255)).all(-1); O = np.asarray(out).copy(); U = np.asarray(px.up(h))
    K = np.repeat(np.repeat(~key, S, 0), S, 1); O[K] = U[K]; return Image.fromarray(O)

BOUNDS = [(16.1, 16.4), (21.7, 22.0)]
def frame(t):
    im, cx, cy, z, ov = scene_at(t); out = px.cam(im, cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: nim, ncx, ncy, nz, _ = scene_at(b + 0.001); out = px.dissolve(out, px.cam(nim, ncx, ncy, nz), seg(t, a, b))
    out = px.shake(out, t, SHAKES); out = overlay(out, t, ov); return px.hud(out, t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD118", SFX, SILENT, only=[0, 2, 4.8, 5.4, 7, 9.5, 12, 15, 16.95, 17.3, 20, 23, 27, 30, 33.9])
    else: px.render_video(frame, T, OUT, "MD118", SFX, SILENT, bgm="daily3"); print("done")
