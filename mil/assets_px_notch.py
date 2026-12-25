"""MD139 노칭 기동 3D(모두 원리 설명용 개략, 특정 기종·지역·레이더 아님, 표식 없음): 쌍발 전투기(회색=주인공, 짙은 남색=레이더로 찾는 쪽),
흘러가는 산골짜기, 레이더 신호판(가운데 산맥=땅 메아리, 금빛 봉우리=전투기 신호, 산맥을 도려낸 홈=노치), 하늘을 올려다보는 지상 레이더.
샷: hj(기울며 도는 기체 55) ht(산골짜기 104: 54가 0초) tj(위에서 본 선회 31) tw(직각 근처 흔들림 25) tt(위에서 본 땅 139) ek(레이더 쪽 기체 위에서 12)
    lt(비스듬한 땅 54) lj(내려다보는 기체 12) ls(낮게 나는 기체 12) sg(신호판: 산맥이 내려앉음 15 → 봉우리가 홈으로 24) up(지상 레이더 16) uj(아래서 본 기체 12)
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_notch.py 샷,샷 out/px3_md139 [장번호]"""
from assets_px_boom import *
import assets_px_tank3 as TK3
SN = (1.0, -.50, .60)

# ---------------- 전투기 ----------------
def sec(nm, S_, c, par, n=28):
    """앞뒤로 이어 붙인 몸통: S_[(x, 반폭, 반높이, z중심, 모남)] 모남 2=타원, 4=네모에 가까움"""
    v = []
    for x, w, h, zc, p in S_:
        for j in range(n): a = 6.28318 * j / n; c_, s_ = math.cos(a), math.sin(a); v.append((x, w * math.copysign(abs(c_) ** (2 / p), c_), zc + h * math.copysign(abs(s_) ** (2 / p), s_)))
    k = len(S_); return link(nm, v, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)] + [tuple(range(n))[::-1], tuple(range((k - 1) * n, k * n))], c, par=par, smooth="side")
