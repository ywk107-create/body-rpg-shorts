"""MD150 우리 전차 계보(비교·랭킹, 픽셀 v3, 37초, 맑은 낮 톤 + 첫 장면만 밤). 3D = mil/assets_px_lineage.py → out/MD150/px3. 전차는 공개 사진·치수 기준 개략, 표식 없음.
흐름: 어둠 속 세 포구가 차례로 번쩍(90·105·120) → 배에서 M48이 내려옴 → 정비 공장에서 105mm로 → 두 사람이 부탁하고 그린 도면이 K1이 됨 → 88이 쿵, 포구에 대 보다 튕김 → 19가 달려와 1988 → 105를 빼고 120 → K2가 조립되어 나섬 → 다섯 대 앞을 지나 K2 포구 속 어둠 → 첫 장면
사용은 mil/px_template.py와 같다"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px
import px_tone; px_tone.day()
from px_kit3 import *
import px_ppl as PP, px_names_mat as NMT; NMT.setup()
px.SAFE = True
ID = os.path.basename(__file__)[3:-3].upper(); D = f"out/{ID}/px3"; T = 37.0; BGM = "hangar"
ep = Ep(ID, T, D, colors=56); A = ep.anc
T2, T3, T4, T5, T6, T7, T8, T9 = 4.0, 8.0, 12.5, 17.0, 21.0, 25.0, 29.0, 33.0; F = 15; TF = (.10, .70, 1.30); TS = 2.85; TC = T3 + 1.75; TG = T7 + 1.5
@lru_cache(None)
def have(n, i):
    if "--look" not in sys.argv or os.path.exists(f"{D}/{n}{i:03d}_anchors.json"): return i
    r = [int(f[len(n):len(n) + 3]) for f in os.listdir(D) if f.startswith(n) and f.endswith("_anchors.json") and f[len(n):len(n) + 3].isdigit()]; return min(r, key=lambda k: abs(k - i)) if r else i
K0 = lambda n, i: f"{n}{have(n, i):03d}"
z = lambda t, a, b, z0, z1: z0 + (z1 - z0) * (.55 * out_cubic(seg(t, a, a + .9)) + .45 * seg(t, a, b))
fr = lambda t, t0, n, fps=F: max(0, min(n - 1, int((t - t0) * fps + 1e-6)))
ease_ = lambda q: q * q * (3 - 2 * q)
@lru_cache(8)
def base(hz, dr): im = L.sky(max(60, hz + 4), 5, drift=dr); return L.ridge(im, hz, 40, 15, (K[1], K[2], K[3])).copy()
def ground(n, i, t, wind=6):
    q = K0(n, i); a = A(q); hz = int(max(20, min(600, a["hz"][1]))) if "hz" in a else 330; im = base(hz, int(t * wind)).copy(); s = PP.seq(D, q, None, hz); im.paste(s, (0, 0), s); return im, a
def air(im, t, n=20, wind=-16): return L.dust(im, t, n, 5, 200, 600, wind, (CREAM[1], CREAM[2], K[5]))
NS = ((10, 14, 30), (16, 22, 44), (24, 34, 64), (38, 50, 86), (62, 70, 108)); ND = ((11, 15, 28), (20, 28, 48), (34, 46, 72), (56, 70, 98)); DUST = ((168, 132, 92), (214, 180, 132), (248, 226, 180)); PUFF = ((150, 160, 168), (204, 210, 208), (244, 242, 230)); NSM = ((44, 48, 70), (92, 88, 102), (168, 146, 128)); BLU = ((20, 58, 122), (30, 78, 150), (44, 100, 176)); LINE = (232, 242, 246)
px_tone.KEEP.update(NS + ND + DUST + PUFF + NSM + BLU + (LINE,))
FW = ((255, 92, 72), (255, 206, 84), (110, 226, 150), (110, 190, 255), (240, 130, 220)); px_tone.KEEP.update(FW)

# ---------------- 장면 그림 ----------------
@lru_cache(4)
def night(hz):
    v = np.clip(YS / hz, 0, 1); a = L.steps(.08 + .72 * v ** 1.6 + .10 * (L.fbm(XS / 80, YS / 16, 4) - .5), NS, .5); rn = random.Random(3)
    for k in range(110): x, y = rn.randrange(W), rn.randrange(4, max(6, hz - 40)); a[y, x] = (CREAM[1], CREAM[2], NS[4])[k % 3]
    a[YS >= hz] = NS[1]; return Image.fromarray(a)
def s1(t):
    i = fr(t, 0, 60); q = K0("a", i); a = A(q); hz = int(a["hz"][1]); s = np.array(PP.seq(D, q, None, hz)); al = s[..., 3] > 0; im = np.array(night(hz)); lum = s[..., :3].astype(np.float32) @ np.array((.3, .59, .11), np.float32) / 255
    dk = L.steps(np.clip(lum * 1.15, 0, 1), ND, .5); im[al] = dk[al]; lit = np.zeros((H, W), np.float32)
    for j in range(3):                                                                              # 포구 불빛: 번쩍한 뒤에도 조명처럼 남는다
        mx, my = a[f"m{j}"]; r = np.hypot(XS - mx, (YS - my) * 1.05)
        for t0, keep in ((TF[j], 1), (TS + .08 * j, 0)):
            f = t - t0
            if f >= 0: k = math.exp(-f * 4.5); lit = np.maximum(lit, np.clip(1.5 - r / (90 + 210 * k), 0, 1) * k * 1.2); lit = np.maximum(lit, keep * np.clip(1.25 - r / 118, 0, 1) * min(1, f * 6))
    m = al & (lit > BT * .85 + .08); im[m] = s[..., :3][m]; im = Image.fromarray(im)
    for j in (0, 2, 1):
        mx, my = a[f"m{j}"]; k0 = (.85, 1.25, 1.05)[j]
        for t0 in (TF[j], TS + .08 * j):
            f = t - t0
            if .10 < f < 1.5: u = f - .1; im = L.smoke(im, [(mx + 9 * math.sin(q_ * 2.4 + j) - 22 * u + 16 * (q_ - 2) * min(1, u * 3), my + 14 - 30 * u - 7 * abs(q_ - 2), (17 + 9 * min(1, u * 3) - 2 * abs(q_ - 2)) * k0 * (1 - seg(f, .6, 1.5))) for q_ in range(5)], 4 + j, NSM, .8, 12, t)
            if 0 <= f < .26: k = (1 - f / .30) * k0; im = L.streaks(im, mx, my, -90, 180, 30, 24 + 240 * f, 70 + 620 * f, 5 + j, (K[5], GOLD[1], CREAM[2])); im = fire(im, [(mx, my, 40 * k), (mx - 24 * k, my + 5, 24 * k), (mx + 24 * k, my + 5, 24 * k), (mx, my - 24 * k, 22 * k), (mx, my + 24 * k, 25 * k)], int(t * 30))
    return L.dust(im, t, 26, 5, 220, 620, -26, (K[4], K[5], GOLD[1]))
def s2(t):
    u = t - T2; i = fr(t, T2, 60); q = K0("b", i); a = A(q); hz = int(a["hz"][1]); im = PP.seafill(base(hz, int(t * 6)).copy(), PP.seq(D, q, None, hz), hz, t, foam=5); x, y = a["ftr"]
    if u < 3.2: k = 1 - seg(u, 2.4, 3.2); im = L.smoke(im, [(x + 40 * (j - 1.5) + 4 * math.sin(t * 6 + j), y + 6 + 3 * math.sin(j * 2 + t * 5), (9 - abs(j - 1.5) * 1.6) * k) for j in range(4)], 6, DUST, .85, 12, t) if k > .1 else im
    return air(im, t, 24, -22)
def s3(t):
    u = t - T3; im, a = ground("c", fr(t, T3, 68), t); x, y = a["j"]
    if t >= TC: v = t - TC; im = L.debris(im, v, 26, x, y, 4, spd=(60, 190), cols=(K[5], GOLD[1], CREAM[2])) if v < .9 else im; im = L.streaks(im, x, y, -90, 180, 24, 12 + 170 * v, 34 + 330 * v, 5, (CREAM[2], K[5])) if v < .3 else im
    return air(im, t, 20, 14)
def blue(im, t):
    """그림을 도면으로: 파란 종이 + 모눈 + 흰 윤곽선"""
    g = np.asarray(im.convert("L")).astype(np.int16); e = (np.abs(g - np.roll(g, 1, 1)) > 30) | (np.abs(g - np.roll(g, 1, 0)) > 30); out = L.steps(np.clip(g / 255 * .8, 0, 1), BLU, .3); gr = (XS.astype(int) % 24 == 0) | (YS.astype(int) % 24 == 0); out[gr] = (70, 126, 196); out[e] = LINE; return out
px_tone.KEEP.add((70, 126, 196))
def s4(t):
    u = t - T4; i = fr(t, T4, 68); im, a = ground("d", i, t); w = seg(u, 2.05, 3.0)
    if w < 1:
        e = -30 + 430 * ease_(w); m = XS + (YS - 330) * .22 + (BT - .5) * 26 > e; b = blue(im, t); c = np.array(im); c[m] = b[m]; im = Image.fromarray(c)
        if w > 0: d = ImageDraw.Draw(im); [d.line([e + 330 * .22 + k, 0, e - 310 * .22 + k, H], fill=c_, width=2) for k, c_ in ((0, CREAM[2]), (4, K[5]))]
    b = A(K0("dp", i)); d = ImageDraw.Draw(im); [d.ellipse([x - 34, y - 6, x + 22, y + 6], fill=(70, 82, 108) if w >= 1 else BLU[0]) for x, y in (b["f0"], b["f1"])]; s = PP.seq(D, K0("dp", i), None, None); im.paste(s, (0, 0), s); return air(im, t, 22, -16)
def s5(t):
    u = t - T5; im, a = ground("e", fr(t, T5, 60), t); v = u - .32; x, y = a["ft"]
    for v, x, y, k0 in ((u - .32, *a["ft"], 1.0), (u - 2.74, *a["ft"], .7)):
        if 0 < v < .9: k = (1 - seg(v, .35, .9)) * k0; im = L.smoke(im, [(x + s_ * (70 + 90 * out_cubic(min(1, v * 1.6)) + 14 * j), y + 4 + 3 * math.sin(j * 2), (15 - 2.4 * j) * k) for s_ in (-1, 1) for j in range(4)], 7, PUFF, .9, 12, t) if k > .1 else im
        if 0 < v < .28: im = L.streaks(im, x, y - 40, -90, 95, 30, 100 + 200 * v, 150 + 420 * v, 6, (CREAM[2], K[5]))
    v = u - 2.12
    if 0 < v < .34: im = L.streaks(im, *a["muz"], -90, 180, 26, 14 + 180 * v, 40 + 330 * v, 5, (CREAM[2], K[5], GOLD[1]))
    return air(im, t, 24, -30)
BURST = ((.45, 78, 236, 0, 62), (.85, 270, 226, 1, 70), (1.45, 170, 216, 3, 58), (1.9, 60, 226, 4, 60), (2.35, 300, 240, 2, 60), (2.8, 130, 222, 1, 66), (3.25, 236, 220, 0, 60))
def s6(t):
    u = t - T6; q = K0("f", fr(t, T6, 60)); a = A(q); hz = int(a["hz"][1]); im = base(hz, int(t * 6)).copy(); d = ImageDraw.Draw(im)
    for t0, x, y, c, R_ in BURST:                                                                   # 경기장 위 불꽃: 꼬리 → 활짝 → 떨어지며 반짝
        f = u - t0
        if -.35 < f < 0: k = -f / .35; d.line([x, y + 150 * k, x, y + 150 * k + 20], fill=GOLD[1], width=3); d.line([x, y + 150 * k, x, y + 150 * k + 8], fill=CREAM[2], width=3)
        if 0 <= f < 1.15:
            r = R_ * out_cubic(min(1, f / .55)); rn = random.Random(int(t0 * 100))
            for k in range(20):
                an = k * math.pi / 10 + rn.uniform(-.06, .06); rr = r * (1 if k % 2 else .66); x1, y1 = x + math.cos(an) * rr, y + math.sin(an) * rr + 26 * f * f; x0, y0 = x + math.cos(an) * rr * min(.92, .25 + f * .8), y + math.sin(an) * rr * min(.92, .25 + f * .8) + 20 * f * f
                if f > .8 and (k + int(t * 20)) % 3: continue
                d.line([x0, y0, x1, y1], fill=INK, width=6); d.line([x0, y0, x1, y1], fill=FW[(c + (k % 2)) % 5], width=4); d.ellipse([x1 - 3, y1 - 3, x1 + 3, y1 + 3], fill=CREAM[2])
    s = PP.seq(D, q, None, hz); im.paste(s, (0, 0), s); d = ImageDraw.Draw(im); rn = random.Random(7)
    for k in range(46): x = (rn.uniform(0, 380) + 14 * math.sin(t * 2 + k)) % 372 - 6; y = (rn.uniform(0, 520) + t * rn.uniform(50, 95)) % 480 + 120; w = abs(math.sin(t * 6 + k)) * 4 + 1; d.rectangle([x, y, x + w, y + 3], fill=FW[k % 5])
    x, y = a["n1"]; v = u - .54
    if 0 < v < .3: im = L.streaks(im, x - 6, y, -90, 180, 26, 40 + 200 * v, 74 + 380 * v, 5, (CREAM[2], K[5]))
    return im
def s7(t):
    im, a = ground("g", fr(t, T7, 60), t); x, y = a["j"]; v = t - TG
    if 0 <= v < .9: im = L.debris(im, v, 28, x, y, 4, spd=(60, 200), cols=(K[5], GOLD[1], CREAM[2]))
    if 0 <= v < .3: im = L.streaks(im, x, y, -90, 180, 26, 14 + 190 * v, 40 + 360 * v, 5, (CREAM[2], K[5]))
    return air(im, t, 20, 14)
def s8(t):
    u = t - T8; im, a = ground("h", fr(t, T8, 60), t)
    for t0, n in ((.64, "ft"), (1.16, "bod"), (1.68, "g")):
        v = u - t0; x, y = a[n]
        if 0 < v < .8: im = L.debris(im, v, 16, x, y, int(t0 * 9), spd=(50, 170), cols=(K[5], GOLD[1], CREAM[2]))
        if 0 < v < .26: im = L.streaks(im, x, y, -90, 180, 24, 30 + 190 * v, 60 + 360 * v, 5, (CREAM[2], K[5]))
    if u > 2.1: x, y = a["ft"]; k = min(1, (u - 2.1) * 3); im = L.smoke(im, [(x + 34 * (j - 2) + 4 * math.sin(t * 6 + j), y + 4 + 3 * math.sin(j * 2 + t * 5), (10 - abs(j - 2) * 1.6) * k) for j in range(5)], 6, PUFF, .85, 12, t)
    return air(im, t, 20, 14)
def s9(t):
    u = t - T9; im, a = ground("i", fr(t, T9, 60), t); im = air(im, t, 26, -60); v = seg(u, 3.35, 3.85)
    if v > 0: x, y = a["m4"]; m = np.hypot(XS - x, YS - y) < 14 + 470 * v ** 2.2 + (BT - .5) * 16; im = L.put(im, NS[0], m)      # 포구 속 어둠이 화면을 덮는다
    return im

# ---------------- 글자(고정층) ----------------
def card(h, t, no, t0, small, large, c=INK, t1=None):
    px._NUM["34,326"] = no; k = pop(t, t0); d = px.sign(h, [34, 104 + k, 326, 188 + k], None); px.text(d, (190, 114 + k), small, INK, FB22, "mt"); on = t1 is None or t >= t1; k2 = pop(t, t1) if t1 is not None and on else 0; px.text(d, (180, 150 + k + k2), large if on else "?", c if on else L.RED, FB22, "mt")
at = lambda n, i, t, k: ep.at(t, *A(K0(n, i))[k])
def chip(h, t, t0, s, x=22, y=462): px.tag(h, (x, y + int(8 * (1 - out_cubic(seg(t, t0, t0 + .2))))), s)
def big(h, x, y, s, c, sc=2): L.title(h, int(x), int(y), s, c, sc)
def o1(h, t):
    i = fr(t, 0, 60); card(h, t, 1, -1, "90 · 105 · 120", "전차의 이 숫자는?", L.RED)
    for j, (s, x, y) in enumerate((("90", 68, 206), ("120", 278, 206), ("105", 180, 408))):
        t0 = TF[(0, 2, 1)[j]]; f = t - t0
        if f >= 0: k = 3 if f < .10 else 2; big(h, x, y - (8 if k == 3 else 0) + 2 * math.sin(t * 5 + j), s, CREAM[2] if f < .14 else GOLD[1], k)
def o2(h, t):
    u = t - T2; i = fr(t, T2, 60); card(h, t, 2, T2 + .1, "미국에서 들어온 M48", "1966년", L.RED)
    if .7 < u < 2.3: tag(h, at("b", i, t, "tur"), (24, 440), "둥근 포탑의 M48")
    if u > 2.4: chip(h, t, T2 + 2.4, "90과 105는 무슨 숫자?")
def o3(h, t):
    u = t - T3; i = fr(t, T3, 68); card(h, t, 3, T3 + .1, "전차포의 굵기", "90mm → 105mm", L.RED, TC)
    if u > .5: tag(h, at("c", i, t, "m3"), (22, 206), "90mm 포")
    if t > TC + .15: tag(h, at("c", i, t, "m5"), (22, 452), "105mm 포")
def o4(h, t):
    u = t - T4; i = fr(t, T4, 68); card(h, t, 4, T4 + .1, "K1 전차", "한국 + 미국", INK)
    if .5 < u: tag(h, at("dp", i, t, "list"), (20, 206), "한국: 이런 전차를")
    if 1.3 < u: tag(h, at("dp", i, t, "bp"), (196, 236), "미국 회사: 설계")
def o5(h, t):
    u = t - T5; i = fr(t, T5, 60); card(h, t, 5, T5 + .1, "K1의 옛 별명", "88전차?", L.RED)
    if .9 < u < 3.0: tag(h, at("e", i, t, "muz"), (22, 214), "포는 105mm")
    if u > 2.3: x, y = at("e", i, t, "top"); big(h, clamp(x, 60, 270), clamp(y - 60, 200, 330) + 3 * math.sin(t * 7), "?", GOLD[1], 3)
def o6(h, t):
    u = t - T6; i = fr(t, T6, 60); card(h, t, 6, T6 + .1, "88 = 서울올림픽", "1988년", L.RED, T6 + .54)
    if .9 < u < 2.2: tag(h, at("f", i, t, "k"), (24, 452), "88전차 = K1")
    if u > 2.35: chip(h, t, T6 + 2.35, "그럼 120은?")
def o7(h, t):
    u = t - T7; i = fr(t, T7, 60); card(h, t, 7, T7 + .1, "K1 → K1A1", "105 → 120mm", L.RED, TG)
    if u > .9: tag(h, at("g", i, t, "b0"), (206, 206), "105mm")
    if t > TG + .15: tag(h, at("g", i, t, "b1"), (22, 420), "120mm, 더 굵다")
    if u > 2.35: chip(h, t, T7 + 2.35, "전차 속이 궁금하면 프로필에")
def o8(h, t):
    u = t - T8; i = fr(t, T8, 60); card(h, t, 8, T8 + .1, "K2, 군에 들어온 해", "2014년", L.RED, T8 + 1.68)
    if u > 2.0: tag(h, at("h", i, t, "muz"), (22, 452), "포는 120mm")
NM5 = ("M48 · 90mm", "M48 · 105mm", "K1 · 105mm", "K1A1 · 120mm", "K2 · 120mm")
def o9(h, t):
    u = t - T9; i = fr(t, T9, 60); a = A(K0("i", i)); x4 = [ep.at(t, *a[f"t{q}"])[0] for q in range(5)]; q = min(range(5), key=lambda k: abs(x4[k] - 180)); card(h, t, 9, T9 + .1, "M48 → K2", NM5[q], L.RED if q % 2 else INK)
P1 = lambda t, ts, k=.05: sum(k * math.exp(-(t - a) * 9) for a in ts if t >= a)                      # 충격 순간 살짝 당겼다 놓기
ep.scenes = [(0, s1, lambda t: (180, 350, 1.02 + .05 * seg(t, 0, T2) + P1(t, TF + (TS,), .06)), o1), (T2, s2, lambda t: (190, 360, z(t, T2, T3, 1.08, 1.0) + .04 * seg(t, T2 + 1, T3)), o2),
             (T3, s3, lambda t: (178, 360, 1.0 + .12 * ease_(seg(t, TC, T4)) + P1(t, (TC,))), o3), (T4, s4, lambda t: (180, 370, z(t, T4, T5, 1.0, 1.07)), o4),
             (T5, s5, lambda t: (180, 380, z(t, T5, T6, 1.0, 1.05) + P1(t, (T5 + .32, T5 + 2.12))), o5), (T6, s6, lambda t: (180, 340, z(t, T6, T7, 1.06, 1.0) + P1(t, (T6 + .54,))), o6),
             (T7, s7, lambda t: (150, 330, 1.0 + .16 * ease_(seg(t, TG + .1, T8)) + P1(t, (TG,))), o7), (T8, s8, lambda t: (178, 360, 1.0 + .05 * seg(t, T8, T9) + P1(t, (T8 + .64, T8 + 1.16, T8 + 1.68), .04)), o8), (T9, s9, lambda t: (180, 350, 1.0), o9)]
ep.shakes = [(TF[0], 2), (TF[1], 2), (TF[2], 3), (TS, 3), (T2 + 2.0, 1), (TC, 2), (T5 + .32, 3), (T5 + 2.12, 2), (T5 + 2.74, 2), (T6 + .54, 2), (TG, 2), (T8 + .64, 1), (T8 + 1.16, 2), (T8 + 1.68, 2)]
SFX = [(0, "whoosh_soft"), (TF[0], "boom"), (TF[1], "boom"), (TF[2], "boom"), (1.6, "whoosh_soft"), (2.2, "tick"), (TS, "boom"), (3.3, "whoosh_soft"), (T2, "launch_roar"), (T2 + .1, "pop_low"), (T2 + .9, "clank"), (T2 + 1.7, "clank"), (T2 + 2.4, "blip_soft"), (T2 + 3.2, "whoosh_soft"), (T3, "whoosh_soft"), (T3 + .1, "clank"), (T3 + .55, "whoosh_rise"), (TC, "hit_crunch"), (TC + .1, "clank"), (TC + .8, "pop_8bit"), (TC + 1.6, "buzz_down"), (T3 + 4.0, "tick")]
SFX += [(T4, "whoosh_soft"), (T4 + .25, "tick"), (T4 + .53, "tick"), (T4 + .81, "tick"), (T4 + 1.09, "tick"), (T4 + 1.3, "blip"), (T4 + 2.05, "whoosh_rise"), (T4 + 3.0, "jingle_up"), (T4 + 3.9, "blip_soft"), (T5, "whoosh_rise"), (T5 + .32, "boom"), (T5 + 1.35, "whoosh_soft"), (T5 + 2.12, "clank"), (T5 + 2.2, "buzz_down"), (T5 + 2.74, "hit_crunch"), (T5 + 3.4, "blip"), (T6, "whoosh_rise"), (T6 + .54, "coin_get")] + [(T6 + q[0], "zap" if k % 2 else "pop_8bit") for k, q in enumerate(BURST) if k] + [(T6 + .8, "jingle_up"), (T6 + 2.35, "blip_soft")]
SFX += [(T7, "whoosh_soft"), (T7 + .1, "clank"), (T7 + .8, "whoosh_rise"), (TG, "hit_crunch"), (TG + .1, "clank"), (T7 + 2.35, "coin_get"), (T7 + 3.1, "tick"), (T7 + 3.6, "blip_soft"), (T8, "whoosh_soft"), (T8 + .3, "whoosh_rise"), (T8 + .64, "clank"), (T8 + 1.16, "clank"), (T8 + 1.68, "hit_crunch"), (T8 + 2.1, "launch_roar"), (T8 + 3.0, "jingle_up"), (T9, "whoosh_soft")] + [(T9 + .55 + .6 * q, "tick" if q % 2 else "pop_low") for q in range(4)] + [(T9 + 2.9, "whoosh_rise"), (T9 + 3.7, "buzz_down")]
SFX.sort()
def frame(t):
    out = ep.frame(t); return px.dissolve(out, ep.frame(0), seg(t, T - .10, T)) if t > T - .10 else out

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
