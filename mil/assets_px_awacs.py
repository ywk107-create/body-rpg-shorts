"""MD92 피스아이 3D(공개 사진 수준 개략, 국적 표시·부대 마크 없음): 737 바탕 기체 + 등 위 MESA 판(탑햇), 옛 접시형 조기경보기, 둥근 땅 위 레이더, 주기장.
샷: e7(12장 흔들림) add(판이 내려앉음 16) mesa(판 확대 12) top(위에서 12) front(앞에서 12) dish(접시 회전 24) curv(둥근 땅·레이더 회전 24) tgt·e7s(작은 기체) ramp(주기장 4대)
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_awacs.py 샷 out/MD92/px3 [장번호]"""
from assets_px_boom import *
import assets_px_tank3 as TK3
def rect(nm, x0, x1, y, z, h, c, par, th=.03): return box(nm, ((x0 + x1) / 2, y, z), (abs(x1 - x0), th, h), c, par, bevel=0)
def body(old=False, win=True):
    """쌍발 여객기(old=True면 네발 구형기). 코가 +x"""
    r = empty("ac", (0, 0, 0)); Rf = 1.90; B = [(16.0, .04, -.55), (15.6, .50, -.50), (14.8, 1.02, -.34), (13.6, 1.48, -.14), (12.0, 1.80, -.02), (10.2, Rf, 0), (-7.0, Rf, 0), (-10.0, 1.62, .26), (-13.0, 1.10, .74), (-15.6, .55, 1.16), (-17.2, .20, 1.40)]
    if old: B = [(x * 1.12, q * .98, zc) for x, q, zc in B]
    ax(B, "fus", "xwh", r, seg=34); f = lambda x: (float(np.interp(-x, [-b[0] for b in B], [b[1] for b in B])), float(np.interp(-x, [-b[0] for b in B], [b[2] for b in B]))); kx = 1.12 if old else 1.0
    for s in (-1, 1):
        q, zc = f(14.1 * kx)
        for i, (xx, dy, dz) in enumerate(((14.35, .62, .80), (13.75, 1.10, .74), (13.2, 1.38, .72))): q, zc = f(xx * kx); a = math.asin(min(.9, dy / q)); box("ws", (xx * kx, s * q * math.sin(a), zc + q * math.cos(a) * .98), (.52, .52, .08), "rub", r, (s * a * -1, R(24 - i * 8), s * R(-10)), 0)
        if win: [box("wn", (x * kx, s * (f(x * kx)[0] * .982), f(x * kx)[1] + .42), (.26, .06, .36), "glass" if i % 5 else "lampo", r, bevel=0) for i, x in enumerate(np.arange(-9.4, 11.6, .62))]
        else: [box("wn", (x, s * f(x)[0] * .982, .42), (.26, .06, .36), "glass", r, bevel=0) for x in (10.0, 9.2, 3.1, -2.0)]
        rod("ch", (12.6 * kx, s * 1.76, -.25), (-8.6 * kx, s * 1.80, -.25), .07, "xbl", r, verts=5); [box("dr", (x * kx, s * f(x * kx)[0] * .985, .12), (.86, .05, 1.7), "xgr", r, bevel=0) or box("dr2", (x * kx, s * f(x * kx)[0] * .993, .12), (.74, .05, 1.58), "xwh", r, bevel=0) for x in (11.2, -8.0)]
        wing("wg", [(3.6, s * 1.5, -1.25), (-3.9, s * 1.5, -1.25), (-4.1, s * 5.6, -.78), (-6.7, s * 16.4, .22), (-5.2, s * 16.6, .24)], .46, "xwh", r); [rod("wl", (a, s * b, c_), (d_, s * e_, g_), .035, "xgr", r, verts=5) for a, b, c_, d_, e_, g_ in ((-2.7, 2, -.98, -5.9, 15.6, .36), (2.5, 2.2, -.95, -4.7, 15.8, .38), (-2.7, 6, -.62, -4.0, 6, -.50))]
        [rod("wj", (x0, s * y0, z0), (x1, s * y1, z1), .03, "xgr", r, verts=5) for x0, y0, z0, x1, y1, z1 in ((1.4, 3.8, -.80, -3.6, 4.3, -.72), (-.6, 7.6, -.38, -4.6, 7.8, -.36), (-2.4, 11.2, -.02, -5.5, 11.4, -.0))]
        if not old: prof("wt", [(-5.2, .22), (-6.7, .22), (-7.6, 2.5), (-6.9, 2.5)], s * 16.6, .10, "xbl", r)
        for ey, ex in ((4.9, 1.9),) if not old else ((4.6, 1.6), (9.6, -1.2)):
            k = 1.0 if not old else .72; e = empty("en", (ex, s * ey, -1.95 if not old else -1.55 + (ey > 5) * .5)); e.parent = r; ax([(2.5 * k, .96 * k, 0), (2.2 * k, 1.12 * k, 0), (.8 * k, 1.16 * k, 0), (-1.0 * k, .96 * k, 0), (-1.7 * k, .74 * k, 0)], "nac", "xwh" if not old else "xgr", e, seg=26); torus("lip", (2.46 * k, 0, 0), 1.0 * k, .08, "steel", e, (0, R(90), 0)); cyl("fan", (2.40 * k, 0, 0), .92 * k, .10, "rub", "X", e, 22); cyl("spn", (2.52 * k, 0, 0), .26 * k, .20, "xwh", "X", e, 14); [box("bl", (2.47 * k, .58 * k * math.cos(j * .785), .58 * k * math.sin(j * .785)), (.03, .64 * k, .10), "steel", e, (j * .785, 0, 0), 0) for j in range(8)]; ax([(-1.6 * k, .52 * k, 0), (-2.9 * k, .30 * k, 0)], "ex", "rub", e, seg=18); box("py", (-1.2, 0, 1.05 * k), (3.6, .22, .9 * k), "xwh", e, bevel=0); ringline(e, .9 * k, 1.16 * k, 0)
        wing("tl", [(-13.0 * kx, s * .6, .95), (-15.8 * kx, s * .6, .95), (-17.4 * kx, s * 6.6, 1.45), (-16.2 * kx, s * 6.6, 1.45)], .24, "xwh", r); ball("nl", (-5.4, s * 16.7, .3), .16, "boxr" if s > 0 else "lampo", r)
    prof("vt", [(-10.4 * kx, 1.6), (-16.6 * kx, 1.6), (-18.3 * kx, 8.3), (-16.0 * kx, 8.3)], 0, .30, "xwh", r); prof("vt2", [(-15.6 * kx, 5.4), (-17.55 * kx, 5.4), (-18.3 * kx, 8.3), (-16.0 * kx, 8.3)], 0, .33, "xbl", r); prof("rd", [(-15.35 * kx, 2.2), (-15.5 * kx, 2.2), (-17.2 * kx, 8.0), (-17.05 * kx, 8.0)], 0, .35, "xgr", r)
    [ringline(r, x * kx, f(x * kx)[0], f(x * kx)[1]) for x in (12.4, 7.6, 1.8, -4.6, -9.8)]; [vfin("an", [(x, 1.85), (x - .5, 1.85), (x - .75, 2.45), (x - .5, 2.45)], 0, .06, "xgr", r) for x in (8.4, 5.4)]; return r
