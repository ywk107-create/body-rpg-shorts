"""MD132 국지방공레이더 화풍 v3 3D: 공개 사진 수준으로 단순화한 3축 트럭(2열 운전석·장비함·지지대 4개·비스듬한 사다리꼴 기둥·평판 안테나 상자).
실제 제원·내부 구조·배치 아님. 앞이 +X, 1단위=1m. 사용: MIL_GPU=OPTIX <bpy python> mil/assets_px_lrad.py <샷,…> out/px3_md132"""
from assets_px_lib import *
ANT = (-3.2, 0.0, 6.85)                                                                                     # 안테나 회전 중심

def camo(name, loc, size, par=None, seed=3, cell=.16, bevel=.04):
    """얼룩무늬 상자: 잘게 나눈 육면체의 칸마다 올리브·짙은 녹색·갈색"""
    sx, sy, sz = size; vs, fs = [], []
    def face(o, u, v):
        o, u, v = np.array(o), np.array(u), np.array(v); nu = max(1, int(np.linalg.norm(u) / cell)); nv = max(1, int(np.linalg.norm(v) / cell)); b = len(vs)
        for i in range(nu + 1):
            for j in range(nv + 1): vs.append(tuple(o + u * i / nu + v * j / nv))
        for i in range(nu):
            for j in range(nv): k = b + i * (nv + 1) + j; fs.append((k, k + nv + 1, k + nv + 2, k + 1))
    x, y, z = sx / 2, sy / 2, sz / 2
    face((-x, -y, -z), (sx, 0, 0), (0, 0, sz)); face((x, y, -z), (-sx, 0, 0), (0, 0, sz)); face((-x, y, -z), (0, -sy, 0), (0, 0, sz)); face((x, -y, -z), (0, sy, 0), (0, 0, sz)); face((-x, -y, z), (sx, 0, 0), (0, sy, 0))
    o = mesh(name, vs, fs, m("brick"), par); o.location = loc; o.data.materials.append(m("grass")); o.data.materials.append(m("bag"))
    for p in o.data.polygons:
        c = np.array(p.center) + np.array(loc); a = SC.noise2(c[0] * 1.3 + c[2] * .5 + seed, c[2] * 1.7 + c[1] * 1.1 + 7, seed); b = SC.noise2(c[0] * 1.5 + c[1] + 20, c[2] * 1.9 + 3, seed + 5); p.material_index = 2 if a > .66 else 1 if b > .63 else 0
    return o

def wheel(x, s, root):
    r, y = .66, s * 1.12; torus(f"ty{x}{s}", (x, y, r), r - .17, .17, "dark", root, (R(90), 0, 0), (1, 1, 1)); cyl(f"tc{x}{s}", (x, y, r), r - .22, .36, m("dark"), "Y", root, verts=28)
    cyl(f"rm{x}{s}", (x, s * 1.31, r), .30, .06, m("brick"), "Y", root, verts=20); cyl(f"hb{x}{s}", (x, s * 1.36, r), .12, .08, m("steel"), "Y", root, verts=14)
    for k in range(8): a = R(45 * k); cyl(f"nt{x}{s}{k}", (x + .21 * math.cos(a), s * 1.35, r + .21 * math.sin(a)), .028, .04, m("steel"), "Y", root, verts=6)
    for k in range(22): a = R(360 * k / 22); box(f"tr{x}{s}{k}", (x + (r + .005) * math.cos(a), y, r + (r + .005) * math.sin(a)), (.07, .38, .035), m("dark"), root, rot=(0, -a + R(90), 0), bevel=0)

def antenna(yaw, root=None):
    A = Vector(ANT); e = empty("ant", ANT, root); upd()
    def B(n, o, size, c, bev=0.0): return box(n, tuple(A + Vector(o)), size, m(c), e, bevel=bev)
    def C(n, o, r, d, c, ax, v=8): return cyl(n, tuple(A + Vector(o)), r, d, m(c), ax, e, verts=v)
    B("a_body", (0, 0, 0), (.62, 2.25, 1.40), "brick", .09); B("a_face", (-.33, 0, 0), (.05, 2.10, 1.26), "grass", .02); B("a_back", (.36, 0, -.05), (.14, 1.80, 1.00), "brick", .03)
    for k in range(1, 6): B(f"a_v{k}", (-.362, -1.05 + k * .35, 0), (.012, .022, 1.22), "dark")
    for k in range(1, 4): B(f"a_h{k}", (-.362, 0, -.63 + k * .315), (.012, 2.06, .022), "dark")
    for k in range(6): B(f"a_fin{k}", (.45, -.70 + k * .28, -.05), (.06, .09, .82), "grass", .01)
    for s in (-1, 1):
        for z in (-.55, .55): C(f"a_bo{s}{z}", (0, s * 1.135, z), .045, .05, "steel", "Y"); C(f"a_bp{s}{z}", (-.2, s * 1.135, z), .045, .05, "steel", "Y")
    B("a_cap", (0, 0, .73), (.50, 2.0, .07), "brick", .02); C("a_neck", (0, 0, -.80), .30, .24, "dark", "Z", 20); e.rotation_euler[2] = yaw; upd(); return e

