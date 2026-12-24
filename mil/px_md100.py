"""MD100 검독수리-B와 비룡 (병기 해부, 픽셀 v3 재제작, 31초) → out/MD100/MD100.mp4 + contact.png
사용: python mil/px_md100.py [--preview 초 …]   (3D 층은 mil/assets_px_boat.py → out/px3_md100)
흐름: 노을 바다를 가르며 로켓을 쏘는 고속정(약 20km) → 옆모습 제원(230톤급·45m) → 약 40노트 질주 → 함포와 발사대 → 발사대로 줌인, 연속 발사
→ 서로 다른 표적으로 갈라지는 연기 → 몰려오는 작은 배들 → 한 번에 조준·명중 → 바닷가의 차량형 비룡-II → 함포? 비룡? 첫 장면으로 이어짐.
글자는 모두 px.overlay 고정층. 사실은 대본 sources의 원문 2곳 이상 확인된 것만. 발사대 앞면은 칸 없는 덮개(발수 비공개), 표적 배는 특정 국가·기종이 아님."""
import json, math, os, random, sys
from functools import lru_cache
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px, px_look as L
from px import W, H, INK, CREAM, GOLD, FB11, FB22, text, big, sign, tag, leader, brackets, seg, in_out, out_cubic, in_cubic, out_back, step, clamp, overlay
from px_look import K, E, O, S, Q, XS, YS, BT, put, title
px.SAFE = True
FPS, T, OUT, D = 30, 31.0, "out/MD100", "out/px3_md100"
NM, SPD, GUN, PODT, SPLT, SWM, LCK, TRK, END = 4.6, 9.6, 12.8, 14.0, 16.6, 19.0, 21.6, 24.0, 29.2
anc = lru_cache(None)(lambda n: json.load(open(f"{D}/{n}_anchors.json")))
@lru_cache(None)
def spr(n, soil=False, hz=None):
    """(RGBA, 마스크, 물 그림자). soil=True면 땅까지 남긴다"""
    t, cls, _ = L.toon3(D, n, hz=hz); a = np.array(t); so = cls == "soil"; sh = so & (a[..., 3] > 0) & (np.asarray(Image.open(f"{D}/{n}_lit.png").convert("RGB")).mean(-1) < 90)
    if not soil: a[so, 3] = 0
    return Image.fromarray(a), (a[..., 3] > 0) & ~so, sh
def over(im, n, dx=0, dy=0): s = spr(n)[0]; im.paste(s, (int(round(dx)), int(round(dy))), s); return im
def shifted(m, dx, dy):
    o = np.zeros_like(m); dx, dy = int(round(dx)), int(round(dy))
    if abs(dx) < W and abs(dy) < H: o[max(0, dy):H + min(0, dy), max(0, dx):W + min(0, dx)] = m[max(0, -dy):H + min(0, -dy), max(0, -dx):W + min(0, -dx)]
    return o
@lru_cache(None)
def skyb(hz): return L.sky(hz, 3)
def sea(hz, t, dx=0.0, shade=None):
    im = L.cloud_row(skyb(hz).copy(), hz - 26, dx * .06 + t * 3, 91, 26, 5, 13, (K[1], K[2], K[3], K[4]), 22, 720, 4, -.05); return L.ocean(im, hz, t, dx, shade=shade, swell=1.1)
def jet(im, x, y, ang, s, t, n=5):
    a = math.radians(ang); return L.fire(im, [(x + math.cos(a) * s * (.7 + i * .95), y + math.sin(a) * s * (.7 + i * .95), s * (1.15 - i * .12), s * (.42 - i * .045), ang) for i in range(n)], 3, max(5, s * .6), t=t * 3)
WARM = (K[1], K[2], S[1], CREAM[1], CREAM[2])
@lru_cache(None)
def hullline(n):
    """배 그림의 맨 아래 선(물과 닿는 곳)"""
    m = spr(n)[1]; xs = [x for x in range(0, W, 8) if m[300:, x].any()]; return [(x, H - 1 - int(np.argmax(m[::-1, x]))) for x in xs]
