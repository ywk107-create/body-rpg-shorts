"""MD158 양구 해안분지(펀치볼 땅): 남북으로 길쭉하고 남쪽으로 좁아지는 분지, 둘레 산, 조각보 밭, 잘라 낸 땅덩이, 편마암·화강암 돌, 돋보기 든 조사원.
모양 근거: 분지 바닥 남북 약 7km·동서 약 3.5km, 바닥 해발 400~500m, 둘레 산 800~1,300m, 물은 동쪽으로 빠진다(한국민족문화대백과) + 공개 사진. 1칸 = 1km, 높이는 약 2배 과장, 능선 자리는 개략.
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_pb.py a,b px3/MD158 [장 번호,…]"""
from assets_px_people import *
import assets_px_land as LD
import px_pb_mat
S.M.update({k: c for k, (c, _) in px_pb_mat.NM.items()})
from assets_px_template import HZ, Grp
F = 15
n2 = lambda x, y, s: S.noise2(np.asarray(x) + 40, np.asarray(y) + 40, s)
fbn = lambda x, y, s, o=4: sum(n2(x * 2 ** i, y * 2 ** i, s + i) / 2 ** (i + 1) for i in range(o)) / (1 - .5 ** o)
sm = lambda x: (lambda q: q * q * (3 - 2 * q))(np.clip(x, 0, 1))
rdg = lambda x, y, s, o=3: sum((1 - np.abs(2 * n2(x * 2 ** i, y * 2 ** i, s + i) - 1)) / 2 ** (i + 1) for i in range(o)) / (1 - .5 ** o)
PEAK = ((-2.9, 4.6, 1.75, 1.1), (-3.3, 1.2, 1.55, 1.2), (-2.7, -2.7, 1.50, 1.1), (-.4, -5.0, 1.80, 1.2), (2.4, -3.0, 1.15, 1.2), (3.2, 2.6, 1.35, 1.2), (1.4, 5.1, 1.45, 1.2))   # 둘레 봉우리(개략)
def er(X, Y):
    w = np.clip(1.78 * (1 + .085 * Y), 1.05, 2.3); return np.sqrt((X / w) ** 2 + (Y / 3.55) ** 2) + .20 * (fbn(X * .8, Y * .8, 3) - .5) + .10 * (n2(X * 2.6, Y * 2.6, 9) - .5)
def height(X, Y, k=1.0):
    """k=0 가운데와 둘레가 비슷한 옛 높이(개념), 1 지금 모양"""
    e = er(X, Y); s = sm((e - .96) / .62); pk = np.zeros_like(X) + .98
    for x, y, h, w in PEAK: pk = pk + (h - .98) * np.exp(-((X - x) ** 2 + (Y - y) ** 2) / w ** 2)
    rg = rdg(X * .62, Y * .62, 21); mt = pk * (.16 + 1.10 * rg ** 1.25) + .10 * (fbn(X * 2.4, Y * 2.4, 5) - .5); mt = mt * (1 - .46 * sm((e - 1.75) / 1.1))
    gap = np.exp(-((Y - .35 - .22 * X + .25 * np.sin(X * 2.2)) / .26) ** 2) * sm((X - 1.0) / .7); mt = mt * (1 - .80 * gap)
    fl = .05 * (fbn(X * 1.3, Y * 1.3, 14) - .4) + sum(h * np.exp(-((X - x) ** 2 + (Y - y) ** 2) / r ** 2) for x, y, r, h in ((-.5, .9, .34, .17), (.55, -1.0, .30, .14), (.35, 2.1, .36, .15), (-.6, -1.7, .24, .10)))
    now = fl * (1 - s) + mt * s; up = 1.02 * (.62 + .52 * rg) + .10 * (fbn(X * 2.4, Y * 2.4, 5) - .5); old = up * (1 - s) + mt * s; return old + (now - old) * k
