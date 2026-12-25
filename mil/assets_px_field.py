"""MD91 포 안정장치 3D: 울퉁불퉁한 들판(12m마다 되풀이 → 24장이 끝없이 이어짐)을 달리는 전차, 닭, 자이로, 차내 구동장치, 1941년 전차(개략).
샷: run(앞 3/4) lock(옆, 포 고정) stab(옆, 포 안정) top(위, 포탑 반대로) hen(닭) gyro(자이로) mech(차내 단면) old(1941년) — 모두 24장 되풀이(12fps = 2초, 초속 6m)
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_field.py 샷 out/px3_md91 [장번호]"""
import assets_px_tank3 as TK3
from assets_px_tank3 import *
PER, N = 12.0, 24
_T = np.random.default_rng(11).random((256, 256))
def pn(x, y, c, seed=0):
    """x로 PER마다 되풀이되는 노이즈. c=한 주기의 칸 수"""
    u, v = np.asarray(x) / PER * c, np.asarray(y) / PER * c + seed * 17.3; i, j = np.floor(u).astype(int), np.floor(v).astype(int); a, b = u - i, v - j; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b); g = lambda p, q: _T[(p % c + seed * 31) % 256, q % 256]; return (g(i, j) * (1 - a) + g(i + 1, j) * a) * (1 - b) + (g(i, j + 1) * (1 - a) + g(i + 1, j + 1) * a) * b
