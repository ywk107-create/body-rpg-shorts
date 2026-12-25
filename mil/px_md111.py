"""MD111 이어도 해양과학기지 (화풍 v3, 34초) → out/MD111/MD111.mp4 + contact.png
사용: python mil/px_md111.py [--still 초…|--preview 초…]   (3D: mil/assets_px_ieodo.py·assets_px_map.py ty → out/MD111/px3)
흐름: 노을 바다 철탑 → 실제 해안선 지도 149km → 물속 암초 단면(4.6m) → 전체 76m → 태풍 속 자동 관측·위성 → 지도 위 태풍이 기지를 먼저 지남 → 노을 철탑. 기지 모양·태풍 길은 개략, 글자는 고정층."""
import math, os, sys
from functools import lru_cache
sys.path.insert(0, os.path.dirname(__file__))
import px; px.SAFE = True
import assets_px_map as MP
from px_kitb import *
D, T = "out/MD111/px3", 34.0; ep = K3.Ep("MD111", T, D); M = lru_cache(None)(lambda n: MP.View(D, n)); A = ep.anc
IEODO, MARADO = (125.18, 32.12), (126.27, 33.12)

# ---------------- 노을(또는 폭풍) 바다의 철탑 ----------------
@lru_cache(None)
def stm():
    q, mk, cls, lit = ep.spr("st"); a = np.array(q); sea = cls == "soil"; sh = sea & (lit < .42); a[sea, 3] = 0; a[YS < A("st")["hz"][1] - 400, 3] = 0; return Image.fromarray(a), sh
@lru_cache(None)
def dusk(n): return L.night(stm()[0] if n == "st" else ep.spr(n)[0])
def legs(im, t, k=1.0):
    e = A("st")
    for i in (2, 3, 1, 0): x, y = e[f"w{i}"]; s = math.sin(t * 2.1 + i * 1.7); im = L.foam(im, [(x + q * 7, y + 1 + abs(q) * .8, (6 - abs(q) * 1.1) * (1 + .35 * s) * k) for q in range(-3, 4)], t, 5 + i)
    return im
def s_open(t, night=False):
    e = A("st"); hz = e["hz"][1]; spr, sh = stm()
    im = L.cloud_row(L.sky(hz, 7, drift=t * 5, sun=(322, None)), hz - 26, t * 5, 31, 22, 6, 13, (K[1], K[2], K[3], K[4]), 30, 720, 60); im = L.ocean(im, hz, t, sun=318, swell=1.15, shade=sh); im = legs(im, t); im.paste(spr, (0, 0), spr); im = legs2(im, t)
    d = ImageDraw.Draw(im); x, y = e["lamp"]
    if t % 1.6 < .8: im = L.light_splash(im, (XS - x) ** 2 + (YS - y) ** 2 < 260, x, y, 17); d = ImageDraw.Draw(im); d.rectangle([x - 2, y - 2, x + 2, y + 2], fill=CREAM[2])
    for i in range(5):                                                                                   # 갈매기
        X = (40 + i * 67 + t * (9 + i * 2)) % (W + 40) - 20; Y = 262 + i * 17 % 48 + 6 * math.sin(t * .9 + i); f = int(t * 6 + i) % 4; w = (3, 1, -2, 1)[f]; d.line([X - 5, Y - w, X, Y, X + 5, Y - w], fill=CREAM[1] if i % 2 else S[1])
    return im
def legs2(im, t):
    e = A("st")
    for i in (1, 0): x, y = e[f"w{i}"]; u = (t * .42 + i * .37) % 1 * 2; im = L.spray(im, x + 2, y + 3, 11, 24, u, t, 6 + i)
    return im

