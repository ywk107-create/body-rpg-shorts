"""MD157 U-2 정찰기와 추격차(병기 해부, 픽셀 v3, 36초, 맑은 낮 톤). 3D = mil/assets_px_u2.py → out/MD157/px3. 부대 표지·꼬리 글자·차 회사 로고 없음, 비율은 공개 제원·공개 사진 기준 개략.
흐름: 날개 긴 비행기가 머리 위로 내려오고 차가 튀어 나가 따라붙는다 → 구름 위 짙은 하늘 → 여압복 헬멧 철컥 → 이륙, 보조바퀴 툭 → 밑에서 보니 날개 밑엔 바퀴가 없다 → 자전거와 겹치는 앞뒤 바퀴 → 추격차 운전석의 다른 U-2 조종사 → 3m, 2m, 1m, 착! → 속도계, 다음 비행기(첫 장면)
사용은 mil/px_template.py와 같다"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px
import px_tone; px_tone.day()
from px_kit3 import *
import px_ppl as PP, px_u2_mat as CM; CM.setup()
px.SAFE = True
ID = os.path.basename(__file__)[3:-3].upper(); D = f"out/{ID}/px3"; T = 36.0; BGM = "horizon"
ep = Ep(ID, T, D, colors=60); A = ep.anc
T2, T3, T4, T5, T6, T7, T8, T9 = 3.5, 8.0, 12.0, 16.5, 21.0, 25.5, 29.5, 33.0; TJ = T - .6; F = 15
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
def lay(n, i, t, bg=None):
    q = K0(n, i); a = A(q); hz = int(max(60, min(600, a["hz"][1]))) if "hz" in a else 640; im = base(hz, int(t * 5)).copy() if bg is None else bg; s = PP.seq(D, q, None, hz); im.paste(s, (0, 0), s); return im, a
def air(im, t, n=16): return L.dust(im, t, n, 5, 200, 620, -30, (CREAM[2], GOLD[1], CREAM[1]))
WHT = (px_tone.CLOUD[0], px_tone.CLOUD[1], px_tone.CLOUD[2])
def puff(im, x, y, v, r=20, n=5, seed=3, dx=26):
    """땅에서 이는 먼지: v=일어난 뒤 초(0.7초쯤 살다 흩어진다)"""
    if not 0 <= v < .8: return im
    rn = random.Random(seed); return L.smoke(im, [(x + (k - n / 2) * r * .5 + dx * v * (1 + k * .3), y - 5 - rn.uniform(4, 22) * v, r * (.45 + 1.1 * v) * rn.uniform(.6, 1)) for k in range(n)], seed, WHT, 1.15 * (1 - v / .8), 11, t=v)
def wave(im, p, ang, t, on=1.0, n=3, r0=12, dr=13, sp=48):
    """무전 물결: p에서 ang 쪽으로 퍼지는 부채꼴 줄"""
    d = ImageDraw.Draw(im)
    for k in range(n):
        r = r0 + ((t * sp / dr + k) % n) * dr
        if on > 0: b = [p[0] - r, p[1] - r, p[0] + r, p[1] + r]; d.arc(b, ang - 38, ang + 38, fill=INK, width=5); d.arc([b[0] + 1, b[1] + 1, b[2] - 1, b[3] - 1], ang - 36, ang + 36, fill=GOLD[1], width=3)
    return im
def spark(im, x, y, r, rot=0.0, c=CREAM[2]):
    """네 갈래 반짝 별(외곽선 + 두 색)"""
    if r < 2: return im
    d = ImageDraw.Draw(im)
    for R, q, col in ((r + 3, .30, INK), (r, .24, GOLD[1]), (r * .72, .22, c)):
        d.polygon([(x + R * (1 if k % 2 == 0 else q) * math.cos(rot + k * math.pi / 4), y + R * (1 if k % 2 == 0 else q) * math.sin(rot + k * math.pi / 4)) for k in range(8)], fill=col)
    return im
def speed(im, t, y0, y1, n=9, d_=1, seed=4, v=520, c=(CREAM[2], px_tone.SKY[3])):
    """옆으로 흐르는 바람 줄"""
    d = ImageDraw.Draw(im); rn = random.Random(seed)
    for k in range(n): y = rn.uniform(y0, y1); l = rn.uniform(18, 60); x = (rn.uniform(0, 460) + d_ * v * rn.uniform(.7, 1.2) * t) % 460 - 60; d.line([x, y, x + l, y], fill=c[k % 2], width=1 + (k % 3 == 0))
    return im

# ---------------- 장면 그림 ----------------
def s1(t):
    u = t if t < 30 else t - T; im, a = lay("a", fr(t, 0, 53), t) if t < 30 else lay("j", fr(t, T - 16 / 15, 16), t)
    if u > .45:
        for j, k in enumerate(("cf", "cg")):
            for q in range(3): v = ((t * 1.5 + q / 3 + j * .15) % 1) * .8; x, y = a[k]; im = puff(im, x + (q - 1) * 5, y + 4, v, 11 if u > 1.2 else 17, 3, 3 + q + j * 5, 14) if y < 640 else im
    if u < .7: im = L.streaks(im, 180, 330, 90, 180, 12, 150 + 60 * ((t * 3) % 1), 260 + 60 * ((t * 3) % 1), int(t * 15), (CREAM[2], px_tone.SKY[3]))
    return air(im, t)
SKY2 = ((8, 12, 40), (14, 26, 74), (30, 66, 140), px_tone.SKY[0], px_tone.SKY[1], px_tone.SKY[2], px_tone.SKY[3], px_tone.SKY[4])
CL = (px_tone.SKY[2], px_tone.CLOUD[0], px_tone.CLOUD[1], px_tone.CLOUD[2])
def up(t): return ease_(seg(t - T2, .15, 2.7))
def s2(t):
    u = t - T2; k = up(t); hz = 130 + 330 * k; v = np.clip(YS / 470, 0, 1.2); im = Image.fromarray(L.steps(np.clip(.44 * (1 - k) + v ** (1 + 1.2 * k) * (.50 + .46 * k), 0, 1), SKY2, .55))
    for j, (o, h, r0, r1, sp, w) in enumerate(((-6, 16, 5, 12, .3, 60), (26, 30, 8, 20, .6, 46), (70, 52, 12, 32, 1.0, 34), (150, 74, 18, 44, 1.7, 30))): im = L.cloud_row(im, hz + o * (1 + .5 * (1 - k)) - h * .4, (u * 46 + 60) * sp + j * 150, 31 + j, h, r0, r1, CL, w, 720, 150 if j < 3 else 460, .06)
    im, a = lay("b", fr(t, T2, 68), t, im)
    if k < .9: im = speed(im, t, 200, 470, 8, -1, 6, 420)
    for x, y, q, r in ((60, 540, .5, 46), (300, 600, .8, 60)):                                # 앞을 스쳐 내려가는 구름(깊이)
        yy = y + 520 * k * q - 330 * (1 - k); im = L.smoke(im, [(x + 40 * math.cos(b) - 60 * u, yy + 12 * math.sin(b * 2), r) for b in (0, 1.5, 3)], 8, WHT, .8 * (1 - k), 18, t=t) if k < .85 else im
    return air(im, t, 10)
def s3(t):
    u = t - T3; im, a = lay("c", fr(t, T3, 60), t)
    for b, k, dy in ((1.05, "helm", 40), (2.05, "vis", 0)):
        v = u - b
        if 0 <= v < .3: x, y = a[k]; im = L.streaks(im, x, y + dy, 0, 360, 16, 104 + 80 * v, 124 + 190 * v, 5, (CREAM[2], GOLD[1]))
    if u > 2.15: x, y = a["vis"]; im = spark(im, x + 44, y - 34, 15 * abs(math.sin((u - 2.15) * 3.2)), u * 1.5)
    return air(im, t)
REL, HIT = 1.27, 1.63
def s4(t):
    u = t - T4; im, a = lay("d", fr(t, T4, 68), t); x, y = a["q0"]
    if 0 <= u - REL < .3: q = a["slot"]; im = L.streaks(im, clamp(q[0], 20, 340), clamp(q[1], 60, 420), 90, 170, 12, 16 + 60 * (u - REL), 30 + 130 * (u - REL), 5, (CREAM[2], GOLD[1]))
    for b, r in ((HIT, 24), (HIT + .40, 15)): im = puff(im, x, min(y + 14, 520), u - b, r, 6, 7); im = L.debris(im, u - b, 9, x, min(y + 10, 520), 4, (40, 120), cols=(CREAM[2], GOLD[1], S[1]))
    if u < REL: im = speed(im, t, 350, 460, 6, 1, 5, 620)
    return air(im, t)
def cross(im, x, y, r, k):
    d = ImageDraw.Draw(im); r = r * k
    if r < 2: return im
    for w, c in ((11, INK), (6, L.RED)): d.line([x - r, y - r, x + r, y + r], fill=c, width=w); d.line([x - r, y + r, x + r, y - r], fill=c, width=w)
    return im
def s5(t):
    u = t - T5; im, a = lay("e", fr(t, T5, 68), t, px_tone.sky(900, 5, drift=int(t * 9)).copy()); im = speed(im, t, 200, 470, 7, -1, 9, 300)
    for j, k in enumerate(("wl", "wr")):
        b = .55 + .5 * j
        if b < u < 2.75: im = cross(im, *a[k][:2], 17, out_back(seg(u, b, b + .22)))
    if u > 3.0:
        d = ImageDraw.Draw(im); r = 26 + 4 * math.sin(t * 8)
        for k in ("b", "b2"): x, y = a[k]; [d.ellipse([x - q, y - q, x + q, y + q], outline=c, width=w) for q, c, w in ((r + 1, INK, 6), (r, GOLD[1], 3))]
    return air(im, t)
def s6(t):
    u = t - T6; im, a = lay("f", fr(t, T6, 68), t); im = speed(im, t, 200, 300, 6, -1, 4, 420); d = ImageDraw.Draw(im); k = out_cubic(seg(u, 1.75, 2.15))
    if 0 < u < 1.6: x, y = a["bg"]; im = puff(im, a["br"][0] - 18, a["br"][1] + 38, (t * 1.8) % .8, 9, 3, 5, -30); d = ImageDraw.Draw(im)
    if k > 0:
        for p, q in (("bf", "mw"), ("br", "tw")):
            (x0, y0), (x1, y1) = a[p], a[q]; ph = int(t * 24) % 10
            for e in range(-ph, int((y0 - y1) * k), 10): s, f = max(0, e), min((y0 - y1) * k, e + 6); X = lambda v: x0 + (x1 - x0) * v / max(1, y0 - y1); s < f and (d.line([X(s), y0 - s, X(f), y0 - f], fill=INK, width=5), d.line([X(s), y0 - s, X(f), y0 - f], fill=GOLD[1], width=3))
        if u > 2.1: r = 13 + 2 * math.sin(t * 9); [d.ellipse([a[q][0] - e, a[q][1] - 4 - e, a[q][0] + e, a[q][1] - 4 + e], outline=c, width=w) for q in ("mw", "tw") for e, c, w in ((r + 1, INK, 5), (r, GOLD[1], 3))]
    return air(im, t)
def s7(t):
    u = t - T7; im, a = lay("g", fr(t, T7, 60), t); im = speed(im, t, 440, 600, 8, 1, 4, 900, (CREAM[2], (150, 154, 156)))
    if u > 1.5: x, y = a["car"]; im = wave(im, (clamp(x, 60, 300), y - 8), -128, t)
    im = puff(im, a["rf"][0] + 30, a["rf"][1], (t * 1.7) % .8, 12, 3, 5, 40) if a["rf"][0] < 400 else im
    return air(im, t)
DOWN = 2.15
def s8(t):
    u = t - T8; im, a = lay("h", fr(t, T8, 53), t); im = speed(im, t, 440, 620, 9, 1, 4, 760, (CREAM[2], (150, 154, 156))); d = ImageDraw.Draw(im); (x0, y0), (x1, y1) = a["gm"], a["mw"]
    if u < DOWN + .1 and y0 - y1 > 3:
        for w, c in ((5, INK), (3, GOLD[1])): d.line([x0, y0, x0, y1], fill=c, width=w); [d.line([x0 - 7, y, x0 + 7, y], fill=c, width=w) for y in (y0, y1)]
    if u < DOWN + .2: x, y = a["car"]; im = wave(im, (x, y - 4), -140, t, n=2, r0=8, dr=9)
    for k in ("gm", "gt"): im = puff(im, a[k][0] + 6, a[k][1], u - DOWN, 20, 6, 7, 60)
    if 0 <= u - DOWN < .3: im = L.streaks(im, *a["gm"], -20, 60, 9, 12 + 60 * (u - DOWN), 26 + 120 * (u - DOWN), 5, (CREAM[2], GOLD[1]))
    return air(im, t)
def s9(t):
    if t >= TJ: return s1(t)
    u = t - T9; im, a = lay("i", fr(t, T9, 37), t); x, y = a["pl"]; im = L.streaks(im, 180, 285, 90, 180, 10 + int(8 * u / 2), 110 + 50 * ((t * 4) % 1), 190 + 60 * ((t * 4) % 1), int(t * 15), (CREAM[2], px_tone.SKY[3])); s = PP.seq(D, K0("i", fr(t, T9, 37)), None, int(a["hz"][1])); m = np.array(s)[..., 3] > 0; m[:300] = False; im = L.put(im, np.array(s)[..., :3], m); return air(im, t)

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
    u = t if t < 30 else t - T; card(h, t, 1, -1, "착륙하는 정찰기를", "자동차가 쫓는다?", L.RED)
    if .55 <= u < 1.55: big(h, 104, 424, "부릉!", CREAM[2], 4 if u < .67 else 3)
    if 1.75 < u: big(h, 84, 424, "추격!", GOLD[1], 3 if u < 1.87 else 2)
    if u > 2.2: chip(h, t, 2.2, "자동차는 왜 쫓아갈까?", y=198)
def o2(h, t):
    u = t - T2; card(h, t, 2, T2 + .1, "미 공군 U-2", "7만 ft 넘게 난다", L.RED, T2 + 2.5, "얼마나 높이?"); n = 1 + int(6.001 * seg(u, .3, 2.5))
    if u > .3: big(h, 180, 412, f"{n}만 ft" + ("↑" if u > 2.5 else ""), GOLD[1] if u > 2.5 else CREAM[2], 4 if 2.5 < u < 2.62 else 3 if u > 2.5 else 2)
    if u > 3.0: chip(h, t, T2 + 3.0, "약 21km, 구름보다 훨씬 위", y=198)
def o3(h, t):
    u = t - T3; card(h, t, 3, T3 + .1, "그 높이라 조종사는", "우주복 같은 옷", L.RED); i = fr(t, T3, 60)
    if 1.05 <= u < 1.95: big(h, 180, 424, "철컥!", GOLD[1], 4 if u < 1.17 else 3)
    if 2.05 <= u < 2.75: big(h, 180, 424, "딱!", CREAM[2], 4 if u < 2.17 else 3)
    if u > 2.8: tag(h, at("c", i, t, "chest"), (30, 446), "여압복: 몸을 감싸 압력을 지켜 준다")
def o4(h, t):
    u = t - T4; card(h, t, 4, T4 + .1, "이륙하면 날개 밑", "바퀴가 떨어진다", L.RED, T4 + REL, "이 바퀴는?"); i = fr(t, T4, 68)
    if .25 < u < REL: tag(h, at("d", i, t, "p0"), (40, 440), "날개 밑 보조바퀴")
    if REL <= u < HIT + .3: big(h, 96, 400, "툭!", GOLD[1], 4 if u < REL + .12 else 3)
    if u > HIT + .85: big(h, 250, 200, "떨어졌다!", CREAM[2], 2)
def o5(h, t):
    u = t - T5; card(h, t, 5, T5 + .1, "그럼 남은 바퀴는", "어디에 있을까?", L.RED); i = fr(t, T5, 68)
    if .6 < u < 2.7: big(h, 110, 430, "날개엔 없다", CREAM[2], 2)
    if u > 2.95: big(h, 246, 392 + 4 * math.sin(t * 7), "?", GOLD[1], 4)
    if u > 3.1: chip(h, t, T5 + 3.1, "바퀴가 떨어지면 어떻게 내릴까?")
def o6(h, t):
    u = t - T6; card(h, t, 6, T6 + .1, "몸통 밑 앞뒤 두 개", "자전거처럼!", L.RED, T6 + 2.1, "어디서 봤더라?"); i = fr(t, T6, 68)
    if .35 < u < 1.5: big(h, 100, 440, "따르릉", CREAM[2], 2)
    if u > 2.15: big(h, 180, 440, "자리가 똑같다!", GOLD[1], 2)
    if u > 2.7: tag(h, at("f", i, t, "mw"), (230, 200), "앞바퀴"); tag(h, at("f", i, t, "tw"), (50, 200), "뒷바퀴")
def o7(h, t):
    u = t - T7; card(h, t, 7, T7 + .1, "다른 U-2 조종사가", "차로 쫓는다!", L.RED, T7 + .75, "운전은 누가?"); i = fr(t, T7, 60)
    if u > .9: tag(h, at("g", i, t, "head"), (150, 272), "이 사람도 U-2 조종사")
    if 1.5 < u < 2.45: big(h, 120, 424, "치익, 들려요?", CREAM[2], 2)
    if u > 2.5: chip(h, t, T7 + 2.5, "신기한 비행기는 프로필에 더 있다")
def o8(h, t):
    u = t - T8; card(h, t, 8, T8 + .1, "약 3m부터 땅까지", "높이를 불러 준다", L.RED)
    for j, (b, s) in enumerate(((.12, "3m!"), (.80, "2m!"), (1.50, "1m!"))):
        if b <= u < (.80, 1.50, DOWN)[j]: big(h, 150, 392, s, (CREAM[2], CREAM[2], GOLD[1])[j], 4 if u < b + .3 else 3)
    if u >= DOWN: big(h, 150, 400, "사뿐!", GOLD[1], 4 if u < DOWN + .12 else 3)
def o9(h, t):
    if t >= TJ: return o1(h, t)
    u = t - T9; card(h, t, 9, T9 + .1, "활주로를 달리는 차", "시속 170km 넘게", L.RED); v = int(170 * out_cubic(seg(u, .05, 1.1)))
    big(h, 180, 286, f"{v}km" + ("↑" if v >= 170 else ""), GOLD[1] if v >= 170 else CREAM[2], 3 if 1.1 < u < 1.25 else 2)
P1 = lambda t, ts, k=.05: sum(k * math.exp(-(t - a) * 9) for a in ts if t >= a)
ep.scenes = [(0, s1, lambda t: (180, 330, 1.0 + P1(t, (.6,), .05) + .05 * seg(t, 1.2, T2)), o1), (T2, s2, lambda t: (180, 340, 1.0 + P1(t, (T2 + 2.5,), .06) + .05 * seg(t, T2, T3)), o2), (T3, s3, lambda t: (180, 330, 1.0 + P1(t, (T3 + 1.05,), .06) + P1(t, (T3 + 2.05,), .03) + .04 * seg(t, T3 + 1, T4)), o3),
             (T4, s4, lambda t: (190, 380, 1.0 + P1(t, (T4 + REL,), .04) + .05 * seg(t, T4 + 1, T5)), o4), (T5, s5, lambda t: (180, 330, 1.0 + .03 * seg(t, T5, T6)), o5), (T6, s6, lambda t: (180, 360, 1.0 + P1(t, (T6 + 2.1,), .06) + .05 * seg(t, T6 + 1.7, T7)), o6),
             (T7, s7, lambda t: (180, 380, 1.0 + P1(t, (T7 + .75,), .05) + .04 * seg(t, T7 + 1, T8)), o7), (T8, s8, lambda t: (170, 340, 1.0 + P1(t, (T8 + DOWN,), .07) + .05 * seg(t, T8, T9)), o8), (T9, s9, lambda t: (180, 300, z(t, T9, TJ, 1.0, 1.05)) if t < TJ else (180, 330, 1.0), o9)]
ep.shakes = [(.6, 2), (T3 + 1.05, 3), (T4 + HIT, 3), (T6 + 2.1, 2), (T8 + DOWN, 3)]
SFX = [(0, "whoosh_rise"), (.05, "whoosh_soft"), (.5, "whoosh_rise"), (.6, "hit_crunch"), (1.2, "whoosh_soft"), (1.75, "pop_8bit"), (2.2, "pop_low"), (2.8, "blip_soft"), (T2, "whoosh_rise")] + [(T2 + .3 + 2.2 * k / 6, "tick") for k in range(1, 6)] + [(T2 + 1.2, "whoosh_soft"), (T2 + 2.5, "jingle_up"), (T2 + 3.0, "pop_low"), (T2 + 3.8, "blip_soft")]
SFX += [(T3, "whoosh_soft"), (T3 + .35, "whoosh_soft"), (T3 + 1.05, "clank"), (T3 + 1.08, "pop_low"), (T3 + 1.65, "whoosh_soft"), (T3 + 2.05, "clank"), (T3 + 2.2, "coin_get"), (T3 + 2.8, "blip"), (T3 + 3.4, "blip_soft"), (T4, "whoosh_rise"), (T4 + .25, "blip"), (T4 + .85, "whoosh_soft"), (T4 + REL, "pop_8bit"), (T4 + HIT, "clank"), (T4 + HIT + .03, "hit_crunch"), (T4 + HIT + .40, "clank"), (T4 + HIT + .80, "tick"), (T4 + 3.4, "whoosh_soft"), (T4 + 4.0, "blip_soft")]
SFX += [(T5, "whoosh_soft"), (T5 + .55, "buzz_down"), (T5 + 1.05, "buzz_down"), (T5 + 1.8, "blip_soft"), (T5 + 2.3, "whoosh_rise"), (T5 + 3.0, "pop_8bit"), (T5 + 3.1, "pop_low"), (T5 + 3.8, "blip_soft"), (T6, "whoosh_soft"), (T6 + .35, "coin_get"), (T6 + .6, "coin_get"), (T6 + 1.1, "whoosh_soft"), (T6 + 1.75, "whoosh_rise"), (T6 + 2.1, "jingle_up"), (T6 + 2.12, "pop_low"), (T6 + 2.7, "blip"), (T6 + 3.4, "blip_soft"), (T6 + 4.0, "tick")]
SFX += [(T7, "whoosh_rise"), (T7 + .75, "pop_8bit"), (T7 + .9, "blip"), (T7 + 1.5, "zap"), (T7 + 2.0, "tick"), (T7 + 2.5, "pop_low"), (T7 + 3.2, "blip_soft"), (T8, "whoosh_soft"), (T8 + .12, "blip"), (T8 + .80, "blip"), (T8 + 1.50, "blip"), (T8 + DOWN, "hit_crunch"), (T8 + DOWN + .02, "jingle_up"), (T8 + 2.8, "whoosh_soft"), (T8 + 3.2, "blip_soft")]
SFX += [(T9, "whoosh_rise")] + [(T9 + .2 * k, "tick") for k in range(1, 6)] + [(T9 + 1.1, "pop_8bit"), (T9 + 1.6, "whoosh_soft"), (TJ, "whoosh_soft"), (TJ + .25, "whoosh_rise")]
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