FN = ["fo1", "fo2", "fa1", "fa2", "fa3", "fa4", "vin", "lane"]
def paint(X, Y, grow=1.0):
    """숲 / 네모난 밭 / 비닐하우스 / 길. grow=0~1 밭이 하나씩 생긴다"""
    e = er(X, Y); a = .30; u = X * math.cos(a) + Y * math.sin(a) + .10 * np.sin(Y * 1.7); v = -X * math.sin(a) + Y * math.cos(a) + .08 * np.sin(X * 2.1); o = np.where(rdg(X * .62, Y * .62, 21) + .30 * (fbn(X * 3, Y * 3, 7) - .5) > .66, 1, 0)
    j = np.floor(v / .27); us = u + n2(j * 7.3, j * 0 + 3, 5) * .5; wd = .30 + .22 * n2(j * 3.1, j * 0 + 8, 6); i = np.floor(us / wd); h = np.random.default_rng(8).random((97, 89))[i.astype(int) % 97, j.astype(int) % 89]; h2 = np.random.default_rng(9).random((97, 89))[i.astype(int) % 97, j.astype(int) % 89]
    fu, fv = us / wd - i, v / .27 - j; c = np.select([h < .27, h < .50, h < .66, h < .78, h < .88], [2, 3, 4, 5, 2], 6); c = np.where((c == 6) & (np.abs((fv * 3) % 1 - .5) > .36), 5, c)
    ed = (fu * wd < .022) | (fv * .27 < .022); c = np.where(ed, np.where((j.astype(int) % 3 == 0) & (fv * .27 < .022) | (i.astype(int) % 5 == 0) & (fu * wd < .022), 7, 3), c)
    hill = sum(np.exp(-((X - x) ** 2 + (Y - y) ** 2) / r ** 2) for x, y, r in ((-.5, .9, .30), (.55, -1.0, .27), (.35, 2.1, .32), (-.6, -1.7, .22))) > .42
    f = (e < .97 + .10 * (h2 - .5)) & ~hill & (h2 * .85 + .30 * np.clip(e, 0, 1) < grow * 1.2); return np.where(f, c, o)
class Land:
    """땅판 하나. set(k, grow, wave)로 높이·밭을 바꾼다. T=놓을 행렬, y0·y1로 잘라 낸다"""
    def __init__(s, x=(-6, 6), y=(-7, 8), st=.030, M=None, name="land", trees=.030, far=0):
        ax = lambda a, b: np.linspace(a, b, int((b - a) / st) + 1); gx, gy = ax(*x), ax(*y)
        if far: q = np.cumsum(st * 1.045 ** np.arange(1, 90)); q = q[q < far]; gx = np.concatenate([x[0] - q[::-1], gx, x[1] + q]); gy = np.concatenate([gy, y[1] + q])      # 먼 산은 성기게
        nx, ny = len(gx), len(gy); s.X, s.Y = np.meshgrid(gx, gy, indexing="ij"); s.t = trees; i = np.arange(nx * ny).reshape(nx, ny); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
        me = s.me = bpy.data.meshes.new(name); n = len(q); me.vertices.add(nx * ny); me.loops.add(n * 4); me.loops.foreach_set("vertex_index", q.ravel().astype(np.int32)); me.polygons.add(n); me.polygons.foreach_set("loop_start", np.arange(0, n * 4, 4, dtype=np.int32)); me.polygons.foreach_set("loop_total", np.full(n, 4, np.int32)); me.polygons.foreach_set("use_smooth", np.ones(n, bool))
        s.xm, s.ym = (s.X[:-1, :-1] + s.X[1:, 1:]) / 2, (s.Y[:-1, :-1] + s.Y[1:, 1:]) / 2; s.o = add(name, me, *FN); s.o.matrix_world = M or Matrix.Identity(4); s.o["keep_"] = 1; s.bump = (n2(s.X * 15, s.Y * 15, 4) * .6 + n2(s.X * 31, s.Y * 31, 5) * .4 - .35); s.set()
    def set(s, k=1.0, grow=1.0, wave=None):
        c = paint(s.xm, s.ym, grow); f = np.zeros_like(s.X); f[:-1, :-1] = c < 2; s.Z = height(s.X, s.Y, k) + s.bump * s.t * f * 2
        if wave: r = np.hypot(s.X, s.Y); s.Z = s.Z + wave[1] * np.exp(-((r - wave[0]) / .32) ** 2)
        s.me.vertices.foreach_set("co", np.stack([s.X, s.Y, s.Z], -1).reshape(-1).astype(np.float32)); s.me.polygons.foreach_set("material_index", c.reshape(-1).astype(np.int32)); s.me.update(calc_edges=True); return s