def crests(im, t, v, seed=3, n=7, y0=470, y1=640):
    """앞쪽 물마루의 흰 거품: 가까울수록 크고 빠르다"""
    rn = random.Random(seed)
    for i in range(n):
        q = rn.random(); y = y0 + (y1 - y0) * q; w = 40 + 70 * q; x = (rn.uniform(0, 700) - t * v * (.5 + 1.1 * q)) % 700 - 170; im = L.foam(im, [(x + k * w / 7, y + 3 * math.sin(k * .9 + i), (2 + 5 * q) * math.sin(math.pi * (k + .5) / 8)) for k in range(8)], t, 7 + i, dens=.9)
    return im
def rocket_fly(im, x, y, a, vx, vy, ts, n="rks", s=9, puffs=16, gap=11):
    """날아가는 로켓: (x, y)=머리, a=발사 뒤 초, 연기는 지나온 길에 남아 퍼진다"""
    A = anc(n); hx, hy = A["head"]; tx, ty = A["tail"]; Lx, Ly = tx - hx, ty - hy; d = math.hypot(vx, vy) or 1; ux, uy = -vx / d, -vy / d; k = int(min(puffs, a * 40)); px_, py_ = x + Lx, y + Ly
    im = L.smoke(im, [(px_ + ux * (16 + i * gap), py_ + uy * (16 + i * gap) - i * i * .05, 4 + i * .95) for i in range(k)], 6, WARM, .95, 8, t=ts * 4); im = jet(im, px_, py_, math.degrees(math.atan2(uy, ux)), s, ts, 4); return over(im, n, x - hx, y - hy)

# ---------------- A) 달리며 쏘는 고속정 ----------------
HB = anc("boat2")["hz"][1]; BX = -34
def boat(t, shots=(), v=330, spd=1.0):
    ts = step(t, 15); w = .5 + .5 * math.sin(t * 2.5); n = f"boat{int(round(w * 4))}"; A = anc(n); dy = 8 + 6 * math.sin(t * 2.5 + .9); dx = BX + 4 * math.sin(t * .8); im = sea(HB, t, 60 + t * v, shifted(spr(n)[2], dx, dy)); bx, by = A["bow"][0] + dx, A["bow"][1] + dy; sx, sy = A["stern"][0] + dx, A["stern"][1] + dy
    im = L.foam(im, [(sx - i * 15, sy + 4 + i * 4.2, 8 + i * 2.1) for i in range(12)], t * 3, 4); im = L.foam(im, [(sx - i * 17, sy - 2 - i * .4, 5 + i * .4) for i in range(9)], t * 3, 9); im = L.spray(im, sx - 4, sy + 7, 17, 30 * spd, .62 + .3 * math.sin(t * 7), t, 5, -.9)
    for a0 in shots:                                                                                    # 발사대에서 오른쪽 위로
        a = t - a0
        if 0 <= a < 1.7: vx, vy = 150 + 330 * a, -(95 + 60 * a); x, y = A["cell"][0] + dx + 20 + 150 * a + 165 * a * a, A["cell"][1] + dy - 12 - 95 * a - 30 * a * a; im = rocket_fly(im, x, y, a + .12, vx, vy, ts)
    im = over(im, n, dx, dy); m = shifted(spr(n)[1], dx, dy); cx, cy = A["cell"][0] + dx, A["cell"][1] + dy
    for a0 in shots:
        a = t - a0
        if 0 <= a < 1.5:
            g = 1 - seg(a, .15, .7); im = L.light_splash(im, m, cx + 16, cy, 95, K[4], K[5], .85 * g); im = L.smoke(im, [(cx + (i - 3) * 9 * min(1, a * 3) - 105 * a, cy + 2 - 5 * math.sin(i * 2) - 14 * a, (8 + 3 * math.sin(i * 1.9)) * min(1, a * 8) + 9 * a) for i in range(7)], 9, WARM, 1 - seg(a, .5, 1.5), 9, t=ts * 3)
            if a < .1: px.star(ImageDraw.Draw(im), cx + 14, cy - 6, 22)
    im = L.foam(im, [(x + dx, y + dy + 2, 5 + 3 * math.sin(x * .07 - t * 9) + 7 * clamp((x - 210) / 140)) for x, y in hullline(n) if x < 336], t * 3)
    u = .62 + .45 * math.sin(t * 2.5 + 2.4); im = L.spray(im, bx - 16, by + 14, 25, 54 * spd * (.8 + .4 * w), clamp(u, .1, 1.6), t * 1.4, 6, -.75); im = L.spray(im, bx + 4, by + 8, 14, 34 * spd, clamp(u + .2, .1, 1.7), t * 1.4, 8, .5); im = L.foam(im, [(bx - 14 - i * 9, by + 20 + i * 2.6 + 2 * math.sin(i * 1.3 + t * 4), 10 - i * .3 + 2 * math.sin(i * 2.1)) for i in range(25)], t * 3, 11)
    if spd > 1.1: im = L.streaks(im, 400, 330, 180, 24, 10, 30, 380, int(ts * 15), (K[5], CREAM[1]))
    return crests(im, t, v * 1.6)
