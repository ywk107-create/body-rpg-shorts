"""그룹 E(MD96·95·94·93) 공용 2D: 3D 층에 나뭇결·눈결·벽 결을 넣고, 등불이 닿는 자리만 밝게 남기고 나머지는 밤으로 내린 그림을 미리 저장해 두고 읽는다.
lay(폴더, 샷, i, lamp=(x, y, rx, ry), hz=지평선) → RGBA(파일 캐시 <샷>_ev.png) / warm(작업목록) 병렬 준비 / breath 입김 / heat 온기 번짐"""
import json, math, os, sys
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw
import px, px_ppl as PP
L = PP.setup(); W, H, XS, YS, BT, K, S = px.W, px.H, L.XS, L.YS, L.BT, L.K, L.S
EX = dict(gr=((.10, .55, .12), ((24, 66, 40), (58, 130, 62), (140, 200, 104))), teal2=((.24, .46, .44), ((34, 50, 54), (74, 104, 98), (134, 164, 146))))   # 이 그룹에서 더 쓰는 재질
for _n, (_c, _r) in EX.items(): L.MATC[_n] = _c; L.RAMP[_n] = _r
def nightc(a, k=(.36, .46, .72), b=(5, 9, 20)):
    """색 하나하나를 푸른 밤 색으로(외곽선은 유지)"""
    ink = (a == L.INK).all(-1); o = np.clip(a.astype(float) * k + b, 0, 255).astype(np.uint8); o[ink] = L.INK; return o
@lru_cache(8)
def tex(kind, hz, cx=180):
    z = np.clip(YS - hz, 3, None); u = (XS - cx) / z * 60; w = 9000 / z
    if kind == "wood": return L.fbm(u * .10 + 30, w * 1.1, 21) * .62 + L.fbm(u * .5, w * 4, 22) * .38
    if kind == "snow": return np.where(YS > hz + 6, L.fbm(u * .30 + 7, w * .5, 23) * .6 + L.fbm(u * 1.4, w * 2.4, 24) * .4, L.fbm(XS / 14, YS / 8, 25) * .6 + L.fbm(XS / 4, YS / 3, 26) * .4)
    return L.fbm(XS / 9, YS / 7, 25) * .6 + L.fbm(XS / 3, YS / 3, 26) * .4
KIND = dict(wood="wood", snow="snow", wall="wall", cream="wall", asph="wall", mustard="snow", khaki="snow", uni="snow", uni2="snow", grass="snow", soil="snow", brickw="wall")
LAND = ("mustard", "khaki", "uni", "uni2", "soil", "wall", "asph")
def build(D, n, lamp=None, hz=None, grain=("wood", "snow", "wall"), amt=.9, bands=(.40, .80)):
    im, cls, lit = L.toon3(D, n, bands=bands, hz=None, grime=.05); a = np.array(im); a[0, :, 3] = 0; a[:, 0, 3] = np.where((a[:, 0, :3] == L.INK).all(-1), 0, a[:, 0, 3]); ink = (a[..., :3] == L.INK).all(-1); h = hz if hz is not None else 200
    for c in grain:
        m = (cls == c) & (a[..., 3] > 0) & ~ink
        if m.any(): v = tex(KIND.get(c, "wall"), int(h)); a[m, :3] = L.steps(np.clip(np.clip(lit, 0, 1) + (v - .5) * (amt if c == 'snow' or grain is LAND else amt * (.42 if KIND.get(c) == 'wall' else .72)) - .04, 0, 1), L.RAMP[c], .5)[m]
    if lamp:
        x, y, rx, ry = lamp; q = np.hypot((XS - x) / rx, (YS - y) / ry); nt = nightc(a[..., :3]); m = (q + (BT - .5) * .34 > 1) & (cls != "winl"); a[m, :3] = nt[m]
    return Image.fromarray(a)
def key(D, n, i): return f"{D}/{n if i is None else f'{n}{i:03d}'}"
DAY = {tuple(K[0]): (40, 62, 100), tuple(K[1]): (68, 98, 138), tuple(K[2]): (126, 144, 162), tuple(K[3]): (204, 172, 146), tuple(K[4]): (240, 200, 146), tuple(K[5]): (255, 230, 178)}
@lru_cache(40)
def _dsk(hz, dr, seed): return PP.grade(L.ridge(L.sky(hz, seed, drift=dr), hz, 50, 5, (K[1], K[2], K[3])), DAY)
def daysky(hz, t, seed=3):
    """맑은 가을 아침 하늘(살구빛 지평선 + 푸른 위쪽) + 먼 산"""
    return _dsk(int(max(60, min(620, hz))), int(t * 5), seed).copy()
@lru_cache(90)
def lay(D, n, i=None, lamp=None, hz=None, **k):
    b = key(D, n, i); f = b + "_ev.png"
    if os.path.exists(f) and os.path.getmtime(f) > os.path.getmtime(b + "_oid.png"): return Image.open(f).convert("RGBA")
    im = build(D, os.path.basename(b), lamp, hz, **k); q = f"{f}.{os.getpid()}.png"; im.save(q); os.replace(q, f); return im
def _one(j): D, n, i, kw = j; lay(D, n, i, **kw)
def warm(jobs, p=3):
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(p) as e: list(e.map(_one, jobs, chunksize=6))
    print("warm", len(jobs))
@lru_cache(None)
def anc(D, n, i=None): return json.load(open(key(D, n, i) + "_anchors.json"))
def breath(im, t, x, y, per=2.6, dx=16, dy=-13, t0=0.0, s=1.0):
    """입에서 나와 커지며 옆으로 흩어지는 입김"""
    for j in (0, 1):
        u = ((t - t0) / per + j * .5) % 1
        if u < .92: r = (5 + 20 * u) * s; q = [(x + dx * u * 2 + 7 * s * k * math.cos(k * 2 + j) * u, y + dy * u * 2 + 6 * s * math.sin(k * 3 + j) * u, r * (.55 + .2 * (k % 3))) for k in range(5)]; im = L.smoke(im, q, 5 + j, (S[1], (176, 184, 186), (214, 214, 202), (240, 236, 220)), dens=.85 * (1 - u) ** .8 * min(1, u * 6), sc=9, t=t)
    return im
def heat(im, t, x, y, r, k, mask=None): m = np.ones((H, W), bool) if mask is None else mask; return L.light_splash(im, m, x, y, r * (1 + .05 * math.sin(t * 5)), (226, 132, 58), (250, 196, 104), k * (1 + .08 * math.sin(t * 7)))
