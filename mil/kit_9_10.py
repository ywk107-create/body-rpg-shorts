"""9편(발열팩)·10편(인식표) 전용 장면. kit.py 규칙: f(t, a) → 270x480 RGB, 본문 95~345
9편: heater(눈밭 전투식량+발열팩: 물 붓기·김 / mode=meal 김 나는 식사) / heat_zoom(돋보기: 금속 가루·소금·물·열·수소 기포)
     rate(반응 속도 게이지 비교) / thermo(봉지 옆 온도계+경과 시간) / tent(막힌 텐트에 수소가 고임 vs 환기)
10편: dogtag(군번줄 2장 반짝 / mode=engrave 각인) / tag_fate(war: 빈 철모+국화 상징, 1장 남고 1장 보고 / peace: 2장 가족에게)
      pocket(전투복 왼쪽 주머니 → 동원 시 목으로) / notch(V자 홈: 소문 X → 각인기 고정용) / serial(군번 앞 2자리)"""
import math, random
from PIL import Image, ImageDraw
import ui
from ui import W, H, INK, CREAM, GOLD, RED, HUD, CYAN, F11, FB11, FB22
from kit import clamp, eout, ease
from kit_record import chrysanthemum
from kit_science import shade, SUIT, SUIT_D, SUIT_L, STEEL, ORANGE, FLAME, icon_x, icon_check

def mix(a, b, k): k = clamp(k); return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))
def ctext(d, x, y, s, fill=CREAM, font=F11): ui.ktext(d, (x - font.getlength(s) / 2, y), s, fill, font)
def cchip(d, x, y, s, col=CYAN): ui.chip(d, (x - (FB11.getlength(s) + 12) / 2, y), s, col)
TAN = (186, 160, 112); SNOW = (222, 228, 232); WATER = (90, 160, 220); H2C = (200, 236, 250)

def steam(d, x, y, t, k=1.0, n=12, w=30, h=70, seed=0, c=(236, 236, 230)):
    """김: (x,y)에서 위로 피어오름. k=0~1 세기"""
    if k <= 0: return
    rnd = random.Random(seed)
    for i in range(int(n * k)):
        ph, sp, ox = rnd.random(), rnd.uniform(0.3, 0.5), rnd.uniform(-w / 2, w / 2)
        p = (t * sp + ph) % 1
        if p > 0.85: continue
        xx = x + ox * (0.6 + p) + math.sin(t * 2.4 + i) * 5 * p; yy = y - p * h; r = 1 + p * 3.5
        d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=mix(c, (180, 186, 190), p))

def snowfield(t, warm=0.0):
    im = ui.grad(mix((40, 52, 74), (70, 44, 30), warm), mix((128, 146, 166), (196, 130, 80), warm)); d = ImageDraw.Draw(im)
    for i, x in enumerate(range(-10, W + 20, 34)):   # 소나무 실루엣
        h = 40 + (i * 37) % 30; c = mix((30, 44, 46), (50, 34, 24), warm)
        for k in range(4): d.polygon([(x + 12, 224 - h + k * 12), (x - 2 + k * -2, 236 - h + k * 18), (x + 26 + k * 2, 236 - h + k * 18)], fill=c)
    d.rectangle([0, 240, W, H], fill=mix(SNOW, (236, 214, 190), warm))
    rnd = random.Random(4)
    for _ in range(70): d.point((rnd.uniform(0, W), rnd.uniform(242, 345)), fill=mix((188, 198, 208), (210, 180, 150), warm))
    return im, d

def pouch(d, x0, y0, x1, y1, label="전투식량", c=SUIT):
    d.rectangle([x0, y0, x1, y1], fill=c); d.rectangle([x0, y0, x1, y0 + 6], fill=shade(c, 0.8))
    for x in range(x0 + 2, x1, 4): d.point((x, y0 + 3), fill=shade(c, 0.6))   # 톱니 봉합
    d.rectangle([x0 + 6, y0 + 18, x1 - 6, y0 + 34], fill=TAN); ctext(d, (x0 + x1) / 2, y0 + 20, label, INK, F11)
    d.line([x1 - 3, y0 + 8, x1 - 3, y1 - 2], fill=shade(c, 1.2))

