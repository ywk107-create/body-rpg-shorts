"""MD148 후퇴익 3D: 날개 각도를 바꿀 수 있는 시험기(특정 기종 아님, 표식 없음), F-86(assets_px_gen.sabre), F-14(공개 사진 기준 개략, 표식 없음), 공기 알갱이.
샷: a(바다 위 시험기: 알갱이가 쌓이다 날개가 착 젖혀짐 60) o(흘러가는 바다·섬 128) b(날개 앞에서 눌리는 공기 60) c(바람 화살표가 둘로 갈라짐 68) d(각도판 위에서 날개가 젖혀짐 60)
    e(설계실: 곧은 날개를 지우고 다시 그림 62) f(마른 호수에서 이륙 60) g(활주로로 내려오며 가라앉음 45) k(곧은 날개·젖힌 날개 견주기 62) h(F-14 날개 폈다 접었다 68)
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_sweep.py 샷,샷 out/MD148/px3 [장번호]"""
from assets_px_gen import *
from assets_px_lib import Proto
TAN = lambda a: math.tan(R(a))

# ---------------- 비행기 ----------------
class Test:
    """날개가 도는 시험기: 흰 몸통 + 빨간 코·꼬리. sweep(도)로 양쪽 날개를 함께 젖힌다"""
    def __init__(s, c="xwh", c2="gred", wc="silv"):
        r = empty("tj", (0, 0, 0)); s.r = r
        sec("fu", [(4.2, .60, .62, 0, 2), (2.6, .78, .82, .02, 2), (.2, .84, .90, .03, 2), (-2.4, .72, .76, .06, 2), (-4.9, .40, .42, .14, 2)], c, r, 30); sec("nz", [(6.1, .04, .04, -.06, 2), (5.6, .26, .26, -.05, 2), (4.9, .47, .48, -.02, 2), (4.18, .605, .625, 0, 2)], c2, r, 26)
        ball("can", (2.3, 0, .74), 1.0, "glass", r, (1.35, .46, .62), seg=28); [torus("cf", (x, 0, .74), q, .045, c, r, (0, R(90), 0), (1.28, 1, 1)) for x, q in ((3.05, .40), (1.35, .36))]; ball("hl", (2.4, 0, .98), .22, "xor", r, seg=12)
        for k in (-1, 1): sec("in", [(1.55, .30, .40, .02, 3), (.6, .36, .46, .02, 3), (-1.6, .20, .30, .04, 2)], c, r, 18).location.y = k * .86; box("ih", (1.56, k * .86, .02), (.04, .44, .62), "rub", r, bevel=.02)
        for k in (-1, 1): wing("tl", [(-3.6, k * .3, .30), (-4.3, k * 2.0, .34), (-5.1, k * 2.0, .34), (-5.0, k * .3, .30)], .14, wc, r); wing("tt", [(-4.18, k * 1.7, .34), (-4.3, k * 2.02, .34), (-5.12, k * 2.02, .34), (-5.1, k * 1.7, .34)], .17, c2, r)
        vfin("vt", [(-2.9, .6), (-4.3, 2.5), (-5.2, 2.5), (-5.0, .4)], 0, .16, c2, r); vfin("vr", [(-4.55, .7), (-4.62, .7), (-4.86, 2.45), (-4.79, 2.45)], 0, .19, "seam", r); [torus("rg", (x, 0, .04), q, .016, "seam", r, (0, R(90), 0), (1.05, .95, 1)) for x, q in ((3.4, .735), (-.9, .84), (-2.9, .68))]
        lathe("ng", [(-4.85, .43), (-5.35, .36)], "steel", r, 20); cyl("nh", (-5.36, 0, 0), .29, .02, "hot", "X", r, 18); s.w = []
        for k in (-1, 1):
            p = empty("pv", (-.1, k * .82, .06)); p.parent = r; cyl("hub", (0, 0, 0), .98, .34, wc, "Z", p, 34); cyl("hb2", (0, 0, .18), .34, .05, "steel", "Z", p, 20); [cyl("hb3", (.62 * math.cos(R(a)), .62 * math.sin(R(a)), .18), .06, .04, "steel", "Z", p, 8) for a in range(0, 360, 60)]
            wing("wg", [(.96, 0, 0), (.80, k * 4.9, .04), (-.62, k * 4.9, .04), (-.96, 0, 0)], .26, wc, p); wing("wt", [(.823, k * 4.2, .035), (.79, k * 4.94, .04), (-.63, k * 4.94, .04), (-.67, k * 4.2, .035)], .30, c2, p); wing("wl", [(.965, 0, 0), (.81, k * 4.9, .04), (.68, k * 4.9, .04), (.80, 0, 0)], .29, "xwh", p)
            for y in (1.5, 2.8, 4.0): rod("wc", (.86, k * y, .165), (-.80, k * y, .165), .022, "seam", p, verts=4)
            rod("wd", (-.42, k * .9, .165), (-.30, k * 4.1, .175), .026, "seam", p, verts=4); s.w.append((p, k))
        s.j = J(r)
    def sweep(s, a):
        for p, k in s.w: p.rotation_euler[2] = R(k * a)