SH = (.12, 2.7, 3.7)
def scene_a(t): return boat(t, SH)
def scene_spd(t): return boat(t, (), 330 + 330 * 1, 1.35)
def scene_end(t): return boat(t, (29.75, 30.6))

# ---------------- B) 옆모습 ----------------
SA = anc("side"); HS = SA["hz"][1]; SX = -26
def side(t):
    ts = step(t, 15); dy = 24 + 3 * math.sin(t * 2.2); im = sea(HS + 22, t, t * 300, shifted(spr("side")[2], SX, dy)); im = L.foam(im, [(SA["stern"][0] + SX - i * 12, SA["stern"][1] + dy + 4 + i * .8, 8 + i * .5) for i in range(5)], t * 3, 4); im = over(im, "side", SX, dy)
    im = L.foam(im, [(x + SX, y + dy + 1, 5 + 2.4 * math.sin(x * .08 - t * 9) + 4 * clamp((x - 250) / 70)) for x, y in hullline("side")], t * 3); bx, by = SA["bow"][0] + SX, SA["bow"][1] + dy + 22; im = L.spray(im, bx - 6, by, 17, 40, .75 + .35 * math.sin(t * 5), t * 1.4, 6, -.8); return crests(im, t, 520, 5)

# ---------------- C) 발사대 가까이: 연속 발사 ----------------
PD = anc("pod"); HP = PD["hz"][1]; RP = anc("rkp"); CELLS = ("c5", "c10", "c1", "c6"); FI = (14.25, 14.95, 15.6, 16.2)
def pod(t):
    ts = step(t, 15); dy = 3 * math.sin(t * 2.4); im = sea(HP, t, t * 300, None); s, m0, _ = spr("pod"); im.paste(s, (0, int(round(dy))), s); m = shifted(m0, 0, dy); ux, uy = (PD["out"][0] - PD["cell"][0]), (PD["out"][1] - PD["cell"][1]); n = math.hypot(ux, uy); ux, uy = ux / n, uy / n; hot = max([1 - seg(t - f, .1, .55) for f in FI if t >= f] or [0])
    im = L.light_splash(im, m, PD["cell"][0] + 20, PD["cell"][1] + dy, 170, K[4], K[5], .85 * hot)
    for i, f in enumerate(FI):
        a = t - f
        if not 0 <= a < 1.5: continue
        cx, cy = PD[CELLS[i]][0], PD[CELLS[i]][1] + dy; q = 30 + 210 * a + 520 * a * a; hx, hy = cx + ux * q, cy + uy * q; Lx, Ly = RP["tail"][0] - RP["head"][0], RP["tail"][1] - RP["head"][1]; ln = math.hypot(Lx, Ly); g = min(1, a * 7)
        im = L.smoke(im, [(cx + ux * r + 4 * math.sin(r * .3 + ts) - 80 * a * (1 - r / 420), cy + uy * r + 3 * math.cos(r * .2), 10 + 13 * a + 3 * math.sin(r)) for r in range(0, int(max(1, min(q - ln, 420))), 13)], 6 + i, WARM, 1 - seg(a, .7, 1.5), 11, t=ts * 4)
        if q > ln: im = jet(im, hx + Lx, hy + Ly, math.degrees(math.atan2(-uy, -ux)), 22, ts, 4)
        r = np.array(spr("rkp")[0]); ox, oy = hx - RP["head"][0], hy - RP["head"][1]; r[((XS + ox - cx) * ux + (YS + oy - cy) * uy) < 2, 3] = 0; r = Image.fromarray(r); im.paste(r, (int(ox), int(oy)), r)      # 덮개 안쪽 부분은 숨김
        im = L.fire(im, [(cx + 6, cy - 6, 30 * g, 24 * g, -45), (cx + 24, cy - 24, 24 * g, 14 * g, -45)], 4 + i, 9, t=ts * 3, heat=1 - seg(a, .12, .5)); im = L.smoke(im, [(cx + (k - 3) * 17 * g - 130 * a, cy + 20 + 9 * math.sin(k * 2.1) - 30 * a, (15 + 5 * math.sin(k * 1.7)) * g + 12 * a) for k in range(7)], 12 + i, WARM, 1 - seg(a, .45, 1.3), 13, t=ts * 3)
        im = L.debris(im, a, 14, cx + 10, cy - 10, 3 + i, (60, 220), (-90, 0), 160, .9, (K[5], CREAM[1], S[1]))
        if a < .09: px.star(ImageDraw.Draw(im), cx + 8, cy - 8, 40)
    return im

