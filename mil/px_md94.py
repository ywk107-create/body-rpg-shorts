"""MD94 대성동 자유의 마을 (픽셀 v3, 36초) → out/MD94/MD94.mp4 + contact.png
사용: python mil/px_md94.py [--warm | --still 초… | --preview 초…]   (3D = mil/assets_px_dsd.py, 지도 = mil/assets_px_map.py wide·mid, 서명 = assets_px_truce.py sign → out/MD94/px3)
흐름: 가을 논 사이 마을 → 실제 해안선 입체 지도에서 비무장지대로 → 마을로 내려감 → 1953 정전협정 → 남북 한 곳씩 → 남은 주민 → 추수 → 학교 → 99.8m 게양대 → 165m와 나란히 → 첫 장면
사실·출처는 mil/specs/MD94.json. 마을 배치·지형·휴전선은 개략, 경비 시설은 그리지 않음, 깃발은 무늬 없는 천."""
import math, os, sys
from functools import lru_cache
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px, px_ppl as PP, px_eset as G, assets_px_map as MP
from px_kit3 import Ep, pop, tag
from px import W, H, INK, CREAM, GOLD, FB11, FB22, text, big, sign, chip, seg, in_out, out_cubic, out_back, clamp
import px_tone; px_tone.day()                                                   # 밝은 톤(사용자 확정 2026-12-25)
L = PP.setup(); K, S = L.K, L.S; px.SAFE = True
D, T = "out/MD94/px3", 36.0
ep = Ep("MD94", T, D, 56)
MA, MB, VI, J, P, V_, F, SC, MS, TW, Q = 3.4, 5.2, 7.6, 9.8, 12.8, 16.0, 19.2, 22.6, 25.8, 29.2, 32.6
N = dict(town=60, pair=44, farm=24, school=44, mast=48, two=48, sign=24)
def kw(n, i): return dict(hz=int(clamp(G.anc(D, n, i)["hz"][1], -400, 620)), grain=G.LAND) if n != "sign" else dict(hz=60)
def lay(n, i): return G.lay(D, n, int(clamp(i, 0, N[n] - 1)), **kw(n, int(clamp(i, 0, N[n] - 1))))
DY = dict(mast=58, two=34, school=26)                                       # 깃발·시계가 간판 아래로 오게 내리는 칸 수
def an(n, i, k): p = G.anc(D, n, int(clamp(i, 0, N[n] - 1)))[k]; return p[0], p[1] + DY.get(n, 0)
def shot(n, i, t):
    i = int(clamp(i, 0, N[n] - 1)); y = DY.get(n, 0); im = G.daysky(G.anc(D, n, i)["hz"][1] + y, t); q = lay(n, i); im.paste(q, (0, y), q); return im
def drift(im, t, k=1.0):
    """마을 위로 천천히 지나가는 구름 그림자(디더)"""
    v = L.flow(t * 22, 120, 60, 77); m = (v > .57) & (L.YS > 150) & (L.BT < .42 * k); a = np.array(im); a[m] = (a[m] * .72).astype(np.uint8); return Image.fromarray(a)
def birds(im, t, y0=230, n=5, seed=2):
    d = ImageDraw.Draw(im); rn = np.random.RandomState(seed)
    for k in range(n): x = (rn.uniform(0, 420) + t * rn.uniform(16, 24)) % 420 - 30; y = y0 + rn.uniform(-26, 26) + 4 * math.sin(t + k); f = 3 * math.sin(t * 8 + k * 2); d.line([x - 5, y - f, x - 1, y, x + 1, y, x + 5, y - f], fill=INK if k % 2 else (62, 62, 70), width=2)
    return im
def s_town(t): return birds(drift(shot("town", t * 11, t), t), t, 250)
def s_vil(t): return birds(drift(shot("town", 22 + (t - VI) * 16, t), t), t, 250)
def s_stay(t): u = (t - V_) * 10; j = u % 28; return birds(drift(shot("town", 59 - (j if j < 14 else 28 - j), t), t), t, 250)
def s_end(t): return birds(drift(shot("town", 40 - (t - Q) * 12, t), t), t, 250)
def s_pair(t): return birds(drift(shot("pair", (t - P) * 13, t), t), t, 240)
def s_farm(t): return L.dust(birds(shot("farm", int(t * 10) % 24, t), t, 196, 6), t, 26, 5, 250, 600, 20, (K[4], K[5], CREAM[2]))
def s_school(t): return birds(shot("school", (t - SC) * 12.6, t), t, 214, 4)
def s_mast(t): return birds(drift(shot("mast", (t - MS) * 13, t), t, .6), t, 250, 6)
def s_two(t): return birds(drift(shot("two", (t - TW) * 13, t), t, .6), t, 300, 5)
def s_sign(t):
    i = int((t - J) * 9) % 24; im = Image.new("RGB", (W, H), K[0]); q = lay("sign", i); im.paste(q, (0, 0), q); return L.dust(im, t, 14, 4, 120, 420, -7, (K[4], CREAM[1], S[1]))
