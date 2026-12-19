"""MD103 DMZ 생태계 (픽셀 v2, 34초, 최전방 지도) → out/MD103/MD103.mp4 + contact.png
사용: python mil/px_md103.py [--preview]
흐름: 0~2초 간판(4,873종) + 두루미 날개 → 1,557㎢·한반도 생물종 약 20% → 산 절벽 산양·반달가슴곰·사향노루(멸종위기 91종, Ⅰ급 16)
→ 개울로 줌해 물속 단면(흰수마자·수원청개구리) → 두루미 내려앉음(국내에선 DMZ 일원에서만 확인) → 대비 숫자 + 질문.
사실은 2016-12-09 환경부·국립생태원 'DMZ 일원의 생물다양성 종합보고서'(환경부 보도자료)와 서울신문 등 2곳 이상 확인된 것만.
장비가 없는 편이라 3D 대신 px.sprite(도형 → 3단 명암·디더·외곽선)로 동물을 그린다. 카메라·입자 30fps, 동물 동작 12fps 스텝."""
import math, os, sys, random
from functools import lru_cache
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image, ImageDraw
import px
from px import (W, H, INK, NIGHT, STEEL, CREAM, GOLD, SEA, panel, screw, text, big, sign, tag, leader,
                seg, out_back, in_out, out_cubic, in_cubic, step, clamp, chip, burst, draw_parts, smoke, star, oval_shadow, sprite)
FPS, T = 30, 34.0
OUT = "out/MD103"
DAWN = ((44, 32, 46), (98, 62, 62), (176, 112, 72))     # 새벽 하늘
FOREST = ((20, 34, 24), (42, 64, 38), (84, 106, 56))   # 숲·풀
EARTH = ((44, 32, 22), (88, 64, 40), (136, 104, 66))   # 흙·바위·갈색 털
RED = ((110, 26, 22), (190, 44, 34), (236, 96, 72))     # 두루미 머리 붉은 점
DARK = (INK, NIGHT[1], NIGHT[2])                         # 검은 털·목
FROG = ((28, 58, 30), (70, 120, 50), (150, 190, 90))

def paste(im, spr, x, y): im.paste(spr, (int(x), int(y)), spr); return im

# ---------------- 동물 스프라이트 (12fps 포즈만 캐시) ----------------
@lru_cache(None)
def crane(spread=0.0, bob=0, fly=False):
    """두루미(옆, 왼쪽을 봄) 300x300. spread 0~1 날개 펼침, bob 목 숙임 px"""
    s = spread; parts = []
    if s > 0:  # 뒤쪽 날개
        parts.append(([(150, 128), (200, 120), (250 - 30 * s, 120 - 110 * s), (210 - 50 * s, 110 - 118 * s), (170 - 40 * s, 118 - 80 * s)], CREAM))
        parts.append(([(250 - 30 * s, 120 - 110 * s), (210 - 50 * s, 110 - 118 * s), (226 - 40 * s, 128 - 100 * s)], DARK))
    parts += [(("e", (100, 110, 236, 178)), CREAM),                                   # 몸
              ([(206, 124), (262, 140), (254, 182), (214, 170)], DARK),                # 꽁지(검은 깃)
              ([(112 + 0, 128), (130, 118), (100, 44 + bob), (84, 48 + bob)], DARK),    # 목(검정)
              (("e", (70, 30 + bob, 100, 56 + bob)), CREAM),                           # 머리
              (("e", (78, 30 + bob, 94, 40 + bob)), RED),                              # 정수리 붉은 점
              ([(74, 44 + bob), (30, 54 + bob), (74, 50 + bob)], STEEL)]               # 부리
    if s > 0:  # 앞쪽 날개(끝은 검정)
        parts.append(([(120, 124), (190, 122), (160 - 70 * s, 116 - 106 * s), (110 - 70 * s, 120 - 96 * s)], CREAM))
        parts.append(([(160 - 70 * s, 116 - 106 * s), (110 - 70 * s, 120 - 96 * s), (130 - 66 * s, 130 - 86 * s)], DARK))
    spr = sprite(300, 300, parts); d = ImageDraw.Draw(spr)
    if not fly:
        for x0, x1 in ((156, 150), (180, 190)): d.line([x0, 176, x1, 296], fill=INK + (255,), width=4); d.line([x0 - 1, 178, x1 - 1, 294], fill=NIGHT[2] + (255,), width=1)
    else: d.line([200, 166, 290, 186], fill=INK + (255,), width=4)
    d.point((84, 40 + bob), fill=INK + (255,)); return spr

