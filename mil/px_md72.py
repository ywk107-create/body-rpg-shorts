"""MD72 군함 이름 규칙 (픽셀 v3, 33초, 밝은 톤) → out/MD72/MD72.mp4 + contact.png
사용: python mil/px_md72.py [--preview 초 초 …]   (3D = mil/assets_px_fleet.py → out/MD72/px3)
흐름: 항구에 나란히 묶인 배 다섯 척 → 구축함=인물 → 잠수함=인물 → 군수지원함=호수 → 상륙함=산봉우리 → 대형수송함=섬 → 다시 항구(첫 장면으로 이어짐)
사실·출처는 mil/specs/MD72.json. 배는 개략, 함번·깃발·마크 없음. 글자는 모두 고정층."""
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
L.MATC.update(hull=(.46, .52, .60), side=(.40, .52, .66), subm=(.16, .20, .26)); SD = ((56, 70, 86), (112, 130, 144), (160, 178, 188)); L.RAMP.update(hull=((56, 70, 86), (112, 130, 144), (196, 208, 210)), side=SD, subm=((20, 28, 38), (48, 62, 76), (108, 126, 138)))
T, D, N = 33.0, "out/MD72/px3", 66; ep = K3.Ep("MD72", T, D, 28); pop = K3.pop
B0, C0, D0, E0, F0, G0 = 4.8, 9.6, 14.0, 18.6, 23.2, 27.8
back = lru_cache(16)(lambda hz, drift: L.sky(hz, 3, drift=drift))
@lru_cache(12)
def lay(n):
    """3D 한 장 → (물 뚫은 그림, 물 자리, 물 위 그림자)"""
    im, cls, lit = L.toon3(D, n, bands=(.38, .74), grime=.05); a = np.array(im); h = (cls == "side") & (a[..., 3] > 0); h &= (a[..., None, :3] == np.array(SD, np.uint8)[1:]).all(-1).any(-1); v = lit - (BT - .5) * .045; a[h, :3] = np.array(((84, 100, 116), SD[1], SD[2]), np.uint8)[(v[h] > .485).astype(int) + (v[h] > .612)]   # 옆면: 뱃머리로 갈수록 디더로 밝아진다
    s = (cls == "soil") & (a[..., 3] > 0); a[s, 3] = 0; return Image.fromarray(a), s, s & (lit < .40)
def gulls(im, t, n, y0, seed=3):
    d = ImageDraw.Draw(im); rn = np.random.RandomState(seed)
    for k in range(n):
        x = (rn.uniform(0, 420) + t * rn.uniform(16, 30)) % 420 - 30; y = y0 + rn.uniform(-30, 34) + 5 * math.sin(t * .9 + k); s = rn.uniform(.6, 1.2); f = 4 * s * math.sin(t * 7 + k * 2)
        for o, c in ((1, INK), (0, CREAM[2])): d.line([x - 7 * s, y - f + o, x - 2 * s, y + o, x + 2 * s, y + o, x + 7 * s, y - f + o], fill=c, width=2)
    return im
def sea(n, t, flow, sun=-900):
    q, s, sh = lay(n); hz = int(clamp(ep.anc(n)["hz"][1], 40, H)); im = back(max(60, hz), int(t * 5)).copy(); gulls(im, t, 5, hz - 40); im = L.ocean(im, hz, t, dx=t * flow, sun=sun, swell=1.0, shade=sh); im.paste(q, (0, 0), q); return im
def line(n, p, m): a = ep.anc(n); return [a[f"{p}{i:02d}"][:2] for i in range(m)]
def cruise(k, t0, r=5.0):
    """배 한 척: 뱃머리 거품 + 뱃전 물거품 + 뒤로 흐르는 항적"""
    def f(t):
        n = f"{k}{int(clamp((t - t0) * 14, 0, N - 1)):03d}"; im = sea(n, t, -9); w = line(n, "wl", 12); P = []
        for a, b in zip(w, w[1:]): P += [(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u) for u in (0, .33, .66)]
        im = L.foam(im, [(x, y + 1, r * (.62 + .5 * i / len(P)) + 1.6 * math.sin(i * .9 - t * 6)) for i, (x, y) in enumerate(P)], t); x, y = w[-1]; dx = 1 if w[-1][0] > w[0][0] else -1
        im = L.foam(im, [(x + dx * 3, y - 3 - 3 * math.sin(t * 2.6), r * 1.25), (x + dx * 8, y + 2, r * 1.1), (x - dx * 6, y - 1, r * 1.2)], t, 3)
        if "bw00" in ep.anc(n): im = L.foam(im, [(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u + math.sin(t * 2.6 + i), r * (1.25 - .19 * (i + u))) for i, (a, b) in enumerate(zip(line(n, "bw", 6), line(n, "bw", 6)[1:])) for u in (0, .33, .66)], t, 4, .85)
        x0, y0 = w[0]
        return L.foam(im, [(x0 - dx * i * 9, y0 + 2 + i * 1.0, r * (1.1 - i * .05)) for i in range(16)], t, 9, .8)
    return f
