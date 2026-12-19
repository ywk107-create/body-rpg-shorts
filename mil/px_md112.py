"""MD112 비행운의 정체 (픽셀 v2, 34초, 원리 과학) → out/MD112/MD112.mp4 + contact.png
사용: python mil/px_md112.py [--preview]
흐름: 0초 높은 하늘, 옆에서 따라 나는 제트기 뒤 하얀 줄(간판 높이 8~12km) → 노즐 속으로 줌인한 배기 단면: 수증기·이산화탄소·그을음
→ 온도계 영하 40도 안팎 → 그을음에 맺혀 얼어 얼음 결정 → 겨울 초소 병사의 입김(같은 원리)
→ 위·아래 두 하늘: 건조하면 몇 분, 습하면 몇 시간 남아 퍼짐 → 권운처럼 번지는 줄 → 대비 + 질문.
사실: 미 환경보호청(EPA) 비행운 안내, Scientific American(2001), IEEE Technology Navigator, DLR, EBSCO Research Starters, 위키백과에서 2곳 이상 일치한 것만.
제트기는 특정 기종이 아닌 개략 그림. 간판·칩은 카메라 뒤 고정층(overlay)에 그린다."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px
from px import (W, H, S, INK, NIGHT, STEEL, CREAM, GOLD, SEA, panel, screw, text, big, sign, tag, leader,
                seg, out_back, in_out, out_cubic, in_cubic, step, clamp, chip, dotted, star, oval_shadow, sprite)
FPS, T = 30, 34.0
OUT = "out/MD112"
SKY = ((16, 24, 46), (34, 52, 88), (84, 112, 150))     # 높은 하늘(짙은 남색)
GLASS = (INK, (24, 52, 70), (70, 120, 140))
_YS, _XS = np.mgrid[0:H, 0:W]

def paste(im, spr, x, y): im.paste(spr, (int(x), int(y)), spr); return im

# ---------------- 제트기(개략, 오른쪽을 봄) ----------------
_JW, _JH, _OX, _OY = 340, 120, 175, 76
def _p(pts): return [(x + _OX, y + _OY) for x, y in pts]
JET = sprite(_JW, _JH, [
    (_p([(-150, 4), (-112, 4), (-140, 18), (-160, 18)]), STEEL),                                   # 수평 꼬리
    (_p([(-150, -6), (-108, -14), (-92, -14), (-128, -64), (-150, -64)]), STEEL),                    # 수직 꼬리
    (_p([(-158, -9), (-120, -15), (40, -17), (104, -12), (160, 0), (104, 9), (-120, 11), (-158, 8)]), STEEL),  # 동체
    (_p([(-70, 4), (24, 4), (-34, 32), (-90, 32)]), (INK, NIGHT[2], STEEL[1])),                     # 날개(아래 그늘)
    (_p([(20, 2), (70, 2), (60, 12), (14, 12)]), (INK, NIGHT[2], STEEL[1])),                        # 공기흡입구
    (("e", (40 + _OX, -30 + _OY, 104 + _OX, -8 + _OY)), GLASS),                                     # 조종석 창
    (("r", (-168 + _OX, -9 + _OY, -156 + _OX, 9 + _OY)), (INK, NIGHT[2], STEEL[1])),                 # 노즐
], sh=4)
NOZ = (-168, 0)   # 노즐 끝(기체 기준)

def jet(im, cx, cy, sc=1.0):
    """cx,cy = 기체 중심. sc<1이면 작게(nearest). 노즐 끝 좌표를 돌려줌"""
    sp = JET if sc == 1.0 else JET.resize((int(_JW * sc), int(_JH * sc)), Image.NEAREST)
    paste(im, sp, cx - _OX * sc, cy - _OY * sc); return (cx + NOZ[0] * sc, cy + NOZ[1] * sc)

def trail(im, x0, y0, L, life=1.0, spread=0.06, r0=2.0, gap=10, dense=0.95):
    """노즐(x0,y0)에서 왼쪽으로 L px 비행운: 뒤로 갈수록 굵어지고(spread), life<1이면 끝쪽이 옅어져 끊긴다.
    3단: 가운데 밝음, 아래쪽 그늘 디더, 위 가장자리 하이라이트. 노즐 바로 뒤 gap px는 비어 있음(아직 얼지 않은 구간)"""
    if L <= gap: return im
    d_ = (x0 - _XS).astype(float); on = (d_ > gap) & (d_ < L)
    r = r0 + d_ * spread; dy = _YS - y0
    core = on & (np.abs(dy) < r)
    fade = np.clip(1.0 - (d_ - L * life) / max(1.0, L * (1 - life) + 1), 0, 1) if life < 1 else np.ones_like(d_)
    dn = np.where(d_ < L * life, dense, dense * fade)
    m = core & (px.BT < dn)
    a = np.array(im); a[m] = CREAM[1]
    a[m & (dy > r * 0.35)] = SKY[2]                      # 아래 그늘
    a[m & (np.abs(dy) < r * 0.3)] = CREAM[2]             # 가운데 밝음
    return Image.fromarray(a)

# ---------------- 배경·전경 ----------------
def high_sky(hy=470, t=0.0, seed=2):
    """높은 하늘 3단 디더 + 아래쪽 구름 바다(30fps로 흘러감) + 먼 땅 틈"""
    im = px.canvas(SKY[0])
    for y0, y1, c, dn in ((120, hy, SKY[1], 0.3), (260, hy, SKY[1], 0.7), (380, hy, SKY[2], 0.25)):
        im = px.dither(im, [0, y0, W, y1], c, dn)
    d = ImageDraw.Draw(im); r = np.random.RandomState(seed)
    for _ in range(30): d.point((r.randint(0, W), r.randint(0, 100)), fill=SKY[2])
    d.rectangle([0, hy, W, H], fill=SKY[2]); off = (t * 40) % 80
    for k in range(-1, 7):  # 구름 덩이 윗면
        x = k * 80 - off; y = hy - 8 - 6 * ((k * 7) % 3)
        d.ellipse([x - 10, y, x + 90, y + 30], fill=CREAM[0], outline=INK); d.arc([x, y + 2, x + 70, y + 20], 190, 300, fill=CREAM[1], width=2)
    im = px.dither(im, [0, hy + 20, W, H], SKY[1], 0.45); d = ImageDraw.Draw(im)
    for k in range(-1, 5):  # 구름 틈 사이 먼 땅
        x = k * 110 - (t * 20) % 110 + 30; d.polygon([(x, 560), (x + 40, 548), (x + 70, 562)], fill=NIGHT[2], outline=INK)
    return im

def canopy(im, t, alt=None, temp=None):
    """전경: 따라 나는 비행기 조종석 창틀(크게 잘림) + 고도계·외기 온도계(소품)"""
    d = ImageDraw.Draw(im); sh = int(2 * math.sin(t * 2.0))
    d.polygon([(0, 0), (70, 0), (0, 120)], fill=NIGHT[1], outline=INK); d.line([66, 2, 2, 112], fill=NIGHT[2], width=2)
    d.polygon([(W, 0), (W - 40, 0), (W, 60)], fill=NIGHT[1], outline=INK)
    y0 = 520 + sh; d.polygon([(0, H), (0, y0), (W, y0 + 30), (W, H)], fill=NIGHT[1], outline=INK); d.line([2, y0 + 2, W, y0 + 32], fill=NIGHT[2], width=2)
    for x in range(14, W, 40): screw(d, x, y0 + 8 + int(30 * x / W))
    # 고도계(왼쪽)
    gx, gy = 52, y0 + 46; d.ellipse([gx - 26, gy - 26, gx + 26, gy + 26], fill=STEEL[1], outline=INK); d.ellipse([gx - 21, gy - 21, gx + 21, gy + 21], fill=INK)
    for k in range(10): g = k * math.pi / 5; d.point((gx + math.sin(g) * 17, gy - math.cos(g) * 17), fill=CREAM[1])
    a = (alt if alt is not None else 0.0) * math.pi / 5
    d.line([gx, gy, gx + math.sin(a) * 15, gy - math.cos(a) * 15], fill=GOLD[1], width=2); d.rectangle([gx - 1, gy - 1, gx + 1, gy + 1], fill=CREAM[2])
    # 외기 온도계(오른쪽): 수은 기둥이 내려감
    tx, ty = 314, y0 + 26; d.rectangle([tx - 7, ty, tx + 7, ty + 60], fill=STEEL[1], outline=INK); d.rectangle([tx - 3, ty + 4, tx + 3, ty + 52], fill=INK)
    lv = 0.85 if temp is None else temp; d.rectangle([tx - 2, ty + 4 + int(48 * (1 - lv)), tx + 2, ty + 52], fill=GOLD[1])
    for k in range(5): d.line([tx + 8, ty + 6 + k * 11, tx + 12, ty + 6 + k * 11], fill=CREAM[0])
    return im

# ---------------- 1) 0~5.2초: 높은 하늘의 하얀 줄 ----------------
JC1, SC1 = (236, 300), 0.78
def hook(t):
    ts = step(t); im = high_sky(470, t); cy = JC1[1] + int(3 * math.sin(ts * 2.4))
    nz = (JC1[0] + NOZ[0] * SC1, cy)
    im = trail(im, nz[0], nz[1], 130 + 40 * seg(ts, 0, 0.6), spread=0.07, r0=3.5, gap=6)
    im = oval_shadow(im, 236, 478, 110, 6, 0.3)   # 구름 위 흐린 그림자(접지 대신)
    jet(im, JC1[0], cy, SC1); d = ImageDraw.Draw(im)
    if ts >= 2.6:
        leader(d, [nz[0] - 50, nz[1] - 8, 60, 210]); tag(im, (16, 196), "하얀 줄")
    return canopy(im, t, alt=8.0 * out_cubic(seg(ts, 0.0, 1.2)) + 0.4 * seg(ts, 2.6, 3.4), temp=0.35)

def ov_hook(o, t):
    ts = step(t); y = int(-8 * (1 - out_back(seg(ts, 0.0, 0.3))))
    s = sign(o, [126, 18 + y, 346, 118 + y], "생기는 높이")
    if ts < 0.5: bx = big(o, (226, 76 + y), "?", CREAM[0], scale=3)
    elif ts < 1.2: bx = big(o, (220, 76 + y), f"{int(1 + 11 * out_cubic(seg(ts, 0.5, 1.2)))}", CREAM[0], scale=3)
    else: bx = big(o, (214, 76 + y), "8~12", GOLD[1], scale=2)
    text(s, (bx[2] + 3, bx[3] - 22), "km", INK, px.FB22)
    if ts >= 2.6: chip(o, (14, 26), "보통 이 높이", ramp=STEEL)

# ---------------- 2) 5.2~13.4초: 노즐 뒤 배기 단면 → 영하 40도 → 얼음 결정 ----------------
FRZ = 11.0
def molecules(seed, n, t, kind):
    r = np.random.RandomState(seed); out = []
    for i in range(n):
        x0, y0, v = r.uniform(-200, 360), r.uniform(240, 440), r.uniform(30, 55)
        x = (x0 + t * v) % 210 + 136; y = y0 + 6 * math.sin(t * 2 + i)
        out.append((x, y, i))
    return out

def exhaust(t):
    ts = step(t); im = px.canvas(SKY[0]); im = px.dither(im, [0, 0, W, H], SKY[1], 0.35); d = ImageDraw.Draw(im)
    # 노즐 단면(왼쪽): 바깥 껍데기 + 안쪽 불꽃 + 터빈 날개 줄
    d.polygon([(0, 180), (120, 220), (120, 450), (0, 490)], fill=STEEL[1], outline=INK); d.polygon([(0, 200), (110, 236), (110, 434), (0, 470)], fill=INK)
    d.line([0, 182, 118, 222], fill=STEEL[2], width=2); im = px.dither(im, [0, 440, 120, 490], STEEL[0], 0.6); d = ImageDraw.Draw(im)
    for k in range(6): x = 10 + k * 8; d.line([x, 214 + k * 3, x, 456 - k * 3], fill=STEEL[0] if k % 2 else NIGHT[2])
    fl = 4 * math.sin(ts * 20)
    d.polygon([(92, 300), (112 + fl, 310), (104, 322), (126 + fl, 335), (104, 348), (112 + fl, 360), (92, 370)], fill=GOLD[0], outline=INK)
    d.polygon([(96, 318), (112 + fl, 335), (96, 352)], fill=GOLD[1])
    # 배기 안 입자: 수증기(파랑)·이산화탄소(회색)·그을음(검정)
    cold = seg(ts, 8.6, 10.6); frozen = ts >= FRZ
    soot = molecules(3, 14, ts, "s")
    for x, y, i in molecules(1, 26, ts, "w"):
        if frozen:  # 가장 가까운 그을음 쪽으로 붙어 얼음 결정
            sx, sy, _ = min(soot, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2); k = out_back(seg(ts, FRZ, FRZ + 0.3))
            x, y = x + (sx - x) * k * 0.85, y + (sy - y) * k * 0.85
            continue
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=SKY[2], outline=INK); d.point((x - 2, y - 2), fill=CREAM[2])
        d.ellipse([x - 9, y - 7, x - 4, y - 2], fill=CREAM[1], outline=INK); d.ellipse([x + 4, y - 7, x + 9, y - 2], fill=CREAM[1], outline=INK)
    if not frozen:
        for x, y, i in molecules(2, 10, ts, "c"):
            d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=STEEL[0], outline=INK)
            d.ellipse([x - 11, y - 3, x - 5, y + 3], fill=STEEL[2], outline=INK); d.ellipse([x + 5, y - 3, x + 11, y + 3], fill=STEEL[2], outline=INK)
    for x, y, i in soot:
        if frozen:  # 육각 얼음 결정(12fps로 커짐, 처음 2프레임 squash)
            g = out_back(seg(ts, FRZ, FRZ + 0.35), 2.4); rr = 4 + 9 * g; sq = 0.6 if FRZ <= ts < FRZ + 0.17 else 1.0
            pts = [(x + math.cos(k * math.pi / 3) * rr, y + math.sin(k * math.pi / 3) * rr * sq) for k in range(6)]
            d.polygon(pts, fill=CREAM[1], outline=INK)
            for k in range(3): g2 = k * math.pi / 3; d.line([x - math.cos(g2) * rr, y - math.sin(g2) * rr * sq, x + math.cos(g2) * rr, y + math.sin(g2) * rr * sq], fill=CREAM[2])
            d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=INK)
        else: d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=INK, outline=NIGHT[2]); d.point((x - 2, y - 2), fill=NIGHT[2])
    if FRZ <= t < FRZ + 0.15:
        for x, y, i in soot[:5]: star(d, x, y, 14, (CREAM[0], CREAM[1], CREAM[2]))
    # 차가워지는 공기: 화면 오른쪽부터 서리 디더
    if cold > 0: im = px.dither_mask(im, _XS > W - 240 * cold, SKY[2], 0.12); d = ImageDraw.Draw(im)
    # 라벨(지시선 + 명판 하나씩)
    if 6.0 <= ts < FRZ:
        x, y, _ = max(molecules(1, 26, ts, "w"), key=lambda p: p[1]); leader(d, [x, y + 6, x, 500]); tag(im, (min(x, W - 70) - 10, 500), "수증기")
    if 6.6 <= ts < FRZ:
        x, y, _ = min(molecules(2, 10, ts, "c"), key=lambda p: p[1]); d = ImageDraw.Draw(im); leader(d, [x, y - 6, x, 196]); tag(im, (min(x, W - 110) - 20, 180), "이산화탄소")
    if 7.2 <= ts:
        x, y, _ = min(soot, key=lambda p: p[0]); d = ImageDraw.Draw(im); yy = max(y, 440) + 40 if ts < FRZ else y + 30; leader(d, [x, y + 8, x, yy]); tag(im, (max(14, x - 40), yy), "그을음 알갱이" if ts < FRZ else "얼음 결정")
    # 온도계(소품, 오른쪽 위)
    tx, ty = 330, 160; d = ImageDraw.Draw(im); d.rectangle([tx - 9, ty, tx + 9, ty + 150], fill=STEEL[1], outline=INK); d.rectangle([tx - 4, ty + 6, tx + 4, ty + 138], fill=INK)
    d.ellipse([tx - 12, ty + 136, tx + 12, ty + 160], fill=GOLD[1], outline=INK); lv = 0.8 - 0.65 * out_cubic(cold)
    d.rectangle([tx - 3, ty + 6 + int(132 * (1 - lv)), tx + 3, ty + 140], fill=GOLD[1])
    for k in range(7): d.line([tx - 14, ty + 10 + k * 20, tx - 10, ty + 10 + k * 20], fill=CREAM[0])
    return im

def ov_exhaust(o, t):
    ts = step(t)
    if ts < 8.0:
        y = int(-150 + 150 * out_back(seg(ts, 5.4, 5.8)))
        s = sign(o, [100, 18 + y, 346, 96 + y], "노즐 뒤를 잘라 보면"); text(s, (223, 56 + y), "배기 = 수증기 + 이산화탄소", INK, px.FB11, "mt")
    elif ts < 10.6:
        y = int(-150 + 150 * out_back(seg(ts, 8.0, 8.4)))
        s = sign(o, [100, 18 + y, 300, 118 + y], "그 높이의 공기")
        n = 40 if ts >= 10.0 else int(40 * seg(ts, 8.6, 10.0)); bx = big(o, (186, 76 + y), f"-{n}", GOLD[1] if ts >= 10.0 else CREAM[0], scale=2)
        text(s, (bx[2] + 3, bx[3] - 26), "°C", INK, px.FB11); text(s, (bx[2] + 3, bx[3] - 13), "안팎", INK, px.FB11)
    else:
        y = int(-150 + 150 * out_back(seg(ts, 10.6, 11.0)))
        s = sign(o, [100, 18 + y, 346, 96 + y], "그을음에 맺혀 얼면"); text(s, (223, 56 + y), "얼음 결정 = 하얀 줄", INK, px.FB11, "mt")

# ---------------- 3) 13.4~17초: 겨울 초소 병사의 입김 ----------------
SNOW = (STEEL[1], CREAM[1], CREAM[2])
SOLDIER = sprite(150, 250, [
    ([(40, 250), (52, 170), (72, 170), (70, 250)], (INK, NIGHT[2], STEEL[1])),                      # 다리
    ([(30, 180), (34, 90), (60, 66), (104, 70), (116, 100), (112, 180)], (NIGHT[0], NIGHT[2], STEEL[1])),  # 외투
    ([(86, 96), (130, 118), (126, 132), (84, 116)], (NIGHT[0], NIGHT[2], STEEL[1])),                # 팔
    (("e", (70, 28, 112, 70)), ((92, 70, 56), (150, 112, 88), (196, 156, 124))),                     # 얼굴
    (("e", (56, 6, 116, 50)), (INK, NIGHT[2], STEEL[1])),                                             # 방탄모
    (("r", (52, 36, 120, 44)), (INK, NIGHT[2], STEEL[1])),                                            # 모자 챙
], sh=5)
def breath(t):
    ts = step(t); im = px.canvas(SKY[0]); im = px.dither(im, [0, 200, W, 420], SKY[1], 0.4); d = ImageDraw.Draw(im)
    d.ellipse([280, 50, 310, 80], fill=CREAM[1], outline=INK); d.chord([280, 50, 310, 80], 300, 120, fill=CREAM[2])
    for x in range(-20, W, 70): d.polygon([(x, 420), (x + 50, 360 + (x % 3) * 12), (x + 100, 420)], fill=SKY[0], outline=INK)  # 먼 산
    d.rectangle([0, 420, W, H], fill=SNOW[1]); d.line([0, 420, W, 420], fill=SNOW[2]); im = px.dither(im, [0, 470, W, H], SNOW[0], 0.25); d = ImageDraw.Draw(im)
    # 초소(오른쪽) + 가로등 + 넉가래(소품)
    panel(d, [236, 250, 340, 430], STEEL, bevel=2); d.polygon([(226, 250), (288, 214), (350, 250)], fill=NIGHT[2], outline=INK); d.line([230, 248, 288, 216], fill=SNOW[2], width=3)
    d.rectangle([256, 290, 320, 330], fill=GOLD[1], outline=INK); d.line([288, 290, 288, 330], fill=INK); im = px.dither(im, [220, 330, 340, 430], GOLD[0], 0.12); d = ImageDraw.Draw(im)
    d.rectangle([20, 230, 24, 430], fill=STEEL[1], outline=INK); d.rectangle([14, 222, 32, 232], fill=GOLD[2], outline=INK); im = px.dither(im, [0, 232, 60, 330], GOLD[0], 0.1); d = ImageDraw.Draw(im)
    d.line([200, 432, 226, 350], fill=GOLD[0], width=3); d.polygon([(186, 436), (214, 428), (212, 440), (188, 446)], fill=STEEL[1], outline=INK)
    # 병사(가운데 왼쪽) + 접지 그림자
    im = oval_shadow(im, 120, 432, 70, 8, 0.7); paste(im, SOLDIER, 50, 184); d = ImageDraw.Draw(im)
    # 입김: 숨 쉴 때마다(1.2초) 입 앞에서 하얀 디더 덩이가 퍼짐
    ph = (ts - 13.4) % 1.2
    if ph < 0.9:
        u = ph / 0.9; cx, cy = 172 + 60 * u, 236 - 14 * u; rr = 6 + 26 * out_cubic(u)
        im = px.dither_mask(im, (_XS - cx) ** 2 + (_YS - cy) ** 2 < rr * rr, CREAM[2], 0.8 * (1 - u) + 0.1)
        im = px.dither_mask(im, ((_XS - cx) ** 2 + (_YS - cy) ** 2 < rr * rr) & (_YS > cy + rr * 0.3), SNOW[0], 0.4 * (1 - u)); d = ImageDraw.Draw(im)
    # 눈(30fps)
    r = np.random.RandomState(9)
    for _ in range(60):
        x, y = r.randint(0, W), r.randint(0, H); y = (y + t * 50) % H; x = (x + 8 * math.sin(t + y * 0.05)) % W; d.rectangle([x, y, x + 1, y + 1], fill=CREAM[2])
    if ts >= 14.0: leader(d, [190, 232, 230, 170]); tag(im, (224, 156), "입김")
    # 전경: 크게 잘린 철조망 기둥·눈 더미
    d.polygon([(0, H), (0, 560), (120, 540), (200, 572), (200, H)], fill=SNOW[2], outline=INK); im = px.dither(im, [0, 572, 200, H], SNOW[0], 0.35); d = ImageDraw.Draw(im)
    d.rectangle([330, 160, 352, H], fill=NIGHT[1], outline=INK); d.line([333, 162, 333, H], fill=NIGHT[2])
    return im

def ov_breath(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 13.4, 13.8)))
    s = sign(o, [14, 18 + y, 196, 96 + y], "같은 원리"); text(s, (105, 56 + y), "추운 날 하얀 입김", INK, px.FB11, "mt")

# ---------------- 4) 17~25초: 건조한 하늘 vs 습한 하늘 ----------------
def split(t):
    ts = step(t); im = px.canvas(SKY[0]); d = ImageDraw.Draw(im)
    for k, (y0, y1) in enumerate(((112, 340), (352, 590))):
        im = px.dither(im, [0, y0, W, y1], SKY[1], 0.35 + 0.35 * k); im = px.dither(im, [0, y1 - 60, W, y1], SKY[2], 0.2 + 0.25 * k); d = ImageDraw.Draw(im)
        for x in range(-30, W, 90): d.ellipse([x - (ts * 30) % 90, y1 - 26, x + 70 - (ts * 30) % 90, y1 + 8], fill=CREAM[0], outline=INK)  # 구름 바닥
        d.rectangle([0, y0, W, y0 + 2], fill=INK); d.rectangle([0, y1, W, y1 + 2], fill=INK)
    # 위(건조): 짧게 남고 끝이 끊김 / 아래(습함): 길게 남아 굵어짐
    u = seg(ts, 17.2, 24.6)
    im = trail(im, 300 - 168 * 0.55, 210, 110 + 30 * u, life=0.35, spread=0.03)
    L2 = 150 + 240 * seg(ts, 20.8, 24.0); im = trail(im, 300 - 168 * 0.55, 460, L2, life=1.0, spread=0.06 + 0.10 * seg(ts, 21.6, 24.6), r0=2.5)
    jet(im, 300, 210, 0.55); jet(im, 300, 460, 0.55); d = ImageDraw.Draw(im)
    tag(im, (14, 120), "건조한 하늘", ramp=STEEL); tag(im, (14, 360), "습한 하늘", ramp=(SKY[0], SKY[2], CREAM[2]))
    if ts >= 18.4: chip(im, (14, 300), "몇 분 안에 사라짐", ramp=STEEL)
    if ts >= 22.0: chip(im, (14, 540), "몇 시간 남아 퍼짐")
    if 22.0 <= t < 22.15: star(d, 120, 460, 20, (CREAM[0], CREAM[1], CREAM[2]))
    return im

def ov_split(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 17.0, 17.4)))
    s = sign(o, [76, 10 + y, 284, 100 + y], "같은 비행운, 남는 시간")
    if ts < 22.0: bx = big(o, (180, 66 + y), "몇 분", CREAM[0], scale=2)
    else: bx = big(o, (180, 66 + y), "몇 시간", GOLD[1], scale=2)

# ---------------- 5) 25~34초: 땅에서 올려다본 하늘 — 권운처럼 번짐 ----------------
def look_up(t):
    ts = step(t); im = px.canvas(SKY[0]); im = px.dither(im, [0, 160, W, 460], SKY[1], 0.5); im = px.dither(im, [0, 330, W, 460], SKY[2], 0.2); d = ImageDraw.Draw(im)
    spread = seg(ts, 25.4, 29.0)
    for k, ((x0, y0), (x1, y1)) in enumerate((((-20, 110), (380, 260)), ((-20, 330), (380, 150)), ((60, -20), (300, 420)))):
        L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L
        dist = np.abs((_XS - x0) * uy - (_YS - y0) * ux)
        wd = 2 + (14 + 4 * k) * spread * (0.4 + 0.6 * (k != 2))
        on = dist < wd
        im = px.dither_mask(im, on, CREAM[0], 0.6 - 0.35 * spread); im = px.dither_mask(im, on & (dist < 2), CREAM[2], 0.85 - 0.3 * spread)
    im = px.dither_mask(im, (_YS < 330) & (spread > 0.6), CREAM[0], 0.08 * (spread - 0.6) / 0.4)   # 하늘 전체에 얇은 권운 막
    d = ImageDraw.Draw(im)
    if ts >= 26.0: leader(d, [250, 214, 300, 120]); tag(im, (W - 8, 104), "권운처럼 번짐", anchor="r")
    # 전경: 막사 지붕·안테나 기둥·나뭇가지(크게 잘림)
    d.polygon([(0, H), (0, 470), (200, 430), (W, 470), (W, H)], fill=NIGHT[1], outline=INK); d.line([2, 470, 200, 432], fill=NIGHT[2], width=2)
    for x in range(10, W, 24): d.line([x, 476 - (x < 200) * (40 * x / 200) - (x >= 200) * (40 - 40 * (x - 200) / 160), x, H], fill=NIGHT[0])
    d.rectangle([292, 300, 298, 450], fill=STEEL[1], outline=INK); d.line([280, 310, 310, 310], fill=STEEL[2], width=2); d.line([284, 326, 306, 326], fill=STEEL[2], width=2)
    d.line([0, 40, 90, 96], fill=INK, width=6); d.line([40, 64, 60, 130], fill=INK, width=4); d.line([70, 84, 120, 90], fill=INK, width=3)
    for k in range(4): d.rectangle([150 + k * 18, 520, 162 + k * 18, 532], fill=GOLD[1], outline=INK)  # 막사 창 불빛
    return im

def ov_look(o, t):
    ts = step(t)
    if ts < 29.6:
        y = int(-150 + 150 * out_back(seg(ts, 25.0, 25.4)))
        s = sign(o, [14, 18 + y, 196, 96 + y], "오래 남은 줄은"); text(s, (105, 56 + y), "넓게 번진다", INK, px.FB11, "mt")
    else:
        u = out_back(seg(ts, 29.6, 30.1)); yy = int(18 - 140 * (1 - u))
        s = sign(o, [6, yy, 354, yy + 96], "같은 엔진의 하얀 줄")
        big(o, (72, yy + 60), "몇 분", CREAM[0], scale=2); big(o, (264, yy + 60), "몇 시간", GOLD[1], scale=2)
        d_ = ImageDraw.Draw(o); d_.line([132, yy + 60, 176, yy + 60], fill=INK, width=3); d_.polygon([(128, yy + 60), (136, yy + 54), (136, yy + 66)], fill=INK); d_.polygon([(180, yy + 60), (172, yy + 54), (172, yy + 66)], fill=INK)

# ---------------- 타임라인 ----------------
CAPS = [(0, 2.6, "비행기 뒤 하얀 줄, 연기일까?", "연기일까"), (2.6, 5.2, "주로 8~12km 높이에서 생긴다", "8~12km"),
        (5.2, 8.0, "엔진 배기엔 수증기가 섞여 나온다", "수증기"), (8.0, 10.6, "그 높이 공기는 영하 40도 안팎", "영하 40도"),
        (10.6, 13.4, "그을음에 맺혀 얼면 얼음 결정 구름", "얼음 결정"), (13.4, 17.0, "추운 날 입김이 하얗게 보이는 것과 같다", "입김"),
        (17.0, 20.8, "공기가 건조하면 몇 분 안에 사라지고", "몇 분"), (20.8, 25.0, "습하면 몇 시간 남아 넓게 퍼진다", "몇 시간"),
        (25.0, 29.6, "오래 남은 줄은 권운처럼 번지기도 한다", "권운"), (29.6, T, "오늘 본 비행운, 금방 사라졌나요?", "금방")]
SHAKES = [(FRZ, 3), (22.0, 2)]
SFX = [(0.0, "whoosh_rise"), (0.05, "pop_low")] + [(0.1 + i * 0.1, "tick") for i in range(11)] + [(1.2, "clank"), (2.6, "blip"), (4.2, "whoosh_rise"), (5.2, "pop_low"), (5.4, "whoosh_soft"), (6.0, "pop_8bit"), (6.6, "pop_8bit"), (7.2, "pop_8bit")] + \
      [(8.0, "pop_low")] + [(8.6 + i * 0.1, "tick") for i in range(14)] + [(10.0, "lock_beep"), (10.6, "pop_low"), (FRZ, "hit_crunch"), (FRZ + 0.02, "zap"), (11.4, "coin_get"), (13.2, "whoosh_soft"), (13.4, "pop_low")] + \
      [(13.6 + k * 1.2, "whoosh_soft") for k in range(3)] + [(14.0, "pop_8bit"), (16.8, "whoosh_soft"), (17.0, "pop_low"), (17.4, "launch_roar"), (18.4, "blip"), (20.8, "blip_soft"), (22.0, "hit_crunch"), (22.05, "blip")] + \
      [(24.8, "whoosh_soft"), (25.0, "pop_low"), (26.0, "pop_8bit"), (29.6, "pop_low"), (30.1, "jingle_up")]
SILENT = [(FRZ - 0.2, FRZ), (21.8, 22.0)]

ZIN = (4.2, 5.2)
def scene_at(t):
    if t < ZIN[0]:
        z = 1.0 + 0.08 * in_out(seg(t, 0, ZIN[0])); return hook(t), 190, 300, z, ov_hook
    if t < ZIN[1]:  # 노즐 뒤로 파고듦(연속 줌 → 배기 단면)
        u = in_cubic(seg(t, ZIN[0], ZIN[1])); return hook(t), 190 - (190 - (JC1[0] + NOZ[0] * SC1 - 30)) * u, 300, 1.08 + 3.0 * u, ov_hook
    if t < 13.4:
        z = 1.0 + 0.5 * (1 - out_cubic(seg(t, ZIN[1], ZIN[1] + 0.8))) + 0.1 * in_out(seg(t, 10.6, 11.6)); return exhaust(t), 180, 330, z, ov_exhaust
    if t < 17.0:
        z = 1.06 - 0.06 * out_cubic(seg(t, 13.4, 14.2)) + 0.12 * in_out(seg(t, 14.4, 16.8)); return breath(t), 160, 300, z, ov_breath
    if t < 25.0:
        z = 1.04 - 0.04 * out_cubic(seg(t, 17.0, 17.8)); return split(t), 180, 330, z, ov_split
    z = 1.1 - 0.1 * out_cubic(seg(t, 25.0, 26.2)) + 0.04 * in_out(seg(t, 30.0, T)); return look_up(t), 180, 330, z, ov_look

def overlay(out, t, fn):
    """간판·칩: 카메라 줌·흔들림과 무관하게 화면에 고정(줌으로 글자가 잘리지 않게)"""
    h = Image.new("RGB", (W, H), (255, 0, 255)); fn(h, t)
    key = (np.asarray(h) == (255, 0, 255)).all(-1); O = np.asarray(out).copy(); U = np.asarray(px.up(h))
    K = np.repeat(np.repeat(~key, S, 0), S, 1); O[K] = U[K]; return Image.fromarray(O)

BOUNDS = [(4.9, 5.2), (13.1, 13.4), (16.7, 17.0), (24.7, 25.0)]
def frame(t):
    im, cx, cy, z, ov = scene_at(t); out = px.cam(im, cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: nim, ncx, ncy, nz, _ = scene_at(b + 0.001); out = px.dissolve(out, px.cam(nim, ncx, ncy, nz), seg(t, a, b))
    out = px.shake(out, t, SHAKES); out = overlay(out, t, ov); return px.hud(out, t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD112", SFX, SILENT, only=[0, 2, 4.8, 5, 6.8, 9.5, 11.5, 15, 19, 23, 27, 31, 33.9])
    else: px.render_video(frame, T, OUT, "MD112", SFX, SILENT, bgm="daily3"); print("done")
