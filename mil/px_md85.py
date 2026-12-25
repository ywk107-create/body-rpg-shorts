"""MD85 지진 대피 순서 (픽셀 v3, 33초, 밝은 톤) → out/MD85/MD85.mp4 + contact.png
사용: python mil/px_md85.py [--preview 초 초 …]   (3D = mil/assets_px_quake.py → out/MD85/px3)
흐름: 흔들리는 교실, 밖으로 뛸까? → 책상 밑에서 머리 감싸기 → 멈출 때까지 → 가스·전깃불 끄기 → 문 열기 → 계단 → 넓은 운동장 → 멈춘 교실(첫 장면으로 이어짐)
행동 순서·문구는 기상청 지진 대피요령(mil/specs/MD85.json). 흔들림은 그림에만 주고 글자는 고정층."""
import math, os, sys
from functools import lru_cache
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import px
import px_tone; px_tone.day()                                                   # 밝은 톤(사용자 확정 2026-12-25)
import px_ppl as PP, px_kit3 as K3
from px import W, H, INK, CREAM, GOLD, FB11, FB22, text, big, sign, seg, in_out, out_cubic, out_back, clamp
L = PP.setup(); px.SAFE = True; XS, YS, BT = L.XS, L.YS, L.BT
for _k, (_a, _r) in dict(teal2=((.24, .46, .44), ((34, 50, 54), (74, 104, 98), (134, 164, 146)))).items(): L.MATC[_k] = _a; L.RAMP[_k] = _r
T, D = 33.0, "out/MD85/px3"; ep = K3.Ep("MD85", T, D, 26); pop = K3.pop
A2, B0, B2, C0, C2, D0, E0, F0, G0 = 3.4, 6.0, 8.8, 11.2, 13.4, 15.7, 18.3, 22.0, 28.4
RED3 = PP.PM["red"][1]
back = lru_cache(16)(lambda hz, drift: L.sky(hz, 3, drift=drift))
lay = lru_cache(24)(lambda n, hz=None: L.toon3(D, n, bands=(.40, .76), grime=.05, hz=hz)[0])
def view(n, t, hz=None): h = int(clamp(ep.anc(n)["hz"][1], 60, H)); im = back(h, int(t * 5)).copy(); q = lay(n, h if hz else None); im.paste(q, (0, 0), q); return im
def quake(im, t, k):
    """그림만 흔든다: 부드러운 좌우 물결 + 작은 상하"""
    if k <= .02: return im
    dx = k * (5 * math.sin(t * 17) + 3 * math.sin(t * 29 + 1)); dy = k * (2.4 * math.sin(t * 23 + 2)); z = 1.045; return im.transform((W, H), Image.AFFINE, (1 / z, 0, (W - W / z) / 2 + dx, 0, 1 / z, (H - H / z) / 2 + dy), Image.NEAREST)
def motes(im, t, n=26, seed=4, k=1.0):
    """천장에서 떨어지는 먼지 / 햇살 속 티끌"""
    d = ImageDraw.Draw(im); rn = np.random.RandomState(seed)
    for i in range(n): x = (rn.uniform(0, W) + 6 * math.sin(t * 1.3 + i)) % W; y = (rn.uniform(0, H) + t * rn.uniform(14, 46) * k) % H; d.rectangle([x, y, x + i % 2, y + i % 2], fill=CREAM[2] if i % 3 else (214, 186, 132))
    return im
fr = lambda k, t, t0, n, fps=12: f"{k}{int(clamp((t - t0) * fps, 0, n - 1)):03d}"
def s_cls(t): return quake(motes(view(fr("cls", t, 0, 80), t), t, 40, k=2.4), t, 1.0)
def amp(t): return 1 - in_out(seg(t, B2 + .4, B2 + 1.7))
def s_under(t): return quake(motes(view(fr("under", t, B0, 60), t), t, 30, 6, 1.6), t, .8 * amp(t))
def hot(im, p, t, c, r=15):
    d = ImageDraw.Draw(im); q = r + 3 * math.sin(t * 7); d.ellipse([p[0] - q - 1, p[1] - q - 1, p[0] + q + 1, p[1] + q + 1], outline=INK); d.ellipse([p[0] - q, p[1] - q, p[0] + q, p[1] + q], outline=c, width=2); return im
