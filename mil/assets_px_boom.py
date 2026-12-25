"""MD98 소닉붐 3D(모두 공개 사진 수준 개략): 노을 하늘의 초음속기·벨 X-1·X-59(긴 코), 위에서 비스듬히 본 들판 마을(3D 지형), 마당에서 놀라는 사람, 차 문 닫기.
샷: jet(12장 흔들림) x1(12) x59(12) x59n(코 확대) mini(작은 기체) land(마을 지형) yard(사람 16장) door(차 문 16장)
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_boom.py 샷 out/MD98/px3 [장번호]"""
from assets_px_tank3 import *
import assets_px_tank3 as TK3
def ax(P, nm, c, par, seg=26, sy=1.0, sz=1.0):
    """X축 몸통: P[(x, 반지름, z중심)]"""
    n = seg; v = [(x, r * sy * math.cos(6.28318 * j / n), z + r * sz * math.sin(6.28318 * j / n)) for x, r, z in P for j in range(n)]; return link(nm, v, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(P) - 1) for j in range(n)] + [tuple(range(n))[::-1], tuple(range((len(P) - 1) * n, len(P) * n))], c, par=par, smooth="side")
def wing(nm, P, th, c, par, dz=0.0):
    """평면 다각형 [(x,y,z)]을 두께 th로(가장자리 얇게)"""
    n = len(P); cx = sum(p[0] for p in P) / n; cy = sum(p[1] for p in P) / n; v = [(x, y, z) for x, y, z in P] + [(cx + (x - cx) * .86, cy + (y - cy) * .86, z + s * th / 2) for s in (1, -1) for x, y, z in P]; return link(nm, v, [tuple(range(n, 2 * n)), tuple(range(2 * n, 3 * n))[::-1]] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)] + [((i + 1) % n, i, i + 2 * n, (i + 1) % n + 2 * n) for i in range(n)], c, par=par)
def vfin(nm, P, y, th, c, par, cant=0.0):
    """세운 날개 [(x,z)]"""
    e = empty(nm, (0, y, 0)); e.parent = par; e.rotation_euler[0] = R(cant); prof(nm, P, 0, th, c, e); return e
def ringline(par, x, r, z, c="rub", sy=1.0, sz=1.0): torus("rl", (x, 0, z), r * 1.004, .018, c, par, (0, R(90), 0), (sz, sy, 1))

