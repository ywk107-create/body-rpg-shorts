"""85편 지진 대피(quake·quakebld·quakeout·quakecoast), 86편 가장 빠른 전투기(speedrank·soundjet·foxbat).
f(t, a) → 270x480 RGB. 화면: 본문 95~345 (위는 태그·챕터 제목, 아래는 자막).
모두 이해를 돕는 개략 그림(실제 건물·기체와 다름, 상징 없음). 글자는 270x480 프레임에 F11/FB11/FB22로 직접 찍음."""
import math, random
from PIL import Image, ImageDraw, ImageChops
import ui
from ui import W, H, INK, CREAM, GOLD, RED, CYAN, F11, FB11, FB22
from kit import clamp, ease, eout, col
from kit_43_44 import frame, arrow
from kit_73_74 import label
from kit_77_78 import keyval, dashed

GREEN = (120, 220, 130)
ORANGE = (236, 140, 60)
WALL0, WALL1 = (206, 202, 194), (182, 178, 170)
FLOOR, FLOOR_D = (150, 128, 100), (120, 100, 76)
WOOD, WOOD_D = (168, 120, 78), (124, 86, 54)
SHIRT, PANTS, SKIN, HAIR = (90, 130, 170), (60, 66, 82), (226, 186, 150), (44, 36, 30)

def ctext(d, y, s, c=CREAM, font=FB11):
    ui.ktext(d, ((W - font.getlength(s)) / 2, y), s, c, font)

def chips(d, t, a):
    """args.chips[{text,t,until,x,y,color}] 작은 칩"""
    for c in a.get("chips", []):
        if c.get("t", 0) <= t < c.get("until", 99):
            s = c["text"]; x = c.get("x"); w = FB11.getlength(s) + 12
            if x is None: x = (W - w) / 2
            ui.chip(d, (clamp(x, 4, W - w - 4), c.get("y", 120)), s, col(c.get("color"), GOLD))

def xmark(d, x, y, r=10, c=RED, w=3):
    d.line([x - r, y - r, x + r, y + r], fill=c, width=w); d.line([x - r, y + r, x + r, y - r], fill=c, width=w)

def person(d, x, y, s=1.0, walk=0.0, face=1):
    """발 위치 (x,y) 서 있는 사람(옆모습 개략). walk: 걸음 위상"""
    k = lambda v: v * s
    sw = math.sin(walk) * k(5)
    d.line([x, y - k(20), x - sw, y], fill=PANTS, width=max(2, int(k(4))))
    d.line([x, y - k(20), x + sw, y], fill=PANTS, width=max(2, int(k(4))))
    d.rounded_rectangle([x - k(6), y - k(42), x + k(6), y - k(19)], radius=2, fill=SHIRT, outline=INK)
    d.line([x, y - k(38), x + sw * 0.8 * face, y - k(24)], fill=SHIRT, width=max(2, int(k(3))))
    d.ellipse([x - k(6), y - k(54), x + k(6), y - k(42)], fill=SKIN, outline=INK)
    d.chord([x - k(6), y - k(55), x + k(6), y - k(45)], 180, 360, fill=HAIR)
    d.rectangle([x + face * k(2) - 1, y - k(49), x + face * k(2), y - k(48)], fill=INK)

