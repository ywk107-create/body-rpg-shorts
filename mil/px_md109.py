"""MD109 K2 vs M4 vs AK-74 (픽셀 v2, 34초, 비교·랭킹) → out/MD109/MD109.mp4 + contact.png
사용: python mil/px_md109.py [--preview]
흐름: 0초 총기 거치대의 세 소총 + 간판(?) → 탄 세 발이 떨어지며 5.56 / 5.56 / 5.45 → AK-74에 '1974' 도장
→ 작업대의 M4 가스 구멍으로 줌인 → 단면: M4는 가스가 관을 타고 노리쇠를 직접 민다 / K2는 가스가 피스톤을 밀고 피스톤이 노리쇠를 민다
→ AK-74도 피스톤 → K2는 M16A1을 대신하려고 국방과학연구소가 개발 → 비교판 + 질문.
사실: 탄(위드뉴스·modernfirearms·FirearmBlog / American Rifleman·위키 / Small Arms Survey·American Rifleman·Forces News),
'74'=1974년 채택(Forces News·modernfirearms), M4 직접 가스(American Rifleman 'Specs of MilSpec'·위드뉴스·위키),
K2 장행정 가스피스톤(세계일보·위드뉴스·modernfirearms·FirearmBlog), AK-74 장행정 가스피스톤(American Rifleman·위드뉴스),
K2는 M16A1 대체·국방과학연구소 개발(세계일보·위드뉴스·modernfirearms). 무게·길이·채택 연도는 출처·형식마다 달라 뺌.
장비 단순화 2D(px.sprite). 분해·개조 방법은 다루지 않는다(작동 원리만 개략). 간판·칩은 카메라 뒤 고정층."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px
from px import (W, H, S, INK, NIGHT, STEEL, CREAM, GOLD, DECKR, OLIVE, panel, screw, text, big, sign, tag, leader,
                seg, out_back, in_out, out_cubic, in_cubic, step, clamp, chip, dotted, burst, draw_parts, smoke, star, oval_shadow, sprite)
FPS, T = 30, 34.0
OUT = "out/MD109"
WOOD = ((64, 34, 20), (112, 62, 34), (160, 100, 58))
RED = ((110, 26, 22), (190, 44, 34), (236, 96, 72))
POLY = DECKR
_YS, _XS = np.mgrid[0:H, 0:W]

def paste(im, spr, x, y): im.paste(spr, (int(x), int(y)), spr); return im

# ---------------- 소총 스프라이트 (옆모습, 총구 오른쪽, 표식 없음, 개략) ----------------
def rifle(kind, k=1.0):
    P = lambda pts: [(x * k, y * k) for x, y in pts]
    R = lambda b: ("r", tuple(int(v * k) for v in b))
    if kind == "M4":
        parts = [(P([(4, 30), (50, 30), (50, 42), (42, 60), (4, 60)]), POLY), (R((46, 33, 86, 41)), STEEL),
                 (P([(84, 30), (150, 30), (150, 46), (84, 46)]), STEEL), (P([(96, 46), (110, 46), (104, 76), (90, 74)]), POLY),
                 (P([(126, 46), (146, 46), (150, 86), (130, 88)]), STEEL), (R((80, 20, 162, 32)), STEEL), (R((82, 15, 160, 20)), POLY),
                 (P([(160, 20), (232, 20), (232, 42), (160, 42)]), POLY), (P([(225, 4), (231, 4), (235, 26), (221, 26)]), STEEL),
                 (R((232, 30, 296, 36)), STEEL), (R((292, 27, 310, 39)), STEEL)]
    elif kind == "K2":
        parts = [(P([(4, 26), (60, 30), (60, 50), (4, 64)]), POLY), (R((58, 22, 172, 44)), STEEL), (R((72, 13, 92, 22)), STEEL),
                 (P([(86, 44), (100, 44), (94, 74), (80, 72)]), POLY), (P([(120, 44), (140, 44), (148, 84), (128, 86)]), STEEL),
                 (P([(172, 22), (250, 22), (250, 42), (172, 42)]), POLY), (R((250, 22, 270, 30)), STEEL),
                 (P([(262, 4), (268, 4), (270, 24), (258, 24)]), STEEL), (R((250, 32, 306, 38)), STEEL), (R((302, 27, 322, 41)), STEEL)]
    else:  # AK-74
        parts = [(P([(4, 32), (72, 26), (72, 44), (4, 66)]), WOOD), (R((70, 24, 172, 44)), STEEL), (R((80, 17, 172, 25)), STEEL),
                 (P([(88, 44), (102, 44), (96, 74), (82, 72)]), WOOD), (P([(120, 44), (142, 44), (162, 86), (138, 92)]), WOOD),
                 (R((172, 30, 234, 46)), WOOD), (R((172, 20, 240, 30)), STEEL), (R((174, 20, 226, 29)), WOOD),
                 (R((234, 17, 248, 33)), STEEL), (P([(258, 8), (264, 8), (266, 30), (256, 30)]), STEEL),
                 (R((240, 32, 292, 38)), STEEL), (R((288, 27, 318, 41)), STEEL)]
    spr = sprite(int(330 * k), int(96 * k), parts, sh=max(2, int(4 * k)))
    d = ImageDraw.Draw(spr)
    if kind != "AK":  # 손잡이 덮개 숨구멍
        x0 = 166 if kind == "M4" else 178
        for i in range(6): d.rectangle([int((x0 + i * 10) * k), int(28 * k), int((x0 + i * 10 + 4) * k), int(34 * k)], fill=INK + (255,))
    return spr
RIF = {k: rifle(k) for k in ("K2", "M4", "AK")}
NAME = {"K2": "K2", "M4": "M4", "AK": "AK-74"}

def cartridge(h=70, slim=False):
    """세운 탄 한 발: 황동 탄피 + 목 + 탄두. slim=True면 탄두가 가늘고 길다(5.45 개략)"""
    w = 16; bw = 5 if slim else 7; bl = int(h * (0.40 if slim else 0.33)); ch = h - bl
    parts = [(("r", (1, h - ch, w - 2, h - 1)), GOLD), ([(1, h - ch), (w // 2 - bw // 2 - 1, h - ch - 6), (w // 2 + bw // 2 + 1, h - ch - 6), (w - 2, h - ch)], GOLD),
             ([(w // 2 - bw // 2, h - ch - 5), (w // 2 - bw // 2, 6), (w // 2, 0), (w // 2 + bw // 2, 6), (w // 2 + bw // 2, h - ch - 5)], WOOD)]
    spr = sprite(w + 2, h + 2, parts, sh=2); d = ImageDraw.Draw(spr); d.line([2, h - 6, w - 3, h - 6], fill=GOLD[0] + (255,))
    return spr
C556, C545 = cartridge(84), cartridge(84, slim=True)

# ---------------- 배경: 병기고 ----------------
def armory(seed=3):
    im = px.canvas(NIGHT[0]); im = px.dither(im, [0, 0, W, 470], NIGHT[1], 0.5); d = ImageDraw.Draw(im)
    for y in range(40, 470, 24):  # 타공판 구멍
        for x in range(12 + (y // 24 % 2) * 12, W, 24): d.point((x, y), fill=INK)
    for x in (0, 120, 240): d.line([x, 0, x, 470], fill=INK)
    d.rectangle([0, 470, W, H], fill=WOOD[0]); im = px.dither(im, [0, 470, W, 500], WOOD[1], 0.4); d = ImageDraw.Draw(im)
    d.line([0, 470, W, 470], fill=INK); d.line([0, 472, W, 472], fill=WOOD[2])
    for y in range(500, H, 18): d.line([0, y, W, y], fill=INK if y % 36 else WOOD[1])   # 바닥 널
    # 천장 등(흔들리지 않는 갓등 2개)
    for x in (90, 270):
        d.line([x, 0, x, 26], fill=STEEL[0]); d.polygon([(x - 20, 40), (x - 8, 26), (x + 8, 26), (x + 20, 40)], fill=STEEL[1], outline=INK)
        d.rectangle([x - 6, 40, x + 6, 44], fill=GOLD[2], outline=INK); im = px.dither(im, [x - 50, 44, x + 50, 140], GOLD[0], 0.08); d = ImageDraw.Draw(im)
    return im

def rack(im, t, highlight=None):
    """총기 거치대(세로 막대 3쌍)에 세 소총을 옆으로 걸어 둠: 위 K2, 가운데 M4, 아래 AK-74"""
    d = ImageDraw.Draw(im)
    panel(d, [16, 150, 26, 470], STEEL); panel(d, [334, 150, 344, 470], STEEL)
    for i, kd in enumerate(("K2", "M4", "AK")):
        y = 176 + i * 98; panel(d, [10, y + 58, 350, y + 64], STEEL)
        for hx in (60, 280): panel(d, [hx, y + 40, hx + 8, y + 64], STEEL)
        im = px.dither(im, [24, y + 66, 336, y + 74], INK, 0.5)
        im = paste(im, RIF[kd], 14, y - 6); d = ImageDraw.Draw(im)
        lb = [292, y + 66, 346, y + 82]; panel(d, lb, CREAM if highlight in (None, kd) else NIGHT); screw(d, lb[0] + 4, lb[1] + 4)
        text(d, (319, y + 68), NAME[kd], INK if highlight in (None, kd) else NIGHT[2], px.FB11, "mt")
    return im

def fg_bench(im, t, y=556):
    """전경: 화면 아래를 가로지르는 작업대 모서리(크게 잘림) + 탄통·기름병·꽂을대"""
    d = ImageDraw.Draw(im)
    d.polygon([(0, y), (W, y - 10), (W, H), (0, H)], fill=WOOD[1], outline=INK); d.line([0, y + 2, W, y - 8], fill=WOOD[2])
    im = px.dither(im, [0, y + 16, W, H], WOOD[0], 0.5); d = ImageDraw.Draw(im)
    box = sprite(90, 56, [(("r", (0, 10, 88, 54)), POLY), (("r", (4, 0, 84, 12)), POLY)], sh=4); im = paste(im, box, -18, y - 40)
    d = ImageDraw.Draw(im); d.rectangle([10, y - 24, 40, y - 14], fill=CREAM[1], outline=INK); text(d, (25, y - 25), "5.56", INK, px.F11, "mt")
    can = sprite(30, 50, [(("r", (2, 12, 27, 48)), RED), (("r", (10, 0, 18, 13)), STEEL)], sh=3); im = paste(im, can, 304, y - 54)
    d = ImageDraw.Draw(im); d.line([100, y - 4, 280, y - 22], fill=STEEL[2], width=3); d.line([100, y - 3, 280, y - 21], fill=INK)
    return im

# ---------------- 1) 0~5.2초: 거치대 세 소총 + 탄 세 발 ----------------
BG = armory()
DROP = 1.4
def hook(t):
    ts = step(t); hl = "AK" if ts >= 2.6 else None
    im = rack(BG.copy(), t, hl); d = ImageDraw.Draw(im)
    if ts >= DROP:  # 탄 세 발이 받침 위로 떨어짐(12fps, overshoot·squash)
        for i, kd in enumerate(("K2", "M4", "AK")):
            t0 = DROP + i * 0.18; u = seg(ts, t0, t0 + 0.35); y = 380 - 300 * (1 - out_back(u, 2.0)) if u < 1 else 380
            if ts < t0: continue
            x = 80 + i * 100; im = oval_shadow(im, x + 9, 470, 14, 4, 0.7)
            c = C545 if kd == "AK" else C556; sq = 0.86 if t0 + 0.3 <= ts < t0 + 0.42 else 1.0
            c2 = c.resize((c.width, int(c.height * sq)), Image.NEAREST); im = paste(im, c2, x, 470 - c2.height); d = ImageDraw.Draw(im)
            if t0 + 0.3 <= t < t0 + 0.4: star(d, x + 9, 468, 12, GOLD)
            pc = [400, 470, 34, 16]; panel(d, [x - 10, 474, x + 28, 490], RED if (kd == "AK" and ts >= 2.6) else CREAM)
            text(d, (x + 9, 476), "5.45" if kd == "AK" else "5.56", INK, px.FB11, "mt")
    if ts >= 2.6:
        d = ImageDraw.Draw(im); leader(d, [289, 430, 300, 360], RED[1]); tag(im, (346, 344), "탄이 다르다", ramp=RED, anchor="r")
    return fg_bench(im, t)

def ov_hook(o, t):
    ts = step(t); y = int(-6 * (1 - out_back(seg(ts, 0.0, 0.3))))
    s = sign(o, [70, 14 + y, 290, 120 + y], "셋 중 탄이 다른 하나")
    if ts < DROP + 0.4: big(o, (180, 80 + y), "?", CREAM[0], scale=3)
    else:
        big(o, (180, 80 + y), "5.45", RED[1] if ts >= 2.6 else CREAM[0], scale=2)
        text(s, (248, 92 + y), "mm", INK, px.FB11)
    if ts >= 3.4: chip(o, (W - 14, 128), "K2·M4 = 5.56mm", ramp=STEEL, anchor="r")

# ---------------- 2) 5.2~8.4초: AK-74 클로즈업 + 1974 도장 ----------------
STAMP = 6.0
AKBIG = rifle("AK", 1.05)
def ak_close(t):
    im = armory(7); d = ImageDraw.Draw(im); ts = step(t)
    panel(d, [0, 330, W, 352], STEEL); im = px.dither(im, [0, 352, W, 362], INK, 0.6)
    im = paste(im, AKBIG, 8, 250); d = ImageDraw.Draw(im)
    if ts >= 6.5: leader(d, [120, 290, 90, 190], GOLD[1]); tag(im, (30, 174), "5.45×39mm")
    if ts >= 7.0: d = ImageDraw.Draw(im); leader(d, [176, 300, 250, 420], GOLD[1]); tag(im, (190, 420), "1974년형")
    if ts >= STAMP:  # 도장이 쾅
        k = out_back(seg(ts, STAMP, STAMP + 0.25), 3.0); sc = 1.7 - 0.7 * k; sq = 0.75 if STAMP <= ts < STAMP + 0.17 else 1.0
        w_, h_ = int(130 * sc), int(50 * sc * sq); stp = sprite(w_ + 2, h_ + 2, [(("r", (0, 0, w_, h_)), RED)], sh=3).rotate(-7, expand=True)
        im = paste(im, stp, 250 - stp.width // 2, 510 - stp.height // 2); d = ImageDraw.Draw(im)
        if sc < 1.05: big(im, (250, 510), "1974", CREAM[2], scale=1)
        if STAMP <= t < STAMP + 0.15: star(d, 250, 510, 40, RED)
    return fg_bench(im, t, 580)

def ov_ak(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 5.2, 5.6)))
    s = sign(o, [14, 14 + y, 346, 110 + y], "AK-74의 74")
    if ts >= STAMP: big(o, (180, 74 + y), "1974년", GOLD[1], scale=2)
    else: big(o, (180, 74 + y), "74 = ?", CREAM[0], scale=2)
    if ts >= 6.6: chip(o, (14, 118), "소련군 채택 연도", ramp=RED)

# ---------------- 3) 8.4~11초: 작업대 위 M4 → 가스 구멍으로 줌인 ----------------
M4BIG = rifle("M4", 1.05)
GP = (8 + 226 * 1.05, 300 + 30 * 1.05)   # 가스 구멍 근처(앞 가늠자 아래)
def bench(t):
    im = armory(9); d = ImageDraw.Draw(im); ts = step(t)
    panel(d, [0, 380, W, 400], WOOD); im = px.dither(im, [0, 400, W, 410], INK, 0.6)
    im = oval_shadow(im, 180, 392, 150, 6, 0.6); im = paste(im, M4BIG, 8, 300); d = ImageDraw.Draw(im)
    if ts >= 8.8:
        r = 18 + 3 * math.sin(t * 8); d.ellipse([GP[0] - r, GP[1] - r, GP[0] + r, GP[1] + r], outline=GOLD[2], width=2)
        leader(d, [GP[0] - 14, GP[1] - 14, 200, 230], GOLD[1]); tag(im, (110, 214), "총열 위 가스 구멍")
    return fg_bench(im, t, 560)

def ov_bench(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 8.4, 8.8)))
    sign(o, [40, 14 + y, 320, 96 + y], "진짜 차이는 총 속에"); text(ImageDraw.Draw(o), (180, 54 + y), "쏠 때 생긴 가스를 어디로?", INK, px.FB11, "mt")

# ---------------- 4) 11~22.2초: 단면 — 직접 가스 vs 피스톤 ----------------
def lane(im, y, t, t0, kind, active):
    """한 줄 단면: 총열(오른쪽) + 약실 + 노리쇠 뭉치(왼쪽). kind='M4'(가스관→노리쇠) / 'K2'(가스 실린더→피스톤 막대→노리쇠)"""
    d = ImageDraw.Draw(im); ts = step(t)
    panel(d, [8, y - 86, 352, y + 92], NIGHT, bevel=2); im = px.dither(im, [12, y + 40, 348, y + 88], NIGHT[2], 0.25); d = ImageDraw.Draw(im)
    # 몸통(리시버) 단면 벽 + 총열
    panel(d, [24, y - 26, 170, y + 34], STEEL); d.rectangle([30, y - 18, 164, y + 26], fill=NIGHT[0])
    panel(d, [166, y - 4, 344, y + 14], STEEL); d.rectangle([166, y + 2, 344, y + 8], fill=INK)
    port = 286; d.rectangle([port - 2, y - 4, port + 2, y + 2], fill=INK)
    # 사이클: 0~0.25 탄 이동, 0.25~0.9 가스 이동, 0.9~1.6 노리쇠 뒤로·되돌아옴
    cyc = 1.8; u = ((ts - t0) % cyc) / cyc * 1.8 if active and ts >= t0 else -1
    back = 0.0
    if 0.9 <= u < 1.6: back = 34 * math.sin(math.pi * seg(u, 0.9, 1.6))
    if kind == "M4":
        d.rectangle([port - 2, y - 20, port + 2, y - 4], fill=STEEL[1], outline=INK)            # 가스 블록 세로
        d.rectangle([92, y - 22, port + 2, y - 17], fill=STEEL[1], outline=INK)                   # 가스관(뒤로)
        px0 = 92
    else:
        panel(d, [port - 34, y - 26, port + 10, y - 6], STEEL); d.rectangle([port - 2, y - 8, port + 2, y - 4], fill=STEEL[1])  # 가스 실린더
        px0 = port - 30
    # 노리쇠 뭉치(뒤로 밀림)
    bx = 96 - back; panel(d, [bx, y - 14, bx + 66, y + 22], (STEEL[0], GOLD[0], GOLD[1])); d.rectangle([bx + 58, y - 2, bx + 70, y + 10], fill=STEEL[2], outline=INK)
    if kind == "K2":  # 피스톤 막대(노리쇠와 함께 뒤로)
        rx = px0 - back; d.rectangle([bx + 30, y - 22, rx + 8, y - 16], fill=STEEL[2], outline=INK); panel(d, [rx, y - 24, rx + 14, y - 10], (STEEL[0], STEEL[2], CREAM[2]))
    else:
        d.rectangle([bx + 40, y - 18, bx + 50, y - 14], fill=STEEL[2], outline=INK)               # 노리쇠 위 가스 받는 키
    # 탄두 이동
    if 0 <= u < 0.3:
        x = 172 + (344 - 172) * (u / 0.3); d.rectangle([x, y + 3, x + 10, y + 7], fill=GOLD[2])
    # 가스(금빛 디더 점): 구멍에서 뒤로
    if 0.25 <= u < 1.1:
        g = seg(u, 0.25, 0.9)
        if kind == "M4":
            gx = port - (port - 92) * g; im = px.dither(im, [gx - 8, y - 24, port + 2, y - 15], GOLD[1], 0.7)
            im = px.dither(im, [port - 3, y - 20, port + 3, y - 2], GOLD[2], 0.8)
            if g >= 0.95: im = px.dither(im, [bx + 30, y - 16, bx + 60, y + 10], GOLD[0], 0.35)   # 몸통 안으로 들어온 가스
        else:
            im = px.dither(im, [port - 30 + int(back), y - 22, port + 8, y - 8], GOLD[1], 0.75 * (1 - seg(u, 0.9, 1.1)))
            im = px.dither(im, [port - 3, y - 10, port + 3, y - 2], GOLD[2], 0.8)
    d = ImageDraw.Draw(im)
    if 0 <= u < 0.08: star(d, 168, y + 5, 10, GOLD)
    return im, bx

LANE1, LANE2 = 214, 440
CUT = 11.0
def cutaway(t):
    im = px.canvas(INK); im = px.dither(im, [0, 0, W, H], NIGHT[0], 0.6); ts = step(t)
    im, _ = lane(im, LANE1, t, 11.6, "M4", ts < 22.2)
    im, _ = lane(im, LANE2, t, 15.6, "K2", ts >= 15.0)
    d = ImageDraw.Draw(im)
    for y, nm, on in ((LANE1, "M4", True), (LANE2, "K2", ts >= 15.0)):
        panel(d, [16, y - 64, 70, y - 46], CREAM if on else NIGHT); text(d, (43, y - 62), nm, INK if on else NIGHT[2], px.FB11, "mt")
    if ts >= 12.4: leader(d, [286, LANE1 - 20, 300, LANE1 - 52]); tag(im, (336, LANE1 - 62), "가스 구멍", anchor="r")
    if ts >= 13.2: d = ImageDraw.Draw(im); leader(d, [180, LANE1 - 20, 170, LANE1 + 54]); tag(im, (110, LANE1 + 52), "가스관 → 노리쇠", anchor="l")
    if ts >= 16.4: d = ImageDraw.Draw(im); leader(d, [262, LANE2 - 26, 230, LANE2 - 56], RED[1]); tag(im, (160, LANE2 - 64), "피스톤", ramp=RED)
    if ts >= 17.4: d = ImageDraw.Draw(im); leader(d, [140, LANE2 - 20, 150, LANE2 + 54], RED[1]); tag(im, (110, LANE2 + 52), "막대가 노리쇠를 민다", ramp=RED)
    if ts >= 19.2:  # AK-74도 피스톤: 아래 칩 + K2 줄에 표시
        d = ImageDraw.Draw(im); panel(d, [240, LANE2 + 60, 334, LANE2 + 76], RED); text(d, (287, LANE2 + 62), "AK-74도 이쪽", CREAM[2], px.FB11, "mt")
    return im

def ov_cut(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 11.0, 11.4)))
    if ts < 15.0:
        s = sign(o, [14, 14 + y, 346, 96 + y], "M4: 직접 가스"); text(s, (180, 54 + y), "가스가 노리쇠를 바로 민다", INK, px.FB11, "mt")
    elif ts < 19.0:
        y = int(-150 + 150 * out_back(seg(ts, 15.0, 15.4)))
        s = sign(o, [14, 14 + y, 346, 96 + y], "K2: 가스 피스톤"); text(s, (180, 54 + y), "가스 → 피스톤 → 노리쇠", INK, px.FB11, "mt")
    else:
        y = int(-150 + 150 * out_back(seg(ts, 19.0, 19.4)))
        s = sign(o, [14, 14 + y, 346, 96 + y], "피스톤 2 : 직접 1"); text(s, (180, 54 + y), "K2·AK-74 / M4", INK, px.FB11, "mt")
    if ts >= 13.6: chip(o, (14, 560), "몸통 안으로 가스가 들어옴", ramp=GOLD)

# ---------------- 5) 22.2~27초: K2 — M16A1을 대신하려고 ----------------
K2BIG = rifle("K2", 1.05)
M16 = rifle("M4", 0.62)
def k2story(t):
    im = armory(13); d = ImageDraw.Draw(im); ts = step(t)
    panel(d, [0, 380, W, 400], WOOD); im = px.dither(im, [0, 400, W, 410], INK, 0.6)
    # 뒤로 물러나는 옛 총(M16A1 자리, 개략 실루엣) → 앞으로 들어오는 K2(12fps)
    u = out_back(seg(ts, 22.4, 23.0)); im = paste(im, M16, 160 + 60 * seg(ts, 22.4, 23.0), 180)
    im = oval_shadow(im, 180, 392, 150, 6, 0.6); im = paste(im, K2BIG, -360 + 368 * u, 300); d = ImageDraw.Draw(im)
    if ts >= 22.6: leader(d, [260, 200, 300, 160]); tag(im, (346, 146), "M16A1 (면허 생산)", ramp=STEEL, anchor="r")
    if ts >= 24.8:  # 개발 기관 명판
        k = out_back(seg(ts, 24.8, 25.2)); yy = int(480 + 60 * (1 - k))
        sg = sign(im, [40, yy, 320, yy + 50], None, chains=False); text(sg, (180, yy + 18), "개발: 국방과학연구소", INK, px.FB11, "mt")
    return fg_bench(im, t, 566)

def ov_k2(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 22.2, 22.6)))
    s = sign(o, [14, 14 + y, 346, 96 + y], "K2가 태어난 이유"); text(s, (180, 54 + y), "M16A1 → K2", INK, px.FB11, "mt")
    if ts >= 25.6: chip(o, (W - 14, 104), "탄은 같은 5.56mm", ramp=STEEL, anchor="r")

# ---------------- 6) 27~34초: 비교판 + 질문 ----------------
def board(t):
    im = rack(BG.copy(), t); ts = step(t); d = ImageDraw.Draw(im)
    im = px.dither(im, [0, 140, W, 470], INK, 0.55); d = ImageDraw.Draw(im)
    x0, y0 = 20, 200; cw = [80, 80, 80, 80]; rows = [("", "K2", "M4", "AK-74"), ("탄", "5.56", "5.56", "5.45"), ("가스", "피스톤", "직접", "피스톤")]
    panel(d, [x0 - 6, y0 - 8, x0 + 326, y0 + 3 * 52 + 4], STEEL, bevel=2)
    for r, row in enumerate(rows):
        if ts < 27.4 + r * 0.5: continue
        for c, s_ in enumerate(row):
            bx = x0 + c * 82; by = y0 + r * 52; on = not (r == 1 and c == 3) and not (r == 2 and c == 2)
            rp = CREAM if (r == 0 or c == 0) else (GOLD if on else RED)
            panel(d, [bx, by, bx + 78, by + 46], rp); text(d, (bx + 39, by + 16), s_, INK, px.FB11, "mt")
    return fg_bench(im, t)

def ov_board(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 27.0, 27.4)))
    s = sign(o, [40, 14 + y, 320, 110 + y], "한눈에")
    big(o, (180, 74 + y), "2 : 1", GOLD[1], scale=2)
    if ts >= 30.6:
        u = out_back(seg(ts, 30.6, 31.0)); yy = int(380 + 60 * (1 - u))
        s2 = sign(o, [14, yy, 346, yy + 40], None, chains=False); text(s2, (180, yy + 13), "탄은 AK-74만, 가스는 M4만 다르다", INK, px.FB11, "mt")

# ---------------- 타임라인 ----------------
CAPS = [(0, 2.6, "셋 중 하나만 총알이 다르다?", "하나만"), (2.6, 5.2, "K2·M4는 5.56mm, AK-74만 5.45mm", "5.45mm"),
        (5.2, 8.4, "AK-74의 74는 1974년, 소련군 채택", "1974년"), (8.4, 11.0, "진짜 차이는 총 속 가스 길에 있다", "가스 길"),
        (11.0, 15.0, "M4는 가스가 노리쇠를 직접 민다", "직접"), (15.0, 19.0, "K2는 가스가 피스톤을, 피스톤이 노리쇠를", "피스톤"),
        (19.0, 22.2, "AK-74도 피스톤 쪽이다", "피스톤"), (22.2, 24.8, "K2는 M16A1을 대신하려고 만들었다", "M16A1"),
        (24.8, 27.0, "개발은 국방과학연구소", "국방과학연구소"), (27.0, 30.6, "탄은 AK-74만, 가스는 M4만 다르다", "M4만"),
        (30.6, T, "당신이 쏴 본 총은 어느 쪽?", "어느 쪽")]
SHAKES = [(DROP + 0.66, 2), (STAMP, 3), (23.0, 2)]
SFX = [(0.0, "whoosh_soft"), (0.05, "pop_low")] + [(DROP + 0.3 + i * 0.18, "clank") for i in range(3)] + [(2.6, "buzz_down"), (3.4, "blip")] + \
      [(5.0, "whoosh_soft"), (5.2, "pop_low"), (STAMP, "hit_crunch"), (STAMP + 0.02, "boom"), (6.6, "blip"), (7.0, "pop_8bit"), (8.2, "whoosh_soft"), (8.4, "pop_low"), (8.8, "radar_ping"), (9.6, "whoosh_rise")] + \
      [(11.0, "pop_low")] + [(11.6 + k * 1.8, "zap") for k in range(6)] + [(11.6 + k * 1.8 + 0.6, "clank") for k in range(6)] + \
      [(15.0, "pop_low")] + [(15.6 + k * 1.8, "zap") for k in range(4)] + [(15.6 + k * 1.8 + 0.6, "clank") for k in range(4)] + \
      [(19.0, "pop_low"), (19.2, "blip"), (22.0, "whoosh_soft"), (22.2, "pop_low"), (23.0, "clank"), (24.8, "pop_8bit"), (25.6, "blip"), (26.8, "whoosh_soft"), (27.0, "pop_low")] + \
      [(27.4 + r * 0.5, "tick") for r in range(3)] + [(29.0, "coin_get"), (30.6, "pop_low"), (31.0, "jingle_up")]
SILENT = [(STAMP - 0.2, STAMP)]

ZIN = (9.6, 11.0)
def scene_at(t):
    if t < 5.2:
        z = 1.0 + 0.06 * in_out(seg(t, 0, 5.2)); return hook(t), 180, 330 + 40 * in_out(seg(t, 2.4, 3.4)), z, ov_hook
    if t < 8.4:
        z = 1.08 - 0.08 * out_cubic(seg(t, 5.2, 6.0)) + 0.1 * in_out(seg(t, 6.6, 8.4)); return ak_close(t), 180, 380, z, ov_ak
    if t < ZIN[0]:
        z = 1.0 + 0.05 * seg(t, 8.4, ZIN[0]); return bench(t), 180, 330, z, ov_bench
    if t < ZIN[1]:  # 가스 구멍으로 파고듦(연속 줌) — 줌 중에도 총·구멍 고리가 화면을 채움
        u = in_cubic(seg(t, ZIN[0], ZIN[1])); return bench(t), 180 + (GP[0] - 180) * u, 330 + (GP[1] - 330) * u, 1.05 + 4.5 * u, ov_bench
    if t < 22.2:
        z = 1.0 + 0.8 * (1 - out_cubic(seg(t, ZIN[1], ZIN[1] + 0.7))) + 0.05 * in_out(seg(t, 15.0, 15.6)) * (1 - in_out(seg(t, 19.0, 19.6)))
        return cutaway(t), 180, 330 + 30 * in_out(seg(t, 15.0, 15.6)) * (1 - in_out(seg(t, 19.0, 19.6))), z, ov_cut
    if t < 27.0:
        z = 1.06 - 0.06 * out_cubic(seg(t, 22.2, 23.0)) + 0.06 * in_out(seg(t, 24.8, 27.0)); return k2story(t), 180, 340, z, ov_k2
    z = 1.04 - 0.04 * out_cubic(seg(t, 27.0, 27.8)) + 0.04 * in_out(seg(t, 31.0, T)); return board(t), 180, 330, z, ov_board

def overlay(out, t, fn):
    """간판·칩: 카메라 줌·흔들림과 무관하게 화면에 고정(줌으로 글자가 잘리지 않게)"""
    h = Image.new("RGB", (W, H), (255, 0, 255)); fn(h, t)
    key = (np.asarray(h) == (255, 0, 255)).all(-1); O = np.asarray(out).copy(); U = np.asarray(px.up(h))
    K = np.repeat(np.repeat(~key, S, 0), S, 1); O[K] = U[K]; return Image.fromarray(O)

BOUNDS = [(4.9, 5.2), (8.1, 8.4), (10.7, 11.0), (21.9, 22.2), (26.7, 27.0)]
def frame(t):
    im, cx, cy, z, ov = scene_at(t); out = px.cam(im, cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: nim, ncx, ncy, nz, _ = scene_at(b + 0.001); out = px.dissolve(out, px.cam(nim, ncx, ncy, nz), seg(t, a, b))
    out = px.shake(out, t, SHAKES); out = overlay(out, t, ov); return px.hud(out, t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD109", SFX, SILENT, only=[0, 2, 3.5, 6.4, 9.0, 10.3, 12.5, 16.8, 20, 23.5, 26, 29, 33.9])
    else: px.render_video(frame, T, OUT, "MD109", SFX, SILENT, bgm="battle2"); print("done")
