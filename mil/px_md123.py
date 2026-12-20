"""MD123 제1연평해전 (픽셀 v2, 35초, 그날의 기록) → out/MD123/MD123.mp4 + contact.png
사용: python mil/px_md123.py [--preview]
흐름: 0초 아침 연평도 앞바다, 고속정(간판 14분) → 조타실 창으로 줌인 → 전술 상황판: 북 경비정이 선을 넘어온 지 9일째, 고속정·초계함이 막음
→ 옆에서 본 '밀어내기'(선체 뒷부분을 배로 밀어냄) → 9시 28분 북 경비정 선제 사격 → 대응 사격, 9시 42분 14분 만에 끝남
→ 결과 문서 카드(북 어뢰정 1척 침몰·경비정 5척 대파 / 우리 장병 7명 부상·전사자 없음) → 같은 바다 + 추모.
사실: 서울신문 1999-06-16·06-17(합참 작전일지 정정), 한국민족문화대백과 '연평해전'·'연평·대청해전', 뉴데일리 2014-06-12, 위키백과에서 2곳 이상 일치한 값만.
함정 수·사상자 추정·함정 번호·톤수는 출처끼리 달라 뺐다. 배·상황판은 개략 그림(깃발·부대 상징 없음). 추모 톤: 게임 요소 없음. 간판·칩은 카메라 뒤 고정층."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px
from px import (W, H, S, INK, NIGHT, STEEL, CREAM, GOLD, SEA, HAZE, DECKR, GLASSR, panel, text, big, sign, tag, leader,
                seg, out_back, in_out, out_cubic, in_cubic, step, clamp, chip, oval_shadow, sprite, burst, draw_parts)
import px_md111 as M1
FPS, T = 30, 35.0
OUT = "out/MD123"
SCOPE = ((14, 30, 20), (36, 74, 44), (96, 160, 96))     # 상황판 화면(녹색 형광)
RED = ((110, 26, 22), (190, 44, 34), (236, 96, 72))      # 북측 표지
FOE = ((24, 26, 28), (58, 62, 64), (92, 96, 96))         # 북 경비정(짙은 회색)
_YS, _XS = np.mgrid[0:H, 0:W]
def paste(im, spr, x, y): im.paste(spr, (int(x), int(y)), spr); return im

# ---------------- 부품 ----------------
def pkm_spr(s=1.0):
    """우리 고속정(개략) 옆모습, 뱃머리 왼쪽"""
    P = lambda pts: [(x * s, y * s) for x, y in pts]; R = lambda b: tuple(v * s for v in b)
    return sprite(int(262 * s) + 2, int(78 * s) + 2, [
        (P([(150, 0), (156, 0), (156, 20), (150, 20)]), STEEL),                    # 돛대
        (P([(0, 42), (252, 38), (260, 46), (250, 70), (30, 76)]), HAZE),            # 선체
        (("r", R((104, 18, 196, 42))), HAZE),                                       # 상부 구조
        (("r", R((110, 24, 150, 32))), GLASSR),                                     # 조타실 창
        (("r", R((40, 30, 64, 42))), DECKR), (("r", R((18, 33, 42, 36))), DECKR),   # 앞 포(개략)
        (("r", R((214, 30, 232, 40))), DECKR),                                      # 뒤 포
        (P([(0, 42), (252, 38), (252, 42), (2, 46)]), STEEL),                       # 뱃전
    ], sh=max(2, int(4 * s)))
def foe_spr(s=1.0):
    """북 경비정(개략) 옆모습, 뱃머리 왼쪽 — 짙은 회색, 상부 구조가 앞쪽"""
    P = lambda pts: [(x * s, y * s) for x, y in pts]; R = lambda b: tuple(v * s for v in b)
    return sprite(int(232 * s) + 2, int(80 * s) + 2, [
        (P([(92, 0), (98, 0), (98, 22), (92, 22)]), STEEL),
        (P([(0, 46), (224, 44), (230, 50), (222, 74), (24, 78)]), FOE),
        (("r", R((70, 16, 140, 46))), FOE), (("r", R((76, 22, 104, 30))), GLASSR),
        (("r", R((22, 34, 44, 46))), DECKR), (("r", R((176, 34, 196, 46))), DECKR),
    ], sh=max(2, int(4 * s)))
PKM = pkm_spr(1.15); PKM_M = pkm_spr(0.62); PKM_S = pkm_spr(0.34)
FOE_B = foe_spr(1.0); FOE_M = foe_spr(0.55); FOE_S = foe_spr(0.3)
PCC = sprite(250, 60, [([(0, 36), (246, 34), (240, 58), (20, 60)], HAZE), (("r", (90, 6, 170, 36)), HAZE), (([(126, 0), (132, 0), (132, 8), (126, 8)]), STEEL)], sh=3)  # 먼 초계함

def foam(d, x0, x1, y, t, c=CREAM[2]):
    for x in range(int(x0), int(x1), 6): d.point((x + int(step(t) * 12) % 6, y), fill=c)

def morning(hy, seed=5):
    """아침 바다: 해 질 녘 하늘 부품 + 먼 섬 두 개"""
    im = M1.sky_sea(hy, seed=seed); d = ImageDraw.Draw(im)
    for x0, w, h in ((230, 150, 22), (-30, 90, 12)):
        pts = [(x0, hy), (x0 + w * 0.2, hy - h * 0.7), (x0 + w * 0.45, hy - h), (x0 + w * 0.8, hy - h * 0.6), (x0 + w, hy)]
        d.polygon(pts, fill=NIGHT[1], outline=INK); d.line(pts[1:4], fill=NIGHT[2])
    return im

# ---------------- 1) 0~5.2초: 아침 연평도 앞바다, 고속정 ----------------
HY1, YW1 = 300, 450
def hook(t):
    ts = step(t); im = morning(HY1); d = ImageDraw.Draw(im)
    for k, x in enumerate((40, 92, 150)): paste(im, FOE_S, x + ts * 2, HY1 - FOE_S.height + 6 + (k % 2))    # 수평선 가까이 먼 배들
    paste(im, PCC.resize((PCC.width // 2, PCC.height // 2), Image.NEAREST), 210 - ts * 1.5, HY1 - 20)
    d = ImageDraw.Draw(im); px.waves(d, HY1, t, speed=9)
    bob = 2 * math.sin(ts * 2.2)
    im = oval_shadow(im, 180, YW1 + 2, 150, 7, 0.6); paste(im, PKM, 30, YW1 - PKM.height + 12 + bob); d = ImageDraw.Draw(im)
    foam(d, 24, 330, YW1 + 2, t); d.rectangle([0, YW1 + 6, W, YW1 + 7], fill=SEA[2])
    for k in range(5): d.line([30 - k * 8, YW1 - 2 + k * 3, 4 - k * 14, YW1 + 2 + k * 3], fill=CREAM[2])   # 뱃머리 물살
    return M1.fg_rail(im, t)

def ov_hook(o, t):
    ts = step(t); y = int(-8 * (1 - out_back(seg(ts, 0.0, 0.3))))
    s = sign(o, [14, 18 + y, 212, 120 + y], "그날의 교전")
    n = 14 if ts >= 1.2 else int(14 * seg(ts, 0.2, 1.2))
    bx = big(o, (96, 80 + y), f"{n}", CREAM[0] if ts < 1.2 else INK, scale=2); text(s, (bx[2] + 4, bx[3] - 22), "분", INK, px.FB22)
    if ts >= 2.6: chip(o, (W - 14, 26), "1999. 6. 15", ramp=STEEL, anchor="r")
    if ts >= 3.2: chip(o, (W - 14, 46), "서해 연평도 앞바다", ramp=STEEL, anchor="r")

# ---------------- 2) 5.2~11초: 전술 상황판 — 9일째, 고속정·초계함 ----------------
SB = (16, 136, 344, 470)    # 화면 상자
NLLY = 250
def marker(d, x, y, c, kind):
    if kind == "foe": d.polygon([(x, y + 5), (x - 5, y - 4), (x + 5, y - 4)], fill=c[1], outline=INK)      # 미식별/북측: 빨간 삼각
    else: d.rectangle([x - 4, y - 4, x + 4, y + 4], fill=c[1], outline=INK); d.point((x, y), fill=c[2])    # 아군: 초록 네모

def board(t, dim=0.0):
    ts = step(t); im = px.canvas(NIGHT[0]); d = ImageDraw.Draw(im)
    for y in range(0, H, 24): d.line([0, y, W, y], fill=NIGHT[1])          # 상황실 벽 판넬
    panel(d, [SB[0] - 8, SB[1] - 8, SB[2] + 8, SB[3] + 8], STEEL, bevel=2)
    scr = px.canvas(SCOPE[0]); d = ImageDraw.Draw(scr); x0, y0, x1, y1 = SB
    for x in range(x0, x1, 24): d.line([x, y0, x, y1], fill=SCOPE[1] if x % 96 == 16 else (20, 44, 28))   # 전술 격자
    for y in range(y0, y1, 24): d.line([x0, y, x1, y], fill=SCOPE[1] if y % 96 == 40 else (20, 44, 28))
    # 섬(연평도 개략) + NLL 점선
    d.polygon([(220, 380), (250, 360), (290, 366), (300, 392), (262, 404), (226, 398)], fill=SCOPE[1], outline=SCOPE[2]); text(d, (232, 408), "연평도", SCOPE[2], px.FB11)
    px.dotted(d, [(x0, NLLY), (x1, NLLY - 10)], c=SCOPE[2], on=4, off=3)
    text(d, (x0 + 6, NLLY - 22), "북방한계선", SCOPE[2], px.FB11)
    # 레이더 스윕
    ang = ts * 2.0; cx, cy = 260, 384
    for k in range(6):
        a = ang - k * 0.06; d.line([cx, cy, cx + math.cos(a) * 200, cy + math.sin(a) * 200], fill=SCOPE[1] if k else SCOPE[2])
    # 북측 표지: 선 위에서 아래로 넘어옴(12fps 스텝)
    u = seg(ts, 5.6, 8.0)
    for k, (fx, fy) in enumerate(((60, 186), (110, 170), (150, 196), (200, 178), (90, 214))):
        yy = fy + 70 * in_out(clamp(u * 1.3 - k * 0.07)); marker(d, fx + k * 4, yy, RED, "foe")
    # 아군 표지: 아래에서 올라와 막음
    v = seg(ts, 8.2, 10.4)
    for k, (gx, gy) in enumerate(((70, 420), (130, 440), (180, 418), (110, 456), (230, 440))):
        yy = gy - 120 * out_cubic(clamp(v * 1.2 - k * 0.06)); marker(d, gx, yy, SCOPE, "own")
    im.paste(scr.crop(SB), SB[:2]); d = ImageDraw.Draw(im); d.rectangle(SB, outline=INK)
    # 상황판 아래 콘솔 + 의자 등받이(전경)
    d.rectangle([0, 500, W, H], fill=STEEL[0], outline=INK); d.line([0, 501, W, 501], fill=STEEL[2])
    for k, x in enumerate((30, 120, 210, 300)): d.rectangle([x, 516, x + 40, 532], fill=SCOPE[0], outline=INK); d.point((x + 6 + int(ts * 6 + k) % 28, 524), fill=SCOPE[2])
    d.polygon([(-10, H), (10, 548), (120, 544), (140, H)], fill=NIGHT[1], outline=INK); d.line([12, 550, 118, 546], fill=NIGHT[2])
    if dim: im = px.dither(im, [0, 0, W, H], INK, dim)
    return im

def ov_board(o, t):
    ts = step(t)
    y = int(-150 + 150 * out_back(seg(ts, 5.2, 5.6)))
    if ts < 8.0:
        s = sign(o, [14, 18 + y, 212, 112 + y], "선을 넘어온 지")
        n = 9 if ts >= 7.4 else max(1, int(9 * seg(ts, 5.6, 7.4))); bx = big(o, (92, 72 + y), f"{n}", INK, scale=2)
        text(s, (bx[2] + 4, bx[3] - 22), "일째", INK, px.FB22)
        chip(o, (W - 14, 26), "▲ 북한 경비정", ramp=RED, anchor="r")
    else:
        s = sign(o, [14, 18, 212, 112], "우리 해군")
        text(s, (113, 50), "고속정·초계함", INK, px.FB22, "mt")
        chip(o, (W - 14, 26), "▲ 북한 경비정", ramp=RED, anchor="r"); chip(o, (W - 14, 46), "■ 우리 함정", ramp=SCOPE, anchor="r")

# ---------------- 3) 11~17초: 옆에서 본 밀어내기 → 9시 28분 선제 사격 ----------------
HY3, YW3 = 250, 430
HITT, FIRE = 12.4, 14.6
def push(t):
    ts = step(t); im = morning(HY3, seed=9); d = ImageDraw.Draw(im)
    paste(im, PCC.resize((PCC.width * 2 // 3, PCC.height * 2 // 3), Image.NEAREST), 196, HY3 - 36); d = ImageDraw.Draw(im)
    px.waves(d, HY3, t, speed=10)
    # 북 경비정(왼쪽): 부딪히면 왼쪽으로 밀림(squash)
    pu = out_cubic(seg(ts, HITT, HITT + 1.6)); fx = 10 - 46 * pu
    sq = 1.0 - 0.06 * math.exp(-max(0, ts - HITT) * 8) if ts >= HITT else 1.0
    spr = FOE_B if sq == 1.0 else FOE_B.resize((int(FOE_B.width * sq), int(FOE_B.height * (2 - sq))), Image.NEAREST)
    im = oval_shadow(im, fx + 110, YW3 + 2, 116, 6, 0.6); paste(im, spr, fx, YW3 - spr.height + 10 + math.sin(ts * 2) * 1.5)
    # 우리 고속정(오른쪽): 다가와 뱃머리로 선체 뒷부분을 민다
    ax = 330 - 116 * out_cubic(seg(ts, 11.0, HITT)) - 40 * pu
    im = oval_shadow(im, ax + 130, YW3 + 6, 136, 6, 0.6); paste(im, PKM, ax, YW3 - PKM.height + 14 + math.sin(ts * 2 + 1) * 1.5)
    d = ImageDraw.Draw(im); foam(d, 0, W, YW3 + 4, t); d.rectangle([0, YW3 + 8, W, YW3 + 9], fill=SEA[2])
    if ts >= HITT:
        draw_parts(d, burst(5, HITT, 18, fx + 222, YW3 - 4, 70, -100, 50, g=160, life=0.7), t, (SEA[2], CREAM[1], CREAM[2]))
        leader(d, [fx + 222, YW3 - 30, 200, 330]); tag(im, (170, 314), "선체 뒷부분", ramp=CREAM)
    if ts >= FIRE:   # 북 경비정 앞 포에서 번쩍(12fps)
        k = int((ts - FIRE) * 12)
        if k % 3 == 0 and ts < 17.0: d.ellipse([fx + 4, YW3 - 58, fx + 24, YW3 - 46], fill=GOLD[2], outline=GOLD[1])
        im = px.smoke(im, [(FIRE + j * 0.3, fx + 20, YW3 - 54, 4, 18, -10, -14, 1.4) for j in range(8)], t)
    # 전경: 물마루
    d = ImageDraw.Draw(im); r = np.random.RandomState(3)
    pts = [(0, H)] + [(x, 520 + 8 * math.sin(x * 0.05 + ts * 2)) for x in range(0, W + 1, 12)] + [(W, H)]
    d.polygon(pts, fill=SEA[0], outline=INK); im = px.dither(im, [0, 540, W, H], INK, 0.3)
    return im

def ov_push(o, t):
    ts = step(t)
    if ts < 14.0:
        y = int(-150 + 150 * out_back(seg(ts, 11.0, 11.4))); s = sign(o, [14, 18 + y, 212, 112 + y], "배로 막는 방식")
        text(s, (113, 52 + y), "밀어내기", INK, px.FB22, "mt")
    else:
        y = int(-150 + 150 * out_back(seg(ts, 14.0, 14.3))); s = sign(o, [14, 18 + y, 212, 112 + y], "오전")
        big(o, (113, 70 + y), "9:28", INK, scale=2)
        if ts >= FIRE: chip(o, (W - 14, 26), "북한 경비정 선제 사격", ramp=RED, anchor="r")

# ---------------- 4) 17~23초: 대응 사격, 9시 42분까지 14분 ----------------
HY4, YW4 = 290, 400
FOES = [(30, 330, 0.0), (96, 318, 0.4), (150, 334, 0.8)]           # (x, 물선 y, 사격 위상)
OWNS = [(214, 420, 0.2), (250, 372, 0.6)]
def fight(t):
    ts = step(t); im = morning(HY4, seed=13); d = ImageDraw.Draw(im); px.waves(d, HY4, t, speed=8)
    for x, yw, ph in FOES:
        im = oval_shadow(im, x + 30, yw + 1, 32, 3, 0.5); paste(im, FOE_M if x == 96 else FOE_S, x, yw - (FOE_M if x == 96 else FOE_S).height + 4)
    for x, yw, ph in OWNS:
        sp = PKM_M; im = oval_shadow(im, x + 80, yw + 2, 82, 4, 0.6); paste(im, sp, x, yw - sp.height + 8 + math.sin(ts * 2 + ph) * 1.2)
    d = ImageDraw.Draw(im)
    for x, yw, ph in FOES + OWNS: foam(d, x, x + 150 if yw > 360 else x + 70, yw + 2, t)
    # 예광 점선(30fps 흐름) + 포구 번쩍(12fps)
    if ts < 21.2:
        for k, ((fx, fy, fp), (ox, oy, op)) in enumerate(zip(FOES, OWNS * 2)):
            if int(ts * 12 + k * 5) % 7 < 3: d.ellipse([ox + 2, oy - 40, ox + 14, oy - 30], fill=GOLD[2], outline=GOLD[1])
            px.dotted(d, [(ox + 8, oy - 36), (fx + 40, fy - 14)], c=GOLD[1], on=2, off=6, phase=t * 120 + k * 3)
    im = px.smoke(im, [(17.0 + j * 0.35, 40 + (j * 37) % 180, 300 + (j * 13) % 40, 6, 26, -8, -10, 2.4) for j in range(16)], t)
    # 전경: 우리 고속정 뒤 갑판 난간(크게 잘림)
    d = ImageDraw.Draw(im); d.polygon([(0, 512), (W, 492), (W, H), (0, H)], fill=HAZE[0], outline=INK); d.line([0, 513, W, 493], fill=HAZE[2])
    for x in range(10, W, 40): d.rectangle([x, 456 - x * 20 // W, x + 5, 508 - x * 20 // W], fill=STEEL[1], outline=INK)
    d.line([0, 458, W, 438], fill=STEEL[2], width=3); d.line([0, 461, W, 441], fill=INK)
    im = px.dither(im, [0, 530, W, H], INK, 0.35)
    return im

def ov_fight(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 17.0, 17.4)))
    s = sign(o, [14, 18 + y, 212, 112 + y], "교전 시각")
    if ts < 20.0:
        mm = 28; big(o, (113, 70 + y), f"9:{mm}", INK, scale=2)
    else:
        mm = 42 if ts >= 21.2 else 28 + int(14 * seg(ts, 20.0, 21.2)); big(o, (113, 70 + y), f"9:{mm}", INK, scale=2)
    d = ImageDraw.Draw(o); x0, yb = 30, 130                     # 14분 진행 막대
    if ts >= 20.0:
        panel(d, [x0, yb, 330, yb + 18], NIGHT, bevel=1); v = seg(ts, 20.0, 21.2)
        d.rectangle([x0 + 3, yb + 4, x0 + 3 + 294 * v, yb + 14], fill=STEEL[2])
        if ts >= 21.2: chip(o, (W - 14, yb + 26), "14분", ramp=STEEL, anchor="r")

# ---------------- 5) 23~29초: 결과 문서 카드 ----------------
STAMP = 27.0
def result(t):
    return board(t, dim=0.55)

def ov_result(o, t):
    ts = step(t); u = out_back(seg(ts, 23.0, 23.5)); yy = int(150 - 130 * u) + 20
    d = sign(o, [24, yy, 336, yy + 236], "교전 결과 (합참 발표)")
    d = ImageDraw.Draw(o)
    rows = [("북", "어뢰정 1척 침몰", 23.4), ("북", "경비정 5척 대파", 24.2), ("우리", "장병 7명 부상", 26.0), ("우리", "전사자 없음", 26.6)]
    for k, (who, s_, t0) in enumerate(rows):
        if ts < t0: continue
        ry = yy + 44 + k * 42 + (8 if k >= 2 else 0)
        d.rectangle([40, ry, 82, ry + 22], fill=RED[1] if who == "북" else SCOPE[1], outline=INK); text(d, (61, ry + 5), who, CREAM[2], px.FB11, "mt")
        text(d, (92, ry + 1), "▶ " + s_, INK, px.FB22)
    if ts >= 24.2: d.line([40, yy + 140, 320, yy + 140], fill=CREAM[0], width=2)
    if ts >= STAMP:   # 회색 도장(추모 톤)
        k = out_back(seg(ts, STAMP, STAMP + 0.2), 3.0); r = int(34 * (2 - k)); cx, cy = 280, yy + 200
        d.ellipse([cx - r, cy - r // 2 - 6, cx + r, cy + r // 2 + 6], outline=STEEL[1], width=3)
        text(d, (cx, cy - 7), "1999.6.15", STEEL[1], px.FB11, "mt")

# ---------------- 6) 29~35초: 같은 바다, 기억 ----------------
def ending(t):
    return hook(t)

def ov_end(o, t):
    ts = step(t); u = out_back(seg(ts, 29.2, 29.7)); yy = int(18 - 140 * (1 - u))
    s = sign(o, [14, yy, 346, yy + 96], "같은 바다, 두 번의 해전")
    text(s, (95, yy + 40), "1999. 6. 15", INK, px.FB11, "mt"); text(s, (95, yy + 58), "제1연평해전", INK, px.FB22, "mt")
    if ts >= 30.0:
        text(s, (265, yy + 40), "2002. 6. 29", INK, px.FB11, "mt"); text(s, (265, yy + 58), "제2연평해전", INK, px.FB22, "mt")
    d = ImageDraw.Draw(o); d.line([180, yy + 30, 180, yy + 86], fill=CREAM[0], width=2)
    if ts >= 32.0: chip(o, (14, yy + 104), "그날 서해를 지킨 장병들을 기억합니다", ramp=STEEL)

# ---------------- 타임라인 ----------------
CAPS = [(0, 2.6, "14분의 교전, 첫 번째 연평해전", "14분"), (2.6, 5.2, "1999년 6월 15일, 서해 연평도 앞바다", "1999년 6월 15일"),
        (5.2, 8.0, "북한 경비정이 선을 넘어온 지 9일째", "9일째"), (8.0, 11.0, "우리 해군은 고속정과 초계함으로 막았다", "고속정과 초계함"),
        (11.0, 14.0, "배로 선체를 밀어내는 '밀어내기'", "밀어내기"), (14.0, 17.0, "오전 9시 28분, 북한 경비정이 먼저 쐈다", "9시 28분"),
        (17.0, 20.0, "우리 함정이 곧바로 대응 사격에 나섰다", "대응 사격"), (20.0, 23.0, "9시 42분, 14분 만에 교전이 끝났다", "9시 42분"),
        (23.0, 26.0, "북 어뢰정 1척 침몰, 경비정 5척 대파", "1척 침몰"), (26.0, 29.0, "우리 장병 7명 부상, 전사자는 없었다", "전사자는 없었다"),
        (29.0, 32.0, "3년 뒤 같은 바다에서 두 번째 해전이", "3년 뒤"), (32.0, T, "그날 서해를 지킨 장병들을 기억합니다", "기억")]
SHAKES = [(HITT, 3), (FIRE, 2)]
SFX = [(0.0, "whoosh_soft")] + [(0.2 + i * 0.07, "tick") for i in range(14)] + [(1.2, "clank"), (2.6, "blip_soft"), (3.2, "blip_soft"), (4.2, "whoosh_rise"),
       (5.2, "pop_low"), (5.4, "radar_ping")] + [(5.6 + i * 0.2, "tick") for i in range(9)] + [(7.4, "blip"), (8.0, "pop_low"), (8.4, "radar_ping"), (10.8, "whoosh_soft"),
       (11.0, "pop_low"), (HITT, "hit_crunch"), (14.0, "pop_low"), (FIRE, "boom"), (16.8, "whoosh_soft"), (17.0, "pop_low")] + \
      [(17.3 + i * 0.55, "pop_8bit") for i in range(7)] + [(20.0 + i * 0.085, "tick") for i in range(14)] + [(21.2, "clank"), (22.8, "whoosh_soft"),
       (23.0, "pop_low"), (23.4, "blip_soft"), (24.2, "blip_soft"), (26.0, "blip_soft"), (26.6, "blip_soft"), (STAMP, "clank"), (28.8, "whoosh_soft"), (29.2, "pop_low"), (30.0, "blip_soft"), (32.0, "blip_soft")]
SILENT = [(HITT - 0.2, HITT), (FIRE - 0.2, FIRE), (31.8, 32.0)]

ZIN = (4.2, 5.2)
WIN = (30 + 130 * 1.15, YW1 - PKM.height + 12 + 28 * 1.15)   # 조타실 창(화면 좌표)
def scene_at(t):
    if t < ZIN[0]:
        z = 1.0 + 0.06 * in_out(seg(t, 0, ZIN[0])); return hook(t), 180, 380, z, ov_hook
    if t < ZIN[1]:   # 조타실 창으로 파고들어 → 상황판
        u = in_cubic(seg(t, ZIN[0], ZIN[1])); return hook(t), 180 + (WIN[0] - 180) * u, 380 + (WIN[1] - 380) * u, 1.06 + 3.4 * u, ov_hook
    if t < 11.0:
        z = 1.0 + 0.5 * (1 - out_cubic(seg(t, ZIN[1], ZIN[1] + 0.8))) + 0.05 * in_out(seg(t, 8.0, 10.8)); return board(t), 180, 300, z, ov_board
    if t < 17.0:
        z = 1.08 - 0.08 * out_cubic(seg(t, 11.0, 11.8)) + 0.08 * in_out(seg(t, 14.0, 16.8)); return push(t), 150 if t >= 14.0 else 180, 380, z, ov_push
    if t < 23.0:
        z = 1.0 + 0.05 * in_out(seg(t, 17.0, 23.0)); return fight(t), 180, 340, z, ov_fight
    if t < 29.0:
        return result(t), 180, 320, 1.0, ov_result
    z = 1.06 - 0.06 * out_cubic(seg(t, 29.0, 30.0)); return ending(t), 180, 380, z, ov_end

def overlay(out, t, fn):
    """간판·칩: 카메라 줌·흔들림과 무관하게 화면에 고정"""
    h = Image.new("RGB", (W, H), (255, 0, 255)); fn(h, t)
    key = (np.asarray(h) == (255, 0, 255)).all(-1); O = np.asarray(out).copy(); U = np.asarray(px.up(h))
    K = np.repeat(np.repeat(~key, S, 0), S, 1); O[K] = U[K]; return Image.fromarray(O)

BOUNDS = [(10.7, 11.0), (16.7, 17.0), (22.7, 23.0), (28.7, 29.0)]
def frame(t):
    im, cx, cy, z, ov = scene_at(t); out = px.cam(px.limit(im), cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: nim, ncx, ncy, nz, _ = scene_at(b + 0.001); out = px.dissolve(out, px.cam(px.limit(nim), ncx, ncy, nz), seg(t, a, b))
    out = px.shake(out, t, SHAKES); out = overlay(out, t, ov); return px.hud(out, t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD123", SFX, SILENT, only=[0, 2, 4.8, 6, 9.5, 12.8, 15.5, 18.5, 21.5, 24.5, 27.5, 30.5, 34.9])
    else: px.render_video(frame, T, OUT, "MD123", SFX, SILENT, bgm="heal2"); print("done")
