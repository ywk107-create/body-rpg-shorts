"""MD115 KAAV 상륙돌격장갑차 (병기 해부, 픽셀 v3 재제작, 34초) → out/MD115/MD115.mp4 + contact.png
사용: python mil/px_md115.py [--still 초 … | --preview 초 …]   (3D 층은 mil/assets_px_kaav_v3.py → out/px3_md115)
흐름: 노을 바다, 상륙함 뒤 문에서 KAAV가 물로 뛰어듦(16단계) → 파도를 헤치고 해안으로(12단계) → 옆을 걷어낸 그림: 승무원 3·병력 21
→ 뒤쪽 분사구 → 워터젯 옆 단면(날개 6단계): 물을 빨아 뒤로 → 반작용으로 앞으로 → 물 위 약 13km/h → 모래 해변으로 올라섬(16단계), 땅 72km/h
→ 공장에서 국내 생산 → 천으로 덮은 KAAV-II 시제품(2026년 5월 공개) → 다시 바다 + 질문.
사실: army-technology·FAS·BAE Systems·Army Recognition(2026-05-19)·헤럴드경제(2026-05-18)·비즈한국·The Defense Post(2026-05-25)에서 2곳 이상 일치한 값만.
장비 모양·좌석·단면은 개략 그림(실제 제원·내부 구조 아님)."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(__file__))
from px_kit3 import *
px.SAFE = True
D = "out/px3_md115"; ep = Ep("MD115", 34.0, D); A = ep.anc
def sea(im, n, hz, t, dx=0.0, sun=320, swell=1.0):
    """3D 층을 얹고 청록 판을 노을 물결로(판에 진 그림자 = 물 위 그림자)"""
    s, m, cls, lit = ep.spr(n, hz=hz); im.paste(s, (0, 0), s); w = m & (cls == "teal"); return L.ocean(im, hz, t, dx, sun=sun, swell=swell, mask=w, shade=w & (lit < .30)), w
@lru_cache(None)
def sky0(hz, seed, r=0):
    im = L.sky(hz, seed).copy()
    if r: im = L.ridge(im, hz, r, 5, (K[1], K[2], K[3])); im = L.ridge(im, hz, r * .45, 11, (K[0], K[1], K[2]), 40, 40)
    return im
# ---------------- 뛰어들기 ----------------
HS = A("plg00")["hz"][1] + 1
def plunge(t):
    u = in_cubic(seg(t, .15, 1.15)) * .5 + .5 * out_cubic(seg(t, 1.05, 2.6)); i = min(15, int(u * 15.99)); n = f"plg{i:02d}"; im, w = sea(sky0(HS, 3).copy(), n, HS, t, 0, 330); dl = ep.spr(n + "F"); im = L.firelight(im, dl[0], dl[3], .55, ~w); a = A(n); bx, by = a["bow"]
    e = t - .95
    if e > 0:
        im = L.spray(im, bx - 14, by + 8, 74, 92, clamp(e / 1.3), t, 6, .1); im = L.spray(im, bx - 66, by + 16, 54, 58, clamp((e - .12) / 1.2), t, 9, -.2)
        r = 26 + 74 * out_cubic(min(1, e / 1.6)); im = foam(im, [(a["c"][0] + r * 1.25 * math.cos(q * .3), a["c"][1] + 14 + r * .33 * math.sin(q * .3)) for q in range(21)], t, 5, 6 + 4 * (1 - min(1, e)), 1.0)
    im = foam(im, [(a["c"][0] - 60 + 9 * q, a["c"][1] + 8 + (q * 5 % 7)) for q in range(12)], t, 7, 5, .7) if e > .3 else im
    return L.dust(im, t, 22, 5, 120, 420, -18, (K[4], K[5], CREAM[1]))
# ---------------- 헤엄 ----------------
HW = A("swim00")["hz"][1] + 1
def swim(t, land=True, v=1.0):
    n = f"swim{int(t * 7) % 12:02d}"; im = sky0(HW, 7, 52 if land else 0).copy(); im, w = sea(im, n, HW, t, t * 26 * v, 300, 1.15); a = A(n); bx, by = a["wb"]; sx, sy = a["ws"]; rx, ry = a["wr"]
    im = foam(im, [(bx + 4 - q * 9 + 3 * math.sin(t * 6 + q), by + 5 - q * 2 + (bx - sx) * 0 + q * q * .16) for q in range(20)], t, 5, 7, 1.0); im = foam(im, [(sx + 40 - q * 11, sy + 5 + 2 * math.sin(q + t * 5)) for q in range(15)], t, 8, 6, .9); im = L.spray(im, bx + 2, by + 7, 44, 30 + 12 * math.sin(t * 5), .30 + .10 * math.sin(t * 4), t, 6, -.3)
    im = foam(im, [(rx - 6 - q * 12, ry + 6 + (q * 7 % 11) - 4) for q in range(12)], t, 11, 8, 1.0); im = L.spray(im, rx - 12, ry + 4, 34, 34, .30 + .06 * math.sin(t * 9), t, 12, -.5)
    f = np.hypot((XS - 60 + t * 0), 0) * 0; k = ((YS - 470) + (XS - 120) * .10 - 6 * np.sin(XS / 23 + t * 2)) ; im = foam(im, [(((q * 61 - t * 90 * v) % 460) - 50, 470 + (q * 37 % 110)) for q in range(16)], t, 15, 8, .55); return L.dust(im, t, 22, 5, 120, 420, -30, (K[4], K[5], CREAM[1]))
# ---------------- 좌석 ----------------
@lru_cache(None)
def deck():
    """배 안 같은 어두운 방: 철판 이음새"""
    im = ep.over(Image.new("RGB", (W, H), K[0]), "bay", grime=.05, night=True); dl = ep.spr("bayF", grime=.05); return L.firelight(im, dl[0], dl[3], .17)
def ppl(n, **k):
    """사람이 든 3D 층만 캐릭터 색표(px_ppl)를 잠깐 더해 읽는다(다른 장면 색은 그대로)"""
    import px_ppl; o = (dict(L.MATC), dict(L.RAMP)); px_ppl.setup()
    try: return ep.spr(n, **k)
    finally: L.MATC.clear(); L.MATC.update(o[0]); L.RAMP.clear(); L.RAMP.update(o[1])
def seats(t):
    ppl("seats", grime=.05)
    im = ep.over(deck().copy(), "seats", grime=.05); s, m, cls, lit = ep.spr("seats", grime=.05); dl = ep.spr("seatsF"); im = L.firelight(im, dl[0], dl[3], .45 + .06 * math.sin(t * 7)); a = A("seats"); i = seg(t, 9.1, 10.4)
    crew = m & (XS > a["crew"][0] - 46) & (cls == "navy"); men = m & np.isin(cls, ("grass", "brick")) & (XS < a["crew"][0] - 60) & (YS > 240)
    x0 = 16 + (a["crew"][0] - 40) * i; im = put(im, K[5], men & (np.abs(XS - x0) < 14) & (BT < .7)); return L.dust(im, t * 1.5, 34, 5, 160, 520, 12, (K[4], K[5], CREAM[1]))
# ---------------- 뒤쪽 분사구 ----------------
HR = A("rear0")["hz"][1] + 1
def rear(t):
    n = f"rear{int(t * 7) % 8}"; im, w = sea(sky0(HR, 9).copy(), n, HR, t, t * 16, 320, 1.1); a = A(n); wl = a["wl"][1]
    for q, j in enumerate(("jet", "jet2")): x, y = a[j]; im = L.spray(im, x - 10, wl + 16, 52, 66, .30 + .08 * math.sin(t * 8 + q * 2), t + q, 6 + q, -.35); im = foam(im, [(x - 6 - p * 8, wl + 14 + p * 9 + 3 * math.sin(t * 6 + p)) for p in range(17)], t, 9 + q, 11, 1.0)
    return L.dust(im, t, 22, 5, 120, 420, -18, (K[4], K[5], CREAM[1]))
# ---------------- 워터젯 단면 ----------------
C0 = A("cut0"); PP = [C0[f"p{j}"] for j in range(8)]; WY = C0["wt"][1]; NZ = C0["noz"]; IN = C0["inl"]
@lru_cache(None)
def under():
    im = L.sky(WY, 3).copy(); d = np.clip((YS - WY) / 330, 0, 1); v = L.fbm(XS / 50, YS / 16, 8); im = put(im, L.steps(np.clip(.95 - d + (v - .5) * .5, 0, 1), (Q[0], Q[1], Q[2]), .6), YS > WY); return im
def path(u):
    """관을 따라가는 길 0~1 → (x, y)"""
    P = [(IN[0] + 26, IN[1] + 70), (IN[0], IN[1])] + PP[1:] + [NZ, (-20, NZ[1])]; q = clamp(u) * (len(P) - 1.001); i = int(q); f = q - i; return P[i][0] + (P[i + 1][0] - P[i][0]) * f, P[i][1] + (P[i + 1][1] - P[i][1]) * f
def cut(t):
    f = t - 13.6; on = out_cubic(seg(t, 13.6, 14.6)); go = in_out(seg(t, 17.0, 18.0)); n = f"cut{int(t * 14 * on) % 6}"; im = under().copy(); wl = WY + 3 * np.sin(XS / 16 + t * 4 + go * t * 5); im = put(im, CREAM[2], np.abs(YS - wl) < 1.2); im = put(im, Q[3], (YS > wl) & (YS < wl + 5) & (((XS + t * (30 + 90 * go)) % 31) < 18)); ry = (XS + (YS - WY) * .5 + t * (12 + 60 * go)) % 70; im = put(im, Q[2], (YS > WY + 6) & (ry < 16) & (BT < .32))
    im = ep.over(im, n, grime=.05); s, m, cls, _ = ep.spr(n, grime=.05); im = L.hatch(im, m & (cls == "sec"), S[1], 1, 7); wq = m & (cls == "dark") & (YS > 262); fl = np.sin(XS / 13 + YS / 21 + t * (4 + 5 * on) + 1.4 * np.sin(YS / 9 + t * 2)) * .5 + .5; im = put(im, Q[1], wq); im = put(im, Q[2], wq & (fl * .75 > BT)); im = put(im, Q[3], wq & (fl > .93))
    d = ImageDraw.Draw(im); rn = random.Random(5)
    for k in range(120):                                                                     # 물 알갱이: 느리게 들어와 날개를 지나 빠르게
        u = ((t * (.16 + .20 * on) + rn.random()) % 1) ** 1; x, y = path(u); w = 26 if u < .75 else 15; y += (rn.random() - .5) * 2 * w; x += (rn.random() - .5) * 10; q = 5 if u < .68 else 14; c = (Q[3], CREAM[2], Q[2])[k % 3]; d.line([x, y, x - q * (1 if u > .35 else .4), y - (6 if u < .3 else 0)], fill=c, width=2 if k % 2 else 1)
    im = L.streaks(im, NZ[0] - 2, NZ[1], 180, 13, int(16 * on), 6, 130, int(t * 30), (CREAM[2], Q[3], Q[2])); im = L.airbub(im, [((NZ[0] - 8 - ((t * 150 + k * 23) % 90)), NZ[1] + ((k * 17) % 40 - 20) * (1 + ((t * 150 + k * 23) % 90) / 80), 2 + k % 4) for k in range(18)], t); d = ImageDraw.Draw(im)
    if t > 17:
        for k in range(3): x = 214 + ((t * 80 + k * 34) % 100); y = 216; c = (GOLD[1], CREAM[2], GOLD[0])[k]; d.polygon([(x, y - 11), (x + 15, y), (x, y + 11), (x + 6, y)], fill=c, outline=INK)
        im = L.streaks(im, 352, 330, 180, 170, 8, 20, 340, int(t * 14), (Q[3], CREAM[1]))
    return im
# ---------------- 해변·땅 ----------------
HB = A("clm00")["hz"][1] + 1
def climb(t):
    u = in_out(seg(t, 22.6, 25.6)); i = min(15, int(u * 15.99)); n = f"clm{i:02d}"; im, w = sea(sky0(HB, 5, 40).copy(), n, HB, t, 0, 320, 1.0); a = A(n); rx, ry = a["rear"]; bx, by = a["bow"]; k = 1 - seg(t, 24.6, 25.8); bd = np.roll(w, 3, 1) & ~w; ys, xs = np.where(bd & (YS > HB + 4)); im = foam(im, [(xs[q] - 4 + 3 * math.sin(t * 2 + q), ys[q]) for q in range(0, len(xs), 14)], t, 9, 5, .8) if len(xs) else im
    if k > 0: im = L.spray(im, bx - 4, by + 6, 60, 44 * k, .30 + .1 * math.sin(t * 7), t, 6, .1); im = foam(im, [(rx - 20 + q * 13, ry + 6 + (q * 5 % 9)) for q in range(14)], t, 5, 8 * k + 2, .9)
    if t > 24: im = L.debris(im, (t * 1.0) % .8, 14, rx + 30, ry + 6, 4 + int(t / .8), (40, 120), (-170, -110), 200, .8, (E[2], K[3], S[1], CREAM[1]))
    return L.dust(im, t, 26, 5, 200, 600, -18, (K[4], K[5], CREAM[1]))
HD = A("road")["hz"][1] + 1
def road(t):
    f = t - 25.0; hz = HD; im = sky0(hz, 11, 56).copy(); im = ep.over(im, "road", hz=hz); x = -330 + 330 * out_cubic(min(1, f / .7)) + 16 * max(0, f - .5); n = f"run{int(t * 24) % 4}"; y = 1.4 * math.sin(t * 22); g = A(n)["gnd"]; im = put(im, K[0], (((XS - g[0] - x + 14) / 150) ** 2 + ((YS - g[1] - 6) / 17) ** 2 < 1) & (BT < .85)); tx, ty = A(n)["tr"]
    im = L.smoke(im, [(tx + x - 6 - 24 * k - 10 * math.sin(t * 9 + k), ty - 6 - 5 * k, 10 + 4 * k) for k in range(9)], 5, (E[1], E[2], K[3], S[1]), .9, 12, t=t * 5); im = ep.over(im, n, x, y); im = L.debris(im, (t * 2) % .7, 16, tx + x, ty, int(t / .35), (60, 170), (-175, -120), 240, .7, (E[1], E[2], K[3])); im = L.streaks(im, 350, 380, 180, 40, 7, 10, 330, int(t * 14), (K[4], K[5])); return L.meadow(L.dust(im, t * 4, 30, 5, 300, 600, -60, (E[2], K[3], K[4])), t, 560, 5, t * 220)
# ---------------- 공장 ----------------
def shed(n):
    def f(t):
        im = Image.new("RGB", (W, H), K[0]); im = ep.over(im, n, grime=.05); im = L.night(im.convert("RGBA")).convert("RGB") if False else im; dl = ep.spr(n + "F", grime=.05); im = L.firelight(im, dl[0], dl[3], .50); bm = ep.mask(n, grime=.05) & (ep.spr(n, grime=.05)[2] == "expl") & (YS < 200); im = put(im, K[2], bm); im = put(im, S[1], bm & (BT < .35)); d = ImageDraw.Draw(im); rn = random.Random(int(t * 12)); c = A(n)["c"]
        if n == "fac":                                                                        # 용접 불꽃
            for (x, y), ph in (((250, 262), 0), ((118, 268), .5)):
                q = (t * .9 + ph) % 1
                if q < .7: im = L.debris(im, (t * 3 + ph) % .6, 22, x, y, int(t * 5), (30, 110), (10, 170), 260, .6, (CREAM[2], K[5], K[4])); px.star(ImageDraw.Draw(im), x, y, rn.choice((5, 7, 9))); im = L.light_splash(im, ep.mask(n), x, y, 40, K[5], CREAM[2], .5)
        else: im = L.streaks(im, 180, 330, 0, 360, 10, 150, 260, int(t * 6), (K[4], K[5])); m = ep.mask(n) & (ep.spr(n)[2] == "bag"); w_ = (XS + YS * .5 - t * 90) % 230; im = put(im, K[5], m & (w_ < 26) & (BT < .45 - w_ / 70))
        return L.dust(im, t * 1.5, 40, 5, 140, 560, 10, (K[4], K[5], CREAM[1]))
    return f
fac, tarp = shed("fac"), shed("tarp")

z = lambda t, a, b, z0, z1, d=.8: z0 - (z0 - 1) * out_cubic(seg(t, a, a + d)) + (z1 - 1) * in_out(seg(t, a + d, b))
ep.scenes = [(0, plunge, lambda t: (190, 345, z(t, 0, 2.6, 1.04, 1.22, .4))), (2.6, swim, lambda t: (180, 340, z(t, 2.6, 8, 1.35, 1.08, 1.4))), (8, seats, lambda t: (180, 330, z(t, 8, 10.8, 1.3, 1.08))), (10.8, rear, lambda t: (170 - 20 * in_out(seg(t, 12.6, 13.6)), 345, z(t, 10.8, 12.6, 1.2, 1.06) + 1.1 * in_cubic(seg(t, 12.7, 13.6)))), (13.6, cut, lambda t: (180, 345, z(t, 13.6, 20, 1.4, 1.06))),
    (20, lambda t: swim(t, True, 1.6), lambda t: (190, 340, z(t, 20, 22.6, 1.3, 1.16))), (22.6, climb, lambda t: (190, 350, z(t, 22.6, 25, 1.25, 1.10))), (25.0, road, lambda t: (180, 350, z(t, 25, 26, 1.15, 1.08, .5))), (26, fac, lambda t: (180, 335, z(t, 26, 29.6, 1.35, 1.10))), (29.6, tarp, lambda t: (180, 340, z(t, 29.6, 32.2, 1.35, 1.10))), (32.2, lambda t: swim(t, False, 2.0), lambda t: (180, 340, z(t, 32.2, 34, 1.3, 1.06)))]
# ---------------- 글자(고정층) ----------------
def big(h, t, t0, top, n, unit, dur=.8, c=GOLD[1], pre="", sc=3):
    k = pop(t, t0); u = out_cubic(seg(t, t0, t0 + dur)); title(h, 180, 110 + k, top, CREAM[2], 1); return title(h, 176, 138 + k, f"{pre}{int(round(n * u))}{unit}", c, sc, w=3)
def o1(h, t): d = px.sign(h, [34, 104, 326, 190], None); px.text(d, (190, 115), "배에서 바다로", INK, FB22, "mt"); px.text(d, (180, 152), "뛰어드는 장갑차?", GOLD[0], FB22, "mt")
def o2(h, t):
    if t < 5.2: lines(h, t, 2.8, "해병대 상륙돌격장갑차", "KAAV", GOLD[1], sc=3)
    else: lines(h, t, 5.4, "함정에서 해안까지", "바다를 건넌다", CREAM[2], sc=1)
def o3(h, t):
    a = A("seats"); big(h, t, 8.2, "승무원 3 + 병력", 21, "명", 1.0)
    if t > 8.6: tag(h, ep.at(t, *a["crew"]), (212, 228), "승무원 3")
    if t > 9.2: tag(h, ep.at(t, *a["men"]), (34, 228), "병력 21")
def o4(h, t):
    lines(h, t, 11.0, "뒤쪽", "워터젯", GOLD[1])
    if 11.4 < t < 12.8: a = A("rear0"); tag(h, ep.at(t, *a["jet"]), (34, 450), "양쪽에 2개")
def o5(h, t):
    if t < 17:
        lines(h, t, 13.8, "물을 빨아들여", "뒤로", GOLD[1])
        if 14.2 < t < 17: tag(h, ep.at(t, IN[0], IN[1]), (208, 452), "흡입구")
        if t > 15: tag(h, ep.at(t, *C0["fan"]), (120, 224), "펌프 날개")
        if t > 15.7: tag(h, ep.at(t, NZ[0] + 4, NZ[1] + 6), (24, 440), "분사구")
    else: lines(h, t, 17.2, "반작용으로 차체는", "앞으로", GOLD[1])
def o6(h, t): big(h, t, 20.2, "물 위에서 시속", 13, "km", .8, pre="약 ")
def o7(h, t): lines(h, t, 22.8, "해변에 오르면", "궤도로 달린다", CREAM[2], sc=1)
def o8(h, t): big(h, t, 25.1, "땅에서 시속", 72, "km", .5)
def o9(h, t):
    lines(h, t, 26.2, "미국 AAV7A1을 들여와", "국내 생산", GOLD[1])
def o10(h, t):
    lines(h, t, 29.8, "후속 시제품", "KAAV-II", GOLD[1])
    if t > 30.4: px.tag(h, (106, 468), "2026년 5월 공개")
def o11(h, t): k = pop(t, 32.4); d = px.sign(h, [34, 104 + k, 326, 190 + k], None) if t > 32.4 else None; d and (px.text(d, (190, 115 + k), "물 위 시속 20km 안팎", INK, FB22, "mt"), px.text(d, (180, 152 + k), "얼마나 달라질까?", GOLD[0], FB22, "mt"))
ep.scenes = [(*q, o) for q, o in zip(ep.scenes, (o1, o2, o3, o4, o5, o6, o7, o8, o9, o10, o11))]; ep.shakes = [(1.0, 3)]
SFX = [(0, "whoosh_rise"), (.2, "clank"), (.95, "boom"), (1.0, "hit_crunch"), (1.8, "whoosh_soft"), (2.6, "whoosh_soft"), (2.8, "pop_low"), (3.9, "blip_soft"), (4.7, "whoosh_soft"), (5.4, "pop_low"), (6.4, "whoosh_soft"), (7.3, "blip_soft"), (8, "clank"), (8.2, "pop_low"), (8.6, "blip")] + [(9.1 + i * .16, "tick") for i in range(8)] + [(10.2, "coin_get"), (10.8, "whoosh_soft"), (11, "pop_low"), (11.4, "blip"), (12.7, "whoosh_rise"), (13.6, "launch_roar"), (13.8, "pop_low"), (14.2, "blip"), (15, "blip"), (15.7, "blip"), (16.4, "whoosh_soft"), (17, "whoosh_rise"), (17.2, "pop_low"), (18.1, "clank"), (19, "whoosh_soft"), (20, "whoosh_rise")] + [(20.2 + i * .1, "tick") for i in range(8)] + [(21.1, "coin_get"), (22, "whoosh_soft"), (22.6, "whoosh_soft"), (22.8, "pop_low"), (23.6, "hit_crunch"), (24.4, "clank"), (25, "launch_roar")] + [(25.1 + i * .06, "tick") for i in range(8)] + [(26, "clank"), (26.2, "pop_low"), (27, "zap"), (27.8, "clank"), (28.6, "zap"), (29.6, "whoosh_soft"), (29.8, "pop_low"), (30.4, "blip"), (31.4, "blip_soft"), (32.2, "whoosh_rise"), (32.4, "pop_low"), (33.3, "whoosh_soft")]
frame = ep.frame
if __name__ == "__main__": ep.run(SFX, "march")
