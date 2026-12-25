"""MD144 고체 vs 액체 로켓(원리 과학, 픽셀 v3, 36.5초, 맑은 낮: 무기가 아닌 우주 로켓). 3D = mil/assets_px_kslv.py → out/MD144/px3. 색 약속: 산화제 파랑 / 연료 노랑. 사용법은 mil/V3_GUIDE.md
흐름: 누리호 점화 → 벽을 뚫고 영하 183도의 파란 액체 → 정체는 액체산소 + '나로호도 같을까?'를 먼저 연다 → 탱크 2개 / 섞어 굳힌 한 덩어리 → '불을 끌 수 있는 쪽은?' → 껐다 켜기 / 끝까지 타기 → 나로호는? → 둘 다! 직후 팔로우 칩 → 다음 발사대(첫 장면)"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px
import px_tone; px_tone.day()
from px_kit3 import *
import px_ppl as PP, px_sci_mat as SMT; SMT.setup()
px.SAFE = True
ID = os.path.basename(__file__)[3:-3].upper(); D = f"out/{ID}/px3"; T = 36.5; BGM = "march"
ep = Ep(ID, T, D, colors=56); A = ep.anc
T1B, T2, T3, T4, T4B, T5, T6, T7, T8, T9 = 2.3, 4.0, 8.0, 12.0, 13.75, 16.0, 20.5, 24.5, 28.0, 32.5
WHT = ((168, 200, 222), (214, 230, 236), (250, 250, 242)); SPC = ((14, 22, 58), (22, 44, 104), (38, 84, 158), (84, 150, 206), (170, 214, 234), (240, 246, 238)); px_tone.KEEP.update(SPC)
@lru_cache(None)
def have(n, i):
    if "--look" not in sys.argv or os.path.exists(f"{D}/{n}{i:03d}_anchors.json"): return i
    r = [int(f[len(n):len(n) + 3]) for f in os.listdir(D) if f.startswith(n) and f.endswith("_anchors.json") and f[len(n):len(n) + 3].isdigit()]; return min(r, key=lambda k: abs(k - i)) if r else i
K0 = lambda n, i: f"{n}{have(n, i):03d}"
z = lambda t, a, b, z0, z1: z0 + (z1 - z0) * (.55 * out_cubic(seg(t, a, a + .9)) + .45 * seg(t, a, b))
fr = lambda t, t0, n, fps=12: max(0, min(n - 1, int((t - t0) * fps + 1e-6)))
@lru_cache(8)
def backdrop(hz):
    im = L.sky(max(60, min(1500, hz)), 5).copy(); return L.ridge(im, hz, 40, 15, (K[1], K[2], K[3])) if 0 < hz < 640 else im
GR = L.RAMP["rice2"]; TEX = {"lox": ((26, 84, 150), (44, 118, 184), (62, 150, 214), (116, 192, 232), (186, 234, 248)), "ker": ((156, 92, 22), (200, 130, 30), (232, 164, 40), (246, 198, 84), (255, 228, 128)), "prop": ((62, 50, 60), (92, 76, 82), (118, 98, 100), (150, 128, 122), (184, 160, 146))}
def level(a, name):
    m = np.zeros(a.shape[:2], bool); lv = np.zeros(a.shape[:2], np.float32)
    for k, c in enumerate(L.RAMP[name]): q = (a[..., :3] == c).all(-1) & (a[..., 3] > 0); m |= q; lv[q] = (.16, .52, .90)[k]
    return m, lv
def texture(a, hz, t):
    """단색으로 보이기 쉬운 면에 결을 얹는다: 풀밭(원근 얼룩) · 액체(흘러가는 물결 빛) · 굳은 추진제(알갱이)"""
    a = a.copy(); m, lv = level(a, "rice2")
    if m.any() and hz is not None: zz = np.clip(YS - hz, 6, None); X = (XS - 180) / zz; v = L.fbm(X * 9 + 40, 900 / zz, 12, 4) * .55 + L.fbm(X * 60 + 7, YS / 3.2, 5, 3) * .45; a[m, :3] = L.steps(np.clip(lv * .62 + (v - .5) * 1.5 + .20, 0, 1), (GR[0], (70, 90, 46), GR[1], (134, 146, 74), GR[2]), .5)[m]
    for nm in ("lox", "ker"):
        m, lv = level(a, nm)
        if m.sum() > 60: w = 1 - np.abs(2 * L.fbm((XS + 9 * math.sin(t * 1.7)) / 30, (YS + t * 16) / 13, 21, 3) - 1); a[m, :3] = L.steps(np.clip(lv * .80 + .08 + (w - .78) * .95, 0, 1), TEX[nm], .4)[m]
    m, lv = level(a, "prop")
    if m.sum() > 60: v = L.fbm(XS / 5, YS / 5, 8, 3); a[m, :3] = L.steps(np.clip(lv * .72 + .12 + (v - .5) * 1.0, 0, 1), TEX["prop"], .5)[m]
    return a
def lay(n, i, t, bg=None):
    q = K0(n, i); hz = int(A(q)["hz"][1]) if "hz" in A(q) else None; im = (bg if bg is not None else backdrop(330 if hz is None else hz)).copy(); s = PP.seq(D, q, None, None if hz is None else max(-600, min(560, hz))); s = Image.fromarray(texture(np.array(s), hz, t)); im.paste(s, (0, 0), s); return im, A(q), np.asarray(s)[..., 3] > 0
def air(im, t, n=22): return L.dust(im, t, n, 5, 200, 600, -18, (K[5], CREAM[1], WHT[2]))
def plume(im, p, w, ln, t, ang=90.0, heat=1.0, seed=1, flare=.25, clip=None, floor=None):
    """노즐에서 뿜는 불기둥: p에서 ang 방향(90=아래)으로 ln만큼, 폭 w. 결이 끝쪽으로 흐른다"""
    if ln < 4 or heat <= 0: return im
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang)); n = max(3, int(ln / (w * .55))); B = []
    for k in range(n + 1): u = k / n; r = w * (.50 + flare * u) * (1 - .55 * u ** 3) * (1 + .06 * math.sin(t * 40 + k * 2)); B.append((p[0] + c * (ln * u + w * .85), p[1] + s * (ln * u + w * .85), max(r, w) * 1.55, r, ang))
    o = L.fire(im, B, seed, 13, t=-t * 4.5 * (1 if s > 0 else -1), heat=heat, rag=.55)
    if ang == 90: q = np.array(o); y = max(0, int(p[1] if clip is None else clip)); q[:y] = np.asarray(im)[:y]; o = Image.fromarray(q)       # 노즐 위로는 불이 번지지 않는다
    if floor is not None and floor < H: q = np.array(o); y = max(0, int(floor)); q[y:] = np.asarray(im)[y:]; o = Image.fromarray(q)       # 불 끝은 늘 바닥 불 높이에서 끝난다
    return o
def puffs(im, P, t, dens=1.0, cols=WHT, seed=2): return L.smoke(im, P, seed, cols, dens, 15, t)
def vapor(im, a, t, k=1.0):
    """차가운 탱크에서 흘러내리는 하얀 김"""
    if k <= 0: return im
    P = []; xl, xr = a["wl"][0], a["wr"][0]; y0 = a["n0"][1]
    for j in range(22): u = (j / 22 + t * .30) % 1; s = (-1, 1)[j % 2]; x = (xl if s < 0 else xr) + s * (6 + 34 * u) + 7 * math.sin(j * 2.1 + t); P.append((x, y0 - 330 + 330 * u + 10 * math.sin(j), (15 + 20 * u) * min(1, 5 * u, 5 * (1 - u))))
    for j in range(5): u = (j / 5 + t * .36) % 1; P.append((a["nc"][0] - 52 + 30 * j + 10 * math.sin(t + j), y0 - 190 + 170 * u, (8 + 10 * u) * min(1, 5 * u, 4 * (1 - u))))
    return puffs(im, P, t, .72 * k)

# ---------------- 장면 그림 ----------------
def s1(t):
    if t >= T1B: i = fr(t, T1B, 22); im, a, _ = lay("b", i, t, hallbg()); return cold(im, a, t)
    i = fr(t, 0, 30); im, a, mk = lay("a", i, t); y0 = a["n0"][1]; g = a["gnd"][1]; u = out_cubic(seg(t, -.10, .30)); u2 = seg(t, 0, 1.5)
    P = []                                                                                        # 화염 구덩이에서 양옆으로 밀려나는 흰 연기
    for j in range(22): s = (-1, 1)[j % 2]; q = ((j * 7) % 22) / 22; x = 180 + s * (24 + (60 + 170 * q) * out_cubic(seg(t, -.15, 1.3))); r = (16 + 40 * out_cubic(seg(t, -.1, 1.5 + q * .4))) * (.7 + .5 * q); P.append((x, g + 8 - r * .35 - 36 * q * u2 + 8 * math.sin(j + t * 3), r))
    im = puffs(im, P[:12], t * 2.2, 1.0, seed=4)
    for k, n in enumerate(("n2", "n3", "n0", "n1")): im = plume(im, a[n], 34, (g + 22 - y0) * u + 10, t, 90, 1, k + 1, .35, floor=g + 6)
    w = 40 + 120 * out_cubic(seg(t, -.05, .9)); im = L.fire(im, [(180, g + 4, w, 34, 0), (180 - w * .55, g + 10, w * .7, 27, 0), (180 + w * .55, g + 10, w * .7, 27, 0)], 7, 15, t=t * 2.4)
    im = puffs(im, [(x, y + 26, r) for x, y, r in P[12:]] + [(180 + (j - 4) * (9 + 15 * u2) + 5 * math.sin(j * 2 + t * 4), g + 40 + 4 * math.sin(j * 1.7 + t * 5), 13 + 9 * u2 + 3 * (j % 3)) for j in range(9)], t * 2.2, 1.0, seed=5); im = L.light_splash(im, mk, 180, y0 - 6, 74, k=.55)
    im = vapor(im, a, t + 7, 1 - .8 * seg(t, .5, 1.6))
    if t < .5: im = L.streaks(im, 180, y0 + 24, 90, 300, 26, 40 + 170 * t, 90 + 320 * t, 6, (CREAM[2], K[5]))
    return L.debris(im, t + .06, 34, 180, g, 5, (110, 330), (-172, -8), 230, 1.5, (K[4], K[5], CREAM[2], WHT[1]))
@lru_cache(1)
def hallbg(): return Image.fromarray(L.steps(np.clip(.20 + .5 * L.fbm(XS / 40, YS / 60, 3), 0, 1), L.RAMP["hall"], .5))
def cold(im, a, t):
    y = a["top"][1]; P = [((j * 57 + t * (16 + j % 5 * 7)) % 420 - 30, y - 16 - 12 * (j % 3) + 5 * math.sin(t * 2 + j), 17 + 5 * (j % 4)) for j in range(11)]; return air(puffs(im, P, t, .62), t)      # 물낯 위로 기는 찬 김
def s2(t):
    i = fr(t, T2, 48); im, a, mk = lay("c", i, t); u = t - T2; f = seg(u, 1.45, 1.75)
    if f > 0:
        x, y = a["mix"]; k = out_back(f); ye = a["ex"][1]; N = 9; im = L.fire(im, [(x, y - 10 + (ye - y + 10) * j / N, k * float(np.interp(j / N, (0, .3, .45, .7, 1), (34, 27, 19, 32, 46))), 40 * k, 0) for j in range(N + 1)], 4, 12, t=-t * 3, rag=.45); im = plume(im, (a["ex"][0], ye - 6), 86 * k, (640 - a["ex"][1] + 60) * out_cubic(f), t, 90, 1, 2, .30)
        if f < 1 or u < 2.0: im = L.streaks(im, *a["ex"], 90, 200, 20, 40 + 90 * (u - 1.45), 90 + 170 * (u - 1.45), 4, (CREAM[2], K[5]))
        im = L.debris(im, u - 1.45, 26, *a["ex"], 8, (120, 320), (30, 150), 200, 1.0, (K[4], K[5], CREAM[2]))
    return air(im, t)
def s3(t): i = fr(t, T3, 48); im, a, _ = lay("d", i, t, hallbg()); return air(im, t)
def s4(t):
    if t < T4B: i = fr(t, T4, 22); im, a, _ = lay("e", i, t, hallbg()); return L.dust(im, t, 34, 3, 230, 460, -14, (L.RAMP["lox"][2], L.RAMP["ker"][2], WHT[2]))
    i = fr(t, T4B, 30); im, a, _ = lay("f", i, t, hallbg()); u = t - T4B
    if 1.45 < u < 1.85: im = L.streaks(im, *a["hole"], -90, 360, 24, 120 + 110 * (u - 1.45), 150 + 200 * (u - 1.45), 5, (CREAM[2], K[5]))
    return air(im, t)
VT = ((1.35, 1.75), (2.75, 3.15)); ez = lambda q: q * q * (3 - 2 * q); valve = lambda u: 1 - ez(seg(u, *VT[0])) + ez(seg(u, *VT[1]))
def s5(t):
    i = fr(t, T5, 54); im, a, mk = lay("g", i, t); u = t - T5; o = valve(u); x, y = a["ex"]; g = 640; off = seg(u, 1.60, 1.9) * (1 - seg(u, 3.0, 3.6))
    sm = [(180 + (-1, 1)[j % 2] * (20 + 150 * ((j * 5 % 14) / 14 + t * .5) % 190), 640 - 14 * (j % 3), 30 + 9 * (j % 4)) for j in range(14)]; im = puffs(im, sm, t * 2, .95 * max(o, .35))
    if o > .03: im = plume(im, (x, y - 4), 104 * (.35 + .65 * o), (g - y + 50) * o ** 1.3, t, 90, .45 + .55 * o, 3, .18); im = L.light_splash(im, mk, x, y + 10, 70 * o, k=.5)
    if off > 0: im = puffs(im, [(x + 16 * math.sin(j * 2.2 + t), y + 16 - 0 * j + ((t * 60 + j * 22) % 120), (12 + 5 * (j % 3)) * off) for j in range(7)], t, .7 * off)
    for c in (VT[0][1], VT[1][1]):
        if 0 <= u - c < .35:
            for n in ("vl", "vr"): im = L.streaks(im, *a[n], -90, 360, 14, 38 + 70 * (u - c), 54 + 120 * (u - c), 5, (CREAM[2], K[5]))
    if 0 <= u - 3.0 < .4: im = L.streaks(im, x, y + 20, 90, 200, 22, 50 + 150 * (u - 3.0), 100 + 240 * (u - 3.0), 7, (CREAM[2], K[5]))
    return L.debris(air(im, t), u - 3.0, 26, x, y + 20, 8, (120, 300), (20, 160), 200, 1.0, (K[4], K[5], CREAM[2])) if u > 3 else air(im, t)
def s6(t):
    i = fr(t, T6, 50); im, a, mk = lay("h", i, t); u = t - T6; q = seg(u, .25, 3.25); on = seg(u, .12, .35); hot = on * (1 - seg(u, 3.05, 3.5)); w = abs(a["edge"][0] - a["core"][0]); x, y = a["core"]; y0, y1 = a["top"][1], a["bot"][1]
    sm = [(180 + (-1, 1)[j % 2] * (20 + 160 * ((j * 5 % 14) / 14 + t * .5) % 190), 638 - 12 * (j % 3), 30 + 9 * (j % 4)) for j in range(14)]; im = puffs(im, sm, t * 2, .95 * max(hot, .4))
    if hot > 0:
        w2 = w; ye = a["ex"][1]; yt = y1 + (ye - y1) * .27; o = L.fire(im, [(x, y0 + (y1 - y0) * k / 5, w2 * 1.05, 70, 0) for k in range(6)] + [(x, y1 + (ye + 10 - y1) * k / 6, max(24, w2 * (1 - .9 * k / 2)), 40, 0) for k in range(7)], 4, 14, t=-t * 2.6, heat=hot); lim = np.where(YS < y1 - 6, w2 + 3, np.where(YS < yt, w2 - 2 + (20 - w2 + 2) * np.clip((YS - y1 + 6) / (yt - y1 + 6), 0, 1), 20 + 24 * np.clip((YS - yt) / (ye - yt), 0, 1)))       # 통 안의 불이 목을 지나 노즐까지 하나로 이어진다
        q = np.array(o); keep = (np.abs(XS - x) > lim) | (YS < y0 - 16) | (YS > ye); q[keep] = np.asarray(im)[keep]; im = Image.fromarray(q); im = plume(im, (a["ex"][0], a["ex"][1] - 5), 92 * (.4 + .6 * hot), (690 - a["ex"][1]) * hot, t, 90, .4 + .6 * hot, 3, .22)
    if u > 3.1: k = seg(u, 3.1, 3.5); im = puffs(im, [(x + 40 * math.sin(j * 2.3 + t * .8), y1 - ((t * 46 + j * 31) % 190), (13 + 6 * (j % 3)) * k) for j in range(8)] + [(a["ex"][0] + 10 * math.sin(j + t), a["ex"][1] + 8 + ((t * 40 + j * 20) % 90), 12 * k) for j in range(5)], t, .6, (S[1], WHT[0], WHT[1]))
    if u < .5: im = L.streaks(im, *a["ex"], 90, 220, 20, 40 + 150 * u, 90 + 260 * u, 6, (CREAM[2], K[5]))
    return air(im, t)
def s7(t):
    i = fr(t, T7, 42); im, a, _ = lay("i", i, t); u = t - T7; x, y = a["s1b"]
    P = [((j * 73 + t * (22 + 6 * (j % 3))) % 470 - 50, 214 + (j * 131) % 380, 20 + 7 * (j % 3)) for j in range(5)]; im = puffs(im, [p for p in P if abs(p[0] - 180) > 90], t, .55)
    if u > .55: k = (u - .55) % .48; p = a["s1"] if int((u - .55) / .48) % 2 == 0 else a["s2"]; im = L.streaks(im, *p, -90, 360, 12, 44 + 60 * k, 62 + 110 * k, 5, (CREAM[2], K[5])) if k < .26 else im
    return air(im, t)
@lru_cache(4)
def space(k):
    v = np.clip(YS / 640 * .95 + .10 - .10 * k, 0, 1) ** 1.5; a = L.steps(v, SPC, .5); rn = np.random.default_rng(4)
    for x, y in rn.integers((4, 4), (356, 330), (60, 2)): a[y, x] = CREAM[2] if (x + y) % 3 else SPC[4]
    return Image.fromarray(a)
def clouds(im, t, y0, sp, seed, n=9, r=30, dens=1.0): return puffs(im, [((j * 83 + seed * 40) % 440 - 40 + 6 * math.sin(j), y0 + 22 * math.sin(j * 1.9 + seed) + sp * t, r * (.7 + .5 * ((j * 3) % 5) / 5)) for j in range(n)], t * .4 + seed, dens)
def s8(t):
    u = t - T8; im = space(0).copy(); sw = 70 * ease_(seg(u, .62, 1.30)); im = clouds(im, u, 480 + sw, 22, 1, 12, 40, .9); im = clouds(im, u, 530 + sw, 40, 2, 12, 46)
    q = K0("j", fr(t, T8, 54)); a = A(q); f1 = 1 - seg(u, 1.0, 1.25)
    if 1.1 < u < 2.1: v = u - 1.1; x, y = a["sep"]; im = puffs(im, [(x + (40 * v + 10) * math.cos(j * 1.26), y + 14 + (30 * v + 6) * math.sin(j * 1.26), (12 + 20 * v) * (1 - seg(v, .4, 1))) for j in range(9)], t, .8)
    im, a, mk = lay("j", fr(t, T8, 54), t, im); d = lambda p, q: math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])); s1 = a["e1"]
    if f1 > 0 and s1[1] < 760: im = plume(im, s1, 46, 330 * f1, t, d(a["e1u"], s1), f1, 3, .3)
    if 1.10 < u < 1.5: im = L.streaks(im, *a["sep"], -74, 360, 22, 30 + 110 * (u - 1.1), 60 + 190 * (u - 1.1), 5, (CREAM[2], K[5])); 
    f = seg(u, 2.6, 2.85)
    if f > 0:
        an = d(a["exu"], a["ex"]); w = math.dist(a["exl"], a["exr"]); x, y = a["core"]; x, y = x - (a["ex"][0] - x) * .42, y - (a["ex"][1] - y) * .42; im = L.fire(im, [(x + (a["ex"][0] - x) * k / 8, y + (a["ex"][1] - y) * k / 8, w * (.24 if k < 6 else .20), w * .42, 0) for k in range(8)], 4, 11, t=-t * 3); im = plume(im, a["ex"], w * .95, 260 * out_cubic(f), t, an, 1, 2, .55)
        if u < 3.1: im = L.streaks(im, *a["ex"], an, 200, 24, 30 + 200 * (u - 2.6), 70 + 330 * (u - 2.6), 7, (CREAM[2], K[5]))
        im = L.debris(im, u - 2.6, 30, *a["ex"], 8, (120, 320), (40, 170), 40, 1.6, (K[4], K[5], CREAM[2]))
    return L.dust(im, t * 3.2, 26, 5, 120, 640, -24, (WHT[1], CREAM[2], SPC[4]))
def s9(t):
    u = t - T9; i = fr(t, T9, 48); im, a, mk = lay("k", i, t); q = 1 - seg(u, .5, 1.3)
    if q > 0:                                                                                     # 우주로 멀어지는 작은 불꽃과 꼬리구름
        x, y = 248 + 26 * u, 292 - 44 * u + 560 * ease_(seg(u, .35, 1.6)); r = 9 * q + 1; im = puffs(im, [(x - 5 * j, y + 13 * j + 8, 5 + 1.6 * j) for j in range(9)], t, .8); im = L.fire(im, [(x, y, r, r * 1.6, 0)], 3, 7, t=-t * 3)
    im = vapor(im, a, t - T + 7, seg(u, 1.3, 2.2))
    return air(im, t)
ease_ = lambda q: q * q * (3 - 2 * q)

# ---------------- 글자(고정층) ----------------
def card(h, t, no, t0, small, large, c=INK):
    px._NUM["34,326"] = no; k = pop(t, t0); d = px.sign(h, [34, 104 + k, 326, 188 + k], None); px.text(d, (190, 114 + k), small, INK, FB22, "mt"); px.text(d, (180, 150 + k), large, c, FB22, "mt")
at = lambda n, i, t, k: ep.at(t, *A(K0(n, i))[k])
def chip(h, t, t0, s, x=22, y=460): px.tag(h, (x, y + int(8 * (1 - out_cubic(seg(t, t0, t0 + .2))))), s)
BL, YE = L.RAMP["xbl"][1], (190, 120, 20)
def o1(h, t):
    card(h, t, 1, -1, "누리호가 싣고 나는", "영하 183도?", L.RED)
    if t > T1B + .45: tag(h, at("b", fr(t, T1B, 22), t, "mid"), (150, 452), "이 파란 액체는?")
def o2(h, t):
    i = fr(t, T2, 48); u = t - T2; card(h, t, 2, T2 + .1, "정체는 둘의 만남", "액체산소+등유", GOLD[0])
    if .45 < u < 2.35: tag(h, at("c", i, t, "lx"), (24, 300), "액체산소"); tag(h, at("c", i, t, "kr"), (232, 300), "등유")
    if u > 2.35: chip(h, t, T2 + 2.35, "나로호도 같은 로켓일까?")
def o3(h, t):
    i = fr(t, T3, 48); u = t - T3; card(h, t, 3, T3 + .1, "액체 로켓은 따로", "탱크 2개", GOLD[0])
    if u > 1.0: tag(h, at("d", i, t, "ox"), (24, 214), "산화제")
    if u > 1.4: tag(h, at("d", i, t, "fu"), (244, 334), "연료")
    if u > 2.1: tag(h, at("d", i, t, "vl2"), (24, 430), "여닫는 밸브")
def o4(h, t):
    if t < T4B:
        card(h, t, 4, T4 + .1, "고체 로켓은 섞어서", "한 덩어리", GOLD[0]); i = fr(t, T4, 22)
        if t > T4 + .3: tag(h, at("e", i, t, "a"), (24, 392), "산화제 가루"); tag(h, at("e", i, t, "b"), (216, 392), "연료 가루")
    else:
        card(h, t, 4, T4 + .1, "고체 로켓은 섞어서", "한 덩어리", GOLD[0]); i = fr(t, T4B, 30); u = t - T4B
        if u < .75 and u > .2: tag(h, at("f", i, t, "mid"), (190, 430), "부어서 굳힌다")
        if u > .8: chip(h, t, T4B + .8, "불을 끌 수 있는 쪽은?")
def o5(h, t):
    i = fr(t, T5, 54); u = t - T5; o = valve(u); card(h, t, 5, T5 + .1, "액체는 밸브로", "껐다 · 켰다", GOLD[0]); s = "밸브 열림" if u < 1.35 else ("밸브 닫힘 = 불 꺼짐" if u < 2.8 else "다시 열림 = 다시 점화")
    k = 0 if u < 1.35 else 1.35 if u < 2.8 else 2.8
    if u > .35: tag(h, at("g", i, t, "vl"), (24, 430 + int(6 * (1 - out_cubic(seg(u, k, k + .2))))), s)
def o6(h, t):
    i = fr(t, T6, 50); u = t - T6; q = seg(u, .25, 3.25); card(h, t, 6, T6 + .1, "고체는 보통", "끝까지", L.RED); d = ImageDraw.Draw(h); y = 206; d.rectangle([92, y, 268, y + 14], fill=px.NIGHT[1], outline=INK); w = int(172 * (1 - q)); d.rectangle([94, y + 2, 94 + w, y + 12], fill=L.RAMP["prop"][1] if q < .7 else L.RED) if w > 0 else None
    [d.line([(94 + k * 17, y + 2), (94 + k * 17, y + 12)], fill=INK) for k in range(1, 10)]; px.tag(h, (24, y), "남은 양")
    if u > 3.3: tag(h, at("h", i, t, "bot"), (24, 430), "다 타야 꺼진다")
    elif u > .7: tag(h, at("h", i, t, "face"), (196, 430), "줄어드는 덩어리")
def o7(h, t):
    i = fr(t, T7, 42); u = t - T7; card(h, t, 7, T7 + .1, "둘 중 어느 쪽?", "나로호?", L.RED)
    if u > .55:
        k = int((u - .55) / .48) % 2
        if k == 0: tag(h, at("i", i, t, "s1"), (226, 400), "1단은?")
        else: tag(h, at("i", i, t, "s2"), (226, 240), "2단은?")
def o8(h, t):
    i = fr(t, T8, 54); u = t - T8; card(h, t, 8, T8 + .1, "둘 다 썼다", "1단 액체·2단 고체", GOLD[0])
    if u < 1.9 and u > .25: tag(h, at("j", i, t, "e1u" if u < .85 else "s1"), (24, 300), "1단 = 액체")
    if 2.35 < u < 3.0: tag(h, at("j", i, t, "blk"), (24, 430), "2단 = 고체 덩어리")
    if u > 3.0: chip(h, t, T8 + 3.0, "더 신기한 원리는 프로필에")
def o9(h, t):
    i = fr(t, T9, 48); u = t - T9; card(h, t, 9, T9 + .1, "누리호는 액체 로켓", "영하 183도", L.RED)
    if u > 2.5: tag(h, at("k", i, t, "wr"), (212, 214), "하얀 김")
ep.scenes = [(0, s1, lambda t: (180, 330, 1.10 - .08 * out_cubic(seg(t, 0, .6)) + 1.3 * in_cubic(seg(t, 1.85, T1B))) if t < T1B else (180, 340, 1.30 - .28 * out_cubic(seg(t, T1B, T1B + .5)) + .04 * seg(t, T1B + .5, T2)), o1),
             (T2, s2, lambda t: (180, 330, 1.0 + .05 * seg(t, T2, T2 + 1.4) + .04 * out_cubic(seg(t, T2 + 1.45, T2 + 1.7))), o2), (T3, s3, lambda t: (180, 330, z(t, T3, T4, 1.0, 1.05)), o3), (T4, s4, lambda t: (180, 320, z(t, T4, T4B, 1.0, 1.05)) if t < T4B else (180, 330, z(t, T4B, T5, 1.0, 1.06)), o4),
             (T5, s5, lambda t: (180, 340, z(t, T5, T6, 1.0, 1.05)), o5), (T6, s6, lambda t: (180, 340, z(t, T6, T7, 1.0, 1.06)), o6), (T7, s7, lambda t: (180, 230, z(t, T7, T8, 1.0, 1.06)), o7), (T8, s8, lambda t: (180, 340, 1.0 + .05 * seg(t, T8 + 2.6, T9)), o8), (T9, s9, lambda t: (180, 330, 1.0 + .10 * in_out(seg(t, T9 + 2.4, T))), o9)]
ep.shakes = [(.04, 3), (.4, 2), (.9, 2), (T2 + 1.45, 3), (T3 + 1.0, 2), (T4B + 1.45, 3), (T5 + 1.7, 2), (T5 + 3.0, 3), (T6 + .15, 3), (T8 + 1.12, 3), (T8 + 2.62, 3)]
SFX = [(0, "launch_roar"), (.05, "boom"), (1.9, "whoosh_rise"), (T1B + .1, "pop_low"), (T1B + .5, "blip"), (T1B + 1.1, "blip_soft"), (T2, "whoosh_soft"), (T2 + .5, "blip"), (T2 + 1.0, "tick"), (T2 + 1.45, "boom"), (T2 + 2.35, "blip"), (T2 + 3.2, "tick"), (T3, "whoosh_soft"), (T3 + .2, "whoosh_rise"), (T3 + 1.0, "clank"), (T3 + 1.4, "blip"), (T3 + 2.1, "blip"), (T3 + 3.0, "blip_soft"),
       (T4, "whoosh_soft"), (T4 + .35, "blip"), (T4 + 1.0, "tick"), (T4B, "whoosh_soft"), (T4B + .8, "blip"), (T4B + 1.45, "hit_crunch"), (T5, "whoosh_soft"), (T5 + .1, "launch_roar"), (T5 + 1.7, "clank"), (T5 + 2.3, "tick"), (T5 + 3.0, "boom"), (T5 + 3.8, "blip_soft"), (T6, "whoosh_soft"), (T6 + .15, "boom"), (T6 + 1.0, "tick"), (T6 + 1.8, "tick"), (T6 + 2.5, "tick"), (T6 + 3.3, "buzz_down"),
       (T7, "whoosh_soft"), *[(T7 + .55 + .48 * k, "blip" if k % 2 else "pop_low") for k in range(6)], (T8, "whoosh_soft"), (T8 + .1, "launch_roar"), (T8 + 1.12, "clank"), (T8 + 1.8, "whoosh_rise"), (T8 + 2.6, "boom"), (T8 + 3.05, "coin_get"), (T9, "whoosh_soft"), (T9 + 1.0, "tick"), (T9 + 1.9, "pop_low"), (T9 + 2.5, "blip"), (T9 + 3.4, "whoosh_rise")]
def frame(t):
    out = ep.frame(t); return px.dissolve(out, ep.frame(0), seg(t, T - .3, T)) if t > T - .3 else out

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
