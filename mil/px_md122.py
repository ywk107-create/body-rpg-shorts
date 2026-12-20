"""MD122 1950 춘천·홍천 전투 (그날의 기록, 픽셀 v2, 35초) → out/MD122/MD122.mp4 + contact.png
사용: python mil/px_md122.py [--preview]
흐름: 0초 새벽 소양강 골짜기와 참호(간판 6일) → 상황판 지도(전술 격자): 춘천 아군 표지, 북한군 계획 화살(첫날 가평~홍천 → 수원 방향 퇴로 차단)
→ 지도의 소양강으로 줌인 = 강가: 먼 들판에 포연, 그날 강을 건너지 못함 → 지도: ▶ 6.25 소양강 ▶ 6.27 춘천 ▶ 6.30 홍천, 아군 표지가 홍천으로
→ 벽 달력 25일→30일 → 지도: 계획 화살이 회색으로 흐려지고 한강 남쪽에 방어선 → 새벽 추모비 + 대비 한 줄(계획 첫날 / 실제 6일).
그날의 기록이라 게임 효과음·점수 연출 없음, 차분한 배경음. 사람은 표식 없는 실루엣, 깃발·부대 상징은 그리지 않는다. 지도는 개략.
사실: 한국민족문화대백과(춘천지구 전투)·위키백과(춘천 전투·Battle of Chuncheon)·국가기록원(6·25전쟁 전선의 변화) 중 2곳 이상 일치한 것만.
간판·칩은 카메라 뒤 고정층(overlay)에 그린다. 카메라·불빛 30fps, 물체 12fps 스텝."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px
from px import (W, H, S, INK, NIGHT, STEEL, CREAM, GOLD, OLIVE, panel, screw, text, big, sign, tag, leader,
                seg, out_back, in_out, out_cubic, in_cubic, step, clamp, chip, dotted, oval_shadow, sprite)
FPS, T = 30, 35.0
OUT = "out/MD122"
SKY = ((22, 26, 38), (40, 46, 64), (92, 92, 104))       # 새벽 하늘
DAWN = ((96, 70, 58), (150, 108, 80), (206, 160, 112))  # 동틀 녘 띠
HILL = ((20, 26, 22), (36, 46, 36), (58, 72, 54))       # 능선
RIVER = ((26, 40, 48), (48, 70, 78), (96, 124, 128))    # 강
EARTH = ((40, 30, 22), (70, 54, 38), (104, 84, 60))     # 흙·모래주머니
PAPER = ((120, 112, 86), (170, 160, 124), (206, 196, 160))
ALLY = ((30, 70, 40), (56, 130, 70), (120, 190, 120))   # 아군(초록)
FOE = ((96, 30, 26), (170, 52, 40), (220, 110, 90))     # 북한군 화살(빨강)
_YS, _XS = np.mgrid[0:H, 0:W]

def paste(im, spr, x, y): im.paste(spr, (int(x), int(y)), spr); return im

# ---------------- 1) 새벽 소양강 골짜기 (0~2.6초, 11~17초) ----------------
SANDBAG = sprite(56, 28, [(("e", (0, 0, 54, 26)), EARTH)], sh=4)
SOLDIER = sprite(150, 230, [(("e", (40, 0, 120, 56)), (INK, HILL[1], HILL[2])), ([(8, 230), (20, 80), (60, 52), (110, 52), (146, 86), (150, 230)], (INK, HILL[0], HILL[1]))], sh=6)
FAR = [(0, 214), (40, 190), (90, 204), (150, 170), (190, 186), (240, 160), (300, 196), (360, 178), (360, 262), (0, 262)]
PUFFS = [(11.3, 90, 282), (11.7, 210, 290), (12.1, 150, 276), (12.6, 290, 286), (13.0, 60, 292), (13.4, 240, 280)]

def valley(t, firing=False):
    ts = step(t); im = px.canvas(SKY[1]); im = px.dither(im, [0, 0, W, 90], SKY[0], 0.5)
    im = px.dither(im, [0, 120, W, 200], DAWN[0], 0.3); im = px.dither(im, [0, 160, W, 210], DAWN[1], 0.25); d = ImageDraw.Draw(im)
    r_ = np.random.RandomState(3)
    for _ in range(40): d.point((r_.randint(0, W), r_.randint(0, 110)), fill=SKY[2])
    d.polygon(FAR, fill=HILL[0], outline=INK); d.line(FAR[:8], fill=HILL[1])
    # 북쪽 들판(논 두렁 격자)
    d.rectangle([0, 262, W, 330], fill=OLIVE[0]); im = px.dither(im, [0, 262, W, 330], HILL[1], 0.35); d = ImageDraw.Draw(im)
    for k in range(-6, 14): d.line([180 + (k * 40 - 180) * 0.5, 262, 180 + (k * 40 - 180), 330], fill=HILL[0])
    for y in (276, 294, 314): d.line([0, y, W, y], fill=HILL[0])
    # 먼 포연(국군 포병 사격이 북쪽 들판에 떨어짐 — 멀리, 차분하게)
    if firing:
        for t0, x, y in PUFFS:
            if t0 <= t < t0 + 0.1: d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=DAWN[2], outline=INK)
        im = px.smoke(im, [(t0, x, y, 4, 22, 4, -14, 2.2) for t0, x, y in PUFFS], t, STEEL[1], STEEL[2]); d = ImageDraw.Draw(im)
    # 소양강
    d.rectangle([0, 330, W, 420], fill=RIVER[1]); d.line([0, 330, W, 330], fill=RIVER[2]); im = px.dither(im, [0, 331, W, 350], RIVER[0], 0.4); d = ImageDraw.Draw(im)
    for k in range(18):
        y = 340 + (k * 37) % 76; x = (k * 61 + t * (14 + k % 4 * 4)) % (W + 40) - 20; d.line([x, y, x + 10 + k % 3 * 4, y], fill=RIVER[2] if k % 2 else RIVER[0])
    # 남쪽 둑 + 참호(가까이)
    d.polygon([(0, 420), (W, 410), (W, H), (0, H)], fill=EARTH[1], outline=INK); im = px.dither(im, [0, 420, W, 470], EARTH[0], 0.45); d = ImageDraw.Draw(im)
    for k in range(7): im = paste(im, SANDBAG, k * 52 - 10, 452 + (k % 2) * 6)
    d = ImageDraw.Draw(im)
    d.rectangle([292, 404, 296, 470], fill=EARTH[0], outline=INK); d.line([294, 408, W, 396], fill=STEEL[1])   # 전화선 말뚝
    d.rectangle([236, 486, 284, 512], fill=OLIVE[0], outline=INK); d.line([238, 488, 282, 488], fill=OLIVE[1])  # 탄약 상자(소품)
    im = oval_shadow(im, 260, 514, 30, 4, 0.7); d = ImageDraw.Draw(im)
    # 전경: 뒷모습 실루엣(크게 잘림, 표식 없음) + 철모 하나
    im = paste(im, SOLDIER, -36, 420 + int(2 * math.sin(ts * 2)))
    im = px.dither(im, [0, 560, W, H], INK, 0.4)
    if ts >= 14.6 and firing:   # 그날: 건너지 못한 강 — 강 위에 조용한 표시
        d = ImageDraw.Draw(im); leader(d, [200, 372, 300, 240 + 6]); tag(im, (W - 10, 238), "소양강", anchor="r")
    return im

def ov_hook(o, t):
    ts = step(t); y = int(-6 * (1 - out_back(seg(ts, 0.0, 0.3))))
    s = sign(o, [70, 14 + y, 290, 120 + y], "춘천·홍천에서 버틴 시간")
    if ts < 0.4: big(o, (180, 80 + y), "?", CREAM[0], scale=3)
    elif ts < 1.4: n = 1 + int(5 * out_cubic(seg(ts, 0.4, 1.4))); big(o, (180, 80 + y), f"{n}일", CREAM[0], scale=2)
    else: big(o, (180, 80 + y), "6일", GOLD[1], scale=2)
    if ts >= 1.6: chip(o, (W - 14, 130), "계획은 '첫날'", ramp=STEEL, anchor="r")

def ov_river(o, t):
    ts = step(t)
    if ts < 14.0:
        y = int(-150 + 150 * out_back(seg(ts, 11.0, 11.4)))
        s = sign(o, [50, 14 + y, 310, 96 + y], "6월 25일, 소양강 앞"); text(s, (180, 54 + y), "국군 포병의 정확한 사격", INK, px.FB11, "mt")
    else:
        y = int(-150 + 150 * out_back(seg(ts, 14.0, 14.4)))
        s = sign(o, [50, 14 + y, 310, 96 + y], "그날 북한군은"); text(s, (180, 54 + y), "강을 건너지 못했다", INK, px.FB11, "mt")

# ---------------- 2) 상황판 지도 (2.6~11초, 17~23초, 26~32초) ----------------
P = {"화천": (176, 196), "인제": (318, 200), "춘천": (160, 300), "가평": (74, 380), "홍천": (262, 392), "서울": (40, 450), "수원": (52, 536)}
SOY = [(342, 210), (300, 236), (250, 262), (200, 284), (160, 300)]                     # 소양강(개략)
BUK = [(150, 170), (156, 240), (160, 300), (130, 340), (100, 372), (74, 380), (44, 420), (30, 440)]  # 북한강→한강
HAN = [(30, 440), (60, 470), (120, 478), (200, 470), (260, 486), (340, 478)]          # 한강(개략, 동쪽으로)
MX0, MY0, MX1, MY1 = 14, 150, 346, 566
def board_bg():
    im = px.canvas(NIGHT[0]); im = px.dither(im, [0, 0, W, H], NIGHT[1], 0.4); d = ImageDraw.Draw(im)
    d.rectangle([MX0 + 5, MY0 + 6, MX1 + 5, MY1 + 6], fill=INK); panel(d, [MX0 - 6, MY0 - 6, MX1 + 6, MY1 + 6], (INK, EARTH[1], EARTH[2]), bevel=2)
    panel(d, [MX0, MY0, MX1, MY1], PAPER, bevel=2)
    for sx, sy in ((MX0 + 4, MY0 + 4), (MX1 - 4, MY0 + 4), (MX0 + 4, MY1 - 4), (MX1 - 4, MY1 - 4)): screw(d, sx, sy)
    for x in range(MX0 + 22, MX1, 24): d.line([x, MY0 + 2, x, MY1 - 2], fill=PAPER[0] if (x - MX0) % 72 == 22 else (156, 146, 112))   # 전술 격자
    for y in range(MY0 + 22, MY1, 24): d.line([MX0 + 2, y, MX1 - 2, y], fill=PAPER[0] if (y - MY0) % 72 == 22 else (156, 146, 112))
    for cx, cy, n in ((240, 330, 3), (100, 250, 3), (300, 450, 3), (130, 520, 2)):   # 산 등고선
        for k in range(n): rx, ry = 14 + k * 10, 9 + k * 7; d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=OLIVE[0] if k % 2 else OLIVE[1])
    for ln in (SOY, BUK, HAN): d.line(ln, fill=RIVER[1], width=5); d.line(ln, fill=RIVER[2], width=1)
    for x in range(MX0 + 4, MX1 - 4, 10): d.line([x, 236, x + 5, 236], fill=INK)                       # 38도선(개략)
    text(d, (MX0 + 8, 222), "38도선", INK, px.F11, "la")
    for nm, (x, y) in P.items():
        d.rectangle([x - 4, y - 4, x + 4, y + 4], fill=EARTH[1], outline=INK)
        text(d, (x + 8, y), nm, INK, px.FB11, "lm") if nm not in ("인제",) else text(d, (x - 8, y), nm, INK, px.FB11, "rm")
    d.polygon([(330, 168), (336, 156), (342, 168)], fill=INK); text(d, (336, 170), "N", INK, px.F11, "mt")
    text(d, (MX0 + 8, MY1 - 16), "개략도", PAPER[0], px.F11)
    return im
BOARD = board_bg()

def arrow(d, pts, u, ramp, w=5):
    """두꺼운 진행 화살(경로의 u만큼)"""
    if u <= 0: return
    x, y, a = px.point_on(pts, u); n = max(2, int(len(pts) * 8 * u)); path = [px.point_on(pts, u * k / n)[:2] for k in range(n + 1)]
    d.line(path, fill=INK, width=w + 2); d.line(path, fill=ramp[1], width=w)
    ca, sa = math.cos(a), math.sin(a); tip = (x + ca * 10, y + sa * 10)
    d.polygon([tip, (x - sa * 8, y + ca * 8), (x + sa * 8, y - ca * 8)], fill=ramp[1], outline=INK)

def unit(d, x, y, ramp=ALLY):
    """아군 표지(초록 네모) — 부대 상징 없이 단순 표지"""
    d.rectangle([x - 11, y - 8, x + 11, y + 8], fill=ramp[1], outline=INK); d.rectangle([x - 9, y - 6, x + 9, y - 5], fill=ramp[2])

PLAN1 = [P["화천"], (166, 250), P["춘천"], (110, 350), P["가평"]]
PLAN2 = [P["인제"], (300, 300), (280, 350), P["홍천"]]
PLAN3 = [P["홍천"], (220, 460), (150, 510), (90, 530), P["수원"]]
def mapscene(t, phase):
    ts = step(t); im = BOARD.copy(); d = ImageDraw.Draw(im)
    gray = (STEEL[0], STEEL[1], STEEL[2])
    if phase == "plan":
        unit(d, P["춘천"][0] + 18, P["춘천"][1] + 18); unit(d, P["홍천"][0] - 22, P["홍천"][1] + 18)
        if ts >= 3.2: leader(d, [P["춘천"][0] + 28, P["춘천"][1] + 18, 190, 342]); tag(im, (190, 334), "국군 제6사단"); d = ImageDraw.Draw(im)
        arrow(d, PLAN1, in_out(seg(ts, 5.6, 7.0)), FOE); arrow(d, PLAN2, in_out(seg(ts, 5.8, 7.0)), FOE)
        if ts >= 7.0:
            for nm in ("가평", "홍천"):
                x, y = P[nm]; r = 10 + (2 if int(t * 4) % 2 else 0); d.ellipse([x - r, y - r, x + r, y + r], outline=FOE[1], width=2)
        if ts >= 8.2:
            u = in_out(seg(ts, 8.4, 9.8)); dotted(d, PLAN3, u=u, c=FOE[1], on=4, off=3)
            if u > 0.05: x, y, _ = px.point_on(PLAN3, u); d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=FOE[1], outline=INK)
            if ts >= 9.8: leader(d, [P["수원"][0] + 6, P["수원"][1] - 6, 140, 560]); tag(im, (150, 552), "퇴로·증원 차단 계획"); d = ImageDraw.Draw(im)
    elif phase == "retreat":   # 17~23: 아군 표지가 춘천에서 홍천 쪽으로
        arrow(d, PLAN1[:3], 1.0, FOE, 4); arrow(d, PLAN2, 0.85, FOE, 4)
        u = in_out(seg(ts, 17.6, 19.6)); x = P["춘천"][0] + 18 + (P["홍천"][0] - 40 - P["춘천"][0] - 18) * u; y = P["춘천"][1] + 18 + (P["홍천"][1] - P["춘천"][1] - 10) * u
        dotted(d, [(P["춘천"][0] + 18, P["춘천"][1] + 18), (x, y)], c=ALLY[1], on=3, off=2); unit(d, x, y); unit(d, P["홍천"][0] - 22, P["홍천"][1] + 18)
        if ts >= 20.0:   # 홍천 앞에서 다시 막아 섬: 초록 막대
            k = out_back(seg(ts, 20.0, 20.4)); d.rectangle([P["홍천"][0] - 30 * k, P["홍천"][1] - 34, P["홍천"][0] + 30 * k, P["홍천"][1] - 28], fill=ALLY[1], outline=INK)
            if ts >= 20.6: leader(d, [P["홍천"][0], P["홍천"][1] - 34, 300, 560 - 20]); tag(im, (W - 18, 534), "홍천에서 다시", anchor="r"); d = ImageDraw.Draw(im)
    else:                      # 26~32: 계획 화살이 회색으로 흐려지고 한강 남쪽에 방어선
        g = seg(ts, 26.4, 27.6)
        for pts in (PLAN1, PLAN2): arrow(d, pts, 1.0, FOE if g < 0.5 else gray, 4)
        dotted(d, PLAN3, u=1.0, c=FOE[1] if g < 0.5 else STEEL[1], on=4, off=3)
        if ts >= 27.6: leader(d, [P["수원"][0] + 6, P["수원"][1] - 6, 140, 560]); tag(im, (150, 552), "계획은 크게 어긋났다"); d = ImageDraw.Draw(im)
        if ts >= 29.0:
            u = in_out(seg(ts, 29.2, 30.6)); line = [(x, y + 16) for x, y in HAN]
            n = max(2, int(30 * u)); pts = [px.point_on(line, u * k / n)[:2] for k in range(n + 1)]
            d.line(pts, fill=INK, width=6); d.line(pts, fill=ALLY[1], width=4)
            if ts >= 30.6: leader(d, [200, 488, 250, 520]); tag(im, (W - 18, 512), "한강 남쪽 방어선", anchor="r"); d = ImageDraw.Draw(im)
    # 전경: 탁자 끝 + 자 + 연필(크게 잘림)
    d.polygon([(0, H), (0, 590), (W, 578), (W, H)], fill=EARTH[1], outline=INK); d.line([0, 592, W, 580], fill=EARTH[2], width=2)
    d.polygon([(20, 612), (250, 600), (252, 610), (22, 622)], fill=PAPER[2], outline=INK)
    for k in range(12): d.line([30 + k * 18, 611 - k * 0.6, 30 + k * 18, 616 - k * 0.6], fill=INK)
    d.polygon([(270, 622), (350, 594), (354, 602), (274, 630)], fill=EARTH[2], outline=INK); d.polygon([(262, 628), (270, 622), (274, 630)], fill=CREAM[2], outline=INK)
    return im

def ov_map(o, t):
    ts = step(t)
    if ts < 5.4:
        y = int(-150 + 150 * out_back(seg(ts, 2.6, 3.0)))
        s = sign(o, [60, 14 + y, 300, 120 + y], "1950년 6월 25일 새벽"); big(o, (180, 80 + y), "춘천", GOLD[1], scale=2)
    elif ts < 8.2:
        y = int(-150 + 150 * out_back(seg(ts, 5.4, 5.8)))
        s = sign(o, [60, 14 + y, 300, 120 + y], "북한군의 첫날 목표"); big(o, (180, 80 + y), "가평~홍천", CREAM[0], scale=2)
    elif ts < 11.0:
        y = int(-150 + 150 * out_back(seg(ts, 8.2, 8.6)))
        s = sign(o, [60, 14 + y, 300, 96 + y], "이어서 수원 방향으로"); text(s, (180, 54 + y), "국군의 퇴로를 끊으려 했다", INK, px.FB11, "mt")
    elif ts < 26.0:   # ▶ 날짜 목록
        y = int(-170 + 170 * out_back(seg(ts, 17.0, 17.4)))
        s = sign(o, [50, 14 + y, 310, 124 + y], "물러나며 막은 길")
        for k, (s_, at) in enumerate((("▶ 6.25  소양강", 17.0), ("▶ 6.27  춘천에서 철수", 17.6), ("▶ 6.30  홍천", 20.0))):
            if ts >= at: text(s, (84, 40 + y + k * 26), s_, INK, px.FB11)
    elif ts < 29.0:
        y = int(-150 + 150 * out_back(seg(ts, 26.0, 26.4)))
        s = sign(o, [60, 14 + y, 300, 96 + y], "첫날이어야 했던 계획"); text(s, (180, 54 + y), "6일이 걸렸다", INK, px.FB11, "mt")
    else:
        y = int(-150 + 150 * out_back(seg(ts, 29.0, 29.4)))
        s = sign(o, [50, 14 + y, 310, 96 + y], "그 사이 벌어 준 시간"); text(s, (180, 54 + y), "한강 남쪽에 방어선을", INK, px.FB11, "mt")

# ---------------- 3) 벽 달력 25일 → 30일 (23~26초) ----------------
def calendar(t):
    ts = step(t); im = px.canvas(EARTH[0]); im = px.dither(im, [0, 0, W, H], NIGHT[1], 0.45); d = ImageDraw.Draw(im)
    for x in range(0, W, 30): d.line([x, 0, x, 470], fill=EARTH[0])    # 판자 벽
    d.rectangle([0, 470, W, H], fill=EARTH[1]); d.line([0, 470, W, 470], fill=EARTH[2]); im = px.dither(im, [0, 471, W, 500], EARTH[0], 0.5); d = ImageDraw.Draw(im)
    # 달력(종이, 1950년 6월) — 25일부터 30일까지 하루씩 사선(12fps)
    cx0, cy0, cx1, cy1 = 60, 150, 300, 420
    d.rectangle([cx0 + 4, cy0 + 4, cx1 + 4, cy1 + 4], fill=INK); panel(d, [cx0, cy0, cx1, cy1], PAPER, bevel=2)
    d.rectangle([176, 136, 184, 156], fill=STEEL[1], outline=INK)
    text(d, (180, cy0 + 12), "1950년 6월", INK, px.FB11, "mt")
    days = "일월화수목금토"
    for k, c in enumerate(days): text(d, (cx0 + 22 + k * 32, cy0 + 36), c, PAPER[0] if k else FOE[0], px.F11, "mt")
    # 1950.6.1 = 목요일
    for day in range(1, 31):
        pos = day + 3; col, row = pos % 7, pos // 7; x = cx0 + 22 + col * 32; y = cy0 + 60 + row * 32
        hi = 25 <= day <= 30
        if hi: d.rectangle([x - 13, y - 4, x + 13, y + 20], fill=PAPER[2] if day <= 25 + int(seg(ts, 23.2, 25.0) * 5) else PAPER[1], outline=PAPER[0])
        text(d, (x, y), str(day), INK if hi else PAPER[0], px.FB11 if hi else px.F11, "mt")
        if hi and day <= 25 + int(seg(ts, 23.2, 25.0) * 5): d.line([x - 10, y + 16, x + 10, y - 2], fill=FOE[0], width=2)
    # 소품: 야전 전화기·등잔·지도 두루마리 + 접지 그림자
    im = oval_shadow(im, 90, 520, 60, 6, 0.7); im = oval_shadow(im, 280, 520, 40, 5, 0.7); d = ImageDraw.Draw(im)
    d.rectangle([40, 470, 140, 516], fill=OLIVE[0], outline=INK); d.line([42, 472, 138, 472], fill=OLIVE[1]); d.ellipse([60, 448, 120, 476], fill=INK); d.rectangle([84, 478, 96, 506], fill=STEEL[1], outline=INK)
    d.rectangle([262, 470, 298, 516], fill=STEEL[1], outline=INK); d.ellipse([266, 440, 294, 474], fill=CREAM[0], outline=INK)
    fl = int(t * 30) % 3; d.polygon([(280, 444 - fl), (276, 458), (284, 458)], fill=GOLD[1], outline=INK)
    im = px.dither_mask(im, (_XS - 280) ** 2 + (_YS - 452) ** 2 < 40 ** 2, GOLD[0], 0.15); d = ImageDraw.Draw(im)
    d.polygon([(150, 530), (250, 510), (256, 526), (156, 546)], fill=PAPER[1], outline=INK)
    # 전경: 크게 잘린 철모(오른쪽 아래)
    d.chord([250, 540, 440, 720], 180, 360, fill=NIGHT[2], outline=INK); d.arc([262, 552, 430, 708], 200, 250, fill=STEEL[1], width=3)
    return im

def ov_cal(o, t):
    ts = step(t); y = int(-150 + 150 * out_back(seg(ts, 23.0, 23.4)))
    s = sign(o, [60, 14 + y, 300, 120 + y], "홍천을 내준 날")
    big(o, (170, 80 + y), "6.30", GOLD[1] if ts >= 25.0 else CREAM[0], scale=2); text(s, (240, 80 + y), "저녁", INK, px.FB11, "lm")

# ---------------- 4) 새벽 추모 (32~35초) ----------------
def memorial(t):
    ts = step(t); im = px.canvas(SKY[1]); im = px.dither(im, [0, 0, W, 140], SKY[0], 0.5); im = px.dither(im, [0, 190, W, 320], DAWN[0], 0.3); im = px.dither(im, [0, 250, W, 320], DAWN[2], 0.12)
    d = ImageDraw.Draw(im)
    d.polygon([(0, 300), (70, 262), (150, 290), (240, 256), (360, 284), (360, 340), (0, 340)], fill=HILL[0], outline=INK)
    d.rectangle([0, 340, W, H], fill=HILL[1]); im = px.dither(im, [0, 340, W, 390], HILL[0], 0.5); d = ImageDraw.Draw(im)
    d.line([(0, 350), (120, 360), (240, 352), (360, 362)], fill=RIVER[2], width=3)   # 먼 강줄기
    im = oval_shadow(im, 180, 486, 80, 9, 0.7)
    mon = sprite(110, 170, [([(8, 169), (18, 14), (55, 0), (92, 14), (102, 169)], (STEEL[0], CREAM[0], CREAM[1])), (("r", (0, 150, 109, 169)), STEEL)], sh=5)
    im = paste(im, mon, 125, 318); d = ImageDraw.Draw(im)
    for k in range(int(seg(ts, 32.3, 34.0) * 8)):
        x = 132 + k * 12; d.ellipse([x, 476, x + 8, 484], fill=CREAM[2], outline=INK); d.point((x + 4, 480), fill=GOLD[1])
    for cx in (100, 260):
        d.rectangle([cx - 5, 452, cx + 5, 484], fill=CREAM[2], outline=INK); fl = int(t * 30) % 3
        d.polygon([(cx, 438 - fl), (cx - 4, 450), (cx + 4, 450)], fill=GOLD[1], outline=INK); d.point((cx, 446), fill=GOLD[2])
        im = px.dither_mask(im, (_XS - cx) ** 2 + (_YS - 446) ** 2 < 26 ** 2, GOLD[0], 0.15); d = ImageDraw.Draw(im)
    # 전경: 크게 잘린 철모 + 소나무 가지
    d.chord([-60, 520, 120, 700], 180, 360, fill=NIGHT[2], outline=INK); d.arc([-50, 530, 110, 690], 200, 260, fill=STEEL[1], width=3); im = px.dither(im, [0, 600, 120, H], HILL[0], 0.4); d = ImageDraw.Draw(im)
    for k in range(6):
        x = 300 + k * 12; d.polygon([(W, 380 + k * 18), (x - 30, 400 + k * 18), (W, 410 + k * 18)], fill=OLIVE[0] if k % 2 else HILL[2], outline=INK)
    d.line([W, 370, 260, 470], fill=EARTH[0], width=6)
    return im

def ov_mem(o, t):
    ts = step(t); u = out_back(seg(ts, 32.0, 32.5)); yy = int(14 - 200 * (1 - u))
    s = sign(o, [20, yy, 340, yy + 150], "1950. 6. 25 ~ 6. 30")
    text(s, (40, yy + 62), "북한군 계획", INK, px.FB11, "lm"); big(o, (232, yy + 62), "첫날", CREAM[0], scale=2)
    text(s, (40, yy + 120), "실제로 걸린 시간", INK, px.FB11, "lm"); big(o, (232, yy + 120), "6일", GOLD[1], scale=2)

# ---------------- 타임라인 ----------------
CAPS = [(0, 2.6, "첫날 점령될 계획이던 춘천·홍천, 6일을 버텼다", "6일"), (2.6, 5.4, "1950년 6월 25일 새벽, 춘천의 국군 제6사단", "제6사단"),
        (5.4, 8.2, "북한군 계획은 첫날 가평~홍천까지", "첫날"), (8.2, 11.0, "이어 수원까지 내려가 퇴로를 끊으려 했다", "퇴로"),
        (11.0, 14.0, "소양강 앞, 국군 포병의 정확한 사격", "소양강"), (14.0, 17.0, "그날 북한군은 강을 건너지 못했다", "건너지"),
        (17.0, 20.0, "6월 27일, 명령에 따라 춘천에서 물러났다", "6월 27일"), (20.0, 23.0, "물러나면서도 홍천에서 다시 길을 막았다", "홍천"),
        (23.0, 26.0, "홍천을 내준 건 6월 30일 저녁이었다", "6월 30일"), (26.0, 29.0, "북한군의 포위 계획은 크게 어긋났다", "어긋났다"),
        (29.0, 32.0, "그 사이 한강 남쪽에 방어선을 세울 시간을 벌었다", "시간"), (32.0, T, "그 6일을 지킨 모든 이를 기억합니다", "기억")]
SHAKES = []
SFX = [(0.0, "whoosh_soft")] + [(0.4 + k * 0.2, "tick") for k in range(5)] + [(1.4, "blip_soft"), (1.6, "blip_soft"), (2.4, "whoosh_soft"), (2.6, "blip_soft"), (3.2, "blip_soft"),
       (5.4, "blip_soft"), (5.6, "whoosh_soft"), (7.0, "clank"), (8.2, "blip_soft"), (8.4, "whoosh_soft"), (9.8, "blip_soft"), (10.2, "whoosh_rise"), (11.0, "blip_soft")] + \
      [(t0, "boom") for t0, _, _ in PUFFS[:4]] + [(14.0, "blip_soft"), (14.6, "blip_soft"), (16.8, "whoosh_soft"), (17.0, "blip_soft"), (17.6, "blip_soft"), (17.8, "whoosh_soft"),
       (20.0, "clank"), (20.6, "blip_soft"), (22.8, "whoosh_soft"), (23.0, "blip_soft")] + [(23.2 + k * 0.36, "tick") for k in range(6)] + \
      [(25.0, "clank"), (25.8, "whoosh_soft"), (26.0, "blip_soft"), (27.6, "blip_soft"), (29.0, "blip_soft"), (29.2, "whoosh_soft"), (30.6, "blip_soft"), (31.8, "whoosh_soft"), (32.0, "blip_soft")]
SILENT = [(10.9, 11.1)]

ZIN = (10.2, 11.0)
def scene_at(t):
    if t < 2.6:
        z = 1.0 + 0.06 * in_out(seg(t, 0, 2.6)); return valley(t), 180, 340 - 20 * in_out(seg(t, 0, 2.6)), z, ov_hook
    if t < ZIN[0]:
        z = 1.0 + 0.05 * in_out(seg(t, 5.4, 7.0)) - 0.05 * in_out(seg(t, 8.2, 9.6)); return mapscene(t, "plan"), 180, 360, z, ov_map
    if t < ZIN[1]:   # 지도의 소양강으로 파고듦(연속 줌 → 강가)
        u = in_cubic(seg(t, ZIN[0], ZIN[1])); return mapscene(t, "plan"), 180 + (230 - 180) * u, 360 + (270 - 360) * u, 1.0 + 4.0 * u, ov_map
    if t < 17.0:
        z = 1 + 0.6 * (1 - out_cubic(seg(t, ZIN[1], ZIN[1] + 0.8))) + 0.05 * in_out(seg(t, 14.0, 17.0)); return valley(t, True), 180, 330, z, ov_river
    if t < 23.0:
        z = 1.05 - 0.05 * in_out(seg(t, 17.0, 18.0)) + 0.06 * in_out(seg(t, 19.6, 22.0)); return mapscene(t, "retreat"), 180 + 40 * in_out(seg(t, 19.6, 22.0)), 380, z, ov_map
    if t < 26.0:
        z = 1.0 + 0.06 * in_out(seg(t, 23.0, 26.0)); return calendar(t), 180, 300, z, ov_cal
    if t < 32.0:
        z = 1.0 + 0.04 * in_out(seg(t, 26.0, 32.0)); return mapscene(t, "end"), 180, 380, z, ov_map
    z = 1.0 + 0.05 * in_out(seg(t, 32.0, T)); return memorial(t), 180 - 20 * in_out(seg(t, 32.0, T)), 340, z, ov_mem

def overlay(out, t, fn):
    """간판·칩: 카메라 줌·흔들림과 무관하게 화면에 고정(줌으로 글자가 잘리지 않게)"""
    h = Image.new("RGB", (W, H), (255, 0, 255)); fn(h, t)
    key = (np.asarray(h) == (255, 0, 255)).all(-1); O = np.asarray(out).copy(); U = np.asarray(px.up(h))
    K = np.repeat(np.repeat(~key, S, 0), S, 1); O[K] = U[K]; return Image.fromarray(O)

BOUNDS = [(2.3, 2.6), (16.7, 17.0), (22.7, 23.0), (25.7, 26.0), (31.7, 32.0)]
def frame(t):
    im, cx, cy, z, ov = scene_at(t); out = px.cam(px.limit(im, 18), cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: nim, ncx, ncy, nz, _ = scene_at(b + 0.001); out = px.dissolve(out, px.cam(px.limit(nim, 18), ncx, ncy, nz), seg(t, a, b))
    out = px.shake(out, t, SHAKES); out = overlay(out, t, ov); return px.hud(out, t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD122", SFX, SILENT, only=[0.2, 2, 4, 7.5, 10.4, 12.5, 15.5, 18.5, 21.5, 24.8, 27.8, 30.8, 34.5])
    else: px.render_video(frame, T, OUT, "MD122", SFX, SILENT, bgm="heal3"); print("done")