def tomcat():
    """F-14: 앞뒤 2인석 긴 덮개, 넓게 벌어진 두 엔진, 고정된 날개 뿌리 + 도는 날개(20~68도), 수직꼬리 둘. 길이 19.1·펼친 폭 19.5 m 비율"""
    r = empty("tc", (0, 0, 0)); c, c2 = "silv", "xwh"
    sec("fu", [(6.6, .62, .62, -.02, 2), (5.0, .78, .86, .08, 2.1), (3.0, .84, .98, .14, 2.3), (.5, .80, .72, .20, 2.6), (-3.0, .72, .42, .20, 2.8), (-8.6, .70, .10, .16, 3)], c, r, 30); sec("nz", [(9.55, .02, .02, -.24, 2), (8.9, .20, .20, -.20, 2), (7.8, .43, .43, -.10, 2), (6.58, .625, .625, -.02, 2)], "xgr", r, 26); rod("pt", (9.5, 0, -.24), (10.2, 0, -.25), .03, "xwh", r)
    ball("can", (4.3, 0, .92), 1.0, "glass", r, (2.25, .52, .62), seg=30); [torus("cf", (x, 0, .90), q, .05, c, r, (0, R(90), 0), (1.18, 1, 1)) for x, q in ((5.55, .44), (4.3, .53), (3.1, .45))]; [ball("hl", (x, 0, 1.20), .22, "xor", r, seg=12) for x in (4.95, 3.65)]
    sec("sp", [(2.6, .34, .44, .72, 2), (.2, .42, .34, .62, 2.4), (-4.0, .30, .16, .42, 2)], c, r, 18); wing("pk", [(1.8, 2.2, .24), (-7.6, 1.9, .20), (-7.6, -1.9, .20), (1.8, -2.2, .24)], .42, c, r)
    s_ = []
    for k in (-1, 1):
        o = sec("in", [(2.7, .56, .78, -.18, 5), (.6, .64, .80, -.16, 3.4), (-3.2, .74, .74, -.05, 2.3), (-6.6, .66, .66, 0, 2)], c, r, 24); o.location.y = k * 1.72; box("ih", (2.71, k * 1.72, -.18), (.05, .94, 1.34), "rub", r, bevel=0); e = empty("en", (0, k * 1.72, 0)); e.parent = r; lathe("ng", [(-6.55, .67), (-7.9, .55)], "steel", e, 22); cyl("nh", (-7.91, 0, 0), .46, .02, "hot", "X", e, 18); [torus("nr", (x, 0, 0), q, .03, "seam", e, (0, R(90), 0)) for x, q in ((-6.9, .645), (-7.4, .60))]
        link("gl", [(4.5, k * .75, .32), (1.0, k * 2.35, .30), (-.55, k * 3.10, .28), (-3.4, k * 3.0, .26), (-3.4, k * .8, .30), (4.5, k * .75, .16), (1.0, k * 2.35, .10), (-.55, k * 3.10, .08), (-3.4, k * 3.0, .06), (-3.4, k * .8, .10)], [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5), (0, 5, 6, 1), (1, 6, 7, 2), (2, 7, 8, 3), (3, 8, 9, 4)] + [(4, 3, 2, 1, 0), (5, 6, 7, 8, 9)], c, par=r); rod("gll", (4.45, k * .78, .25), (-.5, k * 3.10, .19), .05, "xwh", r, verts=6)
        p = empty("pv", (-1.25, k * 2.70, .19)); p.parent = r; q = lambda x, y, z=0: (x + 1.25, k * (y - 2.70), z)                 # 날개 기준 = 20도
        wing("wg", [q(.05, 2.5), q(-2.42, 9.62, .06), q(-3.70, 9.72, .06), q(-3.55, 2.3)], .22, c, p); wing("wl", [q(.07, 2.5), q(-2.40, 9.62, .06), q(-2.62, 9.62, .06), q(-.26, 2.5)], .25, "xwh", p); wing("wt", [q(-2.18, 8.95, .055), q(-2.42, 9.66, .06), q(-3.72, 9.76, .06), q(-3.69, 8.95, .055)], .27, "gred", p); rod("wa", q(-2.75, 3.4, .13), q(-3.25, 8.9, .18), .03, "seam", p, verts=4); [rod("wc", q(-.1 - (y - 2.9) * .33, y, .15), q(-3.5, y, .15), .024, "seam", p, verts=4) for y in (4.6, 6.2, 7.8)]; s_.append((p, k))
        vfin("vt", [(-4.5, .55), (-6.5, 3.05), (-7.7, 3.05), (-7.5, .45)], k * 1.72, .14, c, r, k * 5); vfin("vp", [(-6.15, 2.62), (-6.5, 3.05), (-7.7, 3.05), (-7.66, 2.62)], k * 1.90, .18, "gred", r, k * 5); wing("tl", [(-5.9, k * 2.35, .0), (-7.7, k * 4.95, -.05), (-8.9, k * 4.95, -.05), (-8.5, k * 2.35, .0)], .13, c, r); [rod("ps", (x, k * .55, .72), (x - 1.6, k * .62, .62), .02, "seam", r, verts=4) for x in (.5, -1.6)]; rod("sl", (6.3, k * .62, .02), (2.9, k * .84, .10), .02, "seam", r, verts=4)
    j = J(r)
    def sweep(a):
        for p, k in s_: p.rotation_euler[2] = R(k * (a - 20))
    return j, sweep

# ---------------- 공기 알갱이 ----------------
def balls(n, rad=.15, cols=("ice", "gred")):
    """알갱이 n개. 반환 put(자리[n,3], 붉은 정도[n])"""
    M_ = []
    for c in cols: o = ball("bs", (0, 0, -9000), rad, c, None, seg=14); M_.append(o.data)
    O = []
    for i in range(n): o = bpy.data.objects.new("bl", M_[0]); o["keep_"] = 1; bpy.context.collection.objects.link(o); O.append(o)
    def put(P_, hot, sc=1.0):
        for o, p, h in zip(O, P_, hot): o.data = M_[1 if h else 0]; o.matrix_world = Matrix.Translation(p) @ Matrix.Scale(sc, 4)
    return put
def flow_top(n, ang, vel, frames, seed=2, x0=17, x1=-13, ymax=6.8, push=.90):
    """위에서 본 흐름: 날개 앞(직각 바람이 셀수록)에서 느려져 쌓인다. 미리 끝까지 계산해 두고 장 번호로 꺼낸다"""
    rn = np.random.default_rng(seed); L_ = x0 - x1; P_ = np.stack([rn.uniform(x1, x0, n), rn.uniform(-ymax, ymax, n), rn.uniform(-.25, .35, n)], 1); out = []; sub = 6; warm = 24; jt_ = rn.uniform(.80, 1.18, n)
    for f in range(-warm, frames):
        a = ang(max(0, f) / FPS); v = vel(max(0, f) / FPS); w = math.cos(R(a)) ** 2; c = push * (0 if a > 44.9 else ((w - .5) / .5) ** .8) + .10
        for _ in range(sub):
            dt = 1 / FPS / sub; y = np.abs(P_[:, 1]); xl = np.where(y < .85, 5.7 - 0 * y, .82 - np.maximum(0, y - .82) * TAN(a) + .2 / math.cos(R(a)) * 0); tip = .82 + 4.9 * math.cos(R(a)); d = P_[:, 0] - xl - .15; on = (y < tip) & (y > .85)
            s = np.where(on & (d > 0), 1 - c * np.exp(-d / 1.15), 1.0); s = np.where((y <= .85) & (d > 0), 1 - .5 * np.exp(-d / .6), s); P_[:, 0] -= v * s * jt_ * dt
            sg = np.sign(P_[:, 1]) + (P_[:, 1] == 0); P_[:, 1] += sg * dt * v * (np.where(on & (d > 0), .55 * math.sin(R(a)) * np.exp(-d / .9), 0) + np.where((y < .85) & (d < .9), .9, 0)); o = P_[:, 0] < x1; P_[o, 0] += L_; P_[o, 1] = rn.uniform(-ymax, ymax, int(o.sum()))
            q = np.where(on & (d < .15) & (d > -2.2), .34, 0) * np.where(np.arange(n) % 2, 1, -.8); P_[:, 2] += (np.where(np.arange(n) % 5 == 0, .3, .08) * (np.arange(n) % 3 - 1) + q - P_[:, 2]) * min(1, dt * 14)
            # 서로 밀어내기(겹쳐 한 덩어리로 보이지 않게)
        k = np.argsort(P_[:, 1]); A_ = P_[k]
        for g in range(1, 26):
            D = A_[g:, :2] - A_[:-g, :2]; dd = np.hypot(D[:, 0], D[:, 1]); m_ = (dd < .30) & (dd > 1e-6); u = np.where(m_[:, None], D / np.maximum(dd, 1e-6)[:, None] * ((.30 - dd) * .32)[:, None], 0); A_[g:, :2] += u; A_[:-g, :2] -= u
        P_[k] = A_; y = np.abs(P_[:, 1]); xl = .82 - np.maximum(0, y - .82) * TAN(a); d = P_[:, 0] - xl; hot = (y < .82 + 4.9 * math.cos(R(a))) & (y > .85) & (d > -.1) & (d < 1.5) & (c > .45)
        if f >= 0: out.append((P_.copy(), hot))
    return out
