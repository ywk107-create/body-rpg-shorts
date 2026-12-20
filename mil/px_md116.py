"""MD116 넉가래와 제설작전의 과학 (픽셀 v2, 34초, 군대 공감 원리) → out/MD116/MD116.mp4 + contact.png
사용: python mil/px_md116.py [--preview]
흐름: 0초 눈 오는 밤 부대 도로, 제설제 한 줌이 떨어진 자리부터 눈이 녹음(간판 '물이 어는 온도 0°C') → 녹은 자리로 줌인한 분자 단면:
얼음 격자 사이에 소금기가 끼면 더 추워야 언다(어는점 내림) → 염화칼슘 알갱이: 공기 중 습기를 빨아 스스로 녹고, 녹으며 열을 냄
→ 온도계: 진한 염화칼슘 물은 약 영하 50도에도 안 얼음 → 눈 오기 전 미리 뿌리면 덜 쌓임 → 단점: 쇠가 녹슮 → 결국 넉가래로 빨리 치워야 빙판을 막음 + 질문.
사실: 사이언스타임즈(연합뉴스 2010-01-05), 서울시 미디어허브(2025-12-10·2025-02-03·2024-01-19), 미네소타 오염통제청 제설제 안내, 한국지반환경공학회 논문(2012),
뉴시스(2024-11-27), 레이디경향(2026-02-19), 정책브리핑(2019-02-19)에서 2곳 이상 일치한 내용만. 분자 그림은 원리 설명용 개략.
간판·칩 글자는 카메라 줌 뒤 화면 고정층(overlay)에 그린다. 카메라·입자 30fps, 물체 12fps 스텝."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px
from px import (W, H, S, INK, NIGHT, STEEL, CREAM, GOLD, OLIVE, SEA, panel, screw, text, big, sign, tag, leader,
                seg, out_back, in_out, out_cubic, in_cubic, step, clamp, chip, burst, draw_parts, star, sprite, oval_shadow)
FPS, T = 30, 34.0
OUT = "out/MD116"
SKY = ((14, 18, 30), (28, 36, 56), (60, 74, 100))        # 눈 오는 밤하늘
SNOW = ((110, 122, 140), (186, 196, 206), (236, 240, 244))  # 눈(푸른 그늘)
WET = (INK, (30, 34, 40), (60, 68, 78))                   # 녹아 젖은 바닥
RUST = ((70, 34, 20), (140, 66, 32), (196, 112, 60))      # 녹
SKIN = ((92, 70, 56), (150, 110, 80), (214, 202, 168))
_YS, _XS = np.mgrid[0:H, 0:W]

def paste(im, spr, x, y): im.paste(spr, (int(x), int(y)), spr); return im

# ---------------- 병사(옆모습, 오른쪽을 봄, 표식 없음) ----------------
DK = (INK, NIGHT[2], STEEL[1])
BODY = sprite(110, 130, [
    ([(36, 40), (50, 28), (78, 30), (84, 60), (80, 112), (40, 114)], OLIVE),        # 상의(방한 외투)
    ([(66, 44), (104, 70), (98, 80), (60, 58)], OLIVE),                              # 팔(앞으로 뻗음)
    (("e", (52, 2, 84, 34)), SKIN),                                                  # 얼굴
    (("e", (46, -2, 88, 24)), DK), (("r", (76, 14, 94, 20)), DK),                    # 방한모·챙
], sh=4)
def soldier(im, x, y, ph, push=True):
    """x,y = 발 접지점. ph = 걸음 위상(12fps). push면 넉가래를 앞으로 밂(손잡이 + 넓은 날)"""
    d = ImageDraw.Draw(im); hip = (x, y - 70)
    for k, side in enumerate((1, -1)):
        a = math.sin(ph + (math.pi if side < 0 else 0)) * 0.4
        fx = x + 26 * math.sin(a) * 1.4; fy = y; kx = (hip[0] + fx) / 2 + 8; ky = (hip[1] + fy) / 2 + 2
        col = (NIGHT[2], STEEL[1]) if k == 0 else (NIGHT[1], NIGHT[2])
        d.line([hip, (kx, ky), (fx, fy - 6)], fill=INK, width=13); d.line([hip, (kx, ky), (fx, fy - 6)], fill=col[0], width=9)
        d.polygon([(fx - 8, fy - 10), (fx + 14, fy - 8), (fx + 14, fy), (fx - 8, fy)], fill=INK)
    paste(im, BODY, hip[0] - 62, hip[1] - 108); d = ImageDraw.Draw(im)
    if push:
        hx, hy = hip[0] + 38, hip[1] - 30; bx, by = hx + 70, y - 4
        d.line([hx, hy, bx, by], fill=INK, width=5); d.line([hx, hy, bx, by], fill=GOLD[0], width=3)   # 나무 손잡이
        d.polygon([(bx - 4, by - 30), (bx + 6, by - 32), (bx + 10, y), (bx - 2, y)], fill=STEEL[1], outline=INK)  # 넉가래 날
        d.line([bx - 3, by - 29, bx + 5, by - 31], fill=STEEL[2])
    return hip

# ---------------- 배경: 눈 오는 밤 부대 도로 ----------------
def snow_fall(d, t, n=70, seed=9, spd=40):
    r = np.random.RandomState(seed)
    for _ in range(n):
        x, y = r.randint(0, W), r.randint(0, H); y = (y + t * spd) % H; x = (x + 8 * math.sin(t + y * 0.05)) % W
        d.rectangle([x, y, x + 1, y + 1], fill=SNOW[2] if r.rand() < 0.6 else SNOW[1])

def road_bg(gy=400, seed=2):
    im = px.canvas(SKY[0]); im = px.dither(im, [0, 120, W, gy], SKY[1], 0.5); im = px.dither(im, [0, gy - 80, W, gy], SKY[2], 0.25); d = ImageDraw.Draw(im)
    for x in range(-20, W, 80): d.polygon([(x, gy - 40), (x + 60, gy - 120 - (x % 3) * 14), (x + 120, gy - 40)], fill=SKY[0], outline=INK)  # 먼 산
    for x0, w in ((-10, 150), (210, 160)):  # 생활관 건물(창 불빛)
        panel(d, [x0, gy - 120, x0 + w, gy - 10], (NIGHT[0], NIGHT[1], NIGHT[2]), bevel=2)
        d.polygon([(x0 - 6, gy - 120), (x0 + w // 2, gy - 150), (x0 + w + 6, gy - 120)], fill=SNOW[1], outline=INK)
        for k in range(4): d.rectangle([x0 + 14 + k * 34, gy - 96, x0 + 34 + k * 34, gy - 76], fill=GOLD[1] if (k + x0) % 3 else GOLD[0], outline=INK)
    im = px.dither(im, [0, gy - 70, W, gy - 10], GOLD[0], 0.06); d = ImageDraw.Draw(im)
    d.rectangle([0, gy - 10, W, H], fill=SNOW[1]); d.line([0, gy - 10, W, gy - 10], fill=SNOW[2])
    im = px.dither(im, [0, gy + 60, W, H], SNOW[0], 0.25); d = ImageDraw.Draw(im)
    for k in range(5): x = 10 + k * 74; d.line([x, gy + 20 + (k % 2) * 30, x + 30, gy + 20 + (k % 2) * 30], fill=SNOW[2])
    # 가로등(소품)
    d.rectangle([300, gy - 170, 305, gy - 6], fill=STEEL[1], outline=INK); d.rectangle([292, gy - 178, 314, gy - 168], fill=GOLD[2], outline=INK)
    im = px.dither(im, [260, gy - 168, 350, gy + 40], GOLD[0], 0.08)
    return im

def salt_box(im, x, y):
    """제설함(노란 상자, 소품)"""
    d = ImageDraw.Draw(im); panel(d, [x, y - 44, x + 60, y], GOLD, bevel=2); d.polygon([(x - 4, y - 44), (x + 30, y - 56), (x + 64, y - 44)], fill=GOLD[0], outline=INK)
    d.rectangle([x + 10, y - 32, x + 50, y - 22], fill=INK); d.line([x - 4, y - 45, x + 64, y - 45], fill=SNOW[2], width=2)
    return im

# ---------------- 1) 0~5.2초: 한 줌 뿌린 자리부터 녹는다 ----------------
GY1 = 420
BG1 = salt_box(road_bg(GY1), 230, GY1 + 30)
DROP = 1.0                     # 알갱이가 눈에 닿는 순간
SPOT = (190, 500)              # 녹는 자리
GRAINS = [(SPOT[0] - 40 + 9 * k + (k * 7) % 11, SPOT[1] - 6 + (k * 13) % 14) for k in range(14)]
HAND = (110, 330)
def hook(t, zoom=False):
    im = BG1.copy(); d = ImageDraw.Draw(im); ts = step(t)
    # 녹아 젖은 자리(타원, 디더로 번짐)
    if ts >= DROP:
        g = out_cubic(seg(ts, DROP, 5.0)); rx, ry = 20 + 60 * g, 8 + 20 * g
        m = ((_XS - SPOT[0]) / rx) ** 2 + ((_YS - SPOT[1]) / ry) ** 2 < 1
        a = np.array(im); a[m] = WET[1]; im = Image.fromarray(a); im = px.dither_mask(im, m & (((_XS - SPOT[0]) / rx) ** 2 + ((_YS - SPOT[1]) / ry) ** 2 > 0.6), SNOW[0], 0.5)
        im = px.dither_mask(im, m & (_YS < SPOT[1] - ry * 0.3), WET[2], 0.25); d = ImageDraw.Draw(im)
    # 병사(왼쪽, 한 손으로 뿌림) — 접지 그림자
    im = oval_shadow(im, 90, GY1 + 64, 50, 7, 0.6); soldier(im, 90, GY1 + 62, 0.0, push=False); d = ImageDraw.Draw(im)
    # 알갱이: 손 → 눈 위 포물선(12fps 스텝)
    for k, (gx, gy) in enumerate(GRAINS):
        u = seg(ts, 0.2 + k * 0.02, DROP)
        if u < 1: x = HAND[0] + (gx - HAND[0]) * u; y = HAND[1] + (gy - HAND[1]) * u - 60 * 4 * u * (1 - u)
        else: x, y = gx, gy
        c = GOLD[2] if ts < DROP + 1.2 else CREAM[1]
        d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=c, outline=INK if u >= 1 else None)
    if not zoom:
        if DROP <= t < DROP + 0.12: star(d, SPOT[0], SPOT[1], 26, (SNOW[0], SNOW[2], CREAM[2]))
        draw_parts(d, HITP, t, SNOW)
        snow_fall(d, t)
    # 전경: 아래쪽 크게 잘린 눈 더미 + 철조망 기둥
    d.polygon([(0, H), (0, 580), (90, 556), (170, 590), (170, H)], fill=SNOW[2], outline=INK); im = px.dither(im, [0, 590, 170, H], SNOW[0], 0.3); d = ImageDraw.Draw(im)
    d.rectangle([330, 300, 352, H], fill=NIGHT[1], outline=INK); d.line([333, 302, 333, H], fill=NIGHT[2])
    return im
HITP = burst(3, DROP, 18, SPOT[0], SPOT[1], 60, -90, 70, 160, 0.6)

def thermo(o, x, y, h, frac, lab):
    """간판 위 온도계: 유리관 + 빨간 대신 금색 기둥(frac 0~1) + 둥근 아래"""
    d = ImageDraw.Draw(o); d.rectangle([x - 5, y, x + 5, y + h], fill=CREAM[2], outline=INK); d.ellipse([x - 9, y + h - 4, x + 9, y + h + 14], fill=GOLD[1], outline=INK)
    top = y + h - (h - 4) * clamp(frac); d.rectangle([x - 2, top, x + 2, y + h + 2], fill=GOLD[1])
    for k in range(5): d.line([x + 6, y + 4 + k * (h - 8) / 4, x + 10, y + 4 + k * (h - 8) / 4], fill=INK)
    if lab: text(d, (x, y - 14), lab, INK, px.FB11, "mt")

def ov_hook(o, t):
    ts = step(t); y = int(-6 * (1 - out_back(seg(ts, 0.0, 0.3))))
    s = sign(o, [164, 18 + y, 346, 126 + y], "물이 어는 온도"); thermo(o, 190, 44 + y, 58, 0.55, None)
    bx = big(o, (262, 82 + y), "0", GOLD[1], scale=3); text(s, (bx[2] + 4, bx[3] - 26), "°C", INK, px.FB11)
    if ts >= DROP: chip(o, (14, 140), "제설제 한 줌")
    if ts >= 2.6: chip(o, (14, 160), "녹는 자리가 번진다", ramp=STEEL)

# ---------------- 2) 5.2~11.6초: 분자 단면(얼음 격자 + 소금기) ----------------
ZIN = (5.2, 6.8)
ION = 8.4
LAT = [(40 + i * 30 + (15 if j % 2 else 0), 190 + j * 26) for j in range(12) for i in range(10)]
RNG = np.random.RandomState(4); PH = RNG.rand(len(LAT)) * 6.28
IONS = [(60 + k * 34 + (k % 3) * 6, 150 + (k * 37) % 40) for k in range(8)]
def molecule(d, x, y, frozen):
    c = SEA[2] if frozen else CREAM[1]
    d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=c, outline=INK); d.point((x - 2, y - 2), fill=CREAM[2])
    d.ellipse([x + 3, y - 7, x + 7, y - 3], fill=CREAM[2], outline=INK); d.ellipse([x - 7, y - 7, x - 3, y - 3], fill=CREAM[2], outline=INK)  # 수소 2개(개략)

def section(t):
    im = px.canvas(NIGHT[0]); im = px.dither(im, [0, 0, W, H], SKY[1], 0.3); d = ImageDraw.Draw(im); ts = step(t)
    # 둥근 확대경 테두리(전경 느낌) + 아래 길바닥 단면
    d.rectangle([0, 520, W, H], fill=WET[1]); d.line([0, 520, W, 520], fill=INK); im = px.dither(im, [0, 521, W, H], WET[0], 0.4); d = ImageDraw.Draw(im)
    for k in range(6): x = 20 + k * 60; d.ellipse([x, 540 + (k % 2) * 30, x + 30, 556 + (k % 2) * 30], fill=STEEL[0], outline=INK)  # 자갈(길 단면)
    melt = seg(ts, ION + 0.4, 11.2)
    pos = []
    for n, (lx, ly) in enumerate(LAT):
        free = melt > 0 and (1 - (lx - 20) / 320) < melt * 1.15  # 오른쪽부터 풀림
        amp = 9 if free else 1.2
        x = lx + amp * math.sin(ts * 3.1 + PH[n]); y = ly + amp * math.cos(ts * 2.7 + PH[n] * 1.3) + (14 if free else 0)
        pos.append((x, y, free))
    for n, (x, y, fr) in enumerate(pos):  # 얼음 결합선(묶인 것끼리)
        if fr: continue
        for m in (n + 1, n + 10):
            if m < len(pos) and not pos[m][2] and (m != n + 1 or (n + 1) % 10):
                d.line([x, y, pos[m][0], pos[m][1]], fill=SEA[1])
    for x, y, fr in pos: molecule(d, x, y, not fr)
    if ts >= ION:  # 소금기(알갱이가 녹아 나온 것): 위에서 내려와 격자 사이로
        for k, (ix, iy) in enumerate(IONS):
            u = out_cubic(seg(ts, ION + k * 0.08, ION + 0.8 + k * 0.08)); x = ix + 10 * math.sin(ts * 2 + k); y = iy - 120 + (iy + 160 - iy + 120) * u * 0.9 + 6 * math.sin(ts * 2.5 + k)
            d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=GOLD[1], outline=INK); d.point((x - 3, y - 3), fill=GOLD[2])
    if ts >= 7.0: leader(d, [LAT[3][0], LAT[3][1], 40, 120]); tag(im, (20, 104), "얼음(묶인 물)")
    if ts >= ION + 0.6: d = ImageDraw.Draw(im); leader(d, [IONS[5][0], 230, 300, 120]); tag(im, (340, 104), "소금기", anchor="r")
    return im

def ov_section(o, t):
    ts = step(t)
    if ts < ZIN[0]: return
    y = int(-150 + 150 * out_back(seg(ts, ZIN[0], ZIN[0] + 0.4)))
    s = sign(o, [164, 18 + y, 346, 96 + y], "어는 온도")
    if ts < ION: bx = big(o, (255, 66 + y), "0°C", GOLD[1], scale=2)
    else:
        bx = big(o, (255, 66 + y), "0°C", CREAM[0], scale=2); s.line([bx[0] - 4, (bx[1] + bx[3]) // 2, bx[2] + 4, (bx[1] + bx[3]) // 2], fill=RUST[1], width=3)
        g = out_back(seg(ts, ION + 0.6, ION + 1.0)); s.polygon([(bx[2] + 10, 50 + y), (bx[2] + 22, 50 + y), (bx[2] + 16, 50 + y + int(26 * g))], fill=GOLD[1], outline=INK)
    if ts >= ION + 0.8: chip(o, (14, 470), "어는점 내림")

# ---------------- 3) 11.6~18초: 염화칼슘 알갱이 — 습기 흡수 + 열 ----------------
HEAT = 14.8
def grain(t):
    im = px.canvas(SKY[0]); im = px.dither(im, [0, 0, W, H], SKY[1], 0.35); d = ImageDraw.Draw(im); ts = step(t)
    gy = 470; d.rectangle([0, gy, W, H], fill=SNOW[1]); d.line([0, gy, W, gy], fill=SNOW[2]); im = px.dither(im, [0, gy + 1, W, H], SNOW[0], 0.35); d = ImageDraw.Draw(im)
    # 눈 결정 더미(배경 소품)
    for k in range(7): x = 20 + k * 52; d.polygon([(x, gy), (x + 18, gy - 26 - (k % 3) * 8), (x + 40, gy)], fill=SNOW[2], outline=INK)
    # 큰 알갱이(가운데): 습기를 먹을수록 젖은 테두리가 자라고, 열 단계에서 금색으로 달아오름
    cx, cy, r = 180, 360, 70
    wet_g = out_cubic(seg(ts, 12.0, 14.6)); hot = seg(ts, HEAT, HEAT + 0.8)
    im = oval_shadow(im, cx, gy + 4, 90, 9, 0.6); d = ImageDraw.Draw(im)
    rw = r + 18 * wet_g
    if wet_g > 0: d.ellipse([cx - rw, cy - rw * 0.92, cx + rw, cy + rw * 0.92], fill=SEA[1], outline=INK); im = px.dither_mask(im, ((_XS - cx) ** 2 + (_YS - cy) ** 2 < rw * rw) & (_YS < cy - r * 0.5), SEA[2], 0.3); d = ImageDraw.Draw(im)
    rp = GOLD if hot > 0.5 else (STEEL[1], CREAM[1], CREAM[2])
    pts = [(cx + r * math.cos(a) * (1 + 0.12 * math.sin(a * 5)), cy + r * 0.9 * math.sin(a) * (1 + 0.1 * math.cos(a * 3))) for a in np.linspace(0, 2 * math.pi, 18)[:-1]]
    d.polygon(pts, fill=rp[1], outline=INK); d.polygon([(cx - 40, cy - 30), (cx - 10, cy - 52), (cx + 10, cy - 40), (cx - 26, cy - 14)], fill=rp[2])
    im = px.dither_mask(im, ((_XS - cx) ** 2 + (_YS - cy) ** 2 < (r * 0.95) ** 2) & (_YS > cy + 20), rp[0], 0.6); d = ImageDraw.Draw(im)
    # 공기 중 습기 방울이 빨려 들어옴(30fps)
    if 11.8 <= t < HEAT + 0.6:
        for k in range(14):
            q = ((t - 11.8) * 0.7 + k / 14) % 1.0; a = k * 2.4; R0 = 170 - 90 * q
            x, y = cx + R0 * math.cos(a), cy + R0 * 0.9 * math.sin(a)
            d.ellipse([x - 3, y - 4, x + 3, y + 3], fill=SEA[2], outline=INK)
    # 열: 위로 오르는 아지랑이 줄(12fps 계단) + 주변 눈이 녹아 물방울
    if ts >= HEAT:
        for k in range(5):
            x0 = cx - 60 + k * 30; ph = ts * 4 + k
            pts = [(x0 + 6 * math.sin(ph + j * 0.8), cy - 90 - j * 12) for j in range(8)]
            d.line(pts, fill=GOLD[2] if k % 2 else GOLD[1], width=2)
        draw_parts(d, HEATP, t, GOLD)
        if HEAT <= t < HEAT + 0.12: star(d, cx, cy, 50, GOLD)
    if ts >= 12.4: leader(d, [cx + 70, cy - 40, 300, 200]); tag(im, (340, 186), "염화칼슘 알갱이", anchor="r")
    if 12.8 <= ts < HEAT: d = ImageDraw.Draw(im); leader(d, [70, 250, 50, 180]); tag(im, (20, 166), "공기 중 습기")
    # 전경: 왼쪽 아래 크게 잘린 넉가래 날
    d.polygon([(-10, 560), (120, 590), (110, H), (-10, H)], fill=STEEL[1], outline=INK); d.line([-10, 562, 118, 592], fill=STEEL[2], width=2)
    d.line([60, 576, 150, 430], fill=INK, width=9); d.line([60, 576, 150, 430], fill=GOLD[0], width=5)
    return im
HEATP = burst(31, HEAT, 24, 180, 300, 80, -90, 60, -20, 1.4)

def ov_grain(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 11.6, 12.0)))
    if ts < HEAT:
        s = sign(o, [14, 18 + y, 196, 96 + y], "습기를 빨아들여"); text(s, (105, 54 + y), "스스로 녹는다", INK, px.FB11, "mt")
    else:
        y = int(-150 + 150 * out_back(seg(ts, HEAT, HEAT + 0.4)))
        s = sign(o, [14, 18 + y, 196, 96 + y], "녹으면서"); text(s, (105, 54 + y), "열을 낸다", INK, px.FB11, "mt")
        thermo(o, 230, 36 + y, 60, 0.4 + 0.35 * out_back(seg(ts, HEAT, HEAT + 0.8)), None)
    if ts >= 13.0: chip(o, (W - 14, 104), "조해성", ramp=STEEL, anchor="r")

# ---------------- 4) 18~21.6초: 영하 50도 가까이 ----------------
COLD = 18.0
def cold(t):
    im = road_bg(440, 6); d = ImageDraw.Draw(im); ts = step(t)
    im = salt_box(im, 40, 470); d = ImageDraw.Draw(im)
    # 큰 온도계 기둥(중경, 바닥에 박힘) — 눈금 0 ~ -50
    x, y0, y1 = 220, 120, 470
    im = oval_shadow(im, x, y1 + 6, 40, 6, 0.6); d = ImageDraw.Draw(im)
    panel(d, [x - 26, y0 - 10, x + 26, y1], STEEL, bevel=2); d.rectangle([x - 8, y0, x + 8, y1 - 30], fill=CREAM[2], outline=INK)
    d.ellipse([x - 16, y1 - 40, x + 16, y1 - 8], fill=SEA[1], outline=INK)
    for k in range(6):
        yy = y0 + 10 + k * (y1 - 60 - y0) / 5; d.line([x + 10, yy, x + 20, yy], fill=INK); text(d, (x - 30, yy - 6), f"{-10 * k}", CREAM[2], px.FB11, "ra")
    u = out_cubic(seg(ts, COLD + 0.3, 20.0)); top = y0 + 10 + u * (y1 - 60 - y0)
    d.rectangle([x - 4, top, x + 4, y1 - 30], fill=SEA[2])
    for xx, ww in ((x, 0),): d.line([x - 3, top, x - 3, y1 - 30], fill=CREAM[2])
    for k in range(3): screw(d, x - 20, y0 + k * 150); screw(d, x + 20, y0 + k * 150)
    # 오른쪽: 얼지 않은 소금물 웅덩이(물결이 계속 움직임)
    d.ellipse([260, 486, 350, 510], fill=WET[1], outline=INK)
    for k in range(3): xx = 272 + k * 24 + 4 * math.sin(t * 6 + k); d.line([xx, 497, xx + 10, 497], fill=WET[2])
    snow_fall(d, t, 50, 11, 30)
    d.polygon([(0, H), (0, 590), (120, 570), (200, 600), (200, H)], fill=SNOW[2], outline=INK); im = px.dither(im, [0, 600, 200, H], SNOW[0], 0.3)
    return im

def ov_cold(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, COLD, COLD + 0.4)))
    s = sign(o, [14, 18 + y, 186, 126 + y], "진한 염화칼슘 물")
    n = -int(50 * out_cubic(seg(ts, COLD + 0.3, 20.0))); bx = big(o, (100, 82 + y), f"{n}", GOLD[1], scale=2)
    text(s, (bx[2] + 4, bx[3] - 14), "°C", INK, px.FB11); text(s, (bx[0] - 4, bx[3] - 14), "약", INK, px.FB11, "ra")
    if ts >= 20.0: chip(o, (W - 14, 140), "그래도 안 언다", anchor="r")

# ---------------- 5) 21.6~25.2초: 미리 뿌리기 ----------------
PRE = 21.6
def pre(t):
    gy = 420; im = road_bg(gy, 4); d = ImageDraw.Draw(im); ts = step(t)
    # 길을 반으로: 왼쪽 = 미리 뿌림(젖은 검은 길), 오른쪽 = 안 뿌림(눈이 쌓임)
    pile = 6 + 40 * seg(ts, PRE, 25.2)
    d.rectangle([0, gy + 40, 180, gy + 140], fill=WET[1], outline=INK); im = px.dither(im, [0, gy + 40, 180, gy + 140], SNOW[0], 0.15); d = ImageDraw.Draw(im)
    for k in range(10): gx = 14 + k * 17; d.rectangle([gx, gy + 60 + (k * 13) % 60, gx + 1, gy + 61 + (k * 13) % 60], fill=GOLD[2])
    d.polygon([(180, gy + 140), (180, gy + 40 - pile * 0.5), (W, gy + 40 - pile), (W, gy + 140)], fill=SNOW[2], outline=INK)
    im = px.dither(im, [180, gy + 90, W, gy + 140], SNOW[0], 0.3); d = ImageDraw.Draw(im)
    d.line([180, gy + 30, 180, gy + 150], fill=GOLD[1], width=2)
    im = oval_shadow(im, 120, gy + 34, 40, 6, 0.6); soldier(im, 120, gy + 32, step(t) * 6, push=False); d = ImageDraw.Draw(im)
    for k in range(6):  # 손에서 흩어지는 알갱이(30fps)
        q = ((t - PRE) * 1.4 + k / 6) % 1.0; x = 150 + 50 * q - 20 * k / 6; y = gy - 30 + 80 * q * q
        d.rectangle([x, y, x + 1, y + 1], fill=GOLD[2])
    snow_fall(d, t, 90, 13, 45)
    if ts >= 22.2: leader(d, [80, gy + 100, 60, gy - 80]); tag(im, (20, gy - 96), "미리 뿌림")
    if ts >= 22.6: d = ImageDraw.Draw(im); leader(d, [300, gy + 60, 300, gy - 80]); tag(im, (340, gy - 96), "안 뿌림", anchor="r")
    d.rectangle([330, 470, 352, H], fill=NIGHT[1], outline=INK)  # 전경 기둥
    d.polygon([(0, H), (0, 600), (140, 590), (200, 610), (200, H)], fill=SNOW[2], outline=INK)
    return im

def ov_pre(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, PRE, PRE + 0.4)))
    s = sign(o, [70, 18 + y, 290, 96 + y], "눈 오기 전에"); text(s, (180, 54 + y), "미리 뿌리면 덜 쌓인다", INK, px.FB11, "mt")

# ---------------- 6) 25.2~28.8초: 녹(쇠 부식) ----------------
RU = 25.2
def rust(t):
    im = px.canvas(SKY[0]); im = px.dither(im, [0, 0, W, H], SKY[1], 0.3); d = ImageDraw.Draw(im); ts = step(t)
    gy = 500; d.rectangle([0, gy, W, H], fill=WET[1]); d.line([0, gy, W, gy], fill=INK); im = px.dither(im, [0, gy + 1, W, H], WET[0], 0.4); d = ImageDraw.Draw(im)
    # 다리 난간(쇠, 위) + 차 바퀴 휠(아래) — 녹 점이 퍼짐
    panel(d, [0, 150, W, 172], STEEL, bevel=2)
    for x in range(20, W, 60): panel(d, [x, 172, x + 12, 320], STEEL, bevel=1)
    panel(d, [0, 320, W, 336], STEEL, bevel=2)
    cx, cy = 180, 430; d.ellipse([cx - 80, cy - 80, cx + 80, cy + 80], fill=INK); d.ellipse([cx - 56, cy - 56, cx + 56, cy + 56], fill=STEEL[1], outline=INK)
    d.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], fill=STEEL[2], outline=INK)
    for k in range(6): a = k * math.pi / 3; d.ellipse([cx + 36 * math.cos(a) - 6, cy + 36 * math.sin(a) - 6, cx + 36 * math.cos(a) + 6, cy + 36 * math.sin(a) + 6], fill=STEEL[0], outline=INK)
    g = seg(ts, RU + 0.2, 28.4)
    r = np.random.RandomState(5)
    for k in range(70):
        x, y = r.randint(0, W), r.choice([r.randint(150, 172), r.randint(320, 336), r.randint(cy - 56, cy + 56)])
        if r.rand() < g:
            if y > 340 and (x - cx) ** 2 + (y - cy) ** 2 > 56 ** 2: continue
            rr = 2 + int(5 * g * r.rand()); d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=RUST[1] if k % 3 else RUST[0]); d.point((x - 1, y - 1), fill=RUST[2])
    for k in range(10):  # 튀는 소금물 방울
        q = ((t - RU) * 0.9 + k / 10) % 1.0; x = 20 + k * 34; y = 360 + 140 * q
        d.rectangle([x, y, x + 1, y + 2], fill=SNOW[2])
    if ts >= 25.8: leader(d, [100, 160, 70, 100]); tag(im, (30, 86), "다리 난간")
    if ts >= 26.2: d = ImageDraw.Draw(im); leader(d, [cx + 56, cy - 30, 300, 370]); tag(im, (340, 356), "차 바퀴", anchor="r")
    return im

def ov_rust(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, RU, RU + 0.4)))
    s = sign(o, [70, 18 + y, 290, 66 + y], "단점: 쇠가 녹슨다", chains=True)

# ---------------- 7) 28.8~34초: 결국 넉가래 ----------------
FIN = 28.8
def shovel(t):
    gy = 420; im = road_bg(gy, 8); d = ImageDraw.Draw(im); ts = step(t)
    # 두 병사가 넉가래로 밂: 지나간 자리는 검은 길, 앞쪽엔 눈 더미가 커짐
    x = 30 + 120 * seg(ts, FIN, T); pile = 10 + 24 * seg(ts, FIN, T)
    d.rectangle([0, gy + 30, x + 60, gy + 120], fill=WET[1]); im = px.dither(im, [0, gy + 30, x + 60, gy + 120], SNOW[0], 0.2); d = ImageDraw.Draw(im)
    d.polygon([(x + 70, gy + 66), (x + 90, gy + 60 - pile), (x + 120, gy + 56 - pile * 1.2), (x + 150, gy + 66)], fill=SNOW[2], outline=INK)
    for k, (ox, oy) in enumerate(((0, 0), (40, 50))):
        im = oval_shadow(im, x + ox, gy + 66 + oy, 40, 6, 0.6); soldier(im, x + ox, gy + 64 + oy, step(t) * 7 + k * 1.3)
    snow_fall(d := ImageDraw.Draw(im), t, 60, 15, 35)
    d.rectangle([328, 440, 352, H], fill=NIGHT[1], outline=INK)
    d.polygon([(0, H), (0, 610), (140, 600), (200, 620), (200, H)], fill=SNOW[2], outline=INK)
    return im

def ov_shovel(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, FIN, FIN + 0.4)))
    s = sign(o, [14, 18 + y, 346, 110 + y], "물 0°C  vs  진한 염화칼슘 물")
    bx = big(o, (110, 72 + y), "0", CREAM[0], scale=2); text(s, (bx[2] + 2, bx[3] - 14), "°C", INK, px.FB11)
    s.polygon([(170, 64 + y), (186, 72 + y), (170, 80 + y)], fill=GOLD[0])
    bx = big(o, (250, 72 + y), "-50", GOLD[1], scale=2); text(s, (bx[2] + 2, bx[3] - 14), "°C", INK, px.FB11); text(s, (bx[0] - 2, bx[3] - 14), "약", INK, px.FB11, "ra")
    if ts >= 30.0: chip(o, (14, 130), "쌓인 눈은 빨리 치운다", ramp=STEEL)

# ---------------- 타임라인 ----------------
CAPS = [(0, 2.6, "하얀 가루 한 줌, 눈이 왜 녹을까?", "왜 녹을까"), (2.6, 5.2, "비밀은 물이 어는 온도에 있다", "어는 온도"),
        (5.2, 8.4, "물은 0도에서 얼지만", "0도"), (8.4, 11.6, "소금기가 섞이면 더 추워야 언다", "더 추워야"),
        (11.6, 14.8, "염화칼슘은 공기 중 습기를 빨아들이고", "습기"), (14.8, 18.0, "물에 녹으면서 열까지 낸다", "열까지"),
        (18.0, 21.6, "진한 염화칼슘 물은 약 영하 50도에도 안 언다", "영하 50도"), (21.6, 25.2, "눈 오기 전 미리 뿌리면 덜 쌓인다", "미리"),
        (25.2, 28.8, "단, 쇠를 녹슬게 해 차와 다리엔 독", "녹슬게"), (28.8, 31.6, "그래서 쌓인 눈은 빨리 치워야 한다", "빨리"),
        (31.6, T, "오늘 밤 제설, 넉가래 몇 번 밀었나요?", "넉가래")]
SHAKES = [(DROP, 3), (HEAT, 2), (20.0, 2)]
SFX = [(0.0, "whoosh_soft"), (0.05, "pop_low"), (0.2, "whoosh_rise")] + [(DROP + i * 0.04, "tick") for i in range(6)] + [(DROP, "hit_crunch"),
       (2.6, "blip"), (5.0, "whoosh_soft"), (5.2, "whoosh_rise"), (6.8, "zap"), (7.0, "pop_8bit"), (ION, "pop_low"), (ION + 0.6, "buzz_down"), (ION + 0.8, "blip"),
       (11.4, "whoosh_soft"), (11.6, "pop_low"), (12.4, "pop_8bit"), (12.8, "blip_soft"), (13.0, "blip"), (HEAT, "zap"), (HEAT + 0.05, "hit_crunch"),
       (17.8, "whoosh_soft"), (COLD, "pop_low")] + [(COLD + 0.3 + i * 0.034, "tick") for i in range(50)] + [(20.0, "clank"), (20.05, "buzz_down"),
       (21.4, "whoosh_soft"), (PRE, "pop_low"), (22.2, "pop_8bit"), (22.6, "pop_8bit"), (25.0, "whoosh_soft"), (RU, "pop_low"), (25.8, "clank"), (26.2, "clank"),
       (28.6, "whoosh_soft"), (FIN, "pop_low"), (29.4, "whoosh_soft"), (30.0, "blip"), (30.4, "whoosh_soft"), (31.6, "jingle_up")]
SILENT = [(DROP - 0.2, DROP), (HEAT - 0.2, HEAT), (19.8, 20.0)]

def scene_at(t):
    if t < ZIN[0]:
        z = 1.0 + 0.10 * in_out(seg(t, 0, ZIN[0])); return hook(t), 180, 360 + 40 * in_out(seg(t, 0, ZIN[0])), z, ov_hook
    if t < ZIN[1]:  # 녹은 자리로 파고듦(연속 줌)
        u = in_cubic(seg(t, ZIN[0], ZIN[1])); return hook(t, True), 180 + (SPOT[0] - 180) * u, 400 + (SPOT[1] - 400) * u, 1.1 + 6.0 * u, ov_section
    if t < 11.6:
        z = 1 + 1.2 * (1 - out_cubic(seg(t, ZIN[1], ZIN[1] + 0.8))) + 0.04 * seg(t, ION, 11.6); return section(t), 180, 360, z, ov_section
    if t < COLD:
        z = 1.06 - 0.06 * out_cubic(seg(t, 11.6, 12.4)) + 0.08 * in_out(seg(t, HEAT, COLD)); return grain(t), 180, 340, z, ov_grain
    if t < PRE:
        z = 1.0 + 0.10 * in_out(seg(t, COLD, PRE)); return cold(t), 220, 300 + 40 * seg(t, COLD, PRE), z, ov_cold
    if t < RU:
        z = 1.04; return pre(t), 160 + 40 * seg(t, PRE, RU), 400, z, ov_pre
    if t < FIN:
        z = 1.0 + 0.1 * in_out(seg(t, RU, FIN)); return rust(t), 180, 330, z, ov_rust
    z = 1.06 - 0.06 * out_cubic(seg(t, FIN, 29.8)) + 0.04 * in_out(seg(t, 31.6, T)); return shovel(t), 180, 400, z, ov_shovel

def overlay(out, t, fn):
    """간판·칩: 카메라 줌·흔들림과 무관하게 화면에 고정(줌으로 글자가 잘리지 않게)"""
    h = Image.new("RGB", (W, H), (255, 0, 255)); fn(h, t)
    key = (np.asarray(h) == (255, 0, 255)).all(-1); O = np.asarray(out).copy(); U = np.asarray(px.up(h))
    K = np.repeat(np.repeat(~key, S, 0), S, 1); O[K] = U[K]; return Image.fromarray(O)

BOUNDS = [(6.5, 6.8), (11.3, 11.6), (17.7, 18.0), (21.3, 21.6), (24.9, 25.2), (28.5, 28.8)]
def frame(t):
    im, cx, cy, z, ov = scene_at(t); out = px.cam(im, cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: nim, ncx, ncy, nz, _ = scene_at(b + 0.001); out = px.dissolve(out, px.cam(nim, ncx, ncy, nz), seg(t, a, b))
    out = px.shake(out, t, SHAKES); out = overlay(out, t, ov); return px.hud(out, t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD116", SFX, SILENT, only=[0, 1.05, 2, 5, 6.0, 9.6, 13, 16, 19.5, 23, 27, 30, 33.9])
    else: px.render_video(frame, T, OUT, "MD116", SFX, SILENT, bgm="daily3"); print("done")