# ---------------- D) 갈라지는 연기 → 몰려오는 배 → 명중 ----------------
HV = 296; TS_ = anc("tbs"); TA = anc("tb1")
FAR = ((66, 330), (150, 322), (232, 332), (288, 318))
def tiny(im, t, x, y, i):
    A = TS_["c"]; X, Y = x - A[0], y - A[1] + 1.5 * math.sin(t * 3 + i); im = L.foam(im, [(x + 24 + k * 7, y + 6 + k * .6, 4 + k * .3) for k in range(6)], -t * 3, 4 + i); im = over(im, "tbs", X, Y); return L.foam(im, [(x - 22 + k * 8, y + 7, 3) for k in range(6)], -t * 3, 6 + i)
def curve(i, u):
    """배 쪽(왼쪽 아래)에서 떠올라 표적 i로 휘는 길"""
    x1, y1 = FAR[i]; x0, y0 = 40, 520; c1 = (90 + i * 26, 250 - 14 * i); c2 = (x1 - 14 + i * 4, 214 + 8 * (i % 2)); v = 1 - u
    return (v ** 3 * x0 + 3 * v * v * u * c1[0] + 3 * v * u * u * c2[0] + u ** 3 * x1, v ** 3 * y0 + 3 * v * v * u * c1[1] + 3 * v * u * u * c2[1] + u ** 3 * (y1 - 12))
def split(t):
    ts = step(t, 15); im = sea(HV, t, 900 + t * 60); f = t - SPLT
    for i, (x, y) in enumerate(FAR): im = tiny(im, t, x - 5 * f, y, i)
    for i in (3, 1, 2, 0):
        u = clamp((f + .45 - i * .22) / 2.45); u = u ** .85
        if u <= 0: continue
        P = [curve(i, u * k / 52) for k in range(53)]; im = L.smoke(im, [(x - (1 - k / 52) * 9 * f, y, 2.4 + 9.5 * (1 - k / 52) ** .8 * (1 - .45 * u * k / 52) + math.sin(k * 1.9) * (1 - k / 52)) for k, (x, y) in enumerate(P[:-1])], 6 + i, WARM, .95, 8, t=ts * 2)
        (x, y), (x2, y2) = P[-1], P[-2]; an = math.degrees(math.atan2(y2 - y, x2 - x)); s = 9 - 4.5 * u; im = jet(im, x + (x2 - x) * .3, y + (y2 - y) * .3, an, s, ts, 4); d = ImageDraw.Draw(im); c, q = math.cos(math.radians(an)), math.sin(math.radians(an)); l = 20 - 10 * u; d.line([x, y, x + c * l, y + q * l], fill=INK, width=7 - int(3 * u)); d.line([x, y, x + c * l, y + q * l], fill=CREAM[1], width=max(2, 4 - int(2 * u))); d.point((x, y), fill=CREAM[2])
    return crests(im, t, 60, 5)