def fighter(c="xgr", c2="steel", tip="xor", hot=True):
    """쌍발·쌍꼬리 전투기: 뾰족한 레이더 덮개, 물방울 덮개, 어깨로 이어지는 앞날개뿌리, 깎인 삼각날개, 판 이음새"""
    r = empty("ft", (0, 0, 0)); sc = lambda P: [(*p, 2.2) if len(p) == 4 else p for p in P]
    sec("fw", sc([(8.0, .37, .34, 0), (6.8, .54, .50, .03), (5.4, .68, .64, .08), (3.8, .80, .74, .10), (1.6, .86, .74, .12), (-1.5, .70, .62, .16), (-5.0, .42, .40, .18), (-7.4, .20, .16, .14)]), c, r); sec("nz", sc([(10.1, .015, .015, -.05), (9.5, .13, .12, -.04), (8.7, .27, .25, -.02), (7.98, .375, .345, 0)]), "seam", r); rod("pt", (10.0, 0, -.05), (10.9, 0, -.05), .028, "xwh", r)
    ball("can", (4.75, 0, .72), 1.0, "glass", r, (1.65, .47, .56), seg=28); [torus("cf", (x, 0, .70), q, .038, c, r, (0, R(90), 0), (1.1, 1, 1)) for x, q in ((5.55, .43), (4.0, .45))]; ball("hl", (4.9, 0, 1.0), .19, "xwh", r, seg=12); sec("sp", sc([(3.45, .44, .46, .74), (2.0, .50, .42, .72), (-1.6, .36, .30, .62), (-4.6, .14, .12, .50)]), c, r, 20)
    for s in (-1, 1):
        # 흡입구 → 엔진통
        o = sec("in", [(3.3, .50, .60, -.12, 3.6), (2.0, .56, .64, -.12, 3.4), (-.6, .60, .62, -.08, 2.8), (-3.6, .60, .60, -.03, 2.3), (-6.6, .55, .55, 0, 2), (-7.6, .50, .50, 0, 2)], c, r); o.location.y = s * 1.22
        box("ih", (3.31, s * 1.22, -.12), (.05, .82, 1.0), "rub", r, bevel=0); box("isp", (3.1, s * .74, -.10), (1.1, .07, 1.0), c2, r, bevel=0)
        e = empty("en", (0, s * 1.22, 0)); e.parent = r; lathe("ng", [(-7.5, .50), (-8.0, .47), (-8.6, .40)], "rub", e, 20); [rod("np", (-7.6, .50 * math.cos(R(a)), .50 * math.sin(R(a))), (-8.55, .41 * math.cos(R(a)), .41 * math.sin(R(a))), .02, "steel", e, verts=4) for a in range(0, 360, 36)]; cyl("nh", (-8.61, 0, 0), .33, .02, "hot" if hot else "seam", "X", e, 18)
        wing("lx", [(5.6, s * .55, .16), (3.6, s * 1.02, .14), (2.2, s * 1.75, .10), (1.6, s * 1.5, .10), (1.6, s * .6, .16)], .14, c, r)
        wing("wg", [(2.4, s * 1.55, .08), (-1.9, s * 5.75, .0), (-3.3, s * 5.75, .0), (-4.2, s * 1.55, .08)], .26, c, r); wing("wt", [(-1.60, s * 5.45, .012), (-1.95, s * 5.80, .0), (-3.32, s * 5.80, .0), (-3.36, s * 5.30, .012)], .27, tip, r)
        for a, b, c_, d_ in ((-2.95, 1.9, -2.55, 5.2), (1.5, 1.9, -1.75, 5.1), (-.7, 1.9, -1.3, 5.0)): rod("wl", (a, s * b, .215), (c_, s * d_, .125), .022, "seam", r, verts=4)
        for y in (2.9, 4.1): rod("wc", (2.4 - (y - 1.55) - .35, s * y, .19), (-3.2 + (y - 1.55) * .15, s * y, .16), .016, "seam", r, verts=4)
        rod("rl", (-.9, s * 5.85, -.02), (-3.6, s * 5.85, -.02), .06, "steel", r); rod("ms", (.2, s * 5.98, -.06), (-2.9, s * 5.98, -.06), .075, "xwh", r); rod("mn", (.2, s * 5.98, -.06), (.55, s * 5.98, -.06), .075, "seam", r, .01); [box("mf", (x, s * 5.98, -.06), (.28, .42, .02), "steel", r, bevel=0) for x in (-.4, -2.7)]
        wing("tl", [(-5.3, s * 1.65, .0), (-7.9, s * 3.95, -.04), (-8.9, s * 3.95, -.04), (-8.3, s * 1.65, .0)], .14, c, r); rod("th", (-5.9, s * 1.75, .09), (-8.35, s * 3.5, .05), .016, "seam", r, verts=4)
        vfin("vt", [(-4.0, .42), (-6.6, 3.05), (-7.7, 3.05), (-7.35, .42)], s * 1.15, .13, c, r, s * -14); vfin("vp", [(-6.12, 2.58), (-6.6, 3.05), (-7.7, 3.05), (-7.64, 2.58)], s * 1.15, .15, tip, r, s * -14); vfin("vr", [(-6.72, .75), (-6.80, .75), (-7.12, 2.5), (-7.04, 2.5)], s * 1.15, .15, "seam", r, s * -14)
        ball("nl", (-1.7, s * 5.85, .06), .11, "boxr" if s > 0 else "lampo", r, seg=10); rod("sl", (7.6, s * .46, .08), (3.4, s * .82, .16), .016, "seam", r, verts=4)
        for x in (1.0, -1.4, -3.8, -5.6): rod("ps", (x, s * .75, .64 - .012 * abs(x)), (x, s * 1.66, .50), .016, "seam", r, verts=4)
        box("pa", (-.2, s * 1.22, .555), (1.2, .5, .03), c2, r, bevel=0); box("pb", (-4.6, s * 1.22, .575), (1.0, .46, .03), c2, r, bevel=0)
    for s in (-1, 1):
        for x0, y in ((1.6, 1.28), (-3.0, 1.28)): rod("bm", (x0, s * y, -.80), (x0 - 2.7, s * y, -.80), .095, "xwh", r); rod("bn", (x0, s * y, -.80), (x0 + .42, s * y, -.80), .095, "seam", r, .01); [box("bf", (x0 - d, s * y, -.80), (.30, .50, .02), "steel", r, bevel=0) for d in (.7, 2.5)]
        rod("pl", (.6, s * 3.2, -.10), (-2.0, s * 3.2, -.10), .10, "steel", r); rod("pm", (.9, s * 3.2, -.36), (-2.0, s * 3.2, -.36), .10, "xwh", r); rod("po", (.9, s * 3.2, -.36), (1.35, s * 3.2, -.36), .10, "seam", r, .01); [box("pf", (x, s * 3.2, -.36), (.32, .54, .02), "steel", r, bevel=0) for x in (.2, -1.8)]
        for a, b, c_, d_ in ((-2.95, 1.9, -2.55, 5.2), (1.5, 1.9, -1.75, 5.1)): rod("wu", (a, s * b, -.06), (c_, s * d_, -.13), .024, "seam", r, verts=4)
        for x in (.4, -1.8, -4.6): rod("pu", (x, s * .7, -.66), (x, s * 1.7, -.62), .022, "seam", r, verts=4)
    box("gd", (5.2, 0, -.60), (1.7, .36, .04), c2, r, bevel=0); box("bc", (-1.6, 0, -.52), (6.6, 1.3, .30), c2, r, bevel=.08)
    for x, q in ((7.3, .47), (6.3, .59)): torus("rg", (x, 0, .02), q, .013, "seam", r, (0, R(90), 0))
    box("ab", (-1.0, 0, 1.0), (1.9, .30, .03), c2, r, bevel=0); vfin("an", [(1.6, .98), (1.1, .98), (.9, 1.45), (1.15, 1.45)], 0, .05, "seam", r); return r
