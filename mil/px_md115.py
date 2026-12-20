"""MD115 KAAV 상륙돌격장갑차 (픽셀 v2, 34초, 병기 해부) → out/MD115/MD115.mp4 + contact.png
사용: python mil/px_md115.py [--preview]   (먼저 assets_px_kaav.py로 kv_34·kv_side·kv_rear를 out/MD115/3d에 렌더)
흐름: 0초 밤바다, 상륙함 뒤 램프에서 KAAV가 바다로 뛰어듦(간판 '물 위 13km/h') → 옆모습: 함정에서 해안까지 헤엄, 승무원 3·병력 21
→ 뒤쪽 워터젯으로 줌인 → 단면: 펌프가 물을 빨아 뒤로 뿜고, 반작용으로 차체가 앞으로 → 물 위 약 13km/h, 해변에 올라 땅 72km/h
→ 미 AAV7A1 기술 도입·국내 생산 → 2026년 5월 KAAV-II 시제품 공개(물 위 20km/h 안팎) + 질문.
사실: army-technology(AAV7A1/KAAV7A1), FAS, BAE Systems, Army Recognition(2026-05-19), 헤럴드경제(2026-05-18), 비즈한국(2019-05-03),
The Defense Post(2026-05-25)에서 2곳 이상 일치한 값만. 장비 모양은 개략 그림(실제 제원·내부 구조 아님), 워터젯 단면은 원리 설명용.
간판·칩 글자는 카메라 줌 뒤 화면 고정층(overlay)에 그려 줌으로 잘리지 않게 한다. 카메라·입자 30fps, 물체 12fps 스텝."""
import math, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px
from px import (W, H, S, INK, NIGHT, STEEL, CREAM, GOLD, OLIVE, SEA, HAZE, DECKR, GLASSR, panel, screw, text, big, sign, tag, leader,
                seg, out_back, in_out, out_cubic, in_cubic, step, clamp, chip, burst, draw_parts, star, sprite)
FPS, T = 30, 34.0
SRC, OUT = "out/MD115/3d", "out/MD115"
SAND = ((70, 62, 44), (120, 106, 74), (170, 154, 112))   # 밤 모래사장
RAMPS = [((111, 123, 84), OLIVE), ((56, 56, 52), (INK, INK, DECKR[0])), ((170, 172, 168), STEEL), ((149, 153, 155), STEEL), ((63, 89, 105), GLASSR)]
_YS, _XS = np.mgrid[0:H, 0:W]

def shot(n, k=1):
    t, sh = px.toon(Image.open(f"{SRC}/{n}_lit.png"), Image.open(f"{SRC}/{n}_alb.png"), RAMPS)
    a = json.load(open(f"{SRC}/{n}_anchors.json"))
    if k != 1:
        t = t.resize((int(t.width / k), int(t.height / k)), Image.NEAREST); sh = np.asarray(Image.fromarray(sh).resize((t.width, t.height), Image.NEAREST))
        a = {q: (x / k, y / k) for q, (x, y) in a.items()}
    return t, sh, a
K34, KSIDE, KREAR = shot("kv_34"), shot("kv_side"), shot("kv_rear")
KSIDE_S = shot("kv_side", 1.6)

def A(s, k, dx, dy): x, y = s[2][k]; return (x + dx, y + dy)
def paste(im, spr, x, y): im.paste(spr, (int(x), int(y)), spr); return im
def put(im, s, dx, dy, dn=0.6, shadow=True, sq=1.0):
    """툰 장비(+바닥 그림자 디더)를 (dx,dy)만큼 옮겨 붙임. sq<1이면 세로로 눌림(착수 squash, 바닥 기준)"""
    t, sh, a = s
    if sq != 1.0:
        gy = a["gnd"][1]; nh = int(t.height * sq); t = t.resize((t.width, nh), Image.NEAREST); dy += gy * (1 - sq)
    if shadow:
        m = np.zeros((H, W), bool); h_, w_ = sh.shape; x0, y0 = int(dx), int(dy)
        xs0, ys0 = max(0, -x0), max(0, -y0); xs1, ys1 = min(w_, W - x0), min(h_, H - y0)
        if xs1 > xs0 and ys1 > ys0: m[y0 + ys0:y0 + ys1, x0 + xs0:x0 + xs1] = sh[ys0:ys1, xs0:xs1]
        im = px.dither_mask(im, m, INK, dn)
    im.paste(t, (int(dx), int(dy)), t); return im