def jetb():
    """쌍발 초음속기(특정 기종 아님)"""
    r = empty("jt", (0, 0, 0)); ax([(9.6, .02, .0), (9.0, .16, .0), (7.6, .46, .02), (5.6, .78, .08), (3.0, .98, .06), (0, 1.02, 0), (-5, 1.02, 0), (-7.0, .9, 0)], "fus", "xgr", r, sy=1.1); ax([(9.62, .02, 0), (9.0, .165, 0), (7.9, .40, .015)], "nos", "rub", r, sy=1.1); rod("pit", (9.5, 0, 0), (10.7, 0, 0), .035, "steel", r)
    ball("can", (4.7, 0, .74), 1.0, "glass", r, (1.75, .50, .56), seg=24); [torus("cf", (x, 0, .70), .50 - .04 * abs(i - 1), .035, "rub", r, (0, R(90), 0)) for i, x in enumerate((3.7, 4.9, 5.9))]; ax([(3.6, .52, .72), (1.0, .50, .70), (-3.5, .30, .62), (-6, .1, .5)], "spn", "xgr", r)
    for s in (-1, 1):
        box("ink", (1.1, s * 1.32, -.08), (4.6, 1.0, 1.30), "xgr", r, bevel=.12); box("inh", (3.42, s * 1.32, -.08), (.06, .82, 1.06), "rub", r, bevel=0); link("inl", [(3.4, s * .8, .58), (3.4, s * 1.84, .58), (4.4, s * .86, .58), (3.4, s * .8, -.74), (3.4, s * 1.84, -.74)], [(0, 1, 2), (1, 4, 2)], "xgr", par=r)
        lathe("eng", [(-1.0, .70), (-6.6, .72), (-7.6, .60), (-8.2, .50)], "xgr", (e := empty("en", (0, s * .86, -.05))), 20); e.parent = r; lathe("noz", [(-7.55, .62), (-8.7, .48)], "rub", e, 20); cyl("hot", (-8.71, 0, 0), .40, .02, "hot", "X", e, 18); [ringline(e, x, .73, 0) for x in (-2.6, -4.2, -5.8)]
        wing("wg", [(3.0, s * 1.4, .05), (-4.6, s * 1.4, .05), (-5.0, s * 6.6, -.02), (-3.4, s * 6.8, -.02)], .26, "xgr", r); [rod("wl", (a, s * b, .15), (c_, s * d_, .08), .022, "rub", r, verts=5) for a, b, c_, d_ in ((-3.2, 1.6, -3.9, 6.5), (.4, 2.0, -2.8, 5.8), (-1.4, 1.6, -4.0, 4.0))]; rod("rl", (-1.6, s * 6.75, -.02), (-5.6, s * 6.75, -.02), .07, "xwh", r)
        wing("tl", [(-5.6, s * 1.4, -.05), (-8.4, s * 1.4, -.05), (-9.6, s * 4.2, -.10), (-8.6, s * 4.2, -.10)], .16, "xgr", r); vfin("vt", [(-4.4, .5), (-7.6, .5), (-8.9, 3.5), (-7.6, 3.5)], s * 1.1, .14, "xgr", r, s * -12); vfin("vtt", [(-7.35, 3.0), (-8.7, 3.0), (-8.9, 3.5), (-7.6, 3.5)], s * 1.1, .16, "xor", r, s * -12); ball("nl", (-3.5, s * 6.8, 0), .10, "boxr" if s > 0 else "lampo", r)
    [ringline(r, x, q, .04, sy=1.1) for x, q in ((6.9, .60), (2.4, 1.0))]; [box("pn", (x, 0, 1.18 - .06 * i), (.5, .34, .04), "rub", r, bevel=0) for i, x in enumerate((.6, -.8, -2.2))]; return r
def x1():
    """벨 X-1(1947): 주황색 총알 몸통·곧은 얇은 날개·4구 로켓"""
    r = empty("x1", (0, 0, 0)); B = [(5.0, .02), (4.6, .16), (3.9, .36), (3.0, .56), (2.0, .68), (.6, .73), (-1.2, .70), (-3.0, .56), (-4.4, .38), (-4.7, .34)]; ax([(x, q, 0) for x, q in B], "fus", "xor", r); rod("pit", (4.9, 0, 0), (6.1, 0, 0), .035, "xwh", r); f = lambda x: float(np.interp(-x, [-b[0] for b in B], [b[1] for b in B]))
    for s in (-1, 1):
        for i in range(3): x = 3.35 - i * .44; q = f(x - .1); box("win", (x - .1, s * q * .72, q * .72), (.36, .05, .30), "rub", r, (s * R(-44), R(6), 0), 0); box("wif", (x - .1, s * q * .70, q * .70), (.42, .05, .36), "steel", r, (s * R(-44), R(6), 0), 0)
        wing("wg", [(.95, s * .6, -.05), (-.75, s * .6, -.05), (-.45, s * 4.25, -.02), (.42, s * 4.25, -.02)], .17, "xor", r); rod("al", (-.35, s * 2.2, .06), (-.20, s * 4.1, .05), .022, "rub", r, verts=5); wing("tl", [(-3.35, s * .1, .95), (-4.25, s * .1, .95), (-4.12, s * 1.75, .95), (-3.6, s * 1.75, .95)], .10, "xor", r)
        rod("con", (2.0, s * .42, .60), (-3.4, s * .30, .46), .05, "xor", r); [box("dr", (1.0 - i * 1.3, s * f(1.0 - i * 1.3), -.05), (.5, .03, .4), "xwh" if i == 0 else "xor", r, bevel=0) for i in range(2)]; box("door", (2.25, -.665, -.02), (.72, .04, .60), "xgr", r, bevel=.01) if s < 0 else None
    prof("vt", [(-2.5, .5), (-4.55, .30), (-4.75, 2.15), (-4.05, 2.15)], 0, .11, "xor", r); prof("rd", [(-4.28, .5), (-4.57, .5), (-4.72, 2.1), (-4.44, 2.1)], 0, .13, "xgr", r)
    for y, z in ((-.13, -.13), (.13, -.13), (-.13, .13), (.13, .13)): cyl("nz", (-4.80, y, z), .10, .22, "steel", "X", r, 14); cyl("nh", (-4.92, y, z), .075, .02, "hot", "X", r, 12)
    [ringline(r, x, f(x), 0) for x in (3.9, 1.6, .2, -1.4, -3.0)]; return r