NEAR = ((92, 326, 0, "s"), (182, 320, .35, "s"), (264, 330, .7, "s"), (92, 402, 1.05, "b"), (222, 420, 1.5, "b"))
def npos(i, t): x, y, a, k = NEAR[i]; f = t - SWM; q = out_cubic(seg(f, a - .5, a + .6)); g = .35 if k == "s" else 1; return x + (1 - q) * 150 + (6 - 7 * f) * g + 3 * math.sin(t * 1.3 + i), y + (7 * f - 10) * .5 * g + 2 * math.sin(t * 2.6 + i * 1.7)
HIT = (22.55, 22.8, 23.05, 23.3, 23.5)
def swarm(t):
    ts = step(t, 15); im = sea(HV, t, 1100 - t * 90)
    for i, (_, _, a, k) in enumerate(NEAR):
        x, y = npos(i, min(t, HIT[i] + .3)); b = t - HIT[i]
        if t - SWM < a - .5: continue
        if k == "s": im = tiny(im, t, x, y, i) if b < .5 else im
        elif b < .6:
            n = f"tb{int(1.5 + 1.4 * math.sin(t * 5 + i))}"; A = anc(n); X, Y = x - A["c"][0], y - A["c"][1]; im = L.foam(im, [(A["stern"][0] + X + j * 13, A["stern"][1] + Y + 5 + j * 2.0, 7 + j * 1.1) for j in range(9)], -t * 3, 4 + i); im = over(im, n, X, Y); im = L.foam(im, [(p + X, q + Y + 1, 4 + 1.5 * math.sin(p * .1 + t * 9)) for p, q in hullline(n)], -t * 3, 8 + i); im = L.spray(im, A["bow"][0] + X + 6, A["bow"][1] + Y + 6, 13, 30, .8 + .35 * math.sin(t * 6 + i), t * 1.4, 6 + i, .7)
        z = .62 if k == "s" else 1.15
        if -.42 < b < 0: u = 1 + b / .42; x0, y0 = x - 150 * (1 - u), y - 12 - 190 * (1 - u); im = L.smoke(im, [(x0 - j * 8, y0 - j * 10, 3 + j * .9) for j in range(12)], 6, WARM, .95, 8, t=ts * 3); im = jet(im, x0 - 4, y0 - 5, 232, 8 * z, ts, 3); d = ImageDraw.Draw(im); d.line([x0, y0, x0 - 9 * z, y0 - 11.5 * z], fill=INK, width=6); d.line([x0, y0, x0 - 9 * z, y0 - 11.5 * z], fill=CREAM[1], width=3)
        if b >= 0:
            g = out_cubic(seg(b, 0, .3)) * z; fd = seg(b, .35, 1.1); im = L.spray(im, x, y + 12, 26 * z, 100 * z, clamp(b / .45, 0, 1.95), t, 6 + i); im = L.smoke(im, [(x + 5 * math.sin(j * 2) + j * 3, y - 8 - j * 15 * min(1, b * 1.6) * z, (12 + j * 2.6) * g) for j in range(7)], 8 + i, (INK, K[0], K[1], K[2], K[3]), 1, 12, t=ts * 2); im = L.fire(im, [(x, y - 6, 34 * g, 26 * g, 0), (x + 14 * g, y - 26 * g, 22 * g, 18 * g, -30), (x - 16 * g, y - 16 * g, 18 * g, 14 * g, 20)], 3 + i, 11, t=ts, heat=1 - fd * .75)
            im = L.debris(im, b, 20, x, y - 6, 4 + i, (50 * z, 190 * z), life=1.1); im = L.light_splash(im, YS > HV + 6, x, y + 16, 100 * z, K[4], K[5], .7 * (1 - seg(b, 0, .8)))
            if b < .08: px.star(ImageDraw.Draw(im), x, y - 6, int(40 * z))
    return crests(im, -t, 160, 5)

# ---------------- E) 차량형(개념) ----------------
TA_ = anc("trk6"); HT = TA_["hz"][1]; LIFT, TF = (25.0, 26.6), 28.1
@lru_cache(None)
def land(i): t, cls, _ = L.toon3(D, f"trk{i}", hz=HT + 34); return t, (np.asarray(t)[..., 3] > 0) & (cls != "soil")
def truck(t):
    ts = step(t, 15); u = in_out(seg(ts, *LIFT)); i = int(round(u * 6)); im = sea(HT, t, 500 + t * 14); s, m = land(i); A = anc(f"trk{i}"); a = t - TF; fx, fy = A["face"]
    im = L.foam(im, [(x, HT + 36 + 3 * math.sin(x * .05) + 2 * math.sin(t * 1.6 + x * .02), 3.5) for x in range(0, W, 9)], t, 5); im.paste(s, (0, 0), s)
    if a >= 0:
        im = L.light_splash(im, m, fx, fy, 130, K[4], K[5], .8 * (1 - seg(a, .2, .9))); im = L.smoke(im, [(fx - 14 + (k - 3) * 15 * min(1, a * 3) - 60 * a, fy + 8 + 8 * math.sin(k * 2) - 12 * a, (15 + 5 * math.sin(k * 1.8)) * min(1, a * 6) + 12 * a) for k in range(7)], 9, WARM, 1 - seg(a, .7, 1.7), 13, t=ts * 3)
        if a < 1.4: q = 40 + 170 * a + 300 * a * a; im = rocket_fly(im, fx + q * .90, fy - q * .42, a + .1, .9, -.42, ts, "rks", 11, 24, 12)
        if a < .1: px.star(ImageDraw.Draw(im), fx, fy, 30)
    if LIFT[0] < t < LIFT[1] + .3: im = L.smoke(im, [(60 + k * 34, 398 + 5 * math.sin(k * 2), 5 + 3 * math.sin(k + ts * 3)) for k in range(6)], 5, (E[1], E[2], K[3], K[4]), .6, 9, t=ts * 2)
    return L.meadow(L.dust(im, t, 30, 5, 380, 600), t, 560, 3, t * 7)