view = lru_cache(None)(lambda n: MP.View(D, n))
MDL = ((126.05, 37.74), (126.68, 37.77), (126.68, 37.96), (127.0, 38.02), (127.2, 38.25), (127.5, 38.3), (127.9, 38.3), (128.1, 38.33), (128.3, 38.55), (128.37, 38.62))
VL = (126.68, 37.94)
def smooth(P_):
    P_ = np.array(P_, float)
    for _ in range(3): q = np.empty((2 * len(P_), 2)); q[0::2] = P_ * .75 + np.roll(P_, -1, 0) * .25; q[1::2] = P_ * .25 + np.roll(P_, -1, 0) * .75; P_ = np.vstack([P_[:1], q[:-2], P_[-1:]])
    return P_
def mapf(n, t, w):
    v = view(n); im = v.frame(t); q = np.array([v.px(a, b, .05) for a, b in smooth(MDL)]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; m = Image.new("L", (W, H)); ImageDraw.Draw(m).line([tuple(p) for p in q], fill=255, width=w, joint="curve")
    b = (np.asarray(m) > 0); im = L.put(im, (232, 176, 48), b & (L.BT < .30 + .14 * math.sin(t * 4))); d = ImageDraw.Draw(im)
    for k, r in enumerate(np.arange(0, s[-1], 6)):
        if k % 2 == 0: x, y = np.interp(r, s, q[:, 0]), np.interp(r, s, q[:, 1]); d.rectangle([x - 2, y - 2, x + 2, y + 2], fill=INK); d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=(232, 92, 60))
    return im
def s_ma(t): return mapf("wide", t, 5)
def s_mb(t):
    im = mapf("mid", t, 17); x, y = view("mid").px(*VL, .05); r = 9 + 6 * ((t * 1.3) % 1); ImageDraw.Draw(im).ellipse([x - r, y - r * .6, x + r, y + r * .6], outline=CREAM[2]); PP.pin(im, x, y, PP.PM["red"][1], 26, out_back(seg(t, MB + .3, MB + .7))); return im

# ---------------- 글자(고정층) ----------------
def card(h, t, t0, small, large, box=(50, 104, 310, 180)): y = pop(t, t0); sign(h, [box[0], box[1] + y, box[2], box[3] + y], small); large and text(ImageDraw.Draw(h), (180, 138 + y), large, INK, FB22, "mt"); return y
def num(h, t, t0, small, s, u, x=165, pre=None):
    y = pop(t, t0); sign(h, [50, 104 + y, 310, 188 + y], small); b = big(h, (x, 157 + y), s, GOLD[1], scale=2); d = ImageDraw.Draw(h); text(d, (b[2] + 7, b[3] - 24), u, INK, FB22); pre and text(d, (b[0] - 8, b[3] - 24), pre, INK, FB22, "ra")
def at(t, p): return ep.at(t, *p)
def ov_a(h, t): card(h, t, 0, "이런 마을이 있다", "세금도 군대도 면제?")
def ov_ma(h, t): card(h, t, MA, "사람이 사는 마을이", "비무장지대 안에"); t > MA + .5 and tag(h, at(t, view("wide").px(127.9, 38.3, .05)), (222, 236), "휴전선(개략)")
def ov_mb(h, t):
    t < J and card(h, 99, MA, "사람이 사는 마을이", "비무장지대 안에") if t < 6.6 else num(h, t, 6.6, "판문점에서", "1", "km", 172, "약")
    x, y = at(t, view("mid").px(*VL, .05)); t > MB + .5 and tag(h, (x, y - 26), (int(clamp(x + 30, 20, 220)), int(clamp(y - 70, 200, 440))), "대성동")
def ov_v(h, t): num(h, 99, 6.6, "판문점에서", "1", "km", 172, "약"); i = 22 + (t - VI) * 16; tag(h, at(t, an("town", i, "v")), (30, 432), "대성동 자유의 마을"); chip(h, (184, 468), "마을 모습은 개략")
def ov_j(h, t): y = pop(t, J); sign(h, [50, 104 + y, 310, 188 + y], "정전협정"); d = ImageDraw.Draw(h); text(d, (66, 142 + y), "1953년", INK, FB22); big(h, (222, 158 + y), "7.27", GOLD[1], scale=2)
def ov_p(h, t):
    card(h, t, P, "비무장지대 안 민간 마을", "남 1곳 · 북 1곳"); i = (t - P) * 13
    if t > P + .6: x, y = at(t, an("pair", i, "s")); tag(h, (x, y), (30, int(y) + 60), "남: 대성동")
    if t > P + 1.3: x, y = at(t, an("pair", i, "n")); tag(h, (x, y), (int(clamp(x - 20, 150, 224)), int(y) + 44), "북: 기정동")