# ── 85편 지진 ──
def _room(t, a):
    """흔들리는 방 그림(글자 없음) → (im, 사람·물건 위치 정보)"""
    im = ui.grad(WALL0, WALL1); d = ImageDraw.Draw(im)
    FY = 300
    d.rectangle([0, 104, W, 112], fill=(150, 146, 138))                       # 천장
    d.rectangle([0, FY, W, 345], fill=FLOOR); d.line([0, FY, W, FY], fill=FLOOR_D, width=2)
    lit = t < a.get("light_t", 99)
    # 창
    d.rectangle([22, 140, 74, 192], fill=(150, 186, 214) if lit else (110, 136, 160), outline=INK)
    d.line([48, 140, 48, 192], fill=INK); d.line([22, 166, 74, 166], fill=INK)
    # 선반(오른쪽 벽)
    d.rectangle([196, 146, 254, 150], fill=WOOD_D); d.rectangle([196, 186, 254, 190], fill=WOOD_D)
    # 조리대 + 가스레인지
    d.rectangle([196, 262, 262, FY], fill=(170, 170, 166), outline=INK); d.rectangle([200, 258, 258, 262], fill=(80, 82, 88))
    gas_on = t < a.get("gas_t", 99 if a.get("gas", False) else -1)
    if gas_on:
        for i in range(2):
            fx = 214 + i * 28
            for j in range(3): d.polygon([(fx - 3 + j * 2, 258), (fx + j * 2 - 1, 250 - 2 * math.sin(t * 14 + j)), (fx + 1 + j * 2, 258)], fill=(90, 150, 250))
    # 밸브
    vt = a.get("gas_t")
    vx, vy = 230, 276
    d.ellipse([vx - 7, vy - 7, vx + 7, vy + 7], fill=(196, 60, 50), outline=INK)
    ang = 0 if (vt is None or t < vt) else -math.pi / 2 * ease((t - vt) / 0.4)
    d.line([vx, vy, vx + 12 * math.cos(ang), vy + 12 * math.sin(ang)], fill=GOLD, width=3)
    # 스위치
    sx, sy = 176, 206
    d.rectangle([sx - 6, sy - 9, sx + 6, sy + 9], fill=(236, 234, 226), outline=INK)
    d.rectangle([sx - 3, sy - 6 if lit else sy, sx + 3, sy if lit else sy + 6], fill=(150, 150, 146))
    # 천장 등
    sh = keyval(a.get("shake", []), t, 0.0)
    swing = math.sin(t * 6) * 0.35 * sh
    lx, ly = 130 + 34 * math.sin(swing), 112 + 34 * math.cos(swing)
    d.line([130, 112, lx, ly], fill=INK)
    d.pieslice([lx - 14, ly - 8, lx + 14, ly + 12], 180, 360, fill=(220, 210, 170) if lit else (140, 136, 120), outline=INK)
    if lit: d.polygon([(lx - 12, ly + 2), (lx + 12, ly + 2), (lx + 30, ly + 40), (lx - 30, ly + 40)], fill=(222, 216, 196))
    # 문(왼쪽)
    dt = a.get("door_t")
    op = 0 if dt is None else eout((t - dt) / 0.5)
    d.rectangle([4, 206, 40, FY], fill=(70, 64, 58))
    if op > 0:  # 문 밖 빛
        d.rectangle([6, 208, 6 + 32 * op, FY], fill=(232, 236, 214))
    dw = 36 * (1 - op * 0.75)
    d.rectangle([4, 206, 4 + dw, FY], fill=WOOD, outline=INK); d.rectangle([4 + dw - 7, 252, 4 + dw - 4, 256], fill=GOLD)
    # 책상
    d.rectangle([92, 254, 178, 260], fill=WOOD, outline=INK)
    for lx2 in (96, 170): d.rectangle([lx2, 260, lx2 + 6, FY], fill=WOOD_D)
    # 선반 물건(떨어짐)
    ft = a.get("fall_t")
    rnd = random.Random(3)
    items = [(202, 146, 10, 20, (180, 70, 60)), (214, 146, 8, 24, (70, 110, 170)), (226, 146, 10, 18, (90, 150, 90)),
             (240, 146, 12, 14, (210, 190, 120)), (206, 186, 14, 16, (150, 120, 180)), (232, 186, 16, 14, (200, 200, 196))]
    for i, (x, y, w, h, c) in enumerate(items):
        st = None if ft is None else ft + i * 0.18
        if st is not None and t > st:
            p = t - st; dx = -(18 + i * 9) * min(p, 0.55); yy = min(y - h + 300 * p * p, 254 - h if 150 < x + dx < 180 and False else FY - h)
            ang = min(1, p * 2) * (40 + i * 15)
            if yy >= FY - h - 0.5:  # 바닥에 닿음 → 깨진 조각
                d.rectangle([x + dx - 2, FY - 4, x + dx + w + 2, FY], fill=c)
                for j in range(3):
                    sx = x + dx - 6 + rnd.uniform(0, w + 10); d.rectangle([sx, FY - 3 - rnd.uniform(0, 3), sx + 3, FY - 1], fill=c)
            else:
                pts = [(x + dx, yy), (x + dx + w, yy), (x + dx + w, yy + h), (x + dx, yy + h)]
                cx, cy = x + dx + w / 2, yy + h / 2; r = math.radians(ang)
                pts = [(cx + (px - cx) * math.cos(r) - (py - cy) * math.sin(r), cy + (px - cx) * math.sin(r) + (py - cy) * math.cos(r)) for px, py in pts]
                d.polygon(pts, fill=c, outline=INK)
        else:
            d.rectangle([x, y - h, x + w, y], fill=c, outline=INK)
    return im, d, sh

