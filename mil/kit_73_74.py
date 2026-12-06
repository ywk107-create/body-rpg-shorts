"""73편 C-130 공중투하(holdcut·dropzone), 74편 건빵과 별사탕(kanpan).
f(t, a) → 270x480 RGB. 화면: 본문 95~345 (위는 태그·챕터 제목, 아래는 자막).
원리 설명용 개략 그림(실제 기체 치수·화물 배치·투하 절차 세부와 다름)."""
import math, random
from PIL import ImageDraw
import ui
from ui import W, H, INK, CREAM, GOLD, RED, CYAN, HUD, F11, FB11
from kit import clamp, ease, eout, col
from kit_43_44 import frame, arrow

SKY0, SKY1 = (92, 140, 196), (176, 206, 230)
HULL, HULL_D, HULL_L = (128, 136, 140), (88, 94, 100), (170, 176, 180)
BAY = (54, 58, 64)
BOX, BOX_D = (150, 122, 80), (108, 86, 54)
PACK = (92, 104, 66)
CHUTE = (236, 232, 220)
STRAP = (210, 80, 60)

def label(d, x, y, s, c=CREAM):
    w = F11.getlength(s)
    x0 = clamp(x - w / 2, 4, W - w - 4)
    d.rectangle([x0 - 2, y - 1, x0 + w + 2, y + 12], fill=(16, 18, 24))
    ui.ktext(d, (x0, y), s, c, F11)

def sky(t, drift=True, w=W):
    im = ui.grad(SKY0, SKY1, w=w); d = ImageDraw.Draw(im)
    rnd = random.Random(7)
    for i in range(7):  # 구름이 오른쪽으로 흐름 = 기체는 왼쪽으로 감
        y = 110 + rnd.randint(0, 220); w = rnd.randint(24, 50)
        x = (rnd.randint(0, w + 30) + (t * 60 if drift else 0)) % (w + 60) - 40
        d.ellipse([x, y, x + w, y + 10], fill=(222, 232, 240))
        d.ellipse([x + w * 0.25, y - 5, x + w * 0.75, y + 7], fill=(232, 240, 246))
    return im

# ── 73편: 화물칸 옆 단면 ──
FL = 262          # 화물칸 바닥
TOPY = 204        # 화물칸 천장
X0, HX = 22, 196  # 화물칸 앞쪽, 램프 경첩
RL = 46           # 램프 길이

def chute_at(d, x, y, k, r=12):
    """화물 (x,y) 위로 낙하산. k=0~1 펼침"""
    if k <= 0: return
    rr = r * (0.35 + 0.65 * k); top = y - 14 - 18 * k
    d.line([x - 4, y - 6, x - rr, top + 3], fill=(200, 200, 190)); d.line([x + 4, y - 6, x + rr, top + 3], fill=(200, 200, 190))
    d.pieslice([x - rr, top - rr * 0.7, x + rr, top + rr * 0.7], 180, 360, fill=CHUTE, outline=INK)
    d.line([x - rr, top, x + rr, top], fill=(170, 160, 140))

def bundle(d, x, y, s=16, pack=True):
    d.rectangle([x - s / 2, y - s, x + s / 2, y], fill=BOX, outline=INK)
    d.line([x - s / 2, y - s / 2, x + s / 2, y - s / 2], fill=BOX_D); d.line([x, y - s, x, y], fill=BOX_D)
    if pack: d.rectangle([x - 5, y - s - 5, x + 5, y - s], fill=PACK, outline=INK)

