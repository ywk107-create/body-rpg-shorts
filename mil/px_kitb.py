"""화풍 v3 바다·지도·기록 편 공용(그룹 B): 물판 떼기, 작은 도트로 줄이기, 배 출렁임, 지도 표시. px_kit3.Ep과 함께 쓴다."""
from functools import lru_cache
import px_ppl
L = px_ppl.setup()
import px_kit3 as K3
from px_kit3 import *
def title(im, x, y, s, c=CREAM[2], scale=2, f=FB22, w=2):
    """L.title과 같지만 '2013.12.8'처럼 점이 섞인 글자의 끝이 잘리지 않게 실제 찍힌 칸으로 잰다"""
    m = Image.new("L", (f.getbbox(s)[2] + 40, 60)); d = ImageDraw.Draw(m); d.fontmode = "1"; d.text((8, 8), s, fill=255, font=f); m = m.crop(m.getbbox()); m = m.resize((m.width * scale, m.height * scale), Image.NEAREST); x0 = x - m.width // 2
    for dx in range(-w, w + 1):
        for dy in range(-w, w + 3): im.paste(INK, (x0 + dx, y + dy), m)
    im.paste(c, (x0, y), m); return x0, y, x0 + m.width, y + m.height
K3.title = title
_C = {}
def split(ep, n, night=False, grime=.07):
    """물 자리(흙 판)를 뗀 그림, 물 위 그림자 마스크"""
    k = (ep.id, n, night)
    if k not in _C:
        q, mk, cls, lit = ep.spr(n, grime=grime); a = np.array(q); sea = cls == "soil"; a[sea, 3] = 0; r = Image.fromarray(a); from scipy.ndimage import binary_opening as bo; _C[k] = (L.night(r) if night else r, bo(sea & (lit < .42) & mk, np.ones((2, 5))))
    return _C[k]
def mini(ep, n, w, pal=None, flip=False):
    """물체만 잘라 너비 w로 줄인 도트(외곽선 다시 그림)"""
    k = (ep.id, n if isinstance(n, str) else id(n), w, flip, "m")
    if k not in _C:
        q = ep.crop(n) if isinstance(n, str) else n.crop(n.getbbox()); h = max(2, round(w * q.height / q.width)); src = np.asarray(q)[..., :3].reshape(-1, 3); u, c = np.unique(src[np.asarray(q)[..., 3].reshape(-1) > 0], axis=0, return_counts=True); P = u[np.argsort(-c)[:14]].astype(int)
        f = np.asarray(q).astype(np.float32); al = f[..., 3:] / 255; f = np.concatenate([f[..., :3] * al, f[..., 3:]], -1); r = np.stack([np.asarray(Image.fromarray(f[..., i]).resize((w, h), Image.BOX)) for i in range(4)], -1); m = r[..., 3] > 110; rgb = r[..., :3] / np.maximum(r[..., 3:] / 255, .05)
        o = np.zeros((h + 2, w + 2, 4), np.uint8); M = np.zeros((h + 2, w + 2), bool); M[1:-1, 1:-1] = m; o[1:-1, 1:-1, :3] = P[np.argmin(((rgb[..., None, :] - P) ** 2).sum(-1), -1)]; e = M.copy()
        for s in ((1, 0), (-1, 0), (0, 1), (0, -1)): e |= np.roll(M, s, (0, 1))
        o[e & ~M, :3] = INK; o[..., 3] = e * 255; o = Image.fromarray(o); _C[k] = o.transpose(Image.FLIP_LEFT_RIGHT) if flip else o
    return _C[k]