def s_gas(t): n = fr("gas", t, C0, 26); im = motes(view(n, t), t, 14); return hot(im, ep.anc(n)["v"], t, CREAM[2], 34) if t < C0 + 1.7 else im
def s_light(t):
    n = fr("light", t, C2, 28); im = view(n, t); a = np.array(im); lx, ly = ep.anc(n)["lamp"][:2]
    if (t - C2) * 12 < 15: g = np.exp(-(((XS - lx) / 120) ** 2 + ((YS - ly - 60) / 150) ** 2)) > .35 + BT * .6; a[g] = np.minimum(255, a[g] * 1.10 + np.array([22, 16, 2])).astype(np.uint8)
    else: a = (a * np.array([.80, .84, .92])).astype(np.uint8)
    return motes(Image.fromarray(a), t, 14)
def s_door(t):
    n = fr("door", t, D0, 34, 14); im = view(n, t); u = in_out(seg(t, D0 + .7, D0 + 1.7)); a = np.array(im)
    if u > 0: g = (np.abs(XS - 180 - (YS - 400) * -.25) < 66 * u + (YS - 400) * .30) & (YS > 392) & (BT > .62); a[g] = np.minimum(255, a[g] * 1.12 + np.array([26, 20, 4])).astype(np.uint8)
    return motes(Image.fromarray(a), t, 18)
def s_stair(t): return motes(view(fr("stair", t, E0, 48, 13), t), t, 14)
def nope(im, t):
    """승강기에 X 표시"""
    x, y = ep.anc("stair000")["el"][:2]; k = out_back(seg(t, E0 + .5, E0 + .85)); d = ImageDraw.Draw(im); r = 17 * max(0, k)
    if r > 2:
        for o, c, w in ((1, INK, 9), (0, RED3[1], 5)): d.line([x - r, y - r + o, x + r, y + r + o], fill=c, width=w); d.line([x - r, y + r + o, x + r, y - r + o], fill=c, width=w)
    return im
def s_st(t): return nope(s_stair(t), t)
def s_field(t): n = f"field{int((t - F0) * 24) % 24:03d}"; im = view(n, t, 1); return L.dust(im, t, 14, 9, 420, 620, -10, (L.E[2], CREAM[1], CREAM[2]))
def s_calm(t): return motes(view(f"calm{int((t - G0) * 10) % 24:03d}", t), t, 26)
# ---------------- 글자(고정층) ----------------
def card(h, t, t0, small, large, unit=None, y1=188, sc=2, x=(50, 310)):
    y = pop(t, t0); d = sign(h, [x[0], 104 + y, x[1], y1 + y], small)
    if sc == 1: text(d, (180, 138 + y), large, INK, FB22, "mt"); return
    b = big(h, (180 - (0 if not unit else 6 * len(unit)), 156 + y), large, GOLD[1], scale=sc); unit and text(ImageDraw.Draw(h), (b[2] + 6, b[3] - 24), unit, INK, FB22)
def lab(h, t, n, k, s, dx, dy): x, y = ep.at(t, *ep.anc(n)[k][:2]); K3.tag(h, (x, y), (int(clamp(x + dx, 18, 274 - 12 * len(s))), int(clamp(y + dy, 196, 462))), s)
def o_a(h, t):
    if t < A2: card(h, t, -1, "흔들리면 바로 밖으로?", "6", "가지 순서")
    else: card(h, t, A2, "흔들릴 때 움직이면", "더 위험", y1=180, sc=1)
