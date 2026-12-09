"""75편 무한궤도(mud·pressbox·trackloop·oldtrack), 76편 아프간 미라클 작전(buses·cabin·arrive).
f(t, a) → 270x480 RGB. 화면: 본문 95~345 (위는 태그·챕터 제목, 아래는 자막).
75편: 원리 설명용 개략 그림(실제 차량 치수·접지 면적과 다름).
76편: 차분한 기록 톤. 개략 그림(실제 장소·차량·인원 배치 아님), 게임 연출 없음."""
import math, random
from PIL import ImageDraw
import ui
from ui import W, H, INK, CREAM, GOLD, RED, CYAN, HUD, F11
from kit import clamp, ease, eout, col
from kit_43_44 import frame, arrow
from kit_73_74 import label

SKY0, SKY1 = (120, 156, 190), (196, 210, 214)
MUD, MUD_D, MUD_L = (112, 86, 58), (82, 62, 42), (140, 110, 76)
OLIVE, OLIVE_D, OLIVE_L = (98, 110, 70), (66, 76, 48), (130, 142, 96)
TRK, TRK_D, TRK_L = (70, 70, 72), (44, 44, 46), (110, 110, 112)
CAR, CAR_D = (60, 110, 170), (40, 76, 120)
GREEN = (120, 220, 130)
GROUND = 270

def leader(d, x, y, tx, ty, s, c):
    d.line([x, y, tx, ty + 6], fill=c); d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=c)
    label(d, tx, ty, s, c)

# ── 75편 ──
def mudground(d, y=GROUND, scroll=0.0, dents=()):
    d.rectangle([0, y, W, 345], fill=MUD)
    d.rectangle([0, y, W, y + 3], fill=MUD_L)
    rnd = random.Random(3)
    for i in range(40):
        x = (rnd.uniform(0, W + 40) - scroll) % (W + 40) - 20; yy = rnd.uniform(y + 8, 340)
        d.rectangle([x, yy, x + 3, yy + 1], fill=MUD_D)
    for x0, x1, dep in dents:   # 눌린 자리
        d.chord([x0, y - dep, x1, y + dep], 0, 180, fill=MUD_D)

def draw_car(d, cx, base, sink=0):
    b = base + sink
    d.rectangle([cx - 36, b - 26, cx + 36, b - 10], fill=CAR, outline=INK)
    d.polygon([(cx - 18, b - 26), (cx - 10, b - 38), (cx + 14, b - 38), (cx + 22, b - 26)], fill=CAR_D, outline=INK)
    d.rectangle([cx - 8, b - 35, cx + 10, b - 27], fill=(170, 200, 220))
    for wx in (cx - 22, cx + 22):
        d.ellipse([wx - 9, b - 18, wx + 9, b], fill=TRK_D, outline=INK); d.ellipse([wx - 3, b - 12, wx + 3, b - 6], fill=TRK_L)

def draw_tank(d, cx, base, sink=0, L=110, contact=None):
    b = base + sink; x0, x1 = cx - L / 2, cx + L / 2
    d.rectangle([x0 + 4, b - 38, x1 - 4, b - 18], fill=OLIVE, outline=INK)
    d.polygon([(x1 - 4, b - 38), (x1 + 6, b - 30), (x1 - 4, b - 18)], fill=OLIVE_D, outline=INK)
    d.rectangle([cx - 24, b - 52, cx + 16, b - 38], fill=OLIVE_L, outline=INK)
    d.rectangle([cx + 16, b - 47, x1 + 34, b - 43], fill=OLIVE_D, outline=INK)
    d.rounded_rectangle([x0, b - 20, x1, b], radius=10, fill=TRK, outline=INK)
    for i in range(5):
        wx = x0 + 18 + i * (L - 36) / 4; d.ellipse([wx - 7, b - 15, wx + 7, b - 1], fill=TRK_L, outline=INK)
    if contact: d.rectangle([x0 + 8, b - 3, x1 - 8, b + 1], fill=contact)