def stick(im, spr, x, y): im.paste(spr, (int(round(x - spr.width / 2)), int(round(y - spr.height / 2))), spr); return im
def pin(im, v, p, t, c, h=16):
    """지도 위 자리 표시: 물결 고리 + 짧은 깃대"""
    x, y = v.px(*p); d = ImageDraw.Draw(im)
    for k in range(2): r = (t * .7 + k * .5) % 1; d.ellipse([x - 4 - r * 14, y - 2 - r * 9, x + 4 + r * 14, y + 2 + r * 9], outline=c)
    d.ellipse([x - 5, y - 3, x + 5, y + 3], fill=INK); d.ellipse([x - 3, y - 2, x + 3, y + 2], fill=c); d.line([x, y, x, y - h], fill=INK, width=3); d.line([x, y, x, y - h], fill=CREAM[2]); d.rectangle([x - 2, y - h - 3, x + 2, y - h + 1], fill=c, outline=INK); return im
def gulls(im, t, n=5, y=262, c=(CREAM[1], S[1])):
    d = ImageDraw.Draw(im)
    for i in range(n): X = (40 + i * 67 + t * (9 + i * 2)) % (W + 40) - 20; Y = y + i * 17 % 48 + 6 * math.sin(t * .9 + i); w = (3, 1, -2, 1)[int(t * 6 + i) % 4]; d.line([X - 5, Y - w, X, Y, X + 5, Y - w], fill=c[i % 2])
    return im
def hem(a, b, t, r=4.0, bow=4.0, step_=5, y=2, sd=0):
    """물과 닿는 선을 따라 끊기지 않는 물거품 점들(L.foam에 넣는다): 크기·높이가 불규칙하게 흔들린다"""
    n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / step_)); o = []
    for i in range(n + 1): u = i / n; w = .5 + .5 * math.sin(i * 1.9 + t * 3.1 + sd) * math.sin(i * .67 - t * 1.7 + sd); o.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u + y + 1.6 * math.sin(i * 2.3 + sd), r * (.45 + .75 * w) + bow * u ** 6))
    return o
GR = ("grass", "brick", "rock", "blanket", "bag", "snow")
def turf(q, cls, lit, hz, k=1.0, sc=1.0):
    """땅 재질에 원근 맞춘 얼룩·풀결을 넣어 단색으로 뭉치지 않게. (RGBA, cls, lit) → RGBA"""
    a = np.array(q); z = np.clip(YS - hz + 6, 5, None); far = np.clip((YS - hz) / 60, .35, 1); n = (L.fbm((XS - 180) / z * 11 * sc + 40, 1100 * sc / z, 12, 4) - .5) * .85 * k * far + (L.fbm(XS / 2.3, YS / 1.5, 8, 2) - .5) * .42 * k
    for c in GR:
        m = (cls == c) & (a[..., 3] > 0)
        if not m.any(): continue
        rp = np.array(L.RAMP[c], int); ix = np.argmin(((a[..., None, :3].astype(int) - rp) ** 2).sum(-1), -1); ink = (np.abs(a[..., :3].astype(int) - rp[0]).sum(-1) < 4) & (lit > .5); up = (n + (BT - .5) * .12 > .17).astype(int) - (n + (BT - .5) * .12 < -.17).astype(int); v = np.clip(ix + up, 0, 2); v = np.where((lit < .35) & (v > 1), 1, v); a[m & ~ink, :3] = rp[v][m & ~ink]
    return Image.fromarray(a.astype(np.uint8))
def land(ep, n, hz=None, night=False, k=1.0, grime=.07):
    """땅 결을 입히고 물 자리(흙 판)를 뗀 장면 그림, 물 그림자"""
    key = (ep.id, n, night, k, "L")
    if key not in _C:
        q, mk, cls, lit = ep.spr(n, grime=grime); hz = hz or ep.anc(n)["hz"][1]; a = np.array(turf(q, cls, lit, hz, k)); sea = cls == "soil"; a[sea, 3] = 0; r = Image.fromarray(a); from scipy.ndimage import binary_opening as bo; _C[key] = (L.night(r) if night else r, bo(sea & (lit < .42) & mk, np.ones((2, 5))))
    return _C[key]