def holdcut(t, a):
    """C-130 화물칸 옆 단면(앞=왼쪽, 기체는 왼쪽으로 비행). args: mode=rig|drop|heavy, n(묶음 수), line_t(낙하산 줄을 와이어에 검),
    ramp_t(램프 열림), light_t(초록불), cut_t(묶은 끈 자름→중력으로 미끄러져 나감), pull_t(heavy: 끌어내는 낙하산 펼침), hl=line|ramp|light|strap, top, foot"""
    pan = a.get("pan", 0)   # 카메라를 뒤(오른쪽)로 옮김: 떨어진 화물이 보일 자리
    im = sky(t, w=W + pan); d = ImageDraw.Draw(im)
    mode = a.get("mode", "drop"); n = a.get("n", 5)
    ramp_t = a.get("ramp_t"); kr = ease(clamp((t - ramp_t) / 1.4)) if ramp_t is not None else 0.0
    light_t = a.get("light_t"); green = light_t is not None and t >= light_t
    cut_t = a.get("cut_t"); line_t = a.get("line_t"); hl = a.get("hl")
    # 꼬리(위로 솟는 뒷동체) + 수직꼬리
    d.polygon([(HX - 20, TOPY - 8), (262, TOPY - 30), (270, TOPY - 30), (270, TOPY - 18), (HX + 30, TOPY + 10)], fill=HULL, outline=INK)
    d.polygon([(232, TOPY - 28), (250, TOPY - 92), (266, TOPY - 92), (262, TOPY - 30)], fill=HULL_D, outline=INK)
    # 동체 바깥(단면 테두리)
    d.rectangle([0, TOPY - 10, HX - 18, FL + 14], fill=HULL, outline=INK)
    d.rectangle([0, TOPY, HX, FL], fill=BAY)
    # 날개 단면·엔진(위쪽)
    d.rectangle([60, TOPY - 16, 130, TOPY - 10], fill=HULL_D, outline=INK)
    for ex in (78, 112):
        d.rectangle([ex - 8, TOPY - 30, ex + 8, TOPY - 16], fill=HULL_D, outline=INK)
        ph = t * 30 + ex
        L = 12 * abs(math.sin(ph))
        d.line([ex - 9, TOPY - 23 - L, ex - 9, TOPY - 23 + L], fill=(60, 62, 66), width=2)
    # 바닥 롤러
    for x in range(X0 + 4, HX, 9): d.ellipse([x - 2, FL - 2, x + 2, FL + 2], fill=(150, 150, 140))
    d.line([X0, FL + 2, HX, FL + 2], fill=HULL_L)
    # 천장 와이어
    wc = GOLD if hl == "line" else (190, 190, 180)
    d.line([X0 + 10, TOPY + 8, HX - 6, TOPY + 8], fill=wc, width=2 if hl == "line" else 1)
    # 초록/빨간 불
    lc = HUD if green else RED
    d.ellipse([HX - 26, TOPY + 12, HX - 18, TOPY + 20], fill=lc, outline=INK)
    if (green or hl == "light") and int(t * 4) % 2 == 0:
        d.ellipse([HX - 30, TOPY + 8, HX - 14, TOPY + 24], outline=lc)
    # 램프(경첩 HX, FL): 닫힘=위로 접혀 꼬리 아래면, 열림=거의 수평
    an = math.radians(-58 + 52 * kr)
    rx, ry = HX + RL * math.cos(an), FL + RL * math.sin(an)
    d.line([HX, FL, rx, ry], fill=GOLD if hl == "ramp" else HULL_D, width=5)
    d.line([HX, FL + 3, rx, ry + 3], fill=INK, width=1)
    if kr < 0.02: d.polygon([(HX, TOPY + 8), (HX + 28, TOPY + 12), (rx, ry), (HX, FL)], fill=HULL, outline=INK)
    # 화물
    if mode == "heavy":
        pull_t = a.get("pull_t", 1.0)
        kp = clamp((t - pull_t) / 0.7)
        slide = 0.0 if t < pull_t + 0.6 else (t - pull_t - 0.6) ** 2 * 70
        px = 70 + slide; py = FL - 2
        ex = rx + 8 + 14 * kp; ey = ry + 22 + 10 * kp
        if t >= pull_t:  # 끌어내는 낙하산
            d.line([px + 40, py - 12, ex, ey], fill=(220, 220, 210))
            rr = 6 + 16 * kp
            d.pieslice([ex, ey - rr, ex + rr * 1.4, ey + rr], 270, 90, fill=CHUTE, outline=INK)
        if px < HX + 30:
            fall = max(0, px - HX) * 0.6
            d.rectangle([px - 40, py - 28 + fall, px + 40, py + fall], fill=(96, 104, 76), outline=INK)
            d.rectangle([px - 44, py - 2 + fall, px + 44, py + 2 + fall], fill=(70, 74, 60))
            for wx in (-26, 0, 26): d.ellipse([wx + px - 6, py - 8 + fall, wx + px + 6, py + 4 + fall], fill=(40, 42, 38))
        else:  # 빠져나간 뒤: 큰 낙하산 셋
            k2 = clamp((px - HX - 30) / 60)
            bx = min(215, HX + 10 + (px - HX) * 0.15); by = min(330, FL + 40 + (px - HX) * 0.3)
            d.rectangle([bx - 18, by - 12, bx + 18, by], fill=(96, 104, 76), outline=INK)
            for dx in (-14, 0, 14): chute_at(d, bx + dx, by - 10, k2, 11)
    else:
        xs = [X0 + 22 + i * 26 for i in range(n)]
        for i, x0 in enumerate(xs):
            x, y = x0, FL - 3
            out = False; ko = 0.0
            if cut_t is not None and t > cut_t:
                st = t - cut_t - (n - 1 - i) * 0.3   # 뒤쪽 묶음부터
                if st > 0:
                    x = x0 + 60 * st * st + 40 * st
                    if x > HX:
                        se = (-40 + math.sqrt(1600 + 240 * (HX - x0))) / 120   # 램프 끝을 지난 시각
                        te = max(0.0, st - se)
                        x = HX + 8 + (40 + pan * 0.8) * (1 - math.exp(-te * 0.9)) + 9 * te
                        y = FL + 4 + (100 * te * te if te < 0.5 else 25 + 14 * (te - 0.5))
                        out = True
                        ko = clamp((te - 0.3) / 0.5)
            if y > 350: continue
            bundle(d, x, y)
            # 낙하산 줄(와이어에 걸림)
            show_line = mode == "drop" or (line_t is not None and t >= line_t)
            if show_line and not out:
                lc = GOLD if hl == "line" else (200, 200, 190)
                d.line([x, y - 21, x - 6, TOPY + 8], fill=lc)
            if out: chute_at(d, x, y - 16, ko)
        if cut_t is None or t < cut_t:  # 묶은 끈
            sc = GOLD if hl == "strap" else STRAP
            d.line([xs[-1] + 12, FL - 18, xs[-1] + 12, FL], fill=sc, width=2)
            d.line([xs[0] - 10, FL - 9, xs[-1] + 12, FL - 9], fill=sc)
        elif t - cut_t < 0.5:  # 잘린 끈
            d.line([xs[-1] + 12, FL - 18, xs[-1] + 9, FL - 10], fill=STRAP, width=2)
            x, y = xs[-1] + 18, FL - 24
            d.line([x - 4, y - 4, x + 4, y + 4], fill=GOLD, width=2); d.line([x - 4, y + 4, x + 4, y - 4], fill=GOLD, width=2)
    if pan:
        im = im.crop((pan, 0, pan + W, H)); d = ImageDraw.Draw(im)
    frame(d, a)
    return im