def draw_truck(d, cx, base, sink=0, contact=None):
    b = base + sink
    d.rectangle([cx - 56, b - 40, cx + 30, b - 14], fill=OLIVE, outline=INK)
    d.rectangle([cx + 30, b - 34, cx + 56, b - 14], fill=OLIVE_L, outline=INK)
    d.rectangle([cx + 40, b - 30, cx + 52, b - 22], fill=(170, 196, 200))
    for wx in (cx - 40, cx - 18, cx + 40):
        d.ellipse([wx - 10, b - 20, wx + 10, b], fill=TRK_D, outline=INK)
        if contact: d.rectangle([wx - 5, b - 2, wx + 5, b + 2], fill=contact)

def mud(t, a):
    """진흙 땅 옆모습(개략). mode=vs(왼쪽 승용차·오른쪽 전차, 차가 더 깊이 빠짐: car_text, tank_text)|wheel(바퀴 트럭: 닿는 점 빨강+몰린 화살표)|track(전차: 긴 띠 초록+고른 화살표).
    args: t0(빠지기·화살표 시작), cam(카메라가 차를 따라 감: 땅이 흐름), top, foot"""
    im = ui.grad(SKY0, SKY1); d = ImageDraw.Draw(im)
    mode = a.get("mode", "vs"); t0 = a.get("t0", 0.6); k = ease((t - t0) / 1.6)
    scroll = t * 30 if a.get("cam") else 0
    if mode == "vs":
        mudground(d, scroll=scroll, dents=[(38, 106, 6 * k), (60, 128, 6 * k), (140, 246, 2 * k)])
        draw_car(d, 80, GROUND, sink=12 * k); draw_tank(d, 194, GROUND, sink=3 * k, L=100)
        if t >= t0 + 0.6:
            if a.get("car_text"): label(d, 80, 196, a["car_text"], RED)
            if a.get("tank_text"): label(d, 194, 196, a["tank_text"], GREEN)
    elif mode == "wheel":
        mudground(d, scroll=scroll)
        draw_truck(d, 135, GROUND, sink=10 * k, contact=RED if t >= t0 else None)
        if t >= t0:
            for wx in (95, 117, 175):
                for j in range(3): arrow(d, wx - 4 + j * 4, GROUND - 2 + 10 * k, wx - 4 + j * 4, GROUND + 22 + 10 * k, RED, 1, 3)
        if a.get("text") and t >= t0 + 0.5: label(d, 135, 316, a["text"], RED)
    else:
        mudground(d, scroll=scroll)
        draw_tank(d, 130, GROUND, sink=3 * k, L=150, contact=GREEN if t >= t0 else None)
        if t >= t0:
            for i in range(10):
                x = 70 + i * 12.5; arrow(d, x, GROUND + 2 + 3 * k, x, GROUND + 16 + 3 * k, GREEN, 1, 3)
        if a.get("text") and t >= t0 + 0.5: label(d, 135, 316, a["text"], GREEN)
    frame(d, a)
    return im