# ---------------- 기록 편 공용 색조·안개·지도 화살표 ----------------
DUSK = {K[2]: (62, 70, 80), K[3]: (92, 98, 106), K[4]: (150, 146, 142), K[5]: (214, 200, 174), E[1]: (62, 66, 74), GOLD[1]: (186, 176, 156), L.RED: (142, 66, 54)}
WARM = {**DUSK, K[4]: (182, 142, 108), K[5]: (232, 206, 160), K[3]: (112, 96, 96)}
def tone(im, tab=DUSK, k=None):
    """노을색을 차분한 새벽(DUSK)·옅은 해돋이(WARM)로 바꾼다"""
    a = np.array(im.convert("RGB")); o = a.copy()
    for c, n in tab.items(): o[(a == c).all(-1)] = n
    return Image.fromarray(o)
FOLK = ("uni", "uni2", "helm", "skin", "hair", "boot", "glove", "gun", "dark", "denim", "khaki", "steel", "cream", "mustard")
def front(ep, n, also=()):
    """안개 앞에 남길 사람·소품 자리"""
    k = (ep.id, n, also, "F")
    if k not in _C: _, mk, cls, _ = ep.spr(n, grime=.07); _C[k] = np.isin(cls, FOLK + tuple(also)) & mk
    return _C[k]
def mist(im, y, h, t, k=.7, c=(150, 146, 142), c2=(196, 192, 182), sp=9, seed=23, sx=70, sy=12, keep=None):
    """골짜기에 깔려 흐르는 안개"""
    g = np.exp(-((YS - y) / h) ** 2); n = L.flow(t * sp, sx, sy, seed, 4); v = g * (k + (n - .5) * 2.0); v = v if keep is None else np.where(keep, 0, v); im = put(im, c, v > .42 + BT * .32); return put(im, c2, v > .92 + BT * .34)
def daynight(day, night, u): a = np.array(day.convert("RGB")); b = np.asarray(night.convert("RGB")); m = BT < u; a[m] = b[m]; return Image.fromarray(a)
@lru_cache(None)
def _sky(D, n): a = np.asarray(Image.open(f"{D}/{n}_alb.png").convert("RGBA"))[..., 3] > 127; return int(np.percentile(np.where(a.any(0), a.argmax(0), 400), 60))
def skyline(ep, n): return max(150, _sky(ep.D if hasattr(ep, "D") else ep.d, n))
def outdoor(ep, n, t, seed=9, sun=322, dx=0.0, night=False, sw=.7, cl=True, k=1.0, water=True, dy=0, moon=(292, 236, 13)):
    """하늘+구름+물+땅 결을 합친 야외 장면"""
    hz = int(ep.anc(n)["hz"][1]) + 1; q, sh = land(ep, n, hz, night, k); sk = skyline(ep, n); im = L.night_sky(max(hz, 60), seed, drift=t * 4, moon=moon, t=t) if night else L.sky(sk + 34, seed, drift=t * 5, sun=(sun, None))
    if cl: im = L.cloud_row(im, sk - 16, t * 5, 41, 30, 9, 18, (K[0], K[1], K[2], S[1]) if night else (K[1], K[2], K[3], K[4]), 34, 720, 60, -.04)
    if water: im = L.ocean(im, hz, t, dx=dx, sun=sun if not night else moon[0], swell=sw, shade=sh)
    im.paste(q, (0, dy), q); return im
