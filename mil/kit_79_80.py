"""79편 혹한기 저체온증(coldman·thermo·core·aid), 80편 아파트 화재 살펴서 대피(apt·icons10·unit).
f(t, a) → 270x480 RGB. 화면: 본문 95~345 (위는 태그·챕터 제목, 아래는 자막).
모두 이해를 돕는 개략 그림(실제 의료 처치 장면·건물 구조와 다름). 글자는 270x480 프레임에 F11/FB11/FB22로 직접 찍음."""
import math, random
from PIL import ImageDraw
import ui
from ui import W, H, INK, CREAM, GOLD, RED, CYAN, F11, FB11, FB22
from kit import clamp, ease, eout, col
from kit_43_44 import frame, arrow
from kit_73_74 import label
from kit_77_78 import keyval, dashed

GREEN = (120, 220, 130)
ORANGE = (236, 140, 60)
SNOW0, SNOW1 = (150, 168, 186), (214, 222, 228)
SNOWG, SNOWG_D = (226, 232, 238), (190, 200, 210)
COAT, COAT_D, COAT_L = (92, 104, 72), (64, 74, 50), (124, 136, 98)
SKIN, SKIN_C = (226, 182, 150), (198, 196, 214)   # 보통 피부 / 차가워진 피부
WALL, WALL_D, FLOOR = (196, 190, 178), (160, 154, 144), (150, 128, 100)
BLANKET, BLANKET_D = (176, 70, 60), (136, 50, 44)

def blink(t, t0, hz=3): return t0 is not None and t >= t0 and int((t - t0) * hz) % 2 == 0

def ctext(d, y, s, c=CREAM, font=FB11):
    ui.ktext(d, ((W - font.getlength(s)) / 2, y), s, c, font)

# ── 79편 저체온증 ──
def snowfield(t, ground=300):
    im = ui.grad(SNOW0, SNOW1); d = ImageDraw.Draw(im)
    ui.mountains(d, 210, (170, 182, 196), 5, 22); ui.mountains(d, 240, (190, 200, 210), 8, 18)
    d.rectangle([0, ground, W, 345], fill=SNOWG); d.rectangle([0, ground, W, ground + 2], fill=SNOWG_D)
    rnd = random.Random(4)
    for i in range(18):
        x = rnd.uniform(0, W); y = rnd.uniform(ground + 8, 340); d.rectangle([x, y, x + 4, y + 1], fill=SNOWG_D)
    for i in range(46):  # 내리는 눈
        x = (rnd.uniform(0, W) + math.sin(t + i) * 6 - t * 8) % W
        y = (rnd.uniform(95, 345) + t * (24 + i % 5 * 6)) % 250 + 95
        d.rectangle([x, y, x + 1, y + 1], fill=(245, 248, 252))
    return im, d

def soldier(d, x, y, t, shiver=0.0, cold=0.0, stiff=0.0, s=1.0, breath=True):
    """발 위치 (x,y) 방한복 사람(정면, 상징 없음). shiver 0~1 떨림, cold 0~1 얼굴 창백, stiff 0~1 굳어 숙임"""
    k = lambda v: v * s
    jx = shiver * 2.2 * math.sin(t * 52) ; jy = shiver * 1.0 * math.sin(t * 47 + 1)
    x += jx; yb = y + jy
    lean = stiff * 6
    # 다리
    d.rectangle([x - k(13), yb - k(46), x - k(2), yb], fill=COAT_D)
    d.rectangle([x + k(2), yb - k(46), x + k(13), yb], fill=COAT_D)
    d.rectangle([x - k(15), yb - k(5), x - k(1), yb], fill=(40, 40, 38)); d.rectangle([x + k(1), yb - k(5), x + k(15), yb], fill=(40, 40, 38))
    # 몸통(방한 외투)
    top = yb - k(100) + lean
    d.rounded_rectangle([x - k(22), top, x + k(22), yb - k(40)], radius=int(k(6)), fill=COAT, outline=INK)
    d.line([x, top + k(4), x, yb - k(42)], fill=COAT_D)
    for i in range(3): d.line([x - k(20), top + k(18) + i * k(16), x + k(20), top + k(18) + i * k(16)], fill=COAT_D)
    # 팔(웅크림 → 팔짱)
    arm = clamp(0.5 + shiver * 0.5 + stiff * 0.5)
    ax = jx * 1.6
    d.rounded_rectangle([x - k(30) + ax, top + k(6), x - k(18) + ax, top + k(60)], radius=4, fill=COAT_L, outline=INK)
    d.rounded_rectangle([x + k(18) - ax, top + k(6), x + k(30) - ax, top + k(60)], radius=4, fill=COAT_L, outline=INK)
    if arm > 0.6: d.rounded_rectangle([x - k(26), top + k(32), x + k(26), top + k(44)], radius=4, fill=COAT_L, outline=INK)
    # 머리(방한모)
    sk = tuple(int(a + (b - a) * cold) for a, b in zip(SKIN, SKIN_C))
    hy = top - k(28) + lean * 0.6
    d.ellipse([x - k(14), hy, x + k(14), hy + k(30)], fill=sk, outline=INK)
    d.chord([x - k(16), hy - k(4), x + k(16), hy + k(22)], 180, 360, fill=COAT_D, outline=INK)
    d.rectangle([x - k(16), hy + k(8), x + k(16), hy + k(12)], fill=COAT_D)
    ey = hy + k(17)
    if stiff > 0.5: d.line([x - k(8), ey, x - k(3), ey], fill=INK); d.line([x + k(3), ey, x + k(8), ey], fill=INK)
    else: d.rectangle([x - k(7), ey - 1, x - k(5), ey + 1], fill=INK); d.rectangle([x + k(5), ey - 1, x + k(7), ey + 1], fill=INK)
    if shiver > 0.3:  # 이 딱딱
        d.line([x - k(4), ey + k(7), x + k(4), ey + k(7)], fill=INK)
        if int(t * 20) % 2: d.line([x - k(3), ey + k(8), x + k(3), ey + k(8)], fill=CREAM)
    # 입김
    if breath:
        p = (t * 0.7) % 1.0
        r = 3 + p * 9; bx = x + k(16) + p * 18; by = ey + k(4) - p * 10
        if p < 0.8: d.ellipse([bx - r, by - r * 0.6, bx + r, by + r * 0.6], outline=(240, 244, 248))
    return hy

