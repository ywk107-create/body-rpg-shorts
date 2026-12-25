"""MD138 전투화 (군대 공감 원리, 픽셀 v3 밝은 톤, 36.5초) → out/MD138/MD138.mp4 + contact.png
사용: python mil/px_md138.py [--still 초 … | --preview 초 …]   (3D 층은 mil/assets_px_boots.py → out/px3_md138)
흐름: 1816년 똑같은 두 짝 → 1차 대전 쇠 징·진흙 비탈 → 물 고인 참호 → 정글 군화의 구멍? → 물웅덩이·단면으로 물 빠짐 → 말뚝을 막는 강철판
→ 판이 빠지고 천 → 우리 군 새 전투화 3종 → 접착식 → 두 짝이 1816년 군화로 바뀌며 첫 장면.
지킬 것: '2017년 미군'의 '미군'을 지우지 않는다. 방수·불량 이야기, 구멍 크기, 고무 밑창 연도는 넣지 않는다. 참호족은 앉은 모습으로만."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import px
import px_tone; px_tone.day()
from px_kit3 import *
import px_ppl as PP; PP.setup()
px.SAFE = True
D = "out/px3_md138"; T = 36.5; ep = Ep("MD138", T, D, colors=56); A = ep.anc
z = lambda t, a, b, z0, z1: z0 + (z1 - z0) * (.55 * out_cubic(seg(t, a, a + .9)) + .45 * seg(t, a, b))
K0 = lambda n, i: f"{n}{i:03d}"
WAT = ((58, 128, 176), (116, 184, 216), (226, 242, 240))
@lru_cache(None)
def backdrop(hz, seed=5): im = L.sky(hz, seed).copy(); return L.ridge(im, hz, 40, 15, (K[1], K[2], K[3]))
def lay(n, i=None):
    q = n if i is None else K0(n, i); hz = max(60, min(560, int(A(q)["hz"][1]))) if "hz" in A(q) else None; im = backdrop(hz or 330).copy(); s = PP.seq(D, n, i, hz); im.paste(s, (0, 0), s); return im
def air(im, t, y0=250, y1=600, n=26): return L.dust(im, t, n, 5, y0, y1, -20, (K[5], CREAM[1], E[2]))
fr = lambda t, t0, n, fps=12: max(0, min(n - 1, int((t - t0) * fps)))
def wet(im, t, cols=((40, 112, 164), (72, 150, 196), (170, 218, 226)), hz=330, sp=1.0):
    """3D 물 면(단색)에 흐르는 물결 결: 멀수록 촘촘한 가로 줄 3단"""
    a = np.array(im.convert("RGB")); r = L.RAMP["water"]; m = np.zeros((H, W), bool)
    for c in r: m |= (a == np.array(c)).all(-1)
    if not m.any(): return im
    q = 5 + np.clip(YS - hz, 0, 300) * .05; v = L.fbm((XS + 9 * math.sin(t * .9)) / (q * 4.2) + t * .22 * sp, YS / q - t * .35 * sp, 8) * .75 + L.fbm(XS / (q * 2) - t * .5 * sp, YS / (q * .6) + t * .4, 3) * .35
    a[m] = cols[1]; a[m & (v < .44)] = cols[0]; a[m & (v > .67)] = cols[2]; return Image.fromarray(a)
def knit(im, x0, y0):
    """양말 뜨개 결(크림색 면에만, 군화를 따라다님)"""
    a = np.array(im.convert("RGB")); r = L.RAMP["cream"]; X, Y = (XS - int(x0)).astype(int), (YS - int(y0)).astype(int); v = (Y % 5 == 0) & ((X + (Y // 5 % 2) * 3) % 6 < 3) | ((Y % 5 == 1) & ((X + (Y // 5 % 2) * 3) % 6 == 1))
    m1, m2 = ((a == np.array(c)).all(-1) for c in (r[1], r[2])); mid = lambda p, q: tuple(int((u * 2 + w) / 3) for u, w in zip(p, q))
    a[m1 & v] = mid(r[1], r[0]); a[m2 & v] = r[1]; return Image.fromarray(a)
def jet(im, t, x, y, y1, vx, life=1.0, w=4, seed=1):
    """구멍에서 뿜어 나와 수면(y1)에 떨어지는 물줄기: 굵기 3단 물빛 + 방울"""
    d = ImageDraw.Draw(im); P = []; dur = math.sqrt(max(4, y1 - y) / 260.0)
    for k in range(15): u = k / 14 * dur * life; P.append((x + vx * u + 1.1 * math.sin(k * 1.3 - t * 22), y + 260 * u * u))
    for c, ww in ((INK, w + 3), (WAT[0], w + 1), (WAT[1], w - 1)): d.line(P, fill=c, width=max(1, int(ww)))
    for k in range(5): q = P[int((t * 26 + k * 3) % 15)]; d.line([q[0] - 1, q[1], q[0] - 1, q[1] + 3], fill=WAT[2])
    rn = random.Random(int(t * 15) + seed); X, Y = P[-1]
    for _ in range(9): a = rn.uniform(-2.6, -.5); r = rn.uniform(3, 15); q = (X + math.cos(a) * r, Y + math.sin(a) * r * .8); d.rectangle([q[0], q[1], q[0] + 1, q[1] + 1], fill=rn.choice(WAT))
    return im
def crown(im, t, x, y, n=34, s=1.0, seed=2):
    """물 튐: 바깥으로 튀어 오르는 물방울"""
    if not 0 <= t < 1.0: return im
    d = ImageDraw.Draw(im); rn = random.Random(seed)
    for _ in range(n):
        a = rn.uniform(-2.75, -.4); v = rn.uniform(90, 230) * s; q = (x + math.cos(a) * v * t, y + math.sin(a) * v * t + 250 * t * t); r = rn.choice((1, 2, 2, 3))
        if q[1] < y + 26: d.ellipse([q[0] - r - 1, q[1] - r - 1, q[0] + r + 1, q[1] + r + 1], fill=WAT[0]); d.ellipse([q[0] - r, q[1] - r, q[0] + r - 1, q[1] + r - 1], fill=rn.choice(WAT[1:]))
    return im

def s1(t): return air(lay("a", int(t * 12) % 44), t)
def s2h(t):
    i = fr(t, 4, 36, 15); im = lay("h", i); h = A(K0("h", i))["hit"]; f = (i / 3.4) % 1
    if f > .5: im = L.streaks(im, h[0], h[1], -150 + 90 * (int(i / 3.4) % 2), 70, 9, 12, 20, i)
    return air(im, t)
def s2u(t):
    i = fr(t, 6.3, 30, 16); im = lay("u", i); a = A(K0("u", i)); 
    for j, u0 in enumerate((6.75, 7.3)): im = L.debris(im, t - u0, 12, a[f"f{j}"][0], a[f"f{j}"][1], 5 + j, (30, 90), (-160, -40), 190, .8, (E[0], E[1], E[2]))
    return air(im, t)
def s3(t): return L.dust(wet(lay("tr", fr(t, 8, 48)), t, ((64, 88, 92), (98, 122, 112), (178, 190, 160)), 300, .6), t, 16, 9, 230, 420, -10, (K[5], CREAM[1], K[4]))
def s4(t):
    im = lay("j"); a = A("j"); d = ImageDraw.Draw(im); k = in_out(seg(t, 13.2, 14.0))
    if k > 0:
        m = np.zeros((H, W), bool); g = np.zeros((H, W))
        for n in ("d0", "d1"):
            x, y = a[n]; dx, dy = XS - x, YS - y; r = np.hypot(dx, dy) + 1; an = np.degrees(np.arctan2(dy, dx)); L_ = 150 * k * (1 + .05 * math.sin(t * 5))
            for c, w in ((112, 11), (80, 7), (146, 7)): g = np.maximum(g, (np.abs(an - c - 2 * math.sin(t * 1.7 + c)) < w) * np.clip(1.05 - r / L_, 0, 1) * (r > 6))
        im = L.put(im, K[5], g * .75 > BT); d = ImageDraw.Draw(im)
        for n in ("d0", "d1"): x, y = a[n]; r = 3 * k; d.ellipse([x - r, y - r, x + r, y + r], fill=CREAM[2])
    return air(im, t)
def s5(t):
    i = fr(t, 16, 40, 13.4); im = wet(lay("w", i), t); a = A(K0("w", i)); im = crown(im, t - 16.42, a["hit"][0], a["hit"][1] + 4)
    if i > 11: q = min(1, (i - 11) / 5); [jet(im, t, *a[n], a["wl"][1] + 4, (-34 if n == "d0" else 26), q, 5 if i < 32 else 4, j) for j, n in enumerate(("d0", "d1")) if a[n][1] < a["wl"][1] - 6]
    return air(im, t)
def s5c(t):
    i = fr(t, 19, 26, 18); im = wet(lay("wc", i), t, hz=200); a = A(K0("wc", i)); d = ImageDraw.Draw(im); rn = random.Random(4)
    for k in range(26):                                                                                  # 물방울이 구멍으로 빨려 간다
        g = a["g0" if k % 2 else "g1"]; an = rn.uniform(-3.0, -.1); u = (t * 1.6 + rn.random()) % 1; r = (1 - u) * rn.uniform(24, 70) + 5; x, y = g[0] + math.cos(an) * r, g[1] + math.sin(an) * r * .8
        if y > a["lv"][1] + 3: d.line([x, y, x + math.cos(an) * 5, y + math.sin(an) * 4], fill=WAT[2], width=2)
    for n in ("g0", "g1"): x, y = a[n]; d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=INK); d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(168, 176, 180)); d.arc([x - 6, y - 6, x + 6, y + 6], 200, 20, fill=(236, 238, 230)); d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=INK); d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=WAT[1])
    return air(im, t)
def s6(t):
    i = fr(t, 20.5, 30, 11); im = lay("p", i); c = A(K0("p", i))["tip"]; im = knit(im, *A(K0("p", i))["pl"])
    if t > 21.32: im = L.streaks(im, c[0], c[1], -90, 85, 14, 10 + 40 * min(1, (t - 21.32) * 3), 20 + 60 * min(1, (t - 21.32) * 3), 3, (K[5], CREAM[2])) if t < 21.7 else im; im = L.debris(im, t - 21.32, 16, c[0], c[1], 4, (50, 130), (-170, -10), 220, .9, (K[5], S[2], E[2]))
    return air(im, t)
def s7(t): return air(knit(lay("fx", fr(t, 24.5, 30, 13)), *A("fx000")["pl"]), t)
def s7n(t): return air(lay("nw"), t)
def s8(t): return air(lay("kr", fr(t, 28.5, 34, 16)), t)
def s8k(t): return air(lay("kt", int((t - 30.7) * 12) % 22), t)
def s9(t): return air(lay("gl", fr(t, 32.5, 34, 13)), t)
def s9e(t):
    v = seg(t, 35.5, 36.1); a = lay("ek"); 
    if v <= 0: return air(a, t)
    b = lay("eo"); e = -40 + (W + 80) * in_out(v); aa, bb = np.asarray(a.convert("RGB")), np.asarray(b.convert("RGB")); X = XS + BT * 30; o = np.where((X < e)[..., None], bb, aa); df = (aa != bb).any(-1); o[df & (np.abs(X - e) < 5)] = CREAM[2]; return air(Image.fromarray(o.astype(np.uint8)), t)

ep.scenes = [(0, s1, lambda t: (182, 335, z(t, 0, 4, 1.10, 1.02))), (4, s2h, lambda t: (180, 270, z(t, 4, 6.3, 1.06, 1.13))), (6.3, s2u, lambda t: (176, 335, z(t, 6.3, 8, 1.0, 1.05))), (8, s3, lambda t: (182, 316, z(t, 8, 12, 1.0, 1.05))),
    (12, s4, lambda t: (lambda q: (182 + (A("j")["d0"][0] - 182) * q * .8, 335 + (A("j")["d0"][1] - 335) * q * .5, 1.0 + .03 * seg(t, 12, 13) + .55 * q + .04 * seg(t, 14, 16)))(in_out(seg(t, 13.0, 14.0)))), (16, s5, lambda t: (182, 345 - 42 * in_out(seg(t, 16.8, 17.6)), z(t, 16, 19, 1.12, 1.07))), (19, s5c, lambda t: (182, 335, z(t, 19, 20.5, 1.0, 1.07))),
    (20.5, s6, lambda t: (182, 350, z(t, 20.5, 24.5, 1.02, 1.10) + .10 * in_out(seg(t, 21.9, 22.8)))), (24.5, s7, lambda t: (182, 340, z(t, 24.5, 26.9, 1.08, 1.02))), (26.9, s7n, lambda t: (182, 335, z(t, 26.9, 28.5, 1.07, 1.0))), (28.5, s8, lambda t: (180, 335, z(t, 28.5, 30.7, 1.08, 1.01))), (30.7, s8k, lambda t: (182, 340, z(t, 30.7, 32.5, 1.0, 1.07))),
    (32.5, s9, lambda t: (182, 340, z(t, 32.5, 35.1, 1.10, 1.02))), (35.1, s9e, lambda t: (182, 335, 1.0 + .04 * seg(t, 35.1, T)))]
ep.shakes = [(16.4, 3), (21.3, 3), (34.2, 3)] + [(4 + (k + .56) * 3.4 / 15, 1) for k in range(9)]

# ---------------- 글자(고정층) ----------------
def card(h, t, no, t0, small, large, c=INK):
    px._NUM["34,326"] = no; k = pop(t, t0); d = px.sign(h, [34, 104 + k, 326, 188 + k], None); px.text(d, (190, 114 + k), small, INK, FB22, "mt"); px.text(d, (180, 150 + k), large, c, FB22, "mt")
AK = lambda t, n, k: ep.at(t, *A(n)[k])
def o1(h, t): card(h, t, 1, -1, "1816년 미군 군화", "왼쪽=오른쪽?", L.RED)
def o2(h, t): card(h, t, 2, 4.1, "1차 대전 군화", "쇠 징", GOLD[0])
def o3(h, t): card(h, t, 3, 8.1, "젖은 발이 병으로", "참호족", L.RED); t > 9.6 and tag(h, ep.at(t, *A(K0("tr", fr(t, 8, 48)))["wl"]), (238, 352), "고인 물")
def o4(h, t): card(h, t, 4, 12.1, "정글 군화에", "일부러 구멍?", L.RED)
def o5(h, t): card(h, t, 5, 16.1, "막기보다", "물 빼기", GOLD[0])
def o5c(h, t): card(h, t, 5, 15, "막기보다", "물 빼기", GOLD[0]); tag(h, AK(t, K0("wc", 25), "g0"), (30, 214), "물 빠지는 구멍")
def o6(h, t):
    card(h, t, 6, 20.6, "베트남전", "강철판", GOLD[0])
    if t > 21.6: a = A(K0("p", 29)); tag(h, ep.at(t, *a["pl"]), (22, 340), "강철판"); tag(h, ep.at(t, a["tip"][0], a["tip"][1] + 30), (238, 440), "말뚝")
def o7(h, t):
    card(h, t, 7, 24.6, "2017년 미군", "강철판 → 천", GOLD[0]); 
    if t < 26.9: tag(h, ep.at(t, *A(K0("fx", 29))["pl"]), (22, 340), "강철판" if t < 25.3 else "천 층") if t < 25.1 or t > 26.1 else None
def o8(h, t): card(h, t, 8, 28.6, "2009년 10월 우리 군", "새 전투화 3종", GOLD[0])
def o9(h, t):
    card(h, t, 9, 32.6, "꿰매지 않고", "접착식", GOLD[0]); 33.3 < t < 34.9 and tag(h, ep.at(t, *A("gl012")["gl"]), (206, 376), "접착제")
ep.scenes = [(*q, o) for q, o in zip(ep.scenes, (o1, o2, o2, o3, o4, o5, o5c, o6, o7, o7, o8, o8, o9, o9))]
SFX = [(0, "whoosh_rise"), (.3, "pop_low"), (1.0, "whoosh_soft"), (2.3, "whoosh_soft"), (3.0, "blip_soft"), (4.0, "whoosh_soft")] + [(round(4 + (k + .55) * 3.4 / 15, 2), "clank") for k in range(10)] + [(6.3, "whoosh_soft"), (6.8, "hit_crunch"), (7.3, "tick"), (7.8, "clank"), (8.0, "whoosh_soft"), (8.3, "pop_low"), (9.6, "blip_soft"), (10.4, "buzz_down"), (11.3, "tick"),
       (12.0, "whoosh_soft"), (12.4, "pop_low"), (13.1, "whoosh_rise"), (13.9, "zap"), (15.0, "blip_soft"), (16.0, "whoosh_soft"), (16.4, "hit_crunch"), (17.0, "whoosh_rise"), (17.6, "coin_get"), (18.4, "whoosh_soft"), (19.0, "whoosh_soft"), (19.5, "blip"), (20.0, "blip_soft"), (20.5, "whoosh_soft"), (21.3, "clank"), (21.34, "hit_crunch"), (21.9, "whoosh_rise"), (23.0, "coin_get"), (23.8, "tick"),
       (24.5, "whoosh_soft"), (24.8, "clank"), (25.5, "whoosh_rise"), (26.3, "pop_low"), (26.9, "whoosh_soft"), (27.4, "coin_get"), (28.5, "whoosh_soft"), (28.7, "pop_low"), (29.0, "pop_low"), (29.3, "pop_low"), (29.8, "coin_get"), (30.7, "whoosh_soft"), (31.2, "tick"), (31.9, "tick"), (32.5, "whoosh_soft"), (32.9, "whoosh_rise"), (33.6, "blip"), (34.2, "hit_crunch"), (35.1, "coin_get"), (35.5, "whoosh_rise"), (36.1, "blip")]
def frame(t):
    out = ep.frame(t); return px.dissolve(out, ep.frame(0), seg(t, T - .3, T)) if t > T - .3 else out
if __name__ == "__main__":
    a = sys.argv
    if "--still" in a: ep.run(SFX, "hangar")
    elif "--preview" in a: px.render_video(frame, T, "out/MD138", "MD138", SFX, (), bgm="hangar", only=[float(x) for x in a[a.index("--preview") + 1:]])
    else: px.render_video(frame, T, "out/MD138", "MD138", SFX, (), bgm="hangar"); print("done MD138")
