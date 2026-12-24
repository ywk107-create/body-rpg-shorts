"""MD128 EMP 공격이란 (방어망 시뮬레이션, 픽셀 v3 재제작, 34초) → out/MD128/MD128.mp4 + contact.png
사용: python mil/px_md128.py [--still 초 … | --preview 초 …]   (3D 층은 mil/assets_px_city.py → out/px3_md128)
흐름: 밤 섬마을 길, 수평선 너머 번쩍 → 가로등이 먼 쪽부터 차례로 꺼짐 → 태평양 위 지구 가장자리 → 로켓이 고도 400km까지 → 폭발이 지구를 밝힘
→ 감마선이 공기 분자에서 전자를 떼어냄(슬로 모션) → 휘어 흐르는 전자가 파동을 만듦 → 넓은 땅을 덮음 → 오실로스코프의 짧은 파형
→ 전선을 따라 힘이 달림 → 마을 가로등 약 300개·도난경보기 → 끊긴 전화와 촛불 → 어두운 길, 불이 돌아오며 첫 장면으로.
사실은 대본 sources의 2곳 이상 일치한 것만. 마을·로켓·분자·높이 비율은 개략 그림."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(__file__))
from px_kit3 import *
px.SAFE = True
D = "out/px3_md128"; ep = Ep("MD128", 34.0, D); A = ep.anc
nsky = lru_cache(12)(lambda hz, dr, tw, seed, moon: L.night_sky(hz, seed, dr, moon, t=tw))
def sky_t(t, hz, seed=3, moon=(300, 236, 15), v=5): return nsky(hz, int(t * v), int(t * 5) / 5, seed, moon).copy()
FLASH = .45; GR = "ABCDEF"

def aurora(im, t, k, hz, x0=180, seed=5, soft=False):
    """하늘에 번진 빛: 폭발 쪽은 붉고 노랗게, 위로는 푸른 장막"""
    if k <= 0: return im
    n = L.flow(t * 14, 46, 90, seed, 4); u = np.clip(np.abs(hz - YS) / hz * (1 if soft else 1), 0, 1); q = np.exp(-(((XS - x0) / 150) ** 2)); v = k * (q * np.exp(-(u / .30) ** 2) * 1.05 + (n - .42) * 1.1 * np.exp(-((u - .42) / .28) ** 2)); im = put(im, L.steps(np.clip(v, 0, 1), (K[1], Q[2], L.RED, K[4], K[5], CREAM[2]), .5), ((YS < hz) | soft) & (v > .10 + BT * .22)); return im
@lru_cache(None)
def wins(n):
    """켜진 창문 칸(가로등 알은 뺌)"""
    m = ep.spr(n)[2] == "lamp"; m = m & ep.spr(n)[1]
    for k, (x, y) in A(n).items():
        if k[0] in "rlp" and k[1:].isdigit(): m &= np.hypot(XS - x, YS - y) > 16
    return m
def bulb(im, x, y, r, on):
    if on <= 0: return im
    q = 1 - np.hypot(XS - x, YS - y) / (r * 5); im = put(im, K[4], (q * .75 * on > BT) & (q > 0)); im = put(im, K[5], (q > .72) & (q * on > BT * .5)); return put(im, CREAM[2], np.hypot(XS - x, YS - y) < r * .8)
def lamp_k(i, t, t0, gap, back=99.0):
    """묶음 i의 밝기: t0부터 먼 쪽 차례로 깜박이다 꺼짐, back부터 다시 켜짐"""
    a = t - (t0 + (5 - i) * gap)
    if t > back + (5 - i) * .05: return 1.0 if int(t * 30) % 3 else .5
    return 1.0 if a < 0 else (0.0, .8, .2, .6, 0, 0)[min(5, int(a * 24))]
HZ = A("street")["hz"][1] + 1
def road(t, ks, glow, fl):
    im = sky_t(t, HZ, 3, None); im = aurora(im, t, glow, HZ, 236); im = L.ocean(im, HZ, t * .5, seed=71, sun=236, swell=.8); im = put(im, K[0], (YS > HZ) & (BT < .5)); im = ep.over(im, "street", night=True); g, mk, _, lit = ep.spr("street"); im = put(im, K[4], wins("street")); im = put(im, K[5], wins("street") & (BT > .5))
    if fl > 0: im = L.firelight(im, g, lit, fl)
    a = A("street")
    for i, G in enumerate(GR):
        if ks[i] <= 0: continue
        dl = ep.spr("street" + G); im = L.firelight(im, dl[0], dl[3], 1.15 * ks[i])
    for i in range(5, -1, -1):
        for s in "rl": im = bulb(im, *a[f"{s}{i}"], max(1.6, 5.5 - i), ks[i])
    d = ImageDraw.Draw(im); rn = random.Random(3)
    for k in range(7): u = (t * .10 + k / 7) % 1; d.point((236 + (k - 3) * 9, HZ + 3 + k % 3), fill=CREAM[1])
    return L.dust(im, t, 26, 5, 380, 610, -14, (K[3], K[2], S[1]))
def hook(t):
    a = t - FLASH; fl = 0 if a < 0 else 1.25 * math.exp(-a * 1.9); return road(t, [lamp_k(i, t, .95, .21) for i in range(6)], 0 if a < 0 else min(1, a * 9) * (.62 + .5 * math.exp(-a * 1.5)), fl)
def dark(t): return road(t, [lamp_k(i, t, -9, 0, 33.45) for i in range(6)], .55 * (1 - .6 * seg(t, 31, 33.4)), .10)

# ---------------- 지구 가장자리 ----------------
EB = A("earth")["burst"]; ES = A("earth")["sub"]; HW = (292, 474)
@lru_cache(8)
def stars(tw):
    im = Image.new("RGB", (W, H), K[0]); d = ImageDraw.Draw(im); rn = random.Random(4); v = L.fbm((XS + YS * .6) / 120, (YS - XS * .4) / 60, 9); im = put(im, L.steps(np.clip((v - .35) * 1.3, 0, 1), (INK, K[0], K[1]), .6), YS >= 0); d = ImageDraw.Draw(im)
    for i in range(230):
        x, y = rn.randrange(W), rn.randrange(H); c = (S[1], CREAM[1], K[2], CREAM[2])[i % 4]
        if (i + tw) % 7: d.point((x, y), fill=c); (i % 23 == 0) and d.line([x - 1, y, x + 1, y], fill=c)
    return im
def limb(im, t, dy=0.0, fk=0.0, hot=0.0):
    """지구 + 얇은 대기 띠. fk=폭발 빛"""
    g, mk, _, _ = ep.spr("earth", night=True); m = shifted(mk, 0, dy); top = np.where(m.any(0), m.argmax(0), H)[None]; u = top - YS; im = put(im, Q[2], (u > 0) & (u < 9) & (u / 9 < BT + .15)); im = put(im, Q[3], (u > 0) & (u < 3)); im = ep.over(im, "earth", 0, dy, night=True)
    n = L.flow(t * 5, 60, 24, 77, 3); im = put(im, K[1], m & (n > .60) & (BT < .5))
    if fk > 0: dl = ep.spr("earthF"); d2 = Image.fromarray(shifted(np.asarray(dl[0]), 0, dy)); im = L.firelight(im, d2, shifted(dl[3], 0, dy), fk)
    return im
def pacific(t):
    im = limb(stars(int(t * 4)).copy(), t, 6 - 6 * in_out(seg(t, 2.8, 5.6))); d = ImageDraw.Draw(im); rn = random.Random(6)
    for k in range(16): x, y = HW[0] + rn.gauss(0, 7), HW[1] + rn.gauss(0, 2.4); d.point((x, y), fill=(K[5], K[4])[(k + int(t * 5)) % 2])
    r = (t * 26) % 40; [d.point((ES[0] + math.cos(a * .105) * r * 1.6, ES[1] + 4 + math.sin(a * .105) * r * .35), fill=GOLD[1]) for a in range(60) if a % 3]; return L.dust(im, t, 14, 8, 60, 400, -6, (S[1], K[2]))
def alt(t): return 400 * in_out(seg(t, 5.7, 8.1))
RN, RO = A("rkt")["noz"], A("rkt")["nose"]
def rise(t):
    ts = step(t, 15); u = seg(t, 5.6, 8.4); im = limb(stars(int(t * 6)).copy(), t, 150 * u); x = 4 * math.sin(t * 2); y = 18 - 14 * u; nx, ny = RN[0] + x, RN[1] + y; r = 1 + .4 * u
    im = L.smoke(im, [(nx + 2.4 * math.sin(i * 1.4 + t * 3), ny + 34 + i * 19, (9 + i * 4.6) * r) for i in range(13)], 6, (K[1], K[2], S[1], CREAM[1]), .92, 12, t=-ts * 8); im = L.fire(im, [(nx, ny + 20, 11, 30, 0), (nx, ny + 50, 9 + 2 * math.sin(ts * 31), 30, 0)], 3, 8, t=-ts * 3); im = ep.over(im, "rkt", x, y)
    im = L.light_splash(im, ep.mask("rkt", x, y), nx, ny, 34, K[4], K[5], .7); d = ImageDraw.Draw(im); rn = random.Random(5)
    for i in range(16): X = rn.uniform(0, W); Y = (rn.uniform(0, 700) + t * 620) % 700 - 40; d.line([X, Y, X, Y + 16 * (1 - u) + 3], fill=(K[2], S[1])[i % 2])
    return im
BOOM = 8.55
def blast(t):
    a = t - BOOM; ts = step(t, 15); x, y = EB; im = stars(int(t * 6)).copy()
    if a > 0:
        g = out_cubic(min(1, a / 1.3)); k = math.exp(-a * .55); im = aurora(im, t, .8 * min(1, a * 2) * k + .15, 430, x); rad = 26 + 165 * g; q = np.hypot((XS - x), (YS - y) * 1.04); n = L.fbm(XS / 26 + t * .3, YS / 26 - t * .2, 5) - .5; v = np.clip(1 - np.abs(q - rad) / (24 + 20 * g), 0, 1) * (1 - .5 * g) + n * .5 * (q < rad + 20)
        im = put(im, L.steps(np.clip(v, 0, 1), (L.RED, L.RED, K[4], K[5]), .5), (q < rad + 26) & (v > .16 + BT * .5)); im = limb(im, t, 0, 1.25 * k + .1); im = L.fire(im, [(x, y, 62 * (1 - .35 * g) + 5 * math.sin(ts * 9), 60 * (1 - .35 * g), 0)], 4, 22, t=t * .6, heat=1 - .25 * seg(a, .8, 2.8)); im = L.streaks(im, x, y, 0, 180, 60, 40 + 90 * g, 90 + 170 * g, int(ts * 15) + 2, (K[4], K[5], CREAM[2]))
        c = np.hypot(XS - x, YS - y) < 30 - 10 * g; im = put(im, CREAM[2], c)
        if a < .08: px.star(ImageDraw.Draw(im), x, y, 150)
        elif a < .16: px.star(ImageDraw.Draw(im), x, y, 90)
    else: im = limb(im, t); rx, ry = A("rkts")["noz"]; dx, dy = x - 180, y - 318 + 14 - 40 * (t - 8.4); im = L.fire(im, [(rx + dx, ry + dy + 9, 5, 14, 0)], 3, 5, t=ts); im = ep.over(im, "rkts", dx, dy)
    return im

# ---------------- 감마선 → 전자 → 파동 ----------------
MOLS = [(70, 240, 1.1), (178, 214, .4), (286, 262, 1.5), (118, 322, .9), (236, 340, .2), (320, 380, 1.9), (52, 410, 1.7), (160, 430, 1.3), (268, 470, .7), (90, 520, 2.1), (210, 550, 1.6), (330, 560, 1.0)]
def el(d, x, y, r=3):
    d.ellipse([x - r - 1, y - r - 1, x + r + 1, y + r + 1], fill=INK); d.ellipse([x - r, y - r, x + r, y + r], fill=GOLD[1]); d.rectangle([x, y - r + 1, x + 1, y - r + 1], fill=CREAM[2])
def gamma(t):
    f = t - 11.2; n = L.flow(f * 20, 80, 40, 60, 4); v = .10 + .34 * (1 - YS / H) + (n - .5) * .5; im = Image.fromarray(L.steps(np.clip(v, 0, 1), (INK, K[0], K[1], (38, 56, 76)), .5)); im = aurora(im, t, .75, 200, 180, soft=True); d = ImageDraw.Draw(im); rn = random.Random(2)
    for i in range(26):                                                                       # 감마선: 위에서 곧게 쏟아지는 줄기(물결 모양)
        x = rn.uniform(-10, W + 10); y = (rn.uniform(0, 760) + f * 420) % 760 - 60; p = [(x + (y + q * 4 - 300) * .06 + 3 * math.sin(q * 1.5 + f * 20), y + q * 4) for q in range(12)]; d.line(p, fill=V[0], width=3); d.line(p, fill=V[2] if i % 2 else V[1])
    for i, (x, y, h) in enumerate(MOLS):
        a = f - h; X = x + 5 * math.sin(f * 1.2 + i) + (6 * math.exp(-a * 2) if a > 0 else 0); Y = y + 5 * math.cos(f * 1.1 + i) - 10 * (f - 1.4) + (9 * (1 - math.exp(-a * 3)) if a > 0 else 0); c = ep.crop(f"mol{int(f * 3 + i) % 6}", grime=0); im.paste(c, (int(X - c.width / 2), int(Y - c.height / 2)), c); d = ImageDraw.Draw(im)
        if a > 0:
            for e in (0, 1):
                an = 1.0 + e * 1.1 + i * .3; r = 20 + 105 * (1 - math.exp(-a * 1.0)) + 24 * a; ex, ey = X + math.cos(an) * r, Y + math.sin(an) * r; [d.point((X + math.cos(an) * q, Y + math.sin(an) * q), fill=GOLD[1 if q > r - 22 else 0]) for q in range(18, int(r), 3)]; el(d, ex, ey)
            if a < .14: px.star(d, X, Y - 6, 22)
            elif a < .5: d.ellipse([X - 26 * a - 16, Y - 26 * a - 16, X + 26 * a + 16, Y + 26 * a + 16], outline=V[2])
        else: el(d, X - 13, Y - 12, 2); el(d, X + 13, Y + 11, 2)
    return L.dust(im, t * 4, 24, 5, 40, 620, -14, (V[1], K[2]))
def waves(t):
    f = t - 14; im = stars(int(t * 6)).copy(); im = aurora(im, t, .85, 170, 180, soft=True); im = limb(im, t, 64, .28 + .06 * math.sin(t * 9)); x0, y0 = 180, 150; an = np.degrees(np.arctan2(XS - x0, YS - y0)); r = np.hypot(XS - x0, YS - y0); n = L.fbm(XS / 40, YS / 40, 4) - .5; amp = seg(f, .25, 1.1)
    for k in range(6):                                                                        # 아래로 퍼지는 파동(두께 있는 띠)
        R0 = (f * 120 + k * 66) % 396 + 50; e = 1 - np.abs(r - R0 + n * 10) / (9 + R0 * .03); q = e * (np.abs(an) < 52) * amp * (1.1 - R0 / 520); im = put(im, L.steps(np.clip(e, 0, 1), (V[0], V[1], K[5], CREAM[2]), .5), (e > 0) & (q > BT * .8))
    d = ImageDraw.Draw(im); rn = random.Random(8)
    for i in range(54):                                                                       # 자기장에 휘어 도는 전자
        p = (f * .34 * rn.uniform(.8, 1.2) + rn.random()) % 1; bx = 180 + (rn.random() - .5) * 250 * (.4 + p); w = f * 6 + i; tr = [(bx + math.cos(w - q * .35) * (8 + 14 * p), 176 + 210 * p - q * 3 + math.sin(w - q * .35) * 6) for q in range(9)]; d.line(tr, fill=GOLD[0]); d.line(tr[:4], fill=GOLD[1]); el(d, *tr[0], 2)
    return L.streaks(im, 180, 150, 90, 60, 14, 20, 160, int(step(t, 15) * 15), (V[2], K[5]))
def cover(t):
    f = t - 16.8; im = stars(int(t * 6)).copy(); im = aurora(im, t, .55, 430, EB[0]); g = in_out(seg(f, .2, 2.3)); im = limb(im, t, 0, .30); m = ep.mask("earth"); x, y = EB
    q = np.hypot((XS - ES[0]) / 1.75, (YS - ES[1] + 4) / .92); rad = 12 + 235 * g; im = put(im, K[4], m & (q < rad) & (BT < .30 + .10 * np.sin(q / 9 - f * 9))); im = put(im, CREAM[2], m & (np.abs(q - rad) < 4)); im = put(im, K[5], m & (np.abs(q - rad) < 12) & (BT < .5)); q2 = rad * .62; im = put(im, K[5], m & (np.abs(q - q2) < 3) & (BT < .7))
    d = ImageDraw.Draw(im)
    for s in (-1, 1): px.dotted(d, [(x + (ES[0] + s * rad * 1.7 - x) * u / 30, y + (ES[1] + 16 * g - y) * u / 30) for u in range(31)], 1, GOLD[1], 3, 3, t * 30)
    im = L.fire(im, [(x, y, 34, 32, 0)], 4, 16, t=t * .6); return L.streaks(im, x, y, 0, 180, 24, 26, 90, int(step(t, 15) * 15), (K[4], K[5]))

# ---------------- 오실로스코프 ----------------
SC_, SR, ST_ = A("scope")["c"], A("scope")["r"], A("scope")["t"]
def scope(t):
    f = t - 19.6; im = Image.new("RGB", (W, H), K[0]); d = ImageDraw.Draw(im)
    for x in range(-10, W, 46): px.panel(d, [x, 0, x + 45, 470], (INK, K[0], K[1])); [d.point((x + 6, y), fill=K[2]) for y in range(10, 470, 60)]
    for x0, y0, w in ((8, 190, 60), (296, 210, 56)):                                          # 벽 선반의 계측기
        px.panel(d, [x0, y0, x0 + w, y0 + 120], (K[0], C3["teal"][0], C3["teal"][1])); [d.ellipse([x0 + 8 + (q % 2) * 24, y0 + 12 + (q // 2) * 36, x0 + 26 + (q % 2) * 24, y0 + 30 + (q // 2) * 36], outline=S[1], fill=INK) for q in range(6)]; [d.line([x0 + 17 + (q % 2) * 24, y0 + 21 + (q // 2) * 36, x0 + 17 + (q % 2) * 24 + 6 * math.cos(t * (1 + q * .3) + q), y0 + 21 + (q // 2) * 36 - 6], fill=K[4]) for q in range(6)]
    im = ep.over(im, "scope", night=True); hit = seg(f, .55, .60); fl = .55 + .5 * math.exp(-max(0, f - .58) * 3) * hit + .03 * math.sin(t * 30); dl = ep.spr("scopeF"); im = L.firelight(im, dl[0], dl[3], fl); d = ImageDraw.Draw(im); cx, cy = SC_; rx, ry = SR[0] - cx, cy - ST_[1]; q = np.hypot((XS - cx) / (rx - 3), (YS - cy) / (ry - 3)) < 1; G1, G2, G3 = (18, 44, 34), (58, 150, 92), (190, 244, 178)
    im = put(im, G1, q); im = put(im, (28, 70, 50), q & ((np.abs((XS - cx) % 20) < 1) | (np.abs((YS - cy) % 20) < 1))); m = Image.new("L", (W, H)); md = ImageDraw.Draw(m); P = []
    for i in range(0, 161):                                                                   # 파형: 순식간에 솟았다 길게 가라앉음
        x = cx - rx + i * rx * 2 / 160; u = i / 160; w = 2.2 * math.sin(u * 60 + t * 24) * (1 - hit * .5); z = max(0, u - .26); y = cy + 34 + w - hit * 96 * (1 - math.exp(-z * 90)) * math.exp(-z * 5.2) * (1 + .05 * math.sin(t * 40)); P.append((x, y))
    k = int(160 * min(1, (t * 1.6) % 1 * 1.35)) if hit < 1 else 160; md.line(P[:max(2, k)], fill=255, width=4); g = np.asarray(m) > 0; im = put(im, G2, q & g); m2 = Image.new("L", (W, H)); ImageDraw.Draw(m2).line(P[:max(2, k)], fill=255, width=2); im = put(im, G3, q & (np.asarray(m2) > 0))
    im = put(im, G2, q & (np.abs(XS - (cx - rx + ((t * 140) % (2 * rx)))) < 1) & (BT < .6)); d = ImageDraw.Draw(im); d.arc([cx - rx + 6, cy - ry + 6, cx + rx - 6, cy + ry - 6], 205, 250, fill=(28, 70, 50) if hit < 1 else G2); return L.dust(im, t, 16, 6, 60, 600, -8, (K[3], S[1]))

# ---------------- 전선 = 안테나 / 마을 / 경보기 / 전화 ----------------
HP = A("pole")["hz"][1] + 1
def pole(t):
    f = t - 22.4; im = sky_t(t, HP, 3, None); im = aurora(im, t, .72, HP, 190); im = L.ocean(im, HP, t * .5, seed=71, sun=300, swell=.8); im = put(im, K[0], (YS > HP) & (BT < .5)); im = ep.over(im, "pole", night=True); im = put(im, K[4], wins("pole")); im = put(im, K[5], wins("pole") & (BT > .5)); a = A("pole"); on = 1 if f < 1.9 else (.2, .9, .3, .7, 0, 0)[min(5, int((f - 1.9) * 14))]; dl = ep.spr("poleF")
    im = L.firelight(im, dl[0], dl[3], .52 * on)
    for i in range(5, 0, -1): im = bulb(im, *a[f"l{i}"], max(1.6, 5.5 - i), on); im = bulb(im, *a[f"r{i}"], max(1.6, 5 - i), on)
    d = ImageDraw.Draw(im); rn = random.Random(int(step(t, 15) * 15))
    if f > .35:
        for k in range(4):                                                                    # 전선을 타고 달리는 힘
            P, Q_ = a[f"w{k}b"], a[f"w{k}c"]; far = a[f"w{k}d"]; near = (P[0] * 1.0 - (Q_[0] - P[0]) * 2.4, P[1] - (Q_[1] - P[1]) * 2.4)
            for w in range(4):
                u = ((f * .85 + w / 4 + k * .07) % 1); pos = lambda q: (near[0] + (P[0] - near[0]) * q * 2, near[1] + (P[1] - near[1]) * q * 2 + 10 * math.sin(math.pi * q * 2)) if q < .5 else (P[0] + (Q_[0] - P[0]) * (q - .5) * 4, P[1] + (Q_[1] - P[1]) * (q - .5) * 4 + 9 * math.sin(math.pi * (q - .5) * 4)) if q < .75 else (Q_[0] + (far[0] - Q_[0]) * (q - .75) * 4, Q_[1] + (far[1] - Q_[1]) * (q - .75) * 4)
                p = [pos(max(0, u - j * .018)) for j in range(8)]; d.line(p, fill=V[1], width=3); d.line(p[:5], fill=CREAM[2], width=1); d.ellipse([p[0][0] - 2, p[0][1] - 2, p[0][0] + 2, p[0][1] + 2], fill=CREAM[2])
            for s in range(2):
                x, y = P[0] + rn.uniform(-3, 3), P[1] - 4; q = [(x, y)]
                for _ in range(4): x += rn.uniform(-6, 6); y += rn.uniform(-8, 4); q.append((x, y))
                d.line(q, fill=(V[2], CREAM[2])[s])
        im = L.light_splash(im, ep.mask("pole"), a["w1b"][0], a["w1b"][1] + 14, 62, V[1], V[2], .5 + .3 * math.sin(t * 37))
    return L.dust(im, t, 24, 5, 360, 610, -14, (K[3], K[2], S[1]))
HT = A("town")["hz"][1] + 1; LP = sorted((v[0], v[1]) for k, v in A("town").items() if k[0] == "p" and k[1:].isdigit())
def front(t): return in_out(seg(t, 25.4, 26.7))
def town(t):
    im = sky_t(t, HT, 3, None); im = aurora(im, t, .8, HT, 250); im = L.ocean(im, HT, t * .4, seed=72, sun=250, swell=.6); im = put(im, K[0], (YS > HT) & (BT < .4)); im = ep.over(im, "town", night=True); im = put(im, K[4], wins("town") & (BT < .8)); dl = ep.spr("townF"); xe = W + 40 - (W + 80) * front(t); m = XS < xe + 12 * np.sin(YS / 13); im = L.firelight(im, dl[0], dl[3] * (1 + .04 * math.sin(t * 40)), .66, m)
    d = ImageDraw.Draw(im)
    for x, y in LP:
        if not (0 <= x < W and 0 <= y < H): continue
        r = 3 if y > 420 else 2 if y > 330 else 1
        if x < xe: d.ellipse([x - r * 2, y - r * 2, x + r * 2, y + r * 2], outline=K[4]); d.ellipse([x - r, y - r, x + r, y + r], fill=K[5]); d.point((x, y), fill=CREAM[2])
        elif x < xe + 46: px.star(d, x, y, r * 3)
        else: d.ellipse([x - r + 1, y - r + 1, x + r - 1, y + r - 1], fill=K[2])
    return L.dust(im, t, 24, 5, 330, 610, -14, (K[3], K[2], S[1]))
def bell(t):
    k = int(t * 24) % 2; im = Image.new("RGB", (W, H), K[0]); im = ep.over(im, f"bell{k}", night=True); q = int(t * 5) % 2; dl = ep.spr(f"bell{k}F"); im = L.firelight(im, dl[0], dl[3], .60 if q else .22); x, y = A("bell0")["c"]; d = ImageDraw.Draw(im)
    for i in range(3):
        r = 104 + (t * 150 + i * 34) % 102
        for s in (0, 180): d.arc([x - r, y - r, x + r, y + r], s - 26, s + 26, fill=(GOLD[1], K[4], L.RED)[int((r - 104) // 34)], width=3)
    im = L.light_splash(im, YS > 0, *A("bell0")["rl"], 90, L.RED, K[4], .45 * q); return L.dust(im, t, 24, 5, 40, 610, -20, (K[3], K[4], S[1]))
@lru_cache(None)
def room():
    im = Image.new("RGB", (W, H), K[0]); d = ImageDraw.Draw(im)
    for x in range(-6, W, 24): px.panel(d, [x, 0, x + 23, H], (INK, K[0], (38, 40, 48)))
    return im
HK = 330
def phone(t):
    f = t - 28; im = room().copy(); s = sky_t(t, HK, 3, None); s = aurora(s, t, .5, HK, 180); s = L.ocean(s, HK, t * .4, seed=73, sun=200, swell=.7); w = (62, 150, 298, 372); im.paste(s.crop(w), w[:2]); d = ImageDraw.Draw(im)      # 창밖: 불 꺼진 바다 마을
    for i in range(9): x = 66 + i * 27; h = 14 + (i * 7) % 13; d.polygon([(x - 13, 372), (x - 13, 372 - h), (x, 362 - h), (x + 13, 372 - h), (x + 13, 372)], fill=INK)
    for b in ((58, 146, 302, 152), (58, 146, 64, 376), (296, 146, 302, 376), (177, 146, 183, 376), (58, 256, 302, 261), (52, 370, 308, 380)): px.panel(d, list(b), (K[0], E[0], E[1]))
    for sd, x0 in ((0, 30), (1, 292)):                                                        # 바람에 흔들리는 커튼
        for i in range(6): x = x0 + i * 7 + 3 * math.sin(t * 1.5 + i * .7 + sd); d.polygon([(x0 + i * 7, 138), (x0 + i * 7 + 8, 138), (x + 9, 392), (x, 392)], fill=(C3["red"][0], E[0], (108, 36, 28))[i % 3], outline=INK)
    im = ep.over(im, "phone", 0, 60, night=True); m = ep.mask("phone", 0, 60); im = put(im, K[0], (YS > 520) & ~m); c = seg(f, .5, .9); fk = c * (1 + .10 * math.sin(t * 17) + .07 * math.sin(t * 29)); dl = ep.spr("phoneF"); im = L.firelight(im, Image.fromarray(shifted(np.asarray(dl[0]), -40, 60)) if False else Image.fromarray(shifted(np.asarray(dl[0]), 0, 60)), shifted(dl[3], 0, 60), 1.2 * fk)
    x, y = A("phone")["wick"]; x -= 2; y += 60
    if fk > 0: im = L.light_splash(im, ~m, x, y, 130, K[3], K[4], .42 * fk); im = L.fire(im, [(x + math.sin(t * 9), y - 9, 6 * fk, 13 * fk, 0)], 3, 5, t=t, rag=.3)
    d = ImageDraw.Draw(im); ex, ey = A("phone")["ear"][0], A("phone")["ear"][1] + 60
    if f > 1.0:                                                                               # 끊긴 신호: 짧게 끊기는 점선
        for i in range(12): X = ex - 10 + i * 9; Y = ey - 34 - 6 * math.sin(i * .9 + t * 9) * (i < 5); d.rectangle([X, Y, X + 4, Y + 2], fill=CREAM[2] if i < 5 else (L.RED if int(t * 4) % 2 else K[2]))
    return L.dust(im, t, 26, 5, 120, 560, -8, (K[3], K[4], S[1]))

z = lambda t, a, b, z0, z1, d=.8: z0 - (z0 - 1) * out_cubic(seg(t, a, a + d)) + (z1 - 1) * in_out(seg(t, a + d, b))
ep.scenes = [(0, hook, lambda t: (190, 330, z(t, 0, 2.8, 1.10, 1.06)), None), (2.8, pacific, lambda t: (180, 330, z(t, 2.8, 5.6, 1.25, 1.06)), None), (5.6, rise, lambda t: (180, 330, z(t, 5.6, 8.4, 1.2, 1.05)), None), (8.4, blast, lambda t: (180, 320, 1.25 - .25 * out_cubic(seg(t, 8.5, 9.6)) + 2.6 * in_cubic(seg(t, 10.6, 11.2))), None),
    (11.2, gamma, lambda t: (180, 340, z(t, 11.2, 14, 1.5, 1.08)), None), (14, waves, lambda t: (180, 330, z(t, 14, 16.8, 1.3, 1.04)), None), (16.8, cover, lambda t: (180, 380, z(t, 16.8, 19.6, 1.4, 1.03, 1.1)), None), (19.6, scope, lambda t: (168, 300, z(t, 19.6, 22.4, 1.25, 1.16)), None), (22.4, pole, lambda t: (190, 330, z(t, 22.4, 25.2, 1.25, 1.12)), None),
    (25.2, town, lambda t: (180, 340, z(t, 25.2, 27, 1.15, 1.06, .5)), None), (27.0, bell, lambda t: (172, 320, z(t, 27, 28, 1.3, 1.05, .4)), None), (28.0, phone, lambda t: (176, 350, z(t, 28, 31, 1.2, 1.12)), None), (31.0, dark, lambda t: (190, 330, z(t, 31, 34, 1.25, 1.10)), None)]
# ---------------- 글자(고정층) ----------------
def o1(h, t): d = px.sign(h, [34, 104, 326, 190], None); px.text(d, (190, 116), "1,000km 밖", GOLD[0], FB22, "mt"); px.text(d, (180, 150), "가로등이 꺼졌다?", INK, FB22, "mt")
def o2(h, t):
    k = pop(t, 3.0)
    if t > 3: title(h, 180, 110 + k, "1962년", GOLD[1], 3, w=3); title(h, 180, 178 + k, "7월 9일", CREAM[2], 1)
    if t > 3.8: tag(h, (ES[0], ES[1] + 4), (66, 486), "태평양 한가운데")
    if t > 4.5: tag(h, (HW[0] - 6, HW[1] - 4), (226, 420), "하와이")
def o3(h, t): title(h, 180, 112, "고도", CREAM[1], 1); r = title(h, 150, 140, str(int(alt(t))), GOLD[1], 4, w=3); title(h, min(r[2] + 34, 316), r[3] - 34, "km", CREAM[2], 2)
def o4(h, t):
    if t > 9.2: k = pop(t, 9.2); title(h, 180, 112 + k, "스타피시 프라임", CREAM[2], 1); r = title(h, 138, 140 + k, f"{min(1.4, .2 + (t - 9.2) * 2):.1f}", GOLD[1], 3, w=3); title(h, 262, r[3] - 28, "메가톤", CREAM[2], 1)
def o5(h, t):
    lines(h, t, 11.4, "감마선에 튕겨 나오는", "전자", GOLD[1])
    if 12.4 < t < 13.9: tag(h, ep.at(t, 236, 326), (212, 420), "공기 분자")
def o6(h, t): lines(h, t, 14.2, "전자가 한꺼번에 흐르면", "전자기 파동", V[2])
def o7(h, t): lines(h, t, 17, "높이 터질수록", "넓은 땅", GOLD[1])
def o8(h, t):
    if t > 20.2: k = pop(t, 20.2); title(h, 180, 108 + k, "1초도 안 되는", GOLD[1], 1); title(h, 180, 134 + k, "짧은 순간", CREAM[2], 1)
def o9(h, t): lines(h, t, 22.7, "긴 전선이 바로", "안테나", V[2])
def o10(h, t): k = 0; title(h, 180, 108, "꺼진 가로등", CREAM[1], 1); title(h, 116, 148, "약", CREAM[2], 1); r = title(h, 192, 134, str(int(round(300 * front(t)))), GOLD[1], 3, w=3); title(h, r[2] + 20, r[3] - 24, "개", CREAM[2], 1)
def o11(h, t): title(h, 180, 110, "저절로 울린", CREAM[1], 1); title(h, 180, 138, "도난경보기", L.RED if int(t * 5) % 2 else K[4], 2)
def o12(h, t):
    if t > 28.3: k = pop(t, 28.3); title(h, 180, 108 + k, "전화도 한동안 끊겼다", CREAM[1], 1)
    if t > 29.3: k = pop(t, 29.3); title(h, 180, 134 + k, "EMP", GOLD[1], 3, w=3)
def o13(h, t):
    if t > 31.3: k = pop(t, 31.3); d = px.sign(h, [34, 104 + k, 326, 190 + k], "전기가 다 끊기면"); px.text(d, (180, 146 + k), "뭘 먼저 챙길까?", INK, FB22, "mt")
ep.scenes = [(a, b, c, o) for (a, b, c, _), o in zip(ep.scenes, (o1, o2, o3, o4, o5, o6, o7, o8, o9, o10, o11, o12, o13))]; ep.shakes = [(BOOM, 3)]
SFX = [(0, "whoosh_soft"), (FLASH, "boom")] + [(.95 + i * .21, "zap" if i % 2 else "clank") for i in range(6)] + [(2.8, "whoosh_soft"), (3, "pop_low"), (3.8, "blip"), (4.5, "blip"), (5.6, "launch_roar")] + [(5.9 + i * .2, "tick") for i in range(11)] + [(8.1, "lock_beep"), (BOOM, "boom"), (BOOM + .02, "hit_crunch"), (9.2, "pop_low"), (10.6, "whoosh_rise"), (11.4, "pop_low")] + [(11.2 + h, "zap" if i % 3 == 0 else "blip_soft") for i, (_, _, h) in enumerate(MOLS)] + \
      [(14.2, "pop_low"), (14.5, "buzz_down"), (15.6, "whoosh_soft"), (17, "whoosh_rise"), (18.4, "radar_ping"), (19.6, "clank"), (20.17, "zap"), (20.2, "pop_low"), (21.4, "blip_soft"), (22.4, "whoosh_soft"), (22.75, "zap"), (23.6, "zap"), (24.3, "zap"), (24.9, "buzz_down")] + [(25.4 + i * .13, "tick") for i in range(10)] + [(26.7, "clank"), (27.0, "alarm_2tone"), (28.0, "whoosh_soft"), (28.3, "pop_low"), (28.5, "blip_soft"), (29.0, "buzz_down"), (29.3, "pop_low"), (30.2, "blip_soft"), (31.0, "whoosh_soft"), (31.3, "pop_low"), (32.4, "blip"), (33.45, "clank"), (33.6, "blip")]
frame = ep.frame
if __name__ == "__main__": ep.run(SFX, "recon")