def crouch(d, x, y, cover=0.0):
    """책상 밑 웅크린 사람(옆모습, 머리 오른쪽). cover 0~1 책·방석으로 머리 감쌈"""
    d.rounded_rectangle([x - 18, y - 22, x + 8, y], radius=6, fill=SHIRT, outline=INK)   # 등
    d.rectangle([x - 20, y - 6, x + 4, y], fill=PANTS)
    d.ellipse([x + 2, y - 22, x + 16, y - 8], fill=SKIN, outline=INK)
    d.chord([x + 2, y - 23, x + 16, y - 12], 180, 360, fill=HAIR)
    if cover > 0:
        by = y - 30 + 6 * (1 - cover)
        d.rounded_rectangle([x - 2, by, x + 22, by + 8], radius=2, fill=(200, 80, 70), outline=INK)   # 방석
        d.line([x + 4, by + 8, x + 6, y - 12], fill=SKIN, width=3)

def quake(t, a):
    """방 안 지진(개략). mode=shake(흔들림·물건 낙하, run_t 문으로 뛰다 X)|desk(책상 밑, cover_t 머리 감쌈)|calm(멈춘 뒤: gas+gas_t 가스 끔, light_t 전깃불 끔, door_t 문 열기)
    args: shake[[t,0~1]], fall_t, chips[{text,t,until,x,y,color}], top, foot"""
    room, rd, sh = _room(t, a)
    mode = a.get("mode", "shake")
    FY = 300
    if mode == "shake":
        rt = a.get("run_t")
        if rt is not None and t > rt:
            p = clamp((t - rt) / 1.2); x = 136 - 70 * ease(p)
            person(rd, x, FY, 1.0, (t - rt) * 14, -1)
            if t > rt + 0.9:
                xmark(rd, 66, 230, 12)
        else:
            person(rd, 136, FY, 1.0, 0, 1)
    elif mode == "desk":
        ct = a.get("cover_t", 0.4)
        crouch(rd, 134, FY - 1, clamp((t - ct) / 0.4))
    else:
        person(rd, a.get("px", 120), FY, 1.0, 0, 1 if a.get("face", 1) > 0 else -1)
        if a.get("door_t") is not None and t > a["door_t"] + 0.5:
            arrow(rd, 70, 280, 30, 280, GREEN, 3, 7)
    # 흔들림: 방 전체를 좌우로 밀기
    if sh > 0.01:
        dx = int(round(sh * 4 * math.sin(t * 38))); dy = int(round(sh * 2 * math.sin(t * 29 + 1)))
        room = ImageChops.offset(room, dx, dy)
    d = ImageDraw.Draw(room)
    if mode == "shake" and a.get("run_t") is None and sh > 0.3: ui.ktext(d, (146, 228), "!", RED, FB22)
    if sh > 0.2:
        for i in range(3):
            y = 120 + i * 60
            d.line([8, y, 14, y + 6], fill=RED, width=2); d.line([W - 8, y, W - 14, y + 6], fill=RED, width=2)
    chips(d, t, a)
    frame(d, a)
    return room