def dropzone(t, a):
    """위에서 본 투하 지역(개략). args: mode=land|miss, ring_text(원 이름표), n, t0, gap, miss_text, top, foot"""
    im = ui.grad((86, 120, 64), (70, 100, 52)); d = ImageDraw.Draw(im)
    rnd = random.Random(3)
    for _ in range(90):
        x, y = rnd.randint(0, W), rnd.randint(95, 345); d.point((x, y), fill=(104, 140, 76))
    cx, cy, R = 135, 222, 62
    for i in range(36):
        if i % 2: continue
        a0 = i * 10; d.arc([cx - R, cy - R, cx + R, cy + R], a0, a0 + 10, fill=CREAM, width=2)
    d.line([cx - 6, cy, cx + 6, cy], fill=GOLD, width=2); d.line([cx, cy - 6, cx, cy + 6], fill=GOLD, width=2)
    if a.get("ring_text"): label(d, cx, cy + R + 6, a["ring_text"], CREAM)
    mode = a.get("mode", "land"); n = a.get("n", 12); t0 = a.get("t0", 0.6); gap = a.get("gap", 0.18)
    # 기체 그림자: 오른쪽→왼쪽
    sx = 300 - (t - t0 + 0.6) * 120
    d.polygon([(sx, cy - 4), (sx + 30, cy - 6), (sx + 30, cy + 6), (sx, cy + 4)], fill=(52, 70, 40))
    d.rectangle([sx + 10, cy - 26, sx + 18, cy + 26], fill=(52, 70, 40))
    rr = random.Random(11)
    for i in range(n):
        ang = rr.uniform(0, 6.28); dist = rr.uniform(4, R * 0.85)
        x, y = cx + math.cos(ang) * dist * 1.1, cy + math.sin(ang) * dist * 0.8
        if mode == "miss": x, y = x - 95, y
        ti = t0 + i * gap
        if t < ti: continue
        k = clamp((t - ti) / 0.8)
        r = 9 * (1 - k) + 4
        if True: d.ellipse([x - r, y - r, x + r, y + r], fill=CHUTE, outline=INK)
        d.rectangle([x - 3, y - 3, x + 3, y + 3], fill=BOX if mode != "miss" else RED, outline=INK)
    if mode == "miss" and a.get("miss_text") and t > t0 + 1.0:
        arrow(d, cx - 10, cy - R - 14, cx - 90, cy - R - 14, RED, 2, 5)
        label(d, cx - 40, cy - R - 32, a["miss_text"], RED)
    frame(d, a)
    return im