def s_port(t0, rev=False):
    def f(t):
        i = int(clamp((t - t0) * 13, 0, N - 1)); n = f"port{(N - 1 - i) if rev else i:03d}"; im = sea(n, t, 1.0)
        for j in range(5):
            for p in "sp": im = L.foam(im, [(x, y + 1, 1.7 + .7 * math.sin(t * 2 + k * 1.7 + j)) for k, (x, y) in enumerate(line(n, f"{p}{j}", 8))], t, 5 + j, .7)
        return im
    return f
# ---------------- 글자(고정층) ----------------
def card(h, t, t0, small, large, unit=None, y1=188, sc=2, x=(50, 310)):
    y = pop(t, t0); d = sign(h, [x[0], 104 + y, x[1], y1 + y], small)
    if sc == 1: text(d, (180, 138 + y), large, INK, FB22, "mt"); return
    b = big(h, (180 - (0 if not unit else 6 * len(unit)), 156 + y), large, GOLD[1], scale=sc); unit and text(ImageDraw.Draw(h), (b[2] + 6, b[3] - 24), unit, INK, FB22)
def names(h, t, t0, *q):
    """아래쪽 이름표(하나씩)"""
    for i, s in enumerate(q):
        if t > t0 + i * .7: k = out_back(seg(t, t0 + i * .7, t0 + i * .7 + .3)); w = 14 + 12 * len(s.replace(" ", "")); x = 24 if len(q) == 1 else (24, 24)[i]; px.tag(h, (x, int(424 + i * 24 + 10 * (1 - k))), s)
def o_a(h, t): card(h, t, -1, "군함 이름, 규칙이 있다?", "5", "가지 배")
def ov(t0, small, large, *nm): return lambda h, t: (card(h, t, t0, small, large, y1=180, sc=1), names(h, t, t0 + 1.0, *nm))
def o_g(h, t): card(h, t, G0, "새 군함이 생긴다면", "어떤 이름?", y1=180, sc=1)
Z = lambda a, b, z0, z1, p=(180, 330): (lambda t: (*p, z0 + (z1 - z0) * in_out(seg(t, a, b))))
ep.scenes = [(0, s_port(0), Z(0, B0, 1.0, 1.06), o_a), (B0, cruise("ddg", B0), Z(B0, C0, 1.05, 1.0), ov(B0, "구축함", "영웅·호국 인물", "세종대왕함", "대호 김종서함")), (C0, cruise("sub", C0, 4.0), Z(C0, D0, 1.0, 1.05), ov(C0, "잠수함", "나라에 공 세운 인물", "장보고함", "손원일함")),
             (D0, cruise("aoe", D0), Z(D0, E0, 1.05, 1.0), ov(D0, "군수지원함", "물이 많은 큰 호수", "천지함", "소양함")), (E0, cruise("lst", E0), Z(E0, F0, 1.0, 1.05), ov(E0, "상륙함", "산봉우리", "천왕봉함", "비로봉함")), (F0, cruise("lph", F0), Z(F0, G0, 1.05, 1.0), ov(F0, "대형수송함", "우리 섬", "독도함", "마라도함")), (G0, s_port(G0, True), Z(G0, T, 1.06, 1.0), o_g)]
frame = ep.frame
SFX = [(0.0, "whoosh_rise"), (.25, "pop_low"), (1.2, "blip"), (2.6, "blip_soft"), (3.8, "blip_soft")]
for _t in (B0, C0, D0, E0, F0): SFX += [(_t, "whoosh_soft"), (_t + .2, "pop_low"), (_t + 1.0, "coin_get"), (_t + 1.7, "blip"), (_t + 3.0, "blip_soft")]
SFX += [(C0 + .1, "radar_ping"), (G0, "whoosh_rise"), (G0 + .2, "pop_low"), (G0 + 1.4, "blip"), (G0 + 2.8, "blip_soft"), (G0 + 4.0, "blip_soft")]; SFX.sort()
if __name__ == "__main__": ep.run(SFX, "march")