def arrow(a, b, r, c, head=.62):
    a, b = V(a), V(b); d = b - a; L_ = d.length
    if L_ < .06: return
    h = min(head, L_ * .6); q = b - d.normalized() * h; prod("ar", a, q, r, c, None, 14); prod("ah", q, b, r * 2.3, c, .01, 16)

# ---------------- 1 바다 위 ----------------
CT = ((-17.5, 0, 21.0), (1.9, 0, 0), 40)
def snap(t, t0=1.35, a1=45): u = (t - t0) / .30; return 0 if u <= 0 else a1 * (1 + 2.2 * (min(1, u) - 1) ** 3 + 1.2 * (min(1, u) - 1) ** 2) if u < 1 else a1
def s_a():
    j = Test(); put = balls(640, .155); ang = lambda t: snap(t); F = flow_top(640, ang, lambda t: 9.5 if t < 1.35 else 13, 60)
    def an(i):
        t = i / FPS; u = 1 - (1 - clamp01(t / .34)) ** 3; w = math.sin(t * 2.4); k = math.exp(-max(0, t - 1.65) * 5) * math.sin(max(0, t - 1.65) * 24) if t > 1.65 else 0; a = ang(t) + 5 * k; j.sweep(a); sh = .05 * math.sin(i * 2.6) * (t < 1.35) * clamp01(t / .8); M = mv(-13 * (1 - u) + sh + 1.1 * ease((t - 1.35) / .5), 0, 5 * (1 - u), 0, 0, 2.5 * w * u - 24 * (1 - u)); j.j.set(M); P_, h = F[i]; put(P_, h & (t < 1.5)); bpy.context.view_layer.update()
        return dict(a=dict(c=M @ V((0, 0, 0)), w=V((.9, -3.4, .1)), e=M @ V((-5.4, 0, 0)), nose=M @ V((6, 0, 0)), pile=V((1.6, -3.2, .3)), wl=M @ V((-2.2, 3.0, .1))))
    return dict(cam=CT, a={}, n=60, anim=an, amb=.34)
def s_o():
    """흘러가는 바다와 섬(시험기·F-14 장면이 함께 쓴다)"""
    st = 1.55; N_ = 128; hx = lambda x, y: S.noise2(np.asarray(x) * .045 + 50, np.asarray(y) * .045 + 50, 21) * .7 + S.noise2(np.asarray(x) * .15 + 50, np.asarray(y) * .15 + 50, 22) * .3
    h = lambda x, y: np.where(hx(x, y) > .635, (hx(x, y) - .635) * 40 + (S.noise2(np.asarray(x) * .6 + 50, np.asarray(y) * .6 + 50, 5) - .4) * 1.6, (hx(x, y) - .635) * 14) - .02
    def fn(x, y): q = h(x, y); n_ = S.noise2(np.asarray(x) * .5 + 50, np.asarray(y) * .5 + 50, 7); return np.where(q < -.35, 0, np.where(q < .25, 1, np.where(q < .85, 2, np.where(q > 5.2, 5, np.where(n_ > .52, 3, 4)))))
    b = set(bpy.data.objects); LD.ground(lambda x, y: np.maximum(h(x, y), -.05), (-60, 60 + st * N_ + 40), (-46, 46), (fn, ["water", "river", "khaki", "leafb", "lawn", "rock"]), 700, 330, cx=0, cy=0, px_=0) if False else None
    nx, ny = 1150, 380; X = np.linspace(-60, 90 + st * N_, nx); Y = np.linspace(-46, 46, ny); GX, GY = np.meshgrid(X, Y, indexing="ij"); Z = np.maximum(h(GX, GY), -.05); ix = np.arange(nx * ny).reshape(nx, ny); f = np.stack([ix[:-1, :-1], ix[1:, :-1], ix[1:, 1:], ix[:-1, 1:]], -1).reshape(-1, 4)
    o = mesh("isl", np.stack([GX, GY, Z], -1).reshape(-1, 3).tolist(), f.tolist(), "water"); [o.data.materials.append(m(c)) for c in ("river", "khaki", "leafb", "lawn", "rock")]; o.data.polygons.foreach_set("material_index", fn(GX, GY)[:-1, :-1].reshape(-1).astype(int).tolist()); o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); o.data.update()
    rn = random.Random(3); k = 0
    with Proto() as z: [cyl(f"pi{q}", (0, 0, .35 + q * .42), .52 - q * .13, .72, m("leafb" if q % 2 else "lawn"), verts=8, r2=.04) for q in range(3)]
    while k < 900:
        x, y = rn.uniform(-55, 85 + st * N_), rn.uniform(-42, 42); q = float(h(x, y))
        if hx(x, y) > .635 and 1.0 < q < 5: z.at((x, y, q - .1), rn.uniform(0, 6), rn.uniform(.6, 1.1)); k += 1
        elif rn.random() < .002: k += 1
    g = grp(lambda: None); r = g.r
    for q in [q for q in bpy.data.objects if q not in b and q is not r and q.parent is None]: q.parent = r
    c0 = V(CT[0]) + V((0, 0, 26)); cam = (tuple(c0), tuple(V(CT[1]) + V((0, 0, 26 - 26))), 30); cam = ((-22, 0, 42), (3, 0, 0), 42)
    def an(i): r.matrix_world = Matrix.Scale(.68, 4) @ T3(-st * i, 0, 0); bpy.context.view_layer.update(); return {}
    return dict(cam=cam, a=dict(o=V((0, 0, 0))), n=N_, anim=an, amb=.30)