def x59():
    """X-59: 기체 길이의 3분의 1이 넘는 뾰족한 코, 앞창 없는 조종석, 등 위 엔진, 작은 앞날개·삼각날개"""
    r = empty("x59", (0, 0, 0)); B = [(15.0, .02, -.06), (13.5, .13, -.05), (11.0, .27, -.03), (8.0, .42, 0), (5.0, .60, .04), (2.0, .82, .08), (-2.0, 1.0, .10), (-7.0, 1.0, .10), (-11.5, .82, .08), (-13.4, .60, .06)]; ax(B, "fus", "xwh", r, sy=1.18, sz=.86); ax([(15.02, .02, -.06), (13.5, .135, -.05), (12.6, .19, -.045)], "nos", "xgr", r, sy=1.18, sz=.88)
    ball("cp", (1.6, 0, .70), 1.0, "xwh", r, (2.8, .52, .55), seg=26)
    for s in (-1, 1): box("cw", (2.35, s * .47, .86), (1.35, .06, .34), "rub", r, (s * R(-22), 0, s * R(-4)), 0); box("cwf", (2.35, s * .455, .86), (1.5, .06, .46), "xbl", r, (s * R(-22), 0, s * R(-4)), 0)
    ax([(-2.8, .30, 1.10), (-3.6, .66, 1.22), (-6.5, .80, 1.22), (-10.5, .78, 1.16), (-12.9, .62, 1.10)], "eng", "xwh", r, sy=1.05); cyl("ein", (-2.95, 0, 1.12), .36, .10, "rub", "X", r, 18); lathe("noz", [(0, .62), (-1.0, .50)], "rub", (e := empty("nz", (-12.8, 0, 1.10))), 20); e.parent = r; cyl("nh", (-1.01, 0, 0), .42, .02, "hot", "X", e, 18)
    for s in (-1, 1):
        wing("wg", [(-1.0, s * .9, -.10), (-6.5, s * 2.3, -.08), (-10.6, s * 4.5, -.04), (-12.2, s * 4.5, -.04), (-12.6, s * .8, -.10)], .24, "xwh", r); [rod("wl", (a, s * b, .06), (c_, s * d_, .03), .024, "xgr", r, verts=5) for a, b, c_, d_ in ((-11.6, 1.1, -11.4, 4.3), (-3.6, 1.2, -9.4, 3.6), (-8.0, 1.2, -8.6, 2.8))]
        wing("cn", [(4.9, s * .58, .06), (3.6, s * .66, .06), (3.0, s * 1.75, .06), (3.6, s * 1.75, .06)], .09, "xbl", r); wing("st", [(-11.6, s * .7, .20), (-13.6, s * .7, .20), (-14.4, s * 2.5, .20), (-13.6, s * 2.5, .20)], .12, "xbl", r); ball("nl", (-11.2, s * 4.5, 0), .10, "boxr" if s > 0 else "lampo", r)
        rod("sl", (12.0, s * .27, -.05), (-12.8, s * .80, -.02), .022, "xgr", r, verts=5); box("bl", (-3.5, s * 1.17, .02), (7.0, .03, .24), "xbl", r, bevel=0)
    prof("vt", [(-8.6, 1.7), (-12.6, 1.7), (-13.9, 4.4), (-12.6, 4.4)], 0, .16, "xbl", r); wing("tt", [(-12.4, -.95, 4.42), (-12.4, .95, 4.42), (-14.0, .95, 4.42), (-14.0, -.95, 4.42)], .10, "xwh", r); [torus("rl", (x, 0, z), 1.0, .014, "xgr", r, (0, R(90), 0), (q * .87, q * 1.19, 1)) for x, q, z in ((11.0, .27, -.03), (8.0, .42, 0), (5.2, .59, .04), (-5, 1.0, .10), (-9.5, .90, .09))]; return r
