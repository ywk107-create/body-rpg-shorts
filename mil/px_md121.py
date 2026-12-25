"""MD121 방탄유리의 원리 (원리 과학, 픽셀 v3 재제작, 34초) → out/MD121/MD121.mp4 + contact.png
사용: python mil/px_md121.py [--still 초 … | --preview 초 …]   (3D 층은 mil/assets_px_glass.py → out/MD121/px3)
흐름: 야외 시험장, 유리판에 총알이 박히며 거미줄 금 → 보통 유리 한 장은 그대로 뚫림(조각 14단계) → 겹이 떨어져 보이는 분해 그림이 붙음
→ 단면 슬로 모션(34단계): 앞 유리가 깨지고 총알이 눌림 → 힘이 겹을 따라 옆으로 → 뒤 플라스틱이 휨 → 파편이 막힘 → 금이 가도 서 있는 판
→ 두께 비교 → 여러 발에 번지는 금 → 두꺼운 창의 초소, 첫 장면으로.
사실은 대본 sources의 2곳 이상 일치한 것만. 유리·총알·시험대는 특정 제품이 아닌 개략 그림."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(__file__))
from px_kit3 import *
px.SAFE = True
D = "out/MD121/px3"; ep = Ep("MD121", 34.0, D); A = ep.anc
GL = ((30, 62, 70), C3["glass"][1], C3["glass"][2]); QD = [A("range")[f"q{i}"] for i in range(4)]
def uv(u, v): a, b, c, d = QD; x0, y0 = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u; x1, y1 = d[0] + (c[0] - d[0]) * u, d[1] + (c[1] - d[1]) * u; return x0 + (x1 - x0) * v, y0 + (y1 - y0) * v
def web(d, u, v, r, seed, c=CREAM[2], c2=None, n=15, clip=True):
    """거미줄 금: 판 위(u, v)에서 r(판 너비 비율)까지. 방사 금 + 고리 금"""
    rn = random.Random(seed); an = [k * 6.2832 / n + rn.uniform(-.16, .16) for k in range(n)]; ln = [rn.uniform(.55, 1.25) for _ in an]; jit = [[rn.uniform(-.10, .10) for _ in range(9)] for _ in an]; c2 = c2 or C3["glass"][2]
    P = lambda a, q, j=0.0: uv(clamp(u + math.cos(a + j) * q), clamp(v + math.sin(a + j) * q * 1.12))
    for k, a in enumerate(an):
        L_ = r * ln[k]; p = [P(a, L_ * i / 8, jit[k][i] * (i / 8)) for i in range(9)]; d.line(p, fill=c if k % 3 else c2, width=1)
    for q in (.10, .20, .34, .52, .74):
        if q * 1.0 > r * 1.1: break
        for k in range(n):
            if rn.random() < .22 + q * .5: continue
            d.line([P(an[k], min(q, r * ln[k]) * rn.uniform(.92, 1.08)), P(an[(k + 1) % n], min(q, r * ln[(k + 1) % n]) * rn.uniform(.92, 1.08))], fill=c2 if q > .2 else c)
    x, y = uv(u, v); s = 2 + int(r * 5); d.ellipse([x - s, y - s, x + s, y + s], fill=GL[1], outline=CREAM[2]); d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=INK)
@lru_cache(None)
def field(): im = L.sky(248, 3).copy(); im = L.ridge(im, 262, 60, 5, (K[1], K[2], K[3])); return ep.over(im, "range", hz=248)
def glassy(im, t, k=1.0):
    """반투명 유리판: 뒤가 비치고 푸른 기운 + 비스듬한 빛 띠 + 두꺼운 옆면"""
    s, m, cls, _ = ep.spr("pane"); f = m & (cls == "glass") & (XS > QD[0][0] + 2); a = np.array(im); a[f] = (a[f] * .72 + np.array(GL[1]) * .28).astype(np.uint8); im = Image.fromarray(a); im = put(im, GL[1], f & (BT < .16)); w = (XS * 1.0 + YS * .8 - 330 + 16 * math.sin(t * .7)) % 150
    im = put(im, GL[2], f & (w < 16) & (BT < .42)); im = put(im, CREAM[2], f & (w > 22) & (w < 25) & (BT < .5)); e = np.array(s); e[f] = 0; e = Image.fromarray(e); im.paste(e, (0, 0), e); return im
BL = A("bul")["tip"]; HX, HY = A("range")["hit"]
def shoot(im, x, y):
    im = L.streaks(im, x + 34, y + 2, 4, 4, 9, 6, 120, int(x) % 97, (K[4], K[5], CREAM[1])); return ep.over(im, "bul", x - BL[0], y - BL[1])
def puff(im, a, x, y, seed):
    """맞은 순간: 유리 가루·불티"""
    if not 0 <= a < 1.3: return im
    im = L.smoke(im, [(x + 10 + 40 * out_cubic(min(1, a * 1.6)) * (k % 3) * .6, y - 6 + (k - 3) * 9 * min(1, a * 3) - 16 * a, 7 + 13 * out_cubic(min(1, a * 2))) for k in range(7)], seed, (GL[1], GL[2], CREAM[1], CREAM[2]), 1 - a / 1.3, 9, t=a * 4); im = L.debris(im, a, 30, x, y, seed, (50, 210), (-120, 70), 220, 1.2, (GL[2], CREAM[2], GL[1], K[5]))
    if a < .1: px.star(ImageDraw.Draw(im), x, y, 40 if a < .05 else 24)
    return im
def amb(im, t): return L.dust(L.dust(im, t, 26, 5, 120, 420, -18, (K[4], K[5], E[2])), t * 1.5, 34, 9, 420, 620, -26, (E[2], K[3], K[4]))
H1 = .55
def hook(t):
    im = field().copy(); a = t - H1; im = glassy(im, t)
    if a < 0: u = (t / H1); x = HX + 250 * (1 - u); im = shoot(im, x, HY + 14 * (1 - u))
    else: d = ImageDraw.Draw(im); web(d, .5, .5, .62 * out_cubic(min(1, a / .5)) + .10 * seg(a, .5, 2), 3); im = puff(im, a, HX, HY, 4)
    return amb(im, t)
H2 = 3.05
def plain(t):
    im = field().copy(); a = t - H2
    if a < 0: im = put(im, GL[1], ep.mask("pane") & (ep.spr("pane")[2] == "glass") & (BT < .16)); w = (XS + YS * .8 - 300) % 140; im = put(im, GL[2], ep.mask("pane") & (ep.spr("pane")[2] == "glass") & (w < 12) & (BT < .4)); d = ImageDraw.Draw(im); d.line([*QD[0], *QD[1], *QD[2], *QD[3], *QD[0]], fill=GL[2]); u = (t - 2.6) / (H2 - 2.6); im = shoot(im, HX + 220 * (1 - u), HY + 12 * (1 - u))
    else:
        i = min(13, int(a * 7.2)); x = HX - 130 * a ** .7; y = HY - 8 * a
        if x > -20: im = shoot(im, x, y)
        im = ep.over(im, f"brk{i:02d}", grime=.05); im = L.debris(im, a, 40, HX, HY, 8, (40, 190), (120, 300), 160, 1.7, (GL[2], CREAM[2], GL[1])); im = puff(im, a, HX, HY, 6) if a < .5 else im
    return amb(im, t)
@lru_cache(None)
def backf(): hz = A("back")["hz"][1] + 1; im = L.sky(hz, 5).copy(); im = L.ridge(im, hz, 60, 5, (K[1], K[2], K[3])); im = ep.over(im, "back", hz=hz); return put(im, K[0], (BT < .42) & (YS > 0))
def edge(im, m, cls):
    """잘린 면의 재질 결: 유리는 비스듬한 빛, 막은 점, 플라스틱은 가는 결"""
    im = put(im, GL[2], m & np.isin(cls, ("glass", "teal")) & ((XS * .9 + YS) % 46 < 3) & (BT < .55)); im = put(im, K[5], m & (cls == "expl") & ((YS + (XS // 2) % 3 * 3) % 7 < 1)); return put(im, S[1], m & (cls == "snow") & (YS % 9 < 1) & (L.fbm(XS / 6, YS / 6, 4) > .45))
def layers(t):
    e = seg(t, 8.9, 10.2); i = int(round(11 * in_out(e))); im = backf().copy(); dy = 10 + 3 * math.sin(t * 1.5); im = ep.over(im, f"lay{i:02d}", 0, dy, grime=.05); s, m, cls, _ = ep.spr(f"lay{i:02d}", grime=.05); a = A(f"lay{i:02d}"); k = clamp((t - 7.9) / .3) * (1 - seg(t, 10.3, 10.6)) * (.55 + .35 * math.sin(t * 7)); mm = shifted(m & (cls == "expl"), 0, dy); im = put(im, K[5], mm & (k > BT)); im = put(im, CREAM[2], mm & (k * .5 > BT))
    if t > 10.0: im = L.streaks(im, 180, 330, 0, 180, 16, 90, 190, int(step(t, 12) * 12), (GL[2], K[5]))
    return amb(im, t)
def ustage(t): return float(np.interp(t, (11.05, 11.5, 13.2, 16.2, 19.3, 22), (0, .10, .36, .62, .93, 1)))
def crackline(d, x, y, ang, n, sd, c):
    rn = random.Random(sd); p = [(x, y)]
    for _ in range(n): ang += rn.uniform(-.35, .35); x += math.cos(ang) * 7; y += math.sin(ang) * 7; p.append((x, y))
    d.line(p, fill=c); return p
def cut(t):
    f = t - 10.8; u = ustage(t); i = int(round(33 * u)); im = backf().copy(); n = f"cut{i:02d}"; a = A(n); dy = 34 + (random.Random(int(t * 30)).uniform(-1.2, 1.2) if 11.05 < t < 11.6 else 0); s, m0, cls, _ = ep.spr(n, grime=.05); q0 = A("cut00"); hx, hy = q0["hit"][0], q0["hit"][1] + dy; tx, ty = a["tip"][0], a["tip"][1] + dy
    if t < 11.05: m = shifted(m0, 0, dy); im = L.streaks(im, W, ty, 180, 3, 8, 0, 80, int(t * 30), (K[4], K[5], CREAM[2]))
    im = ep.over(im, n, 0, dy, grime=.05); m = shifted(m0, 0, dy); c = shifted(cls, 0, dy); im = edge(im, m & (XS < hx - 2) & ~np.isin(c, ("copper",)), c); w = seg(t, 11.05, 16.2)
    if t > 11.05:
        r = np.hypot((XS - tx) / 1.0, (YS - ty)); g = m & np.isin(c, ("glass",)) & (r < 40 + 60 * seg(t, 11.05, 13.5)); im = put(im, CREAM[2], g & (L.fbm(XS / 5, YS / 5, 3) > .64)); im = put(im, GL[0], g & (L.fbm(XS / 4, YS / 4, 9) > .68)); M_ = Image.new("L", (W, H)); md = ImageDraw.Draw(M_)          # 앞 유리: 잘게 부서짐 + 뻗는 금
        for k in range(17): sg = 1 if k % 2 else -1; crackline(md, tx + 14 + (k * 7) % 44, ty + sg * 16, sg * (1.57 - .5 * ((k * 3) % 7 - 3) / 3), int(26 * seg(t, 11.05, 14.5) * (.5 + (k * 5 % 9) / 12)), k, 255)
        cr = np.asarray(M_) > 0; im = put(im, CREAM[2], cr & m & np.isin(c, ("glass",))); im = put(im, GL[2], cr & m & (c == "teal"))
        if 13.2 < t < 17:                                                                     # 힘이 겹을 따라 위아래로 퍼짐
            z = t - 13.3
            for k in range(4):
                R0 = z * 120 - k * 74
                if R0 > 0: b = np.abs(np.abs(YS - ty) - R0) < 12 - 1.2 * k; im = put(im, K[5], m & b & np.isin(c, ("glass", "teal", "expl")) & (BT < .72 - R0 / 520)); im = put(im, CREAM[2], m & (np.abs(np.abs(YS - ty) - R0) < 4) & np.isin(c, ("glass", "teal")) & (BT < .7 - R0 / 520))
        if t > 16.4: k = (.35 + .25 * math.sin(t * 6)) * seg(t, 16.4, 17); im = L.light_splash(im, m & (c == "snow"), a["back"][0] + 14, ty, 90, K[4], K[5], k)
        im = L.light_splash(im, m, tx + 8, ty, 60, K[4], K[5], .8 * (1 - seg(t, 12.5, 17))); b = t - 11.05; im = puff(im, b * .55, hx, ty, 7) if b < 2.2 else im
        d = ImageDraw.Draw(im); rn = random.Random(6)
        for k in range(30):                                                                   # 앞으로 튀는 유리 가루(느리게)
            p = (b * .16 * rn.uniform(.6, 1.3) + rn.random()) % 1; x = hx + 4 + p * 130; y = ty + (rn.random() - .5) * 40 + (rn.random() - .5) * 240 * p + 60 * p * p; z = rn.choice((1, 1, 2)); d.rectangle([x, y, x + z, y + z], fill=(GL[2], CREAM[2], GL[1])[k % 3])
        if t > 19.4:                                                                          # 안쪽 층에 막힌 파편
            for k in range(16): p = (t * .55 + rn.random()) % 1; y = ty + (rn.random() - .5) * 90; x = a["l3"][0] + 14 - 18 * math.sin(p * 3.14); d.polygon([(x, y + 6 * p), (x + 5, y - 2 + 6 * p), (x + 3, y + 4 + 6 * p)], fill=CREAM[2], outline=INK)
    return amb(im, t)
def after(t):
    im = field().copy(); im = glassy(im, t); d = ImageDraw.Draw(im); web(d, .5, .5, .74 + .05 * math.sin(t * .8), 3); im = L.streaks(im, HX, HY, 30, 160, 3, 10, 40, int(step(t, 6) * 6), (GL[2], CREAM[2])); return amb(im, t)
def thick(t):
    im = backf().copy(); im = ep.over(im, "cmp", 0, 40, grime=.05); s, m, cls, _ = ep.spr("cmp", grime=.05); a = A("cmp"); m2 = shifted(m, 0, 40); c = shifted(cls, 0, 40); k = min(2, int((t - 25.1) / .75)); x0, x1 = a[f"b{k}b"][0], a[f"b{k}a"][0]; im = put(im, K[5], m2 & (XS > x0) & (XS < x1) & (YS < a["b0a"][1] + 40) & (((XS + YS - t * 160) % 120) < 14) & (BT < .5)); return amb(im, t)
SH = ((28.35, .28, .30), (29.05, .74, .64), (29.75, .34, .78))
def limit_(t):
    im = field().copy(); im = glassy(im, t); d = ImageDraw.Draw(im); web(d, .5, .5, .74, 3)
    for k, (h, u, v) in enumerate(SH):
        x, y = uv(u, v); a = t - h
        if a > 0: d = ImageDraw.Draw(im); web(d, u, v, .55 * out_cubic(min(1, a / .4)) + .12 * min(1, a), 20 + k, n=13); im = puff(im, a, x, y, 9 + k)
        elif a > -.3: im = shoot(im, x + 230 * (-a / .3), y + 12 * (-a / .3))
    return amb(im, t)
HB = A("booth")["hz"][1] + 1
@lru_cache(None)
def booth0():
    im = L.sky(HB, 7).copy(); im = L.ridge(im, HB, 60, 5, (K[1], K[2], K[3])); im = L.ridge(im, HB, 26, 11, (K[0], K[1], K[2]), 40, 40); im = ep.over(im, "booth", hz=HB); dl = ep.spr("boothF"); im = L.firelight(im, dl[0], dl[3], .8, YS < 372); return im
def booth(t):
    im = booth0().copy(); a = A("booth"); w = (XS + YS * .7 - t * 34) % 170
    for p in "wv":
        M_ = Image.new("L", (W, H)); P = [tuple(a[f"{p}{i}"]) for i in range(4)]; ImageDraw.Draw(M_).polygon(P, fill=255); f = np.asarray(M_) > 0; im = put(im, GL[1], f & (BT < .13)); im = put(im, GL[2], f & (w < 15) & (BT < .45)); im = put(im, CREAM[2], f & (w > 20) & (w < 23)); d = ImageDraw.Draw(im); d.line(P + P[:1], fill=GL[2])
    return L.meadow(amb(im, t), t, 580, 4, t * 6, 90)

z = lambda t, a, b, z0, z1, d=.8: z0 - (z0 - 1) * out_cubic(seg(t, a, a + d)) + (z1 - 1) * in_out(seg(t, a + d, b))
Z4 = lambda t: 1.02 + .10 * in_out(seg(t, 11.0, 12)) - .10 * in_out(seg(t, 13.2, 14.4)) + .10 * in_out(seg(t, 16.4, 17.4)) + .04 * seg(t, 17.4, 22)
ep.scenes = [(0, hook, lambda t: (166, 330, z(t, 0, 2.6, 1.25, 1.10, .9))), (2.6, plain, lambda t: (160, 325, z(t, 2.6, 5.2, 1.12, 1.08))), (5.2, layers, lambda t: (182, 335, z(t, 5.2, 10.8, 1.3, 1.10) + .6 * in_cubic(seg(t, 10.3, 10.8)))),
    (10.8, cut, lambda t: (190 - 30 * in_out(seg(t, 16.4, 17.4)), 340, Z4(t))), (22, after, lambda t: (164, 335, z(t, 22, 25, 1.5, 1.14, 1.2))), (25, thick, lambda t: (180, 340, z(t, 25, 28, 1.2, 1.08))), (28, limit_, lambda t: (166, 330, z(t, 28, 31, 1.2, 1.14))), (31, booth, lambda t: (170, 335, z(t, 31, 34, 1.4, 1.14)))]
# ---------------- 글자(고정층) ----------------
def o1(h, t):
    d = px.sign(h, [34, 104, 326, 190], None); px.text(d, (190, 115), "총알을 막는 유리", INK, FB22, "mt"); px.text(d, (92, 152), "두께 약", INK, FB22, "lt"); b = px.big(h, (196, 164), "3", GOLD[1], scale=2); px.text(ImageDraw.Draw(h), (b[2] + 8, 152), "cm", INK, FB22, "lt")
def o2(h, t):
    if t > H2 + .1: lines(h, t, H2 + .1, "보통 유리 한 장은", "뚫린다", L.RED)
def o3(h, t):
    n = f"lay{int(round(11 * in_out(seg(t, 8.9, 10.2)))):02d}"; a = A(n)
    if t < 8: lines(h, t, 5.4, "유리와 플라스틱", "샌드위치", CREAM[2])
    else: lines(h, t, 8.1, "진짜 비밀은 얇은", "접착 막", GOLD[1])
    if t < 8.8:
        for k, (q, s, tx) in enumerate(((5.7, "유리", 236), (6.3, "플라스틱", 20), (8.2, "접착 막", 136))):
            if t > q: p = a[("l0", "l4", "l1")[k]]; tag(h, ep.at(t, p[0], p[1] + 60 + (120 if k == 2 else 0)), (tx, (186, 196, 486)[k]), s)
def o4(h, t):
    a = A(f"cut{int(round(33 * ustage(t))):02d}")
    if t < 13.6: lines(h, t, 11.1, "앞 유리가 먼저", "깨지며 버틴다", CREAM[2], sc=1) if t > 11.1 else None
    elif t < 16.4: lines(h, t, 13.6, "충격은 겹을 따라", "옆으로", GOLD[1])
    elif t < 19.4: lines(h, t, 16.4, "뒤쪽 플라스틱이", "휘면서 받는다", CREAM[2], sc=1)
    else: lines(h, t, 19.4, "맨 안쪽 층은", "파편도 막는다", GOLD[1], sc=1)
    if 11.8 < t < 13.4: tag(h, ep.at(t, a["l0"][0] + 8, 400), (214, 448), "앞 유리")
    if 17.4 < t < 19.3: tag(h, ep.at(t, a["back"][0] + 14, 400), (24, 448), "뒤 플라스틱")
    if 19.8 < t < 21.8: tag(h, ep.at(t, a["l3"][0], 372), (150, 448), "막힌 파편")
def o5(h, t): lines(h, t, 22.3, "금이 가도", "흩어지지 않는다", CREAM[2], sc=1)
def o6(h, t): lines(h, t, 25.2, "겹이 많고", "두꺼울수록", GOLD[1])
def o7(h, t): lines(h, t, 28.2, "절대 안 뚫리는 유리는", "없다", L.RED)
def o8(h, t):
    if t > 31.3: k = pop(t, 31.3); d = px.sign(h, [34, 104 + k, 326, 190 + k], "방탄유리"); px.text(d, (180, 146 + k), "어디서 봤나요?", INK, FB22, "mt")
ep.scenes = [(*q, o) for q, o in zip(ep.scenes, (o1, o2, o3, o4, o5, o6, o7, o8))]; ep.shakes = [(H1, 3), (H2, 3), (11.05, 3), *[(h, 2) for h, *_ in SH]]
SFX = [(0, "whoosh_rise"), (H1, "hit_crunch"), (H1 + .02, "boom"), (1.5, "clank"), (2.6, "whoosh_rise"), (H2, "hit_crunch"), (H2 + .1, "zap"), (3.9, "clank"), (4.6, "blip_soft"), (5.2, "whoosh_soft"), (5.7, "blip"), (6.3, "blip"), (7.2, "clank"), (8.1, "pop_low"), (8.2, "blip"), (8.9, "whoosh_soft"), (10.2, "clank"), (10.5, "whoosh_rise"), (11.05, "boom"), (11.07, "hit_crunch"), (11.9, "blip"), (12.6, "zap"), (13.3, "whoosh_rise"), (13.95, "pop_low"), (14.55, "pop_low"), (15.2, "blip_soft"), (16.4, "buzz_down"), (17.4, "clank"), (18.4, "blip_soft"), (19.4, "pop_low"), (19.9, "clank"), (20.8, "blip"), (22, "whoosh_soft"), (22.3, "pop_low"), (23.6, "blip_soft"), (24.4, "clank"),
       (25.1, "clank"), (25.85, "clank"), (26.6, "clank"), (27.3, "coin_get"), (28.0, "whoosh_rise")] + [q for h, *_ in SH for q in ((h, "hit_crunch"),)] + [(30.4, "buzz_down"), (31, "whoosh_soft"), (31.3, "pop_low"), (32.5, "blip"), (33.4, "blip_soft")]
frame = ep.frame
if __name__ == "__main__": ep.run(SFX, "hangar")
