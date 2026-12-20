"""MD117 정전협정은 어떻게 맺어졌나 (그날의 기록, 픽셀 v2, 35초) → out/MD117/MD117.mp4 + contact.png
사용: python mil/px_md117.py [--preview]
흐름: 0초 밤 능선과 참호, 멀리 번쩍이는 포성 + 간판(2년 17일) → 상황판 지도: 1951.7.10 개성 → 그해 10월 판문점
→ 회담장 안: 본회의 카운터 159차, 가장 오래 맞선 쟁점 '포로 송환' → 협정문으로 줌인(단면): 송환 조항 → 영어·한국어·중국어 세 언어
→ 서명장 벽시계 오전 10시 → 시곗바늘이 12시간을 돌아 밤 10시(충격 전 0.2초 무음) → 조용해진 능선 → 새벽 추모 + 대비 한 줄.
그날의 기록이라 게임 효과음·점수 연출 없음, 차분한 배경음. 사람은 표식 없는 실루엣, 깃발·부대 상징은 그리지 않는다. 지도는 개략.
사실: 한국민족문화대백과(정전협정)·국가기록원(이달의 기록 2007-07)·미 국립문서기록관리청(NARA Prologue 2003·Milestone Documents)·
뉴스토마토(2023-07-27)·위키백과(Korean Armistice Agreement) 중 2곳 이상 일치한 것만. 카메라·불빛 30fps, 물체 12fps 스텝.
간판·칩은 카메라 뒤 고정층(overlay)에 그린다."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px
from px import (W, H, S, INK, NIGHT, STEEL, CREAM, GOLD, OLIVE, panel, screw, text, big, sign, tag, leader,
                seg, out_back, in_out, out_cubic, in_cubic, step, clamp, chip, dotted, star, oval_shadow, sprite)
FPS, T = 30, 35.0
OUT = "out/MD117"
SKY = (INK, (16, 20, 32), (32, 38, 56))             # 밤하늘
HILL = ((20, 24, 22), (36, 42, 36), (58, 66, 54))   # 능선
EARTH = ((40, 30, 22), (70, 54, 38), (104, 84, 60)) # 흙·모래주머니·나무
PAPER = ((120, 112, 86), (170, 160, 124), (206, 196, 160))  # 지도·협정문 종이
CLOTH = ((22, 40, 34), (38, 66, 54), (62, 96, 78))  # 회담 탁자 천
_YS, _XS = np.mgrid[0:H, 0:W]

def paste(im, spr, x, y): im.paste(spr, (int(x), int(y)), spr); return im

# ---------------- 1) 밤 능선 + 참호 (0~5.4초, 26~29.4초) ----------------
RIDGE_B = [(0, 250), (40, 214), (90, 232), (140, 198), (200, 224), (250, 192), (300, 218), (360, 202), (360, 330), (0, 330)]
RIDGE_M = [(0, 300), (60, 272), (120, 294), (180, 264), (240, 292), (300, 268), (360, 288), (360, 380), (0, 380)]
FLASH = [(48, 222, 0.3), (150, 204, 0.9), (262, 198, 1.5), (320, 214, 0.6), (96, 230, 2.1), (210, 224, 1.2), (40, 282, 2.6), (300, 276, 1.8)]
SANDBAG = sprite(50, 26, [(("e", (0, 0, 48, 24)), EARTH)], sh=4)
SOLDIER = sprite(150, 230, [(("e", (40, 0, 120, 56)), (INK, HILL[1], HILL[2])), ([(8, 230), (20, 80), (60, 52), (110, 52), (146, 86), (150, 230)], (INK, HILL[0], HILL[1]))], sh=6)

def ridge(t, quiet=False):
    im = px.canvas(SKY[1]); im = px.dither(im, [0, 0, W, 120], SKY[0], 0.5); im = px.dither(im, [0, 150, W, 260], SKY[2], 0.3)
    d = ImageDraw.Draw(im); r_ = np.random.RandomState(3)
    for _ in range(60): d.point((r_.randint(0, W), r_.randint(0, 180)), fill=CREAM[0] if quiet else SKY[2])
    if quiet: d.ellipse([280, 46, 306, 72], fill=CREAM[1], outline=INK); d.chord([280, 46, 306, 72], 300, 120, fill=CREAM[2])
    d.polygon(RIDGE_B, fill=HILL[0], outline=INK); d.line(RIDGE_B[:8], fill=HILL[1])
    # 멀리 포성: 능선 너머 번쩍(30fps), 조용해지면 없음
    if not quiet:
        for k, (x, y, ph) in enumerate(FLASH):
            u = (t + ph) % 2.7
            if u < 0.25:
                rr = 30 + 30 * (u / 0.25); im = px.dither_mask(im, ((_XS - x) ** 2 + ((_YS - y) * 1.6) ** 2 < rr * rr) & (_YS < y + 4), GOLD[0], 0.5 * (1 - u / 0.25))
                d = ImageDraw.Draw(im); star(d, x, y - 4, 4 + int(6 * (1 - u / 0.25)), (GOLD[0], GOLD[1], GOLD[2]))
        d.polygon(RIDGE_B, outline=INK)
    d.polygon(RIDGE_M, fill=HILL[1], outline=INK); d.line(RIDGE_M[:7], fill=HILL[2])
    im = px.dither(im, [0, 300, W, 380], HILL[0], 0.3); d = ImageDraw.Draw(im)
    d.rectangle([0, 370, W, H], fill=EARTH[0]); im = px.dither(im, [0, 370, W, 430], HILL[1], 0.5); d = ImageDraw.Draw(im)
    # 중경 소품: 철조망 말뚝 줄 + 나무 탄약 상자 + 야전 전화기
    for k in range(8):
        x = 20 + k * 46; d.rectangle([x, 400, x + 4, 446], fill=EARTH[1], outline=INK)
        if k < 7: d.line([x + 4, 410, x + 46, 412], fill=STEEL[1]); d.line([x + 4, 428, x + 46, 426], fill=STEEL[1])
    box = sprite(70, 40, [(("r", (0, 6, 68, 38)), EARTH), (("r", (0, 0, 68, 10)), (EARTH[0], EARTH[2], PAPER[1]))], sh=4)
    im = oval_shadow(im, 262, 494, 44, 6, 0.6); im = paste(im, box, 228, 458)
    tel = sprite(36, 26, [(("r", (2, 8, 34, 25)), (INK, OLIVE[0], OLIVE[1])), (("e", (4, 0, 32, 12)), STEEL)], sh=3)
    im = oval_shadow(im, 254, 458, 18, 3, 0.6); im = paste(im, tel, 238, 436); d = ImageDraw.Draw(im)
    d.line([240, 446, 210, 470, 160, 470], fill=INK, width=2)
    # 전경: 모래주머니 벽 + 크게 잘린 병사 뒷모습(표식 없음)
    for row in range(3):
        for k in range(-1, 9): im = paste(im, SANDBAG, k * 46 + (row % 2) * 23, 520 + row * 22)
    im = paste(im, SOLDIER, -30, 380)
    return im

def hook(t): return ridge(t)

def ov_hook(o, t):
    ts = step(t); y = int(-6 * (1 - out_back(seg(ts, 0.0, 0.3))))
    s = sign(o, [70, 14 + y, 290, 120 + y], "총성을 멈추기까지")
    if ts < 0.4: big(o, (180, 80 + y), "?", CREAM[0], scale=3)
    elif ts < 1.4:
        n = int(1 + 16 * out_cubic(seg(ts, 0.4, 1.4))); big(o, (180, 80 + y), f"2년 {n}일", CREAM[0], scale=2)
    else: big(o, (180, 80 + y), "2년 17일", GOLD[1], scale=2)
    if ts >= 2.6: chip(o, (W - 14, 130), "1951. 7. 10  개성", ramp=STEEL, anchor="r")

# ---------------- 2) 상황판 지도: 개성 → 판문점 (5.4~8.2초) ----------------
KAE, PAN, MUN, SEO = (110, 250), (176, 300), (236, 344), (258, 470)
def board_bg():
    im = px.canvas(NIGHT[0]); im = px.dither(im, [0, 0, W, H], NIGHT[1], 0.4); d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 18, 150, 342, 560
    d.rectangle([x0 + 5, y0 + 6, x1 + 5, y1 + 6], fill=INK); panel(d, [x0 - 6, y0 - 6, x1 + 6, y1 + 6], (INK, EARTH[1], EARTH[2]), bevel=2)
    panel(d, [x0, y0, x1, y1], PAPER, bevel=2)
    for sx, sy in ((x0 + 4, y0 + 4), (x1 - 4, y0 + 4), (x0 + 4, y1 - 4), (x1 - 4, y1 - 4)): screw(d, sx, sy)
    # 서해(왼쪽 아래)·임진강·한강(개략)
    d.polygon([(x0 + 2, 380), (70, 392), (110, 430), (150, 470), (170, 520), (x0 + 2 + 150, y1 - 2), (x0 + 2, y1 - 2)], fill=PAPER[0])
    im = px.dither(im, [x0 + 2, 380, 180, y1 - 2], PAPER[1], 0.12); d = ImageDraw.Draw(im)
    river = [(310, 170), (280, 230), (250, 280), (214, 318), (176, 330), (140, 360), (110, 400)]
    d.line(river, fill=(70, 96, 104), width=5); d.line(river, fill=(110, 140, 146), width=1)
    d.line([(342, 430), (290, 440), (230, 452), (170, 470), (150, 470)], fill=(70, 96, 104), width=5)
    for cx, cy, n in ((80, 200, 3), (300, 330, 4), (200, 200, 3), (320, 520, 3)):  # 산 등고선
        for k in range(n): rx, ry = 12 + k * 10, 8 + k * 7; d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=OLIVE[0] if k % 2 else OLIVE[1])
    for (x, y), nm, an in ((KAE, "개성", "rm"), (MUN, "문산", "lm"), (SEO, "서울", "lm")):
        d.rectangle([x - 4, y - 4, x + 4, y + 4], fill=EARTH[1], outline=INK); text(d, (x - 8 if an == "rm" else x + 8, y), nm, INK, px.FB11, an)
    d.polygon([(318, 170), (324, 158), (330, 170)], fill=INK); text(d, (324, 172), "N", INK, px.F11, "mt")
    return im
BOARD = board_bg()

def pin(d, x, y, c=GOLD):
    d.line([x, y, x, y - 18], fill=INK, width=2); d.ellipse([x - 7, y - 28, x + 7, y - 14], fill=c[1], outline=INK); d.point((x - 3, y - 24), fill=c[2])

def mapscene(t):
    im = BOARD.copy(); d = ImageDraw.Draw(im); ts = step(t)
    u = in_out(seg(ts, 6.4, 7.6)); x, y = KAE[0] + (PAN[0] - KAE[0]) * u, KAE[1] + (PAN[1] - KAE[1]) * u
    dotted(d, [KAE, PAN], u=u, c=GOLD[0])
    if ts >= 7.6:  # 판문점 점이 박히는 순간 (squash 2프레임)
        sq = 0.5 if ts < 7.6 + 2 / 12 else 1.0; d.ellipse([PAN[0] - 7, PAN[1] - 7 * sq, PAN[0] + 7, PAN[1] + 7 * sq], fill=GOLD[1], outline=INK)
        leader(d, [PAN[0] + 6, PAN[1] + 4, 240, 250]); tag(im, (338, 236), "판문점", anchor="r"); d = ImageDraw.Draw(im)
    pin(d, x, y)
    # 전경: 탁자 끝 + 자 + 연필(크게 잘림)
    d.polygon([(0, H), (0, 590), (W, 574), (W, H)], fill=EARTH[1], outline=INK); d.line([0, 592, W, 576], fill=EARTH[2], width=2)
    d.polygon([(20, 610), (250, 596), (252, 606), (22, 620)], fill=PAPER[2], outline=INK)
    for k in range(12): d.line([30 + k * 18, 609 - k, 30 + k * 18, 614 - k], fill=INK)
    d.polygon([(270, 620), (350, 590), (354, 598), (274, 628)], fill=GOLD[1], outline=INK); d.polygon([(262, 626), (270, 620), (274, 628)], fill=CREAM[2], outline=INK)
    return im

def ov_map(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 5.4, 5.8)))
    s = sign(o, [70, 14 + y, 290, 120 + y], "회담장이 옮겨 갔다")
    big(o, (180, 80 + y), "1951. 10", GOLD[1] if ts >= 7.6 else CREAM[0], scale=2)

# ---------------- 3) 회담장 안 (8.2~14초) ----------------
TBL = (40, 330, 320, 400)
def chair_row(im, y, n, x0, gap, back=True):
    ch = sprite(30, 46, [(("r", (2, 0, 27, 30)), EARTH), (("r", (0, 26, 29, 34)), EARTH), (("r", (2, 34, 6, 45)), (INK, EARTH[0], EARTH[1])), (("r", (23, 34, 27, 45)), (INK, EARTH[0], EARTH[1]))], sh=3)
    for k in range(n): im = paste(im, ch, x0 + k * gap, y)
    return im

def figure(im, x, y, writing=False, t=0.0):
    """앉은 사람 실루엣(표식 없음)"""
    arm = int(2 * math.sin(t * 12)) if writing else 0
    sp = sprite(60, 80, [(("e", (18, 0, 42, 26)), (INK, NIGHT[2], STEEL[1])), ([(4, 80), (8, 36), (20, 26), (40, 26), (52, 36), (56, 80)], (INK, NIGHT[1], NIGHT[2]))], sh=4)
    im = paste(im, sp, x - 30, y - 80); d = ImageDraw.Draw(im)
    d.line([x + 14, y - 40, x + 30 + arm, y - 12], fill=NIGHT[2], width=5); d.line([x + 14, y - 40, x + 30 + arm, y - 12], fill=INK, width=1)
    if writing: d.line([x + 30 + arm, y - 12, x + 36 + arm, y - 20], fill=GOLD[1], width=2)
    return im

def docs(d, x, y, n=4):
    for k in range(n): d.rectangle([x - k, y - k * 3, x + 34 - k, y + 22 - k * 3], fill=PAPER[2 - (k % 2)], outline=INK)
    for k in range(3): d.line([x + 6 - n, y + 6 + k * 4 - n * 3, x + 28 - n, y + 6 + k * 4 - n * 3], fill=PAPER[0])

DOC = (172, 352)   # 줌인 목표: 탁자 가운데 서류 더미
def hall(t, ts, clock_h=None, sky_day=0.0, writers=False):
    im = px.canvas(NIGHT[0]); d = ImageDraw.Draw(im)
    # 벽(나무 판자) + 창 2개 + 벽시계
    d.rectangle([0, 0, W, 330], fill=EARTH[0])
    for x in range(0, W, 30): d.line([x, 0, x, 330], fill=INK); d.line([x + 1, 0, x + 1, 330], fill=EARTH[1])
    for wx in (24, 256):
        d.rectangle([wx, 120, wx + 80, 230], fill=SKY[1] if sky_day < 0.5 else CREAM[0], outline=INK)
        im = px.dither(im, [wx + 2, 122, wx + 78, 228], CREAM[1] if sky_day > 0 else SKY[2], 0.3 + 0.4 * sky_day * (1 - abs(sky_day - 0.5)))
        d = ImageDraw.Draw(im); d.line([wx + 40, 120, wx + 40, 230], fill=EARTH[1], width=3); d.line([wx, 175, wx + 80, 175], fill=EARTH[1], width=3)
        d.rectangle([wx, 120, wx + 80, 230], outline=INK)
    im = px.dither(im, [0, 250, W, 330], NIGHT[0], 0.35); d = ImageDraw.Draw(im)
    # 천장 전등 2개(30fps 미세 흔들림) + 빛 디더
    for lx in (110, 250):
        sw = 2 * math.sin(t * 1.6 + lx); d.line([lx, 0, lx + sw, 40], fill=INK, width=2)
        d.chord([lx - 18 + sw, 36, lx + 18 + sw, 60], 180, 360, fill=STEEL[1], outline=INK); d.rectangle([lx - 5 + sw, 48, lx + 5 + sw, 54], fill=GOLD[2])
        im = px.dither_mask(im, ((_XS - lx) ** 2 / 2.4 + (_YS - 60) ** 2 < 90 ** 2) & (_YS > 60) & (_YS < 330), GOLD[0], 0.15); d = ImageDraw.Draw(im)
    # 바닥
    d.rectangle([0, 330, W, H], fill=EARTH[1]); im = px.dither(im, [0, 420, W, H], EARTH[0], 0.35); d = ImageDraw.Draw(im)
    for y in range(440, H, 36): d.line([0, y, W, y], fill=EARTH[0])
    # 뒤쪽 의자 줄 → 탁자(초록 천) → 앞쪽 의자
    im = chair_row(im, 286, 5, 56, 54)
    if writers: im = figure(im, 120, 340, True, t); im = figure(im, 250, 340, True, t + 1.0)
    im = oval_shadow(im, 180, 404, 150, 10, 0.7); d = ImageDraw.Draw(im)
    d.rectangle([TBL[0], TBL[1], TBL[2], TBL[1] + 30], fill=CLOTH[1], outline=INK); d.line([TBL[0] + 2, TBL[1] + 2, TBL[2] - 2, TBL[1] + 2], fill=CLOTH[2], width=2)
    d.rectangle([TBL[0], TBL[1] + 30, TBL[2], TBL[3]], fill=CLOTH[0], outline=INK); im = px.dither(im, [TBL[0] + 1, TBL[1] + 30, TBL[2], TBL[3]], CLOTH[1], 0.25); d = ImageDraw.Draw(im)
    for mx in (96, 264):   # 마이크
        d.line([mx, TBL[1] + 14, mx, TBL[1] - 8], fill=STEEL[1], width=2); d.ellipse([mx - 4, TBL[1] - 14, mx + 4, TBL[1] - 6], fill=STEEL[2], outline=INK); d.rectangle([mx - 6, TBL[1] + 12, mx + 6, TBL[1] + 16], fill=STEEL[0], outline=INK)
    docs(d, DOC[0] - 17, DOC[1] - 12, 4); docs(d, 60, TBL[1] + 4, 2); docs(d, 270, TBL[1] + 4, 2)
    d.rectangle([206, TBL[1] + 8, 216, TBL[1] + 20], fill=STEEL[0], outline=INK); d.rectangle([207, TBL[1] + 6, 215, TBL[1] + 9], fill=INK)   # 잉크병
    im = chair_row(im, 420, 4, 60, 70)
    # 벽시계
    h = 10.0 if clock_h is None else clock_h; clock(im, 180, 70, 34, h)
    # 전경: 크게 잘린 기둥(왼쪽)·커튼 끝(오른쪽)
    d = ImageDraw.Draw(im); d.rectangle([0, 0, 22, H], fill=EARTH[0], outline=INK); d.line([18, 0, 18, H], fill=EARTH[1], width=2)
    d.polygon([(W, 0), (W - 34, 0), (W - 20, 200), (W - 40, 420), (W, 460)], fill=(70, 26, 24), outline=INK); d.line([W - 30, 10, W - 18, 200], fill=(110, 40, 34))
    return im

def clock(im, cx, cy, r, h):
    d = ImageDraw.Draw(im); d.ellipse([cx - r - 4, cy - r - 4, cx + r + 4, cy + r + 4], fill=EARTH[1], outline=INK)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=CREAM[1], outline=INK); d.chord([cx - r, cy - r, cx + r, cy + r], 20, 160, fill=CREAM[0])
    for k in range(12):
        a = k * math.pi / 6; L = 6 if k % 3 == 0 else 3
        d.line([cx + math.sin(a) * (r - 2), cy - math.cos(a) * (r - 2), cx + math.sin(a) * (r - 2 - L), cy - math.cos(a) * (r - 2 - L)], fill=INK, width=2 if k % 3 == 0 else 1)
    ah, am = (h % 12) * math.pi / 6, (h % 1) * 2 * math.pi
    d.line([cx, cy, cx + math.sin(ah) * r * 0.5, cy - math.cos(ah) * r * 0.5], fill=INK, width=4)
    d.line([cx, cy, cx + math.sin(am) * r * 0.8, cy - math.cos(am) * r * 0.8], fill=INK, width=2); d.rectangle([cx - 2, cy - 2, cx + 2, cy + 2], fill=GOLD[1])

def talks(t):
    ts = step(t); im = hall(t, ts, clock_h=9.0 + 3.0 * seg(t, 8.2, 14.0)); d = ImageDraw.Draw(im)
    if 11.2 <= ts < 12.8: leader(d, [DOC[0], DOC[1] - 14, 120, 262]); tag(im, (30, 248), "포로 송환 조항")
    return im

def ov_talks(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 8.2, 8.6)))
    if ts < 11.0:
        s = sign(o, [100, 452 + 0 * y, 260, 556], "본회의", chains=False)
        n = int(1 + 158 * out_cubic(seg(ts, 8.4, 10.4))); bx = big(o, (170, 516), f"{n}", GOLD[1] if n == 159 else CREAM[0], scale=2)
        text(s, (bx[2] + 3, bx[3] - 22), "차", INK, px.FB22)
    else:
        s = sign(o, [70, 14 + int(-150 + 150 * out_back(seg(ts, 11.0, 11.4))), 290, 104 + int(-150 + 150 * out_back(seg(ts, 11.0, 11.4)))], "가장 오래 맞선 쟁점")
        big(o, (180, 72 + int(-150 + 150 * out_back(seg(ts, 11.0, 11.4)))), "포로 송환", GOLD[1], scale=2)

# ---------------- 4) 협정문 클로즈업(단면 줌) (14~20초) ----------------
def paperlines(d, x0, y0, x1, n, gap=12, seed=1, c=PAPER[0]):
    r = np.random.RandomState(seed)
    for k in range(n):
        L = (x1 - x0) * (0.6 + 0.4 * r.rand()) if k % 5 != 4 else (x1 - x0) * 0.4
        x = x0
        while x < x0 + L:  # 글자 대신 짧은 획 묶음
            w_ = r.randint(4, 10); d.line([x, y0 + k * gap, x + w_, y0 + k * gap], fill=c, width=2); x += w_ + r.randint(2, 4)

PERSON = sprite(24, 44, [(("e", (6, 0, 18, 12)), (INK, NIGHT[2], STEEL[1])), ([(2, 44), (4, 16), (12, 12), (20, 16), (22, 44)], (INK, NIGHT[1], NIGHT[2]))], sh=3)
def document(t):
    ts = step(t); im = px.canvas(CLOTH[0]); im = px.dither(im, [0, 0, W, H], CLOTH[1], 0.3); d = ImageDraw.Draw(im)
    # 탁자 위 소품: 펜·잉크병·문진
    im = oval_shadow(im, 320, 600, 26, 5, 0.6); d = ImageDraw.Draw(im)
    d.rectangle([302, 568, 338, 600], fill=STEEL[0], outline=INK); d.rectangle([310, 560, 330, 570], fill=INK); d.line([304, 572, 304, 596], fill=STEEL[1])
    d.polygon([(10, 610), (120, 560), (126, 566), (16, 618)], fill=INK); d.line([14, 612, 120, 562], fill=STEEL[1]); d.polygon([(4, 618), (10, 610), (16, 618)], fill=GOLD[1], outline=INK)
    if ts < 17.0:
        # 송환 조항 한 장: 위 글줄 + 가운데 갈림길 그림(돌아간다 / 스스로 고른다)
        im = oval_shadow(im, 180, 552, 150, 8, 0.7); d = ImageDraw.Draw(im)
        panel(d, [36, 110, 324, 540], PAPER, bevel=2); paperlines(d, 58, 140, 300, 6, seed=2)
        d.line([60, 222, 300, 222], fill=INK)
        u = seg(ts, 14.6, 16.4); hx, hy = 180, 470
        d.line([hx, hy, hx, 400], fill=PAPER[0], width=5); d.line([hx, 400, 90, 300], fill=PAPER[0], width=5); d.line([hx, 400, 270, 300], fill=PAPER[0], width=5)
        d.polygon([(80, 290), (102, 296), (86, 312)], fill=PAPER[0]); d.polygon([(280, 290), (258, 296), (274, 312)], fill=PAPER[0])
        for k in range(3):  # 사람들이 갈림길에 다가와 멈춰 섬(12fps)
            yy = hy + 20 - 50 * out_cubic(clamp(u * 1.4 - k * 0.2)) + k * 14; im = paste(im, PERSON, hx - 12 + (k - 1) * 26, yy - 44)
        d = ImageDraw.Draw(im)
        if ts >= 15.2: leader(d, [86, 300, 70, 250]); tag(im, (50, 236), "돌아간다")
        if ts >= 15.8: leader(d, [274, 300, 290, 250]); tag(im, (310, 236), "남는다", anchor="r")
        d = ImageDraw.Draw(im); text(d, (180, 512), "?", INK, px.FB22, "mm")
    else:
        # 세 언어 협정문이 차례로 미끄러져 들어옴(12fps)
        for k, nm in enumerate(("영어", "한국어", "중국어")):
            u = out_back(seg(ts, 17.0 + k * 0.4, 17.4 + k * 0.4)); x = 14 + k * 112 + int(260 * (1 - u)); y = 150 + k * 10
            if u <= 0: continue
            im = oval_shadow(im, x + 50, y + 360, 46, 5, 0.6); d = ImageDraw.Draw(im)
            panel(d, [x, y, x + 100, y + 350], PAPER, bevel=2); paperlines(d, x + 10, y + 52, x + 90, 22, 13, seed=5 + k)
            d.rectangle([x + 10, y + 12, x + 90, y + 40], fill=PAPER[0], outline=INK); text(d, (x + 50, y + 26), nm, INK, px.FB11, "mm")
    return im

def ov_doc(o, t):
    ts = step(t)
    if ts < 17.0:
        y = int(-150 + 150 * out_back(seg(ts, 14.0, 14.4)))
        s = sign(o, [60, 14 + y, 300, 96 + y], "협정문 속 송환 조항"); text(s, (180, 54 + y), "포로가 갈 곳을 스스로 고를까", INK, px.FB11, "mt")
    else:
        y = int(-150 + 150 * out_back(seg(ts, 17.0, 17.4)))
        s = sign(o, [100, 14 + y, 260, 120 + y], "협정문 언어"); bx = big(o, (168, 80 + y), "3", GOLD[1], scale=3); text(s, (bx[2] + 4, bx[3] - 22), "개", INK, px.FB22)

# ---------------- 5) 서명: 오전 10시 → 12시간 → 밤 10시 (20~26초) ----------------
HIT = 26.0
def signing(t):
    ts = step(t)
    if ts < 23.0: h = 10.0
    else: h = 10.0 + 12.0 * in_out(seg(ts, 23.0, HIT - 0.3))
    day = 1.0 if h < 18 else max(0.0, 1.0 - (h - 18) / 3)
    im = hall(t, ts, clock_h=h, sky_day=day, writers=ts < 23.0); d = ImageDraw.Draw(im)
    if ts >= 20.4 and ts < 23.0: leader(d, [180, 104, 120, 250]); tag(im, (40, 238), "오전 10시")
    if HIT <= t < HIT + 0.15:
        im = px.dither_mask(im, (_XS - 180) ** 2 + (_YS - 70) ** 2 < 60 ** 2, GOLD[2], 0.5); d = ImageDraw.Draw(im)
    if ts >= HIT: leader(d, [180, 104, 250, 250]); tag(im, (338, 238), "밤 10시", anchor="r")
    return im

def ov_sign(o, t):
    ts = step(t)
    if ts < 23.0:
        y = int(-150 + 150 * out_back(seg(ts, 20.0, 20.4)))
        s = sign(o, [70, 470 + 0 * y, 290, 560], None, chains=False); text(s, (180, 490), "1953. 7. 27", INK, px.FB11, "mt")
        big(o, (180, 534), "판문점 서명", GOLD[1], scale=2)
    else:
        n = 0 if ts < 23.0 else int(12 * in_out(seg(ts, 23.0, HIT - 0.3)))
        s = sign(o, [110, 452, 250, 556], "그 뒤", chains=False); bx = big(o, (168, 516), f"{n}", GOLD[1] if ts >= HIT else CREAM[0], scale=2)
        text(s, (bx[2] + 3, bx[3] - 22), "시간", INK, px.FB22)

# ---------------- 6) 조용해진 능선 (26~29.4초) ----------------
def quiet(t): return ridge(t, quiet=True)
def ov_quiet(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 26.8, 27.2)))
    s = sign(o, [40, 14 + y, 320, 96 + y], "서명부터 밤 10시까지"); text(s, (180, 54 + y), "그 12시간에도 전선은 지켜졌다", INK, px.FB11, "mt")

# ---------------- 7) 새벽 추모 (29.4~35초) ----------------
def memorial(t):
    ts = step(t); im = px.canvas(SKY[1]); im = px.dither(im, [0, 0, W, 140], SKY[0], 0.5); im = px.dither(im, [0, 190, W, 320], GOLD[0], 0.22); im = px.dither(im, [0, 250, W, 320], CREAM[0], 0.12)
    d = ImageDraw.Draw(im)
    d.polygon([(0, 300), (70, 262), (150, 290), (240, 256), (360, 284), (360, 340), (0, 340)], fill=HILL[0], outline=INK)
    d.rectangle([0, 340, W, H], fill=HILL[1]); im = px.dither(im, [0, 340, W, 390], HILL[0], 0.5); d = ImageDraw.Draw(im)
    # 철조망 말뚝(중경, 멀리)
    for k in range(9): x = 10 + k * 42; d.rectangle([x, 330, x + 3, 360], fill=EARTH[1], outline=INK); d.line([x + 3, 338, x + 42, 340], fill=STEEL[1])
    # 추모비 + 접지 그림자 + 흰 꽃(12fps로 하나씩) + 촛불
    im = oval_shadow(im, 180, 486, 80, 9, 0.7)
    mon = sprite(110, 170, [([(8, 169), (18, 14), (55, 0), (92, 14), (102, 169)], (STEEL[0], CREAM[0], CREAM[1])), (("r", (0, 150, 109, 169)), STEEL)], sh=5)
    im = paste(im, mon, 125, 318); d = ImageDraw.Draw(im)
    for k in range(int(seg(ts, 30.0, 32.0) * 8)):
        x = 132 + k * 12; d.ellipse([x, 476, x + 8, 484], fill=CREAM[2], outline=INK); d.point((x + 4, 480), fill=GOLD[1])
    for cx in (100, 260):
        d.rectangle([cx - 5, 452, cx + 5, 484], fill=CREAM[2], outline=INK); fl = int(t * 30) % 3
        d.polygon([(cx, 438 - fl), (cx - 4, 450), (cx + 4, 450)], fill=GOLD[1], outline=INK); d.point((cx, 446), fill=GOLD[2])
        im = px.dither_mask(im, (_XS - cx) ** 2 + (_YS - 446) ** 2 < 26 ** 2, GOLD[0], 0.15); d = ImageDraw.Draw(im)
    if ts >= 30.4: leader(d, [180, 340, 240, 270]); tag(im, (338, 256), "추모비", anchor="r"); d = ImageDraw.Draw(im)
    # 전경: 크게 잘린 철모 + 소나무 가지
    d.chord([-60, 520, 120, 700], 180, 360, fill=NIGHT[2], outline=INK); d.arc([-50, 530, 110, 690], 200, 260, fill=STEEL[1], width=3); im = px.dither(im, [0, 600, 120, H], HILL[0], 0.4); d = ImageDraw.Draw(im)
    for k in range(6):
        x = 300 + k * 12; d.polygon([(W, 380 + k * 18), (x - 30, 400 + k * 18), (W, 410 + k * 18)], fill=OLIVE[0] if k % 2 else HILL[2], outline=INK)
    d.line([W, 370, 260, 470], fill=EARTH[0], width=6)
    return im

def ov_mem(o, t):
    ts = step(t)
    if ts < 32.4:
        y = int(-150 + 150 * out_back(seg(ts, 29.4, 29.8)))
        s = sign(o, [40, 14 + y, 320, 96 + y], "이름 그대로 '정전'"); text(s, (180, 54 + y), "싸움을 멈춘 협정", INK, px.FB11, "mt")
    else:
        u = out_back(seg(ts, 32.4, 32.9)); yy = int(14 - 200 * (1 - u))
        s = sign(o, [20, yy, 340, yy + 150], "1953. 7. 27")
        big(o, (150, yy + 62), "오전 10시", CREAM[0], scale=2); text(s, (262, yy + 62), "서명", INK, px.FB22, "lm")
        big(o, (150, yy + 120), "밤 10시", GOLD[1], scale=2); text(s, (262, yy + 120), "정전", INK, px.FB22, "lm")

# ---------------- 타임라인 ----------------
CAPS = [(0, 2.6, "총성을 멈추는 데 걸린 시간, 2년 17일", "2년 17일"), (2.6, 5.4, "1951년 7월 10일, 개성에서 회담이 시작됐다", "개성"),
        (5.4, 8.2, "그해 10월, 회담장은 판문점으로", "판문점"), (8.2, 11.0, "본회의만 159차례 열렸다", "159차례"),
        (11.0, 14.0, "가장 오래 맞선 쟁점은 포로 송환", "포로 송환"), (14.0, 17.0, "포로가 돌아갈 곳을 스스로 고를 수 있나", "스스로"),
        (17.0, 20.0, "협정문은 영어·한국어·중국어 세 언어", "세 언어"), (20.0, 23.0, "1953년 7월 27일 오전 10시, 서명", "오전 10시"),
        (23.0, 26.0, "총성이 멎는 건 12시간 뒤였다", "12시간 뒤"), (26.0, 29.4, "그날 밤 10시, 정전이 시작됐다", "밤 10시"),
        (29.4, 32.4, "이름 그대로 '정전', 싸움을 멈춘 협정", "정전"), (32.4, T, "그날까지 전선을 지킨 모든 이를 기억합니다", "기억")]
SHAKES = [(HIT, 2)]
SFX = [(0.0, "whoosh_soft")] + [(0.4 + k * 0.1, "tick") for k in range(10)] + [(1.4, "blip_soft"), (2.6, "blip_soft"), (5.2, "whoosh_soft"), (5.4, "blip_soft"), (6.4, "whoosh_soft"), (7.6, "clank"), (7.8, "blip_soft")] + \
      [(8.0, "whoosh_soft"), (8.2, "blip_soft")] + [(8.4 + k * 0.2, "tick") for k in range(10)] + [(10.4, "blip_soft"), (11.0, "blip_soft"), (11.2, "blip_soft"), (12.8, "whoosh_rise")] + \
      [(14.0, "blip_soft"), (15.2, "blip_soft"), (15.8, "blip_soft"), (17.0, "whoosh_soft"), (17.4, "whoosh_soft"), (17.8, "whoosh_soft"), (19.8, "whoosh_soft"), (20.0, "blip_soft"), (20.4, "blip_soft")] + \
      [(23.0 + k * 0.25, "tick") for k in range(11)] + [(HIT, "clank"), (HIT + 0.05, "boom"), (29.2, "whoosh_soft"), (29.4, "blip_soft"), (30.4, "blip_soft"), (32.4, "blip_soft")]
SILENT = [(HIT - 0.2, HIT)]

ZIN = (12.8, 14.0)
def scene_at(t):
    if t < 5.4:
        z = 1.0 + 0.06 * in_out(seg(t, 0, 5.4)); return hook(t), 180, 340 - 20 * in_out(seg(t, 0, 5.4)), z, ov_hook
    if t < 8.2:
        z = 1.06 - 0.06 * out_cubic(seg(t, 5.4, 6.2)) + 0.06 * in_out(seg(t, 6.4, 8.2)); return mapscene(t), 180 - 10 * in_out(seg(t, 6.4, 8.2)), 340, z, ov_map
    if t < ZIN[0]:
        z = 1.05 - 0.05 * out_cubic(seg(t, 8.2, 9.0)) + 0.05 * in_out(seg(t, 11.0, 12.8)); return talks(t), 180, 320, z, ov_talks
    if t < ZIN[1]:  # 탁자 위 서류 더미로 파고듦(연속 줌 → 협정문 클로즈업)
        u = in_cubic(seg(t, ZIN[0], ZIN[1])); return talks(t), 180 + (DOC[0] - 180) * u, 320 + (DOC[1] - 320) * u, 1.05 + 4.5 * u, ov_talks
    if t < 20.0:
        z = 1 + 0.6 * (1 - out_cubic(seg(t, ZIN[1], ZIN[1] + 0.7))) + 0.04 * in_out(seg(t, 17.0, 20.0)); return document(t), 180, 340, z, ov_doc
    if t < 26.8:
        z = 1.0 + 0.06 * in_out(seg(t, 20.0, 23.0)) + 0.12 * in_cubic(seg(t, 23.0, HIT)); cy = 320 - 120 * in_cubic(seg(t, 23.0, HIT))
        return signing(t), 180, cy, z, ov_sign
    if t < 29.4:
        z = 1.08 - 0.06 * in_out(seg(t, HIT, 29.4)); return quiet(t), 180, 320, z, ov_quiet
    z = 1.0 + 0.05 * in_out(seg(t, 29.4, T)); return memorial(t), 180 - 20 * in_out(seg(t, 29.4, T)), 340, z, ov_mem

def overlay(out, t, fn):
    """간판·칩: 카메라 줌·흔들림과 무관하게 화면에 고정(줌으로 글자가 잘리지 않게)"""
    h = Image.new("RGB", (W, H), (255, 0, 255)); fn(h, t)
    key = (np.asarray(h) == (255, 0, 255)).all(-1); O = np.asarray(out).copy(); U = np.asarray(px.up(h))
    K = np.repeat(np.repeat(~key, S, 0), S, 1); O[K] = U[K]; return Image.fromarray(O)

BOUNDS = [(5.1, 5.4), (7.9, 8.2), (19.7, 20.0), (26.5, 26.8), (29.1, 29.4)]
def frame(t):
    im, cx, cy, z, ov = scene_at(t); out = px.cam(im, cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: nim, ncx, ncy, nz, _ = scene_at(b + 0.001); out = px.dissolve(out, px.cam(nim, ncx, ncy, nz), seg(t, a, b))
    out = px.shake(out, t, SHAKES); out = overlay(out, t, ov); return px.hud(out, t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD117", SFX, SILENT, only=[0, 2, 5, 7.8, 9.5, 12, 13.6, 15.8, 18.6, 21, 24.5, 26.1, 28, 31, 34.9])
    else: px.render_video(frame, T, OUT, "MD117", SFX, SILENT, bgm="heal2"); print("done")
