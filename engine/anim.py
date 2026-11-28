import math, random, subprocess, os, sys
import numpy as np
from PIL import Image, ImageDraw
import lib
from lib import text, tw, box, minibar, spark, macro, neut, tcell, W, H, S

FPS = 30
OUTDIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out")
# ---------- olive / military palette ----------
lib.UIBG = (34, 38, 26)
INK = lib.INK; CREAM = lib.CREAM; GOLD = lib.GOLD
HPR = lib.HPR
lib.VIR = (222, 84, 146); lib.VIR_D = (150, 40, 96); lib.VIR_S = (255, 170, 210)
OL1, OL2, OL3 = (110, 120, 76), (101, 111, 69), (128, 138, 90)
AIR1, AIR2, AIRD = (40, 46, 31), (36, 42, 28), (72, 82, 55)
WARN = (226, 62, 54)
SKIN, SKIN_D, HAIR, SHIRT, SHIRT_D = lib.SKIN, lib.SKIN_D, lib.HAIR, lib.SHIRT, lib.SHIRT_D

def ease(p): return p * p * (3 - 2 * p)
def eout(p): return 1 - (1 - p) ** 3
def ein(p): return p ** 3
def clamp(x, a=0, b=1): return max(a, min(b, x))

def tiles(d, ox=0):
    for ty in range(0, H, 12):
        for tx in range(-12, W + 12, 12):
            x = tx + ox % 12
            c = OL1 if ((tx // 12) + ty // 12) % 2 else OL2
            d.rectangle([x, ty, x + 11, ty + 11], fill=c)
            d.point((x + 2, ty + 2), fill=OL3)

def tissue(d, infected=(), inf_flash=0, y_m=118):
    for y in range(0, y_m):
        d.line([0, y, W, y], fill=AIR1 if (y // 6) % 2 else AIR2)
    rnd = random.Random(3)
    for _ in range(30):
        d.point((rnd.randint(0, W), rnd.randint(0, y_m)), fill=AIRD)
    d.rectangle([0, y_m, W, y_m + 12], fill=(214, 222, 150))
    for x in range(0, W, 5):
        d.point((x + (x // 5) % 3, y_m + 4 + (x // 7) % 5), fill=(236, 240, 190))
    yc = y_m + 13
    for x in range(0, W, 18):
        for k in range(1, 17, 3):
            d.line([x + k, yc, x + k + (1 if (k // 3) % 2 else -1), yc + 5], fill=(226, 160, 150))
    yc += 6
    for i, x in enumerate(range(0, W, 18)):
        inf = i in infected
        body = (206, 150, 196) if inf else (246, 196, 176)
        if inf and inf_flash > 0: body = CREAM
        d.rectangle([x, yc, x + 17, yc + 34], fill=(200, 124, 112))
        d.rectangle([x + 1, yc + 1, x + 16, yc + 33], fill=body)
        d.ellipse([x + 5, yc + 20, x + 12, yc + 28], fill=(150, 72, 96))
        if inf:
            for vx, vy in [(x + 6, yc + 8), (x + 12, yc + 12), (x + 9, yc + 4)]:
                lib.virus(d, vx, vy, 2, False)
    yb = yc + 35
    d.rectangle([0, yb, W, yb + 1], fill=(170, 90, 100))
    d.rectangle([0, yb + 2, W, H], fill=(236, 160, 160))
    for y in range(yb + 8, H, 10):
        for x in range(-10, W, 26):
            d.arc([x, y, x + 26, y + 8], 200, 340, fill=(246, 186, 180))
    cy = yb + 40
    d.rectangle([0, cy, W, cy + 16], fill=(150, 30, 50))
    d.rectangle([0, cy + 2, W, cy + 14], fill=(196, 48, 62))
    return yc, yb, cy

def rbc(d, cy, t):
    for x in range(4, W + 14, 14):
        xx = (x + int(t * 40)) % (W + 14) - 7
        d.ellipse([xx, cy + 5, xx + 7, cy + 10], fill=(230, 80, 80))

def player(d, cx, cy, mode):
    d.rectangle([cx - 42, cy + 52, cx + 42, cy + 130], fill=SHIRT_D)
    d.rectangle([cx - 40, cy + 54, cx + 40, cy + 130], fill=SHIRT)
    d.rectangle([cx - 12, cy + 52, cx + 12, cy + 60], fill=SKIN_D)
    d.rectangle([cx - 10, cy + 40, cx + 10, cy + 54], fill=SKIN_D)
    d.ellipse([cx - 32, cy - 34, cx + 32, cy + 46], fill=SKIN_D)
    d.ellipse([cx - 32, cy - 34, cx + 28, cy + 44], fill=SKIN)
    d.ellipse([cx - 34, cy - 40, cx + 34, cy + 4], fill=HAIR)
    d.rectangle([cx - 34, cy - 8, cx + 34, cy + 4], fill=SKIN)
    d.rectangle([cx - 34, cy - 10, cx - 26, cy + 12], fill=HAIR)
    d.rectangle([cx + 26, cy - 10, cx + 34, cy + 12], fill=HAIR)
    d.rectangle([cx - 26, cy - 12, cx + 26, cy - 4], fill=HAIR)
    blush = (236, 140, 130)
    if mode == 'ah':   # 재채기 직전
        d.line([cx - 18, cy + 11, cx - 12, cy + 11], fill=INK); d.line([cx + 12, cy + 11, cx + 18, cy + 11], fill=INK)
        d.line([cx - 18, cy + 6, cx - 12, cy + 8], fill=INK); d.line([cx + 18, cy + 6, cx + 12, cy + 8], fill=INK)
        d.ellipse([cx - 5, cy + 14, cx + 5, cy + 24], fill=(226, 96, 96))
        d.ellipse([cx - 3, cy + 29, cx + 3, cy + 34], fill=(120, 40, 50))
        d.rectangle([cx - 26, cy + 18, cx - 20, cy + 21], fill=blush); d.rectangle([cx + 20, cy + 18, cx + 26, cy + 21], fill=blush)
    elif mode == 'sneeze':
        d.line([cx - 18, cy + 8, cx - 12, cy + 11], fill=INK); d.line([cx - 18, cy + 14, cx - 12, cy + 11], fill=INK)
        d.line([cx + 18, cy + 8, cx + 12, cy + 11], fill=INK); d.line([cx + 18, cy + 14, cx + 12, cy + 11], fill=INK)
        d.ellipse([cx - 5, cy + 14, cx + 5, cy + 24], fill=(226, 96, 96))
        d.ellipse([cx - 7, cy + 27, cx + 7, cy + 37], fill=(120, 40, 50))
        d.rectangle([cx - 26, cy + 18, cx - 20, cy + 21], fill=blush); d.rectangle([cx + 20, cy + 18, cx + 26, cy + 21], fill=blush)
    else:              # 회복
        d.rectangle([cx - 16, cy + 8, cx - 12, cy + 13], fill=INK); d.rectangle([cx + 12, cy + 8, cx + 16, cy + 13], fill=INK)
        d.point((cx - 15, cy + 9), fill=CREAM); d.point((cx + 13, cy + 9), fill=CREAM)
        d.ellipse([cx - 4, cy + 16, cx + 4, cy + 23], fill=SKIN_D)
        d.arc([cx - 9, cy + 22, cx + 9, cy + 34], 20, 160, fill=INK, width=2)
        d.rectangle([cx - 24, cy + 20, cx - 19, cy + 22], fill=(240, 160, 150)); d.rectangle([cx + 19, cy + 20, cx + 24, cy + 22], fill=(240, 160, 150))

def popnum(d, x, y, s, c, age, k=2):
    if age < 0 or age > 0.9: return
    yy = y - int(eout(clamp(age / 0.5)) * 10)
    if age < 0.75 or int(age * 30) % 2: text(d, x, yy, s, c, k, INK)

# ---------- overlays (HUD / time / log) ----------
def hud(d, hp, status, hp_flash=False, st_flash=False):
    box(d, 4, 4, 118, 40)
    text(d, 9, 8, "P1", GOLD); text(d, 24, 8, "BODY", CREAM)
    text(d, 9, 19, "HP", CREAM)
    col = lib.HPG if hp > 60 else lib.HPY if hp > 30 else HPR
    if hp_flash: col = CREAM
    for i in range(10):
        f = col if i < round(hp / 10) else (64, 68, 50)
        d.rectangle([24 + i * 7, 20, 24 + i * 7 + 5, 25], fill=f)
    text(d, 96, 19, str(int(round(hp))), CREAM)
    x = 9
    for icon, label in status:
        d.rectangle([x, 31, x + 8, 39], fill=(64, 68, 50))
        icon(d, x + 1, 32)
        text(d, x + 11, 32, label, GOLD if st_flash else CREAM)
        x += 11 + tw(label) + 6

def timeb(d, label, spin=0.0):
    w = tw(label) + 20; box(d, 4, 48, w, 14, CREAM, INK)
    d.ellipse([8, 51, 15, 58], fill=INK); d.ellipse([9, 52, 14, 57], fill=CREAM)
    a = spin * 2 * math.pi
    d.line([11, 54, 11 + round(math.sin(a) * 2), 54 - round(math.cos(a) * 2)], fill=INK)
    text(d, 19, 52, label, INK)
    d.polygon([(10, 61), (15, 61), (10, 65)], fill=INK)

def logbox(d, l1, l2, t, speed=28):
    box(d, 4, 206, 150, 32)
    n = int(t * speed)
    text(d, 9, 211, l1[:n], CREAM)
    text(d, 9, 223, l2[:max(0, n - len(l1))], GOLD)
    if n > len(l1) + len(l2) and int(t * 3) % 2 == 0:
        d.polygon([(146, 231), (150, 231), (148, 234)], fill=CREAM)

# ---------- scenes (return image without overlays) ----------
VIR_PATHS = [(-20, 60, 30, 104), (-30, 120, 44, 88), (-10, 220, 18, 140), (-40, 90, 60, 120),
             (-25, 170, 34, 160), (-50, 140, 24, 80), (-35, 200, 50, 146), (-60, 110, 38, 126)]

def scene0(t, panel=True):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); tiles(d)
    mode = 'ah' if t < 1.7 else 'sneeze'
    lean = -3 if 1.1 < t < 1.7 else (2 if 1.7 <= t < 1.9 else 0)
    player(d, 96, 122 + lean, mode)
    # viruses swarm in
    for i, (sx, sy, ex, ey) in enumerate(VIR_PATHS):
        p = eout(clamp((t - 0.1 - i * 0.08) / 0.7))
        x = sx + (ex - sx) * p; y = sy + (ey - sy) * p + math.sin(t * 6 + i) * 2
        lib.virus(d, int(x), int(y), 5 if i < 3 else 4, True)
    # sneeze burst
    if t >= 1.7:
        rnd = random.Random(1); age = t - 1.7
        for _ in range(60):
            a = rnd.uniform(math.pi * 0.75, math.pi * 1.25); sp = rnd.uniform(40, 120)
            x = 90 + math.cos(a) * sp * age; y = 155 + math.sin(a) * sp * age
            d.point((int(x), int(y)), fill=(236, 244, 250))
        popnum(d, 104, 72, "-15", HPR, age)
    # WARNING banner (flashing stripes)
    bx = int((1 - eout(clamp(t / 0.25))) * -180)
    if t < 1.7 or int(t * 10) % 2 == 0:
        d.rectangle([bx, 66, bx + W, 80], fill=WARN)
        off = int(t * 30) % 8
        for x in range(-16, W + 16, 8):
            d.polygon([(bx + x + off, 66), (bx + x + off + 4, 66), (bx + x + off, 70), (bx + x + off - 4, 70)], fill=INK)
            d.polygon([(bx + x + off, 76), (bx + x + off + 4, 76), (bx + x + off, 80), (bx + x + off - 4, 80)], fill=INK)
        d.rectangle([bx + 30, 70, bx + 124, 76], fill=WARN)
        text(d, bx + 34, 70 - 0, "ENEMY RAID!", CREAM) if False else None
        text(d, bx + 40, 70, "ENEMY RAID", CREAM)
    # hook panel
    if panel and t > 0.25:
        sc = eout(clamp((t - 0.25) / 0.2))
        off = int((1 - sc) * 20)
        box(d, 4, 184 + off, 150, 56, (60, 20, 22), WARN)
        y0 = 189 + off
        text(d, 12, y0, "CAN P1", CREAM)
        if t < 1.7 or int(t * 10) % 2 == 0: text(d, 12, y0 + 10, "SURVIVE", GOLD, 2, INK)
        text(d, 12, y0 + 27, "7 DAYS?", GOLD, 2, INK)
        text(d, 100, y0 + 33, "X12", lib.VIR_S)
    if t < 0.15:  # red flash
        im = Image.blend(im, Image.new("RGB", (W, H), WARN), 0.5 * (1 - t / 0.15))
    if 1.7 <= t < 1.95:  # shake
        rnd = random.Random(int(t * 100))
        im = im.transform(im.size, Image.AFFINE, (1, 0, rnd.randint(-3, 3), 0, 1, rnd.randint(-3, 3)), fillcolor=OL2)
    return im

S1_V = [(30, 60), (62, 70), (100, 50), (130, 74), (84, 40)]
def scene1(t):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    infected = ()
    if t > 1.1: infected = (4,)
    if t > 1.5: infected = (4, 6)
    fl = 1 if (1.1 < t < 1.2 or 1.5 < t < 1.6) else 0
    yc, yb, cy = tissue(d, infected, fl)
    rbc(d, cy, t)
    for i, (x, y0) in enumerate(S1_V):
        target = 112 if i in (1, 3) else 100 + i * 2
        y = y0 + (target - y0) * eout(clamp(t / 1.0))
        if i == 1 and t > 1.0: continue  # entered cell
        if i == 3 and t > 1.4: continue
        lib.virus(d, x + int(math.sin(t * 5 + i) * 2), int(y), 5, True)
    # copies spilling out
    if t > 2.0:
        p = clamp((t - 2.0) / 0.8)
        for k in range(8):
            sx = 72 + (k % 2) * 36 + 9; ang = -math.pi / 2 + (k - 4) * 0.25
            lib.virus(d, int(sx + math.cos(ang) * 30 * p), int(150 + math.sin(ang) * 50 * p), 3, False)
        popnum(d, 100, 88, "+40", lib.VIR_S, t - 2.0, 1)
    # tooltip
    if t > 0.5:
        bounce = int(math.sin(clamp((t - 0.5) / 0.25) * math.pi) * -4)
        box(d, 90, 68 + bounce, 46, 14, CREAM, INK); text(d, 95, 72 + bounce, "INVADE", INK)
        d.polygon([(110, 81 + bounce), (116, 81 + bounce), (113, 85 + bounce)], fill=INK)
    return im

S2_V = [(40, 96), (92, 92), (130, 104), (66, 82)]
def scene2(t):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    infected = (4, 6) if t < 2.6 else ((6,) if t < 3.0 else ())
    yc, yb, cy = tissue(d, infected)
    rbc(d, cy, t)
    units = [(macro, 48, 182, 0.0), (neut, 104, 176, 0.15), (tcell, 132, 190, 0.3)]
    for fn, x, y, dl in units:
        p = eout(clamp((t - dl) / 0.6))
        yy = int(cy + 8 + (y - cy - 8) * p)
        if p > 0: fn(d, x, yy)
    # viruses with HP draining & popping
    for i, (x, y) in enumerate(S2_V):
        die = 1.8 + i * 0.35
        hp = clamp(1 - (t - 0.9) / (die - 0.9)) if t > 0.9 else 1
        bob = int(math.sin(t * 5 + i) * 2)
        if t < die:
            lib.virus(d, x, y + bob, 5, True, hp)
            if t > 0.9 and int(t * 8 + i) % 3 == 0: spark(d, x + 2, y + 10)
        elif t < die + 0.35:
            age = t - die; rnd = random.Random(i)
            for _ in range(14):
                a = rnd.uniform(0, 6.28); r = age * 60
                d.rectangle([x + int(math.cos(a) * r), y + int(math.sin(a) * r)] * 1 + [x + int(math.cos(a) * r) + 1, y + int(math.sin(a) * r) + 1], fill=lib.VIR_S)
            popnum(d, x - 6, y - 14, "KO", GOLD, age, 1)
    for i, (x, y) in enumerate(S2_V):
        popnum(d, x + 6, y - 10, "-12", GOLD, t - (1.0 + i * 0.2), 1)
    # leukocyte trails
    for x in (104, 132):
        for y in range(yb + 4, cy, 3):
            if t > 0.1: d.point((x, y), fill=CREAM)
    if t > 1.2:  # fever pulse
        a = 0.10 + 0.06 * math.sin(t * 8)
        im = Image.blend(im, Image.new("RGB", (W, H), (240, 90, 40)), a)
    return im

def scene3(t):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); tiles(d)
    player(d, 90, 150, 'well')
    rnd = random.Random(7)
    for k in range(40):  # confetti
        x = rnd.randint(0, 158); sp = rnd.uniform(40, 90); c = rnd.choice([GOLD, CREAM, lib.TC, WARN])
        y = -10 + sp * t + math.sin(t * 4 + k) * 3 - rnd.randint(0, 60)
        if 0 < y < 250: d.rectangle([x, int(y), x + 1, int(y) + 1], fill=c)
    p = clamp(t / 0.45)
    by = int(-30 + (66 + 30) * eout(p)) + (int(math.sin(clamp((t - 0.45) / 0.2) * math.pi) * -4) if t > 0.45 else 0)
    box(d, 24, by, 124, 24, GOLD, INK); text(d, 34, by + 5, "CLEARED!", INK, 2)
    if t > 0.6:
        cx = int(-120 + 150 * eout(clamp((t - 0.6) / 0.35)))
        box(d, cx, 94, 112, 22, CREAM, INK)
        d.ellipse([cx + 7, 99, cx + 19, 111], fill=lib.TC_D); d.ellipse([cx + 8, 99, cx + 18, 109], fill=lib.TC)
        text(d, cx + 11, 101, "M", CREAM)
        text(d, cx + 24, 97, "+1 MEMORY", INK); text(d, cx + 24, 106, "CELL GET", SHIRT_D)
    return im

# ---------- transitions ----------
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0
BMASK = np.tile(BAYER, (H // 4, W // 4))

def dither(a, b, q):
    A = np.asarray(a); B = np.asarray(b)
    m = (BMASK < q)[..., None]
    return Image.fromarray(np.where(m, B, A).astype(np.uint8))

def zoom(img, cx, cy, z):
    w, h = W / z, H / z
    x0 = cx - w / 2; y0 = cy - h / 2
    return img.transform((W, H), Image.EXTENT, (x0, y0, x0 + w, y0 + h), Image.NEAREST)

def t_zoom(a, b, p):  # dive into the nose
    if p < 0.6:
        z = 1 + 9 * ein(p / 0.6)
        return zoom(a, 96, 141, z)
    za = zoom(a, 96, 141, 10)
    return dither(za, b, ease((p - 0.6) / 0.4))

def t_push(a, b, p):  # slide push with speed lines
    o = int(ease(p) * W)
    im = Image.new("RGB", (W, H)); im.paste(a, (-o, 0)); im.paste(b, (W - o, 0))
    d = ImageDraw.Draw(im); rnd = random.Random(int(p * 12))
    s = math.sin(p * math.pi)
    for _ in range(int(26 * s)):
        y = rnd.randint(66, 300); x = rnd.randint(-20, W); L = rnd.randint(20, 60)
        d.line([x, y, x + L, y], fill=CREAM)
    return im

def t_iris(a, b, p):  # stepped iris close/open
    src = a if p < 0.5 else b
    r = (1 - ease(p / 0.5)) * 200 if p < 0.5 else ease((p - 0.5) / 0.5) * 200
    r = int(r // 6 * 6)
    mask = Image.new("L", (W, H), 0); ImageDraw.Draw(mask).ellipse([90 - r, 150 - r, 90 + r, 150 + r], fill=255)
    out = Image.new("RGB", (W, H), INK); out.paste(src, (0, 0), mask)
    return out

# ---------- timeline ----------
SEGS = [
    ("s0", None, 0.0, scene0, 2.6),
    ("s1", (t_zoom, scene0, 2.6, 0.8), None, scene1, 3.0),
    ("s2", (t_push, scene1, 3.0, 0.7), None, scene2, 4.0),
    ("s3", (t_iris, scene2, 4.0, 0.8), None, scene3, 3.2),
]

def overlay(img, seg, phase, lt, p):
    d = ImageDraw.Draw(img)
    if seg == "s0":
        hp = 100 if lt < 1.7 else 85
        st = [(lib.ic_virus, "INFECTED")] if lt >= 1.7 else []
        hud(d, hp, st, hp_flash=1.7 <= lt < 1.85); timeb(d, "DAY 0")
    elif seg == "s1":
        if phase == "tr":
            hud(d, 85, [(lib.ic_virus, "INFECTED")]); timeb(d, "DAY 0" if p < 0.6 else "DAY 1", spin=p)
        else:
            hud(d, 85 - 15 * clamp((lt - 1.0) / 1.5), [(lib.ic_virus, "INFECTED")]); timeb(d, "DAY 1")
            logbox(d, "[ENEMY] INVADE CELL X2", "VIRUS COPIES +40", lt - 0.3)
    elif seg == "s2":
        if phase == "tr":
            hud(d, 70, [(lib.ic_virus, "INFECTED")]); timeb(d, "DAY %d" % (1 + min(2, int(p * 3))), spin=p * 3)
        else:
            hp = 70 - 15 * clamp(lt / 1.5) + 10 * clamp((lt - 2.5) / 1.2)
            st = [(lib.ic_virus, "INF")] + ([(lib.ic_fire, "FEVER")] if lt > 1.2 else [])
            hud(d, hp, st); timeb(d, "DAY 3")
            if lt < 1.4: logbox(d, "[ALLY] DEPLOY X3", "MACRO / NEUTRO / T", lt)
            else: logbox(d, "[ALLY] ENGULF X3", "FEVER: COPY RATE DOWN", lt - 1.4)
    elif seg == "s3":
        if phase == "tr":
            hud(d, 65, [(lib.ic_virus, "INF"), (lib.ic_fire, "FEVER")]); timeb(d, "DAY %d" % (3 + min(4, int(p * 5))), spin=p * 4)
        else:
            hp = 65 + 35 * eout(clamp((lt - 0.4) / 0.8))
            hud(d, hp, [(lib.ic_shield, "IMMUNITY LV 4>5")], st_flash=1.0 < lt < 1.6 and int(lt * 10) % 2 == 0)
            timeb(d, "DAY 7")
            logbox(d, "SAME STRAIN NEXT TIME:", "FAST DEFENSE", lt - 1.2)
    return img

def frames(seg):
    name, tr, _, fn, dur = seg
    if tr:
        tfn, prev, prev_dur, tdur = tr
        a = prev(prev_dur - 1 / FPS); b = fn(0)
        n = int(round(tdur * FPS))
        for i in range(n):
            p = i / n
            yield overlay(tfn(a, b, p), name, "tr", 0, p)
    for i in range(int(round(dur * FPS))):
        lt = i / FPS
        yield overlay(fn(lt), name, "sc", lt, 0)

def render(seg):
    name = seg[0]; tmp = f"{OUTDIR}/{name}.tmp.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W*S}x{H*S}",
           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in frames(seg):
        pr.stdin.write(f.resize((W * S, H * S), Image.NEAREST).tobytes())
    pr.stdin.close()
    if pr.wait() == 0: os.replace(tmp, f"{OUTDIR}/{name}.mp4")

if __name__ == "__main__":
    if sys.argv[1] == "preview":
        shots = [("s0", 0.4), ("s0", 1.75), ("s1", 2.0), ("s2", 2.0), ("s3", 1.4)]
        imgs = []
        for nm, tt in shots:
            seg = [s for s in SEGS if s[0] == nm][0]
            imgs.append(overlay(seg[3](tt), nm, "sc", tt, 0).resize((360, 640), Image.NEAREST))
        tr = [t_zoom(scene0(2.5), scene1(0), 0.45), t_push(scene1(2.9), scene2(0), 0.5), t_iris(scene2(3.9), scene3(0), 0.3)]
        imgs += [x.resize((360, 640), Image.NEAREST) for x in tr]
        sh = Image.new("RGB", (360 * 4 + 50, 640 * 2 + 30), (20, 18, 28))
        for i, im in enumerate(imgs): sh.paste(im, (10 + (i % 4) * 370, 10 + (i // 4) * 650))
        sh.save(OUTDIR + "/preview.png")
    else:
        for s in SEGS: render(s)