def heater_bag(d, x0, y0, x1, y1, glow=0.0):
    c = mix((200, 204, 200), (240, 190, 140), glow)
    d.rectangle([x0, y0, x1, y1], fill=c); d.rectangle([x0, y0, x1, y0 + 5], fill=shade(c, 0.85))
    d.rectangle([x0 + 4, y1 - 16, x1 - 4, y1 - 4], fill=mix((150, 150, 146), ORANGE, glow))
    ctext(d, (x0 + x1) / 2, y0 + 14, "발열팩", INK, F11)

def canteen(d, x, y, ang):
    """수통(입구가 (x,y)), ang 라디안만큼 기울임"""
    pts = [(-6, 0), (6, 0), (10, -8), (18, -10), (18, -44), (-18, -44), (-18, -10), (-10, -8)]
    ca, sa = math.cos(ang), math.sin(ang)
    tf = lambda p: (x + p[0] * ca - p[1] * sa, y + p[0] * sa + p[1] * ca)
    d.polygon([tf(p) for p in pts], fill=SUIT_D); d.polygon([tf(p) for p in [(-14, -40), (-6, -40), (-6, -14), (-14, -14)]], fill=SUIT)
    d.polygon([tf(p) for p in [(-6, 0), (6, 0), (6, 4), (-6, 4)]], fill=STEEL[3])

def heater(t, a):
    """눈밭의 전투식량+발열팩. args: mode=field|meal, pour=[t0,t1](물 붓기), steam_t, temp="영하"(온도 칩), next(meal: 다음 편 칩)"""
    if a.get("mode") == "meal":
        im, d = snowfield(t, 0.75)
        d.ellipse([60, 250, 210, 290], fill=(150, 110, 70))                       # 받침(나무 그루터기)
        pouch(d, 92, 168, 178, 266, a.get("label", "전투식량"), SUIT)
        d.rectangle([96, 168, 174, 180], fill=CREAM)                               # 열린 입구 속 밥
        for i in range(30): d.point((98 + (i * 13) % 74, 170 + (i * 7) % 9), fill=(255, 250, 236))
        d.line([150, 140, 168, 178], fill=STEEL[4], width=3); d.ellipse([144, 134, 156, 146], fill=STEEL[4])  # 숟가락
        steam(d, 135, 168, t, 1.0, n=22, w=60, h=80, seed=3)
        if a.get("next") and t > 1.0: cchip(d, 135, 300, a["next"], GOLD)
        return im
    im, d = snowfield(t)
    pr = a.get("pour", [0.6, 2.2]); st = a.get("steam_t", 2.0)
    pouch(d, 58, 176, 128, 262)
    heater_bag(d, 150, 200, 206, 262, glow=clamp((t - st) / 2.5) * 0.5)
    tilt = ease((t - pr[0] + 0.4) / 0.4) * (1 - ease((t - pr[1]) / 0.4))
    if t > pr[0] - 0.4 and t < pr[1] + 0.4:
        canteen(d, 178, 168 - 6 * tilt, 0.3 + 1.4 * tilt)
        if pr[0] < t < pr[1]:
            for i in range(10): yy = 176 + i * 3 + (t * 90) % 3; d.rectangle([176, yy, 178, yy + 1], fill=WATER)
    steam(d, 178, 198, t, clamp((t - st) / 1.0), n=16, w=40, h=80, seed=1)
    if a.get("temp", "영하"): cchip(d, 222, 104, a.get("temp", "영하"), CYAN)
    for i in range(4):                                                             # 입김처럼 흩날리는 눈
        d.point((20 + i * 60 + math.sin(t + i) * 5, 120 + (t * 30 + i * 40) % 110), fill=SNOW)
    return im

GRAINS = None
def grains():
    global GRAINS
    if GRAINS is None:
        rnd = random.Random(9); GRAINS = []
        while len(GRAINS) < 70:
            x, y = rnd.uniform(-86, 86), rnd.uniform(-86, 86)
            if x * x + y * y > 84 * 84: continue
            r = rnd.random(); kind = "mg" if r < 0.6 else ("fe" if r < 0.85 else "salt")
            GRAINS.append((x, y, kind, rnd.uniform(2.5, 5), rnd.random()))
    return GRAINS