def quakebld(t, a):
    """건물 단면(5층, 왼쪽 엘리베이터·오른쪽 계단). args: x_t(엘리베이터 X), walk[t0,t1](4층→1층 계단으로 내려가 밖으로), chips, top, foot"""
    im = ui.grad((196, 212, 226), (220, 226, 230)); d = ImageDraw.Draw(im)
    GY = 316
    d.rectangle([0, GY, W, 345], fill=(140, 140, 134))
    L, R, T = 40, 230, 126; fh = (GY - T) / 5
    d.rectangle([L, T, R, GY], fill=(214, 206, 192), outline=INK, width=2)
    for i in range(1, 5): d.line([L, T + i * fh, R, T + i * fh], fill=(150, 142, 130), width=2)
    # 엘리베이터 통로
    d.rectangle([L + 10, T + 4, L + 44, GY], fill=(170, 172, 176), outline=INK)
    cy = T + 1.5 * fh
    d.rectangle([L + 14, cy, L + 40, cy + fh - 8], fill=(120, 124, 132), outline=INK); d.line([L + 27, cy, L + 27, cy + fh - 8], fill=INK)
    d.line([L + 27, T + 4, L + 27, cy], fill=INK)
    xt = a.get("x_t")
    if xt is not None and t > xt: xmark(d, L + 27, T + 2.5 * fh, 16, RED, 4)
    # 계단(지그재그)
    sx0, sx1 = R - 70, R - 12
    for f in range(5):
        y0 = T + f * fh + 4; y1 = y0 + fh - 8
        if f % 2 == 0: d.line([sx0, y0, sx1, y1], fill=(110, 100, 90), width=3)
        else: d.line([sx1, y0, sx0, y1], fill=(110, 100, 90), width=3)
    # 창문
    for f in range(5):
        for j in range(2):
            x = L + 60 + j * 32; y = T + f * fh + 10
            d.rectangle([x, y, x + 20, y + fh - 22], fill=(150, 186, 214), outline=INK)
    # 사람: 4층(f=1) 계단 → 아래로
    w = a.get("walk")
    if w:
        t0, t1 = w; p = clamp((t - t0) / max(0.1, t1 - t0))
        if p < 1:
            seg = p * 4; f = int(seg); q = seg - f
            fl = 1 + f
            y = T + fl * fh + fh - 2
            yy = y + q * fh
            if fl % 2 == 1: x = sx1 - (sx1 - sx0) * q
            else: x = sx0 + (sx1 - sx0) * q
            if f >= 3 and q > 0.0: x = sx0 + (sx1 - sx0) * q
            person(d, x, min(yy, GY), 0.6, t * 12, 1)
        else:
            q = clamp((t - t1) / 0.8)
            person(d, R + 6 + 26 * q, GY, 0.6, t * 12, 1)
            arrow(d, R + 4, GY - 40, R + 34, GY - 40, GREEN, 3, 7)
    chips(d, t, a)
    frame(d, a)
    return im