# ---------------- 2 날개 앞에서 눌리는 공기 ----------------
CB2 = ((5.4, -15.5, 4.6), (-.55, 1.2, .55), 42)
def foil(x, c=6.4, th=.86):
    """앞 가장자리 x=0, 뒤 끝 x=-c. 반 두께"""
    q = np.clip(-np.asarray(x, float) / c, 0, 1); return 5 * th * 2 * (.2969 * np.sqrt(q) - .126 * q - .3516 * q ** 2 + .2843 * q ** 3 - .1036 * q ** 4) * .62
def s_b2():
    X = -6.4 * (np.linspace(0, 1, 26) ** 1.8); up = [(x, float(foil(x))) for x in X]; dn = [(x, -float(foil(x)) * .72) for x in X[::-1]]; Q_ = up + dn[:-1]; n = len(Q_); y0, y1 = 0, 8.4
    link("wg", [(x, y0, z) for x, z in Q_] + [(x - .9, y1, z * .95) for x, z in Q_], [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], "silv", smooth="side"); link("cut", [(x, y0 - .01, z) for x, z in Q_], [tuple(range(n)), tuple(range(n))[::-1]], "cutm")
    ins = lambda k, x0, x1: [(x, y0 - .04, float(foil(x)) * k) for x in np.linspace(x0, x1, 9)] + [(x, y0 - .04, -float(foil(x)) * .72 * k) for x in np.linspace(x1, x0, 9)]
    for a, b in ((-.42, -1.45), (-1.75, -3.0), (-3.3, -4.5), (-4.8, -5.7)): P_ = ins(.76, a, b); link("hol", P_, [tuple(range(len(P_))), tuple(range(len(P_)))[::-1]], "seam"); [ball("bo", (x, -.05, 0), .06, "steel", None, seg=8) for x in (a + .15 * 1, )]
    for y in (1.6, 3.4, 5.2, 7.0): tube("rib", [(x - .9 * y / 8.4, y, float(foil(x)) + .02) for x in X[1:-1]], .03, "seam")
    for x in (-1.6, -4.4): rod("spn", (x, .05, float(foil(x)) + .02), (x - .9, 8.3, float(foil(x)) * .95 + .02), .03, "seam")
    r = empty("fr", (-3.4, 0, 0)); sec("fu", [(6.6, .9, .95, .1, 2), (3.0, 1.5, 1.6, .2, 2), (-2, 1.7, 1.8, .3, 2), (-9, 1.4, 1.5, .4, 2)], "xwh", r, 30).location.y = 9.6; sec("nz", [(10.2, .06, .06, 0, 2), (9.0, .42, .44, .02, 2), (6.58, .905, .955, .1, 2)], "gred", r, 26).location.y = 9.6; ball("can", (2.6, 9.6, 1.75), 1.0, "glass", r, (2.2, .85, 1.0), seg=28); [torus("cf", (x, 9.6, 1.7), q, .08, "xwh", r, (0, R(90), 0), (1.2, 1, 1)) for x, q in ((3.8, .74), (1.2, .76))]; ball("hl", (2.6, 9.6, 2.1), .42, "xor", r, seg=14)
    N_ = 520; put = balls(N_, .165); rn = np.random.default_rng(5); z0 = rn.uniform(-2.7, 2.9, N_); yy = rn.uniform(-.55, 3.4, N_); x = rn.uniform(-8.5, 8, N_); F = []
    for f in range(-20, 62):
        t = max(0, f / FPS); q = ease((t - .5) / 1.7); c = .30 + .63 * q; v = 5.5 + 5.5 * q
        for _ in range(6):
            near = np.exp(-(z0 / 1.5) ** 2); s = np.where(x > .1, 1 - c * near * np.exp(-np.maximum(0, x - .1) / 1.25), 1.12); x -= v * s / FPS / 6; o = x < -8.5; x[o] += 16.5
        th = foil(x) * np.where(z0 > 0, 1, .72); sg = np.where(z0 >= 0, 1, -1); clr = th + .20 + np.abs(z0) * .80; bl = np.where(x > 0, np.exp(-x / .75), 1); tail = np.clip((x + 8.5) / 2.1, 0, 1); z = sg * (np.abs(z0) * (1 - bl) + np.maximum(np.abs(z0), clr) * bl); P_ = np.stack([x, yy, z], 1)
        for _ in range(3):                                                                          # 겹친 알갱이 떼어 놓기
            k = np.argsort(P_[:, 0]); A_ = P_[k]
            for g in range(1, 30): D = A_[g:] - A_[:-g]; dd = np.linalg.norm(D, axis=1); m_ = (dd < .33) & (A_[g:, 0] > .1); u = np.where(m_[:, None], D / np.maximum(dd, 1e-5)[:, None] * ((.33 - dd) * .3)[:, None], 0); A_[g:] += u; A_[:-g] -= u
            P_[k] = A_
        if f >= 0: F.append((P_.copy(), (P_[:, 0] > .02) & (P_[:, 0] < .3 + 2.1 * q) & (np.abs(z0) < .4 + 1.3 * q) & (q > .22)))
    def an(i): put(*F[i]); bpy.context.view_layer.update(); return {}
    return dict(cam=CB2, a=dict(le=V((.1, 0, 0)), pile=V((1.0, -.4, .75)), wing=V((-3.2, .4, .75))), n=60, anim=an, amb=.32, sun=(.62, -.62, .72))

# ---------------- 3·4 바람 실험실 ----------------
def lab(dial=True):
    fl = lambda x, y: np.where((np.abs(np.asarray(x) % 3.2) < .07) | (np.abs(np.asarray(y) % 3.2) < .07), 1, 0); box("fl", (0, 0, -2.55), (60, 44, .3), "ramp", None, bevel=0); [box("fj", (x * 3.2, 0, -2.39), (.07, 44, .02), "rampd", None, bevel=0) for x in range(-9, 10)]; [box("fk", (0, y * 3.2, -2.39), (60, .07, .02), "rampd", None, bevel=0) for y in range(-7, 8)]
    cyl("dk", (0, 0, -2.28), 7.4, .22, "steel", "Z", None, 64); cyl("dl", (0, 0, -2.15), 7.0, .06, "teal", "Z", None, 64)
    for a in range(0, 360, 5): q = R(a); l_ = .75 if a % 15 == 0 else .38; box("tk", ((6.75 - l_ / 2) * math.cos(q), (6.75 - l_ / 2) * math.sin(q), -2.10), (l_, .11 if a % 15 == 0 else .06, .03), "xwh" if a % 45 else "onl", None, (0, 0, q), 0)
    rod("st", (-.6, 0, -2.2), (-.6, 0, -.6), .22, "steel", None, verts=16); cyl("sb", (-.6, 0, -2.0), .62, .3, "gyel", "Z", None, 24)
    # 바람이 나오는 벌집 벽(앞쪽 = 화면 위)
    box("wa", (13.4, 0, .6), (1.0, 17, 6.0), "gblue", None, bevel=.1); box("wb", (12.8, 0, .6), (.3, 14.6, 4.8), "xwh", None, bevel=.04)
    for r_ in range(6):
        for c_ in range(17): cyl("hc", (12.62, -6.8 + c_ * .85 - (r_ % 2) * .42, -1.35 + r_ * .74), .36, .06, "offl", "X", None, 6)
    for k in (-1, 1):
        box("rl", (2, k * 9.0, -1.9), (20, .5, 1.0), "gyel", None, bevel=.06); [box("rs", (x * 1.6, k * 8.74, -1.9), (.7, .03, 1.0), "offl", None, (0, R(24), 0), 0) for x in range(-4, 8)]; box("cs", (6.8, k * 11.4, -1.2), (3.0, 1.8, 2.4), "gmint", None, bevel=.1); [cyl("ct", (5.28, k * 11.4 + q * .5, -.6), .2, .06, "onl" if q else "gred", "X", None, 14) for q in (-1, 0, 1)]