def mesa(par, dz=0.0):
    """등 위 긴 판(MESA): 세운 판 두 면 + 위 지붕 '탑햇'"""
    e = empty("ms", (0, 0, dz)); e.parent = par; prof("fr", [(-1.0, 1.75), (-9.8, 1.55), (-9.2, 2.2), (-2.0, 2.3)], 0, .92, "xwh", e); prof("pl", [(-1.6, 2.1), (-9.6, 2.0), (-9.9, 4.55), (-1.9, 4.55)], 0, .56, "cream", e); prof("ed", [(-1.55, 2.1), (-1.85, 2.1), (-2.15, 4.55), (-1.85, 4.55)], 0, .62, "steel", e)
    for s in (-1, 1):
        for i in range(9): rod("rb", (-2.5 - i * .84, s * .295, 2.3), (-2.68 - i * .84, s * .295, 4.45), .035, "xgr", e, verts=5)
        [rod("rh", (-1.9, s * .295, q), (-9.7, s * .295, q), .028, "xgr", e, verts=5) for q in (2.95, 3.72)]
    n = 20; wing("th", [(-1.0 - 1.3 * (1 - math.cos(a)) / 2 if math.cos(a) > 0 else -10.3 + 1.1 * (1 + math.cos(a)) / 2, .98 * math.sin(a), 4.78) for a in [6.2832 * j / n for j in range(n)]], .50, "xwh", e); [rod("tr", (-2 - i * 1.5, -.88, 4.98), (-2 - i * 1.5, .88, 4.98), .03, "xgr", e, verts=5) for i in range(6)]
    for s in (-1, 1): vfin("st", [(-9.4, -1.0), (-13.6, -.2), (-13.6, -1.35), (-10.6, -2.1)], s * .75, .10, "xwh", par, s * 18)
    return e