def shake_marks(d, x, y, t, n=3):
    for i in range(n):
        o = 3 * math.sin(t * 30 + i)
        d.line([x + i * 5 + o, y, x + i * 5 + 3 + o, y + 6], fill=CYAN, width=1)

def mini_thermo(d, x, y, v, lo=26, hi=38, h=150, txt=True):
    """세로 온도계(위 y, 높이 h). v℃"""
    d.rounded_rectangle([x - 7, y, x + 7, y + h], radius=7, fill=(236, 240, 244), outline=INK)
    d.ellipse([x - 12, y + h - 6, x + 12, y + h + 18], fill=RED, outline=INK)
    f = clamp((v - lo) / (hi - lo)); yy = y + h - f * (h - 8)
    c = RED if v >= 35 else (ORANGE if v >= 32 else CYAN)
    d.rectangle([x - 3, yy, x + 3, y + h + 2], fill=RED)
    for tv in range(lo, hi + 1, 2):
        ty = y + h - (tv - lo) / (hi - lo) * (h - 8); d.line([x + 7, ty, x + 11, ty], fill=INK)
    if txt: label(d, x, yy - 18, f"{v:.1f}℃", c)

def coldman(t, a):
    """눈밭 방한복 사람(개략). args: shiver[[t,0~1]], cold[[t,0~1]], stiff[[t,0~1]], temp[[t,℃]](오른쪽 온도계), therm(온도계 표시),
    shake(떨림 표시), heat_t(몸에서 빠져나가는 열 화살표)+heat_text, warm_t(따뜻하다고 느낌 표시)+warm_text, bottle_t(술병), chips[{text,t,color,y,until}], top, foot"""
    im, d = snowfield(t)
    sh = keyval(a.get("shiver"), t, 0.0); cd = keyval(a.get("cold"), t, 0.0); st = keyval(a.get("stiff"), t, 0.0)
    cx = 110 if a.get("therm") else 135
    hy = soldier(d, cx, 304, t, sh, cd, st, s=1.15)
    if a.get("shake") and sh > 0.3:
        shake_marks(d, cx - 52, 200, t); shake_marks(d, cx + 40, 200, t)
    wt = a.get("warm_t")
    if wt is not None and t >= wt:  # 속은 따뜻하다고 느낌
        k = eout((t - wt) / 0.6)
        d.ellipse([cx - 22 * k, 215 - 18 * k, cx + 22 * k, 215 + 18 * k], outline=ORANGE, width=2)
        if a.get("warm_text"): label(d, cx, 140, a["warm_text"], ORANGE)
    ht = a.get("heat_t")
    if ht is not None and t >= ht:  # 피부로 열이 빠져나감
        for i, (dx, dy) in enumerate([(-1, -0.2), (1, -0.2), (-1, 0.6), (1, 0.6)]):
            p = ((t - ht) * 0.9 + i * 0.25) % 1.0
            x0 = cx + dx * 30; y0 = 200 + dy * 40
            arrow(d, x0 + dx * p * 20, y0, x0 + dx * (p * 20 + 18), y0, RED, 2, 4)
        if a.get("heat_text"): label(d, cx, 322, a["heat_text"], RED)
    bt = a.get("bottle_t")
    if bt is not None and t >= bt:
        bx, by = cx + 48, 300
        d.rectangle([bx - 6, by - 26, bx + 6, by], fill=(110, 170, 120), outline=INK); d.rectangle([bx - 3, by - 34, bx + 3, by - 26], fill=(110, 170, 120), outline=INK)
        d.rectangle([bx - 6, by - 18, bx + 6, by - 10], fill=CREAM)
    if a.get("therm"):
        mini_thermo(d, 222, 128, keyval(a.get("temp"), t, 36.5))
    for c in a.get("chips", []):
        if c.get("t", 0) <= t < c.get("until", 99): label(d, c.get("x", 135), c.get("y", 122), c["text"], col(c.get("color"), CREAM))
    frame(d, a)
    return im

BANDS = [(32, 35, "경증", GOLD), (28, 32, "중등도", ORANGE), (24, 28, "중증", RED)]