@lru_cache(None)
def goral(ph=0):
    """산양 200x170: 회갈색 몸, 짧은 뿔, 흰 목 반점. ph=다리 자세(0/1)"""
    G = ((70, 64, 56), (120, 110, 94), (170, 160, 136)); a = 4 if ph else 0
    parts = [(("r", (50 + a, 100, 64 + a, 166)), G), (("r", (130 - a, 100, 144 - a, 166)), G),
             (("e", (36, 56, 160, 120)), G), (("r", (70 - a, 100, 84 - a, 166)), G), (("r", (148 + a, 100, 162 + a, 166)), G),
             ([(48, 80), (30, 30), (56, 22), (70, 76)], G), (("e", (14, 18, 54, 50)), G),
             ([(36, 46), (52, 44), (50, 70), (38, 68)], CREAM),                        # 흰 목 반점
             ([(34, 22), (40, 4), (44, 22)], DARK), ([(44, 22), (52, 6), (54, 24)], DARK)]  # 짧은 뿔
    spr = sprite(200, 170, parts); ImageDraw.Draw(spr).point((24, 30), fill=INK + (255,)); return spr

@lru_cache(None)
def bear(ph=0):
    """반달가슴곰 220x170: 검은 털 + 가슴의 흰 반달 무늬"""
    a = 3 if ph else 0
    parts = [(("r", (40, 110, 70, 166)), DARK), (("r", (150, 110, 180, 166)), DARK), (("e", (24, 36, 200, 136)), DARK),
             (("r", (64 + a, 110, 94 + a, 168)), DARK), (("r", (170 - a, 110, 200 - a, 168)), DARK),
             (("e", (0, 30, 60, 84)), DARK), (("e", (4, 22, 20, 38)), DARK), (("e", (36, 22, 52, 38)), DARK),
             ([(40, 82), (70, 96), (100, 84), (98, 92), (70, 106), (42, 90)], CREAM),        # 반달 무늬
             (("e", (0, 56, 22, 74)), EARTH)]                                             # 주둥이
    spr = sprite(220, 170, parts); d = ImageDraw.Draw(spr); d.point((20, 48), fill=CREAM[2] + (255,)); d.point((40, 48), fill=CREAM[2] + (255,)); return spr

@lru_cache(None)
def muskdeer(ph=0):
    """사향노루 150x120: 작은 갈색 몸, 뒷다리가 길어 엉덩이가 높다"""
    a = 3 if ph else 0
    parts = [(("r", (30 + a, 70, 38 + a, 116)), EARTH), (("r", (110 - a, 60, 120 - a, 116)), EARTH), (("e", (24, 36, 130, 86)), EARTH),
             (("r", (44 - a, 70, 52 - a, 116)), EARTH), (("r", (124 + a, 60, 134 + a, 116)), EARTH),
             ([(36, 56), (16, 24), (34, 18), (50, 52)], EARTH), (("e", (2, 12, 34, 36)), EARTH), (("e", (20, 2, 30, 16)), EARTH)]
    spr = sprite(150, 120, parts); d = ImageDraw.Draw(spr); d.line([10, 30, 8, 40], fill=CREAM[2] + (255,), width=2); d.point((12, 20), fill=INK + (255,)); return spr

@lru_cache(None)
def fish(ph=0):
    """흰수마자 90x34: 은백색 작은 물고기 + 입가 수염"""
    tl = 6 if ph else -6
    parts = [([(60, 17), (86, 17 + tl - 10), (86, 17 + tl + 10)], CREAM), (("e", (6, 6, 70, 28)), CREAM), ([(20, 10), (56, 9), (56, 12), (20, 13)], STEEL)]
    spr = sprite(90, 34, parts, sh=3); d = ImageDraw.Draw(spr)
    for k in (0, 1, 2): d.line([10, 20 + k, 2, 24 + k * 3], fill=CREAM[0] + (255,))
    d.point((16, 14), fill=INK + (255,)); return spr

@lru_cache(None)
def frog(ph=0):
    """수원청개구리 70x56: 연두색, 목 울음주머니(ph=1이면 부풂)"""
    parts = [(("e", (8, 16, 62, 50)), FROG), (("e", (6, 6, 26, 24)), FROG), (("e", (40, 6, 60, 24)), FROG), (("e", (2, 40, 22, 54)), FROG), (("e", (48, 40, 68, 54)), FROG)]
    if ph: parts.append((("e", (20, 34, 48, 54)), CREAM))
    spr = sprite(70, 56, parts, sh=3); d = ImageDraw.Draw(spr); d.rectangle([13, 12, 15, 14], fill=INK + (255,)); d.rectangle([47, 12, 49, 14], fill=INK + (255,)); return spr

def bird_small(d, x, y, s, flap):
    """멀리 나는 두루미(작게): 흰 몸 + 검은 목·날개 끝"""
    w = 14 * s; up = -6 * s if flap else 4 * s
    d.polygon([(x - w, y + up), (x, y), (x + w, y + up), (x, y + 2 * s)], fill=CREAM[1], outline=INK)
    d.line([x - w, y + up, x - w * 0.6, y + up * 0.6], fill=INK, width=2); d.line([x + w, y + up, x + w * 0.6, y + up * 0.6], fill=INK, width=2)
    d.line([x, y, x - 10 * s, y + 1], fill=INK, width=2); d.line([x, y + 1, x + 12 * s, y + 2], fill=INK)

