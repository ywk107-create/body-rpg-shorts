"""MD71 대한민국 동서남북 끝 (픽셀 v3, 36초, 밝은 톤) → out/MD71/MD71.mp4 + contact.png
사용: python mil/px_md71.py [--preview 초 초 …]   (3D = mil/assets_px_edge.py → out/MD71/px3)
흐름: 한반도 입체 지도와 핀 4개 → 제주로 내려가 마라도 한 바퀴 → 동해를 건너 독도 → 압록강 어귀 비단섬 → 온성 → 전체 지도(남북 약 10도·동서 약 8도, 약 1,100km) → 첫 장면으로 이어짐
사실·출처는 mil/specs/MD71.json. 글자는 모두 고정층."""
import math, os, sys
from functools import lru_cache
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px
import px_tone; px_tone.day()                                                   # 밝은 톤(사용자 확정 2026-12-25)
import px_ppl as PP, px_kit3 as K3, assets_px_edge as G
from px import INK, CREAM, GOLD, FB11, FB22, text, big, sign, tag, seg, in_out, out_cubic, out_back, clamp
L = PP.setup(); px.SAFE = True
T, D = 36.0, "out/MD71/px3"; ep = K3.Ep("MD71", T, D, 26); pop = K3.pop
RED3, BLU, GRN, GLD = PP.PM["red"][1], PP.PM["blue"][1], ((44, 74, 40), (96, 140, 70), (190, 214, 130)), GOLD
S_, E_, W_, N_ = (126.2676, 33.1119), (131.8728, 37.2398), (124.215, 39.80), (129.97, 43.00)
PINS = (("남", S_, GRN), ("동", E_, BLU), ("서", W_, GLD), ("북", N_, RED3))
view = lru_cache(8)(lambda k, i: G.Shot(D, k, i))
def fly(leg, i): return view("fly", G.OFF[leg] + int(clamp(i, 0, G.LEGS[leg][0] - 2)) // 2 * 2)       # 3D는 두 장에 한 장(초당 15장)
def fcam(leg, t0, z1=1.0):
    """비행 카메라: 사이 장면은 앞 장을 확대·이동해 초당 30장으로 잇는다. 도착한 뒤에는 천천히 다가간다"""
    n = G.LEGS[leg][0]; end = t0 + (n - 1) / 30
    def f(t):
        i = (t - t0) * 30; v = fly(leg, i)
        if i >= n - 2: x, y = v.px(*PINS[dict(a=0, b=1, c=2, d=3, e=0)[leg]][1]) if leg != "e" else (180, 320); return x, y, 1 + (z1 - 1) * in_out(seg(t, end, end + 3))
        w = G.leg(leg, i); c = v.px(*w["at"]); return c[0], c[1], max(1.0, v.span / w["span"])
    return f
def pins(im, v, t, k=lambda j: 1.0, h=22, only=None):
    for j, (n, p, c) in enumerate(PINS):
        g = k(j)
        if g <= 0 or (only is not None and j not in only): continue
        x, y = v.px(*p, .10); PP.pin(im, x, y, c, h, g); d = ImageDraw.Draw(im); r = 5 + (t * 14 + j * 5) % 14
        if r < 17: d.ellipse([x - r, y - r * .6, x + r, y + r * .6], outline=CREAM[2])
    return im
def gulls(im, t, n=6, y0=250, seed=3):
    """화면을 가로지르는 갈매기(날갯짓)"""
    d = ImageDraw.Draw(im); rn = np.random.RandomState(seed)
    for k in range(n):
        x = (rn.uniform(0, 420) + t * rn.uniform(18, 34)) % 420 - 30; y = y0 + rn.uniform(-70, 90) + 6 * math.sin(t * .9 + k); s = rn.uniform(.8, 1.5); f = 4 * s * math.sin(t * 8 + k * 2)
        for o, c in ((1, INK), (0, CREAM[2])): d.line([x - 7 * s, y - f + o, x - 2 * s, y + o, x + 2 * s, y + o, x + 7 * s, y - f + o], fill=c, width=2)
    return im
# ---------------- 장면 ----------------
T1, T2, T3_, T4, T5, T6, T7, T8, T9 = 5.2, 6.95, 11.5, 13.2, 17.8, 22.2, 26.4, 30.2, 33.0
def all_map(t): v = fly("a", 0); return v, v.frame(t)
def s_a(t): v, im = all_map(t); return pins(im, v, t, lambda j: out_back(seg(t, -.4 + j * .16, .15 + j * .16)) if t < 3.4 else 1.0)
def s_fly(leg, t0, only):
    def f(t): v = fly(leg, (t - t0) * 30); return pins(v.frame(t, 1.0 if v.span > 5 else .4), v, t, only=only, h=26)
    return f
def s_isle(k, t0, n):
    def f(t): return gulls(view(k, max(2, int(clamp((t - t0) * 30, 0, n - 2)) // 2 * 2)).world(t), t, y0=290, seed=3 if k == "mara" else 8)
    return f
def arrow(im, p, q, c, u=1.0, w=5):
    p, q = np.array(p, float), np.array(q, float); m = (p + q) / 2; p, q = m + (p - m) * u, m + (q - m) * u; d = ImageDraw.Draw(im); v = (q - p) / max(1e-6, np.hypot(*(q - p))); n = np.array([-v[1], v[0]])
    for o, cc, ww in ((3, (14, 18, 24), w + 2), (0, INK, w + 4), (0, c[1], w), (-1, c[2], 1)): d.line([p[0], p[1] + o, q[0], q[1] + o], fill=cc, width=ww)
    for e, s in ((p, -1), (q, 1)): a = [tuple(e + v * s * 9), tuple(e + n * 9 - v * s * 5), tuple(e - n * 9 - v * s * 5)]; d.polygon(a, fill=c[1], outline=INK)
    return im
def grid_line(im, v, a, b, t, c=CREAM[2]):
    d = ImageDraw.Draw(im); P = [v.px(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, .12) for u in np.linspace(0, 1, 40)]
    for i in range(39):
        if (i + int(t * 6)) % 4 < 2: d.line([P[i], P[i + 1]], fill=INK, width=4); d.line([P[i], P[i + 1]], fill=c, width=2)
def s_rng(t):
    v, im = all_map(t); u = out_back(seg(t, T7 + 1.5, T7 + 2.1))
    if t < T8:
        for a, b in (((123.2, S_[1]), (133.0, S_[1])), ((123.2, N_[1]), (133.0, N_[1])), ((W_[0], 32.6), (W_[0], 43.4)), ((E_[0], 32.6), (E_[0], 43.4))): grid_line(im, v, a, b, t)
        arrow(im, v.px(128.9, S_[1] + .35, .12), v.px(128.9, N_[1] - .35, .12), RED3, u); arrow(im, v.px(W_[0] + .3, 38.6, .12), v.px(E_[0] - .3, 38.6, .12), BLU, out_back(seg(t, T7 + 2.1, T7 + 2.7)))
    else: arrow(im, v.px(126.55, 34.40, .12), v.px(129.95, 42.90, .12), GLD, out_back(seg(t, T8, T8 + .6)), 6)
    return pins(im, v, t)
def s_z(t): v, im = all_map(t); return pins(im, v, t)
Z = lambda a, b, z0, z1, p=(180, 320): (lambda t: (*p, z0 + (z1 - z0) * in_out(seg(t, a, b))))
# ---------------- 글자(고정층) ----------------
def card(h, t, t0, small, large, unit=None, y1=188, sc=2, x=(50, 310)):
    y = pop(t, t0); d = sign(h, [x[0], 104 + y, x[1], y1 + y], small)
    if sc == 1: text(d, (180, 138 + y), large, INK, FB22, "mt"); return
    b = big(h, (180 - (0 if not unit else 6 * len(unit)), 156 + y), large, GOLD[1], scale=sc); unit and text(ImageDraw.Draw(h), (b[2] + 6, b[3] - 24), unit, INK, FB22)
def lab(h, t, v, j, s, dx, dy): x, y = ep.at(t, *v.px(*PINS[j][1], .10)); K3.tag(h, (x, y - 24), (int(clamp(x + dx, 18, 274 - 12 * len(s))), int(clamp(y + dy, 196, 460))), s)
def o_a(h, t):
    if t < 3.4: card(h, t, -1, "대한민국 북쪽 끝은 어디?", "북위 43", "도")
    else: card(h, t, 3.4, "국토지리정보원이 밝힌 끝", "4", "곳")
    v = fly("a", 0); q = (("남쪽 끝", -80, -6), ("동쪽 끝", -40, 22), ("서쪽 끝", -10, 24), ("북쪽 끝", -96, -4))
    if t >= T1: return                                                        # 날아가는 동안에는 이름표를 접는다
    for j in ((3,) if t < 3.4 else [k for k in range(4) if t > 3.6 + k * .3]): lab(h, t, v, j, *q[j])
def coord(small, large, t0, seat=None, unit=None):
    def f(h, t): card(h, t, t0, small, large, y1=180, sc=1)
    return f
def o_m(h, t): card(h, t, T2, "남쪽 끝 · 제주 마라도 · 북위", "33도 06분 43초", y1=180, sc=1)
def o_b(h, t): card(h, t, T3_, "다음은", "동쪽 끝", y1=180, sc=1)
def o_d(h, t): card(h, t, T4, "동쪽 끝 · 독도 동도 · 동경", "131도 52분 22초", y1=180, sc=1)
def o_w(h, t):
    card(h, t, T5, "서쪽 끝 · 평북 신도군 · 동경", "124도 10분 51초", y1=180, sc=1); t > T5 + 1.5 and lab(h, t, fly("c", (t - T5) * 30), 2, "비단섬", 26, 24)
def o_n(h, t):
    card(h, t, T6, "북쪽 끝 · 함북 온성군 · 북위", "43도 00분 42초", y1=180, sc=1); t > T6 + 1.4 and lab(h, t, fly("d", (t - T6) * 30), 3, "풍서리", -92, 26)
def o_r(h, t):
    if t < T8:
        y = pop(t, T7); sign(h, [40, 104 + y, 320, 188 + y], "끝과 끝 사이"); d = ImageDraw.Draw(h)
        for x, a, n, t0 in ((56, "남북", 10, T7 + 1.2), (186, "동서", 8, T7 + 1.8)): text(d, (x, 150 + y), a + " 약", INK, FB11); b = big(h, (x + 72, 156 + y), str(max(1, int(n * out_cubic(seg(t, t0, t0 + .7)) + .01))), GOLD[1], scale=2); d = ImageDraw.Draw(h); text(d, (b[2] + 4, b[3] - 14), "도", INK, FB11)
    else: card(h, t, T8, "반도의 남북 길이(육지부, 약)", f"{max(100, int(1100 * out_cubic(seg(t, T8, T8 + 1.1)))):,}", "km")
def o_z(h, t):
    card(h, t, T9, "가 본 끝이 있나요?", "4", "곳"); v = fly("a", 0)
    for j, q in enumerate((("마라도", -80, -6), ("독도", -40, 22), ("비단섬", -10, 24), ("온성", -96, -4))): t > T9 + .2 + j * .2 and lab(h, t, v, j, *q)
ep.scenes = [(0, s_a, Z(0, T1, 1.0, 1.05), o_a), (T1, s_fly("a", T1, (0,)), fcam("a", T1, 1.5), o_a), (T2, s_isle("mara", T2, G.NM), Z(T2, T3_, 1.0, 1.04), o_m), (T3_, s_fly("b", T3_, (0, 1)), fcam("b", T3_, 2.0), o_b), (T4, s_isle("dok", T4, G.ND), Z(T4, T5, 1.0, 1.04), o_d),
             (T5, s_fly("c", T5, (1, 2)), fcam("c", T5, 1.12), o_w), (T6, s_fly("d", T6, (2, 3)), fcam("d", T6, 1.12), o_n), (T7, s_fly("e", T7, (0, 1, 2, 3)), fcam("e", T7), o_r), (T7 + 1.32, s_rng, Z(T7 + 1.3, T9, 1.0, 1.04), o_r), (T9, s_z, Z(T9, T, 1.04, 1.0), o_z)]
frame = ep.frame
SFX = [(0.0, "whoosh_rise"), (.2, "pop_low"), (.7, "radar_ping"), (2.2, "blip"), (3.4, "pop_low")] + [(3.6 + k * .3, "blip") for k in range(4)] + [(T1, "whoosh_rise"), (T2, "pop_low"), (T2 + 1.2, "clank"), (T2 + 2.8, "blip"), (T3_, "whoosh_rise"), (T4, "pop_low"), (T4 + 1.2, "clank"), (T4 + 3.0, "blip"), (T5, "whoosh_rise"), (T5 + 1.5, "coin_get"), (T5 + 3.1, "blip"), (T6, "whoosh_rise"), (T6 + 1.4, "coin_get"), (T6 + 3.0, "blip"), (T7, "whoosh_rise")] + \
      [(T7 + 1.2 + i * .1, "tick") for i in range(12)] + [(T7 + 2.6, "lock_beep"), (T8, "pop_low")] + [(T8 + .1 + i * .1, "tick") for i in range(10)] + [(T8 + 1.2, "lock_beep"), (T9, "pop_low")] + [(T9 + .2 + k * .2, "blip") for k in range(4)] + [(T9 + 1.8, "radar_ping")]
if __name__ == "__main__": ep.run(SFX, "ocean")