KEYS = dict(nose=(10.1, 0, 0), tail=(-8.6, 0, 0), e0=(-8.7, -1.22, 0), e1=(-8.7, 1.22, 0), c=(0, 0, 0), w0=(-3.4, -5.9, 0), w1=(-3.4, 5.9, 0))
def put_(r, ro, pi, ya, loc=(0, 0, 0)): r.rotation_mode = "XYZ"; r.matrix_world = Matrix.Translation(loc) @ Euler((0, 0, R(ya))).to_matrix().to_4x4() @ Euler((0, R(pi), 0)).to_matrix().to_4x4() @ Euler((R(ro), 0, 0)).to_matrix().to_4x4(); bpy.context.view_layer.update(); return dict(a={k: r.matrix_world @ V(v) for k, v in KEYS.items()})
def jetshot(cam, n, key, col=(), **k):
    def f():
        r = fighter(*col); return dict(cam=cam, a={}, n=n, anim=lambda i: put_(r, *key(i)), **{'sun': SN, 'amb': .26, **k})
    return f
HC = ((12.0, -21.5, 7.4), (.2, 0, .2), 22)
def hkey(i): u = ease((i - 5) / 15); w = max(0, i - 20) / 24; return 6 + 66 * u + 4 * math.sin(w * 6.28), -5 - 5 * u, 2 - 20 * u - 10 * w
TC = ((0, -26, 70), (0, 0, 0), 42)
def tkey(i): u = i / 30; return 44 * math.sin(math.pi * u) ** .7, -2, 90 - 90 * u
def wkey(i): h = -36 + 3 * i; return h * .45, -2, -h                                    # i=12가 직각(오른쪽으로 곧게)
wob = lambda ro, pi, ya, k=5: (lambda i: (ro + k * math.sin(i / 12 * 6.283), pi + 1.5 * math.cos(i / 12 * 6.283), ya))

# ---------------- 산골짜기 ----------------
def hills(x, y, cut=0.0):
    x, y = np.asarray(x, float), np.asarray(y, float); N = S.noise2; q = 1 - np.abs(N(x * .011 + 9, y * .011 + 9, 3) * 2 - 1); r = 1 - np.abs(N(x * .026 + 5, y * .026 + 5, 4) * 2 - 1); d = N(x * .07 + 5, y * .07 + 5, 6) - .5; e = N(x * .19 + 5, y * .19 + 5, 7) - .5
    riv = np.abs(y - 30 * np.sin(x * .012) - 14 * np.sin(x * .031 + 1)); k = np.clip((riv - 10) / 62, 0, 1) ** .8
    return k * (q ** 2 * 40 + r ** 2 * 17 + d * 12 + e * 4) + (1 - k) * (d * 1.2) - np.clip(1 - riv / 8, 0, 1) * 1.6, riv