def quakeout(t, a):
    """바깥 거리(개략): 왼쪽 건물 유리창·담장, 오른쪽 넓은 공원. args: glass_t(유리 조각 떨어짐), walk[t0,t1](담장 옆→공원), danger_t(빨간 위험 띠),
    car_t(차 X), radio_t+radio_text(라디오 안내), chips, top, foot"""
    im = ui.grad((178, 204, 228), (214, 224, 230)); d = ImageDraw.Draw(im)
    GY = 304
    d.rectangle([0, GY, W, 345], fill=(150, 148, 140))
    d.rectangle([150, GY - 2, W, 345], fill=(120, 170, 100))       # 공원 잔디
    # 건물(왼쪽)
    d.rectangle([0, 120, 70, GY], fill=(200, 192, 178), outline=INK)
    gt = a.get("glass_t")
    for r in range(5):
        for c in range(2):
            x = 8 + c * 32; y = 130 + r * 34
            broken = gt is not None and t > gt + (r * 2 + c) * 0.08 and (r + c) % 2 == 0
            d.rectangle([x, y, x + 22, y + 22], fill=(110, 130, 150) if broken else (150, 186, 214), outline=INK)
            if broken:
                p = t - gt - (r * 2 + c) * 0.08
                for j in range(4):
                    yy = y + 22 + 260 * p * p + j * 5
                    if yy < GY: d.polygon([(x + 4 + j * 5, yy), (x + 8 + j * 5, yy + 3), (x + 5 + j * 5, yy + 7)], fill=(210, 230, 240), outline=INK)
    # 담장
    for i in range(6):
        for j in range(4):
            x = 76 + j * 16 + (8 if i % 2 else 0); y = GY - 54 + i * 9
            if x < 142: d.rectangle([x, y, min(x + 15, 142), y + 8], fill=(170, 90, 70), outline=(120, 64, 50))
    dt = a.get("danger_t")
    if dt is not None and t > dt:
        for i in range(0, 146, 10): d.line([i, GY + 6, i + 6, GY + 16], fill=RED, width=3)
        if int((t - dt) * 3) % 2 == 0: d.rectangle([0, GY + 4, 146, GY + 18], outline=RED)
    # 공원: 그네
    d.line([196, GY - 50, 186, GY], fill=(90, 90, 96), width=3); d.line([196, GY - 50, 206, GY], fill=(90, 90, 96), width=3)
    d.line([236, GY - 50, 226, GY], fill=(90, 90, 96), width=3); d.line([236, GY - 50, 246, GY], fill=(90, 90, 96), width=3)
    d.line([196, GY - 50, 236, GY - 50], fill=(90, 90, 96), width=3)
    sw = math.sin(t * 2) * 4
    d.line([216, GY - 50, 216 + sw, GY - 18], fill=INK); d.rectangle([210 + sw, GY - 18, 222 + sw, GY - 15], fill=WOOD)
    # 차
    ct = a.get("car_t")
    if ct is not None:
        d.rounded_rectangle([96, GY - 22, 146, GY - 6], radius=4, fill=(90, 110, 150), outline=INK)
        d.rounded_rectangle([106, GY - 32, 136, GY - 20], radius=4, fill=(140, 170, 200), outline=INK)
        for wx in (106, 136): d.ellipse([wx - 6, GY - 12, wx + 6, GY], fill=INK)
        if t > ct: xmark(d, 121, GY - 22, 16, RED, 4)
    # 사람
    w = a.get("walk")
    if w:
        t0, t1 = w; p = ease(clamp((t - t0) / max(0.1, t1 - t0)))
        x = 90 + (216 - 90) * p
        person(d, x, GY + 20 if p < 0.15 else GY + 20 - 0 * p, 0.8, (t - t0) * 12 if 0 < p < 1 else 0, 1)
    rt = a.get("radio_t")
    if rt is not None and t > rt:
        x, y = 160, 150
        d.rounded_rectangle([x, y, x + 54, y + 34], radius=4, fill=(60, 64, 70), outline=INK)
        d.ellipse([x + 6, y + 8, x + 24, y + 26], fill=(40, 42, 46), outline=(140, 140, 140))
        d.line([x + 44, y, x + 54, y - 16], fill=INK, width=2)
        for i in range(3):
            if int((t - rt) * 3) % 3 >= i: d.arc([x + 50 + i * 6, y + 6 - i * 4, x + 66 + i * 10, y + 28 + i * 4], 300, 60, fill=GOLD, width=2)
        if a.get("radio_text"): ui.ktext(d, (x + 30, y + 10), a["radio_text"], CREAM, F11)
    chips(d, t, a)
    frame(d, a)
    return im

def quakecoast(t, a):
    """바닷가(개략): 왼쪽 바다, 오른쪽 언덕 위 3층 이상 건물. args: wave_t(물결이 높아짐), run[t0,t1](해변→높은 곳), high_text, chips, top, foot"""
    im = ui.grad((170, 196, 222), (206, 218, 226)); d = ImageDraw.Draw(im)
    GY = 304
    wt = a.get("wave_t")
    wh = 0 if wt is None else 26 * ease((t - wt) / 2.0)
    # 바다
    sea_y = GY - 6 - wh
    pts = [(0, 345), (0, sea_y)]
    for x in range(0, 141, 6): pts.append((x, sea_y + 3 * math.sin(x * 0.2 + t * 4)))
    pts += [(140, 345)]
    d.polygon(pts, fill=(70, 120, 170))
    if wh > 4:
        for x in range(0, 130, 14): d.arc([x, sea_y - 6, x + 14, sea_y + 6], 180, 360, fill=(230, 240, 246), width=2)
    # 해변·언덕
    d.polygon([(110, 345), (110, GY), (150, GY), (210, 236), (W, 236), (W, 345)], fill=(200, 180, 130))
    d.polygon([(150, GY), (210, 236), (W, 236), (W, 240), (212, 240), (152, GY + 2)], fill=(150, 136, 96))
    # 3층 건물
    bx, by = 214, 236
    d.rectangle([bx, by - 84, bx + 46, by], fill=(210, 204, 192), outline=INK)
    for f in range(3):
        d.line([bx, by - 28 * (f + 1), bx + 46, by - 28 * (f + 1)], fill=(150, 142, 130))
        d.rectangle([bx + 8, by - 28 * f - 20, bx + 20, by - 28 * f - 8], fill=(150, 186, 214), outline=INK)
        d.rectangle([bx + 26, by - 28 * f - 20, bx + 38, by - 28 * f - 8], fill=(150, 186, 214), outline=INK)
    r = a.get("run")
    if r:
        t0, t1 = r; p = ease(clamp((t - t0) / max(0.1, t1 - t0)))
        if p < 0.6:
            q = p / 0.6; x = 126 + (210 - 126) * q; y = GY - (GY - 236) * clamp((x - 150) / 60)
        else:
            x = 206; y = 236
        person(d, x, y, 0.7, (t - t0) * 12 if p < 1 else 0, 1)
        if p > 0.55:
            arrow(d, 200, 230, 200, 160, GREEN, 3, 7)
    if a.get("high_text") and r and t > r[1]:
        label(d, bx + 23, by - 104, a["high_text"], GREEN)
    chips(d, t, a)
    frame(d, a)
    return im