at_ = lambda x, y, k=1.0: float(height(np.array([[x]], float), np.array([[y]], float), k)[0, 0])
MS = lambda k, x=0, y=0, z=0: T3(x, y, z) @ Matrix.Scale(k, 4)
lerp3 = lambda a, b, u: tuple(p + (q - p) * u for p, q in zip(a, b))
def orbit(c, r, el, az, lens): e, a = R(el), R(az); return ((c[0] + r * math.sin(a) * math.cos(e), c[1] - r * math.cos(a) * math.cos(e), c[2] + r * math.sin(e)), tuple(c), lens)

# ---------------- 1 운석(상상) ----------------
HIT = .60
SUNL = lambda c: sunof(c, u=.40)
def s_a(n=53):
    L_ = Land(x=(-5.2, 5.2), y=(-13, 7), st=.038, far=48)
    def cam(i): u = i / n; return orbit((0, .9 - .9 * u, .9 - .5 * u), 19.5 - 2.5 * ease(u), 19 + 15 * ease(u * 1.2), 0, 60)
    def an(i):
        t = i / F; v = t - HIT; L_.set(ease(v / .40) if v > 0 else 0, 0 if v < .5 else 1.0, (v * 7.0, .55 * math.exp(-v * 3.0)) if 0 < v < 1.2 else None); return dict(cam=cam(i), a=dict(hz=HZ(cam(i)), c=(0, 0, at_(0, 0, 1 if v > .4 else 0)), w=(-1.9, 0, .5), e=(1.9, 0, .5), nn=(0, 6.8, 1.0)))
    return dict(cam=cam(0), n=n, anim=an, a={}, sun=SUNL(cam(0)))