def fly(mk, cam, base, keys, roll=5.0):
    def f():
        r = mk()
        def an(i): w = 6.2832 * i / 12; r.rotation_euler = (R(base[0] + roll * math.sin(w)), R(base[1] + 1.6 * math.cos(w)), R(base[2])); r.location.z = .16 * math.sin(w + 1); bpy.context.view_layer.update(); return dict(a={k: r.matrix_world @ V(v) for k, v in keys.items()})
        return dict(cam=cam, a={}, n=12, anim=an, amb=.24)
    return f
JK = dict(nose=(9.7, 0, 0), tail=(-8.7, 0, -.05), e0=(-8.75, -.86, -.05), e1=(-8.75, .86, -.05), c=(0, 0, 0), wt=(-4, -6.7, 0)); XK = dict(nose=(5.0, 0, 0), tail=(-4.95, 0, 0), c=(0, 0, 0), wt=(0, -4.2, 0)); QK = dict(nose=(15, 0, -.06), tail=(-13.8, 0, 1.1), c=(0, 0, .3), cp=(2.3, -.5, .9), eng=(-7, -.6, 1.7), nm=(9.5, 0, .2), wt=(-11.5, -4.5, 0))
def s_mini():
    """마을 위를 지나가는 작은 기체(위에서 봄)"""
    r = jetb(); r.rotation_euler = (R(-6), 0, R(-8)); bpy.context.view_layer.update(); return dict(cam=((4, -34, 30), (0, 0, 0), 11), a=dict(c=V((0, 0, 0)), nose=r.matrix_world @ V((9.7, 0, 0)), tail=r.matrix_world @ V((-8.7, 0, 0))), amb=.24)

# ---------------- 비스듬히 내려다본 들판 마을 ----------------
from assets_px_field import pn
def lh(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); far = np.clip((y - 150) / 190, 0, 1); q = S.noise2(x * .012 + 9, y * .012 + 9, 3) * .6 + S.noise2(x * .03 + 5, y * .03 + 5, 4) * .3 + S.noise2(x * .09 + 5, y * .09 + 5, 6) * .1; side = np.clip((np.abs(x + 10) - 95) / 90, 0, 1); k = np.maximum(far, side * .8) ** 1.3; return k * q * 95 + (1 - k) * (q - .5) * .8
def rv(x): return 34 + 16 * np.sin(np.asarray(x) * .022 + .6)
LCAM = ((-8, -128, 92), (0, 42, 8), 27)
def house(rn, big=False):
    """시골집: 벽·박공지붕·창·문·굴뚝"""
    w, d, h = rn.uniform(7, 10), rn.uniform(6, 7.5), rn.uniform(3, 3.8); c = rn.choice(("cream", "xwh", "bag", "conc")); rc = rn.choice(("roofr", "roofb", "roofr", "leo")); box("w", (0, 0, h / 2), (w, d, h), c, None, bevel=0)
    link("rf", [(-w / 2 - .6, -d / 2 - .7, h), (w / 2 + .6, -d / 2 - .7, h), (w / 2 + .6, d / 2 + .7, h), (-w / 2 - .6, d / 2 + .7, h), (-w / 2 - .6, 0, h + 2.3), (w / 2 + .6, 0, h + 2.3)], [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)], rc)
    for i in range(3): box("wn", (-w / 3 + i * w / 3, -d / 2 - .06, h * .55), (1.3, .12, 1.3 if i != 1 else 2.2), "lampo" if i != 1 else "wood", None, bevel=0)
    box("ch", (w * .28, d * .15, h + 2.0), (.8, .8, 1.8), "rust", None, bevel=0); box("sh", (w / 2 + 1.8, .8, 1.1), (2.6, 3, 2.2), "wallm", None, bevel=0)
