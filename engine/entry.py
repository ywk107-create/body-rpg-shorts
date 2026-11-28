"""몸속 RPG — 진입 컷 템플릿 (2.5D 줌 + 터널 비행)
ROUTES 에 경로 하나 추가하면 새 진입 연출이 생김: approach(외부 장면) + tunnel(내부 질감) + land(도착 장면) + hero(주인공)
"""
import math, random, subprocess, os
from PIL import Image, ImageDraw
import lib, anim
from lib import text, tw, box, W, H, S
from anim import ease, eout, ein, clamp, tiles, dither, INK, CREAM, GOLD

FPS = 30
OUTDIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out")
SKIN, SKIN_D, HAIR = lib.SKIN, lib.SKIN_D, lib.HAIR

def lerpc(a, b, f): return tuple(int(a[i] + (b[i] - a[i]) * f) for i in range(3))

# ---------- heroes (교체 가능한 주인공) ----------
def hero_virus(d, x, y, r):
    lib.virus(d, int(x), int(y), int(r), True)

def hero_rod(d, x, y, r):  # 막대균
    x, y, r = int(x), int(y), max(3, int(r))
    d.rounded_rectangle([x - r * 2, y - r, x + r * 2, y + r], radius=r, fill=(70, 150, 60))
    d.rounded_rectangle([x - r * 2 + 1, y - r, x + r * 2 - 1, y + r - 2], radius=r, fill=(140, 214, 90))
    for k in (-1, 1):
        d.line([x + k * r * 2, y, x + k * (r * 2 + 4), y + 3], fill=(140, 214, 90))
    d.rectangle([x - 3, y - 2, x - 2, y - 1], fill=INK); d.rectangle([x + 2, y - 2, x + 3, y - 1], fill=INK)

def hero_cluster(d, x, y, r):  # 포도상구균
    x, y, r = int(x), int(y), max(2, int(r * 0.55))
    for dx, dy in [(-r, -r), (r, -r), (0, 0), (-r * 2, 0), (r * 2, 0), (-r, r), (r, r)]:
        d.ellipse([x + dx - r, y + dy - r, x + dx + r, y + dy + r], fill=(176, 130, 30))
        d.ellipse([x + dx - r + 1, y + dy - r, x + dx + r - 1, y + dy + r - 2], fill=(240, 196, 70))
    d.rectangle([x - 2, y - 1, x - 1, y], fill=INK); d.rectangle([x + 1, y - 1, x + 2, y], fill=INK)

# ---------- approach scenes (외부) ----------
def face(d, cx, cy, mouth):
    d.rectangle([cx - 42, cy + 52, cx + 42, cy + 200], fill=lib.SHIRT_D); d.rectangle([cx - 40, cy + 54, cx + 40, cy + 200], fill=lib.SHIRT)
    d.rectangle([cx - 10, cy + 40, cx + 10, cy + 56], fill=SKIN_D)
    d.ellipse([cx - 32, cy - 34, cx + 32, cy + 46], fill=SKIN_D); d.ellipse([cx - 32, cy - 34, cx + 28, cy + 44], fill=SKIN)
    d.ellipse([cx - 34, cy - 40, cx + 34, cy + 4], fill=HAIR); d.rectangle([cx - 34, cy - 8, cx + 34, cy + 4], fill=SKIN)
    d.rectangle([cx - 34, cy - 10, cx - 26, cy + 12], fill=HAIR); d.rectangle([cx + 26, cy - 10, cx + 34, cy + 12], fill=HAIR)
    d.rectangle([cx - 26, cy - 12, cx + 26, cy - 4], fill=HAIR)
    d.rectangle([cx - 16, cy + 8, cx - 12, cy + 13], fill=INK); d.rectangle([cx + 12, cy + 8, cx + 16, cy + 13], fill=INK)
    d.ellipse([cx - 6, cy + 13, cx + 6, cy + 25], fill=SKIN_D); d.ellipse([cx - 5, cy + 12, cx + 5, cy + 23], fill=SKIN)
    d.rectangle([cx - 4, cy + 22, cx - 2, cy + 24], fill=(90, 40, 40)); d.rectangle([cx + 2, cy + 22, cx + 4, cy + 24], fill=(90, 40, 40))
    if mouth == 'open':
        d.ellipse([cx - 9, cy + 27, cx + 9, cy + 41], fill=(150, 50, 60)); d.ellipse([cx - 7, cy + 29, cx + 7, cy + 40], fill=(60, 18, 26))
        d.rectangle([cx - 5, cy + 29, cx + 5, cy + 30], fill=CREAM); d.ellipse([cx - 4, cy + 35, cx + 4, cy + 40], fill=(220, 100, 110))
    else:
        d.line([cx - 5, cy + 31, cx + 5, cy + 31], fill=INK)

def approach_nose(t):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); tiles(d); face(d, 92, 120, 'closed'); return im, (89, 143.5)

def approach_mouth(t):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); tiles(d); face(d, 92, 120, 'open'); return im, (92, 155)

