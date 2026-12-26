"""MD156 위장크림 바르는 법(군대 공감 원리, 픽셀 v3, 36초, 맑은 낮 톤). 3D = mil/assets_px_cream.py → out/MD156/px3. 스틱 크기·얼굴은 개략, 상표·부대 표지 없음.
흐름: 스틱이 날아와 손에 착 → 눈 주위에 연한 색 → 뚜껑이 양쪽으로 열려 두 색 → 이마·코·광대·턱 진하게 → 눈 주위·턱 밑 연하게 "왜?" → 맨얼굴이 번쩍 → 위에서 비친 빛에 튀어나온 곳만 밝다 → 반만 칠해 비교, 다 칠하면 납작 → 덤불 속 전/후 → 거울, 스틱이 다시 날아온다(첫 장면)
사용은 mil/px_template.py와 같다"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px
import px_tone; px_tone.day()
from px_kit3 import *
import px_ppl as PP, px_cream_mat as CM; CM.setup()
px.SAFE = True
ID = os.path.basename(__file__)[3:-3].upper(); D = f"out/{ID}/px3"; T = 36.0; BGM = "march"
ep = Ep(ID, T, D, colors=60); A = ep.anc
T2, T3, T4, T5, T6, T7, T8, T9 = 3.5, 8.0, 12.0, 16.5, 21.0, 25.5, 29.5, 33.0; TJ = T - 1.0; F = 15
@lru_cache(None)
def have(n, i):
    if "--look" not in sys.argv or os.path.exists(f"{D}/{n}{i:03d}_anchors.json"): return i
    r = [int(f[len(n):len(n) + 3]) for f in os.listdir(D) if f.startswith(n) and f.endswith("_anchors.json") and f[len(n):len(n) + 3].isdigit()]; return min(r, key=lambda k: abs(k - i)) if r else i
K0 = lambda n, i: f"{n}{have(n, i):03d}"
z = lambda t, a, b, z0, z1: z0 + (z1 - z0) * (.55 * out_cubic(seg(t, a, a + .9)) + .45 * seg(t, a, b))
fr = lambda t, t0, n, fps=F: max(0, min(n - 1, int((t - t0) * fps + 1e-6)))
ease_ = lambda q: q * q * (3 - 2 * q)
@lru_cache(24)
def base(hz, dr): im = px_tone.sky(max(60, hz + 4), 5, drift=dr); return L.ridge(im, hz, 40, 15, (K[1], K[2], K[3])).copy()
def lay(n, i, t):
    q = K0(n, i); hz = int(max(60, min(600, A(q)["hz"][1]))); im = base(hz, int(t * 5)).copy(); s = PP.seq(D, q, None, hz); im.paste(s, (0, 0), s); return im, A(q)
def air(im, t, n=16): return L.dust(im, t, n, 5, 200, 620, -14, (CREAM[2], GOLD[1], CREAM[1]))
def spark(im, x, y, r, rot=0.0, c=CREAM[2]):
    """네 갈래 반짝 별(외곽선 + 두 색)"""
    if r < 2: return im
    d = ImageDraw.Draw(im)
    for R, q, col in ((r + 3, .30, INK), (r, .24, GOLD[1]), (r * .72, .22, c)):
        d.polygon([(x + R * (1 if k % 2 == 0 else q) * math.cos(rot + k * math.pi / 4), y + R * (1 if k % 2 == 0 else q) * math.sin(rot + k * math.pi / 4)) for k in range(8)], fill=col)
    return im
def beam(im, p, q, t, n=5, w=3, c=(GOLD[1], CREAM[2]), sp=1.6):
    """p → q로 흐르는 빛줄기(끊어진 토막이 계속 흐른다)"""
    d = ImageDraw.Draw(im)
    for k in range(n):
        u = (t * sp + k / n) % 1; v = min(1, u + .55 / n); a, b = [(p[0] + (q[0] - p[0]) * e, p[1] + (q[1] - p[1]) * e) for e in (u, v)]; d.line([a, b], fill=INK, width=w + 2); d.line([a, b], fill=c[k % 2], width=w)
    return im
RAMPS = {n: np.array(CM.NM[n][1], np.uint8) for n in ("fsk", "crd", "crl")}
@lru_cache(8)
def relit(q, k100, mg=100):
    """빛 장면 전용: 3D 명암 위에 '들어간 곳은 그늘, 나온 곳은 빛'을 또렷하게 얹고 3단으로 끊는다. k=위에서 비친 정도, mg=칠한 두 색이 빛 아래서 한 밝기로 모인 정도(끝까지 붓 얼룩은 조금 남긴다)"""
    k = k100 / 100; a = A(q); hz = int(max(60, min(600, a["hz"][1]))); im, cls, s = PP.t3(D, q, hz); o = np.array(im); v = s.astype(np.float32).copy(); bl = lambda c, rx, ry, p=1.0: np.clip(1 - ((XS - c[0]) / rx) ** 2 - ((YS - c[1]) / ry) ** 2, 0, 1) ** p
    for n in ("eyL", "eyR"): v -= .62 * k * bl((a[n][0], a[n][1] + 2), 47, 33, .5)
    ch, no = a["chin"], a["nose"]; v -= .55 * k * np.clip((YS - ch[1] - 7) / 12, 0, 1); v -= .45 * k * bl((no[0], no[1] + 23), 26, 8, .5)
    for n, rx, ry in (("fore", 86, 30), ("chL", 34, 22), ("chR", 36, 22), ("chin", 36, 14), ("nose", 24, 18)): v += .42 * k * bl(a[n], rx, ry, .5)
    v += (BT - .5) * .05 + (L.fbm(XS / 13, YS / 9, 21, 3) - .5) * .34 * k; nz = L.fbm(XS / 8, YS / 6, 33, 3); on = nz < .28 + .36 * mg / 100 if mg else np.zeros_like(nz, bool)
    for n, lo, hi in (("fsk", .50, .84), ("crd", .10, .46), ("crl", .86, 1.12)):
        m = (cls == n) & (o[..., 3] > 0) & ~(o[..., :3] == INK).all(-1); r = RAMPS[n]; edge = (o[..., :3] == r[0]).all(-1) & (s > .5); m &= ~edge; st = (v > lo).astype(int) + (v > hi) if n == "fsk" else np.where(on, 2, 1) if n == "crd" else np.where(on, 0, 1); o[m, :3] = r[st][m]
    return Image.fromarray(o)
def lit(n, i, t, k, mg=1.0):
    q = K0(n, i); hz = int(max(60, min(600, A(q)["hz"][1]))); im = base(hz, int(t * 5)).copy(); s = relit(q, int(round(k * 100)), int(round(mg * 20)) * 5); im.paste(s, (0, 0), s); return im, A(q)

# ---------------- 장면 그림 ----------------
TC = .52
def s1(t):
    im, a = lay("a", fr(t, 0, 53), t) if t < 30 else lay("j", fr(t, TJ, 15), t); u = t if t < 30 else t - T
    if 0 <= u - TC < .30: x, y = a["hr"]; v = u - TC; im = L.streaks(im, x, y, 0, 360, 14, 26 + 90 * v, 44 + 170 * v, 5, (CREAM[2], GOLD[1]))
    for b, k in ((1.62, "eyR"), (2.52, "eyL")):
        v = u - b
        if 0 < v < .45: x, y = a[k]; im = spark(im, x + (-34 if k == "eyR" else 34), y - 22, 15 * math.sin(math.pi * v / .45), v * 2)
    return air(im, t)
def s2(t):
    u = t - T2; im, a = lay("b", fr(t, T2, 68), t); v = u - 1.05
    if 0 < v < .8:
        for k in ("l", "d"): x, y = a[k]; im = L.debris(im, v, 10, clamp(x, 40, 320), y - 8, 4, (50, 130), cols=(CREAM[2], GOLD[1], S[1])); im = L.streaks(im, clamp(x, 40, 320), y - 6, -90, 160, 9, 22 + 60 * v, 34 + 110 * v, 6, (CREAM[2], GOLD[1])) if v < .25 else im
    for t0, X in ((2.2, 130), (2.9, 236)):
        v = u - t0
        if 0 < v < .5: im = spark(im, X, 392, 14 * math.sin(math.pi * v / .5), v * 2)
    return air(im, t)
ST = (("fore", .85), ("nose", 1.45), ("chR", 2.05), ("chL", 2.60), ("chin", 3.30))
def s3(t):
    u = t - T3; im, a = lay("c", fr(t, T3, 60), t)
    for k, b in ST:
        v = u - b + .08
        if 0 < v < .40: x, y = a[k]; im = spark(im, x + 24, y - 14, 13 * math.sin(math.pi * v / .40), v * 2)
    return air(im, t)
def s4(t):
    u = t - T4; im, a = lay("d", fr(t, T4, 68), t)
    for k, b, dx, dy in (("eyR", .85, -26, -22), ("eyL", 1.65, 28, -22), ("under", 2.7, 30, 6)):
        v = u - b + .05
        if 0 < v < .40: x, y = a[k]; im = spark(im, x + dx, y + dy, 13 * math.sin(math.pi * v / .40), v * 2)
    return air(im, t)
def s5(t):
    u = t - T5; im, a = lay("e", fr(t, T5, 68), t); f, n = a["fore"], a["nose"]; k = ease_(seg(u, .55, .9))
    if k > 0:
        for j, (c, dx) in enumerate(((f, 0), (n, 26))):
            s0 = (c[0] + 190 + dx, c[1] - 300); im = beam(im, s0, (s0[0] + (c[0] - s0[0]) * k, s0[1] + (c[1] - s0[1]) * k), t + j * .1, 7)
    if u > .9:
        for j, (c, r) in enumerate(((f, 46), (n, 32), (a["chL"], 22))): p = .72 + .28 * math.sin(t * 9 + j * 2); im = spark(im, c[0], c[1], r * p * out_back(seg(u, .9 + .12 * j, 1.2 + .12 * j)), .25 * math.sin(t * 3 + j))
        for j, an in enumerate((-158, -132, -104)): x, y = f[0] + 40 * math.cos(math.radians(an)), f[1] + 40 * math.sin(math.radians(an)); e = 92 * seg(u, .95, 1.3); im = beam(im, (x, y), (x + e * math.cos(math.radians(an)), y + e * math.sin(math.radians(an))), t + j * .2, 3, 2, sp=2.2) if e > 4 else im
    return air(im, t)
def topray(im, a, t, k):
    for j, (n, dx) in enumerate((("fore", -46), ("fore", 0), ("fore", 46), ("chL", 6), ("chR", -8))):
        c = a[n]; x = c[0] + dx; y1 = c[1] - (10 if n == "fore" else 16); im = beam(im, (x + 26, 196), (x + 26 + (-22) * k, 196 + (y1 - 196) * k), t + j * .17, 3 if n == "fore" else 5, 2, sp=1.3) if k > .05 else im
    return im
def s6(t):
    u = t - T6; k = ease_(seg(u, .5, 2.0)); im, a = lit("f", fr(t, T6, 68), t, k); im = topray(im, a, t, k)
    for j, n in enumerate(("fore", "nose", "chL", "chR", "chin")):
        v = u - 2.0 - .16 * j
        if 0 < v < .5: x, y = a[n]; im = spark(im, x + 12, y - 6, 16 * math.sin(math.pi * v / .5), v * 2)
    return air(im, t)
def s7(t):
    u = t - T7; im, a = lit("g", fr(t, T7, 60), t, 1.0, ease_(seg(u, 1.05, 1.5))); im = topray(im, a, t, 1.0); v = u - 2.1
    if 0 < v < .3: x, y = a["nose"]; im = L.streaks(im, x, y, 0, 360, 18, 120 + 60 * v, 146 + 150 * v, 5, (CREAM[2], GOLD[1]))
    return air(im, t)
def s8(t):
    u = t - T8; im, a = lay("h", fr(t, T8, 53), t); k = ease_(seg(u, .75, 1.05))
    for j in (0, 1):                                                                # 같은 햇빛이 두 얼굴에 똑같이 떨어진다
        c = a[f"f{j}"]; s0 = (c[0] + 90, c[1] - 230)
        if k > 0: im = beam(im, s0, (s0[0] + (c[0] + 4 - s0[0]) * k, s0[1] + (c[1] - 12 - s0[1]) * k), t + j * .1, 6, 2)
    if u > 1.05:
        for j, (c, r) in enumerate(((a["f0"], 44), (a["n0"], 30))): p = .72 + .28 * math.sin(t * 9 + j * 2); im = spark(im, c[0], c[1], r * p * out_back(seg(u, 1.05 + .1 * j, 1.35 + .1 * j)), .25 * math.sin(t * 3 + j))
    return air(im, t)
def s9(t):
    if t >= TJ: return s1(t)
    im, a = lay("i", fr(t, T9, 32), t); u = t - T9; d = ImageDraw.Draw(im); q = (u * .9) % 1.4                    # 거울 위로 흐르는 빛 줄
    s = np.asarray(im); w = np.zeros((H, W), bool)
    for c in CM.NM["mir"][1]: w |= (s == c).all(-1)
    e = XS + YS * .55; x0 = 60 + 420 * q; m = w & (((e > x0) & (e < x0 + 16)) | ((e > x0 + 26) & (e < x0 + 32))); im = L.put(im, CREAM[2], m); return air(im, t)

# ---------------- 글자(고정층) ----------------
def card(h, t, no, t0, small, large, c=INK, t1=None, hold="?"):
    px._NUM["34,326"] = no; k = pop(t, t0); d = px.sign(h, [34, 104 + k, 326, 188 + k], None); px.text(d, (190, 114 + k), small, INK, FB22, "mt"); on = t1 is None or t >= t1; k2 = pop(t, t1) if t1 is not None and on else 0; px.text(d, (180, 150 + k + k2), large if on else hold, c if on else L.RED, FB22, "mt")
at = lambda n, i, t, k: ep.at(t, *A(K0(n, i))[k][:2])
def chip(h, t, t0, s, x=22, y=462): px.tag(h, (x, y + int(8 * (1 - out_cubic(seg(t, t0, t0 + .2))))), s)
def big(h, x, y, s, c, sc=2):
    """큰 외곽선 글자. 앱 안전 영역 안으로 자동으로 밀고, 넓으면 한 단계 줄인다"""
    l, tp, r, b = FB22.getbbox(s); R = 292 if y + (b - tp) * sc > 284 else 340
    while sc > 1 and (r - l) * sc > R - 20 - 6: sc -= 1
    w = (r - l) * sc / 2 + 4; y = min(y, 476 - (b - tp) * sc) if y > 300 else y; L.title(h, int(clamp(x, 20 + w, R - w)), int(y), s, c, sc)
def o1(h, t):
    card(h, t, 1, -1, "얼굴을 숨기는데", "밝은 색을 바른다?", L.RED); u = t if t < 30 else t - T
    if TC <= u < 1.25: big(h, 74, 410 - 4 * out_cubic(seg(u, TC, 1.0)), "착!", CREAM[2], 4 if u < TC + .1 else 3)
    if u > 1.75: big(h, 118, 424, "밝은 색?", GOLD[1], 3 if u < 1.87 else 2)
def o2(h, t):
    u = t - T2; card(h, t, 2, T2 + .1, "위장크림은", "색이 두 가지", L.RED, T2 + 1.1, "뚜껑을 열면?")
    if .35 < u < 1.05: big(h, 180, 412, "끙…", CREAM[2], 2)
    if 1.05 <= u < 1.7: big(h, 180, 404, "뽁!", GOLD[1], 4 if u < 1.17 else 3)
    if u > 2.1: x, y = ep.at(t, 128, 384); tag(h, (x, y), (58, 424), "진한 색")
    if u > 2.8: x, y = ep.at(t, 232, 384); tag(h, (x, y), (206, 424), "연한 색")
    if u > 3.3: chip(h, t, T2 + 3.3, "왜 색이 두 가지일까?")
def o3(h, t):
    u = t - T3; card(h, t, 3, T3 + .1, "튀어나온 곳에는", "진한 색", L.RED); W_ = (("이마", .15, "fore"), ("코", .95, "nose"), ("광대", 1.60, "chR"), ("턱", 2.72, "chin")); j = [k for k, q in enumerate(W_) if u >= q[1]]
    if j: s, t0, _ = W_[j[-1]]; big(h, 230, 424, s, GOLD[1], 4 if u < t0 + .12 else 3)
def o4(h, t):
    u = t - T4; card(h, t, 4, T4 + .1, "그런데 여기는", "연한 색?", L.RED)
    if .25 < u < 1.75: big(h, 232, 424, "눈 주위", CREAM[2], 3 if u < .37 else 2)
    if 1.9 < u < 3.0: big(h, 232, 424, "턱 밑", CREAM[2], 3 if u < 2.02 else 2)
    if u > 3.0: big(h, 244, 400 + 4 * math.sin(t * 7), "왜?", GOLD[1], 4 if u < 3.12 else 3)
    if u > 3.2: chip(h, t, T4 + 3.2, "그늘에 밝은 색을 바르는 이유는?")
def o5(h, t):
    u = t - T5; card(h, t, 5, T5 + .1, "맨살은 햇빛을", "튕겨서 눈에 띈다", L.RED, T5 + .95, "그냥 두면?")
    if u > .95: big(h, 110, 424, "번쩍!", GOLD[1], 4 if u < 1.07 else 3)
def o6(h, t):
    u = t - T6; i = fr(t, T6, 68); card(h, t, 6, T6 + .1, "튀어나온 곳은", "빛을 받아 밝다", L.RED, T6 + 1.9, "빛이 위로 가면?")
    if u > 2.0: tag(h, at("f", i, t, "fore"), (228, 206), "밝은 곳")
    if u > 2.7: tag(h, at("f", i, t, "eyR"), (24, 424), "그늘진 곳")
def o7(h, t):
    u = t - T7; i = fr(t, T7, 60); card(h, t, 7, T7 + .1, "밝은 곳은 어둡게", "그늘은 밝게!", L.RED, T7 + .5, "그럼 거꾸로?")
    if .7 < u < 2.05: tag(h, at("g", i, t, "chR"), (24, 424), "맨살: 울퉁불퉁"); tag(h, at("g", i, t, "chL"), (190, 424), "칠한 쪽" if u < 1.45 else "칠한 쪽: 납작")
    if u > 2.1: big(h, 180, 412, "납작해졌다!", GOLD[1], 2)
    if u > 2.4: chip(h, t, T7 + 2.4, "군대에서 배운 것의 이유는 프로필에")
def o8(h, t):
    u = t - T8; i = fr(t, T8, 53); card(h, t, 8, T8 + .1, "칠하기 전 vs 후", "어느 쪽이 더 보여?", L.RED); a = A(K0("h", i))
    for j, s in enumerate(("전", "후")): x, y = ep.at(t, *a[f"h{j}"][:2]); big(h, clamp(x, 60, 272), 432, s, (CREAM[2], GOLD[1])[j], 3 if u < .3 + .12 else 2) if u > .3 else None
    if 1.05 < u: x, y = ep.at(t, *a["h0"][:2]); big(h, clamp(x, 60, 200), 204, "번쩍!", CREAM[2], 3 if u < 1.17 else 2)
    if u > 1.9: x, y = ep.at(t, *a["h1"][:2]); big(h, clamp(x, 200, 262), 204, "덜 튄다", GOLD[1], 2)
def o9(h, t):
    if t >= TJ: return o1(h, t)
    u = t - T9; card(h, t, 9, T9 + .1, "다음 훈련 땐", "거울부터 볼걸?", L.RED)
    if u > .5: big(h, 106, 440, "완벽!", GOLD[1], 3 if u < .62 else 2)
P1 = lambda t, ts, k=.05: sum(k * math.exp(-(t - a) * 9) for a in ts if t >= a)
ZE = 1.07                                                                                             # 장면 6 끝 = 장면 7 처음 배율(한 화면처럼 이어진다)
ep.scenes = [(0, s1, lambda t: (180, 300, 1.0 + P1(t, (TC,), .06) + .05 * seg(t, .9, T2)), o1), (T2, s2, lambda t: (180, 350, 1.0 + P1(t, (T2 + 1.05,), .06) + .06 * seg(t, T2 + 1.2, T3)), o2), (T3, s3, lambda t: (180, 296, z(t, T3, T4, 1.0, 1.06) + P1(t, [T3 + b for _, b in ST], .02)), o3),
             (T4, s4, lambda t: (180, 296, 1.0 + .03 * seg(t, T4, T5) + P1(t, (T4 + 3.0,), .05)), o4), (T5, s5, lambda t: (170, 330, 1.0 + P1(t, (T5 + .95,), .07) + .05 * seg(t, T5 + 1, T6)), o5), (T6, s6, lambda t: (180, 300, 1.0 + (ZE - 1) * ease_(seg(t, T6, T7 - .2))), o6),
             (T7, s7, lambda t: (180, 300, ZE + .02 * seg(t, T7, T8) + P1(t, (T7 + 2.1,), .06)), o7), (T8, s8, lambda t: (180, 340, 1.0 + P1(t, (T8 + 1.05,), .06) + .05 * seg(t, T8 + .5, T9)), o8), (T9, s9, lambda t: (190, 340, z(t, T9, TJ, 1.0, 1.05)) if t < TJ else (180, 300, 1.0), o9)]
ep.shakes = [(TC, 3), (T2 + 1.05, 3), (T5 + .95, 2), (T7 + 2.1, 3), (T8 + 1.05, 2)]
SFX = [(0, "whoosh_rise"), (.05, "whoosh_soft"), (TC, "clank"), (TC + .03, "pop_low"), (1.05, "whoosh_soft"), (1.62, "coin_get"), (1.95, "whoosh_soft"), (2.52, "coin_get"), (3.0, "blip_soft"), (T2, "whoosh_soft"), (T2 + .4, "tick"), (T2 + .6, "tick"), (T2 + .8, "tick"), (T2 + 1.05, "pop_8bit"), (T2 + 1.08, "hit_crunch"), (T2 + 1.75, "whoosh_soft"), (T2 + 2.15, "blip"), (T2 + 2.45, "whoosh_soft"), (T2 + 2.85, "blip"), (T2 + 3.3, "pop_low"), (T2 + 4.0, "blip_soft")]
SFX += [(T3, "whoosh_soft")] + [(T3 + a, "whoosh_soft") for a in (.2, 1.05, 1.65, 2.2, 2.8)] + [(T3 + b, "blip") for _, b in ST] + [(T4, "whoosh_soft"), (T4 + .3, "whoosh_soft"), (T4 + .85, "blip"), (T4 + 1.1, "whoosh_soft"), (T4 + 1.65, "blip"), (T4 + 2.05, "whoosh_soft"), (T4 + 2.7, "blip"), (T4 + 3.0, "buzz_down"), (T4 + 3.6, "pop_low"), (T4 + 4.1, "blip_soft")]
SFX += [(T5, "whoosh_rise"), (T5 + .3, "pop_low"), (T5 + .95, "zap"), (T5 + .98, "jingle_up"), (T5 + 1.5, "pop_8bit"), (T5 + 2.3, "blip_soft"), (T5 + 3.0, "coin_get"), (T5 + 3.8, "blip_soft"), (T6, "whoosh_soft"), (T6 + .5, "whoosh_rise"), (T6 + 1.3, "blip_soft"), (T6 + 1.9, "coin_get")] + [(T6 + 2.05 + .16 * k, "tick") for k in range(5)] + [(T6 + 3.0, "buzz_down"), (T6 + 3.7, "blip_soft")]
SFX += [(T7, "whoosh_soft"), (T7 + .35, "whoosh_rise"), (T7 + .95, "blip"), (T7 + 1.6, "whoosh_rise"), (T7 + 2.1, "hit_crunch"), (T7 + 2.12, "jingle_up"), (T7 + 2.9, "pop_low"), (T7 + 3.4, "blip_soft"), (T8, "whoosh_soft"), (T8 + .3, "pop_low"), (T8 + 1.05, "zap"), (T8 + 1.08, "pop_8bit"), (T8 + 1.9, "coin_get"), (T8 + 2.6, "blip_soft"), (T8 + 3.1, "pop_low")]
SFX += [(T9, "whoosh_soft"), (T9 + .5, "pop_8bit"), (T9 + 1.1, "blip_soft"), (T9 + 1.6, "pop_low"), (TJ, "whoosh_soft"), (TJ + .45, "whoosh_rise")]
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