# ── 74편: 건빵 ──
KAN, KAN_D, KAN_L = (214, 170, 104), (160, 116, 62), (236, 200, 140)
STARS = [(250, 250, 244), (250, 170, 190), (250, 220, 110), (150, 210, 240), (180, 230, 150)]

def biscuit(d, cx, cy, w, h, holes=2, puff=0.0):
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=int(min(w, h) * 0.22), fill=KAN, outline=INK)
    d.rounded_rectangle([cx - w / 2 + 3, cy - h / 2 + 3, cx + w / 2 - 3, cy + h / 2 - 3], radius=int(min(w, h) * 0.18), outline=KAN_L)
    rnd = random.Random(int(cx + cy))
    for _ in range(int(w * h / 90)):
        x = rnd.uniform(cx - w / 2 + 5, cx + w / 2 - 5); y = rnd.uniform(cy - h / 2 + 5, cy + h / 2 - 5)
        d.point((x, y), fill=KAN_D)
    hs = max(2, w * 0.06)
    pos = {0: [], 1: [0], 2: [-0.22, 0.22]}.get(holes)
    if pos is None: pos = [(-0.36 + 0.72 * i / (holes - 1)) for i in range(holes)]
    for p in pos:
        x = cx + p * w; d.ellipse([x - hs, cy - hs, x + hs, cy + hs], fill=KAN_D, outline=INK)
    return [cx + p * w for p in pos], hs

def konpeito(d, x, y, r, c):
    pts = []
    for i in range(16):
        ang = i * math.pi / 8; rr = r * (1.0 if i % 2 == 0 else 0.78)
        pts.append((x + math.cos(ang) * rr, y + math.sin(ang) * rr))
    d.polygon(pts, fill=c, outline=INK)
    d.point((x - r * 0.3, y - r * 0.3), fill=(255, 255, 255))