def heat_zoom(t, a):
    """발열팩 속 돋보기. args: mode=parts|react|gas, water_t(물이 위에서 스며듦), legend[[이름,색]], show=[mg,fe,salt]"""
    mode = a.get("mode", "parts"); wt = a.get("water_t", 0.5); cx, cy, R = 150, 214, 96
    im = ui.grad((26, 30, 36), (50, 56, 62)); d = ImageDraw.Draw(im)
    # 왼쪽 위 작은 발열팩 + 돋보기 선
    heater_bag(d, 12, 104, 50, 150); d.line([44, 140, cx - 70, cy - 66], fill=STEEL[4], width=1)
    wet = (lambda y: (t - wt) * 70 - (y + R)) if mode != "parts" else (lambda y: -1)
    heat = clamp((t - wt) / 2.0) if mode != "parts" else 0
    d.ellipse([cx - R - 4, cy - R - 4, cx + R + 4, cy + R + 4], fill=STEEL[4])
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=mix((34, 36, 40), (90, 38, 24), heat * 0.8))
    if mode != "parts":                                                            # 물이 위에서 차오름
        front = cy - R + (t - wt) * 70
        if front > cy - R:
            for y in range(int(cy - R), int(min(cy + R, front))):
                hw = math.sqrt(max(0, R * R - (y - cy) ** 2))
                if y % 2 == 0: d.line([cx - hw, y, cx + hw, y], fill=mix((40, 70, 110), (110, 50, 30), heat * 0.7))
            for i in range(14):                                                    # 물 분자(작은 파란 점 3개)
                mx = cx - 70 + (i * 37) % 140; my = min(front - 6, cy - R + 10 + (i * 23) % 170 + math.sin(t * 3 + i) * 3)
                if (mx - cx) ** 2 + (my - cy) ** 2 < (R - 8) ** 2 and my < front:
                    d.ellipse([mx - 2, my - 2, mx + 2, my + 2], fill=WATER); d.point((mx - 3, my - 3), fill=CREAM); d.point((mx + 3, my - 3), fill=CREAM)
    show = a.get("show", ["mg", "fe", "salt"])
    for x, y, k, r, ph in grains():
        if k not in show: continue
        gx, gy = cx + x, cy + y; w = wet(y)
        if k == "salt":
            c = (240, 240, 236); d.rectangle([gx - r * 0.7, gy - r * 0.7, gx + r * 0.7, gy + r * 0.7], fill=c); continue
        base = (170, 176, 180) if k == "mg" else (84, 74, 70)
        g = clamp(w / 60) * (0.6 + 0.4 * math.sin(t * 9 + ph * 6)) if w > 0 else 0
        c = mix(base, ORANGE if g < 0.7 else FLAME, g)
        d.polygon([(gx - r, gy), (gx - r * 0.3, gy - r), (gx + r, gy - r * 0.4), (gx + r * 0.6, gy + r * 0.8), (gx - r * 0.5, gy + r)], fill=c)
        if mode == "react" and g > 0.4 and int(t * 6 + ph * 10) % 3 == 0:          # 열 불꽃
            e = (t * 2 + ph) % 1; d.point((gx + math.sin(ph * 9) * 6, gy - e * 18), fill=FLAME)
        if mode == "gas" and w > 0:                                                  # 수소 기포
            e = (t * 0.7 + ph) % 1; by = gy - e * 120; bx = gx + math.sin(t * 3 + ph * 7) * 3
            if (bx - cx) ** 2 + (by - cy) ** 2 < (R - 4) ** 2: d.ellipse([bx - 3, by - 3, bx + 3, by + 3], outline=H2C)
    if mode == "react" and heat > 0.3:                                                # 아지랑이 테두리
        for i in range(24):
            an = i / 24 * 2 * math.pi + t; rr = R + 8 + 3 * math.sin(t * 5 + i)
            d.point((cx + math.cos(an) * rr, cy + math.sin(an) * rr), fill=ORANGE)
    lg = a.get("legend", [])
    if lg:
        x = 135 - sum(F11.getlength(n) + 22 for n, _ in lg) / 2
        for i, (n, c) in enumerate(lg):
            if t < 0.3 + i * 0.5: break
            c = {"mg": (170, 176, 180), "fe": (84, 74, 70), "salt": (240, 240, 236), "water": WATER, "h2": H2C}.get(c, CREAM)
            d.rectangle([x, 326, x + 8, 334], fill=c); x += 12 + ui.ktext(d, (x + 12, 323), n) + 10
    return im