def arrow(im, P, u, c, w=7, dash=False, t=0.0, head=11):
    """길을 따라 자라는 굵은 화살표(외곽선·윗면 밝은 줄)"""
    P = [np.array(p, float) for p in P]; S_ = [0]; [S_.append(S_[-1] + np.linalg.norm(b - a)) for a, b in zip(P, P[1:])]; L_ = S_[-1] * clamp(u); Q_ = [P[0]]
    for i in range(1, len(P)):
        if S_[i] <= L_: Q_.append(P[i])
        else: Q_.append(P[i - 1] + (P[i] - P[i - 1]) * (L_ - S_[i - 1]) / max(1e-6, S_[i] - S_[i - 1])); break
    if len(Q_) < 2 or L_ < 4: return im
    d = ImageDraw.Draw(im); pt = [tuple(q) for q in Q_]; v = Q_[-1] - Q_[-2]; v = v / max(1e-6, np.linalg.norm(v)); n = np.array([-v[1], v[0]]); e = Q_[-1]; hd = lambda s, b: [tuple(e + v * (head + b)), tuple(e - v * b + n * (s + b)), tuple(e - v * b - n * (s + b))]
    dk = tuple(int(x * .6) for x in c)
    if dash:
        seg_ = 0
        for a, b in zip(Q_, Q_[1:]):
            l = np.linalg.norm(b - a); q = -((t * 12 + seg_) % 12); seg_ += l
            while q < l: A_, B_ = max(0, q), min(l, q + 7); B_ > A_ and (d.line([tuple(a + (b - a) * A_ / l), tuple(a + (b - a) * B_ / l)], fill=INK, width=w + 2), d.line([tuple(a + (b - a) * A_ / l), tuple(a + (b - a) * B_ / l)], fill=c, width=w - 2)); q += 12
    else: d.line([(x + 1, y + 3) for x, y in pt], fill=INK, width=w + 3, joint="curve"); d.line(pt, fill=INK, width=w + 3, joint="curve"); d.line(pt, fill=dk, width=w, joint="curve"); d.line([(x, y - 1) for x, y in pt], fill=c, width=w - 3, joint="curve")
    d.polygon(hd(head * .8, 2), fill=INK); d.polygon(hd(head * .8 - 1, 0), fill=c); return im
def river(im, v, P, c=(88, 146, 158), w=3):
    """지도에 큰 강을 개략으로"""
    d = ImageDraw.Draw(im); q = [v.px(*p) for p in P]; r = [q[0]]
    for a, b in zip(q, q[1:]): r += [(a[0] + (b[0] - a[0]) * k / 6 + 1.5 * math.sin(k * 2 + a[0]), a[1] + (b[1] - a[1]) * k / 6 + 1.2 * math.cos(k * 1.7 + a[1])) for k in range(1, 7)]
    d.line(r, fill=(24, 48, 60), width=w + 2, joint="curve"); d.line(r, fill=c, width=w, joint="curve"); d.line(r, fill=(150, 196, 196), width=1); return im
# ---------------- 눈·불빛 ----------------
def snow(im, t, n=120, w=-16, seed=4, big=0):
    """흩날리는 눈: 가까울수록 크고 빠르다"""
    rn = random.Random(seed); d = ImageDraw.Draw(im)
    for i in range(n):
        z = rn.uniform(.4, 1.6); x = (rn.uniform(0, 400) + t * w * z + 9 * math.sin(t * 1.1 * z + i)) % 400 - 20; y = (rn.uniform(0, 660) + t * 46 * z) % 660 - 10; c = (CREAM[2] if z > 1.2 else (200, 206, 210) if z > .8 else (140, 152, 168))
        if z > 1.35: d.rectangle([x, y, x + 1 + big, y + 1 + big], fill=c)
        else: d.point((x, y), fill=c)
    return im
_LM = {}
def lamps(ep, im, n, t):
    """밤에 켜진 창에서 번지는 불빛"""
    if (ep.id, n) not in _LM:
        q, mk, cls, _ = ep.spr(n, grime=.07); from scipy.ndimage import distance_transform_edt as edt; w = np.isin(cls, ("winl", "lamp")) & mk; _LM[ep.id, n] = (w, edt(~w), q)
    w, e, q = _LM[ep.id, n]; g = np.clip(1 - e / 13, 0, 1) * (.62 + .07 * math.sin(t * 4)) * (YS > 150); im = put(im, (150, 104, 66), (g > BT * .9 + .06) & ~w); im = put(im, (214, 158, 92), (g > BT + .42) & ~w); a = np.array(im); a[w] = np.array(q)[..., :3][w]; return Image.fromarray(a)