def thermo(t, a):
    """큰 온도계 + 저체온증 단계 띠(질병관리청 분류 32~35·28~32·28 미만). args: temp[[t,℃]], bands_t(띠 나타남), hl(0경증 1중등도 2중증)+hl_t,
    lines[{text,t,color}](오른쪽 설명 줄), line35(35℃ 선 강조 t), base_text(36.5 표시), top, foot"""
    im = ui.grad((40, 46, 58), (22, 26, 34)); d = ImageDraw.Draw(im)
    lo, hi = 24, 38; x = 70; y0 = 122; h = 196
    ty = lambda v: y0 + h - (v - lo) / (hi - lo) * h
    bt = a.get("bands_t")
    if bt is not None and t >= bt:
        for i, (b0, b1, nm, c) in enumerate(BANDS):
            k = clamp((t - bt - i * 0.3) / 0.4)
            if k <= 0: continue
            hl = a.get("hl"); on = hl == i and t >= a.get("hl_t", 0)
            dim = hl is not None and not on
            cc = c if not dim else tuple(int(v * 0.45) for v in c)
            d.rectangle([x + 16, ty(b1), x + 16 + 40 * k, ty(b0)], fill=cc)
            if on: d.rectangle([x + 15, ty(b1) - 1, x + 57, ty(b0) + 1], outline=CREAM)
            if k >= 1: ui.ktext(d, (x + 20, (ty(b1) + ty(b0)) / 2 - 6), nm, INK if not dim else (30, 30, 30), FB11, None)
    # 온도계
    d.rounded_rectangle([x - 9, y0 - 8, x + 9, y0 + h + 4], radius=9, fill=(236, 240, 244), outline=INK)
    d.ellipse([x - 15, y0 + h - 2, x + 15, y0 + h + 26], fill=RED, outline=INK)
    v = keyval(a.get("temp"), t, 36.5)
    d.rectangle([x - 4, ty(v), x + 4, y0 + h + 6], fill=RED)
    for tv in range(lo, hi + 1):
        yy = ty(tv); L = 6 if tv % 2 == 0 else 3
        d.line([x - 9, yy, x - 9 - L, yy], fill=CREAM)
        if tv in (28, 32, 35): ui.ktext(d, (x - 44, yy - 6), f"{tv}℃", CREAM, F11)
    if a.get("base_text"):
        yy = ty(36.5); d.line([x - 16, yy, x + 9, yy], fill=GREEN, width=2); ui.ktext(d, (x - 50, yy - 14), a["base_text"], GREEN, F11)
    l35 = a.get("line35")
    if l35 is not None and t >= l35:
        yy = ty(35); dashed(d, x - 20, yy, 250, yy, RED)
    # 현재 값
    label(d, x + 2, ty(v) - 16 if v > 34 else ty(v) - 16, f"{v:.1f}℃", RED if v < 35 else CREAM)
    for i, ln in enumerate(a.get("lines", [])):
        if t >= ln.get("t", 0): ui.ktext(d, (138, ln.get("y", 136 + i * 22)), ln["text"], col(ln.get("color"), CREAM), FB11 if ln.get("b") else F11)
    frame(d, a)
    return im

def core(t, a):
    """사람 상반신 단면(개략): 몸속(심부) 체온 vs 겨드랑이·입. args: core_t(몸속 빛), skin_t(바깥 X표), core_text, skin_text, top, foot"""
    im = ui.grad((40, 46, 58), (22, 26, 34)); d = ImageDraw.Draw(im)
    cx = 135
    d.ellipse([cx - 22, 112, cx + 22, 158], fill=(70, 80, 96), outline=CREAM)
    d.rounded_rectangle([cx - 52, 160, cx + 52, 318], radius=18, fill=(70, 80, 96), outline=CREAM)
    d.rounded_rectangle([cx - 76, 168, cx - 56, 300], radius=8, fill=(70, 80, 96), outline=CREAM)
    d.rounded_rectangle([cx + 56, 168, cx + 76, 300], radius=8, fill=(70, 80, 96), outline=CREAM)
    ct = a.get("core_t")
    if ct is not None and t >= ct:
        k = eout((t - ct) / 0.8); pul = 1 + 0.06 * math.sin(t * 5)
        for r, c in ((44, (150, 60, 40)), (32, (210, 90, 50)), (20, (250, 160, 80))):
            rr = r * k * pul; d.ellipse([cx - rr, 236 - rr * 1.2, cx + rr, 236 + rr * 1.2], fill=c)
        if a.get("core_text"): label(d, cx, 230, a["core_text"], GOLD)
    stt = a.get("skin_t")
    if stt is not None and t >= stt:
        for px, py, s in ((cx - 54, 176, "겨드랑이"), (cx, 148, "입")):
            d.ellipse([px - 6, py - 6, px + 6, py + 6], outline=CYAN, width=2)
            if t >= stt + 0.6: d.line([px - 7, py - 7, px + 7, py + 7], fill=RED, width=2); d.line([px - 7, py + 7, px + 7, py - 7], fill=RED, width=2)
        if a.get("skin_text"): label(d, 64, 128, a["skin_text"], CYAN)
    frame(d, a)
    return im