def truck():
    r = empty("tk", (0, 0, 0))
    box("frame", (.2, 0, 1.0), (9.6, 1.15, .28), m("dark"), r, bevel=.02)
    for x in (3.55, -1.95, -3.45):
        for s in (-1, 1):
            wheel(x, s, r); tube(f"fd{x}{s}", [(x + .83 * math.cos(R(a)), s * 1.14, .66 + .83 * math.sin(R(a))) for a in range(25, 160, 15)], .065, "dark", r)
    # 2열 운전석
    camo("cab", (3.45, 0, 2.20), (2.75, 2.46, 1.85), r, seed=3); camo("nose", (4.92, 0, 1.76), (.22, 2.46, .96), r, seed=8); camo("roof", (3.25, 0, 3.19), (2.15, 2.32, .14), r, seed=4)
    box("wsh", (4.855, 0, 2.62), (.05, 2.22, .82), m("glass"), r, bevel=.02); box("wsm", (4.89, 0, 2.62), (.04, .08, .86), m("dark"), r, bevel=0)
    for s in (-1, 1):
        for x, w in ((4.15, .82), (2.85, .70)): box(f"wf{x}{s}", (x, s * 1.232, 2.62), (w + .1, .03, .84), m("dark"), r, bevel=.02); box(f"wg{x}{s}", (x, s * 1.25, 2.62), (w, .02, .74), m("glass"), r, bevel=.02)
        for x in (4.66, 3.52, 3.30, 2.34): box(f"dl{x}{s}", (x, s * 1.236, 1.90), (.028, .02, 1.45), m("dark"), r, bevel=0)
        for x in (3.62, 2.55): box(f"hd{x}{s}", (x, s * 1.26, 2.08), (.22, .05, .06), m("dark"), r, bevel=.01)
        rod(f"mr{s}", (4.75, s * 1.24, 2.95), (5.12, s * 1.52, 2.90), .025, "dark", r); box(f"mrb{s}", (5.13, s * 1.53, 2.62), (.12, .16, .50), m("dark"), r, bevel=.03)
        box(f"step{s}", (4.05, s * 1.20, 1.02), (1.0, .14, .08), m("steel"), r, bevel=.01); box(f"hl{s}", (5.19, s * .80, 1.28), (.05, .38, .20), m("white"), r, bevel=.03); box(f"tl{s}", (5.19, s * 1.10, 1.28), (.05, .14, .14), m("copper"), r, bevel=.01)
    box("bump", (5.08, 0, 1.22), (.24, 2.52, .42), m("dark"), r, bevel=.05)
    for k in range(5): box(f"gr{k}", (5.05, 0, 1.56 + k * .10), (.03, 1.45, .035), m("steel" if k == 2 else "dark"), r, bevel=0)
    # 장비함(뒤)
    camo("shel", (-2.55, 0, 2.28), (3.85, 2.40, 1.95), r, seed=11); camo("gen", (.25, 0, 1.86), (1.55, 2.28, 1.10), r, seed=15)
    for s in (-1, 1):
        for x in (-3.9, -2.55, -1.2): box(f"sp{x}{s}", (x, s * 1.212, 2.30), (1.08, .02, 1.55), m("brick"), r, bevel=.01); box(f"sh{x}{s}", (x + .34, s * 1.24, 2.25), (.07, .05, .26), m("dark"), r, bevel=0); [box(f"sv{x}{s}{k}", (x - .22, s * 1.235, 2.55 + k * .10), (.44, .02, .04), m("dark"), r, bevel=0) for k in range(4)]
        for x in (-4.42, -3.25, -1.85, -.65): [cyl(f"rv{x}{s}{z}", (x, s * 1.22, z), .028, .03, m("steel"), "Y", r, verts=6) for z in (1.45, 2.3, 3.12)]
        rod(f"pipe{s}", (-4.4, s * 1.28, 1.42), (-.6, s * 1.28, 1.42), .035, "steel", r); box(f"tank{s}", (-.35, s * 1.05, 1.02), (1.3, .38, .52), m("dark"), r, bevel=.10)
        for k in range(3): rod(f"ld{s}{k}", (.05 + .0, s * 1.19, .62 + k * .30), (.95, s * 1.19, .62 + k * .30), .025, "steel", r)
    for k in range(6): box(f"rs{k}", (-4.49, -.9 + k * .36, 2.3), (.03, .05, 1.5), m("dark"), r, bevel=0)
    # 윗갑판 난간(그물)
    for y in (-1.14, 1.14):
        for x in np.linspace(-.45, 1.55, 9): rod(f"mv{x:.2f}{y}", (x, y, 2.42), (x, y, 3.62), .016, "steel", r)
        for z in (2.95, 3.30, 3.62): rod(f"mh{z}{y}", (-.45, y, z), (1.55, y, z), .022, "steel", r)
    for x in (-.45, 1.55): rod(f"me{x}", (x, -1.14, 3.62), (x, 1.14, 3.62), .022, "steel", r)
    # 지지대 4개
    for x in (-.62, -4.62):
        for s in (-1, 1): box(f"jk{x}{s}", (x, s * 1.46, 1.92), (.20, .20, 3.15), m("brick"), r, bevel=.02); cyl(f"jr{x}{s}", (x, s * 1.46, .30), .075, .44, m("steel"), "Z", r, verts=10); cyl(f"jp{x}{s}", (x, s * 1.46, .06), .27, .10, m("dark"), "Z", r, verts=14); box(f"ja{x}{s}", (x, s * 1.28, 1.35), (.16, .36, .14), m("dark"), r, bevel=.01)
    # 사다리꼴 기둥 + 유압대
    A0, A1 = (-2.05, .62, 3.22), (-3.12, .34, 5.72)
    for s in (-1, 1):
        rod(f"mA{s}", (A0[0], s * A0[1], A0[2]), (A1[0], s * A1[1], A1[2]), .095, "grass", r); rod(f"mB{s}", (-3.55, s * .66, 3.22), (-3.42, s * .34, 5.5), .08, "grass", r)
        rod(f"hy{s}", (-.75, s * .95, 3.15), (-1.90, s * .80, 3.88), .105, "steel", r); rod(f"hz{s}", (-1.90, s * .80, 3.88), (-2.82, s * .50, 4.72), .065, "steel", r)
        rod(f"br{s}", (-3.55, s * .66, 3.3), (-2.45, s * .52, 4.2), .045, "grass", r); box(f"base{s}", (-2.8, s * .64, 3.30), (1.9, .18, .18), m("dark"), r, bevel=.02)
    for k in range(7):
        u = k / 6; x = A0[0] + (A1[0] - A0[0]) * u; y = A0[1] + (A1[1] - A0[1]) * u; z = A0[2] + (A1[2] - A0[2]) * u; rod(f"rg{k}", (x, -y, z), (x, y, z), .05, "grass", r)
        if k < 6: rod(f"xg{k}", (x, -y if k % 2 else y, z), (A0[0] + (A1[0] - A0[0]) * (k + 1) / 6, y if k % 2 else -y, A0[2] + (A1[2] - A0[2]) * (k + 1) / 6), .026, "steel", r)
    box("head", (-3.2, 0, 5.78), (.62, .84, .20), m("dark"), r, bevel=.03); cyl("ped", (ANT[0], 0, 5.98), .27, .28, m("brick"), "Z", r, verts=20); cyl("ped2", (ANT[0], 0, 6.10), .34, .07, m("steel"), "Z", r, verts=20)
    tube("cab1", [(-3.0, .28, 5.9), (-2.72, .50, 5.45), (-2.6, .62, 4.6), (-2.1, .80, 3.5)], .032, "dark", r); rod("whip", (-4.3, .9, 3.25), (-4.38, .92, 6.0), .020, "dark", r)
    upd(); return r