# ---------------- 지도 ----------------
def arrow(im, v, a, b, u, t):
    p = [v.px(a[0] + (b[0] - a[0]) * i / 40, a[1] + (b[1] - a[1]) * i / 40, .7 * math.sin(math.pi * i / 40)) for i in range(int(40 * u) + 1)]; d = ImageDraw.Draw(im)
    g = [v.px(a[0] + (b[0] - a[0]) * i / 40, a[1] + (b[1] - a[1]) * i / 40) for i in range(int(40 * u) + 1)]
    if len(p) > 1: d.line(g, fill=L.Q[0], width=3); d.line([(x, y + 1) for x, y in p], fill=INK, width=4); px.dotted(d, p, 1, GOLD[1], 5, 3, t * 14); d.ellipse([p[-1][0] - 3, p[-1][1] - 3, p[-1][0] + 3, p[-1][1] + 3], fill=CREAM[2], outline=INK)
    return im
def mark(im, v, p, t, c):
    x, y = v.px(*p); d = ImageDraw.Draw(im)
    for k in range(2): r = (t * .7 + k * .5) % 1; d.ellipse([x - 4 - r * 14, y - 2 - r * 9, x + 4 + r * 14, y + 2 + r * 9], outline=c)
    for s in (-3, 3): d.line([x + s, y, x + s * .6, y - 12], fill=INK, width=3); d.line([x + s, y, x + s * .6, y - 12], fill=S[1])
    d.rectangle([x - 6, y - 17, x + 6, y - 12], fill=CREAM[1], outline=INK); d.line([x + 2, y - 18, x + 2, y - 24], fill=CREAM[2]); d.rectangle([x + 1, y - 26, x + 3, y - 24], fill=c); return im
def s_map(t):
    v = M("ty"); im = v.frame(t, .5); im = mark(im, v, IEODO, t, GOLD[1]); return arrow(im, v, MARADO, IEODO, out_cubic(seg(t, 3.0, 4.2)), t)
def typhoon(im, v, lon, lat, r, t):
    X, Y = v.xy(lon, lat); dx, dy = v.u - X, v.v - Y; rr = np.hypot(dx, dy) / r; th = np.arctan2(dy, dx)
    def f(ox, oy):
        q = np.hypot(dx + ox, dy + oy) / r; h = np.arctan2(dy + oy, dx + ox); ph = h + 2.3 * np.log(q + .10) - t * .9; n = MP._sea_at(q * np.cos(ph) * 17 + 300, q * np.sin(ph) * 9 + 200, 81) * .6 + MP._sea_at(q * np.cos(ph) * 44 + 300, q * np.sin(ph) * 24 + 200, 82) * .4
        return (1.12 - q) * 1.0 + .34 * np.cos(2 * ph) * np.clip(q * 2.2, 0, 1) + (n - .5) * 1.25 - np.clip(1 - q / .085, 0, 1) * 4
    b = f(0, 0); sh = f(.25, .3) > .45; im = put(im, L.Q[0], sh & (rr < 1.6) & (BT < .7)); on = (b > .25 + BT * .35) & (rr < 1.6); lit = np.clip(.42 + (b - f(.10, .07)) * .9 + b * .22, 0, 1); return put(im, L.steps(lit, (K[1], K[2], S[1], CREAM[1], CREAM[2]), .5), on)
def tpos(t): u = seg(t, 24, 29.6); return 126.9 - 1.72 * math.sin(u * 2.0), 27.6 + 5.6 * u ** .95
def s_ty(t):
    v = M("ty"); im = v.frame(t, .2); d = ImageDraw.Draw(im); pts = [v.px(*tpos(24 + q * .16)) for q in range(60)]; pts2 = [v.px(125.2 + q * .10, 33.2 + q * .10) for q in range(24)]; px.dotted(d, pts, 1, K[4], 4, 5, t * 12)
    im = typhoon(im, v, *tpos(t), 2.35, t); im = mark(im, v, IEODO, t, L.RED if t > 26.6 else GOLD[1])
    return L.streaks(im, *v.px(*tpos(t)), int(t * 90) % 360, 180, 14, 60, 120, int(step(t, 12) * 12), (S[1], CREAM[1]))

# ---------------- 물속 단면 ----------------
@lru_cache(None)
def sub(n):
    """물 아래 부분만 물빛, 물 위는 노을빛"""
    sy = A(n)["sea"][1]; q = ep.spr(n, grime=.14)[0]; w = np.array(L.wet(q, .52)); a = np.array(q); a[sy:] = w[sy:]; return Image.fromarray(a)