# ---------------- 배경 ----------------
def sky(hy, seed=1, sun=True):
    im = px.canvas(DAWN[0])
    for y0, y1, c, dn in ((0, hy, DAWN[1], 0.22), (hy - 120, hy, DAWN[1], 0.6), (hy - 50, hy, DAWN[2], 0.4)): im = px.dither(im, [0, y0, W, y1], c, dn)
    d = ImageDraw.Draw(im)
    if sun: d.ellipse([240, hy - 46, 290, hy + 4], fill=GOLD[1], outline=INK); d.chord([240, hy - 46, 290, hy + 4], 200, 300, fill=GOLD[2])
    rnd = random.Random(seed)
    for k, (base, amp, c) in enumerate(((hy - 70, 40, DAWN[0]), (hy - 30, 26, FOREST[0]))):  # 먼 산 두 겹
        pts = [(0, hy)] + [(x, base + amp * 0.5 * (math.sin(x * 0.02 + k + rnd.random()) + math.sin(x * 0.053 + seed))) for x in range(0, W + 20, 20)] + [(W, hy)]
        d.polygon(pts, fill=c, outline=INK)
    return im

def marsh(hy=330, seed=3):
    """습지 들판: 하늘 + 산 + 물웅덩이(하늘 반사) + 마른 갈대 + 얼음 조각"""
    im = sky(hy, seed); d = ImageDraw.Draw(im)
    d.rectangle([0, hy, W, H], fill=EARTH[0]); d.line([0, hy, W, hy], fill=INK)
    for k in range(1, 9): y = hy + int(k * k * 3.2); d.line([0, y, W, y], fill=EARTH[1] if k % 2 else FOREST[0])  # 논두렁 원근 줄
    d.polygon([(40, hy + 40), (300, hy + 30), (340, hy + 90), (10, hy + 110)], fill=SEA[1], outline=INK)       # 물웅덩이
    im = px.dither(im, [20, hy + 40, 330, hy + 60], DAWN[2], 0.3); d = ImageDraw.Draw(im)
    for x, y, w in ((80, hy + 70, 30), (220, hy + 56, 40), (160, hy + 92, 22)): d.polygon([(x, y), (x + w, y - 3), (x + w + 6, y + 4), (x + 4, y + 6)], fill=CREAM[1], outline=INK)  # 얼음
    rnd = random.Random(seed)
    for k in range(40):  # 갈대
        x = rnd.randrange(0, W); y = hy + rnd.randrange(4, 30); h_ = rnd.randrange(10, 26)
        d.line([x, y, x + rnd.randrange(-3, 4), y - h_], fill=EARTH[2] if k % 3 else EARTH[1]); d.rectangle([x - 1, y - h_ - 3, x + 1, y - h_], fill=EARTH[1])
    return im

def fence_fg(im, t=0.0, side="l"):
    """전경: 크게 잘린 녹슨 철책 기둥 + 철조망(화면 모서리). 군 표지는 그리지 않음"""
    d = ImageDraw.Draw(im); x0 = -10 if side == "l" else W - 34
    panel(d, [x0, 240, x0 + 40, H], (INK, STEEL[0], STEEL[1]), bevel=2)
    for y in range(260, H, 34): d.rectangle([x0 + 4, y, x0 + 36, y + 3], fill=EARTH[0])
    for k, y in enumerate((300, 360, 420, 480)):
        xa, xb = (x0 + 40, x0 + 150) if side == "l" else (x0 - 120, x0)
        sag = 10 + k * 2; pts = [(xa + (xb - xa) * u / 12, y + sag * math.sin(math.pi * u / 12)) for u in range(13)]
        d.line(pts, fill=INK, width=2); d.line([(p[0], p[1] - 1) for p in pts], fill=STEEL[1])
        for p in pts[1::2]: d.line([p[0] - 3, p[1] - 3, p[0] + 3, p[1] + 3], fill=STEEL[1]); d.line([p[0] - 3, p[1] + 3, p[0] + 3, p[1] - 3], fill=INK)
    return im

def reeds_fg(im, t, xs=(8, 320), hgt=150, col=EARTH):
    """전경: 크게 잘린 갈대 줄기(바람에 12fps로 흔들림)"""
    d = ImageDraw.Draw(im); sw = int(3 * math.sin(step(t) * 4))
    for x in xs:
        for k in range(8):
            xx = x + k * 5; top = H - hgt - (k % 3) * 22
            d.line([xx, H, xx + sw + k % 2 * 4 - 6, top], fill=col[0] if k % 2 else INK, width=3)
            d.ellipse([xx + sw - 10, top - 12, xx + sw - 2, top + 6], fill=col[2] if k % 2 else col[1], outline=INK)
    return im