def wet(im, s, dx, dy, wl, t, foam=True):
    """물에 뜬 모습: 장비 실루엣 중 수면(wl) 아래를 바닷물색(디더)으로 덮고, 수면선에 물보라 띠(30fps로 출렁)"""
    spr = s[0]; al = np.asarray(spr)[..., 3] > 0; m = np.zeros((H, W), bool); h_, w_ = al.shape; x0, y0 = int(dx), int(dy)
    xs0, ys0 = max(0, -x0), max(0, -y0); xs1, ys1 = min(w_, W - x0), min(h_, H - y0)
    if xs1 > xs0 and ys1 > ys0: m[y0 + ys0:y0 + ys1, x0 + xs0:x0 + xs1] = al[ys0:ys1, xs0:xs1]
    wav = wl + 2 * np.sin(_XS / 9.0 + t * 7)
    under = m & (_YS > wav); a = np.array(im); a[under] = SEA[1]; im = Image.fromarray(a)
    im = px.dither_mask(im, under & (_YS > wav + 8), SEA[0], 0.5)
    if foam and m.any():
        xs = np.where(m.any(0))[0]; xa, xb = xs.min() - 6, xs.max() + 6; d = ImageDraw.Draw(im)
        for x in range(xa, xb, 2):
            y = wl + 2 * math.sin(x / 9.0 + t * 7) - (1 if (x // 2 + int(t * 30)) % 3 else 0)
            d.rectangle([x, y - 1, x + 1, y], fill=CREAM[2] if (x // 4 + int(t * 15)) % 3 else SEA[2])
    return im

# ---------------- 배경 ----------------
def night_sea(hy=250, seed=3):
    im = px.seascape(hy, seed, islands=False); d = ImageDraw.Draw(im); r = np.random.RandomState(seed)
    for _ in range(40): d.point((r.randint(0, W), r.randint(0, hy - 80)), fill=CREAM[0])
    return im

def ship_far(d, x, y, w):
    """먼 상륙함 실루엣(배경 소품)"""
    d.polygon([(x, y), (x + w, y), (x + w * 0.92, y + w * 0.08), (x + w * 0.06, y + w * 0.08)], fill=HAZE[0], outline=INK)
    d.rectangle([x + w * 0.55, y - w * 0.12, x + w * 0.8, y], fill=HAZE[0], outline=INK); d.line([x + w * 0.68, y - w * 0.24, x + w * 0.68, y - w * 0.12], fill=HAZE[0])
    d.point((x + w * 0.68, y - w * 0.24), fill=GOLD[1])

BG1 = night_sea(250)
def ship_stern(im, t):
    """중경 왼쪽: 상륙함 선미(뒤 램프를 바다로 내린 모습) — 회색 선체 + 열린 문 안쪽 어둠 + 램프"""
    d = ImageDraw.Draw(im)
    d.polygon([(-10, 120), (150, 120), (170, 300), (-10, 300)], fill=HAZE[1], outline=INK)
    im = px.dither(im, [-10, 220, 170, 300], HAZE[0], 0.5); d = ImageDraw.Draw(im)
    d.line([-10, 121, 150, 121], fill=HAZE[2]); d.rectangle([-10, 136, 156, 141], fill=HAZE[0])
    d.rectangle([20, 160, 140, 280], fill=INK); im = px.dither(im, [24, 164, 136, 276], NIGHT[1], 0.3); d = ImageDraw.Draw(im)  # 열린 문(갑판 안)
    for k in range(4): d.rectangle([30 + k * 28, 168, 38 + k * 28, 172], fill=GOLD[1] if (int(t * 2) + k) % 2 else GOLD[0])  # 안쪽 작업등
    d.polygon([(20, 280), (140, 280), (210, 330), (90, 330)], fill=HAZE[0], outline=INK)  # 내린 램프(물에 닿음)
    for k in range(5): d.line([40 + k * 22, 282, 110 + k * 22, 328], fill=HAZE[1])
    return im

def fg_rail(im):
    """전경: 오른쪽 아래 크게 잘린 함정 난간·밧줄 걸이(소품)"""
    d = ImageDraw.Draw(im)
    d.polygon([(250, 640), (250, 560), (360, 520), (360, 640)], fill=HAZE[0], outline=INK); im = px.dither(im, [250, 560, 360, 640], INK, 0.4); d = ImageDraw.Draw(im)
    for x in (270, 315, 352): d.rectangle([x - 3, 470 - (x - 270) * 0.3, x + 3, 600], fill=STEEL[1], outline=INK)
    d.line([262, 480, 360, 452], fill=STEEL[2], width=3); d.line([262, 520, 360, 494], fill=STEEL[1], width=3)
    d.ellipse([286, 585, 330, 611], fill=SAND[0], outline=INK); d.arc([292, 590, 324, 606], 180, 360, fill=SAND[2])  # 감은 밧줄
    return im

# ---------------- 1) 0~5.2초: 램프에서 바다로 ----------------
SPL = 1.0                     # 착수 순간
P0, P1 = (-60, -30), (40, 70)  # 램프 위 → 물
WL1 = 70 + K34[2]["gnd"][1] - 48
SPLP = burst(5, SPL, 40, 210, WL1, 150, -90, 70, 220, 1.0) + burst(6, SPL, 20, 150, WL1, 120, -120, 30, 200, 0.9)
def hook(t, zoom=False):
    im = BG1.copy(); d = ImageDraw.Draw(im); ts = step(t); ship_far(d, 250, 238, 80)
    im = ship_stern(im, t); d = ImageDraw.Draw(im); px.waves(d, 250, t)
    u = in_cubic(seg(ts, 0.25, SPL)); dx = P0[0] + (P1[0] - P0[0]) * u; dy = P0[1] + (P1[1] - P0[1]) * u
    if ts >= SPL: dy = P1[1] + 4 * math.sin((ts - SPL) * 3.0) * math.exp(-(ts - SPL) * 0.6) + 2 * math.sin(ts * 2.2)
    sq = 0.9 if SPL <= ts < SPL + 0.17 else 1.0
    im = put(im, K34, dx, dy, shadow=False, sq=sq)
    if ts >= SPL - 0.05: im = wet(im, K34, dx, dy, WL1 + (dy - P1[1]) * 0.3, t)
    d = ImageDraw.Draw(im)
    if not zoom:
        draw_parts(d, SPLP, t, (SEA[2], CREAM[1], CREAM[2]))
        if SPL <= t < SPL + 0.12: star(d, 200, WL1, 30, (SEA[2], CREAM[1], CREAM[2]))
        if ts >= SPL + 0.3:  # 뒤로 남는 물결 자국(V자)
            for k in range(3):
                q = ((t - SPL) * 0.8 + k * 0.33) % 1.0; x = 120 - q * 90
                d.arc([x - 30 * q - 6, WL1 + 2, x + 30 * q + 6, WL1 + 14 + 10 * q], 0, 180, fill=SEA[2])
    return fg_rail(im)

def ov_hook(o, t):
    ts = step(t); y = int(-6 * (1 - out_back(seg(ts, 0.0, 0.3))))
    s = sign(o, [176, 18 + y, 346, 126 + y], "물 위 속도")
    bx = big(o, (238, 82 + y), "13", GOLD[1], scale=2)
    text(s, (bx[2] + 4, bx[3] - 26), "km/h", INK, px.FB11); text(s, (bx[0] - 4, bx[3] - 14), "약", INK, px.FB11, "ra")
    if ts >= SPL: chip(o, (14, 140), "착수!")
    if ts >= 2.6: chip(o, (14, 160), "해병대 상륙돌격장갑차")
    if ts >= 3.4: chip(o, (14, 180), "KAAV", ramp=STEEL)

# ---------------- 2) 5.2~10.8초: 함정 → 해안, 승무원 3·병력 21 ----------------
HY2 = 300
def cross_bg():
    im = night_sea(HY2, 8); d = ImageDraw.Draw(im); ship_far(d, 12, 284, 70)
    # 오른쪽 해안선(모래 언덕 + 야자 없는 낮은 풀)
    d.polygon([(250, HY2), (290, HY2 - 18), (330, HY2 - 22), (360, HY2 - 26), (360, HY2)], fill=SAND[1], outline=INK)
    im = px.dither(im, [250, HY2 - 26, 360, HY2], SAND[0], 0.4); d = ImageDraw.Draw(im)
    for k in range(6): x = 300 + k * 10; d.line([x, HY2 - 22, x + 2, HY2 - 30], fill=OLIVE[0])
    return im
BG2 = cross_bg()
WL2 = 430
def cross(t):
    im = BG2.copy(); d = ImageDraw.Draw(im); ts = step(t); px.waves(d, HY2, t)
    s = KSIDE; dx = -20 + 26 * seg(ts, 5.2, 10.8); dy = WL2 - s[2]["gnd"][1] + 44 + 2 * math.sin(ts * 2.4)
    # 뒤로 뿜는 물(워터젯) 줄기: 30fps로 흐름
    jx, jy = A(s, "jet", dx, dy)
    for k in range(10):
        q = ((t * 1.6 + k * 0.1) % 1.0); x = jx - 6 - q * 70; y = WL2 - 2 - 6 * math.sin(q * math.pi)
        d.rectangle([x - 2, y - 1, x + 2, y + 1], fill=CREAM[2] if k % 2 else SEA[2])
    im = put(im, s, dx, dy, shadow=False); im = wet(im, s, dx, dy, WL2, t); d = ImageDraw.Draw(im)
    for k in range(4):  # 뒤로 길게 남는 항적
        x = jx - 20 - k * 40; d.line([x - 16, WL2 + 4 + k * 3, x + 6, WL2 + 4 + k * 3], fill=CREAM[0])
    if ts >= 8.0:  # 지붕 해치에서 탑승 표시(지시선)
        tx, ty = A(s, "top", dx, dy); leader(d, [tx, ty, tx - 30, 220]); tag(im, (tx - 100, 206), "승무원 3")
        sx, sy = A(s, "side", dx, dy)
        if ts >= 8.8: d = ImageDraw.Draw(im); leader(d, [sx + 40, sy, sx + 90, 220]); tag(im, (sx + 62, 206), "병력 21")
    # 전경: 아래쪽 크게 잘린 파도 마루
    d = ImageDraw.Draw(im)
    pts = [(0, 640)] + [(x, 560 + 14 * math.sin(x / 40.0 + t * 1.5)) for x in range(0, W + 8, 8)] + [(W, 640)]
    d.polygon(pts, fill=SEA[0], outline=INK); im = px.dither(im, [0, 560, W, 640], INK, 0.3); d = ImageDraw.Draw(im)
    for x in range(0, W, 8): y = 560 + 14 * math.sin(x / 40.0 + t * 1.5); d.line([x, y - 1, x + 4, y - 1], fill=SEA[2])
    return im

def ov_cross(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 5.2, 5.6)))
    s = sign(o, [14, 18 + y, 196, 106 + y], "함정 → 해안")
    text(s, (105, 50 + y), "바다를 건넌다", INK, px.FB11, "mt")
    if ts >= 8.0:
        y2 = int(-150 + 150 * out_back(seg(ts, 8.0, 8.4)))
        s2 = sign(o, [206, 18 + y2, 346, 126 + y2], "태우는 병력")
        n = 21 if ts >= 9.4 else int(21 * seg(ts, 8.4, 9.4)); bx = big(o, (262, 84 + y2), f"{n}", GOLD[1], scale=2)
        text(s2, (bx[2] + 4, bx[3] - 14), "명", INK, px.FB11)
        for k in range(min(n, 21)):  # 병력 칸(21칸 게이지)
            x = 214 + (k % 11) * 11; yy = 106 + y2 + (k // 11) * 0
            if k < 11: o_d = ImageDraw.Draw(o); o_d.rectangle([x, 110 + y2, x + 7, 115 + y2], fill=GOLD[1], outline=INK)
        if ts >= 10.0: chip(o, (W - 14, 140), "AAV7A1 기준 3/21", ramp=STEEL, anchor="r")

# ---------------- 3) 10.8~20초: 워터젯으로 줌 → 단면 ----------------
ZIN = (10.8, 12.6)
D3 = (30, 40)
WL3 = D3[1] + KREAR[2]["gnd"][1] - 46
def rear_view(t):
    im = night_sea(240, 5); d = ImageDraw.Draw(im); px.waves(d, 240, t); ship_far(d, 270, 228, 60)
    im = put(im, KREAR, *D3, shadow=False); im = wet(im, KREAR, *D3, WL3, t); d = ImageDraw.Draw(im)
    for key in ("jet", "jet2"):  # 수면 바로 아래 워터젯에서 뿜는 거품
        jx, jy = A(KREAR, key, *D3)
        for k in range(8):
            q = ((t * 1.8 + k * 0.125) % 1.0); x = jx - q * 60 - 4; y = WL3 + 3 + q * 10 + 3 * math.sin(k)
            d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=CREAM[2] if k % 2 else SEA[2])
    return fg_rail(im)

DY = 330                      # 단면 수면 높이
def section(t):
    """옆 단면(앞=오른쪽): 차체 뒤쪽 바닥 흡입구 → 관 → 임펠러(펌프) → 뒤 분사구. 물 알갱이가 흐르고 뒤로 뿜는다"""
    im = px.canvas(SEA[0]); d = ImageDraw.Draw(im); ts = step(t)
    im = px.dither(im, [0, 0, W, DY], NIGHT[1], 0.6); d = ImageDraw.Draw(im)
    d.rectangle([0, DY, W, H], fill=SEA[1]); im = px.dither(im, [0, DY + 1, W, H], SEA[0], 0.4); d = ImageDraw.Draw(im)
    d.line([0, DY, W, DY], fill=SEA[2])
    for x in range(0, W, 10): d.line([x, DY - 1 + (x // 10 + int(t * 15)) % 2, x + 5, DY - 1 + (x // 10 + int(t * 15)) % 2], fill=CREAM[0])
    # 차체 단면(뒤 끝 x=70, 오른쪽으로 이어짐): 겉판 + 안쪽 어둠 + 바닥
    hull = [(70, 180), (W + 5, 180), (W + 5, 470), (90, 470), (70, 450)]
    d.polygon(hull, fill=OLIVE[1], outline=INK); d.polygon([(82, 194), (W + 5, 194), (W + 5, 456), (96, 456), (82, 442)], fill=NIGHT[1], outline=INK)
    im = px.dither(im, [82, 194, W, 456], NIGHT[0], 0.4); d = ImageDraw.Draw(im)
    for x in (120, 250): screw(d, x, 187); screw(d, x, 463)
    # 물길 관: 바닥 흡입구(x 230~280) → 위로 꺾여 → 왼쪽 분사구(x 70, y 400)
    duct = [(70, 398), (196, 398), (226, 414), (250, 456), (290, 456), (266, 374), (232, 346), (70, 346)]
    d.polygon(duct, fill=SEA[1], outline=INK); d.line([72, 348, 228, 348], fill=SEA[2])
    d.rectangle([228, 456, 290, 470], fill=SEA[1]); [d.line([234 + k * 12, 457, 234 + k * 12, 469], fill=STEEL[1]) for k in range(5)]  # 흡입구 격자
    d.rectangle([58, 342, 74, 402], fill=STEEL[1], outline=INK)  # 분사구 테
    # 임펠러(관 안, x≈150): 12fps로 도는 날개
    cx, cy = 150, 373; a = ts * 9.0
    d.rectangle([cx - 3, 322, cx + 3, 352], fill=STEEL[0], outline=INK)  # 축
    for k in range(3):
        aa = a + k * 2 * math.pi / 3; ex, ey = cx + 9 * math.cos(aa), cy + 22 * math.sin(aa)
        d.polygon([(cx, cy), (ex - 6, ey), (ex + 6, ey)], fill=GOLD[1], outline=INK)
    d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=STEEL[2], outline=INK)
    # 엔진 상자(위, 소품)
    panel(d, [150, 230, 300, 320], STEEL, bevel=2); d.rectangle([160, 240, 290, 250], fill=DECKR[0]); [screw(d, x, 312) for x in (158, 292)]
        # 물 알갱이: 아래에서 흡입 → 관 → 임펠러 지나며 빨라짐 → 분사
    path = [(260, 560), (262, 470), (262, 440), (246, 396), (215, 375), (150, 373), (72, 373), (-40, 380)]
    on = seg(ts, 13.6, 14.2)
    if on > 0:
        for k in range(26):
            q = (t * 0.55 + k / 26) % 1.0; q2 = q ** 0.6 if q > 0.55 else q  # 뒤쪽에서 빨라짐
            x, y, _ = px.point_on(path, q2)
            if q2 > 0.82: d.line([x, y, x + 10, y], fill=CREAM[2])
            d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=CREAM[2] if k % 3 else SEA[2])
    # 뿜는 물기둥(분사구 밖)
    if ts >= 14.4:
        L = 70 * out_cubic(seg(ts, 14.4, 15.0))
        for k in range(12): yy = 348 + k * 4; d.line([66 - L * (0.7 + 0.3 * ((k + int(t * 30)) % 3) / 2), yy, 66, yy], fill=CREAM[2] if k % 2 else SEA[2])
    # 반작용 화살표(차체 앞으로)
    if ts >= 17.0:
        g = out_back(seg(ts, 17.0, 17.5)); x0 = 200; x1 = x0 + 120 * g
        d.line([x0, 290 - 70, x1, 290 - 70], fill=INK, width=9); d.line([x0, 220, x1, 220], fill=GOLD[1], width=5)
        d.polygon([(x1, 206), (x1 + 20, 220), (x1, 234)], fill=GOLD[1], outline=INK)
    if ts >= 14.4:
        a2 = out_back(seg(ts, 14.4, 14.9)); x1 = 60 - 50 * a2
        d.line([60, 420 + 20, x1, 440], fill=INK, width=9); d.line([60, 440, x1, 440], fill=CREAM[1], width=5)
        d.polygon([(x1, 426), (x1 - 18, 440), (x1, 454)], fill=CREAM[1], outline=INK)
    if ts >= 13.8: leader(d, [262, 466, 300, 520]); tag(im, (300, 520), "흡입구", anchor="r")
    if ts >= 14.4: d = ImageDraw.Draw(im); leader(d, [150, 380, 170, 520]); tag(im, (110, 530), "펌프 날개")
    if ts >= 15.0: d = ImageDraw.Draw(im); leader(d, [66, 386, 40, 500]); tag(im, (14, 500), "분사구")
    return im

def ov_section(o, t):
    ts = step(t)
    if ts >= ZIN[0]:
        y = int(-150 + 150 * out_back(seg(ts, ZIN[0], ZIN[0] + 0.4)))
        s = sign(o, [14, 18 + y, 206, 106 + y], "뒤쪽 워터젯")
        text(s, (110, 50 + y), "양쪽에 2개", INK, px.FB11, "mt")
    if ts >= 17.0:
        y = int(-150 + 150 * out_back(seg(ts, 17.0, 17.4)))
        s = sign(o, [216, 18 + y, 346, 106 + y], "반작용")
        text(s, (281, 46 + y), "물은 뒤로", INK, px.FB11, "mt"); text(s, (281, 62 + y), "차체는 앞으로", INK, px.FB11, "mt")
    if ts >= 13.6: chip(o, (14, 120), "물을 빨아들여 뒤로 뿜는다")

# ---------------- 4) 20~26초: 물 13km/h → 해변 72km/h ----------------
GY4 = 470
def beach_bg():
    im = night_sea(250, 11); d = ImageDraw.Draw(im)
    # 왼쪽은 바다, 오른쪽으로 모래 경사(해변)
    d.polygon([(170, GY4 + 40), (220, GY4 - 6), (W, GY4 - 30), (W, H), (170, H)], fill=SAND[1], outline=INK)
    im = px.dither(im, [170, GY4 + 10, W, H], SAND[0], 0.45); d = ImageDraw.Draw(im)
    for k in range(5): x = 220 + k * 30; d.line([x, GY4 + 20 + k * 7, x + 12, GY4 + 18 + k * 7], fill=SAND[2])  # 모래 결
    for x in (250, 330): d.line([x, GY4 - 6, x, GY4 - 40], fill=STEEL[0], width=2); d.rectangle([x - 6, GY4 - 46, x + 6, GY4 - 40], fill=GOLD[0], outline=INK)  # 해안 표지
    d.ellipse([290, GY4 - 30, 316, GY4 - 16], fill=OLIVE[0], outline=INK)   # 덤불
    return im
BG4 = beach_bg()
LAND = 23.0
DUST = burst(21, LAND + 0.2, 30, 250, GY4, 90, -150, 30, 120, 1.2) + burst(22, LAND + 0.9, 20, 300, GY4 - 10, 80, -160, 25, 120, 1.0)
def beach(t):
    im = BG4.copy(); d = ImageDraw.Draw(im); ts = step(t)
    # 해변선 파도(모래 경계 왼쪽)
    for k in range(3):
        q = (t * 0.5 + k / 3) % 1.0; x = 150 + q * 50; d.line([x, GY4 + 44 - q * 40, x + 40, GY4 + 30 - q * 40], fill=CREAM[1] if q < 0.6 else SEA[2])
    s = KSIDE; a = s[2]
    wl = GY4 + 26
    if ts < LAND: x = -170 + 60 * seg(ts, 20.0, LAND)
    else: x = -110 + 200 * in_out(seg(ts, LAND, 26.0))
    gy = GY4 + 30 - min(40, max(0.0, x + 110) * 0.25)
    dy = gy - a["gnd"][1]
    if ts < LAND: im = put(im, s, x, dy + 2 * math.sin(ts * 2.4), shadow=False); im = wet(im, s, x, dy, wl - 4, t)
    else: im = put(im, s, x, dy, dn=0.6)
    d = ImageDraw.Draw(im); draw_parts(d, DUST, t, SAND)
    if ts >= LAND:
        for k in range(3): xx = x + 10 - k * 18; d.line([xx, gy + 2, xx - 10, gy + 2], fill=SAND[0])  # 궤도 자국
    # 전경: 왼쪽 아래 크게 잘린 철조망 말뚝(해안 소품)
    d.rectangle([14, 520, 30, 640], fill=DECKR[1], outline=INK); d.rectangle([90, 560, 104, 640], fill=DECKR[1], outline=INK)
    for k in range(5): d.arc([10 + k * 18, 540 + (k % 2) * 6, 34 + k * 18, 564 + (k % 2) * 6], 0, 360, fill=STEEL[1])
    return im

def gauge(o, cx, cy, r, v, vmax, lab):
    """속도계: 반원 눈금 + 바늘(값 v) — 간판 위에 그림"""
    d = ImageDraw.Draw(o); d.pieslice([cx - r, cy - r, cx + r, cy + r], 180, 360, fill=CREAM[0], outline=INK)
    for k in range(0, vmax + 1, 10):
        aa = math.pi + math.pi * k / vmax; d.line([cx + math.cos(aa) * (r - 8), cy + math.sin(aa) * (r - 8), cx + math.cos(aa) * (r - 2), cy + math.sin(aa) * (r - 2)], fill=INK)
    aa = math.pi + math.pi * clamp(v / vmax); d.line([cx, cy, cx + math.cos(aa) * (r - 6), cy + math.sin(aa) * (r - 6)], fill=GOLD[0], width=3)
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=INK); text(d, (cx, cy + 4), lab, INK, px.FB11, "mt")

def ov_beach(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 19.6, 20.0)))
    s = sign(o, [70, 18 + y, 290, 150 + y], "물 위" if ts < LAND else "땅 위")
    if ts < LAND: v = 13 * out_back(seg(ts, 20.2, 21.0), 2.0); n = 13
    else: v = 13 + 59 * out_back(seg(ts, LAND, LAND + 1.2), 1.5); n = 13 + int(59 * seg(ts, LAND, LAND + 1.2))
    gauge(o, 130, 130 + y, 44, v, 80, "km/h")
    bx = big(o, (226, 92 + y), f"{n}", GOLD[1], scale=2); text(s, (bx[2] - 2, bx[3] + 2), "km/h", INK, px.FB11, "ra")
    if ts < LAND: text(s, (bx[0] - 4, bx[3] - 14), "약", INK, px.FB11, "ra")
    if ts >= LAND + 0.3: chip(o, (W - 14, 166), "궤도로 달린다", anchor="r")
    if ts >= 21.0: chip(o, (14, 166), "물 위 약 13", ramp=STEEL)