def side_slice(d, cx, base, w, h, holes, k, t, steam):
    """건빵 옆 단면: k=굽기 진행 0~1, holes=0이면 가운데가 크게 부풂"""
    if holes == 0: dome = h * 1.2 * k
    elif holes >= 5: dome = -h * 0.25 * k
    else: dome = h * 0.25 * k
    top = base - h - h * 0.4 * k
    pts = [(cx - w / 2, base)]
    for i in range(21):
        u = i / 20; x = cx - w / 2 + u * w
        pts.append((x, top - dome * math.sin(u * math.pi)))
    pts.append((cx + w / 2, base))
    d.polygon(pts, fill=KAN, outline=INK)
    # 속 기포
    rnd = random.Random(int(cx))
    for _ in range(10):
        x = rnd.uniform(cx - w / 2 + 6, cx + w / 2 - 6); y = rnd.uniform(top + 4, base - 3)
        r = 1 + 2.5 * k * rnd.random() * (2.0 if holes == 0 else 1)
        d.ellipse([x - r, y - r, x + r, y + r], fill=KAN_L)
    # 구멍 = 위로 뚫린 틈 + 김
    if holes:
        xs = [cx - w * 0.22, cx + w * 0.22] if holes == 2 else [cx - w / 2 + w * (i + 0.5) / holes for i in range(holes)]
        for x in xs:
            u = (x - (cx - w / 2)) / w; yt = top - dome * math.sin(u * math.pi)
            d.rectangle([x - 1, yt, x + 1, yt + (base - yt) * 0.6], fill=KAN_D)
            if steam:
                for j in range(3):
                    ph = (t * 1.2 + j / 3) % 1
                    yy = yt - 4 - ph * 26; xx = x + math.sin(ph * 6 + j) * 3
                    d.ellipse([xx - 2, yy - 2, xx + 2, yy + 2], fill=(236, 236, 236))

def face(d, t, a):
    cx, cy = 135, 220
    d.ellipse([cx - 52, cy - 56, cx + 52, cy + 56], fill=(236, 196, 150), outline=INK)
    for ex in (-20, 20): d.rectangle([cx + ex - 3, cy - 20, cx + ex + 3, cy - 14], fill=INK)
    mode = a.get("mode")
    if mode == "dry":  # 목이 멤: 입 다물고 땀방울, 부스러기
        d.line([cx - 14, cy + 22, cx + 14, cy + 22], fill=INK, width=2)
        d.ellipse([cx + 40, cy - 30, cx + 46, cy - 22], fill=CYAN)
        rnd = random.Random(2)
        for _ in range(8): x = cx + rnd.randint(-20, 20); y = cy + 30 + rnd.randint(0, 10); d.rectangle([x, y, x + 2, y + 2], fill=KAN)
    else:  # 별사탕 굴리기 → 침
        d.ellipse([cx - 16, cy + 12, cx + 16, cy + 36], fill=(120, 40, 40), outline=INK)
        konpeito(d, cx + 4 * math.sin(t * 5), cy + 24, 6, STARS[1])
        drip_t = a.get("drip_t", 1.0)
        if t >= drip_t:
            for i in range(6):
                ph = ((t - drip_t) * 0.9 + i / 6) % 1
                x = cx + (-30 if i % 2 else 30) + math.sin(i) * 4; y = cy + 4 + ph * 26
                d.ellipse([x - 2, y - 3, x + 2, y + 3], fill=CYAN)
            if a.get("drip_text"): label(d, cx, cy + 64, a["drip_text"], CYAN)