def rate(t, a):
    """반응 속도 게이지 비교. args: left{label,k,sub}, right{label,k,sub}, fill=[t0,t1], top"""
    L = a.get("left", {"label": "물만", "k": 0.3}); Rr = a.get("right", {"label": "물 + 소금", "k": 1.0})
    f0, f1 = a.get("fill", [0.4, 3.0])
    im = ui.grad((30, 30, 34), (64, 50, 44)); d = ImageDraw.Draw(im)
    if a.get("top"): ctext(d, 135, 104, a["top"], GOLD, FB11)
    for cx, S, col in ((80, L, (150, 150, 146)), (190, Rr, ORANGE)):
        x0, x1, y0, y1 = cx - 22, cx + 22, 132, 300
        d.rectangle([x0 - 3, y0 - 3, x1 + 3, y1 + 3], fill=STEEL[3]); d.rectangle([x0, y0, x1, y1], fill=INK)
        v = S.get("k", 1.0) * eout((t - f0) / (f1 - f0)); top = y1 - (y1 - y0) * v
        for y in range(int(top), y1 + 1, 2): d.line([x0 + 2, y, x1 - 2, y], fill=mix(col, FLAME, (y1 - y) / (y1 - y0) * v))
        for k in range(1, 5): d.line([x1 - 8, y0 + k * 34, x1, y0 + k * 34], fill=STEEL[3])
        if v > 0.6:
            for i in range(4): e = (t * 1.5 + i / 4) % 1; d.point((cx - 12 + i * 8, top - 4 - e * 14), fill=FLAME)
        ctext(d, cx, 310, S.get("label", ""), CREAM, FB11)
        if S.get("sub"): ctext(d, cx, 326, S["sub"], GOLD if S is Rr else CREAM, F11)
    if t > f1: d.polygon([(124, 216), (146, 216), (146, 208), (158, 222), (146, 236), (146, 228), (124, 228)], fill=GOLD)
    return im

def thermo(t, a):
    """식량 봉지 옆 온도계 + 경과 시간. args: run=[t0,t1], minutes=10, rise=56, unit="°C", basis(아래 작은 글)"""
    r0, r1 = a.get("run", [0.3, 3.6]); p = ease((t - r0) / (r1 - r0)); mins = a.get("minutes", 10); rise = a.get("rise", 56)
    im, d = snowfield(t, 0.25 * p)
    heater_bag(d, 40, 176, 120, 262, glow=p * 0.6); pouch(d, 50, 150, 110, 230)
    steam(d, 80, 150, t, p, n=18, w=40, h=50, seed=2)
    x0, x1, y0, y1 = 196, 212, 112, 290
    d.rectangle([x0 - 3, y0 - 3, x1 + 3, y1 + 3], fill=INK); d.rectangle([x0, y0, x1, y1], fill=CREAM)
    d.ellipse([x0 - 10, y1 - 6, x1 + 10, y1 + 22], fill=INK); d.ellipse([x0 - 7, y1 - 3, x1 + 7, y1 + 19], fill=RED)
    lv = y1 - 20 - (y1 - y0 - 30) * p; d.rectangle([x0 + 4, lv, x1 - 4, y1 + 4], fill=RED)
    for k in range(6): d.line([x1 + 4, y0 + 10 + k * 28, x1 + 10, y0 + 10 + k * 28], fill=CREAM)
    s = "+%d%s" % (round(rise * p), a.get("unit", "°C")); ui.ktext(d, (x0 - 8 - FB22.getlength(s), max(lv - 12, 108)), s, GOLD, FB22)
    cchip(d, 80, 288, "%d분" % round(mins * p), CYAN)
    if a.get("basis"): ctext(d, 135, 326, a["basis"], CREAM, F11)
    return im