# ── 86편 가장 빠른 전투기 ──
def jet(d, x, y, s=1.0, c=(150, 156, 166), twin=False, burner=0.0, t=0.0):
    """오른쪽을 향한 전투기 옆모습(개략, 상징 없음). (x,y)=기체 중심선 뒤끝"""
    k = lambda v: v * s
    dk = tuple(max(0, v - 40) for v in c)
    if burner > 0:
        fl = k(10 + 6 * burner + 2 * math.sin(t * 40))
        d.polygon([(x, y - k(3)), (x - fl, y), (x, y + k(3))], fill=ORANGE)
        d.polygon([(x, y - k(2)), (x - fl * 0.6, y), (x, y + k(2))], fill=(255, 230, 140))
    d.polygon([(x, y - k(4)), (x + k(46), y - k(4)), (x + k(62), y), (x + k(46), y + k(4)), (x, y + k(4))], fill=c, outline=INK)
    d.polygon([(x + k(40), y - k(4)), (x + k(50), y - k(7)), (x + k(56), y - k(2))], fill=(90, 130, 170), outline=INK)  # 캐노피
    d.polygon([(x + k(14), y + k(1)), (x + k(34), y + k(1)), (x + k(10), y + k(9))], fill=dk, outline=INK)               # 날개
    d.polygon([(x + k(2), y - k(4)), (x + k(14), y - k(4)), (x + k(6), y - k(18)), (x, y - k(18))], fill=dk, outline=INK)  # 꼬리
    if twin: d.polygon([(x + k(6), y - k(4)), (x + k(16), y - k(4)), (x + k(10), y - k(15)), (x + k(5), y - k(15))], fill=c, outline=INK)

def speedrank(t, a):
    """최고속도 순위 막대(마하 0~max). items[{name,mach,text,t,color}] 위→아래, hl(강조 index)+hl_t, max(기본 3), line{mach,text,t}(세로 점선), top, foot"""
    im = ui.grad((30, 36, 52), (18, 22, 32)); d = ImageDraw.Draw(im)
    mx = a.get("max", 3.0); X0, X1 = 62, 206
    items = a.get("items", []); n = max(1, len(items))
    y0, y1 = 136, 318; rh = min(32, (y1 - y0) / n)
    sx = lambda m: X0 + (X1 - X0) * m / mx
    for m in range(0, int(mx) + 1):
        x = sx(m); dashed(d, x, y0 - 8, x, y0 + rh * n, (70, 80, 100))
        ui.ktext(d, (x - F11.getlength(f"M{m}") / 2, y0 - 22), f"M{m}", (170, 180, 196), F11)
    ln = a.get("line")
    if ln and t > ln.get("t", 0):
        x = sx(ln["mach"]); dashed(d, x, y0 - 8, x, y0 + rh * n, RED, 4)
        if ln.get("text"): label(d, x, y0 + rh * n + 4, ln["text"], RED)
    hl, hlt = a.get("hl"), a.get("hl_t", 0)
    for i, it in enumerate(items):
        y = y0 + i * rh + rh / 2; ti = it.get("t", 0)
        ishl = hl == i and t > hlt
        c = GOLD if ishl else col(it.get("color"), (150, 156, 166))
        ui.ktext(d, (6, y - 6), it["name"], c if t > ti else (90, 96, 110), FB11)
        d.line([X0, y + 6, X1, y + 6], fill=(46, 52, 68))
        if t > ti:
            p = eout((t - ti) / 0.7); m = it["mach"] * p
            d.rectangle([X0, y + 3, sx(m), y + 8], fill=c)
            jet(d, sx(m) - 40 * 0.62, y - 2, 0.62, c, burner=1 - p, t=t)
            if p > 0.95:
                s = it.get("text", f"M {it['mach']}")
                ui.ktext(d, (W - 8 - FB11.getlength(s), y - 4), s, c, FB11)
        if ishl: d.rectangle([2, y - rh / 2 + 1, W - 3, y + rh / 2 - 1], outline=GOLD)
    chips(d, t, a)
    frame(d, a)
    return im