def kanpan(t, a):
    """건빵(개략). mode=hole(큰 건빵 구멍 2개, hl_t 링)|bag(봉지에서 건빵·별사탕 쏟아짐, pour_t)|dry(수분 게이지, fill[t0,t1], value, gauge_text)|
    bake(오븐 속 옆 단면 부풂, bake[t0,t1], steam_t 구멍으로 김)|compare(구멍 0·2·많이 옆 단면, texts[3], t0)|
    face(mode2=dry 목 멤|candy 별사탕→침, drip_t, drip_text)|candy(별사탕 확대, sugar_t+sugar_text)|milk(그릇에 부순 건빵·우유, pour_t), top, foot"""
    m = a.get("mode", "hole")
    im = ui.bg_grid((44, 40, 30), (20, 18, 14), (58, 52, 38)); d = ImageDraw.Draw(im)
    if m == "hole":
        z = 1 + 0.08 * ease(clamp(t / 3))
        xs, hs = biscuit(d, 135, 220, 150 * z, 104 * z, 2)
        hl_t = a.get("hl_t")
        if hl_t is not None and t >= hl_t:
            for x in xs:
                r = hs + 6 + 3 * math.sin((t - hl_t) * 6)
                d.ellipse([x - r, 220 - r, x + r, 220 + r], outline=GOLD, width=2)
    elif m == "bag":
        pour_t = a.get("pour_t", 0.6); k = ease(clamp((t - pour_t) / 1.2))
        bx, by = 90, 170
        ang = -0.9 * k
        pts = [(-34, -46), (34, -46), (38, 46), (-38, 46)]
        rp = [(bx + x * math.cos(ang) - y * math.sin(ang), by + x * math.sin(ang) + y * math.cos(ang)) for x, y in pts]
        d.polygon(rp, fill=(110, 120, 74), outline=INK)
        lx, ly = bx, by
        ui.ktext(d, (lx - 12, ly - 6), "건빵", CREAM, FB11)
        d.rectangle([0, 300, W, 345], fill=(120, 92, 60)); d.line([0, 300, W, 300], fill=INK)
        rnd = random.Random(5)
        for i in range(22):
            ti = pour_t + 0.3 + i * 0.07
            if t < ti: continue
            kk = clamp((t - ti) / 0.6)
            ex = 150 + rnd.uniform(-40, 90); ey = 292 - rnd.uniform(0, 14)
            x = rp[1][0] + (ex - rp[1][0]) * kk; y = rp[1][1] + (ey - rp[1][1]) * kk * kk
            if i % 4 == 3: konpeito(d, x, y, 4, STARS[i % 5])
            else: biscuit(d, x, y, 18, 13, 2)
    elif m == "dry":
        biscuit(d, 80, 220, 96, 66, 2)
        f0, f1 = a.get("fill", [0.4, 2.0]); v = a.get("value", 6)
        k = ease(clamp((t - f0) / max(0.01, f1 - f0)))
        gx, gy0, gy1 = 190, 140, 300
        d.rectangle([gx - 16, gy0, gx + 16, gy1], fill=(30, 34, 40), outline=CREAM)
        hh = (gy1 - gy0) * (1 - 0.94 * k)
        d.rectangle([gx - 14, gy1 - hh, gx + 14, gy1 - 1], fill=CYAN)
        for i in range(1, 10): d.line([gx - 16, gy0 + i * 16, gx - 11, gy0 + i * 16], fill=CREAM)
        label(d, gx, gy0 - 18, a.get("gauge_text", "수분"), CYAN)
        if k >= 0.99: label(d, gx, gy1 + 6, f"{v}% 안팎", GOLD)
    elif m == "bake":
        d.rectangle([20, 130, 250, 320], fill=(40, 30, 26), outline=INK)
        for yy in (140, 310):
            for x in range(32, 240, 12):
                d.line([x, yy, x + 8, yy], fill=(255, 110 + 40 * int(t * 4 % 2), 50), width=2)
        b0, b1 = a.get("bake", [0.2, 3.0]); k = ease(clamp((t - b0) / max(0.01, b1 - b0)))
        st = a.get("steam_t"); holes = a.get("holes", 2)
        side_slice(d, 135, 270, 140, 30, holes, k, t, st is not None and t >= st)
        if a.get("gas_text") and k > 0.4: label(d, 135, 285, a["gas_text"], CREAM)
    elif m == "compare":
        texts = a.get("texts", ["구멍 없음", "구멍 2개", "구멍 많음"]); t0 = a.get("t0", 0.3)
        for i, hn in enumerate((0, 2, 7)):
            ti = t0 + i * 0.8
            if t < ti: continue
            k = ease(clamp((t - ti) / 1.0))
            cx = 48 + i * 87
            side_slice(d, cx, 250, 74, 18, hn, k, t, hn > 0)
            c = GOLD if hn == 2 else CREAM
            label(d, cx, 270, texts[i], c)
            sub = (a.get("subs") or [None, None, None])[i]
            if sub and k > 0.8: label(d, cx, 288, sub, c)
    elif m == "face":
        face(d, t, {"mode": a.get("mode2", "candy"), "drip_t": a.get("drip_t", 1.0), "drip_text": a.get("drip_text")})
    elif m == "candy":
        rnd = random.Random(9)
        if a.get("big"):  # 큰 별사탕 하나가 천천히 돎
            ang0 = t * 0.6; r = 54; pts = []
            for i in range(16):
                an = ang0 + i * math.pi / 8; rr = r * (1.0 if i % 2 == 0 else 0.8)
                pts.append((135 + math.cos(an) * rr, 205 + math.sin(an) * rr))
            d.polygon(pts, fill=STARS[2], outline=INK); d.ellipse([112, 182, 124, 194], fill=(255, 250, 220))
        for i in range(0 if a.get("big") else 9):
            x = 135 + (i % 3 - 1) * 54 + rnd.uniform(-6, 6); y = 200 + (i // 3 - 1) * 44 + rnd.uniform(-6, 6)
            konpeito(d, x, y, 17, STARS[i % 5])
        st = a.get("sugar_t")
        if st is not None and t >= st and a.get("sugar_text"):
            label(d, 135, 290, a["sugar_text"], GOLD)
    elif m == "milk":
        d.chord([55, 190, 215, 330], 0, 180, fill=(220, 220, 214), outline=INK)
        d.ellipse([55, 240, 215, 284], fill=(246, 244, 236), outline=INK)
        pour_t = a.get("pour_t", 0.5); rnd = random.Random(4)
        for i in range(26):
            ti = pour_t + i * 0.08
            if t < ti: continue
            kk = clamp((t - ti) / 0.5)
            ex = rnd.uniform(80, 190); ey = rnd.uniform(250, 272)
            x = ex; y = 120 + (ey - 120) * kk * kk
            s = rnd.randint(4, 7)
            d.polygon([(x - s, y), (x, y - s * 0.7), (x + s, y - 1), (x + 1, y + s * 0.6)], fill=KAN, outline=INK)
    frame(d, a)
    return im

def _k(f, doc): return (f, [], set(), doc)

KIT = {
    "holdcut":  _k(holdcut, "C-130 화물칸 옆 단면(개략, 앞=왼쪽). pan(카메라를 뒤로 px), mode=rig(line_t 낙하산 줄을 천장 와이어에 검)|drop(ramp_t 램프 열림, light_t 초록불, cut_t 끈 자름→화물이 미끄러져 나가 낙하산 펼침)|heavy(pull_t 끌어내는 낙하산이 큰 화물을 당겨냄), n, hl=line|ramp|light|strap, top, foot"),
    "dropzone": _k(dropzone, "위에서 본 투하 지역(개략): 점선 원+기체 그림자, 낙하산 화물이 차례로 내려앉음. mode=land|miss(원 밖으로 빗나감, miss_text), ring_text, n, t0, gap, top, foot"),
    "kanpan":   _k(kanpan, "건빵(개략). mode=hole(hl_t 구멍 2개 링)|bag(pour_t 봉지에서 건빵·별사탕)|dry(fill[t0,t1], value, gauge_text 수분 게이지)|bake(bake[t0,t1], steam_t, holes, gas_text 오븐 옆 단면)|compare(texts[3], subs[3], t0: 구멍 0·2·많이)|face(mode2=dry|candy, drip_t, drip_text)|candy(sugar_t, sugar_text, big 큰 별사탕 하나)|milk(pour_t), top, foot"),
}