def land(x0, x1, y0, y1, n1, n2, trees=900, seed=8, ys=None):
    X, Y = np.meshgrid(np.linspace(x0, x1, n1), np.linspace(y0, y1, n2) if ys is None else ys, indexing="ij"); Z, riv = hills(X, Y); n2 = X.shape[1]; i = np.arange(n1 * n2).reshape(n1, n2)
    me = bpy.data.meshes.new("ld"); me.from_pydata(np.stack([X, Y, Z], -1).reshape(-1, 3).tolist(), [], np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4).tolist()); [me.materials.append(TK3._mat(c)) for c in ("rice", "rice2", "dirt", "grass", "brick", "rock", "wat")]
    xm, ym, zm, rm = X[:-1, :-1], Y[:-1, :-1], Z[:-1, :-1], riv[:-1, :-1]; u, v = xm * .94 + ym * .34, ym * .94 - xm * .34; h = (np.sin(np.floor(u / 15) * 12.9 + np.floor(v / 10) * 78.2) * 43758.5) % 1; nz = S.noise2(xm * .05 + 3, ym * .05 + 3, 11); hf = S.noise2(xm * .45 + 3, ym * .45 + 3, 13) - .5
    fld = np.where(h < .42, 0, np.where(h < .78, 1, 2)); fld = np.where((u / 15 % 1 < .07) | (v / 10 % 1 < .10), 3, fld); mt = np.where(nz + zm * .006 + hf * .25 > .62, 4, 3); mt = np.where(zm + nz * 16 + hf * 16 > 55, 5, mt); k = np.where((zm < 3.4) & (rm < 44), fld, mt); k = np.where(rm < 6.5, 6, k)
    me.polygons.foreach_set("material_index", k.reshape(-1).astype(np.int32)); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); o = bpy.data.objects.new("ld", me); bpy.context.collection.objects.link(o)
    rn = random.Random(seed); tr = []
    for q in range(2):
        with LB.Proto(True) as z: [cyl("c", (0, 0, 1.2 + 1.5 * j), 1.9 - .5 * j, 2.4, "grass" if q else "brick", "Z", None, 7, .12) for j in range(3)]
        tr.append(z)
    for _ in range(trees):
        x, y = rn.uniform(x0, x1), rn.uniform(y0, y1); z, rv_ = (float(a) for a in hills(x, y))
        if rv_ > 12 and (z > 3 or rn.random() < .15) and z < 34: tr[rn.random() < .6].at((x, y, z - .4), rn.uniform(0, 6), rn.uniform(.8, 1.5))
    if x1 - x0 > 300:                                                                      # 강가 작은 마을
        hs = []
        for q in range(4):
            with LB.Proto(True) as z: house(random.Random(q))
            hs.append(z)
        for _ in range(130):
            x, y = rn.uniform(x0, x1), rn.uniform(-60, 60); z, rv_ = (float(a) for a in hills(x, y))
            if 13 < rv_ < 30 and z < 2.5 and S.noise2(np.array([x * .02]), np.array([3.0]), 5)[0] > .5: hs[rn.randrange(4)].at((x, y, z - .3), rn.uniform(-.3, .3), .62)
def flyland(cam, step, n, box_, **k):
    """땅 위를 카메라가 지나간다. step(i) → (dx, dy)"""
    def f():
        land(*box_, **k)
        def an(i):
            q = V((*step(i), 0)); c2 = (V(cam[0]) + q, V(cam[1]) + q, cam[2]); return dict(cam=c2, a=dict(hz=HZ(c2)))
        return dict(cam=cam, a=dict(hz=HZ(cam)), n=n, anim=an, sun=(1.0, -.50, .95), amb=.32)
    return f