def bump(x): w = 2 * math.pi * np.asarray(x) / PER; return .20 * np.sin(w) + .15 * np.sin(2 * w + 1.1) + .07 * np.sin(3 * w + .4) + .03 * np.sin(7 * w)
def hgt(x, y): return bump(x) * (.55 + .45 * np.exp(-(np.asarray(y) / 9) ** 2)) + (pn(x, y, 12) - .5) * .30 + (pn(x, y, 30, 1) - .5) * .16 + (pn(x, y, 70, 2) - .5) * .07 - .07 * (np.exp(-((np.abs(np.asarray(y)) - 1.47) / .30) ** 4))
def field(x=(-30, 30), y=(-12, 60), flat=False):
    """되풀이 땅(부모 G를 -d만큼 밀면 이어짐) + 풀포기·돌. 반환 G"""
    G_ = empty("G", (0, 0, 0)); nx, ny = 1100, 460; X, t = np.meshgrid(np.linspace(*x, nx), np.linspace(0, 1, ny), indexing="ij"); Y = np.where(t < .55, y[0] + (8 - y[0]) * t / .55, 8 + (y[1] - 8) * ((t - .55) / .45) ** 1.8); Z = hgt(X, Y); i = np.arange(nx * ny).reshape(nx, ny); me = bpy.data.meshes.new("fld"); me.from_pydata(np.stack([X, Y, Z], -1).reshape(-1, 3).tolist(), [], np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4).tolist())
    for c in ("dirt", "dirt2", "grass"): me.materials.append(TK3._mat(c))
    xm, ym = X[:-1, :-1], Y[:-1, :-1]; q = pn(xm, ym, 9, 3) * .6 + pn(xm, ym, 28, 4) * .4 + (pn(xm, ym, 130, 5) - .5) * .16 + (np.random.default_rng(2).random(xm.shape) - .5) * .05; k = np.where(np.abs(np.abs(ym) - 1.47) < .34, 1, 0); k = np.where(q > .62, 1, k); k = np.where((q < .33) & (np.abs(ym) > 2.4), 2, k); me.polygons.foreach_set("material_index", k.reshape(-1).tolist()); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); o = bpy.data.objects.new("fld", me); bpy.context.collection.objects.link(o); o.parent = G_
    rn = random.Random(5); tv, tf = [], []
    for _ in range(150):
        x0 = rn.uniform(0, PER); yy = rn.choice((-1, 1, 1)) * rn.uniform(2.6, 4.5) if rn.random() < .4 else rn.uniform(3, 30); yy = max(yy, y[0] + .5); hh = rn.uniform(.18, .5)
        for rep in range(int(x[0] // PER), int(x[1] // PER) + 1):
            xx = x0 + rep * PER
            if not x[0] < xx < x[1]: continue
            r2 = random.Random(int(x0 * 1e4)); zz = float(hgt(xx, yy))
            for b in range(9): a = r2.uniform(0, 6.28); q = r2.uniform(.02, .16); l = r2.uniform(-.14, .22); bx_, by = xx + q * math.cos(a), yy + q * math.sin(a); n = len(tv); hh2 = hh * r2.uniform(.6, 1.1); tv += [(bx_ - .02, by, zz - .04), (bx_ + .02, by, zz - .04), (bx_ + l, by + r2.uniform(-.06, .06), zz + hh2)]; tf.append((n, n + 1, n + 2))
    link("tuft", tv, tf, "grass", par=G_)
    for j in range(16):
        x0, yy, rr = rn.uniform(0, PER), rn.choice((-1, 1)) * rn.uniform(2.7, 6.5), rn.uniform(.08, .28)
        for rep in range(-3, 3): o = ball("stn", (x0 + rep * PER, yy, float(hgt(x0, yy)) + rr * .2), rr, "rock", G_, (1.3, 1, .65), (0, 0, j), 7)
    return G_
def ride(i, amp=1.0):
    """i번째 장의 (굴러간 거리, 땅 높이 함수, 차체 기울기, 높이)"""
    d = PER * i / N; h = lambda x: float(bump(x + d)); a, b = (h(2.5) + h(1.5)) / 2, (h(-2.5) + h(-1.5)) / 2; return d, h, -math.atan2(a - b, 4.2) * amp * 1.25, (a + b) / 2 + .10
def drive(k, i, stab=True, elev=2.0, yaw=0.0):
    d, h, pit, hv = ride(i); k["roll"](d, h, pit, hv); k["body"].location.z = hv; k["body"].rotation_euler[1] = pit; k["gun"].rotation_euler[1] = -R(elev) - (pit if stab else 0); return d, pit, hv
def trees(G_, y=40):
    rn = random.Random(9)
    for j in range(10):
        x0, yy, hh = rn.uniform(0, PER), rn.uniform(y, y + 16), rn.uniform(3, 5.5)
        for rep in range(-4, 4): x = x0 + rep * PER; rod("trk", (x, yy, 0), (x, yy, hh * .4), .14, "wood", G_); [cyl("con", (x, yy, hh * (.35 + .2 * q)), hh * (.24 - .045 * q), hh * .30, "grass", "Z", G_, 9, .02) for q in range(4)]
def s_ride(cam, stab, kind="k2", elev=2.0):
    def f():
        G_ = field(); trees(G_, 34); k = tank(kind)
        def an(i): d, pit, hv = drive(k, i, stab, elev); G_.location.x = -d; bpy.context.view_layer.update(); return dict(a=dict(muz=W0(k["muz"]), tur=W0(k["tur"]) + V((0, 0, .5)), gun=W0(k["gun"]), back=W0(k["body"]) + V((-3.7, 0, .5)), nose=k["body"].matrix_world @ V((3.7, 0, 1.0))))
        return shot(cam, {}, n=N, anim=an)
    return f
def s_top():
    G_ = field((-36, 36), (-22, 40)); k = tank("k2")
    def an(i): w = 6.2832 * i / N; y = R(24) * math.sin(w); d, pit, hv = drive(k, i, True, 1); G_.location.x = -d; k["root"].rotation_euler[2] = y; k["root"].location.y = -.8 * math.cos(w); k["tur"].rotation_euler[2] = -y; bpy.context.view_layer.update(); return dict(a=dict(muz=W0(k["muz"]), tur=W0(k["tur"]) + V((0, 0, .9)), nose=k["body"].matrix_world @ V((3.9, 0, 1.0)), c=W0(k["root"]) + V((0, 0, 1.5))))
    return shot(((-5.2, -7.4, 13.5), (1.5, .3, .6), 27), {}, n=N, anim=an)

# ---------------- 1941년 미국 전차(개략: 둥근 주조 포탑·짧은 포·두 바퀴씩 묶은 바퀴) ----------------
def old_tank():
    root = empty("m41", (0, 0, 0)); c = "m41"; roll = track("m41", root, 5.9, 1.1, 6, .26, body=c); body = empty("body", (0, 0, 0)); body.parent = root
    prof("hul", [(2.2, .45), (2.85, .75), (2.75, 1.05), (1.75, 1.85), (-1.9, 1.85), (-2.9, 1.55), (-2.8, .55), (-2.4, .42)], 0, 1.66, c, body); prof("spn", [(2.15, 1.16), (2.35, 1.30), (1.72, 1.86), (-1.9, 1.86), (-2.9, 1.56), (-2.9, 1.16)], 0, 2.66, c, body); lathe("fin", [(-.8, .36), (.8, .36)], c, (e := empty("fe", (2.45, 0, .82))), 18); e.parent = body; e.rotation_euler[2] = R(90)
    for s in (-1, 1):
        for j in range(3): x = -1.75 + j * 1.75; box("bog", (x, s * 1.42, .62), (.42, .14, .52), c, body, bevel=.04); cyl("bg2", (x, s * 1.46, .92), .10, .12, "steel", "Y", body, 10); [rod("arm", (x, s * 1.46, .60), (x + q * .42, s * 1.46, .40), .06, c, body) for q in (-1, 1)]
        for i in range(9): box("riv", (-2.6 + i * .52, s * 1.34, 1.30), (.06, .04, .06), "steel", body, bevel=0); box("ri2", (-2.4 + i * .48, s * 1.34, 1.74), (.05, .04, .05), "steel", body, bevel=0)
        cyl("hp", (1.72, s * .62, 1.90), .24, .10, c, "Z", body, 16); ball("lp", (2.20, s * 1.05, 1.62), .10, "lampo", body); box("bx", (-1.6, s * 1.0, 1.98), (1.0, .42, .22), "bag", body)
    box("eng", (-2.0, 0, 1.90), (1.2, 1.6, .06), "rub", body); tube("cbl", [(-1.4, -1.36, 1.5), (-.2, -1.37, 1.44), (1.0, -1.36, 1.5)], .035, "steel", body); [cyl("spw", (-2.98, y, 1.2), .30, .10, "rub", "X", body, 16) for y in (0,)]
    tur = empty("tur", (.15, 0, 1.86)); tur.parent = body; o = ball("tb", (0, 0, .30), .98, c, tur, (1.12, .98, .56), seg=28); box("bst", (-.95, 0, .36), (.6, 1.1, .42), c, tur, bevel=.10); cyl("trg", (0, 0, .02), .92, .14, "rub", "Z", tur, 28); cyl("cup", (-.25, -.36, .88), .32, .18, c, "Z", tur, 18); cyl("cul", (-.25, -.36, .99), .27, .05, "steel", "Z", tur, 18); mg((-.30, .30, 1.10), tur, R(6))
    g = empty("gun", (.80, 0, .34)); g.parent = tur; lathe("mnt", [(-.25, .30), (.18, .32), (.34, .20)], c, g, 18); lathe("brl", [(.2, .105), (1.1, .085), (2.35, .068), (2.36, .080), (2.46, .080)], c, g, 16); cyl("brh", (2.465, 0, 0), .045, .01, "rub", "X", g, 12); rod("ant", (-.7, .4, .7), (-.9, .45, 2.4), .014, "rub", tur, .008, 6); muz = empty("muz", (2.5, 0, 0)); muz.parent = g; return dict(root=root, body=body, tur=tur, gun=g, roll=roll, muz=muz)
def s_old():
    G_ = field(); trees(G_, 34); k = old_tank(); m2 = person("cmd", pose(pel=(0, 0, .93), hl=(.24, .30, 1.18), hr=(.20, -.28, 1.18), head=(0, 0, -14)), dict(hat="helm", hatc="helm", top="khaki", bot="khaki"), ("belt",), T3(0, 0, 0), res=.013); par = empty("ce", (0, 0, 0)); par.parent = k["tur"]
    for o in m2["obj"]: q = o.matrix_world.copy(); o.parent = par; o.matrix_local = q
    par.location = (-.25, -.36, .02)
    def an(i): d, pit, hv = drive(k, i, True, 3); G_.location.x = -d; bpy.context.view_layer.update(); return dict(a=dict(muz=W0(k["muz"]), tur=W0(k["tur"]) + V((0, 0, .5)), gun=W0(k["gun"])))
    return shot(((5.6, -7.8, 2.2), (.25, 0, 1.75), 27), {}, n=N, anim=an)

# ---------------- 닭: 널빤지가 오르내려도 머리는 제자리 ----------------
def s_hen():
    rn = random.Random(3); link("yd", [(-30, -8, 0), (30, -8, 0), (30, 60, 0), (-30, 60, 0)], [(0, 1, 2, 3)], "dirt"); o0 = V((0, 0, 0))
    for i in range(130): x, y = rn.uniform(-3, 3), rn.uniform(-1.6, 4); rod("hay", (x, y, .006), (x + rn.uniform(-.10, .10), y + rn.uniform(-.06, .06), .012), .005, "hay", None, verts=4)
    for i in range(-6, 8): x = i * .62; box("post", (x, 2.6, .46), (.09, .07, .92), "wood", None, (0, R(rn.uniform(-3, 3)), 0), .01)
    for z in (.32, .68): box("rl", (0, 2.54, z), (12, .04, .11), "wood", None, bevel=.01)
    box("barn", (-2.2, 7.6, 1.6), (4.6, 3, 3.2), "boxr", None, bevel=0); prof("brf", [(-4.8, 3.1), (-2.2, 4.7), (.4, 3.1)], 7.6, 3.3, "wallm"); [box("brs", (-2.2 + s * (1.33 + 0), 5.92, 3.93), (3.1, .05, .06), "steel", None, (0, s * R(31.6), 0), 0) for s in (-1, 1)]; [box("br2", (-4.7 + i * .42, 5.94, 3.12 + .616 * min(i * .42, 5 - i * .42) / 2 - .02), (.04, .03, max(.05, .60 * min(i * .42 + .1, 5.0 - i * .42))), "leo", None, bevel=0) for i in range(13)]; box("bwf", (-2.2, 5.98, 2.8), (.72, .05, .62), "cream"); [box("bwb", (-2.2, 5.95, 2.8), q, "dirt2", None, bevel=0) for q in ((.05, .12, .5), (.6, .12, .05))]; [box("bp", (-4.4 + i * .30, 6.06, 1.6), (.03, .04, 3.2), "dirt2", None, bevel=0) for i in range(16)]; box("bd", (-2.2, 6.05, 1.0), (1.5, .08, 2.0), "cream"); box("bd2", (-2.2, 6.0, 1.0), (1.3, .08, 1.8), "boxr"); box("bw", (-2.2, 6.02, 2.8), (.6, .06, .5), "lampo"); [box("bx", (-2.2, 5.94, 1.0), (.10, .05, 2.15), "cream", None, (0, s * R(36), 0), 0) for s in (-1, 1)]
    for i, (x, y, z) in enumerate(((1.7, 3.6, .32), (2.7, 3.7, .32), (2.2, 3.65, .92))): cyl("hb", (x, y, z), .33, .9, "hay", "Y" if i else "X", None, 22); [torus("hbr", (x, y, z), .335, .012, "wood", None, (R(90), 0, 0) if i else (0, R(90), 0)) for _ in (0,)]
    trunk = cyl("log", (0, .05, .13), .13, .62, "wood", "Y", None, 18); [torus("lg", (0, .05 + s * .311, .13), q, .006, "hay", None, (R(90), 0, 0)) for s in (-1, 1) for q in (.05, .09)]
    B = empty("brd", (0, 0, .28)); box("pl", (0, 0, 0), (1.5, .30, .045), "wood", B, bevel=.008); [box("gr", (rn.uniform(-.5, .5), -.151, rn.uniform(-.012, .012)), (rn.uniform(.1, .3), .004, .004), "dirt2", B, bevel=0) for _ in range(9)]
    fe = lambda p, k=.045, a=.013: a * np.maximum(0, 1 - np.hypot(((p[..., 0] / k + np.floor(p[..., 2] / (k * .62)) % 2 * .5) % 1 - .5) * 2, (p[..., 2] / (k * .62)) % 1 * 1.1))                                                                   # 겹친 비늘 깃 무늬
    H0 = V((.285, 0, .795)); st = [[]]
    def an(i):
        clear(st[0]); w = 6.2832 * i / N; dz = .075 * math.sin(w); tilt = R(9) * math.cos(w); dx = .03 * math.cos(w); B.rotation_euler[1] = tilt * .8; o_ = set(bpy.data.objects); bz = .305; C = V((-.02 + dx, 0, bz + .235 + dz)); M = T3(*C) @ E(0, math.degrees(tilt) - 6); lo = lambda *v: np.array(M @ V(v)); I = np.array(M.inverted())
        L_ = lambda p: p @ I[:3, :3].T + I[:3, 3]; nb = M @ V((.15, 0, .085)); hd = H0; md = nb.lerp(hd, .55) + V((.035 - .02 * math.sin(w), 0, 0))
        nets("hbody", lambda p: smin(smin(ell(p, M, (.205, .125, .128)), ell(p, M @ T3(.12, 0, .01), (.105, .100, .115)), .06), cone(p, lo(-.13, 0, .03), lo(-.24, 0, .10), .075, .040), .06) - fe(L_(p)), lo(0, 0, 0) - .34, lo(0, 0, 0) + .34, "hen", .0075)
        nets("hneck", lambda p: smin(cone(p, np.array(nb), np.array(md), .078, .050), cone(p, np.array(md), np.array(hd), .050, .040), .03) - fe(p - np.array(hd) * [1, 1, 1], .032, .009), np.array(nb) - .2, np.array(hd) + .1, "hen3", .006)
        for s in (-1, 1):
            Mw = M @ T3(-.03, s * .118, .015) @ E(s * -7, 8); nets(f"wing{s}", lambda p: np.maximum(ell(p, Mw, (.150, .026, .082)), -9) - .010 * np.abs(np.sin(loc(p, Mw)[..., 2] * 70 + loc(p, Mw)[..., 0] * 9)) * (loc(p, Mw)[..., 0] < .06), np.array(Mw.translation) - .19, np.array(Mw.translation) + .19, "hen2" if 0 else "hen", .006); nets(f"wtip{s}", lambda p: np.maximum(ell(p, Mw @ T3(-.07, s * .006, -.02), (.115, .024, .050)), 0 * p[..., 0] - 9) - .008 * np.abs(np.sin(loc(p, Mw)[..., 2] * 95)), np.array(Mw.translation) - .22, np.array(Mw.translation) + .2, "hen2", .006)
        for j in range(7): a = -34 + j * 11; Mt = M @ T3(-.235, 0, .10) @ E(a * .45, 38 + abs(a) * .3 + 0, a * .3); nets(f"tail{j}", lambda p: ell(p, Mt @ T3(-.075, 0, .04), (.115, .012, .032)), np.array(Mt.translation) - .24, np.array(Mt.translation) + .24, "hen2" if j % 2 else "hen", .007)
        hp = np.array(hd); nets("hhead", lambda p: smin(ell(p, T3(*hd), (.052, .040, .045)), ell(p, T3(*(hd + V((.022, 0, -.006)))), (.040, .030, .032)), .02), hp - .1, hp + .1, "comb", .004); nets("hcrown", lambda p: ell(p, T3(*(hd + V((-.018, 0, .008)))), (.050, .042, .044)), hp - .1, hp + .1, "hen3", .004)
        prof("hcomb", [(hd.x + a, hd.z + b) for a, b in ((.045, .030), (.052, .062), (.034, .050), (.026, .086), (.008, .056), (-.006, .088), (-.018, .054), (-.036, .072), (-.040, .030))], 0, .014, "comb"); [ball("wat", tuple(hd + V((.040, s * .012, -.052))), .018, "comb", None, (.8, .5, 1.6)) for s in (-1, 1)]
        nets("beak", lambda p: cone(p, hp + [.048, 0, -.004], hp + [.098, 0, -.018], .017, .003), hp - .05, hp + .14, "mustard", .003)
        for s in (-1, 1): ball("ey", tuple(hd + V((.020, s * .036, .008))), .0115, "lampo"); ball("ep", tuple(hd + V((.0225, s * .0425, .008))), .0068, "rub"); ball("eg", tuple(hd + V((.0255, s * .0478, .0115))), .0024, "cream")
        for s in (-1, 1):
            hip = M @ V((.0, s * .055, -.095)); fx = .03 + s * .025; fz = bz - math.tan(tilt * .8) * fx; ft = V((fx, s * .06, fz + .012)); kn = hip.lerp(ft, .45) + V((-.045 - .10 * max(0, .16 - (hip - ft).length), 0, 0)); nets(f"th{s}", lambda p: cone(p, np.array(hip), np.array(kn), .046, .020) - fe(p, .03, .006), np.array(hip) - .16, np.array(hip) + .12, "hen", .006); rod("lg", kn, ft, .0095, "mustard"); [rod("toe", ft, ft + V((.065 * math.cos(a), .065 * math.sin(a), -.004)), .0075, "mustard", None, .004) for a in (-.5, 0, .5, 3.14)]
        st[0] = [o for o in bpy.data.objects if o not in o_]; bpy.context.view_layer.update(); return dict(a=dict(head=hd + V((0, 0, .02)), eye=hd + V((.02, -.04, .008)), body=C, brd=V((.6, 0, bz - math.tan(tilt * .8) * .6))))
    return shot(((.42, -2.05, .78), (.02, 0, .66), 30), {}, n=N, anim=an)

# ---------------- 자이로: 받침은 기울어도 도는 원판의 축은 제자리 ----------------
def s_gyro():
    W_ = empty("wall", (0, 0, 0)); b = set(bpy.data.objects); box("wl", (0, 1.15, .2), (7, .1, 7), "intr", None, bevel=0); panels(-1.6, 1.6, 1.02, 1.55, 5, -1); panels(-1.5, 1.6, 1.02, 1.05, 8, -1); panels(-1.7, 1.5, 1.02, .52, 12, -1); [box("rb", (-2 + i * .55, 1.08, .6), (.05, .05, 7), "leo", None, bevel=0) for i in range(9)]; [tube("cb", [(-2, .98 - .02 * j, .24 + .07 * j), (-.6, .96, .20 + .06 * j), (.5, .98, .25 + .06 * j), (2, .96, .22 + .07 * j)], .024, ("boxr", "rub", "lampo", "rub")[j], None) for j in range(4)]
    box("tbl", (0, .35, -.12), (4.2, 1.5, .12), "leo", None, bevel=.02); bolts([(-1.3 + i * .37, -.32, -.05) for i in range(8)], None, .05)
    for n, x in (("a", -1.05), ("b", 1.10)): box("bxx", (x, .45, .12), (.42, .4, .36), ("k2", "boxr")[n == "b"], None, bevel=.03); [cyl("kn", (x - .12 + .12 * j, .24, .16), .035, .04, "steel", "Y", None, 10) for j in range(3)]
    Bs = empty("base", (0, 0, 0)); cyl("bs1", (0, 0, .0), .44, .12, "steel", "Z", Bs, 32); cyl("bs2", (0, 0, .09), .34, .08, "wallm", "Z", Bs, 32); [cyl("bsb", (.39 * math.cos(q * .785), .39 * math.sin(q * .785), .07), .028, .04, "rub", "Z", Bs, 6) for q in range(8)]
    for s in (-1, 1): prof("frk", [(s * .62, .06), (s * .72, .06), (s * .74, .72), (s * .64, .76), (s * .56, .70), (s * .30, .12), (s * .30, .06)], 0, .14, "wallm", Bs); cyl("brg", (s * .665, 0, .70), .055, .20, "brass", "X", Bs, 14)
    O_ = empty("out", (0, 0, .70)); O_.parent = Bs; torus("or", (0, 0, 0), .56, .034, "steel", O_, (0, 0, 0)); [cyl("opv", (0, s * .56, 0), .05, .10, "brass", "Y", O_, 12) for s in (-1, 1)]
    I_ = empty("inn", (0, 0, 0)); I_.parent = O_; torus("ir", (0, 0, 0), .46, .030, "boxr", I_, (0, R(90), 0)); rod("ax", (0, 0, -.48), (0, 0, .48), .026, "steel", I_); [ball("axb", (0, 0, s * .46), .052, "brass", I_) for s in (-1, 1)]
    Ro = empty("rot", (0, 0, 0)); Ro.parent = I_; cyl("r1", (0, 0, 0), .355, .05, "brass", "Z", Ro, 40); torus("r2", (0, 0, 0), .345, .058, "brass", Ro); cyl("r3", (0, 0, 0), .10, .20, "steel", "Z", Ro, 20); [cyl("rh", (.21 * math.cos(q * 1.047), .21 * math.sin(q * 1.047), .0), .055, .062, "rub", "Z", Ro, 16) for q in range(6)]; [box("rm", (.345 * math.cos(q * 1.047 + .5), .345 * math.sin(q * 1.047 + .5), .05), (.06, .03, .03), "boxr", Ro, (0, 0, q * 1.047 + .5), 0) for q in range(6)]
    new = [o for o in bpy.data.objects if o not in b and o.parent is None and o is not W_]
    for o in new: o.parent = W_
    piv = V((0, 0, .70))
    def an(i):
        w = 6.2832 * i / N; a = R(13) * math.sin(w); q = R(9) * math.sin(w + 1.3); W_.rotation_euler = (0, a, 0); W_.location = piv - Matrix.Rotation(a, 3, "Y") @ piv; Bs.rotation_euler = (0, 0, 0); O_.rotation_euler = (0, -a, 0); I_.rotation_euler = (0, 0, 0); Ro.rotation_euler[2] = w / 6 * 5; bpy.context.view_layer.update(); return dict(a=dict(top=V((0, 0, 1.18)), rot=V((.3, -.3, .70)), base=Bs.matrix_world @ V((-.35, -.35, 0)), c=piv))
    return shot(((.25, -3.6, 1.62), (0, 0, .72), 30), {}, n=N, anim=an, sun=(.75, -1.0, .75), amb=.24)

# ---------------- 차내 단면: 차체가 끄덕여도 포는 수평, 구동장치가 늘었다 줄었다 ----------------
def s_mech():
    G_ = field((-36, 36), (-60, 6)); b = set(bpy.data.objects); inside(KB, "k2", False, True); gn = crew("gn", -.75, .60, .74, hz=.56, reach=.44); h_ = (V(gn["hl"]) + V(gn["hr"])) / 2; cyl("yk", tuple(h_), .028, .40, "rub", "Y", None, 10); tube("ykp", [tuple(h_), (h_.x + .05, h_.y + .06, .66)], .036, "steel", None); seat(-.80, .60, .70); new = [o for o in bpy.data.objects if o not in b and o.parent is None]; Bd = empty("Bd", (0, 0, 0))
    for o in new: o.parent = Bd
    tr = V((1.55, 0, BZ)); Gn = empty("Gn", tuple(tr)); w = breech(Gn, -.85, 0); g2 = empty("g2", (0, 0, 0)); g2.parent = Gn; gun("bar", g2, 6.6, "k2", -1.4, evac=.40); box("mn", (.55, 0, 0), (.8, .76, .54), "k2", Gn, bevel=.05); cyl("trn", (0, .42, 0), .17, .30, "brass", "Y", Gn, 20); cyl("trn2", (0, .58, 0), .08, .05, "rub", "Y", Gn, 6)
    lo_, up_ = V((.35, .50, .74)), V((-.40, .50, -.20)); cy = [cyl("cylb", (0, 0, 0), .12, .62, "boxr", "Z", None, 20), cyl("cylr", (0, 0, 0), .062, .62, "steel", "Z", None, 16), cyl("cylc", (0, 0, 0), .145, .10, "rub", "Z", None, 20)]; ft = ball("jl", (0, 0, 0), .11, "steel"); fu = ball("ju", (0, 0, 0), .10, "brass"); box("jf", (.35, .50, .68), (.40, .30, .10), "steel", Bd); gy = box("gyb", (-.62, .34, .34), (.38, .30, .28), "lampo", Gn, bevel=.03); cyl("gyt", (-.62, .34, .50), .11, .06, "brass", "Z", Gn, 16)
    tube("wr", [(-.10, .62, 2.30), (-.5, .64, 1.6), (0, .62, 1.05), (.35, .58, .92)], .026, "boxr", Bd)
    def an(i):
        d, h, pit, hv = ride(i); d = PER * i / 24; pit = R(7) * math.sin(6.2832 * i / 48); hv = .10 + .05 * math.cos(6.2832 * i / 48); G_.location.x = -d; Q = Matrix.Rotation(pit, 3, "Y"); Bd.rotation_euler[1] = pit; Bd.location = (0, 0, hv); p = Q @ tr + V((0, 0, hv)); Gn.location = p; a, c = Q @ lo_ + V((0, 0, hv)), p + up_; D_ = (c - a).normalized(); e = D_.to_track_quat("Z", "Y").to_euler()
        for o, q in zip(cy, (a + D_ * .31, c - D_ * .31, a + D_ * .62)): o.location = q; o.rotation_euler = e
        ft.location, fu.location = a, c; bpy.context.view_layer.update(); return dict(a=dict(cyl=a + D_ * .4, br=c, gy=p + V((-.62, .4, .36)), nose=Q @ V((3.7, .9, .95)) + V((0, 0, hv)), mz=p + V((2.2, 0, 0)), up=c))
    return shot(((.75, 7.2, 2.35), (.72, 0, 1.95), 28), {}, n=48, anim=an, **CUTSUN)
SHOTS = dict(run=s_ride(((8.6, -7.6, 1.75), (1.5, 0, 1.95), 24), True), lock=s_ride(((2.6, -14.5, 1.9), (2.2, 0, 2.15), 23), False), stab=s_ride(((2.6, -14.5, 1.9), (2.2, 0, 2.15), 23), True), top=s_top, hen=s_hen, gyro=s_gyro, mech=s_mech, old=s_old)
if __name__ == "__main__": main(SHOTS)