def soundjet(t, a):
    """음파 원과 전투기(위: 소리 원이 앞서 퍼짐 / 마하 1 이상이면 원이 뒤에 쌓임). args: mach[[t,m]], c(음속 px/s), text(왼 위 큰 마하 표시), sub, top, foot"""
    im = ui.grad((120, 160, 200), (190, 210, 226)); d = ImageDraw.Draw(im)
    rnd = random.Random(2)
    for i in range(6):  # 구름(흐름)
        x = (rnd.uniform(0, W + 80) - t * 60 * (1 + i % 3)) % (W + 80) - 40; y = rnd.uniform(110, 330)
        d.ellipse([x, y, x + 44, y + 12], fill=(222, 230, 238))
    cs = a.get("c", 46); jx, jy = 190, 230
    keys = a.get("mach", [[0, 0.8]])
    # 발사된 음파: 0.3초마다
    for k in range(14):
        te = math.floor(t / 0.3) * 0.3 - k * 0.3
        if te < 0: continue
        # 지난 위치 적분(단순: 현재 마하로 근사)
        m = keyval(keys, te, 0.8)
        age = t - te
        cx = jx - m * cs * age + 30; r = cs * age
        if r > 2 and r < 260:
            d.ellipse([cx - r, jy - r, cx + r, jy + r], outline=(240, 246, 252) if k < 8 else (200, 214, 226), width=1)
    m = keyval(keys, t, 0.8)
    jet(d, jx - 30, jy, 1.0, (150, 156, 166), burner=clamp(m - 0.9), t=t)
    s = a.get("text") or f"마하 {m:.1f}"
    ui.ktext(d, (12, 116), s, GOLD if m >= 1 else CREAM, FB22)
    if a.get("sub"): ui.ktext(d, (12, 146), a["sub"], CREAM, FB11)
    chips(d, t, a)
    frame(d, a)
    return im