# ---------------- 2 위에서 돌며 내려다본다 ----------------
def s_b(n=50):
    Land(x=(-5.2, 5.2), y=(-13, 7), st=.038, far=40)
    def cam(i): u = ease(i / n * .85 + .1); return orbit((0, .2, .1), 19.5 - 1.5 * u, 66 - 32 * u, -26 + 44 * u, 60)
    return dict(cam=cam(n // 2), n=n, a={}, anim=lambda i: dict(cam=cam(i), a=dict(nn=(0, 6.8, 1.0), hz=HZ(cam(i)), c=(0, 0, .05), n=(0, 3.4, .1), s=(0, -3.4, .1), rw=(-3.1, .8, 1.4), re=(3.0, 2.2, 1.2))), sun=SUNL(cam(n // 2)))
# ---------------- 3 전망 자리에서 자를 세운다 ----------------
KM = 16.0; VZ = -.62                                   # 전망 자리: 1km = 16칸, 바닥은 VZ*KM 아래
def view(night=False):
    Land(x=(-5.2, 5.2), y=(-3.1, 8.5), st=.026, M=MS(KM, 0, 3.0 * KM, VZ * KM))
def knoll(seed=5):
    h = lambda x, y: -.02 * x * x - .16 * np.clip(y - .3, 0, 9) ** 2 + .10 * (LD.fb(x * 1.4, y * 1.4, seed) - .5); LD.ground(h, (-7, 7), (-7, 4.2), "fa2", 220, 200, "kn"); rn = random.Random(seed); H = lambda x, y: float(h(np.array([x]), np.array([y]))[0])
    LD.tufts("kt", [(x, y, H(x, y)) for x, y in ((rn.uniform(-4, 4), rn.uniform(-3.4, 1.6)) for _ in range(230)) if abs(x - .2) > .25], .15, "fa1", 8, seed); [LD.stone(x, y, H(x, y) + .02, r, 40 + k) for k, (x, y, r) in enumerate(((-1.5, .3, .16), (1.9, -.6, .20), (-.7, -1.5, .12), (1.3, .9, .11)))]; return H
def pinetree(x, y, z, h, seed, lo=4):
    """사진 속 전망 자리의 키 큰 소나무: 구불한 붉은 줄기 + 옆으로 퍼진 솔가지"""
    rn = random.Random(seed); P = [(x + .10 * h * math.sin(i * .9 + seed) * i / 7, y, z + h * i / 7) for i in range(8)]; [rod(f"pn{seed}{i}", P[i], P[i + 1], h * .026 * (1 - i / 11), "sq1", h * .026 * (1 - (i + 1) / 11), 9) for i in range(7)]
    for j in range(9):
        i = lo + j % (8 - lo); a = rn.uniform(-.5, .5) + (0 if j % 2 else math.pi); l = h * rn.uniform(.16, .34) * (1 - (i - 3) * .12); q = (P[i][0] + l * math.cos(a), P[i][1] + l * math.sin(a) * .6, P[i][2] + h * rn.uniform(.02, .08)); rod(f"pb{seed}{j}", P[i], q, h * .010, "sq1", h * .004, 6)
        for m_ in range(2): c = np.array(lerp3(P[i], q, .65 + .4 * m_)); r = h * rn.uniform(.075, .11); nets(f"pf{seed}{j}{m_}", lambda p: (np.linalg.norm((p - c) / np.array([1.5, 1.1, .42]), axis=-1) - r * (.45 + .75 * vn(p / (r * .42) + seed + j) + .42 * vn(p / (r * .15) + j))) * .5, c - np.array([2.4, 1.8, 1.1]) * r, c + np.array([2.4, 1.8, 1.1]) * r, "fo1" if j % 3 else "fo2", r / 12)
CC = ((.10, -8.2, 2.35), (.10, 0, 2.20), 60)
HK = dict(top="blue", bot="khaki", boot="boot", hat="bucket", hatc="mustard", nape=-.19, cargo=False)
def s_c(n=60):
    view(); H = knoll(); pinetree(1.42, .3, H(1.42, .3), 6.0, 3, 6); y0 = 5.2 * KM; z0 = VZ * KM + .1; hp = 1.18 * KM; x0 = .03 * KM; seg_ = []
    for i in range(10):
        with Grp() as g: rod(f"ru{i}", (x0, y0, z0 + hp * i / 10), (x0, y0, z0 + hp * (i + 1) / 10), .62, "pol" if i % 2 else "snow", None, 12)
        seg_.append(g)
    with Grp() as cp: rod("cap", (x0, y0, 0), (x0, y0, 1.3), 1.5, "brs", .05, 12)
    def an(i):
        t = i / F; u = ease((t - .55) / 1.55); [g.set(T3(0, 0, -hp * (1 - u) * 1.0)) for g in seg_]; [g.show((k + 1) / 10 > 1 - u + .0) for k, g in enumerate(seg_)]; cp.set(T3(0, 0, z0 + hp * u)); q = PS[min(15, int(u * 15))]
        return dict(a=dict(top=(x0, y0, z0 + hp * u), bot=(x0, y0, z0), man=(-.66, -.3, H(-.66, -.3) + 1.7)))
    PS = [0] * 16
    q = person("m", pose(head=(-12, 0, -22), hr=(.30, -.34, 1.55), er=(-.2, -1, -.4), gr=(1, 0, .8)), HK, ("daypack",), M=T3(-.66, -.3, H(-.66, -.3)) @ E(0, 0, 90) @ Matrix.Scale(.88, 4))
    return dict(cam=CC, n=n, anim=an, a=dict(hz=HZ(CC), pk=(-2.9 * KM, (3.0 + 4.6) * KM, (VZ + 1.7) * KM)))
# ---------------- 4 돋보기로 훑는다 ----------------
def glassy(name):
    N = 40; vs, fs = [], []
    for i in range(N):
        a = 2 * math.pi * i / N
        for j in range(8): b = 2 * math.pi * j / 8; r = .225 + .026 * math.cos(b); vs.append((r * math.cos(a), .030 * math.sin(b), r * math.sin(a) + .34)); fs.append((i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) % N * 8 + (j + 1) % 8, (i + 1) % N * 8 + j))
    mesh(name + "r", vs, fs, "brs", True); mesh(name + "l", [(.215 * math.cos(2 * math.pi * i / N), 0, .34 + .215 * math.sin(2 * math.pi * i / N)) for i in range(N)], [tuple(range(N))], "lns"); rod(name + "h", (0, 0, -.12), (0, 0, .10), .034, "wood", None, 14); rod(name + "f", (0, 0, .09), (0, 0, .13), .042, "brs", None, 14)
GEO = dict(top="mustard", bot="denim", boot="boot", hat="bucket", hatc="khaki", cargo=False)
def farm(seed=6):
    """분지 바닥 한복판: 고랑 밭 + 돌 + 비닐하우스 + 둘러싼 산"""
    Land(x=(-6, 6), y=(-1.2, 7.4), st=.028, M=MS(30, 0, 24, -30 * at_(0, -.8) - .25)); h = lambda x, y: .06 * np.sin(x * 7.5) * sm((y - 1.0) / .5) + .05 * (LD.fb(x * 2, y * 2, seed) - .5); LD.ground(h, (-9, 9), (-5, 17), lambda X, Y: np.where(Y < 1.0 + .15 * np.sin(X * 3), 1, np.where(np.sin(X * 7.5) > .1, 0, 2)), 300, 260, "fg") if 0 else LD.ground(h, (-9, 9), (-5, 17), (lambda X, Y: np.where(Y < 1.0 + .15 * np.sin(X * 3), 1, np.where(np.sin(X * 7.5) > .1, 0, 1)), ["fa1", "fa4"]), 340, 260, "fg")
    rn = random.Random(seed); LD.tufts("ft", [(round((rn.uniform(-6, 6) * 7.5 - 1.57) / 6.283) * 6.283 / 7.5 + .21, rn.uniform(1.4, 9), .06) for _ in range(420)], .20, "fa2", 7, seed)
    for k, (x, y) in enumerate(((-5.4, 13.5), (-3.0, 14.5), (4.6, 13.5))):
        P = [(x + 1.0 * math.cos(math.pi * i / 10), 1.05 * math.sin(math.pi * i / 10)) for i in range(11)]; vs = [(a, y + d, b) for d in (0, 5) for a, b in P]; mesh(f"vh{k}", vs, [(i, i + 1, i + 12, i + 11) for i in range(10)] + [tuple(range(11))], "vin", True); [rod(f"vr{k}{d}{i}", (P[i][0], y + d, P[i][1]), (P[i + 1][0], y + d, P[i + 1][1]), .035, "steel") for d in (0, 1.2, 2.4) for i in range(10)]
CD = ((0, -7.5, 1.75), (0, 0, 1.12), 64)
def s_k(): return s_d(gl=False)                          # 같은 장면을 돋보기 없이(렌즈 속 그림용)
def s_d(n=68, gl=True):
    farm(); rn = random.Random(3); [LD.stone(x, y, .05, r, 60 + k) for k, (x, y, r) in enumerate(((-.95, -.75, .15), (-.42, -.95, .12), (.12, -.80, .16), (.62, -.98, .11), (1.0, -.70, .14), (-1.3, -.2, .10), (1.35, .1, .12)))]
    with Grp() as g: glassy("mg")
    def build(p, i):
        t = i / F; w = ease((t - 2.55) / .45); sw = math.sin(t * 2.25 - .6) * (1 - w); sh = 14 * math.sin((t - 3.1) * 9) * ease((t - 3.1) / .2); x = .30 * sw
        q = person("g", pose(hip=(9 * (1 - w), 0, 8 * sw), chest=(9 * (1 - w) + 2, 0, 10 * sw), head=(-6 * (1 - w) - 2, 0, 16 * sw + sh), hr=(.46 - .06 * w, -.12 - .34 * sw, 1.10 + .20 * w), er=(-.3, -1, -.5), hl=(.02 + .10 * w, .36, .84 + .25 * w), gr=(1, 0, .2)), GEO, ("daypack",), M=T3(0, 0, .02) @ E(0, 0, -90))
        c = q["hr"]; hd = q["head"]; tg = Matrix.Translation(c + V((0, -.05, .0))) @ E(14 * (1 - w), (134 + 24 * sw) * (1 - w) + 30 * w, 0) @ Matrix.Scale(1.30, 4); g.set(tg); g.show(gl); return dict(a=dict(face=q["Mh"] @ V((.15, 0, -.03)), lens=tg @ V((0, 0, .34)), rim=tg @ V((.215, 0, .34)), head=hd, hand=c))
    return loop(n, build, CD, a=dict(hz=HZ(CD)))
# ---------------- 5·6·7 잘라 낸 땅덩이 ----------------
BX, BZ = 3.9, -2.3
def contact(z): return 1.86 + .26 * np.clip(-z, 0, 2) + .07 * np.sin(z * 5)          # 화강암과 편마암의 경계(개념)
def section(name, Y, k=1.0, rock=True, st=.024, ymir=1):
    """Y에서 자른 면. 둘레 = 줄무늬 편마암, 가운데 = 점무늬 화강암. rock=False면 아직 모르는 갈색"""
    x = np.arange(-BX, BX + st / 2, st); zt = height(x, np.full_like(x, Y), k); nz = 96; u = np.linspace(0, 1, nz); X = np.repeat(x[:, None], nz, 1); Z = BZ + (zt[:, None] - BZ) * u[None]; vs = np.stack([X, np.full_like(X, Y), Z], -1).reshape(-1, 3); i = np.arange(len(x) * nz).reshape(len(x), nz); fs = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    xm, zm = (X[:-1, :-1] + X[1:, 1:]) / 2, (Z[:-1, :-1] + Z[1:, 1:]) / 2; top = (zt[:-1, None] + zt[1:, None]) / 2 - zm; rn = np.random.default_rng(4).random((64, 64)); hs = rn[(np.floor(xm / .105)).astype(int) % 64, (np.floor(zm / .105)).astype(int) % 64]
    fz = zm + .34 * np.sin(xm * 1.5 + .8) + .16 * (fbn(xm * 1.5, zm * 1.5, 6) - .5) + .10 * np.sin(xm * 4.1); gn = np.where((fz * 3.3) % 1 < .46, 0, 1); gr = np.where(hs < .15, 4, np.where(hs > .74, 3, 2)); c = np.where(np.abs(xm) > contact(zm - 0), gn, gr) if rock else np.where(((zm + .1 * np.sin(xm * 2)) * 1.7) % 1 < .5, 5, 6); c = np.where(top < .09, 7, c)
    me = bpy.data.meshes.new(name); me.from_pydata(vs.tolist(), [], fs.tolist()); me.polygons.foreach_set("material_index", c.reshape(-1).astype(int)); return add(name, me, "gn1", "gn2", "gr1", "gr2", "gr3", "sq1", "sq2", "fo1")
def side(name, X, y0, y1, k=1.0, rock=True, st=.03):
    y = np.arange(y0, y1 + st / 2, st); zt = height(np.full_like(y, X), y, k); nz = 60; u = np.linspace(0, 1, nz); Y = np.repeat(y[:, None], nz, 1); Z = BZ + (zt[:, None] - BZ) * u[None]; vs = np.stack([np.full_like(Y, X), Y, Z], -1).reshape(-1, 3); i = np.arange(len(y) * nz).reshape(len(y), nz); fs = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); zm = (Z[:-1, :-1] + Z[1:, 1:]) / 2; ym = (Y[:-1, :-1] + Y[1:, 1:]) / 2
    fz = zm + .3 * np.sin(ym * 1.3) + .10 * np.sin(ym * 4.1); c = np.where((fz * 3.3) % 1 < .46, 0, 1) if rock else np.where((zm * 1.7) % 1 < .5, 2, 3); me = bpy.data.meshes.new(name); me.from_pydata(vs.tolist(), [], fs.tolist()); me.polygons.foreach_set("material_index", c.reshape(-1).astype(int)); return add(name, me, "gn1", "gn2", "sq1", "sq2")