def staff(i, k, M, c, look=0, ph=0.0, clip=True):
    w = math.sin(i / FPS * 3 + ph); q = person(f"p{k}", pose(head=(14 + 3 * w, 0, look + 6 * w), hl=(.30, .14, 1.12), hr=(.32, -.06 + .03 * w, 1.20 + .02 * w), el=(-.2, 1, -.6), er=(-.2, -1, -.6)), dict(top=c, bot="denim", hat="helm", hatc="gyel"), (), M=M, res=.016)
    if clip: H_ = Matrix.Translation(q["hl"].lerp(q["hr"], .5)) @ M.to_3x3().normalized().to_4x4(); bx("cb", H_ @ T3(.10, 0, .02) @ E(0, -50, 0), (.42, .30, .03), "wood", .01); bx("cp", H_ @ T3(.10, 0, .08) @ E(0, -50, 0), (.36, .25, .02), "xwh", 0)
def tri(L_, a, k=-1, y=2.9, z=.75, on=(1, 1, 1), grow=1.0, r=.15):
    """바람 V(파랑)를 날개 앞 가장자리에 직각(빨강)과 나란한 것(하늘)으로 나눈 세모. 직각 화살표 끝 = 날개 위 y 자리"""
    s, c = math.sin(R(a)), math.cos(R(a)); pv = V((-.1, k * .82, z)); t = V((-s, k * c, 0)); n = V((-c, -k * s, 0)); Q_ = pv + t * y - n * .95; O_ = Q_ - n * (L_ * c); T_ = O_ + V((-L_, 0, 0))
    if on[0]: arrow(O_, O_ + (T_ - O_) * grow, r, "xbl")
    if on[1] > .02: arrow(O_, O_.lerp(Q_, on[1]), r * 1.28, "gred")
    if on[2] > .02 and (T_ - Q_).length > .1: arrow(Q_ + V((0, 0, .05)), Q_.lerp(T_, on[2]) + V((0, 0, .05)), r * .85, "ice")
    return dict(O=O_, Q=Q_, T=T_, mV=O_.lerp(T_, .4), mN=O_.lerp(Q_, .55), mT=Q_.lerp(T_, .6))
CC2 = ((-10.2, -5.9, 15.6), (1.9, -3.0, 0), 44)
def s_c2():
    lab(); j = Test(); j.sweep(45); j.j.set(T3(0, 0, 0)); PM_ = [(T3(9.0, -10.2, -2.38) @ E(0, 0, 150) @ Matrix.Scale(2.3, 4), "xwh")]
    def build(p, i):
        t = i / FPS; g = ease((t - .10) / .55); s = ease((t - 1.35) / .75); s2 = ease((t - 2.1) / .7); w = .06 * math.sin(t * 5)
        a = tri(5.0, 45, on=(1, s, s2), grow=max(.02, g), y=1.75 + w, z=.85, r=.19)
        for q in range(5):                                                                          # 옆에 나란한 작은 바람
            u = (t * .9 + q * .23) % 1; x = 9.5 - 9 * u; y = (-6.2, -5.2, 1.6, 3.0, 4.4)[q]; arrow((x + 1.0, y, .6), (x, y, .6), .07, "xwh", .3)
        [staff(i, k, M, c, 0, k) for k, (M, c) in enumerate(PM_)]; return dict(a=a)
    return loop(68, build, CC2, a={}, amb=.36)
CD2 = ((-17.0, -1.5, 21.5), (1.5, -1.5, 0), 38)
def swp(t): return 45 * ease((t - .45) / 2.0)
def s_d2():
    lab(); j = Test(); hub = V((0, 0, 0)); M1 = [(T3(-9.0, 4.6, -2.38) @ E(0, 0, -14) @ Matrix.Scale(2.3, 4), "xwh"), (T3(-9.4, -4.4, -2.38) @ E(0, 0, 16) @ Matrix.Scale(2.3, 4), "gmint")]; put = balls(330, .14); F = flow_top(330, swp, lambda t: 8.0, 62, 4, 12, -11, 5.8)
    def build(p, i):
        t = i / FPS; a = swp(t); j.sweep(a); j.j.set(T3(0, 0, .04 * math.sin(t * 4))); P_, h = F[i]; P_ = P_.copy(); P_[:, 2] += .15; far = P_[:, 0] > 11; P_[far] = (0, 0, -9000); put(P_, h)
        A_ = tri(5.0, a, -1, 1.75, .9, (1, 1, ease((a - 6) / 10)), 1, .20)
        [staff(i, k, M, c, 0, k * 2) for k, (M, c) in enumerate(M1)]; return dict(a=dict(A_, tip=V((-.1 - 4.9 * math.sin(R(a)), -.82 - 4.9 * math.cos(R(a)), .2)), tipl=V((-.1 - 4.9 * math.sin(R(a)), .82 + 4.9 * math.cos(R(a)), .2))))
    return loop(62, build, CD2, a={}, amb=.36)