# ---------------- 5) 26~34초: 국내 생산 → KAAV-II ----------------
def origin(t):
    im = BG4.copy(); d = ImageDraw.Draw(im); ts = step(t)
    kx = 40 - 110 * in_out(seg(ts, 29.6, 30.4))
    if ts >= 29.6:  # KAAV-II 시제품: 덮개 씌운 실루엣(모양 미공개 → 덮개), 오른쪽 뒤
        g = out_back(seg(ts, 29.6, 30.1)); x0 = 160; y0 = 300 + int(80 * (1 - g))
        spr = sprite(200, 110, [([(4, 104), (14, 40), (60, 22), (170, 22), (194, 60), (196, 104)], (HAZE[0], HAZE[1], HAZE[2])), ([(70, 24), (100, 6), (130, 6), (140, 24)], (HAZE[0], HAZE[1], HAZE[2]))], sh=6)
        im = px.oval_shadow(im, x0 + 100, y0 + 106, 104, 8); im = paste(im, spr, x0, y0); d = ImageDraw.Draw(im)
        for k in range(4): d.line([x0 + 30 + k * 40, y0 + 30, x0 + 20 + k * 42, y0 + 104], fill=HAZE[0])
        if 29.6 <= t < 29.75: star(d, x0 + 100, y0 + 40, 30, GOLD)
    im = put(im, K34, kx, GY4 - 6 - K34[2]["gnd"][1] + 40, dn=0.6); d = ImageDraw.Draw(im)
    return im

