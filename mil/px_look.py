"""밀리도트 화풍 v3 공용 도구 (편 소재와 무관하게 쓴다). px.py 위에 얹는 층이며 px.py는 바꾸지 않는다.
원칙: 색 18개 한 벌(따뜻한 빛·차가운 그림자) / 해는 화면 오른쪽 하나 / 부품마다 외곽선 / 불·연기·하늘은 노이즈를 색 단계로 끊고 경계만 디더(블러 0).
  toon3(폴더, 샷)      3D 3패스 → 장비·땅 도트(재질별 3단 + 모서리 빛 + 부품 외곽선 + 먼 땅 안개)
  sky·ridge            노을 하늘(구름 결)·산 능선    fire·smoke  불꽃·연기 덩어리(해 쪽이 밝음)    light_splash  불빛이 주변을 물들임    dust·debris 흙먼지·파편(t로 움직임)
  hatch                잘린 단면의 금속 결          title       하늘에 바로 얹는 외곽선 도트 제목  streaks·sparks 속도선·불티"""
import math, random, os, json
import numpy as np
from PIL import Image, ImageDraw
import px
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

def vnoise(x, y, seed=0):
    t = np.random.default_rng(seed).random((128, 128)); xi, yi = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - xi, y - yi
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); g = lambda a, b: t[a % 128, b % 128]
    return (g(xi, yi) * (1 - u) + g(xi + 1, yi) * u) * (1 - v) + (g(xi, yi + 1) * (1 - u) + g(xi + 1, yi + 1) * u) * v
def fbm(x, y, seed=0, o=4): return sum(vnoise(x * 2 ** i, y * 2 ** i, seed + i) / 2 ** (i + 1) for i in range(o)) / (1 - .5 ** o)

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

def toon3(D, n, bands=(.47, .80), hz=None, grime=.10):
    """→ (RGBA, 재질이름 배열, 밝기 배열). 그림자 단계에서도 부품 경계가 살아 있게 부품 외곽선은 어두운 단계색으로"""
    rd = lambda t: np.asarray(Image.open(f"{D}/{n}_{t}.png").convert("RGBA")).astype(np.float32)
    L, A, Q = rd("lit"), rd("alb"), rd("oid"); obj = A[..., 3] > 127; s = L[..., :3].mean(-1) / 255
    names = list(MATC) + [f"t{i}" for i in range(len(TANKC))]; keys = np.array([lin(c) for c in MATC.values()] + [lin(c) for c, _ in TANKC], np.float32); ramps = [RAMP[k] for k in MATC] + [r for _, r in TANKC]
    cls = np.argmin(((A[..., None, :3] - keys) ** 2).sum(-1), -1); s = s + (fbm(XS / 5, YS / 5, 7, 3) - .5) * grime + (BT - .5) * .07
    so = cls == list(MATC).index("soil"); z = np.clip(YS - (hz or 300), 3, None)                       # 땅: 원근에 맞춘 흙 얼룩·자갈
    s = np.where(so, s + (fbm((XS - 180) / z * 9 + 40, 900 / z, 12, 4) - .5) * .75 - .02, s)
    b = (s > bands[0]).astype(int) + (s > np.where(so, .78, bands[1])).astype(int); lut = np.array(ramps, np.uint8); out = np.zeros((H, W, 4), np.uint8); out[..., :3] = lut[cls, b]; out[..., 3] = obj * 255
    soil = cls == names.index("soil"); eq = lambda dy, dx: np.abs(Q[..., :3] - np.roll(Q[..., :3], (dy, dx), (0, 1))).sum(-1) > 6
    e = obj & (eq(1, 0) | eq(0, 1)) & ~soil; out[e, :3] = np.array([r[0] if r[0] != S[0] else K[0] for r in ramps], np.uint8)[cls][e]
    glint = obj & ~soil & np.roll(e, 1, 0) & ~e & (b == 2); out[glint, :3] = K[5]                       # 윗모서리에 걸린 노을빛
    ns = obj & ~soil; sil = np.zeros_like(obj)
    for sh in ((1, 0), (-1, 0), (0, 1), (0, -1)): sil |= np.roll(ns, sh, (0, 1))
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