# ---------------- 5 설계실 ----------------
CE2 = ((7.9, 0, 5.9), (-.35, 0, 1.72), 40); PS = .245
ln_ = lambda P_: list(zip(P_, P_[1:]))
def plan():
    """도면 선: 몸통(고정), 곧은 날개, 35도 날개. 비행기 좌표(코 = +x)"""
    b = []; S_ = [(5.6, .42), (4.3, .70), (2.6, .80), (.4, .84), (-1.8, .78), (-3.8, .60), (-5.4, .42)]
    for k in (-1, 1): b += ln_([(x, k * w) for x, w in S_]); b += ln_([(-3.6, k * .6), (-4.75, k * 1.95), (-5.45, k * 1.95), (-5.0, k * .5)])
    b += [((5.6, -.42), (5.6, .42)), ((-5.4, -.42), (-5.4, .42))] + ln_([(1.95 + 1.35 * math.cos(R(a)), .46 * math.sin(R(a))) for a in range(0, 361, 30)])
    st = {k: ln_([(1.55, k * .82), (1.05, k * 5.65), (-.35, k * 5.65), (-1.15, k * .82)]) for k in (-1, 1)}; sw = {k: ln_([(2.1, k * .82), (-1.55, k * 5.65), (-2.75, k * 5.65), (-1.45, k * .82)]) for k in (-1, 1)}; return b, st, sw
def s_e2():
    b, st, sw = plan(); top = .92; tz = top + .045; at_ = lambda x, y, z=0: V((.42 - x * PS, -y * PS, tz + z))                                     # 도면의 코 = 화면 위(-x)
    box("tb", (.35, 0, top - .10), (3.9, 4.3, .16), "wood", None, bevel=.03); [box("tl", (x, y, .35), (.16, .16, 1.1), "boot", None, bevel=.02) for x in (-1.3, 2.0) for y in (-1.9, 1.9)]; box("pp", (.42, 0, top - .005), (3.15, 3.25, .02), "xbl", None, bevel=0); box("pe", (.42, 0, top - .012), (3.27, 3.37, .02), "xwh", None, bevel=0)
    [box("g1", (.42, -1.5 + .25 * k, top + .008), (3.1, .012, .004), "gblue", None, bevel=0) for k in range(13)]; [box("g2", (-1.08 + .25 * k, 0, top + .008), (.012, 3.2, .004), "gblue", None, bevel=0) for k in range(13)]
    def line(p, q, w=.034, c="xwh", n="ln"): d = q - p; o = bx(n, Matrix.Translation(p.lerp(q, .5)) @ E(0, 0, math.degrees(math.atan2(d.y, d.x))), (d.length / 2 + w * .4, w / 2, .008), c, 0); return o
    for p, q in b: o = line(at_(*p), at_(*q)); o["keep_"] = 1
    box("rl", (1.98, -1.0, top + .02), (.20, 1.9, .03), "gyel", None, (0, 0, R(4)), .005); [box("rt", (1.92, -1.85 + .19 * k, top + .04), (.07, .014, .01), "boot", None, (0, 0, R(4)), 0) for k in range(10)]; cyl("cu", (-.98, 1.82, top + .17), .15, .34, "gmint", "Z", None, 20); [prod("pc", (-.98, 1.82, top + .2), (-1.06 + .09 * k, 1.90 - .09 * k, top + .62), .025, c) for k, c in enumerate(("gred", "gyel", "gblue"))]; prod("rl2", (1.95, .75, top + .08), (1.65, 1.95, top + .08), .09, "paper"); prod("rl3", (2.16, .85, top + .08), (1.9, 2.0, top + .08), .09, "xbl")
    # 방: 창문·칠판·선반
    box("fl", (0, 0, -.25), (16, 14, .1), "wood", None, bevel=0); box("wl", (-4.6, 0, 3), (.2, 14, 8), "cream", None, bevel=0); box("wl2", (-4.48, 0, .55), (.1, 14, 1.6), "teal", None, bevel=0)
    for y in (-2.2, 2.2): box("wn", (-4.46, y, 3.3), (.1, 2.0, 2.3), "xwh", None, bevel=.02); box("wg", (-4.40, y, 3.3), (.06, 1.75, 2.05), "ice", None, bevel=0); box("wm", (-4.36, y, 3.3), (.06, .08, 2.05), "xwh", None, bevel=0); box("wm2", (-4.36, y, 3.3), (.06, 1.75, .08), "xwh", None, bevel=0)
    box("cb", (-4.2, 0, .5), (.7, 1.9, 1.5), "gblue", None, bevel=.04); [box("cd", (-3.83, 0, .02 + .36 * k), (.04, 1.7, .30), "xgr", None, bevel=.02) for k in range(4)]; jm = J(g1("gmint", False)); jm.set(mv(-4.1, 0, 1.55, -62, 0, 0, .12)); lp = J(grp(lambda: (rod("la", (-1.2, -1.75, top), (-1.35, -1.75, top + 1.2), .035, "steel"), rod("lb", (-1.35, -1.75, top + 1.2), (-.75, -1.55, top + 1.55), .035, "steel"), lathe("lc", [(-.12, .08), (.16, .26)], "gred", (e := empty("le", (-.68, -1.52, top + 1.48))), 18))).r)
    jt = J(sabre(False)); G_ = (.42, 0)
    def build(p, i):
        t = i / FPS; e1 = clamp01((t - .20) / .55); e2 = clamp01((t - .80) / .45); d1 = clamp01((t - 1.35) / .62); d2 = clamp01((t - 2.0) / .55); up = clamp01((t - 2.72) / .42); hand = None
        for k, e, d in ((-1, e1, d1), (1, e2, d2)):
            zig = .5 + .5 * math.sin(t * 34); yy = 5.65 - (5.65 - .82) * e
            for (p0, q0) in st[k]:                                                                  # 지우개가 바깥에서 안으로
                a_, b_ = V((*p0, 0)), V((*q0, 0)); ya, yb = abs(a_.y), abs(b_.y); lim = yy
                if min(ya, yb) >= lim: continue
                if max(ya, yb) > lim: u = (lim - min(ya, yb)) / (max(ya, yb) - min(ya, yb)); a_, b_ = (a_, a_.lerp(b_, u)) if ya < yb else (b_, b_.lerp(a_, u))
                line(at_(a_.x, a_.y), at_(b_.x, b_.y))
            if 0 < e < 1: hand = ("er", at_(-1.1 + 2.6 * zig, k * yy, .05))
            S_ = sw[k]; ll = [(V((*q, 0)) - V((*p_, 0))).length for p_, q in S_]; s = d * sum(ll)
            for (p0, q0), l_ in zip(S_, ll):
                if s <= 0: break
                u = min(1, s / l_); e_ = V((*p0, 0)).lerp(V((*q0, 0)), u); line(at_(*p0), at_(e_.x, e_.y), .046, "onl"); s -= l_; tip = e_
            if 0 < d < 1: hand = ("pc", at_(tip.x, tip.y, .02))
        if hand is None: hand = (("er", at_(.5, -5.6, .30)) if t < .3 else ("pc", at_(1.5, 4.5 if t < 1.4 else 5.6 + 1.5 * up, .30 + .5 * up)))
        kd, h = hand; Md = T3(-1.85, .0, -.10) @ Matrix.Scale(1.75, 4); w = math.sin(t * 6); wr = h + (V((-.20, -.05, .22)) if kd == "er" else V((-.20, -.10, .34)))
        P_ = AT.reach(pose(hip=(16 - 12 * up, 0, 0), head=(2 - 16 * up, 3 * w, 0), hl=(.42, .30, .84), el=(-.2, 1, .2), er=(-.2, -1, .3)), Md, hr=wr, **(dict(hl=V((-.95, 1.25, top + .12))) if up < .3 else dict(hl=V((-1.0, 1.35, top + .5 + .7 * up))))); person("en", P_, dict(top="xwh", bot="denim", hat="hair", hand="skind"), (), M=Md, res=.015)
        if kd == "er": bx("ee", Matrix.Translation(h + V((0, 0, .05))) @ E(0, 0, 20), (.15, .10, .07), "pigp", .02); bx("eb", Matrix.Translation(h + V((-.10, -.03, .06))) @ E(0, 0, 20), (.09, .105, .074), "gblue", .01)
        else: d_ = V((-.42, -.16, .62)); prod("pn", h + d_ * .16, h + d_, .042, "gyel", None, 8); prod("pq", h + d_ * .16, h, .042, "wood", .006, 8)
        if up > 0: z = 1 + 2.7 * (up - 1) ** 3 + 1.7 * (up - 1) ** 2; w2 = math.sin((t - 2.7) * 3.4); M = Matrix.Translation(at_(0, 0, .06 + .62 * z + .05 * w2)) @ E(0, 0, 180 + 7 * w2 * z) @ E(0, -9 * z + 3 * w2, 0) @ E(8 * w2, 0, 0) @ Matrix.Diagonal((PS * 1.03, PS * 1.03, PS * max(.02, z), 1)); jt.set(M); jt.show(True)
        else: jt.show(False); M = Matrix.Identity(4)
        bpy.context.view_layer.update(); return dict(a=dict(h=h, wst=at_(.4, 4.6), wsw=at_(-1.0, 4.6), jet=M @ V((0, 0, .8)) if up > 0 else at_(0, 0), root=at_(2.1, .82), rootu=at_(2.1, 5.2), tip=at_(-1.55, 5.65)))
    return loop(62, build, CE2, a={}, amb=.36, sun=(.62, -.72, .85))

