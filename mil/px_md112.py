"""MD112 비행운의 정체 (원리 과학, 픽셀 v3 재제작, 34초) → out/MD112/MD112.mp4 + contact.png
사용: python mil/px_md112.py [--still 초 … | --preview 초 …]   (3D 층은 mil/assets_px_contrail.py → out/MD112/px3)
흐름: 노을 구름바다 위 여객기와 엔진 뒤로 자라는 하얀 줄(8~12km) → 엔진으로 줌인 = 단면: 배기 속 수증기·그을음 → 영하 40도
→ 그을음에 맺힌 물이 어는 확대 슬로 모션(3D 30단계) → 겨울 숲에서 입김 부는 사람 → 마른 하늘 / 습한 하늘 비교 → 눈 덮인 마을 위로 번지는 줄 → 첫 장면으로.
사실은 대본 sources의 2곳 이상 일치한 것만. 여객기는 특정 기종이 아닌 개략 그림, 엔진 단면·분자·결정은 원리 그림."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(__file__))
from px_kit3 import *
px.SAFE = True
D = "out/MD112/px3"; ep = Ep("MD112", 34.0, D); A = ep.anc; sky = lru_cache(None)(L.sky)
WHT = (K[2], S[1], CREAM[1], CREAM[2]); ICE = (Q[1], Q[2], Q[3], CREAM[2])

# ---------------- A) 구름바다 위 여객기 (0~5.2초, 끝 29.6~34초) ----------------
def jet(t):
    ts = step(t, 15); n = f"jet{int(round(1.5 + 1.4 * math.sin(t * 1.1)))}"; a = A(n); dx, dy = 24 + 5 * math.sin(t * .9), -22 + 4 * math.sin(t * 1.6); im = L.cloudsea(sky(404, 3).copy(), 404, 300 + t * 150, bob=4 * math.sin(t * 1.6))
    p = lambda k: (a[k][0] + dx, a[k][1] + dy); far = lambda e: (p(e + "2")[0] + (p(e + "7")[0] - p(e + "2")[0]) * 1.6, p(e + "2")[1] + (p(e + "7")[1] - p(e + "2")[1]) * 1.6)
    im = L.contrail(im, p("f1"), far("f"), 4, 52, t, 330, 1, 0, 1, 8, WHT); im = ep.over(im, n, dx, dy); im = L.contrail(im, (p("n1")[0] - 6, p("n1")[1] - 1), far("n"), 6, 92, t, 360, 1, 0, 1, 6, WHT, 1.15)
    for e in (0, 1):
        if int(t * 3 + e) % 3 == 0: ImageDraw.Draw(im).rectangle([a["tail"][0] + dx - 1, a["tail"][1] + dy - 52, a["tail"][0] + dx + 1, a["tail"][1] + dy - 50], fill=L.RED)
    return L.cloud_row(im, 520 + 6 * math.sin(t * 1.6), 200 + t * 520, 25, 66, 16, 40, (K[0], K[1], K[2], K[3], K[4]), 34, 720, 420, .02)

# ---------------- B) 엔진 단면과 배기 (5.2~10.6초) ----------------
NZ = A("eng")["noz"]; BU = A("eng")["burn"]; FA = A("eng")["fan"]
def mol(d, x, y, an, s, ice):
    """물 분자(큰 공 1 + 작은 공 2)"""
    c = (Q[2], Q[3], CREAM[2]); r = 3 if s else 2
    for e in (-.9, .9): X, Y = x + math.cos(an + e) * (r + 2), y + math.sin(an + e) * (r + 2); d.ellipse([X - 2, Y - 2, X + 2, Y + 2], fill=INK); d.rectangle([X - 1, Y - 1, X + 1, Y + 1], fill=CREAM[1])
    d.ellipse([x - r - 1, y - r - 1, x + r + 1, y + r + 1], fill=INK); d.ellipse([x - r, y - r, x + r, y + r], fill=c[0] if ice < .5 else c[1]); d.rectangle([x, y - r + 1, x + 1, y - r + 2], fill=c[2])
def soot(d, x, y, r, an):
    for k in range(5): X, Y = x + math.cos(an + k * 1.26) * r * .7, y + math.sin(an + k * 1.26) * r * .7; d.ellipse([X - r * .7 - 1, Y - r * .7 - 1, X + r * .7 + 1, Y + r * .7 + 1], fill=K[2])
    for k in range(5): X, Y = x + math.cos(an + k * 1.26) * r * .7, y + math.sin(an + k * 1.26) * r * .7; d.ellipse([X - r * .7, Y - r * .7, X + r * .7, Y + r * .7], fill=INK); d.point((X + 1, Y - 1), fill=S[1])
def pan(t): return 40 + 150 * in_out(seg(t, 7.6, 9.6))
def eng(t):
    ts = step(t, 15); px_ = pan(t); cold = seg(t, 8.0, 9.6); im = L.cloudsea(sky(452, 3).copy(), 452, 900 + t * 95, bob=3 * math.sin(t * 1.4)); dy = -6 + 2 * math.sin(t * 2.1); nx, ny = NZ[0] + px_, NZ[1] + dy
    im = L.contrail(im, (nx + 8, ny), (nx - 420, ny - 4), 30, 128, t, 190, .62 - .1 * cold, 0, 1, 12, (E[1], K[3], K[4], K[5]), 2.2, .8); im = L.contrail(im, (nx - 40, ny), (nx - 460, ny - 4), 34, 150, t + 3, 170, .30 + .45 * cold, 0, 1, 15, (K[1], K[2], S[1], CREAM[1]), 2.4, 1.0)
    im = ep.over(im, "eng", px_, dy); m = ep.mask("eng", px_, dy)
    for s in (-1, 1): im = L.fire(im, [(BU[0] + px_ - 6, ny + s * (ny - BU[1] - dy), 26 + 3 * math.sin(ts * 27 + s), 8, 0)], 5 + s, 8, t=ts * 3)
    im = L.light_splash(im, m, BU[0] + px_ - 20, ny, 74, K[4], K[5], .55 + .12 * math.sin(ts * 23)); im = L.streaks(im, nx + 4, ny, 180, 16, 12, 10, 120, int(ts * 15), (K[4], K[5], CREAM[2])); d = ImageDraw.Draw(im); rn = random.Random(5)
    for i in range(14):                                                                       # 빨려 드는 공기
        x = W + 20 - ((t * 260 + i * 37) % 160); y = ny + rn.uniform(-92, 92)
        if x > FA[0] + px_ + 4: d.line([x, y, x + 16, y], fill=(S[1], CREAM[1])[i % 2])
    for i in range(46):
        sp = rn.uniform(.75, 1.25); life = rn.random(); u = (t * .20 * sp + life) % 1; sd = rn.uniform(-1, 1); x = nx - 6 - u * 420; y = ny + sd * (16 + 118 * u ** .8) + 4 * math.sin(t * 2 + i)
        if x < -12: continue
        if i % 4 == 0: soot(d, x, y, 3.4, i + t * .8)
        else: mol(d, x, y, i * 1.7 + t * (2.2 - 1.6 * cold), i % 2, cold)
    im = L.dust(im, t * 6, int(6 + 40 * cold), 9, 120, 560, -14, (CREAM[2], Q[3], CREAM[1])); return im

# ---------------- C) 그을음 위에서 자라는 얼음 (10.6~13.4초) ----------------
def ice(t):
    ts = step(t, 12); u = seg(t, 10.7, 13.3); i = int(round(29 * u)); n = L.flow(t * 34, 70, 22, 90, 4); n2 = L.flow(t * 60 + 90, 30, 10, 93, 3); v = .16 + .30 * (YS / H) + (n - .5) * .55 + (n2 - .5) * .22 + .34 * np.exp(-(((XS - 330) / 150) ** 2 + ((YS - 330) / 190) ** 2))
    im = Image.fromarray(L.steps(np.clip(v, 0, 1), (K[0], Q[0], Q[1], Q[2], Q[3]), .5)); rn = random.Random(8)
    for k in range(18):                                                                       # 뒤에서 함께 자라며 흘러가는 결정
        c = ep.crop(f"icf{min(5, max(0, int(u * 6 + rn.uniform(-1, 1))))}", grime=0); q = rn.uniform(.6, 1.3); x = (rn.uniform(0, 460) - (t - 10) * 46 * q) % 460 - 50; y = rn.uniform(40, 610) + 6 * math.sin(t * 1.4 + k); im.paste(c, (int(x), int(y)), c)
    dx, dy = -4 + 5 * math.sin(t * 1.3), 14 + 5 * math.sin(t * 1.9); im = ep.over(im, f"ice{i:02d}", dx, dy, grime=.05); m = ep.mask(f"ice{i:02d}", dx, dy, grime=.05); d = ImageDraw.Draw(im)
    for k in range(34):                                                                       # 모여드는 물 분자
        an = rn.uniform(0, 6.283); q = 1 - (t * .42 * rn.uniform(.7, 1.3) + rn.random()) % 1; r = 74 + 40 * u + 170 * q; x, y = 180 + dx + math.cos(an + q) * r, 320 + dy + math.sin(an + q) * r
        if q < .97: mol(d, x, y, an + t * 3, k % 2, 1)
    im = L.light_splash(im, m, 236, 270, 60, CREAM[2], CREAM[2], .25 + .2 * math.sin(ts * 5))
    return L.dust(im, t * 5, 46, 31, 60, 600, -14, (CREAM[2], Q[3], CREAM[1]))

def ppl(n, **k):
    """사람이 든 3D 층만 캐릭터 색표(px_ppl)를 잠깐 더해 읽는다(다른 장면 색은 그대로)"""
    import px_ppl; o = (dict(L.MATC), dict(L.RAMP)); px_ppl.setup()
    try: return ep.spr(n, **k)
    finally: L.MATC.clear(); L.MATC.update(o[0]); L.RAMP.clear(); L.RAMP.update(o[1])
# ---------------- D) 입김 (13.4~17초) ----------------
HZW = A("wood")["hz"][1] + 1; MO = A("man3")["mouth"]
def breath(t):
    ts = step(t, 12); im = sky(HZW, 5).copy(); im = L.ridge(im, HZW, 64, 5, (K[1], K[2], K[3])); im = ep.over(im, "wood", -3 * (t - 13.4), 0); c = (t - 13.5) % 1.75; op = clamp(min(c / .15, (1.15 - c) / .2)); mx, my = MO[0] - 14, MO[1] + 8 + 2 * math.sin(t * 1.8)
    im = L.dust(im, t, 60, 5, 60, 620, -20, (CREAM[2], C3["snow"][1])); ppl(f"man{int(round(op * 5))}", grime=.05); im = ep.over(im, f"man{int(round(op * 5))}", -14, 8 + 2 * math.sin(t * 1.8), grime=.05)
    for b in range(3):
        a = c + b * 1.75
        if t - a < 13.3 or a > 4: continue
        ps = [];
        for k in range(12):
            q = a - k * .085
            if q > 0: x = mx + 6 + 128 * (1 - math.exp(-q * 1.15)) + k * 1.2; y = my + 5 - 10 * q - 7 * q * q + 7 * math.sin(k * 1.9) * min(1, q); ps.append((x, y, 5 + 24 * (1 - math.exp(-q * 1.1))))
        im = L.smoke(im, ps, 12 + b, (K[2], S[1], CREAM[1], CREAM[2]), clamp(1.15 - a / 3.0), 12, t=t)
    return L.dust(im, t * 2.4, 22, 14, 60, 620, -30, (CREAM[2], CREAM[1]))

# ---------------- E) 마른 하늘 / 습한 하늘 (17~25초) ----------------
YM = 326
@lru_cache(None)
def half_sky(wet): return L.sky(520 if wet else 470, 9 if wet else 4, drift=60 if wet else 0)
def lane(wet, t):
    im = half_sky(wet).copy(); y0 = 452 if wet else 250; x = 214 + 8 * math.sin(t * .8 + wet); e = A("top0")["e"]; dx, dy = x - 163, y0 - 322 + 3 * math.sin(t * 1.7 + wet); f = t - 17
    if wet:
        im = L.cloudsea(im, 520, t * 40, 33); g = seg(t, 20.6, 24.6); im = L.contrail(im, (e[0] + dx - 14, e[1] + dy), (-30, e[1] + dy - 10), 4, 16 + 58 * g, t, 90, 1, 0, 1.3, 21, WHT, 1 + g, 1 + .3 * g)
        im = L.contrail(im, (e[0] + dx - 40, e[1] + dy - 6 - 26 * g), (-60, e[1] + dy - 18 - 46 * g), 2, 8 + 40 * g, t, 60, .75 * g, 0, 1.3, 23, WHT, 1.6, 1.4)
    else:
        im = L.cloud_row(im, 300 + 26, t * 24, 34, 16, 5, 12, (K[1], K[2], K[3]), 60, 720, 150, -.04); q = .95 - .52 * seg(t, 17.2, 19.6); im = L.contrail(im, (e[0] + dx - 14, e[1] + dy), (-30, e[1] + dy - 8), 4, 9, t, 120, 1, 0, q, 24, WHT)
        rn = random.Random(4); d = ImageDraw.Draw(im); xe = e[0] + dx - 14 - (e[0] + dx + 16) * q                                      # 끝에서 녹아 사라지는 알갱이
        for k in range(26): a = (t * .8 + rn.random()) % 1; X, Y = xe + 26 - a * 74, e[1] + dy - 5 + rn.uniform(-7, 7) - 10 * a; (a < .3 + rn.random() * .7) and d.point((X, Y), fill=(CREAM[2], S[1])[a > .5])
    return ep.over(im, "top0", dx, dy)
def compare(t):
    im = lane(0, t); lo = lane(1, t); im.paste(lo.crop((0, YM, W, H)), (0, YM)); d = ImageDraw.Draw(im); d.rectangle([0, YM - 2, W, YM + 2], fill=INK); d.line([0, YM, W, YM], fill=GOLD[0]); im = L.dust(im, t * 3, 24, 6, 130, 310, -26, (K[4], K[3])); return L.dust(im, t * 3, 60, 7, 340, 620, -26, (Q[3], CREAM[1], K[5]))

# ---------------- F) 마을 위로 번지는 줄 (25~29.6초) ----------------
HZH = A("hill")["hz"][1]; CH = A("hill")["chim"]
def hill(t):
    g = seg(t, 25, 29.6); im = sky(HZH + 1, 12).copy(); f = t - 25; e = A("far")["e"]
    im = L.contrail(im, (380, 196 - 6 * g), (-60, 296 - 10 * g), 16 + 26 * g, 30 + 34 * g, t, 9, .62, -.2, 1.3, 31, (K[2], K[3], K[4], K[5]), 2.6, 1.5); im = L.contrail(im, (410, 236), (-40, 330), 5 + 10 * g, 14 + 14 * g, t, 12, .85, -.2, 1.3, 33, (K[2], K[3], K[4], K[5]), 1.4, 1.3)
    x, y = 60 + f * 34, 268 - f * 13; im = L.contrail(im, (x - 8, y + 1), (x - 300, y + 114), 1.6, 9, t, 14, 1, 0, 1, 35, (S[1], K[5], CREAM[1], CREAM[2])); im = ep.over(im, "far", x - e[0], y - e[1])
    im = L.ridge(im, HZH, 52, 5, (K[1], K[2], K[3])); im = ep.over(im, "hill"); im = L.smoke(im, [(CH[0] - 1 - q * 5 - q * q * .7 + 2 * math.sin(t + q), CH[1] - 6 - q * 9, 4 + q * 2.0) for q in range(9)], 8, (K[1], K[2], S[1], CREAM[1]), .85, 9, t=t)
    return L.dust(im, t, 54, 15, 60, 620, -16, (CREAM[2], C3["snow"][1]))

ep.scenes = [(0, jet, lambda t: (117 + 63 * (1 - in_cubic(seg(t, 4.5, 5.2))), 325, 1.14 - .14 * out_cubic(seg(t, 0, 1.2)) + .06 * in_out(seg(t, 1.4, 4.5)) + 2.6 * in_cubic(seg(t, 4.5, 5.2))), None),
    (5.2, eng, lambda t: (180 - 60 * in_cubic(seg(t, 9.9, 10.6)), 320, 1.7 - .7 * out_cubic(seg(t, 5.2, 6.1)) + .05 * seg(t, 6.1, 9.9) + 3.0 * in_cubic(seg(t, 9.9, 10.6))), None),
    (10.6, ice, lambda t: (180, 330, 1.5 - .5 * out_cubic(seg(t, 10.6, 11.4)) + .08 * seg(t, 11.4, 13.4)), None),
    (13.4, breath, lambda t: (184, 325, 1.2 - .14 * out_cubic(seg(t, 13.4, 14.2)) + .07 * in_out(seg(t, 14.2, 17))), None),
    (17.0, compare, lambda t: (180, 340, 1.12 - .12 * out_cubic(seg(t, 17, 17.8)) + .04 * seg(t, 17.8, 25)), None),
    (25.0, hill, lambda t: (190, 330, 1.12 - .12 * out_cubic(seg(t, 25, 26)) + .05 * seg(t, 26, 29.6)), None),
    (29.6, jet, lambda t: (180, 325, 1.25 - .25 * out_cubic(seg(t, 29.6, 30.6)) + .14 * in_out(seg(t, 31, 34))), None)]
# ---------------- 글자(고정층) ----------------
def ov_a(h, t):
    if t < 2.6: d = px.sign(h, [34, 104, 326, 190], None); px.text(d, (190, 118), "비행기 뒤 하얀 줄", INK, FB22, "mt"); r = px.big(h, (180, 164), "연기일까?", GOLD[1], scale=1)
    elif t < 4.9:
        k = pop(t, 2.6); title(h, 180, 112 + k, "주로 생기는 높이", CREAM[1], 1); v = seg(t, 2.6, 3.5); r = title(h, 158, 142 + k, f"{int(8 * min(1, v * 2))}~{int(round(12 * v))}", GOLD[1], 3, w=3); title(h, min(r[2] + 34, 314), r[3] - 34, "km", CREAM[2], 2)
def ov_b(h, t):
    if t < 8:
        if t > 5.7: lines(h, t, 5.7, "엔진 배기 속", "수증기", CREAM[2])
        if 6.3 < t < 7.9: tag(h, ep.at(t, NZ[0] + pan(t) - 40, NZ[1] - 26), (30, 230), "물 분자")
        if 6.9 < t < 7.9: tag(h, ep.at(t, BU[0] + pan(t), BU[1] + 42), (214, 426), "타는 연료")
    elif t < 10.2:
        k = pop(t, 8); title(h, 180, 112 + k, "그 높이의 공기", CREAM[1], 1); v = int(round(-40 * out_cubic(seg(t, 8.1, 9.2)))); r = title(h, 160, 142 + k, str(v), Q[3], 4, w=3); title(h, min(r[2] + 26, 318), r[3] - 34, "℃", CREAM[2], 2)
def ov_c(h, t):
    if t > 11: lines(h, t, 11, "그을음에 맺혀 얼면", "얼음 결정", CREAM[2])
    if 11.2 < t < 12.3: tag(h, ep.at(t, 176, 338), (40, 470), "그을음 알갱이")
def ov_d(h, t):
    if t > 13.8: lines(h, t, 13.8, "추운 날 하얀", "입김", CREAM[2]); 
    if 15 < t < 16.9: tag(h, ep.at(t, MO[0] + 34, MO[1] - 12), (214, 236), "같은 원리")
def ov_e(h, t):
    if t > 17.2: k = pop(t, 17.2); px.tag(h, (24, 116 + k), "마른 하늘"); title(h, 190, 142 + k, "몇 분", GOLD[1], 2)
    if t > 20.8: k = pop(t, 20.8); px.tag(h, (24, YM + 12 + k), "습한 하늘"); title(h, 170, YM + 32 + k, "몇 시간", GOLD[1], 2)
def ov_f(h, t):
    if t > 25.4: lines(h, t, 25.4, "넓게 퍼지면", "권운처럼", CREAM[2])
def ov_g(h, t):
    if t < 30: return
    k = pop(t, 30); d = px.sign(h, [34, 104 + k, 326, 190 + k], "같은 원리의 하얀 줄"); px.big(h, (100, 158 + k), "몇 분", E[2], scale=1); d.rectangle([146, 156 + k, 172, 160 + k], fill=INK); d.polygon([(172, 151 + k), (181, 158 + k), (172, 165 + k)], fill=INK); px.big(h, (246, 158 + k), "몇 시간", GOLD[1], scale=1)
ep.scenes = [(a, b, c, o) for (a, b, c, _), o in zip(ep.scenes, (ov_a, ov_b, ov_c, ov_d, ov_e, ov_f, ov_g))]
SFX = [(0, "whoosh_rise"), (.05, "pop_low")] + [(2.6 + i * .1, "tick") for i in range(9)] + [(3.5, "clank"), (4.4, "whoosh_rise"), (5.7, "pop_low"), (6.3, "blip"), (6.9, "blip")] + [(8.1 + i * .1, "tick") for i in range(11)] + [(9.2, "lock_beep"), (9.9, "whoosh_rise"), (11, "pop_low"), (11.2, "blip"), (12.2, "coin_get"), (13.4, "whoosh_soft"), (13.8, "pop_low"), (15, "blip"), (15.25, "whoosh_soft"),
       (17, "whoosh_soft"), (17.2, "pop_low"), (19.4, "buzz_down"), (20.8, "pop_low"), (22.4, "whoosh_soft"), (25, "whoosh_soft"), (25.4, "pop_low"), (27.4, "blip_soft"), (29.6, "whoosh_rise"), (30, "pop_low"), (30.5, "jingle_up"), (32.6, "blip_soft")]
frame = ep.frame
if __name__ == "__main__": ep.run(SFX, "horizon")
