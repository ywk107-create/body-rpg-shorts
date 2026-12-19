"""MD113 장사정포요격체계 LAMD (방어망 시뮬레이션, 픽셀 v2, 34초) → out/MD113/MD113.mp4 + contact.png
사용: python mil/px_md113.py [--preview]
흐름: 0초 밤 도시 옥상, 하늘에서 떨어지는 포탄 떼를 트럭 발사대의 요격미사일이 공중에서 막음(간판: 한국형 아이언돔 → 2029)
→ 레이더 판으로 줌인 → 레이더 화면: 한꺼번에 오는 포탄 궤적, 발사대·요격미사일 → 하늘 확대: 요격 순간(0.2초 무음)
→ 지키는 곳(수도권 중요시설) → 연구소 시험대(국방과학연구소 주관 국내 개발) → 달력 2031→2029(2026.4 방추위 의결, 시제품 전력화 목표)
→ 두 화면 비교(목표: 아이언돔보다 많은 표적 동시 교전) → 다시 밤 도시 + 대비 숫자 + 질문.
사실: 방위사업청 보도자료(2025-01-20)·헤럴드경제(2026-04-02)·코리아타임스/연합(2026-04-03)·자유아시아방송(2026-04-03)·코리아중앙데일리(2026-04-03) 중 2곳 이상.
트럭·발사대·레이더·요격미사일은 실제 장비 모양이 아닌 개략 그림. 발사대 수·배치 지역·요격률·사업비·탄두 방식은 넣지 않는다.
간판·칩은 카메라 뒤 고정층(overlay)에 그린다. 카메라·입자 30fps, 물체 12fps 스텝."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px
from px import (W, H, S, INK, NIGHT, STEEL, CREAM, GOLD, OLIVE, panel, screw, text, big, sign, tag, leader,
                seg, out_back, in_out, out_cubic, in_cubic, step, clamp, chip, dotted, burst, draw_parts, smoke, star, oval_shadow, sprite)
FPS, T = 30, 34.0
OUT = "out/MD113"
SKY = (INK, (18, 22, 36), (36, 42, 64))            # 밤하늘
GLASS = (INK, (24, 52, 70), (70, 120, 140))
SCOPE = ((14, 30, 20), (36, 74, 44), (96, 160, 96))  # 레이더 화면(녹색 형광)
_YS, _XS = np.mgrid[0:H, 0:W]

def paste(im, spr, x, y): im.paste(spr, (int(x), int(y)), spr); return im

# ---------------- 부품: 발사 트럭(개략) · 레이더 트레일러(개략) ----------------
DK = (INK, NIGHT[2], STEEL[1])
TRUCK = sprite(300, 112, [
    (("r", (8, 70, 292, 86)), DK),                                                  # 차대
    (("r", (6, 56, 226, 72)), OLIVE),                                               # 적재함
    (("r", (12, 40, 44, 58)), STEEL),                                               # 발사대 회전대
    ([(228, 18), (280, 18), (296, 48), (296, 88), (228, 88)], OLIVE),               # 운전석
    ([(248, 24), (278, 24), (290, 46), (248, 46)], (INK, SKY[1], SKY[2])),          # 창
    (("r", (140, 72, 190, 90)), STEEL),                                             # 연료통
    (("e", (22, 72, 60, 110)), DK), (("e", (64, 72, 102, 110)), DK), (("e", (196, 72, 234, 110)), DK), (("e", (244, 72, 282, 110)), DK),
    (("e", (35, 85, 47, 97)), STEEL), (("e", (77, 85, 89, 97)), STEEL), (("e", (209, 85, 221, 97)), STEEL), (("e", (257, 85, 269, 97)), STEEL),
], sh=4)
PIV = (28, 46)   # 트럭 안 발사대 회전축

RADAR = sprite(120, 120, [
    (("r", (10, 84, 110, 100)), OLIVE),                                             # 트레일러
    (("r", (52, 40, 62, 86)), STEEL),                                               # 받침
    ([(14, 6), (76, 0), (92, 62), (30, 72)], STEEL),                                # 평판 안테나(기울임)
    ([(22, 14), (70, 9), (82, 56), (34, 64)], (NIGHT[1], NIGHT[2], STEEL[1])),     # 안테나 면
    (("e", (16, 92, 44, 120)), DK), (("e", (76, 92, 104, 120)), DK),
], sh=4)
RPANEL = (52, 36)  # 레이더 면 중심(스프라이트 기준)

def launcher_box(d, bx, by, ang, L=176, Hh=44):
    """기울어진 발사관 상자(3단 명암 직접 그림). 앞쪽 끝 중심(포구)을 돌려줌"""
    c, s = math.cos(ang), math.sin(ang); u = (c, -s); n = (-s, -c)
    P = lambda a, b: (bx + a * u[0] + b * n[0], by + a * u[1] + b * n[1])
    d.polygon([P(0, 0), P(L, 0), P(L, Hh), P(0, Hh)], fill=OLIVE[1], outline=INK)
    d.polygon([P(0, 0), P(L, 0), P(L, 6), P(0, 6)], fill=OLIVE[0])                  # 아랫면 그늘
    d.line([P(2, Hh - 2), P(L - 2, Hh - 2)], fill=OLIVE[2])                          # 윗면 빛
    for a in (30, 70, 110, 150): d.line([P(a, 4), P(a, Hh - 4)], fill=OLIVE[0])      # 보강대
    d.polygon([P(L - 6, 0), P(L, 0), P(L, Hh), P(L - 6, Hh)], fill=STEEL[1], outline=INK)  # 앞 덮개
    return P(L + 2, Hh / 2)

# ---------------- 도시 배경(밤) ----------------
BLD = [(-10, 46, 150), (34, 30, 110), (62, 40, 200), (100, 26, 130), (124, 50, 170), (172, 30, 120), (200, 44, 230), (242, 30, 150), (270, 46, 186), (314, 50, 136)]
def city(t, hy=470, glow=True):
    im = px.canvas(SKY[1]); im = px.dither(im, [0, 0, W, 140], SKY[0], 0.55)
    if glow: im = px.dither(im, [0, 300, W, hy], SKY[2], 0.3); im = px.dither(im, [0, 380, W, hy], GOLD[0], 0.12)
    d = ImageDraw.Draw(im); r = np.random.RandomState(5)
    for _ in range(40): d.point((r.randint(0, W), r.randint(0, 220)), fill=CREAM[0])
    d.ellipse([292, 50, 318, 76], fill=CREAM[1], outline=INK); d.chord([292, 50, 318, 76], 300, 120, fill=CREAM[2])
    for k, (x, w_, h_) in enumerate(BLD):                                            # 먼 빌딩 숲
        y0 = hy - h_; d.rectangle([x, y0, x + w_, hy], fill=NIGHT[1], outline=INK); d.line([x + 1, y0 + 1, x + 1, hy], fill=NIGHT[2])
        d.rectangle([x + w_ - 4, y0 + 1, x + w_ - 1, hy], fill=NIGHT[0])
        rr = np.random.RandomState(k)
        for yy in range(y0 + 8, hy - 6, 10):
            for xx in range(x + 5, x + w_ - 6, 8):
                v = rr.rand()
                if v < 0.35: d.rectangle([xx, yy, xx + 2, yy + 3], fill=GOLD[1] if v < 0.12 else GOLD[0])
    d.rectangle([0, hy, W, H], fill=NIGHT[0]); d.line([0, hy, W, hy], fill=NIGHT[2])
    return im

def rooftop(im, t):
    """전경: 크게 잘린 옥상 난간 + 오른쪽 안테나 기둥 + 왼쪽 물탱크"""
    d = ImageDraw.Draw(im); y = 556
    d.rectangle([0, y, W, H], fill=STEEL[0], outline=INK); d.line([0, y + 1, W, y + 1], fill=STEEL[1], width=2)
    for x in range(10, W, 46): d.rectangle([x, y - 34, x + 5, y], fill=NIGHT[2], outline=INK)
    d.rectangle([0, y - 36, W, y - 31], fill=STEEL[1], outline=INK); d.line([0, y - 35, W, y - 35], fill=STEEL[2])
    im = px.dither(im, [0, y + 8, W, H], INK, 0.4); d = ImageDraw.Draw(im)
    d.rectangle([334, 250, 348, H], fill=NIGHT[1], outline=INK); d.line([337, 252, 337, H], fill=NIGHT[2])
    for k in range(4): d.line([326, 280 + k * 30, 356, 280 + k * 30], fill=STEEL[1], width=2)
    if int(t * 2) % 2 == 0: d.rectangle([338, 244, 344, 250], fill=GOLD[2], outline=INK)  # 항공등 깜박
    d.ellipse([-40, 470, 50, 560], fill=STEEL[1], outline=INK); d.chord([-40, 470, 50, 560], 200, 300, fill=STEEL[2]); d.rectangle([-40, 520, 50, 560], fill=STEEL[0], outline=INK)
    return im

# ---------------- 포탄·요격 ----------------
TRX, TRY, ANG = 40, 372, math.radians(52)   # 트럭 위치(왼쪽 위 기준), 발사관 각도
def muzzle():
    bx, by = TRX + PIV[0], TRY + PIV[1]; c, s = math.cos(ANG), math.sin(ANG)
    return (bx + 178 * c - 22 * s, by - 178 * s - 22 * c)
SHOTS = [(0.3, (120, 210)), (1.1, (214, 150)), (1.9, (276, 240)), (2.7, (166, 270)), (3.3, (250, 190)), (3.9, (96, 160))]  # (발사 시각, 요격점)
FLY = 0.8
def shell_path(i, hit):
    x, y = hit; return px.arc_pts((-40 - 30 * (i % 3), 40 + 30 * (i % 2)), (x + 60, y + 140), 60, 40)

def sky_fight(im, t):
    d = ImageDraw.Draw(im); mz = muzzle(); parts = []; puffs = []
    for i, (tl, hit) in enumerate(SHOTS):
        th = tl + FLY; sp = shell_path(i, hit)
        # 포탄: 요격점까지 날아옴(전체 경로의 70% 지점 = 요격점 근처)
        u_hit = 0.62; us = u_hit * seg(t, tl - 1.0, th)
        if t < th:
            dotted(d, sp, us, c=GOLD[0], on=2, off=3); x, y, a = px.point_on(sp, us)
            d.ellipse([x - 5, y - 4, x + 5, y + 4], fill=STEEL[1], outline=INK); d.rectangle([x - 1, y - 4, x + 1, y + 4], fill=GOLD[1]); d.point((x - 3, y - 2), fill=STEEL[2])
        hp = px.point_on(sp, u_hit)[:2]
        # 요격미사일: 포구 → 요격점(위로 솟는 곡선)
        if tl <= t < th:
            u = in_out(seg(t, tl, th)); ctrl = (mz[0] + 10, mz[1] - 160)
            pts = [((1 - k) ** 2 * mz[0] + 2 * (1 - k) * k * ctrl[0] + k * k * hp[0], (1 - k) ** 2 * mz[1] + 2 * (1 - k) * k * ctrl[1] + k * k * hp[1]) for k in (j / 30 for j in range(31))]
            dotted(d, pts, u, c=CREAM[0], on=4, off=2); x, y, a = px.point_on(pts, u)
            px.rocket2d(d, x, y, 28, 7, a, ramp=CREAM, flame=True, t=t)
        puffs.append((tl, mz[0], mz[1], 4, 22, -20, -10, 1.2))
        parts += burst(30 + i, th, 14, hp[0], hp[1], 90, 0, 180, g=80, life=0.8)
        if th <= t < th + 0.15: star(d, hp[0], hp[1], 16)
        if th + 0.15 <= t < th + 1.6: im = smoke(im, [(th, hp[0], hp[1], 4, 18, 4, 10, 1.6)], t, NIGHT[2]); d = ImageDraw.Draw(im)
    im = smoke(im, puffs, t, STEEL[1], STEEL[2]); d = ImageDraw.Draw(im)
    draw_parts(d, parts, t, GOLD)
    return im

def truck_scene(t, fire=True):
    ts = step(t); im = city(t, hy=486); d = ImageDraw.Draw(im)
    for x in range(-20, W, 40): d.rectangle([x + (t * 0) % 40, 500, x + 18, 502], fill=NIGHT[2])   # 도로 차선
    if fire: im = sky_fight(im, t)
    d = ImageDraw.Draw(im)
    im = oval_shadow(im, TRX + 150, TRY + 112, 150, 7, 0.7); im = oval_shadow(im, 290, TRY + 82, 56, 5, 0.6)
    paste(im, RADAR, 232, TRY - 36); d = ImageDraw.Draw(im)
    rk = 0 if not fire else (1 if any(0 <= ts - tl < 0.17 for tl, _ in SHOTS) else 0)   # 발사 반동(12fps 2프레임)
    paste(im, TRUCK, TRX, TRY + rk); launcher_box(d, TRX + PIV[0], TRY + PIV[1] + rk, ANG)
    return rooftop(im, t)

# ---------------- 1) 0~5.2초: 떨어지는 포탄 떼를 공중에서 ----------------
def hook(t):
    im = truck_scene(t); d = ImageDraw.Draw(im)
    if 2.9 <= step(t) < 4.2: leader(d, [TRX + 120, TRY + 10, 120, 330]); tag(im, (60, 314), "요격미사일 발사대")
    return im

def ov_hook(o, t):
    ts = step(t); y = int(-8 * (1 - out_back(seg(ts, 0.0, 0.3))))
    if ts < 2.6:
        s = sign(o, [96, 18 + y, 346, 118 + y], "한국형 아이언돔")
        if ts < 0.6: big(o, (221, 78 + y), "?", CREAM[0], scale=3)
        elif ts < 1.4: big(o, (221, 78 + y), f"{2031 - int(2 * seg(ts, 0.6, 1.4))}", CREAM[0], scale=2)
        else: bx = big(o, (205, 78 + y), "2029", GOLD[1], scale=2); text(s, (bx[2] + 4, bx[3] - 14), "목표", INK, px.FB11)
    else:
        y = int(-150 + 150 * out_back(seg(ts, 2.6, 3.0)))
        s = sign(o, [96, 18 + y, 346, 118 + y], "장사정포요격체계"); big(o, (221, 78 + y), "LAMD", GOLD[1], scale=2)
        chip(o, (14, 130), "개략 그림", ramp=STEEL)

# ---------------- 2) 5.2~10.6초: 레이더 화면 ----------------
SC = (24, 120, 336, 452)   # 화면 상자
SCO = (180, 440)           # 레이더 원점(화면 아래 가운데)
def scope(im, t, box=SC, n=6, seed=1, t0=5.2, show_int=True, labels=False):
    """레이더 화면: 격자·쓸고 가는 빛줄기(30fps)·포탄 궤적(점선)·요격 궤적. n = 동시에 보이는 표적 수"""
    base = im.copy(); d = ImageDraw.Draw(im); x0, y0, x1, y1 = box; ox, oy = (x0 + x1) // 2, y1 - 12; lx, ly = x1 - 26, y1 - 12
    d.rectangle(box, fill=SCOPE[0], outline=INK)
    for k in range(1, 5): r_ = (y1 - y0) * k / 4.4; d.arc([ox - r_, oy - r_, ox + r_, oy + r_], 180, 360, fill=SCOPE[1])
    for a in range(200, 360, 30): g = math.radians(a); d.line([ox, oy, ox + math.cos(g) * (y1 - y0), oy + math.sin(g) * (y1 - y0)], fill=SCOPE[1])
    sw = math.radians(180 + (t * 120) % 180)                                         # 쓸고 가는 선
    mm = ((_XS - ox) ** 2 + (_YS - oy) ** 2 < (y1 - y0) ** 2) & (_YS < oy) & (_XS > x0) & (_XS < x1) & (_YS > y0)
    ang = np.arctan2(_YS - oy, _XS - ox) % (2 * math.pi); dd = (sw - ang) % (2 * math.pi)
    im = px.dither_mask(im, mm & (dd < 0.5), SCOPE[1], 0.5); im = px.dither_mask(im, mm & (dd < 0.08), SCOPE[2], 0.9); d = ImageDraw.Draw(im)
    r = np.random.RandomState(seed); w_, h_ = x1 - x0, y1 - y0; tracks = []
    for i in range(n):
        st = (x0 + 6, y0 + 10 + r.rand() * h_ * 0.4); en = (x0 + w_ * (0.35 + 0.6 * r.rand()), y1 - h_ * (0.15 + 0.2 * r.rand()))
        pts = px.arc_pts(st, en, h_ * 0.15, 30); ph = (t - t0) * 0.16 + r.rand() * 0.5; u = 0.25 + (ph % 0.6)
        dotted(d, pts, u, c=SCOPE[1], on=2, off=2); bx, by, _ = px.point_on(pts, u)
        d.rectangle([bx - 3, by - 3, bx + 3, by + 3], fill=GOLD[1], outline=INK); d.point((bx - 1, by - 1), fill=GOLD[2]); tracks.append((bx, by))
        if show_int and t - t0 > 2.8:
            v = seg(t, t0 + 2.8 + 0.25 * i, t0 + 4.4 + 0.25 * i); ix, iy = lx + (bx - lx) * in_out(v), ly + (by - ly) * in_out(v)
            if v > 0: d.line([lx, ly, ix, iy], fill=CREAM[0]); d.rectangle([ix - 2, iy - 2, ix + 2, iy + 2], fill=CREAM[2], outline=INK)
    d.rectangle([ox - 4, oy - 4, ox + 4, oy + 4], fill=SCOPE[2], outline=INK)                     # 레이더 기호
    if show_int: d.polygon([(lx - 6, ly + 4), (lx + 6, ly + 4), (lx + 6, ly - 2), (lx - 2, ly - 8)], fill=CREAM[1], outline=INK)  # 발사대 기호
    out = base; out.paste(im.crop((x0, y0, x1 + 1, y1 + 1)), (x0, y0))
    return out, tracks

def console(t):
    ts = step(t); im = px.canvas(NIGHT[0]); im = px.dither(im, [0, 0, W, 470], NIGHT[1], 0.5); d = ImageDraw.Draw(im)
    for x in range(0, W, 60): d.line([x, 0, x, 110], fill=NIGHT[2])                 # 벽 판
    d.rectangle([0, 100, W, 106], fill=STEEL[0], outline=INK)                         # 케이블 선반
    panel(d, [SC[0] - 10, SC[1] - 10, SC[2] + 10, SC[3] + 10], STEEL, bevel=2)
    for sx, sy in ((SC[0] - 5, SC[1] - 5), (SC[2] + 5, SC[1] - 5), (SC[0] - 5, SC[3] + 5), (SC[2] + 5, SC[3] + 5)): screw(d, sx, sy)
    im, tracks = scope(im, t); d = ImageDraw.Draw(im)
    # 전경: 콘솔 책상 + 손잡이 + 스위치 + 헤드셋 + 머그컵
    d.polygon([(0, 480), (W, 480), (W, H), (0, H)], fill=STEEL[0], outline=INK); d.line([0, 481, W, 481], fill=STEEL[2], width=2)
    im = px.dither(im, [0, 500, W, H], INK, 0.3); d = ImageDraw.Draw(im)
    for k in range(5): x = 40 + k * 30; d.ellipse([x - 8, 492, x + 8, 508], fill=STEEL[1], outline=INK); d.line([x, 494, x + 4 * math.cos(k + t), 500], fill=INK, width=2)
    for k in range(6): x = 210 + k * 14; on = (int(t * 3) + k) % 3 == 0; d.rectangle([x, 494, x + 8, 504], fill=GOLD[1] if on else NIGHT[2], outline=INK)
    d.arc([270, 520, 330, 580], 180, 360, fill=INK, width=5); d.ellipse([262, 540, 282, 570], fill=NIGHT[2], outline=INK); d.ellipse([318, 540, 338, 570], fill=NIGHT[2], outline=INK)
    d.rectangle([20, 530, 48, 566], fill=CREAM[0], outline=INK); d.arc([44, 538, 58, 556], 270, 90, fill=INK, width=3); d.line([24, 532, 24, 564], fill=CREAM[2])
    d.rectangle([24, 534, 44, 538], fill=GOLD[0])
    # 라벨
    if 5.8 <= ts < 8.0:
        bx, by = max(tracks, key=lambda p: p[1]); leader(d, [bx, by + 4, bx, 470]); tag(im, (int(min(bx, W - 70)) - 16, 462), "포탄 궤적")
    if ts >= 8.0:
        leader(d, [SCO[0], SCO[1] - 2, SCO[0], 470]); tag(im, (SCO[0] - 30, 462), "레이더")
    if ts >= 8.4:
        leader(d, [SC[2] - 26, SC[3] - 14, SC[2] - 26, 470]); tag(im, (SC[2] - 60, 462), "발사대")
    if ts >= 8.8:
        bx, by = tracks[2]; leader(d, [bx - 4, by + 10, 70, 300]); tag(im, (16, 300), "요격미사일")
    return im

def ov_console(o, t):
    ts = step(t)
    if ts < 8.0:
        y = int(-150 + 150 * out_back(seg(ts, 5.2, 5.6)))
        s = sign(o, [70, 14 + y, 290, 92 + y], "레이더가 보는 것"); text(s, (180, 52 + y), "저고도·동시다발 포탄", INK, px.FB11, "mt")
    else:
        y = int(-150 + 150 * out_back(seg(ts, 8.0, 8.4)))
        s = sign(o, [40, 14 + y, 320, 92 + y], "구성(개략)"); text(s, (180, 52 + y), "레이더 → 발사대 → 요격미사일", INK, px.FB11, "mt")

# ---------------- 3) 10.6~13.4초: 요격 순간 확대 ----------------
HIT = 12.0
def intercept(t):
    ts = step(t); im = px.canvas(SKY[1]); im = px.dither(im, [0, 0, W, 200], SKY[0], 0.5); im = px.dither(im, [0, 380, W, 560], SKY[2], 0.35)
    d = ImageDraw.Draw(im)
    for k in range(4):                                                               # 흘러가는 구름(30fps)
        x = (k * 120 - t * 30) % 480 - 60; y = 120 + k * 90; d.ellipse([x, y, x + 110, y + 24], fill=SKY[2], outline=INK); d.arc([x + 8, y + 2, x + 90, y + 14], 190, 330, fill=STEEL[1])
    for k, (x, y, tt) in enumerate(((60, 260, 10.9), (300, 180, 11.4), (250, 420, 12.6))):  # 먼 곳 요격 섬광
        if tt <= t < tt + 0.12: star(d, x, y, 8)
    u = seg(t, 10.6, HIT)
    # 포탄: 왼쪽 위에서 / 요격미사일: 아래에서
    sx, sy = 40 + 140 * u, 120 + 170 * u; mx, my = 250 - 60 * u, 560 - 270 * u
    if t < HIT:
        dotted(d, [(sx - 140 * u, sy - 170 * u), (sx, sy)], 1.0, c=GOLD[0], on=3, off=3, phase=t * 60)
        d.ellipse([sx - 20, sy - 11, sx + 20, sy + 11], fill=STEEL[1], outline=INK); d.chord([sx - 20, sy - 11, sx + 20, sy + 11], 180, 300, fill=STEEL[2]); d.chord([sx - 20, sy - 11, sx + 20, sy + 11], 20, 160, fill=STEEL[0]); d.rectangle([sx - 4, sy - 11, sx + 2, sy + 11], fill=GOLD[1], outline=INK)
        im = smoke(im, [(10.6 + k * 0.1, 250 - 60 * seg(10.6 + k * 0.1, 10.6, HIT), 560 - 270 * seg(10.6 + k * 0.1, 10.6, HIT), 4, 18, 0, 6, 1.0) for k in range(14)], t, STEEL[1], STEEL[2]); d = ImageDraw.Draw(im)
        px.rocket2d(d, mx, my, 84, 18, math.atan2(-270, -60), ramp=CREAM, flame=True, t=t)
    else:
        k = ts - HIT
        if k < 0.17: star(d, 190, 290, 60 if k < 0.09 else 40)                          # squash: 첫 프레임 크게
        im = smoke(im, [(HIT, 190, 290, 10, 70, 0, 10, 1.4), (HIT, 170, 300, 6, 46, -20, 16, 1.4)], t, NIGHT[2], STEEL[1]); d = ImageDraw.Draw(im)
        draw_parts(d, burst(7, HIT, 40, 190, 290, 200, 0, 180, g=120, life=1.0), t, GOLD)
    # 전경: 크게 잘린 빌딩 꼭대기 실루엣
    d.polygon([(0, H), (0, 548), (70, 548), (70, 500), (130, 500), (130, 560), (220, 560), (220, 530), (290, 530), (290, 552), (W, 552), (W, H)], fill=NIGHT[0], outline=INK)
    for x in range(8, 64, 12): d.rectangle([x, 560, x + 4, 566], fill=GOLD[0])
    d.line([100, 500, 100, 450], fill=NIGHT[2], width=2); d.rectangle([97, 444, 103, 450], fill=GOLD[1] if int(t * 2) % 2 else NIGHT[2], outline=INK)
    if ts >= 11.0 and t < HIT: leader(d, [sx + 10, sy + 6, 150, 250]); tag(im, (110, 236), "포탄")
    if ts >= 11.3 and t < HIT: leader(d, [mx + 12, my, 300, my]); tag(im, (W - 10, int(my) - 8), "요격미사일", anchor="r")
    return im

def ov_intercept(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 10.6, 11.0)))
    s = sign(o, [80, 14 + y, 280, 92 + y], "떨어지기 전에"); text(s, (180, 52 + y), "공중에서 요격", INK, px.FB11, "mt")

# ---------------- 4) 13.4~17초: 지키는 곳 ----------------
def shield(t):
    ts = step(t); im = city(t, hy=430); d = ImageDraw.Draw(im)
    # 중경: 중요시설(개략) — 둥근 지붕 건물·발전소 굴뚝·다리
    panel(d, [40, 250, 120, 430], STEEL, bevel=2)                                     # 유리 빌딩(개략)
    for yy in range(262, 424, 12):
        for xx in range(48, 112, 12): d.rectangle([xx, yy, xx + 6, yy + 6], fill=GLASS[1] if (xx + yy) % 36 else GOLD[1])
    d.line([80, 250, 80, 214], fill=STEEL[2], width=2); d.rectangle([77, 208, 83, 214], fill=GOLD[2], outline=INK)
    panel(d, [124, 380, 176, 430], OLIVE, bevel=1)                                    # 변전 설비(개략)
    for x in (132, 148, 164): d.rectangle([x - 3, 360, x + 3, 380], fill=CREAM[0], outline=INK); d.line([x, 356, x, 360], fill=INK)
    for x in (200, 228): d.polygon([(x, 430), (x + 6, 320), (x + 18, 320), (x + 24, 430)], fill=STEEL[1], outline=INK); d.line([x + 7, 322, x + 3, 428], fill=STEEL[2])
    im = smoke(im, [(-1 + k * 0.8, 212 + 28 * (k % 2), 318, 4, 16, 6, -30, 2.4) for k in range(6)], 1.0 + (t % 2.4), STEEL[1]); d = ImageDraw.Draw(im)
    d.rectangle([250, 400, W, 410], fill=STEEL[1], outline=INK)
    for x in range(256, W, 22): d.line([x, 410, x + 11, 430], fill=STEEL[0], width=2); d.line([x + 22, 410, x + 11, 430], fill=STEEL[0], width=2)
    im = oval_shadow(im, 180, 432, 170, 6, 0.6)
    # 방패 돔: 점선 반원이 그려지고(12fps) 안쪽은 아주 옅은 디더
    u = out_cubic(seg(ts, 13.8, 15.2)); cx, cy, R = 180, 432, 200
    pts = [(cx + R * math.cos(math.pi + math.pi * k / 60), cy + R * 0.9 * math.sin(math.pi + math.pi * k / 60)) for k in range(61)]
    dotted(d, pts, u, c=GOLD[2], on=4, off=3, phase=t * 20); dotted(d, [(x, y + 1) for x, y in pts], u, c=GOLD[1], on=4, off=3, phase=t * 20)
    if u >= 1: im = px.dither_mask(im, ((_XS - cx) / R) ** 2 + ((_YS - cy) / (R * 0.9)) ** 2 < 1, GOLD[0], 0.03); d = ImageDraw.Draw(im)
    if ts >= 14.4: leader(d, [70, 300, 40, 228]); tag(im, (16, 210), "국가 중요시설")
    if ts >= 15.0: leader(d, [214, 340, 280, 260]); tag(im, (W - 12, 244), "군사 중요시설", anchor="r")
    d.rectangle([0, 440, W, 512], fill=SKY[1]); d.line([0, 440, W, 440], fill=STEEL[1])          # 강
    for k in range(14): yy = 446 + k * 5; xx = (k * 53 - t * 18) % W; d.line([xx, yy, xx + 8 + k, yy], fill=GOLD[0] if k % 3 == 0 else SKY[2])
    im = px.dither(im, [0, 440, W, 470], SKY[2], 0.2); d = ImageDraw.Draw(im)
    # 전경: 강가 둔치 풀·가로등(크게 잘림)
    d.polygon([(0, H), (0, 520), (120, 500), (W, 530), (W, H)], fill=OLIVE[0], outline=INK); im = px.dither(im, [0, 520, W, H], INK, 0.35); d = ImageDraw.Draw(im)
    for x in range(4, W, 9): d.line([x, 520 - (x % 5), x + 2, 510 - (x % 7)], fill=OLIVE[1])
    d.rectangle([310, 380, 318, H], fill=NIGHT[1], outline=INK); d.rectangle([300, 370, 328, 380], fill=GOLD[2], outline=INK)
    return im

def ov_shield(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 13.4, 13.8)))
    s = sign(o, [70, 14 + y, 290, 92 + y], "지키는 곳"); text(s, (180, 52 + y), "수도권 국가·군사 중요시설", INK, px.FB11, "mt")

# ---------------- 5) 17~20.8초: 연구소 시험대 ----------------
COAT = (CREAM[0], CREAM[1], CREAM[2])
def person(coat=COAT):
    return sprite(56, 140, [
        ([(14, 140), (18, 86), (38, 86), (42, 140)], (INK, NIGHT[2], STEEL[1])),
        ([(6, 96), (10, 40), (28, 30), (46, 40), (50, 96)], coat),
        (("e", (16, 4, 40, 32)), (GOLD[0], CREAM[0], CREAM[1])),
        (("e", (14, 2, 42, 16)), (INK, NIGHT[2], STEEL[1])),
    ], sh=4)
ENG = person(); ENG2 = px.mirror(person((NIGHT[1], STEEL[1], STEEL[2])))
MSL = sprite(260, 60, [
    ([(0, 24), (210, 24), (258, 30), (210, 36), (0, 36)], CREAM),                   # 몸통(개략)
    ([(0, 24), (20, 4), (34, 4), (30, 24)], STEEL), ([(0, 36), (20, 56), (34, 56), (30, 36)], STEEL),   # 꼬리 날개
    ([(150, 24), (160, 14), (170, 14), (168, 24)], STEEL),
    (("r", (60, 24, 66, 36)), OLIVE), (("r", (190, 24, 194, 36)), OLIVE),
], sh=3)
def lab(t):
    ts = step(t); im = px.canvas(NIGHT[1]); im = px.dither(im, [0, 0, W, 200], NIGHT[0], 0.5); d = ImageDraw.Draw(im)
    for x in range(0, W, 72): panel(d, [x, 60, x + 70, 380], NIGHT, bevel=1)          # 벽 판
    d.rectangle([0, 30, W, 40], fill=STEEL[0], outline=INK); d.line([180, 40, 180, 120], fill=STEEL[1], width=2); d.polygon([(172, 120), (188, 120), (184, 132), (176, 132)], fill=GOLD[1], outline=INK)  # 천장 크레인
    panel(d, [250, 150, 340, 230], STEEL, bevel=2); d.rectangle([256, 156, 334, 224], fill=SCOPE[0], outline=INK)  # 모니터
    pts = [(258 + k * 3, 200 - 30 * math.sin(k * 0.3 + t * 3) * math.exp(-k * 0.03)) for k in range(25)]; d.line(pts, fill=SCOPE[2])
    d.rectangle([0, 380, W, H], fill=NIGHT[2]); d.line([0, 380, W, 380], fill=STEEL[2]); im = px.dither(im, [0, 380, W, 470], NIGHT[1], 0.4); d = ImageDraw.Draw(im)
    for x in range(-40, W, 60): d.line([x, H, x + 120, 380], fill=NIGHT[1])
    # 시험대 + 미사일(개략)
    im = oval_shadow(im, 180, 404, 150, 7, 0.7); d = ImageDraw.Draw(im)
    for x in (80, 260): d.polygon([(x - 20, 404), (x - 8, 320), (x + 8, 320), (x + 20, 404)], fill=STEEL[1], outline=INK); d.line([x - 7, 322, x - 17, 402], fill=STEEL[2])
    my = 280 + int(2 * math.sin(ts * 4)) * (ts < 17.6)
    paste(im, MSL, 50, my); d = ImageDraw.Draw(im)
    paste(im, ENG, 10, 280); paste(im, ENG2, 296, 278); d = ImageDraw.Draw(im)
    # 공구 수레(소품)
    panel(d, [210, 420, 290, 470], STEEL, bevel=1); d.rectangle([214, 426, 238, 434], fill=GOLD[1], outline=INK); d.ellipse([214, 468, 226, 480], fill=INK); d.ellipse([274, 468, 286, 480], fill=INK)
    if ts >= 17.8: leader(d, [200, my + 30, 200, 250]); tag(im, (140, 236), "시제품(개략)")
    # 전경: 크게 잘린 난간·상자
    d.rectangle([0, 520, W, 528], fill=GOLD[0], outline=INK); d.line([0, 521, W, 521], fill=GOLD[1])
    for x in range(20, W, 80): d.rectangle([x, 528, x + 6, H], fill=GOLD[0], outline=INK)
    panel(d, [-20, 540, 120, H + 10], OLIVE, bevel=2); d.line([0, 560, 110, 560], fill=OLIVE[0], width=2)
    return im

def ov_lab(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 17.0, 17.4)))
    s = sign(o, [50, 14 + y, 310, 92 + y], "누가 만드나"); text(s, (180, 52 + y), "국방과학연구소 주관 국내 개발", INK, px.FB11, "mt")

# ---------------- 6) 20.8~25초: 달력 2031 → 2029 ----------------
STAMP = 22.8
def calendar(t):
    ts = step(t); im = px.canvas(NIGHT[1]); im = px.dither(im, [0, 300, W, 470], NIGHT[2], 0.3); d = ImageDraw.Draw(im)
    for y in range(40, 470, 48): d.line([0, y, W, y], fill=NIGHT[0])                # 벽지 줄
    d.ellipse([290, 70, 340, 120], fill=CREAM[1], outline=INK); d.line([315, 95, 315, 78], fill=INK, width=2); d.line([315, 95, 328, 100], fill=INK, width=2)  # 시계
    # 달력(가운데, 크게)
    x0, y0, x1, y1 = 60, 150, 300, 430
    d.rectangle([x0 + 4, y0 + 4, x1 + 4, y1 + 4], fill=INK); panel(d, [x0, y0, x1, y1], CREAM, bevel=2)
    d.rectangle([x0, y0, x1, y0 + 34], fill=GOLD[0], outline=INK)
    for cx in (100, 180, 260): d.ellipse([cx - 6, y0 - 8, cx + 6, y0 + 4], fill=STEEL[1], outline=INK)
    text(d, (180, y0 + 10), "시제품 전력화 목표", CREAM[2], px.FB11, "mt")
    flip = seg(ts, 21.6, 22.4); yr = 2031 if flip < 0.5 else 2030 if flip < 1 else 2029
    if 0 < flip < 1:                                                                  # 넘어가는 장(12fps)
        k = (flip * 2) % 1; hh = int((y1 - y0 - 40) * (1 - k)); d.rectangle([x0 + 6, y0 + 40, x1 - 6, y0 + 40 + hh], fill=CREAM[2], outline=INK)
    big(im, (180, 270), str(yr), GOLD[1] if yr == 2029 else INK, scale=3, shadow=CREAM[0])
    for k in range(7): d.rectangle([x0 + 18 + k * 30, 340, x0 + 34 + k * 30, 352], fill=CREAM[0])
    for k in range(7): d.rectangle([x0 + 18 + k * 30, 362, x0 + 34 + k * 30, 374], fill=CREAM[0])
    if ts >= STAMP:                                                                    # 도장
        g = out_back(seg(ts, STAMP, STAMP + 0.25), 2.6); r_ = int(46 * g); sq = 0.7 if ts < STAMP + 0.17 else 1.0
        cx, cy = 250, 390; d.ellipse([cx - r_, cy - r_ * sq, cx + r_, cy + r_ * sq], outline=GOLD[1], width=3)
        if g > 0.8: text(d, (cx, cy - 6), "2년 당김", GOLD[1], px.FB11, "mt")
    # 전경: 책상 모서리 + 서류철 + 펜꽂이 + 스탠드
    d.polygon([(0, 480), (W, 470), (W, H), (0, H)], fill=OLIVE[0], outline=INK); d.line([0, 481, W, 471], fill=OLIVE[1], width=2); im = px.dither(im, [0, 500, W, H], INK, 0.35); d = ImageDraw.Draw(im)
    panel(d, [30, 490, 150, 520], CREAM, bevel=1); panel(d, [36, 480, 146, 494], (GOLD[0], GOLD[1], GOLD[2]), bevel=1)
    d.rectangle([290, 450, 316, 486], fill=STEEL[1], outline=INK); d.line([296, 450, 290, 420], fill=GOLD[1], width=2); d.line([306, 450, 312, 424], fill=CREAM[1], width=2)
    d.line([200, 480, 230, 420], fill=STEEL[1], width=3); d.polygon([(214, 420), (250, 410), (250, 428)], fill=STEEL[2], outline=INK)
    return im

def ov_calendar(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 20.8, 21.2)))
    s = sign(o, [40, 14 + y, 320, 92 + y], "2026년 4월 결정"); text(s, (180, 52 + y), "방위사업추진위원회 의결", INK, px.FB11, "mt")

# ---------------- 7) 25~29.6초: 개발 목표 — 동시에 더 많은 표적 ----------------
def compare(t):
    ts = step(t); im = px.canvas(NIGHT[0]); im = px.dither(im, [0, 0, W, 470], NIGHT[1], 0.5); d = ImageDraw.Draw(im)
    for x in range(0, W, 60): d.line([x, 0, x, 140], fill=NIGHT[2])
    for k, (bx, n) in enumerate(((10, 3), (186, 3 + int(5 * seg(ts, 26.2, 27.6))))):
        box = (bx + 8, 170, bx + 156, 420); panel(d, [box[0] - 8, box[1] - 8, box[2] + 8, box[3] + 8], STEEL, bevel=2)
        im, _ = scope(im, t, box, n=n, seed=4 + k, t0=25.0, show_int=False); d = ImageDraw.Draw(im)
    tag(im, (18, 440), "아이언돔", ramp=STEEL); tag(im, (194, 440), "LAMD 목표")
    if ts >= 27.6: chip(im, (194, 140), "표적 더 많이 동시에")
    d.polygon([(0, 480), (W, 480), (W, H), (0, H)], fill=STEEL[0], outline=INK); d.line([0, 481, W, 481], fill=STEEL[2], width=2); im = px.dither(im, [0, 500, W, H], INK, 0.3); d = ImageDraw.Draw(im)
    for k in range(8): x = 30 + k * 40; d.ellipse([x - 7, 494, x + 7, 508], fill=STEEL[1], outline=INK)
    d.rectangle([150, 520, 210, 560], fill=NIGHT[2], outline=INK); d.line([154, 524, 206, 524], fill=STEEL[1])
    return im

def ov_compare(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 25.0, 25.4)))
    s = sign(o, [40, 14 + y, 320, 92 + y], "개발 목표(계획)"); text(s, (180, 52 + y), "아이언돔보다 더 많은 표적 동시에", INK, px.FB11, "mt")

# ---------------- 8) 29.6~34초: 다시 밤 도시 ----------------
def ending(t): return truck_scene(t, fire=False)
def ov_end(o, t):
    ts = step(t); u = out_back(seg(ts, 29.6, 30.1)); yy = int(18 - 140 * (1 - u))
    s = sign(o, [6, yy, 354, yy + 100], "시제품 전력화 목표")
    big(o, (88, yy + 64), "2031", CREAM[0], scale=2); big(o, (268, yy + 64), "2029", GOLD[1], scale=2)
    d_ = ImageDraw.Draw(o); d_.line([150, yy + 64, 196, yy + 64], fill=INK, width=3); d_.polygon([(204, yy + 64), (194, yy + 57), (194, yy + 71)], fill=INK)
    if ts >= 30.6: chip(o, (14, yy + 110), "2026년 12월 기준", ramp=STEEL)

# ---------------- 타임라인 ----------------
CAPS = [(0, 2.6, "떨어지는 포탄 떼, 미사일로 막는다?", "미사일로"), (2.6, 5.2, "'한국형 아이언돔', 장사정포요격체계", "장사정포요격체계"),
        (5.2, 8.0, "레이더가 한꺼번에 오는 포탄을 잡아내고", "한꺼번에"), (8.0, 10.6, "발사대에서 요격미사일이 솟아오른다", "요격미사일"),
        (10.6, 13.4, "땅에 떨어지기 전, 공중에서 막는다", "공중에서"), (13.4, 17.0, "지키는 곳은 수도권의 중요시설", "수도권"),
        (17.0, 20.8, "국방과학연구소 주관, 국내 연구개발", "국내 연구개발"), (20.8, 25.0, "시제품 전력화 목표를 2029년으로 당겼다", "2029년으로"),
        (25.0, 29.6, "목표는 아이언돔보다 많은 표적을 동시에", "많은 표적"), (29.6, T, "3년 뒤 수도권 하늘, 달라져 있을까?", "3년 뒤")]
SHAKES = [(SHOTS[0][0] + FLY, 2), (HIT, 3), (STAMP, 3)]
SFX = [(0.0, "whoosh_rise")] + [(tl, "launch_roar" if i == 0 else "whoosh_soft") for i, (tl, _) in enumerate(SHOTS)] + [(tl + FLY, "boom" if i == 0 else "pop_low") for i, (tl, _) in enumerate(SHOTS)] + \
      [(0.6 + i * 0.4, "tick") for i in range(2)] + [(1.4, "clank"), (2.6, "pop_low"), (3.0, "blip"), (4.2, "whoosh_rise"), (5.2, "radar_ping"), (6.4, "radar_ping"), (7.6, "radar_ping"), (5.8, "pop_8bit"), (8.0, "pop_low"), (8.0, "lock_beep"), (8.8, "pop_8bit")] + \
      [(10.6, "whoosh_rise"), (11.0, "pop_8bit"), (HIT, "boom"), (HIT + 0.02, "hit_crunch"), (13.4, "pop_low"), (13.8, "whoosh_soft"), (14.4, "blip"), (15.0, "blip"), (17.0, "pop_low"), (17.8, "clank"),
       (20.8, "pop_low")] + [(21.6 + i * 0.4, "tick") for i in range(3)] + [(STAMP, "hit_crunch"), (STAMP + 0.05, "clank"), (25.0, "pop_low"), (26.2, "radar_ping"), (27.6, "blip"), (29.6, "pop_low"), (30.1, "jingle_up")]
SILENT = [(HIT - 0.2, HIT), (STAMP - 0.2, STAMP)]

ZIN = (4.2, 5.2)
RC = (232 + RPANEL[0], TRY - 36 + RPANEL[1])   # 레이더 면(화면 좌표)
def scene_at(t):
    if t < ZIN[0]:
        z = 1.0 + 0.06 * in_out(seg(t, 0, ZIN[0])); return hook(t), 180, 360, z, ov_hook
    if t < ZIN[1]:  # 레이더 판 속으로 파고듦(연속 줌)
        u = in_cubic(seg(t, ZIN[0], ZIN[1])); return hook(t), 180 + (RC[0] - 180) * u, 360 + (RC[1] - 360) * u, 1.06 + 4.0 * u, ov_hook
    if t < 10.6:
        z = 1.0 + 0.5 * (1 - out_cubic(seg(t, ZIN[1], ZIN[1] + 0.8))) + 0.06 * in_out(seg(t, 8.0, 10.6)); return console(t), 180, 300, z, ov_console
    if t < 13.4:
        z = 1.0 + 0.12 * in_out(seg(t, 10.6, HIT)) - 0.08 * out_cubic(seg(t, HIT, 13.4)); return intercept(t), 190, 300, z, ov_intercept
    if t < 17.0:
        z = 1.08 - 0.08 * out_cubic(seg(t, 13.4, 14.4)); return shield(t), 180, 330, z, ov_shield
    if t < 20.8:
        z = 1.0 + 0.06 * in_out(seg(t, 17.0, 20.8)); return lab(t), 180, 330, z, ov_lab
    if t < 25.0: return calendar(t), 180, 320, 1.0, ov_calendar
    if t < 29.6:
        z = 1.04 - 0.04 * out_cubic(seg(t, 25.0, 25.8)); return compare(t), 180, 320, z, ov_compare
    z = 1.0 + 0.05 * in_out(seg(t, 29.6, T)); return ending(t), 180, 380, z, ov_end

def overlay(out, t, fn):
    """간판·칩: 카메라 줌·흔들림과 무관하게 화면에 고정(줌으로 글자가 잘리지 않게)"""
    h = Image.new("RGB", (W, H), (255, 0, 255)); fn(h, t)
    key = (np.asarray(h) == (255, 0, 255)).all(-1); O = np.asarray(out).copy(); U = np.asarray(px.up(h))
    K = np.repeat(np.repeat(~key, S, 0), S, 1); O[K] = U[K]; return Image.fromarray(O)

BOUNDS = [(5.0, 5.2), (10.3, 10.6), (13.1, 13.4), (16.7, 17.0), (20.5, 20.8), (24.7, 25.0), (29.3, 29.6)]
def frame(t):
    im, cx, cy, z, ov = scene_at(t); out = px.cam(im, cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: nim, ncx, ncy, nz, _ = scene_at(b + 0.001); out = px.dissolve(out, px.cam(nim, ncx, ncy, nz), seg(t, a, b))
    out = px.shake(out, t, SHAKES); out = overlay(out, t, ov); return px.hud(out, t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD113", SFX, SILENT, only=[0, 1.2, 2, 3.5, 4.8, 5, 7, 9.5, 11.5, 12.05, 15, 19, 21.9, 23.5, 27.8, 31, 33.9])
    else: px.render_video(frame, T, OUT, "MD113", SFX, SILENT, bgm="stealth"); print("done")