def pressbox(t, a):
    """같은 무게 두 상자: 왼쪽은 가는 다리(깊이 박힘), 오른쪽은 넓은 판(얕게). args: t0, weight_text, left_text, right_text, formula(위 공식 띠), formula_t, top, foot"""
    im = ui.grad((60, 66, 80), (96, 100, 110)); d = ImageDraw.Draw(im)
    t0 = a.get("t0", 0.5); k = ease((t - t0) / 1.4); gy = 262
    d.rectangle([0, gy, W, 345], fill=(196, 172, 120))
    rnd = random.Random(5)
    for i in range(70):
        x = rnd.uniform(0, W); y = rnd.uniform(gy + 4, 340); d.point((x, y), fill=(160, 136, 92))
    for cx, wide, dep in ((72, False, 34 * k), (198, True, 5 * k)):
        top = gy - 70 + dep
        d.rectangle([cx - 30, top, cx + 30, top + 40], fill=(150, 120, 80), outline=INK)
        ui.ktext(d, (cx - F11.getlength(a.get("weight_text", "10kg")) / 2, top + 14), a.get("weight_text", "10kg"), CREAM, F11)
        if wide:
            d.rectangle([cx - 46, top + 40, cx + 46, top + 70], fill=(120, 124, 130), outline=INK)
            d.rectangle([cx - 46, gy + dep - 1, cx + 46, gy + dep + 1], fill=GREEN if t >= t0 else INK)
        else:
            d.rectangle([cx - 3, top + 40, cx + 3, top + 70], fill=(120, 124, 130), outline=INK)
            d.rectangle([cx - 3, gy + dep - 1, cx + 3, gy + dep + 1], fill=RED if t >= t0 else INK)
            d.polygon([(cx - 3, gy), (cx - 9, gy), (cx - 3, gy - 4)], fill=(170, 146, 98))
    if t >= t0 + 1.0:
        if a.get("left_text"): label(d, 72, 312, a["left_text"], RED)
        if a.get("right_text"): label(d, 198, 312, a["right_text"], GREEN)
    ft = a.get("formula_t")
    if a.get("formula") and ft is not None and t >= ft:
        s = a["formula"]; w = F11.getlength(s) + 16; x = (W - w) / 2
        d.rectangle([x, 136, x + w, 156], fill=(20, 24, 32), outline=GOLD)
        ui.ktext(d, (x + 8, 140), s, GOLD, F11)
    frame(d, a)
    return im

# 궤도 고리: 뒤(왼쪽) 구동륜, 앞(오른쪽) 유동륜. 차는 오른쪽으로 감
TX0, TX1, TY0, TY1 = 46, 226, 206, 262
TR_ = (TY1 - TY0) / 2

def _loop_pt(s):
    """둘레 위치 s → (x,y). 방향: 아래(오른→왼) → 뒤 반원(위로) → 위(왼→오른) → 앞 반원(아래로)"""
    r = TR_; cl, cr = TX0 + r, TX1 - r; yc = TY0 + r; L = cr - cl; P = 2 * L + 2 * math.pi * r
    s %= P
    if s < L: return cr - s, TY1, 0.0
    s -= L
    if s < math.pi * r: an = math.pi / 2 + s / r; return cl + r * math.cos(an), yc + r * math.sin(an), an
    s -= math.pi * r
    if s < L: return cl + s, TY0, math.pi
    s -= L; an = -math.pi / 2 + s / r; return cr + r * math.cos(an), yc + r * math.sin(an), an

def _loop_len():
    r = TR_; return 2 * ((TX1 - r) - (TX0 + r)) + 2 * math.pi * r