def approach_wound(t):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); tiles(d)
    d.polygon([(10, 320), (70, 320), (190, 60), (130, 40)], fill=SKIN_D)
    d.polygon([(14, 320), (64, 320), (184, 62), (134, 46)], fill=SKIN)
    for k in range(6):
        d.line([60 + k * 14, 250 - k * 30, 66 + k * 14, 247 - k * 30], fill=SKIN_D)
    pts = [(84, 182), (90, 176), (94, 178), (100, 170), (104, 172), (110, 164)]
    d.line(pts, fill=(150, 20, 40), width=3); d.line(pts, fill=(210, 50, 60), width=1)
    for x, y in [(92, 180), (102, 174)]: d.rectangle([x, y + 3, x + 1, y + 5], fill=(200, 40, 50))
    return im, (97, 174)

# ---------- tunnels (내부) ----------
def tunnel(t, pal, decor, sway=14):
    near, far, alt = pal
    im = Image.new("RGB", (W, H), far); d = ImageDraw.Draw(im)
    travel = t * 9.0; dz = 0.55; N = 26
    rings = []
    for i in range(N):
        zi = i * dz - (travel % dz) + 0.6
        ident = int((travel // dz)) + i
        rings.append((zi, ident))
    for zi, ident in rings:  # near(큰 것) 먼저
        r = 150 / zi
        f = clamp((zi - 0.35) / (N * dz * 0.7))
        cx = 90 + math.sin(t * 2.2 + zi * 0.5) * sway * (1 - 1 / (1 + zi))
        cy = 150 + math.cos(t * 1.7 + zi * 0.4) * sway * 0.6 * (1 - 1 / (1 + zi))
        base = alt if ident % 2 else near
        c = lerpc(base, far, f ** 0.7)
        d.ellipse([cx - r, cy - r * 1.25, cx + r, cy + r * 1.25], fill=c)
        decor(d, cx, cy, r, ident, f)
    return im

def deco_nose(d, cx, cy, r, ident, f):
    rnd = random.Random(ident)
    if f > 0.85: return
    for _ in range(3):  # 콧털
        a = rnd.uniform(0, 6.28)
        x0, y0 = cx + math.cos(a) * r, cy + math.sin(a) * r * 1.25
        L = r * 0.35
        d.line([x0, y0, x0 - math.cos(a + 0.3) * L, y0 - math.sin(a + 0.3) * L], fill=lerpc((60, 34, 30), (70, 20, 30), f), width=max(1, int(r / 40)))
    if ident % 3 == 0:  # 점액 방울
        a = rnd.uniform(0, 6.28); rr = max(1, r * 0.06)
        x0, y0 = cx + math.cos(a) * r * 0.85, cy + math.sin(a) * r * 1.05
        d.ellipse([x0 - rr, y0 - rr, x0 + rr, y0 + rr], fill=lerpc((220, 230, 150), (90, 30, 40), f))

def deco_mouth(d, cx, cy, r, ident, f):
    if ident % 2 == 0:  # 혀 바닥
        d.pieslice([cx - r, cy - r * 1.25, cx + r, cy + r * 1.25], 30, 150, fill=lerpc((238, 120, 130), (90, 25, 35), f))
    if ident % 9 == 0 and f < 0.6:  # 치아 줄
        for k in range(-3, 4):
            a = -math.pi / 2 + k * 0.28
            for sgn in (1, -1):
                x0 = cx + math.cos(a) * r * 0.92; y0 = cy + sgn * abs(math.sin(a)) * r * 1.15
                w = max(1, r * 0.09)
                d.rectangle([x0 - w, y0 - w * 1.2, x0 + w, y0 + w * 1.2], fill=lerpc(CREAM, (90, 25, 35), f))

def deco_wound(d, cx, cy, r, ident, f):
    rnd = random.Random(ident)
    layer = ident % 6
    if layer in (2, 3):  # 지방 소엽
        for _ in range(5):
            a = rnd.uniform(0, 6.28); rr = max(1, r * 0.08)
            x0, y0 = cx + math.cos(a) * r * 0.9, cy + math.sin(a) * r * 1.12
            d.ellipse([x0 - rr, y0 - rr, x0 + rr, y0 + rr], fill=lerpc((246, 210, 110), (80, 20, 30), f))
    if f < 0.7 and ident % 2:  # 적혈구
        for _ in range(2):
            a = rnd.uniform(0, 6.28); rr = max(1, r * 0.07)
            x0, y0 = cx + math.cos(a) * r * 0.6, cy + math.sin(a) * r * 0.75
            d.ellipse([x0 - rr, y0 - rr * 0.6, x0 + rr, y0 + rr * 0.6], fill=lerpc((230, 70, 70), (80, 20, 30), f))

# ---------- route table ----------
ROUTES = [
    dict(name="NOSE", approach=approach_nose, hero=hero_virus,
         pal=((236, 150, 150), (60, 22, 30), (216, 120, 128)), decor=deco_nose, land=lambda: anim.tissue),
    dict(name="MOUTH", approach=approach_mouth, hero=hero_rod,
         pal=((220, 90, 100), (50, 14, 22), (196, 70, 84)), decor=deco_mouth),
    dict(name="WOUND", approach=approach_wound, hero=hero_cluster,
         pal=((240, 196, 160), (70, 16, 26), (226, 120, 120)), decor=deco_wound),
]

def speedlines(d, t, n=18):
    rnd = random.Random(int(t * 30))
    for _ in range(n):
        a = rnd.uniform(0, 6.28); r0 = rnd.uniform(60, 110); L = rnd.uniform(15, 40)
        d.line([90 + math.cos(a) * r0, 150 + math.sin(a) * r0 * 1.4, 90 + math.cos(a) * (r0 + L), 150 + math.sin(a) * (r0 + L) * 1.4], fill=CREAM)

def label(d, route, idx):
    s = "ROUTE %d: %s" % (idx + 1, route["name"])
    box(d, 4, 4, tw(s) + 12, 15); text(d, 10, 8, s, GOLD)

T_APP, T_TUN, T_LAND = 1.1, 1.8, 0.6

def land_scene(route, t):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    anim.tissue(d, (4,))
    if route["name"] == "MOUTH":
        im = Image.blend(im, Image.new("RGB", (W, H), (200, 80, 90)), 0.15)
    if route["name"] == "WOUND":
        im = Image.blend(im, Image.new("RGB", (W, H), (240, 200, 120)), 0.12)
    d = ImageDraw.Draw(im)
    y = int(60 + 40 * eout(clamp(t / 0.4)))
    route["hero"](d, 90, y, 6)
    return im

def frame(route, idx, t):
    hero = route["hero"]
    if t < T_APP:  # 1) 외부 → 진입점으로 가속 줌
        p = t / T_APP
        im, (ex, ey) = route["approach"](t)
        z = 1 + 22 * ein(p)
        cx = 90 + (ex - 90) * ease(clamp(p * 1.6)); cy = 150 + (ey - 150) * ease(clamp(p * 1.6))
        im = anim.zoom(im, cx, cy, z)
        d = ImageDraw.Draw(im)
        hx = 20 + (90 - 20) * eout(p); hy = 280 + (190 - 280) * eout(p)
        hero(d, hx + math.sin(t * 9) * 2, hy, 6 + 6 * p)
        if p > 0.6: speedlines(d, t, int(30 * (p - 0.6)))
        if p > 0.93:  # 진입 순간 플래시
            im = Image.blend(im, Image.new("RGB", (W, H), CREAM), (p - 0.93) / 0.07 * 0.8)
    elif t < T_APP + T_TUN:  # 2) 터널 비행
        lt = t - T_APP
        im = tunnel(lt, route["pal"], route["decor"])
        d = ImageDraw.Draw(im)
        speedlines(d, t, 14)
        hero(d, 90 + math.sin(lt * 5) * 6, 205 + math.cos(lt * 7) * 3, 11)
        if lt < 0.12:
            im = Image.blend(im, Image.new("RGB", (W, H), CREAM), 0.8 * (1 - lt / 0.12))
        if lt > T_TUN - 0.35:  # 출구 밝아짐
            q = (lt - (T_TUN - 0.35)) / 0.35
            m = Image.new("L", (W, H), 0); r = int(q * 220)
            ImageDraw.Draw(m).ellipse([90 - r, 150 - r, 90 + r, 150 + r], fill=255)
            im.paste(Image.new("RGB", (W, H), CREAM), (0, 0), m)
    else:  # 3) 착지
        lt = t - T_APP - T_TUN
        im = land_scene(route, lt)
        if lt < 0.25:
            im = dither(Image.new("RGB", (W, H), CREAM), im, lt / 0.25)
    label(ImageDraw.Draw(im), route, idx)
    return im

def render(idx):
    route = ROUTES[idx]; name = f"{OUTDIR}/entry_{idx}"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W*S}x{H*S}", "-r", str(FPS),
           "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", name + ".tmp.mp4"]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(round((T_APP + T_TUN + T_LAND) * FPS))
    for i in range(n):
        pr.stdin.write(frame(route, idx, i / FPS).resize((W * S, H * S), Image.NEAREST).tobytes())
    pr.stdin.close()
    if pr.wait() == 0: os.replace(name + ".tmp.mp4", name + ".mp4")

if __name__ == "__main__":
    import sys
    if sys.argv[1] == "preview":
        shots = [(i, tt) for i in range(3) for tt in (0.3, 0.95, 1.6, 2.5)]
        sh = Image.new("RGB", (4 * 250 + 10, 3 * 444 + 10), (20, 18, 28))
        for k, (i, tt) in enumerate(shots):
            sh.paste(frame(ROUTES[i], i, tt).resize((240, 427), Image.NEAREST), (10 + (k % 4) * 250, 10 + (k // 4) * 444))
        sh.save(OUTDIR + "/entry_preview.png")
    else:
        for i in range(3): render(i)
