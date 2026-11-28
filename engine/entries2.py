"""진입 연출 7종 (터널 비행은 entry.py). 모든 함수: f(t, hero) -> PIL.Image (180x320)"""
import math, random
from PIL import Image, ImageDraw, ImageOps
import lib, anim, entry
from lib import text, tw, box, W, H
from anim import ease, eout, ein, clamp, tiles, dither, zoom, INK, CREAM, GOLD, WARN
from entry import lerpc, hero_virus, hero_rod, hero_cluster, approach_wound, speedlines

SKIN, SKIN_D = lib.SKIN, lib.SKIN_D

def noise1(n, seed=0):
    return random.Random(int(n) * 7919 + seed).random()

def tip(d, x, y, s, bg=CREAM, fg=INK):
    box(d, x, y, tw(s) + 10, 13, bg, fg); text(d, x + 5, y + 3, s, fg)

# ============ 1. 협곡 다이브 (상처) ============
CANYON_LAYERS = [(0, "EPIDERMIS", (236, 196, 160)), (260, "DERMIS", (232, 140, 140)),
                 (560, "FAT", (244, 206, 112)), (860, "MUSCLE", (196, 62, 70))]
def _layer_at(wy):
    cur = CANYON_LAYERS[0]
    for l in CANYON_LAYERS:
        if wy >= l[0]: cur = l
    return cur