# ---------------- 1) 새벽 습지: 두루미 + 4,873종 ----------------
HY1 = 330; BG1 = marsh(HY1, 3)
FLOCK = [(i * 0.37, 40 + i * 31, 150 + (i % 3) * 22) for i in range(7)]
FEATH = burst(7, 2.0, 26, 200, 330, 130, -90, 80, 40, 1.2)
def dawn(t):
    im = BG1.copy(); d = ImageDraw.Draw(im); ts = step(t)
    for p, x0, y0 in FLOCK:  # 하늘을 가로지르는 두루미 떼(30fps 이동, 날갯짓 12fps)
        x = (x0 + t * 34) % (W + 60) - 30; bird_small(d, x, y0 + 4 * math.sin(t + p), 0.8, int(ts * 4 + p * 8) % 2)
    # 멀리 서 있는 두루미 두 마리(중경 뒤)
    for x, y in ((40, HY1 + 10), (300, HY1 + 6)):
        sp = crane(0, 0).resize((60, 60), Image.NEAREST); im = paste(im, sp, x - 30, y - 56)
    # 주인공 두루미: 0초부터 고개 숙였다 들기(12fps) → 2.0초 날개 활짝(squash&stretch)
    sp_ = out_back(seg(ts, 2.0, 2.4), 2.6) * (1 - 0.6 * seg(ts, 4.2, 5.0)); bob = int(18 * max(0, math.sin(ts * 2.2))) if ts < 1.9 else 0
    cr = crane(round(sp_ * 6) / 6, bob)
    if 2.0 <= ts < 2.17: cr = cr.resize((404, 350), Image.NEAREST); dy = 40
    else: cr = cr.resize((390, 390), Image.NEAREST); dy = 0
    im = oval_shadow(im, 196, 588, 130, 9, 0.7)
    im = paste(im, cr, -14, 200 + dy); d = ImageDraw.Draw(im)
    d.line([170, 589, 240, 589], fill=SEA[2])  # 발밑 물결
    draw_parts(d, FEATH, t, (CREAM[0], CREAM[1], CREAM[2]), streak=False)
    im = fence_fg(im, t, "l"); im = reeds_fg(im, t, (300,), 170)
    y = int(-8 + 8 * out_back(seg(ts, 0.0, 0.3)))
    s = sign(im, [30, 22 + y, 330, 150 + y], "DMZ 일원에 사는 생물")
    n = int(4873 * out_cubic(seg(t, -0.6, 1.8))); bx = big(im, (166, 84 + y), f"{n:,}", GOLD[1], scale=2); text(s, (bx[2] + 6, bx[3] - 14), "종", INK, px.FB11)
    if t > 2.6: text(s, (180, 128 + y), "2016 환경부·국립생태원 종합보고서", INK, px.FB11, "mt")
    if ts >= 5.0:
        for i, nm in enumerate(("식물", "포유류", "조류", "곤충…")): chip(im, (24 + i * 82, 164), nm, anchor="l")
    return im

# ---------------- 2) 골짜기 전경: 1,557㎢ · 약 20% ----------------
HY2 = 300
def valley_bg():
    im = sky(HY2, 6, sun=False); d = ImageDraw.Draw(im)
    d.polygon([(0, HY2), (W, HY2 - 10), (W, H), (0, H)], fill=FOREST[1], outline=INK)
    d.polygon([(150, HY2), (210, HY2), (300, H), (60, H)], fill=SEA[1], outline=INK)  # 강
    for k in range(10): y = HY2 + 8 + k * k * 3; d.line([150 - k * 9, y, 210 + k * 9, y], fill=SEA[2] if k % 2 else SEA[0])
    rnd = random.Random(8)
    for k in range(70):  # 숲 덤불(원근: 아래일수록 크게)
        y = rnd.randrange(HY2 + 6, H); s_ = 3 + (y - HY2) // 28; x = rnd.randrange(0, W)
        if 140 - (y - HY2) * 0.35 < x < 220 + (y - HY2) * 0.35: continue
        d.ellipse([x - s_, y - s_, x + s_, y + s_], fill=FOREST[2] if k % 3 == 0 else FOREST[0], outline=INK)
    im = px.dither(im, [0, HY2 - 20, W, HY2 + 30], CREAM[0], 0.18)  # 새벽 안개(디더)
    return im
BG2 = valley_bg()
def scope(d, x, y):
    """소품: 전망대 쌍안 망원경(크게 잘린 전경)"""
    d.rectangle([x + 40, y + 60, x + 56, H], fill=STEEL[0], outline=INK)
    for k in (0, 1): panel(d, [x + k * 50, y, x + 44 + k * 50, y + 60], STEEL, bevel=2); d.ellipse([x + 6 + k * 50, y + 6, x + 38 + k * 50, y + 30], fill=INK); d.arc([x + 10 + k * 50, y + 8, x + 34 + k * 50, y + 26], 200, 260, fill=SEA[2], width=2)