def tent(t, a):
    """텐트 단면, 발열팩에서 기포(수소)가 올라감. args: mode=closed(꼭대기에 고임+노란 경고 테두리)|open(문 열고 빠져나감), chip"""
    closed = a.get("mode", "closed") == "closed"
    im, d = snowfield(t); apex, lx, rx, gy = (135, 112), 30, 240, 300
    d.polygon([apex, (lx, gy), (rx, gy)], fill=(70, 86, 52)); d.polygon([(apex[0], apex[1] + 8), (lx + 12, gy), (rx - 12, gy)], fill=(36, 40, 30))
    if not closed: d.polygon([(rx - 12, gy), (rx - 40, 220), (rx - 12, 220)], fill=(36, 40, 30)); d.polygon([(rx - 40, 220), (rx + 4, 200), (rx, 238)], fill=(90, 106, 66))
    d.rectangle([118, 280, 152, 298], fill=(200, 204, 200)); steam(d, 135, 280, t, 0.6, n=8, w=20, h=30)
    acc = clamp(t / 3.0)
    if closed:                                                                    # 꼭대기에 고이는 기포층
        for i in range(int(40 * acc)):
            yy = apex[1] + 14 + (i % 8) * 5; hw = (yy - apex[1]) * 0.95; xx = apex[0] - hw + 4 + ((i * 29) % 100) / 100 * (2 * hw - 8)
            d.ellipse([xx - 2, yy - 2, xx + 2, yy + 2], outline=H2C)
    rnd = random.Random(5)
    for i in range(14):
        ph = rnd.random(); e = (t * 0.6 + ph) % 1; x = 128 + rnd.uniform(0, 14) + math.sin(t * 3 + i) * 3; y = 278 - e * 150
        if not closed and y < 230: x += (230 - y) * 1.2; y = max(y, 200)
        if closed: y = max(y, apex[1] + 50 + (i % 4) * 5)
        if x < W: d.ellipse([x - 2, y - 2, x + 2, y + 2], outline=H2C)
    if closed and int(t * 3) % 2 == 0:
        for k in range(3): d.rectangle([k, 92 + k, W - 1 - k, 348 - k], outline=GOLD)
    s = a.get("chip", "밀폐 X" if closed else "환기 O")
    cchip(d, 135, 322, s, RED if closed else HUD)
    return im

# ======================= 10편: 인식표 =======================
def tag_shape(d, x0, y0, x1, y1, c=STEEL[4], notch=False):
    r = (y1 - y0) * 0.35
    d.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=shade(c, 0.6)); d.rounded_rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 2], radius=r, fill=c)
    d.rounded_rectangle([x0 + 3, y0 + 3, x1 - 3, y1 - 4], radius=r * 0.8, outline=shade(c, 1.15))
    hx = x0 + 6 if x1 - x0 > y1 - y0 else (x0 + x1) / 2; hy = (y0 + y1) / 2 if x1 - x0 > y1 - y0 else y0 + 6
    d.ellipse([hx - 2, hy - 2, hx + 2, hy + 2], fill=INK)
    if notch:
        m = (y0 + y1) / 2; d.polygon([(x1 + 1, y0 + 6), (x1 - 8, m - 2), (x1 - 8, m + 2), (x1 + 1, y1 - 6)], fill=INK)
    return hx, hy

def emboss(d, xy, s, font=FB11, c=STEEL[5]):
    d.text((xy[0] + 1, xy[1] + 1), s, font=font, fill=STEEL[2], fontmode="1"); d.text(xy, s, font=font, fill=c, fontmode="1")

def chain(d, p0, p1, sag=0, c=STEEL[3]):
    n = int(math.dist(p0, p1) / 3)
    for i in range(n + 1):
        k = i / max(1, n); x = p0[0] + (p1[0] - p0[0]) * k; y = p0[1] + (p1[1] - p0[1]) * k + sag * 4 * k * (1 - k)
        d.ellipse([x - 1, y - 1, x + 1, y + 1], fill=c if i % 2 else shade(c, 1.3))

def shine(d, x0, y0, x1, y1, t, period=2.2):
    """사선 반짝임이 표면을 지나감"""
    p = (t % period) / period * 1.6 - 0.3; xs = x0 + (x1 - x0) * p
    for k in range(4):
        x = xs + k
        if x0 + 3 < x < x1 - 3: d.line([x, y0 + 4, x - 6, y1 - 4], fill=(240, 242, 236))