def fish(im, t, x, y, n, seed, sp=16, c=(L.Q[0], L.Q[3])):
    d = ImageDraw.Draw(im); rn = random.Random(seed)
    for i in range(n):
        X = (x + rn.uniform(-60, 60) - t * sp * rn.uniform(.8, 1.2)) % (W + 60) - 30; Y = y + rn.uniform(-26, 26) + 5 * math.sin(t * 1.4 + i); f = int(t * 8 + i) % 2; d.polygon([(X - 5, Y), (X, Y - 2), (X + 4, Y), (X, Y + 2)], fill=c[1] if i % 3 else CREAM[1], outline=c[0]); d.polygon([(X + 4, Y), (X + 7, Y - 2 - f), (X + 7, Y + 2 - f)], fill=c[1])
    return im
def water_sec(t, n, seed):
    sy = A(n)["sea"][1]; hz = sy - 8; im = L.cloud_row(L.sky(hz, seed, drift=t * 5), hz - 18, t * 5, 31, 18, 5, 11, (K[1], K[2], K[3], K[4]), 30, 720, 60); im = L.ocean(im, hz, t, y1=sy + 6); return L.under(im, sy, t, .5, 320), sy
def surf(im, sy, t):
    """앞쪽 수면 선(물 위로 겹치는 물마루)"""
    wv = sy + 2.4 * np.sin(XS[0] / 17 + t * 1.6) + 1.6 * np.sin(XS[0] / 7.3 - t * 2.3); u = YS - wv[None]; im = put(im, L.Q[2], (u >= 0) & (u < 5) & (BT < .5)); return put(im, CREAM[2], (u >= 0) & (u < 1.6))
def s_reef(t):
    im, sy = water_sec(t, "reef", 5); im = fish(im, t, 120, 470, 9, 3, 13); im = put(im, L.SEA[1], (YS > sy + 60) & (YS > 560 + 20 * L.fbm(XS / 40, XS * 0, 3)) & (BT < .5)); q = sub("reef"); im.paste(q, (0, 0), q); im = fish(im, t, 260, 400, 14, 8, 22)
    for i, x in enumerate((70, 300)): im = L.bubbles(im, t, x, 600, sy + 8, 14, 9, 4 + i, 42)
    return L.dust(surf(im, sy, t), t, 34, 8, sy + 20, 620, -9, (L.Q[2], L.Q[3]))
def s_all(t):
    im, sy = water_sec(t, "all", 5); im = fish(im, t, 60, 470, 9, 5, 12); q = sub("all"); im.paste(q, (0, 0), q); im = L.bubbles(im, t, 176, 500, sy + 6, 16, 26, 4, 34); im = fish(im, t, 280, 440, 12, 9, 18); return L.dust(surf(im, sy, t), t, 34, 8, sy + 20, 620, -9, (L.Q[2], L.Q[3]))

# ---------------- 태풍 속 무인 관측 → 위성 ----------------
def rain(im, t, n=150, seed=3, ln=20):
    d = ImageDraw.Draw(im); rn = random.Random(seed)
    for i in range(n):
        sp = rn.uniform(520, 760); y = (rn.uniform(0, 760) + t * sp) % 760 - 60; x = (rn.uniform(0, 460) - t * sp * .42) % 460 - 40; q = ln * sp / 640; d.line([x, y, x - q * .42, y + q], fill=(S[1], L.Q[2], L.Q[3])[i % 3])
    return im