YB = 4.6
CE = ((2.7, -26.0, 11.8), (.0, .6, .15), 64)
def s_e(n=68):
    """앞 절반이 케이크처럼 떨어져 나간다"""
    with Grp() as fr_:
        Land(x=(-BX, BX), y=(-YB, 0), st=.028, name="lf"); section("sf", -YB, 1, False); side("sr", BX, -YB, 0, 1, False); side("sl", -BX, -YB, 0, 1, False)
    Land(x=(-BX, BX), y=(0, YB), st=.028, name="lb"); section("sb", 0, 1, False); side("sr2", BX, 0, YB, 1, False)
    def an(i): t = i / F; u = ease((t - .35) / 1.15); v = max(0, t - 1.1); fr_.set(T3(-.5 * u - 2.0 * v * v, -2.6 * u - 1.2 * v, -.25 * u - 5.2 * v * v) @ E(10 * u, 0, -6 * u)); fr_.show(t < 2.6); return dict(a=dict(c=(0, 0, .05), l=(-2.6, 0, .4), r=(2.6, 0, .4)))
    return dict(cam=CE, n=n, anim=an, a=dict(hz=HZ(CE)))
def s_f():
    """같은 자리, 돌 색을 칠한 면"""
    Land(x=(-BX, BX), y=(0, YB), st=.028, name="lb"); section("sb", 0); side("sr2", BX, 0, YB); return dict(cam=CE, a=dict(hz=HZ(CE), c=(0, 0, -.7), l=(-2.8, 0, .1), r=(2.8, 0, .1)))