def s_land():
    n1, n2 = 520, 520; X, Y = np.meshgrid(np.linspace(-230, 230, n1), np.linspace(-1, 1, n2), indexing="ij"); Y = np.where(Y < 0, 40 + Y * 170, 40 + Y ** 1.5 * 620); Z = lh(X, Y); r_ = np.abs(Y - rv(X)); Z = np.where(r_ < 9, np.minimum(Z, -1.4 * np.clip(1 - r_ / 9, 0, 1) ** .5), Z); i = np.arange(n1 * n2).reshape(n1, n2); me = bpy.data.meshes.new("ld"); me.from_pydata(np.stack([X, Y, Z], -1).reshape(-1, 3).tolist(), [], np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4).tolist())
    C = ("rice", "rice2", "dirt", "grass", "road"); [me.materials.append(TK3._mat(c)) for c in C]; xm, ym = X[:-1, :-1], Y[:-1, :-1]; u, v = xm * .94 + ym * .34, ym * .94 - xm * .34; a, b = np.floor(u / 19), np.floor(v / 13); h = (np.sin(a * 12.9 + b * 78.2) * 43758.5) % 1; k = np.where(h < .42, 0, np.where(h < .80, 1, 2)); edge = (u / 19 % 1 < .055) | (v / 13 % 1 < .08); k = np.where((h < .34) & (v / 2.6 % 1 < .42), 1, k); k = np.where((h > .86) & (u / 3.0 % 1 < .4), 3, k); k = np.where(edge, 3, k); k = np.where((Z[:-1, :-1] > 3) | (np.abs(ym - rv(xm)) < 13), 3, k); rd = (np.abs(ym - 4 - 6 * np.sin(xm * .03)) < 2.1) | ((np.abs(xm + 22 + 4 * np.sin(ym * .05)) < 1.9) & (ym < 130)); k = np.where(rd & (Z[:-1, :-1] < 4), 4, k); me.polygons.foreach_set("material_index", k.reshape(-1).tolist()); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); bpy.context.collection.objects.link(bpy.data.objects.new("ld", me))
    link("wt", [(-240, -20, -.35), (240, -20, -.35), (240, 100, -.35), (-240, 100, -.35)], [(0, 1, 2, 3)], "wat"); box("brg", (-22, 28, .35), (4.6, 24, .5), "conc", None, bevel=0); [box("br", (-22 + s * 2.2, 28, 1.0), (.3, 24, .9), "xwh", None, bevel=0) for s in (-1, 1)]
    rn = random.Random(8); hs = []
    for q in range(6):
        with LB.Proto(True) as z: house(random.Random(q))
        hs.append(z)
    tr = []
    for q in range(3):
        with LB.Proto(True) as z: cyl("t", (0, 0, 1.0), .35, 2.2, "wood", "Z", None, 6); [cyl("c", (0, 0, 2.6 + 1.9 * j), 2.5 - .62 * j, 3.0, "grass", "Z", None, 8, .15) for j in range(3 + (q == 1))] if q < 2 else [ball("b", (dx, dy, 3.8 + dz), 1.9, "k2", None, (1, 1, .85), seg=8) for dx, dy, dz in ((0, 0, 0), (1.3, .4, -.6), (-1.1, .6, -.5), (.2, -.9, .7))]
        tr.append(z)
    pts = [(-52, 12), (-38, 13), (-10, 14), (4, 14), (18, 11), (32, 8), (48, 4), (-60, -8), (-44, -9), (-8, -8), (8, -8), (24, -12), (40, -15), (-36, -26), (-6, -28), (-8, 62), (-36, 64), (-50, 74), (6, 70), (20, 66), (-36, 86), (-8, 84), (8, 92), (62, -8), (-76, 6), (-10, 104), (-34, 104)]
    for j, (x, y) in enumerate(pts): hs[j % 6].at((x, y, 0), rn.uniform(-.25, .25) + (math.pi if rn.random() < .2 else 0), rn.uniform(.95, 1.15))
    box("sc", (56, 78, 5), (30, 9, 10), "cream", None, bevel=0); box("sr", (56, 78, 10.3), (31, 10, .7), "roofb", None, bevel=0); [box("sw", (44 + 4 * a_, 73.4, 3 + 3.4 * b_), (2.6, .2, 1.7), "glass", None, bevel=0) for a_ in range(7) for b_ in range(3)]
    cnt = 0
    for _ in range(4000):
        x, y = rn.uniform(-190, 190), rn.uniform(-95, 330); z = float(lh(x, y)); near = min(math.hypot(x - a_, y - b_) for a_, b_ in pts)
        if near < 8.5 or abs(y - float(rv(x))) < 10 or abs(x + 22) < 5 or abs(y - 4 - 6 * math.sin(x * .03)) < 4 or (40 < x < 73 and 68 < y < 86): continue
        if z > 5 or near < 15 and rn.random() < .5 or abs(y - float(rv(x))) < 14 and rn.random() < .5 or rn.random() < .03: tr[rn.randrange(3)].at((x, y, z - .3), rn.uniform(0, 6), rn.uniform(.8, 1.4)); cnt += 1
        if cnt > 850: break
    G = {f"g{i}_{j}": V((-60 + 40 * i, -60 + 50 * j, 0)) for i in range(4) for j in range(4)}; return shot(LCAM, G, sun=(1.0, -.45, .62), amb=.30)

