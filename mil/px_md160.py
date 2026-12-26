"""MD160 배가 모래밭 위로 달려 올라온다? — 공기부양정(미 해군 LCAC)의 고무 치마·부양 팬·공기 방석. 3D는 assets_px_lcac.py, 재질 색은 px_ac_mat.py.
사용: python -X utf8 mil/px_md160.py --look 초 … | --labels | --preview 초 … | --video 초 …    본 렌더는 python -X utf8 mil/px_finish.py MD160"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px
import px_tone; px_tone.day()
from px_kit3 import *
import px_ppl as PP, px_ac_mat as CM; CM.setup(); L.RAMP["teal"] = ((50, 62, 40), (104, 118, 66), (176, 184, 112))      # 청록 상자는 바다에 묻혀 올리브색으로
px.SAFE = True
ID = os.path.basename(__file__)[3:-3].upper(); D = f"px3/{ID}"; T = 36.0; BGM = "march"
ep = Ep(ID, T, D, colors=60); A = ep.anc
T2, T3, T4, T5, T6, T7, T8, T9 = 3.5, 8.0, 12.0, 16.5, 21.0, 25.5, 29.5, 33.0; F = 15
K0 = lambda n, i: f"{n}{i:03d}"
fr = lambda t, t0, n, fps=F: max(0, min(n - 1, int((t - t0) * fps + 1e-6)))
WH = ((96, 138, 160), (164, 196, 206), (222, 234, 232), (252, 252, 246)); DU = ((128, 94, 58), (176, 136, 86), (218, 184, 128), (246, 226, 180)); AIRC = ((226, 150, 50), (255, 214, 104), (255, 250, 222))
# ---------------- 바탕과 3D 층 ----------------
@lru_cache(12)
def sky_(hz, sh): im = L.sky(hz, 5, drift=sh).copy(); return im
@lru_cache(48)
def tn(q):
    """3D → (도트 그림, 재질, 밝기)"""
    r, cls, s = L.toon3(D, q, bands=(.38, .74), grime=.05); a = np.array(r)
    for sl in ((slice(None), 0), (0, slice(None)), (slice(None), -1), (-1, slice(None))): a[sl][..., 3] = np.where((a[sl][..., :3] == INK).all(-1), 0, a[sl][..., 3])
    return a, cls, s
@lru_cache(48)
def craft(q):
    """배만 가리는 마스크(땅·물·하늘 제외)"""
    a, cls, _ = tn(q); return (a[..., 3] > 0) & ~np.isin(cls, ("sd", "sw", "water", "wf", "grn", "grass", "boot", "rkk", "nv", "nv2", "air", "soil"))
def ground(a, cls, s, hz, dx=0.0):
    """모래에 바람 물결무늬와 알갱이를 얹는다(먼 곳은 촘촘하게)"""
    a = a.copy(); m = np.isin(cls, ("sd", "sw")) & (a[..., 3] > 0) & ~(a[..., :3] == INK).all(-1); z = np.clip(YS - hz, 3, None); X = (XS - 180) / z * 60 + dx; w = 5200 / z; n = L.fbm(X / 9 + 40, w / 9, 7); rp = np.sin(w * 1.15 + n * 9 + X * .10) * .5 + .5; v = s + (n - .5) * .50 + (rp - .62) * .42 * np.clip((z - 30) / 90, 0, 1) - .02
    for c in ("sd", "sw"): k = m & (cls == c); a[k, :3] = L.steps(np.clip(v, 0, 1), L.RAMP[c], .5)[k]
    g = m & (L.fbm(X * 1.7 + 3, w * 1.7, 15, 2) > .80); a[g, :3] = np.where((s > .4)[g][:, None], (246, 226, 180), (128, 94, 58)); return a
def lay(q, t, dx=0.0, gx=0.0, swell=1.0, dr=6.0):
    """하늘 + 살아 있는 바다 + 모래 결이 있는 3D 한 장. dx=물이 흐른 거리, gx=땅이 흐른 거리"""
    a, cls, s = tn(q); hz = int(max(20, min(600, A(q)["hz"][1]))); im = sky_(hz, int(t * dr)).copy(); g = Image.fromarray(ground(a, cls, s, hz, gx)); im.paste(g, (0, 0), g); w = (cls == "water") & (a[..., 3] > 0)
    if w.any():
        sh = w & (s < .33); im = L.ocean(im, hz, t, dx, 70, 2400, swell, w, sh); cm = (a[..., 3] > 0) & ~w & np.isin(cls, ("sd", "sw"))
        if cm.any():
            n = L.fbm((XS + t * 6) / 22, YS / 9, 6, 3); R_ = 9 * (.75 + .45 * math.sin(t * 1.5)); near = np.zeros_like(w)
            for k in range(1, 16): near |= np.roll(cm, -k, 0) & (k < R_ * (.4 + 1.3 * n))
            m = w & near & (YS > hz + 14); im = L.put(im, (176, 204, 200), m); im = L.put(im, (236, 240, 226), m & (n + (BT - .5) * .5 > .46))
        d = (YS >= hz) & (YS < hz + 2) & w; im = L.put(im, (150, 178, 168), d)
    return im
def paste(im, q, mask): a = tn(q)[0]; o = np.array(im); o[mask] = a[mask][:, :3]; return Image.fromarray(o)
def puffs(im, P, t, cols, seed=3, dens=1.15): P = [(x, y, r) for x, y, r in P if r > 1.5 and -60 < x < 420 and 0 < y < 700]; return L.smoke(im, P, seed, cols, dens, 11, t=t) if P else im
def row(a, key, n, m, r, t, z, rise=0.0, dx=0.0, dy=0.0):
    """앵커 key0~key(n-1) 사이를 m개로 촘촘히 채운 뭉치. 뭉치마다 부풀었다 스러지며 위로 오른다"""
    P = np.array([a[f"{key}{j}"][:2] for j in range(n)], float); o = []; rn = random.Random(z * 31 + n)
    for j in range(m):
        u = j / max(1, m - 1) * (n - 1); x, y = np.interp(u, range(n), P[:, 0]), np.interp(u, range(n), P[:, 1]); q = (t * rn.uniform(1.3, 2.0) + rn.random()) % 1; k = r(u) * rn.uniform(.75, 1.2); o.append((x + dx * (.3 + q) + rn.uniform(-4, 4), y + dy - rise * q * k, k * (.62 + .55 * math.sin(math.pi * min(1, q * 1.15 + .12)))))
    return o
def mist(im, q, t, cols, k=1.0, far=True, tr=1.0, front=.55, seed=3, side="r"):
    """치마 밑으로 새어 나온 바람이 일으킨 물안개·모래바람: 뒤쪽 → 배 → 앞쪽 순서로 겹친다. 뒤로 갈수록 크고 앞은 낮게 깔린다"""
    a = A(q); w = lambda j, z: math.sin(t * 7 + j * 2.1 + z) * 3; o = "l" if side == "r" else "r"
    if far:
        im = puffs(im, row(a, o, 8, 16, lambda u: 15 * k, t, 1, 1.0, 5, -5), t, cols, seed)
        if tr: im = puffs(im, [(a[f"t{e}{j}"][0] + w(j, 3), a[f"t{e}{j}"][1] - 5 - 3.2 * j * k, (13 + 4.4 * j) * k * tr) for j in range(8, -1, -1) for e in "lmr" if f"t{e}{j}" in a], t, cols, seed + 1, 1.0)
        im = paste(im, q, craft(q))
    im = puffs(im, row(a, side, 8, 24, lambda u: (17 - 1.35 * u) * k, t, 2, .9, -12, 2), t, cols, seed + 2)
    im = puffs(im, row(a, "f", 7, 20, lambda u: 9.5 * k * front, t, 3, .5, 0, 4), t, cols, seed + 3)
    return puffs(im, row(a, side, 8, 16, lambda u: (10 - .9 * u) * k, t, 4, .3, -16, 8), t, cols, seed + 4)
def drops(im, q, t, keys, cols, n=12, sp=(40, 120), g=190.0, seed=4):
    """치마 밑에서 바깥으로 튀는 물방울·모래알: 배에서 계속 나온다"""
    a = A(q); d = ImageDraw.Draw(im); rn = random.Random(seed); c = a["c"]
    for k in keys:
        x, y = a[k][:2]; sg = 1 if x > c[0] else -1
        for _ in range(n):
            p, v, e, z = rn.random(), rn.uniform(*sp), rn.uniform(-.2, 1.0), rn.random(); u = (t * rn.uniform(1.1, 1.8) + p) % 1; X = x + sg * v * e * u; Y = y - v * .75 * u + g * .5 * u * u
            if Y < y + 14: s = 1 + (z > .55); d.rectangle([X, Y, X + s, Y + s], fill=cols[2 + (z > .4)])
    return im
def wind(im, P, t, n=9, sp=1.0, seed=2, wd=2, ln=.10, cols=AIRC):
    """바람 줄기: 길 P를 따라 흐르는 짧은 줄(노란 빛 = 공기)"""
    P = np.array([p[:2] for p in P], float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; dr = ImageDraw.Draw(im); rn = random.Random(seed)
    if d[-1] < 4: return im
    at = lambda u: (np.interp(u * d[-1], d, P[:, 0]), np.interp(u * d[-1], d, P[:, 1]))
    for k in range(n):
        o = rn.uniform(-5, 5); u = (t * sp * rn.uniform(.8, 1.2) + k / n) % 1; q = [at(max(0, u - ln * j / 4)) for j in range(5)]; q = [(x + o, y + o * .3) for x, y in q]; dr.line(q, fill=(122, 74, 26), width=wd + 2); dr.line(q, fill=cols[1], width=wd); x, y = q[0]; dr.rectangle([x - 1, y - 1, x + 1, y + 1], fill=cols[2])
    return im
def arrow(im, x0, y0, x1, y1, c=AIRC[1], c2=AIRC[2], w=5):
    l = math.hypot(x1 - x0, y1 - y0)
    if l < 8: return im
    d = ImageDraw.Draw(im); ux, uy = (x1 - x0) / l, (y1 - y0) / l; h = min(12, l * .6); bx, by = x1 - ux * h, y1 - uy * h
    for e, col in ((2, INK), (0, c)): d.line([x0, y0, bx, by], fill=col, width=w + e * 2); d.polygon([(x1 + ux * e * 1.6, y1 + uy * e * 1.6), (bx - uy * (h * .62 + e) - ux * e, by + ux * (h * .62 + e) - uy * e), (bx + uy * (h * .62 + e) - ux * e, by - ux * (h * .62 + e) - uy * e)], fill=col)
    d.line([x0 + uy * 1.2, y0 - ux * 1.2, bx + uy * 1.2, by - ux * 1.2], fill=c2, width=1); return im
# ---------------- 1 바다에서 모래밭으로 ----------------
def s1(t):
    i = fr(t, 0, 54); q = K0("a", i); u = i / F; im = lay(q, t, -t * 26, u * 12); k = seg(u, .9, 1.9); im = mist(im, q, t, WH if k < .5 else DU, 1.25 - .15 * k, True, 1.0 - .35 * k, .8); im = drops(im, q, t, ("f1", "f2", "f3", "f4", "r5", "r3"), WH if k < .5 else DU, 11)
    if .25 < k < .95: im = drops(im, q, t, ("f2", "f3", "f4", "r6"), WH, 10, (60, 170), 220, 9)
    return L.dust(im, t, 18, 5, 330, 620, -30, (WH[3], DU[3], CREAM[1]))
# ---------------- 2 고무 치마 ----------------
def s2(t): q = K0("b", fr(t, T2, 68)); im = lay(q, t, -t * 30); im = mist(im, q, t, WH, .82, True, 0, .5, 7); return drops(im, q, t, ("f1", "f2", "f3", "f4", "r4", "r2"), WH, 8, (30, 90))
# ---------------- 3 모래 언덕 ----------------
def s3(t):
    u = t - T3; i = fr(t, T3, 60); q = K0("c", i); im = lay(q, t); im = mist(im, q, t, DU, .95, True, .7, .8, 5); im = drops(im, q, t, ("f1", "f2", "f3", "f4", "f5", "r4"), DU, 10)
    return L.dust(im, t, 26, 6, 340, 620, -36, (DU[3], DU[2], CREAM[1]))
# ---------------- 4 프로펠러 ----------------
def s4(t):
    u = t - T4; i = fr(t, T4, 68); q = K0("d", i); a = A(q); k = seg(u, .5, 1.7); im = lay(q, t, t * (4 + 26 * k)); im = puffs(im, row(a, "b", 5, 22, lambda u: 8 + 12 * k, t, 5, .5, -8, 10), t, WH, 5); im = puffs(im, row(a, "r", 6, 14, lambda u: 11 * (.5 + .5 * k), t, 6, .6, 6, 0), t, WH, 6)
    if k > .1:                                                                                            # 덮개 뒤로 뿜는 바람: 고리가 커지며 이쪽으로 밀려온다
        d = ImageDraw.Draw(im)
        for e in "01":
            x, y = a["p" + e][:2]; r = math.hypot(x - a["e" + e][0], y - a["e" + e][1])
            for j in range(4):
                v = (t * 1.5 * (.5 + .5 * k) + j / 4) % 1; R0 = r * (.92 + .75 * v); X, Y = x - 34 * v, y + 24 * v; sw = t * 260 + j * 80
                for g in range(0, 360, 60): z0 = sw + g; ln = 38 * (1 - .55 * v); b = [X - R0 * .93, Y - R0, X + R0 * .93, Y + R0]; w = 3 if v < .5 else 2; d.arc(b, z0, z0 + ln, fill=(70, 112, 134), width=w + 1); d.arc(b, z0 + 2, z0 + ln - 2, fill=(252, 252, 246) if v < .6 else (214, 230, 232), width=w - 1)
    return im
# ---------------- 5 배 속 팬 ----------------
def s5(t):
    u = t - T5; i = fr(t, T5, 68); q = K0("e", i); a = A(q); al, cls, s = tn(q); im = sky_(640, int(t * 8)).copy(); dk = (YS > a["ot"][1]); g = Image.fromarray(al); im.paste(g, (0, 0), g); k = seg(u, 1.1, 2.4); f, r = a["fn"], abs(a["fr"][0] - a["fn"][0]); x, y = f[:2]
    if k > 0:
        n = 1 + int(6 * k)
        for e in (-1, 0, 1): im = wind(im, [(x + e * r * .9, y - r * 2.9), (x + e * r * .55, y - r * 2.0), (x + e * r * .42, y - r * 1.35), (x + e * r * .28, y - r * .6)], t, n, .55 + .5 * k, 3 + e)
        c = [(x + r * 1.12 * math.cos(w), y + r * 1.12 * math.sin(w)) for w in np.linspace(math.radians(-60), math.radians(-215), 12)]; im = wind(im, c + [(x - r * .72, y + r * 1.1), (x - r * .30, a["ot"][1]), (x - r * .1, a["dn"][1]), (x, a["dk"][1] + 30)], t, n, .45 + .4 * k, 7)
        im = wind(im, [(x + r * .3, y + r * .9), (x + r * .42, a["ot"][1]), (x + r * .32, a["dn"][1]), (x + r * .15, a["dk"][1] + 40)], t, n, .6 + .5 * k, 9); im = wind(im, [(x, y + r * .95), (x + r * .05, a["ot"][1]), (x - r * .1, a["dk"][1] + 50)], t, n, .7 + .5 * k, 12)
    return L.dust(im, t, 16, 8, 200, 600, -8, (CREAM[1], AIRC[1], CREAM[2]))
# ---------------- 6 키가 커진다 ----------------
def up6(t): u = fr(t, T6, 68) / F; q = clamp((u - .75) / 1.75); return q * q * (3 - 2 * q)
def dash(im, x0, y0, x1, y1, t, c=AIRC[1]):
    d = ImageDraw.Draw(im); l = math.hypot(x1 - x0, y1 - y0); s = -(t * 14 % 9)
    while s < l:
        a, b = max(0, s), min(l, s + 5)
        if b > a: p = [(x0 + (x1 - x0) * v / l, y0 + (y1 - y0) * v / l) for v in (a, b)]; d.line(p, fill=INK, width=4); d.line(p, fill=c, width=2)
        s += 9
    return im
def s6(t):
    u = t - T6; i = fr(t, T6, 68); q = K0("f", i); a = A(q); im = lay(q, t); v = up6(t); k = math.sin(math.pi * clamp((u - .6) / 2.3)) ** .7 if .6 < u < 2.9 else 0; k = max(k, .42 * seg(u, 2.2, 2.9))
    if k > 0: im = mist(im, q, t, DU, .95 * k, True, 0, .9, 5); im = drops(im, q, t, ("f1", "f2", "f3", "f4", "f5", "r4", "r2"), DU, int(3 + 9 * k))
    im = dash(im, a["mt"][0], a["mt"][1], a["rl"][0] - 14, a["rl"][1], t)
    if v > .06: x = a["r58"][0] - 16; d = ImageDraw.Draw(im); y0, y1 = a["r58"][1], a["rl"][1]; im = arrow(im, x, y0, x, y1, (226, 60, 44), (255, 160, 120), 5) if y0 - y1 > 9 else im
    return L.dust(im, t, 18, 5, 330, 620, -14, (DU[3], CREAM[1]))
# ---------------- 7 공기 방석 ----------------
def s7(t):
    u = t - T7; i = fr(t, T7, 60); q = K0("g", i); a = A(q); al, cls, s = tn(q); hz = int(a["hz"][1]); im = sky_(hz, int(t * 6)).copy(); al = al.copy(); wf = (cls == "wf") & (al[..., 3] > 0); y0 = a["wl"][1]; c1 = L.fbm((XS + t * 9) / 30, (YS - t * 5) / 11, 5); c2 = L.fbm((XS - YS * .5 + t * 16) / 26, YS * 0 + 2 + t * .3, 9, 3); v = .85 - (YS - y0) / 330 + (c1 - .5) * .5 + np.clip(c2 - .52, 0, 1) * 1.6 * np.clip(1 - (YS - y0) / 260, 0, 1); al[wf, :3] = L.steps(np.clip(v, 0, 1), ((14, 44, 78), (20, 64, 102), (30, 92, 130), (66, 138, 166)), .6)[wf]; ar = (cls == "air") & (al[..., 3] > 0); n = L.fbm((XS + t * 20) / 24, (YS + t * 34) / 12, 4); al[ar, :3] = L.steps(np.clip(.62 + (n - .5) * 1.3, 0, 1), ((206, 214, 170), (232, 236, 196), (252, 248, 220)), .6)[ar]
    g = Image.fromarray(al); im.paste(g, (0, 0), g); w = (cls == "water") & (al[..., 3] > 0); im = L.ocean(im, hz, t, 0, 70, 2400, .8, w); d = (np.abs(YS - y0 - 1.5 * np.sin(XS / 14 + t * 4)) < 1.6) & ~craft(q) & ~ar; im = L.put(im, (222, 238, 232), d & (YS > hz)); up = clamp((i / F - .55) / 1.7); k = seg(u, .35, .9)
    im = L.bubbles(im, t, 180, int(y0) + 20, 640) if False else im; dd = ImageDraw.Draw(im); rn = random.Random(5)
    for _ in range(26): x = rn.uniform(8, 352); p = (t * rn.uniform(.12, .3) + rn.random()) % 1; y = 640 - (640 - y0 - 8) * p; r = rn.choice((1, 1, 2, 3)); dd.ellipse([x - r, y - r, x + r, y + r], outline=(150, 204, 214))
    if k > 0:
        zb, yw = a["cb"][1], a["wl"][1]
        for e in (-1, 1):
            nx, ny = a[f"n{e}"][:2]; wx, wy = a[f"w{e}"][:2]; ox, oy = a[f"o{e}"][:2]; m = (yw + zb) / 2
            for o in (-7, 6): im = wind(im, [(nx + o * 2, ny - 34), (nx + o, ny - 6), (wx + o * .8, wy - 16)], t, 3, 1.0, 3 + o); im = wind(im, [(wx + o, wy + 18), (ox + o, oy), (ox + o * .5 - e * 6, max(oy + 4, yw - 8))], t, 3, 1.1, 5 + o)
            if yw - zb > 14: im = wind(im, [(ox - e * 6, oy + 6), (ox - e * 30, m + 6), (180 - e * 22, m)], t, 5, .7, 11 + e)
            if up > .55: j = seg(up, .55, .95); x, y = a[f"e{e}"][:2]; im = puffs(im, [(x + e * (4 + 11 * z), y - 2 - 4.5 * z + 2 * math.sin(t * 8 + z), (5 + 3.2 * z) * j) for z in range(4)], t, WH, 4 + e); im = wind(im, [(x - e * 16, y - 3), (x + e * 6, y - 1), (x + e * 34, y - 12)], t, 3, 1.6, 15 + e, 1)
        if up > .35:
            j = seg(up, .35, .8)
            for x in (128, 180, 232): b = 3 * math.sin(t * 6 + x); im = arrow(im, x, yw - 5, x, yw - 5 - (yw - zb - 11) * (.55 + .45 * j) + b * .5, (232, 112, 40), (255, 210, 140), 5)
    return im
# ---------------- 8 해안 열 칸 ----------------
H0, DT = 2, 5.6
def got(t): """지금까지 배가 올라선 칸 수(0~7) + 마지막 조금"""; i = (t - T8) * F; return clamp((i - H0) / DT - .55 + 1, 0, 7), seg(t, T8 + 2.75, T8 + 3.0)
def s8(t):
    u = t - T8; i = fr(t, T8, 54); q = K0("h", i); a = A(q); al, cls, s = tn(q); al = al.copy(); w = (cls == "water") & (al[..., 3] > 0); n = L.fbm((XS + t * 14) / 16, (YS + 4 * math.sin(t * 2)) / 5, 6, 3); al[w, :3] = L.steps(np.clip(s * .5 + (n - .30) * .9, 0, 1), ((30, 84, 118), (52, 122, 152), (104, 172, 188), (220, 238, 232)), .5)[w]; im = Image.fromarray(al[..., :3]); g, z = got(t); P = lambda k, c: np.array(a[f"k{k}{c}"][:2]); d = ImageDraw.Draw(im); gm = np.asarray(im).copy()
    for k in range(8):                                                                                  # 닿은 칸은 초록 테두리와 확인 표시
        v = seg(g, k, k + .5) if k < 7 else z
        if v <= 0: continue
        c = [P(k, j) for j in range(4)]; f = 1 if k < 7 else .16; pts = [c[0], c[0] + (c[1] - c[0]) * f, c[3] + (c[2] - c[3]) * f, c[3]]; pp = [tuple(p) for p in pts] + [tuple(pts[0])]; d.line(pp, fill=INK, width=7); d.line(pp, fill=(255, 250, 210) if v < .6 else (92, 206, 74), width=4)
        if k < 7: x, y = (c[2] + (c[0] - c[2]) * .12 + np.array((-9, 6))); r = 8 if v < .6 else 7; d.ellipse([x - r, y - r, x + r, y + r], fill=(46, 140, 58), outline=INK, width=1); d.line([x - 4, y, x - 1, y + 3, x + 4, y - 3], fill=(252, 252, 246), width=2)
    m = craft(q) & ~np.isin(cls, ("cream", "yel", "hl")) if False else None; x, y = a["cr"][:2]; im = puffs(im, [(x + 16 * math.cos(e * 1.05 + t), y + 9 + 5 * math.sin(e * 1.05 + t), 5) for e in range(6)], t, WH, 3) if g < 6.9 else im; cr = tn(q)[1]; box = (np.abs(XS - x) < 30) & (np.abs(YS - y) < 24) & np.isin(cr, ("rb", "rb2", "hd", "hl", "dkk", "gls", "org", "blk", "exh", "rdd")); im = paste(im, q, box); return im
# ---------------- 9 솔개 ----------------
TJ = .55
def s9(t):
    u = t - T9; i = fr(t, T9, 45); q = K0("i", i); im = lay(q, t, -t * 24); k = seg(u, .2, 1.1); im = mist(im, q, t, WH, .45 + .75 * k, True, .55 + .5 * k, .8, 6); im = drops(im, q, t, ("f1", "f2", "f3", "f4", "r5"), WH, int(3 + 9 * k)); w = seg(t, T - TJ, T)
    if w > 0:                                                                                               # 물보라가 화면을 쓸고 지나가면 첫 장면
        e = -70 + 500 * w; n = L.fbm(XS / 26, (YS + t * 40) / 26, 8); ed = e + (n - .5) * 90; nx = s1(0); o = np.where((XS < ed - 34)[..., None], np.asarray(nx), np.asarray(im)); b = (XS >= ed - 34) & (XS < ed + 30); v = np.clip(1 - np.abs(XS - ed) / 40 + (L.fbm(XS / 9, (YS - t * 60) / 9, 3) - .5), 0, 1); o[b] = L.steps(v, WH, .5)[b]; im = Image.fromarray(o.astype(np.uint8))
    return im

# ---------------- 글자(고정층) ----------------
def card(h, t, no, t0, small, large, c=INK, t1=None, hold="?"):
    px._NUM["34,326"] = no; k = pop(t, t0); d = px.sign(h, [34, 104 + k, 326, 188 + k], None); px.text(d, (190, 114 + k), small, INK, FB22, "mt"); on = t1 is None or t >= t1; k2 = pop(t, t1) if t1 is not None and on else 0; px.text(d, (180, 150 + k + k2), large if on else hold, c if on else INK, FB22, "mt")
at = lambda n, i, t, k: ep.at(t, *A(K0(n, i))[k][:2])
def chip(h, t, t0, s, x=22, y=462): px.tag(h, (x, y + int(8 * (1 - out_cubic(seg(t, t0, t0 + .2))))), s)
def big(h, x, y, s, c, sc=2):
    """큰 외곽선 글자. 앱 안전 영역 안으로 자동으로 밀고, 넓으면 한 단계 줄인다"""
    l, tp, r, b = FB22.getbbox(s); R = 292 if y + (b - tp) * sc > 284 else 340
    while sc > 1 and (r - l) * sc > R - 20 - 6: sc -= 1
    w = (r - l) * sc / 2 + 4; y = min(y, 476 - (b - tp) * sc) if y > 300 else y; L.title(h, int(clamp(x, 20 + w, R - w)), int(y), s, c, sc)
CR = (255, 96, 76)
def o1(h, t):
    card(h, t, 1, -1, "배가 바다에서", "모래밭으로?", L.RED)
    if .2 < t < 1.15: big(h, 90, 204, "촤아!", CREAM[2], 3 if t > .3 else 4)
    if 1.35 < t < 2.5: big(h, 90, 204, "쑥!", GOLD[1], 3 if t > 1.45 else 4)
    if t > 2.0: chip(h, t, 2.0, "부딪히지도, 멈추지도 않는다")
def o2(h, t):
    u = t - T2; i = fr(t, T2, 68); card(h, t, 2, T2 + .1, "미 해군 LCAC", "공기부양 상륙정")
    if 1.0 < u: tag(h, at("b", i, t, "sk"), (30, 440), "검은 고무 치마")
    if 2.4 < u: tag(h, at("b", i, t, "pr"), (22, 214), "뒤에 큰 프로펠러 2개")
def o3(h, t):
    u = t - T3; i = fr(t, T3, 60); card(h, t, 3, T3 + .1, "모래 언덕도 쓱", "어떻게 가지?", L.RED)
    if .7 < u: big(h, 100, 204, "바퀴 0개", GOLD[1], 2)
    if 2.0 < u: chip(h, t, T3 + 2.0, "다리도, 무한궤도도 없다")
def o4(h, t):
    u = t - T4; i = fr(t, T4, 68); card(h, t, 4, T4 + .1, "LCAC 엔진 4개 중", "2개는 앞으로 밀기")
    if .9 < u < 2.0: big(h, 80, 206, "윙윙", CREAM[2], 2)
    if 1.6 < u: tag(h, at("d", i, t, "p0"), (120, 424), "프로펠러가 바람을 뒤로")
    if 3.0 < u: chip(h, t, T4 + 3.0, "그런데 이건 미는 힘일 뿐이다")
def o5(h, t):
    u = t - T5; i = fr(t, T5, 68); a = A(K0("e", i)); card(h, t, 5, T5 + .1, "나머지 엔진 2개는", "뭘 할까?", L.RED)
    if .15 < u < .95: big(h, 70, 206, "철컥!", CREAM[2], 2)
    if 1.3 < u < 3.0: tag(h, ep.at(t, *a["fn"][:2]), (22, 424), "배 속에 숨은 팬")
    if 3.0 < u: tag(h, ep.at(t, *a["dk"][:2]), (22, 440), "바람이 바닥 아래로?")
def o6(h, t):
    u = t - T6; i = fr(t, T6, 68); a = A(K0("f", i)); v = up6(t); m = 5.8 + 2.1 * v; card(h, t, 6, T6 + .1, "LCAC 키가 쑥", f"{m:.1f}m", L.RED if v > 0 else INK)
    if .15 < u < .8: chip(h, t, T6 + .15, "바람 넣기 전: 납작한 치마")
    if .95 < u < 1.9: big(h, 90, 204, "부우욱!", GOLD[1], 2)
    if u > 2.3: big(h, 96, 204, "+2m", CR, 3 if u > 2.42 else 4)
    if u > 2.9: chip(h, t, T6 + 2.9, "치마가 빵처럼 부풀었다")
def o7(h, t):
    u = t - T7; i = fr(t, T7, 60); a = A(K0("g", i)); card(h, t, 7, T7 + .1, "배 밑에 가둔 바람", "공기 방석!", L.RED, T7 + 1.35, "무엇이 될까?")
    if 1.5 < u < 2.9: big(h, 180, 206, "둥실!", GOLD[1], 2)
    if 1.9 < u: x, y = a["e1"][:2]; tag(h, ep.at(t, x + 6, y - 2), (150, 432), "틈으로 새는 바람")
    if u > 2.3: chip(h, t, T7 + 2.3, "바다 위 장비 원리는 프로필에 더 있다", 22, 462)
def o8(h, t):
    u = t - T8; g, z = got(t); card(h, t, 8, T8 + .1, "LCAC가 닿는 해안", "세계의 70% 넘게" if z > 0 else f"10칸 중 {math.ceil(g - .01)}칸", L.RED if z > 0 else INK)
    if .15 < u < 1.35: chip(h, t, T8 + .15, "해안 10칸은 상상으로 만든 모형")
def o9(h, t):
    u = t - T9; i = fr(t, T9, 45); card(h, t, 9, T9 + .1, "우리 해군 솔개도", "공기부양 방식")
    if .35 < u < 1.5: tag(h, ep.at(t, *A(K0("i", i))["cab"][:2]), (22, 440), "솔개")
    if .2 < u < 1.3: x, y = A(K0("i", i))["ship"][:2]; tag(h, ep.at(t, x, y), (230, 206), "큰 수송함")
z = lambda t, a, b, z0, z1: z0 + (z1 - z0) * (.55 * out_cubic(seg(t, a, a + .9)) + .45 * seg(t, a, b))
ep.scenes = [(0, s1, lambda t: (180, 350, z(t, 0, T2, 1.10, 1.0)), o1), (T2, s2, lambda t: (180, 370, z(t, T2, T3, 1.0, 1.05)), o2), (T3, s3, lambda t: (180, 390, z(t, T3, T4, 1.06, 1.0)), o3), (T4, s4, lambda t: (180, 380, z(t, T4, T5, 1.0, 1.05)), o4), (T5, s5, lambda t: (180, 330, 1.0), o5), (T6, s6, lambda t: (180, 380, 1.0), o6), (T7, s7, lambda t: (180, 340, 1.0), o7), (T8, s8, lambda t: (180, 330, 1.0), o8), (T9, s9, lambda t: (180, 370, 1.0), o9)]
ep.shakes = [(.25, 3), (1.4, 2), (T3 + 1.7, 2), (T6 + 2.35, 2), (T9 + 1.1, 2)]
SFX = [(0, "whoosh_rise"), (.2, "boom"), (1.35, "whoosh_soft"), (2.0, "blip_soft"), (2.8, "whoosh_soft"), (T2, "whoosh_soft"), (T2 + .1, "pop_low"), (T2 + 1.0, "blip"), (T2 + 2.4, "blip"), (T2 + 3.5, "whoosh_soft"), (T3, "whoosh_soft"), (T3 + .7, "pop_8bit"), (T3 + 1.7, "hit_crunch"), (T3 + 2.0, "blip_soft"), (T3 + 3.1, "whoosh_soft"), (T4, "whoosh_soft"), (T4 + .5, "whoosh_rise"), (T4 + 1.6, "blip"), (T4 + 2.4, "tick"), (T4 + 3.0, "blip_soft"), (T4 + 3.8, "whoosh_soft"),
       (T5, "whoosh_soft"), (T5 + .25, "clank"), (T5 + 1.1, "whoosh_rise"), (T5 + 1.3, "blip"), (T5 + 2.2, "whoosh_soft"), (T5 + 3.0, "buzz_down"), (T5 + 3.9, "whoosh_soft"), (T6, "whoosh_soft"), (T6 + .15, "blip_soft"), (T6 + .75, "whoosh_rise"), *[(T6 + 1.0 + k * .22, "tick") for k in range(6)], (T6 + 2.35, "coin_get"), (T6 + 2.9, "pop_low"), (T6 + 3.8, "whoosh_soft"),
       (T7, "whoosh_soft"), (T7 + .55, "whoosh_rise"), (T7 + 1.35, "jingle_up"), (T7 + 1.9, "blip"), (T7 + 2.3, "blip_soft"), (T7 + 3.2, "whoosh_soft"), (T8, "whoosh_soft"), *[(T8 + (H0 + DT * (k + .3)) / F, "pop_8bit") for k in range(7)], (T8 + 2.75, "coin_get"), (T9, "whoosh_soft"), (T9 + .35, "blip"), (T9 + 1.1, "boom"), (T9 + 1.9, "whoosh_soft"), (T9 + 2.45, "whoosh_rise")]
frame = ep.frame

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
        with Pool(3) as p: _sheet(list(p.map(_look, ts)), f"look{os.environ.get("LK", "")}.png")
    elif "--labels" in a:
        with Pool(4) as p: R = sum(p.map(_lab, range(4)), [])
        print(f"글자 문제 {len(R)}곳", *R[:12], sep="\n")
    elif "--video" in a: _video(ts)
    else: px.render_video(frame, T, f"out/{ID}", ID, SFX, (), bgm=BGM, only=ts if "--preview" in a else None); print("done", ID)
