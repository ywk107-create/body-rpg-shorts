"""MD153 발을 맞췄는데 무너진 다리(군대 원리, 픽셀 v3, 36초, 맑은 낮 톤). 3D = mil/assets_px_bridge.py → out/MD153/px3. 사진이 남지 않아 기록의 치수·설명만 따른 개략, 부대 표지·깃발 없음.
흐름: 척! 걸음에 한쪽 모서리가 내려앉음 → 되감겨 다시 선 다리 1831년 4월 → 정면 행진 척! 척! → 출렁임이 점점 커짐 → 물음표 → 그네를 박자 맞춰 밀기 → 공진 그래프 → 볼트가 똑 → 발 깨기로 잠잠 → 발이 다시 맞으며 첫 장면
사용은 mil/px_template.py와 같다"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px
import px_tone; px_tone.day()
from px_kit3 import *
import px_ppl as PP, px_stand_mat as SMT; SMT.setup()
px.SAFE = True
ID = os.path.basename(__file__)[3:-3].upper(); D = f"out/{ID}/px3"; T = 36.0; BGM = "march"
ep = Ep(ID, T, D, colors=56); A = ep.anc
T2, T3, T4, T5, T6, T7, T8, T9 = 3.5, 7.5, 11.5, 15.5, 19.5, 23.5, 28.0, 32.0; F = 15
@lru_cache(None)
def have(n, i):
    if "--look" not in sys.argv or os.path.exists(f"{D}/{n}{i:03d}_anchors.json"): return i
    r = [int(f[len(n):len(n) + 3]) for f in os.listdir(D) if f.startswith(n) and f.endswith("_anchors.json") and f[len(n):len(n) + 3].isdigit()]; return min(r, key=lambda k: abs(k - i)) if r else i
K0 = lambda n, i: f"{n}{have(n, i):03d}"
z = lambda t, a, b, z0, z1: z0 + (z1 - z0) * (.55 * out_cubic(seg(t, a, a + .9)) + .45 * seg(t, a, b))
fr = lambda t, t0, n, fps=F: max(0, min(n - 1, int((t - t0) * fps + 1e-6)))
ease_ = lambda q: q * q * (3 - 2 * q)
# 강물색(어두운 물 → 물마루 → 흰 거품)
SE = ((24, 72, 104), (36, 100, 136), (66, 142, 164), (148, 204, 206)); FO = ((112, 182, 196), (190, 226, 226), (236, 246, 240), (255, 255, 250))
px_tone.KEEP.update(SE + FO); L.Q = SE
WR = L.RAMP["water"]; CL = px_tone.CLOUD; FOAM = (FO[0], FO[1], FO[2], FO[3])
def FM(im, pts, t, seed=5, dens=1.0, cols=FOAM): return L.foam(im, pts, t, seed, 7, dens, cols)
@lru_cache(16)
def base(hz, dr): im = px_tone.sky(max(60, hz + 4), 5, drift=dr); return L.ridge(im, hz, 26, 15, (K[1], K[2], K[3])).copy() if hz > 24 else im
def isw(a): return sum((a[..., :3] == c).all(-1).astype(np.uint8) * (k + 1) for k, c in enumerate(WR)) * (a[..., 3] > 0)
def topsea(t, sh):
    """위에서 내려다본 바다: 고른 잔물결 + 그림자 + 물비늘"""
    n = .5 * L._sea_at(XS * .55 + t * 5, YS * 1.0 + t * 3, 70) + .5 * L._sea_at(XS * .30 - t * 3 + 60, YS * .52 + t * 2, 79); e = L._sea_at(XS * 1.6 + t * 8, YS * 2.8 - t * 5, 75); v = (n - .5) * 1.5 + (e - .5) * .45 + .36 - .34 * sh
    a = L.steps(np.clip(v, 0, 1), (SE[0], SE[1], SE[1], SE[2]), .5); g = (n + .5 * e > .985) & (sh == 0); a[g] = SE[3]; return a
def ground(n, i, t, wind=6):
    """하늘·먼 산 + 살아 있는 바다(그림자 포함) + 3D 한 장"""
    q = K0(n, i); a = A(q); hz = int(a["hz"][1]) if "hz" in a else 330; h2 = max(-9, min(620, hz)); lay_ = PP.seq(D, q, None, max(h2, 0)); s = np.asarray(lay_); w = isw(s); sh = (w == 1).astype(np.float32)
    if h2 < 60 or n in "abdi": c = np.array(base(max(h2, 24), int(t * wind))); m = (YS > h2); c[m] = topsea(t, sh)[m]; im = Image.fromarray(c)
    else: im = L.ocean(base(h2, int(t * wind)).copy(), h2, t, 0, 70, -900, 1.0, w > 0, sh > 0)
    b = np.array(im); m = (s[..., 3] > 0) & (w == 0); b[m] = s[..., :3][m]; return Image.fromarray(b), a
def air(im, t, n=12, wind=-14): return L.dust(im, t, n, 5, 200, 600, wind, (CREAM[2], FO[2], FO[1]))
def gulls(im, t, P_):
    """갈매기: 날개 두 줄이 퍼덕인다. P_=[(x, y, 크기, 빠르기)]"""
    d = ImageDraw.Draw(im)
    for k, (x, y, r, v) in enumerate(P_):
        x = (x + v * t) % 420 - 30; y += 5 * math.sin(t * 1.7 + k); f = math.sin(t * 9 + k * 2) * r * .55
        for c, w in ((INK, 4), (FO[3], 2)): d.line([x - r, y - f, x - r * .35, y - r * .25 - f * .2, x, y, x + r * .35, y - r * .25 - f * .2, x + r, y - f], fill=c, width=w)
        d.point((x + 1, y + 1), fill=GOLD[1])
    return im
G1 = ((40, 214, 8, 16), (300, 226, 6, 13))
def ring(im, x, y, w, t, r=7, n=9, seed=5): return FM(im, [(x + w * math.cos(6.283 * k / n), y + w * .20 * math.sin(6.283 * k / n) + 2, r * (.8 + .35 * math.sin(k * 2 + t * 5))) for k in range(n)], t, seed, 1.0, FOAM)
def splash(im, x, y, u, t, k=1.0, w=60):
    for s_, q in ((-1, 1.0), (1, .85)): im = L.spray(im, x + s_ * w, y + 2, 22 * k, 118 * k * q, u * 1.55, t, 6 + s_, .20 * s_, (FO[0], FO[0], FO[1], FO[2], FO[3]))
    return im

# ---------------- 장면 그림 ----------------
STEP = .6                                                # 0.6초마다 '척'
def s1(t):
    im, a = ground("a", fr(t, 0, 53), t); x, y = a["cor"]; x += 22; v = t - .52
    if t > .5: im = ring(im, x + 8, y, 38, t, 9 + 6 * math.exp(-v), 10); im = FM(im, [(x + 14 * k, y - 4 * k, 6 + 4 * math.exp(-v)) for k in range(-2, 6)], t, 6, 1.0)
    if 0 < v < 1.3:
        for dx, k, q in ((-12, 1.0, 5), (22, 1.25, 6), (56, .8, 7)): im = L.spray(im, x + dx, y + 2 - dx * .2, 24 * k, 150 * k, v * 1.55, t, q, .12 * (1 if dx > 0 else -1), (FO[0], FO[0], FO[1], FO[2], FO[3]))
        im = L.debris(im, v, 26, a["end"][0], a["end"][1], 4, (60, 190), (-160, -20), 210, 1.3, (INK, WOOD_, WOOD2_, CREAM[1]))
    return air(im, t)
def s2(t):
    i = fr(t, T2, 60); im, a = ground("b", i, t); u = t - T2; v = .75 - u; x, y = a["cor"]
    if v > 0: im = L.spray(im, x + 14, y, 26, 120, .2 + v * 1.4, t, 6, .1, (FO[0], FO[0], FO[1], FO[2], FO[3])); im = L.debris(im, max(0, v), 22, x, y - 20, 4, (60, 190), (-160, -20), 210, 1.3, (INK, WOOD_, WOOD2_, CREAM[1]))
    return air(gulls(im, t, G1), t)
def puff(im, a, t, ks, k=1.0):
    e = t % STEP
    for q in ks: x, y = a[q]; im = FM(im, [(x - 14 * k - 26 * e * k, y + 1, 5 * k * (1 - e * 1.5)), (x + 14 * k + 26 * e * k, y + 1, 5 * k * (1 - e * 1.5))], t, 5, .9, DUST_) if e < .5 else im
    return im
def s3(t): im, a = ground("c", fr(t, T3, 60), t); return air(puff(im, a, t - T3, ("f0", "f1", "f2", "f3"), 1.2), t)
def s4(t):
    im, a = ground("d", fr(t, T4, 60), t); return air(gulls(im, t, G1), t)
def s5(t): im, a = ground("e", fr(t, T5, 60), t); return air(im, t)
def s6(t):
    u = t - T6; i = fr(t, T6, 60); im, a = ground("f", i, t); d = ImageDraw.Draw(im); n = min(2, int(u / PD)); am = 2 + int(1.35 * n + 2 * min(1, (u - n * PD) / PD))
    for k in range(13):
        if abs(k - 6) <= am: x, y = a[f"r{k}"]; r = 2; d.ellipse([x - r - 1, y - r - 1, x + r + 1, y + r + 1], fill=INK); d.ellipse([x - r, y - r, x + r, y + r], fill=GOLD[1])
    e = u - n * PD
    if e < .35: x, y = a["push"]; im = L.streaks(im, x + 8, y, -8, 44, 9, 8 + 40 * e, 16 + 80 * e, n + 2, (GOLD[1], CREAM[2])) or im
    return air(im, t)
def s7(t):
    u = t - T7; i = fr(t, T7, 68); im, a = ground("g", i, t); d = ImageDraw.Draw(im)
    if u > .5:
        for k in range(14):
            x, y = a[f"b{k}"]; x2, y2 = a[f"b{k + 1}"]; d.line([x, y + 7, x + (x2 - x) * .5, y + 7], fill=INK, width=4); d.line([x, y + 7, x + (x2 - x) * .5, y + 7], fill=CREAM[2], width=2)
        P_ = [(a[f"d{k}"][0], a[f"d{k}"][1] + 7) for k in range(15)]; d.line(P_, fill=INK, width=6); d.line(P_, fill=GOLD[1], width=3)
    return air(im, t)
def s8(t):
    u = t - T8; i = fr(t, T8, 60); im = flat("h", i); a = A(K0("h", i)); x, y = a["crk"]; v = u - 2.0
    if 0 < u < 2.0 and (u % .3) < .16 and u > .4: im = L.debris(im, u % .3, 7, x, y, int(u / .3), (20, 80), (-170, -10), 160, .3, (INK, GOLD[1], CREAM[2])) or im
    if v > 0: im = L.debris(im, v, 34, x, y, 9, (80, 260), (-175, -5), 230, 1.6, (INK, RUST_, GOLD[1], CREAM[2])); im = L.streaks(im, x, y, 0, 360, 22, 10 + 160 * v, 24 + 260 * v, 3, (GOLD[1], CREAM[2])) or im if v < .3 else im
    return L.dust(im, t, 26, 5, 120, 620, -22, (CREAM[1], CREAM[2], GOLD[1]))
def flat(n, i):
    s = np.asarray(PP.seq(D, K0(n, i), None, 0)); b = np.zeros((H, W, 3), np.uint8); b[:] = WALL_; m = s[..., 3] > 0; b[m] = s[..., :3][m]; return Image.fromarray(b)
def s9(t): im, a = ground("i", fr(t, T9, 60), t); return air(gulls(im, t, G1), t)
WOOD_, WOOD2_, RUST_, WALL_ = (148, 92, 56), (196, 136, 84), (196, 90, 40), (96, 82, 84); DUST_ = ((150, 118, 88), (190, 160, 122), (222, 200, 164), (240, 226, 196)); PD = 20 / F; px_tone.KEEP.update(DUST_)

# ---------------- 글자(고정층) ----------------
def card(h, t, no, t0, small, large, c=INK, t1=None, hold="?"):
    px._NUM["34,326"] = no; k = pop(t, t0); d = px.sign(h, [34, 104 + k, 326, 188 + k], None); px.text(d, (190, 114 + k), small, INK, FB22, "mt"); on = t1 is None or t >= t1; k2 = pop(t, t1) if t1 is not None and on else 0; px.text(d, (180, 150 + k + k2), large if on else hold, c if on else L.RED, FB22, "mt")
at = lambda n, i, t, k: ep.at(t, *A(K0(n, i))[k])
def chip(h, t, t0, s, x=22, y=462): px.tag(h, (x, y + int(8 * (1 - out_cubic(seg(t, t0, t0 + .2))))), s)
def big(h, x, y, s, c, sc=2): L.title(h, int(x), int(y), s, c, sc)
def o1(h, t):
    card(h, t, 1, -1, "발을 맞췄는데", "다리가 무너졌다?", L.RED)
    if .02 < t < .5: big(h, 236, 356, "척!", GOLD[1])
def o2(h, t):
    u = t - T2; card(h, t, 2, T2 + .1, "영국 맨체스터 근처", "1831년 4월", L.RED, T2 + 1.0, f"{int(2026 - 195 * min(1, u))}년")
    if u > 1.7: tag(h, at("b", fr(t, T2, 60), t, "chn"), (24, 210), "쇠사슬로 매단 다리")
def o3(h, t):
    u = t - T3; card(h, t, 3, T3 + .1, "병사 70명 안팎", "발맞춰 척! 척!", L.RED); k = int(u / STEP); e = u - k * STEP
    if u > .5 and e < .42: big(h, (66, 238)[k % 2], 226 - 10 * out_cubic(min(1, e * 5)), "척!", GOLD[1], 3 if e < .08 else 2)
    if u > 2.2: chip(h, t, T3 + 2.2, "발을 맞추면 뭐가 달라질까?")
def o4(h, t):
    u = t - T4; card(h, t, 4, T4 + .1, "걸음마다 출렁임이", "점점 더 크게", L.RED); d = ImageDraw.Draw(h); n = 1 + int(8 * min(1, u / 3.4)); px.tag(h, (22, 444), "출렁임"); w = math.sin(u * 2 * math.pi / STEP)
    for k in range(9):
        x = 70 + 13 * k; hh = 6 + 3 * k; on = k < n; q = 2 * w * (k == n - 1); d.rectangle([x - 1, 460 - hh - q - 1, x + 10, 461], fill=INK); d.rectangle([x, 460 - hh - q, x + 9, 460], fill=((GOLD[1] if k < 6 else L.RED) if on else (120, 116, 108)))
def o5(h, t):
    u = t - T5; i = fr(t, T5, 60); card(h, t, 5, T5 + .1, "왜 발을 맞추면", "더 흔들릴까?", L.RED)
    for k, q in enumerate(("h1", "h2")):
        x, y = at("e", i, t, q); t0 = .55 + .22 * k
        if u > t0: g = out_cubic(min(1, (u - t0) * 4)); big(h, clamp(x, 40, 262), clamp(y - 6 - 22 * g + 3 * math.sin(u * 6 + k), 212, 420), "?", GOLD[1], 3 if u < t0 + .1 else 2)
    if u > 2.2: chip(h, t, T5 + 2.2, "그네랑 무슨 상관일까?")
def o6(h, t):
    u = t - T6; card(h, t, 6, T6 + .1, "그네도 박자 맞춰", "밀면 더 높이", L.RED); n = min(2, int(u / PD)); e = u - n * PD
    if e < .8: big(h, 82, 236 - 12 * out_cubic(min(1, e * 5)), ("하나!", "둘!", "셋!")[n], GOLD[1])
    if u > 2.9: tag(h, at("f", fr(t, T6, 60), t, "kid"), (196, 214), "점점 높이!")
def o7(h, t):
    u = t - T7; card(h, t, 7, T7 + .1, "박자가 맞으면 커진다", "이걸 공진이라 한다", L.RED, T7 + 1.9, "이름은?"); d = ImageDraw.Draw(h)
    if u > .7:
        x0, x1, y0 = 26, 290, 418; d.rectangle([x0 - 4, 380, x1 + 2, 456], fill=INK); d.rectangle([x0 - 2, 382, x1, 454], fill=(34, 40, 58)); [d.line([x, 384, x, 452], fill=(52, 60, 82)) for x in range(x0 + 14, x1, 22)]; d.line([x0, y0, x1, y0], fill=(96, 104, 128)); q = seg(u, .7, 3.9); X = np.arange(0, int((x1 - x0 - 4) * q)); Y = y0 - (3 + 25 * (X / 260) ** 1.3) * np.cos(2 * math.pi * X / 44)
        if len(X) > 2: d.line([(x0 + 2 + int(a_), int(b_)) for a_, b_ in zip(X, Y)], fill=GOLD[1], width=2)
        for k in range(6):
            x = x0 + 2 + 44 * k
            if x - x0 < 262 * q: d.rectangle([x - 1, 444, x + 5, 451], fill=L.RED); d.rectangle([x + 1, 440, x + 3, 444], fill=L.RED)
        d.fontmode = "1"; px.tag(h, (26, 361), "출렁임"); px.tag(h, (78, 361), "빨강 = 발소리")
    if u > 2.7: chip(h, t, T7 + 2.7, "군대 속 과학 더 보기는 프로필에")
def o8(h, t):
    u = t - T8; i = fr(t, T8, 60); card(h, t, 8, T8 + .1, "약한 볼트가 먼저", "똑! 끊어졌다", L.RED, T8 + 2.0, "금이 간다")
    if .5 < u < 2.0: tag(h, at("h", i, t, "crk"), (206, 420), "쇠사슬 끝 볼트")
    if 2.0 <= u < 2.8: big(h, 236, 236, "똑!", GOLD[1], 3 if u < 2.12 else 2)
    if u > 2.6: chip(h, t, T8 + 2.6, "흔들림이 더 빨리 끊었다")
def o9(h, t):
    u = t - T9; card(h, t, 9, T9 + .1, "그래서 다리 위에선", "발 깨기!" if u < 2.9 else "다시 맞추면?", L.RED)
    if .7 < u < 2.5: tag(h, at("i", fr(t, T9, 60), t, "sq"), (24, 300), "걸음 제각각")
    if .5 < u < 3.2:
        x0, x1, y0 = 26, 290, 416; d = ImageDraw.Draw(h); d.rectangle([x0 - 4, 384, x1 + 2, 456], fill=INK); d.rectangle([x0 - 2, 386, x1, 454], fill=(34, 40, 58)); [d.line([x, 388, x, 452], fill=(52, 60, 82)) for x in range(x0 + 14, x1, 22)]; q = seg(u, .5, 2.9); X = np.arange(0, int((x1 - x0 - 4) * q)); Y = y0 - 2.2 * np.sin(X / 5.3) * np.sin(X / 17.0)
        if len(X) > 2: d.line([(x0 + 2 + int(a_), int(round(b_))) for a_, b_ in zip(X, Y)], fill=GOLD[1], width=2)
        for x in (3, 17, 41, 49, 78, 96, 103, 131, 152, 160, 186, 199, 221, 243, 250):
            if x < 262 * q: d.rectangle([x0 + x - 1, 444, x0 + x + 5, 451], fill=L.RED); d.rectangle([x0 + x + 1, 440, x0 + x + 3, 444], fill=L.RED)
        px.tag(h, (26, 365), "발소리가 흩어지면 잠잠")
    if u > 3.4 and (u - 3.4) % STEP < .4: big(h, 236, 356, "척!", GOLD[1])
P1 = lambda t, ts, k=.05: sum(k * math.exp(-(t - a) * 9) for a in ts if t >= a)
CH = [T3 + STEP * k for k in range(1, 7)]
ep.scenes = [(0, s1, lambda t: (180, 380, 1.0 + P1(t, (.55,), .06) + .05 * seg(t, 1.0, T2)), o1), (T2, s2, lambda t: (180, 380, 1.0 + .05 * (1 - seg(t, T2, T2 + .7))), o2), (T3, s3, lambda t: (180, 380, z(t, T3, T4, 1.0, 1.04) + P1(t, CH, .018)), o3),
             (T4, s4, lambda t: (180, 370, z(t, T4, T5, 1.04, 1.0)), o4), (T5, s5, lambda t: (180, 370, z(t, T5, T6, 1.0, 1.06)), o5), (T6, s6, lambda t: (175, 380, 1.0 + P1(t, [T6 + PD * k + .02 for k in range(3)], .03) + .03 * seg(t, T6, T7)), o6),
             (T7, s7, lambda t: (180, 330, z(t, T7, T8, 1.05, 1.0)), o7), (T8, s8, lambda t: (170, 340, 1.0 + .05 * seg(t, T8, T8 + 2) + P1(t, (T8 + 2.0,), .08)), o8), (T9, s9, lambda t: (180, 380, 1.0), o9)]
ep.shakes = [(.05, 1), (.55, 3), (T2 + .7, 1)] + [(x, 1) for x in CH] + [(T4 + STEP * k, 1 + (k > 3)) for k in range(1, 7)] + [(T6 + PD * k + .02, 1) for k in range(3)] + [(T7 + 2.4, 1), (T7 + 3.0, 2), (T7 + 3.6, 2), (T8 + 2.0, 3)]
SFX = [(0, "clank"), (.05, "hit_crunch"), (.30, "whoosh_soft"), (.55, "boom"), (.62, "launch_roar"), (1.2, "clank"), (1.8, "pop_low"), (2.4, "clank"), (3.0, "whoosh_soft"), (T2, "whoosh_rise"), (T2 + .35, "clank"), (T2 + .7, "clank"), (T2 + 1.0, "coin_get"), (T2 + 1.7, "blip"), (T2 + 2.4, "pop_low"), (T2 + 3.0, "pop_low"), (T3 - .1, "whoosh_soft")]
SFX += [(x, "hit_crunch") for x in CH] + [(x + .05, "clank") for x in CH] + [(T3 + 2.2, "blip_soft"), (T4, "whoosh_soft")] + [(T4 + STEP * k, "pop_low") for k in range(1, 7)] + [(T4 + STEP * k + .28, "clank") for k in range(1, 7)] + [(T4 + 3.3, "buzz_down"), (T5, "whoosh_soft"), (T5 + .55, "pop_8bit"), (T5 + .77, "pop_8bit"), (T5 + 1.2, "pop_low"), (T5 + 1.8, "pop_low"), (T5 + 2.2, "blip"), (T5 + 3.0, "pop_low"), (T5 + 3.6, "tick")]
SFX += [(T6 + PD * k, "whoosh_rise") for k in range(3)] + [(T6 + PD * k + .1, "blip") for k in range(3)] + [(T6 + PD * k + .8, "whoosh_soft") for k in range(3)] + [(T6 + 2.9, "coin_get"), (T7, "whoosh_soft")] + [(T7 + .7 + .52 * k, "pop_low") for k in range(6)] + [(T7 + .95 + .52 * k, "clank") for k in range(6)] + [(T7 + 1.9, "jingle_up"), (T7 + 2.7, "blip_soft"), (T7 + 4.0, "whoosh_rise")]
SFX += [(T8, "whoosh_soft"), (T8 + .4, "clank"), (T8 + .7, "tick"), (T8 + 1.0, "clank"), (T8 + 1.3, "tick"), (T8 + 1.6, "clank"), (T8 + 1.8, "tick"), (T8 + 2.0, "zap"), (T8 + 2.02, "boom"), (T8 + 2.5, "clank"), (T8 + 2.7, "blip_soft"), (T8 + 3.3, "clank"), (T9, "whoosh_soft")] + [(T9 + .35 + .23 * k, "tick") for k in range(10)] + [(T9 + 1.1, "blip_soft"), (T9 + 2.8, "pop_low"), (T9 + 3.4, "hit_crunch"), (T9 + 3.45, "clank")]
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