def rockm(name, M, seed, kind):
    """깨진 돌덩이: 면으로 쪼갠 모양 + 줄무늬(편마암)·점무늬(화강암)"""
    nu, nv = 150, 90; rn = np.random.default_rng(seed); D_ = rn.normal(size=(17, 3)); D_ /= np.linalg.norm(D_, axis=1)[:, None]; ds = rn.uniform(.78, 1.02, 17); a = np.linspace(0, 2 * np.pi, nu + 1)[:-1]; b = np.linspace(.001, np.pi - .001, nv); A_, B_ = np.meshgrid(a, b, indexing="ij"); N = np.stack([np.sin(B_) * np.cos(A_), np.sin(B_) * np.sin(A_), np.cos(B_)], -1); q = N @ D_.T; r = np.where(q > .05, ds / np.maximum(q, .05), 9).min(-1); r = np.minimum(r, 1.12) + .025 * (vn(N * 9 + 5) - .5); P_ = N * r[..., None] * np.array([1.15, .9, .85]); i = np.arange(nu * nv).reshape(nu, nv); j = np.roll(i, -1, 0); fs = np.stack([i[:, :-1], i[:, 1:], j[:, 1:], j[:, :-1]], -1).reshape(-1, 4); c = (P_[:, :-1] + np.roll(P_, -1, 0)[:, 1:]) / 2
    if kind == "gn": w = c[..., 2] * .9 + c[..., 0] * .35 + .10 * np.sin(c[..., 0] * 5) + .14 * vn(c * 2.2); m_ = np.where((w * 5.0) % 1 < .45, 0, np.where((w * 5.0) % 1 > .88, 2, 1)); ns = ("gn1", "gn2", "vin")
    else: h = vn(c * 15 + 3); h2 = vn(c * 13 + 21); m_ = np.where(h < .27, 2, np.where(h2 > .60, 1, 0)); ns = ("gr1", "gr2", "gr3")
    me = bpy.data.meshes.new(name); me.from_pydata(P_.reshape(-1, 3).tolist(), [], fs.tolist()); me.polygons.foreach_set("material_index", m_.reshape(-1).astype(int)); o = add(name, me, *ns); o.matrix_world = M; return o