def o_b(h, t):
    if t < B2: card(h, t, B0, "첫 번째", "책상 밑으로", y1=180, sc=1); t > B0 + .8 and lab(h, t, fr("under", t, B0, 60), "h0", "머리 보호", -40, 96)
    else: card(h, t, B2, "두 번째", "멈출 때까지", y1=180, sc=1)
def o_c(h, t):
    if t < C2: card(h, t, C0, "세 번째 · 흔들림이 멈추면", "가스 잠그기", y1=180, sc=1); t > C0 + .5 and lab(h, t, fr("gas", t, C0, 26), "v", "가스 밸브", -110, 70)
    else: card(h, t, C2, "세 번째 · 불이 나지 않게", "전깃불 끄기", y1=180, sc=1)
def o_d(h, t): card(h, t, D0, "네 번째 · 나갈 길 만들기", "문 열어 두기", y1=180, sc=1)
def o_e(h, t): card(h, t, E0, "다섯 번째 · 승강기 말고", "계단으로", y1=180, sc=1); t > E0 + .9 and lab(h, t, "stair000", "el", "승강기 X", -84, 66)
def o_f(h, t):
    if t < F0 + 3.2: card(h, t, F0, "여섯 번째 · 건물과 담장에서", "멀리 떨어져", y1=180, sc=1)
    else: card(h, t, F0 + 3.2, "운동장·공원처럼", "넓은 곳으로", y1=180, sc=1)
def o_g(h, t): card(h, t, G0, "지금 있는 곳에서", "숨을 책상은?", y1=180, sc=1)
Z = lambda a, b, z0, z1, p=(180, 320): (lambda t: (*p, z0 + (z1 - z0) * in_out(seg(t, a, b))))
ep.scenes = [(0, s_cls, Z(0, B0, 1.0, 1.14, (176, 370)), o_a), (B0, s_under, Z(B0, C0, 1.03, 1.0, (190, 350)), o_b), (C0, s_gas, Z(C0, C2, 1.0, 1.12, (210, 330)), o_c), (C2, s_light, Z(C2, D0, 1.0, 1.06), o_c), (D0, s_door, Z(D0, E0, 1.0, 1.16, (180, 350)), o_d), (E0, s_st, Z(E0, F0, 1.06, 1.0), o_e), (F0, s_field, Z(F0, G0, 1.10, 1.0, (180, 380)), o_f), (G0, s_calm, Z(G0, T, 1.10, 1.0, (176, 370)), o_g)]
frame = ep.frame
SFX = [(0.0, "boom"), (.3, "pop_low"), (1.0, "clank"), (1.9, "clank"), (2.8, "clank"), (A2, "buzz_down"), (4.4, "clank"), (5.3, "clank"), (B0, "whoosh_soft"), (B0 + .3, "pop_low"), (B0 + .8, "blip"), (B0 + 1.8, "clank"), (B2, "pop_low"), (B2 + .6, "tick"), (B2 + 1.1, "tick"), (B2 + 1.7, "blip_soft"), (C0, "whoosh_soft"), (C0 + .5, "blip"), (C0 + 1.0, "tick"), (C0 + 1.25, "tick"), (C0 + 1.6, "clank"), (C2, "pop_low"), (C2 + 1.25, "tick"), (C2 + 1.35, "blip_soft"), (D0, "whoosh_soft"), (D0 + .6, "clank"), (D0 + 1.7, "coin_get"), (E0, "whoosh_soft"), (E0 + .5, "buzz_down")] + [(E0 + 1.2 + i * .3, "tick") for i in range(8)] + \
      [(F0, "whoosh_rise"), (F0 + .3, "pop_low")] + [(F0 + .9 + i * .5, "tick") for i in range(5)] + [(F0 + 3.2, "coin_get")] + [(F0 + 3.9 + i * .5, "tick") for i in range(5)] + [(G0, "pop_low"), (G0 + 1.2, "blip"), (G0 + 2.6, "blip_soft"), (G0 + 3.8, "blip_soft")]
if __name__ == "__main__": ep.run(SFX, "briefing")