def ov_origin(o, t):
    ts = step(t)
    if ts < 29.6:
        y = int(-150 + 150 * out_back(seg(ts, 26.0, 26.4)))
        s = sign(o, [14, 18 + y, 346, 118 + y], "어디서 왔나")
        panel(s, [34, 50 + y, 150, 86 + y], STEEL); text(s, (92, 61 + y), "미국 AAV7A1", INK, px.FB11, "mt")
        g = out_cubic(seg(ts, 26.6, 27.4)); s.line([156, 68 + y, 156 + 40 * g, 68 + y], fill=GOLD[0], width=3)
        if g >= 1: s.polygon([(196, 60 + y), (206, 68 + y), (196, 76 + y)], fill=GOLD[0])
        if ts >= 27.4: panel(s, [210, 50 + y, 326, 86 + y], GOLD); text(s, (268, 61 + y), "국내 생산", INK, px.FB11, "mt")
        if ts >= 27.8: chip(o, (14, 140), "기술 도입 · 해병대 운용", ramp=STEEL)
    else:
        y = int(-150 + 150 * out_back(seg(ts, 29.6, 30.0)))
        s = sign(o, [14, 18 + y, 346, 150 + y], "물 위 속도 비교")
        X0, K = 120, 9.0  # 1km/h = 9px
        a = out_back(seg(ts, 30.0, 30.6), 1.3); b = out_back(seg(ts, 30.8, 31.6), 1.3)
        text(s, (30, 54 + y), "KAAV", INK, px.FB11); text(s, (30, 90 + y), "KAAV-II", INK, px.FB11)
        if a > 0: panel(s, [X0, 52 + y, X0 + max(4, 13 * K * a), 70 + y], STEEL); text(s, (X0 + 13 * K * a + 6, 54 + y), "약 13", INK, px.FB11)
        if b > 0: panel(s, [X0, 88 + y, X0 + max(4, 20 * K * b), 106 + y], GOLD); text(s, (X0 + 20 * K * b - 4, 110 + y), "20 안팎(km/h)", INK, px.FB11, "ra")
        if ts >= 30.2: chip(o, (W - 14, 166), "2026년 5월 시제품 공개", anchor="r")