# ---------------- 6 첫 비행 ----------------
CF2 = ((25.5, -8.0, 2.5), (0, -.2, 4.6), 42)
def fpos(t):
    u = clamp01(t / 4.0); x = -26 + 33 * (.45 * u + .55 * u ** 1.5); l_ = ease((t - 1.75) / 2.4); return x, -.6 + .3 * l_, 1.75 + 3.7 * l_, 11 * ease((t - 1.6) / .7) - 3 * l_, l_
def s_f2():
    nz = lambda x, y: S.noise2(np.asarray(x) * .3 + 80, np.asarray(y) * .3 + 80, 3)
    def h(x, y): d = np.maximum(0, -np.asarray(x) - 120); q = S.noise2(np.asarray(y) * .02 + 40, np.asarray(x) * .012 + 40, 9); return np.where(d > 0, np.clip((q - .46) * 14, 0, 1) * (15 + 11 * S.noise2(np.asarray(y) * .05 + 40, 0 * np.asarray(x) + 3, 4)) * np.clip(d / 25, 0, 1), 0) + (nz(x, y) - .5) * .07
    def crack(x, y): a = S.noise2(np.asarray(x) * .42 + 90, np.asarray(y) * .42 + 90, 11); b = S.noise2(np.asarray(x) * .42 + 90, np.asarray(y) * .42 + 90, 13); return (np.abs(a - .5) < .022) | (np.abs(b - .5) < .022)
    def fn(x, y): z = h(x, y); return np.where(z > 1, np.where((z % 5) < 1.3, 3, 2), np.where(crack(x, y) & (np.asarray(x) > -70), 1, 0))
    LD.ground(h, (-260, 40), (-150, 150), (fn, ["paper", "khaki", "roofr", "brickw"]), 700, 620, cx=14, cy=0, px_=2.3); rn = random.Random(4)
    for k in range(70):
        x, y = rn.uniform(-80, 12), rn.uniform(-60, 60)
        if abs(y) > 7.5: LD.tufts(f"sg{k}", [(x + rn.uniform(-.4, .4), y + rn.uniform(-.4, .4), 0) for _ in range(5)], .7, "uni" if k % 3 else "leafb", 7, k)
    for k in (-1, 1): [box("mk", (x * 6 - 60, k * 6.2, .06), (2.4, .22, .05), "xwh", None, bevel=0) for x in range(13)]
    for k, (x, y) in enumerate(((7.5, 7.0), (2.5, 8.6))): [prod("cn", (x, y - 1.6 * (k == 0), .0), (x, y - 1.6 * (k == 0), .8), .28, "xor", .04)]
    [S.rock(x, y, r_, 50 + i) for i, (x, y, r_) in enumerate(((4, -10, .5), (-8, 11, 1.0), (-20, -13, .9)))]; jt = J(sabre(True)); G_ = [o for o in jt.kids if o.name.startswith(("gl", "gw", "gh"))]
    def build(p, i):
        t = i / FPS; x, y, z, pt, l_ = fpos(t); sh = .03 * math.sin(i * 2.4) * (t < 1.8); M = mv(x, y, z + sh, -12, -pt, 9 * math.sin(math.pi * clamp01((t - 2.3) / 2.2)), 1.0); jt.set(M)
        for k, (px_, py, c) in enumerate(((8.5, 4.6, "gblue"),)): a = math.sin(t * 9 + k); up = ease((t - .9) / .5); q = person(f"cw{k}", pose(head=(-14 * up, 0, 0), hr=(.10, -.34 - .08 * a * up, 1.20 + .52 * up), er=(0, -1, -.2), hl=(.14, .30, 1.02), gr=(0, 0, 1)), dict(top=c, bot="denim", hat="hair"), (), M=T3(px_, py, 0) @ E(0, 0, -90 - 45 * (1 - ease((t - 1.2) / 2))) @ Matrix.Scale(1.7, 4), res=.018); bx("hat", Matrix.Translation(q["hr"] + V((0, 0, .18))) @ E(20 * a, 0, 0), (.24, .22, .08), "gred", .04)
        bpy.context.view_layer.update(); return dict(a=dict(c=M @ V((0, 0, 0)), top=M @ V((0, 0, 2.4)), nose=M @ V((5.6, 0, 0)), tail=M @ V((-5.8, 0, .1)), wh=M @ V((-.6, 0, -1.75)), gr=V((x - .6, y, 0)), wl=M @ V((-2.2, -5.6, -.2))))
    return loop(60, build, CF2, a=dict(hz=HZ(CF2)), amb=.34, sun=(.85, -.75, .8))