def dogtag(t, a):
    """군번줄. args: mode=hang(두 장이 흔들리며 반짝)|engrave(한 장 크게, 글자 각인), lines[], fields[], start, gap"""
    im = ui.grad((24, 28, 22), (58, 62, 44)); d = ImageDraw.Draw(im)
    if a.get("mode") == "engrave":
        x0, y0, x1, y1 = 34, 140, 236, 262
        tag_shape(d, x0, y0, x1, y1)
        lines = a.get("lines", ["00-00000000", "김밀리", "A형 RH+"]); fields = a.get("fields", ["군번", "이름", "혈액형"])
        st, gap = a.get("start", 0.4), a.get("gap", 0.9)
        for i, s in enumerate(lines):
            p = clamp((t - st - i * gap) / (gap * 0.8)); n = int(len(s) * p)
            y = y0 + 22 + i * 30
            if i < len(fields): ui.ktext(d, (x0 + 18, y + 2), fields[i], (90, 96, 100), F11, None)
            emboss(d, (x0 + 74, y), s[:n])
            if 0 < p < 1:                                                          # 각인 바늘 불꽃
                sx = x0 + 74 + FB11.getlength(s[:n]); d.line([sx, y - 14, sx, y + 2], fill=STEEL[3], width=2)
                for k in range(3): d.point((sx + math.sin(t * 40 + k) * 4, y + 4 + k), fill=FLAME)
        return im
    sw = math.sin(t * 1.6) * 0.06
    chain(d, (60, 92), (135, 170 + 4 * sw), 6); chain(d, (210, 92), (135, 170 + 4 * sw), 6)
    for i, (dx, dy) in enumerate(((-26, 0), (6, 18))):                            # 두 장(뒤·앞)
        x = 135 + dx + math.sin(t * 1.6 + i) * 4; y = 174 + dy
        chain(d, (135, 170), (x + 22, y + 4), 2)
        tag_shape(d, x, y, x + 46, y + 74, STEEL[4] if i else shade(STEEL[4], 0.85))
        if i: shine(d, x, y, x + 46, y + 74, t, 2.0)
    if int(t * 5) % 7 == 0: d.point((166, 200), fill=(255, 255, 255)); d.point((165, 199), fill=CREAM); d.point((167, 201), fill=CREAM)
    return im

def house(d, cx, by, c=CREAM):
    d.polygon([(cx - 22, by - 26), (cx, by - 44), (cx + 22, by - 26)], fill=RED); d.rectangle([cx - 18, by - 26, cx + 18, by], fill=c)
    d.rectangle([cx - 5, by - 14, cx + 5, by], fill=(120, 80, 50)); d.rectangle([cx + 8, by - 22, cx + 14, by - 16], fill=GOLD)

def report(d, cx, cy):
    d.rectangle([cx - 18, cy - 13, cx + 18, cy + 13], fill=CREAM); d.polygon([(cx - 18, cy - 13), (cx, cy + 2), (cx + 18, cy - 13)], outline=(120, 116, 106))

def tag_fate(t, a):
    """인식표 두 장의 쓰임. args: mode=war(흑백: 빈 철모+국화, 1장 남고 1장 위로 '보고')|peace(따뜻한 색: 2장 모두 집으로),
    move_t, stay="1장 남김", go="1장 보고", to="가족에게" """
    war = a.get("mode", "war") == "war"; mt = a.get("move_t", 1.0); p = ease((t - mt) / 1.4)
    if war:
        im = ui.grad((40, 40, 40), (96, 96, 96)); d = ImageDraw.Draw(im)
        d.rectangle([0, 262, W, 345], fill=(70, 70, 70))
        d.chord([70, 196, 150, 276], 180, 360, fill=(110, 110, 110)); d.rectangle([64, 234, 156, 240], fill=(90, 90, 90))   # 빈 철모
        d.chord([78, 202, 120, 240], 200, 260, fill=(150, 150, 150))
        chrysanthemum(d, 196, 236, 14); d.line([196, 250, 196, 268], fill=(150, 150, 150), width=2)
        tag_shape(d, 96, 246, 116, 276, (180, 180, 180))                          # 남는 1장
        x = 122 + (202 - 122) * p; y = 246 + (110 - 246) * p
        if p > 0: report(d, 212, 126)
        tag_shape(d, x, y, x + 20, y + 30, (200, 200, 200))
        if t > mt * 0.6: ctext(d, 106, 290, a.get("stay", "1장 남김"), CREAM, FB11)
        if p > 0.9: ctext(d, 212, 146, a.get("go", "1장 보고"), CREAM, FB11)
        return im
    im = ui.grad((90, 60, 40), (220, 160, 100)); d = ImageDraw.Draw(im)
    d.rectangle([0, 280, W, 345], fill=(150, 110, 70)); house(d, 206, 280)
    for i in range(2):
        x = 40 + i * 10 + (150 - 40) * p; y = 200 + i * 6 - math.sin(p * math.pi) * 30
        tag_shape(d, x, y, x + 20, y + 30, (230, 214, 190))
    if p > 0.95:
        for k in range(3): e = (t * 0.8 + k / 3) % 1; d.text((196 + k * 10, 226 - e * 20), "♥", font=F11, fill=RED, fontmode="1")
        ctext(d, 135, 300, a.get("to", "2장 모두 가족에게"), CREAM, FB11)
    return im

