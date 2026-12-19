"""MD108 나침반과 편각 (픽셀 v2, 34초, 군대 공감 원리) → out/MD108/MD108.mp4 + contact.png
사용: python mil/px_md108.py [--preview]
흐름: 0초 밤 지도 위 나침반, 바늘이 흔들리다 진북에서 서쪽으로 9도에 멈춤(간판 9°) → 나침반 속으로 줌인: 자석 바늘이 자기장을 따라 섬
→ 북극 위에서 본 지구: 자북극은 북극점과 다른 곳, 시베리아 쪽으로 이동, 세계자기장모델 5년마다 개정
→ 지도 위 1km 걷기: 9도면 옆으로 약 160m → 지도 여백의 편각 그림 → 2011년 약 8도 / 2026년 약 9도 + 질문.
사실: 서울 편각은 공식 지자기 모델 2개(NOAA·BGS 세계자기장모델 WMM2025, IAGA 국제표준자기장 IGRF-14)로 직접 계산해 일치한 값만.
자북극 이동·모델 개정은 NOAA NCEI·한국경제·내셔널지오그래픽, 바늘 원리·지도 보정은 비건뉴스(NCEI·USGS 인용)·NCEI. 이동 속도는 출처·시기마다 달라 뺌.
장비가 없는 편이라 2D 도형(px.sprite·panel)으로 그린다. 간판·칩은 카메라 뒤 고정층에 그려 줌으로 잘리지 않게 한다."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px
from px import (W, H, S, INK, NIGHT, STEEL, CREAM, GOLD, OLIVE, SEA, panel, screw, text, big, sign, tag, leader,
                seg, out_back, in_out, out_cubic, in_cubic, step, clamp, chip, dotted, burst, draw_parts, star, oval_shadow, sprite)
FPS, T = 30, 34.0
OUT = "out/MD108"
EARTH = (NIGHT[0], (58, 48, 32), NIGHT[2])                # 밤 흙바닥(그림자·결은 NIGHT 공유)      # 밤 흙바닥
GRASS = OLIVE                                            # 풀잎(색 수를 줄이려고 올리브 램프 공유)
MAP = ((120, 112, 86), (170, 160, 124), (206, 196, 160))  # 어두운 조명 아래 지도 종이
RED = ((110, 26, 22), (190, 44, 34), (236, 96, 72))
ICE = ((60, 72, 84), (110, 126, 138), (176, 190, 196))
DECL = -9.0                       # 서울, 2026 (WMM2025·IGRF-14 계산 −9.0°)
_YS, _XS = np.mgrid[0:H, 0:W]

def paste(im, spr, x, y): im.paste(spr, (int(x), int(y)), spr); return im

# ---------------- 공통 소품 ----------------
def ground_map(seed=2, mx=(28, 120, 332, 560)):
    """밤 흙바닥 + 펼친 지형도(등고선·격자) + 손전등·연필·돌멩이"""
    im = px.canvas(EARTH[1]); im = px.dither(im, [0, 0, W, H], EARTH[0], 0.3); d = ImageDraw.Draw(im); r = np.random.RandomState(seed)
    for _ in range(60): x, y = r.randint(0, W), r.randint(0, H); d.rectangle([x, y, x + 1, y], fill=EARTH[2])
    x0, y0, x1, y1 = mx
    d.polygon([(x0 + 6, y0 + 8), (x1 + 8, y0 + 4), (x1 + 6, y1 + 8), (x0 + 4, y1 + 6)], fill=INK)  # 지도 그림자
    panel(d, [x0, y0, x1, y1], MAP, bevel=2)
    for k in range(1, 6): d.line([x0 + k * (x1 - x0) // 6, y0 + 3, x0 + k * (x1 - x0) // 6, y1 - 3], fill=MAP[0])   # 격자(도북선)
    for k in range(1, 8): d.line([x0 + 3, y0 + k * (y1 - y0) // 8, x1 - 3, y0 + k * (y1 - y0) // 8], fill=MAP[0])
    cx, cy = (x0 + x1) // 2 - 40, (y0 + y1) // 2 + 60
    for k in range(6):  # 등고선(언덕)
        rx, ry = 40 + k * 26, 26 + k * 17; d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=(MAP[0] if k % 2 else OLIVE[0]))
    d.line([x1 - 90, y0 + 20, x1 - 30, y1 - 30], fill=SEA[2], width=3)  # 개울
    d.line([x0 + 4, y0 + (y1 - y0) // 2, x1 - 4, y0 + (y1 - y0) // 2], fill=MAP[1], width=2)  # 접힌 자국
    return im

def props(im):
    """소품: 손전등(빨간 빛)·연필·돌멩이"""
    d = ImageDraw.Draw(im)
    fl = sprite(90, 30, [(("r", (0, 6, 70, 24)), (INK, NIGHT[2], STEEL[1])), (("r", (66, 2, 88, 28)), STEEL), (("e", (80, 6, 88, 24)), RED)], sh=3)
    im = paste(im, fl.rotate(18, expand=True), 250, 572); im = px.dither(im, [190, 540, 260, 600], RED[0], 0.25)
    pc = sprite(110, 12, [([(0, 6), (12, 0), (108, 0), (108, 11), (12, 11)], GOLD), ([(0, 6), (12, 0), (12, 11)], MAP)], sh=2)
    im = paste(im, pc.rotate(-30, expand=True), 8, 70)
    for x, y, w_ in ((300, 70, 26), (326, 96, 16), (40, 590, 22)):
        st = sprite(w_, int(w_ * 0.7), [(("e", (0, 0, w_ - 1, int(w_ * 0.7) - 1)), STEEL)], sh=3); im = paste(im, st, x, y)
    return im

def fg_grass(im, t=0.0):
    """전경: 화면 아래·왼쪽 가장자리에 크게 잘린 풀잎(바람에 30fps로 흔들림)"""
    d = ImageDraw.Draw(im)
    for k in range(14):
        x = -10 + k * 9 if k < 7 else W - 70 + (k - 7) * 11; base = H; tip = 520 + (k * 37) % 70; sw = 4 * math.sin(t * 2.2 + k)
        d.polygon([(x, base), (x + 4 + sw, tip), (x + 9, base)], fill=GRASS[1] if k % 2 else GRASS[2], outline=INK)
        d.line([x + 3, base - 6, x + 4 + sw, tip + 10], fill=GRASS[0])
    return im

def compass(im, cx, cy, r, a, cut=False):
    """위에서 본 나침반: 금속 테 + 눈금판 + 방위 글자 + 자석 바늘(a도, 위=0, 시계방향 +). cut=True면 유리를 걷어 바늘 속 자석 결을 보임"""
    im = oval_shadow(im, cx + 8, cy + 10, r + 6, r * 0.9 + 6, 0.7); d = ImageDraw.Draw(im)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=STEEL[0], outline=INK)
    d.ellipse([cx - r + 2, cy - r + 2, cx + r - 4, cy + r - 4], fill=STEEL[1])
    d.arc([cx - r + 3, cy - r + 3, cx + r - 3, cy + r - 3], 190, 260, fill=STEEL[2], width=3)
    rf = r - 12; d.ellipse([cx - rf, cy - rf, cx + rf, cy + rf], fill=NIGHT[2], outline=INK)
    im = px.dither_mask(im, ((_XS - cx) ** 2 + (_YS - cy) ** 2 < rf * rf) & (_YS > cy + rf * 0.3), NIGHT[1], 0.5); d = ImageDraw.Draw(im)
    for k in range(72):
        g = math.radians(k * 5); L = 10 if k % 18 == 0 else 6 if k % 2 == 0 else 3
        d.line([cx + math.sin(g) * rf, cy - math.cos(g) * rf, cx + math.sin(g) * (rf - L), cy - math.cos(g) * (rf - L)], fill=MAP[2] if k % 18 else GOLD[1])
    for k, s in enumerate("NESW"):
        g = math.radians(k * 90); text(d, (cx + math.sin(g) * (rf - 22), cy - math.cos(g) * (rf - 22) - 6), s, RED[2] if s == "N" else MAP[2], px.FB11, "mt")
    # 바늘(마름모): 북쪽 반 빨강, 남쪽 반 흰색, 3단 명암(왼쪽 면 밝게)
    g = math.radians(a); L, wd = rf - 30, max(6, r // 14); ux, uy = math.sin(g), -math.cos(g); vx, vy = -uy, ux
    N_ = (cx + ux * L, cy + uy * L); S_ = (cx - ux * L, cy - uy * L); Lt = (cx + vx * wd, cy + vy * wd); Rt = (cx - vx * wd, cy - vy * wd)
    d.polygon([N_, Lt, (cx, cy), Rt], fill=RED[1], outline=INK); d.polygon([N_, Rt, (cx, cy)], fill=RED[0])
    d.polygon([S_, Lt, (cx, cy), Rt], fill=MAP[2], outline=INK); d.polygon([S_, Rt, (cx, cy)], fill=MAP[1])
    d.line([N_, Lt], fill=RED[2])
    if cut:  # 바늘 속 자석 결(작은 화살표가 한 방향으로 정렬)
        for k in range(-3, 4):
            if k == 0: continue
            px_, py_ = cx + ux * L * k / 4.2, cy + uy * L * k / 4.2; q = 5
            d.line([px_ - ux * q, py_ - uy * q, px_ + ux * q, py_ + uy * q], fill=INK, width=2); d.point((px_ + ux * q, py_ + uy * q), fill=GOLD[2])
    d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=GOLD[1], outline=INK); d.point((cx - 2, cy - 2), fill=GOLD[2])
    if not cut: im = px.dither(im, [cx - rf + 10, cy - rf + 8, cx - rf + 40, cy - rf + 50], MAP[2], 0.12)  # 유리 반사(디더)
    return im

def needle_at(t, t0, target, start=60.0):
    """바늘: start에서 target으로 흔들리며 멈춤(감쇠 진동, 12fps 스텝)"""
    u = max(0.0, step(t) - t0); return target + (start - target) * math.exp(-u * 2.6) * math.cos(u * 9.0)

# ---------------- 1) 0~5.2초: 지도 위 나침반, 9도 ----------------
BG1 = props(ground_map())
C1 = (176, 330, 132)
SET = 1.6
def hook(t):
    im = BG1.copy(); cx, cy, r = C1
    # 지도에 인쇄된 진북 화살표(위쪽)
    d = ImageDraw.Draw(im); d.line([cx, cy - r - 8, cx, 132], fill=INK, width=3); d.polygon([(cx - 7, 140), (cx, 124), (cx + 7, 140)], fill=INK)
    a = needle_at(t, 0.0, DECL, 70.0)
    im = compass(im, cx, cy, r, a); d = ImageDraw.Draw(im)
    if t >= SET:  # 진북선(금)·자북선(빨강) + 사이 각
        g = math.radians(DECL); L = r + 60
        d.line([cx, cy, cx, cy - L], fill=GOLD[1], width=2)
        d.line([cx, cy, cx + math.sin(g) * L, cy - math.cos(g) * L], fill=RED[2], width=2)
        u = out_back(seg(t, SET, SET + 0.4)); rr = int(r + 30)
        d.arc([cx - rr, cy - rr, cx + rr, cy + rr], -90 + DECL * u, -90, fill=GOLD[2], width=3)
        if SET <= t < SET + 0.15: star(d, cx - 10, cy - rr, 18, GOLD)
    if t >= SET + 0.4:
        leader(d, [cx, cy - r - 50, 250, 150]); tag(im, (250, 140), "진북(북극점)")
        d = ImageDraw.Draw(im); g = math.radians(DECL); leader(d, [cx + math.sin(g) * (r + 50), cy - math.cos(g) * (r + 50), 60, 186], RED[1]); tag(im, (16, 176), "자북(바늘)", ramp=RED)
    return fg_grass(im, t)

def ov_hook(o, t):
    ts = step(t); y = int(-6 * (1 - out_back(seg(ts, 0.0, 0.3))))
    s = sign(o, [196, 18 + y, 346, 118 + y], "서울 편각")
    if t < SET: big(o, (271, 76 + y), "?", CREAM[0], scale=3)   # 바늘이 멈추기 전엔 물음표
    else:
        bx = big(o, (258, 76 + y), "9", GOLD[1], scale=3); text(s, (bx[2] + 2, bx[1] + 6), "°", INK, px.FB22)
        text(s, (bx[2] + 4, bx[3] - 14), "서쪽", INK, px.FB11)
    if ts >= 2.8: chip(o, (W - 14, 126), "2026년 기준", ramp=STEEL, anchor="r")

# ---------------- 2) 5.2~8.0초: 나침반 속 — 자석 바늘이 자기장을 따라 선다 ----------------
ZIN = (4.4, 5.2)
def inside(t):
    im = px.canvas(NIGHT[0]); im = px.dither(im, [0, 0, W, H], NIGHT[1], 0.4); d = ImageDraw.Draw(im); ts = step(t)
    # 자기장 줄(배경, 30fps로 흐름): 진북에서 9도 기운 방향
    g = math.radians(DECL); ux, uy = math.sin(g), -math.cos(g)
    for k in range(-6, 7):
        ox, oy = 180 + math.cos(g) * k * 34, 330 + math.sin(g) * k * 34
        pts = [(ox - ux * 400, oy - uy * 400), (ox + ux * 400, oy + uy * 400)]
        dotted(d, pts, 1.0, SEA[2] if k % 2 else SEA[1], 6, 6, -t * 40)
    im = compass(im, 180, 340, 168, needle_at(t, 5.4, DECL, 55.0), cut=True); d = ImageDraw.Draw(im)
    if ts >= 6.0:
        leader(d, [180 + ux * 90, 340 + uy * 90, 300, 150], RED[1]); tag(im, (300, 140), "자석 바늘", ramp=RED, anchor="r")
        d = ImageDraw.Draw(im); leader(d, [184, 344, 300, 560]); tag(im, (300, 552), "축", anchor="r")
    if ts >= 6.6: d = ImageDraw.Draw(im); leader(d, [40, 300, 40, 220], SEA[2]); tag(im, (16, 204), "지구 자기장", ramp=(SEA[0], SEA[2], CREAM[2]))
    return fg_grass(im, t)

def ov_inside(o, t):
    ts = step(t)
    if ts >= 5.2:
        y = int(-150 + 150 * out_back(seg(ts, 5.2, 5.6)))
        s = sign(o, [14, 18 + y, 230, 96 + y], "유리를 걷어 보면"); text(s, (122, 56 + y), "바늘 = 작은 자석", INK, px.FB11, "mt")

# ---------------- 3) 8~17초: 북극 위에서 본 지구 — 자북극은 움직인다 ----------------
GC, GR = (180, 330), 150
def globe(t):
    im = px.canvas(INK); im = px.dither(im, [0, 0, W, H], (14, 18, 28), 0.5); d = ImageDraw.Draw(im); r_ = np.random.RandomState(5)
    for _ in range(80): d.point((r_.randint(0, W), r_.randint(0, H)), fill=CREAM[0] if r_.rand() < 0.8 else CREAM[2])
    cx, cy = GC; im = oval_shadow(im, cx + 10, cy + 12, GR + 4, GR + 4, 0.8); d = ImageDraw.Draw(im)
    d.ellipse([cx - GR, cy - GR, cx + GR, cy + GR], fill=SEA[1], outline=INK)
    im = px.dither_mask(im, ((_XS - cx) ** 2 + (_YS - cy) ** 2 < GR * GR) & ((_XS - cx + 50) ** 2 + (_YS - cy + 50) ** 2 > (GR + 10) ** 2), SEA[0], 0.6); d = ImageDraw.Draw(im)
    # 대륙(개략): 위=캐나다 쪽, 아래=시베리아 쪽, 북극 바다는 얼음
    can = [(cx - 120, cy - 70), (cx - 60, cy - 110), (cx + 20, cy - 130), (cx + 90, cy - 100), (cx + 60, cy - 60), (cx - 10, cy - 70), (cx - 70, cy - 40)]
    sib = [(cx - 130, cy + 50), (cx - 60, cy + 100), (cx + 40, cy + 120), (cx + 120, cy + 70), (cx + 90, cy + 40), (cx + 10, cy + 60), (cx - 70, cy + 30)]
    grn = [(cx + 100, cy - 30), (cx + 140, cy - 10), (cx + 130, cy + 20), (cx + 100, cy + 10)]
    for poly in (can, sib, grn): d.polygon(poly, fill=OLIVE[1], outline=INK); d.line(poly[:3], fill=OLIVE[2])
    d.ellipse([cx - 44, cy - 40, cx + 44, cy + 40], fill=ICE[1], outline=INK); d.arc([cx - 40, cy - 36, cx + 36, cy + 30], 190, 260, fill=ICE[2], width=2)
    for k in (1, 2): rr = GR * k / 3; d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=SEA[2])  # 위도선
    star(d, cx, cy, 11, GOLD)
    # 자북극: 캐나다 쪽에서 시베리아 쪽으로(12fps 스텝), 지나온 자리 점
    ts = step(t); u = in_out(seg(ts, 11.2, 13.8)); p0, p1 = (cx - 6, cy - 62), (cx + 10, cy + 28)
    mx, my = p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u
    for k in range(int(u * 8)): q = k / 8; d.rectangle([p0[0] + (p1[0] - p0[0]) * q - 1, p0[1] + (p1[1] - p0[1]) * q - 1] * 1 + [p0[0] + (p1[0] - p0[0]) * q + 1, p0[1] + (p1[1] - p0[1]) * q + 1], fill=RED[2])
    if ts >= 8.4:
        sc = out_back(seg(ts, 8.4, 8.7), 2.2); rr = int(9 * sc)
        d.ellipse([mx - rr, my - rr, mx + rr, my + rr], fill=RED[1], outline=INK); d.line([mx - rr + 3, my, mx + rr - 3, my], fill=CREAM[2])
    if ts >= 8.9:
        d = ImageDraw.Draw(im); leader(d, [cx + 4, cy + 4, 300, 520]); tag(im, (300, 512), "북극점", anchor="r")
        d = ImageDraw.Draw(im); leader(d, [mx - 4, my - 4, 60, 150], RED[1]); tag(im, (16, 136), "자북극", ramp=RED)
    if ts >= 11.0:
        text(d, (cx - 30, cy - 132), "캐나다 쪽", CREAM[2], px.FB11, "mt"); text(d, (cx + 10, cy + 124), "시베리아 쪽", CREAM[2], px.FB11, "mt")
    # 개정 도장(14.6초): 지구 위에 '개정' 판이 쾅
    if ts >= 14.6:
        k = out_back(seg(ts, 14.6, 14.85), 3.0); sc = 1.6 - 0.6 * k; sq = 0.8 if 14.6 <= ts < 14.77 else 1.0
        w_, h_ = int(120 * sc), int(44 * sc * sq); st = sprite(w_ + 2, h_ + 2, [(("r", (0, 0, w_, h_)), GOLD)], sh=3).rotate(-8, expand=True)
        im = paste(im, st, 96 - st.width // 2, 530 - st.height // 2); d = ImageDraw.Draw(im); text(d, (96, 522), "WMM2025", INK, px.FB11, "mt")
        if 14.6 <= t < 14.75: star(d, 96, 530, 34, GOLD)
    return fg_grass(im, t)

def ov_globe(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 8.0, 8.4)))
    if ts < 14.2:
        s = sign(o, [14, 18 + y, 346, 96 + y], "북극 위에서 본 지구"); text(s, (180, 56 + y), "자북극 ≠ 북극점", INK, px.FB11, "mt")
    else:
        y = int(-150 + 150 * out_back(seg(ts, 14.2, 14.6)))
        s = sign(o, [70, 18 + y, 290, 128 + y], "세계자기장모델")
        bx = big(o, (150, 84 + y), "5", GOLD[1], scale=3); text(s, (bx[2] + 6, bx[3] - 30), "년마다", INK, px.FB11); text(s, (bx[2] + 6, bx[3] - 16), "다시 계산", INK, px.FB11)
        if ts >= 15.2: chip(o, (W - 14, 140), "최신판 2024년 12월 공개", anchor="r")

# ---------------- 4) 17~27초: 1km 걸으면 옆으로 약 160m ----------------
MX = (20, 110, 340, 590)
BG4 = ground_map(7, MX)
P0, KM = (220, 560), 400.0       # 지도 위 출발점, 1km = 400px(개략 축척)
def walk(t):
    im = BG4.copy(); d = ImageDraw.Draw(im); ts = step(t)
    g = math.radians(DECL)        # 바늘 북을 진북이라 믿고 걸으면 실제로는 서쪽(왼쪽)으로 9도 기운 길
    end_ok = (P0[0], P0[1] - KM); end_bad = (P0[0] + math.sin(g) * KM, P0[1] - math.cos(g) * KM)
    d.ellipse([P0[0] - 7, P0[1] - 7, P0[0] + 7, P0[1] + 7], fill=GOLD[1], outline=INK)
    d.rectangle([end_ok[0] - 8, end_ok[1] - 8, end_ok[0] + 8, end_ok[1] + 8], fill=GOLD[2], outline=INK); star(d, end_ok[0], end_ok[1], 7, GOLD)
    dotted(d, [P0, end_ok], 1.0, GOLD[0], 4, 4)
    u = in_out(seg(ts, 17.6, 20.6))
    wx, wy = P0[0] + (end_bad[0] - P0[0]) * u, P0[1] + (end_bad[1] - P0[1]) * u
    for k in range(int(u * 20)):  # 발자국(12fps로 하나씩)
        q = k / 20; fx, fy = P0[0] + (end_bad[0] - P0[0]) * q, P0[1] + (end_bad[1] - P0[1]) * q; s_ = 3 if k % 2 else -3
        d.ellipse([fx + s_ - 2, fy - 3, fx + s_ + 2, fy + 3], fill=EARTH[0])
    # 걷는 사람(위에서 본 개략: 헬멧 원 + 어깨 + 팔 흔들기)
    sw = 3 if int(ts * 6) % 2 else -3; im = oval_shadow(im, wx + 4, wy + 4, 14, 10, 0.6); d = ImageDraw.Draw(im)
    d.ellipse([wx - 13, wy - 7, wx + 13, wy + 7], fill=OLIVE[0], outline=INK)
    d.ellipse([wx - 13 + 2, wy - 7 + sw, wx - 7, wy + 1 + sw], fill=OLIVE[1], outline=INK); d.ellipse([wx + 7, wy - 1 - sw, wx + 13 - 2, wy + 7 - sw], fill=OLIVE[1], outline=INK)
    d.ellipse([wx - 8, wy - 8, wx + 8, wy + 8], fill=OLIVE[1], outline=INK); d.arc([wx - 6, wy - 6, wx + 4, wy + 4], 190, 270, fill=OLIVE[2], width=2)
    if ts >= 20.2:  # 벌어진 거리 대괄호
        k = out_back(seg(ts, 20.2, 20.6)); y_ = end_ok[1] - 18
        d.line([end_ok[0], y_, end_ok[0] + (end_bad[0] - end_ok[0]) * k, y_], fill=RED[2], width=2)
        for x in (end_ok[0], end_ok[0] + (end_bad[0] - end_ok[0]) * k): d.line([x, y_ - 6, x, y_ + 6], fill=RED[2], width=2)
        if 20.2 <= t < 20.35: star(d, end_bad[0], end_bad[1], 22, RED)
    if ts >= 18.0:
        leader(d, [P0[0] + 6, P0[1] + 2, 250, 566]); tag(im, (250, 558), "출발")
        d = ImageDraw.Draw(im); leader(d, [end_ok[0] + 6, end_ok[1] + 4, 300, 200]); tag(im, (330, 190), "목표", anchor="r")
    # 지도 여백의 편각 그림(23.6초~): 오른쪽 아래 상자
    if ts >= 23.6:
        k = out_back(seg(ts, 23.6, 24.0)); bx0, by0 = 230, int(380 + 200 * (1 - k))
        panel(d, [bx0, by0, bx0 + 100, by0 + 150], MAP, bevel=2); d.rectangle([bx0 + 4, by0 + 4, bx0 + 96, by0 + 146], outline=INK)
        ox, oy = bx0 + 56, by0 + 134; Lr = 104; gg = math.radians(DECL)
        d.line([ox, oy, ox, oy - Lr], fill=INK, width=2); star(d, ox, oy - Lr - 4, 6, GOLD)
        d.line([ox, oy, ox + math.sin(gg) * Lr, oy - math.cos(gg) * Lr], fill=RED[1], width=2)
        d.polygon([(ox + math.sin(gg) * Lr - 4, oy - math.cos(gg) * Lr + 6), (ox + math.sin(gg) * Lr, oy - math.cos(gg) * Lr - 4), (ox + math.sin(gg) * Lr + 3, oy - math.cos(gg) * Lr + 6)], fill=RED[1], outline=INK)
        d.arc([ox - 60, oy - 60, ox + 60, oy + 60], -90 + DECL, -90, fill=GOLD[0], width=2)
        text(d, (ox - 22, oy - 20), "9°", INK, px.FB11)
    return fg_grass(im, t)

def ov_walk(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 17.0, 17.4)))
    s = sign(o, [196, 18 + y, 346, 118 + y], "1km 걸으면")
    n = 160 if ts >= 20.2 else int(160 * seg(ts, 17.6, 20.2)); bx = big(o, (258, 76 + y), f"{n}", RED[1] if ts >= 20.2 else CREAM[0], scale=2)
    text(s, (bx[2] + 3, bx[3] - 26), "m", INK, px.FB11); text(s, (bx[2] + 3, bx[3] - 13), "옆", INK, px.FB11)
    if ts >= 20.6: chip(o, (14, 30), "약 160m (계산)", ramp=RED)
    if ts >= 24.2: chip(o, (14, 50), "지도 여백의 편각만큼 고친다")

# ---------------- 5) 27~34초: 15년 사이 약 8도 → 약 9도 ----------------
BG5 = props(ground_map(11))
def compare(t):
    im = BG5.copy(); ts = step(t)
    for k, (cx, yr, deg, t0) in enumerate(((96, "2011", -8.0, 27.3), (264, "2026", -9.0, 28.4))):
        a = needle_at(t, t0, deg, 40.0) if ts >= t0 else 40.0
        im = compass(im, cx, 330, 76, a); d = ImageDraw.Draw(im)
        d.line([cx, 330, cx, 236], fill=GOLD[1], width=2)
        panel(d, [cx - 34, 420, cx + 34, 444], CREAM, bevel=1); text(d, (cx, 425), f"{yr}년", INK, px.FB11, "mt")
        if ts >= t0 + 0.8: chip(im, (cx, 452), f"약 {abs(int(deg))}° 서쪽", ramp=GOLD if k else STEEL, anchor="m")
    return fg_grass(im, t)

def ov_compare(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 27.0, 27.4)))
    s = sign(o, [70, 18 + y, 290, 118 + y], "서울, 15년 사이")
    if ts < 28.4: bx = big(o, (180, 74 + y), "8°", CREAM[0], scale=2)
    else: bx = big(o, (180, 74 + y), "8°→9°", GOLD[1], scale=2)
    if ts >= 30.4:
        u = out_back(seg(ts, 30.4, 30.9)); yy = int(536 + 60 * (1 - u))
        s2 = sign(o, [14, yy, 346, yy + 40], None, chains=False); text(s2, (180, yy + 13), "2011년 약 8°  →  2026년 약 9° (서쪽)", INK, px.FB11, "mt")

# ---------------- 타임라인 ----------------
CAPS = [(0, 2.6, "나침반 N, 진짜 북쪽이 아니다?", "진짜 북쪽"), (2.6, 5.2, "서울에선 서쪽으로 약 9도 어긋난다", "약 9도"),
        (5.2, 8.0, "바늘은 작은 자석, 지구 자기장을 따른다", "작은 자석"), (8.0, 11.0, "자북극은 북극점과 다른 곳에 있다", "다른 곳"),
        (11.0, 14.2, "그 자북극이 시베리아 쪽으로 움직인다", "시베리아"), (14.2, 17.0, "그래서 세계자기장모델을 5년마다 고친다", "5년마다"),
        (17.0, 20.2, "9도 어긋난 채 1km를 걸으면?", "1km"), (20.2, 23.6, "목표에서 옆으로 약 160m", "160m"),
        (23.6, 27.0, "그래서 지도의 편각만큼 고쳐 읽는다", "편각만큼"), (27.0, 30.4, "서울은 2011년 약 8도, 지금 약 9도", "약 9도"),
        (30.4, T, "당신 동네 나침반은 몇 도 어긋날까?", "몇 도")]
SHAKES = [(SET, 2), (14.6, 3), (20.2, 3)]
SFX = [(0.0, "whoosh_soft"), (0.05, "pop_low")] + [(0.15 + i * 0.18, "tick") for i in range(8)] + [(SET, "clank"), (SET + 0.02, "lock_beep"), (2.8, "blip"), (4.2, "whoosh_rise"), (5.2, "pop_low")] + \
      [(5.4 + i * 0.2, "tick") for i in range(6)] + [(6.0, "pop_8bit"), (6.6, "pop_8bit"), (7.8, "whoosh_soft"), (8.0, "pop_low"), (8.4, "blip"), (8.9, "pop_8bit")] + \
      [(11.2 + i * 0.33, "blip_soft") for i in range(8)] + [(14.2, "pop_low"), (14.6, "hit_crunch"), (14.62, "boom"), (15.2, "blip"), (16.8, "whoosh_soft"), (17.0, "pop_low")] + \
      [(17.6 + i * 0.15, "tick") for i in range(20)] + [(20.2, "hit_crunch"), (20.6, "blip"), (23.4, "whoosh_soft"), (23.6, "pop_low"), (24.2, "blip_soft"), (26.8, "whoosh_soft"), (27.0, "pop_low")] + \
      [(27.3, "clank"), (28.1, "blip"), (28.4, "clank"), (29.2, "coin_get"), (30.4, "pop_low"), (30.9, "jingle_up")]
SILENT = [(SET - 0.2, SET), (14.4, 14.6), (20.0, 20.2)]

def scene_at(t):
    if t < ZIN[0]:
        z = 1.0 + 0.08 * in_out(seg(t, 0, ZIN[0])); return hook(t), 176, 330, z, ov_hook
    if t < ZIN[1]:  # 나침반 가운데로 파고듦(연속 줌)
        u = in_cubic(seg(t, ZIN[0], ZIN[1])); return hook(t), 176, 330, 1.08 + 4.0 * u, ov_hook
    if t < 8.0:
        z = 1 + 0.9 * (1 - out_cubic(seg(t, ZIN[1], ZIN[1] + 0.7))) + 0.03 * seg(t, 6.0, 8.0); return inside(t), 180, 330, z, ov_inside
    if t < 17.0:
        z = 1.1 - 0.1 * out_cubic(seg(t, 8.0, 9.0)) + 0.12 * in_out(seg(t, 11.0, 13.8)) - 0.12 * in_out(seg(t, 14.0, 14.6))
        return globe(t), 180, 330 - 20 * in_out(seg(t, 11.0, 13.8)) * (1 - in_out(seg(t, 14.0, 14.6))), z, ov_globe
    if t < 27.0:
        z = 1.06 - 0.06 * out_cubic(seg(t, 17.0, 18.0)) + 0.08 * in_out(seg(t, 20.2, 21.6)) - 0.08 * in_out(seg(t, 23.2, 23.8))
        return walk(t), 180, 360 - 60 * in_out(seg(t, 20.2, 21.6)) * (1 - in_out(seg(t, 23.2, 23.8))), z, ov_walk
    z = 1.04 - 0.04 * out_cubic(seg(t, 27.0, 27.8)) + 0.04 * in_out(seg(t, 31.0, T)); return compare(t), 180, 330, z, ov_compare

def overlay(out, t, fn):
    """간판·칩: 카메라 줌·흔들림과 무관하게 화면에 고정(줌으로 글자가 잘리지 않게)"""
    h = Image.new("RGB", (W, H), (255, 0, 255)); fn(h, t)
    key = (np.asarray(h) == (255, 0, 255)).all(-1); O = np.asarray(out).copy(); U = np.asarray(px.up(h))
    K = np.repeat(np.repeat(~key, S, 0), S, 1); O[K] = U[K]; return Image.fromarray(O)

BOUNDS = [(4.9, 5.2), (7.7, 8.0), (16.7, 17.0), (26.7, 27.0)]
def frame(t):
    im, cx, cy, z, ov = scene_at(t); out = px.cam(im, cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: nim, ncx, ncy, nz, _ = scene_at(b + 0.001); out = px.dissolve(out, px.cam(nim, ncx, ncy, nz), seg(t, a, b))
    out = px.shake(out, t, SHAKES); out = overlay(out, t, ov); return px.hud(out, t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD108", SFX, SILENT, only=[0, 2, 5, 6.8, 10, 13.5, 15.5, 20.5, 25, 29.5, 33.9])
    else: px.render_video(frame, T, OUT, "MD108", SFX, SILENT, bgm="stealth3"); print("done")
