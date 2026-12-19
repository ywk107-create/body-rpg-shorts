"""MD104 병사 휴대폰 사용 (픽셀 v2, 33초, 군대 공감 원리) → out/MD104/MD104.mp4 + contact.png
사용: python mil/px_md104.py [--preview]
흐름: 0~2초 시계 17:59→18:00, 침대 위 폰이 켜짐 → 2019.4 전 부대 시범 → 2020.7.1 전면 시행 도장 → 24시간 문자판(평일 3시간·휴일 12시간 30분)
→ 폰 뒷면 카메라로 줌해 단면(보안 앱이 촬영 차단) → 2024 훈련병 주말 1시간·일과 후 원칙 유지 → 대비 숫자 + 질문.
사실은 정책브리핑·노컷뉴스·YTN·데일리안·주간경향 등 2곳 이상 확인된 것만(보관 장소·부대 출입 절차·징계는 뺌).
장비가 없는 편이라 px.sprite(도형 → 3단 명암·디더·외곽선)로 그린다. 카메라·입자 30fps, 물체 동작 12fps 스텝."""
import math, os, sys, random
from functools import lru_cache
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image, ImageDraw
import px
from px import (W, H, INK, NIGHT, STEEL, CREAM, GOLD, OLIVE, SEA, GLASSR, panel, screw, text, big, sign, tag, leader,
                seg, out_back, in_out, out_cubic, in_cubic, step, clamp, chip, burst, draw_parts, star, oval_shadow, sprite)
FPS, T = 30, 33.0
OUT = "out/MD104"
WALL = ((36, 34, 30), (62, 58, 50), (98, 92, 76))      # 생활관 벽
WOOD = ((52, 36, 24), (96, 68, 42), (146, 108, 66))    # 관물대·책상
BLUE = ((20, 40, 66), (50, 100, 150), (130, 190, 230))  # 켜진 화면 빛
RED = ((110, 26, 22), (190, 44, 34), (236, 96, 72))

def paste(im, spr, x, y): im.paste(spr, (int(x), int(y)), spr); return im