def trackloop(t, a):
    """궤도 옆 단면(개략, 앞=오른쪽): 구동륜이 궤도판을 감아 돌리고 아래쪽 궤도판은 땅에 멈춰 있음(카메라가 차를 따라 감).
    args: speed, mark(빨간 궤도판 1장 표시), hl=ground|sprocket, tags[{part:sprocket|idler|road|link|ground,text,t,color}], stop_t(멈춤), gap_t(궤도판 하나 빠짐: 멈춤+빨간 X), top, foot"""
    im = ui.grad(SKY0, SKY1); d = ImageDraw.Draw(im)
    v = a.get("speed", 26.0); stop = a.get("gap_t", a.get("stop_t"))
    te = t if stop is None else min(t, stop)
    off = v * te
    mudground(d, y=TY1 + 4, scroll=off)
    for i in range(14):   # 땅의 눈금(차가 오른쪽으로 가는 느낌)
        x = (i * 24 - off) % (W + 24) - 12; d.line([x, TY1 + 10, x, TY1 + 14], fill=MUD_L)
    # 차체
    d.rectangle([TX0 - 6, 164, TX1 + 6, TY0 - 4], fill=OLIVE, outline=INK)
    d.polygon([(TX1 + 6, 164), (TX1 + 22, 176), (TX1 + 6, TY0 - 4)], fill=OLIVE_D, outline=INK)
    d.rectangle([110, 140, 180, 164], fill=OLIVE_L, outline=INK); d.rectangle([180, 148, 262, 153], fill=OLIVE_D, outline=INK)
    # 바퀴들
    r = TR_; cl, cr = TX0 + r, TX1 - r; yc = TY0 + r
    spin = -off / 18.0
    def wheel(x, y, rad, teeth=False):
        d.ellipse([x - rad, y - rad, x + rad, y + rad], fill=TRK_L, outline=INK)
        for j in range(8 if teeth else 4):
            an = spin + j * math.pi / (4 if teeth else 2)
            d.line([x, y, x + math.cos(an) * (rad - 2), y + math.sin(an) * (rad - 2)], fill=TRK_D, width=2 if teeth else 1)
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=TRK_D)
    hl = a.get("hl")
    wheel(cl, yc, r - 7, teeth=True)
    if hl == "sprocket": d.ellipse([cl - r + 4, yc - r + 4, cl + r - 4, yc + r - 4], outline=GOLD, width=2)
    wheel(cr, yc - 2, r - 10)
    for i in range(5): wheel(cl + 22 + i * (cr - cl - 44) / 4, TY1 - 11, 10)
    # 궤도판
    P = _loop_len(); n = 34; gap = P / n
    gap_i = 10 if a.get("gap_t") is not None and t >= a["gap_t"] else None
    for i in range(n):
        if i == gap_i: continue
        x, y, an = _loop_pt(i * gap + off)
        c = TRK_D
        if hl == "ground" and y >= TY1 - 0.5 and gap_i is None: c = GOLD
        if a.get("mark") and i == 0: c = RED
        dx, dy = math.cos(an) * 4, math.sin(an) * 4; nx, ny = -math.sin(an) * 3, math.cos(an) * 3
        d.polygon([(x - dx - nx, y - dy - ny), (x + dx - nx, y + dy - ny), (x + dx + nx, y + dy + ny), (x - dx + nx, y - dy + ny)], fill=c, outline=INK)
    if gap_i is not None:
        x, y, _ = _loop_pt(gap_i * gap + off)
        d.line([x - 7, y - 7, x + 7, y + 7], fill=RED, width=3); d.line([x - 7, y + 7, x + 7, y - 7], fill=RED, width=3)
    pos = {"sprocket": (cl, yc, 40, 112), "idler": (cr, yc - 2, 222, 112), "road": (cl + 22 + 2 * (cr - cl - 44) / 4, TY1 - 11, 135, 300),
           "link": (135, TY0, 135, 118), "ground": (90, TY1 + 1, 70, 306)}
    for tg in a.get("tags", []):
        if t < tg.get("t", 0): continue
        x, y, tx, ty = pos[tg["part"]]; leader(d, x, y, tx, ty, tg["text"], col(tg.get("color"), GOLD))
    frame(d, a)
    return im

