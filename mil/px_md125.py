"""MD125 군대 시간은 왜 24시로 말할까 (군대 공감 원리, 픽셀 v2, 34초) → out/MD125/MD125.mp4 + contact.png
사용: python mil/px_md125.py [--preview]
흐름: 0초 생활관 벽 게시판 '0600 집합' + 벽시계(6시) → 시침이 한 바퀴(12시간) 돌아 다시 6시, 창밖은 아침→저녁 = '6시'는 하루에 두 번
→ 벽시계 문자판으로 줌인 = 전술 격자 위 24시 다이얼(레이더 쓸기, 0000→2359 카운터, 0600 아침·1800 저녁 표지)
→ 상황실 넘김 시계판: 쌍점이 떨어져 나가고 네 자리(시·분 지시선) → 1300·2130(▶ 목록) → 오후 9시 + 12 = 21
→ 상황판 연표(미 해군 1920·미 육군 1942) → 시간대 글자 띠(Z=UTC, 한국이 속한 UTC+9 = I, 아군 초록 표지) → 밤, 2359가 0000으로 넘어감 → 마지막 카드 + 도장.
사실: 위키백과(24-hour clock·Military time zone)·timeanddate·military.com 중 2곳 이상 일치한 것만. 한국군 고유 규정·읽는 법은 원문 미확보라 넣지 않음.
간판·칩은 카메라 뒤 고정층(overlay)에 그린다. 카메라·입자 30fps, 물체 12fps 스텝."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px
from px import (W, H, S, INK, NIGHT, STEEL, CREAM, GOLD, OLIVE, panel, screw, text, big, sign, tag, leader,
                seg, out_back, in_out, out_cubic, in_cubic, step, clamp, chip, burst, draw_parts, star, oval_shadow, sprite)
FPS, T = 30, 34.0
OUT = "out/MD125"
SAND = ((62, 50, 34), (104, 86, 58), (146, 126, 88))      # 코르크 게시판·나무
SKYD = ((110, 70, 30), (210, 140, 60), (250, 210, 120))   # 아침 하늘
TEAL = ((14, 22, 30), (22, 36, 48), (36, 58, 72))         # 전술 격자 바탕
GREEN = ((24, 70, 40), (60, 160, 84), (150, 230, 160))    # 아군 표지
RED = ((110, 26, 22), (190, 44, 34), (236, 96, 72))       # 도장
_YS, _XS = np.mgrid[0:H, 0:W]

def paste(im, spr, x, y): im.paste(spr, (int(x), int(y)), spr); return im

def stamp(d, sx, sy, s, k=1.0, w0=104, h0=26):
    w_, h_ = int(w0 * k), int(h0 * k)
    d.rectangle([sx - w_ // 2, sy - h_ // 2, sx + w_ // 2, sy + h_ // 2], outline=RED[1], width=2)
    d.rectangle([sx - w_ // 2 + 4, sy - h_ // 2 + 4, sx + w_ // 2 - 4, sy + h_ // 2 - 4], outline=RED[1]); text(d, (sx, sy), s, RED[1], px.FB11, "mm")

def clock(d, cx, cy, r, hour, minute):
    """둥근 벽시계(12시간): 금속 테 + 크림 문자판 + 눈금 + 12·3·6·9 + 시침·분침"""
    d.ellipse([cx - r - 6 + 3, cy - r - 6 + 3, cx + r + 6 + 3, cy + r + 6 + 3], fill=INK)
    d.ellipse([cx - r - 6, cy - r - 6, cx + r + 6, cy + r + 6], fill=STEEL[1], outline=INK)
    d.arc([cx - r - 5, cy - r - 5, cx + r + 5, cy + r + 5], 160, 290, fill=STEEL[2], width=2)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=CREAM[2], outline=INK)
    d.arc([cx - r + 2, cy - r + 2, cx + r - 2, cy + r - 2], 330, 120, fill=CREAM[0], width=3)
    for k in range(60):
        a = k * math.pi / 30; L = 7 if k % 5 == 0 else 3
        x0, y0 = cx + math.sin(a) * (r - 3), cy - math.cos(a) * (r - 3); x1, y1 = cx + math.sin(a) * (r - 3 - L), cy - math.cos(a) * (r - 3 - L)
        d.line([x0, y0, x1, y1], fill=INK if k % 5 == 0 else CREAM[0], width=2 if k % 15 == 0 else 1)
    for n, a in ((12, 0), (3, 90), (6, 180), (9, 270)):
        q = math.radians(a); text(d, (cx + math.sin(q) * (r - 20), cy - math.cos(q) * (r - 20)), str(n), INK, px.FB11, "mm")
    ha = math.radians((hour % 12 + minute / 60) * 30); ma = math.radians(minute * 6)
    d.line([cx, cy, cx + math.sin(ha) * r * 0.5, cy - math.cos(ha) * r * 0.5], fill=INK, width=5)
    d.line([cx, cy, cx + math.sin(ma) * r * 0.78, cy - math.cos(ma) * r * 0.78], fill=INK, width=3)
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=GOLD[1], outline=INK)

CAP = sprite(64, 30, [(("e", (4, 6, 56, 30)), OLIVE), (("r", (0, 22, 63, 29)), OLIVE), (("r", (24, 10, 40, 16)), OLIVE)])
BOOTR = ((20, 22, 18), (60, 62, 54), (110, 112, 100))
BOOT = sprite(46, 34, [([(6, 0), (26, 0), (28, 20), (44, 22), (45, 33), (2, 33), (4, 18)], BOOTR), (("r", (2, 29, 45, 33)), STEEL)])

# ---------------- 1) 생활관 벽 (0~5.4초) ----------------
CX_, CY_, CR = 262, 222, 56
def wall_bg():
    im = px.canvas(NIGHT[1]); d = ImageDraw.Draw(im)
    for x in range(0, W, 30): d.line([x, 0, x, 470], fill=NIGHT[0]); d.line([x + 1, 0, x + 1, 470], fill=NIGHT[2])
    im = px.dither(im, [0, 0, W, 130], NIGHT[0], 0.45); d = ImageDraw.Draw(im)
    d.rectangle([0, 440, W, 470], fill=OLIVE[0], outline=INK); d.line([0, 441, W, 441], fill=OLIVE[1])     # 걸레받이
    d.rectangle([0, 470, W, H], fill=STEEL[0]); d.line([0, 470, W, 470], fill=STEEL[1])
    for y in range(486, H, 22): d.line([0, y, W, y], fill=NIGHT[1])
    im = px.dither(im, [0, 471, W, 500], INK, 0.4); d = ImageDraw.Draw(im)
    # 게시판(코르크) + 종이들
    panel(d, [160, 300, 344, 430], SAND, bevel=2); im = px.dither(im, [166, 306, 338, 424], SAND[0], 0.3); d = ImageDraw.Draw(im)
    for bx in ((172, 312, 230, 356), (284, 380, 334, 420), (176, 372, 226, 416)):
        panel(d, bx, CREAM, bevel=1)
        for yy in range(bx[1] + 8, bx[3] - 4, 7): d.line([bx[0] + 5, yy, bx[2] - 6, yy], fill=CREAM[0])
    panel(d, [240, 316, 334, 370], CREAM, bevel=1)
    text(d, (287, 322), "0600", INK, px.FB11, "mt"); text(d, (287, 340), "집합", RED[1], px.FB11, "mt")
    for x, y in ((287, 318), (200, 314), (309, 382), (201, 374)): d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=RED[1], outline=INK)
    # 모자 걸이
    d.rectangle([40, 326, 130, 332], fill=SAND[1], outline=INK); d.rectangle([60, 332, 64, 340], fill=STEEL[2], outline=INK)
    paste(im, CAP, 30, 336); d = ImageDraw.Draw(im)
    return im
WALL = wall_bg()

def window(im, d, day):
    x0, y0, x1, y1 = 24, 140, 148, 290
    if day > 0.5:
        d.rectangle([x0, y0, x1, y1], fill=SKYD[1]); im = px.dither(im, [x0, y0, x1, y0 + 60], SKYD[2], 0.4); d = ImageDraw.Draw(im)
        d.ellipse([92, 220, 128, 256], fill=GOLD[2], outline=SKYD[0])
    else:
        d.rectangle([x0, y0, x1, y1], fill=TEAL[0]); im = px.dither(im, [x0, y1 - 50, x1, y1], TEAL[2], 0.3); d = ImageDraw.Draw(im)
        d.ellipse([46, 166, 72, 192], fill=CREAM[2], outline=INK); d.ellipse([54, 162, 80, 188], fill=TEAL[0])
        for sx, sy in ((110, 170), (128, 200), (96, 150)): d.point((sx, sy), fill=CREAM[2])
    d.polygon([(x0, y1), (x0 + 40, y1 - 40), (x0 + 80, y1 - 20), (x1, y1 - 46), (x1, y1)], fill=NIGHT[0], outline=INK)   # 먼 능선
    d.rectangle([x0, y0, x1, y1], outline=INK); d.rectangle([x0 - 6, y0 - 6, x1 + 6, y0], fill=STEEL[1], outline=INK)
    d.rectangle([x0 - 6, y1, x1 + 6, y1 + 8], fill=STEEL[1], outline=INK); d.line([(x0 + x1) // 2, y0, (x0 + x1) // 2, y1], fill=STEEL[1], width=4)
    d.line([x0, (y0 + y1) // 2, x1, (y0 + y1) // 2], fill=STEEL[1], width=4)
    return im, d

def wall(t):
    ts = step(t); im = WALL.copy(); d = ImageDraw.Draw(im)
    u = in_out(seg(ts, 2.8, 4.4))           # 시침 한 바퀴 = 12시간
    hour = 6 + 12 * u; minute = (12 * u * 60) % 60
    im, d = window(im, d, 1.0 if u < 0.5 else 0.0)
    clock(d, CX_, CY_, CR, hour, minute)
    im = oval_shadow(im, 100, 532, 50, 5, 0.7); d = ImageDraw.Draw(im)
    paste(im, BOOT, 56, 498); paste(im, BOOT, 92, 500); d = ImageDraw.Draw(im)
    if 1.2 <= ts < 2.6:
        leader(d, [287, 346, 300, 450]); tag(im, (W - 10, 452), "게시판: 0600 집합", anchor="r"); d = ImageDraw.Draw(im)
    if 2.8 <= ts < 4.6:
        lb = "아침 6시" if u < 0.5 else "저녁 6시"
        leader(d, [86, 214, 40, 112 + 30]); tag(im, (10, 128), lb); d = ImageDraw.Draw(im)
        leader(d, [CX_, CY_ + 30, 300, 300]); tag(im, (W - 10, 452), "시침은 같은 자리", anchor="r"); d = ImageDraw.Draw(im)
    # 전경: 크게 잘린 관물대(왼쪽) + 침상 모서리(오른쪽 아래)
    d.rectangle([-10, 380, 34, H], fill=OLIVE[1], outline=INK); d.rectangle([24, 380, 34, H], fill=OLIVE[0]); d.line([-10, 382, 22, 382], fill=OLIVE[2])
    for y in (430, 520): d.rectangle([4, y, 20, y + 6], fill=STEEL[1], outline=INK)
    d.polygon([(220, 572), (W, 556), (W, H), (210, H)], fill=OLIVE[1], outline=INK); d.line([(222, 574), (W, 558)], fill=OLIVE[2], width=2)
    d.rectangle([200, 600, W, H], fill=STEEL[1], outline=INK); im = px.dither(im, [210, 610, W, H], STEEL[0], 0.4)
    return im

def ov_wall(o, t):
    ts = step(t)
    if ts < 2.6:
        y = int(-6 * (1 - out_back(seg(ts, 0.0, 0.3))))
        s = sign(o, [60, 14 + y, 300, 120 + y], "집합 시각은?")
        if ts < 0.4: big(o, (180, 80 + y), "?", CREAM[0], scale=3)
        else:
            n = int(600 * out_cubic(seg(ts, 0.4, 1.0))) // 100 * 100; big(o, (180, 80 + y), f"{n:04d}", GOLD[1] if n >= 600 else CREAM[0], scale=2)
        if ts >= 1.2:
            chip(o, (40, 132), "아침 6시?", ramp=GOLD); chip(o, (W - 40, 132), "저녁 6시?", ramp=STEEL, anchor="r")
    else:
        y = int(-150 + 150 * out_back(seg(ts, 2.6, 3.0)))
        s = sign(o, [60, 14 + y, 300, 96 + y], "'6시'는 하루에 두 번"); text(s, (180, 54 + y), "시침이 한 바퀴 = 12시간", INK, px.FB11, "mt")

# ---------------- 2) 24시 다이얼 (5.4~11.0초) ----------------
DX, DY, DR = 180, 344, 128
def grid_bg():
    im = px.canvas(TEAL[0]); d = ImageDraw.Draw(im)
    for x in range(0, W, 20): d.line([x, 0, x, H], fill=TEAL[1] if x % 100 else TEAL[2])
    for y in range(0, H, 20): d.line([0, y, W, y], fill=TEAL[1] if y % 100 else TEAL[2])
    for x in range(0, W, 100):
        for y in range(0, H, 100): d.line([x - 3, y, x + 3, y], fill=GREEN[2]); d.line([x, y - 3, x, y + 3], fill=GREEN[2])
    return im
GRID = grid_bg()

def ang24(h): return math.radians(h * 15)          # 00이 위, 시계 방향
def dpt(h, r): a = ang24(h); return DX + math.sin(a) * r, DY - math.cos(a) * r

RADIO = sprite(130, 170, [([(10, 40), (110, 30), (124, 169), (0, 169)], OLIVE), (("r", (20, 60, 100, 110)), NIGHT),
                          (("r", (84, 0, 92, 36)), STEEL), (("e", (24, 120, 50, 146)), STEEL), (("e", (64, 120, 90, 146)), STEEL)])
CLIP = sprite(120, 150, [([(8, 10), (118, 0), (119, 149), (0, 149)], SAND), ([(18, 24), (108, 16), (110, 149), (12, 149)], CREAM), (("r", (46, 0, 80, 14)), STEEL)])

def dial(t):
    ts = step(t); im = GRID.copy(); d = ImageDraw.Draw(im)
    # 낮 반쪽(06~18, 아래쪽)을 금색 디더, 밤 반쪽은 그대로
    day = ((_XS - DX) ** 2 + (_YS - DY) ** 2 < DR ** 2) & (_YS > DY)
    im = px.dither_mask(im, day, SKYD[0], 0.35); d = ImageDraw.Draw(im)
    for rr in (DR, DR * 0.66, DR * 0.33): d.ellipse([DX - rr, DY - rr, DX + rr, DY + rr], outline=GREEN[1] if rr == DR else TEAL[2])
    d.ellipse([DX - DR - 4, DY - DR - 4, DX + DR + 4, DY + DR + 4], outline=INK)
    for h in range(24):
        x0, y0 = dpt(h, DR); x1, y1 = dpt(h, DR - (12 if h % 6 == 0 else 6)); d.line([x0, y0, x1, y1], fill=GREEN[2] if h % 6 == 0 else GREEN[1], width=2 if h % 6 == 0 else 1)
        lx, ly = dpt(h, DR + 14)
        text(d, (lx, ly), f"{h:02d}", CREAM[2] if h % 6 == 0 else TEAL[2], px.FB11, "mm")
    # 해(아래)·달(위)
    d.ellipse([DX - 12, DY + 52, DX + 12, DY + 76], fill=GOLD[1], outline=INK); d.ellipse([DX - 8, DY + 56, DX + 2, DY + 66], fill=GOLD[2])
    d.ellipse([DX - 11, DY - 76, DX + 11, DY - 54], fill=CREAM[2], outline=INK); d.ellipse([DX - 4, DY - 80, DX + 16, DY - 58], fill=TEAL[0])
    # 바늘: 5.6~8.2 한 바퀴(24시간) 쓸기, 8.2~ 06 → 18
    if ts < 8.2: hh = 24 * in_out(seg(ts, 5.6, 8.0)) - 0.0001
    else: hh = 6 + 12 * out_back(seg(ts, 9.4, 9.8)) if ts >= 9.4 else 6 * out_back(seg(ts, 8.2, 8.6))
    if ts < 8.2 and ts >= 5.6:   # 레이더 쓸기 꼬리
        for k in range(1, 6):
            a0 = ang24(hh - k * 0.5); a1 = ang24(hh - (k - 1) * 0.5)
            poly = [(DX, DY)] + [(DX + math.sin(a0 + (a1 - a0) * j / 4) * (DR - 2), DY - math.cos(a0 + (a1 - a0) * j / 4) * (DR - 2)) for j in range(5)]
            m = Image.new("L", (W, H)); ImageDraw.Draw(m).polygon(poly, fill=255)
            im = px.dither_mask(im, np.asarray(m) > 0, GREEN[1], 0.5 - k * 0.08)
        d = ImageDraw.Draw(im)
    tx, ty = dpt(hh, DR - 16); d.line([DX, DY, tx, ty], fill=GOLD[2], width=3); d.ellipse([DX - 5, DY - 5, DX + 5, DY + 5], fill=GOLD[1], outline=INK)
    # 아군 표지(초록 네모) — 0600 아침 · 1800 저녁
    if ts >= 8.4:
        for h, lb, a0, side in ((6, "0600 아침", 8.4, "r"), (18, "1800 저녁", 9.8, "l")):
            if ts < a0: continue
            x, y = dpt(h, DR); k = 1.0 + 0.4 * (1 - out_back(seg(ts, a0, a0 + 0.25)))
            r_ = 7 * k; d.rectangle([x - r_, y - r_, x + r_, y + r_], fill=GREEN[1], outline=INK); d.rectangle([x - r_ + 2, y - r_ + 2, x - 1, y - 1], fill=GREEN[2])
            if side == "r": leader(d, [x + 8, y, 330, 470]); tag(im, (W - 8, 470), lb, anchor="r")
            else: leader(d, [x - 8, y, 30, 470]); tag(im, (8, 470), lb)
            d = ImageDraw.Draw(im)
    # 전경: 크게 잘린 무전기(왼쪽 아래)·클립보드(오른쪽 아래)
    paste(im, RADIO, -30, 520); paste(im, CLIP, 262, 540)
    return im

def ov_dial(o, t):
    ts = step(t)
    if ts < 8.2:
        y = int(-150 + 150 * out_back(seg(ts, 5.4, 5.8)))
        s = sign(o, [60, 14 + y, 300, 120 + y], "하루를 24시간으로")
        hh = clamp(24 * in_out(seg(ts, 5.6, 8.0)), 0, 23.99); n = int(hh) * 100 + int((hh % 1) * 60)
        if ts >= 7.9: n = 2359
        big(o, (180, 80 + y), f"{n:04d}", GOLD[1] if n == 2359 else CREAM[0], scale=2)
    else:
        y = int(-150 + 150 * out_back(seg(ts, 8.2, 8.6)))
        s = sign(o, [60, 14 + y, 300, 96 + y], "같은 6시, 다른 숫자"); text(s, (180, 54 + y), "아침 0600 · 저녁 1800", INK, px.FB11, "mt")

# ---------------- 3) 상황실 넘김 시계판 (11.0~19.4, 28.0~34.0초) ----------------
TX = [40, 104, 200, 264]; TY0, TY1, TW = 212, 304, 56
def room_bg():
    im = px.canvas(NIGHT[1]); d = ImageDraw.Draw(im)
    for y in range(0, 420, 28):
        off = 0 if (y // 28) % 2 else 30
        for x in range(-off, W, 60): d.rectangle([x, y, x + 58, y + 26], outline=NIGHT[0])
    im = px.dither(im, [0, 0, W, 150], NIGHT[0], 0.4); d = ImageDraw.Draw(im)
    # 책상
    d.rectangle([0, 420, W, 452], fill=SAND[1], outline=INK); d.line([0, 422, W, 422], fill=SAND[2]); d.rectangle([0, 452, W, H], fill=NIGHT[0])
    im = px.dither(im, [0, 440, W, 452], SAND[0], 0.5); im = px.dither(im, [0, 452, W, 520], INK, 0.5); d = ImageDraw.Draw(im)
    # 야전 전화기(왼쪽)·머그(가운데)
    panel(d, [20, 372, 120, 420], OLIVE, bevel=2); d.rectangle([30, 356, 110, 372], fill=NIGHT[2], outline=INK); d.rectangle([40, 384, 70, 406], fill=NIGHT[0], outline=INK)
    for k in range(3): screw(d, 86 + k * 9, 396)
    d.rectangle([170, 386, 196, 420], fill=CREAM[1], outline=INK); d.arc([190, 392, 206, 410], 270, 90, fill=INK, width=3); d.line([172, 388, 172, 416], fill=CREAM[2])
    return im
ROOM = room_bg()

def tile(im, d, x, ch, flip=0):
    """넘김 숫자판 한 칸. flip 1·2 = 넘어가는 중(위/아래 반쪽이 어두움)"""
    d.rectangle([x + 3, TY0 + 3, x + TW + 3, TY1 + 3], fill=INK); panel(d, [x, TY0, x + TW, TY1], NIGHT, bevel=1)
    big(im, (x + TW // 2 + 1, (TY0 + TY1) // 2), ch, CREAM[2], scale=3)
    my = (TY0 + TY1) // 2; d = ImageDraw.Draw(im); d.line([x + 1, my, x + TW - 1, my], fill=INK, width=2)
    if flip == 1: im = px.dither(im, [x + 1, TY0 + 1, x + TW, my], INK, 0.6)
    if flip == 2: im = px.dither(im, [x + 1, my, x + TW, TY1], INK, 0.6)
    return im, ImageDraw.Draw(im)

SEQ = [(11.0, "0600"), (14.2, "1300"), (15.4, "2130"), (16.6, "0900"), (18.0, "2100"), (28.0, "2359"), (29.2, "0000"), (31.0, "0600")]
def shown(ts):
    cur, prev, tc = SEQ[0][1], SEQ[0][1], SEQ[0][0]
    for a, s_ in SEQ:
        if ts >= a: prev, cur, tc = cur, s_, a
    return cur, prev, tc

def board(t):
    ts = step(t); im = ROOM.copy(); night = 28.0 <= ts < 31.0
    if night: im = px.dither(im, [0, 0, W, H], INK, 0.55)
    d = ImageDraw.Draw(im)
    panel(d, [24, 186, 336, 330], STEEL, bevel=2)
    for sx, sy in ((30, 192), (330, 192), (30, 324), (330, 324)): screw(d, sx, sy)
    cur, prev, tc = shown(ts); fl = (ts - tc) * 12
    for i, x in enumerate(TX):
        ch = cur[i]; f = 0
        if prev[i] != cur[i] and fl < 2 and tc > 11.0: ch, f = (prev[i], 1) if fl < 1 else (cur[i], 2)
        im, d = tile(im, d, x, ch, f)
    # 쌍점: 11.5에 떨어져 나감(12fps, 찌그러짐)
    if ts < 11.5:
        for cy in (242, 274): d.rectangle([174, cy - 5, 184, cy + 5], fill=GOLD[1], outline=INK)
    elif ts < 12.3:
        u = in_cubic(seg(ts, 11.5, 12.3)); dy = 300 * u; sq = 1 if u < 0.15 else 0
        for cy in (242, 274): d.rectangle([174 - 2 * sq, cy - 5 + dy + 3 * sq, 184 + 2 * sq, cy + 5 + dy], fill=GOLD[1], outline=INK)
    if 11.8 <= ts < 13.8:
        leader(d, [96, TY1 + 6, 96, 350]); tag(im, (64, 350), "시"); d = ImageDraw.Draw(im)
        leader(d, [256, TY1 + 6, 256, 350]); tag(im, (226, 350), "분"); d = ImageDraw.Draw(im)
    if night:   # 책상 등 빛 고깔
        cone = (abs(_XS - 300) < 10 + (_YS - 120) * 0.5) & (_YS > 120) & (_YS < 452)
        im = px.dither_mask(im, cone, NIGHT[2], 0.3); d = ImageDraw.Draw(im)
        d.polygon([(286, 110), (314, 110), (322, 124), (278, 124)], fill=STEEL[1], outline=INK)
        chip(im, (180, 160), "오늘" if ts < 29.2 else "다음 날", ramp=GOLD if ts >= 29.2 else STEEL, anchor="m"); d = ImageDraw.Draw(im)
        if 29.2 <= t < 29.32: star(d, 180, 258, 40, (CREAM[0], CREAM[1], CREAM[2]))
    # 전경: 크게 잘린 헤드셋(아래)
    d.arc([-60, 520, 200, 760], 200, 340, fill=INK, width=12); d.arc([-60, 520, 200, 760], 200, 340, fill=STEEL[1], width=8)
    d.ellipse([-30, 560, 50, 660], fill=NIGHT[2], outline=INK); d.ellipse([-14, 576, 34, 644], fill=NIGHT[0], outline=INK)
    paste(im, CLIP, 262, 540)
    return im

def ov_board(o, t):
    ts = step(t)
    if ts < 13.8:
        y = int(-150 + 150 * out_back(seg(ts, 11.0, 11.4)))
        s = sign(o, [60, 14 + y, 300, 96 + y], "쌍점 없이 네 자리"); text(s, (180, 54 + y), "앞 두 자리 = 시, 뒤 = 분", INK, px.FB11, "mt")
    elif ts < 16.6:
        y = int(-170 + 170 * out_back(seg(ts, 13.8, 14.2)))
        s = sign(o, [40, 14 + y, 320, 124 + y], "바꿔 읽기")
        for k, (a0, s_) in enumerate(((14.2, "▶ 오후 1시  → 1300"), (15.4, "▶ 밤 9시 반 → 2130"))):
            if ts >= a0: text(s, (84, 44 + y + k * 30), s_, INK if k == 0 else GOLD[0], px.FB11)
    elif ts < 19.4:
        y = int(-170 + 170 * out_back(seg(ts, 16.6, 17.0)))
        s = sign(o, [40, 14 + y, 320, 140 + y], "오후는 12를 더한다")
        y += 8
        text(s, (180, 40 + y), "오후 9시", INK, px.FB11, "mt")
        if ts >= 17.2: big(o, (180, 100 + y), "9+12" if ts < 18.0 else "21", GOLD[1] if ts >= 18.0 else CREAM[0], scale=2)
    elif ts < 31.0:   # 자정 (28~31)
        y = int(-150 + 150 * out_back(seg(ts, 28.0, 28.4)))
        s = sign(o, [60, 14 + y, 300, 96 + y], "자정 1분 전은 2359"); text(s, (180, 54 + y), "그다음 1분은 0000", INK, px.FB11, "mt")
    else:
        ov_end(o, t)

# ---------------- 4) 상황판 연표 (19.4~22.2초) ----------------
SHIP = sprite(70, 30, [([(0, 18), (70, 18), (62, 29), (6, 29)], STEEL), (("r", (20, 6, 44, 18)), STEEL), (("r", (30, 0, 36, 6)), STEEL)])
HELM = sprite(44, 30, [(("e", (4, 0, 40, 34)), OLIVE), (("r", (0, 20, 43, 29)), OLIVE)])
def years_x(y): return 44 + (y - 1900) * 5.4
def timeline(t):
    ts = step(t); im = ROOM.copy(); d = ImageDraw.Draw(im)
    panel(d, [18, 170, 342, 412], TEAL, bevel=2)
    for x in range(30, 340, 18): d.line([x, 176, x, 406], fill=TEAL[1])
    for y in range(182, 406, 18): d.line([24, y, 336, y], fill=TEAL[1])
    d.line([44, 330, 316, 330], fill=CREAM[1], width=3)
    for yr in range(1900, 1951, 10):
        x = years_x(yr); d.line([x, 324, x, 336], fill=CREAM[2], width=2); text(d, (x, 342), str(yr), CREAM[1], px.FB11, "mt")
    for yr, spr, a0, lb in ((1920, SHIP, 19.8, "미 해군 1920"), (1942, HELM, 20.6, "미 육군 1942")):
        if ts < a0: continue
        x = years_x(yr); u = out_back(seg(ts, a0, a0 + 0.3)); yy = 290 - 120 * (1 - u)
        d.line([x, 330, x, yy + 30], fill=GOLD[1], width=2); d.rectangle([x - 4, 326, x + 4, 334], fill=GREEN[1], outline=INK)
        paste(im, spr, x - spr.width // 2, yy - 4); d = ImageDraw.Draw(im)
        if ts >= a0 + 0.3: chip(im, (x, 210 if yr == 1920 else 246), lb, ramp=GOLD, anchor="m"); d = ImageDraw.Draw(im)
    d.arc([-60, 520, 200, 760], 200, 340, fill=INK, width=12); d.arc([-60, 520, 200, 760], 200, 340, fill=STEEL[1], width=8)
    d.ellipse([-30, 560, 50, 660], fill=NIGHT[2], outline=INK); d.ellipse([-14, 576, 34, 644], fill=NIGHT[0], outline=INK)
    paste(im, CLIP, 262, 540)
    return im

def ov_time(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 19.4, 19.8)))
    s = sign(o, [60, 14 + y, 300, 96 + y], "언제부터 썼을까"); text(s, (180, 54 + y), "미군은 해군이 먼저", INK, px.FB11, "mt")

# ---------------- 5) 시간대 글자 띠 (22.2~28.0초) ----------------
ZL = [("Z", 0), ("A", 1), ("B", 2), ("C", 3), ("D", 4), ("E", 5), ("F", 6), ("G", 7), ("H", 8), ("I", 9), ("K", 10), ("L", 11), ("M", 12)]
BX0, BW_, BY0, BY1 = 6, 27, 214, 420
def zones(t):
    ts = step(t); im = GRID.copy(); d = ImageDraw.Draw(im)
    if ts < 25.0: hi = 0
    else: hi = min(9, int(seg(ts, 25.2, 26.4) * 9.999))
    for k, (L, off) in enumerate(ZL):
        x0 = BX0 + k * BW_; rp = GOLD if k == hi else (TEAL if k % 2 else ((18, 30, 40), (30, 48, 62), (46, 72, 88)))
        panel(d, [x0, BY0, x0 + BW_ - 1, BY1], rp, bevel=1)
        text(d, (x0 + BW_ // 2, BY0 - 18), L, GOLD[2] if k == hi else CREAM[2], px.FB11, "mt")
        text(d, (x0 + BW_ // 2, BY1 + 6), f"+{off}", CREAM[1] if k == hi else TEAL[2], px.FB11, "mt")
    im = px.dither(im, [BX0, BY0 + 2, BX0 + len(ZL) * BW_, BY0 + 40], INK, 0.25); d = ImageDraw.Draw(im)
    # 경도선 느낌의 점선 + 해가 도는 방향 화살표
    for k in range(len(ZL)):
        for yy in range(BY0 + 50, BY1 - 10, 8): d.point((BX0 + k * BW_ + BW_ // 2, yy), fill=TEAL[2])
    d.line([40, 460, 320, 460], fill=TEAL[2], width=2); d.polygon([(320, 454), (332, 460), (320, 466)], fill=TEAL[2])
    text(d, (180, 468), "동쪽으로 갈수록 시각이 빠르다", TEAL[2], px.FB11, "mt")
    if ts < 25.0 and ts >= 22.6:
        x = BX0 + BW_ // 2; leader(d, [x, 300, 60, 150 + 10]); tag(im, (40, 146), "Z = 줄루, UTC 기준"); d = ImageDraw.Draw(im)
    if ts >= 26.4:   # 한국: 아군 초록 표지 + 레이더 핑
        k = 9; x = BX0 + k * BW_ + BW_ // 2; y = 318
        pr = 8 + 26 * (((t - 26.4) * 1.2) % 1); d.ellipse([x - pr, y - pr, x + pr, y + pr], outline=GREEN[2])
        d.rectangle([x - 7, y - 7, x + 7, y + 7], fill=GREEN[1], outline=INK); d.rectangle([x - 5, y - 5, x - 1, y - 1], fill=GREEN[2])
        leader(d, [x + 8, y, 300, 150 + 10]); tag(im, (W - 12, 146), "한국 UTC+9 = I", anchor="r"); d = ImageDraw.Draw(im)
    paste(im, RADIO, -30, 520); paste(im, CLIP, 262, 540)
    return im

def ov_zone(o, t):
    ts = step(t)
    if ts < 25.0:
        y = int(-150 + 150 * out_back(seg(ts, 22.2, 22.6)))
        s = sign(o, [50, 14 + y, 310, 96 + y], "끝에 붙는 글자 = 시간대"); text(s, (180, 54 + y), "0600Z = UTC 06시", INK, px.FB11, "mt")
    else:
        y = int(-150 + 150 * out_back(seg(ts, 25.0, 25.4)))
        s = sign(o, [60, 14 + y, 300, 120 + y], "한국이 속한 UTC+9")
        if ts >= 26.4: big(o, (180, 84 + y), "I", GOLD[1], scale=2); text(s, (214, 76 + y), "인디아", INK, px.FB11)
        else: big(o, (180, 84 + y), "?", CREAM[0], scale=2)

# ---------------- 6) 마지막 카드 (31~34초) ----------------
def ov_end(o, t):
    ts = step(t); u = out_back(seg(ts, 31.0, 31.5)); yy = int(14 - 220 * (1 - u))
    s = sign(o, [14, yy, 346, yy + 170], "같은 '6시'라도")
    text(s, (40, yy + 50), "아침 6시", INK, px.FB11); big(o, (240, yy + 56), "0600", GOLD[1], scale=2)
    text(s, (40, yy + 104), "저녁 6시", INK, px.FB11); big(o, (240, yy + 110), "1800", CREAM[0], scale=2)
    d = ImageDraw.Draw(o)
    if ts >= 32.0: stamp(d, 98, yy + 146, "혼동 없음", 1.0 if ts >= 32.0 + 2 / 12 else 1.25)

# ---------------- 타임라인 ----------------
CAPS = [(0, 2.6, "'0600 집합', 아침 6시일까 저녁 6시일까?", "0600"), (2.6, 5.4, "그냥 '6시'라고 하면 하루에 두 번이다", "두 번"),
        (5.4, 8.2, "그래서 군대는 하루를 24시간으로 센다", "24시간"), (8.2, 11.0, "아침 6시는 0600, 저녁 6시는 1800", "1800"),
        (11.0, 13.8, "쌍점 없이 네 자리, 앞 두 자리가 '시'", "네 자리"), (13.8, 16.6, "오후 1시는 1300, 밤 9시 반은 2130", "2130"),
        (16.6, 19.4, "오후 시각은 12를 더하면 끝", "12를 더하면"), (19.4, 22.2, "미군은 해군이 1920년, 육군이 1942년부터", "1942년"),
        (22.2, 25.0, "끝에 붙는 글자는 시간대, Z는 UTC 기준", "Z"), (25.0, 28.0, "한국이 속한 UTC+9의 글자는 I", "I"),
        (28.0, 31.0, "자정 1분 전은 2359, 그다음은 0000", "0000"), (31.0, T, "지금은 군대 시간으로 몇 시인가요?", "몇 시")]
SHAKES = [(1.0, 2), (5.4, 2), (11.5, 2), (29.2, 3), (32.0, 2)]
SFX = [(0.0, "whoosh_rise")] + [(0.45 + i * 0.1, "tick") for i in range(6)] + [(1.0, "lock_beep"), (1.2, "blip"), (1.4, "blip"), (2.6, "pop_low"),
       (2.8, "whoosh_soft")] + [(2.9 + i * 0.12, "tick") for i in range(12)] + [(4.4, "clank"), (4.6, "whoosh_rise"), (5.4, "pop_low"), (5.6, "radar_ping"),
       (6.8, "radar_ping"), (8.0, "lock_beep"), (8.2, "pop_low"), (8.4, "pop_8bit"), (9.4, "whoosh_soft"), (9.8, "pop_8bit"), (11.0, "pop_low"),
       (11.5, "clank"), (11.8, "blip"), (12.0, "blip"), (13.8, "pop_low"), (14.2, "tick"), (14.3, "tick"), (15.4, "tick"), (15.5, "tick"),
       (16.6, "pop_low"), (16.7, "tick"), (17.2, "blip"), (18.0, "coin_get"), (19.4, "pop_low"), (19.8, "pop_8bit"), (20.6, "pop_8bit"),
       (22.2, "pop_low"), (22.6, "blip"), (25.0, "pop_low")] + [(25.2 + i * 0.13, "tick") for i in range(9)] + [(26.4, "radar_ping"), (26.5, "lock_beep"),
       (28.0, "pop_low"), (29.2, "clank"), (29.22, "tick"), (31.0, "clank"), (32.0, "lock_beep"), (32.2, "jingle_up")]
SILENT = [(29.0, 29.2)]

ZIN = (4.6, 5.4)
def scene_at(t):
    if t < ZIN[0]:
        z = 1.0 + 0.05 * in_out(seg(t, 0, 4.6)) + (0.04 if 1.0 <= t < 1.2 else 0); return wall(t), 190, 330, z, ov_wall
    if t < ZIN[1]:   # 벽시계 문자판으로 파고듦(연속 줌)
        u = in_cubic(seg(t, ZIN[0], ZIN[1])); return wall(t), 190 + (CX_ - 190) * u, 330 + (CY_ - 330) * u, 1.05 + 4.5 * u, ov_wall
    if t < 11.0:
        z = 1 + 0.6 * (1 - out_cubic(seg(t, ZIN[1], ZIN[1] + 0.8))) + 0.04 * in_out(seg(t, 8.2, 11.0)); return dial(t), DX, DY, z, ov_dial
    if t < 19.4:
        return board(t), 180, 300, 1.0 + 0.05 * in_out(seg(t, 11.0, 19.4)), ov_board
    if t < 22.2:
        return timeline(t), 180, 300, 1.0 + 0.04 * in_out(seg(t, 19.4, 22.2)), ov_time
    if t < 28.0:
        return zones(t), 180, 320, 1.0 + 0.04 * in_out(seg(t, 22.2, 28.0)), ov_zone
    if t < 31.0:
        return board(t), 180, 260, 1.0 + 0.08 * in_out(seg(t, 28.0, 29.2)) - 0.08 * out_cubic(seg(t, 29.2, 30.0)), ov_board
    return board(t), 180, 300, 1.0, ov_board

def overlay(out, t, fn):
    """간판·칩: 카메라 줌·흔들림과 무관하게 화면에 고정(줌으로 글자가 잘리지 않게)"""
    h = Image.new("RGB", (W, H), (255, 0, 255)); fn(h, t)
    key = (np.asarray(h) == (255, 0, 255)).all(-1); O = np.asarray(out).copy(); U = np.asarray(px.up(h))
    K = np.repeat(np.repeat(~key, S, 0), S, 1); O[K] = U[K]; return Image.fromarray(O)

BOUNDS = [(10.7, 11.0), (19.1, 19.4), (21.9, 22.2), (27.7, 28.0)]
def frame(t):
    im, cx, cy, z, ov = scene_at(t); out = px.cam(px.limit(im, 18), cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: nim, ncx, ncy, nz, _ = scene_at(b + 0.001); out = px.dissolve(out, px.cam(px.limit(nim, 18), ncx, ncy, nz), seg(t, a, b))
    out = px.shake(out, t, SHAKES); out = overlay(out, t, ov); return px.hud(out, t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD125", SFX, SILENT, only=[0.2, 2, 3.4, 4.3, 7.0, 10.4, 12.4, 15.8, 18.4, 21.4, 24.0, 27.4, 29.6, 33.5])
    else: px.render_video(frame, T, OUT, "MD125", SFX, SILENT, bgm="daily2"); print("done")