# ---------------- 카메라 ----------------
def scene_at(t):
    if t < NM: return scene_a, 180, 330, 1.12 - .12 * out_cubic(seg(t, 0, 1.3)) + .06 * in_out(seg(t, 1.6, NM)), ov_a
    if t < SPD: return side, 170, 340, 1.12 - .12 * out_cubic(seg(t, NM, NM + .9)), ov_n
    if t < GUN: return scene_spd, 180, 340, 1.14 - .14 * out_cubic(seg(t, SPD, SPD + .8)) + .06 * seg(t, 10.6, GUN), ov_s
    if t < PODT: u = in_cubic(seg(t, 13.35, PODT)); return side, 170 - (170 - SA["pod"][0] - SX) * u, 340 + 10 * u, 1.0 + .03 * seg(t, GUN, 13.4) + 2.6 * u, ov_g
    if t < SPLT: return pod, 170, 330, 1.45 - .45 * out_cubic(seg(t, PODT, PODT + .6)) + .05 * seg(t, 14.6, SPLT), ov_p
    if t < SWM: return split, 180, 330, 1.10 - .10 * out_cubic(seg(t, SPLT, SPLT + .8)) + .06 * seg(t, 17.4, SWM), ov_d
    if t < TRK: return swarm, 180, 350, 1.10 - .10 * out_cubic(seg(t, SWM, SWM + .8)) + .06 * in_out(seg(t, 20.5, 22.5)), ov_w
    if t < END: return truck, 180, 340, 1.12 - .12 * out_cubic(seg(t, TRK, TRK + .9)) + .05 * seg(t, 25, END), ov_t
    return scene_end, 180, 330, 1.10 - .10 * out_cubic(seg(t, END, END + .7)) + .12 * in_out(seg(t, 29.9, T)), ov_e
def at(t, x, y):
    _, cx, cy, z, _ = scene_at(t); z = max(1, z); x0, y0 = clamp(cx - W / z / 2, 0, W - W / z), clamp(cy - H / z / 2, 0, H - H / z); return (x - x0) * z, (y - y0) * z

# ---------------- 글자(고정층) ----------------
def pop(t, t0, d=.35, h=26): return max(0, int(round(h * .25 * (out_back(seg(t, t0, t0 + d)) - 1)))) if t < t0 + d else 0
def ov_a(h, t):
    if t < 2.4: d = sign(h, [34, 104, 326, 202], None); text(d, (190, 114), "고속정이 쏘는 거리?", INK, FB22, "mt"); text(d, (84, 162), "약", INK, FB22); b = big(h, (172, 170), "20", GOLD[1], scale=2); text(ImageDraw.Draw(h), (b[2] + 8, 160), "km", INK, FB22)
    elif t < 4.45: title(h, 180, 116, "달리면서", CREAM[1], 1); title(h, 180, 146, "쏜다", GOLD[1], 3)