# ---------------- 타임라인 ----------------
CAPS = [(0, 2.6, "배에서 바다로 뛰어드는 장갑차?", "바다로"), (2.6, 5.2, "해병대 상륙돌격장갑차 KAAV", "KAAV"),
        (5.2, 8.0, "함정에서 해안까지 바다를 건넌다", "해안까지"), (8.0, 10.8, "승무원 3명이 병력 21명을 태운다", "21명"),
        (10.8, 13.6, "물 위에서 미는 힘은 뒤쪽 워터젯", "워터젯"), (13.6, 17.0, "펌프로 빨아들인 물을 뒤로 뿜고", "뒤로"),
        (17.0, 20.0, "그 반작용으로 차체는 앞으로", "앞으로"), (20.0, 23.0, "물 위에선 시속 약 13km", "13km"),
        (23.0, 26.0, "해변에 오르면 땅에선 시속 72km", "72km"), (26.0, 29.6, "미국 AAV7A1을 들여와 국내 생산", "국내 생산"),
        (29.6, 32.2, "2026년 5월, 후속 KAAV-II 시제품 공개", "KAAV-II"), (32.2, T, "물 위 20km 안팎, 얼마나 달라질까?", "20km")]
SHAKES = [(SPL, 3), (LAND, 2), (29.6, 2)]
SFX = [(0.0, "whoosh_soft"), (0.05, "pop_low"), (0.25, "clank"), (0.5, "whoosh_rise"), (SPL, "boom"), (SPL + 0.02, "hit_crunch"), (1.6, "whoosh_soft"),
       (2.6, "blip"), (3.4, "blip_soft"), (5.0, "whoosh_soft"), (5.2, "pop_low"), (6.0, "whoosh_soft"), (8.0, "pop_8bit")] + \
      [(8.4 + i * 0.05, "tick") for i in range(20)] + [(9.4, "clank"), (10.0, "blip_soft"), (10.8, "whoosh_rise"), (12.6, "zap"), (12.8, "pop_low"),
       (13.6, "whoosh_soft"), (13.8, "pop_8bit"), (14.4, "whoosh_rise"), (15.0, "pop_8bit"), (17.0, "clank"), (17.1, "whoosh_rise"), (19.8, "whoosh_soft"),
       (20.0, "pop_low")] + [(20.2 + i * 0.07, "tick") for i in range(10)] + [(LAND, "hit_crunch"), (LAND + 0.05, "launch_roar")] + \
      [(LAND + i * 0.06, "tick") for i in range(18)] + [(LAND + 1.2, "coin_get"), (25.8, "whoosh_soft"), (26.0, "pop_low"), (26.6, "whoosh_soft"),
       (27.4, "clank"), (27.8, "blip"), (29.6, "boom"), (30.0, "pop_8bit"), (30.2, "blip"), (30.8, "whoosh_rise"), (31.6, "coin_get"), (32.4, "jingle_up")]