# ---------------- 마당: 하늘을 보다 '쾅쾅'에 움찔 ----------------
def soil():
    """마당 흙: 잔굴곡 + 풀 얼룩·젖은 흙 얼룩"""
    n1, n2 = 420, 420; X, Y = np.meshgrid(np.linspace(-9, 9, n1), np.linspace(0, 1, n2) ** 1.6 * 28 - 10.2, indexing="ij"); nz = lambda f, s: S.noise2(X * f + 31, Y * f + 31, s); near = np.clip((-.9 - Y) / 1.4, 0, 1) + .35; Z = ((nz(.9, 2) - .5) * .16 + (nz(3.1, 3) - .5) * .07 + (nz(9, 4) - .5) * .022) * near - .02; i = np.arange(n1 * n2).reshape(n1, n2); me = bpy.data.meshes.new("so"); me.from_pydata(np.stack([X, Y, Z], -1).reshape(-1, 3).tolist(), [], np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4).tolist())
    [me.materials.append(TK3._mat(c)) for c in ("dirt", "dirt2", "grass", "rice2")]; a, b = nz(1.3, 7) * .7 + nz(6, 8) * .3, nz(.8, 9) * .65 + nz(5, 10) * .35; k = np.where(a > .60, 1, 0); g = b + np.clip(np.abs(X) - 1.2, 0, 3) * .05; k = np.where(g > .60, 2, k); k = np.where(g > .68, 3, k); me.polygons.foreach_set("material_index", k[:-1, :-1].reshape(-1).tolist()); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); bpy.context.collection.objects.link(bpy.data.objects.new("so", me)); link("gd2", [(-60, 15, -.06), (60, 15, -.06), (60, 90, -.06), (-60, 90, -.06)], [(0, 1, 2, 3)], "grass")
def garden():
    soil(); rn = random.Random(4); tufts_ = []
    for _ in range(220): x, y = rn.uniform(-7, 7), rn.uniform(-4.2, 9); [rod("g", (x + rn.uniform(-.08, .08), y, 0), (x + rn.uniform(-.14, .14), y + rn.uniform(-.05, .05), rn.uniform(.06, .22)), .010, "grass", None, .002, 4) for _ in range(3)] if abs(x) > .6 or y < -1 else None
    for i in range(16): box("pv", (rn.uniform(-.35, .35), -2.6 + i * .55, .02), (rn.uniform(.5, .8), .42, .05), "conc", None, (0, 0, rn.uniform(-.2, .2)), .02)
    e = empty("hs", (-2.7, 6.2, 0)); box("w", (0, 0, 1.5), (6.4, 4, 3.0), "cream", e, bevel=0); box("bs", (0, 0, .2), (6.6, 4.2, .4), "conc", e, bevel=0); link("rf", [(-3.8, -2.7, 2.8), (3.8, -2.7, 2.8), (3.8, 2.7, 2.8), (-3.8, 2.7, 2.8), (-3.8, 0, 4.7), (3.8, 0, 4.7)], [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)], "roofr", par=e)
    for i in range(21): rod("rt", (-3.7 + i * .37, -2.72, 2.86), (-3.7 + i * .37, -.02, 4.74), .055, "roofr", e, verts=6)
    for x in (-1.9, 1.75): box("wf", (x, -2.03, 1.65), (1.5, .10, 1.3), "wood", e, bevel=0); box("wn", (x, -2.07, 1.65), (1.3, .08, 1.1), "lampo", e, bevel=0); [box("wx", (x, -2.12, 1.65), q, "wood", e, bevel=0) for q in ((.06, .06, 1.1), (1.3, .06, .06))]
    box("dr", (0, -2.05, 1.15), (1.0, .10, 2.0), "wood", e, bevel=0); cyl("kn", (.36, -2.13, 1.1), .05, .06, "brass", "Y", e, 10); box("st", (0, -2.4, .15), (1.5, .7, .3), "conc", e, bevel=.02)
    for i in range(-9, 14): box("fp", (i * .52 + .8, 9.4, .55), (.36, .06, 1.1), "xwh", None, bevel=.01)
    box("fr", (2, 9.46, .75), (13, .05, .10), "xwh"); tr = LB.Proto(True)
    for x, y, h in ((3.6, 7.4, 4.6), (5.6, 11, 6.5), (-7.6, 12, 6.8), (1.8, 13, 5.6)): rod("tk", (x, y, 0), (x + .1, y, h * .55), .13, "wood", None, .08, 8); [ball("lf", (x + rn.uniform(-.8, .8), y + rn.uniform(-.4, .4), h * (.62 + .11 * j)), h * .19, "k2" if j % 2 else "grass", None, (1.1, 1, .85), seg=10) for j in range(5)]
    for q in range(3): cyl("jr", (1.35 + q * .55, 4.6 + .1 * q, .32 + .06 * (q % 2)), .24, .62 + .12 * (q % 2), "rust", "Z", None, 16, .19); cyl("jl", (1.35 + q * .55, 4.6 + .1 * q, .68 + .12 * (q % 2)), .22, .06, "wood", "Z", None, 16)