# ---------------- 7 착륙 ----------------
CG2 = ((17.0, -17.5, 6.2), (-.4, 0, 3.0), 40)
def s_g2():
    h = lambda x, y: (S.noise2(np.asarray(x) * .5 + 90, np.asarray(y) * .5 + 90, 3) - .5) * .25 * (np.abs(np.asarray(y)) > 9) + np.clip((np.asarray(y) - 60) / 40, 0, 1) * 16 * S.noise2(np.asarray(x) * .03 + 50, np.asarray(y) * .03 + 50, 8)
    fn = lambda x, y: np.where(np.abs(np.asarray(y)) < 8, 0, np.where(S.noise2(np.asarray(x) * .4 + 90, np.asarray(y) * .4 + 90, 12) > .54, 2, 1)); LD.ground(h, (-150, 40), (-20, 150), (fn, ["ramp", "lawn", "lawn2"]), 520, 480, cx=0, cy=0, px_=1.4)
    b = set(bpy.data.objects); st = 3.0; rn = random.Random(7)
    for k in range(-14, 26): box("cl", (k * 8, 0, .05), (4.2, .36, .04), "xwh", None, bevel=0); [box("ed", (k * 8, s * 7.4, .05), (8.05, .22, .04), "xwh", None, bevel=0) for s in (-1, 1)]; [cyl("lt", (k * 8, s * 8.4, .22), .16, .4, "onl", "Z", None, 10) for s in (-1, 1)]; box("sk", (k * 8 + 2.4, rn.uniform(-4, 4), .035), (rn.uniform(3, 6), .5, .02), "rampd", None, bevel=0)
    LD.tufts("tf", [(rn.uniform(-110, 200), rn.choice((-1, 1)) * rn.uniform(9.2, 16) if k % 2 else rn.uniform(10, 40), 0) for k in range(2200)], .7, "lawn2", 6, 3); [LD.pine(rn.uniform(-110, 200), rn.uniform(26, 46), 0, rn.uniform(5, 8), 60 + k, c="leafb" if k % 3 else "lawn") for k in range(64)]
    r = empty("mv", (0, 0, 0)); [setattr(o, "parent", r) for o in list(bpy.data.objects) if o not in b and o is not r and o.parent is None]; jt = J(sabre(True))
    def an(i):
        t = i / FPS; r.matrix_world = T3(-1.15 * i, 0, 0); s = 1.5 * ease((t - .35) / .5) - .35 * ease((t - .95) / .35) + 1.1 * ease((t - 1.45) / .9); w = math.sin(t * 7) * (1 - .3 * t); M = mv(0, 0, 5.4 - s, -4, -9 - 2.5 * math.sin(t * 4.4), 5 * w); jt.set(M); bpy.context.view_layer.update(); return dict(a=dict(c=M @ V((0, 0, 0)), top=M @ V((0, 0, 2.6)), wl=M @ V((-2.0, -4.6, -.3)), un=M @ V((-.5, -2.8, -1.3)), tail=M @ V((-5.8, 0, .1))))
    return dict(cam=CG2, a=dict(hz=HZ(CG2)), n=46, anim=an, amb=.34, sun=(.8, -.8, .85))

# ---------------- 8 느릴 때 견주기 ----------------
CK = ((25, -7.0, -3.4), (0, .1, .55), 41)
def s_k2():
    j1, j2 = Test("xwh", "gblue"), Test("xwh", "gred"); j1.sweep(0); j2.sweep(45)
    def build(p, i):
        t = i / FPS; q = ease((t - .55) / .9); dn = 2.7 * ease((t - .95) / 2.0); w = math.sin(t * 3.0); M1 = mv(0, .15, 3.05 + .10 * w, 0, -5, 1.5 * w, .95); M2 = mv(0, .15, -1.15 - .62 * dn - .10 * w, 0, -5 - 5 * q, 3 * math.sin(t * 5) * q, .95); j1.j.set(M1); j2.j.set(M2); A_ = {}
        for nm, M, L_, a, c in (("a", M1, 2.0 + .10 * math.sin(t * 8), 0, "onl"), ("b", M2, 2.0 - 1.05 * q + .06 * math.sin(t * 8), 45, "onl")):
            for k in (-1, 1): e = M @ V((-.1 - 3.0 * math.sin(R(a)), k * (.82 + 3.0 * math.cos(R(a))), -.35)); arrow(e - V((0, 0, L_)), e, .20, c, .62); A_[nm + ("l" if k > 0 else "r")] = e - V((0, 0, L_))
        bpy.context.view_layer.update(); return dict(a=dict(A_, c1=M1 @ V((0, 0, 0)), c2=M2 @ V((0, 0, 0)), t1=M1 @ V((0, 0, 1.6)), t2=M2 @ V((0, 0, 1.6)), e1=M1 @ V((-5.3, 0, 0)), e2=M2 @ V((-5.3, 0, 0))))
    return loop(62, build, CK, a={}, amb=.42, sun=(.75, -.85, .35))

# ---------------- 9 F-14 ----------------
def ang14(t): return 20 + 48 * ease((t - .95) / .85) - 48 * ease((t - 2.75) / .85)
def s_h2():
    j, sw = tomcat(); s = .555
    def an(i):
        t = i / FPS; a = ang14(t); sw(a); f = (a - 20) / 48; w = math.sin(t * 2.2); M = mv(1.6 + .9 * f - 9 * (1 - ease(t / .4)) , .35 * math.sin(t * 1.6), .3 * w, 0, 0, 5 * w + 10 * math.sin(math.pi * clamp01((t - .8) / 1.2)), s); j.set(M); bpy.context.view_layer.update(); p = lambda k: M @ (V((-1.25, k * 2.70, .19)) + V((-math.sin(R(a - 1)), k * math.cos(R(a - 1)), 0)) * 6.6)
        return dict(a=dict(c=M @ V((0, 0, 0)), n1=M @ V((-7.9, 1.72, 0)), n2=M @ V((-7.9, -1.72, 0)), nose=M @ V((9.5, 0, 0)), tr=p(-1), tl=p(1), pr=M @ V((-1.25, -2.70, .3))))
    return dict(cam=CT, a={}, n=68, anim=an, amb=.34)
SHOTS = dict(a=s_a, o=s_o, b=s_b2, c=s_c2, d=s_d2, e=s_e2, f=s_f2, g=s_g2, k=s_k2, h=s_h2)
if __name__ == "__main__": main(SHOTS)