def valley(t):
    im = BG2.copy(); d = ImageDraw.Draw(im); ts = step(t)
    for k in range(4):  # 강 물결 흐름(30fps)
        y = HY2 + 40 + ((t * 30 + k * 60) % 300); w = 6 + (y - HY2) * 0.05; d.line([180 - w, y, 180 + w, y], fill=CREAM[0])
    for i, (x0, y0) in enumerate(((70, 200), (250, 230))): bird_small(d, (x0 + t * 20) % W, y0, 0.7, int(ts * 4 + i) % 2)
    # 중경: 강가 버드나무 + 바위 (주인공 대신 넓은 땅)
    for tx, ty, r in ((60, 420, 46), (300, 400, 40)):
        im = oval_shadow(im, tx, ty + r + 30, r, 6, 0.6); d = ImageDraw.Draw(im)
        d.rectangle([tx - 5, ty, tx + 5, ty + r + 30], fill=EARTH[0], outline=INK)
    trees = sprite(W, 260, [(("e", (14, 40, 106, 120)), FOREST), (("e", (260, 30, 340, 110)), FOREST), (("e", (30, 10, 90, 70)), FOREST), (("e", (270, 4, 330, 60)), FOREST)])
    im = paste(im, trees, 0, 330); d = ImageDraw.Draw(im)
    scope(d, 214, 470)  # 전경 소품: 망원경
    im = reeds_fg(im, t, (4,), 120, FOREST)
    y = int(-160 + 160 * out_back(seg(ts, 6.4, 6.9)))
    s = sign(im, [24, 24 + y, 336, 146 + y], "DMZ 일원 면적")
    n = int(1557 * out_cubic(seg(t, 6.6, 7.8))); bx = big(im, (150, 82 + y), f"{n:,}", GOLD[1], scale=3); text(s, (bx[2] + 6, bx[3] - 16), "㎢", INK, px.FB11)
    if ts >= 9.2:  # 게이지: 한반도 생물종 중 약 20%
        u = out_back(seg(ts, 9.3, 10.3), 2.0); yy = 160
        d = ImageDraw.Draw(im); d.rectangle([28, yy + 3, 336, yy + 47], fill=INK); panel(d, [24, yy, 332, yy + 44], (INK, NIGHT[1], NIGHT[2]), bevel=1)
        for k in range(5):
            on = k == 0; c = GOLD if on else (NIGHT[0], NIGHT[1], NIGHT[2]); bx0 = 34 + k * 58
            fill = int(52 * clamp(u * 5 - k)) if on else 52
            panel(d, [bx0, yy + 8, bx0 + 52, yy + 26], (NIGHT[0], NIGHT[0], NIGHT[1]), bevel=1)
            if on: panel(d, [bx0, yy + 8, bx0 + max(2, min(52, int(52 * u))), yy + 26], GOLD, bevel=1)
        text(d, (34, yy + 29), "한반도 생물종 5종 중 1종꼴", CREAM[1], px.FB11); big(im, (300, yy + 36), f"{int(round(20 * clamp(u, 0, 1)))}%", GOLD[1], 1)
    return im

# ---------------- 3) 동부 산악: 멸종위기종 91종 ----------------
HY3 = 250
def mountain_bg():
    im = sky(HY3, 11, sun=False); d = ImageDraw.Draw(im)
    d.polygon([(0, 300), (60, 230), (130, 270), (200, 210), (290, 250), (W, 220), (W, H), (0, H)], fill=FOREST[0], outline=INK)
    rnd = random.Random(4)
    for k in range(60):
        x = rnd.randrange(0, W); y = rnd.randrange(260, 420); s_ = 4 + (y - 260) // 40
        d.polygon([(x, y - s_ * 3), (x - s_, y), (x + s_, y)], fill=FOREST[1] if k % 2 else FOREST[2], outline=INK)  # 침엽수
    d.polygon([(190, 300), (W, 270), (W, 400), (230, 400)], fill=EARTH[1], outline=INK)  # 오른쪽 절벽
    for y in range(300, 400, 14): d.line([230 + (y - 300) * 0.2, y, W, y - 10], fill=EARTH[0])
    d.polygon([(0, 470), (W, 450), (W, H), (0, H)], fill=FOREST[1], outline=INK)
    d.polygon([(110, 520), (260, 510), (300, 560), (70, 570)], fill=SEA[1], outline=INK)  # 개울(나중에 줌 들어갈 곳)
    for k in range(4): d.line([120 + k * 10, 528 + k * 9, 250 - k * 6, 520 + k * 9], fill=SEA[2])
    return im
