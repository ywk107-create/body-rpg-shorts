"""MD107 대포병탐지레이더-II (병기 해부, 픽셀 v3 재제작, 34초) → out/MD107/MD107.mp4 + contact.png
사용: python mil/px_md107.py [--still 초 … | --preview 초 …]   (3D 층은 mil/assets_px_radar_v3.py → out/px3_md107)
흐름: 노을 언덕의 레이더 차량이 하늘을 가르는 포탄을 잡음 → 날아가는 포탄 → 옆에서 본 들판: 포물선을 재고 거꾸로 되짚어 산 너머 쏜 곳
→ 아군 자주포로 좌표 자동 전송 → 레이더 판으로 줌인 → 덮개가 열리며 송수신 모듈(3D 16단계) → 판은 그대로, 파면만 기운다
→ 내려다본 들판에 40km·60km 고리(2018년 첫 전력화) → 첫 장면으로.
사실은 대본 sources의 2곳 이상 확인된 것만. 배치 지역·동시 표적 수·사업비 없음, 들판·크기는 개략 그림."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(__file__))
from px_kit3 import *
px.SAFE = True
D = "out/px3_md107"; ep = Ep("MD107", 34.0, D); A = ep.anc
def arc(p0, pk, p1, u):
    """세 점을 지나는 포물선"""
    a = (1 - u) ** 2; b = 2 * u * (1 - u); c = u * u; q = (2 * pk[0] - (p0[0] + p1[0]) / 2, 2 * pk[1] - (p0[1] + p1[1]) / 2); return a * p0[0] + b * q[0] + c * p1[0], a * p0[1] + b * q[1] + c * p1[1]
def ground(hz, seed=3, n="hill", r=(46, 22), drift=0):
    im = L.sky(hz, seed, drift=drift).copy(); im = L.ridge(im, hz, r[0], 5, (K[1], K[2], K[3])); im = L.ridge(im, hz, r[1], 11, (K[0], K[1], K[2]), 40, 40); return ep.over(im, n, hz=hz)
base = lru_cache(None)(ground)
def beam(im, x, y, tx, ty, t, k=1.0, w=17, cols=(Q[2], Q[3], CREAM[2])):
    """전파 다발: 넓어지는 부채꼴 + 흘러가는 파면"""
    dx, dy = tx - x, ty - y; R_ = math.hypot(dx, dy); an = np.degrees(np.arctan2(YS - y, XS - x)) - math.degrees(math.atan2(dy, dx)); an = (an + 180) % 360 - 180; r = np.hypot(XS - x, YS - y); f = (np.abs(an) < w) & (r < R_ + 26); e = 1 - np.abs(an) / w
    im = put(im, cols[0], f & (e * .42 * k > BT)); ph = (r - t * 130) % 34; im = put(im, cols[1], f & (ph < 4) & (e * 1.1 * k > BT)); return put(im, cols[2], f & (ph < 1.6) & (e * 1.3 * k > BT))
SHC = A("shs")["c"]
def shell(im, x, y, tail=None):
    """작은 포탄 + 지나온 자국"""
    if tail:
        d = ImageDraw.Draw(im)
        for i, p in enumerate(tail): c = (CREAM[2], K[5], K[4], K[3])[min(3, i * 4 // len(tail))]; w = 2 if i < len(tail) * .4 else 1; X, Y = int(p[0]), int(p[1]); d.rectangle([X, Y, X + w - 1, Y + w - 1], fill=c)
    return ep.over(im, "shs", x - SHC[0], y - SHC[1], grime=0)

# ---------------- A) 노을 언덕 (0~5초, 끝) ----------------
HA = A("hill")["hz"][1] + 1; FC = A("hill")["face"]; P0, PK, P1 = (-34, 246), (178, 204), (396, 300)
def hill(t, back=False):
    im = base(HA).copy(); lp = lambda q: arc(P0, PK, P1, q); u = ((t + (.9 if t < 5 else -31.4 + .4)) % 2.6) / 2.6; x, y = lp(u); fx, fy = FC[0] - 14, FC[1] - 8
    im = beam(im, fx, fy, x, y, t, .95 if 0 < u < .8 else .5, 13)
    if back:                                                                                  # 지나온 길을 거꾸로 되짚은 점선
        d = ImageDraw.Draw(im); k = in_out(seg(t, 31.7, 33.0)); px.dotted(d, [lp(1 - q / 50 * k) for q in range(51)], 1, GOLD[1], 4, 3, t * 26)
    im = shell(im, x, y, [lp(max(0, u - q * .008)) for q in range(44)]);
    if 0 < u < .8: px.brackets(ImageDraw.Draw(im), [int(x) - 15, int(y) - 12, int(x) + 15, int(y) + 12], L.RED, 6, 0)
    d = ImageDraw.Draw(im)
    if int(t * 3) % 2: a = A("hill")["shelter"]; d.rectangle([a[0] - 2, a[1] - 12, a[0], a[1] - 10], fill=L.RED)
    return L.meadow(L.dust(im, t, 26, 5, 380, 600), t, 574, 3, t * 5)

# ---------------- B) 날아가는 포탄 (5~7.6초) ----------------
@lru_cache(None)
def skyb(): return L.sky(470, 3)
def fly(t):
    f = t - 5; im = L.cloudsea(skyb().copy(), 470, 400 + f * 150, seed=40, bob=16 * f); d = ImageDraw.Draw(im); y = 332 - 12 * math.sin(f * 1.1); rn = random.Random(4)
    for i in range(20): X = (rn.uniform(0, 520) - f * 900 * rn.uniform(.6, 1.2)) % 520 - 90; Y = rn.uniform(190, 500); d.line([X, Y, X + rn.uniform(20, 80), Y + 3], fill=(K[3], K[4], K[5])[i % 3])
    im = L.contrail(im, (74, y - 2), (-60, y + 18), 13, 30, t, 460, .8, 0, 1.3, 7, (K[2], K[3], K[4], K[5]), 1.2); im = ep.over(im, f"sh{int(f * 15) % 5}", -14, y - 320, grime=.04); x = 345; im = L.streaks(im, x, y + 4, 180, 24, 9, 8, 90, int(t * 15), (K[5], CREAM[2]))
    return L.cloud_row(im, 556, 200 + f * 900, 25, 60, 16, 40, (K[0], K[1], K[2], K[3], K[4]), 34, 720, 420, .02)

# ---------------- C) 들판 옆모습 (7.6~13.4초) ----------------
VA = A("valley"); HV = VA["hz"][1] + 1; G0 = VA["gun"]; FV = VA["face"]; VP = (188, 196); V1 = (min(372, VA["imp"][0]), VA["imp"][1])
MP = (.30, .42, .54, .66, .78)
def valley(t):
    im = vsky().copy(); lp = lambda q: arc(G0, VP, V1, q); d = ImageDraw.Draw(im); u = .10 + .72 * seg(t, 7.6, 10.5); tr = in_out(seg(t, 10.5, 12.3)); x, y = lp(u)
    im = beam(im, FV[0] - 4, FV[1] - 4, x, y, t, 1.0 if tr == 0 else .35, 10); im = ep.over(im, "valley"); d = ImageDraw.Draw(im)
    if tr == 0: px.dotted(d, [lp(q / 60 * u) for q in range(61)], 1, S[1], 2, 5, 0)
    n = sum(u >= q for q in MP)
    for q in MP[:n]: X, Y = lp(q); d.rectangle([X - 5, Y - 5, X + 5, Y + 5], outline=INK); d.rectangle([X - 4, Y - 4, X + 4, Y + 4], outline=GOLD[1]); d.rectangle([X - 1, Y - 1, X + 1, Y + 1], fill=CREAM[2])
    if tr > 0:                                                                                # 거꾸로 되짚기
        P = [lp(MP[-1] - (MP[-1]) * q / 70 * tr) for q in range(71)]; d.line(P, fill=INK, width=5); px.dotted(d, P, 1, GOLD[1], 5, 3, t * 34); X, Y = P[-1]; d.ellipse([X - 5, Y - 5, X + 5, Y + 5], fill=GOLD[1], outline=INK); d.point((X, Y - 2), fill=CREAM[2])
    im = shell(im, *lp(min(.97, u + .10 * seg(t, 10.5, 13.4))), [lp(max(0, u - q * .006)) for q in range(24)] if tr == 0 else None); g = VA["gun0"]
    if t > 12.25:
        a = t - 12.25; k = 1 + .6 * max(0, 1 - a * 4); d = ImageDraw.Draw(im); w = 26 * k; px.brackets(d, [g[0] - w, g[1] - w * .8, g[0] + w, g[1] + w * .7], L.RED, 9, 0); r = (a * 60) % 44; d.ellipse([g[0] - r, g[1] - r * .4 + 8, g[0] + r, g[1] + r * .4 + 8], outline=L.RED)
    if t < 8.2: im = L.smoke(im, [(G0[0] + 6 + i * 4, G0[1] - 4 - i * 6 - 12 * (t - 7.6), 7 + i * 2) for i in range(5)], 5, (K[1], K[2], S[1], CREAM[1]), 1 - (t - 7.6) / .7, 8, t=t)
    return L.meadow(L.dust(im, t, 26, 5, 380, 600), t, 512, 7, t * 5)
@lru_cache(None)
def vsky(): im = L.sky(HV, 7).copy(); im = L.ridge(im, HV, 44, 15, (K[1], K[2], K[3])); im = L.ridge(im, HV + 6, 20, 21, (K[0], K[1], K[2]), 40, 30); return put(im, E[0], YS > HV + 6)

# ---------------- D) 아군 포병 (13.4~15.8초) ----------------
HK = A("k9")["hz"][1] + 1; TU = A("k9")["tur"]
def k9(t):
    f = t - 13.4; im = base(HK, 9, "k9").copy(); d = ImageDraw.Draw(im); ax, ay = TU[0] - 6, TU[1] - 72
    for k in range(5):                                                                        # 하늘을 건너오는 좌표 신호
        u = (f * .75 + k / 5) % 1; x = -20 + (ax + 20) * u; y = 190 + (ay - 190) * u - 34 * math.sin(math.pi * u)
        for r in (5, 9, 13): d.arc([x - r, y - r, x + r, y + r], -48, 48, fill=(CREAM[2], GOLD[1], GOLD[0])[(r - 5) // 4], width=2)
    r = (f * 46) % 40; d.ellipse([ax - r, ay - r * .8, ax + r, ay + r * .8], outline=GOLD[1]); im = L.light_splash(im, ep.mask("k9") & (YS < TU[1] + 40), ax + 10, ay + 40, 70, GOLD[1], K[5], .30 + .25 * math.sin(t * 9))
    return L.meadow(L.dust(im, t, 26, 5, 380, 600), t, 566, 5, t * 5)

# ---------------- E) 레이더 판 → 모듈 → 파면 (15.8~25.6초) ----------------
HF = A("face")["hz"][1] + 1; F2 = A("face")["face"]
def face(t):
    im = base(HF, 5, "face").copy(); m = ep.mask("face", hz=HF) & (ep.spr("face", hz=HF)[2] == "conc"); q = (XS * .35 + YS - t * 130) % 190; im = put(im, Q[3], m & (q < 22) & (BT < .6 - q / 40)); im = put(im, CREAM[2], m & (q < 2)); cell = ((XS // 11 + YS // 11 * 3 + int(t * 8)) % 13) < 1; im = put(im, Q[2], m & cell & (BT < .6))
    for k in range(4): r = (t * 90 + k * 40) % 160; d = ImageDraw.Draw(im); d.arc([F2[0] - 30 - r, F2[1] - r, F2[0] - 30 + r, F2[1] + r], 150, 215, fill=(CREAM[2], Q[3], Q[2], K[2])[min(3, int(r // 42))], width=2)
    return L.dust(im, t, 26, 5, 380, 600)
@lru_cache(None)
def shop():
    """단면 뒤 배경: 어두운 레이더 화면 격자"""
    im = Image.new("RGB", (W, H), K[0]); r = np.hypot(XS - 180, YS - 330); v = L.fbm(XS / 60, YS / 60, 4); im = put(im, L.steps(np.clip(.62 - r / 420 + (v - .5) * .4, 0, 1), (INK, K[0], K[1], Q[1]), .6), YS >= 0); return put(im, Q[1], ((np.abs(r % 62) < 1) | (np.abs((XS - 180) % 62) < 1) | (np.abs((YS - 330) % 62) < 1)) & (BT < .5))
def swp(im, t):
    a = (np.degrees(np.arctan2(YS - 330, XS - 180)) - t * 70) % 360; return put(im, Q[2], (a > 300) & ((a - 300) / 60 * .5 > BT))
def mods(t):
    e = seg(t, 18.6, 20.4); i = int(round(15 * e)); im = swp(shop().copy(), t); dy = 26 + 4 * math.sin(t * 1.4); im = ep.over(im, f"mod{i:02d}", 4, dy, grime=.04)
    if e > .5:
        n = f"mod{i:02d}"; m = ep.mask(n, 4, dy, grime=.04) & (shifted(ep.spr(n, grime=.04)[2], 4, dy) == "copper"); cx, cy = (XS // 32), (YS // 32); im = put(im, CREAM[2], m & ((cx * 3 + cy * 5 + int(t * 9)) % 7 < 2)); im = put(im, K[5], m & ((cx * 3 + cy * 5 + int(t * 9)) % 7 == 3))
    return L.dust(im, t * 2, 30, 6, 120, 560, -16, (Q[2], K[4], CREAM[1]))
def tilt(t): return 34 * math.sin((t - 21.6) * 1.75)
def row(t):
    im = swp(shop().copy(), t); dy = 44; a = A("row"); th = math.radians(tilt(t)); d = ImageDraw.Draw(im); y0 = a["a4"][1] + dy - 8; x0 = 182
    u = (XS - x0) * math.sin(th) + (y0 - YS) * math.cos(th); v = (XS - x0) * math.cos(th) - (y0 - YS) * math.sin(th); al = (u > 4) & (np.abs(v) < 146 * math.cos(th) + 10 - 0 * u) & (YS < y0 - 6); k = np.clip(1.15 - u / 330, 0, 1); ph = (u - t * 70) % 30
    im = put(im, K[4], al & (ph < 7) & (k * .8 > BT)); im = put(im, CREAM[2], al & (ph > 2) & (ph < 4.5) & (k * 1.2 > BT)); im = put(im, Q[1], al & (ph > 9) & (BT < .2))
    im = ep.over(im, "row", 0, dy, grime=.04); d = ImageDraw.Draw(im)
    for i in range(9):                                                                        # 모듈마다 조금씩 늦게 쏜다
        x, y = a[f"a{i}"][0], a[f"a{i}"][1] + dy; q = ((t * 70 - (x - x0) * math.sin(th)) % 30) / 30; c = CREAM[2] if q < .25 else K[5] if q < .5 else K[3]; d.ellipse([x - 5, y - 12, x + 5, y - 2], fill=c, outline=INK); r = 6 + 16 * q; d.arc([x - r, y - 8 - r, x + r, y - 8 + r], 200, 340, fill=c)
    ex, ey = x0 + math.sin(th) * 176, y0 - math.cos(th) * 176; d.line([x0, y0 - 16, ex, ey], fill=INK, width=5); d.line([x0, y0 - 16, ex, ey], fill=GOLD[1], width=2)
    for s in (-1, 1): q = th + math.radians(180 + 24 * s); d.line([ex, ey, ex + math.sin(q) * 16, ey - math.cos(q) * 16], fill=GOLD[1], width=3)
    return L.dust(im, t * 2, 30, 6, 120, 560, -16, (Q[2], K[4], CREAM[1]))

# ---------------- F) 40km → 60km (25.6~31.4초) ----------------
HR = 176; RG = A("range")
@lru_cache(None)
def rsky(): return L.sky(196, 9).copy()
def ring(r, k=1.0): c = (RG["c"][0], RG["c"][1] - 6); return [(c[0] + (RG[f"{r}_{j}"][0] - c[0]) * k, c[1] + (RG[f"{r}_{j}"][1] - c[1]) * k) for j in range(23)]
def rng(t):
    im = ep.over(rsky().copy(), "range"); m = ep.mask("range") & (YS > 150); c = (RG["c"][0], RG["c"][1] - 6)
    for r, t0, col, cl in ((60, 28.9, GOLD[1], K[5]), (40, 26.0, S[1], CREAM[1])):
        k = out_cubic(seg(t, t0, t0 + 1.0))
        if k <= 0: continue
        P = ring(r, k); M_ = Image.new("L", (W, H)); ImageDraw.Draw(M_).polygon([c] + P, fill=255); f = np.asarray(M_) > 0; im = put(im, col, f & m & (BT < (.16 if r == 60 else .13))); d = ImageDraw.Draw(im); d.line(P, fill=INK, width=6); d.line(P, fill=col, width=3); d.line(P, fill=cl, width=1); [d.line([P[j], P[j + 1]], fill=CREAM[2], width=3) for j in range(22) if (j + int(t * 10)) % 9 == 0]
    a = -62 + (t * 46) % 124; R_ = 60 if t > 29.4 else 40; q = (np.degrees(np.arctan2(XS - c[0], c[1] - YS)) - a); im = put(im, Q[3], m & (q < 0) & (q > -14) & (np.hypot(XS - c[0], (YS - c[1]) * 1.5) < R_ * 5.4) & ((1 + q / 14) * .5 > BT)) if t > 26.5 else im
    return L.meadow(L.dust(ep_top(im, t), t, 22, 5, 200, 600, -10, (K[4], K[5], O[2])), t, 590, 9, t * 5)
def ep_top(im, t):
    x, y = RG["top"]; r = (t * 40) % 34; ImageDraw.Draw(im).ellipse([x - r, y - r * .5 + 10, x + r, y + r * .5 + 10], outline=CREAM[2]); return im

z = lambda t, a, b, z0, z1, d=.8: z0 - (z0 - 1) * out_cubic(seg(t, a, a + d)) + (z1 - 1) * in_out(seg(t, a + d, b))
ep.scenes = [(0, hill, lambda t: (178 - 40 * in_out(seg(t, 2.6, 3.4)), 330, z(t, 0, 2.6, 1.10, 1.05) + .32 * in_out(seg(t, 2.6, 3.5)))), (5.0, fly, lambda t: (190, 330, z(t, 5, 7.6, 1.35, 1.06))), (7.6, valley, lambda t: (180 - 80 * in_out(seg(t, 12.2, 13.2)), 330 + 40 * in_out(seg(t, 12.2, 13.2)), z(t, 7.6, 12, 1.15, 1.03) + .75 * in_out(seg(t, 12.2, 13.2)))),
    (13.4, k9, lambda t: (170, 340, z(t, 13.4, 15.8, 1.2, 1.08))), (15.8, face, lambda t: (180, 324, z(t, 15.8, 17.8, 1.2, 1.05) + 1.5 * in_cubic(seg(t, 17.7, 18.4)))), (18.4, mods, lambda t: (182, 345, z(t, 18.4, 21.6, 1.5, 1.03))), (21.6, row, lambda t: (182, 345, z(t, 21.6, 25.6, 1.25, 1.06))), (25.6, rng, lambda t: (180, 335, z(t, 25.6, 31.4, 1.35, 1.05, 1.2))), (31.4, lambda t: hill(t, True), lambda t: (178, 330, z(t, 31.4, 34, 1.2, 1.10)))]
# ---------------- 글자(고정층) ----------------
def o1(h, t):
    if t < 2.6: d = px.sign(h, [34, 104, 326, 190], None); px.text(d, (190, 115), "날아온 포탄으로", INK, FB22, "mt"); px.text(d, (180, 152), "쏜 포를 찾는다?", GOLD[0], FB22, "mt")
    else:
        k = pop(t, 2.7); title(h, 180, 110 + k, "대포병탐지레이더-II", CREAM[2], 1); title(h, 180, 140 + k, "2017", GOLD[1], 3, w=3)
        if t > 3.4: title(h, 180, 208 + k, "국내 개발", CREAM[1], 1)
def o2(h, t): lines(h, t, 5.2, "포탄이 그리는", "포물선", GOLD[1])
def o3(h, t):
    lp = lambda q: arc(G0, VP, V1, q)
    if t < 10.4:
        lines(h, t, 7.8, "날아오는 길을", "잰다", GOLD[1])
        if t > 9: tag(h, ep.at(t, *lp(.42)), (24, 224), "잰 자리")
    else: lines(h, t, 10.5, "그 길을", "거꾸로", GOLD[1])
    if t > 12.7: g = VA["gun0"]; tag(h, ep.at(t, g[0] + 12, g[1] - 14), (160, 318), "쏜 곳")
def o4(h, t):
    lines(h, t, 13.6, "쏜 곳 좌표를", "자동 전송", GOLD[1])
    if t > 14.2: tag(h, ep.at(t, TU[0] + 20, TU[1] - 10), (180, 262), "아군 포병")
def o5(h, t): lines(h, t, 16.0, "비결은 평평한 판", "능동위상배열", CREAM[2], sc=1); 
def o6(h, t): lines(h, t, 19.0, "판 속에 가득한", "송수신 모듈", GOLD[1], sc=1)
def o7(h, t): lines(h, t, 21.8, "판은 그대로", "방향만", GOLD[1])
def o8(h, t):
    r, v = (40, "약") if t < 28.9 else (60, "넘게"); k = pop(t, 26 if r == 40 else 28.9); n = int(r * out_cubic(seg(t, 26.0, 26.8))) if r == 40 else int(40 + 20 * out_cubic(seg(t, 28.9, 29.8)))
    if t > 26: title(h, 180, 108 + k, "전에 쓰던 수입 레이더" if r == 40 else "대포병탐지레이더-II", CREAM[1], 1); b = title(h, 166, 136 + k, str(n), S[2] if r == 40 else GOLD[1], 4, w=3); title(h, b[2] + 32, b[3] - 34, "km", CREAM[2], 2); title(h, b[0] - 28, b[3] - 24, "약", CREAM[2], 1) if r == 40 else title(h, 286, b[3] - 62, "넘게", CREAM[2], 1)
    if t > 30.1: px.tag(h, (110, 468), "2018년 첫 전력화")
def o9(h, t):
    if t > 31.6: k = pop(t, 31.6); d = px.sign(h, [34, 104 + k, 326, 190 + k], None); px.text(d, (190, 115 + k), "포탄이 날아온 길이", INK, FB22, "mt"); px.text(d, (180, 152 + k), "곧 쏜 곳", GOLD[0], FB22, "mt")
ep.scenes = [(*q, o) for q, o in zip(ep.scenes, (o1, o2, o3, o4, o5, o6, o7, o8, o9))]
SFX = [(0, "whoosh_rise"), (.05, "radar_ping"), (1.1, "lock_beep"), (1.9, "radar_ping"), (2.7, "pop_low"), (3.4, "blip"), (4.2, "radar_ping"), (5, "whoosh_rise"), (5.2, "pop_low"), (6.3, "whoosh_soft"), (7.6, "launch_roar")] + [(7.6 + (q - .10) / .72 * 2.9, "blip") for q in MP] + [(10.5, "whoosh_rise")] + [(10.7 + i * .16, "tick") for i in range(10)] + [(12.25, "lock_beep"), (12.7, "clank"), (13.4, "whoosh_soft"), (13.6, "pop_low"), (14.2, "blip"), (14.8, "blip"), (15.4, "coin_get"), (15.8, "whoosh_soft"), (16, "pop_low"), (16.8, "radar_ping"), (17.7, "whoosh_rise"), (18.6, "clank"), (19, "pop_low"), (20.4, "clank"), (21, "blip_soft"), (21.6, "whoosh_soft"), (21.8, "pop_low"), (22.5, "radar_ping"), (23.6, "zap"), (24.6, "radar_ping"), (25.6, "whoosh_soft"), (26, "pop_low")] + [(26.1 + i * .08, "tick") for i in range(8)] + [(27.6, "blip_soft"), (28.4, "whoosh_rise"), (28.9, "pop_low")] + [(29 + i * .08, "tick") for i in range(9)] + [(29.8, "clank"), (30.1, "blip"), (31.4, "whoosh_rise"), (31.6, "pop_low"), (33.0, "lock_beep")]
frame = ep.frame
if __name__ == "__main__": ep.run(SFX, "recon")