def tufts_(seed, n, x0, x1, y0, y1, h=.45):
    rn = random.Random(seed); [SC.grass(rn.uniform(x0, x1), rn.uniform(y0, y1), h * rn.uniform(.6, 1.3), seed * 100 + i, 9) for i in range(n)]; [SC.rock(rn.uniform(x0, x1), rn.uniform(y0, y1), rn.uniform(.08, .30), seed * 50 + i) for i in range(n // 2)]

HCAM = ((15.6, -16.0, 2.4), (.15, 0, 3.75), 40)
CCAM = ((5.2, -11.8, 3.2), (-2.6, 0, 7.1), 52)
HZ = lambda cam: Vector((cam[0][0] + (cam[1][0] - cam[0][0]) * 900, cam[0][1] + (cam[1][1] - cam[0][1]) * 900, cam[0][2]))
def s_body(cam):
    truck(); SC.terrain(flat=7, seed=12); tufts_(3, 26, -10, 12, -9.5, -4.5, .5); tufts_(9, 10, -14, -7, -3, 6, .7)
    return dict(cam=cam, a=dict(ant=Vector(ANT), cab=Vector((4.0, -1.2, 3.3)), shel=Vector((-2.5, -1.3, 3.0)), mast=Vector((-2.6, -.5, 4.5)), gnd=Vector((0, -1.5, 0)), hz=HZ(cam)))
def s_ant(i, cam):
    antenna(R(22.5 * i + 8)); return dict(cam=cam, a=dict(ant=Vector(ANT)))

# ---------------- 산 옆모습 ----------------
def land_f(X, Y):
    peak = 9.4 * np.exp(-((X + 1.0 + .5 * np.sin(Y * .21)) / 3.4) ** 2) * np.clip((Y + 7) / 7, 0, 1) * (1 + .16 * np.sin(Y * .4 + 1))
    side = 3.0 * np.exp(-((X + 17) / 5) ** 2) + 2.2 * np.exp(-((X - 19) / 5) ** 2)
    return peak + side + (SC.noise2(X * .45 + 40, Y * .45 + 40, 5) - .5) * 1.5 + (SC.noise2(X * 1.5 + 40, Y * 1.5 + 40, 6) - .5) * .55
def s_valley(with_truck):
    n = 300; xs = np.linspace(-46, 46, n); ys = np.linspace(-40, 62, n); X, Y = np.meshgrid(xs, ys, indexing="ij"); Z = land_f(X, Y); i = np.arange(n * n).reshape(n, n)
    o = mesh("land", np.stack([X, Y, Z], -1).reshape(-1, 3).tolist(), np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4).tolist(), m("grass")); o.data.materials.append(m("bag")); o.data.materials.append(m("rock"))
    zq = Z[:-1, :-1].reshape(-1) + (SC.noise2(X * .9 + 40, Y * .9 + 40, 8)[:-1, :-1].reshape(-1) - .5) * 3.4; o.data.polygons.foreach_set("material_index", np.where(zq > 6.4, 2, np.where(zq < 1.4, 1, 0)).tolist())
    h = lambda x, y: float(land_f(np.array([[x]]), np.array([[y]]))[0, 0]); rn = random.Random(7)
    with Proto() as z: [cyl(f"pi{q}", (0, 0, .42 + q * .44), .60 - q * .14, .74, m("grass" if q % 2 else "brick"), verts=9, r2=.04) for q in range(4)]
    for q in range(420):
        x, y = rn.uniform(-30, 30), rn.uniform(-26, 30)
        if h(x, y) < 6.0 and not (-12 < x < -7 and y < 3) and not (6 < x < 13 and y < 4): z.at((x, y, h(x, y) - .12), rn.uniform(0, 6), rn.uniform(.55, 1.15))
    # 왼쪽: 멀리 고정된 큰 레이더(둥근 덮개)
    bz = h(-9.6, -1); box("pad", (-9.6, -1, bz + .25), (3.4, 3.4, .9), m("conc"), bevel=.05); box("twr", (-9.6, -1, bz + 1.3), (1.5, 1.5, 1.5), m("white"), bevel=.05); ball("dome", (-9.6, -1, bz + 2.9), 1.35, "white")
    for k in range(5): torus(f"seam{k}", (-9.6, -1, bz + 2.9), 1.352, .025, "steel", None, (R(90), 0, R(36 * k)))
    a = dict(big=Vector((-9.6, -1, bz + 2.9)), peak=Vector((-1.0, 0, h(-1.0, 0))), drone=Vector((5.6, -1, 3.4)), far=Vector((13, -1, 3.0)), hz=Vector((0, 9000, 9)), spot=Vector((9.5, -2, h(9.5, -2) + 1.6)))
    if with_truck:
        t = truck(); e = antenna(R(0), t); e.rotation_euler[2] = R(8); t.scale = (.72,) * 3; t.rotation_euler[2] = R(180); tz = h(9.6, -2) + .2; t.location = (9.6, -2, tz + .02); upd(); a["small"] = e.matrix_world.translation.copy()
        box("tpad", (9.4, -2, tz - .9), (8.0, 4.0, 1.8), m("bag"), bevel=.1)
    return dict(cam=((0.0, -46, 12.5), (0.0, 0, 7.4), 37), a=a)

# ---------------- 내려다본 판(거리·방위·고도) ----------------
def s_map():
    n = 320; xs = np.linspace(-60, 60, n); ys = np.linspace(-30, 90, n); X, Y = np.meshgrid(xs, ys, indexing="ij"); fb = sum(SC.noise2(X * .08 * 2 ** q + 40, Y * .08 * 2 ** q + 40, 3 + q) / 2 ** (q + 1) for q in range(5))
    Z = np.clip(fb - .50, 0, 1) * 24 * np.clip((np.hypot(X, Y) - 8) / 14, 0, 1); i = np.arange(n * n).reshape(n, n)
    o = mesh("land", np.stack([X, Y, Z], -1).reshape(-1, 3).tolist(), np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4).tolist(), m("bag")); [o.data.materials.append(m(c)) for c in ("grass", "rock", "brick")]
    hh = Z[:-1, :-1].reshape(-1) + (SC.noise2(X * .5 + 9, Y * .5 + 9, 4)[:-1, :-1].reshape(-1) - .5) * 2; o.data.polygons.foreach_set("material_index", np.where(hh > 4.6, 2, np.where(hh > 1.4, 1, np.where(SC.noise2(X * .16 + 3, Y * .16 + 3, 11)[:-1, :-1].reshape(-1) > .55, 3, 0))).tolist())
    t = truck(); antenna(R(0), t); t.scale = (1.7,) * 3; t.rotation_euler[2] = R(205); t.location = (0, 0, .15); upd()
    with Proto() as z: [cyl(f"pi{q}", (0, 0, .5 + q * .5), .72 - q * .17, .85, m("grass" if q % 2 else "brick"), verts=8, r2=.05) for q in range(4)]
    rn = random.Random(4)
    for q in range(230):
        x, y = rn.uniform(-40, 40), rn.uniform(-18, 60)
        if math.hypot(x, y) > 9: z.at((x, y, float(Z[min(n - 1, int((x + 60) / 120 * n)), min(n - 1, int((y + 30) / 120 * n))]) - .1), rn.uniform(0, 6), rn.uniform(.5, 1.0))
    a = dict(c=Vector((0, 0, 11.6)), base=Vector((0, 0, .2)), tgt=Vector((6, 13, 7.5)), foot=Vector((6, 13, .6)), north=Vector((0, 15, .6)), cmd=Vector((-8.5, 9, .6)), hz=Vector((0, 9000, 40)))
    a.update({f"r{rr}_{j}": Vector((rr * math.sin(R(10 * j)), rr * math.cos(R(10 * j)), .8)) for rr in (10, 18) for j in range(36)}); a.update({f"b{j}": Vector((8 * math.sin(R(38.2 * j / 12)), 8 * math.cos(R(38.2 * j / 12)), .8)) for j in range(13)})
    return dict(cam=((0, -32, 34), (0, 5, 4.0), 37), a=a)