SEP0, SEP1 = (150, 140, 120), (196, 186, 160)
def oldtrack(t, a):
    """옛 사진 톤(개략). mode=crawler(옛 무한궤도 트랙터 + 작은 애벌레가 나란히 기어감, name_text)|trench(마름모꼴 초기 전차가 참호를 건넘: cross[t0,t1], width_text).
    args: top, foot"""
    im = ui.grad(SEP0, SEP1); d = ImageDraw.Draw(im)
    mode = a.get("mode", "crawler"); gy = 262
    d.rectangle([0, gy, W, 345], fill=(118, 104, 82)); d.rectangle([0, gy, W, gy + 2], fill=(140, 126, 100))
    if mode == "crawler":
        x = 60 + t * 12
        d.rounded_rectangle([x - 50, gy - 22, x + 50, gy], radius=11, fill=(70, 64, 56), outline=INK)
        for i in range(9): d.line([x - 44 + i * 11, gy - 21, x - 44 + i * 11, gy - 1], fill=(100, 92, 80))
        d.rectangle([x - 44, gy - 60, x + 30, gy - 22], fill=(108, 98, 84), outline=INK)
        d.rectangle([x + 10, gy - 84, x + 18, gy - 60], fill=(60, 56, 50), outline=INK)
        for j in range(4):  # 굴뚝 연기
            pp = (t * 0.6 + j * 0.25) % 1; d.ellipse([x + 12 + pp * 20 - 5, gy - 92 - pp * 40 - 5, x + 12 + pp * 20 + 5, gy - 92 - pp * 40 + 5], fill=(170, 164, 150))
        cx = 150 + t * 10   # 애벌레
        for i in range(8):
            yy = gy + 22 - 4 * abs(math.sin(t * 4 + i * 0.7)) * (1 if i % 2 else 0.4)
            d.ellipse([cx + i * 9 - 6, yy - 6, cx + i * 9 + 6, yy + 6], fill=(118, 150, 70), outline=INK)
        d.ellipse([cx + 66, gy + 14, cx + 76, gy + 24], fill=INK)
        if a.get("name_text") and t >= a.get("name_t", 0.8): label(d, 135, 300, a["name_text"], GOLD)
    else:
        tw0, tw1 = 120, 166
        d.rectangle([tw0, gy, tw1, 330], fill=(60, 52, 40)); d.rectangle([tw0 - 3, gy - 2, tw0, gy + 4], fill=(96, 84, 64))
        rnd = random.Random(2)
        for i in range(5):
            cx = rnd.uniform(10, 260)
            if tw0 - 20 < cx < tw1 + 20: continue
            d.chord([cx - 16, gy - 4, cx + 16, gy + 10], 0, 180, fill=(96, 84, 64))
        c0, c1 = a.get("cross", [0.6, 4.0]); k = ease((t - c0) / max(0.1, c1 - c0))
        x = 30 + k * 200; tilt = 0
        L = 96; pts = [(x - L / 2, gy - 4), (x - L / 2 - 4, gy - 30), (x - L / 2 + 14, gy - 52), (x + L / 2 + 10, gy - 52), (x + L / 2 + 18, gy - 26), (x + L / 2, gy - 2)]
        d.polygon(pts, fill=(104, 100, 84), outline=INK)
        d.polygon([(p[0] + (0 if i in (0, 5) else 0), p[1]) for i, p in enumerate(pts)], outline=(60, 56, 48))
        for i in range(10): d.line([x - L / 2 + 4 + i * 10, gy - 4, x - L / 2 + 10 + i * 10, gy - 50], fill=(84, 80, 66))
        d.rectangle([x - 14, gy - 40, x + 10, gy - 22], fill=(124, 118, 98), outline=INK)
        if a.get("width_text") and t >= a.get("width_t", 0.3):
            d.line([tw0, gy + 30, tw1, gy + 30], fill=GOLD); d.line([tw0, gy + 26, tw0, gy + 34], fill=GOLD); d.line([tw1, gy + 26, tw1, gy + 34], fill=GOLD)
            label(d, (tw0 + tw1) / 2, gy + 40, a["width_text"], GOLD)
    frame(d, a)
    return im