HT = ((30, -230, 158), (18.2, -208.5, 150.0), 22)
VT = 3.2                                                                                       # 한 장(1/15초)에 나아가는 거리
TT = ((0, -84, 226), (0, 0, 0), 34)
def tpath():
    P, x, y = [], -150.0, -110.0
    for i in range(140): h = R(90 - 90 * ease((i - 10) / 36)); P.append((x, y)); x += 2.1 * math.cos(h); y += 2.1 * math.sin(h)
    return P
LT = ((0, -250, 172), (0, -180, 146), 25)

# ---------------- 신호판 ----------------
def sigh(X, Y, sink, sx, amp):
    """신호 높이: 가운데 산맥(땅 메아리) + 잔잡음 + 전투기 봉우리(sx). sink=1이면 산맥 자리가 홈으로 파임"""
    N = S.noise2; rg = np.exp(-(X / 1.05) ** 4); rough = .70 + .55 * N(X * 1.4 + 9, Y * .9 + 9, 3) + .28 * N(X * 3.6 + 5, Y * 3.0 + 5, 4); g = rg * 2.9 * rough * np.clip((3.25 - np.abs(Y)) / .75, 0, 1) ** .6
    side = np.exp(-(X / 2.3) ** 2) * .42 * N(X * 2.2 + 3, Y * 2 + 3, 8); fl = .10 * N(X * 4 + 7, Y * 4 + 7, 5)
    slot = np.where(np.abs(X) < 1.18, -1.0, 0); base = (1 - sink) * (g + side) + sink * (slot + (np.abs(X) >= 1.18) * side * .3) + fl
    u, v = X - sx, Y + .6; d = np.hypot(u / .62, v / .85); pk = np.zeros_like(X)
    for a, b, h, w in ((0, 0, 1.0, .15), (-.30, .18, .62, .12), (.31, -.10, .70, .12), (.05, .48, .50, .13), (-.12, -.50, .56, .12), (.36, .42, .30, .11), (-.42, -.28, .28, .11), (.22, -.52, .26, .11)): pk = np.maximum(pk, h * np.exp(-np.abs(np.hypot(u - a, v - b) / w) ** 1.15))
    return base + amp * pk, rg, d