BG3 = mountain_bg(); CREEK = (185, 540)
PEBS = burst(31, 13.2, 14, 280, 300, 90, -100, 60, 200, 0.8)
def mountain(t):
    im = BG3.copy(); d = ImageDraw.Draw(im); ts = step(t)
    # 산양: 절벽 위로 뛰어오름(12fps) → 13.2초 착지 squash
    u = seg(ts, 12.6, 13.2); gx = 330 - 70 * u; gy = 300 - 60 * math.sin(math.pi * u) - 168
    g = goral(int(ts * 6) % 2 if ts < 13.2 else 0)
    if 13.2 <= ts < 13.35: g = g.resize((210, 150), Image.NEAREST); gy += 20
    im = oval_shadow(im, gx + 100 - 70, 300, 60, 5, 0.6); im = paste(im, g, gx - 70, gy)
    # 반달가슴곰: 숲 가장자리를 천천히 걸음
    bx = 10 + 16 * seg(ts, 12.6, 19.4); im = oval_shadow(im, bx + 110, 470, 96, 8, 0.7); im = paste(im, bear(int(ts * 3) % 2), bx, 302)
    # 사향노루: 바위 뒤에서 고개
    im = oval_shadow(im, 248, 486, 60, 5, 0.6); im = paste(im, muskdeer(int(ts * 2) % 2), 176, 370)
    d = ImageDraw.Draw(im); draw_parts(d, PEBS, t, EARTH)
    if 13.2 <= t < 13.35: star(d, 260, 300, 18, EARTH)
    for x, y in ((40, 560), (320, 576)): panel(d, [x - 22, y - 14, x + 22, y + 10], EARTH, bevel=2)  # 전경 바위
    im = reeds_fg(im, t, (320,), 110, FOREST)
    if ts >= 17.6:
        for (lx, ly, tx_, ty_, nm, anc) in ((250, 160, 220, 120, "산양 Ⅰ급", "r"), (80, 330, 60, 266, "반달가슴곰 Ⅰ급", "l"), (230, 400, 260, 430, "사향노루 Ⅰ급", "l")):
            k = (("산양", "반달", "사향").index(nm[:2]))
            if ts >= 17.6 + k * 0.3:
                d = ImageDraw.Draw(im); leader(d, [lx, ly, tx_, ty_ + 8]); tag(im, (tx_, ty_), nm, anchor=anc)
    y = int(-160 + 160 * out_back(seg(ts, 12.6, 13.1)))
    s = sign(im, [30, 20 + y, 330, 108 + y], None)
    n = int(91 * out_cubic(seg(t, 12.8, 13.8))); bx2 = big(im, (110, 62 + y), f"{n}", GOLD[1], scale=2); text(s, (bx2[2] + 4, bx2[3] - 14), "종", INK, px.FB11)
    text(s, (250, 40 + y), "멸종위기 야생생물", INK, px.FB11, "mt")
    if ts >= 15.4:
        m = int(16 * out_cubic(seg(t, 15.4, 16.2))); text(s, (250, 62 + y), f"Ⅰ급 {m}종", INK, px.FB22, "mt")
        if ts >= 16.4: text(s, (250, 88 + y), "Ⅱ급 75종", INK, px.FB11, "mt")
    return im

