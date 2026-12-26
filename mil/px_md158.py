"""MD158 양구 해안분지(최전방 지도, 픽셀 v3, 36초, 맑은 낮 톤). 3D = mil/assets_px_pb.py → px3/MD158, 위치 지도 = MD147의 입체 지도(실제 해안선). 전투·지뢰·군 시설 없음, 첫 장면은 상상 장면 표시.
흐름: 운석이 쾅(상상) → 지도에서 양구로 → 전망 자리에서 자를 세운다 → 돋보기로 훑어도 없다 → 땅을 케이크처럼 자른다 → 둘레와 가운데 돌이 다르다 → 옛 높이로 되감고 비를 뿌린다 → 가운데가 꺼지고 밭이 생긴다 → 둘레길의 밤, 별똥별(첫 장면)
사용은 mil/px_template.py와 같다"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px
import px_tone; px_tone.day()
from px_kit3 import *
import px_ppl as PP, px_pb_mat as CM, assets_px_map as MP; CM.setup()
px.SAFE = True
ID = os.path.basename(__file__)[3:-3].upper(); D = f"px3/{ID}"; T = 36.0; BGM = "ocean"
ep = Ep(ID, T, D, colors=60); A = ep.anc
T2, T3, T4, T5, T6, T7, T8, T9 = 3.5, 8.0, 12.0, 16.5, 21.0, 25.5, 29.5, 33.0; TM = T2 + 1.25; TR = T6 + 1.75; F = 15
@lru_cache(None)
def have(n, i):
    if "--look" not in sys.argv or os.path.exists(f"{D}/{n}{i:03d}_anchors.json"): return i
    r = [int(f[len(n):len(n) + 3]) for f in os.listdir(D) if f.startswith(n) and f.endswith("_anchors.json") and f[len(n):len(n) + 3].isdigit()]; return min(r, key=lambda k: abs(k - i)) if r else i
K0 = lambda n, i: f"{n}{have(n, i):03d}"
fr = lambda t, t0, n, fps=F: max(0, min(n - 1, int((t - t0) * fps + 1e-6)))
ease_ = lambda q: q * q * (3 - 2 * q)
SK, CD_, FAR = px_tone.SKY, px_tone.CLOUD, px_tone.FAR; WHT = CD_
@lru_cache(12)
def bsky(dr): return px_tone.sky(640, 5, drift=dr)
def spr(n, i, t, bg=None):
    q = n if i is None else K0(n, i); a = A(q); im = (bsky(int(t * 7)) if bg is None else bg).copy(); s = PP.seq(D, q, None, int(max(20, min(600, a["hz"][1])))); im.paste(s, (0, 0), s); return im, a, np.asarray(s)
def haze(im, a, s):
    """먼 산은 하늘빛에 묻힌다"""
    y1 = a["nn"][1]; y0 = a["hz"][1] - 14; q = np.clip((y1 - YS) / max(20, y1 - y0), 0, 1); m = (s[..., 3] > 0) & (q * 1.05 > BT + .04); lu = s[..., :3].astype(int).sum(-1); g = np.array(im); g[m] = np.array(FAR, np.uint8)[np.where(lu > 330, 2, np.where(lu > 200, 1, 0))][m]; return Image.fromarray(g)
def air(im, t, n=16): return L.dust(im, t, n, 5, 200, 620, -30, (CREAM[2], GOLD[1], CREAM[1]))
def birds(im, t, x, y, n=3, k=1.0, c=INK):
    d = ImageDraw.Draw(im)
    for j in range(n): X, Y = x + j * 17 * k + 26 * t, y + ((j * 7) % 11) - 3 * math.sin(t * 1.4 + j); w = 5 * k; f = 3.4 * math.sin(t * 11 + j * 1.9) * k; d.line([X - w, Y - f, X, Y, X + w, Y - f], fill=c, width=2)
    return im
def cloudlets(im, t, seed, ys, v, r=26, dens=1.0):
    rn = random.Random(seed)
    for k, y in enumerate(ys):
        x = (rn.uniform(0, 520) + v * rn.uniform(.8, 1.25) * t) % 520 - 80; w = rn.uniform(.75, 1.2) * r; im = L.smoke(im, [(x + q * w * .85, y - (6 if q == 1 else 0) + 2 * math.sin(k + q), w * (.62 if q != 1 else .9)) for q in range(3)], seed + k, WHT, dens, 13, t=t * .4)
    return im

# ---------------- 1 운석 ----------------
HIT = .60; FIRE = ((190, 56, 34), (238, 116, 40), (255, 176, 60), (255, 220, 110), (255, 246, 196)); px_tone.KEEP.update(FIRE); DST = ((112, 88, 82), (164, 132, 108), (212, 182, 142), (244, 226, 190)); px_tone.KEEP.update(DST)
def meteor(im, x, y, r, ang, t, L_=1.0):
    """불덩이 돌: 뒤로 길게 끌리는 불꼬리 + 구멍 난 돌"""
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang)); B = [(x - c * r * q * 1.15 * L_, y - s * r * q * 1.15 * L_, r * (1.75 - q * .15) * .9, r * (1.35 - q * .125), ang) for q in range(0, 10)]
    im = L.smoke(im, [(x - c * r * (7 + 2.2 * q) * L_, y - s * r * (7 + 2.2 * q) * L_, r * (.8 + .16 * q)) for q in range(6)], 4, DST, .8, 13, t=t * 3); im = L.fire(im, B, 7, 15, FIRE, .5, t * 5, 1.0); d = ImageDraw.Draw(im); rn = random.Random(5)
    P = [(x + r * rn.uniform(.80, 1.02) * math.cos(k * .628 + t * 5), y + r * rn.uniform(.80, 1.02) * math.sin(k * .628 + t * 5)) for k in range(10)]; d.polygon(P, fill=(66, 48, 56), outline=INK); d.ellipse([x - r * .1, y - r * .62, x + r * .62, y + r * .10], fill=(118, 84, 78)); [d.ellipse([x + a * r - b * r, y + e * r - b * r, x + a * r + b * r, y + e * r + b * r], fill=INK) for a, e, b in ((-.35, .2, .20), (.25, .42, .13), (.30, -.28, .15))]; return im
def s1(t):
    v = t - HIT; im, a, s = spr("a", fr(t, 0, 53), t); im = haze(im, a, s); cx, cy = a["c"]
    if v < 0:
        u = (t + .12) / (HIT + .12); x, y = 330 + (cx - 330) * u ** 1.25, 205 + (cy - 205) * u ** 1.25; r = 17 + 13 * u; m = s[..., 3] > 0; im = L.light_splash(im, m, x, y + 20, 90 + 130 * u, FIRE[2], FIRE[3], .55 + .3 * u); im = meteor(im, x, y, r, math.degrees(math.atan2(cy - 205, cx - 330)), t)
    else:
        m = s[..., 3] > 0
        if v < .35: im = L.light_splash(im, m, cx, cy, 260 * (1 - v), FIRE[2], FIRE[4], .95 * (1 - v / .35))
        if v < 1.15: im = L.debris(im, v, 46, cx, cy - 8, 3, (90, 330), (-172, -8), 300, 1.15, (INK, DST[0], FIRE[1], DST[2]))
        if v < .45: im = L.fire(im, [(cx + 30 * math.sin(k * 2.1), cy - 24 - 70 * v - 10 * k, 46 + 80 * v - 6 * k, 40 + 74 * v - 5 * k, 0) for k in range(4)], 9, 17, FIRE, .5, v * 3, 1 - v / .5)
        if v < 1.75:                                                                                       # 버섯처럼 솟은 흙먼지가 옆으로 흩어지며 걷힌다
            k = out_cubic(min(1, v / .7)); w = 1 - seg(v, .75, 1.7); rn = random.Random(2); P = []
            for j in range(26):
                q = j / 26 * 6.283; rr = (34 + 118 * k) * rn.uniform(.45, 1.12); P.append((cx + rr * math.cos(q) * 1.15 + 70 * seg(v, .8, 1.7) * math.cos(q), cy + rr * math.sin(q) * .52 - 16 * k * rn.random() - 34 * seg(v, .7, 1.7), (18 + 26 * k) * rn.uniform(.8, 1.2)))
            P += [(cx + 16 * math.sin(j * 1.7), cy - 24 * j * k, (30 + 10 * k) * (1 + .04 * j)) for j in range(6)] + [(cx - 50 + 25 * j, cy + 8, 34) for j in range(5)] if v < 1.0 else []
            im = L.smoke(im, P, 6, DST, 1.25 * w, 19, t=v)
        if v < .5: im = L.streaks(im, cx, cy, 0, 360, 26, 40 + 420 * v, 70 + 560 * v, 5, (FIRE[4], CREAM[2]))
    im = birds(im, t - 1.9, 60, 300, 3, 1.0) if t > 1.9 else im; return cloudlets(air(im, t), t, 4, (96,), 14, 24)

# ---------------- 2 지도 → 위에서 본 땅 ----------------
MD_ = "out/MD147/px3"; HAE = (128.136, 38.283)                                                               # 해안면 자리
MEAD = {(92, 100, 52): (98, 160, 64), (172, 160, 86): (182, 212, 100), (40, 46, 34): (52, 98, 44), (36, 29, 29): (34, 72, 46), (84, 62, 46): (62, 116, 56), (146, 102, 62): (120, 174, 60), (70, 66, 72): (98, 92, 100), (104, 108, 110): (152, 146, 142), (214, 202, 168): (236, 228, 204), (246, 196, 104): (236, 228, 150)}; px_tone.KEEP.update(MEAD.values())
@lru_cache(8)
def mview(k):
    v = MP.View(MD_, f"mz{k:02d}"); g = np.array(v.rgba); g0 = g.copy()
    for a, b in MEAD.items(): g[(g0[..., :3] == a).all(-1), :3] = b
    v.rgba = Image.fromarray(g); return v
PINC = ((132, 26, 28), (222, 52, 44), (255, 164, 140)); px_tone.KEEP.update(PINC)
def mpos(t):
    u = t - T2; k = max(0, min(13, round(13 * ease_(seg(u, .35, 1.1))))); v = mview(k); return k, v, v.px(*HAE)
def smap(t):
    k, v, (x, y) = mpos(t); u = t - T2; im = v.frame(t, clouds=False).copy(); q = out_back(seg(u, .10, .34)); d = ImageDraw.Draw(im)
    for j in range(2): r = 8 + 26 * ((u * 1.6 + j * .5) % 1); d.ellipse([x - r, y - r * .55, x + r, y + r * .55], outline=CREAM[2], width=2)
    if q > 0: h = 40 * q; d.line([x, y, x, y - h], fill=INK, width=6); d.line([x, y, x, y - h], fill=CREAM[2], width=2); PP.ball(im, x, y - h, 11 * min(1.1, q), PINC)
    return im
def s2(t):
    if t < TM: return smap(t)
    u = t - TM; im, a, s = spr("b", fr(t, TM, 50), t); im = haze(im, a, s)
    if u < .55:                                                                                             # 구름을 뚫고 내려온다
        w = seg(u, 0, .55); rn = random.Random(3); im = L.smoke(im, [(180 + (x - 180) * (1 + 1.5 * w), 330 + (y - 330) * (1 + 1.5 * w), 74) for x, y in ((rn.uniform(0, 360), rn.uniform(90, 620)) for _ in range(22))], 8, WHT, 1.5 * (1 - w), 20, t=t)
    im = cloudlets(im, t, 9, (268, 560), 20, 20, .9); return birds(im, u - .6, 40, 330, 4, .8, CREAM[2]) if u > .6 else im

# ---------------- 3~6 ----------------
def s3(t):
    u = t - T3; im, a, s = spr("c", fr(t, T3, 60), t); x, y = a["top"]; k = seg(u, .55, 2.1)
    if 0 < k < 1: im = L.streaks(im, x, y, 90, 60, 6, 8, 16, int(t * 15), (CREAM[2], GOLD[1]))
    if u > 2.1:
        w = out_cubic(seg(u, 2.1, 2.5)); d = ImageDraw.Draw(im); ph = int(t * 20) % 12
        for yy, x1 in ((y + 5, 330), (a["bot"][1], 330)):
            for e in range(-ph, int((x1 - x - 14) * w), 12): p, q = max(0, e), min((x1 - x - 14) * w, e + 7); q > p and (d.line([x + 14 + p, yy, x + 14 + q, yy], fill=INK, width=5), d.line([x + 14 + p, yy, x + 14 + q, yy], fill=GOLD[1], width=3))
        if u < 2.4: im = L.streaks(im, x, y, 0, 360, 14, 12 + 60 * (u - 2.1), 24 + 130 * (u - 2.1), 5, (CREAM[2], GOLD[1]))
    return air(birds(im, u, 20, 226, 3), t)
BACK = 2.75
def s4(t):
    u = t - T4; i = fr(t, T4, 68); im, a, s = spr("d", i, t); cx, cy = a["lens"]; r = max(6, math.hypot(a["rim"][0] - cx, a["rim"][1] - cy)); m = (np.hypot(XS - cx, YS - cy) < r * .97); g = np.array(im)
    if u < BACK - .1:                                                                                       # 렌즈 속: 바닥 돌이 크게 보인다
        z = 2.3; sx = np.clip(cx + (XS - cx) / z, 0, W - 1).astype(int); sy = np.clip(min(cy + 34, 545) + (YS - cy) / z, 0, H - 1).astype(int); n0 = np.asarray(nolens(i)); g[m] = n0[sy, sx][m]
    else:
        hx, hy = a["face"]; z = 1.9; sx = np.clip(hx + (XS - cx) / z, 0, W - 1).astype(int); sy = np.clip(hy + (YS - cy) / z, 0, H - 1).astype(int); n0 = np.asarray(nolens(i)); g[m] = n0[sy, sx][m]
    gl = m & (np.abs((XS - cx) + (YS - cy) * .7 + r * .45) < r * .16) & (np.hypot(XS - cx, YS - cy) < r * .82) & (BT < .62); g[gl] = (236, 252, 250); im = Image.fromarray(g); d = ImageDraw.Draw(im); d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=2)
    if u < BACK - .3 and int(u * 2.6) % 2 == 0: im = L.streaks(im, cx, cy, 0, 360, 8, r + 12, r + 18, int(u * 8), (CREAM[2], GOLD[1]))
    return air(im, t)
@lru_cache(4)
def nolens(i): return np.asarray(spr("k", i, 0)[0])                                                       # 돋보기 없이 뽑은 같은 장
def deck(t, hz=470, sh=0.0):
    """땅덩이 아래 흰 구름바다"""
    im = Image.fromarray(np.asarray(px_tone.sky(640, 5, drift=int(t * 7 + sh)))).copy()
    for j, (o, h, r0, r1, sp) in enumerate(((0, 26, 8, 20, .5), (40, 40, 12, 30, .9), (92, 56, 16, 42, 1.5))): im = L.cloud_row(im, hz + o, (t * 24 + sh) * sp + j * 150, 31 + j, h, r0, r1, (SK[2], *CD_), 34, 720, 150 if j < 2 else 460, .06)
    return im
def s5(t):
    u = t - T5; im, a, s = spr("e", fr(t, T5, 68), t, deck(t)); cx, cy = a["c"]
    if .3 < u < 1.6: im = L.debris(im, u - .35, 34, cx, cy + 20, 7, (30, 150), (-160, -20), 240, 1.2, (CM.NM["sq1"][1][0], CM.NM["sq1"][1][1], CM.NM["fo1"][1][1]))
    if u > 1.9:                                                                                             # 가운데가 깜빡인다
        k = .5 + .5 * math.sin((u - 1.9) * 7); m = (s[..., 3] > 0) & (np.abs(XS - cx) < 74) & (YS > cy + 4) & (YS < cy + 86); im = L.put(im, FIRE[3], m & (BT < .12 + .30 * k))
    return cloudlets(im, t, 12, (590,), 26, 30)
def wipe(t): return 14 + 340 * ease_(seg(t, T6 + .10, T6 + 1.05))
def s6(t):
    u = t - T6
    if t < TR:
        im, a, s = spr("e", 67, t, deck(t)); q = PP.seq(D, "f", None, int(max(20, min(600, a["hz"][1])))); e = wipe(t); m = (np.asarray(q)[..., 3] > 0) & (XS < e + (BT - .5) * 30); im = L.put(im, np.asarray(q)[..., :3], m)
        if u < 1.05: band = (np.abs(XS - e) < 4) & (s[..., 3] > 0) & (YS > a["c"][1] - 40); im = L.put(im, CREAM[2], band)
        return cloudlets(im, t, 12, (590,), 26, 30)
    im, a, s = spr("r", fr(t, TR, 42), t); v = t - TR
    for j, k in enumerate(("g1", "g2")):
        if .3 + .5 * j < v < .6 + .5 * j: im = L.streaks(im, *a[k], 0, 360, 14, 46 + 60 * (v - .3 - .5 * j), 60 + 130 * (v - .3 - .5 * j), 5 + j, (CREAM[2], GOLD[1]))
    return air(birds(im, v, 20, 250, 3), t)

# ---------------- 7 비바람 ----------------
RAIN = .95; DRK = {}
@lru_cache(8)
def rainsky(dr):
    g = np.asarray(px_tone.sky(640, 9, drift=dr)).copy(); v = L.fbm((XS + dr * 1.6) / 70, YS / 30, 8); c = L.steps(np.clip(v * 1.5 - .25 + .10 * (YS / 640), 0, 1), RC, .5); return Image.fromarray(c)
RC = ((74, 92, 124), (102, 124, 154), (138, 160, 184), (180, 198, 212)); px_tone.KEEP.update(RC); RD = ((120, 190, 236), (206, 236, 252)); px_tone.KEEP.update(RD)
def crack(d, x, y, l, k, seed):
    rn = random.Random(seed); P = [(x, y)]
    for q in range(9): P.append((P[-1][0] + rn.uniform(-6, 6), P[-1][1] + l / 9))
    n = max(2, int(len(P) * k)); d.line(P[:n], fill=INK, width=4); d.line(P[:n], fill=(255, 220, 110), width=2)
def s7(t):
    u = t - T7; w = seg(u, RAIN - .35, RAIN + .15); bg = deck(t)
    if w > 0: r = np.asarray(rainsky(int(t * 30))); bg = L.put(bg, r, (YS < 330 + 60 * w + 190 * L.fbm((XS + t * 30) / 44, YS / 26, 8)) & (BT < w * 1.02))
    im, a, s = spr("g", fr(t, T7, 60), t, bg); d = ImageDraw.Draw(im); bl, br = a["bl"], a["br"]; ob = s[..., 3] > 0
    if u < .55: im = L.streaks(im, a["c"][0], a["c"][1], -90, 35, 10, 20, 60 + 40 * u, int(t * 15), (CREAM[2], GOLD[1])); d = ImageDraw.Draw(im)
    k = seg(u, RAIN - .1, RAIN + .7)
    if k > 0: crack(d, bl[0], bl[1] + 4, 70, k, 3); crack(d, br[0], br[1] + 4, 70, k, 8)
    if u > RAIN:
        rn = random.Random(4)
        for q in range(74):                                                                                # 빗줄기: 왼쪽 아래로
            l = rn.uniform(12, 26); y = (rn.uniform(0, 700) + 620 * rn.uniform(.85, 1.2) * t) % 700 - 40; x = (rn.uniform(-20, 480) - .32 * y) ; yy = min(y, a["c"][1] + 10 + rn.uniform(-46, 8)); y <= yy and d.line([x, y, x - l * .32, y + l], fill=RD[q % 2], width=1 + (q % 3 == 0))
        for q in range(22): x = bl[0] + (br[0] - bl[0]) * rn.random(); y = a["c"][1] - rn.uniform(-2, 26); f = (t * 3 + rn.random()) % 1; r = 1 + 4 * f; d.arc([x - r * 1.6, y - r, x + r * 1.6, y + r], 180, 360, fill=RD[1], width=1)
        for q in range(46):                                                                                # 부서진 화강암 알갱이가 물길을 따라 쓸려 나간다
            f = (t * .85 + rn.random()) % 1; sd = 1 if q % 2 else -1; p = br if sd > 0 else bl; x0 = a["c"][0] + (p[0] - a["c"][0]) * rn.random(); x = x0 + (a["c"][0] - x0) * f * .3; y = a["c"][1] + 3 + 5 * math.sin(q) - 30 * f + 40 * f * f + rn.uniform(-6, 4); c = CM.NM["gr1" if q % 3 else "gr3"][1][1 if q % 2 else 2]; z = 1 + (q % 3 == 0); d.rectangle([x - z, y - z, x + z, y + z], fill=c, outline=INK if z > 1 else None)
    return im
# ---------------- 8 밭이 생긴다 ----------------
def s8(t):
    u = t - T8; fast = 1 - seg(u, 1.1, 1.6); im, a, s = spr("h", fr(t, T8, 53), t, deck(t, 490, 420 * min(u, 1.35)))
    if fast > 0 and int(u * 5) % 2 == 1:                                                                    # 낮과 밤이 휙휙
        im = nightly(im)
    if u < 1.3: im = L.streaks(im, 180, 330, 180, 14, 12, 40, 240, int(t * 15), (CREAM[2], SK[3]))
    if u > 1.3: im = birds(im, u - 1.3, 60, 268, 4)
    return cloudlets(im, t, 12, (585,), 30, 28)
# ---------------- 9 둘레길의 밤 ----------------
NC = ((14, 20, 48), (26, 38, 82), (46, 62, 118), (86, 98, 152), (150, 142, 176)); px_tone.KEEP.update(NC); NW = ((255, 244, 206), (255, 222, 130)); px_tone.KEEP.update(NW)
@lru_cache(None)
def dusk(c):
    """낮 색 → 달빛 색. 결과를 KEEP에 넣어 밝은 톤이 다시 밝히지 않게 한다"""
    r, g, b = px_tone.bright(c); o = (int(r * .50 + 10) // 3 * 3 + 1, int(g * .54 + 14) // 3 * 3 + 1, min(255, int(b * .66 + 40) // 3 * 3 + 2)); px_tone.KEEP.add(o); return o
def nightly(im):
    g = np.asarray(im.convert('RGB')); uq, iv = np.unique(px._pack(g), return_inverse=True); lut = np.array([dusk((int(c) >> 16, int(c) >> 8 & 255, int(c) & 255)) for c in uq], np.uint8); return Image.fromarray(lut[iv.reshape(-1)].reshape(g.shape))
@lru_cache(6)
def nsky(k):
    g = L.steps(np.clip(YS / 330, 0, 1) ** 1.3, NC, .55); rn = random.Random(9)
    for q in range(120):
        x, y = rn.randrange(2, W - 2), rn.randrange(2, 300); c = NW[0] if q % 3 else NC[4]; g[y, x] = c
        if q % 9 == 0 and (q // 9 + k) % 3: g[y, x - 1:x + 2] = c; g[y - 1:y + 2, x] = c
    return Image.fromarray(g)
STAR = 1.05
def s9(t):
    u = t - T9; a = A(K0("i", fr(t, T9, 45))); s = np.asarray(PP.seq(D, K0("i", fr(t, T9, 45)), None, int(max(20, min(600, a["hz"][1]))))); g = np.array(nsky(int(t * 5) % 3)); uq, iv = np.unique(px._pack(s[..., :3]), return_inverse=True); lut = np.array([dusk((int(c) >> 16, int(c) >> 8 & 255, int(c) & 255)) for c in uq], np.uint8); m = s[..., 3] > 0; g[m] = lut[iv.reshape(-1)].reshape(H, W, 3)[m]; im = Image.fromarray(g); d = ImageDraw.Draw(im); rn = random.Random(6)
    for q in range(26):                                                                                    # 마을 불빛(분지 바닥)·반딧불
        x, y = rn.uniform(8, 352), rn.uniform(388, 440)
        if (t * 1.3 + rn.random()) % 1 < .86 and tuple(s[int(y), int(x), :3]) in FLD: d.rectangle([x, y, x + 1, y + 1], fill=NW[1])
    for q in range(12): x = rn.uniform(0, 360) + 10 * math.sin(t * 1.5 + q); y = rn.uniform(440, 600) + 8 * math.sin(t * 2 + q * 2); (math.sin(t * 5 + q) > 0) and d.rectangle([x, y, x + 1, y + 1], fill=(214, 244, 120))
    if u > STAR:                                                                                            # 별똥별이 첫 장면의 운석으로 커진다
        v = seg(u, STAR, T - T9); w = v ** 2.6; x, y = 96 + (330 - 96) * v ** .8, 216 + 12 * v; r = 2.2 + 17 * w
        if r < 5.5: l = 34 + 90 * v; d.line([x, y, x - l, y - l * .22], fill=NW[1], width=2); d.line([x, y, x - l * .5, y - l * .11], fill=NW[0], width=3); d.ellipse([x - r, y - r, x + r, y + r], fill=NW[0])
        else: im = meteor(im, x, y, r, 12 + 118 * v, t)

    return im
FLD = {c for k in ("fa1", "fa2", "fa3", "fa4", "vin") for c in CM.NM[k][1]}; px_tone.KEEP.add((214, 244, 120))

# ---------------- 글자(고정층) ----------------
def card(h, t, no, t0, small, large, c=INK, t1=None, hold="?"):
    px._NUM["34,326"] = no; k = pop(t, t0); d = px.sign(h, [34, 104 + k, 326, 188 + k], None); px.text(d, (190, 114 + k), small, INK, FB22, "mt"); on = t1 is None or t >= t1; k2 = pop(t, t1) if t1 is not None and on else 0; px.text(d, (180, 150 + k + k2), large if on else hold, c if on else L.RED, FB22, "mt")
at = lambda n, i, t, k: ep.at(t, *A(K0(n, i))[k][:2])
def chip(h, t, t0, s, x=22, y=462): px.tag(h, (x, y + int(8 * (1 - out_cubic(seg(t, t0, t0 + .2))))), s)
def big(h, x, y, s, c, sc=2):
    """큰 외곽선 글자. 앱 안전 영역 안으로 자동으로 밀고, 넓으면 한 단계 줄인다"""
    l, tp, r, b = FB22.getbbox(s); R = 292 if y + (b - tp) * sc > 284 else 340
    while sc > 1 and (r - l) * sc > R - 20 - 6: sc -= 1
    w = (r - l) * sc / 2 + 4; y = min(y, 476 - (b - tp) * sc) if y > 300 else y; L.title(h, int(clamp(x, 20 + w, R - w)), int(y), s, c, sc)
def o1(h, t):
    card(h, t, 1, -1, "운석 구덩이 같은데", "운석이 아니다?", L.RED); chip(h, t, -1, "상상 장면", 22, 198)
    if HIT <= t < HIT + .8: big(h, 180, 396, "쾅!", GOLD[1], 4 if t < HIT + .3 else 3)
    if t > 2.0: big(h, 160, 424, "움푹!", CREAM[2], 3 if t < 2.12 else 2)
def o2(h, t):
    card(h, t, 2, T2 + .1, "강원 양구 해안면", "움푹한 땅", GOLD[0], TM + .5, "어디일까?")
    if T2 + .35 < t < TM: x, y = ep.at(t, *mpos(t)[2]); tag(h, (x, y - 40), (clamp(x - 96, 24, 200), 214), "양구 해안면")
    if t > TM + 1.0: i = fr(t, TM, 50); tag(h, at("b", i, t, "rw"), (22, 206), "둘레는 산"); tag(h, at("b", i, t, "c"), (176, 436), "가운데는 밭")
    if t > TM + 2.0: chip(h, t, TM + 2.0, "왜 하필 가운데만 낮을까?")
def o3(h, t):
    u = t - T3; i = fr(t, T3, 60); card(h, t, 3, T3 + .1, "산꼭대기와 바닥", "차이가 수백 m", L.RED, T3 + 2.1, "얼마나 깊을까?")
    if .55 < u < 2.1: big(h, 236, 300, "쑤욱", CREAM[2], 2)
    if u > 2.5: tag(h, at("c", i, t, "top"), (206, 206), "산 800~1,300m"); tag(h, at("c", i, t, "bot"), (186, 452), "바닥 400~500m")
def o4(h, t):
    u = t - T4; i = fr(t, T4, 68); card(h, t, 4, T4 + .1, "운석 충돌 증거는?", "발견되지 않았다", L.RED, T4 + BACK + .15, "찾아보자")
    if .5 < u < 1.6: big(h, 62, 262, "여기?", CREAM[2], 2)
    if 1.7 < u < 2.6: big(h, 62, 262, "저기?", CREAM[2], 2)
    if u > BACK + .3: big(h, 90, 420, "없다!", GOLD[1], 4 if u < BACK + .42 else 3)
def o5(h, t):
    u = t - T5; i = fr(t, T5, 68); card(h, t, 5, T5 + .1, "누가 가운데만", "파냈을까?", L.RED)
    if .4 < u < 1.4: big(h, 160, 240, "싹둑!", CREAM[2], 3 if u > .52 else 4)
    if u > 1.9: x, y = at("e", i, t, "c"); big(h, x, y + 14 + 4 * math.sin(t * 7), "?", GOLD[1], 3)
    if u > 2.4: chip(h, t, T5 + 2.4, "운석이 아니면 무엇이 깎았을까?", 22, 206)
def o6(h, t):
    u = t - T6; card(h, t, 6, T6 + .1, "둘레와 가운데는", "서로 다른 돌!", L.RED, T6 + 1.05, "돌을 칠해 보면")
    if T6 + 1.1 < t < TR - .1: tag(h, ep.at(t, *A("f")["c"]), (110, 440), "가운데가 다르다")
    if t > TR + .3: i = fr(t, TR, 42); tag(h, at("r", i, t, "g1"), (22, 424), "둘레: 편마암")
    if t > TR + .8: i = fr(t, TR, 42); tag(h, at("r", i, t, "g2"), (190, 440), "가운데: 화강암")
def o7(h, t):
    u = t - T7; i = fr(t, T7, 60); card(h, t, 7, T7 + .1, "더 유력한 답은", "차별침식", L.RED, T7 + 1.55, "비와 바람?")
    if u < .85: big(h, 170, 226, "되감기", CREAM[2], 2)
    if RAIN + .1 < u < 1.75: big(h, 90, 206, "쏴아아", CREAM[2], 2)
    if 1.55 < u < 2.55: tag(h, at("g", i, t, "bl"), (22, 440), "틈으로 물이 스민다")
    if u > 2.6: chip(h, t, T7 + 2.6, "신기한 우리 땅은 프로필에 더 있다")
def o8(h, t):
    u = t - T8; i = fr(t, T8, 53); card(h, t, 8, T8 + .1, "약한 가운데만 깎여", "둘레만 남았다", L.RED)
    if u < 1.3: big(h, 160, 206, "아주 오랜 시간", CREAM[2], 1); big(h, 160, 428, "휘리릭", GOLD[1], 2)
    if u > 1.5: tag(h, at("h", i, t, "l"), (22, 206), "단단한 둘레"); tag(h, at("h", i, t, "c"), (196, 206), "내려앉은 자리에 밭")
def o9(h, t):
    u = t - T9; card(h, t, 9, T9 + .1, "이 땅을 도는 둘레길", "약 73km", L.RED)
    if .2 < u < STAR + .5: n = int(73 * out_cubic(seg(u, .2, 1.0))); big(h, 230, 420, f"{n}km", GOLD[1], 2)
    if u > STAR + .5: chip(h, t, T9 + STAR + .5, "어? 저건...", 22, 206)
P1 = lambda t, ts, k=.05: sum(k * math.exp(-(t - a) * 9) for a in ts if t >= a)
ep.scenes = [(0, s1, lambda t: (180, 340, 1.0 + P1(t, (HIT,), .10) + .06 * seg(t, 1.2, T2)), o1), (T2, s2, lambda t: (180, 330, 1.0 + (.05 * seg(t, T2, TM) if t < TM else .05 * seg(t, TM, T3))), o2), (T3, s3, lambda t: (180, 330, 1.0 + P1(t, (T3 + 2.1,), .05) + .05 * seg(t, T3, T4)), o3),
             (T4, s4, lambda t: (180, 360, 1.0 + P1(t, (T4 + BACK + .3,), .05) + .06 * seg(t, T4, T5)), o4), (T5, s5, lambda t: (180, 340, 1.0 + P1(t, (T5 + .4,), .04) + .03 * seg(t, T5 + 1, T6)), o5), (T6, s6, lambda t: (180, 340, 1.03 + .02 * seg(t, T6, TR)) if t < TR else (180, 360, 1.0 + P1(t, (TR + .3, TR + .8), .03) + .05 * seg(t, TR, T7)), o6),
             (T7, s7, lambda t: (180, 340, 1.0 + P1(t, (T7 + 1.55,), .04) + .03 * seg(t, T7, T8)), o7), (T8, s8, lambda t: (180, 330, 1.0 + .04 * seg(t, T8, T9)), o8), (T9, s9, lambda t: (180, 340, 1.0 + .06 * seg(t, T9, T)), o9)]
ep.shakes = [(HIT, 3), (T3 + 2.1, 2), (T5 + .4, 2), (T6 + 1.05, 2)]
SFX = [(0, "launch_roar"), (.02, "whoosh_rise"), (HIT, "boom"), (HIT + .02, "hit_crunch"), (1.3, "whoosh_soft"), (2.0, "pop_8bit"), (2.7, "blip_soft"), (T2, "whoosh_soft"), (T2 + .2, "pop_low"), (T2 + .5, "blip"), (TM - .2, "whoosh_rise"), (TM + .5, "jingle_up"), (TM + 1.0, "blip"), (TM + 2.0, "pop_low"), (TM + 2.7, "blip_soft")]
SFX += [(T3, "whoosh_soft"), (T3 + .55, "whoosh_rise")] + [(T3 + .65 + .15 * k, "tick") for k in range(10)] + [(T3 + 2.1, "clank"), (T3 + 2.5, "blip"), (T3 + 3.2, "blip_soft"), (T4, "whoosh_soft"), (T4 + .5, "pop_low"), (T4 + 1.1, "tick"), (T4 + 1.7, "pop_low"), (T4 + 2.2, "tick"), (T4 + BACK - .2, "whoosh_soft"), (T4 + BACK + .3, "buzz_down"), (T4 + 3.6, "blip_soft"), (T4 + 4.1, "tick")]
SFX += [(T5, "whoosh_soft"), (T5 + .4, "zap"), (T5 + .43, "hit_crunch"), (T5 + 1.2, "whoosh_soft"), (T5 + 1.9, "pop_8bit"), (T5 + 2.4, "pop_low"), (T5 + 3.2, "blip_soft"), (T5 + 3.9, "tick"), (T6 + .1, "whoosh_rise"), (T6 + 1.05, "jingle_up"), (TR, "whoosh_soft"), (TR + .3, "clank"), (TR + .8, "clank"), (TR + 1.5, "blip"), (TR + 2.1, "blip_soft")]
SFX += [(T7, "whoosh_rise"), (T7 + .3, "zap"), (T7 + .95, "whoosh_soft"), (T7 + 1.2, "tick"), (T7 + 1.55, "jingle_up"), (T7 + 2.0, "whoosh_soft"), (T7 + 2.6, "pop_low"), (T7 + 3.2, "blip_soft"), (T8, "whoosh_rise"), (T8 + .4, "tick"), (T8 + .7, "tick"), (T8 + 1.0, "tick"), (T8 + 1.3, "pop_8bit"), (T8 + 1.6, "coin_get"), (T8 + 2.1, "coin_get"), (T8 + 2.7, "blip_soft"), (T9, "whoosh_soft")] + [(T9 + .2 + .16 * k, "tick") for k in range(5)] + [(T9 + STAR, "coin_get"), (T9 + 1.6, "pop_low"), (T9 + 2.1, "whoosh_rise"), (T9 + 2.6, "launch_roar")]
SFX.sort()
def frame(t):
    out = ep.frame(t); return px.dissolve(out, ep.frame(0), seg(t, T - .10, T)) if t > T - .10 else out

# ---------------- 점검 도구(그대로 둔다) ----------------
def _look(t):
    try: return px.safe_view(frame(t)).resize((W, H), 0)
    except Exception as e: return f"{t}초: {type(e).__name__} {str(e)[:160]}"
def _lab(k):
    r = []; bl = Image.new("RGB", (W, H), (90, 90, 90))
    for i in range(k, int(T * 30), 4):
        try: px.overlay(bl.copy(), i / 30, ep.sc(i / 30)[3])
        except Exception as e: r.append(f"{i / 30:.2f}초 {str(e)[:120]}")
    return r
def _sheet(R, f, c=6):
    [print(r) for r in R if isinstance(r, str)]; R = [r for r in R if not isinstance(r, str)]; os.makedirs(f"out/{ID}", exist_ok=True)
    if R: s = Image.new("RGB", (366 * min(c, len(R)), 646 * -(-len(R) // c))); [s.paste(r, (i % c * 366, i // c * 646)) for i, r in enumerate(R)]; s.save(f"out/{ID}/{f}"); print(f"out/{ID}/{f}")
def _video(ts):
    import subprocess as sp
    v = f"out/{ID}/{ID}.mp4"; go = lambda *a: ["ffmpeg", "-loglevel", "error", *a, "-vf", "scale=360:640:flags=neighbor", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]; n = W * H * 3
    _sheet([Image.frombytes("RGB", (W, H), sp.run(go("-ss", str(t), "-i", v, "-frames:v", "1"), capture_output=True).stdout) for t in ts], "video.png"); p = sp.Popen(go("-i", v), stdout=sp.PIPE); B, F, k = [], [], 0
    while len(b := p.stdout.read(n)) == n:
        B = (B + [np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.int16)])[-3:]; k += 1
        if len(B) == 3: F.append((float(((np.abs(B[1] - B[0]).max(-1) > 40) & (np.abs(B[2] - B[0]).max(-1) < 12)).mean() * 100), round((k - 2) / 30, 2)))
        if min(B[-1][:, 0].max(), B[-1][:, -1].max(), B[-1][0].max(), B[-1][-1].max()) < 14: print("화면 끝이 검다:", round((k - 1) / 30, 2), "초")
    print("깜빡임 % 큰 순서(4 넘으면 그 순간을 연속 프레임으로 볼 것):", [(round(a, 1), t) for a, t in sorted(F, reverse=True)[:6]])
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor as Pool
    a = sys.argv; ts = [float(x) for x in a[2:]]
    if "--look" in a:
        with Pool(3) as p: _sheet(list(p.map(_look, ts)), "look.png")
    elif "--labels" in a:
        with Pool(4) as p: R = sum(p.map(_lab, range(4)), [])
        print(f"글자 문제 {len(R)}곳", *R[:12], sep="\n")
    elif "--video" in a: _video(ts)
    else: px.render_video(frame, T, f"out/{ID}", ID, SFX, (), bgm=BGM, only=ts if "--preview" in a else None); print("done", ID)