def dy_side(t): return 24 + 3 * math.sin(t * 2.2)
def ov_n(h, t):
    if t < 7.0:
        y = pop(t, NM + .1); d = sign(h, [34, 104 + y, 326, 202 + y], None); text(d, (180, 112 + y), "참수리급을 잇는", INK, FB11, "mt"); r = title(h, 180, 138 + y, "검독수리-B급", GOLD[1], 1); text(ImageDraw.Draw(h), (180, 176 + y), "고속정", INK, FB11, "mt")
    elif t < 9.45:
        y = pop(t, 7.0); d = sign(h, [34, 104 + y, 326, 202 + y], None); text(d, (180, 111 + y), "크기", INK, FB11, "mt"); n = int(round(230 * out_cubic(seg(t, 7.1, 8.0)))); b = big(h, (112, 164 + y), str(n), GOLD[1], scale=2); d = ImageDraw.Draw(h); text(d, (b[2] + 4, 158 + y), "톤급", INK, FB11); b = big(h, (244, 164 + y), str(int(round(45 * out_cubic(seg(t, 8.0, 8.7))))), E[2], scale=2); text(ImageDraw.Draw(h), (b[2] + 4, 158 + y), "m", INK, FB11)
        if t > 7.9:                                                                                      # 길이 재는 선
            u = out_cubic(seg(t, 7.9, 8.6)); x0, x1, y0 = 20, 292, 418; d = ImageDraw.Draw(h); X = x0 + (x1 - x0) * u; d.line([x0, y0, X, y0], fill=INK, width=5); d.line([x0, y0, X, y0], fill=GOLD[1], width=2)
            for x in (x0, X): d.line([x, y0 - 8, x, y0 + 8], fill=INK, width=4); d.line([x, y0 - 7, x, y0 + 7], fill=GOLD[1], width=2)
            if u >= 1: tag(h, (128, 428), "길이 45m")
def ov_s(h, t):
    v = 40 * out_cubic(seg(t, 9.8, 11.2)); title(h, 62, 150, "약", CREAM[2], 2); r = title(h, 150, 108, str(int(round(v))), GOLD[1], 4, w=3); title(h, 264, 144, "노트", CREAM[2], 2)
    if t > 11.2: title(h, 180, 204, "시속 약 74km", CREAM[1], 1)
def ov_g(h, t):
    if t < 13.5:
        title(h, 180, 118, "무기는 둘", CREAM[2], 2)
        for q, (k, ox, oy), xy, s in ((12.95, ("muzzle", -24, 4), (218, 262), "76mm 함포"), (13.1, ("pod", 0, -14), (22, 262), "비룡 발사대")):
            if t >= q: x, y = at(t, SA[k][0] + SX + ox, SA[k][1] + dy_side(t) + oy); leader(ImageDraw.Draw(h), [x, y, xy[0] + 30, xy[1] + 14], GOLD[1]); tag(h, xy, s)
def ov_p(h, t):
    n = sum(t >= f for f in FI)
    if t > 14.2 and t < 16.45: title(h, 180, 112, "비룡", CREAM[1], 1); title(h, 180, 140, "연속 발사" if n > 1 else "발사", GOLD[1], 2)
def ov_d(h, t):
    title(h, 180, 112, "한 발 한 발", CREAM[1], 1); title(h, 180, 140, "다른 표적", GOLD[1], 2)
    for i, (x, y) in enumerate(FAR):
        if t > 17.0 + i * .25: x, y = at(t, x - 5 * (t - SPLT), y); x = min(x, 267); brackets(ImageDraw.Draw(h), [x - 22, y - 20, x + 22, y + 12], L.RED, 7, 2)
def ov_w(h, t):
    n = sum(t - SWM >= a for _, _, a, _ in NEAR); lk = t >= LCK
    if t < LCK: title(h, 180, 112, "몰려오는 작은 배", CREAM[1], 1); title(h, 180, 140, f"{n}척", L.RED, 3)
    else: title(h, 180, 112, "한 번에", CREAM[1], 1); title(h, 180, 140, "여러 척", GOLD[1], 3)
    for i, (_, _, a, k) in enumerate(NEAR):
        if t - SWM > a + .2 and t < HIT[i]:
            w, u, v = (24, 20, 12) if k == "s" else (58, 32, 24); x, y = at(t, *npos(i, t)); on = t > LCK + .1 * i; brackets(ImageDraw.Draw(h), [max(22, x - w), y - u, min(289, x + w), y + v], GOLD[1] if on else L.RED, 8, 3 if on else 2)