nq = lambda x, y: S.noise2(x * 5 + 9, y * 5 + 9, 15) - .5
def s_sig():
    box("fl", (0, 6, -3.3), (60, 44, .3), "seam", None, bevel=0); [box("ft", (x, 6, -3.14), (.06, 44, .02), "xgr", None, bevel=0) for x in range(-20, 21, 3)]; [box("fu", (0, y, -3.14), (44, .06, .02), "xgr", None, bevel=0) for y in range(-10, 22, 3)]
    # 받침 상자: 두꺼운 틀 + 모서리 볼트 + 앞면 계기
    for a, b, c_, d_ in ((0, -3.55, 11.4, .5), (0, 3.55, 11.4, .5)): box("fr", (a, b, -.28), (c_, d_, .80), "xgr", None, bevel=.07)
    for s in (-1, 1): box("fs", (s * 5.45, 0, -.28), (.5, 6.7, .80), "xgr", None, bevel=.07); [cyl("bt", (s * 5.45, y, .13), .10, .06, "steel", "Z", None, 8) for y in (-3.4, -1.1, 1.1, 3.4)]; [box("lg", (s * 5.0, y, -1.95), (.55, .55, 2.6), "seam", None, bevel=.05) for y in (-3.1, 3.1)]
    box("bs", (0, 0, -1.55), (10.6, 6.9, .7), "seam", None, bevel=.05); [box("ap", (x, -3.62, -1.55), (2.3, .10, .55), "xgr", None, bevel=.03) for x in (-3.9, -1.3, 1.3, 3.9)]
    for x in (-4.6, -3.9, -3.2): cyl("kn", (x, -3.72, -1.55), .17, .14, "steel", "Y", None, 12)
    [box("lp", (3.3 + .4 * q, -3.70, -1.55), (.22, .08, .22), ("lampo", "grass", "boxr", "lampo")[q], None, bevel=0) for q in range(4)]; [rod("ti", (x, -3.30, .125), (x, -3.30 + (.0 if x else .0) - .42, .125), .03 if x % 2 else .05, "lampo" if x == 0 else "steel", None, verts=4) for x in range(-5, 6)]
    # 뒷벽: 장비 선반·전선·화면
    box("wl", (0, 13, 5), (60, .4, 18), "wallm", None, bevel=0)
    for q in range(9):
        x = -14 + q * 3.5; box("rk", (x, 11.6, 1.6), (2.9, 2.0, 9.6), "seam", None, bevel=.05)
        for j in range(7): z = -2.2 + j * 1.25; box("ru", (x, 10.56, z), (2.5, .10, 1.05), "xgr" if (q + j) % 3 else "steel", None, bevel=.02); [box("rl", (x - .9 + .3 * w, 10.48, z + .2), (.14, .05, .14), ("lampo", "grass", "boxr")[(q * 3 + j * 5 + w) % 3], None, bevel=0) for w in range(2 + (q * j) % 3)]; box("rs", (x + .55, 10.48, z), (.8, .05, .5), "rub", None, bevel=0)
    for q in range(4): tube("cb", [(-13 + q * 7, 10.4, 6.4), (-11.5 + q * 7, 10.2, 5.6 - .3 * q), (-9.5 + q * 7, 10.4, 6.4)], .09, "rub")
    mini = fighter(); mini.scale = (.155,) * 3; n1, n2 = 420, 270; xs, ys = np.linspace(-5.2, 5.2, n1), np.linspace(-3.3, 3.3, n2); X, Y = np.meshgrid(xs, ys, indexing="ij"); ii = np.arange(n1 * n2).reshape(n1, n2); F_ = np.stack([ii[:-1, :-1], ii[1:, :-1], ii[1:, 1:], ii[:-1, 1:]], -1).reshape(-1, 4).tolist(); st = [None]
    def an(i):
        if i < 15: sink, sx, amp = ease(i / 14), 3.3, 2.15
        else: u = (i - 15) / 23; sink, sx = 1.0, 3.3 * (1 - u); amp = 2.15 * float(np.clip((sx - .95) / .55, 0, 1))
        Z, rg, d = sigh(X, Y, sink, sx, amp); me = bpy.data.meshes.new("sf"); me.from_pydata(np.stack([X, Y, Z], -1).reshape(-1, 3).tolist(), [], F_); [me.materials.append(TK3._mat(c)) for c in ("navy", "dirt", "rock", "expl", "seam", "teal", "brick", "secb", "lampo")]
        x_, y_, z_, d2 = X[:-1, :-1], Y[:-1, :-1], Z[:-1, :-1], d[:-1, :-1]; k = np.where((np.abs(x_ % 1.04 - .03) < .045) | (np.abs(y_ % .94 - .03) < .045), 5, 0); mm = z_ + (S.noise2(x_ * 2 + 9, y_ * 2 + 9, 12) - .5) * .8
        rock_ = (np.abs(x_) < 1.5) & (z_ > .34); k = np.where(rock_, np.where(mm > 2.5, 2, np.where(mm > 1.2, 1, 6)), k); k = np.where((np.abs(x_) < 1.17) & (z_ < -.02), 4, k); k = np.where((d2 < 1.6) & (amp > .12) & (z_ > .15), np.where(mm - .4 * nq(x_, y_) > .62 * amp, 8, np.where(mm > .30 * amp, 3, 7)), k)
        me.polygons.foreach_set("material_index", k.reshape(-1).astype(np.int32)); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); o = bpy.data.objects.new("sf", me); bpy.context.collection.objects.link(o)
        if st[0]: bpy.data.objects.remove(st[0], do_unlink=True)
        st[0] = o; top = V((sx, -.6, max(.1, amp) + .95)) if sx > .8 else V((sx, -.6, .95 - 1.55 * float(np.clip((.8 - sx) / .8, 0, 1)))); mini.location = top; mini.rotation_euler = (R(8), R(-4), R(-90 + 90 * (1 - sx / 3.3) - 25 * (sx / 3.3))); bpy.context.view_layer.update()
        return dict(a=dict(jet=top, zero=V((0, -3.55, .15)), sl=V((-1.18, -3.3, .1)), sr=V((1.18, -3.3, .1)), rid=V((0, -.4, 3.0)), l=V((-5.0, -3.7, .15)), r=V((5.0, -3.7, .15)), sb=V((0, -1.6, -.9))))
    return dict(cam=((4.9, -13.6, 9.6), (.25, 0, .35), 33), a={}, n=39, anim=an, sun=(.9, -.55, .9), amb=.30)

