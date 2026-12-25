"""밀리도트 화풍 v3 공용 도구 (편 소재와 무관하게 쓴다). px.py 위에 얹는 층이며 px.py는 바꾸지 않는다.
원칙: 색 18개 한 벌(따뜻한 빛·차가운 그림자) / 해는 화면 오른쪽 하나 / 부품마다 외곽선 / 불·연기·하늘은 노이즈를 색 단계로 끊고 경계만 디더(블러 0).
  toon3(폴더, 샷)      3D 3패스 → 장비·땅 도트(재질별 3단 + 모서리 빛 + 부품 외곽선 + 먼 땅 안개)
  sky·ridge            노을 하늘(구름 결)·산 능선    fire·smoke  불꽃·연기 덩어리(해 쪽이 밝음)    light_splash  불빛이 주변을 물들임    dust·debris 흙먼지·파편(t로 움직임)
  hatch                잘린 단면의 금속 결          title       하늘에 바로 얹는 외곽선 도트 제목  streaks·sparks 속도선·불티"""
import math, random, os, json
import numpy as np
from PIL import Image, ImageDraw
import px
import sys as _sys, os as _os, multiprocessing as _mp
if _mp.parent_process() is None and _os.path.basename(_sys.argv[0]).startswith("px_md"):
    import px_gate; px_gate.watch()                                                                  # 일꾼이 죽어 멈춘 렌더는 3분 안에 스스로 끝낸다
    if "--preview" in _sys.argv: px_gate.low(); px_gate.wait("preview", 2)                             # 미리보기는 2개까지, 최종 렌더에 CPU 양보
from px import W, H, BT, INK, CREAM, GOLD, FB11, FB22
# 하늘 6 + 흙 3 + 올리브 3 + 금속 2(+크림) + 글자 2 + 강조 1 + 먹 1 = 18색
K = ((17, 22, 29), (34, 44, 54), (70, 66, 72), (136, 84, 62), (206, 128, 62), (246, 196, 104))
E = ((36, 29, 29), (84, 62, 46), (146, 102, 62))
O = ((40, 46, 34), (92, 100, 52), (172, 160, 86))
S = (K[1], (104, 108, 110), CREAM[1])
RED = (184, 52, 34)
PAL = [INK, *K, *E, *O, S[1], CREAM[1], CREAM[2], GOLD[1], RED]
YS, XS = np.mgrid[0:H, 0:W].astype(np.float32)
lin = lambda c: tuple(round(255 * (12.92 * v if v <= .0031308 else 1.055 * v ** (1 / 2.4) - .055)) for v in c)

_NT = {}
def _ntab(seed):
    """무늬 표(한 번만 만든다): 네 모서리 값을 같은 번호로 꺼내도록 한 칸씩 민 표 4장"""
    if seed not in _NT:
        t = np.random.default_rng(seed).random((128, 128)); a = np.roll(t, -1, 0); _NT[seed] = (t, t.ravel(), a.ravel(), np.roll(t, -1, 1).ravel(), np.roll(a, -1, 1).ravel())
    return _NT[seed]
def _sep(x, y):
    """가로 좌표는 칸마다, 세로 좌표는 줄마다만 다른가(하늘·구름처럼)"""
    return getattr(x, "ndim", 0) == 2 and getattr(y, "ndim", 0) == 2 and x.shape == y.shape and x.size > 4096 and (x[-1] == x[0]).all() and (y[:, -1] == y[:, 0]).all() and (x == x[:1]).all() and (y == y[:, :1]).all()
def _vn1(x, y, seed):
    """x=가로 한 줄, y=세로 한 줄 → 전체 그림. 가로 섞기를 무늬 표 128줄에만 해 두고 줄을 골라 쓴다"""
    t = _ntab(seed)[0]; xi, yi = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - xi, y - yi; u, v = u * u * (3 - 2 * u), (v * v * (3 - 2 * v))[:, None]
    r = (t[xi & 127] * (1 - u)[:, None] + t[(xi + 1) & 127] * u[:, None]).T; o = r[yi & 127]; o *= 1 - v; q = r[(yi + 1) & 127]; q *= v; o += q; return o
def vnoise(x, y, seed=0):
    if _sep(x, y): return _vn1(x[0], y[:, 0], seed)
    _, t00, t10, t01, t11 = _ntab(seed); xi, yi = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - xi, y - yi
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); k = ((xi & 127) << 7) + (yi & 127); p = 1 - u
    return (t00.take(k) * p + t10.take(k) * u) * (1 - v) + (t01.take(k) * p + t11.take(k) * u) * v
def fbm(x, y, seed=0, o=4):
    if _sep(x, y): a, b = x[0], y[:, 0]; return sum(_vn1(a * 2 ** i, b * 2 ** i, seed + i) / 2 ** (i + 1) for i in range(o)) / (1 - .5 ** o)
    return sum(vnoise(x * 2 ** i, y * 2 ** i, seed + i) / 2 ** (i + 1) for i in range(o)) / (1 - .5 ** o)

def steps(v, cols, soft=1.0, bt=None):
    """0~1 값을 색 단계로 끊는다. 단계 경계만 디더(soft=경계 폭, 1이면 전 구간 디더)"""
    n = len(cols) - 1; x = np.clip(v, 0, 1) * n; i = np.floor(x); f = np.clip((x - i - .5) / max(soft, 1e-3) + .5, 0, 1)
    return np.array(cols, np.uint8)[np.clip(i + (f > (BT if bt is None else bt) + .03), 0, n).astype(int)]
def put(im, rgb, mask): a = np.array(im); a[mask] = rgb[mask] if getattr(rgb, "ndim", 0) == 3 else rgb; return Image.fromarray(a)

