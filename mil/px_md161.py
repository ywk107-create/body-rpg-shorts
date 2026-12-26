"""MD161 잠망경인데 눈 댈 구멍이 없다? — 미 해군 버지니아급의 카메라 기둥(광전자 마스트). 3D는 assets_px_persc.py, 재질 색은 px_ps_mat.py.
사용: python -X utf8 mil/px_md161.py --look 초 … | --labels | --preview 초 … | --video 초 …    본 렌더는 python -X utf8 mil/px_finish.py MD161"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px
from px_kit3 import *
import px_ps_mat as CM; CM.setup()
px.SAFE = True
ID = os.path.basename(__file__)[3:-3].upper(); D = f"px3/{ID}"; T = 36.0; BGM = "recon"
ep = Ep(ID, T, D, colors=60); A = ep.anc
T2, T3, T4, T5, T6, T7, T8, T9 = 3.5, 8.0, 12.0, 16.5, 21.0, 25.5, 29.5, 33.0; F = 15
K0 = lambda n, i: f"{n}{i:03d}"
fr = lambda t, t0, n, fps=F: max(0, min(n - 1, int((t - t0) * fps + 1e-6)))
WT = ((40, 84, 110), (110, 164, 180), (222, 234, 226), (252, 252, 246)); LIT = ((226, 150, 50), (255, 214, 104), (255, 250, 222)); CR = (255, 96, 76)
# ---------------- 바탕과 3D 층 ----------------
@lru_cache(12)
def sky_(hz, sh): return L.sky(hz, 5, drift=sh).copy()
@lru_cache(48)
def tn(q):
    """3D → (도트 그림, 재질, 밝기)"""
    r, cls, s = L.toon3(D, q, bands=(.38, .74), grime=.05); a = np.array(r)
    for sl in ((slice(None), 0), (0, slice(None)), (slice(None), -1), (-1, slice(None))): a[sl][..., 3] = np.where((a[sl][..., :3] == INK).all(-1), 0, a[sl][..., 3])
    return a, cls, s
def lay(im, a): g = Image.fromarray(a); im.paste(g, (0, 0), g); return im
def warp(im, tex, c, m):
    """tex(그림)를 네 점 c(왼위·오위·오아래·왼아래) 자리에, 마스크 m 안에만"""
    h, w = tex.shape[:2]; S_ = [(0, 0), (w, 0), (w, h), (0, h)]; M = []; r = []
    for (x, y), (u, v) in zip(c, S_): M += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; r += [u, v]
    p = np.linalg.solve(np.array(M, float), np.array(r, float)); ys, xs = np.nonzero(m); d = p[6] * xs + p[7] * ys + 1; u = ((p[0] * xs + p[1] * ys + p[2]) / d).astype(int).clip(0, w - 1); v = ((p[3] * xs + p[4] * ys + p[5]) / d).astype(int).clip(0, h - 1); o = np.array(im); o[ys, xs] = tex[v, u]; return Image.fromarray(o)
def wind(im, P, t, n=9, sp=1.0, seed=2, wd=2, ln=.10, cols=LIT):
    """길 P를 따라 흐르는 짧은 빛 줄기"""
    P = np.array([p[:2] for p in P], float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; dr = ImageDraw.Draw(im); rn = random.Random(seed)
    if d[-1] < 4: return im
    at = lambda u: (np.interp(u * d[-1], d, P[:, 0]), np.interp(u * d[-1], d, P[:, 1]))
    for k in range(n):
        o = rn.uniform(-4, 4); u = (t * sp * rn.uniform(.85, 1.15) + k / n) % 1; q = [at(max(0, u - ln * j / 4)) for j in range(5)]; q = [(x + o, y + o) for x, y in q]; dr.line(q, fill=cols[1], width=wd); x, y = q[0]; dr.rectangle([x - 1, y - 1, x + 1, y + 1], fill=cols[2])
    return im
def splash(im, x, y, v, seed=5, k=1.0):
    """기둥이 물낯을 뚫을 때: 양옆으로 갈라지는 흰 물보라 + 튀는 물방울"""
    if not 0 < v < 1.1: return im
    rn = random.Random(seed); g = 1 - v / 1.1; im = L.smoke(im, [(x + e * (13 + 34 * v * f) * k, y - (52 * v - 60 * v * v) * f * k - 3, (9 * g + 1.5) * (.6 + .5 * f) * k) for e in (-1, 1) for f in (.25, .6, 1.0)], seed, WT, 1.1, 11, t=v); d = ImageDraw.Draw(im)
    for _ in range(26):
        a, s_ = rn.uniform(-1, 1), rn.uniform(60, 150); X = x + a * 62 * v * 1.5 + (12 if a > 0 else -12); Y = y - s_ * v + 150 * v * v
        if Y < y: z = 1 + (rn.random() > .6); d.rectangle([X, Y, X + z, Y + z], fill=WT[2 + (rn.random() > .5)])
    return im
# ---------------- 화면 속 바다(상상): 밤 / 희미한 빛을 키움 / 열 ----------------
HOT = dict(xor=.95, gun=.80, lns=.74, xwh=.56, xgr=.46, red=.44, teal=.38, blue=.34, mustard=.42, brick=.33, bor=.5)
IRON = ((10, 10, 34), (44, 20, 84), (110, 30, 116), (190, 50, 88), (238, 116, 44), (255, 206, 84), (255, 252, 226)); GRN = ((6, 20, 18), (14, 50, 40), (30, 96, 66), (74, 158, 96), (170, 228, 140), (236, 255, 210)); NIT = ((6, 8, 18), (10, 14, 28), (16, 22, 40), (26, 36, 56))
@lru_cache(24)
def view(ti, dx, mode, dim=False):
    """기둥 카메라가 보는 바다 360x225. ti=15분의 1초 단위, dx=배의 옆 자리"""
    t = ti / 15; hz = 306; a, cls, s = tn("k"); dy = int(round(3 * math.sin(t * 1.5))) + 6; im = sky_(hz, int(t * 5) + int(dx * .3)).copy(); im = L.ocean(im, hz, t, -dx * .5); a2, c2, s2 = shifted(a, dx, dy), np.roll(cls, (dy, int(dx)), (0, 1)), np.roll(s, (dy, int(dx)), (0, 1)); wl = A("k")["wl"][1] + dy - 6; a2[YS > wl + 2 * np.sin(XS / 9 + t * 4), 3] = 0; im = lay(im, a2); on = a2[..., 3] > 0
    ys = wl; bx_ = A("k")["st"][0] + dx, A("k")["bw"][0] + dx; im = L.foam(im, [(x, ys + 1, 5) for x in np.arange(bx_[0], bx_[1], 7)], t); fx, fy = A("k")["fun"][0] + dx, A("k")["fun"][1] + dy
    o = np.asarray(im).astype(np.float32).mean(-1) / 255; n = L.fbm((XS + t * 13) / 5, (YS - t * 9) / 3, int(t * 15) % 9)
    if mode == "night": v = o * .75 + (n - .5) * .2; r = L.steps(np.clip(v, 0, 1), NIT, .6)
    elif mode == "low": v = np.where(on, o * .75 + .30, o * .62 + .06) + (n - .5) * .26; r = L.steps(np.clip(v, 0, 1), GRN, .6)
    elif mode == "ir":
        h = np.where(YS < hz, .05 + .05 * L.fbm((XS + t * 5) / 40, YS / 14, 4), .17 + .14 * (L.fbm((XS + t * 9) / 26, YS / 5, 6) - .3)); u, iv = np.unique(c2, return_inverse=True); q = np.array([HOT.get(c, .4) for c in u])[iv.reshape(c2.shape)]; q = np.where((c2 == "xor") & (XS > A("k")["br"][0] + dx + 4), .42, q); h = np.where(on, q + (s2 - .5) * .10, h); eg = np.exp(-(((XS - (bx_[0] + 38)) / 34) ** 2 + ((YS - wl + 18) / 17) ** 2)); h = np.where(on, np.maximum(h, eg * .86), h)
        for k in range(7): p = (t * .5 + k / 7) % 1; g = np.exp(-(((XS - fx + 46 * p) / (7 + 13 * p)) ** 2 + ((YS - fy + 34 * p) / (6 + 8 * p)) ** 2)); h = np.maximum(h, g * (.86 - .55 * p))
        r = L.steps(np.clip(h + (n - .5) * .05, 0, 1), IRON, .6)
    else:
        for k in range(6): p = (t * .5 + k / 6) % 1; im = L.smoke(im, [(fx - 46 * p, fy - 30 * p, 4 + 7 * p)], k, t=t)
        r = np.array(im)
    r = np.array(r)[196:421].astype(np.uint8); return r
def scan(tx, t, c=(120, 220, 210), hair=True):
    """화면 장식: 가운데 십자와 네 귀 괄호(글자 없음)"""
    im = Image.fromarray(tx); d = ImageDraw.Draw(im); h, w = tx.shape[:2]
    if hair:
        cx, cy = w // 2, h // 2
        for e in (-1, 1): d.line([cx + e * 10, cy, cx + e * 26, cy], fill=c, width=2); d.line([cx, cy + e * 8, cx, cy + e * 18], fill=c, width=2)
        for x in range(20, w - 10, 20): k = int(x - t * 24 % 20); d.line([k, h - 10, k, h - (18 if (x // 20) % 3 == 0 else 14)], fill=c, width=2)
    for x, y in ((8, 8), (w - 9, 8), (8, h - 9), (w - 9, h - 9)): sx, sy = (1 if x < w / 2 else -1), (1 if y < h / 2 else -1); d.line([x, y, x + 18 * sx, y], fill=c, width=3); d.line([x, y, x, y + 14 * sy], fill=c, width=3)
    return np.asarray(im)
def screen(im, q, tex, on=1.0):
    """3D 화면(scr) 자리에 tex를 넣는다. on<1이면 가운데 줄에서 위아래로 켜진다"""
    a = A(q); al, cls, _ = tn(q); c = [a[f"s{k}"][:2] for k in range(4)]; m = (cls == "scr") & (al[..., 3] > 0) & ~(al[..., :3] == INK).all(-1)
    if on < 1:
        h, w = tex.shape[:2]; tex = tex.copy(); e = abs(np.arange(h) - h / 2) > h / 2 * on; tex[e] = (14, 28, 40)
        if on < .97: k = np.abs(np.abs(np.arange(h) - h / 2) - h / 2 * on) < 5; tex[k] = (236, 255, 246)
    return warp(im, tex, c, m)
def glow(im, q, c, r=150, k=.5):
    """화면 빛이 앞사람·장비를 물들인다"""
    a = A(q); x = sum(a[f"s{j}"][0] for j in range(4)) / 4; y = sum(a[f"s{j}"][1] for j in range(4)) / 4; al, cls, _ = tn(q); o = np.array(im); d = np.hypot(XS - x, YS - y) / r; m = (np.clip(1.25 - d, 0, 1) * k > BT) & (cls != "scr"); o[m] = (o[m] * .62 + np.array(c) * .38).astype(np.uint8); return Image.fromarray(o)
# ---------------- 1 허공을 잡는 손 ----------------
TV = 1.66
def ghost(im, t, k):
    """있어야 할 옛 잠망경의 점선 윤곽. k=1 또렷 → 0 흩어짐"""
    al = tn("p")[0][..., 3] > 0; e = al & ~(np.roll(al, 2, 0) & np.roll(al, -2, 0) & np.roll(al, 2, 1) & np.roll(al, -2, 1)); n = L.fbm(XS / 7, YS / 7, 9); dy = (1 - k) * 26; al, e = shifted(al, 0, -dy), shifted(e, 0, -dy); keep = n < .25 + k * .9
    im = L.put(im, LIT[0], al & ~e & keep & ((XS + YS + int(t * 30)) % 6 == 0) & (YS % 2 == 0)); return L.put(im, LIT[1] if int(t * 8) % 2 or k < 1 else LIT[2], e & keep & ((XS + YS - int(t * 40)) % 9 < 6))
def s1(t):
    i = fr(t, 0, 52); q = K0("a", i); im = Image.fromarray(tn(q)[0][..., :3]); on = seg(t, TV, TV + .22)
    if on > 0: im = screen(im, q, scan(view(int(t * 15), int(30 - 26 * (t - TV)), "day"), t), on); im = glow(im, q, (150, 224, 220), 170, .42 * on + .05 * math.sin(t * 9))
    g = 1 - seg(t, .34, .62); im = ghost(im, t, g) if g > 0 else im
    if .30 < t < .62: x, y = A(q)["md"][:2]; im = L.streaks(im, x + 8, y, 0, 360, 11, 12 + 60 * seg(t, .30, .5), 24 + 74 * seg(t, .30, .5), 5)
    return L.dust(im, t, 26, 5, 200, 620, -9, (LIT[1], CREAM[1], CREAM[2]))
def s1b(t):
    """마지막 장면 끝: 손을 뻗기 직전 0.8초"""
    v = t - T; q = K0("a", 52 + fr(t, T - 12 / F, 12)); im = Image.fromarray(tn(q)[0][..., :3]); k = seg(v, -.5, -.2); im = ghost(im, t, k) if k > 0 else im; return L.dust(im, v, 26, 5, 200, 620, -9, (LIT[1], CREAM[1], CREAM[2]))
# ---------------- 2 거울 두 장 ----------------
def s2(t):
    u = t - T2; q = K0("b", fr(t, T2, 68)); a = A(q); sf = int(a["sf"][1]); im = sky_(sf, int(t * 5)).copy(); im = L.under(im, sf, t); im = lay(im, tn(q)[0]); im = L.bubbles(im, t, 320, sf + 46, sf, 9, 26); o = np.asarray(im).copy(); wv = sf + 2.2 * np.sin(XS / 17 + t * 1.6); m = (np.abs(YS - wv) < 2) & ((XS < a["m0"][0] - 26) | (XS > a["m0"][0] + 26)); o[m] = CREAM[1]; im = Image.fromarray(o)
    P = [a["fun"][:2], a["wn"][:2], a["m0"][:2], a["m1"][:2], a["ey"][:2]]; d = np.r_[0, np.cumsum([math.dist(p, q_) for p, q_ in zip(P, P[1:])])]; L_ = d[-1] * in_out(seg(u, .35, 1.9)); pts = [p for p, e in zip(P, d) if e < L_] + [(np.interp(L_, d, [p[0] for p in P]), np.interp(L_, d, [p[1] for p in P]))]
    if L_ > 4:
        dr = ImageDraw.Draw(im)
        for w, c in ((11, LIT[0]), (7, LIT[1]), (3, LIT[2])): dr.line(pts, fill=c, width=w, joint="curve")
        x, y = pts[-1]; r = 5 + 2 * math.sin(t * 20); dr.ellipse([x - r, y - r, x + r, y + r], fill=LIT[2]) if L_ < d[-1] else None
        for k, e in ((2, d[2]), (3, d[3])):
            j = L_ - e
            if j > 0: x, y = P[k]; r = 9 + 3 * math.sin(t * 7 + k); [dr.line([x + math.cos(z) * (r - 2), y + math.sin(z) * (r - 2), x + math.cos(z) * (r + 7), y + math.sin(z) * (r + 7)], fill=LIT[2], width=2) for z in np.linspace(0, 6.28, 9)[:-1] + t]
        if L_ >= d[-1] - 1: im = wind(im, P, t, 9, .55, 4, 2, .05, (LIT[0], (255, 255, 255), (255, 255, 255)))
    return L.dust(im, t, 14, 8, 400, 600, -8, (LIT[1], CREAM[1]))
# ---------------- 3·4·7 잠수함 단면 ----------------
def cut(q, t, drift=14):
    """하늘·물낯·물속 + 단면. 물 밖으로 나온 기둥만 하늘에"""
    a = A(q); ws = int(max(24, min(600, a["ws"][1]))); im = sky_(ws, int(t * 5)).copy(); im = L.under(im, ws, t); im = L.dust(im, t, 40, 9, ws + 10, 630, -drift, (WT[1], WT[0], WT[2])); im = lay(im, tn(q)[0]); o = np.asarray(im).copy(); wv = ws + 2.4 * np.sin(XS / 17 + t * 1.6) + 1.6 * np.sin(XS / 7.3 - t * 2.3); al = tn(q)[0][..., 3] > 0; m = (np.abs(YS - wv) < 1.5) & ~al; o[m] = CREAM[1]; return Image.fromarray(o), a
def s3(t):
    u = t - T3; q = K0("c", fr(t, T3, 60)); im, a = cut(q, t, 30); k = seg(u, 1.6, 2.2)
    if k > 0:                                                                                              # 지휘실 테두리가 반짝이며 그려진다
        x0, y0 = a["rl"][0], a["rt"][1]; x1, y1 = a["rr"][0], a["rl"][1]; P = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]; d = np.r_[0, np.cumsum([math.dist(p, z) for p, z in zip(P, P[1:])])]; e = d[-1] * k; pts = [p for p, z in zip(P, d) if z < e] + [(np.interp(e, d, [p[0] for p in P]), np.interp(e, d, [p[1] for p in P]))]; dr = ImageDraw.Draw(im); dr.line(pts, fill=INK, width=6); dr.line(pts, fill=LIT[1] if int(t * 4) % 2 else LIT[2], width=3)
    if u > 1.2: im = wind(im, [a["ex"], a["bot"]], t, 5, .8, 3, 2, .08)
    return im
def s4(t):
    u = t - T4; q = K0("d", fr(t, T4, 68)); im, a = cut(q, t); x, y = a["hl"][:2]; ws = a["ws"][1]; tb = a["tb"][1]; v = u - 1.52
    if .55 < u < 1.5: im = L.streaks(im, x, min(tb, 560), 90, 40, 9, 8, 60 * seg(u, .55, 1.1), 7)
    if 0 < v < 1.1: im = splash(im, x, ws, v, 6)
    if 1.0 < u < 2.0: im = L.bubbles(im, t, x, int(y) - 6, int(ws), 22, 12, 5, 110)
    if 2.2 < u < 2.65: im = L.streaks(im, x, y, 0, 360, 12, 8 + 30 * seg(u, 2.2, 2.6), 20 + 46 * seg(u, 2.2, 2.6), 4)
    if u > 2.6: j = (u - 2.6) * 190 % 420 - 30; m = (np.abs(XS - j + (YS - y) * .6) < 7) & (tn(q)[1] == "hsc") & (YS < y + 30); im = L.put(im, CREAM[2], m)
    return im
def s7(t):
    u = t - T7; q = K0("g", fr(t, T7, 60)); im, a = cut(q, t); y = a["h0"][1]; k = seg(u, 1.0, 1.35); m0 = tn(q)[1] == "hsc"
    if k > 0: j = (u - 1.0) * 230 % 460 - 40; im = L.put(im, CREAM[2], m0 & (np.abs(XS - j) < 16) & (YS < y + 30))
    if 1.02 < u < 1.5:
        for e in "01": im = L.streaks(im, a["b" + e][0], a["b" + e][1], 0, 360, 9, 6 + 20 * seg(u, 1.02, 1.4), 14 + 34 * seg(u, 1.02, 1.4), 3 + int(e))
    for e in "01": im = L.bubbles(im, t, a["m" + e][0], int(a["b" + e][1]) - 14, int(a["ws"][1]) + 4, 8, 14, 5 + int(e), 70)
    return im
# ---------------- 5 물 위로 솟는 카메라 기둥 ----------------
def s5(t):
    u = t - T5; q = K0("e", fr(t, T5, 68)); a = A(q); hz, wl = int(a["hz"][1]), a["wl"][1] + 26 + 2 * math.sin(t * 1.7); al, cls, s = tn(q); al = al.copy(); im = sky_(hz, int(t * 5)).copy(); im = L.ocean(im, hz, t, t * 6, y1=int(wl) + 4); im = L.under(im, int(wl), t); wv = wl + 2.4 * np.sin(XS / 17 + t * 1.6) + 1.6 * np.sin(XS / 7.3 - t * 2.3); on = al[..., 3] > 0; b = on & (YS > wv); dp = np.clip((YS - wl) / 330, 0, 1); c = al[..., :3].astype(np.float32) * (.66 - .30 * dp)[..., None] + np.array((14, 58, 92)) * (.40 + .06 * dp)[..., None]; ray = np.clip(np.sin((XS + (YS - wl) * .55) / 19 + t * .7), 0, 1) * (1 - dp) ** 2; c += (ray > BT * .9 + .35)[..., None] * np.array((18, 34, 34)); al[b, :3] = (np.clip(c, 0, 255) // 8 * 8 + 4)[b]; im = lay(im, al)
    for e, x0 in (("0", .60), ("1", .95)):                                                                # 물낯을 뚫는 순간
        x = a["w" + e][0]; top = a["t" + e][1]; v = u - {"0": .36, "1": .72}[e]
        if v > 0: im = L.foam(im, [(x + dx, wl + 1 + abs(dx) * .06, 6) for dx in (-24, -12, 0, 12, 24)], t); im = splash(im, x, wl, v, 5 + int(e))
        if 0 < v < 2.6:
            d = ImageDraw.Draw(im); rn = random.Random(int(e) + 4)
            for k in range(16): p = (t * rn.uniform(1.0, 1.7) + rn.random()) % 1; X = x + rn.uniform(-19, 19); Y = top + 18 + (wl - top - 18) * p * p; (rn.random() < 1.2 - v * .4) and d.rectangle([X, Y, X + 1, Y + 3], fill=WT[2])
        im = L.bubbles(im, t, x, int(a["sl"][1]) - 40, int(wl) + 4, 12, 20, 7 + int(e), 80)
    o = np.asarray(im).copy(); m = (np.abs(YS - wv) < 1.6) & ~on; o[m] = CREAM[2]; im = Image.fromarray(o)
    for e in "01":                                                                                         # 유리창 반짝임
        x, y = a["g" + e][:2]; k = math.sin(t * 3.1 + int(e) * 1.7)
        if k > .55 and u > 1.4: d = ImageDraw.Draw(im); r = int(4 + 9 * (k - .55)); d.line([x - r, y, x + r, y], fill=CREAM[2]); d.line([x, y - r, x, y + r], fill=CREAM[2])
    return im
# ---------------- 6 한 화면을 함께 ----------------
def s6(t):
    u = t - T6; q = K0("f", fr(t, T6, 68)); im = Image.fromarray(tn(q)[0][..., :3]); ti = int(t * 15); dx = int(26 - 11 * u); v = view(ti, dx, "night"); c = (70, 100, 130)
    for t0, md, col in ((.95, "low", (120, 214, 130)), (2.35, "ir", (232, 120, 90))):
        k = seg(u, t0, t0 + .55)
        if k > 0: n = view(ti, dx, md); e = int(-6 + 372 * in_out(k)); v = v.copy(); v[:, :max(0, e)] = n[:, :max(0, e)]; v[:, max(0, e - 3):max(0, e + 3)] = (240, 255, 244); c = col
    im = screen(im, q, scan(v, t, (120, 220, 210) if u < 2.35 else (255, 226, 150)), 1); im = glow(im, q, c, 200, .26 + .04 * math.sin(t * 8)); return L.dust(im, t, 16, 8, 380, 620, -8, (c, CREAM[1]))
# ---------------- 8 한 층 아래로 ----------------
def s8(t):
    u = t - T8; q = K0("h", fr(t, T8, 52)); im, a = cut(q, t); im = screen(im, q, scan(view(int(t * 15), int(20 - 10 * u), "day"), t, hair=False), 1); dr = ImageDraw.Draw(im)
    if u > .62:                                                                                            # 옛 자리: 점선
        x0, y1 = a["z0"][:2]; x1, y0 = a["z1"][:2]; o = np.asarray(im).copy(); e = (((np.abs(XS - x0) < 1.5) | (np.abs(XS - x1) < 1.5)) & (YS > y0) & (YS < y1)) | (((np.abs(YS - y0) < 1.5) | (np.abs(YS - y1) < 1.5)) & (XS > x0) & (XS < x1)); y = a["s0"][1] - 24; o[e & (YS < y) & ((XS + YS - int(t * 16)) % 10 < 6)] = LIT[1]; im = Image.fromarray(o)
    if 1.03 < u < 1.7:
        w = a["l"], a["r"]; yb = a["l"][1] + 40
        for j, p in enumerate(w): im = L.smoke(im, [(p[0] + (-1) ** (j + 1) * 16 * z * seg(u, 1.03, 1.5) * .5, yb - 3 * z, 7 * (1 - seg(u, 1.3, 1.7)) + 1) for z in range(3)], j, t=t)
    if 1.25 < u < 1.8:
        dr = ImageDraw.Draw(im)
        for e, p in ((-1, a["l"]), (1, a["r"])):
            for o_ in (-16, 0, 16): x = p[0] - e * (16 + 5 * math.sin(t * 20)); dr.line([x - e * 16, p[1] + o_, x, p[1] + o_], fill=LIT[1], width=3)
    return im
# ---------------- 9 게임기 조종기 ----------------
TW = 2.16
def s9(t):
    u = t - T9
    if u >= TW + .12: return s1b(t)
    q = K0("i", fr(t, T9, 34)); im = Image.fromarray(tn(q)[0][..., :3]); k = in_out(seg(u, .34, 1.15)); b = in_out(seg(u, 1.35, 2.0)); dx = int(170 - 230 * k + 74 * b); ti = int(t * 15); im = screen(im, q, scan(view(ti, dx, "day"), t + k * 3), 1); im = glow(im, q, (150, 214, 220), 215, .30)
    if .34 < u < 2.0:
        x, y = A(q)["st"][:2]; e = 1 if u < 1.2 else -1; j = seg(u, .34, .5) if u < 1.2 else seg(u, 1.3, 1.45); d = ImageDraw.Draw(im); X = 180 + e * 104; Y = A(q)["s0"][1] + 86 + 0 * y
        for z in range(3): w = X + e * (z * 11 - 8 + 4 * math.sin(t * 12)); (j > z / 3) and (d.line([w - e * 6, Y - 10, w, Y, w - e * 6, Y + 10], fill=INK, width=7), d.line([w - e * 6, Y - 10, w, Y, w - e * 6, Y + 10], fill=LIT[1], width=4))
    if u > TW - .14:                                                                                       # 휙 돌아보는 전환
        w = in_cubic(seg(u, TW - .14, TW + .12)); o = np.asarray(im); n = np.asarray(s1b(t)); sh = int(W * w); r = np.concatenate([o[:, sh:], n[:, :sh]], 1); im = Image.fromarray(r); ln = (L.fbm(XS / 90 + t * 9, YS / 2.2, 5) > .60) & (BT < .55 * math.sin(math.pi * w)); im = L.put(im, CREAM[1], ln)
    return im

# ---------------- 글자(고정층) ----------------
def card(h, t, no, t0, small, large, c=INK, t1=None, hold="?"):
    px._NUM["34,326"] = no; k = pop(t, t0); d = px.sign(h, [34, 104 + k, 326, 188 + k], None); px.text(d, (190, 114 + k), small, INK, FB22, "mt"); on = t1 is None or t >= t1; k2 = pop(t, t1) if t1 is not None and on else 0; px.text(d, (180, 150 + k + k2), large if on else hold, c if on else INK, FB22, "mt")
at = lambda q, t, k: ep.at(t, *A(q)[k][:2])
def chip(h, t, t0, s, x=22, y=462): px.tag(h, (x, y + int(8 * (1 - out_cubic(seg(t, t0, t0 + .2))))), s)
def big(h, x, y, s, c, sc=2):
    """큰 외곽선 글자. 앱 안전 영역 안으로 자동으로 밀고, 넓으면 한 단계 줄인다"""
    l, tp, r, b = FB22.getbbox(s); R = 292 if y + (b - tp) * sc > 284 else 340
    while sc > 1 and (r - l) * sc > R - 20 - 6: sc -= 1
    w = (r - l) * sc / 2 + 4; y = min(y, 476 - (b - tp) * sc) if y > 300 else y; L.title(h, int(clamp(x, 20 + w, R - w)), int(y), s, c, sc)
def o1(h, t):
    q = K0("a", fr(t, 0, 52)); card(h, t, 1, -1, "잠망경인데", "눈 댈 구멍이 0개?", L.RED)
    if .30 < t < 1.2: big(h, 250, 204, "휙!", GOLD[1], 3 if t > .4 else 4)
    if .62 < t < 1.62: chip(h, t, .62, "손잡이도 없다")
    if TV < t < 2.5: big(h, 90, 204, "탁!", CREAM[2], 3 if t > TV + .1 else 4)
    if t > 2.1: tag(h, at(q, t, "s3"), (150, 440), "대신 켜진 큰 화면")
def o2(h, t):
    u = t - T2; q = K0("b", fr(t, T2, 68)); card(h, t, 2, T2 + .1, "옛 잠망경의 원리", "거울 2장", GOLD[0])
    if u > 1.05: tag(h, at(q, t, "m0"), (206, 208), "위 거울: 빛을 아래로")
    if u > 1.75: tag(h, at(q, t, "m1"), (22, 398), "아래 거울")
    if u > 2.7: chip(h, t, T2 + 2.7, "거울 없이는 어떻게 볼까?")
def o3(h, t):
    u = t - T3; q = K0("c", fr(t, T3, 60)); card(h, t, 3, T3 + .1, "옛 잠수함 지휘실은", "탑 바로 아래")
    if u > 1.55: tag(h, at(q, t, "sail"), (22, 214), "탑")
    if u > 2.1: tag(h, at(q, t, "cr"), (22, 440), "긴 관에 묶인 지휘실")
def o4(h, t):
    u = t - T4; q = K0("d", fr(t, T4, 68)); card(h, t, 4, T4 + .1, "미 해군 버지니아급", "관이 없다", L.RED, T4 + 1.0, "긴 관이…")
    if .62 < u < 1.6: big(h, 80, 204, "쑤욱!", GOLD[1], 2)
    if 2.2 < u < 3.0: big(h, 70, 204, "철컥!", CREAM[2], 2)
    if u > 2.75: chip(h, t, T4 + 2.75, "관이 없으면 뭐가 좋을까?")
def o5(h, t):
    u = t - T5; q = K0("e", fr(t, T5, 68)); card(h, t, 5, T5 + .1, "버지니아급은 대신", "카메라 기둥 2개", GOLD[0])
    if .40 < u < 1.3: big(h, 280, 206, "촤아!", CREAM[2], 2)
    if u > 1.5: tag(h, at(q, t, "g0"), (22, 214), "여기로 본다")
    if u > 2.4: tag(h, at(q, t, "sl"), (22, 452), "잠수함 탑 꼭대기")
def o6(h, t):
    u = t - T6; q = K0("f", fr(t, T6, 68)); card(h, t, 6, T6 + .1, "화면에 배가 뜬다", "적외선 센서까지" if u > 2.6 else ("약한 빛도 크게" if u > 1.2 else "깜깜한데?"), L.RED if u > 2.6 else INK)
    if u > 2.95: chip(h, t, T6 + 2.95, "뜨거운 곳일수록 환하게 그린 그림")
    elif u > .4: chip(h, t, T6 + .4, "이제 여럿이 한 화면을 본다")
def o7(h, t):
    u = t - T7; q = K0("g", fr(t, T7, 60)); card(h, t, 7, T7 + .1, "카메라 기둥은", "선체 앞에서 끝!", L.RED, T7 + 1.0, "어디까지 내려올까?")
    if 1.02 < u < 1.75: big(h, 90, 204, "턱!", GOLD[1], 3)
    if 1.25 < u: x, y = at(q, t, "h1"); tag(h, (286, y + 4), (244, 212), "매끈한 선체 벽")
    if u > 2.2: chip(h, t, T7 + 2.2, "바다 밑 장비 이야기는 프로필에 더 있다")
def o8(h, t):
    u = t - T8; q = K0("h", fr(t, T8, 52)); card(h, t, 8, T8 + .1, "버지니아급 지휘실", "한 층 아래로")
    if .12 < u < .98: tag(h, at(q, t, "cor"), (22, 440), "둥근 벽 때문에 좁다")
    if 1.05 < u < 1.7: big(h, 80, 204, "쿵!", GOLD[1], 2)
    if 1.7 < u < 2.7: big(h, 80, 204, "쫙!", CREAM[2], 2)
    if u > 1.9: tag(h, at(q, t, "r"), (150, 462), "더 넓은 자리")
def o9(h, t):
    u = t - T9; card(h, t, 9, T9 + .1, "2018년 미국 한 척", "게임기 조종기?!", L.RED)
    if .5 < u < TW - .1: chip(h, t, T9 + .5, "막대를 밀면 카메라가 돈다")
z = lambda t, a, b, z0, z1: z0 + (z1 - z0) * (.55 * out_cubic(seg(t, a, a + .9)) + .45 * seg(t, a, b))
ep.scenes = [(0, s1, lambda t: (190, 372, z(t, 0, T2, 1.12, 1.0)), o1), (T2, s2, lambda t: (170, 330, 1.0), o2), (T3, s3, lambda t: (180, 330, 1.0), o3), (T4, s4, lambda t: (180, 330, 1.0), o4), (T5, s5, lambda t: (180, 340, 1.0), o5), (T6, s6, lambda t: (180, 300, z(t, T6, T7, 1.0, 1.05)), o6), (T7, s7, lambda t: (180, 330, 1.0), o7), (T8, s8, lambda t: (180, 330, 1.0), o8), (T9, s9, lambda t: (190, 372, 1.0 + .12 * in_out(seg(t, T9 + TW, T))), o9)]
ep.shakes = [(.32, 3), (TV, 2), (T4 + 2.2, 2), (T5 + .4, 2), (T7 + 1.02, 2), (T8 + 1.05, 3)]
SFX = [(0, "whoosh_rise"), (.30, "whoosh_soft"), (.62, "buzz_down"), (1.2, "blip_soft"), (TV, "coin_get"), (2.1, "blip"), (2.9, "radar_ping"), (T2, "whoosh_soft"), (T2 + .35, "whoosh_rise"), (T2 + 1.05, "tick"), (T2 + 1.75, "tick"), (T2 + 2.0, "blip"), (T2 + 2.7, "blip_soft"), (T2 + 3.6, "whoosh_soft"), (T3, "whoosh_soft"), (T3 + .25, "whoosh_rise"), (T3 + 1.55, "pop_low"), (T3 + 2.1, "blip"), (T3 + 3.0, "radar_ping"),
       (T4, "whoosh_soft"), (T4 + .2, "clank"), (T4 + .55, "whoosh_rise"), (T4 + 1.5, "whoosh_soft"), (T4 + 2.2, "clank"), (T4 + 2.75, "blip_soft"), (T4 + 3.6, "whoosh_soft"), (T5, "whoosh_soft"), (T5 + .36, "boom"), (T5 + .72, "whoosh_soft"), (T5 + 1.5, "blip"), (T5 + 2.4, "blip"), (T5 + 3.1, "radar_ping"), (T5 + 3.9, "whoosh_soft"), (T6, "whoosh_soft"), (T6 + .4, "blip_soft"), (T6 + .95, "whoosh_rise"), (T6 + 1.5, "pop_8bit"), (T6 + 2.35, "whoosh_rise"), (T6 + 2.9, "coin_get"), (T6 + 3.7, "radar_ping"),
       (T7, "whoosh_soft"), (T7 + .35, "buzz_down"), (T7 + 1.02, "clank"), (T7 + 1.35, "jingle_up"), (T7 + 2.2, "blip_soft"), (T7 + 3.1, "whoosh_soft"), (T8, "whoosh_soft"), (T8 + .3, "tick"), (T8 + .55, "buzz_down"), (T8 + 1.05, "boom"), (T8 + 1.3, "whoosh_rise"), (T8 + 1.75, "pop_8bit"), (T8 + 1.9, "blip"), (T8 + 2.7, "whoosh_soft"), (T9, "whoosh_soft"), (T9 + .34, "tick"), (T9 + .5, "blip"), (T9 + 1.3, "tick"), (T9 + TW - .1, "whoosh_soft"), (T9 + 2.55, "whoosh_rise")]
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