# ---------------- 4) 개울 단면: 흰수마자 · 수원청개구리 ----------------
WT = 250  # 수면 높이
def creek_bg():
    im = sky(150, 12, sun=False); d = ImageDraw.Draw(im)
    d.polygon([(0, 150), (W, 140), (W, 200), (0, 210)], fill=FOREST[0], outline=INK)
    d.polygon([(0, 210), (90, 196), (110, WT), (0, WT + 60)], fill=FOREST[1], outline=INK)            # 왼쪽 둑
    d.polygon([(250, WT), (280, 190), (W, 186), (W, WT + 80)], fill=FOREST[1], outline=INK)            # 오른쪽 둑
    d.rectangle([0, WT, W, 520], fill=SEA[1]); im = px.dither(im, [0, WT, W, WT + 40], SEA[2], 0.35)    # 물(위쪽 밝게 디더)
    im = px.dither(im, [0, 420, W, 520], SEA[0], 0.5); d = ImageDraw.Draw(im)
    d.line([0, WT, W, WT], fill=CREAM[0])
    d.polygon([(0, 500), (60, 470), (160, 486), (260, 466), (W, 480), (W, H), (0, H)], fill=CREAM[0], outline=INK)  # 모래 바닥
    rnd = random.Random(5)
    for k in range(120): x = rnd.randrange(0, W); y = rnd.randrange(490, H); d.point((x, y), fill=EARTH[1] if k % 2 else CREAM[1])
    for x, y, r in ((40, 540, 16), (300, 530, 20), (150, 580, 12)): panel(d, [x - r, y - r // 2, x + r, y + r // 2], STEEL, bevel=2)  # 자갈
    # 단면 테두리(잘라 낸 흙 층): 양옆 두꺼운 흙 띠
    for x0, x1 in ((0, 12), (W - 12, W)):
        d.rectangle([x0, WT - 10, x1, H], fill=EARTH[0]); [d.line([x0, y, x1, y], fill=EARTH[1]) for y in range(WT, H, 9)]
    return im
BG4 = creek_bg()
BUBB = [(19.4 + i * 0.4, 70 + (i * 53) % 220, 470, 1) for i in range(30)]
def creek(t):
    im = BG4.copy(); d = ImageDraw.Draw(im); ts = step(t)
    for x in range(0, W, 40): xx = (x + t * 14) % W; d.line([xx, WT + 1, xx + 12, WT + 1], fill=CREAM[1])  # 수면 반짝(30fps)
    for t0, x, y, _ in BUBB:
        u = t - t0
        if 0 <= u < 2.4: d.ellipse([x - 2, y - u * 90, x + 2, y - u * 90 + 4], outline=CREAM[1])
    for k in range(5):  # 물풀(12fps 흔들림)
        x = 30 + k * 72; sw = int(4 * math.sin(ts * 3 + k))
        d.line([x, 500, x + sw, 420], fill=FOREST[2], width=3); d.line([x + 6, 500, x + 6 - sw, 440], fill=FOREST[1], width=3)
    # 주인공: 흰수마자 2마리 (모래 바닥 가까이, 크게)
    for i, (x0, y0, sc) in enumerate(((50, 420, 2), (220, 462, 1.5))):
        x = x0 + 30 * math.sin(ts * 0.8 + i); f = fish(int(ts * 6 + i) % 2); f = f.resize((int(90 * sc), int(34 * sc)), Image.NEAREST)
        im = oval_shadow(im, x + 45 * sc, 500 + 4, 34 * sc, 4, 0.5); im = paste(im, f, x, y0 - 17 * sc)
    # 수원청개구리: 오른쪽 둑 풀 위 (울음주머니 12fps)
    fr = frog(int(ts * 3) % 2).resize((98, 78), Image.NEAREST); im = oval_shadow(im, 300, 210, 40, 4, 0.6); im = paste(im, fr, 252, 134)
    d = ImageDraw.Draw(im)
    for x in (226, 344): d.line([x, 214, x - 6, 130], fill=FOREST[2], width=3)  # 개구리 옆 풀대
    im = reeds_fg(im, t, (6,), 140, FOREST)
    if ts >= 22.4:
        d = ImageDraw.Draw(im); leader(d, [120, 404, 120, 366]); tag(im, (70, 350), "흰수마자 Ⅰ급")
        if ts >= 22.8: d = ImageDraw.Draw(im); leader(d, [276, 160, 236, 120]); tag(im, (236, 112), "수원청개구리 Ⅰ급", anchor="r")
    y = int(-160 + 160 * out_back(seg(ts, 19.8, 20.3)))
    s = sign(im, [60, 20 + y, 300, 80 + y], None, chains=True); text(s, (180, 38 + y), "물속까지 잘라 보면", INK, px.FB11, "mt")
    return im

# ---------------- 5) 겨울 논: 두루미가 내려앉는다 + 마무리 ----------------
HY5 = 320; BG5 = marsh(HY5, 9)
SNOW = [(random.Random(i).uniform(0, 8), random.Random(i + 99).uniform(0, W), random.Random(i + 7).uniform(0.6, 1.4)) for i in range(60)]
DUST5 = burst(41, 27.0, 18, 190, 560, 90, -90, 70, 60, 0.9)
def winter(t):
    im = BG5.copy(); d = ImageDraw.Draw(im); ts = step(t)
    for p, x0, sp in SNOW:  # 눈(30fps)
        y = ((t - 25.6) * 40 * sp + p * 80) % H; x = (x0 + 10 * math.sin(t * sp + p)) % W; d.rectangle([x, y, x + (1 if sp < 1 else 2), y + 1], fill=CREAM[2])
    for i, x in enumerate((50, 110, 300)):  # 논에 서 있는 두루미 떼(중경)
        sp_ = crane(0, (8 if (int(ts * 2) + i) % 3 == 0 else 0)).resize((76, 76), Image.NEAREST); im = paste(im, sp_, x - 38, HY5 + 30 - 70)
    # 주인공 두루미: 위에서 내려와 27.0초에 착지(날개 접힘, squash)
    u = in_out(seg(ts, 25.6, 27.0)); x = 40 + 0 * u; y = -200 + 480 * u
    spread = 1.0 if ts < 27.0 else 1.0 - out_cubic(seg(ts, 27.0, 27.8)); fly = ts < 26.8
    cr = crane(round(spread * 6) / 6, 0, fly)
    if fly and int(ts * 6) % 2: cr = crane(round(spread * 6) / 6 * 0.6, 0, True)
    y = -320 + 520 * u; x = -14
    if 27.0 <= ts < 27.17: cr = cr.resize((404, 350), Image.NEAREST); y += 40
    else: cr = cr.resize((390, 390), Image.NEAREST)
    im = oval_shadow(im, 196, 588, 130 * (0.4 + 0.6 * u), 9, 0.7); im = paste(im, cr, x, y); d = ImageDraw.Draw(im)
    draw_parts(d, DUST5, t, (CREAM[0], CREAM[1], CREAM[2]), streak=False)
    im = fence_fg(im, t, "r")
    y0 = int(-160 + 160 * out_back(seg(ts, 25.8, 26.3)))
    s = sign(im, [24, 20 + y0, 336, 120 + y0], "국내에선 DMZ 일원에서만")
    text(s, (180, 50 + y0), "두루미 · 사향노루", INK, px.FB22, "mt")
    if ts >= 28.4:
        u2 = out_back(seg(ts, 28.4, 28.9)); yy = int(130 - 40 * (1 - u2)); d = ImageDraw.Draw(im)
        d.rectangle([28, yy + 3, 334, yy + 61], fill=INK); panel(d, [24, yy, 330, yy + 58], (INK, NIGHT[1], NIGHT[2]), bevel=1)
        v = 41 * out_cubic(seg(t, 28.5, 29.4)); panel(d, [34, yy + 34, 34 + int(220 * v / 100), yy + 48], GOLD, bevel=1); d.rectangle([34, yy + 34, 254, yy + 48], outline=INK)
        text(d, (34, yy + 8), "멸종위기 야생생물 중", CREAM[1], px.FB11); big(im, (296, yy + 30), f"{int(v)}%", GOLD[1], 2, anchor="mm")
    if ts >= 31.0:  # 대비 숫자 한 줄
        u3 = out_back(seg(ts, 31.0, 31.5)); yy = int(520 + 60 * (1 - u3))
        s2 = sign(im, [14, yy, 346, yy + 40], None, chains=False); text(s2, (180, yy + 13), "1,557㎢ 안에 멸종위기종 91종", INK, px.FB11, "mt")
    return im

# ---------------- 타임라인 ----------------
CAPS = [(0, 2.6, "사람이 못 들어간 땅에 4,873종?", "4,873종"), (2.6, 5.0, "2016년 정부 종합보고서의 숫자", "2016년"),
        (5.0, 6.4, "식물·포유류·조류… 7개 분야", "7개 분야"), (6.4, 9.2, "DMZ 일원 면적은 1,557㎢", "1,557㎢"),
        (9.2, 12.6, "한반도 생물종의 약 20%가 여기에", "약 20%"), (12.6, 15.4, "멸종위기 야생생물만 91종", "91종"),
        (15.4, 17.6, "그중 Ⅰ급만 16종", "16종"), (17.6, 19.4, "산양·반달가슴곰·사향노루", "산양"),
        (19.4, 22.4, "물속까지 잘라 보면", "물속"), (22.4, 25.6, "흰수마자·수원청개구리도 Ⅰ급", "Ⅰ급"),
        (25.6, 28.4, "두루미·사향노루는 여기서만 확인", "여기서만"), (28.4, 31.0, "멸종위기 야생생물의 약 41%", "약 41%"),
        (31.0, T, "DMZ에서 꼭 보고 싶은 동물은?", "보고 싶은")]
SHAKES = [(2.0, 3), (13.2, 2), (27.0, 3)]
SFX = [(0.0, "whoosh_soft"), (0.05, "pop_low")] + [(0.15 + i * 0.08, "tick") for i in range(20)] + \
      [(2.0, "whoosh_rise"), (2.0, "hit_crunch"), (2.6, "blip_soft"), (5.0, "blip"), (5.2, "blip"), (5.4, "blip"), (5.6, "blip"), (6.2, "whoosh_soft"),
       (6.4, "pop_low")] + [(6.6 + i * 0.06, "tick") for i in range(20)] + [(9.3, "whoosh_rise"), (10.3, "coin_get"), (12.4, "whoosh_soft"),
       (12.6, "pop_low"), (13.2, "hit_crunch"), (15.4, "blip"), (16.4, "blip"), (17.6, "pop_8bit"), (17.9, "pop_8bit"), (18.2, "pop_8bit"),
       (18.6, "whoosh_rise"), (19.8, "pop_low"), (20.6, "blip_soft"), (22.4, "pop_8bit"), (22.8, "pop_8bit"), (25.0, "whoosh_soft"),
       (25.8, "pop_low"), (27.0, "hit_crunch"), (28.4, "whoosh_rise"), (29.4, "coin_get"), (31.0, "pop_low"), (31.5, "jingle_up")]
SILENT = [(1.8, 2.0), (13.0, 13.2), (26.8, 27.0)]

def scene_at(t):
    if t < 6.4:  # 0초부터 천천히 밀고 들어감(카메라 30fps)
        z = 1.0 + 0.08 * in_out(seg(t, 0, 6.4)); return dawn(t), 180 - 10 * in_out(seg(t, 0, 6.4)), 320 / z, z
    if t < 12.6:
        z = 1.15 - 0.15 * out_cubic(seg(t, 6.4, 7.6)) + 0.04 * seg(t, 9.0, 12.6); return valley(t), 180, 320, z
    if t < 19.4:  # 산 → 아래 개울로 파고듦(연속 줌)
        u = in_out(seg(t, 18.4, 19.4)); z = 1.0 + 0.04 * seg(t, 12.6, 18.4) + 5.0 * in_cubic(seg(t, 18.4, 19.4))
        return mountain(t), 180 + (CREEK[0] - 180) * u, 320 + (CREEK[1] - 320) * u, z
    if t < 25.6:
        z = 1 + 1.4 * (1 - out_cubic(seg(t, 19.4, 20.2))) + 0.05 * seg(t, 20.2, 25.6); return creek(t), 180, 360, z
    z = 1.06 - 0.06 * out_cubic(seg(t, 25.6, 27.0)) + 0.04 * in_out(seg(t, 29, T)); return winter(t), 180, 320, z

BOUNDS = [(6.1, 6.4), (12.3, 12.6), (19.1, 19.4), (25.3, 25.6)]
def frame(t):
    im, cx, cy, z = scene_at(t); out = px.cam(im, cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: nim, ncx, ncy, nz = scene_at(b + 0.001); out = px.dissolve(out, px.cam(nim, ncx, ncy, nz), seg(t, a, b))
    return px.hud(px.shake(out, t, SHAKES), t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD103", SFX, SILENT, only=[0, 2, 2.05, 5, 8, 10.5, 13.25, 18, 20.5, 23, 27.05, 30, 33.9])
    else: px.render_video(frame, T, OUT, "MD103", SFX, SILENT, bgm="stealth3"); print("done")