CR = ((0, -6.1, 1.62), (0, 0, 1.24), 64)
def s_r(n=42):
    """조사원이 두 돌을 양손에 들어 견준다"""
    farm(9)
    with Grp() as g1: rockm("r1", Matrix.Scale(.27, 4), 4, "gn")
    with Grp() as g2: rockm("r2", Matrix.Scale(.27, 4), 11, "gr")
    def build(p, i):
        t = i / F; a = .5 + .5 * math.sin(t * 3.4 - 1.2); u = ease(t / .35); q = person("g", pose(head=(4, 0, -16 * math.cos(t * 3.4 - 1.2)), fl=(0, .17, .09), fr=(0, -.17, .09), hr=(.30, -.43, .64 + .36 * u + .14 * a), hl=(.30, .43, .64 + .36 * u + .14 * (1 - a)), er=(-.2, -1, -.6), el=(-.2, 1, -.6), gr=(1, 0, .6), gl=(1, 0, .6)), GEO, (), M=T3(0, 0, .02) @ E(0, 0, -90))
        g1.set(Matrix.Translation(q["hr"] + V((-.02, -.10, .22))) @ E(0, 0, 40 * t)); g2.set(Matrix.Translation(q["hl"] + V((.02, -.10, .22))) @ E(0, 0, -40 * t + 60)); return dict(a=dict(g1=q["hr"] + V((-.02, -.1, .22)), g2=q["hl"] + V((.02, -.1, .22)), head=q["head"]))
    return loop(n, build, CR, a=dict(hz=HZ(CR)))