def e7(dz=0.0): r = body(win=False); r["m"] = 1; mesa(r, dz); return r
EK = dict(nose=(16, 0, -.55), tail=(-17.3, 0, 1.4), c=(0, 0, 0), pan=(-6, -.3, 3.3), hat=(-5.8, 0, 5.0), hatf=(-1.0, 0, 4.8), hatb=(-10.3, 0, 4.8), pl=(-5.8, -.3, 3.3), pr=(-5.8, .3, 3.3), eng=(3, -4.9, -2), win=(9.6, -1.9, .4))
def s_add():
    r = body(win=True); r.rotation_euler = (R(9), R(-2), 0); m = mesa(r)
    def an(i): u = ease((i - 1) / 9); m.location.z = 9.5 * (1 - u) + (.22 * math.sin((i - 10) * 2.2) * math.exp(-(i - 10) * .6) if i > 10 else 0); r.location.z = -.22 * math.exp(-(i - 10) * .5) if i > 10 else 0; bpy.context.view_layer.update(); return dict(a={k: r.matrix_world @ V(v) for k, v in EK.items()} | dict(mz=m.matrix_world @ V((-5.8, 0, 4.8))))
    return dict(cam=((13, -44, 12), (-.6, 0, 1.0), 21), a={}, n=16, anim=an, amb=.24)
def s_dish():
    r = body(old=True); r.rotation_euler = (R(11), R(-2), 0); d = empty("dm", (-4.5, 0, 5.5)); d.parent = r; lathe("dd", [(-.92, .1), (-.86, 2.4), (-.55, 4.0), (0, 4.65), (.55, 4.0), (.86, 2.4), (.92, .1)], "xgr", (q := empty("dq", (0, 0, 0))), 40); q.rotation_euler[1] = R(-90); q.parent = d
    box("ds", (0, 0, 0), (1.5, 9.15, .60), "cream", d, bevel=.05); [box("d2", (0, s * 2.1, .60), (1.5, 3.4, .60), "cream", d, (s * R(-11), 0, 0), .05) for s in (-1, 1)]; [prof("sr", [(-3.2, 1.7), (-4.4, 1.7), (-5.0, 4.9), (-4.0, 4.9)], s * 1.0, .24, "xwh", r) for s in (-1, 1)]
    def an(i): d.rotation_euler[2] = -math.pi * i / 24; r.location.z = .15 * math.sin(6.2832 * i / 24); bpy.context.view_layer.update(); return dict(a=dict(dish=r.matrix_world @ V((-4.5, 0, 5.5)), dl=r.matrix_world @ V((-4.5, -4.6, 5.5)), nose=r.matrix_world @ V((17.8, 0, -.5)), tail=r.matrix_world @ V((-19, 0, 1.4))))
    return dict(cam=((14, -44, 17), (-.6, 0, 1.4), 20), a={}, n=24, anim=an, amb=.24)