def canyon(t, hero=hero_cluster):
    T_APP = 0.9
    if t < T_APP:
        p = t / T_APP
        im, (ex, ey) = approach_wound(t)
        im = zoom(im, 90 + (ex - 90) * ease(clamp(p * 1.5)), 150 + (ey - 150) * ease(clamp(p * 1.5)), 1 + 16 * ein(p))
        d = ImageDraw.Draw(im); hero(d, 30 + 60 * eout(p), 260 - 90 * eout(p), 6 + 4 * p)
        if p > 0.9: im = Image.blend(im, Image.new("RGB", (W, H), CREAM), (p - 0.9) * 8)
        return im
    lt = t - T_APP
    fall = 520 * lt + 180 * lt * lt          # 가속 낙하
    im = Image.new("RGB", (W, H), (60, 14, 22)); d = ImageDraw.Draw(im)
    sway = lambda wy: math.sin(wy / 90) * 14
    for layer, depthk, half, dark in ((0, 0.45, 26, 0.55), (1, 1.0, 58, 0.0)):  # 먼 벽 → 가까운 벽
        for y in range(0, H, 2):
            wy = fall * depthk + y
            j = int(wy // 6)
            jag = (noise1(j, layer) - 0.5) * 16 + (noise1(j // 3, layer + 9) - 0.5) * 10
            jag2 = (noise1(j, layer + 3) - 0.5) * 16 + (noise1(j // 3, layer + 5) - 0.5) * 10
            cx = 90 + sway(wy)
            c = lerpc(_layer_at(wy)[2], (60, 14, 22), dark)
            if int(wy) % 40 < 3: c = lerpc(c, INK, 0.2)
            d.rectangle([0, y, int(cx - half - jag), y + 1], fill=c)
            d.rectangle([int(cx + half + jag2), y, W, y + 1], fill=c)
            edge = lerpc(c, CREAM, 0.35)
            d.point((int(cx - half - jag), y), fill=edge); d.point((int(cx + half + jag2), y), fill=edge)
            if _layer_at(wy)[1] == "FAT" and layer == 1 and int(wy) % 14 == 0:
                d.ellipse([int(cx - half - jag) - 12, y - 3, int(cx - half - jag) - 4, y + 4], fill=(252, 226, 150))
    # 레이어 라벨 (경계가 화면을 지날 때)
    for start, name, col in CANYON_LAYERS[1:]:
        sy = start - fall
        if -10 < sy < H - 70: tip(d, 8, int(sy), name, col, INK)
    # 떨어지는 파편
    rnd = random.Random(int(lt * 20))
    for _ in range(12):
        x = rnd.randint(30, 150); y = rnd.randint(0, H); d.line([x, y, x, y + rnd.randint(4, 12)], fill=CREAM)
    hero(d, 90 + sway(fall + 200) + math.sin(lt * 8) * 3, 190, 10)
    if lt > 1.75:  # 혈액 바닥 착지
        q = clamp((lt - 1.75) / 0.35)
        fy = int(H - eout(q) * 90)
        d.rectangle([0, fy, W, H], fill=(170, 26, 40))
        for x in range(0, W, 9): d.ellipse([x, fy + 6 + (x % 5), x + 6, fy + 10 + (x % 5)], fill=(226, 70, 70))
        if q > 0.8:
            for k in range(8):
                a = math.pi + k * math.pi / 7; r = (q - 0.8) * 150
                d.rectangle([90 + int(math.cos(a) * r), fy + int(math.sin(a) * r * 0.6), 91 + int(math.cos(a) * r), fy + 1 + int(math.sin(a) * r * 0.6)], fill=(230, 80, 80))
    if lt < 0.1: im = Image.blend(im, Image.new("RGB", (W, H), CREAM), 0.8 * (1 - lt / 0.1))
    return im

# ============ 2. 지층 낙하 (단면 수직 하강) ============
STRATA = [("STRATUM CORNEUM", (240, 214, 170), 50), ("EPIDERMIS", (238, 176, 150), 90),
          ("DERMIS", (236, 150, 150), 160), ("SUBCUTIS", (246, 210, 120), 140), ("MUSCLE", (200, 70, 76), 200)]
def layer_drop(t, hero=hero_virus, target=3):
    total = sum(s[2] for s in STRATA[:target]) + 40
    p = clamp(t / 2.4)
    cam = -110 + (total + 110) * ease(p) - 40
    if p >= 1: cam += math.sin((t - 2.4) * 30) * 3 * max(0, 1 - (t - 2.4) * 4)  # 착지 흔들림
    im = Image.new("RGB", (W, H), (40, 46, 31)); d = ImageDraw.Draw(im)
    for y in range(0, H, 6): d.line([0, y, W, y], fill=(36, 42, 28))  # 공기층
    y0 = 0
    for i, (name, col, h) in enumerate(STRATA):
        top = int(y0 - cam); bot = int(y0 + h - cam)
        if bot > 0 and top < H:
            d.rectangle([0, top, W, bot], fill=col)
            rnd = random.Random(i)
            for _ in range(int(h * 0.7)):  # 질감
                x = rnd.randint(0, W); yy = top + rnd.randint(0, h)
                d.rectangle([x, yy, x + rnd.randint(2, 7), yy + 1], fill=lerpc(col, INK, 0.12))
            if name == "SUBCUTIS":
                for k in range(0, W, 22): d.ellipse([k, top + 20, k + 18, top + 40], fill=(252, 228, 150)); d.ellipse([k + 10, top + 60, k + 28, top + 80], fill=(252, 228, 150))
            if name == "MUSCLE":
                for k in range(top, bot, 8): d.line([0, k, W, k + 3], fill=(170, 50, 60))
            d.line([0, top, W, top], fill=lerpc(col, CREAM, 0.4))
            lx = int(8 - (1 - clamp((H - top) / 120)) * 160)  # 라벨 슬라이드 인
            if top > 70: tip(d, lx, top + 4, name, col)
        y0 += h
    # 깊이계 (좌측)
    box(d, 4, 66, 58, 14); text(d, 8, 70, "D %.1fMM" % max(0, cam / 120), GOLD)
    for k in range(-2, 3):  # 패럴랙스 파티클
        x = 20 + (k + 2) * 34; y = int((k * 97 - cam * 1.6) % H)
        d.rectangle([x, y, x + 1, y + 5], fill=CREAM)
    hy = 170 if p < 1 else 170
    hero(d, 92 + math.sin(t * 7) * 3, hy, 9)
    if p < 1: d.line([92, hy - 22, 92, hy - 12], fill=CREAM); d.line([84, hy - 26, 84, hy - 16], fill=CREAM); d.line([100, hy - 26, 100, hy - 16], fill=CREAM)
    return im

# ============ 3. 배율 줌 스택 ============
def _lvl_arm(d, t):
    tiles(d)
    d.rectangle([20, 150, 120, 190], fill=SKIN_D); d.rectangle([20, 152, 118, 188], fill=SKIN)  # 상완
    flex = 0.5 + 0.5 * math.sin(t * 6)
    d.ellipse([46, 136 - int(6 * flex), 104, 172], fill=SKIN)  # 이두 불룩
    d.polygon([(112, 150), (140, 90), (158, 96), (130, 160)], fill=SKIN)
    d.ellipse([136, 72, 162, 100], fill=SKIN_D)
    return (75, 150)
def _lvl_leg(d, t):  # 허벅지 측면 — 대퇴사두근(앞쪽) 타겟
    tiles(d)
    d.polygon([(40, 60), (100, 60), (112, 200), (104, 270), (70, 270), (56, 200)], fill=SKIN)  # 허벅지~무릎
    d.line([(100, 60), (112, 200), (104, 270)], fill=SKIN_D, width=2)
    pump = 0.5 + 0.5 * math.sin(t * 6)
    d.ellipse([86 - int(3 * pump), 90, 118 + int(3 * pump), 200], fill=SKIN)  # 앞쪽 불룩(대퇴사두)
    d.ellipse([80, 236, 106, 262], fill=SKIN_D)  # 무릎
    text(d, 120, 140, "QUAD", GOLD)
    return (100, 145)
def _lvl_muscle(d, t):
    d.rectangle([0, 0, W, H], fill=(236, 196, 170))
    d.ellipse([10, 90, 170, 230], fill=(150, 34, 46)); d.ellipse([14, 94, 166, 226], fill=(206, 66, 76))
    for k in range(20, 170, 7): d.line([k, 110, k + 10, 210], fill=(170, 44, 56))
    d.rectangle([0, 150, 12, 170], fill=(240, 232, 214)); d.rectangle([168, 150, W, 170], fill=(240, 232, 214))
    return (100, 160)
def _lvl_fascicle(d, t):
    d.rectangle([0, 0, W, H], fill=(120, 30, 40))
    rnd = random.Random(5)
    for _ in range(30):
        x, y, r = rnd.randint(10, 170), rnd.randint(70, 280), rnd.randint(10, 20)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(236, 210, 200)); d.ellipse([x - r + 2, y - r + 2, x + r - 2, y + r - 2], fill=(210, 72, 82))
        for _ in range(6):
            a, rr = rnd.uniform(0, 6.28), rnd.uniform(0, r - 4)
            d.ellipse([x + math.cos(a) * rr - 2, y + math.sin(a) * rr - 2, x + math.cos(a) * rr + 2, y + math.sin(a) * rr + 2], fill=(236, 120, 120))
    return (92, 170)
def _lvl_sarcomere(d, t):
    d.rectangle([0, 0, W, H], fill=(40, 20, 28))
    c = 0.5 + 0.5 * math.sin(t * 5)  # 수축
    for row in range(80, 300, 26):
        for zx in range(-40, W + 40, 70):
            zz = zx + int(c * 6)
            d.rectangle([zz, row - 10, zz + 2, row + 10], fill=CREAM)  # Z-disc
            d.rectangle([zz + 3, row - 5, zz + 30 - int(c * 6), row - 4], fill=(230, 120, 130))  # actin
            d.rectangle([zz + 3, row + 4, zz + 30 - int(c * 6), row + 5], fill=(230, 120, 130))
            d.rectangle([zz + 18 - int(c * 4), row - 2, zz + 50 + int(c * 4), row + 2], fill=(200, 60, 80))  # myosin
    return (90, 180)
MAG_LEVELS = [(_lvl_arm, "X1", "ARM"), (_lvl_muscle, "X10", "MUSCLE"), (_lvl_fascicle, "X100", "FIBER"), (_lvl_sarcomere, "X1000", "SARCOMERE")]
def mag_zoom(t, hero=None, region="arm"):
    seg = 0.8
    levels = list(MAG_LEVELS)
    if region == "leg": levels[0] = (_lvl_leg, "X1", "THIGH")
    i = min(3, int(t // seg)); lt = t - i * seg
    fn, mag, name = levels[i]
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); tx, ty = fn(d, t)
    if i < 3 and lt > 0.3:
        q = clamp((lt - 0.3) / 0.35)
        if q < 0.4:  # 타겟 박스 깜빡
            s = 14
            if int(lt * 16) % 2 == 0: d.rectangle([tx - s, ty - s, tx + s, ty + s], outline=GOLD, width=2)
        else:
            im = zoom(im, tx, ty, 1 + 10 * ein((q - 0.4) / 0.6))
            if q > 0.9:
                nxt = Image.new("RGB", (W, H)); levels[i + 1][0](ImageDraw.Draw(nxt), t)
                im = dither(im, nxt, (q - 0.9) * 10)
    d = ImageDraw.Draw(im)
    box(d, 4, 66, 80, 26, INK, GOLD); text(d, 10, 70, "MAG", CREAM); text(d, 34, 70, mag, GOLD, 1)
    text(d, 10, 81, name, CREAM)
    if lt < 0.12: im = Image.blend(im, Image.new("RGB", (W, H), CREAM), 0.6 * (1 - lt / 0.12))
    return im

# ============ 4. 스캔 투시 (발목) ============
def _leg(d, inside):
    if not inside:
        d.polygon([(70, 40), (110, 40), (112, 210), (150, 250), (152, 272), (60, 272), (64, 230), (70, 210)], fill=SKIN)
        d.line([(110, 40), (112, 210), (150, 250)], fill=SKIN_D, width=2)
    else:
        d.polygon([(70, 40), (110, 40), (112, 210), (150, 250), (152, 272), (60, 272), (64, 230), (70, 210)], fill=(80, 40, 46))
        d.polygon([(72, 60), (96, 60), (98, 200), (74, 200)], fill=(196, 62, 70))      # 근육
        for k in range(64, 200, 6): d.line([74, k, 96, k + 2], fill=(170, 50, 60))
        d.rectangle([98, 40, 106, 214], fill=(240, 230, 204)); d.rectangle([80, 200, 104, 222], fill=(240, 230, 204))  # 뼈
        d.polygon([(70, 228), (140, 248), (144, 262), (66, 258)], fill=(240, 230, 204))
        d.line([(104, 214), (124, 238)], fill=(210, 220, 230), width=3)  # 인대
        d.line([(76, 214), (70, 236)], fill=(210, 220, 230), width=3)
def scan(t, hero=None, hotspot=(114, 226), hot_label="LIGAMENT", label=True):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); tiles(d); _leg(d, False)
    inner = Image.new("RGB", (W, H)); di = ImageDraw.Draw(inner); tiles(di)
    for y in range(0, H, 2): di.line([0, y, W, y], fill=(52, 62, 40))
    _leg(di, True)
    p = clamp(t / 1.6); sy = int(40 + 240 * ease(p))
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rectangle([0, 0, W, sy], fill=255)
    im.paste(inner, (0, 0), m); d = ImageDraw.Draw(im)
    if p < 1:
        for k, a in ((0, CREAM), (1, GOLD), (2, lerpc(GOLD, INK, 0.4))):
            d.line([0, sy - k, W, sy - k], fill=a)
        for x in range(0, W, 12): d.point((x + int(t * 60) % 12, sy - 4), fill=GOLD)
    if label: box(d, 4, 66, 84, 14); text(d, 8, 70, "SCAN %d%%" % int(p * 100), GOLD)
    if p >= 1:
        hx, hy = hotspot
        if int(t * 8) % 2 == 0: d.ellipse([hx - 9, hy - 9, hx + 9, hy + 9], outline=WARN, width=2)
        tip(d, hx - 70, hy - 28, hot_label, WARN, CREAM)
    return im

# ============ 5. 충격 컷인 (부상 순간) ============
def _step(d, ph):
    tiles(d)
    d.rectangle([0, 270, W, H], fill=(84, 92, 58))
    roll = clamp(ph) * 0.6
    ax, ay = 100, 240
    d.polygon([(80, 60), (112, 60), (ax + 6, ay), (ax - 14, ay)], fill=SKIN)  # 정강이
    fx = [(ax - 14, ay), (ax + 6, ay), (ax + 50, ay + 24 + int(roll * 30)), (ax - 10, ay + 30 - int(roll * 10))]
    d.polygon(fx, fill=(60, 70, 50))  # 신발
    d.line(fx + [fx[0]], fill=INK)
    return (ax - 2, ay + 8)
def impact(t, hero=None):
    T_FREEZE = 0.7
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    if t < T_FREEZE:
        ph = (t / T_FREEZE) ** 2
        _step(d, ph)
        if t > 0.45: speedlines(d, t, 10)
        return im
    lt = t - T_FREEZE
    pt = _step(d, 1)
    gray = ImageOps.grayscale(im).convert("RGB")
    gray = Image.blend(gray, Image.new("RGB", (W, H), (40, 30, 30)), 0.35)
    d = ImageDraw.Draw(gray)
    for k in range(24):  # 방사 집중선
        a = k * math.pi / 12
        d.line([pt[0] + math.cos(a) * 30, pt[1] + math.sin(a) * 30, pt[0] + math.cos(a) * 220, pt[1] + math.sin(a) * 220], fill=CREAM if k % 2 else (160, 150, 150))
    # 컷인 원 (확대)
    r = int(eout(clamp(lt / 0.25)) * 52)
    if r > 2:
        cut = zoom(im, pt[0], pt[1], 4)
        cd = ImageDraw.Draw(cut)
        for k in range(5):  # 균열
            a = -1.2 + k * 0.5
            cd.line([90, 150, 90 + math.cos(a) * 40, 150 + math.sin(a) * 40], fill=WARN, width=2)
        cut = cut.crop((90 - r, 150 - r, 90 + r, 150 + r))
        m = Image.new("L", (2 * r, 2 * r), 0); ImageDraw.Draw(m).ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=255)
        cx, cy = 92, 140
        d.ellipse([cx - r - 3, cy - r - 3, cx + r + 3, cy + r + 3], fill=CREAM)
        gray.paste(cut, (cx - r, cy - r), m)
    if lt > 0.15:
        sc = 2 if int(lt * 12) % 4 else 3
        s = "CRITICAL!"
        text(d, 90 - tw(s, sc) // 2, 70, s, WARN, sc, INK)
    if lt < 0.08: gray = Image.blend(gray, Image.new("RGB", (W, H), WARN), 0.7)
    if lt > 1.0:  # 원이 화면을 덮으며 안으로
        q = clamp((lt - 1.0) / 0.4); rr = int(52 + q * 260)
        full = zoom(im, pt[0], pt[1], 4 + q * 6)
        m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse([92 - rr, 140 - rr, 92 + rr, 140 + rr], fill=255)
        gray.paste(full, (0, 0), m)
    return gray

# ============ 6. 몸 지도 이동 (영양제/음식) ============
ORGANS = {"BRAIN": (90, 46, 18, (214, 160, 190)), "LUNG": (90, 112, 26, (236, 150, 160)),
          "HEART": (98, 118, 9, (210, 50, 60)), "LIVER": (76, 148, 15, (150, 60, 50)),
          "STOMACH": (104, 152, 12, (226, 170, 120)), "GUT": (90, 186, 22, (236, 186, 150)),
          "MUSCLE": (60, 250, 12, (200, 70, 76))}
ROUTE_PTS = [(90, 64), (90, 100), (104, 150), (92, 182), (84, 196), (98, 120), (64, 160), (60, 250)]
def _body_map(d):
    tiles(d)
    d.ellipse([66, 20, 114, 72], fill=(232, 220, 188))
    d.rounded_rectangle([50, 76, 130, 214], radius=18, fill=(232, 220, 188))
    d.rectangle([54, 210, 82, 300], fill=(232, 220, 188)); d.rectangle([98, 210, 126, 300], fill=(232, 220, 188))
    d.rectangle([30, 84, 48, 190], fill=(232, 220, 188)); d.rectangle([132, 84, 150, 190], fill=(232, 220, 188))
    for k, (x, y, r, c) in ORGANS.items():
        if k == "MUSCLE": d.rectangle([x - 6, y - 30, x + 6, y + 30], fill=c)
        else: d.ellipse([x - r, y - r, x + r, y + r], fill=c)
    for x in range(0, W, 12):  # 지도 격자
        for y in range(0, H, 12): d.point((x, y), fill=(140, 150, 104))
def body_map(t, hero=None, item_color=(250, 200, 80), dest="MUSCLE"):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); _body_map(d)
    p = clamp(t / 2.6)
    segs = len(ROUTE_PTS) - 1; f = ease(p) * segs; i = min(segs - 1, int(f)); q = f - i
    x = ROUTE_PTS[i][0] + (ROUTE_PTS[i + 1][0] - ROUTE_PTS[i][0]) * q
    y = ROUTE_PTS[i][1] + (ROUTE_PTS[i + 1][1] - ROUTE_PTS[i][1]) * q
    trail = ROUTE_PTS[:i + 1] + [(x, y)]
    for k in range(len(trail) - 1):  # 점선 경로
        (x0, y0), (x1, y1) = trail[k], trail[k + 1]
        n = int(math.hypot(x1 - x0, y1 - y0) / 3)
        for s in range(0, n, 2): d.point((int(x0 + (x1 - x0) * s / max(1, n)), int(y0 + (y1 - y0) * s / max(1, n))), fill=WARN)
    names = ["MOUTH", "STOMACH", "STOMACH", "GUT", "GUT", "BLOOD", "BLOOD", dest]
    zo = ease(clamp((t - 2.6) / 0.5)); z = 1.9 - 0.9 * zo
    cxz = x + (90 - x) * zo; cyz = y + (160 - y) * zo
    cxz = min(max(cxz, W / z / 2), W - W / z / 2); cyz = min(max(cyz, H / z / 2), H - H / z / 2)
    im = zoom(im, cxz, cyz, z)
    d = ImageDraw.Draw(im)
    px = int((x - (cxz - W / z / 2)) * z); py = int((y - (cyz - H / z / 2)) * z)
    d.rounded_rectangle([px - 8, py - 4, px + 8, py + 4], radius=4, fill=item_color); d.rectangle([px, py - 4, px + 8, py + 4], fill=CREAM)
    box(d, 4, 66, 96, 14); text(d, 8, 70, "> " + names[i + 1], GOLD)
    if p >= 1:
        r = int((t - 2.6) * 60) % 30
        d.ellipse([px - r, py - r, px + r, py + r], outline=GOLD)
        tip(d, 30, 90, "ARRIVED: " + dest, GOLD, INK)
    return im

# ============ 7. 뇌파 레일 (수면) ============
STAGES = [("AWAKE", 0.0, 12, 3), ("N1", 0.8, 7, 6), ("N2", 1.4, 5, 9), ("N3 DEEP", 2.0, 2.2, 22)]
def eeg_rail(t, hero=None):
    im = Image.new("RGB", (W, H), (22, 24, 40)); d = ImageDraw.Draw(im)
    rnd = random.Random(2)
    for _ in range(40):  # 별 패럴랙스
        x = (rnd.randint(0, W) - t * rnd.choice([6, 14])) % W; y = rnd.randint(64, 300)
        d.point((int(x), y), fill=(120, 130, 170) if rnd.random() < 0.7 else CREAM)
    if t < 0.6:  # 눈 감기
        q = t / 0.6
        d.ellipse([50, 120, 130, 200], fill=SKIN)
        lid = int(q * 10)
        for ex in (72, 104):
            d.ellipse([ex - 6, 150, ex + 6, 160], fill=CREAM); d.rectangle([ex - 2, 152, ex + 2, 158], fill=INK)
            d.rectangle([ex - 7, 149, ex + 7, 149 + lid], fill=SKIN_D)
        if q > 0.7: im = Image.blend(im, Image.new("RGB", (W, H), INK), (q - 0.7) / 0.3)
        return im
    lt = t - 0.6
    st = [s for s in STAGES if lt >= s[1]][-1]
    nxt = STAGES[min(len(STAGES) - 1, STAGES.index(st) + 1)]
    blend = clamp((lt - nxt[1] + 0.3) / 0.3) if nxt != st else 0
    freq = st[2] + (nxt[2] - st[2]) * blend; amp = st[3] + (nxt[3] - st[3]) * blend
    scroll = lt * 90
    def wy(x): return 190 + math.sin((x + scroll) / 180 * freq * 2) * amp + math.sin((x + scroll) * 0.21) * amp * 0.25
    pts = [(x, wy(x)) for x in range(0, W + 2, 2)]
    d.line(pts, fill=(80, 90, 140), width=5); d.line(pts, fill=CREAM, width=1)
    for x in range(0, W, 14): d.line([x - (scroll % 14), wy(x) + 3, x - (scroll % 14), wy(x) + 8], fill=(80, 90, 140))  # 레일 침목
    hx = 56; hy = wy(hx)
    d.ellipse([hx - 7, hy - 14, hx + 7, hy], fill=SKIN); d.rectangle([hx - 7, hy - 16, hx + 7, hy - 10], fill=lib.HAIR)
    d.line([hx - 4, hy - 7, hx - 1, hy - 7], fill=INK); d.line([hx + 1, hy - 7, hx + 4, hy - 7], fill=INK)
    for k in range(3):  # Zzz
        zy = int(hy - 24 - ((lt * 20 + k * 10) % 30)); text(d, hx + 10 + k * 4, zy, "Z", (160, 170, 220))
    box(d, 4, 66, tw(st[0]) + 12, 14); text(d, 10, 70, st[0], GOLD)
    if blend > 0 and int(lt * 10) % 2 == 0: tip(d, 100, 100, nxt[0], GOLD)
    if lt < 0.25: im = Image.blend(im, Image.new("RGB", (W, H), INK), 1 - lt / 0.25)
    return im

ENTRY_FUNCS = {"canyon": (canyon, 3.2), "layer_drop": (layer_drop, 3.0), "mag_zoom": (mag_zoom, 3.2),
               "scan": (scan, 2.8), "impact": (impact, 2.2), "body_map": (body_map, 3.3), "eeg_rail": (eeg_rail, 3.6)}
