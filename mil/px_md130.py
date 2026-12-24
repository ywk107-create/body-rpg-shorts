"""MD130 총알은 초속 920m, 총은 왜 뒤로? 반동의 진짜 원리 (원리 과학, 픽셀 v2, 34초) → out/MD130/MD130.mp4 + contact.png
사용: python mil/px_md130.py [--preview]
흐름: 0초 해 질 녘 사격장, 모래주머니에 걸친 소총 사격(간판 920 m/s 카운터, 전경 = 사수 어깨·헬멧) → 실험대: 용수철 사이 작은 수레·큰 수레(작용·반작용)
→ 약실 단면: 화약 가스가 총알은 앞으로, 노리쇠·몸통은 뒤로 → 저울: 총알 약 4g / K2 3kg 남짓 → 800칸 격자(800배 넘게)
→ 전술 격자 경주: 1초 뒤 총알 920m / 총 약 1m → 사격장에서 총구로 줌인 = 총구 단면(가스 분출, 뒤로 미는 화살)
→ 어깨에서 떨어진 총(틈, 혼자 튀어 어깨를 침) / 꽉 붙인 총(총과 몸이 함께 조금) → 총만 vs 총+몸 막대 → 마지막 도장.
사실: 위키백과 Recoil·Physics of firearms(운동량 보존, V=mv/M, 가스 분출이 반동을 더함, 사수의 몸이 받침대, 총이 무거우면 반동 감소)
+ 위키백과 K2 소총(한·영: 총구속도 920m/s, 무게) + 5.56×45mm NATO(SS109 4g). 초속 약 1m는 0.004kg×920m/s÷3.3kg 계산(총알만, 가스 제외).
총·사수·사격장은 개략 그림. 간판·칩은 카메라 뒤 고정층."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px
from px import (W, H, S, INK, NIGHT, STEEL, CREAM, GOLD, OLIVE, DECKR, panel, screw, text, big, sign, tag, leader,
                seg, out_back, in_out, out_cubic, in_cubic, step, clamp, chip, burst, draw_parts, star, oval_shadow, dotted, sprite, smoke)
from px_md109 import rifle
FPS, T = 30, 34.0
OUT = "out/MD130"
DUSK = ((34, 30, 40), (78, 62, 66), (170, 112, 76))
EARTH = ((46, 36, 26), (86, 68, 46), (132, 108, 74))
TAC = ((10, 20, 18), (22, 40, 36), (44, 78, 66))
RED = ((110, 26, 22), (190, 44, 34), (236, 96, 72))
ALLY = ((30, 70, 40), (56, 130, 70), (120, 190, 120))
COPPER = ((110, 60, 30), (176, 104, 54), (230, 160, 100))
SKIN = ((92, 70, 56), (150, 110, 80), (196, 156, 118))
_YS, _XS = np.mgrid[0:H, 0:W]
def paste(im, spr, x, y): im.paste(spr, (int(x), int(y)), spr); return im
RK = 0.7; RIF = rifle("K2", RK)             # 231x67, 총구 (225,24), 개머리판 끝 (2, 18~45)
MZX, MZY = int(322 * RK), int(34 * RK)
RIF_S = rifle("K2", 0.42)

# ---------------- 1) 사격장 (0~2.8초, 19.6~20.2초, 22.4~34초) ----------------
RX, RY = 122, 300
def range_bg():
    im = px.canvas(DUSK[1]); im = px.dither(im, [0, 0, W, 150], DUSK[0], 0.55); im = px.dither(im, [0, 200, W, 260], DUSK[2], 0.3); d = ImageDraw.Draw(im)
    berm = [(0, 270)] + [(x, 250 - 10 * abs(math.sin(x / 40))) for x in range(0, W + 10, 10)] + [(W, 270)]
    d.polygon(berm + [(W, 300), (0, 300)], fill=EARTH[0], outline=INK)
    for k, x in enumerate((220, 262, 304)):                                       # 먼 표적
        d.line([x, 246, x, 262], fill=EARTH[2]); d.rectangle([x - 8, 226, x + 8, 248], fill=CREAM[1], outline=INK); d.ellipse([x - 4, 232, x + 4, 242], outline=RED[1])
    d.rectangle([0, 270, W, H], fill=EARTH[1]); im = px.dither(im, [0, 270, W, 320], EARTH[0], 0.45); d = ImageDraw.Draw(im)
    for x in range(-200, W, 60): d.line([180, 270, x, H], fill=EARTH[0])          # 사로 선
    d.rectangle([150, 400, W, 412], fill=DECKR[2], outline=INK); d.rectangle([150, 412, W, 418], fill=DECKR[0])   # 사대(탁자)
    for x in (170, 330): d.rectangle([x, 418, x + 10, 520], fill=DECKR[1], outline=INK)
    im = px.dither(im, [140, 520, W, 540], INK, 0.5); d = ImageDraw.Draw(im)
    for k, (x, y) in enumerate(((250, 384), (296, 386), (272, 364))):              # 모래주머니
        d.rounded_rectangle([x - 26, y - 4, x + 26, y + 20], 8, fill=EARTH[2], outline=INK); d.line([x - 20, y, x + 18, y], fill=CREAM[0])
    d.rectangle([300, 384, 340, 400], fill=OLIVE[0], outline=INK); d.rectangle([304, 380, 336, 384], fill=GOLD[0])   # 탄약통
    return im
RANGE = range_bg()

TORSO = sprite(170, 420, [([(0, 90), (60, 60), (128, 74), (136, 130), (150, 420), (0, 420)], OLIVE),        # 몸통(어깨 앞 = x≈128~136, y≈80~130)
                          ([(60, 40), (126, 40), (128, 70), (66, 74)], SKIN),                                 # 얼굴(뺨이 개머리판 위)
                          (("e", (52, 0, 132, 52)), (INK, NIGHT[2], STEEL[1])), (("r", (120, 30, 142, 38)), (INK, NIGHT[2], STEEL[1])),   # 헬멧·챙
                          ([(118, 52), (124, 50), (124, 58), (118, 58)], (INK, INK, INK))], sh=6)             # 눈
def shooter(im, dx):
    """전경: 사수(왼쪽, 아래가 크게 잘림). 어깨 앞이 개머리판 끝(RX, RY+18~45)에 닿게. dx = 반동으로 함께 밀린 양"""
    paste(im, TORSO, RX - 132 + dx, RY - 64)
def arms(d, dx, rx):
    """사수의 두 팔: 방아쇠 손(손잡이) · 앞손(손잡이 덮개 아래)"""
    sx, sy = RX - 20 + dx, RY + 70
    for pts in ([(sx, sy), (rx + 22, RY + 78), (rx + 70, RY + 52)], [(sx + 6, sy + 30), (rx + 100, RY + 84), (rx + 152, RY + 44)]):
        d.line(pts, fill=INK, width=15); d.line(pts, fill=OLIVE[1], width=11); d.line([pts[0], pts[1]], fill=OLIVE[2], width=3)
    for hx, hy in ((rx + 70, RY + 50), (rx + 152, RY + 42)): d.ellipse([hx - 9, hy - 8, hx + 9, hy + 8], fill=OLIVE[0], outline=INK)

def range_scene(t, mode="hook"):
    ts = step(t); im = RANGE.copy(); d = ImageDraw.Draw(im)
    fire, back_s, back_r, gap = 0.5, 0, 0, 0
    if mode == "hook": fire = 0.5; amp_s, amp_r = 5, 5
    elif mode == "muzzle": fire = 19.8; amp_s, amp_r = 3, 3
    elif mode == "gap": fire = 23.6; gap = 16; amp_s, amp_r = 2, 18
    elif mode == "tight": fire = 26.4; amp_s, amp_r = 3, 3
    else: fire = 99; amp_s = amp_r = 0
    u = ts - fire; kick = math.sin(math.pi * seg(u, 0, 0.5)) if u >= 0 else 0.0
    sdx = -amp_s * kick; rdx = -amp_r * kick
    if mode == "gap":   # 틈만큼 혼자 미끄러져 어깨를 침 → 함께 밀림
        rdx = -gap * out_cubic(seg(u, 0, 0.12)) if u >= 0 else 0; sdx = -6 * math.sin(math.pi * seg(u, 0.1, 0.6)) if u >= 0.1 else 0; rdx += sdx
    shooter(im, sdx); rx = RX + gap + rdx
    paste(im, RIF, rx, RY); d = ImageDraw.Draw(im); arms(d, sdx, rx)
    mx, my = rx + MZX, RY + MZY
    if 0 <= u < 0.15: star(d, mx + 10, my, 16, GOLD)
    if 0 <= u < 1.0:   # 총알 줄기(30fps)
        bx = mx + (t - fire) * 900
        if bx < W + 20: d.line([bx - 30, my, bx, my], fill=GOLD[2], width=2)
    if u >= 0: im = smoke(im, [(fire, mx + 8, my - 4, 6, 26, 0, 40, 1.2)], t, NIGHT[2], STEEL[1]); d = ImageDraw.Draw(im)
    if mode == "gap" and ts < fire:
        leader(d, [RX + 8, RY + 30, 150, 470]); tag(im, (140, 470), "틈", ramp=(RED[1], RED[2], CREAM[2])); d = ImageDraw.Draw(im)
    if mode == "gap" and 0.1 <= u < 0.3: star(d, RX - 2, RY + 30, 12, (RED[0], RED[1], RED[2]))
    if mode == "tight" and ts >= 25.6:
        leader(d, [RX + 2, RY + 30, 150, 470]); tag(im, (140, 470), "꽉 밀착", ramp=ALLY); d = ImageDraw.Draw(im)
    if mode == "tight" and ts >= fire + 0.4:
        leader(d, [80, 420, 140, 540]); tag(im, (130, 540), "총 + 몸 = 한 덩어리", ramp=ALLY); d = ImageDraw.Draw(im)
    return im

def ov_range(o, t):
    ts = step(t)
    if ts < 2.8:
        y = int(-6 * (1 - out_back(seg(ts, 0.0, 0.3))))
        s = sign(o, [60, 14 + y, 300, 122 + y], "총구를 떠나는 총알 속도")
        n = int(920 * out_cubic(seg(ts, 0.5, 1.5))); big(o, (166, 82 + y), f"{n}", GOLD[1] if n >= 920 else CREAM[0], scale=2)
        text(s, (226, 80 + y), "m/s", INK, px.FB11)
        if ts >= 1.6: chip(o, (W - 14, 134), "그런데 총은 뒤로?", ramp=(RED[0], RED[1], RED[2]), anchor="r")
    elif ts < 22.4: return
    elif ts < 28.0:
        y = int(-150 + 150 * out_back(seg(ts, 22.4, 22.8)))
        s = sign(o, [50, 14 + y, 310, 96 + y], "진짜 비결은 어깨")
        text(s, (180, 54 + y), "떨어지면 총이 혼자 튄다" if ts < 25.2 else "꽉 붙이면 함께 조금만", RED[0] if ts < 25.2 else INK, px.FB11, "mt")
    elif ts < 31.0:
        y = int(-170 + 170 * out_back(seg(ts, 28.0, 28.4)))
        s = sign(o, [30, 14 + y, 330, 150 + y], "같은 운동량, 다른 무게")
        d = ImageDraw.Draw(o)
        for k, (nm, L, rp) in enumerate((("총만", 200, RED), ("총 + 몸", 36, ALLY))):
            yy = 48 + y + k * 40; text(d, (44, yy), nm, INK, px.FB11)
            Lu = int(L * out_cubic(seg(ts, 28.4 + k * 0.4, 29.0 + k * 0.4)))
            if Lu > 0:
                d.rectangle([120, yy, 120 + Lu, yy + 14], fill=rp[1], outline=INK)
                d.polygon([(120 + Lu, yy - 3), (120 + Lu + 10, yy + 7), (120 + Lu, yy + 17)], fill=rp[1], outline=INK)
        if ts >= 29.6: text(d, (44, 128 + y), "← 뒤로 밀리는 빠르기 (개략)", NIGHT[2], px.FB11)
    else:
        u = out_back(seg(ts, 31.0, 31.5)); yy = int(14 - 220 * (1 - u))
        s = sign(o, [14, yy, 346, yy + 150], "반동 정리")
        for k, s_ in enumerate(("▶ 가스가 총알과 총을 양쪽으로", "▶ 총이 800배 넘게 무거워 느리다", "▶ 어깨에 붙이면 몸까지 무게")):
            if ts >= 31.3 + k * 0.3: text(s, (34, yy + 40 + k * 26), s_, INK if k < 2 else GOLD[0], px.FB11)
        d = ImageDraw.Draw(o)
        if ts >= 32.4:
            k = 1.0 if ts >= 32.4 + 2 / 12 else 1.25; sx, sy = 250, yy + 128
            w_, h_ = int(110 * k), int(24 * k); d.rectangle([sx - w_ // 2, sy - h_ // 2, sx + w_ // 2, sy + h_ // 2], outline=RED[1], width=2)
            d.rectangle([sx - w_ // 2 + 4, sy - h_ // 2 + 4, sx + w_ // 2 - 4, sy + h_ // 2 - 4], outline=RED[1]); text(d, (sx, sy), "어깨에 밀착", RED[1], px.FB11, "mm")

# ---------------- 2) 실험대: 작용·반작용 수레 (2.8~5.6초) ----------------
REL = 3.7
def lab_bg():
    im = px.canvas((14, 22, 30)); d = ImageDraw.Draw(im)
    for x in range(0, W, 20): d.line([x, 0, x, H], fill=(22, 36, 48) if x % 100 else (36, 58, 72))
    for y in range(0, H, 20): d.line([0, y, W, y], fill=(22, 36, 48) if y % 100 else (36, 58, 72))
    panel(d, [0, 420, W, 440], DECKR); d.rectangle([0, 440, W, H], fill=DECKR[0]); im = px.dither(im, [0, 440, W, H], INK, 0.4); d = ImageDraw.Draw(im)
    for x in range(0, W, 8): d.line([x, 418, x + 4, 418], fill=STEEL[2])            # 레일
    panel(d, [20, 160, 120, 200], (ALLY[0], ALLY[1], ALLY[2])); text(d, (70, 172), "실험대", CREAM[2], px.FB11, "mt")
    return im
LAB = lab_bg()
def cartw(d, x0, x1, y1, rp, h):
    panel(d, [x0, y1 - h, x1, y1 - 10], rp)
    for wx in (x0 + 10, x1 - 10): d.ellipse([wx - 8, y1 - 16, wx + 8, y1], fill=INK); d.ellipse([wx - 4, y1 - 12, wx + 4, y1 - 4], fill=STEEL[1])
def lab(t):
    ts = step(t); im = LAB.copy(); d = ImageDraw.Draw(im)
    u = max(0.0, ts - REL)
    big_x = 70 - 26 * out_cubic(seg(u, 0, 1.2)); small_x = 200 + 260 * in_out(seg(u, 0, 0.8))
    im = oval_shadow(im, big_x + 55, 420, 60, 4, 0.6); im = oval_shadow(im, small_x + 20, 420, 22, 3, 0.6); d = ImageDraw.Draw(im)
    cartw(d, big_x, big_x + 110, 418, STEEL, 90); text(d, (big_x + 55, 350), "무거운 쪽", INK, px.FB11, "mt")
    cartw(d, small_x, small_x + 40, 418, GOLD, 34)
    sx0, sx1 = big_x + 110, small_x                                              # 용수철
    n = 7
    pts = [(sx0 + (sx1 - sx0) * i / n, 384 + (8 if i % 2 else -8) * (0 if i in (0, n) else 1)) for i in range(n + 1)]
    if u < 0.3: d.line(pts, fill=STEEL[2], width=3)
    if ts < REL: d.line([big_x + 110, 372, small_x, 372], fill=RED[1], width=2); text(d, ((big_x + 110 + small_x) / 2, 356), "묶음", RED[2], px.FB11, "mt")
    if 0 <= u < 0.12: star(d, (sx0 + sx1) / 2, 384, 12, GOLD)
    if u >= 0.2:
        a = out_cubic(seg(u, 0.2, 0.6))
        d.line([small_x + 40, 300, small_x + 40 + 60 * a, 300], fill=GOLD[1], width=4); d.polygon([(small_x + 40 + 60 * a, 292), (small_x + 52 + 60 * a, 300), (small_x + 40 + 60 * a, 308)], fill=GOLD[1], outline=INK)
        d.line([big_x + 40, 300, big_x + 40 - 30 * a, 300], fill=RED[1], width=4); d.polygon([(big_x + 40 - 30 * a, 292), (big_x + 28 - 30 * a, 300), (big_x + 40 - 30 * a, 308)], fill=RED[1], outline=INK)
    if ts >= REL + 0.6:
        tag(im, (W - 10, 260), "빠르게 →", anchor="r"); tag(im, (10, 260), "← 느리게", ramp=(RED[1], RED[2], CREAM[2])); d = ImageDraw.Draw(im)
    # 전경: 크게 잘린 측정 자
    d.rectangle([-4, 560, W + 4, H], fill=CREAM[1], outline=INK)
    for k in range(0, W, 10): d.line([k, 562, k, 568 if k % 50 else 576], fill=INK)
    im = px.dither(im, [0, 590, W, H], CREAM[0], 0.4)
    return im
def ov_lab(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 2.8, 3.2)))
    s = sign(o, [50, 14 + y, 310, 96 + y], "미는 만큼 밀려난다"); text(s, (180, 54 + y), "작용 = 반작용 (운동량 보존)", INK, px.FB11, "mt")

# ---------------- 3) 단면: 약실(5.6~8.4) · 총구(20.2~22.4) ----------------
GRID = LAB.crop((0, 0, W, H)).copy()
IGN = 6.0
def cut(t, mode):
    ts = step(t); im = px.canvas((14, 22, 30)); d = ImageDraw.Draw(im)
    for x in range(0, W, 20): d.line([x, 0, x, H], fill=(22, 36, 48))
    for y in range(0, H, 20): d.line([0, y, W, y], fill=(22, 36, 48))
    cy = 320
    if mode == "chamber":
        panel(d, [-10, cy - 70, W + 10, cy - 40], STEEL); panel(d, [-10, cy + 40, W + 10, cy + 70], STEEL)        # 몸통·총열 벽
        d.rectangle([-10, cy - 40, W + 10, cy + 40], fill=NIGHT[0])
        d.rectangle([150, cy - 40, W + 10, cy - 12], fill=STEEL[1]); d.rectangle([150, cy + 12, W + 10, cy + 40], fill=STEEL[1])   # 총열(좁은 구멍)
        d.line([150, cy - 12, W + 10, cy - 12], fill=INK); d.line([150, cy + 12, W + 10, cy + 12], fill=INK)
        u = ts - IGN; back = 22 * out_cubic(seg(u, 0.25, 0.7)) if u >= 0 else 0
        bx = 20 - back; panel(d, [bx, cy - 36, bx + 50, cy + 36], (STEEL[0], GOLD[0], GOLD[1])); text(d, (bx + 25, cy - 6), "노리쇠", INK, px.FB11, "mt")
        panel(d, [72, cy - 30, 150, cy + 30], GOLD)                                                                     # 탄피
        bul = 150 + (0 if u < 0.15 else 420 * in_cubic(seg(u, 0.15, 0.9)))
        if bul < W + 10:
            d.polygon([(bul, cy - 11), (bul + 30, cy - 11), (bul + 46, cy), (bul + 30, cy + 11), (bul, cy + 11)], fill=COPPER[1], outline=INK); d.line([bul + 2, cy - 9, bul + 30, cy - 9], fill=COPPER[2])
        if u >= 0:
            g = out_cubic(seg(u, 0, 0.5)); im = px.dither(im, [76, cy - 26, 76 + int((min(bul, W) - 76) * g + 70 * g), cy + 26], GOLD[1], 0.55)
            im = px.dither(im, [76, cy - 26, 146, cy + 26], GOLD[2], 0.4 * (1 - seg(u, 0.5, 1.5))); d = ImageDraw.Draw(im)
            if u < 0.1: star(d, 80, cy, 18, GOLD)
        if u >= 0.4:
            a = out_cubic(seg(u, 0.4, 0.8))
            d.line([200, cy + 100, 200 + 110 * a, cy + 100], fill=GOLD[1], width=5); d.polygon([(200 + 110 * a, cy + 90), (216 + 110 * a, cy + 100), (200 + 110 * a, cy + 110)], fill=GOLD[1], outline=INK)
            d.line([150, cy + 100, 150 - 110 * a, cy + 100], fill=RED[1], width=5); d.polygon([(150 - 110 * a, cy + 90), (134 - 110 * a, cy + 100), (150 - 110 * a, cy + 110)], fill=RED[1], outline=INK)
            if u >= 0.8: tag(im, (W - 10, cy + 122), "총알을 앞으로", anchor="r"); tag(im, (10, cy + 122), "총을 뒤로", ramp=(RED[1], RED[2], CREAM[2])); d = ImageDraw.Draw(im)
        if 6.2 <= ts: leader(d, [110, cy - 20, 110, 190]); tag(im, (60, 176), "화약 가스"); d = ImageDraw.Draw(im)
    else:   # 총구
        X1 = 200
        panel(d, [-10, cy - 34, X1, cy - 10], STEEL); panel(d, [-10, cy + 10, X1, cy + 34], STEEL); d.rectangle([-10, cy - 10, X1, cy + 10], fill=NIGHT[0])
        u = ts - 20.2
        for k in range(6):   # 뿜어 나가는 가스(30fps 고리)
            r = ((t - 20.2) * 160 + k * 30) % 180
            if r < 4: continue
            im = px.dither_mask(im, (np.hypot(_XS - X1, (_YS - cy) * 1.6) < r) & (np.hypot(_XS - X1, (_YS - cy) * 1.6) > r - 12) & (_XS > X1), GOLD[1] if k % 2 else CREAM[0], 0.5)
        d = ImageDraw.Draw(im)
        a = out_cubic(seg(u, 0.2, 0.7))
        d.line([170, cy + 70, 170 - 120 * a, cy + 70], fill=RED[1], width=6); d.polygon([(170 - 120 * a, cy + 58), (150 - 120 * a, cy + 70), (170 - 120 * a, cy + 82)], fill=RED[1], outline=INK)
        if u >= 0.4: leader(d, [260, cy - 30, 300, 200]); tag(im, (W - 10, 188), "가스 분출 →", anchor="r"); d = ImageDraw.Draw(im)
        if u >= 0.8: tag(im, (14, cy + 92), "← 총을 더 민다", ramp=(RED[1], RED[2], CREAM[2])); d = ImageDraw.Draw(im)
    d.rectangle([-4, 560, W + 4, H], fill=CREAM[1], outline=INK)                  # 전경 자
    for k in range(0, W, 10): d.line([k, 562, k, 568 if k % 50 else 576], fill=INK)
    im = px.dither(im, [0, 590, W, H], CREAM[0], 0.4)
    return im
def ov_cut(o, t):
    ts = step(t)
    if ts < 9:
        y = int(-150 + 150 * out_back(seg(ts, 5.6, 6.0)))
        s = sign(o, [50, 14 + y, 310, 96 + y], "총 안을 잘라 보면"); text(s, (180, 54 + y), "가스가 양쪽을 똑같이 민다", INK, px.FB11, "mt")
    else:
        y = int(-150 + 150 * out_back(seg(ts, 20.2, 20.6)))
        s = sign(o, [50, 14 + y, 310, 96 + y], "총구 끝에서 한 번 더"); text(s, (180, 54 + y), "가스가 뿜어 나가며 뒤로 민다", INK, px.FB11, "mt")

# ---------------- 4) 저울 (8.4~16.8초) ----------------
PUT = 11.4
def scale_scene(t):
    ts = step(t); im = px.canvas(NIGHT[1]); im = px.dither(im, [0, 0, W, 300], NIGHT[0], 0.4); d = ImageDraw.Draw(im)
    panel(d, [40, 150, 320, 264], TAC)                                              # 벽 칠판(800칸 격자 자리)
    d.rectangle([0, 470, W, H], fill=DECKR[1]); im = px.dither(im, [0, 470, W, 500], DECKR[0], 0.4); d = ImageDraw.Draw(im)
    tilt = 0.0 if ts < PUT else -0.16 * out_back(seg(ts, PUT, PUT + 0.4))
    cx, cy = 180, 380; L = 130
    lx, ly = cx - L * math.cos(tilt), cy + L * math.sin(tilt); rx, ry = cx + L * math.cos(tilt), cy - L * math.sin(tilt)
    im = oval_shadow(im, 180, 472, 70, 5, 0.6); d = ImageDraw.Draw(im)
    d.polygon([(cx - 26, 470), (cx + 26, 470), (cx + 6, cy), (cx - 6, cy)], fill=STEEL[1], outline=INK)
    d.line([lx, ly, rx, ry], fill=INK, width=7); d.line([lx, ly, rx, ry], fill=GOLD[1], width=4); d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=STEEL[2], outline=INK)
    for px_, py_ in ((lx, ly), (rx, ry)):
        d.line([px_, py_, px_ - 24, py_ + 40], fill=STEEL[2]); d.line([px_, py_, px_ + 24, py_ + 40], fill=STEEL[2])
        d.rectangle([px_ - 34, py_ + 40, px_ + 34, py_ + 46], fill=STEEL[1], outline=INK)
    # 왼쪽: 총알 하나
    if ts >= 8.6:
        bx, by = lx - 10, ly + 30; d.polygon([(bx, by), (bx + 14, by), (bx + 22, by + 5), (bx + 14, by + 10), (bx, by + 10)], fill=COPPER[1], outline=INK)
        if ts >= 9.0: leader(d, [bx + 6, by, 70, 300]); tag(im, (20, 286), "총알 약 4g"); d = ImageDraw.Draw(im)
    if ts >= 11.2:   # 오른쪽: 소총(떨어져 앉음, 앉는 순간 squash)
        dy = -80 * (1 - out_cubic(seg(ts, 11.2, PUT))); sq = 0.8 if PUT <= ts < PUT + 2 / 12 else 1.0
        spr = RIF_S if sq == 1 else RIF_S.resize((RIF_S.width, int(RIF_S.height * sq)), Image.NEAREST)
        paste(im, spr, rx - 70, ry + 40 - spr.height + dy + 6); d = ImageDraw.Draw(im)
        if ts >= 11.8: leader(d, [rx, ry + 10, 300, 300]); tag(im, (W - 10, 286), "K2 3kg 남짓", anchor="r"); d = ImageDraw.Draw(im)
    if ts >= 14.0:   # 800칸: 총알 하나 = 한 칸
        n = int(800 * out_cubic(seg(ts, 14.2, 15.6)))
        for i in range(n):
            gx, gy = 50 + (i % 40) * 6 + 6, 158 + (i // 40) * 5
            d.rectangle([gx, gy, gx + 3, gy + 2], fill=GOLD[1] if i else COPPER[2])
    # 소품: 탄통·초시계·장갑(전경)
    d.rectangle([20, 430, 70, 470], fill=OLIVE[0], outline=INK); d.rectangle([24, 424, 66, 430], fill=OLIVE[1], outline=INK)
    d.ellipse([80, 436, 114, 470], fill=CREAM[1], outline=INK); d.line([97, 453, 97 + 10 * math.cos(ts * 2), 453 + 10 * math.sin(ts * 2)], fill=INK, width=2)
    d.ellipse([-40, 540, 120, 660], fill=OLIVE[1], outline=INK); im = px.dither(im, [0, 590, 120, H], OLIVE[0], 0.5)
    return im
def ov_scale(o, t):
    ts = step(t)
    if ts < 11.2:
        y = int(-150 + 150 * out_back(seg(ts, 8.4, 8.8)))
        s = sign(o, [60, 14 + y, 300, 118 + y], "5.56mm 총알 하나")
        n = 4 * out_cubic(seg(ts, 8.8, 9.6)); big(o, (172, 80 + y), f"{n:.0f}", GOLD[1] if n >= 4 else CREAM[0], scale=2); text(s, (196, 76 + y), "g", INK, px.FB11); text(s, (140, 76 + y), "약", INK, px.FB11, "ra")
    elif ts < 14.0:
        y = int(-150 + 150 * out_back(seg(ts, 11.2, 11.6)))
        s = sign(o, [60, 14 + y, 300, 118 + y], "K2 소총 (탄창 없이)")
        big(o, (172, 80 + y), "3", GOLD[1], scale=2); text(s, (194, 76 + y), "kg 남짓", INK, px.FB11)
    else:
        y = int(-150 + 150 * out_back(seg(ts, 14.0, 14.4)))
        s = sign(o, [60, 14 + y, 300, 118 + y], "총이 총알보다 무거운 정도")
        n = int(800 * out_cubic(seg(ts, 14.2, 15.6))); big(o, (176, 80 + y), f"{n}", GOLD[1] if n >= 800 else CREAM[0], scale=2)
        text(s, (220, 76 + y), "배+", INK, px.FB11); text(s, (130, 76 + y), "×", INK, px.FB11, "ra")
        if ts >= 15.8: chip(o, (W - 14, 274), "한 칸 = 총알 1발", anchor="r")

# ---------------- 5) 1초 뒤 거리 (16.8~19.6초) ----------------
RACE = 17.2
def race(t):
    ts = step(t); im = px.canvas(TAC[0]); d = ImageDraw.Draw(im)
    for x in range(0, W, 20): d.line([x, 0, x, H], fill=TAC[1])
    for y in range(10, H, 20): d.line([0, y, W, y], fill=TAC[1])
    im = px.dither(im, [0, 0, W, H], TAC[0], 0.25); d = ImageDraw.Draw(im)
    u = seg(t, RACE, RACE + 1.0)                                                      # 실제 1초(30fps)
    y1, y2, x0 = 230, 420, 150
    for y, nm in ((y1, "총알"), (y2, "총")):
        d.line([0, y + 16, W, y + 16], fill=TAC[2]); text(d, (10, y - 20), nm, CREAM[1], px.FB11)
        for k in range(0, 9): d.line([x0 + k * 25, y + 12, x0 + k * 25, y + 20], fill=TAC[2])
    bx = x0 + 920 * u
    if bx < W + 30: d.line([max(x0, bx - 60), y1 + 6, bx, y1 + 6], fill=GOLD[1], width=3); d.polygon([(bx, y1), (bx + 12, y1 + 6), (bx, y1 + 12)], fill=COPPER[1], outline=INK)
    gx = x0 - 25 * u                                                                  # 1m = 25px(아래 줄 눈금)
    paste(im, RIF_S, gx - 20, y2 - 34); d = ImageDraw.Draw(im)
    d.line([x0, y2 + 26, gx, y2 + 26], fill=RED[2], width=2)
    d.rectangle([x0 - 1, y2 - 40, x0 + 1, y2 + 30], fill=CREAM[0])
    if ts >= RACE + 1.0:
        tag(im, (W - 10, y1 - 30), "920m 날아감 (화면 밖)", anchor="r"); tag(im, (60, y2 + 40), "← 약 1m", ramp=(RED[1], RED[2], CREAM[2]))
    d = ImageDraw.Draw(im); d.polygon([(W, 560), (W - 160, H), (W, H)], fill=STEEL[1], outline=INK)   # 전경: 잘린 자
    for k in range(8): d.line([W - 150 + k * 20, H - 4 - k * 8, W - 146 + k * 20, H - 10 - k * 8], fill=INK)
    return im
def ov_race(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 16.8, 17.2)))
    s = sign(o, [60, 14 + y, 300, 122 + y], "1초 뒤, 총이 밀린 거리")
    big(o, (160, 82 + y), "1", GOLD[1], scale=2); text(s, (180, 78 + y), "m 쯤", INK, px.FB11); text(s, (140, 78 + y), "약", INK, px.FB11, "ra")
    chip(o, (W - 14, 134), "총알만 계산 · 가스 빼고", ramp=STEEL, anchor="r")

# ---------------- 타임라인 ----------------
CAPS = [(b["t"][0], b["t"][1], b["caption"], b["hl"]) for b in json.load(open("mil/specs/MD130.json", encoding="utf-8"))["beats"]]
SHAKES = [(0.5, 3), (IGN, 2), (PUT, 2), (19.8, 2), (23.7, 3), (26.4, 2)]
SFX = [(0.0, "whoosh_soft"), (0.5, "boom"), (0.52, "hit_crunch")] + [(0.6 + i * 0.1, "tick") for i in range(9)] + [(1.5, "coin_get"), (1.6, "buzz_down"),
       (2.8, "pop_low"), (REL, "pop_8bit"), (REL + 0.05, "whoosh_soft"), (4.3, "blip"), (5.6, "pop_low"), (IGN, "boom"), (6.2, "blip"), (6.8, "blip"),
       (8.4, "pop_low"), (8.6, "pop_8bit"), (9.0, "blip"), (11.2, "whoosh_soft"), (PUT, "clank"), (11.8, "blip"), (14.0, "pop_low")] + \
      [(14.2 + i * 0.1, "tick") for i in range(14)] + [(15.6, "coin_get"), (16.8, "pop_low"), (RACE, "whoosh_rise"), (18.2, "blip"), (19.6, "pop_low"),
       (19.8, "boom"), (20.2, "whoosh_rise"), (21.0, "blip"), (22.4, "pop_low"), (23.0, "blip"), (23.6, "boom"), (23.7, "hit_crunch"), (25.2, "pop_low"),
       (25.6, "blip"), (26.4, "boom"), (26.8, "coin_get"), (28.0, "pop_low"), (28.4, "tick"), (28.8, "tick"), (29.6, "blip"), (31.0, "clank"),
       (31.3, "blip"), (31.6, "blip"), (31.9, "blip"), (32.4, "lock_beep"), (32.6, "jingle_up")]
SILENT = [(0.3, 0.5), (IGN - 0.2, IGN), (23.4, 23.6), (26.2, 26.4)]

ZIN = (19.6, 20.2)
def scene_at(t):
    if t < 2.8: return range_scene(t, "hook"), 190, 330, 1.0 + 0.06 * in_out(seg(t, 0, 2.8)), ov_range
    if t < 5.6: return lab(t), 180, 360, 1.0 + 0.04 * in_out(seg(t, 2.8, 5.6)), ov_lab
    if t < 8.4: return cut(t, "chamber"), 180, 330, 1.0 + 0.05 * in_out(seg(t, 5.6, 8.4)), ov_cut
    if t < 16.8: return scale_scene(t), 180, 340, 1.0 + 0.04 * in_out(seg(t, 8.4, 16.8)), ov_scale
    if t < 19.6: return race(t), 180, 330, 1.0, ov_race
    if t < ZIN[1]:   # 총구로 파고듦(연속 줌)
        u = in_cubic(seg(t, 19.9, ZIN[1])); mx, my = RX + MZX, RY + MZY
        return range_scene(t, "muzzle"), 190 + (mx - 190) * u, 330 + (my - 330) * u, 1.0 + 4.5 * u, ov_range
    if t < 22.4: return cut(t, "muzzle"), 180, 330, 1 + 0.5 * (1 - out_cubic(seg(t, ZIN[1], ZIN[1] + 0.7))), ov_cut
    if t < 25.2: return range_scene(t, "gap"), 160, 360, 1.1, ov_range
    if t < 28.0: return range_scene(t, "tight"), 160, 360, 1.1, ov_range
    return range_scene(t, "rest"), 180, 330, 1.05 - 0.05 * out_cubic(seg(t, 28.0, 29.0)), ov_range

def overlay(out, t, fn):
    h = Image.new("RGB", (W, H), (255, 0, 255)); fn(h, t)
    key = (np.asarray(h) == (255, 0, 255)).all(-1); O = np.asarray(out).copy(); U = np.asarray(px.up(h))
    K = np.repeat(np.repeat(~key, S, 0), S, 1); O[K] = U[K]; return Image.fromarray(O)

BOUNDS = [(2.5, 2.8), (5.3, 5.6), (8.1, 8.4), (16.5, 16.8), (19.3, 19.6), (22.1, 22.4)]
def frame(t):
    im, cx, cy, z, ov = scene_at(t); out = px.cam(px.limit(im, 18), cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: nim, ncx, ncy, nz, _ = scene_at(b + 0.001); out = px.dissolve(out, px.cam(px.limit(nim, 18), ncx, ncy, nz), seg(t, a, b))
    out = px.shake(out, t, SHAKES); out = overlay(out, t, ov); return px.hud(out, t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD130", SFX, SILENT, only=[1.6, 4.4, 7.2, 10.0, 12.6, 15.8, 18.6, 21.0, 23.8, 26.8, 29.8, 33.4])
    else: px.render_video(frame, T, OUT, "MD130", SFX, SILENT, bgm="stealth"); print("done")