def foxbat(t, a):
    """큰 쌍발·쌍꼬리 요격기(개략, 상징 없음) + 속도계 + 엔진 열 막대. args: mach[[t,m]], heat[[t,0~1]], limit(빨간 제한 눈금, 예 2.83)+limit_t,
    gmax(속도계 최대, 기본 3.5), timer_t+timer_text(시계), chips, top, foot"""
    im = ui.grad((40, 70, 120), (120, 156, 196)); d = ImageDraw.Draw(im)
    m = keyval(a.get("mach", [[0, 2.0]]), t, 2.0)
    rnd = random.Random(7)
    for i in range(22):  # 속도선
        y = rnd.uniform(110, 230); x = (rnd.uniform(0, W) - t * (120 + 90 * m)) % W
        d.line([x, y, x + 10 + 6 * m, y], fill=(170, 196, 226))
    jet(d, 50, 176, 2.6, (156, 160, 170), twin=True, burner=clamp(m / 3), t=t)
    # 속도계
    cx, cy, R = 82, 296, 46; gm = a.get("gmax", 3.5)
    d.pieslice([cx - R, cy - R, cx + R, cy + R], 180, 360, fill=(24, 28, 36), outline=CREAM)
    ang = lambda v: math.pi + math.pi * clamp(v / gm)
    for v in range(0, int(gm) + 1):
        an = ang(v); d.line([cx + (R - 6) * math.cos(an), cy + (R - 6) * math.sin(an), cx + R * math.cos(an), cy + R * math.sin(an)], fill=CREAM, width=2)
        ui.ktext(d, (cx + (R - 16) * math.cos(an) - 3, cy + (R - 16) * math.sin(an) - 6), str(v), CREAM, F11)
    lim, lt = a.get("limit"), a.get("limit_t", 0)
    if lim and t > lt:
        an = ang(lim); d.line([cx + (R - 10) * math.cos(an), cy + (R - 10) * math.sin(an), cx + (R + 6) * math.cos(an), cy + (R + 6) * math.sin(an)], fill=RED, width=3)
    an = ang(m); d.line([cx, cy, cx + (R - 8) * math.cos(an), cy + (R - 8) * math.sin(an)], fill=GOLD if not (lim and m > lim) else RED, width=3)
    s = f"마하 {m:.2f}" if a.get("dec2") else f"마하 {m:.1f}"
    ui.ktext(d, (cx - FB11.getlength(s) / 2, cy + 6), s, GOLD, FB11)
    # 엔진 열 막대
    hv = keyval(a.get("heat", []), t, 0.3)
    bx, by, bw, bh = 160, 256, 90, 14
    ui.ktext(d, (bx, by - 16), a.get("heat_text", "엔진 열"), CREAM, FB11)
    d.rectangle([bx, by, bx + bw, by + bh], fill=(24, 28, 36), outline=CREAM)
    hc = GREEN if hv < 0.6 else (GOLD if hv < 0.85 else RED)
    d.rectangle([bx + 2, by + 2, bx + 2 + (bw - 4) * clamp(hv), by + bh - 2], fill=hc)
    if hv >= 0.85 and int(t * 4) % 2 == 0: d.rectangle([bx - 2, by - 2, bx + bw + 2, by + bh + 2], outline=RED)
    tt = a.get("timer_t")
    if tt is not None and t > tt:
        tx, ty = 205, 312
        d.ellipse([tx - 13, ty - 13, tx + 13, ty + 13], fill=CREAM, outline=INK)
        p = clamp((t - tt) / 3.0); an = -math.pi / 2 + p * 2 * math.pi
        d.pieslice([tx - 11, ty - 11, tx + 11, ty + 11], -90, -90 + p * 360, fill=(240, 160, 150))
        d.line([tx, ty, tx + 10 * math.cos(an), ty + 10 * math.sin(an)], fill=INK, width=2)
        if a.get("timer_text"): ui.ktext(d, (tx - 70, ty - 6), a["timer_text"], GOLD, FB11)
    chips(d, t, a)
    frame(d, a)
    return im

def _k(f, doc): return (f, [], set(), doc)

KIT = {
    "quake":      _k(quake, "방 안 지진(개략). mode=shake(흔들림·선반 물건 낙하 fall_t, run_t 문으로 뛰다 X)|desk(책상 밑 웅크림, cover_t 방석으로 머리 감쌈)|calm(멈춘 뒤: gas+gas_t 가스레인지 끔, light_t 전깃불 끔, door_t 문 열기, px 사람 x). args: shake[[t,0~1]], chips[{text,t,until,x,y,color}], top, foot"),
    "quakebld":   _k(quakebld, "건물 단면(5층, 왼 엘리베이터·오른 계단). args: x_t(엘리베이터 X), walk[t0,t1](계단으로 내려가 밖으로), chips, top, foot"),
    "quakeout":   _k(quakeout, "바깥 거리(개략): 왼 건물 유리창·담장, 오른 공원. args: glass_t(유리 조각), walk[t0,t1](공원으로), danger_t(위험 띠), car_t(차 X), radio_t+radio_text, chips, top, foot"),
    "quakecoast": _k(quakecoast, "바닷가(개략): 바다·언덕 위 3층 건물. args: wave_t(물이 높아짐), run[t0,t1](높은 곳으로), high_text, chips, top, foot"),
    "speedrank":  _k(speedrank, "최고속도 순위 막대(마하). args: items[{name,mach,text,t,color}](위→아래), hl+hl_t, max, line{mach,text,t}, chips, top, foot"),
    "soundjet":   _k(soundjet, "음파 원과 전투기: mach[[t,m]] 1 미만이면 원이 앞서 퍼지고 1 이상이면 뒤에 쌓임. args: c, text, sub, chips, top, foot"),
    "foxbat":     _k(foxbat, "쌍꼬리 요격기(개략) + 속도계 + 엔진 열 막대. args: mach[[t,m]], dec2, heat[[t,0~1]], heat_text, limit+limit_t(빨간 눈금), gmax, timer_t+timer_text, chips, top, foot"),
}