def flash(t): return max((1 - abs(t - q) / .12 for q in (17.7, 19.6, 21.9) if abs(t - q) < .12), default=0)
def s_storm(t):
    e = A("st"); hz = e["hz"][1]; im = L.night_sky(hz, 5, drift=t * 40, moon=None, stars=0, t=t); im = L.cloud_row(im, 40, t * 46, 51, 90, 20, 44, (K[0], K[1], K[2], S[1]), 34, 720, 120, -.12); im = L.cloud_row(im, 150, t * 62, 57, 60, 14, 30, (K[0], K[1], K[2], S[1]), 34, 720, 60, -.16)
    im = L.ocean(im, hz, t * 1.5, dx=t * 12, sun=-400, swell=1.25); a = np.array(im); g = YS > hz; wv = np.sin(YS / 22 + XS / 90 - t * 2.6) + (L.fbm(XS / 30 + t * .6, YS / 9 - t * .8, 9, 3) - .5) * 4; cr = g & (wv > 1.62); a[cr & (BT < .75)] = L.Q[3]; a[cr & (wv > 2.0)] = CREAM[1]; im = Image.fromarray(a)
    im = legs(im, t * 1.6, 1.7); im.paste(dusk("st"), (0, 0), dusk("st")); fl = flash(t)
    if fl > 0: q, lit = ep.spr("st")[0], ep.spr("st")[3]; im = L.put(im, np.asarray(q)[..., :3], (np.asarray(stm()[0])[..., 3] > 0) & (np.clip(lit, 0, 1) * fl > BT * .8)); im = put(im, S[1], (YS < hz) & (YS > 60) & (np.asarray(stm()[0])[..., 3] == 0) & (L.fbm(XS / 40, YS / 14, 4) * fl > .45 + BT * .2))
    for i in (1, 0, 2): x, y = e[f"w{i}"]; im = L.spray(im, x + 2, y + 4, 20, 64, (t * .55 + i * .31) % 1 * 2, t, 6 + i, .4)
    x, y = e["lamp"]; im = L.light_splash(im, YS > 0, x, y, 12 + 3 * math.sin(t * 6), k=.8); return rain(im, t)