# ---------------- 지상 레이더(올려다봄) ----------------
def s_up():
    n = 260; xs, ys = np.linspace(-60, 60, n), np.linspace(-19, 130, n); X, Y = np.meshgrid(xs, ys, indexing="ij"); N = S.noise2; Z = (N(X * .09 + 40, Y * .09 + 40, 3) - .5) * 3 + (N(X * .5 + 40, Y * .5 + 40, 5) - .5) * .9 + (N(X * 1.7 + 40, Y * 1.7 + 40, 6) - .5) * .28 + np.clip((Y - 24) / 60, 0, 1) * (N(X * .06 + 40, Y * .06 + 40, 9)) * 26; Z *= np.clip(np.hypot(X - 0, Y) / 9, .05, 1); i_ = np.arange(n * n).reshape(n, n)
    me = bpy.data.meshes.new("gd"); me.from_pydata(np.stack([X, Y, Z], -1).reshape(-1, 3).tolist(), [], np.stack([i_[:-1, :-1], i_[1:, :-1], i_[1:, 1:], i_[:-1, 1:]], -1).reshape(-1, 4).tolist()); [me.materials.append(TK3._mat(c)) for c in ("grass", "soil", "brick")]; q = (N(X * .2 + 40, Y * .2 + 40, 12) + (N(X * 1.6 + 40, Y * 1.6 + 40, 14) - .5) * .3)[:-1, :-1]; me.polygons.foreach_set("material_index", np.where(q > .62, 1, np.where(q > .40, 2, 0)).reshape(-1).astype(np.int32)); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); o = bpy.data.objects.new("gd", me); bpy.context.collection.objects.link(o)
    box("pd", (0, 0, .15), (7.4, 6.4, .5), "conc", None, bevel=.05); [cyl("pb", (x, y, .46), .16, .14, "steel", "Z", None, 8) for x in (-3.1, 3.1) for y in (-2.6, 2.6)]; cyl("bs", (0, 0, 1.2), 1.7, 1.8, "k2", "Z", None, 24, 1.35); torus("br", (0, 0, 2.12), 1.36, .10, "steel"); [box("bd", (1.55 * math.cos(R(a)), 1.55 * math.sin(R(a)), 1.2), (.10, .5, .9), "xgr", None, (0, 0, R(a)), 0) for a in range(-150, 210, 60)]
    box("cb", (4.9, -1.0, 1.35), (2.6, 2.4, 2.2), "k2", None, bevel=.06); box("cd", (4.6, -2.22, 1.25), (.9, .06, 1.7), "xgr", None, bevel=0); [box("cv", (5.5, -2.22, 1.0 + .22 * j), (.6, .06, .09), "rub", None, bevel=0) for j in range(5)]; box("ct", (4.9, -1.0, 2.52), (2.8, 2.6, .14), "seam", None, bevel=.02); tube("cw", [(3.6, -1.3, .5), (2.6, -1.9, .42), (1.5, -1.4, .6)], .08, "rub"); cyl("lm", (5.7, -1.7, 2.85), .16, .5, "boxr", "Z", None, 10)
    rn = random.Random(5)
    tf = []
    for q in range(5):
        with LB.Proto(True) as z:
            for j in range(9): a = rn.uniform(0, 6.28); t = V((rn.uniform(-.3, .3), rn.uniform(-.2, .2), 0)); rod("g", t, t + V((.28 * math.cos(a), .2 * math.sin(a), rn.uniform(.45, 1.0))), .045, "grass" if j % 3 else "brick", None, .006, 4)
        tf.append(z)
    for k in range(420):
        x, y = rn.uniform(-22, 22), rn.uniform(-14, 34)
        if (abs(x) > 4.4 or y < -3.6 or y > 4) and not (3 < x < 7 and -3 < y < 1): tf[k % 5].at((x, y, float(Z[min(n - 1, int((x + 60) / 120 * n)), min(n - 1, int((y + 19) / 149 * n))]) - .1), rn.uniform(0, 6), rn.uniform(.5, 1.0))
    for k in range(12): x = rn.choice((-1, 1)) * rn.uniform(6.5, 15); S.rock(x, rn.uniform(-9, 10), rn.uniform(.15, .55), 70 + k, .1)
    H_ = empty("hd", (0, 0, 2.2)); cyl("yk", (0, 0, .25), .95, .5, "xgr", "Z", H_, 20); [box("ya", (0, s * 1.05, 1.25), (.75, .26, 2.2), "k2", H_, bevel=.05) for s in (-1, 1)]; [cyl("yc", (0, s * 1.22, 2.15), .34, .14, "steel", "Y", H_, 14) for s in (-1, 1)]
    T_ = empty("tl", (0, 0, 2.15)); T_.parent = H_; pr = [(.02 + .30 * (q / 9) ** 2 * 4.2, 3.35 * q / 9) for q in range(1, 10)]; lathe("ds", pr + [(x - .10, y) for x, y in pr[::-1]], "xwh", T_, 40, caps=False); torus("rm", (pr[-1][0] - .04, 0, 0), 3.36, .09, "xgr", T_, (0, R(90), 0)); cyl("hb", (-.35, 0, 0), .75, .8, "xgr", "X", T_, 20); box("bk", (-1.0, 0, 0), (.9, 1.0, 1.0), "k2", T_, bevel=.05)
    for a in range(0, 360, 30): c_, s_ = math.cos(R(a)), math.sin(R(a)); rod("rb", (-.4, .6 * c_, .6 * s_), (pr[-1][0] - .16, 3.25 * c_, 3.25 * s_), .055, "xgr", T_, verts=6)
    for q in (4, 7): torus("rr", (pr[q - 1][0] + .02, 0, 0), pr[q - 1][1], .025, "steel", T_, (0, R(90), 0))
    for a in (45, 135, 225, 315): rod("fa", (pr[-1][0], 3.2 * math.cos(R(a)), 3.2 * math.sin(R(a))), (3.0, 0, 0), .05, "steel", T_, verts=6)
    cyl("fd", (3.0, 0, 0), .26, .55, "boxr", "X", T_, 14)
    def an(i): u = i / 15; H_.rotation_euler[2] = R(62 - 16 * u); T_.rotation_euler[1] = R(-40 - 3 * math.sin(u * 3.14)); bpy.context.view_layer.update(); return dict(a=dict(feed=T_.matrix_world @ V((3.2, 0, 0)), top=T_.matrix_world @ V((0, 0, 3.3))))
    cam = ((-4.6, -17.0, 2.6), (1.2, 0, 6.6), 25); return dict(cam=cam, a=dict(hz=HZ(cam)), n=16, anim=an, sun=SN, amb=.26)