def sky(hz, seed=3, sun=(330, None), drift=0.0):
    """노을: 위는 어둡고(제목 자리) 지평선·해 쪽만 타오른다"""
    sy = hz if sun[1] is None else sun[1]; v = np.clip(YS / hz, 0, 1.2)
    glow = np.exp(-(((XS - sun[0]) / 190) ** 2 + ((YS - sy) / 105) ** 2)); n = fbm((XS + drift) / 95, YS / 13, seed)
    base = .50 * v ** 2.6 + .52 * glow + .10 * (n - .5)
    a = steps(base, K, .55); cl = np.clip((n - .56) * 5, 0, 1) * (v > .12) * (v < .97)              # 구름: 윗면 어둡고 해 쪽 아랫면이 탄다
    under = fbm((XS + drift) / 95, (YS - 4) / 13, seed) > n
    c = steps(np.clip(base + np.where(under, .20, -.10), 0, 1), K, .4); m = cl > BT + .05; a[m] = c[m]; a[YS >= hz] = E[1]
    return Image.fromarray(a)

def ridge(im, hz, h, seed, cols, scale=70, trees=0):
    """산 능선: 해 쪽(오른쪽) 비탈은 밝게, 골은 디더"""
    x = np.arange(W + 8) / scale; y = hz - h * (.35 + fbm(x, x * 0 + seed, seed, 5)); y = y[:W]; top = YS >= y[None]
    m = top & (YS < hz + 6); slope = fbm(XS / 17 + (YS - y) * .05, YS / 26, seed + 9) + np.clip(np.gradient(y), -1, 1)[None] * .22
    im = put(im, steps(np.clip((slope - .30) * 1.7, 0, 1), cols, .5), m); d = ImageDraw.Draw(im); rn = random.Random(seed)
    for _ in range(trees):
        tx = rn.randrange(W); ty = int(y[tx]) + 2; hh = rn.randrange(5, 12)
        for k in range(hh): d.line([tx - k // 3, ty - hh + k, tx + k // 3, ty - hh + k], fill=cols[0])
    return im

RAMP = dict(soil=E, rock=(K[2], S[1], CREAM[1]), bag=(E[0], E[1], E[2]), brick=(O[0], O[1], O[2]), grass=(INK, O[0], O[1]), steel=S, sec=(S[1], S[2], CREAM[2]), secb=(E[1], K[3], K[4]),
            expl=(K[3], K[4], K[5]), burnt=(INK, K[0], K[1]), copper=(E[1], K[3], K[5]), white=(S[1], CREAM[1], CREAM[2]), dark=(INK, K[0], K[1]))
MATC = dict(soil=(0.33, 0.24, 0.14), rock=(0.50, 0.45, 0.42), bag=(0.62, 0.52, 0.30), brick=(0.46, 0.50, 0.24), grass=(0.12, 0.30, 0.05), steel=(0.55, 0.57, 0.60), sec=(0.80, 0.82, 0.86), secb=(0.80, 0.35, 0.10),
            expl=(0.95, 0.75, 0.10), burnt=(0.02, 0.01, 0.03), copper=(0.60, 0.20, 0.05), white=(0.95, 0.93, 0.85), dark=(0.10, 0.05, 0.16))
TANKC = [((.30, .34, .17), O), ((.06, .065, .05), (INK, K[1], K[2])), ((.35, .36, .34), S), ((.03, .03, .03), (INK, K[0], K[2])), ((.05, .08, .10), (K[0], K[1], K[5])), ((1, .95, .8), (CREAM[1], CREAM[2], CREAM[2]))]

_GR = []
def _grime():
    if not _GR: _GR.append(fbm(XS / 5, YS / 5, 7, 3))
    return _GR[0]
def _nb(m, dy, dx):
    """np.roll이 반대쪽 끝에서 끌고 온 줄은 지운다(화면 끝에 얇은 선이 생기던 문제)"""
    if dy: m[0 if dy > 0 else -1] = False
    if dx: m[:, 0 if dx > 0 else -1] = False
    return m
def toon3(D, n, bands=(.47, .80), hz=None, grime=.10):
    """→ (RGBA, 재질이름 배열, 밝기 배열). 그림자 단계에서도 부품 경계가 살아 있게 부품 외곽선은 어두운 단계색으로"""
    rd = lambda t: np.asarray(Image.open(f"{D}/{n}_{t}.png").convert("RGBA")).astype(np.float32)
    L, A, Q = rd("lit"), rd("alb"), rd("oid"); obj = A[..., 3] > 127; s = L[..., :3].mean(-1) / 255
    names = list(MATC) + [f"t{i}" for i in range(len(TANKC))]; keys = np.array([lin(c) for c in MATC.values()] + [lin(c) for c, _ in TANKC], np.float32); ramps = [RAMP[k] for k in MATC] + [r for _, r in TANKC]
    c8 = A[..., :3].astype(np.int32); uq, iv = np.unique((c8[..., 0] << 16) | (c8[..., 1] << 8) | c8[..., 2], return_inverse=True)   # 같은 색은 한 번만 재질표와 비교
    uc = np.stack([uq >> 16, (uq >> 8) & 255, uq & 255], -1).astype(np.float32); near = np.concatenate([np.argmin(((uc[i:i + 4096, None] - keys) ** 2).sum(-1), -1) for i in range(0, len(uc), 4096)]); cls = near[iv.reshape(A.shape[:2])]
    s = s + (_grime() - .5) * grime + (BT - .5) * .07
    so = cls == list(MATC).index("soil"); z = np.clip(YS - (hz or 300), 3, None)                       # 땅: 원근에 맞춘 흙 얼룩·자갈
    if so.any(): zs = z[so]; s[so] = s[so] + (fbm((XS[so] - 180) / zs * 9 + 40, 900 / zs, 12, 4) - .5) * .75 - .02
    b = (s > bands[0]).astype(int) + (s > np.where(so, .78, bands[1])).astype(int); lut = np.array(ramps, np.uint8); out = np.zeros((H, W, 4), np.uint8); out[..., :3] = lut[cls, b]; out[..., 3] = obj * 255
    soil = cls == names.index("soil"); eq = lambda dy, dx: _nb(np.abs(Q[..., :3] - np.roll(Q[..., :3], (dy, dx), (0, 1))).sum(-1) > 6, dy, dx)
    e = obj & (eq(1, 0) | eq(0, 1)) & ~soil; out[e, :3] = np.array([r[0] if r[0] != S[0] else K[0] for r in ramps], np.uint8)[cls][e]
    glint = obj & ~soil & np.roll(e, 1, 0) & ~e & (b == 2); out[glint, :3] = K[5]                       # 윗모서리에 걸린 노을빛
    ns = obj & ~soil; sil = np.zeros_like(obj)
    for sh in ((1, 0), (-1, 0), (0, 1), (0, -1)): sil |= _nb(np.roll(ns, sh, (0, 1)), *sh)
    sil &= ~ns; out[sil, :3] = INK; out[sil, 3] = 255
    if hz is not None:
        rn = random.Random(4)                                                                          # 자갈: 해 쪽 밝은 점 + 왼쪽 그림자
        for _ in range(150):
            y = int(hz + 12 + (H - hz) * rn.random() ** 1.3); x = rn.randrange(6, W - 6); w = 1 + int((y - hz) / 90) + rn.randrange(2)
            if y < H - 3 and soil[y, x - w:x + w + 1].all(): out[y, x:x + w, :3] = E[2]; out[y + 1, x - w:x + w, :3] = E[0]                                                                                 # 먼 땅은 노을 안개에 묻힌다
        far = soil & (np.clip(1 - (YS - hz) / 42, 0, 1) * .8 > BT); out[far, :3] = np.where((b[far] == 2)[:, None], K[4], K[3])
    return Image.fromarray(out), np.array(names)[cls], s

def _box(items):
    """도형들이 닿는 칸만 계산(전체 화면보다 몇 배 빠름)"""
    x0 = max(0, int(min(a for a, *_ in items)) - 4); y0 = max(0, int(min(b for _, b, *_ in items)) - 4); x1 = min(W, int(max(c for *_, c, _ in items)) + 5); y1 = min(H, int(max(d for *_, d in items)) + 5)
    return (slice(y0, y1), slice(x0, x1)) if x1 > x0 and y1 > y0 else None
def _paint(im, sl, rgb, mask): a = np.array(im); a[sl][mask] = rgb[mask]; return Image.fromarray(a)

def fire(im, blobs, seed=1, sc=15, cols=(E[1], RED, K[4], GOLD[1], K[5], CREAM[2]), rag=.62, t=0.0, heat=1.0):
    """불덩이 [(x, y, rx, ry, 각도)]: 속은 흰노랑, 겉은 붉고 뜯긴 가장자리. t=흐른 초(불길이 위로 일렁임), heat=1→0 식으며 붉어지고 뜯긴다"""
    blobs = [b for b in blobs if min(b[2], b[3]) > 1]
    if not blobs or heat <= 0: return im
    sl = _box([(x - max(rx, ry) * 1.1, y - max(rx, ry) * 1.1, x + max(rx, ry) * 1.1, y + max(rx, ry) * 1.1) for x, y, rx, ry, _ in blobs])
    if sl is None: return im
    X, Y = XS[sl], YS[sl]; f = np.zeros(X.shape, np.float32); up = t * 46
    for x, y, rx, ry, a in blobs:
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); u = ((X - x) * c + (Y - y) * s) / rx; v = (-(X - x) * s + (Y - y) * c) / ry; f = np.maximum(f, 1 - np.sqrt(u * u + v * v))
    wx, wy = fbm(X / 22, (Y + up) / 22, seed + 20) * 30, fbm(X / 22, (Y + up) / 22, seed + 30) * 30; n = fbm((X + wx) / sc, (Y + up + wy) / sc, seed)
    v = np.where(f > 0, f * 1.35 + (n - .5) * 2 * rag * (1 - f * .55), -1) - (1 - heat) * .95; return _paint(im, sl, steps(np.clip(v, 0, 1), cols, .35, BT[sl]), v > .04 + BT[sl] * .10)

def smoke(im, puffs, seed=2, cols=(K[0], K[1], K[2], K[3]), dens=1.0, sc=17, t=0.0):
    """연기 [(x, y, r)]: 덩어리마다 해 쪽(오른쪽 위) 밝고 반대쪽 어두운 3단 이상. t=흐른 초(결이 천천히 뒤집힘)"""
    puffs = [p for p in puffs if p[2] > 1]
    if not puffs or dens <= 0: return im
    sl = _box([(x - r - 6, y - r - 6, x + r + 6, y + r + 6) for x, y, r in puffs])
    if sl is None: return im
    X, Y = XS[sl], YS[sl]
    def f(dx, dy):
        v = np.zeros(X.shape, np.float32)
        for x, y, r in puffs: v = np.maximum(v, 1 - np.hypot(X + dx - x, Y + dy - y) / r)
        return v + (fbm((X + dx) / sc, (Y + dy + t * 18) / sc, seed) - .5) * .95 * (v > 0)
    a = f(0, 0); lit = (a - f(6, -5)) * 1.5 + .40; return _paint(im, sl, steps(np.clip(lit, 0, 1), cols, .5, BT[sl]), (a > .16) & (np.clip(a * 3, 0, 1) * dens > BT[sl]))

def dust(im, t, n=26, seed=5, y0=300, y1=600, wind=-16, cols=(E[2], K[3], K[4])):
    """바람에 흐르는 흙먼지·불티 점(t를 멈추면 공중에 선다)"""
    a = np.array(im); rn = random.Random(seed)
    for _ in range(n):
        x0, y, sp, ph, c = rn.uniform(0, W), rn.uniform(y0, y1), rn.uniform(.5, 1.6), rn.uniform(0, 6.3), rn.choice(cols); x = int((x0 + wind * sp * t) % W); yy = int(y + math.sin(t * 1.3 + ph) * 4)
        if 0 <= yy < H: a[yy, x:x + (2 if sp > 1.2 else 1)] = c
    return Image.fromarray(a)

def meadow(im, t, y0=560, seed=3, dx=0.0, n=150):
    """전경 풀숲: 어두운 흙 둔덕 + 바람에 흔들리는 풀잎(해 쪽 잎만 밝게). dx=전경 흐름"""
    x = np.arange(W); top = y0 + 26 * fbm((x + dx) / 60, x * 0 + seed, seed, 4) - 10 * np.abs(x / W - .45); g = YS >= top[None]
    v = fbm((XS + dx) / 9, YS / 5, seed + 2) * .9 - (YS - top[None]) / 160; im = put(im, steps(np.clip(v, 0, 1), (INK, E[0], E[1]), .6), g); d = ImageDraw.Draw(im); rn = random.Random(seed); tt = int(t * 12) / 12
    for _ in range(n):
        q = rn.uniform(-20, W + 40); X = q - dx % 1 - (dx - dx % 1); h = rn.uniform(12, 44) * (1.25 if rn.random() < .15 else 1); b = top[int(min(W - 1, max(0, X)))] + rn.uniform(2, 26); lean = rn.uniform(-.25, .35) + .16 * math.sin(tt * 2.2 + X * .03 + rn.uniform(0, .8)); c = rn.choice((INK, INK, O[0], O[0], O[1])); px0 = X
        for k in range(1, 5):
            u = k / 4; nx, ny = X - lean * h * u * u, b - h * u; d.line([px0, b - h * (k - 1) / 4, nx, ny], fill=c, width=2 if k < 3 else 1); px0 = nx
        if c == O[1]: d.point((px0, b - h), fill=O[2])
    return im

def debris(im, t, n, x, y, seed=1, spd=(40, 170), ang=(-170, -10), g=190.0, life=1.4, cols=(INK, K[1], S[1], E[2])):
    """충격 파편: 포물선으로 튀어 떨어지는 2~4칸 조각"""
    if not 0 <= t < life: return im
    d = ImageDraw.Draw(im); rn = random.Random(seed)
    for _ in range(n):
        a = math.radians(rn.uniform(*ang)); v = rn.uniform(*spd); L = life * rn.uniform(.5, 1); r = rn.choice((1, 1, 2)); c = rn.choice(cols); vx, vy = math.cos(a) * v, math.sin(a) * v
        if t < L: X, Y = x + vx * t, y + vy * t + g * t * t / 2; d.rectangle([X - r, Y - r, X + r, Y + r - 1], fill=c, outline=INK if r > 1 else None)
    return im

def light_splash(im, mask, x, y, r, c=K[4], c2=K[5], k=.75):
    """불빛이 가까운 면을 물들임(디더 점으로만)"""
    q = 1 - np.hypot(XS - x, YS - y) / r; im = put(im, c, mask & (q * k > BT)); return put(im, c2, mask & ((q - .45) * k * 1.6 > BT))

def hatch(im, mask, c, ang=1, gap=6, seed=3):
    """잘린 금속의 결: 빗금 + 드문 흠집"""
    q = (XS + ang * YS + (fbm(XS / 9, YS / 9, seed) * 3).astype(int)) % gap; return put(im, c, mask & (q < 1) & (fbm(XS / 6, YS / 6, seed + 4) > .36))

def streaks(im, x, y, ang, spread, n, r0, r1, seed=1, cols=(K[5], K[4])):
    d = ImageDraw.Draw(im); rn = random.Random(seed)
    for i in range(n):
        a = math.radians(ang + rn.uniform(-spread, spread)); p = rn.uniform(r0, r1); q = p + rn.uniform(5, 26); d.line([x + math.cos(a) * p, y + math.sin(a) * p, x + math.cos(a) * q, y + math.sin(a) * q], fill=rn.choice(cols))
        if i % 3 == 0: d.rectangle([x + math.cos(a) * q - 1, y + math.sin(a) * q - 1, x + math.cos(a) * q, y + math.sin(a) * q], fill=CREAM[2])
    return im

def title(im, x, y, s, c=CREAM[2], scale=2, f=FB22, w=2):
    """외곽선 도트 글자(가운데 맞춤). 반환: (x0,y0,x1,y1)"""
    l, t, r, b = f.getbbox(s); m = Image.new("L", (r - l, b - t)); d = ImageDraw.Draw(m); d.fontmode = "1"; d.text((-l, -t), s, fill=255, font=f); m = m.resize((m.width * scale, m.height * scale), Image.NEAREST)
    x0, y0 = x - m.width // 2, y
    for dx in range(-w, w + 1):
        for dy in range(-w, w + 3): im.paste(INK, (x0 + dx, y0 + dy), m)
    im.paste(c, (x0, y0), m); return x0, y0, x0 + m.width, y0 + m.height

# ======== 밤 장면(MD124에서 추가): 달빛 층(night)과 불빛 층(<샷>F)을 섞어 점화 순간 주변이 물든다 ========
NMAP = {E[0]: K[0], E[1]: K[1], E[2]: K[2], O[0]: K[0], O[1]: O[0], O[2]: O[1], S[1]: K[2], CREAM[1]: S[1], CREAM[2]: CREAM[1], K[1]: K[0], K[2]: K[1], K[3]: K[2], K[4]: K[3], K[5]: S[1]}
def night(rgba):
    """노을 색 도트를 달밤 색으로 한 단계씩 내린다"""
    a = np.array(rgba); o = a.copy()
    for c, n in NMAP.items(): o[(a[..., :3] == c).all(-1), :3] = n
    return Image.fromarray(o)

def night_sky(hz, seed=3, drift=0.0, moon=(300, 236, 15), stars=90, t=0.0):
    """달밤 하늘: 별·구름 결·달무리(단계), 지평선만 희미하게 붉다"""
    v = np.clip(YS / hz, 0, 1.2); n = fbm((XS + drift) / 95, YS / 13, seed); q = np.hypot(XS - moon[0], YS - moon[1]) if moon else XS * 0 + 999
    base = .16 + .34 * v ** 3 + .42 * np.exp(-(q / 62) ** 2) + .10 * (n - .5); a = steps(base, K[:3], .5); rn = random.Random(seed)
    for i in range(stars):
        x, y = rn.randrange(W), int(rn.randrange(4, max(5, int(hz) - 24)) ** 1.0); on = math.sin(t * rn.uniform(1.5, 4) + i) > -.55; a[y, x] = (S[1], CREAM[1], K[2])[i % 3] if on else K[1]
    cl = np.clip((n - .54) * 5, 0, 1) * (v > .10); up = np.clip(.18 + .30 * v + .75 * np.exp(-(q / 80) ** 2) + np.where(fbm((XS + drift + 3) / 95, (YS - 3) / 13, seed) < n, .16, -.10), 0, 1)
    m = cl > BT + .05; a[m] = steps(up, (K[0], K[1], K[2], S[1]), .45)[m]
    if moon:
        d = q < moon[2]; a[d] = steps(np.clip(.95 - ((XS - moon[0] + 5) ** 2 + (YS - moon[1] - 4) ** 2) ** .5 / moon[2] * .25 + (fbm(XS / 5, YS / 5, 9) - .5) * .7, 0, 1), (S[1], CREAM[1], CREAM[2]), .4)[d]
        veil = d & (cl > .55 + BT * .4); a[veil] = K[2]
    h = np.clip((v - .86) / .14, 0, 1) * .42; a[(h > BT) & (YS < hz)] = K[3] if not moon else K[2]; a[YS >= hz] = K[0]; return Image.fromarray(a)

def firelight(im, day, lit, k, mask=None):
    """im(밤 그림) 위에 불빛에 드러난 색을 얹는다. day=toon3(<샷>F)의 RGBA, lit=그 밝기 배열, k=세기(0~1.5, 깜박임)"""
    if k <= 0: return im
    d = np.asarray(day); ob = d[..., 3] > 0 if mask is None else mask & (d[..., 3] > 0); q = np.clip(lit, 0, 1.2) * k; a = np.array(im); m = ob & (q > .10 + BT * .42); a[m] = d[..., :3][m]
    ink = (d[..., :3] == INK).all(-1); a[m & ~ink & (q > .66 + BT * .5)] = K[4]; a[m & ~ink & (q > .98 + BT * .5)] = K[5]; return Image.fromarray(a)

SEA = ((14, 24, 34), (26, 48, 62), (52, 88, 98))
def under(im, hy, t, glow=0.0, gx=180):
    """물속: 깊을수록 어두운 3단 + 비스듬한 빛줄기 + 수면 물결(밝은 마루). glow=수면에 번지는 불빛"""
    wv = hy + 2.4 * np.sin(XS[0] / 17 + t * 1.6) + 1.6 * np.sin(XS[0] / 7.3 - t * 2.3); u = YS - wv[None]; dp = np.clip(u / (H - hy), 0, 1)
    ray = np.clip(np.sin((XS + u * .55) / 23 + math.sin(t * .3) + 3 * fbm((XS + u * .55) / 60, XS * 0 + t * .12, 4)) - .15, 0, 1) * (1 - dp) ** 1.6
    v = .62 * (1 - dp) ** 1.5 + .34 * ray + .16 * (fbm(XS / 30 + t * .1, YS / 11, 7) - .5); im = put(im, steps(np.clip(v, 0, 1), SEA, .6), u >= 0); far = (u < 0) & (u > -16)
    crest = (u >= 0) & (u < 2 + 2 * (fbm(XS / 9 + t * .5, XS * 0, 5) > .5)); im = put(im, CREAM[1], crest); im = put(im, S[1], (u >= 3) & (u < 5) & (BT < .5))
    if glow > 0: q = glow * (1 - np.abs(XS - gx) / 150) * np.clip(1 - u / 60, 0, 1); im = put(im, K[4], (u >= 0) & (q * .9 > BT + .1)); im = put(im, K[5], (u >= 0) & (u < 6) & (q > BT + .25))
    return im

def bubbles(im, t, x, y0, y1, n=26, w=16, seed=4, sp=60, cols=(CREAM[1], S[1], SEA[2])):
    """솟는 거품: y0(아래)→y1(위)로 흔들리며 올라간다"""
    d = ImageDraw.Draw(im); rn = random.Random(seed)
    for i in range(n):
        p = (t * sp * rn.uniform(.7, 1.4) / max(1, y0 - y1) + rn.random()) % 1; r = rn.choice((1, 1, 2, 3)); X = x + rn.uniform(-w, w) * (.5 + p * .7) + 3 * math.sin(t * 5 + i); Y = y0 + (y1 - y0) * p; c = cols[i % 3]
        if r == 1: d.point((X, Y), fill=c)
        else: d.ellipse([X - r, Y - r, X + r, Y + r], outline=c); d.point((X + 1, Y - 1), fill=CREAM[2])
    return im

# ---------------- 구름바다 (MD101에서 추가) ----------------
from functools import lru_cache as _lru
@_lru(48)
def cloud_strip(seed, h=70, r0=10, r1=30, cols=(K[1], K[2], K[3], K[4]), n=46, w=720, base=130, lift=0.0):
    """옆으로 이어지는(폭 w 반복) 뭉게구름 띠 RGBA. 공 덩어리마다 해 쪽(오른쪽 위) 밝고 왼쪽 아래 어둡다. h=솟는 높이, base=아래 몸통 높이"""
    rn = random.Random(seed); hh = h + base; Y, X = np.mgrid[0:hh, 0:w].astype(np.float32); Z = np.full((hh, w), -1e3, np.float32); V = np.zeros((hh, w), np.float32); ph = [rn.uniform(0, 6.28) for _ in range(3)]
    wob = (fbm(X / 7, Y / 5, seed, 4) - .5) * 13; wy = (fbm(X / 7 + 40, Y / 5, seed + 1, 4) - .5) * 9; puffs = []
    for i in range(n * 2):
        x = rn.uniform(0, w); a = x / w * 6.2832; top = .5 + .28 * math.sin(a * 2 + ph[0]) + .16 * math.sin(a * 5 + ph[1]) + .10 * math.sin(a * 9 + ph[2]); u = rn.random() ** .8; y = h - max(0, top) * h * u + r1 * .55; r = r1 + (r0 - r1) * u * rn.uniform(.6, 1.1)
        puffs.append((x, y, r, 0, 0, (1 - u) * r1 * .8))
        for _ in range(5): q = math.radians(rn.uniform(195, 350)); puffs.append((x + math.cos(q) * r * 1.25, y + math.sin(q) * r * .55, r * rn.uniform(.28, .5), math.cos(q) * .75, math.sin(q) * .75, (1 - u) * r1 * .8 + r * .45))      # 가장자리에 붙는 작은 뭉치
    for x, y, r, nx, ny, zo in puffs:                                                                 # 덩어리가 닿는 칸만 계산(좌우는 이어짐)
        kx, ky = r * 1.5 + 8, r + 7; y0, y1 = max(0, int(y - ky)), min(hh, int(y + ky) + 1)
        if y1 <= y0: continue
        ix = np.arange(int(x - kx), int(x + kx) + 1); g = np.ix_(np.arange(y0, y1), ix % w); f = min(1, r / 14); dx = (ix[None] - x + wob[g] * f) / 1.5; dy = np.arange(y0, y1)[:, None] - y + wy[g] * f
        q = r * r - dx * dx - dy * dy * 1.5; z = np.sqrt(np.maximum(q, 0)); zz = z + zo; b = (q > 0) & (zz > Z[g]); Z[g] = np.where(b, zz, Z[g]); V[g] = np.where(b, (dx * .62 - dy * .60 + z * .20) / r * (.5 if nx or ny else .8) + nx * .30 - ny * .42, V[g])
    ys = np.where(Z > -1e3, Y, hh).min(0); fill = (Y > h * .85 + r1 * .4) & (Z < -1e2); ob = (Z > -1e2) | fill
    v = np.where(fill, -.05, V) * .62 + .36 + lift - np.clip((Y - ys[None] - h * .35) / (h * 1.5 + 40), 0, .75) + (fbm(X / 14, Y / 5, seed + 3, 4) - .5) * .5; bt = np.tile(BT, (1, 3))[np.arange(hh) % 4][:, :w] if w % 4 == 0 else .5
    a = np.zeros((hh, w, 4), np.uint8); a[..., :3] = steps(np.clip(v, 0, 1), cols, .42, bt); a[..., 3] = ob * 255; return a
def cloud_row(im, y, dx, *a, **k):
    """구름 띠를 y(윗선)에 dx만큼 왼쪽으로 흘려 그린다"""
    s = cloud_strip(*a, **k); w = s.shape[1]; s = np.take(s, (np.arange(W) + int(dx)) % w, 1); y = int(y); A = np.array(im); y0, y1 = max(0, y), min(H, y + s.shape[0])
    if y1 <= y0: return im
    s = s[y0 - y:y1 - y]; m = s[..., 3] > 0; A[y0:y1][m] = s[..., :3][m]; return Image.fromarray(A)
def cloudsea(im, hz, dx, seed=20, near=True, bob=0.0):
    """지평선 hz 아래를 겹겹의 뭉게구름으로 채운다. dx=흐른 거리(가까운 층일수록 빠르게)"""
    C = (K[0], K[1], K[2], K[3], K[4], K[5]); L_ = ((-7, 10, 3, 7, .10, C[2:6], .10), (4, 18, 5, 12, .2, C[2:6], .02), (22, 30, 8, 18, .36, C[1:6], .04), (52, 46, 11, 28, .62, C[1:6], -.02), (100, 66, 16, 40, 1.0, C[0:5], .02))
    for i, (o, h, r0, r1, sp, cols, lf) in enumerate(L_[:5 if near else 4]): im = cloud_row(im, hz + o - h * .45 + bob * sp, dx * sp + i * 131, seed + i, h, r0, r1, tuple(cols), 60 if i < 3 else 34, 720, 150 if i < 4 else 420, lf)
    return im

# ---------------- 충격파·플라스마 (MD101에서 추가) ----------------
V = ((92, 50, 104), (188, 100, 150), (246, 202, 214))                                              # 전기 띤 기체(이 장면에만 쓰는 강조색)
@_lru(12)
def _flow_tex(sx, sy, seed, o): return fbm((np.arange(sx * 128)[None] + 0.) / sx, np.arange(H)[:, None] / sy, seed, o).astype(np.float32)
def flow(dx, sx, sy, seed, o=3):
    """왼쪽으로 dx칸 흘러간 노이즈 화면(fbm((XS+dx)/sx, YS/sy)와 같음, 미리 계산해 빠름)"""
    t = _flow_tex(sx, sy, seed, o); return np.take(t, (np.arange(W) + int(dx)) % t.shape[1], 1)
def shock(im, x, y, ang, axis=0.0, t=0.0, L=330, w=7, k=1.0, cols=(K[3], K[4], K[5], CREAM[2]), keep=None):
    """코끝 (x, y)에서 뒤(왼쪽)로 퍼지는 충격파 선 2개. ang=퍼짐 각(도), axis=몸통이 기운 각(도, +면 코가 아래). keep=가리지 않을 자리(기체) 마스크"""
    ca, sa = math.cos(math.radians(axis)), math.sin(math.radians(axis)); bx = (x - XS) * ca + (y - YS) * sa; by = -(x - XS) * sa + (y - YS) * ca; a = math.radians(ang)
    n = flow(t * 220, 26, 9, 41, 3) - .5; r = np.hypot(bx, by); out = (np.abs(by) + 1) * math.cos(a) - (bx + 5) * math.sin(a) + n * 5 * np.clip(r / 90, 0, 1); f = np.clip(1 - r / L, 0, 1) * k; front = bx > -8 - 8 * (ang > 60)
    v = np.where((out <= 0) & (out > -w), 1 + out / w * .75, np.where((out <= -w) & (out > -w * 5), .30 * (1 + (out + w) / (w * 4)) + n * .25, 0)) * f ** .6; m = front & (v > BT * .75 + .06)
    if keep is not None: m &= ~keep
    return put(im, steps(np.clip(v * 1.15, 0, 1), cols, .5), m)

def sheath(im, mask, t, k=1.0, r=26, tail=150, cols=(V[0], V[1], K[4], K[5], CREAM[2])):
    """기체 마스크를 감싸 뒤로 흘러가는 플라스마 막(기체 그리기 전에 깐다). k=0~1 세기"""
    from scipy.ndimage import distance_transform_edt as edt
    if k <= 0: return im
    d0 = edt(~mask).astype(np.float32); q = np.full(mask.shape, 1e3, np.float32)
    for i in range(0, 9): c = int(tail * i / 8); d = np.pad(d0[:, c:], ((0, 0), (0, c)), constant_values=1e3); q = np.minimum(q, d + i * i * .42)
    n = flow(t * 260, 34, 9, 51, 4); v = (1 - q / (r * (.55 + n * 1.1))) * k + (n - .5) * .35; return put(im, steps(np.clip(v, 0, 1), cols, .5), v > .05 + BT * .16)

# ---------------- 바다·물속 (MD105·MD100에서 추가) ----------------
Q = ((12, 26, 36), (24, 50, 62), (54, 92, 98), (150, 178, 168))                                      # 바닷물 4단(어두운 물 → 물마루 빛)
@_lru(4)
def _sea_tex(seed, sx=1024):
    x = np.arange(sx)[None] + 0.; y = np.arange(512)[:, None] + 0.; return ((vnoise(x / 8, y / 4, seed) * .5 + vnoise(x / 4, y / 2, seed + 1) * .3 + vnoise(x / 16, y / 8, seed + 2) * .45) / 1.25).astype(np.float32)   # 가로 1024·세로 512로 이어짐
def _sea_at(u, v, seed):
    t = _sea_tex(seed).ravel(); ui, vi = np.floor(u).astype(int), np.floor(v).astype(int); fu, fv = u - ui, v - vi; a, b, c, d = ui & 1023, (ui + 1) & 1023, (vi & 511) << 10, ((vi + 1) & 511) << 10; p = 1 - fu
    return (t.take(c + a) * p + t.take(c + b) * fu) * (1 - fv) + (t.take(d + a) * p + t.take(d + b) * fu) * fv
def ocean(im, hz, t, dx=0.0, seed=70, sun=330, swell=1.0, mask=None, shade=None, y1=H):
    """hz 아래를 물결로. dx=옆으로 흐른 거리(가까울수록 빠름), sun=해가 비치는 x(반짝임 기둥), shade=그림자 마스크(배 밑)"""
    y0 = int(hz); y1 = int(y1)
    if y1 <= y0: return im
    X, Y = XS[y0:y1], YS[y0:y1]; z = np.maximum(Y - hz, .6); k = 420 / (z + 5); u = (X - 180) * k / 26 + dx * .30 + 300; v = 1700 / (z + 6)
    a = _sea_at(u + t * 2.2, v * 3 + t * 5, seed); b = _sea_at(u * .55 - t * 1.4 + 70, v * 1.7 + t * 3, seed + 9); nr = np.clip((z - 24) / 130, 0, 1); e = _sea_at(u * 3.6 + t * 3, v * 8 + t * 9, seed); e2 = _sea_at(u * 11 - t * 4, v * 26 + t * 14, seed + 9); n = a * .55 + b * .55 + ((e - .5) * .50 + (e2 - .5) * .34) * nr   # 가까운 물은 잔물결을 더한다
    far = np.clip(1 - z / 60, 0, 1); col = np.exp(-((X - sun) / (46 + z * .75)) ** 2); val = (n - .40) * (1.5 * swell) * (1 - far * .35) + .26 + far * .22; c = steps(np.clip(val, 0, 1), (Q[0], Q[1], Q[1], Q[2], Q[3]), .45, BT[y0:y1])
    g = (n - .55) * 5 * col * (1 - .55 * nr) + col * .30 * (1 - z / 420) + far * .55 * np.clip(col + .15, 0, 1); gl = g > BT[y0:y1] * .8 + .12; c[gl] = steps(np.clip(g * .8, 0, 1), (K[3], K[4], K[5], CREAM[2]), .5, BT[y0:y1])[gl]
    m = np.ones(X.shape, bool) if mask is None else mask[y0:y1].copy()
    if shade is not None: q = shade[y0:y1] & (n < .62); c[q] = np.where((n[q] > .46)[:, None], Q[1], Q[0])
    A = np.array(im); A[y0:y1][m] = c[m]; return Image.fromarray(A)
def foam(im, pts, t, seed=5, r=7, dens=1.0, cols=(Q[2], Q[3], CREAM[1], CREAM[2])):
    """물거품 띠 [(x, y, 굵기)]를 이어 그린다(뱃전·항적). 결이 t로 흐른다"""
    pts = [p for p in pts if p[2] > .3]; sl = _box([(x - q * 2, y - q, x + q * 2, y + q) for x, y, q in pts]) if pts else None
    if sl is None: return im
    X, Y = XS[sl], YS[sl]; v = np.zeros(X.shape, np.float32)
    for x, y, q in pts: v = np.maximum(v, 1 - np.hypot((X - x) / 1.8, Y - y) / q)
    n = fbm((X + t * 34) / 7, Y / 3.2, seed, 3); v = v * dens + (n - .52) * 1.7 * (v > 0); return _paint(im, sl, steps(np.clip(v, 0, 1), cols, .5, BT[sl]), v > .10 + BT[sl] * .25)
def spray(im, x, y, w, h, u, t, seed=6, lean=0.0, cols=(Q[1], Q[2], Q[3], CREAM[1], CREAM[2])):
    """물기둥·물보라: 폭 w·높이 h, u=0~1 솟았다 1~2 무너짐. (x, y)=수면"""
    if not 0 < u < 2 or h < 2: return im
    g = math.sin(min(u, 1) * 1.5708); fall = max(0, u - 1); sl = _box([(x - w * 1.9 - abs(lean) * h, y - h * 1.25, x + w * 1.9 + abs(lean) * h, y + 10)])
    if sl is None: return im
    X, Y = XS[sl], YS[sl]; q = np.clip((y - Y) / (h * g), -.1, 1.3); cx = x + lean * h * np.maximum(q, 0) ** 1.5; wd = w * (.34 + .66 * np.abs(q - .1) ** 1.6 + .5 * np.exp(-(q / .14) ** 2)); d = 1 - np.abs(X - cx) / np.maximum(wd, 1); n = fbm(X / 6, (Y + t * 90 * (1 - 1.9 * fall)) / 13, seed, 4); n2 = fbm(X / 15 + 9, (Y + t * 50) / 22, seed + 4, 3)
    f = np.minimum(d * 1.5, (1.06 - q) * 1.7) + (n - .5) * 1.5 + (n2 - .5) * .7 - fall * 1.25; v = f * .55 + (X - cx) / np.maximum(wd, 1) * .30 + (n - .5) * .5 + .12; im = _paint(im, sl, steps(np.clip(v, 0, 1), cols, .5, BT[sl]), (f > .10 + BT[sl] * .2) & (Y <= y + 6))
    return debris(im, u * .8, int(26 + w), x, y - h * .3 * g, seed, (h * .5, h * 1.9), (-125, -55), h * 2.4, 1.5, (Q[2], Q[3], CREAM[1], CREAM[2]))
def deep(im_t, surf=-40, seed=80, dx=0.0, bed=None):
    """물속 배경: 깊을수록 어두운 물 + 비스듬한 빛줄기 + 떠다니는 알갱이. surf=수면 y"""
    t = im_t; d = np.clip((YS - surf) / 620, 0, 1); n = flow(dx * .4 + t * 6, 60, 26, seed, 4); a = (XS + (YS - surf) * .62) ; ray = fbm((a + dx * .3) / 34 + t * .10, a * 0 + 3 + t * .22, seed + 5, 3); r = np.clip((ray - .50) * 5, 0, 1) * (1 - d) ** 1.1
    v = .80 * (1 - d) ** 1.5 + r * .34 + (n - .5) * .22; im = Image.fromarray(steps(np.clip(v, 0, 1), (K[0], Q[0], Q[1], Q[2], Q[3]), .5)); return dust(im, t, 46, seed, 60, 640, -10 - 0 * dx, (Q[2], Q[3], Q[2]))
def airbub(im, pts, t, cols=(Q[2], Q[3], CREAM[2])):
    """공기 방울 [(x, y, r)]: 외곽선 고리 + 해 쪽 반짝임"""
    d = ImageDraw.Draw(im)
    for x, y, r in pts:
        x, y, r = int(x), int(y), int(r)
        if r < 1: d.point((x, y), fill=cols[1]); continue
        d.ellipse([x - r, y - r, x + r, y + r], outline=cols[1] if r > 1 else cols[0]); d.point((x + r // 2, y - r // 2), fill=cols[2])
        if r > 2: d.arc([x - r + 1, y - r + 1, x + r - 1, y + r - 1], 40, 170, fill=cols[0])
    return im
def wet(spr, depth=.5):
    """물속 색으로: 따뜻한 빛을 줄이고 청록 쪽으로(외곽선은 유지)"""
    a = np.array(spr); f = a[..., :3].astype(np.float32); y = f.mean(-1, keepdims=True); g = f * (1 - depth) + depth * (y * np.array([.45, .92, .95]) + np.array([4, 16, 22])); a[..., :3] = np.clip(g, 0, 255); return Image.fromarray(a)

# ---------------- 비행운 (MD112에서 추가) ----------------
def contrail(im, p0, p1, w0, w1, t, sp=160.0, dens=1.0, u0=0.0, u1=1.0, seed=6, cols=(K[2], S[1], CREAM[1], CREAM[2]), sc=1.0, ragged=1.0, mask=None):
    """엔진 p0에서 p1까지 곧게 뻗는 비행운: 굵기 w0→w1, 결이 뒤로 sp칸/초 흐름. u0~u1만 그림(양 끝은 뜯겨 사라짐), dens=짙기"""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]; Ln = math.hypot(dx, dy)
    if Ln < 2 or dens <= 0: return im
    c, s = dx / Ln, dy / Ln; a = (XS - p0[0]) * c + (YS - p0[1]) * s; b = -(XS - p0[0]) * s + (YS - p0[1]) * c; q = a / Ln; w = np.maximum(w0 + (w1 - w0) * np.clip(q, 0, 1.4), 1.2); sel = (q > u0 - .03) & (q < u1 + .03) & (np.abs(b) < w * 1.7)
    if not sel.any(): return im
    A, B, Wd, q = a[sel], b[sel], w[sel], q[sel]; f = lambda o: fbm((A - t * sp) / (13 * sc) + 200, (B + o) / (6 * sc) + 50, seed, 4) - .5
    n = f(0); d = 1 - np.abs(B) / Wd + n * 1.5 * ragged; end = np.clip((q - u0) / .06, 0, 1) * np.clip((u1 - q) / .14, 0, 1); d = d - (1 - end) * 1.3; up = -1 if c < 0 else 1
    lit = .52 - up * B / Wd * .42 + (n - f(3 * up)) * 1.5 + n * .5; bt = BT[sel]; on = (d > .12) & (np.clip(d * 2.2, 0, 1) * dens > bt); o = np.array(im); idx = np.where(sel); o[idx[0][on], idx[1][on]] = steps(np.clip(lit, 0, 1), cols, .5, bt)[on]; return Image.fromarray(o)