SILENT = [(SPL - 0.2, SPL), (LAND - 0.2, LAND), (29.4, 29.6)]

def scene_at(t):
    if t < 5.2:
        z = 1.0 + 0.10 * in_out(seg(t, 0, 5.2)); return hook(t), 180, 300 + 20 * in_out(seg(t, 0, 5.2)), z, ov_hook
    if t < ZIN[0]:
        z = 1.08 - 0.08 * out_cubic(seg(t, 5.2, 6.2)) + 0.06 * in_out(seg(t, 8.0, 10.8)); return cross(t), 180 + 20 * seg(t, 5.2, 10.8), 360, z, ov_cross
    if t < ZIN[1]:  # 뒤쪽 워터젯으로 파고듦(연속 줌)
        u = in_cubic(seg(t, ZIN[0], ZIN[1])); jx, jy = A(KREAR, "jet", *D3)
        return rear_view(t), 180 + (jx - 180) * u, 330 + (jy - 330) * u, 1.0 + 6.0 * u, ov_section
    if t < 20.0:
        z = 1 + 1.2 * (1 - out_cubic(seg(t, ZIN[1], ZIN[1] + 0.8))) + 0.03 * seg(t, 13.6, 20.0)
        return section(t), 180, 360, z, ov_section
    if t < 26.0:
        z = 1.04 + 0.06 * in_out(seg(t, LAND, 26.0)); return beach(t), 180 + 40 * seg(t, LAND, 26.0), 400, z, ov_beach
    z = 1.06 - 0.06 * out_cubic(seg(t, 26.0, 27.0)) + 0.04 * in_out(seg(t, 31.0, T)); return origin(t), 180, 380, z, ov_origin