def room(t):
    im = ui.grad((214, 204, 188), (188, 178, 162)); d = ImageDraw.Draw(im)
    d.rectangle([0, 286, W, 345], fill=FLOOR); d.line([0, 286, W, 286], fill=(120, 100, 76), width=2)
    d.rectangle([18, 130, 78, 196], fill=(60, 70, 90), outline=INK); d.line([48, 130, 48, 196], fill=INK); d.line([18, 163, 78, 163], fill=INK)
    rnd = random.Random(5)
    for i in range(10):  # 창밖 눈
        x = 20 + (rnd.uniform(0, 56) + t * 4) % 56; y = 132 + (rnd.uniform(0, 62) + t * 18) % 62
        d.rectangle([x, y, x + 1, y + 1], fill=(230, 236, 240))
    # 난로
    d.rectangle([214, 236, 252, 286], fill=(80, 84, 90), outline=INK); d.rectangle([222, 250, 244, 274], fill=ORANGE if int(t * 4) % 2 else (250, 190, 90))
    for i in range(3):
        p = (t * 0.6 + i / 3) % 1; d.arc([200 - p * 20, 220 - p * 40, 230 - p * 20, 236 - p * 40], 200, 340, fill=(250, 214, 170))
    return im, d

def lying(d, x, y, t, blanket=0.0, wet=0.0, eyes=True):
    """누운 사람(머리 왼쪽, 발 위치 기준 바닥 y). blanket 0~1 덮임 비율, wet 0~1 젖은 외투 물방울"""
    d.rectangle([x - 70, y - 10, x + 80, y - 2], fill=(110, 112, 120), outline=INK)  # 매트
    d.ellipse([x - 70, y - 34, x - 44, y - 10], fill=SKIN_C, outline=INK)
    ey = y - 24
    if eyes: d.rectangle([x - 60, ey, x - 58, ey + 2], fill=INK)
    else: d.line([x - 62, ey + 1, x - 56, ey + 1], fill=INK)
    d.rounded_rectangle([x - 44, y - 30, x + 40, y - 10], radius=6, fill=COAT if wet > 0 else (200, 200, 196), outline=INK)
    d.rounded_rectangle([x + 40, y - 24, x + 80, y - 12], radius=4, fill=COAT_D, outline=INK)
    if wet > 0:
        for i in range(5):
            p = (t * 1.2 + i * 0.2) % 1
            dx = x - 36 + i * 17; d.rectangle([dx, y - 8 + p * 6, dx + 1, y - 6 + p * 6], fill=(120, 170, 220))
    if blanket > 0:
        w = 128 * blanket
        d.rounded_rectangle([x - 46, y - 36, x - 46 + w, y - 8], radius=8, fill=BLANKET, outline=INK)
        for i in range(int(w // 16)): d.line([x - 40 + i * 16, y - 34, x - 40 + i * 16, y - 10], fill=BLANKET_D)

def aid(t, a):
    """실내 응급조치(개략, 누운 사람). args: wet(젖은 외투)+off_t(벗김→마른 옷), blanket[t0,t1], bubble+bubble_t(말 걸기),
    cup_t(따뜻한 음료)+cup_x(마시게 하면 안 됨 X), bottle_x_t(술병 X), eyes(눈 뜸), phone_t(119 전화)+phone_text, top, foot"""
    im, d = room(t)
    off = a.get("off_t"); wet = 1.0 if a.get("wet") and (off is None or t < off) else 0.0
    b = a.get("blanket"); bl = clamp((t - b[0]) / max(0.01, b[1] - b[0])) if b else 0.0
    lying(d, 118, 300, t, ease(bl), wet, a.get("eyes", True))
    if off is not None and t >= off:  # 벗긴 젖은 외투
        d.rounded_rectangle([170, 270, 206, 290], radius=4, fill=COAT, outline=INK)
        for i in range(3):
            p = (t * 1.2 + i * 0.3) % 1; d.rectangle([178 + i * 10, 290 + p * 4, 179 + i * 10, 292 + p * 4], fill=(120, 170, 220))
    if a.get("bubble") and t >= a.get("bubble_t", 0):
        bx, by = 90, 206; w = F11.getlength(a["bubble"]) + 14
        d.rounded_rectangle([bx - w / 2, by - 10, bx + w / 2, by + 10], radius=6, fill=CREAM, outline=INK)
        d.polygon([(bx - 4, by + 10), (bx + 4, by + 10), (bx - 14, by + 24)], fill=CREAM)
        ui.ktext(d, (bx - w / 2 + 7, by - 6), a["bubble"], INK, F11, None)
    ct = a.get("cup_t")
    if ct is not None and t >= ct:
        cx, cy = 176, 236
        d.rectangle([cx - 10, cy, cx + 10, cy + 22], fill=CREAM, outline=INK); d.arc([cx + 6, cy + 4, cx + 18, cy + 16], 270, 90, fill=INK, width=2)
        for i in range(2):
            p = (t * 0.8 + i * 0.5) % 1; d.arc([cx - 8 + i * 8, cy - 14 - p * 10, cx + i * 8, cy - 2 - p * 10], 90, 270, fill=(250, 250, 250))
        if a.get("cup_x") and t >= ct + 0.6:
            d.line([cx - 16, cy - 10, cx + 16, cy + 28], fill=RED, width=3); d.line([cx - 16, cy + 28, cx + 16, cy - 10], fill=RED, width=3)
    bxt = a.get("bottle_x_t")
    if bxt is not None and t >= bxt:
        bx, by = 214, 222
        d.rectangle([bx - 6, by - 22, bx + 6, by + 4], fill=(110, 170, 120), outline=INK); d.rectangle([bx - 3, by - 30, bx + 3, by - 22], fill=(110, 170, 120), outline=INK)
        if t >= bxt + 0.5: d.line([bx - 14, by - 30, bx + 14, by + 8], fill=RED, width=3); d.line([bx - 14, by + 8, bx + 14, by - 30], fill=RED, width=3)
    pt = a.get("phone_t")
    if pt is not None and t >= pt:
        px, py = 222, 130
        d.rounded_rectangle([px - 16, py, px + 16, py + 52], radius=4, fill=(40, 44, 52), outline=INK)
        d.rectangle([px - 12, py + 6, px + 12, py + 44], fill=(60, 120, 90) if blink(t, pt, 2) else (40, 90, 70))
        ui.ktext(d, (px - FB11.getlength("119") / 2, py + 18), "119", CREAM, FB11, None)
        if a.get("phone_text"): label(d, px - 30, py + 58, a["phone_text"], GOLD)
    frame(d, a)
    return im

# ── 80편 아파트 화재 ──
FL = 6                       # 층 수
BX0, BX1 = 46, 224           # 건물 좌우
BY1 = 318                    # 1층 바닥
FH = 30                      # 층 높이
SX0, SX1 = 120, 150          # 가운데 계단실

def unit_box(f, u):
    """f층(1부터) u(0왼 1오른) 세대 사각형"""
    y1 = BY1 - (f - 1) * FH; y0 = y1 - FH
    return (BX0, y0, SX0, y1) if u == 0 else (SX1, y0, BX1, y1)

def flame(d, x, y, t, s=1.0):
    for i in range(3):
        ph = t * 9 + i * 2.1; hh = (12 + 4 * math.sin(ph)) * s; ww = (7 - i * 2) * s
        c = (RED, ORANGE, (255, 220, 110))[i]
        d.polygon([(x - ww, y), (x + ww, y), (x + math.sin(ph) * 2, y - hh + i * 3 * s)], fill=c)

def smoke_puff(d, x, y, r, c=(110, 110, 114)):
    d.ellipse([x - r, y - r * 0.8, x + r, y + r * 0.8], fill=c)

def apt(t, a):
    """아파트 옆 단면(개략, 6층·층마다 2세대·가운데 계단). args: fire[f,u], fire_t, smoke_t(창밖·복도 연기), stair_smoke(계단실에 연기 차오름 t),
    hl[{at:[f,u],t,color,text}](세대 테두리 강조+라벨), q_t(사람들 '?'), stay[{at,t}](집 안 대기 사람+닫힌 창), route{at,t0,t1,to:down|up}(계단으로 내려감),
    door_closed[f,u](불난 집 현관 닫힘 t는 door_t), top, foot"""
    im = ui.grad((150, 170, 192), (206, 212, 216)); d = ImageDraw.Draw(im)
    d.rectangle([0, BY1, W, 345], fill=(120, 126, 112))
    d.rectangle([BX0 - 4, BY1 - FL * FH - 8, BX1 + 4, BY1], fill=(170, 168, 160), outline=INK)
    d.rectangle([BX0 - 8, BY1 - FL * FH - 12, BX1 + 8, BY1 - FL * FH - 4], fill=(130, 130, 126), outline=INK)  # 옥상
    for f in range(1, FL + 1):
        for u in (0, 1):
            x0, y0, x1, y1 = unit_box(f, u)
            d.rectangle([x0, y0 + 2, x1, y1], fill=(222, 216, 202), outline=(120, 116, 108))
            wx = x0 + 10 if u == 0 else x1 - 34
            d.rectangle([wx, y0 + 8, wx + 24, y0 + 22], fill=(140, 176, 206), outline=INK)
            dx = x1 - 6 if u == 0 else x0 + 1
            d.rectangle([dx, y0 + 10, dx + 5, y1 - 1], fill=(120, 96, 70))  # 현관문(계단 쪽)
        y1 = BY1 - (f - 1) * FH
        d.line([BX0, y1, BX1, y1], fill=INK)
    # 계단실
    d.rectangle([SX0, BY1 - FL * FH, SX1, BY1], fill=(186, 184, 176), outline=INK)
    for f in range(FL):
        y1 = BY1 - f * FH
        d.line([SX0 + 2, y1 - 2, SX1 - 2, y1 - FH + 4], fill=(120, 116, 108), width=2)
    # 연기가 차오르는 계단
    sst = a.get("stair_smoke")
    if sst is not None and t >= sst:
        k = clamp((t - sst) / 2.5); top = BY1 - FH * FL * k
        for i in range(int(FL * FH * k / 8)):
            yy = BY1 - FH * 2 - i * 8
            if yy < top: break
            smoke_puff(d, 135 + 6 * math.sin(i + t * 2), yy, 11, (100, 100, 104))
    fire = a.get("fire"); ft = a.get("fire_t", 0)
    if fire and t >= ft:
        x0, y0, x1, y1 = unit_box(*fire)
        d.rectangle([x0 + 1, y0 + 3, x1 - 1, y1 - 1], fill=(120, 60, 40))
        for i in range(4): flame(d, x0 + 12 + i * 16, y1 - 2, t + i, 1.0)
        st = a.get("smoke_t")
        if st is not None and t >= st:
            ox = x0 - 2 if fire[1] == 0 else x1 + 2; sg = -1 if fire[1] == 0 else 1
            for i in range(8):
                p = ((t - st) * 0.35 + i / 8) % 1
                smoke_puff(d, ox + sg * (4 + p * 16) + 4 * math.sin(t + i), y0 + 10 - p * 120, 6 + p * 12, (96, 96, 100))
        dc = a.get("door_t")
        if dc is not None:
            dx = x1 - 6 if fire[1] == 0 else x0 + 1
            if t >= dc: d.rectangle([dx, y0 + 10, dx + 5, y1 - 1], fill=(90, 70, 50), outline=GREEN)
            else: d.rectangle([dx, y0 + 10, dx + 5, y1 - 1], fill=(20, 20, 20))
    for h in a.get("hl", []):
        if t >= h.get("t", 0):
            x0, y0, x1, y1 = unit_box(*h["at"]); c = col(h.get("color"), GOLD)
            if blink(t, h.get("t", 0), 2.5) or t > h.get("t", 0) + 1.2: d.rectangle([x0 - 1, y0 + 1, x1 + 1, y1 + 1], outline=c, width=2)
            if h.get("text"): label(d, (x0 + x1) / 2, y0 - 14 if h["at"][0] < FL else y0 + 6, h["text"], c)
    for s in a.get("stay", []):
        if t >= s.get("t", 0):
            x0, y0, x1, y1 = unit_box(*s["at"])
            u = s["at"][1]; wx = x0 + 10 if u == 0 else x1 - 34
            d.rectangle([wx, y0 + 8, wx + 24, y0 + 22], fill=(140, 176, 206), outline=GREEN, width=2)
            px = (x0 + x1) / 2 + (8 if u == 0 else -8)
            d.ellipse([px - 3, y1 - 20, px + 3, y1 - 14], fill=CREAM, outline=INK); d.rectangle([px - 3, y1 - 14, px + 3, y1 - 3], fill=CREAM)
    if a.get("q_t") is not None and t >= a["q_t"]:
        for f, u in a.get("q_at", [[5, 1], [3, 0], [4, 1]]):
            x0, y0, x1, y1 = unit_box(f, u); px = (x0 + x1) / 2
            d.ellipse([px - 3, y1 - 20, px + 3, y1 - 14], fill=CREAM, outline=INK); d.rectangle([px - 3, y1 - 14, px + 3, y1 - 3], fill=CREAM)
            if blink(t, a["q_t"], 2): ui.ktext(d, (px + 5, y1 - 28), "?", GOLD, FB11)
    r = a.get("route")
    if r and t >= r["t0"]:
        f, u = r["at"]; k = clamp((t - r["t0"]) / max(0.1, r["t1"] - r["t0"]))
        x0, y0, x1, y1 = unit_box(f, u)
        down = r.get("to", "down") == "down"
        steps = (f - 1) if down else (FL - f)
        if k < 0.15: px, py = ((x0 + x1) / 2 + ((SX0 if u == 0 else SX1) - (x0 + x1) / 2) * k / 0.15), y1
        else:
            kk = (k - 0.15) / 0.85; px = 135 + 6 * math.sin(kk * steps * math.pi)
            py = y1 + (steps * FH * kk if down else -steps * FH * kk)
        d.ellipse([px - 3, py - 17, px + 3, py - 11], fill=GOLD, outline=INK); d.rectangle([px - 3, py - 11, px + 3, py - 2], fill=GOLD)
        if not down or k < 1: pass
    frame(d, a)
    return im

def icon_person(d, x, y, c):
    d.ellipse([x - 5, y - 22, x + 5, y - 12], fill=c); d.rounded_rectangle([x - 7, y - 11, x + 7, y + 6], radius=3, fill=c)

def icon_house(d, x, y, c, fire=False, t=0.0, wide=False):
    d.polygon([(x - 11, y - 8), (x, y - 20), (x + 11, y - 8)], fill=c); d.rectangle([x - 9, y - 8, x + 9, y + 6], fill=c)
    d.rectangle([x - 3, y - 2, x + 3, y + 6], fill=INK)
    if fire: flame(d, x + 6, y - 8, t, 0.6)
    if wide: flame(d, x - 6, y - 8, t + 1, 0.6)

def icons10(t, a):
    """아이콘 10개(2줄×5). args: kind=person|house, k(강조 개수), color, t0, gap, hl_text(강조 이름)+rest_text, big(가운데 큰 숫자 글), fire(집 강조=불 한 곳만), top, foot"""
    im = ui.grad((40, 46, 58), (22, 26, 34)); d = ImageDraw.Draw(im)
    kind = a.get("kind", "person"); kk = a.get("k", 7); c = col(a.get("color"), RED)
    t0 = a.get("t0", 0.3); gap = a.get("gap", 0.12)
    for i in range(10):
        x = 55 + (i % 5) * 40; y = 190 + (i // 5) * 58
        on = i < kk and t >= t0 + i * gap
        cc = c if on else (90, 96, 108)
        if kind == "house": icon_house(d, x, y, cc if on else (90, 96, 108), fire=on and a.get("fire", True), t=t + i, wide=not on and t >= t0 + kk * gap + 0.4 and a.get("wide", False))
        else: icon_person(d, x, y, cc)
    if a.get("big") and t >= t0 + kk * gap:
        ctext(d, 122, a["big"], c, FB22)
    if a.get("hl_text") and t >= t0 + kk * gap + 0.2:
        label(d, 80, 276, a["hl_text"], c)
    if a.get("rest_text") and t >= t0 + kk * gap + 0.4:
        label(d, 200, 276, a["rest_text"], (170, 176, 186))
    frame(d, a)
    return im

def unit(t, a):
    """한 세대 옆 단면 확대(개략, 왼쪽=현관·복도, 오른쪽=발코니·옆집). mode=door(close_t 현관 닫힘, 사람이 계단으로)|partition(break_t 얇은 벽이 깨지고 옆집으로 감, wall_text)
    |space(대피공간 방화문 안으로, space_text)|window(창 닫고 집 안에서 지켜봄, close_t)|peek(peek_t 현관 살짝 열어 복도 확인, clear: 연기 없음)|towel(towel_t 문틈 젖은 수건, smoke 복도 연기)
    |call(phone_t 119 화면 call_lines[]). args: smoke(복도 연기 정도 0~1), fire_in(집 안 불), top, foot"""
    im = ui.grad((214, 210, 200), (196, 192, 182)); d = ImageDraw.Draw(im)
    mode = a.get("mode", "door")
    FY = 300; CY = 130
    d.rectangle([0, FY, W, 345], fill=(130, 124, 112)); d.rectangle([0, CY - 8, W, CY], fill=(150, 146, 136))
    # 복도(왼쪽 0~50) | 집(50~200) | 발코니(200~240) | 옆집(240~)
    d.rectangle([0, CY, 50, FY], fill=(176, 176, 172))
    d.rectangle([50, CY, 54, FY], fill=WALL_D)
    d.rectangle([54, CY, 200, FY], fill=WALL)
    d.rectangle([200, CY, 240, FY], fill=(206, 214, 220)); d.rectangle([240, CY, W, FY], fill=(190, 186, 176))
    d.rectangle([196, CY, 200, FY], fill=WALL_D)
    d.rectangle([150, 160, 192, 210], fill=(140, 176, 206), outline=INK)  # 창(발코니 쪽)
    sm = a.get("smoke", 0.0)
    if sm > 0:  # 복도 연기
        for i in range(int(10 * sm)):
            smoke_puff(d, 10 + (i * 13) % 40 + 3 * math.sin(t * 2 + i), CY + 14 + (i * 23) % int(60 + 100 * sm), 10, (100, 100, 104))
    if a.get("fire_in"):
        for i in range(3): flame(d, 110 + i * 14, FY - 2, t + i, 1.3)
    # 현관문
    door_open = 0.0
    if mode == "door":
        ct = a.get("close_t", 1.0); door_open = 1 - clamp((t - ct) / 0.4)
    elif mode == "peek":
        pt = a.get("peek_t", 0.6); door_open = 0.35 * clamp((t - pt) / 0.4)
    if door_open > 0.02:
        d.polygon([(52, 180), (52 - 30 * door_open, 176), (52 - 30 * door_open, FY + 2), (52, FY)], fill=(120, 96, 70), outline=INK)
        d.rectangle([50, 180, 54, FY], fill=(40, 34, 28))
    else:
        d.rectangle([48, 180, 56, FY], fill=(120, 96, 70), outline=GREEN if mode == "door" and t >= a.get("close_t", 1.0) else INK)
    def man(x, y, c=CREAM, low=False):
        if low:
            d.ellipse([x - 4, y - 14, x + 4, y - 6], fill=c, outline=INK); d.rectangle([x - 4, y - 8, x + 14, y - 1], fill=c)
        else:
            d.ellipse([x - 5, y - 40, x + 5, y - 30], fill=c, outline=INK); d.rectangle([x - 5, y - 30, x + 5, y - 10], fill=c)
            d.line([x - 3, y - 10, x - 4, y], fill=c, width=3); d.line([x + 3, y - 10, x + 4, y], fill=c, width=3)
    if mode == "door":
        ct = a.get("close_t", 1.0)
        k = clamp((t - 0.2) / max(0.2, ct - 0.4))
        if t < ct: man(130 - 100 * k, FY, GOLD, low=True)
        else:
            k2 = clamp((t - ct) / 1.2); man(24, FY - 30 * k2, GOLD, low=True)
            arrow(d, 30, 200, 30, 150, GREEN, 2, 5)
        if a.get("chip") and t >= ct: label(d, 120, 140, a["chip"], GREEN)
    elif mode == "partition":
        bt = a.get("break_t", 1.2)
        if t < bt:
            d.rectangle([238, CY, 242, FY], fill=CREAM, outline=INK)
            man(220, FY, GOLD)
        else:
            k = clamp((t - bt) / 0.4); rnd = random.Random(1)
            for i in range(8):
                y = CY + 10 + i * 20 + 30 * k * rnd.random(); dx = rnd.uniform(4, 16) * k
                d.rectangle([240 + dx, y, 244 + dx, y + 8], fill=CREAM, outline=INK)
            k2 = clamp((t - bt - 0.3) / 1.2); man(220 + 34 * k2, FY, GOLD)
        if a.get("wall_text"): label(d, 214, 146, a["wall_text"], GOLD)
    elif mode == "space":
        st = a.get("go_t", 0.6)
        d.rectangle([200, 220, 238, FY], fill=(150, 150, 146), outline=INK); d.rectangle([200, 236, 206, FY], fill=(120, 60, 50) if t < st + 1.2 else (90, 50, 40), outline=INK)
        k = clamp((t - st) / 1.2); man(150 + 70 * k, FY, GOLD)
        if a.get("space_text"): label(d, 220, 202, a["space_text"], GOLD)
    elif mode == "window":
        ct = a.get("close_t", 0.8); k = clamp((t - ct) / 0.5)
        d.rectangle([150, 160, 150 + 42 * (1 - k * 0.5), 210], fill=(176, 206, 230), outline=INK)
        if k >= 1: d.rectangle([150, 160, 192, 210], outline=GREEN, width=2)
        man(120, FY, GOLD)
        for i in range(3):  # 바깥 연기(창밖 멀리)
            p = (t * 0.3 + i / 3) % 1; smoke_puff(d, 228 + 6 * math.sin(t + i), 150 - p * 20 + i * 18, 7, (120, 120, 124))
        if a.get("chip") and t >= ct + 0.4: label(d, 120, 140, a["chip"], GREEN)
    elif mode == "peek":
        man(70, FY, GOLD)
        pt = a.get("peek_t", 0.6)
        if t >= pt + 0.5:
            if a.get("clear", True): label(d, 30, 150, a.get("chip", "연기 없음"), GREEN)
            else: label(d, 30, 150, a.get("chip", "연기"), RED)
    elif mode == "towel":
        tt = a.get("towel_t", 0.8); k = clamp((t - tt) / 0.6)
        man(110, FY, GOLD)
        tx = 120 - 56 * k
        d.rectangle([tx - 10, FY - 8 - 30 * (1 - k), tx + 6, FY - 2 - 30 * (1 - k)], fill=(120, 160, 200), outline=INK)
        if k < 1:  # 문틈으로 들어오는 연기
            for i in range(3):
                p = (t * 0.8 + i / 3) % 1; smoke_puff(d, 58 + p * 20, FY - 6 - p * 10, 4 + p * 3, (110, 110, 114))
        if a.get("chip") and t >= tt + 0.6: label(d, 120, 140, a["chip"], CYAN)
    elif mode == "call":
        man(110, FY, GOLD)
        pt = a.get("phone_t", 0.4)
        if t >= pt:
            px, py, pw, ph = 140, 140, 96, 140
            d.rounded_rectangle([px, py, px + pw, py + ph], radius=8, fill=(36, 40, 48), outline=INK)
            d.rectangle([px + 6, py + 12, px + pw - 6, py + ph - 12], fill=(24, 60, 48))
            ui.ktext(d, (px + pw / 2 - FB11.getlength("119") / 2, py + 18), "119", CREAM, FB11, None)
            for i, s in enumerate(a.get("call_lines", [])):
                if t >= pt + 0.5 + i * 0.6: ui.ktext(d, (px + 12, py + 44 + i * 20), s, GREEN, F11, None)
    frame(d, a)
    return im

def _k(f, doc): return (f, [], set(), doc)

KIT = {
    "coldman": _k(coldman, "눈밭 방한복 사람(개략, 상징 없음). args: shiver[[t,0~1]] 떨림, cold[[t,0~1]] 창백, stiff[[t,0~1]] 굳음, therm+temp[[t,℃]](오른쪽 온도계), shake, heat_t+heat_text(몸에서 빠지는 열), warm_t+warm_text, bottle_t(술병), chips[{text,t,until,x,y,color}], top, foot"),
    "thermo":  _k(thermo, "큰 온도계 + 저체온증 단계 띠(경증 32~35·중등도 28~32·중증 28 미만). args: temp[[t,℃]], bands_t, hl(0|1|2)+hl_t, lines[{text,t,y,color,b}](오른쪽 글줄), line35(35℃ 빨간 점선 t), base_text(36.5 초록선), top, foot"),
    "core":    _k(core, "상반신 단면(개략): 몸속 심부체온 vs 겨드랑이·입 X. args: core_t+core_text, skin_t+skin_text, top, foot"),
    "aid":     _k(aid, "실내 응급조치(개략, 누운 사람·난로). args: wet+off_t(젖은 옷 벗김), blanket[t0,t1](담요 덮음), bubble+bubble_t(말 걸기), cup_t(따뜻한 음료)+cup_x(X), bottle_x_t(술병 X), eyes(false=눈 감음), phone_t+phone_text(119), top, foot"),
    "apt":     _k(apt, "아파트 옆 단면(개략, 6층·층마다 2세대·가운데 계단). args: fire[f,u]+fire_t, smoke_t, stair_smoke(t), door_t(불난 집 현관 닫힘), hl[{at,t,color,text}], stay[{at,t}](창 닫고 집 안 대기), q_t(+q_at) 사람들 '?', route{at,t0,t1,to:down|up}, top, foot"),
    "icons10": _k(icons10, "아이콘 10개(2줄×5). args: kind=person|house, k(강조 수), color, t0, gap, big(가운데 큰 글), hl_text, rest_text, fire(집 강조=불), top, foot"),
    "unit":    _k(unit, "한 세대 옆 단면(개략, 왼=현관·복도, 오른=발코니·옆집). mode=door(close_t, chip)|partition(break_t, wall_text)|space(go_t, space_text)|window(close_t, chip)|peek(peek_t, clear, chip)|towel(towel_t, chip)|call(phone_t, call_lines[]). args: smoke(복도 연기 0~1), fire_in, top, foot"),
}
