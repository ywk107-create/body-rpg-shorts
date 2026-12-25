"""MD127 크레모아는 왜 한쪽으로만 터질까 (병기 해부, 픽셀 v3 화풍, 34초) → out/MD127/MD127.mp4 + contact.png
사용: python mil/px_md127.py [--preview 초 초 …]   (3D 층은 mil/assets_px_clay.py → out/MD127/px3: field·field0·turn00~14·sec·sec1·topb·topc·top0·click)
흐름: 0초 해 질 녘 풀밭, 1초에 터지며 앞쪽으로만 → 하늘에서 본 둥근 폭발물 360° → 본체가 돌며 정면 글씨 → 윗면으로 줌인 = 수평 단면(뒤 폭약·앞 구슬)
→ 끊기지 않는 슬로 모션으로 구슬이 휜 면을 따라 바깥으로 → 하늘에서 본 60° 부채꼴·50m → 선 끝 격발기 → 앞면이 향한 땅의 부채꼴 → 360° vs 60° 카드, 첫 장면으로.
사실: 대본 sources(FM 23-23, 위키백과 영·한). 공개된 원리만, 설치·기폭 절차·만드는 법 없음. 사람 없음. 글자는 모두 px.overlay 고정층."""
import json, math, os, random, sys
from functools import lru_cache
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px, px_look as L
from px import W, H, INK, CREAM, GOLD, STEEL, FB11, FB22, text, big, sign, tag, leader, chip, seg, in_out, out_cubic, in_cubic, out_back, step, clamp, overlay
from px_look import K, E, O, S, XS, YS, BT, put, title
px.SAFE = True
FPS, T, OUT, D = 30, 34.0, "out/MD127", "out/MD127/px3"
HIT, B0, BALL, C0, D0, BOOM, E0, F0, G0, H0 = 1.0, 2.8, 3.15, 5.6, 11.2, 17.0, 19.6, 25.2, 28.0, 31.0
anc = lru_cache(None)(lambda n: json.load(open(f"{D}/{n}_anchors.json")))

# ---------------- 고정 층 ----------------
@lru_cache(None)
def t3(n, hz, grime=.10): return L.toon3(D, n, hz=hz, grime=grime)
@lru_cache(10)
def sky(hz, dr): return L.ridge(L.sky(hz, 3, drift=dr), hz, 26, 11, (K[0], K[1], K[2]), 40, 40)
@lru_cache(None)
def glyph(n, hz, grime):
    """돋을새김 글씨는 그늘에서도 읽히게 가장 어두운 단계를 한 단계 올린다"""
    a, c, _ = t3(n, hz, grime)
    if n[:4] not in ("turn", "fiel"): return a
    b = np.array(a); b[(c == "white") & (b[..., :3] == S[1]).all(-1), :3] = CREAM[1]; return Image.fromarray(b)
def scene3(n, hz, t, grime=.10):
    im = sky(hz, int(t * 3)).copy(); a = glyph(n, hz, grime); im.paste(a, (0, 0), a); return im
