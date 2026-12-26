"""MD151 심폐소생술(군대 공감 원리, 픽셀 v3, 37.5초, 맑은 낮 톤). 3D = mil/assets_px_cpr.py → out/MD151/px3. 2025년 한국 심폐소생술 가이드라인(어른) 기준, 몸속은 개략.
흐름: 걷던 사람이 털썩 → 가슴속으로 들어가 심장이 멎고 뇌로 가는 길이 어두워짐 → 반응 없음, 119, 숨 확인 → 누르기 → 힘 끝까지 풀기 → 심장이 다시 참 → 2분 교대 → 모두 손 떼고 충격, 바로 누르기 → 승강장 → 멈추면 다시 어두워짐 → 첫 장면
생명이 걸린 내용: 자세·순서를 바꾸지 말 것. 119 장면과 충격 장면에는 궁금증·프로필 칩을 넣지 않는다. 사용은 mil/px_template.py와 같다"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px
import px_tone; px_tone.day()
from px_kit3 import *
import px_ppl as PP, px_names_mat as NMT; NMT.setup()
px.SAFE = True
ID = os.path.basename(__file__)[3:-3].upper(); D = f"out/{ID}/px3"; T = 37.5; BGM = "lab"
ep = Ep(ID, T, D, colors=56); A = ep.anc
T2, T3, T4, T5, T6, T7, T8, T9 = 4.0, 8.5, 13.0, 17.0, 21.5, 25.5, 30.0, 34.0; F = 15; TX = 1.95; TS = T7 + 1.6; T9S = 34 + 32 / 15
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
RED3 = ((120, 24, 30), (226, 52, 44), (255, 150, 112)); BLU3 = ((24, 48, 104), (62, 122, 214), (150, 200, 255)); DK = ((46, 26, 40), (74, 42, 54)); ZAP = ((255, 206, 84), (255, 246, 200)); PUFF = ((150, 160, 168), (204, 210, 208), (244, 242, 230)); px_tone.KEEP.update(RED3 + BLU3 + DK + ZAP + PUFF)
CY = 8; ph = lambda t, t0: ((t - t0) * F % CY) / CY                     # 누르는 박자: 15장/초 ÷ 8장 = 1분에 112번
sl = lambda u: (lambda f: ease_(f / .30) if f < .30 else 1 if f < .38 else 1 - ease_((f - .38) / .34) if f < .72 else 0)((u * F / 30) % 1)

# ---------------- 장면 그림 ----------------
def route(P, n=70):
    P = [np.array(p, float) for p in P]; Q = [P[0]]
    for a, b in zip(P, P[1:]): Q.append((a + b) / 2); Q.append(b)
    Q = np.array(Q); d = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; s = np.linspace(0, d[-1], n); return np.c_[np.interp(s, d, Q[:, 0]), np.interp(s, d, Q[:, 1])], d[-1]
def vessel(im, P, lit, off, C=RED3, w=9, gap=26, dots=True, r=5):
    """피가 지나는 길: 앞에서부터 lit(0~1)만큼 밝고, 알갱이가 off(점)만큼 흐른다"""
    R, ln = route(P); d = ImageDraw.Draw(im); q = [tuple(p) for p in R]; d.line(q, fill=INK, width=w + 5, joint="curve"); d.line(q, fill=DK[1], width=w, joint="curve"); d.line([(x, y - 2) for x, y in q], fill=DK[0], width=2); k = int(lit * (len(q) - 1))
    if k > 1: d.line(q[:k + 1], fill=C[1], width=w, joint="curve"); d.line([(x, y - 2) for x, y in q[:k + 1]], fill=C[2], width=2)
    if dots:
        for s in np.arange(off % gap, ln * max(lit, 0), gap): x, y = R[min(len(R) - 1, int(s / ln * (len(R) - 1)))]; d.ellipse([x - r - 2, y - r - 2, x + r + 2, y + r + 2], fill=INK); d.ellipse([x - r, y - r, x + r, y + r], fill=C[1]); d.ellipse([x - r + 1, y - r + 1, x + 1, y + 1], fill=C[2])
    return im
def brain(im, a, on, k=1.0):
    """피가 닿으면 뇌가 밝고, 끊기면 어두워진다"""
    x, y = a["br"]; bx, by = a["a7"]; s = abs(a["a0"][0] - x) / 135; rx, ry = 38 * s, 36 * s; e = ((XS - x) / rx) ** 2 + ((YS - y) / ry) ** 2 < 1
    if on < 1: im = L.put(im, DK[0], e & (BT < .62 * (1 - on)))
    if on > .5:
        d = ImageDraw.Draw(im)
        for j in range(8): an = j * math.pi / 4 + .2; r0 = 1.22 + .10 * k; d.line([x + math.cos(an) * rx * r0, y + math.sin(an) * ry * r0, x + math.cos(an) * rx * (r0 + .16), y + math.sin(an) * ry * (r0 + .16)], fill=GOLD[1], width=3)
    return im
AR = lambda a: [a[f"a{k}"] for k in range(1, 8)]; VE = lambda a: [a[f"v{k}"] for k in range(5)]
def inner(q, t, lit, off, bl=1.0, voff=None):
    im, a = ground(None, q, t); 
    im = vessel(im, VE(a), 1, voff or 0, BLU3, w=7, dots=voff is not None, r=4); im = vessel(im, AR(a), lit, off); return brain(im, a, bl, math.sin(t * 11)), a
def ground(n, q, t, wind=6):
    q = q if n is None else K0(n, q); a = A(q); hz = int(max(20, min(600, a["hz"][1]))) if "hz" in a else 330; im = base(hz, int(t * wind)).copy(); s = PP.seq(D, q, None, hz); im.paste(s, (0, 0), s); return im, a
def thud(im, x, y, v, w=60):
    if 0 < v < .8: k = 1 - seg(v, .3, .8); im = L.smoke(im, [(x + s_ * (w + 70 * out_cubic(min(1, v * 1.7)) + 13 * j), y + 3 * math.sin(j * 2), (12 - 2.2 * j) * k) for s_ in (-1, 1) for j in range(4)], 7, PUFF, .9, 12, 0) if k > .12 else im
    return im
def s1(t):
    v = seg(t, TX, TX + .5); im = None
    if v < 1:
        im, a = ground("a", fr(t, 0, 40), t); x, y = a["ch"]; im = thud(im, x + 10, y + 26, t - 1.02); im = air(im, t, 24, -26)
        if .98 < t < 1.25: im = L.streaks(im, x, y, -90, 95, 26, 40 + 200 * (t - .98), 70 + 420 * (t - .98), 5, (CREAM[2], K[5]))
    if v > 0:
        i = fr(t, TX, 36); lit = 1 - seg(t, 3.0, 3.75); go = min(t, 3.55) - TX; j, b = inner(K0("xa", i), t, 1, 60 * go * (1 - .5 * seg(go, .6, 1.6)), lit)
        if lit < 1: R, _ = route(AR(b)); n = int((1 - lit) * (len(R) - 1)); d = ImageDraw.Draw(j); q = [tuple(p) for p in R[:n + 1]]; len(q) > 1 and (d.line(q, fill=INK, width=14, joint="curve"), d.line(q, fill=DK[1], width=9, joint="curve"), d.line([(x, y - 2) for x, y in q], fill=DK[0], width=2))
        for tb in (TX + .25, TX + .95, TX + 1.55):
            f = t - tb
            if 0 <= f < .35: x, y = b["ht"]; r = 24 + 90 * f; ImageDraw.Draw(j).ellipse([x - r, y - r, x + r, y + r], outline=RED3[2], width=3)
        j = air(j, t, 18, -14)
        if im is None: return j
        x, y = a["ch"]; r = 6 + 560 * v ** 1.8; e = np.hypot(XS - x, YS - y) + (BT - .5) * 6; o = np.array(im); m = e < r; o[m] = np.asarray(j)[m]; o[(e >= r) & (e < r + 6)] = CREAM[2]; o[(e >= r + 6) & (e < r + 9)] = INK; return Image.fromarray(o)
    return im
def s2(t):
    u = t - T2; im, a = ground("b", fr(t, T2, 68), t)
    if u < 1.35:
        x, y = a["sh"]; k = (u * 9 / math.pi) % 1; r = 14 + 26 * k; d = ImageDraw.Draw(im); [d.arc([x - r - 6, y - r - 8, x + r - 6, y + r - 8], a0, a0 + 40, fill=GOLD[1], width=3) for a0 in (200, 250, 300)]
    if 1.7 < u: x, y = a["cl"]; d = ImageDraw.Draw(im); [d.arc([x - r - 4, y - r, x + r - 4, y + r], 150, 230, fill=GOLD[1] if (int(u * 6) + j) % 3 else CREAM[2], width=3) for j, r in enumerate((14, 22, 30))]
    return air(im, t, 22, -18)
def s3(t):
    u = t - T3; i = int(u * F + 1e-6)
    if i < 29: im, a = ground("c", i, t); return air(im, t, 22, -18)
    w = u - 29 / F; n = w * F / CY; lit = min(1, .25 + .75 * seg(w, 0, 1.0)); im, a = inner(K0("xc", i % CY), t, lit, 34 * (int(n) + ease_(min(1, (n % 1) * 1.7))), lit); return air(im, t, 18, -14)
def s4(t):
    u = t - T4; im, a = ground("d", int(u * F + 1e-6) % 30, t); (x0, y0), (x1, y1) = a["l0"], a["l1"]; d = ImageDraw.Draw(im); n = 13; up = (u * F / 30) % 1
    for k in range(n):
        p, q = k / n, (k + .55) / n; A0, B0 = (x0 + (x1 - x0) * p, y0 + (y1 - y0) * p), (x0 + (x1 - x0) * q, y0 + (y1 - y0) * q); d.line([A0, B0], fill=INK, width=6); d.line([A0, B0], fill=GOLD[1] if up > .70 or up < .06 else CREAM[2], width=3)
    x, y = x0 - 2 + .84 * (x1 - x0), a["top"][1]
    if .38 < up < .80:                                                                            # 풀릴 때 위로 가는 화살표
        for s_ in (-1, 1): ax, ay = a["top"][0] + s_ * 52, a["top0"][1] - 8 - 26 * ease_(seg(up, .38, .72)); P_ = [(ax, ay - 20), (ax + 13, ay - 4), (ax + 5, ay - 4), (ax + 5, ay + 14), (ax - 5, ay + 14), (ax - 5, ay - 4), (ax - 13, ay - 4)]; d.polygon(P_, fill=GOLD[1]); d.line(P_ + P_[:1], fill=INK, width=2)
    return air(im, t, 22, -18)
def s5(t):
    u = t - T5; c = u * F / 30; f = c % 1; n = int(c); dn = ease_(min(1, f / .30)); rf = ease_(seg(f, .38, .72)); im, a = inner(K0("e", int(u * F + 1e-6) % 30), t, 1, 52 * (n + dn) + 10 * u, 1, 52 * (n + rf) + 8 * u); x, y = a["ht"]
    if .38 < f < .85: k = seg(f, .38, .85); d = ImageDraw.Draw(im); [d.line([x + math.cos(q) * r0, y + math.sin(q) * r0 * .8, x + math.cos(q) * (r0 + 12), y + math.sin(q) * (r0 + 12) * .8], fill=GOLD[1], width=3) for q in np.arange(0, 6.28, .628) for r0 in (54 + 16 * k,)]
    return air(im, t, 18, -14)
def s6(t):
    u = t - T6; im, a = ground("f", fr(t, T6, 60), t); d = ImageDraw.Draw(im)
    if u < 2.4:                                                                                   # 지친 땀방울
        x, y = a["ha"]
        for k in range(5): g = (u * 1.3 + k * .21) % 1; s_ = (-1, 1)[k % 2]; px_, py_ = x + s_ * (34 + 20 * g), y - 22 - 16 * math.sin(3.1 * g) + 26 * g * g; d.ellipse([px_ - 4, py_ - 5, px_ + 4, py_ + 5], fill=INK); d.ellipse([px_ - 2, py_ - 3, px_ + 2, py_ + 3], fill=BLU3[2])
    if u > 1.78: return air(im, t, 22, -18)
    cx, cy, R_ = 300, int(236 - 90 * seg(u, 1.6, 1.78) ** 2), 27; k = ease_(seg(u, .1, 1.5)); d.ellipse([cx - R_ - 5, cy - R_ - 5, cx + R_ + 5, cy + R_ + 5], fill=INK); d.rectangle([cx - 5, cy - R_ - 12, cx + 5, cy - R_ - 3], fill=INK); d.ellipse([cx - R_ - 2, cy - R_ - 2, cx + R_ + 2, cy + R_ + 2], fill=GOLD[1]); d.ellipse([cx - R_ + 2, cy - R_ + 2, cx + R_ - 2, cy + R_ - 2], fill=CREAM[2]); d.pieslice([cx - R_ + 5, cy - R_ + 5, cx + R_ - 5, cy + R_ - 5], -90, -90 + 360 * k, fill=RED3[1]) if k > .01 else None; an = math.radians(-90 + 720 * k); d.line([cx, cy, cx + math.cos(an) * 20, cy + math.sin(an) * 20], fill=INK, width=4); d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=INK)
    if 1.5 < u < 1.62: im = L.streaks(im, cx, cy, -90, 180, 20, 34 + 60 * (u - 1.5), 46 + 140 * (u - 1.5), 5, (CREAM[2], K[5]))
    return air(im, t, 22, -18)
def s7(t):
    u = t - T7; im, a = ground("g", fr(t, T7, 68), t); f = t - TS; (x0, y0), (x1, y1) = a["pr"], a["pl"]; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; d = ImageDraw.Draw(im)
    if .55 < u < 1.6:                                                                             # 다가오지 말라는 테두리(아무도 닿지 않은 거리)
        r = 78 + 3 * math.sin(u * 12); [d.arc([cx - r, cy + 14 - r * .72, cx + r, cy + 14 + r * .72], q + u * 60, q + 18 + u * 60, fill=c, width=w) for q in range(0, 360, 36) for c, w in ((INK, 6), (GOLD[1], 3))]
    if 0 <= f < .34:
        rn = random.Random(int(f * 30)); im = L.streaks(im, cx, cy, -90, 180, 26, 36 + 150 * f, 74 + 420 * f, 6, ZAP + (CREAM[2],)); d = ImageDraw.Draw(im)
        for _ in range(3): P_ = [(x0 + (x1 - x0) * k / 6 + rn.uniform(-5, 5) * (0 < k < 6), y0 + (y1 - y0) * k / 6 + rn.uniform(-13, 13) * (0 < k < 6)) for k in range(7)]; d.line(P_, fill=INK, width=9); d.line(P_, fill=ZAP[0], width=5); d.line(P_, fill=ZAP[1], width=2)
    return air(im, t, 22, -18)
def s8(t):
    im, a = ground("h", fr(t, T8, 60), t); return air(im, t, 24, -30)
def s9(t):
    u = t - T9; stop = t >= T9S; i = int(u * F + 1e-6) % CY if not stop else 0; n = min(u, T9S - T9) * F / CY; lit = min(1, .3 + .7 * seg(u, 0, .7)); on = lit * (1 - seg(t, T9S + .1, T - .25)); im, a = inner(K0("xc", i), t, lit, 34 * (int(n) + ease_(min(1, (n % 1) * 1.7))), on)
    if stop: R, _ = route(AR(a)); k = int(seg(t, T9S, T - .35) * (len(R) - 1)); q = [tuple(p) for p in R[:k + 1]]; d = ImageDraw.Draw(im); len(q) > 1 and (d.line(q, fill=INK, width=14, joint="curve"), d.line(q, fill=DK[1], width=9, joint="curve"), d.line([(x, y - 2) for x, y in q], fill=DK[0], width=2))
    return air(im, t, 18, -14)

# ---------------- 글자(고정층) ----------------
def card(h, t, no, t0, small, large, c=INK, t1=None):
    px._NUM["34,326"] = no; k = pop(t, t0); d = px.sign(h, [34, 104 + k, 326, 188 + k], None); px.text(d, (190, 114 + k), small, INK, FB22, "mt"); on = t1 is None or t >= t1; k2 = pop(t, t1) if t1 is not None and on else 0; px.text(d, (180, 150 + k + k2), large if on else "?", c if on else L.RED, FB22, "mt")
at = lambda n, i, t, k: ep.at(t, *A(K0(n, i))[k])
def chip(h, t, t0, s, x=22, y=462): px.tag(h, (x, y + int(8 * (1 - out_cubic(seg(t, t0, t0 + .2))))), s)
def big(h, x, y, s, c, sc=2): L.title(h, int(x), int(y), s, c, sc)
def o1(h, t):
    card(h, t, 1, -1, "심장이 멈추면", "뇌로 가는 피?", L.RED)
    if t > TX + .6: a = A(K0("xa", fr(t, TX, 36))); tag(h, ep.at(t, *a["ht"]), (196, 452), "심장"); tag(h, ep.at(t, *a["br"]), (22, 214), "뇌")
def o2(h, t):
    u = t - T2; i = fr(t, T2, 68); card(h, t, 2, T2 + .1, "반응이 없으면", "119 → 숨 확인", L.RED)
    if .15 < u < 1.3: tag(h, at("b", i, t, "sh"), (22, 452), "1 반응 확인")
    if 1.5 < u < 2.75: px.tag(h, (22, 214), "2 119 신고")
    if u > 2.9: tag(h, at("b", i, t, "ch"), (22, 452), "3 숨 확인")
def o3(h, t):
    u = t - T3; i = int(u * F + 1e-6); card(h, t, 3, T3 + .1, "어른 가슴 누르기", "1분 100~120번", L.RED)
    if .3 < u < 1.8: tag(h, at("c", min(i, 29), t, "ch"), (22, 452), "가슴 한가운데")
    if 2.05 < u < 2.9: tag(h, ep.at(t, *A(K0("xc", i % CY))["top"]), (196, 452), "약 5cm")
    if u > 2.95: chip(h, t, T3 + 2.95, "누른 다음엔 무엇을 할까?")
def o4(h, t):
    u = t - T4; i = int(u * F + 1e-6) % 30; card(h, t, 4, T4 + .1, "누른 다음엔", "힘 풀기?", L.RED)
    if u > .8: tag(h, at("d", i, t, "hn"), (22, 214), "손은 댄 채")
    if u > 1.3: tag(h, at("d", i, t, "l1"), (190, 452), "끝까지 올라온다")
def o5(h, t):
    u = t - T5; i = int(u * F + 1e-6) % 30; card(h, t, 5, T5 + .1, "힘을 풀면 심장에", "피가 다시 찬다", L.RED)
    if .3 < u < 2.9: tag(h, ep.at(t, *A(K0("e", i))["ht"]), (22, 452), "심장(개략)")
    if u > 3.0: chip(h, t, T5 + 3.0, "혼자 계속 누를 수 있을까?")
def o6(h, t):
    u = t - T6; i = fr(t, T6, 60); card(h, t, 6, T6 + .1, "누르는 사람 교대", "2분마다", L.RED, T6 + 1.5)
    if .4 < u < 1.5: tag(h, at("f", i, t, "ch"), (22, 456), "점점 얕아진다")
    if u > 2.0: px.tag(h, (22, 456), "바로 이어서")
def o7(h, t):
    u = t - T7; i = fr(t, T7, 68); card(h, t, 7, T7 + .1, "자동심장충격기", "충격 → 누르기", L.RED)
    if .3 < u < 2.0: px.tag(h, (22, 456), "모두 손 떼기")
    if u > 2.4: tag(h, at("g", i, t, "ch"), (22, 456), "바로 다시 누르기")
def o8(h, t):
    u = t - T8; i = fr(t, T8, 60); card(h, t, 8, T8 + .1, "쓰러진 시민을", "실제로 살렸다", L.RED)
    if u > 2.35: chip(h, t, T8 + 2.35, "더 신기한 원리는 프로필에")
def o9(h, t):
    card(h, t, 9, T9 + .1, "누르는 손이", "심장 대신", L.RED)
    if .4 < t - T9: tag(h, ep.at(t, *A(K0("xc", 0))["br"]), (22, 214), "뇌")
P1 = lambda t, ts, k=.05: sum(k * math.exp(-(t - a) * 9) for a in ts if t >= a)
beat = lambda t, t0, k=.012: k * (.5 - .5 * math.cos(6.28318 * ph(t, t0)))                               # 누를 때마다 살짝 다가간다
ep.scenes = [(0, s1, lambda t: (180, 360, 1.0 + .04 * seg(t, 0, T2) + P1(t, (1.02,), .06)), o1), (T2, s2, lambda t: (170, 370, z(t, T2, T3, 1.0, 1.05)), o2),
             (T3, s3, lambda t: (180, 420, 1.0 + .04 * seg(t, T3, T4) + beat(t, T3)), o3), (T4, s4, lambda t: (180, 400, z(t, T4, T5, 1.0, 1.04)), o4),
             (T5, s5, lambda t: (180, 400, z(t, T5, T6, 1.0, 1.10)), o5), (T6, s6, lambda t: (180, 360, z(t, T6, T7, 1.0, 1.06)), o6),
             (T7, s7, lambda t: (180, 360, 1.0 + .05 * seg(t, T7, T8) + P1(t, (TS,), .06)), o7), (T8, s8, lambda t: (190, 360, z(t, T8, T9, 1.0, 1.07)), o8),
             (T9, s9, lambda t: (110, 390, 1.0 + .06 * seg(t, T9, T9S) + .30 * ease_(seg(t, T9S, T)) + beat(t, T9) * (t < T9S)), o9)]
ep.shakes = [(1.02, 3), (T6 + 1.5, 1), (TS, 3)]
PR = lambda t0, a, b, s="pop_low": [(t0 + (k + .5) * CY / F, s) for k in range(40) if a <= t0 + (k + .5) * CY / F < b]      # 누르는 순간마다
SFX = [(0, "whoosh_soft"), (.42, "whoosh_rise"), (1.02, "boom"), (1.35, "whoosh_soft"), (TX, "whoosh_rise"), (TX + .25, "pop_low"), (TX + .95, "pop_low"), (TX + 1.55, "pop_low"), (3.2, "buzz_down")]
SFX += [(T2, "whoosh_soft"), (T2 + .2, "tick"), (T2 + .55, "tick"), (T2 + .9, "tick"), (T2 + 1.5, "blip"), (T2 + 1.9, "blip_soft"), (T2 + 2.3, "blip_soft"), (T2 + 2.9, "whoosh_soft"), (T2 + 3.5, "tick"), (T2 + 4.1, "tick"), (T3, "whoosh_rise"), (T3 + 1.9, "whoosh_rise"), (T3 + 2.95, "blip_soft")] + PR(T3, T3, T4)
SFX += [(T4, "whoosh_soft")] + [q for c in (0, 2) for q in ((T4 + c + .35, "pop_low"), (T4 + c + .8, "whoosh_rise"), (T4 + c + 1.42, "coin_get"))] + [(T5, "whoosh_soft")] + [q for c in (0, 2) for q in ((T5 + c + .35, "pop_low"), (T5 + c + .85, "whoosh_rise"), (T5 + c + 1.4, "pop_8bit"))] + [(T5 + 3.0, "blip_soft"), (T5 + 4.2, "pop_low")]
SFX += [(T6, "whoosh_soft")] + PR(T6, T6, T6 + 1.5) + [(T6 + 1.5, "jingle_up"), (T6 + 1.62, "whoosh_soft")] + PR(T6 + 28 / F, T6 + 28 / F, T7) + [(T7, "whoosh_soft"), (T7 + .3, "blip"), (T7 + .7, "tick"), (T7 + 1.0, "tick"), (T7 + 1.3, "tick"), (TS, "zap"), (TS + .02, "boom"), (T7 + 2.05, "whoosh_soft")] + PR(T7 + 35 / F, T7 + 35 / F, T8)
SFX += [(T8, "whoosh_rise"), (T8 + .15, "tick"), (T8 + .4, "tick"), (T8 + .65, "tick"), (T8 + .85, "pop_low")] + PR(T8 + 17 / F, T8 + 17 / F, T8 + 3.1) + [(T8 + 2.0, "whoosh_soft"), (T8 + 2.35, "blip_soft"), (T8 + 3.2, "whoosh_soft")] + PR(T8 + 52 / F, T8 + 52 / F, T9) + [(T9, "whoosh_rise")] + PR(T9, T9, T9S) + [(T9S + .1, "buzz_down"), (T9S + .75, "whoosh_soft")]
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