CG = ((2.6, -26.0, 10.4), (.0, .5, .10), 65)
RAIN = .95
def kg(t): return 1 - ease(t / .55) if t < .75 else .80 * ease((t - RAIN - .35) / 2.7)
def s_g(n=60):
    """옛 높이로 되감은 뒤, 비를 맞으며 가운데만 내려앉는다"""
    L_ = Land(x=(-BX, BX), y=(0, YB), st=.030, name="lb"); side("sr2", BX, 0, YB)["keep_"] = 1
    def build(p, i): k = kg(i / F); L_.set(k, 0 if i / F > .25 else 1); section("sb", 0, k, st=.028); return dict(a=dict(c=(0, 0, at_(0, 0, k)), bl=(-1.86, 0, at_(-1.86, 0, k)), br=(1.86, 0, at_(1.86, 0, k)), c1=(-.9, 0, at_(-.9, 0, k)), c2=(.9, 0, at_(.9, 0, k)), l=(-2.9, 0, at_(-2.9, 0)), r=(2.9, 0, at_(2.9, 0)), gb=(-2.0, 0, -.9), g2=(2.0, 0, -.9)))
    return loop(n, build, CG, a=dict(hz=HZ(CG)))
CH = lambda u: orbit((0, -.1, -.3), 38.0 - 2.5 * u, 40 + 6 * u, 26 - 20 * u, 62)
def s_h(n=53):
    """땅덩이 전체: 마저 꺼지고 밭이 하나씩 생긴다"""
    L_ = Land(x=(-BX, BX), y=(-YB, YB), st=.032, name="lw"); side("sr", BX, -YB, YB)["keep_"] = 1
    def build(p, i): t = i / F; k = .55 + .45 * ease(t / 1.25); L_.set(k, 1.05 * ease((t - 1.25) / 1.3) if t > 1.25 else 0); section("sb", -YB, k); return dict(cam=CH(p), a=dict(hz=HZ(CH(p)), c=(0, 0, at_(0, 0, k)), l=(-2.9, 1.0, 1.4), r=(2.8, 1.5, 1.2)))
    return loop(n, build, CH(0), a={})
# ---------------- 9 둘레길 ----------------
CI = ((-.9, -6.4, 2.0), (.25, 0, 1.66), 60)
def s_i(n=45):
    view(); H = knoll(8); pinetree(-2.1, .9, H(-2.1, .9), 5.2, 5); [rod(f"po{i}", (-3.2 + 1.25 * i, .95, H(-3.2 + 1.25 * i, .95) - .1), (-3.2 + 1.25 * i, .95, H(-3.2 + 1.25 * i, .95) + .62), .055, "wood") for i in range(6)]; LD.rope("rp", [(-3.2 + 1.25 * i, .95, H(-3.2 + 1.25 * i, .95) + .52) for i in range(6)], .022, "cream")
    def build(p, i):
        t = i / F; o = {}
        for j, (dx, w, ph) in enumerate(((0, HK, 0), (-1.05, dict(HK, top="red", bot="denim", hat="cap", hatc="teal"), .4))):
            x = -.35 + dx + .52 * t; y = -.35 + .1 * j; q = person("h" + str(j), walk((t * 1.35 + ph) % 1), w, ("daypack",), M=T3(x, y, H(x, y)) @ E(0, 0, 12)); o[f"h{j}"] = q["head"]
        return dict(a=o)
    return loop(n, build, CI, a=dict(hz=HZ(CI)))
SHOTS = dict(a=s_a, b=s_b, c=s_c, d=s_d, k=s_k, e=s_e, f=s_f, r=s_r, g=s_g, h=s_h, i=s_i)
if __name__ == "__main__": main(SHOTS)