def ov_t(h, t):
    y = pop(t, 24.1); d = sign(h, [34, 104 + y, 326, 202 + y], None)
    if t < 26.8: text(d, (180, 112 + y), "후속형은 차에 싣는다", INK, FB11, "mt"); big(h, (180, 164 + y), "비룡-II", GOLD[1], scale=2)
    else: text(d, (180, 111 + y), "비룡-II 개발 계약", INK, FB11, "mt"); n = int(2000 + 23 * out_cubic(seg(t, 26.8, 27.5))); b = big(h, (168, 164 + y), str(n), GOLD[1], scale=2); text(ImageDraw.Draw(h), (b[2] + 6, 156 + y), "년", INK, FB22)
    if 25.2 < t < 26.8: x, q = at(t, 112, 320); leader(ImageDraw.Draw(h), [x, q, 70, 250], GOLD[1]); tag(h, (30, 236), "차량 발사대")
    if 27.6 < t: tag(h, (30, 236), "땅 표적"); 27.9 < t and tag(h, (96, 236), "바다 표적")
def ov_e(h, t):
    y = pop(t, END + .1); d = sign(h, [34, 104 + y, 326, 202 + y], None); text(d, (180, 111 + y), "진짜 주무장은?", INK, FB11, "mt"); text(d, (92, 154 + y), "함포", INK, FB22, "mt"); big(h, (180, 166 + y + (2 if int(t * 5) % 2 else 0)), "?", L.RED, scale=2); text(ImageDraw.Draw(h), (268, 154 + y), "비룡", INK, FB22, "mt")
# ---------------- 타임라인 ----------------
CAPS = [(b["t"][0], b["t"][1], b["caption"], b["hl"]) for b in json.load(open(f"{px.ROOT}/mil/specs/MD100.json", encoding="utf-8"))["beats"]]
SHAKES = [(q, 3) for q in SH + FI + HIT + (TF, 29.75)]
SFX = [(0.0, "whoosh_rise"), (.12, "launch_roar"), (.14, "boom"), (1.4, "whoosh_soft"), (2.7, "launch_roar"), (3.7, "launch_roar"), (NM, "whoosh_soft"), (NM + .1, "clank"), (6.0, "blip_soft"), (7.0, "pop_low")] + [(7.1 + i * .1, "tick") for i in range(9)] + [(8.0, "blip"), (8.7, "clank"), (SPD, "whoosh_rise")] + [(9.8 + i * .12, "tick") for i in range(11)] + \
      [(11.2, "lock_beep"), (12.0, "whoosh_soft"), (GUN, "pop_low"), (12.95, "blip"), (13.1, "blip"), (13.4, "whoosh_rise")] + [(q, "launch_roar") for q in FI[::2]] + [(q + .01, "boom") for q in FI] + [(SPLT, "whoosh_soft")] + [(17.0 + i * .25, "blip") for i in range(4)] + [(SWM, "whoosh_soft")] + [(SWM + a, "pop_8bit") for _, _, a, _ in NEAR] + [(20.9, "alarm_2tone"), (LCK, "lock_beep"), (21.9, "lock_beep"), (22.2, "whoosh_rise")] + \
      [(q, "boom") for q in HIT] + [(23.5, "hit_crunch"), (TRK, "whoosh_soft"), (24.1, "clank"), (LIFT[0], "whoosh_rise"), (LIFT[1], "clank"), (26.8, "pop_low")] + [(26.9 + i * .08, "tick") for i in range(8)] + [(27.6, "blip"), (27.9, "blip"), (TF, "launch_roar"), (TF + .02, "boom"), (END, "pop_low"), (29.75, "launch_roar"), (30.6, "whoosh_rise")]
BOUNDS = [(4.45, NM), (9.45, SPD), (12.65, GUN), (13.85, PODT), (16.45, SPLT), (18.85, SWM), (23.8, TRK), (29.0, END)]
def frame(t):
    fn, cx, cy, z, ov = scene_at(t); out = px.cam(px.limit(fn(t), 22), cx, cy, z)
    for a, b in BOUNDS:
        if a <= t < b: g, ncx, ncy, nz, _ = scene_at(b + .001); out = px.dissolve(out, px.cam(px.limit(g(b + .001), 22), ncx, ncy, nz), seg(t, a, b))
    out = px.shake(out, t, SHAKES); out = overlay(out, t, ov); return px.hud(out, t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD100", SFX, (), only=[float(x) for x in sys.argv[sys.argv.index("--preview") + 1:]])
    else: px.render_video(frame, T, OUT, "MD100", SFX, (), bgm="march"); print("done")