# ---------------- 둥근 땅(곡률 과장): 지상 레이더와 지평선 ----------------
cz = lambda x: -((np.asarray(x, float) + 4) ** 2) / 56
def s_curv():
    n1, n2 = 420, 150; X, Y = np.meshgrid(np.linspace(-24, 24, n1), np.linspace(-2.2, 14, n2), indexing="ij"); nz = lambda f, s: S.noise2(X * f + 41, Y * f + 41, s); hill = np.clip((Y - 3) / 8, 0, 1) * (nz(.22, 3) * 2.2 + nz(.7, 4) * .6); Z = cz(X) + (nz(1.4, 5) - .5) * .10 + hill; i = np.arange(n1 * n2).reshape(n1, n2); me = bpy.data.meshes.new("cg"); me.from_pydata(np.stack([X, Y, Z], -1).reshape(-1, 3).tolist(), [], np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4).tolist()); [me.materials.append(TK3._mat(c)) for c in ("grass", "rice2", "rice", "dirt", "road")]
    u, v = np.floor(X / 2.1), np.floor((Y + .3 * X) / 1.5); h = (np.sin(u * 12.9 + v * 78.2) * 43758.5) % 1; k = np.where(h < .4, 1, np.where(h < .7, 2, np.where(h < .85, 3, 0))); k = np.where(((X / 2.1) % 1 < .07) | (((Y + .3 * X) / 1.5) % 1 < .09) | (Y > 4), 0, k); k = np.where(np.abs(Y + 1.2) < .28, 4, k); me.polygons.foreach_set("material_index", k[:-1, :-1].reshape(-1).tolist()); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); bpy.context.collection.objects.link(bpy.data.objects.new("cg", me))
    rn = random.Random(6); xs = np.linspace(-24, 24, 150); prev = np.zeros(150)                                              # 앞 단면: 흙·암반 켜
    for j, (dp, c) in enumerate(((.5, "dirt"), (1.7, "dirt2"), (3.4, "rust"), (4.9, "wood"), (6.4, "steel"), (8.6, "dirt2"), (10.6, "leo"), (13.0, "rust"), (15.6, "wood"), (18.6, "steel"), (22, "dirt2"), (70, "leo"))): w = dp + .22 * np.sin(xs * .5 + j * 2) + .12 * np.sin(xs * 1.7 + j); v0 = [(float(x), -2.2 - .02 * j, float(cz(x) - a)) for x, a in zip(xs, prev)] + [(float(x), -2.2 - .02 * j, float(cz(x) - a)) for x, a in zip(xs, w)]; link("ly", v0, [(q, q + 150, q + 151, q + 1) for q in range(149)], c); prev = w
    for _ in range(480): x, d = rn.uniform(-22, 22), rn.uniform(.5, 24); q = rn.uniform(.08, .30) * (1 + d / 12); ball("rk", (x, -2.26, float(cz(x)) - d), q, rn.choice(("steel", "conc", "dirt", "dirt2")), None, (1.4, .3, .8), seg=8)
    for _ in range(190):
        x, y = rn.uniform(-22, 22), rn.uniform(1.6, 9); 
        if abs(x + 13) < 3 and y < 3: continue
        zz = float(cz(x)) + max(0, min(1, (y - 3) / 8)) * 1.6; q = rn.uniform(.5, .95); cyl("tk", (x, y, zz + .2), .07, .7, "wood", "Z", None, 5); [cyl("tc", (x, y, zz + (.6 + .5 * j) * q), (.55 - .14 * j) * q, .8 * q, "grass", "Z", None, 7, .04) for j in range(3)]
    for x, y in ((-6.5, .6), (-4.8, 1.3), (-2.9, .5), (1.8, 1.2), (3.8, .5), (8.6, .9), (10.4, .4)): zz = float(cz(x)); box("hs", (x, y, zz + .35), (1.1, .8, .7), rn.choice(("cream", "xwh")), None, bevel=0); link("hr", [(x - .65, y - .5, zz + .7), (x + .65, y - .5, zz + .7), (x + .65, y + .5, zz + .7), (x - .65, y + .5, zz + .7), (x - .65, y, zz + 1.1), (x + .65, y, zz + 1.1)], [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)], rn.choice(("roofr", "roofb"))); box("hw", (x, y - .42, zz + .35), (.26, .04, .26), "lampo", None, bevel=0)
    bz = float(cz(-13)); R0 = set(bpy.data.objects); box("rb", (-13, .4, bz + .4), (2.2, 1.6, .8), "conc", None, bevel=.03); box("rb2", (-13.9, .3, bz + .95), (.7, .9, .5), "k2", None, bevel=.02); cyl("rm", (-12.7, .4, bz + 1.25), .16, .95, "steel", "Z", None, 12); [rod("rs", (-12.7 + .75 * math.cos(a), .4 + .5 * math.sin(a), bz + .8), (-12.7, .4, bz + 1.5), .04, "steel", None, verts=5) for a in (0.4, 2.2, 3.9, 5.4)]
    A_ = empty("ant", (-12.7, .4, bz + 2.15)); prof("af", [(-.10, -.62), (.10, -.62), (.16, .62), (-.02, .62)], 0, 2.1, "cream", A_); [box("ab", (.13, -.9 + .3 * j, 0), (.05, .05, 1.2), "xgr", A_, bevel=0) for j in range(7)]; [box("ac", (.13, 0, -.45 + .3 * j), (.05, 2.0, .05), "xgr", A_, bevel=0) for j in range(4)]; rod("af2", (-.1, 0, -.6), (-.55, 0, -.1), .05, "steel", A_); box("ag", (-.35, 0, -.35), (.4, .5, .4), "k2", A_, bevel=.02)
    G0 = empty("g0", (-13, .4, bz))
    for o in set(bpy.data.objects) - R0 - {G0}:
        if o.parent is None: o.parent = G0; o.matrix_parent_inverse = T3(13, -.4, -bz)
    G0.scale = (1.5, 1.5, 1.5); bpy.context.view_layer.update()
    an = lambda i: (setattr(A_, "rotation_euler", (0, 0, 6.2832 * i / 24)), dict(a={}))[1]
    return dict(cam=((-1, -62, 6.0), (-1, 0, 2.6), 29), a=dict(p0=V((-13, 0, 0)), p1=V((13, 0, 0)), p2=V((-13, 0, 10)), ant=V((-12.55, .4, bz + 3.2))), n=24, anim=an, sun=(1.0, -.55, .55), amb=.26)