# ── 76편 ──
NIGHT0, NIGHT1 = (14, 18, 34), (40, 44, 62)
def buses(t, a):
    """밤 도로 옆모습(개략): 버스가 줄지어 오른쪽 공항 문으로. args: n(버스 수), go[t0,t1], count(버스 위 번호), gate_text, flare(먼 하늘 조명 불빛), top, foot"""
    im = ui.grad(NIGHT0, NIGHT1); d = ImageDraw.Draw(im); gy = 270
    rnd = random.Random(11)
    for i in range(40): d.point((rnd.uniform(0, W), rnd.uniform(100, 200)), fill=(150, 150, 170))
    for i in range(6):   # 먼 산
        x = i * 60 - 20; d.polygon([(x, 236), (x + 40, 206 + (i % 3) * 8), (x + 80, 236)], fill=(28, 32, 46))
    d.rectangle([0, 236, W, gy], fill=(26, 28, 36)); d.rectangle([0, gy, W, 345], fill=(36, 36, 40))
    for i in range(10): d.rectangle([(i * 30 - t * 20) % W, gy + 20, (i * 30 - t * 20) % W + 12, gy + 22], fill=(120, 116, 90))
    if a.get("flare"):
        for j in range(2):
            p = (t * 0.25 + j * 0.5) % 1; fx = 60 + j * 120; fy = 120 + p * 70
            d.ellipse([fx - 3, fy - 3, fx + 3, fy + 3], fill=(255, 236, 180)); d.ellipse([fx - 9, fy - 9, fx + 9, fy + 9], outline=(110, 100, 80))
    gx = 236   # 문
    d.rectangle([gx, 214, gx + 6, gy], fill=(110, 110, 120)); d.rectangle([gx + 24, 214, gx + 30, gy], fill=(110, 110, 120))
    d.rectangle([gx - 4, 206, gx + 34, 214], fill=(140, 140, 150))
    d.ellipse([gx - 8, 196, gx + 2, 206], fill=(255, 230, 160))
    if a.get("gate_text"): label(d, 220, 176, a["gate_text"], CREAM)
    n = a.get("n", 6); g0, g1 = a.get("go", [0.4, 4.4]); k = clamp((t - g0) / max(0.1, g1 - g0))
    for i in range(n):
        x = -60 - i * 50 + k * (260 + 50 * (n - 1) * 0.55)
        x = min(x, gx - 30 - i * 44)
        if x < -60: continue
        d.rectangle([x - 22, gy - 30, x + 22, gy - 6], fill=(200, 196, 180), outline=INK)
        for j in range(5): d.rectangle([x - 18 + j * 8, gy - 26, x - 13 + j * 8, gy - 18], fill=(250, 220, 140))
        for wx in (x - 13, x + 13): d.ellipse([wx - 5, gy - 10, wx + 5, gy], fill=(30, 30, 30))
        d.polygon([(x + 22, gy - 14), (x + 60, gy - 20), (x + 60, gy - 4), (x + 22, gy - 8)], fill=(120, 116, 80))
        if a.get("count") and k > 0: ui.ktext(d, (x - 3, gy - 44), str(i + 1), CREAM, F11)
    frame(d, a)
    return im