def s_yard():
    garden(); st = [[]]; w = dict(top="blue", bot="denim", hat="hair", cargo=False)
    def an(i):
        clear(st[0]); o = set(bpy.data.objects); u = ease((i - 3) / 4) * (1 - .35 * ease((i - 11) / 5)); j = .02 * math.sin(i * 2.4) * (i > 4); k = pose(pel=(0, j, .92 - .10 * u), hip=(-2 + 10 * u, 0, 0), chest=(-4 + 10 * u, 0, 0), head=(-26 + 30 * u, 0, 12 * (1 - u)), hl=(.05 + .20 * u, .27 + .13 * u, .84 + .80 * u), hr=(.05 + .20 * u, -.27 - .13 * u, .84 + .80 * u), el=(-1 + 1.2 * u, .5 + 1.0 * u, -.2), er=(-1 + 1.2 * u, -.5 - 1.0 * u, -.2), gl=(-.3 * u, -.4 * u, -1 + 1.4 * u), gr=(-.3 * u, .4 * u, -1 + 1.4 * u), fl=(.05 + .08 * u, .12, .09), fr=(-.03 - .10 * u, -.13, .09), grip=.25)
        q = person("mn", k, w, (), T3(.35, 0, 0) @ E(0, 0, -52), res=.012); st[0] = [p for p in bpy.data.objects if p not in o]; return dict(a=dict(head=q["head"], top=q["top"], foot=V((.35, 0, 0)), roof=V((-2.7, 5, 4.4))))
    return shot(((.55, -5.4, 1.35), (.10, 0, 1.62), 26), {}, n=16, anim=an)