# ---------------- 소형 무인기(개략) ----------------
def s_drone():
    lathe("fus", [(1.0, .02), (.85, .11), (.3, .17), (-.5, .12), (-1.05, .04)], "steel", None, n=16)
    slab("wing", [(.30, 0, .06), (-.05, -1.55, .06), (-.38, -1.55, .06), (-.35, 0, .06), (-.38, 1.55, .06), (-.05, 1.55, .06)], .05, "steel")
    for s in (-1, 1): slab(f"tail{s}", [(-.75, 0, .02), (-1.0, s * .55, .34), (-1.2, s * .55, .34), (-1.08, 0, .02)], .035, "steel")
    ball("eye", (.55, 0, -.17), .10, "dark"); cyl("prop", (-1.09, 0, 0), .38, .015, m("dark"), "X", verts=20); upd()
    return dict(cam=((9.0, -21.0, -2.4), (-.05, 0, 0), 46), a=dict(c=Vector((0, 0, 0))))

SHOTS = {"body": lambda: s_body(HCAM), "bodyc": lambda: s_body(CCAM), **{f"ant{i:02d}": (lambda q=i: s_ant(q, HCAM)) for i in range(16)}, **{f"antc{i:02d}": (lambda q=i: s_ant(q, CCAM)) for i in range(16)},
         "valley": lambda: s_valley(False), "valleyt": lambda: s_valley(True), "map": s_map, "drone": s_drone}
if __name__ == "__main__": main(SHOTS, 40)
