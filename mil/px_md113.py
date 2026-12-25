"""MD113 장사정포요격체계 LAMD (방어망 시뮬레이션, 픽셀 v3 재제작, 34초) → out/MD113/MD113.mp4 + contact.png
사용: python mil/px_md113.py [--still 초 … | --preview 초 …]   (3D 층은 mil/assets_px_shield.py → out/MD120/px3 을 같이 씀)
흐름: 비 갠 밤 광장(젖은 바닥에 비친 도시), 쏟아지는 포탄 떼를 요격미사일이 공중에서 막음 → 발사 차량이 발사관을 세움(8단계) → 레이더 차량(판이 도는 8단계)이 여럿을 한꺼번에
→ 발사 → 도시 위 하늘의 요격 불꽃 → 수도권의 중요시설 → 시험실의 시제품(국내 연구개발) → 달력 2031 → 2029 → 더 많은 표적을 동시에(목표) → 첫 광장 + 질문.
사실: 방위사업청 보도자료(2025-01-20)·헤럴드경제·코리아타임스/연합·자유아시아방송·코리아중앙데일리(2026-04) 중 2곳 이상.
차량·미사일은 개발 중인 체계의 실제 모양이 아닌 개략 그림. 발사대 수·배치 지역·요격률·사업비·탄두 방식은 넣지 않는다."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(__file__))
from px_kit3 import *
px.SAFE = True
D = "out/MD120/px3"; ep = Ep("MD113", 34.0, D); A = ep.anc
def nite(im, n, dx=0, dy=0, **k): s = ep.spr(n, night=True, **k)[0]; im.paste(s, (int(round(dx)), int(round(dy))), s); return im
def windows(im, n, t):
    m = ep.spr(n)[2] == "lamp"; c = ((XS // 3) * 7 + (YS // 4) * 13) % 97; im = put(im, K[5], m); im = put(im, CREAM[2], m & (c % 3 == 0)); return put(im, K[2], m & (c == int(t * 1.7) * 11 % 97))
# ---------------- 젖은 광장 ----------------
HP = A("plaza")["hz"][1] + 1; GY = A("plaza")["gy"][1]
@lru_cache(None)
def plaza0():
    im = L.night_sky(HP, 5, moon=(306, 212, 14), stars=100); im = nite(im, "plaza"); dl = ep.spr("plazaF"); m = ep.spr("plaza")[2] == "teal"; return L.firelight(im, dl[0], dl[3], .55, ~m), m
def wet(im, t, m):
    """바닥에 거꾸로 비친 그림: 가까울수록 크게 흔들린다"""
    a = np.array(im); u = YS - GY; wob = (2.2 * np.sin(YS * .55 + t * 3.2) + 1.6 * np.sin(XS / 9 + YS * .23 - t * 2.1)) * np.clip(u / 60, .2, 2); sx = np.clip(XS + wob, 0, W - 1).astype(int); sy = np.clip(2 * GY - YS + 1.2 * np.sin(XS / 6 + t * 2), 0, H - 1).astype(int); r = a[sy, sx].astype(float); fade = np.clip(1.05 - u / 330, .25, 1); keep = (YS >= GY) & m & ((r.mean(-1) > 58) | (BT < .7)) & (fade > BT * .8); q = (r * .62 + np.array(K[0]) * .38).astype(np.uint8); a[m & (YS >= GY)] = K[0]; a[keep] = q[keep]; im = Image.fromarray(a)
    rp = (np.hypot((XS - 120), (YS - 520) * 3.4) - t * 46) % 90; rq = (np.hypot((XS - 262), (YS - 470) * 3.4) - t * 38) % 110; return put(im, S[1], m & (YS > GY + 20) & ((rp < 1.6) | (rq < 1.4)) & (BT < .6))
def flashsky(im, x, y, k):
    """요격 불꽃이 하늘과 건물을 물들임"""
    return im if k <= 0 else L.light_splash(im, YS < GY, x, y, 130, K[3], K[4], .55 * k)
def boom(im, a, x, y, t, k=.6, seed=6):
    if not 0 <= a < 2.4: return im
    g = out_cubic(min(1, a / .6)); im = L.smoke(im, [(x + 40 * k * g * math.cos(q * .9 + seed), y + 30 * k * g * math.sin(q * .9 + seed) + 9 * a, (10 + 15 * g) * k) for q in range(7)], seed, (K[0], K[1], K[2], K[3]), max(0, 1 - a / 2.4), 11, t=t * 1.4); im = fire(im, [(x + 20 * k * g * math.cos(q * 1.26), y + 17 * k * g * math.sin(q * 1.26), max(0, (25 - (q % 2) * 6) * k * (1 - a / 1.2))) for q in range(5)], seed, 10, t=t * 2.4); im = L.debris(im, a, int(44 * k + 8), x, y, seed, (30, 190), (0, 360), 100, 2.0, (CREAM[2], K[5], K[4], L.RED)); a < .1 and px.star(ImageDraw.Draw(im), x, y, int(40 * k + 6)); return im
def shells(im, t, P, spr="rnds"):
    """떨어지는 포탄들 [(x0, y0, x1, y1, t0, t1)] → t1에 사라짐(요격)"""
    s = ep.crop(spr)
    for x0, y0, x1, y1, t0, t1 in P:
        if t0 < t < t1: u = (t - t0) / (t1 - t0); x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u; dx, dy = x0 - x1, y0 - y1; r = math.hypot(dx, dy); im = L.contrail(im, (x + dx / r * 10, y + dy / r * 10), (x + dx / r * 74, y + dy / r * 74), 2, 6, t, 260, .8, 0, 1, 7, (K[3], K[4], K[5], CREAM[2]), .7); im.paste(s, (int(x - s.width / 2), int(y - s.height / 2)), s)
    return im
def darts(im, t, P, k=1.0):
    """솟는 요격미사일 [(x0, y0, x1, y1, t0, t1)]"""
    s0 = ep.crop("dartu"); s1 = s0.transpose(Image.FLIP_LEFT_RIGHT)
    for i, (x0, y0, x1, y1, t0, t1) in enumerate(P):
        s = s1 if x1 < x0 - 20 else s0; g = -1 if s is s1 else 1; hp = 62 if abs(y1 - y0) < 90 else 0
        if t0 < t < t1 + 1.0:
            v = clamp((t - t0) / (t1 - t0)); q = lambda w: (x0 + (x1 - x0) * (w * .35 + .65 * w * w), y0 + (y1 - y0) * w - hp * math.sin(math.pi * w)); e = v * .5 + .5 * v * v; T = [q(max(0, e - .055 * j)) for j in range(17)]; im = L.smoke(im, [(p[0], p[1] + 8, (3 + .62 * j) * k) for j, p in enumerate(T)], 4 + i, (K[1], S[1], CREAM[1], CREAM[2]), .9 * (1 - clamp((t - t1) / 1.0)), 9, t=t * 3)
            if v < 1: x, y = T[0]; im = fire(im, [(x - g * (3 + 2 * j), y + 12 + 5 * j, (6 - 1.1 * j) * k) for j in range(5)], 3, 6, t=t * 4); im.paste(s, (int(x - s.width / 2), int(y - s.height / 2)), s)
    return im
SA = [(370, 92, 296, 232, -0.4, 1.0), (136, 106, 62, 246, -0.2, 1.35), (390, 128, 316, 268, 0.2, 1.75), (118, 74, 44, 214, 0.5, 2.1), (362, 104, 288, 244, 0.9, 2.5), (154, 128, 80, 268, 1.6, 3.1), (396, 84, 322, 224, 2.3, 3.7), (126, 110, 52, 250, 2.9, 4.3)]
def stage(t, veh, m0=None, extra=None):
    """광장 + 차량 + 하늘 사건(f) → 젖은 바닥 반사"""
    im, m = plaza0(); im = windows(im.copy(), "plaza", t); im = extra(im) if extra else im
    if veh: im = nite(im, veh); dl = ep.spr(veh); im = L.firelight(im, dl[0], dl[3], .62); vm = ep.mask(veh); im = put(im, CREAM[2], vm & (ep.spr(veh)[2] == "lamp")); mm = m & ~vm; a = A(veh)["base"][1]; im = wet2(im, t, mm, vm, a)
    else: im = wet(im, t, m)
    return im
def wet2(im, t, mm, vm, by):
    """차량 발밑에서 뒤집은 반사를 먼저, 나머지는 하늘·건물 반사"""
    a = np.asarray(im); src = im; im = wet(im, t, mm); wob = (2.2 * np.sin(YS * .55 + t * 3.2)).astype(int); sy = np.clip(2 * int(by) - YS, 0, H - 1).astype(int); sx = np.clip(XS + wob, 0, W - 1).astype(int); r = a[sy, sx]; k = vm[sy, sx] & (YS > by - 6) & mm; return put(im, (r * .55 + np.array(K[0]) * .45).astype(np.uint8), k & (BT < .85))
def raid(t, veh, off=0.0, n=8):
    P = [(a, b, c, d, e + off, f + off) for a, b, c, d, e, f in SA[:n]]; mz = A(veh)["mz"]
    def ex(im):
        for a, b, c, d, e, f in P: im = flashsky(im, c, d, 1 - (t - f) / .5 if f <= t < f + .5 else 0)
        im = shells(im, t, P); im = darts(im, t, [(mz[0], mz[1], c, d, f - 1.15, f) for a, b, c, d, e, f in P])
        for i, (a, b, c, d, e, f) in enumerate(P): im = boom(im, t - f, c, d, t, .62, 6 + i)
        return im
    im = stage(t, veh, extra=ex); lit_ = max([1 - (t - (f - 1.15)) / .35 for *_, f in P if 0 < t - (f - 1.15) < .35] or [0])
    if lit_ > 0: im = L.light_splash(im, ep.mask(veh), mz[0], mz[1], 70, K[5], CREAM[2], .8 * lit_); im = L.smoke(im, [(mz[0] - 16 - 9 * k, mz[1] + 24 + 6 * k, 8 + 3 * k) for k in range(5)], 5, (K[1], K[2], S[1], CREAM[1]), .8 * lit_, 11, t=t * 3)
    return L.dust(im, t, 20, 5, 120, 420, -14, (S[1], S[2], CREAM[1]))
def hook(t): return raid(t, "lau7")
def named(t): i = int(round(7 * in_out(seg(t, 2.7, 4.6)))); im = stage(t, f"lau{i}"); return L.dust(im, t, 24, 5, 120, 420, -14, (S[1], S[2], CREAM[1]))
def radar(t):
    """판이 훑는 부채꼴 + 한꺼번에 잡힌 점들"""
    n = f"rad{int(t * 5) % 8}"; a = A(n); fx, fy = a["face"]; P = [(210 + 26 * (k % 5), 196 + 17 * (k // 5) + 8 * (k % 2)) for k in range(10)]; P = [(x - (t - 5.2) * 13 - 60 * (k % 3), y + (t - 5.2) * 9) for k, (x, y) in enumerate(P)]
    def ex(im):
        an = np.degrees(np.arctan2(YS - fy, XS - fx)); c = -64 + 34 * math.sin(t * 2.2); q = np.abs(an - c); r = np.hypot(XS - fx, YS - fy); f = (q < 22) & (YS < GY); e = 1 - q / 22; im = put(im, Q[2], f & (e * .38 > BT)); im = put(im, Q[3], f & ((r - t * 130) % 34 < 4) & (e > BT)); im = put(im, CREAM[2], f & ((r - t * 130) % 34 < 1.5) & (e * 1.2 > BT)); s = ep.crop("rnds")
        for k, (x, y) in enumerate(P):
            im = L.contrail(im, (x + 7, y - 8), (x + 40, y - 48), 2, 4, t, 260, .7, 0, 1, 7, (K[3], K[4], K[5], CREAM[2]), .7); im.paste(s, (int(x - s.width / 2), int(y - s.height / 2)), s)
            if t > 5.8 + k * .13: px.brackets(ImageDraw.Draw(im), [int(x) - 12, int(y) - 11, int(x) + 12, int(y) + 11], L.RED, 5, 0)
        return im
    return L.dust(stage(t, n, extra=ex), t, 20, 5, 120, 420, -14, (S[1], S[2], CREAM[1]))
def launch(t):
    mz = A("lau7")["mz"]; P = [(mz[0], mz[1], x, y, 8.15 + .42 * k, 9.5 + .42 * k) for k, (x, y) in enumerate(((330, 60), (300, 40), (346, 80), (320, 50), (290, 40), (340, 60)))]; im = stage(t, "lau7", extra=lambda im: darts(im, t, P, 1.3)); f = (t - 8.15) % .42; k = 1 - f / .42 if 8.15 < t < 10.4 else 0; im = L.light_splash(im, ep.mask("lau7") | (YS > GY), mz[0], mz[1] + 20, 110, K[4], K[5], .7 * k); g = clamp((t - 8.15) / 2); im = L.smoke(im, [(mz[0] - 20 - 15 * j * g + 6 * math.sin(j * 3), mz[1] + 40 + 9 * (j % 5) + 18 * g, 9 + 9 * g + 2 * (j % 3)) for j in range(10)], 5, (K[1], K[2], S[1], CREAM[1]), .85, 13, t=t * 2.5) if g > 0 else im; return im
# ---------------- 도시 위 하늘 ----------------
HC = A("city")["hz"][1] + 1
@lru_cache(None)
def cbg(): im = L.night_sky(HC + 40, 5, moon=(306, 220, 14), stars=110); im = L.ridge(im, HC + 34, 40, 5, (K[0], K[1], K[2])); return nite(im, "city", hz=HC)
def city(t):
    im = windows(cbg().copy(), "city", t); m = ep.spr("city", hz=HC)[2] == "teal"; im = put(im, Q[0], m); im = put(im, Q[1], m & (((YS + t * 5) % 4) < 1)); return put(im, K[4], m & (((YS + 3 * np.sin(XS / 7 + t * 3)).astype(int) % 5) < 2) & ((XS // 4 * 7) % 11 < 4) & (BT < .75))
def volley(t, t0, n, rate, seed=3, x0=40, x1=300, y0=214, y1=300):
    """n발이 차례로 떨어지고 하나하나 공중에서 막힘"""
    rn = random.Random(seed); P = []; g = A("city")["roof"]
    for k in range(n): x, y = rn.uniform(x0, x1), rn.uniform(y0, y1); f = t0 + .55 + k * rate; P.append((x + 78, y - 150, x, y, f - 1.5, f))
    im = city(t)
    for a, b, c, d, e, f in P: im = L.light_splash(im, YS > HC + 20, c, d + 120, 90, K[3], K[4], .4 * (1 - (t - f) / .5)) if f <= t < f + .5 else im
    im = shells(im, t, P); im = darts(im, t, [(g[0] + 14 * (i % 3), g[1] + 20, c, d, f - 1.1, f) for i, (a, b, c, d, e, f) in enumerate(P)])
    for i, (a, b, c, d, e, f) in enumerate(P): im = boom(im, t - f, c, d, t, .55, 6 + i)
    return L.dust(im, t, 20, 5, 140, 420, -14, (K[3], S[1], S[2]))
def block(t): return volley(t, 10.7, 9, .32)
KEY = [A("city")[k] for k in ("k0", "k1")] + [(188, 372)]
def guard(t):
    """지키는 곳: 큰 건물 위로 겹겹이 퍼지는 막"""
    im = city(t); f = t - 13.4; c = (180, 440)
    for k in range(3):
        R_ = (176 + 34 * k) * out_cubic(clamp((f - .25 * k) / .9)); r = np.hypot(XS - 180, (YS - c[1] - 30) * 1.15); e = (np.abs(r - R_) < 2) & (YS < c[1] + 30); im = put(im, (Q[3], Q[2], CREAM[2])[k], e); im = put(im, Q[2], (r < R_) & (r > R_ - 16) & (YS < c[1] + 30) & (BT < .22)); w = (np.degrees(np.arctan2(YS - c[1] - 30, XS - 180)) + t * 50 * (1 if k % 2 else -1)) % 60; im = put(im, CREAM[2], e & (w < 7)) if R_ > 9 else im
    for i, (x, y) in enumerate(KEY):
        q = 15 + 2 * math.sin(t * 6 + i)
        if f > .5 + .4 * i: px.brackets(ImageDraw.Draw(im), [int(x - q), int(y - q), int(x + q), int(y + q + 6)], GOLD[1], 6, 0)
    return L.dust(im, t, 20, 5, 140, 420, -14, (K[3], S[1], S[2]))
# ---------------- 시험실 ----------------
@lru_cache(None)
def lab0(): im = nite(Image.new("RGB", (W, H), K[0]), "lab", grime=.04); dl = ep.spr("labF", grime=.04); return L.firelight(im, dl[0], dl[3], .55)
def lab(t):
    im = lab0().copy(); a = A("lab"); s, m, cls, _ = ep.spr("lab", grime=.04)
    for q in range(3):
        x0, y0 = a[f"s{q}0"]; x1, y1 = a[f"s{q}3"]; b = (XS > x0 + 1) & (XS < x1 - 1) & (YS > y0 + 1) & (YS < y1 - 1); im = put(im, Q[0], b); im = put(im, Q[1], b & (((XS - x0) % 9 < 1) | ((YS - y0) % 9 < 1))); v = (y0 + y1) / 2 + (y1 - y0) * .30 * np.sin((XS - x0) / (3 + q * 2) + t * (5 + q)) * np.cos((XS - x0) / 17 - t); im = put(im, (GOLD[1], Q[3], K[5])[q], b & (np.abs(YS - v) < 1.1)); im = put(im, CREAM[2], b & (np.abs(XS - x0 - (t * 34) % (x1 - x0)) < 1))
    b = (XS - 30 - (t * 80) % 420); w = m & np.isin(cls, ("white", "steel", "expl")) & (YS > a["c"][1] - 40) & (YS < a["c"][1] + 40); im = put(im, Q[3], w & (np.abs(b) < 9) & (BT < .7)); im = put(im, CREAM[2], w & (np.abs(b) < 1.5)); return L.dust(im, t, 34, 5, 160, 540, 8, (K[4], Q[3], CREAM[1]))
def early(t):
    """달력이 앞당겨짐(숫자는 글자층): 도시 위로 불빛이 뒤에서 앞으로 흐름"""
    im = city(t); y = 430; f = t - 20.8; d = ImageDraw.Draw(im); x = 296 - 170 * in_out(seg(t, 22.2, 23.6)); d.line([40, y, 296, y], fill=INK, width=7); d.line([40, y, 296, y], fill=S[1], width=3)
    for k in range(5): X = 296 - k * 42.5; d.rectangle([X - 2, y - 7, X + 2, y + 7], fill=CREAM[1], outline=INK)
    d.line([x, y, 296, y], fill=GOLD[1], width=3); q = 7 + math.sin(t * 7); d.ellipse([x - q, y - q, x + q, y + q], fill=GOLD[1], outline=INK, width=2); d.ellipse([x - 2, y - 4, x + 2, y], fill=CREAM[2]); return L.dust(im, t, 26, 5, 140, 420, -40, (K[4], S[1], CREAM[1]))
def many(t): return volley(t, 25.0, 19, .20, 9, 40, 300, 208, 318)
def last(t): return raid(t, "lau7", 29.8)

z = lambda t, a, b, z0, z1, d=.8: z0 - (z0 - 1) * out_cubic(seg(t, a, a + d)) + (z1 - 1) * in_out(seg(t, a + d, b))
ep.scenes = [(0, hook, lambda t: (190, 335, z(t, 0, 2.6, 1.2, 1.06))), (2.6, named, lambda t: (190, 345, z(t, 2.6, 5.2, 1.35, 1.14))), (5.2, radar, lambda t: (180, 335, z(t, 5.2, 8.0, 1.3, 1.08))), (8.0, launch, lambda t: (190, 345, z(t, 8, 10.6, 1.3, 1.08))), (10.6, block, lambda t: (180, 330, z(t, 10.6, 13.4, 1.25, 1.10))), (13.4, guard, lambda t: (180, 340, z(t, 13.4, 17, 1.25, 1.06))),
    (17.0, lab, lambda t: (180, 335, z(t, 17, 20.8, 1.35, 1.10))), (20.8, early, lambda t: (180, 345, z(t, 20.8, 25, 1.15, 1.04))), (25, many, lambda t: (180, 330, z(t, 25, 29.6, 1.2, 1.06))), (29.6, last, lambda t: (190, 335, z(t, 29.6, 34, 1.25, 1.2)))]
# ---------------- 글자(고정층) ----------------
def o1(h, t): d = px.sign(h, [34, 104, 326, 190], None); px.text(d, (190, 115), "떨어지는 포탄 떼", INK, FB22, "mt"); px.text(d, (180, 152), "미사일로 막는다?", GOLD[0], FB22, "mt")
def o2(h, t):
    lines(h, t, 2.8, "'한국형 아이언돔'", "장사정포요격체계", GOLD[1], sc=1)
    if t > 3.6: px.tag(h, (110, 456), "개발 중 · 개략 그림")
def o3(h, t): lines(h, t, 5.4, "레이더가", "한꺼번에", GOLD[1]); (t > 6) and tag(h, ep.at(t, *A("rad0")["face"]), (30, 452), "레이더(개략)")
def o4(h, t): lines(h, t, 8.2, "발사대에서", "요격미사일", GOLD[1]); (t > 8.8) and tag(h, ep.at(t, *A("lau7")["mz"]), (30, 452), "발사대(개략)")
def o5(h, t): lines(h, t, 10.8, "땅에 떨어지기 전", "공중에서", GOLD[1])
def o6(h, t): lines(h, t, 13.6, "지키는 곳은", "수도권", GOLD[1]); (t > 14.6) and px.tag(h, (104, 456), "국가·군사 중요시설")
def o7(h, t): lines(h, t, 17.2, "국방과학연구소 주관", "국내 연구개발", GOLD[1], sc=1); (t > 18) and tag(h, ep.at(t, *A("lab")["c"]), (40, 452), "시제품(개략)")
def o8(h, t):
    k = pop(t, 20.9); y = 2031 - int(round(2 * in_out(seg(t, 22.2, 23.6)))); title(h, 180, 110 + k, "시제품 전력화 목표", CREAM[2], 1); title(h, 176, 138 + k, f"{y}년", GOLD[1] if y < 2031 else S[2], 3, w=3)
    if t > 23.7: px.tag(h, (130, 456), "2년 당김")
    elif t > 21.4: px.tag(h, (104, 456), "2026년 4월 결정")
def o9(h, t): lines(h, t, 25.2, "목표: 아이언돔보다", "많은 표적", GOLD[1]); (t > 26) and px.tag(h, (110, 456), "개발 목표(계획)")
def o10(h, t):
    if t > 29.8: k = pop(t, 29.8); d = px.sign(h, [34, 104 + k, 326, 190 + k], None); px.text(d, (190, 115 + k), "3년 뒤 수도권 하늘", INK, FB22, "mt"); px.text(d, (180, 152 + k), "달라져 있을까?", GOLD[0], FB22, "mt")
    if t > 31: px.tag(h, (104, 456), "2026년 12월 기준")
ep.scenes = [(*q, o) for q, o in zip(ep.scenes, (o1, o2, o3, o4, o5, o6, o7, o8, o9, o10))]; ep.shakes = [(1.0, 2), (1.75, 2), (8.15, 3)]
SFX = [(0, "alarm_2tone"), (.1, "launch_roar"), (1.0, "boom"), (1.35, "boom"), (1.75, "hit_crunch"), (2.1, "boom"), (2.5, "boom"), (2.7, "buzz_down"), (2.8, "pop_low"), (3.6, "blip"), (4.6, "clank"), (5.2, "radar_ping"), (5.4, "pop_low")] + [(5.8 + k * .13, "tick") for k in range(10)] + [(7.2, "radar_ping"), (7.7, "lock_beep"), (8.0, "whoosh_soft"), (8.15, "launch_roar"), (8.57, "launch_roar"), (9.0, "launch_roar"), (9.4, "whoosh_rise"), (9.84, "launch_roar"), (10.6, "whoosh_soft"), (10.8, "pop_low")] + [(11.25 + k * .32, "boom" if k % 2 else "hit_crunch") for k in range(6)] + [(13.4, "whoosh_soft"), (13.6, "pop_low"), (13.9, "blip"), (14.3, "blip"), (14.7, "blip"), (15.5, "coin_get"), (16.4, "blip_soft"), (17, "whoosh_soft"), (17.2, "pop_low"), (18, "blip"), (18.8, "zap"), (19.8, "blip_soft"), (20.8, "whoosh_soft"), (20.9, "pop_low"), (21.4, "blip")] + [(22.3 + k * .13, "tick") for k in range(10)] + [(23.65, "coin_get"), (24.4, "blip_soft"), (25, "alarm_2tone"), (25.2, "pop_low")] + [(25.55 + k * .4, "boom" if k % 2 else "hit_crunch") for k in range(9)] + [(29.6, "whoosh_soft"), (29.8, "launch_roar"), (29.85, "pop_low"), (30.8, "boom"), (31.15, "boom"), (31.55, "hit_crunch"), (31.9, "boom"), (32.3, "boom"), (32.9, "hit_crunch"), (33.5, "boom")]
frame = ep.frame
if __name__ == "__main__": ep.run(SFX, "briefing")