def cls_of(n, hz, grime=.10): return t3(n, hz, grime)[1]
def ball(d, x, y, r, hot=False):
    """강철 구슬: 외곽선 + 3단 명암(해는 오른쪽)"""
    x, y = int(x), int(y); d.ellipse([x - r - 1, y - r - 1, x + r + 1, y + r + 1], fill=INK); d.ellipse([x - r, y - r, x + r, y + r], fill=K[3] if hot else S[1])
    if r > 1: d.ellipse([x - r + 2, y - r, x + r, y + r - 2], fill=K[5] if hot else CREAM[1])
    d.point((x + r // 2, y - r // 2), fill=CREAM[2])

# ---------------- A) 풀밭 (0~2.8초 터짐 / 28~31초 앞면의 방향) ----------------
AF = anc("field"); HZ_A = AF["hz"][1]; FX, FY = AF["front"]
def fan_ground(im, t, u, col=(GOLD[1], K[5])):
    """땅 위 부채꼴: 앞면에서 바깥으로 흐르는 띠 + 점선 테두리"""
    X, Y = unpr(homo("dir", ((-3, 1), (3, 1), (3, 8), (-3, 8)))); q = np.hypot(X, Y + RR); an = np.degrees(np.arctan2(X, Y + RR)); R1 = RR + .1 + 7.2 * u; n0, f0, n4, f4 = (np.array(AG[k], float) for k in ("n0a", "n0b", "n4a", "n4b")); e0, e4 = n0 + (f0 - n0) * u, n4 + (f4 - n4) * u
    m = (np.abs(an) < 30) & (q > RR + .1) & (q < R1) & (cls_of("dir", HZ_G) == "soil")
    im = put(im, col[0], m & ((q - t * 1.8) % 1.1 < .45) & (BT < .45)); im = put(im, col[1], m & (((q - t * 1.8) % 1.1 < .07) | (np.abs(q - R1) < .06))); d = ImageDraw.Draw(im)
    for a, b in ((n0, e0), (n4, e4)):
        for k in range(int(np.hypot(*(b - a)) / 14)):
            p = a + (b - a) / max(1, np.hypot(*(b - a))) * (k * 14 + (t * 30) % 14); d.rectangle([p[0] - 2, p[1] - 1, p[0] + 3, p[1] + 1], fill=col[0], outline=INK)
    return im
def scene_a(t):
    ts = step(t, 15); a = t - HIT if t < 10 else -1; im = scene3("field0" if a >= 0 else "field", HZ_A, t if t < 10 else t - G0 + 9); ob = cls_of("field0", HZ_A)
    if a >= 0:
        g = out_cubic(clamp(a / .35)); hot = 1 - seg(a, .5, 1.5); rn = random.Random(5); x, y = FX, FY
        im = L.light_splash(im, (ob == "soil") & (YS > HZ_A + 14), x + 70, y + 70, 190, K[4], K[5], .8 * hot); im = L.light_splash(im, (ob != "soil") & (YS < HZ_A + 60), x + 40, y - 60, 170, K[3], K[4], .5 * hot)
        im = L.smoke(im, [(x - 14 - i * 9 - a * 9, y - 6 - i * 17 * min(1, .4 + a * .5) - a * 5, (18 + i * 4) * g) for i in range(7)] + [(x + 20 + i * 27 * g, y + 78 - i * 6 - (i % 3) * 7, (21 + (i * 5) % 9 + 4 * a) * g) for i in range(10)], 5, (K[1], K[2], K[3], K[4]), 1 - .35 * seg(a, 1, 1.8), 13, t=ts * 1.5)
        im = L.fire(im, [(x + 6, y, 46 * g, 40 * g, 0), (x + 48 * g, y + 6, 58 * g, 26 * g, 8), (x + 92 * g, y + 14, 44 * g, 16 * g, 10), (x - 12, y - 24 * g, 26 * g, 22 * g, 30)], 3, 14, t=ts, heat=hot); d = ImageDraw.Draw(im)
        for i in range(70):                                                                            # 구슬: 앞쪽으로만, 느린 화면처럼 이어진다
            an = math.radians(rn.uniform(-15, 32)); v = rn.uniform(150, 330); p = (v * a * .85 + rn.uniform(0, 50)) % 420 if a < 1.5 else 999; X, Y = x + 14 + math.cos(an) * p, y + math.sin(an) * p
            if p < 400 and rn.random() < 1.1 - seg(a, .8, 1.6): d.line([X - math.cos(an) * 13, Y - math.sin(an) * 13, X, Y], fill=K[5] if i % 2 else K[4]); ball(d, X, Y, 1 + i % 3 // 2)
        im = L.debris(im, a, 30, x + 60, y + 78, 9, (40, 150), (-120, -20), life=1.6, cols=(E[0], E[1], E[2], K[3]))
        if a < .07: px.star(ImageDraw.Draw(im), x + 6, y, 62)
        elif a < .14: px.star(ImageDraw.Draw(im), x + 6, y, 38)
    im = L.dust(im, t, 34, 5, 300, 600); return L.meadow(im, t, 562, 3, 6 * t if t < 10 else 6 * (t - G0))

RR = 2.16; AG = anc("dir"); HZ_G = AG["hz"][1]
def scene_g(t):
    im = fan_ground(scene3("dir", HZ_G, t), t, out_cubic(seg(t, G0 + .3, G0 + 1.4))); return L.meadow(L.dust(im, t, 34, 5, 220, 600), t, 566, 4, 6 * (t - G0))

# ---------------- B·E) 하늘에서 본 들판 ----------------
AT = anc("topc"); OX, OY = AT["o"]; RA = OY - AT["n50"][1]
def ground_top(n, t):
    a, _, _ = t3(n, None, .30); im = Image.fromarray(np.asarray(a)[..., :3].copy()); q = L.fbm((XS + t * 9) / 85, (YS + t * 4) / 85, 21, 3)      # 흘러가는 구름 그림자
    b = np.array(im); m = (q > .60) & (BT < np.clip((q - .60) * 9, 0, .8))
    for c, k in ((O[2], O[1]), (O[1], O[0]), (CREAM[1], S[1])): b[m & (np.asarray(im) == c).all(-1)] = k
    return Image.fromarray(b)
def beads_top(im, t, r, a0, a1, n, seed=2, rows=3):
    d = ImageDraw.Draw(im); rn = random.Random(seed)
    for j in range(rows):
        for i in range(n):
            an = math.radians(a0 + (a1 - a0) * (i + .5 + rn.uniform(-.3, .3)) / n); q = r * (1 - j * .10 - rn.uniform(0, .07)); x, y = OX + math.sin(an) * q, OY - math.cos(an) * q
            if q > 9: d.line([x - math.sin(an) * 7, y + math.cos(an) * 7, x, y], fill=K[5] if (i + j) % 2 else K[4]); ball(d, x, y, 1 if (i + j) % 3 else 2)
    return im
def blast_top(im, a, t, sector=None):
    """위에서 본 폭발: 방향을 주면 그쪽으로만"""
    ts = step(t, 15); g = out_cubic(clamp(a / .5)); hot = 1 - seg(a, .7, 1.9); ang = [k * 30 for k in range(12)] if sector is None else [-24, -12, 0, 12, 24]; rr = 34 * g + 10 * a
    P = [(OX + math.sin(math.radians(q)) * rr * (.9 + .15 * math.sin(q)), OY - math.cos(math.radians(q)) * rr * (.9 + .15 * math.sin(q)), (21 + 5 * a) * g) for q in ang]; im = L.light_splash(im, YS > 0, OX, OY - (30 if sector else 0), 130, K[4], K[5], .6 * hot)
    im = L.smoke(im, P + ([(OX, OY + 6, 12 * g)] if sector else [(OX, OY, 26 * g)]), 5, (K[1], K[2], K[3], K[4]), 1 - .5 * seg(a, 1.2, 2.6), 10, t=ts); return L.fire(im, [(x, y, r * 1.1, r * 1.1, 0) for x, y, r in P] + [(OX, OY - (10 if sector else 0), 26 * g, 26 * g, 0)], 3, 11, t=ts, heat=hot)
def scene_b(t):
    a = t - BALL; im = ground_top("topb" if a < 0 else "top0", t)
    if a >= 0:
        r = 128 * out_cubic(clamp(a / 2.7)) ** .8; q = np.hypot(XS - OX, YS - OY); im = put(im, E[2], (np.abs(q - r * .93) < 7) & (BT < .45) & (q > 12)); im = blast_top(im, a, t); im = beads_top(im, t, r, 0, 360, 46)
        if a < .07: px.star(ImageDraw.Draw(im), OX, OY, 54)
        elif a < .14: px.star(ImageDraw.Draw(im), OX, OY, 32)
    return L.dust(im, t, 30, 7, 60, 620, -22, (K[4], K[5], O[2]))
def scene_e(t):
    a = t - E0 - .55; im = ground_top("topc" if a < 0 else "top0", t); r = 6 + (RA - 6) * out_cubic(clamp(a / 2.2)) if a > 0 else 0; an = np.degrees(np.arctan2(XS - OX, OY - YS)); q = np.hypot(XS - OX, YS - OY); fan = (np.abs(an) < 30) & (q < r) & (q > 10)
    if a > 0:
        im = put(im, E[2], fan & (BT < .34)); im = put(im, GOLD[1], fan & ((q - t * 34) % 26 < 9) & (BT < .40)); im = put(im, K[5], (np.abs(an) < 30) & (np.abs(q - r) < 1.6)); d = ImageDraw.Draw(im)
        for sg in (-1, 1):
            for k in range(int(r / 9)): p = k * 9 + (t * 16) % 9; x, y = OX + sg * .5 * p, OY - .866 * p; p < r and d.rectangle([x - 1, y - 2, x + 1, y + 2], fill=GOLD[1], outline=INK)
        im = blast_top(im, a, t, 1); im = beads_top(im, t, r, -29, 29, 24, 6, 4)
        if a < .07: px.star(ImageDraw.Draw(im), OX, OY - 4, 46)
    return L.dust(im, t, 30, 7, 60, 620, -22, (K[4], K[5], O[2]))

# ---------------- C) 본체가 돌며 정면 글씨 (5.6~11.2초 / 31~34초) ----------------
HZ_C = anc("turn14")["hz"][1]
def scene_c(t):
    i = int(round(14 * in_out(seg(step(t, 15), 6.7, 8.7)))) if t < 20 else 14; im = scene3(f"turn{i:02d}", HZ_C, t if t < 20 else t - 20); im = L.dust(im, t, 34, 5, 260, 600)
    gx = (t * 150 - (8.9 if t < 20 else 32.0) * 150)                                                     # 글씨 위로 노을빛이 한 번 훑고 지나감
    if -20 < gx < 330: a, c, _ = t3(f"turn{i:02d}", HZ_C); im = put(im, K[5], (c == "white") & (np.abs(XS + YS * .4 - 130 - gx) < 12) & (YS > 250) & (YS < 400) & (XS > 30) & (XS < 330))
    return L.meadow(im, t, 552, 5, 6 * t if t < 20 else 6 * (t - H0))

# ---------------- D) 수평 단면과 슬로 모션 (11.2~19.6초) ----------------
AS = anc("sec"); HZ_D = -200
@lru_cache(None)
def homo(n="sec", pts=((-1, -1), (1, -1), (1, 1.5), (-1, 1.5))):
    A, b = [], []
    for (x, y), k in zip(pts, ("h0", "h1", "h2", "h3")): u, v = anc(n)[k]; A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; b += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(b, float))
def unpr(h):
    """화면 점마다 땅 좌표(거꾸로 투영)"""
    m = np.linalg.inv(np.array([[h[0], h[1], h[2]], [h[3], h[4], h[5]], [h[6], h[7], 1]])); w = m[2, 0] * XS + m[2, 1] * YS + m[2, 2]; return (m[0, 0] * XS + m[0, 1] * YS + m[0, 2]) / w, (m[1, 0] * XS + m[1, 1] * YS + m[1, 2]) / w
def pr(x, y): h = homo(); w = h[6] * x + h[7] * y + 1; return (h[0] * x + h[1] * y + h[2]) / w, (h[3] * x + h[4] * y + h[5]) / w
def pol(r, a): return pr(-r * math.sin(a), r * math.cos(a) - RR)
BD = [(RR - .075 - .085 * j, math.radians(-28 + (i + .5 * (j % 2)) * 1.98)) for j in range(3) for i in range(29)]
def travel(t): a = max(0, t - BOOM); return 1.95 * (.22 * clamp(a / .35) + .78 * seg(a, 0, 2.9) ** 1.15)         # 멈추지 않는 슬로 모션
def scene_d(t):
    ts = step(t, 15); a = t - BOOM; n = "sec" if a < 0 else "sec1"; im = scene3(n, HZ_D, t, .06); s_, cls, _ = t3(n, HZ_D, .06); ob = np.asarray(s_)[..., 3] > 0; im = L.hatch(im, ob & (cls == "sec"), S[1], 1, 5)
    if a < 0:
        c4 = ob & (cls == "expl") & (YS > 330); im = L.hatch(im, c4, K[3], 1, 5, 9)
        if t > 14.0: q = .5 + .5 * math.sin((t - 14) * 5); im = put(im, K[5], c4 & (np.abs((XS - t * 120) % 150) < 26) & (BT < .7)); im = L.light_splash(im, ob & (YS > 330), *AS["c4"], 90, K[4], K[5], .35 * q)
        elif t > 12.4: b = ob & (cls == "steel") & (YS > 330) & (YS < 440); im = put(im, CREAM[2], b & (np.abs((XS - t * 130) % 170) < 16) & (BT < .6))
    else:
        r = travel(t); g = out_cubic(clamp(a / .3)); cool = seg(a, 1.7, 2.9); front = RR - .3 + r * .80; F = []; SM = []
        im = L.light_splash(im, (YS > 200), 180, 380 - r * 40, 210, K[4], K[5], .75 * (1 - .6 * cool))
        for i in range(11):
            an = math.radians(-27 + i * 5.4); x, y = pol(front - .16, an); x2, y2 = pol(RR - .35 + r * .38, an); F += [(x, y, (22 + 8 * a) * g, (24 + 6 * a) * g, 0), (x2, y2, (23 + 8 * a) * g, (27 + 6 * a) * g, 0)]
            if i % 2: x3, y3 = pol(RR - .4 + r * .15, an); SM.append((x3, y3 - 6, (20 + 9 * a) * g))
        im = L.smoke(im, SM + [(x, y - 4, q_ * .9) for x, y, q_, _, _ in F[::4]], 5, (K[1], K[2], K[3], K[4]), .95, 13, t=ts * 1.4); im = L.fire(im, F, 3, 14, t=ts * 1.5, heat=1 - .75 * cool); d = ImageDraw.Draw(im)
        for k, (r0, an) in enumerate(sorted(BD, key=lambda q: -q[0])):                                 # 구슬: 휜 면에 수직인 바깥쪽으로
            sp = 1 + .05 * math.sin(k * 7.1); x, y = pol(r0 + r * sp, an); x1, y1 = pol(r0 + r * sp - .10 - .10 * min(1, a), an); d.line([x1, y1, x, y], fill=K[5] if k % 2 else K[4], width=2); ball(d, x, y, 4 if k % 3 else 3, k % 5 == 0 and a < 1.2)
        im = L.debris(im, a * .6, 36, 180, 372, 12, (60, 190), (-150, -30), 60, 1.7, (O[0], O[1], O[2], CREAM[1])); im = L.streaks(im, 180, 520, -90, 27, 16, 170 + r * 40, 215 + r * 50, 5 + int(ts * 15))
        if a < .07: px.star(d := ImageDraw.Draw(im), 180, 380, 80)
        elif a < .14: px.star(ImageDraw.Draw(im), 180, 376, 48)
    return L.dust(im, t * 1.5, 30, 21, 190, 480, -14, (E[2], K[4], K[5]))

# ---------------- F) 선 끝 격발기 (25.2~28초) ----------------
AK = anc("click"); HZ_F = AK["hz"][1]; WR = [AK[f"w{i:02d}"] for i in range(sum(k[0] == "w" for k in AK))]
def scene_f(t):
    im = scene3("click", HZ_F, t); d = ImageDraw.Draw(im); L_ = np.cumsum([0] + [math.hypot(WR[i + 1][0] - WR[i][0], WR[i + 1][1] - WR[i][1]) for i in range(len(WR) - 1)])
    for k in range(9):                                                                                   # 선을 따라 흐르는 금색 신호점
        q = (t * 120 + k * L_[-1] / 9) % L_[-1]; x, y = np.interp(q, L_, [p[0] for p in WR]), np.interp(q, L_, [p[1] for p in WR]); r = 2 if y > 330 else 1; d.rectangle([x - r, y - r, x + r, y + r], fill=GOLD[1], outline=INK if r > 1 else None); d.point((x, y), fill=CREAM[2])
    return L.meadow(L.dust(im, t, 34, 5, 250, 600), t, 566, 8, 6 * t)

# ---------------- 카메라 ----------------
def scene_at(t):
    if t < B0: return scene_a, 190, 380, 1.0 + .05 * in_out(seg(t, 0, .9)) + .05 * out_cubic(seg(t, HIT, HIT + .3)) * (1 - seg(t, 1.6, B0)), ov_a
    if t < C0: return scene_b, OX, OY, 1.25 - .25 * out_cubic(seg(t, B0, B0 + 1.0)), ov_b
    if t < D0: u = in_cubic(seg(t, 10.4, D0)); return scene_c, 180, 330 - 82 * u, 1.10 - .10 * out_cubic(seg(t, C0, C0 + .8)) + .06 * in_out(seg(t, 8.6, 10.4)) + 2.4 * u, ov_c
    if t < E0: return scene_d, 180, 400, 1.5 - .5 * out_cubic(seg(t, D0, D0 + .9)) + .10 * in_out(seg(t, 13.6, 14.6)) * (1 - in_out(seg(t, BOOM + .1, BOOM + 1.1))), ov_d
    if t < F0: return scene_e, OX, OY - 40, 1.35 - .35 * out_cubic(seg(t, E0, E0 + 1.0)) + .04 * seg(t, 22, F0), ov_e
    if t < G0: return scene_f, 170, 380, 1.16 - .16 * out_cubic(seg(t, F0, F0 + 1.0)) + .05 * seg(t, F0 + 1, G0), ov_f
    if t < H0: return scene_g, 180, 340, 1.10 - .10 * out_cubic(seg(t, G0, G0 + 1.0)) + .05 * seg(t, G0 + 1, H0), ov_g
    return scene_c, 180, 330, 1.10 - .10 * out_cubic(seg(t, H0, H0 + .9)) + .08 * seg(t, H0 + .9, T), ov_h
def scr(cx, cy, z, x, y): x0, y0 = clamp(cx - W / z / 2, 0, W - W / z), clamp(cy - H / z / 2, 0, H - H / z); return (x - x0) * z, (y - y0) * z
def at(t, p): _, cx, cy, z, _ = scene_at(t); return scr(cx, cy, max(1, z), *p)

# ---------------- 글자(고정층) ----------------
def pop(t, t0, d=.35, h=18): return max(0, int(round(-h * (1 - out_back(seg(t, t0, t0 + d)))) + h // 9)) if t < t0 + d else 0
def lab(h, t, p, bx, by, s, r=False):
    x, y = at(t, p); w = int(FB11.getlength(s)) + 10; bx = bx - w - 2 if r else bx; leader(ImageDraw.Draw(h), [int(x), int(y), int(clamp(x, bx + 6, bx + w - 6)), by + 8], GOLD[1]); tag(h, (bx, by), s)
def deg(h, x, y, n, c): b = big(h, (x, y), str(n), c, scale=2); ImageDraw.Draw(h).ellipse([b[2] + 3, b[1] + 1, b[2] + 10, b[1] + 8], outline=INK, width=2); return b
def ov_a(h, t):
    d = sign(h, [34, 104, 326, 190], "강철 구슬 수백 개"); n = int(60 * out_cubic(seg(t, .1, HIT))) if t > .05 else 60; deg(h, 98, 158, n, GOLD[1]); text(d, (150, 148), "로만 날아간다?", INK, FB22)
def ov_b(h, t):
    if t >= B0 + .15: d = sign(h, [34, 104, 326, 176], "둥근 폭발물은"); text(d, (180, 136 + pop(t, B0 + .15)), "사방 360°로", E[1], FB22, "mt")
def ov_c(h, t):
    if t < C0 + .2: return
    if t < 8.4: d = sign(h, [34, 104, 326, 176], "크레모아는"); text(d, (180, 136 + pop(t, C0 + .2)), "살짝 휜 상자", INK, FB22, "mt")
    elif t < 10.9: d = sign(h, [34, 104, 326, 176], "앞면에 새겨진 글씨"); text(d, (180, 136 + pop(t, 8.4)), "'이쪽을 적에게'", L.RED, FB22, "mt")
def ov_d(h, t):
    if D0 + .2 <= t < 14.0: d = sign(h, [34, 104, 326, 176], "위에서 잘라 보면"); text(d, (180, 136 + pop(t, D0 + .2)), "속은 2겹", INK, FB22, "mt")
    if 12.0 <= t < 16.8: lab(h, t, AS["c4"], 292, 462, "폭약 (뒤)", True)
    if 12.7 <= t < 16.8: lab(h, t, AS["bd"], 24, 322, "강철 구슬 (앞)")
    if 14.1 <= t < 16.8: v = .68 * out_cubic(seg(t, 14.2, 15.1)); text(ImageDraw.Draw(h), (0, 0), "", INK); title(h, 180, 108, "C4 폭약 약", CREAM[1], 1); r = title(h, 160, 138, f"{v:.2f}", GOLD[1], 3, w=3); title(h, r[2] + 28, r[3] - 34, "kg", CREAM[2], 2)
    if BOOM + .15 <= t < E0 - .15: d = sign(h, [34, 104, 326, 176], "폭약이 뒤에서 민다"); text(d, (180, 136 + pop(t, BOOM + .15)), "구슬은 앞으로", L.RED, FB22, "mt")
def ov_e(h, t):
    if E0 + .2 <= t < 22.4: d = sign(h, [54, 104, 306, 166], None); n = int(60 * out_cubic(seg(t, E0 + .3, E0 + 1.4))); text(d, (90, 124), "부채꼴", INK, FB22); deg(h, 208, 138, n, GOLD[1])
    elif t >= 22.4: d = sign(h, [34, 104, 326, 160], None); text(d, (66, 121 + pop(t, 22.4)), "50m 앞에서 폭 약 50m", INK, FB22)
    if t >= 22.8:
        d = ImageDraw.Draw(h); (x0, y0), (x1, y1) = at(t, AT["l50"]), at(t, AT["r50"]); u = out_cubic(seg(t, 22.8, 23.3)); xm = (x0 + x1) / 2; y = int(y0)
        for w_, c in ((5, INK), (1, CREAM[2])): d.line([xm + (x0 - xm) * u, y, xm + (x1 - xm) * u, y], fill=c, width=w_)
        for x in (xm + (x0 - xm) * u, xm + (x1 - xm) * u): d.rectangle([x - 2, y - 6, x + 2, y + 6], fill=CREAM[2], outline=INK)
        p = at(t, (OX, OY)); q = at(t, AT["n50"])
        if t >= 23.4: v = out_cubic(seg(t, 23.4, 23.8)); [d.line([p[0], p[1], p[0], p[1] + (y + 6 - p[1]) * v], fill=c, width=w_) for w_, c in ((5, INK), (1, CREAM[2]))]; tag(h, (int(p[0]) + 8, 262), "50m")
        if t >= 24.0: tag(h, (24, 236), "높이 약 2m")
def ov_f(h, t):
    if t >= F0 + .2: d = sign(h, [34, 104, 246, 178], "사람이 눌러야 터진다"); text(d, (140, 138 + pop(t, F0 + .2)), "선 약 30m", INK, FB22, "mt")
    if t >= F0 + .8: lab(h, t, AK["ck"], 24, 330, "격발기")
def ov_g(h, t):
    if t >= G0 + .15: d = sign(h, [34, 104, 326, 176], "그래서 가장 중요한 것"); text(d, (180, 136 + pop(t, G0 + .15)), "앞면의 방향", L.RED, FB22, "mt")
    if t >= G0 + 1.1: lab(h, t, ((AG["n2a"][0] + AG["n2b"][0] * 2) / 3, AG["n2b"][1] + 14), 24, 206, "앞면 = 적 쪽")
def ov_h(h, t):
    if t < H0 + .15 or t > T - .2: return
    d = sign(h, [22, 104, 336, 190], None); d.line([180, 112, 180, 182], fill=CREAM[0]); text(d, (104, 114), "둥근 폭발물", INK, FB11, "mt"); deg(h, 96, 156, 360, E[2])
    if t >= H0 + .6: text(d, (260, 114), "크레모아", INK, FB11, "mt"); deg(h, 256, 156, 60, GOLD[1])

# ---------------- 타임라인 ----------------
CAPS = [(b["t"][0], b["t"][1], b["caption"], b["hl"]) for b in json.load(open(f"{px.ROOT}/mil/specs/MD127.json", encoding="utf-8"))["beats"]]
SHAKES = [(HIT, 3), (HIT + .12, 2), (BALL, 3), (BOOM, 3), (BOOM + .12, 2), (E0 + .55, 3)]
SFX = [(0.0, "whoosh_rise")] + [(.15 + i * .1, "tick") for i in range(8)] + [(HIT, "boom"), (HIT + .02, "hit_crunch"), (1.9, "whoosh_soft"), (B0, "whoosh_soft"), (BALL, "boom"), (4.2, "whoosh_soft"), (4.9, "radar_ping"), (C0, "whoosh_soft"), (C0 + .2, "pop_low"), (6.7, "whoosh_rise"), (8.4, "clank"),
      (8.9, "blip"), (9.6, "blip"), (10.4, "whoosh_rise"), (D0, "clank"), (12.0, "blip"), (12.7, "blip"), (13.6, "whoosh_soft"), (14.0, "pop_low")] + [(14.2 + i * .1, "tick") for i in range(9)] + [(15.1, "coin_get"), (16.2, "whoosh_rise"), (BOOM, "boom"), (BOOM + .02, "hit_crunch"),
      (17.9, "whoosh_soft"), (18.8, "whoosh_soft"), (E0 + .55, "boom"), (20.2, "blip"), (21.0, "coin_get"), (22.4, "pop_low"), (22.8, "blip"), (23.4, "blip"), (24.0, "blip"), (F0, "whoosh_soft"), (F0 + .8, "blip"), (26.6, "radar_ping"), (G0, "whoosh_soft"), (G0 + .3, "whoosh_rise"),
      (G0 + 1.1, "lock_beep"), (30.0, "radar_ping"), (H0, "clank"), (H0 + .6, "lock_beep"), (32.0, "blip"), (33.2, "tick"), (33.5, "tick")]
BOUNDS = [(2.6, B0), (5.4, C0), (11.05, D0), (19.45, E0), (25.0, F0), (27.8, G0), (30.8, H0), (33.8, T)]
def shot(t): fn, cx, cy, z, ov = scene_at(t); return px.cam(px.limit(fn(t), 20), cx, cy, max(1, z)), ov
def frame(t):
    out, ov = shot(t)
    for a, b in BOUNDS:
        if a <= t < b: out = px.dissolve(out, shot((b + .001) if b < T else 0)[0], seg(t, a, b))
    out = px.shake(out, t, SHAKES); out = overlay(out, t, ov); return px.hud(out, t, CAPS)

if __name__ == "__main__":
    if "--preview" in sys.argv: px.render_video(frame, T, OUT, "MD127", SFX, (), only=[float(x) for x in sys.argv[sys.argv.index("--preview") + 1:]])
    else: px.render_video(frame, T, OUT, "MD127", SFX, (), bgm="march"); print("done")