def overlay(out, t, fn):
    """간판·칩: 카메라 줌·흔들림과 무관하게 화면에 고정(줌으로 글자가 잘리지 않게)"""
    h = Image.new("RGB", (W, H), (255, 0, 255)); fn(h, t)
    key = (np.asarray(h) == (255, 0, 255)).all(-1); O = np.asarray(out).copy(); U = np.asarray(px.up(h))
    K = np.repeat(np.repeat(~key, S, 0), S, 1); O[K] = U[K]; return Image.fromarray(O)

BOUNDS = [(4.9, 5.2), (10.5, 10.8), (12.3, 12.6), (19.7, 20.0), (25.7, 26.0)]
def frame(t):
    im, cx, cy, z, ov = scene_at(t); out = px.cam(im, cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: nim, ncx, ncy, nz, _ = scene_at(b + 0.001); out = px.dissolve(out, px.cam(nim, ncx, ncy, nz), seg(t, a, b))
    out = px.shake(out, t, SHAKES); out = overlay(out, t, ov); return px.hud(out, t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD115", SFX, SILENT, only=[0, 1.05, 2, 5, 9.6, 11.8, 15.5, 18.5, 21.5, 24.5, 28, 31.5, 33.9])
    else: px.render_video(frame, T, OUT, "MD115", SFX, SILENT, bgm="battle2"); print("done")
