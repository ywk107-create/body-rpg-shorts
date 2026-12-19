"""MD114 행군 다음날 근육통 (군대 공감 원리, 픽셀 v2, 34초) → out/MD114/MD114.mp4 + contact.png
사용: python mil/px_md114.py [--preview]
흐름: 0초 생활관 계단을 난간 잡고 내려가는 병사(간판: 가장 아픈 때 24~72시간) → 허벅지로 줌인 → 근육 단면: 흔히 젖산 탓?
→ 젖산은 운동 후 1시간 안에 정상 → 내리막 행군: 근육이 늘어나며 버팀(신장성 수축) → 근섬유 줌인: 미세 손상(0.2초 무음)
→ 고치는 염증 반응 → 그래프: 젖산은 금방, 근육통은 1~3일 뒤 정점 → 반복 효과: 두 번째 행군은 덜 아픔 → 연병장 + 대비 숫자 + 질문.
사실: 위키백과 'Delayed onset muscle soreness', 신시내티대 UC Health Line(2011), Geisler 외 Biol Sport(1996, PMC7034258),
Sports Medicine 내리막 달리기 리뷰(2020, PMC7674385), Sports(Basel) 2024 반복 효과 연구(PMC11209549), TheScientificWorldJournal(2013, PMC3575608) 중 2곳 이상.
병사는 계급장·부대 표식 없는 실루엣, 근섬유·세포 크기는 설명용 그림. 간판·칩은 카메라 뒤 고정층(overlay). 카메라·입자 30fps, 물체 12fps 스텝."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px
from px import (W, H, S, INK, NIGHT, STEEL, CREAM, GOLD, OLIVE, panel, screw, text, big, sign, tag, leader,
                seg, out_back, in_out, out_cubic, in_cubic, step, clamp, chip, dotted, burst, draw_parts, smoke, star, oval_shadow, sprite)
FPS, T = 30, 34.0
OUT = "out/MD114"
MUS = ((70, 22, 28), (128, 44, 48), (186, 86, 80))     # 근육
SKIN = ((92, 70, 56), (150, 110, 80), (214, 202, 168))
WALL = ((30, 30, 28), (52, 50, 44), (78, 74, 64))      # 생활관 벽
DAWN = ((22, 26, 40), (60, 56, 70), (150, 110, 80))     # 새벽 하늘
DK = (INK, NIGHT[2], STEEL[1])
_YS, _XS = np.mgrid[0:H, 0:W]

def paste(im, spr, x, y): im.paste(spr, (int(x), int(y)), spr); return im

# ---------------- 병사(옆모습, 오른쪽을 봄, 표식 없음). 다리는 매 프레임 그림 ----------------
BODY = sprite(110, 130, [
    ([(4, 30), (40, 22), (46, 100), (8, 106)], OLIVE),                                # 배낭
    ([(36, 40), (50, 28), (78, 30), (84, 60), (80, 112), (40, 114)], (OLIVE[0], OLIVE[1], OLIVE[2])),  # 상의
    ([(70, 46), (96, 76), (90, 84), (64, 60)], OLIVE),                                # 팔
    (("e", (52, 2, 84, 34)), SKIN),                                                   # 얼굴
    (("e", (48, 0, 86, 22)), DK), (("r", (76, 14, 94, 20)), DK),                      # 방탄모·챙
], sh=4)
def soldier(im, x, y, ph, down=0.0, bend=0.0):
    """x,y = 발 접지점 가운데. ph = 걸음 위상(12fps로 끊음). down = 내리막 기울기(+면 앞발이 낮음). bend = 무릎 굽힘(아픔)"""
    d = ImageDraw.Draw(im); hip = (x, y - 70 + int(4 * bend))
    for k, side in enumerate((1, -1)):
        a = math.sin(ph + (math.pi if side < 0 else 0)) * 0.45
        fx = x + 26 * math.sin(a) * 1.4; fy = y + down * 26 * math.sin(a)
        kx = (hip[0] + fx) / 2 + 10 + 10 * bend; ky = (hip[1] + fy) / 2 + 2
        col = (NIGHT[2], STEEL[1]) if k == 0 else (NIGHT[1], NIGHT[2])
        d.line([hip, (kx, ky), (fx, fy - 6)], fill=INK, width=13); d.line([hip, (kx, ky), (fx, fy - 6)], fill=col[0], width=9)
        d.line([(hip[0] + 3, hip[1]), (kx + 3, ky)], fill=col[1], width=2)
        d.polygon([(fx - 8, fy - 10), (fx + 14, fy - 8), (fx + 14, fy), (fx - 8, fy)], fill=INK)   # 전투화
        d.line([fx - 6, fy - 8, fx + 10, fy - 7], fill=NIGHT[2])
    paste(im, BODY, hip[0] - 62, hip[1] - 108 + int(6 * bend))
    return hip

# ---------------- 1) 0~5.2초: 생활관 계단을 내려가는 아침 ----------------
STEPS = [(60 + k * 34, 300 + k * 30) for k in range(9)]   # 계단 모서리(왼위→오른아래)
def stairs(t):
    ts = step(t); im = px.canvas(WALL[1]); im = px.dither(im, [0, 0, W, 140], WALL[0], 0.5); d = ImageDraw.Draw(im)
    for y in range(160, 600, 40): d.line([0, y, W, y], fill=WALL[0])                  # 벽 줄
    panel(d, [210, 60, 330, 170], STEEL, bevel=2); d.rectangle([218, 68, 322, 162], fill=DAWN[1], outline=INK)   # 창(새벽)
    im = px.dither(im, [218, 120, 322, 162], DAWN[2], 0.35); d = ImageDraw.Draw(im); d.line([270, 68, 270, 162], fill=STEEL[1], width=3)
    panel(d, [24, 120, 120, 200], (GOLD[0], (150, 110, 80), GOLD[1]), bevel=1)      # 게시판
    for k in range(3): d.rectangle([34 + k * 28, 132, 56 + k * 28, 160 + (k % 2) * 10], fill=CREAM[1], outline=INK)
    d.rectangle([150, 220, 166, 262], fill=(150, 40, 34), outline=INK); d.rectangle([154, 212, 162, 220], fill=INK)  # 소화기
    # 계단(중경): 디딤판 3단 명암
    pts = [(0, 330)] + [p for x, y in STEPS for p in ((x, y), (x, y + 30))] + [(W, STEPS[-1][1] + 30), (W, H), (0, H)]
    d.polygon(pts, fill=STEEL[0], outline=INK)
    for x, y in STEPS: d.rectangle([x - 34, y - 3, x, y], fill=STEEL[2]); d.line([x, y, x, y + 30], fill=INK)
    im = px.dither(im, [0, 400, W, H], INK, 0.25); d = ImageDraw.Draw(im)
    # 병사: 한 칸씩(12fps 스텝) 내려옴, 무릎 굽혀 버팀
    k = min(4, int(seg(ts, 0.0, 4.0) * 4)); sx, sy = STEPS[2 + k][0] - 12, STEPS[2 + k][1]
    wob = 2 * math.sin(ts * 18) if ts % 1.0 < 0.5 else 0
    im = oval_shadow(im, sx, sy + 1, 26, 3, 0.7)
    hip = soldier(im, sx + wob, sy, ph=ts * 3, down=0.8, bend=0.8); d = ImageDraw.Draw(im)
    d.line([STEPS[0][0] - 40, STEPS[0][1] - 70, STEPS[-1][0], STEPS[-1][1] - 70], fill=GOLD[1], width=4)      # 난간
    d.line([STEPS[0][0] - 40, STEPS[0][1] - 72, STEPS[-1][0], STEPS[-1][1] - 72], fill=GOLD[2])
    for x, y in STEPS[::2]: d.rectangle([x - 2, y - 70, x + 2, y], fill=GOLD[0], outline=INK)
    if int(ts * 12) % 6 < 3: d.ellipse([hip[0] + 16, hip[1] - 104, hip[0] + 22, hip[1] - 96], fill=CREAM[2], outline=INK)   # 땀방울
    if 2.8 <= ts < 4.2: leader(d, [hip[0] + 14, hip[1] + 16, 300, 300]); tag(im, (W - 10, 284), "허벅지", anchor="r")
    # 전경: 크게 잘린 난간 기둥 + 벗어 둔 전투화
    d.rectangle([0, 470, 26, H], fill=GOLD[0], outline=INK); d.line([4, 472, 4, H], fill=GOLD[1], width=2)
    d.polygon([(250, H), (260, 560), (300, 556), (330, 580), (340, H)], fill=INK); d.line([262, 564, 298, 560], fill=NIGHT[2])
    return im, hip

def hook(t): return stairs(t)[0]
def ov_hook(o, t):
    ts = step(t); y = int(-8 * (1 - out_back(seg(ts, 0.0, 0.3))))
    if ts < 2.6:
        s = sign(o, [96, 18 + y, 346, 118 + y], "행군 다음날 근육통")
        if ts < 0.8: big(o, (221, 78 + y), "?", CREAM[0], scale=3)
        else: big(o, (221, 78 + y), "하루 뒤", GOLD[1], scale=2)
    else:
        y = int(-150 + 150 * out_back(seg(ts, 2.6, 3.0)))
        s = sign(o, [96, 18 + y, 346, 118 + y], "가장 아픈 때")
        a = 24 + int(48 * seg(ts, 2.8, 3.6)); bx = big(o, (206, 78 + y), f"24~{a}", GOLD[1] if a == 72 else CREAM[0], scale=2)
        text(s, (bx[2] + 3, bx[3] - 14), "시간", INK, px.FB11)

# ---------------- 2) 5.2~10.6초: 근육 단면 — 젖산? ----------------
def fibers(im, t, y0=150, y1=470, n=7, swell=0.0, stripes=True):
    d = ImageDraw.Draw(im); h = (y1 - y0) / n
    for k in range(n):
        a, b = y0 + k * h + 3, y0 + (k + 1) * h - 3 + swell * 3
        d.rounded_rectangle([-20, a, W + 20, b], radius=int(h / 2), fill=MUS[1], outline=INK)
        d.line([0, a + 3, W, a + 3], fill=MUS[2], width=2); d.rectangle([0, b - 5, W, b - 1], fill=MUS[0])
        if stripes:
            for x in range(-10 + (k * 7) % 14, W, 14): d.line([x, a + 6, x, b - 6], fill=MUS[0])
    return im

def lactate(t):
    ts = step(t); im = px.canvas(MUS[0]); im = px.dither(im, [0, 0, W, H], INK, 0.35)
    im = fibers(im, t); d = ImageDraw.Draw(im)
    # 혈관(오른쪽 아래 → 위로 흐름)
    d.rounded_rectangle([290, 100, 340, 520], radius=20, fill=(110, 30, 34), outline=INK); d.line([296, 104, 296, 516], fill=MUS[2], width=2)
    for k in range(8): yy = (520 - (t * 90 + k * 52) % 420); d.ellipse([306, yy, 322, yy + 10], fill=MUS[2], outline=INK)
    # 젖산 알갱이: 8초부터 혈관 쪽으로 빠져나가 사라짐(12fps)
    r = np.random.RandomState(4); go = seg(ts, 8.2, 10.2)
    for i in range(22):
        x0, y0 = r.uniform(20, 270), r.uniform(160, 460); ph = r.uniform(0, 6)
        if go > r.uniform(0.2, 1.0): continue
        x = x0 + (300 - x0) * in_cubic(go) + 4 * math.sin(t * 3 + ph); y = y0 + 3 * math.cos(t * 2 + ph)
        pts = [(x + math.cos(k * math.pi / 3) * 9, y + math.sin(k * math.pi / 3) * 9) for k in range(6)]
        d.polygon(pts, fill=GOLD[1], outline=INK); d.line([x - 4, y - 4, x + 1, y - 6], fill=GOLD[2]); d.point((x + 3, y + 3), fill=GOLD[0])
    if 5.8 <= ts < 8.2: leader(d, [140, 300, 140, 500]); tag(im, (100, 500), "젖산")
    if ts >= 6.4: leader(d, [314, 300, 300, 560]); tag(im, (W - 10, 556), "혈관", anchor="r")
    # 전경: 아래쪽 피부·지방층 단면(크게 잘림)
    d.polygon([(0, H), (0, 520), (W, 500), (W, H)], fill=SKIN[1], outline=INK); d.line([0, 522, W, 502], fill=SKIN[2], width=2)
    d.polygon([(0, H), (0, 540), (W, 524), (W, H)], fill=CREAM[1], outline=INK); im = px.dither(im, [0, 540, W, H], CREAM[0], 0.5)
    return im

def ov_lactate(o, t):
    ts = step(t)
    if ts < 8.0:
        y = int(-150 + 150 * out_back(seg(ts, 5.2, 5.6)))
        s = sign(o, [70, 14 + y, 290, 92 + y], "흔한 이야기"); text(s, (180, 52 + y), "근육통은 젖산 때문?", INK, px.FB11, "mt")
    else:
        y = int(-150 + 150 * out_back(seg(ts, 8.0, 8.4)))
        s = sign(o, [70, 14 + y, 290, 118 + y], "젖산이 정상으로")
        m = int(60 * seg(ts, 8.4, 9.6)); bx = big(o, (170, 78 + y), f"{m}", GOLD[1] if m == 60 else CREAM[0], scale=2)
        text(s, (bx[2] + 3, bx[3] - 14), "분 안", INK, px.FB11)
        chip(o, (14, 130), "운동 후", ramp=STEEL)

# ---------------- 3) 10.6~13.4초: 내리막 행군 ----------------
def downhill(t):
    ts = step(t); im = px.canvas(DAWN[0]); im = px.dither(im, [0, 120, W, 330], DAWN[1], 0.45); im = px.dither(im, [0, 250, W, 330], DAWN[2], 0.25); d = ImageDraw.Draw(im)
    d.ellipse([60, 210, 96, 246], fill=GOLD[2], outline=INK)                        # 해
    for x0, h_, c in ((-40, 120, NIGHT[1]), (120, 90, NIGHT[1]), (240, 140, NIGHT[1])):
        d.polygon([(x0, 340), (x0 + 90, 340 - h_), (x0 + 200, 340)], fill=c, outline=INK); d.line([x0 + 90, 340 - h_, x0 + 140, 340 - h_ * 0.5], fill=NIGHT[2], width=2)
    # 내리막(왼위 → 오른아래)
    gy = lambda x: 360 + 0.42 * x
    d.polygon([(0, gy(0)), (W, gy(W)), (W, H), (0, H)], fill=OLIVE[0], outline=INK); d.line([0, gy(0) + 1, W, gy(W) + 1], fill=OLIVE[2], width=2)
    im = px.dither(im, [0, 400, W, H], INK, 0.3); d = ImageDraw.Draw(im)
    for k in range(8): x = (k * 50 - t * 40) % 400 - 20; d.ellipse([x, gy(x) + 10, x + 12, gy(x) + 16], fill=STEEL[1], outline=INK)  # 자갈(30fps로 흘러감)
    sx = 170; sy = gy(sx)
    im = oval_shadow(im, sx, sy + 2, 30, 4, 0.7)
    hip = soldier(im, sx, sy, ph=ts * 6, down=1.0, bend=0.35); d = ImageDraw.Draw(im)
    # 허벅지 앞 근육 강조: 늘어나는 화살표(12fps로 맥박)
    pul = 1 + 0.15 * (int(ts * 6) % 2)
    if ts >= 11.0:
        ax, ay = hip[0] + 12, hip[1] + 16; L = 14 * pul
        d.line([ax - L, ay - 8, ax + L, ay + 8], fill=GOLD[1], width=3)
        for sgn in (-1, 1): d.polygon([(ax + sgn * L, ay + sgn * 8), (ax + sgn * (L - 7), ay + sgn * 8 - 6), (ax + sgn * (L - 9), ay + sgn * 8 + 3)], fill=GOLD[1], outline=INK)
    # 전경: 크게 잘린 소나무 줄기·풀
    d.rectangle([310, 0, 340, H], fill=NIGHT[0], outline=INK); d.line([316, 0, 316, H], fill=NIGHT[1], width=2)
    d.polygon([(0, H), (0, 560), (40, 520), (70, 580), (110, 540), (140, H)], fill=OLIVE[1], outline=INK); im = px.dither(im, [0, 560, 140, H], OLIVE[0], 0.5); d = ImageDraw.Draw(im)
    if ts >= 11.0: leader(d, [hip[0] + 26, hip[1] + 20, 90, 470]); tag(im, (40, 470), "늘어나며 버팀")
    return im, hip

def ov_downhill(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 10.6, 11.0)))
    s = sign(o, [50, 14 + y, 310, 92 + y], "진짜 원인은 내리막"); text(s, (180, 52 + y), "근육이 늘어나며 힘쓸 때", INK, px.FB11, "mt")

# ---------------- 4) 13.4~20.8초: 근섬유 확대 — 미세 손상 → 고치는 염증 ----------------
TEAR = 15.4
NZ = [(0, 520), (60, 506), (90, 530), (150, 510), (190, 532), (260, 508), (W, 524)]
TEARS = [(96, 236), (210, 300), (150, 384), (262, 412)]
def sarcomere(t):
    ts = step(t); im = px.canvas(MUS[0]); im = px.dither(im, [0, 0, W, H], INK, 0.4); d = ImageDraw.Draw(im)
    st = in_out(seg(ts, 13.6, TEAR)) * (1 - 0.3 * seg(ts, TEAR, TEAR + 0.2)); swell = seg(ts, 17.2, 19.6)
    y0, y1 = 180 - 14 * swell, 470 + 14 * swell
    d.line([(-10, 150), (120, 128), (240, 150), (W + 10, 134)], fill=INK, width=12); d.line([(-10, 150), (120, 128), (240, 150), (W + 10, 134)], fill=(110, 30, 34), width=8)  # 모세혈관
    for k in range(5): x = (k * 80 + t * 50) % 400 - 20; y = 150 - 22 * math.sin(x / 120 * math.pi) * (x < 240) - 8 * (x >= 240); d.ellipse([x - 5, y - 3, x + 5, y + 3], fill=MUS[2], outline=INK); d.point((x - 2, y - 1), fill=STEEL[2])
    d.rounded_rectangle([-20, y0, W + 20, y1], radius=40, fill=MUS[1], outline=INK); d.rectangle([-20, y0 + 4, W + 20, y0 + 8], fill=MUS[2])
    d.line([0, y0 + 1, W, y0 + 1], fill=CREAM[0]); d.line([0, y1 - 1, W, y1 - 1], fill=CREAM[0])            # 막(근섬유를 싼 얇은 막)
    for x in range(8, W, 46): d.line([x, y0 + 1, x + 6, y0 + 1], fill=CREAM[2])
    im = px.dither(im, [0, y1 - 30, W, y1], MUS[0], 0.5); d = ImageDraw.Draw(im)
    gap = 60 * (1 + 0.25 * st)
    for k in range(-1, 8):                                                           # Z선(굵은 세로) + 진한 띠
        x = 20 + k * gap
        for j in range(4):
            yy0, yy1 = y0 + 12 + j * (y1 - y0 - 24) / 4, y0 + 8 + (j + 1) * (y1 - y0 - 24) / 4
            d.rectangle([x + gap * 0.3, yy0, x + gap * 0.7, yy1], fill=MUS[0])
            d.line([x + gap * 0.3 + 1, yy0, x + gap * 0.3 + 1, yy1], fill=MUS[2])
        d.line([x, y0 + 8, x, y1 - 8], fill=INK, width=3)
    for j in range(1, 4):
        yy = y0 + 10 + j * (y1 - y0 - 24) / 4; d.line([0, yy, W, yy], fill=INK); d.line([0, yy + 1, W, yy + 1], fill=MUS[2])
    if ts >= TEAR:                                                                   # 미세 손상: 지그재그 금
        for i, (x, y) in enumerate(TEARS):
            g = out_back(seg(ts, TEAR + i * 0.08, TEAR + i * 0.08 + 0.2), 2.4)
            pts = [(x + (6 if k % 2 else -6) * g, y - 24 * g + k * 12 * g) for k in range(5)]
            d.line(pts, fill=GOLD[2], width=3); d.line([(p[0] + 2, p[1]) for p in pts], fill=INK)
    d.line(NZ, fill=INK, width=5); d.line(NZ, fill=GOLD[0], width=3)                       # 감각 신경(평소엔 어두움)
    for x, y in NZ[1:-1]: d.rectangle([x - 2, y - 2, x + 2, y + 2], fill=GOLD[1], outline=INK)
    if TEAR <= t < TEAR + 0.15:
        for x, y in TEARS: star(d, x, y, 18)
    if ts >= 17.0:                                                                   # 고치러 오는 세포 + 통증 신호
        for i, (x, y) in enumerate(TEARS):
            u = out_cubic(seg(ts, 17.0 + i * 0.2, 18.2 + i * 0.2)); cx, cy = x + (1 - u) * 260, y + (1 - u) * (120 if i % 2 else -120)
            d.ellipse([cx - 13, cy - 11, cx + 13, cy + 11], fill=CREAM[1], outline=INK); d.chord([cx - 13, cy - 11, cx + 13, cy + 11], 20, 160, fill=CREAM[0]); d.ellipse([cx - 4, cy - 5, cx + 4, cy + 3], fill=(110, 60, 120), outline=INK)
        if ts >= 18.6:
            ph = int(ts * 12) % 4; d.line(NZ, fill=GOLD[1] if ph < 2 else GOLD[0], width=3)
            for x, y in TEARS[:2]: dotted(d, [(x, y + 20), (x, 510)], 1.0, c=GOLD[1], on=3, off=3, phase=t * 40)
    # 라벨
    if 13.8 <= ts < TEAR: leader(d, [20 + gap, y0 + 20, 60, 140]); tag(im, (16, 124), "근섬유 마디")
    if ts >= TEAR + 0.4 and ts < 17.0: leader(d, [TEARS[1][0] + 8, TEARS[1][1], 300, 140]); tag(im, (W - 10, 124), "미세 손상", anchor="r")
    if ts >= 17.6: leader(d, [TEARS[0][0], TEARS[0][1] - 14, 70, 140]); tag(im, (16, 124), "고치는 세포")
    if ts >= 18.8: leader(d, [260, 508, 300, 560]); tag(im, (W - 10, 556), "통증 신호", anchor="r")
    # 전경: 위아래로 크게 잘린 이웃 근섬유
    d.rounded_rectangle([-40, -40, W + 40, 120 - 14 * swell], radius=40, fill=MUS[0], outline=INK); d.line([0, 116 - 14 * swell, W, 116 - 14 * swell], fill=MUS[1], width=2)
    d.rounded_rectangle([-40, 540 + 10 * swell, W + 40, H + 40], radius=40, fill=MUS[0], outline=INK); d.line([0, 544 + 10 * swell, W, 544 + 10 * swell], fill=MUS[1], width=2)
    return im

def ov_sarc(o, t):
    ts = step(t)
    if ts < 17.0:
        y = int(-150 + 150 * out_back(seg(ts, 13.4, 13.8)))
        s = sign(o, [60, 14 + y, 300, 92 + y], "근섬유를 확대하면"); text(s, (180, 52 + y), "늘어나며 생긴 작은 상처", INK, px.FB11, "mt")
    else:
        y = int(-150 + 150 * out_back(seg(ts, 17.0, 17.4)))
        s = sign(o, [60, 14 + y, 300, 92 + y], "그다음"); text(s, (180, 52 + y), "고치는 염증 반응 → 통증", INK, px.FB11, "mt")

# ---------------- 5) 20.8~25초: 그래프 — 젖산은 금방, 근육통은 늦게 ----------------
def graph(t):
    ts = step(t); im = px.canvas(WALL[1]); im = px.dither(im, [0, 0, W, 140], WALL[0], 0.5); d = ImageDraw.Draw(im)
    for y in range(160, 600, 40): d.line([0, y, W, y], fill=WALL[0])
    gx0, gy0, gx1, gy1 = 30, 140, 330, 450
    d.rectangle([gx0 - 8 + 4, gy0 - 8 + 4, gx1 + 8 + 4, gy1 + 8 + 4], fill=INK); panel(d, [gx0 - 8, gy0 - 8, gx1 + 8, gy1 + 8], STEEL, bevel=2)
    d.rectangle([gx0, gy0, gx1, gy1], fill=(34, 52, 40), outline=INK)                   # 칠판
    ax0, ay = gx0 + 20, gy1 - 40; aw = gx1 - gx0 - 40
    d.line([ax0, ay, ax0 + aw, ay], fill=CREAM[1], width=2); d.line([ax0, ay, ax0, gy0 + 20], fill=CREAM[1], width=2)
    hx = lambda h: ax0 + aw * h / 96.0
    for h, lb in ((0, "운동"), (24, "1일"), (48, "2일"), (72, "3일")):
        d.line([hx(h), ay, hx(h), ay + 5], fill=CREAM[1]); text(d, (hx(h), ay + 8), lb, CREAM[1], px.FB11, "mt")
    im = px.dither(im, [hx(24), gy0 + 20, hx(72), ay], GOLD[0], 0.25 * seg(ts, 22.6, 23.2)); d = ImageDraw.Draw(im)
    u = seg(ts, 21.2, 23.0)
    # 젖산 곡선(1시간 안에 바닥) — 운동 직후만
    lac = [(hx(h), ay - 200 * max(0.0, 1 - h / 1.0) - 2) for h in np.linspace(0, 96, 97)]
    pain = [(hx(h), ay - 190 * (h / 36) ** 2 * math.exp(2 * (1 - h / 36)) / 1.0 * 0.92 - 2) for h in np.linspace(0, 96, 97)]
    dotted(d, lac, 1.0 if u > 0 else 0, c=CREAM[2], on=2, off=2)
    n = int(1 + 96 * u); d.line(pain[:max(2, n)], fill=GOLD[1], width=3)
    if u > 0: x, y = pain[min(96, n - 1)]; d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=GOLD[2], outline=INK)
    if ts >= 21.4: leader(d, [hx(1) + 2, ay - 160, 110, 200]); tag(im, (96, 186), "젖산")
    if ts >= 22.8: leader(d, [hx(40), ay - 186, 250, 176]); tag(im, (W - 40, 162), "근육통", anchor="r")
    # 소품: 분필 받침·지우개·탁상 달력
    d.rectangle([gx0, gy1 + 8, gx1, gy1 + 14], fill=STEEL[1], outline=INK); d.rectangle([60, gy1 + 2, 96, gy1 + 8], fill=CREAM[0], outline=INK); d.rectangle([110, gy1 + 4, 140, gy1 + 8], fill=CREAM[2], outline=INK)
    # 전경: 책상 + 수통 + 접힌 지도
    d.polygon([(0, 500), (W, 490), (W, H), (0, H)], fill=OLIVE[0], outline=INK); d.line([0, 501, W, 491], fill=OLIVE[1], width=2); im = px.dither(im, [0, 520, W, H], INK, 0.35); d = ImageDraw.Draw(im)
    d.rounded_rectangle([40, 440, 86, 520], radius=10, fill=OLIVE[1], outline=INK); d.line([48, 450, 48, 512], fill=OLIVE[2], width=2); d.rectangle([54, 430, 72, 442], fill=INK)
    panel(d, [230, 500, 330, 540], CREAM, bevel=1); d.line([262, 500, 262, 540], fill=CREAM[0]); d.line([296, 500, 296, 540], fill=CREAM[0])
    return im

def ov_graph(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 20.8, 21.2)))
    s = sign(o, [60, 14 + y, 300, 92 + y], "그래서 늦게 아프다"); text(s, (180, 52 + y), "정점은 24~72시간 사이", INK, px.FB11, "mt")

# ---------------- 6) 25~29.6초: 반복 효과 ----------------
def repeat(t):
    ts = step(t); im = px.canvas(WALL[1]); im = px.dither(im, [0, 0, W, 140], WALL[0], 0.5); d = ImageDraw.Draw(im)
    for y in range(160, 600, 40): d.line([0, y, W, y], fill=WALL[0])
    d.rectangle([0, 470, W, H], fill=STEEL[0]); d.line([0, 470, W, 470], fill=STEEL[2]); im = px.dither(im, [0, 470, W, 520], WALL[0], 0.5); d = ImageDraw.Draw(im)
    for k, (cx, lab, lv, t0) in enumerate(((100, "첫 행군", 0.92, 25.6), (260, "두 번째", 0.45, 26.8))):
        im = oval_shadow(im, cx, 462, 64, 6, 0.6); d = ImageDraw.Draw(im)
        panel(d, [cx - 50, 150, cx + 50, 460], STEEL, bevel=2); d.rectangle([cx - 30, 170, cx + 30, 440], fill=INK)
        for j in range(9): d.line([cx + 32, 180 + j * 30, cx + 40, 180 + j * 30], fill=CREAM[0])
        v = lv * out_back(seg(ts, t0, t0 + 0.8)); top = min(432, 440 - 260 * v)
        d.rectangle([cx - 26, top, cx + 26, 436], fill=MUS[1]); d.line([cx - 24, top + 2, cx + 24, top + 2], fill=MUS[2], width=2); d.rectangle([cx + 18, top, cx + 26, 436], fill=MUS[0])
        tag(im, (cx - 40, 120), lab, ramp=CREAM if k == 0 else (GOLD[0], GOLD[1], GOLD[2]))
    if ts >= 27.6: chip(im, (180, 300), "덜 아프다", anchor="m")
    # 소품: 배낭 2개·전투화·방탄모 선반
    for x in (24, 300): d.rounded_rectangle([x, 500, x + 50, 570], radius=8, fill=OLIVE[1], outline=INK); d.line([x + 6, 506, x + 6, 564], fill=OLIVE[2], width=2); d.rectangle([x + 10, 520, x + 40, 534], fill=OLIVE[0], outline=INK)
    d.rectangle([150, 70, 210, 76], fill=STEEL[1], outline=INK); d.chord([156, 44, 204, 90], 180, 360, fill=OLIVE[1], outline=INK)
    d.polygon([(130, H), (140, 560), (180, 556), (210, 580), (220, H)], fill=INK); d.line([142, 564, 178, 560], fill=NIGHT[2])
    return im

def ov_repeat(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 25.0, 25.4)))
    s = sign(o, [70, 14 + y, 290, 92 + y], "반복 효과"); text(s, (180, 52 + y), "근육이 금방 적응한다", INK, px.FB11, "mt")

# ---------------- 7) 29.6~34초: 아침 연병장, 가볍게 걷기 ----------------
def yard(t):
    ts = step(t); im = px.canvas(DAWN[0]); im = px.dither(im, [0, 140, W, 380], DAWN[1], 0.45); im = px.dither(im, [0, 300, W, 380], DAWN[2], 0.3); d = ImageDraw.Draw(im)
    d.ellipse([250, 250, 290, 290], fill=GOLD[2], outline=INK)
    for x in range(-20, W, 110):                                                     # 생활관 건물
        panel(d, [x, 300, x + 96, 380], WALL, bevel=1)
        for k in range(4): d.rectangle([x + 8 + k * 22, 320, x + 20 + k * 22, 334], fill=GOLD[1] if (x + k) % 3 else WALL[0], outline=INK)
    d.rectangle([0, 380, W, H], fill=WALL[2]); d.line([0, 380, W, 380], fill=DAWN[2]); im = px.dither(im, [0, 380, W, 440], WALL[1], 0.5); d = ImageDraw.Draw(im)
    for k in range(6): x = (k * 70 - t * 30) % 420 - 30; d.line([x, 460 + k * 18, x + 20, 460 + k * 18], fill=DAWN[2])   # 운동장 흙결
    sx = 170 + 30 * math.sin(ts * 0.5); im = oval_shadow(im, sx, 500, 30, 4, 0.7)
    soldier(im, sx, 498, ph=ts * 5, down=0.0, bend=0.0); d = ImageDraw.Draw(im)
    # 전경: 철봉·크게 잘린 나무
    d.rectangle([20, 420, 28, H], fill=STEEL[1], outline=INK); d.rectangle([96, 420, 104, H], fill=STEEL[1], outline=INK); d.line([20, 424, 104, 424], fill=STEEL[2], width=3)
    d.rectangle([320, 0, 352, H], fill=NIGHT[0], outline=INK); d.line([326, 0, 326, H], fill=NIGHT[1], width=2)
    return im

def ov_end(o, t):
    ts = step(t); u = out_back(seg(ts, 29.6, 30.1)); yy = int(18 - 140 * (1 - u))
    s = sign(o, [6, yy, 354, yy + 104], "같은 운동, 다른 시계")
    text(s, (88, yy + 30), "젖산", INK, px.FB11, "mt"); text(s, (268, yy + 30), "근육통 정점", INK, px.FB11, "mt")
    big(o, (88, yy + 70), "1시간", CREAM[0], scale=2); big(o, (268, yy + 70), "1~3일", GOLD[1], scale=2)
    if ts >= 30.6: chip(o, (14, yy + 116), "가벼운 걷기는 회복에 도움", ramp=STEEL)

# ---------------- 타임라인 ----------------
CAPS = [(0, 2.6, "행군 끝, 근육통은 왜 하루 뒤에 올까?", "하루 뒤"), (2.6, 5.2, "가장 아픈 때는 보통 24~72시간 뒤", "24~72시간"),
        (5.2, 8.0, "흔히 젖산 때문이라고들 하지만", "젖산"), (8.0, 10.6, "젖산은 운동 후 1시간 안에 정상으로", "1시간"),
        (10.6, 13.4, "진짜 원인은 근육이 늘어나며 버틸 때", "늘어나며"), (13.4, 17.0, "근섬유에 아주 작은 손상이 생긴다", "작은 손상"),
        (17.0, 20.8, "고치는 염증 반응이 통증을 만든다", "염증"), (20.8, 25.0, "그래서 근육통은 늦게, 1~3일 사이 정점", "1~3일"),
        (25.0, 29.6, "같은 행군을 또 하면 덜 아프다", "덜 아프다"), (29.6, T, "행군 며칠째가 제일 아팠나요?", "며칠째")]
SHAKES = [(TEAR, 3), (27.6, 2)]
SFX = [(0.0, "pop_low"), (0.0, "clank")] + [(k * 1.0, "pop_8bit") for k in range(1, 5)] + [(0.8, "coin_get"), (2.6, "pop_low")] + [(2.8 + i * 0.1, "tick") for i in range(8)] + [(3.6, "lock_beep"), (4.2, "whoosh_rise"),
       (5.2, "pop_low"), (5.8, "blip"), (6.4, "blip_soft"), (8.0, "pop_low")] + [(8.4 + i * 0.1, "tick") for i in range(12)] + [(9.6, "lock_beep"), (10.6, "whoosh_soft"), (11.0, "blip"),
       (13.4, "pop_low"), (13.8, "blip_soft"), (TEAR, "hit_crunch"), (TEAR + 0.02, "zap"), (17.0, "pop_low"), (17.6, "pop_8bit"), (18.8, "buzz_down"), (20.8, "pop_low"), (21.4, "blip"), (22.8, "blip"),
       (25.0, "pop_low"), (25.6, "whoosh_rise"), (26.8, "whoosh_soft"), (27.6, "coin_get"), (29.6, "pop_low"), (30.1, "jingle_up")]
SILENT = [(TEAR - 0.2, TEAR)]

ZIN = (4.2, 5.2)
_HIP = stairs(4.2)[1]; THIGH = (_HIP[0] + 14, _HIP[1] + 14)
ZIN2 = (12.4, 13.4)
_HIP2 = downhill(12.4)[1]; THIGH2 = (_HIP2[0] + 20, _HIP2[1] + 14)
def scene_at(t):
    if t < ZIN[0]:
        z = 1.2 + 0.1 * in_out(seg(t, 0, ZIN[0])); return hook(t), 150 + 60 * seg(t, 0, 4.0), 330, z, ov_hook
    if t < ZIN[1]:  # 허벅지 속으로 파고듦(연속 줌 → 근육 단면)
        u = in_cubic(seg(t, ZIN[0], ZIN[1])); return hook(t), 210 + (THIGH[0] - 210) * u, 330 + (THIGH[1] - 330) * u, 1.3 + 4.0 * u, ov_hook
    if t < 10.6:
        z = 1.0 + 0.5 * (1 - out_cubic(seg(t, ZIN[1], ZIN[1] + 0.8))) + 0.06 * in_out(seg(t, 8.0, 10.6)); return lactate(t), 180, 330, z, ov_lactate
    if t < ZIN2[0]:
        z = 1.3 - 0.06 * out_cubic(seg(t, 10.6, 11.4)); return downhill(t)[0], 170, 380, z, ov_downhill
    if t < ZIN2[1]:  # 허벅지 근육 속 근섬유로 다시 파고듦
        u = in_cubic(seg(t, ZIN2[0], ZIN2[1])); return downhill(t)[0], 170 + (THIGH2[0] - 170) * u, 380 + (THIGH2[1] - 380) * u, 1.24 + 4.0 * u, ov_downhill
    if t < 20.8:
        z = 1.0 + 0.5 * (1 - out_cubic(seg(t, 13.4, 14.2))) + 0.08 * in_out(seg(t, 14.4, TEAR)) - 0.08 * out_cubic(seg(t, TEAR, 16.2)); return sarcomere(t), 180, 330, z, ov_sarc
    if t < 25.0:
        z = 1.04 - 0.04 * out_cubic(seg(t, 20.8, 21.6)); return graph(t), 180, 320, z, ov_graph
    if t < 29.6:
        z = 1.04 - 0.04 * out_cubic(seg(t, 25.0, 25.8)); return repeat(t), 180, 320, z, ov_repeat
    z = 1.0 + 0.05 * in_out(seg(t, 29.6, T)); return yard(t), 180, 400, z, ov_end

def overlay(out, t, fn):
    h = Image.new("RGB", (W, H), (255, 0, 255)); fn(h, t)
    key = (np.asarray(h) == (255, 0, 255)).all(-1); O = np.asarray(out).copy(); U = np.asarray(px.up(h))
    K = np.repeat(np.repeat(~key, S, 0), S, 1); O[K] = U[K]; return Image.fromarray(O)

BOUNDS = [(5.0, 5.2), (10.3, 10.6), (13.2, 13.4), (20.5, 20.8), (24.7, 25.0), (29.3, 29.6)]
def frame(t):
    im, cx, cy, z, ov = scene_at(t); out = px.cam(im, cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: nim, ncx, ncy, nz, _ = scene_at(b + 0.001); out = px.dissolve(out, px.cam(nim, ncx, ncy, nz), seg(t, a, b))
    out = px.shake(out, t, SHAKES); out = overlay(out, t, ov); return px.hud(out, t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD114", SFX, SILENT, only=[0, 2, 3.5, 4.8, 5, 7, 9.5, 11.5, 13, 14.5, 15.6, 19, 23.5, 28, 31, 33.9])
    else: px.render_video(frame, T, OUT, "MD114", SFX, SILENT, bgm="daily2"); print("done")