def s_small(mk, w, yaw=0.0, k=1.0):
    def f(): r = mk(); r.rotation_euler = (R(8), 0, R(yaw)); bpy.context.view_layer.update(); return dict(cam=((6, -60, 9), (0, 0, 0), w), a=dict(c=V((0, 0, 0)), nose=r.matrix_world @ V((16, 0, 0))), amb=.26)
    return f
# ---------------- 주기장: 같은 기체 4대 ----------------
def s_ramp():
    link("gp", [(-300, -80, 0), (300, -80, 0), (300, 60, 0), (-300, 60, 0)], [(0, 1, 2, 3)], "apron"); link("gr", [(-600, 60, -.02), (600, 60, -.02), (600, 900, -.02), (-600, 900, -.02)], [(0, 1, 2, 3)], "grass"); [box("jx", (0, -75 + 9 * i, .01), (300, .12, .02), "seam", None, bevel=0) for i in range(15)]; [box("jy", (-90 + 9 * i, -10, .01), (.12, 140, .02), "seam", None, bevel=0) for i in range(24)]
    P = [(0, -23, 0), (-3, 2, 0), (-6, 27, 0), (-9, 52, 0)]; a = {}
    for i, (x, y, _) in enumerate(P):
        r = e7(); r.location = (x, y, 4.05); r.rotation_euler[2] = R(-34); g = lambda q: V((x, y, 4.05)) + E(0, 0, -34).to_4x4() @ V(q) if False else r.matrix_world @ V(q); bpy.context.view_layer.update(); a[f"h{i}"] = r.matrix_world @ V((-5.8, 0, 5.2)); a[f"n{i}"] = r.matrix_world @ V((15, 0, 0)); a[f"g{i}"] = r.matrix_world @ V((6, 0, -4.05))
        for gx, gy, q in ((12.4, 0, .46), (-1.6, 2.9, .62), (-1.6, -2.9, .62)): rod("lg", (gx, gy, -1.4), (gx, gy, -3.5), .16, "steel", r); [cyl("lw", (gx, gy + s * .32, -4.05 + q), q, .34, "rub", "Y", r, 16) or cyl("lh", (gx, gy + s * .50, -4.05 + q), q * .5, .06, "steel", "Y", r, 12) for s in (-1, 1)]
        rod("tl", (x - 26, y + 17, .03), (x + 34, y - 23, .03), .18, "lampo", None, verts=4)
    for i in range(4):
        x = -78 + i * 46; prof("hg", [(x - 20, 0), (x + 20, 0), (x + 20, 9)] + [(x + 20 * math.cos(q), 9 + 7 * math.sin(q)) for q in np.linspace(0, math.pi, 13)[1:-1]] + [(x - 20, 9)], 92, 30, "wallm"); box("hd", (x, 76.8, 5.6), (30, .4, 11), "rub" if i % 2 else "xbl", None, bevel=0); [box("hr", (x - 14 + 4 * j, 76.5, 5.6), (.3, .3, 11), "steel", None, bevel=0) for j in range(8)]; [box("hl", (x - 12 + 12 * j, 76.4, 12.4), (3, .3, .9), "lampo", None, bevel=0) for j in range(3)]
    for x, y in ((-46, 58), (30, 66), (74, 58)): cyl("pm", (x, y, 11), .30, 22, "steel", "Z", None, 8); box("ph", (x, y, 22), (5, .6, 1.4), "steel", None, bevel=0); [box("pl", (x - 1.8 + 1.2 * j, y - .4, 22), (.8, .2, .9), "lampo", None, bevel=0) for j in range(4)]
    for x, y, c in ((23, -28, "lampo"), (14, -44, "boxr")): box("tg", (x, y, 1.1), (5, 2.4, 1.3), c, None, (0, 0, .6), .1); box("tc", (x - .8, y - .4, 2.2), (1.8, 2.1, 1.3), "glass", None, (0, 0, .6), .05); [cyl("tw", (x + dx * math.cos(.6) - dy * math.sin(.6), y + dx * math.sin(.6) + dy * math.cos(.6), .5), .5, .4, "rub", "Y", None, 12) for dx in (-1.6, 1.6) for dy in (-1.2, 1.2)]
    rn = random.Random(2); [(lambda x, y: (cyl("cn", (x, y, .5), .32, 1.0, "boxr", "Z", None, 8, .05), box("cb", (x, y, .06), (.9, .9, .12), "rub", None, bevel=0)))(rn.uniform(-20, 40), rn.uniform(-50, -30)) for _ in range(9)]
    return shot(((62, -96, 27), (3, -6, 6), 34), a, sun=(1.0, -.5, .42), amb=.26)
SHOTS = dict(e7=fly(e7, ((14, -44, 12.0), (-.7, 0, 1.0), 21), (10, -2, 0), EK, 4.0), add=s_add, mesa=fly(e7, ((2.2, -19, 8.0), (-5.4, 0, 3.0), 25), (6, -2, 0), EK, 2.0), top=fly(e7, ((3, -30, 46), (-.8, 0, 0), 22), (0, 0, 0), EK, 2.5), front=fly(e7, ((40, -20, 7.0), (-1, 0, 1.2), 28), (0, -2, 0), EK, 4.0), dish=s_dish, curv=s_curv, tgt=s_small(jetb, 14, 180), e7s=s_small(e7, 6.5), ramp=s_ramp)
if __name__ == "__main__": main(SHOTS)