def ov_s(h, t): num(h, t, V_, "그대로 남은 주민 30세대", str(int(160 * out_cubic(seg(t, V_, V_ + 1.2))) or 1), "여 명", 142)
def ov_f(h, t): card(h, t, F, "주민 대부분은 농사", "쌀과 콩")
def ov_c(h, t): num(h, t, SC, "대성동초등학교 정식 개교", "1968", "년", 160)
def ov_m(h, t): num(h, t, MS, "1982년 1월 세운 국기게양대", f"{99.8 * out_cubic(seg(t, MS, MS + 1.5)):.1f}", "m", 160)
def ov_t(h, t):
    y = pop(t, TW); sign(h, [50, 104 + y, 310, 180 + y], "두 마을의 게양대"); d = ImageDraw.Draw(h); text(d, (180, 138 + y), "99.8m  <  165m", INK, FB22, "mt"); i = (t - TW) * 13
    for k0, k1, dx, s, c, t0 in (("a0", "a", -20, "대성동 99.8m", GOLD[1], .3), ("c0", "c", 20, "기정동 165m", CREAM[2], .9)):
        u = out_cubic(seg(t, TW + t0, TW + t0 + .9))
        if u > 0:
            x0, y0 = at(t, an("two", i, k0)); _, y1 = at(t, an("two", i, k1)); x = int(clamp(x0 + dx, 22, 290)); y1 = y0 + (y1 - y0) * u; d.line([x, y0, x, y1], fill=INK, width=4); d.line([x, y0, x, y1], fill=c, width=2)
            for yy in (y0, y1): d.line([x - 5, yy, x + 5, yy], fill=c, width=2)
            u > .8 and px.tag(h, (int(clamp(x0 - 50, 20, 200)), min(int(y0) + 14, 462)), s)
def ov_q(h, t): card(h, t, Q, "세금·군대 면제, 대신", "DMZ 생활이라면?")
z = lambda a, b, z0, z1, cx=180, cy=330: (lambda t: (cx, cy, z0 + (z1 - z0) * in_out(seg(t, a, b))))
def cma(t): v = view("wide").px(*VL, .05); u = in_out(seg(t, MA + .3, MB)); return 180 + (v[0] - 180) * u, 320 + (v[1] + 20 - 320) * u, 1 + 1.4 * u ** 1.4
def cmb(t): v = view("mid").px(*VL, .05); u = in_out(seg(t, MB, VI)); return v[0], v[1] - 10 * (1 - u), 1.0 + 1.5 * u ** 1.5
ep.scenes = [(0, s_town, z(0, MA, 1.20, 1.13, 206, 284), ov_a), (MA, s_ma, cma, ov_ma), (MB, s_mb, cmb, ov_mb), (VI, s_vil, z(VI, J, 1.12, 1.18, 185, 286), ov_v), (J, s_sign, z(J, P, 1.10, 1.0, 180, 360), ov_j), (P, s_pair, z(P, V_, 1.0, 1.06, 180, 380), ov_p), (V_, s_stay, z(V_, F, 1.12, 1.24, 170, 390), ov_s),
    (F, s_farm, z(F, SC, 1.0, 1.08, 170, 330), ov_f), (SC, s_school, z(SC, MS, 1.0, 1.05, 180, 330), ov_c), (MS, s_mast, z(MS, TW, 1.05, 1.0, 190, 305), ov_m), (TW, s_two, z(TW, Q, 1.0, 1.04, 170, 360), ov_t), (Q, s_end, z(Q, T, 1.13, 1.20, 206, 284), ov_q)]
ep.blend = .3
tk = lambda a, b, d: [(round(a + i * d, 2), "tick") for i in range(int((b - a) / d))]
SFX = [(0.0, "whoosh_soft"), (1.0, "blip"), (1.9, "blip"), (2.7, "blip"), (MA, "whoosh_rise"), (MA + .5, "blip"), (MB, "whoosh_soft"), (MB + .4, "clank"), (6.6, "pop_low"), (VI, "whoosh_soft"), (VI + .9, "blip"), (VI + 1.6, "blip"), (J, "pop_low"), (P, "whoosh_soft"), (P + .6, "pop_low"), (P + 1.3, "pop_low"), (P + 2.2, "blip"), (V_, "pop_low"), (V_ + 1.3, "coin_get"), (V_ + 2.2, "blip"), (F, "whoosh_soft"), (SC, "pop_low"), (SC + 1.4, "coin_get"), (MS, "whoosh_rise"), (MS + 1.5, "lock_beep"), (MS + 2.4, "blip"), (TW, "whoosh_soft"), (TW + 1.1, "clank"), (TW + 1.8, "clank"), (TW + 2.6, "blip"), (Q, "whoosh_soft"), (Q + .9, "blip"), (Q + 2, "coin_get")] + tk(J + .3, P, .45) + tk(V_ + .1, V_ + 1.2, .1) + tk(F + .2, SC, .6) + tk(SC + .3, MS, .5) + tk(MS + .1, MS + 1.5, .1) + tk(TW + .3, TW + 1.8, .15)
frame = ep.frame
if __name__ == "__main__":
    if "--warm" in sys.argv: G.warm([(D, n, i, kw(n, i)) for n in N for i in range(N[n])])
    else: ep.run(SFX, "horizon")