# ---------------- 약 6m 밖에서 차 문 닫기 ----------------
def sedan(e):
    """네 문 승용차(개략): 옆모습 덩이 + 창·문 이음새·바퀴. 앞 왼쪽 문이 열려 있음(반환)"""
    P = [(2.2, .42), (2.25, .72), (1.95, .92), (1.05, 1.02), (.45, 1.48), (-.95, 1.50), (-1.65, 1.08), (-2.15, 1.02), (-2.22, .50), (-1.9, .34), (1.95, .34)]; prof("cb", P, .08, 1.62, "boxr", e); prof("cg", [(.86, 1.04), (.38, 1.42), (-.90, 1.43), (-1.45, 1.08)], .08, 1.66, "glass", e); [box("pl", (x, .08, 1.24), (.09, 1.68, .42), "boxr", e, (0, R(a), 0), 0) for x, a in ((-.28, 0), (.66, 38), (-1.18, -40))]; box("rf", (-.28, .08, 1.50), (1.25, 1.5, .05), "boxr", e, bevel=.02)
    for x in (1.38, -1.35):
        for y in (-.70, .86): cyl("wh", (x, y, .34), .34, .22, "rub", "Y", e, 20); cyl("wr", (x, y + (-.09 if y < 0 else .09), .34), .20, .08, "steel", "Y", e, 14); cyl("ar", (x, y * .985, .36), .41, .20, "rub", "Y", e, 20)
    [cyl("hl", (2.20, y, .70), .13, .10, "lampo", "X", e, 12) for y in (-.45, .6)]; box("bm", (2.24, .08, .46), (.10, 1.66, .16), "steel", e, bevel=.02); box("bb", (-2.22, .08, .52), (.10, 1.66, .16), "steel", e, bevel=.02); box("tl", (-2.18, -.55, .84), (.08, .34, .14), "lampo", e, bevel=0); box("in", (.08, -.72, .84), (1.02, .04, .90), "rub", e, bevel=0); box("se", (-.12, -.62, .86), (.46, .20, .62), "wood", e, bevel=.05); [box("dl", (x, -.745, .74), (.02, .03, .60), "rub", e, bevel=0) for x in (-.46, -1.02)]; box("hd", (-.80, -.76, .92), (.18, .05, .05), "steel", e, bevel=0)
    D = empty("door", (.62, -.76, 0)); D.parent = e; prof("dp", [(0, .40), (0, 1.02), (-1.04, 1.02), (-1.04, .40)], 0, .07, "boxr", D); prof("df", [(-.02, 1.0), (-.36, 1.44), (-1.04, 1.44), (-1.04, 1.0)], 0, .05, "boxr", D); prof("dg", [(-.14, 1.04), (-.40, 1.39), (-.98, 1.39), (-.98, 1.04)], 0, .06, "glass", D); box("dh", (-.86, -.05, .90), (.18, .05, .05), "steel", D, bevel=0); box("mr", (-.08, -.12, 1.08), (.12, .18, .13), "rub", D, bevel=.02); box("dt", (-.5, .04, .66), (.8, .03, .30), "xgr", D, bevel=0); return D
def s_door():
    garden(); link("dv", [(-9, -1.6, .012), (9, -1.6, .012), (9, 2.6, .012), (-9, 2.6, .012)], [(0, 1, 2, 3)], "road"); c = empty("car", (-2.55, .55, 0)); D = sedan(c); st = [[]]; q = person("ls", pose(pel=(0, 0, .92), head=(-2, 0, 6), hl=(.16, .24, 1.0), hr=(.20, -.20, 1.42), er=(-.3, -1, -.4), gr=(-.5, .5, .4)), dict(top="teal", bot="denim", hat="hair", cargo=False), (), T3(3.45, -.2, 0) @ E(0, 0, 176), res=.012)
    def an(i): u = ease((i - 3) / 5); D.rotation_euler[2] = R(62 * (1 - u) + (2.5 * math.sin((i - 8) * 2.2) * math.exp(-(i - 8) * .6) if i > 8 else 0)); c.location.z = .012 * math.sin((i - 8) * 2.6) * math.exp(-(i - 8) * .4) if i > 8 else 0; bpy.context.view_layer.update(); return dict(a=dict(door=c.matrix_world @ V((-.4, -.8, .9)), man=V((3.45, -.2, .0)), head=q["top"], car0=V((-2.4, -.9, 0)), m0=V((3.45, -.9, 0))))
    return shot(((.55, -10.6, 2.1), (.45, 0, 1.30), 25), {}, n=16, anim=an)
SHOTS = dict(jet=fly(jetb, ((9.0, -20.0, 6.0), (.3, 0, .4), 20), (13, -3, 0), JK), x1=fly(x1, ((6.4, -11.4, 3.4), (.4, 0, .2), 21), (12, -5, 0), XK), x59=fly(x59, ((11.5, -27.0, 8.4), (.2, 0, .3), 17.5), (13, -3, 0), QK), x59n=fly(x59, ((20.5, -11.5, 4.2), (7.6, 0, .2), 21), (12, -2, 0), QK, 4.0), mini=s_mini, land=s_land, yard=s_yard, door=s_door)
if __name__ == "__main__": main(SHOTS)