def s_deck(t):
    i = int(t * 12) % 6; n = f"dk{i:03d}"; e = A(n); hz = clamp(e["hz"][1], 300, 560); im = L.night_sky(hz, 5, drift=t * 36, moon=None, stars=0, t=t); im = L.cloud_row(im, 90, t * 50, 51, 90, 20, 44, (K[0], K[1], K[2], S[1]), 34, 720, 200, -.10); im = L.ocean(im, hz, t * 1.5, dx=t * 12, sun=-400, swell=1.7); q = dusk(n); im.paste(q, (0, 0), q)
    fl = flash(t)
    if fl: im = L.firelight(im, ep.spr(n)[0], ep.spr(n)[3], fl * .8)
    x, y = e["lamp"]; im = L.light_splash(im, YS > 0, x, y, 34 + 6 * math.sin(t * 6), k=.9); X, Y = e["dish"]; sx, sy = 238, 236 + int(3 * math.sin(t))
    if t > 20.9:                                                                                          # 접시 → 위성 전파
        d = ImageDraw.Draw(im); vx, vy = sx - X, sy + 30 - Y; ln = math.hypot(vx, vy); an = math.degrees(math.atan2(vy, vx))
        for k in range(6):
            r = ((t - 20.9) * .5 + k / 6) % 1
            if r < (t - 20.9) * 1.2: cx, cy = X + vx * r, Y + vy * r; R_ = 7 + 9 * r; d.arc([cx - R_, cy - R_, cx + R_, cy + R_], an - 45, an + 45, fill=INK, width=5); d.arc([cx - R_, cy - R_, cx + R_, cy + R_], an - 45, an + 45, fill=GOLD[1], width=3)
    im = rain(im, t); g = np.asarray(SAT()); im.paste(SAT(), (sx - SAT().width // 2, sy - SAT().height // 2), SAT()); return im
@lru_cache(None)
def SAT():
    import px_kitb as KB; return KB.mini(ep, "sat", 132)

# ---------------- 카메라·글자 ----------------
def c_open(t): u = in_cubic(seg(t, 2.2, 2.6)); return 185, 330 + 60 * u, 1.10 - .06 * out_cubic(seg(t, 0, 1)) + .9 * u
def c_map(t): return 165, 330, 1.40 - .28 * out_cubic(seg(t, 2.6, 3.4)) + .04 * seg(t, 3.4, 5.2)
def c_reef(t): u = in_out(seg(t, 7.7, 8.6)); return 180 - 6 * u, 330 - 24 * u, 1.12 - .10 * out_cubic(seg(t, 5.2, 6.2)) + .26 * u
def c_all(t): return 180, 330, 1.5 - .48 * out_cubic(seg(t, 11, 12.2)) + .05 * seg(t, 12.2, 17)
def c_storm(t): return 182 + 4 * math.sin(t * 1.3), 330 + 5 * math.sin(t * 1.9), 1.06 + .03 * math.sin(t * .8) + 1.0 * in_cubic(seg(t, 19.9, 20.4))
def c_deck(t): return 180 + 2 * math.sin(t * 1.3), 320 + 3 * math.sin(t * 1.9), 1.10 - .06 * out_cubic(seg(t, 20.4, 21.4)) + .03 * seg(t, 21.4, 24)
def c_ty(t): return 172, 330, 1.14 - .08 * out_cubic(seg(t, 24, 25)) + .06 * seg(t, 25, 29.6)
def c_end(t): return 185, 330, 1.14 - .06 * seg(t, 29.6, 33) + .02 * seg(t, 33, T)
def o_open(h, t):
    if t < 2.3: lines(h, t, 0, "바다 위 철탑, 그런데 발밑에", "섬이 없다?", GOLD[1])
def o_map(h, t):
    n = int(round(149 * out_cubic(seg(t, 2.8, 4.2)))); title(h, 180, 112, "마라도에서", CREAM[1], 1); r = title(h, 160, 142, str(n), GOLD[1], 3, w=3); title(h, r[2] + 28, r[3] - 26, "km", CREAM[2], 1); v = M("ty")
    K3.tag(h, ep.at(t, *v.px(*MARADO)), (222, 268), "마라도"); K3.tag(h, ep.at(t, *v.px(*IEODO)), (36, 440), "이어도 해양과학기지")
def o_reef(h, t):
    e = A("reef"); p = ep.at(t, *e["peak"]); s = ep.at(t, 0, e["sea"][1])
    if t < 8: lines(h, t, 5.3, "섬이 아니라", "물속 암초", GOLD[1]); K3.tag(h, (p[0] + 14, p[1] + 26), (212, 268), "이어도")
    else:
        title(h, 180, 112, "가장 얕은 곳도 수면 아래", CREAM[1], 1); r = title(h, 160, 142, f"{4.6 * out_cubic(seg(t, 8, 8.6)):.1f}", GOLD[1], 3, w=3); title(h, r[2] + 22, r[3] - 28, "m", CREAM[2], 1); d = ImageDraw.Draw(h); x = p[0] - 34; u = out_cubic(seg(t, 8.5, 9)); y1 = s[1] + (p[1] - s[1]) * u
        for w, c in ((5, INK), (1, GOLD[1])): d.line([x, s[1], x, y1], fill=c, width=w); d.line([x - 6, s[1], x + 6, s[1]], fill=c, width=w); d.line([x - 6, y1, x + 6, y1], fill=c, width=w)
def o_all(h, t):
    e = A("all"); X = e["top"][0] - 104; a, b, c = (ep.at(t, X, e[k][1]) for k in ("top", "sea", "bed")); d = ImageDraw.Draw(h); n = int(round(40 * out_cubic(seg(t, 11.4, 12.3)) + 36 * out_cubic(seg(t, 12.6, 13.5))))
    def bar(p, q, u, col):
        y = p[1] + (q[1] - p[1]) * u
        for w, k in ((5, INK), (2, col)): d.line([p[0], p[1], p[0], y], fill=k, width=w); d.line([p[0] - 6, p[1], p[0] + 6, p[1]], fill=k, width=w); d.line([p[0] - 6, y, p[0] + 6, y], fill=k, width=w)
    if t < 14.6: title(h, 72, 112, "전체 높이", CREAM[1], 1); r = title(h, 64, 142, str(n), GOLD[1], 3, w=3); title(h, r[2] + 20, r[3] - 28, "m", CREAM[2], 1)
    else: title(h, 180, 112, "2003년 6월 설치", CREAM[1], 1); r = title(h, 168, 142, "3,400", GOLD[1], 2); title(h, r[2] + 18, r[3] - 24, "t", CREAM[2], 1)
    if t >= 14.6: return
    if t >= 11.4: bar(c, b, out_cubic(seg(t, 11.4, 12.3)), CREAM[2]); px.tag(h, (int(c[0]) - 82, int((b[1] + c[1]) / 2)), "물 아래 40m")
    if t >= 12.6: bar(b, a, out_cubic(seg(t, 12.6, 13.5)), GOLD[1]); px.tag(h, (int(c[0]) - 70, int((a[1] + b[1]) / 2)), "물 위 36m", ramp=GOLD)
def o_storm(h, t):
    if t < 20.1: lines(h, t, 17.1, "태풍이 지나는 길목", "사람 없이 관측", CREAM[2])
def o_deck(h, t):
    title(h, 116, 112, "관측 자료는", CREAM[1], 1); title(h, 116, 140, "위성으로", GOLD[1], 2)
    if t >= 21.4: px.tag(h, (24, 440), "바람"); px.tag(h, (62, 440), "파도"); px.tag(h, (100, 440), "수온", ramp=GOLD)
def o_ty(h, t):
    title(h, 180, 112, "태풍이 육지에 닿기", CREAM[1], 1); r = title(h, 148, 142, "8~12", GOLD[1] if t >= 25.6 else CREAM[1], 3, w=3); title(h, r[2] + 40, r[3] - 26, "시간 전", CREAM[2], 1); v = M("ty"); K3.tag(h, ep.at(t, *v.px(*IEODO, .3)), (28, 262), "이어도 기지"); K3.tag(h, ep.at(t, *v.px(126.55, 33.38, .2)), (232, 262), "제주")
    if t >= 26.8: px.tag(h, (28, 446), "먼저 만나 먼저 알린다", ramp=GOLD)
def o_end(h, t): lines(h, t, 29.7, "이어도는", "섬이 아니다", GOLD[1])
ep.scenes = [(0, s_open, c_open, o_open), (2.6, s_map, c_map, o_map), (5.2, s_reef, c_reef, o_reef), (11.0, s_all, c_all, o_all), (17.0, s_storm, c_storm, o_storm), (20.4, s_deck, c_deck, o_deck), (24.0, s_ty, c_ty, o_ty), (29.6, s_open, c_end, o_end)]
ep.shakes = [(8.6, 2), (13.5, 2), (14.6, 3)]; CAPS = ep.caps; _f = ep.frame
def frame(t): return _f(t)
ep.frame = frame                                                                                 # 여러 프로세스로 나눠 그리려면 이 파일의 frame이어야 함
SFX = [(0.0, "whoosh_soft"), (0.05, "pop_low")] + [(0.2 + i * 0.1, "tick") for i in range(10)] + [(1.2, "clank"), (2.6, "blip"), (3.2, "blip_soft"), (4.2, "whoosh_rise"), (5.2, "pop_low"), (5.4, "whoosh_soft"), (6.0, "pop_8bit")] + \
      [(8.0, "pop_low")] + [(8.05 + i * 0.1, "tick") for i in range(5)] + [(8.6, "hit_crunch"), (9.0, "pop_8bit"), (10.8, "whoosh_soft"), (11.0, "pop_low")] + \
      [(11.4 + i * 0.25, "tick") for i in range(4)] + [(12.4, "blip")] + [(12.6 + i * 0.25, "tick") for i in range(4)] + [(13.5, "clank"), (13.52, "coin_get"), (14.6, "hit_crunch"), (14.62, "boom"), (15.0, "blip")] + \
      [(16.8, "whoosh_soft"), (17.0, "pop_low"), (17.7, "boom"), (18.6, "pop_8bit"), (19.6, "boom"), (20.4, "pop_low"), (20.9, "zap"), (21.4, "radar_ping"), (22.4, "radar_ping")] + \
      [(23.8, "whoosh_soft"), (24.0, "pop_low"), (25.6, "hit_crunch"), (25.8, "lock_beep"), (26.6, "blip"), (28.0, "blip_soft"), (29.4, "whoosh_soft"), (29.8, "pop_low"), (30.3, "jingle_up")]
if __name__ == "__main__": ep.run(SFX, "ocean")