# ---------------- 소품 ----------------
@lru_cache(None)
def phone(on=0.0, back=False, w=90, h=170):
    """스마트폰(정면 또는 뒷면). on 0~1 화면 밝기 단계"""
    p = [(("r", (0, 0, w - 1, h - 1)), ((40, 44, 48), (70, 76, 82), (120, 128, 132)) if back else (INK, NIGHT[1], STEEL[1]))]
    if not back:
        sc = BLUE if on > 0.5 else ((INK, NIGHT[0], NIGHT[1]) if on <= 0 else (BLUE[0], BLUE[0], BLUE[1]))
        p.append((("r", (5, 12, w - 6, h - 14)), sc))
    else:
        m = int(w * 0.4); r_ = m // 2 - 6
        p += [(("r", (8, 8, 8 + m, 8 + 2 * m)), (INK, NIGHT[0], STEEL[0]))] + \
             [(("e", (8 + m // 2 - r_, 8 + m // 2 + k * m - r_, 8 + m // 2 + r_, 8 + m // 2 + k * m + r_)), GLASSR) for k in (0, 1)] + \
             [(("e", (16 + m, 14, 16 + m + m // 4, 14 + m // 4)), GOLD), (("r", (w // 2, h - 40, w - 20, h - 30)), STEEL)]
    spr = sprite(w, h, p, sh=3); d = ImageDraw.Draw(spr)
    if not back and on > 0.5:  # 켜진 화면: 시계 숫자 + 앱 아이콘 칸
        for k in range(8): x0 = 12 + (k % 4) * ((w - 24) // 4); y0 = 70 + (k // 4) * 26; d.rectangle([x0, y0, x0 + 12, y0 + 12], fill=(CREAM[1] if k % 3 else GOLD[1]) + (255,), outline=INK + (255,))
        text(d, (w // 2, 28), "18:00", CREAM[2] + (255,), px.FB11, "mt")
    return spr

def room(fy=470, night=True):
    """생활관: 벽 패널 + 창문(밤하늘/달) + 관물대 + 벽시계 자리 + 바닥 원근 + 슬리퍼"""
    im = px.canvas(WALL[0]); d = ImageDraw.Draw(im)
    for y in range(0, fy, 60):
        for x in range(0, W, 120): panel(d, [x, y, x + 119, y + 59], WALL, bevel=1)
    panel(d, [210, 150, 340, 290], WOOD, bevel=2); d.rectangle([218, 158, 332, 282], fill=SEA[0] if night else SEA[2], outline=INK)  # 창
    if night: d.ellipse([294, 170, 314, 190], fill=CREAM[1], outline=INK); [d.point((230 + k * 23 % 100, 200 + k * 17 % 70), fill=CREAM[2]) for k in range(9)]
    im = px.dither(im, [218, 240, 332, 282], SEA[1], 0.4); d = ImageDraw.Draw(im)
    d.line([275, 158, 275, 282], fill=WOOD[1], width=3); d.line([218, 220, 332, 220], fill=WOOD[1], width=3)
    for k in range(3):  # 관물대(왼쪽 위 선반 칸)
        panel(d, [10 + k * 62, 120, 68 + k * 62, 290], WOOD, bevel=2); d.rectangle([16 + k * 62, 130, 62 + k * 62, 200], fill=WOOD[0], outline=INK)
        panel(d, [18 + k * 62, 160, 60 + k * 62, 198], OLIVE, bevel=1)  # 개어 둔 모포
        d.rectangle([34 + k * 62, 236, 44 + k * 62, 242], fill=STEEL[1], outline=INK)
    d.rectangle([0, fy, W, H], fill=WOOD[0]); d.line([0, fy, W, fy], fill=INK, width=2)
    for k in range(1, 9): y = fy + int(k * k * 2.2); d.line([0, y, W, y], fill=WOOD[1] if k % 2 else INK)
    for x in (60, 92):  # 슬리퍼 한 켤레(바닥 소품)
        d.ellipse([x, 612, x + 26, 624], fill=SEA[1], outline=INK); d.line([x + 6, 614, x + 20, 614], fill=SEA[2])
    return im

def wall_clock(im, cx, cy, r, hh, mm):
    d = ImageDraw.Draw(im); d.ellipse([cx - r + 3, cy - r + 3, cx + r + 3, cy + r + 3], fill=INK)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=STEEL[1], outline=INK); d.ellipse([cx - r + 4, cy - r + 4, cx + r - 4, cy + r - 4], fill=CREAM[1], outline=INK)
    d.arc([cx - r + 4, cy - r + 4, cx + r - 4, cy + r - 4], 200, 250, fill=CREAM[2], width=3)
    for k in range(12): a = math.radians(k * 30 - 90); d.line([cx + math.cos(a) * (r - 6), cy + math.sin(a) * (r - 6), cx + math.cos(a) * (r - 11), cy + math.sin(a) * (r - 11)], fill=INK, width=2)
    am = math.radians(mm * 6 - 90); ah = math.radians((hh % 12 + mm / 60) * 30 - 90)
    d.line([cx, cy, cx + math.cos(ah) * r * 0.5, cy + math.sin(ah) * r * 0.5], fill=INK, width=3)
    d.line([cx, cy, cx + math.cos(am) * r * 0.78, cy + math.sin(am) * r * 0.78], fill=GOLD[0], width=2); d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=INK)

def bunk(d, x0, y0, x1, y1):
    """2층 침대(중경 주인공, 화면 너비 80%): 쇠 기둥 + 매트리스 + 모포"""
    for x in (x0, x1 - 10): panel(d, [x, y0, x + 10, y1], STEEL, bevel=1)
    for yy in (y0 + 40, y0 + 170):
        panel(d, [x0 + 10, yy, x1 - 10, yy + 12], STEEL, bevel=1)
        panel(d, [x0 + 12, yy - 26, x1 - 12, yy], OLIVE, bevel=2); d.line([x0 + 40, yy - 24, x0 + 40, yy - 2], fill=OLIVE[0])
        panel(d, [x0 + 14, yy - 34, x0 + 64, yy - 22], CREAM, bevel=1)  # 베개

def ladder_fg(im):
    """전경: 크게 잘린 침대 기둥·사다리(오른쪽 모서리)"""
    d = ImageDraw.Draw(im); panel(d, [W - 30, 0, W + 10, H], STEEL, bevel=3)
    for y in range(40, H, 70): panel(d, [W - 60, y, W - 30, y + 10], STEEL, bevel=1)
    return im

# ---------------- 1) 17:59 → 18:00, 폰이 켜진다 ----------------
BG1 = room(470); ON = 2.0
GLOW = burst(3, ON, 24, 180, 420, 90, -90, 70, 20, 1.0)
def evening(t):
    im = BG1.copy(); d = ImageDraw.Draw(im); ts = step(t)
    mm = 59 if t < ON else 0; hh = 17 if t < ON else 18
    wall_clock(im, 150, 60, 34, hh, mm + (ts / ON) * 0.9 if t < ON else 0); d = ImageDraw.Draw(im)
    im = oval_shadow(im, 180, 472, 160, 7, 0.65); d = ImageDraw.Draw(im); bunk(d, 24, 230, 336, 470)
    on = 1.0 if ts >= ON else 0.0; pw, ph_ = (96, 160) if not (ON <= ts < ON + 0.17) else (104, 150)
    ph = phone(on, False, pw, ph_)
    pr = ph.rotate(90, expand=True)  # 모포 위에 누워 있는 폰
    if on:
        im = px.dither(im, [80, 360, 300, 430], BLUE[1], 0.35 * (1 - 0.5 * seg(t, ON, ON + 1.5)))  # 화면 빛이 모포에 번짐(디더)
    im = paste(im, pr, 180 - pr.width // 2, 400 - pr.height // 2 + (6 if ON <= ts < ON + 0.17 else 0)); d = ImageDraw.Draw(im)
    draw_parts(d, GLOW, t, BLUE)
    if ON <= t < ON + 0.15: star(d, 180, 392, 30, BLUE)
    # 진동: 켜진 뒤 0.5초 동안 좌우 1px 떨림 줄
    if ON <= t < ON + 0.6 and int(t * 30) % 2: d.line([110, 380, 104, 380], fill=CREAM[2]); d.line([250, 380, 256, 380], fill=CREAM[2])
    im = ladder_fg(im)
    y = int(-8 + 8 * out_back(seg(ts, 0.0, 0.3)))
    s = sign(im, [190, 18 + y, 346, 132 + y], "평일 일과 후")
    hhmm = "18:00" if t >= ON else f"17:{59:02d}"; c = GOLD[1] if t >= ON else CREAM[0]
    bx = big(im, (268, 74 + y), hhmm, c, scale=2)
    if ts >= 2.6: text(s, (268, 108 + y), "~ 21:00", INK, px.FB11, "mt")
    return im

# ---------------- 2) 달력: 2019.4 시범 → 2020.7.1 전면 시행 ----------------
BG2 = room(500); STAMP = 9.6
def desk(d):
    panel(d, [0, 470, W, 520], WOOD, bevel=3)  # 책상 앞판(전경)
    d.rectangle([20, 452, 52, 470], fill=CREAM[1], outline=INK); d.rectangle([24, 446, 48, 452], fill=STEEL[1], outline=INK)  # 머그컵
    d.line([290, 466, 340, 456], fill=GOLD[1], width=3); d.point((341, 456), fill=INK)  # 펜
def calendar(t):
    im = BG2.copy(); d = ImageDraw.Draw(im); ts = step(t)
    # 코르크판 + 메모(배경 소품)
    panel(d, [16, 40, 190, 150], WOOD, bevel=2); d.rectangle([22, 46, 184, 144], fill=EARTH_C, outline=INK)
    for k, (x, y) in enumerate(((30, 56), (90, 70), (140, 52), (60, 104))): d.rectangle([x, y, x + 34, y + 28], fill=CREAM[1] if k % 2 else GOLD[2], outline=INK); d.point((x + 17, y + 2), fill=RED[1])
    # 탁상 달력(주인공, 넓게): 장이 넘어감(12fps)
    im = oval_shadow(im, 180, 470, 150, 6, 0.7); d = ImageDraw.Draw(im)
    pages = [("2019", "4월", "전 부대 시범"), ("2020", "7월", "1일 전면 시행")]
    k = 0 if ts < 8.4 else 1; flip = seg(ts, 8.2, 8.5)
    d.polygon([(40, 470), (60, 230), (300, 230), (320, 470)], fill=STEEL[0], outline=INK)  # 받침
    panel(d, [50, 220, 310, 460], CREAM, bevel=3)
    for x in range(70, 300, 24): d.ellipse([x, 212, x + 8, 228], fill=STEEL[1], outline=INK)  # 고리
    yr, mo, sub = pages[k]
    if 8.2 <= ts < 8.5:  # 넘어가는 장(위로 접히며 짧아짐)
        hh = int(240 * (1 - flip)); panel(d, [50, 220, 310, 220 + max(4, hh)], CREAM, bevel=2)
    else:
        d.rectangle([60, 232, 300, 262], fill=RED[1], outline=INK); text(d, (180, 238), f"{yr}년", CREAM[2], px.FB22 if False else px.FB11, "mt")
        big(im, (180, 316), mo, INK, scale=3, shadow=None)
        d = ImageDraw.Draw(im)
        for r in range(4):
            for c in range(7): d.rectangle([66 + c * 33, 370 + r * 20, 92 + c * 33, 386 + r * 20], outline=CREAM[0])
        if k == 1: d.rectangle([66 + 2 * 33, 370, 92 + 2 * 33, 386], fill=GOLD[1], outline=INK)  # 1일 칸
        text(d, (180, 262 + 4), "", INK)
    desk(d)
    if ts >= STAMP:  # 도장 쾅: 크게 → 제자리(squash)
        u = out_back(seg(ts, STAMP, STAMP + 0.25), 3.0); sc = 1.6 - 0.6 * u
        sq = 0.8 if STAMP <= ts < STAMP + 0.17 else 1.0
        w_, h_ = int(150 * sc), int(56 * sc * sq); cx, cy = 230, 400
        st_ = sprite(w_ + 2, h_ + 2, [(("r", (0, 0, w_, h_)), RED)], sh=3).rotate(-12, expand=True)
        im = paste(im, st_, cx - st_.width // 2, cy - st_.height // 2); d = ImageDraw.Draw(im)
        text(d, (cx, cy - 8), "전면 시행", CREAM[2], px.FB11, "mt")
        if STAMP <= t < STAMP + 0.15: star(d, cx, cy, 40, RED)
    y = int(-160 + 160 * out_back(seg(ts, 6.2, 6.7)))
    s = sign(im, [196, 20 + y, 346, 120 + y], None)
    big(im, (271, 58 + y), pages[k][0], GOLD[1] if k else GOLD[0], scale=2); text(s, (271, 90 + y), pages[k][2], INK, px.FB11, "mt")
    if ts >= 11.0: chip(im, (196, 130), "일과 후에만", anchor="l")
    return im
EARTH_C = (110, 80, 50)

# ---------------- 3) 24시간 문자판: 평일 3시간 · 휴일 12시간 30분 ----------------
BG3 = room(500, night=False); C3 = (180, 330); R3 = 140
def dial(t):
    im = BG3.copy(); d = ImageDraw.Draw(im); ts = step(t); cx, cy = C3
    im = oval_shadow(im, cx, 500, 130, 7, 0.7); d = ImageDraw.Draw(im)
    d.rectangle([cx - 6, cy + R3, cx + 6, 500], fill=STEEL[0], outline=INK)  # 받침대
    d.ellipse([cx - R3 + 5, cy - R3 + 5, cx + R3 + 5, cy + R3 + 5], fill=INK)
    d.ellipse([cx - R3, cy - R3, cx + R3, cy + R3], fill=STEEL[1], outline=INK); d.ellipse([cx - R3 + 8, cy - R3 + 8, cx + R3 - 8, cy + R3 - 8], fill=CREAM[1], outline=INK)
    d.arc([cx - R3 + 8, cy - R3 + 8, cx + R3 - 8, cy + R3 - 8], 200, 250, fill=CREAM[2], width=4)
    A = lambda h: -90 + h * 15  # 24시간: 0시가 위
    hol = out_cubic(seg(t, 15.8, 17.4)); wk = out_back(seg(t, 13.3, 14.3), 1.6)
    if hol > 0: d.pieslice([cx - R3 + 22, cy - R3 + 22, cx + R3 - 22, cy + R3 - 22], A(8.5), A(8.5 + 12.5 * hol), fill=SEA[2], outline=INK)
    if wk > 0: d.pieslice([cx - R3 + 34, cy - R3 + 34, cx + R3 - 34, cy + R3 - 34], A(18), A(18 + 3 * min(wk, 1.08)), fill=GOLD[1], outline=INK)
    d.ellipse([cx - 40, cy - 40, cx + 40, cy + 40], fill=CREAM[1], outline=INK)
    for h in range(24):
        a = math.radians(A(h)); r0, r1 = R3 - 10, R3 - (20 if h % 6 == 0 else 15)
        d.line([cx + math.cos(a) * r0, cy + math.sin(a) * r0, cx + math.cos(a) * r1, cy + math.sin(a) * r1], fill=INK, width=2)
        if h % 6 == 0: text(d, (cx + math.cos(a) * (R3 - 32), cy + math.sin(a) * (R3 - 32) - 6), str(h), INK, px.FB11, "mt")
    # 돌아가는 바늘(12fps 스텝)
    hh = 18 + 3 * seg(ts, 13.3, 15.0) if ts < 15.8 else 8.5 + 12.5 * seg(ts, 15.8, 17.4); a = math.radians(A(hh))
    d.line([cx, cy, cx + math.cos(a) * (R3 - 26), cy + math.sin(a) * (R3 - 26)], fill=INK, width=3); d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=GOLD[0], outline=INK)
    for sx, sy in ((cx - 98, cy - 98), (cx + 98, cy - 98)): screw(d, sx, sy)
    im = ladder_fg(im)
    y = int(-160 + 160 * out_back(seg(ts, 13.0, 13.5)))
    s = sign(im, [20, 20 + y, 200, 130 + y], "평일")
    n = 3 if t >= 14.3 else int(3 * seg(t, 13.3, 14.3)); bx = big(im, (96, 80 + y), f"{n}", GOLD[1], scale=3); text(s, (bx[2] + 4, bx[3] - 14), "시간", INK, px.FB11)
    if ts >= 15.8:
        y2 = int(-160 + 160 * out_back(seg(ts, 15.8, 16.3)))
        s2 = sign(im, [206, 20 + y2, 346, 130 + y2], "휴일"); text(s2, (276, 54 + y2), "12시간", INK, px.FB22, "mt"); text(s2, (276, 84 + y2), "30분", INK, px.FB11, "mt")
        text(s2, (276, 104 + y2), "08:30~21:00", INK, px.FB11, "mt")
    if ts >= 14.5: chip(im, (24, 486), "평일 18:00~21:00", anchor="l")
    if ts >= 17.8: chip(im, (W - 40, 516), "2026년 12월 기준", ramp=STEEL, anchor="r")
    return im

# ---------------- 4) 폰 뒷면 → 카메라 단면: 보안 앱이 촬영을 막는다 ----------------
BG4 = room(520)
def back(t):
    im = BG4.copy(); d = ImageDraw.Draw(im); ts = step(t)
    im = px.dither(im, [0, 0, W, H], INK, 0.35); d = ImageDraw.Draw(im)  # 방을 어둡게 눌러 폰을 띄움
    rot = 3 * math.sin(ts * 1.6); ph = phone(0, True, 250, 470).rotate(rot, expand=True, resample=Image.NEAREST)
    im = oval_shadow(im, 180, 590, 120, 7, 0.75); im = paste(im, ph, 180 - ph.width // 2, 80 + int(4 * math.sin(ts * 2)))
    im = px.dither(im, [180, 300, 210, 540], (120, 128, 132), 0.22); im = px.dither(im, [216, 300, 226, 540], (120, 128, 132), 0.22)  # 뒷면 유리 반사(디더 띠)
    d = ImageDraw.Draw(im)
    for k in range(3): x = 30 + k * 130; d.rectangle([x, 560, x + 40, 572], fill=WOOD[1], outline=INK)  # 책상 위 소품 자국
    y = int(-160 + 160 * out_back(seg(ts, 19.6, 20.1)))
    s = sign(im, [196, 20 + y, 346, 96 + y], None); text(s, (271, 38 + y), "부대 안에서", INK, px.FB11, "mt"); text(s, (271, 58 + y), "카메라는?", INK, px.FB22, "mt")
    return im
LENS = (113, 150)  # 뒷면 위 첫 렌즈(줌 중심)
LOCK = 23.2
def section(t):
    """카메라 모듈 단면: 유리 → 렌즈 3장 → 이미지 센서 → 기판. 보안 앱이 셔터를 잠금"""
    im = px.canvas(NIGHT[0]); im = px.dither(im, [0, 0, W, H], NIGHT[1], 0.3); d = ImageDraw.Draw(im); ts = step(t)
    # 몸체 단면(잘린 면: 위 테두리 + 층)
    panel(d, [20, 150, 340, 520], (INK, NIGHT[1], STEEL[1]), bevel=4)
    for k, (y0, y1, rp, nm) in enumerate(((168, 186, GLASSR, "보호 유리"), (380, 410, (STEEL[0], STEEL[1], STEEL[2]), "기판"), (414, 500, OLIVE, "배터리"))):
        panel(d, [34, y0, 326, y1], rp, bevel=1)
    for k in range(3): y0 = 200 + k * 34; d.ellipse([90 + k * 6, y0, 270 - k * 6, y0 + 22], fill=GLASSR[1], outline=INK); d.arc([96 + k * 6, y0 + 2, 264 - k * 6, y0 + 20], 190, 260, fill=GLASSR[2], width=2)
    panel(d, [120, 312, 240, 340], (INK, SEA[1], SEA[2]), bevel=1)  # 이미지 센서
    for x in range(126, 236, 8): d.line([x, 316, x, 336], fill=SEA[0])
    # 빛줄기: 잠기기 전엔 센서까지, 잠긴 뒤엔 셔터에서 막힘(30fps 흐름)
    stop = 312 if ts < LOCK else 296
    for k in range(5):
        x = 140 + k * 20; yy = 120 + ((t * 120 + k * 30) % (stop - 120)); d.line([x, yy, x, yy + 10], fill=GOLD[2])
    if ts >= LOCK:  # 셔터 판이 양쪽에서 닫힘(squash)
        u = out_back(seg(ts, LOCK, LOCK + 0.2), 2.4); w_ = int(62 * min(u, 1.1))
        panel(d, [118, 290, 118 + w_, 304], RED, bevel=1); panel(d, [242 - w_, 290, 242, 304], RED, bevel=1)
        if LOCK <= t < LOCK + 0.15: star(d, 180, 296, 30, RED)
        # 자물쇠 아이콘
        lu = out_back(seg(ts, LOCK + 0.2, LOCK + 0.6)); ly = int(560 - 30 * lu)
        lk = sprite(70, 70, [(("e", (14, 0, 56, 40)), STEEL), (("e", (24, 10, 46, 34)), (INK, INK, INK)), (("r", (6, 26, 64, 68)), GOLD)])
        im = paste(im, lk, 145, ly - 70); d = ImageDraw.Draw(im); d.rectangle([33 + 145, ly - 26, 37 + 145, ly - 14], fill=INK)
    if ts >= 21.0:
        for i, (lx, ly_, tx, ty, nm) in enumerate(((270, 210, 300, 120, "렌즈"), (240, 326, 300, 352, "이미지 센서"), (60, 400, 26, 540, "기판"))):
            if ts >= 21.0 + i * 0.3: d = ImageDraw.Draw(im); leader(d, [lx, ly_, tx, ty + 8], NIGHT[2] if ts >= LOCK else GOLD[1]); tag(im, (tx, ty), nm, on=ts < LOCK, anchor="r" if tx > 200 else "l")
    if ts >= LOCK + 0.4: d = ImageDraw.Draw(im); leader(d, [120, 298, 60, 250]); tag(im, (30, 234), "보안 앱: 촬영 차단")
    y = int(-160 + 160 * out_back(seg(ts, 22.4, 22.9)))
    s = sign(im, [30, 20 + y, 330, 96 + y], "카메라 모듈 단면"); text(s, (180, 64 + y), "빛이 센서까지 못 간다", INK, px.FB11, "mt")
    return im

# ---------------- 5) 2024 훈련병 주말 1시간 · 원칙 유지 ----------------
BG5 = room(470)
def weekend(t):
    im = BG5.copy(); d = ImageDraw.Draw(im); ts = step(t)
    im = oval_shadow(im, 180, 472, 160, 7, 0.65); d = ImageDraw.Draw(im); bunk(d, 24, 230, 336, 470)
    # 주간 일정판(중경 위): 월~일 7칸, 토·일에 1시간 칸이 켜짐(12fps 순서대로)
    panel(d, [16, 150, 320, 226], WOOD, bevel=2)
    for i, nm in enumerate("월화수목금토일"):
        x = 24 + i * 41; on = i >= 5 and ts >= 26.6 + (i - 5) * 0.25
        panel(d, [x, 160, x + 38, 216], GOLD if on else (NIGHT[0], NIGHT[1], NIGHT[2]), bevel=1)
        text(d, (x + 19, 166), nm, INK if on else CREAM[0], px.FB11, "mt")
        if on: text(d, (x + 19, 190), "1h", INK, px.FB11, "mt")
    ph = phone(1.0, False, 70, 124).rotate(90, expand=True); im = paste(im, ph, 180 - ph.width // 2, 404)
    im = px.dither(im, [110, 390, 250, 440], BLUE[1], 0.25)
    im = ladder_fg(im)
    y = int(-160 + 160 * out_back(seg(ts, 26.0, 26.5)))
    s = sign(im, [24, 18 + y, 336, 132 + y], "2024년 발표")
    big(im, (110, 82 + y), "훈련병", GOLD[1], scale=2); text(s, (256, 64 + y), "주말 하루", INK, px.FB11, "mt"); text(s, (256, 84 + y), "1시간", INK, px.FB22, "mt")
    if ts >= 28.6: chip(im, (180, 240), "병사는 '일과 후' 원칙 유지", anchor="m")
    if ts >= 30.8:  # 대비 숫자 한 줄
        u = out_back(seg(ts, 30.8, 31.3)); yy = int(530 + 60 * (1 - u))
        s2 = sign(im, [14, yy, 346, yy + 40], None, chains=False); text(s2, (180, yy + 13), "평일 3시간 · 휴일 12시간 30분", INK, px.FB11, "mt")
    return im

# ---------------- 타임라인 ----------------
CAPS = [(0, 2.4, "오후 6시 땡, 병사 폰이 켜진다?", "6시"), (2.4, 4.4, "평일 일과 후 18시~21시", "18시~21시"),
        (4.4, 6.2, "이건 언제부터 됐을까?", "언제부터"), (6.2, 8.4, "2019년 4월, 전 부대 시범", "2019년 4월"),
        (8.4, 11.0, "2020년 7월 1일 전면 시행", "7월 1일"), (11.0, 13.0, "일과를 마친 뒤에만 쓴다", "마친 뒤"),
        (13.0, 15.8, "평일은 하루 3시간", "3시간"), (15.8, 19.6, "휴일은 오전 8시 30분부터 밤 9시", "8시 30분"),
        (19.6, 22.4, "부대 안에서 카메라는?", "카메라"), (22.4, 26.0, "보안 앱이 촬영 기능을 막는다", "보안 앱"),
        (26.0, 28.6, "2024년엔 훈련병도 주말 1시간", "훈련병"), (28.6, 30.8, "병사는 일과 후 원칙 그대로", "그대로"),
        (30.8, T, "하루 3시간, 충분할까요?", "3시간")]
SHAKES = [(ON, 3), (STAMP, 3), (LOCK, 2)]
SFX = [(0.0, "whoosh_soft"), (0.05, "pop_low")] + [(0.2 + i * 0.3, "tick") for i in range(6)] + \
      [(ON, "zap"), (ON, "hit_crunch"), (ON + 0.1, "blip"), (2.6, "blip_soft"), (4.4, "pop_8bit"), (6.0, "whoosh_soft"), (6.2, "pop_low"),
       (8.2, "whoosh_soft"), (8.5, "pop_low"), (STAMP, "hit_crunch"), (STAMP + 0.02, "boom"), (11.0, "blip"), (12.8, "whoosh_soft"), (13.0, "pop_low")] + \
      [(13.3 + i * 0.25, "tick") for i in range(7)] + [(14.3, "coin_get"), (15.8, "pop_low")] + [(15.8 + i * 0.13, "tick") for i in range(12)] + \
      [(17.8, "blip"), (19.4, "whoosh_rise"), (19.6, "pop_low"), (21.0, "pop_8bit"), (21.3, "pop_8bit"), (21.6, "pop_8bit"), (22.4, "pop_low"),
       (LOCK, "clank"), (LOCK, "hit_crunch"), (LOCK + 0.4, "lock_beep"), (25.8, "whoosh_soft"), (26.0, "pop_low"), (26.6, "blip"), (26.85, "blip"),
       (28.6, "blip_soft"), (30.8, "coin_get"), (31.3, "jingle_up")]
SILENT = [(ON - 0.2, ON), (STAMP - 0.2, STAMP), (LOCK - 0.2, LOCK)]

def scene_at(t):
    if t < 6.2:  # 0초부터 천천히 침대 위 폰으로 밀고 들어감
        z = 1.0 + 0.10 * in_out(seg(t, 0, 6.2)); return evening(t), 180, 300 + 40 * in_out(seg(t, 0, 6.2)), z
    if t < 13.0:
        z = 1.12 - 0.12 * out_cubic(seg(t, 6.2, 7.2)) + 0.05 * seg(t, 9.6, 13.0); return calendar(t), 180, 320, z
    if t < 19.6:
        z = 1.1 - 0.1 * out_cubic(seg(t, 13.0, 14.0)) + 0.04 * seg(t, 15.8, 19.6); return dial(t), 180, 320, z
    if t < 22.0:  # 폰 뒷면 → 렌즈로 파고듦(연속 줌)
        u = in_out(seg(t, 21.0, 22.0)); z = 1.0 + 0.04 * seg(t, 19.6, 21.0) + 5.5 * in_cubic(seg(t, 21.0, 22.0))
        return back(t), 180 + (LENS[0] - 180) * u, 320 + (LENS[1] - 320) * u, z
    if t < 26.0:
        z = 1 + 1.5 * (1 - out_cubic(seg(t, 22.0, 22.8))) + 0.04 * seg(t, 22.8, 26.0); return section(t), 180, 320, z
    z = 1.06 - 0.06 * out_cubic(seg(t, 26.0, 27.0)) + 0.04 * in_out(seg(t, 29.0, T)); return weekend(t), 180, 320, z

BOUNDS = [(5.9, 6.2), (12.7, 13.0), (19.3, 19.6), (21.7, 22.0), (25.7, 26.0)]
def frame(t):
    im, cx, cy, z = scene_at(t); out = px.cam(im, cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: nim, ncx, ncy, nz = scene_at(b + 0.001); out = px.dissolve(out, px.cam(nim, ncx, ncy, nz), seg(t, a, b))
    return px.hud(px.shake(out, t, SHAKES), t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD104", SFX, SILENT, only=[0, 2, 5, 7, 10, 14.6, 18, 20.5, 23.8, 27, 32.9])
    else: px.render_video(frame, T, OUT, "MD104", SFX, SILENT, bgm="daily2"); print("done")