HOLD = (70, 74, 80)
def cabin(t, a):
    """수송기 화물칸 안(개략, 어두운 회색): 바닥에 앉은 사람들(작은 사람=아이), stand(서 있는 승무원 수), dim. args: n, kids, stand, top, foot"""
    im = ui.grad((40, 42, 48), (58, 60, 66)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 120, 260, 300], radius=30, fill=HOLD, outline=INK)
    for i in range(7): d.line([30 + i * 35, 124, 30 + i * 35, 296], fill=(60, 64, 70))
    d.rectangle([10, 288, 260, 300], fill=(52, 54, 58))
    for i in range(3): d.ellipse([50 + i * 80, 140, 60 + i * 80, 148], fill=(200, 210, 190))
    n = a.get("n", 30); kids = a.get("kids", 0.4); rnd = random.Random(21)
    for i in range(n):
        row = i % 3; x = 24 + (i // 3) * (220 / max(1, (n + 2) // 3)) + row * 6; y = 286 - row * 18
        small = rnd.random() < kids; s = 0.65 if small else 1.0
        sh = rnd.choice([(84, 70, 66), (96, 88, 74), (70, 76, 92), (110, 90, 84)])
        b = 0.6 * math.sin(t * 1.5 + i)
        d.rectangle([x - 5 * s, y - 14 * s + b, x + 5 * s, y], fill=sh)
        d.ellipse([x - 4 * s, y - 22 * s + b, x + 4 * s, y - 14 * s + b], fill=(150, 120, 96))
    for j in range(a.get("stand", 0)):
        x = 214 + j * 16; y = 288
        d.rectangle([x - 5, y - 36, x + 5, y - 8], fill=(90, 100, 80)); d.rectangle([x - 4, y - 8, x - 1, y], fill=(60, 60, 60)); d.rectangle([x + 1, y - 8, x + 4, y], fill=(60, 60, 60))
        d.ellipse([x - 5, y - 46, x + 5, y - 36], fill=(150, 120, 96))
    frame(d, a)
    return im

def arrive(t, a):
    """공항 계류장(개략, 맑은 오후): 왼쪽 회색 수송기 꼬리 + 사람들이 줄지어 오른쪽 건물로 걸어감(작은 사람=아이). args: n, walk[t0,t1], kids, top, foot"""
    im = ui.grad((150, 186, 214), (214, 222, 222)); d = ImageDraw.Draw(im); gy = 280
    d.rectangle([0, 240, W, 345], fill=(150, 150, 146)); d.rectangle([0, 240, W, 242], fill=(176, 176, 170))
    for i in range(6): d.rectangle([i * 50, 300, i * 50 + 24, 302], fill=(220, 200, 90))
    d.rectangle([190, 176, 270, 240], fill=(190, 196, 200), outline=INK)
    for i in range(4): d.rectangle([196 + i * 18, 190, 208 + i * 18, 224], fill=(120, 150, 170))
    d.polygon([(0, 236), (0, 150), (40, 150), (72, 214), (80, 236)], fill=(128, 134, 140), outline=INK)  # 꼬리
    d.polygon([(10, 236), (70, 236), (60, 250), (20, 250)], fill=(110, 116, 120), outline=INK)            # 램프
    n = a.get("n", 16); w0, w1 = a.get("walk", [0.3, 5.0]); k = clamp((t - w0) / max(0.1, w1 - w0)); rnd = random.Random(8)
    for i in range(n):
        p = clamp(k * 1.25 - i * 0.04); x = 50 + p * 150 - i * 2; y = gy - (i % 2) * 8
        if p <= 0: continue
        small = rnd.random() < a.get("kids", 0.4); s = 0.65 if small else 1.0
        sh = rnd.choice([(84, 70, 66), (96, 88, 74), (70, 76, 92), (110, 90, 84)])
        st = 1 if int(t * 6 + i) % 2 else -1
        d.rectangle([x - 4 * s, y - 24 * s, x + 4 * s, y - 8 * s], fill=sh)
        d.line([x - 2 * s, y - 8 * s, x - 2 * s - st, y], fill=(50, 50, 50), width=2); d.line([x + 2 * s, y - 8 * s, x + 2 * s + st, y], fill=(50, 50, 50), width=2)
        d.ellipse([x - 4 * s, y - 32 * s, x + 4 * s, y - 24 * s], fill=(150, 120, 96))
    frame(d, a)
    return im

def _k(f, doc): return (f, [], set(), doc)

KIT = {
    "mud":       _k(mud, "진흙 땅 옆모습(개략). mode=vs(왼 승용차 깊이·오른 전차 얕게 빠짐: car_text, tank_text)|wheel(바퀴 트럭: 닿는 점 빨강+몰린 화살표, text)|track(전차: 긴 띠 초록+고른 화살표, text), t0, cam(땅 흐름), top, foot"),
    "pressbox":  _k(pressbox, "같은 무게 두 상자: 가는 다리(깊이 박힘) vs 넓은 판(얕게). args: t0, weight_text, left_text, right_text, formula+formula_t(위 공식 띠), top, foot"),
    "trackloop": _k(trackloop, "궤도 옆 단면(개략, 앞=오른쪽): 구동륜이 궤도판을 감아 돌리고 아래 궤도판은 땅에 멈춤. args: speed, mark(빨간 판 1장), hl=ground|sprocket, tags[{part:sprocket|idler|road|link|ground,text,t,color}], stop_t, gap_t(판 하나 빠짐+멈춤), top, foot"),
    "oldtrack":  _k(oldtrack, "옛 사진 톤(개략). mode=crawler(옛 궤도 트랙터+애벌레, name_text, name_t)|trench(마름모꼴 초기 전차가 참호 건넘: cross[t0,t1], width_text, width_t), top, foot"),
    "buses":     _k(buses, "밤 도로(개략): 버스가 줄지어 공항 문으로. args: n, go[t0,t1], count(번호), gate_text, flare(먼 하늘 조명 불빛), top, foot"),
    "cabin":     _k(cabin, "수송기 화물칸 안(개략, 어두운 회색): 앉은 사람들(작은 사람=아이). args: n, kids(비율), stand(서 있는 승무원 수), top, foot"),
    "arrive":    _k(arrive, "공항 계류장(개략, 오후): 회색 수송기 꼬리+사람들이 건물로 걸어감. args: n, walk[t0,t1], kids, top, foot"),
}