def pocket(t, a):
    """전투복 상의 정면, 착용자 왼쪽(화면 오른쪽) 가슴 주머니 속 인식표 → move_t에 목으로. args: move_t, order="동원 시", side="왼쪽 주머니" """
    mt = a.get("move_t", 2.0); p = ease((t - mt) / 1.2)
    im = Image.new("RGB", (W, H), SUIT); d = ImageDraw.Draw(im); rnd = random.Random(7)
    for _ in range(90):                                                            # 얼룩무늬
        x, y = rnd.uniform(0, W), rnd.uniform(92, 350); r = rnd.uniform(4, 12)
        d.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6], fill=rnd.choice([SUIT_D, SUIT_L, (70, 60, 40)]))
    d.polygon([(95, 92), (135, 150), (175, 92)], fill=(200, 170, 140))              # 목
    d.line([(95, 92), (135, 150), (175, 92)], fill=SUIT_D, width=6); d.line([135, 150, 135, 350], fill=SUIT_D, width=3)
    px0, py0 = 168, 196; d.rectangle([px0, py0, px0 + 56, py0 + 64], fill=SUIT_D); d.rectangle([px0 + 2, py0 + 12, px0 + 54, py0 + 62], fill=SUIT_L)
    d.rectangle([px0 - 2, py0, px0 + 58, py0 + 14], fill=SUIT)                    # 덮개
    if p <= 0: d.rectangle([px0 + 14, py0 + 2, px0 + 32, py0 + 14], fill=STEEL[4]); chain(d, (px0 + 20, py0 + 10), (px0 + 40, py0 + 14), 0)
    if p > 0:
        x = px0 + 18 + (122 - px0 - 18) * p; y = py0 + 4 + (150 - py0 - 4) * p - math.sin(p * math.pi) * 30
        if p > 0.9: chain(d, (100, 100), (x + 13, y), 30); chain(d, (170, 100), (x + 13, y), 30)
        tag_shape(d, x, y, x + 22, y + 34)
    ctext(d, px0 + 28, py0 + 70, a.get("side", "왼쪽 주머니"), CREAM, FB11)
    if t > mt - 0.4: cchip(d, 70, 300, a.get("order", "동원 시"), GOLD)
    return im