NAVY = ("navy", "xbl", "boxr")
SHOTS = dict(hj=jetshot(HC, 55, hkey), ht=flyland(HT, lambda i: (VT * (i - 54), 0), 104, (-1050, 620, -215, 900, 1150, 600), trees=5200, ys=-215 + 1115 * np.linspace(0, 1, 600) ** 1.7),
    tj=jetshot(TC, 31, tkey), tw=jetshot(TC, 25, wkey), ek=jetshot(TC, 12, wob(0, 4, -90), NAVY), e2=jetshot(TC, 12, wob(0, 2, 180), NAVY), tt=flyland(TT, lambda i, P=tpath(): P[i], 139, (-300, 260, -240, 170, 760, 560), trees=2600),
    lt=flyland(LT, lambda i: (2.4 * i, 0), 54, (-620, 760, -235, 900, 1050, 600), trees=5000, ys=-235 + 1135 * np.linspace(0, 1, 600) ** 1.7),
    lj=jetshot(((9.0, -30, 7.0), (0, 0, 0), 27), 12, wob(16, 15, -16), NAVY), ls=jetshot(((9.0, -28, 16.0), (0, 0, 0), 26), 12, wob(-14, -2, 168)), uj=jetshot(((7, -21, -19), (0, 0, 0), 25), 12, wob(-12, -4, 14), amb=.42), sg=s_sig, up=s_up)
if __name__ == "__main__": main(SHOTS)