def notch(t, a):
    """옛 미군 인식표 V자 홈. args: tag="미군 2차대전 인식표", myth="이빨에 끼운다?", x_t, machine_t, fact="각인기에 고정하는 홈" """
    xt, mt = a.get("x_t", 1.4), a.get("machine_t", 99); p = ease((t - mt) / 1.0)
    im = ui.grad((30, 32, 30), (62, 64, 58)); d = ImageDraw.Draw(im)
    ctext(d, 135, 100, a.get("tag", "미군 2차대전 인식표"), CREAM, F11)
    tx = 40 + 70 * p
    if p > 0:                                                                      # 각인기(오른쪽 회색 상자 + V자 걸쇠)
        d.rectangle([186, 130, 262, 232], fill=STEEL[2]); d.rectangle([190, 134, 258, 150], fill=STEEL[3])
        ui.ktext(d, (196, 136), "각인기", CREAM, F11, None)
        d.polygon([(186, 172), (196, 180), (186, 188)], fill=GOLD)
        for i in range(3): d.ellipse([214 + i * 14, 200, 222 + i * 14, 208], fill=STEEL[4])
    tag_shape(d, tx, 148, tx + 150, 212, notch=True)
    emboss(d, (tx + 18, 158), "SMITH JOHN"); emboss(d, (tx + 18, 176), "0000000  T43"); emboss(d, (tx + 18, 194), "O")
    if p < 0.3:
        d.ellipse([tx + 128, 160, tx + 160, 200], outline=GOLD, width=2)
    if t > 0.5 and p < 1:
        k = 1 - p; c = mix((70, 72, 66), CREAM, k)
        d.rounded_rectangle([60, 244, 82, 274], radius=6, fill=c); d.polygon([(60, 262), (66, 286), (71, 266), (76, 286), (82, 262)], fill=c)  # 이빨
        ui.ktext(d, (92, 252), a.get("myth", "이빨에 끼운다?"), c, FB11)
        if t > xt: icon_x(d, 236, 254)
    if p >= 1: cchip(d, 135, 260, a.get("fact", "각인기에 고정하는 홈"), HUD); icon_check(d, 128, 292)
    return im

def serial(t, a):
    """군번 앞 2자리 강조. args: num="00-00000000", label="입대 연도", q(앞 2자리를 ??로), hl_t"""
    im = ui.grad((24, 28, 22), (58, 62, 44)); d = ImageDraw.Draw(im); ht = a.get("hl_t", 0.8)
    tag_shape(d, 30, 150, 240, 236); s = a.get("num", "00-00000000")
    if a.get("q"): s = "??" + s[2:]
    x = 135 - FB22.getlength(s) / 2; emboss(d, (x, 178), s, FB22)
    w2 = FB22.getlength(s[:2])
    if t > ht and (int(t * 4) % 2 == 0 or t > ht + 1.2):
        d.rectangle([x - 4, 174, x + w2 + 4, 206], outline=GOLD, width=2)
        d.line([x + w2 / 2, 208, x + w2 / 2, 262], fill=GOLD, width=2)
        cchip(d, max(60, x + w2 / 2), 266, a.get("label", "입대 연도"), GOLD)
    return im

KIT = {
    "heater": (heater, [], set(), "눈밭 전투식량+발열팩, 수통으로 물 붓고 김. args: pour[t0,t1], steam_t, temp | mode=meal(따뜻한 색, 열린 봉지·숟가락·김, next 칩)"),
    "heat_zoom": (heat_zoom, [], set(), "발열팩 속 돋보기: 마그네슘·철 가루+소금. args: mode=parts|react(물 스며들며 가루가 달아오름)|gas(수소 기포), water_t, legend[[이름, mg|fe|salt|water|h2]], show"),
    "rate": (rate, [], set(), "반응 속도 게이지 두 개 비교. args: left{label,k,sub}, right{label,k,sub}, fill[t0,t1], top"),
    "thermo": (thermo, [], set(), "식량 봉지+발열팩 옆 온도계 상승 + 분 칩. args: run[t0,t1], minutes, rise, unit, basis(아래 작은 글)"),
    "tent": (tent, [], set(), "텐트 단면, 발열팩 기포(수소). args: mode=closed(꼭대기에 고임+노란 경고 테두리)|open(문으로 빠져나감), chip"),
    "dogtag": (dogtag, [], set(), "군번줄 인식표 2장 흔들림·반짝 | mode=engrave 한 장 크게 각인(lines[], fields[], start, gap)"),
    "tag_fate": (tag_fate, [], set(), "인식표 두 장의 쓰임. mode=war(흑백 상징: 빈 철모+국화, 1장 남고 1장 보고, stay·go)|peace(2장 집으로, to), move_t"),
    "pocket": (pocket, [], set(), "전투복 정면, 왼쪽 가슴 주머니 인식표 → move_t에 목으로. args: move_t, order, side"),
    "notch": (notch, [], set(), "옛 미군 인식표 V자 홈: 이빨 소문 X(x_t) → 각인기에 끼움(machine_t). args: tag, myth, fact"),
    "serial": (serial, [], set(), "인식표 군번 앞 2자리 강조. args: num, label, q(??로), hl_t"),
}
