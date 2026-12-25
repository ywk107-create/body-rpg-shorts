"""MD110 지평리(1951 겨울) 3D: 눈 덮인 분지 마을. 특정 부대 표시·실제 진지 위치 없음, 지형·건물은 개략. 공용 부품은 assets_px_1950.
vil(언덕에서 본 마을)·top(높이서 본 분지)·tr(눈 참호의 병사들)·tank(눈길 전차 행렬, 연속)·far(능선 너머로 물러나는 행렬, 연속)·mus(기념관 앞)·smem(눈 쌓인 추모돌)
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_jipyeong.py <샷,…> out/px3_md110"""
from assets_px_1950 import *
WIN = dict(top="blanket", bot="uni2", boot="boot", hat="helm", hatc="helm", hand="glove", hem=.12); WIN2 = dict(top="khaki", bot="blanket", boot="boot", hat="beanie", nape=-.19, hatc="uni2", hand="glove", hem=.10); WIN3 = dict(top="uni2", bot="uni", boot="boot", hat="helm", hatc="helm", hand="glove", hem=.12)
def bh(x, y):
    """둘레가 낮은 산으로 둘러싸인 분지(가운데가 마을)"""
    x, y = np.asarray(x, float), np.asarray(y, float); r = np.hypot(x * .92, y - 60) / 150; m = sm(.62, 1.35, r) * (20 + 62 * fb(x * .013, y * .013, 21, 5) ** 1.2) + sm(1.6, 5, r) * 130 * fb(x * .004, y * .004, 31, 4); f = (fb(x * .06, y * .06, 4, 3) - .5) * 1.6 + (fb(x * .5, y * .5, 9, 2) - .5) * .22; ter = np.floor((x * .5 + y * .8 + 6 * np.sin(x * .03)) / 11) * .28; return f + ter * .15 + m
def basin(near=0.):
    terrain(bh, (-700, 700), (-160, 1500), 480, 480, snow=True, cy=40., px_=2.0); ok = lambda X, Y: (np.hypot(X * .92, Y - 60) > 105) & (np.hypot(X + 30, Y + 96) > 52) & (fb(X * .03, Y * .03, 8, 2) > .45)
    scatter("f", bh, spots(1500, (-330, 330), (-110, 380), ok, 3), 8.5, "web", True, 2); rn = random.Random(5); P = []
    while len(P) < 34:
        x, y = rn.gauss(0, 30), 62 + rn.gauss(0, 24)
        if all((x - a) ** 2 + (y - b) ** 2 > 90 for a, b in P) and abs(x - 7 - y * .04) > 4.5: P.append((x, y))
    for i, (x, y) in enumerate(P): hut(x, y, float(bh(x, y)) - .15, (i * 47) % 70 - 35, 1.0 + .15 * (i % 3), True, True)
    for i, (x, y) in enumerate(((-24, 38), (20, 45), (-8, 90), (33, 74), (-38, 70), (2, 40), (14, 96))): z = float(bh(x, y)); frod(nm("po"), (x, y, z), (x, y, z + 6.5), .14, "wood"); fbox(nm("px"), (x, y, z + 6), (2.0, .12, .14), "wood", bevel=0)
    for k in range(60): y = -20 + k * 3; x = 7 + y * .04; fbox(nm("sl"), (x, y, float(bh(x, y)) + .05), (2.6, .35, .14), "wood", rot=(0, 0, .04), bevel=0)      # 철길
    for d in (-.75, .75): [frod(nm("ra"), (7 + y * .04 + d, y, float(bh(7 + y * .04, y)) + .17), (7 + (y + 3) * .04 + d, y + 3, float(bh(7 + (y + 3) * .04, y + 3)) + .17), .07, "gun", verts=5) for y in range(-20, 160, 3)]
def s_vil(): basin(); return dict(cam=((-30, -96, 40), (2, 66, 6), 35), a=dict(hz=V((900, 5200, 40)), c=V((0, 62, 1)), chi=V((-24, 38, 4))))
def s_top():
    basin(); a = {f"r{i}": V((math.cos(6.2832 * i / 24) * 62, 62 + math.sin(6.2832 * i / 24) * 56, float(bh(math.cos(6.2832 * i / 24) * 62, 62 + math.sin(6.2832 * i / 24) * 56)) + .5)) for i in range(24)}; a.update({f"e{i}": V((math.cos(6.2832 * i / 8 + .3) * 150, 62 + math.sin(6.2832 * i / 8 + .3) * 135, float(bh(math.cos(6.2832 * i / 8 + .3) * 150, 62 + math.sin(6.2832 * i / 8 + .3) * 135)) + 1)) for i in range(8)})
    return dict(cam=((0, -135, 178), (0, 56, 0), 38), a=dict(hz=V((0, 9000, 215)), c=V((0, 62, 1)), **a))
def bagwall(x0, x1, y, g, rows=3, seed=1):
    """울퉁불퉁한 모래주머니 담(위에 눈)"""
    k = 0
    for r_ in range(rows):
        n = int((x1 - x0) / .46)
        for i in range(n):
            x = x0 + (i + .5 * (r_ % 2)) * .46; z = float(g(x, y)) + .12 + r_ * .19; k += 1; q = seed * 100 + k; M = T3(x, y + .03 * math.sin(k * 2.1), z) @ E(3 * math.sin(k), 4 * math.sin(k * 1.7), 6 * math.sin(k * 2.9)); nets(nm("bg"), lambda p: rbox(p, M, (.25, .15, .095), .085) - .022 * vn(p * 9 + q) - .012 * vn(p * 26 + q), (x - .34, y - .27, z - .16), (x + .34, y + .27, z + .16), "bag", .024)
            if r_ == rows - 1: nets(nm("bs"), lambda p: ell(p, M @ T3(0, 0, .10), (.25, .15, .05)) - .02 * vn(p * 8 + q), (x - .34, y - .27, z), (x + .34, y + .27, z + .24), "snow", .03)
def s_tr():
    """눈 덮인 참호: 모래주머니 담 뒤의 병사 셋"""
    g = lambda x, y: (fb(np.asarray(x) * .7, np.asarray(y) * .7, 3, 3) - .5) * .30 + (fb(np.asarray(x) * 3, np.asarray(y) * 3, 6, 2) - .5) * .05 - .02 * np.clip(np.asarray(y, float), 0, 60) + sm(40, 260, np.asarray(y, float)) * (16 + 100 * fb(np.asarray(x) * .012, np.asarray(y) * .012, 24, 5) ** 1.2) + sm(260, 900, np.asarray(y, float)) * 120 * fb(np.asarray(x) * .004, np.asarray(y) * .004, 34, 4)
    terrain(g, (-300, 300), (-7, 1100), 420, 420, snow=True, px_=2.4); scatter("f", g, spots(800, (-190, 190), (46, 320), lambda X, Y: fb(X * .04, Y * .04, 3, 2) > .46, 5), 7.5, "web", True); bagwall(-2.9, 3.3, 1.05, g)
    for i, (x, y) in enumerate(((-4.2, 7), (-1.4, 8.6), (1.6, 7.4), (4.4, 9), (7, 7.6), (-6.6, 9))):                                                                    # 철조망 말뚝
        z = float(g(x, y)); frod(nm("wp"), (x, y, z - .2), (x + .06, y, z + 1.05), .045, "wood", verts=7)
        if i < 4: x2, y2 = ((-1.4, 8.6), (1.6, 7.4), (4.4, 9), (7, 7.6))[i]; [frod(nm("ww"), (x, y, z + h), (x2, y2, float(g(x2, y2)) + h), .010, "gun", verts=4) for h in (.35, .7, 1.0)]
    aim = pose(pel=(-.1, 0, .72), hip=(16, 0, 0), chest=(16, 0, 0), head=(-14, 0, 0), fl=(.28, .14, .06), fr=(-.30, -.14, .06), kl=(1, .1, .6), kr=(1, -.1, 0), hl=(.55, .08, 1.10), hr=(.26, -.12, 1.08), el=(0, 1, -1), er=(0, -1, -1)); hold = pose(hip=(4, 0, 0), chest=(8, 0, 0), hl=(.30, .16, 1.10), hr=(.24, -.18, 1.02)); look = pose(hip=(6, 0, 0), chest=(8, 0, 0), head=(-4, 0, 14), hl=(.36, .11, 1.56), hr=(.34, -.10, 1.57), el=(.2, 1, -.5), er=(.2, -1, -.5))
    for i, (x, k, w, yaw) in enumerate(((-.98, aim, WIN, 92), (.10, look, WIN2, 84), (1.16, aim, WIN3, 96))):
        y = .05; z = float(g(x, y)) - (0 if i == 1 else .0); q = person(nm("s"), k, w, ("belt", "pack") if i == 2 else ("belt", "scarf") if i == 1 else ("belt",), M=T3(x, y, z) @ E(0, 0, yaw), res=.013)
        if i != 1: arm(q, "aim", nm("rf"))
    crate(-2.6, -1.0, float(g(-2.6, -1.0)), 25); crate(2.7, -.9, float(g(2.7, -.9)), -15); return dict(cam=((.12, -5.3, 2.2), (.12, 5, 1.62), 34), a=dict(hz=V((300, 5200, 2.15)), s0=V((-.98, .05, 1.5)), s1=V((.1, .05, 1.8)), s2=V((1.16, .05, 1.5))))
def tank():
    """1950년대 전차(개략, 특정 모델·표시 없음)"""
    r = empty(nm("tk"), (0, 0, 0)); c, d = "uni", "uni2"; q = F.link(nm("hu"), [(x, y, z) for x, z, w in ((-3.0, .95, 1.35), (-3.1, 1.55, 1.45), (1.9, 1.75, 1.45), (3.1, 1.15, 1.25), (2.6, .60, 1.2), (-2.7, .55, 1.2)) for y in (-w, w)], [(i * 2, i * 2 + 1, (i * 2 + 3) % 12, (i * 2 + 2) % 12) for i in range(6)] + [(0, 2, 4, 6, 8, 10), (11, 9, 7, 5, 3, 1)], c, par=r)
    for s in (-1, 1):
        fbox(nm("fe"), (-.1, s * 1.62, 1.46), (6.2, .62, .08), c, r, bevel=.01); fbox(nm("bx"), (-1.7, s * 1.66, 1.68), (1.5, .5, .36), d, r); fbox(nm("bx"), (.5, s * 1.66, 1.64), (1.1, .46, .28), d, r); P = []
        for a, b, n, f in ((-2.5, 2.4, 13, lambda u: (-2.5 + 4.9 * u, 1.30)), (0, 0, 5, lambda u: (2.55 + .42 * math.sin(math.pi * u), .88 + .42 * math.cos(math.pi * u))), (0, 0, 13, lambda u: (2.1 - 4.3 * u, .10)), (0, 0, 5, lambda u: (-2.6 - .40 * math.sin(math.pi * u), .52 - .40 * math.cos(math.pi * u) + .36 * u))): P += [f(k / n) for k in range(n)]
        for k, (x, z) in enumerate(P): x2, z2 = P[(k + 1) % len(P)]; fbox(nm("tr"), ((x + x2) / 2, s * 1.62, (z + z2) / 2), (math.hypot(x2 - x, z2 - z) * .82, .56, .09), "gun", r, rot=(0, -math.atan2(z2 - z, x2 - x), 0), bevel=0)
        for i in range(6): fcyl(nm("wl"), (-1.95 + i * .78, s * 1.62, .48), .36, .42, d, "Y", r, 20); fcyl(nm("wh"), (-1.95 + i * .78, s * 1.85, .48), .13, .06, c, "Y", r, 12)
        for x, z in ((2.5, .88), (-2.55, .88)): fcyl(nm("ws"), (x, s * 1.62, z), .34, .40, d, "Y", r, 16)
        fcyl(nm("li"), (2.75, s * .85, 1.42), .13, .1, "lamp", "X", r, 14)
    t = empty(nm("tu"), (0, 0, 0)); nets(nm("tt"), lambda p: smin(ell(p, T3(-.1, 0, .42), (1.55, 1.12, .55)), rbox(p, T3(-1.35, 0, .52), (.55, .72, .30), .12), .25), (-2.2, -1.3, -.1), (1.6, 1.3, 1.1), c, .06); bpy.data.objects[-1] if False else None
    [setattr(o, "parent", t) for o in bpy.data.objects if o.name.startswith("tt") and o.parent is None]; frod(nm("gn"), (1.25, 0, .45), (4.6, 0, .62), .085, c, t, .07, 14); frod(nm("mz"), (4.45, 0, .61), (4.85, 0, .63), .13, d, t, None, 14); fbox(nm("mn"), (1.35, 0, .46), (.4, .9, .5), d, t, bevel=.06); fcyl(nm("ha"), (-.35, .42, 1.0), .34, .14, d, "Z", t, 18); fcyl(nm("ha"), (-.35, -.42, 1.0), .34, .14, d, "Z", t, 18); frod(nm("an"), (-1.4, .6, .8), (-1.5, .6, 2.9), .015, "gun", t, verts=4); person(nm("cm"), pose(hl=(.3, .25, 1.05), hr=(.3, -.25, 1.05)), WIN, ("scarf",), M=T3(-.35, .42, .02), res=.02); [setattr(o, "parent", t) for o in bpy.data.objects if o.name.startswith("cm") and o.parent is None]
    t.location = (.1, 0, 1.70); t.rotation_euler[2] = R(-7); t.parent = r; return r
def s_tank(n=32):
    """눈길을 따라 오는 전차 행렬(보는 이 오른쪽 앞으로)"""
    def g(x, y): x, y = np.asarray(x, float), np.asarray(y, float); e = np.abs(y - .0); return (fb(x * .7, y * .7, 3, 3) - .5) * .16 + sm(2.4, 5, e) * .5 * fb(x * .3, y * .3, 5, 3) - .10 * np.exp(-((e - 1.62) / .3) ** 2) + sm(12, 120, y) * 34 * fb(x * .02, y * .02, 8, 4) + sm(120, 700, y) * 150 * fb(x * .006, y * .006, 33, 4) ** 1.1
    terrain(g, (-260, 200), (-14, 900), 460, 420, snow=True, px_=2.4); scatter("f", g, spots(700, (-190, 150), (18, 260), lambda X, Y: fb(X * .04, Y * .04, 3, 2) > .47, 5), 7.5, "web", True); rn = random.Random(2); tufts("tf", [(x, y, float(g(x, y))) for x, y in ((rn.uniform(-9, 11), rn.uniform(-8, 9)) for _ in range(420)) if abs(y) > 2.8], .32, "khaki", 5, 3)
    T = [tank() for _ in range(3)]
    def an(i):
        for k, r in enumerate(T): x = -4.6 - k * 12.5 + i * .27; r.location = (x, 0, float(g(x, 0)) - .02); r.rotation_euler = (0, R(.6 * math.sin(i * 1.3 + k)), 0)
        bpy.context.view_layer.update(); return dict(a=dict(tk=V((-4.6 + i * .27, -1.6, .2)), tk2=V((-17.1 + i * .27, -1.6, .2))))
    return dict(cam=((10.2, -9.4, 2.7), (-1.2, .8, 2.0), 38), a=dict(hz=V((-2600, 2600, 2.7))), n=n, anim=an)
def s_far(n=8):
    """눈 덮인 등성이를 넘어 멀어지는 긴 행렬"""
    def g(x, y): x, y = np.asarray(x, float), np.asarray(y, float); return (fb(x * .7, y * .7, 3, 3) - .5) * .22 + 5.5 * sm(2, 30, y) - .02 * x + 1.4 * np.sin(x * .09 + .5) * sm(4, 26, y) - sm(31, 60, y) * 9 + sm(70, 500, y) * 130 * fb(x * .008, y * .008, 33, 4) ** 1.1
    terrain(g, (-260, 260), (-10, 900), 460, 420, snow=True, px_=2.3, cy=16.); scatter("f", g, spots(420, (-160, 160), (70, 330), lambda X, Y: fb(X * .04, Y * .04, 3, 2) > .47, 5), 7.5, "web", True); rn = random.Random(2); tufts("tf", [(x, y, float(g(x, y))) for x, y in ((rn.uniform(-9, 9), rn.uniform(-8, 12)) for _ in range(300))], .30, "khaki", 5, 3); W1 = dict(top="khaki", bot="khaki", boot="boot", hat="beanie", nape=-.19, hatc="khaki", hem=.12); W2 = dict(top="bag", bot="khaki", boot="boot", hat="beanie", nape=-.19, hatc="bag", hem=.12)
    def path(s, o=0.): x = 9 - s * .86; y = 13 + s * .52 + 1.2 * math.sin(s * .2) + o * .5; return x, y, float(g(x, y)), 149
    def an(i): hide_cached(); march("e", path, 26, 1.25, 8, .33, (W1, W2), (("pack",), (), ("belt",)), .026, .6, i); return {}
    return dict(cam=((2.2, -9.5, 3.4), (-.8, 16, 4.1), 40), a=dict(hz=V((300, 5200, 3.4))), n=n, anim=an)
def s_mus():
    """기념관(개략)과 찾아온 사람들"""
    g = lambda x, y: (fb(np.asarray(x) * .6, np.asarray(y) * .6, 3, 3) - .5) * .10 + sm(24, 200, np.asarray(y, float)) * (6 + 60 * fb(np.asarray(x) * .014, np.asarray(y) * .014, 24, 5) ** 1.2) + sm(200, 900, np.asarray(y, float)) * 120 * fb(np.asarray(x) * .004, np.asarray(y) * .004, 34, 4)
    terrain(g, (-300, 300), (-14, 1000), 420, 420, snow=True, px_=2.3); scatter("f", g, spots(700, (-170, 170), (34, 300), lambda X, Y: fb(X * .04, Y * .04, 3, 2) > .47, 5), 7.5, "web", True)
    fbox("b0", (1.5, 13, 2.4), (17, 9, 4.8), "wall", bevel=.05); fbox("b1", (1.5, 13, 5.1), (18.4, 10.4, .6), "steel", bevel=.05); fbox("b2", (1.5, 13, 5.47), (18.2, 10.2, .16), "snow", bevel=.05); fbox("b3", (-6.6, 9.6, 3.6), (3.2, 3.0, 7.2), "brickw", bevel=.05); fbox("b4", (-6.6, 9.6, 7.27), (3.3, 3.1, .16), "snow", bevel=.05); fbox("bz", (1.5, 8.1, .16), (18, 1.8, .32), "rock", bevel=.03)
    for i in range(6): fbox(nm("gl"), (-3.0 + i * 2.35, 8.47, 2.35), (1.95, .08, 3.3), "winl" if i in (2, 3) else "glass", bevel=0); [fbox(nm("gm"), (-3.0 + i * 2.35 + q, 8.42, 2.35), (.07, .06, 3.3), "dark", bevel=0) for q in (-.98, 0, .98)]; fbox(nm("gh"), (-3.0 + i * 2.35, 8.42, 3.1), (1.95, .06, .07), "dark", bevel=0)
    for i in range(7): fcyl(nm("co"), (-4.2 + i * 2.35, 7.7, 2.5), .16, 4.7, "wall", verts=14)
    for i in range(18): x = -3.4 + i * .5; fbox(nm("pv"), (.4 + (i % 3 - 1) * 1.15, -7 + (i // 3) * 2.4, float(g(0, -7 + (i // 3) * 2.4)) + .06), (1.08, 2.3, .08), "wall", bevel=.02)
    ci = (dict(top="red", bot="denim", hat="beanie", nape=-.19, hatc="cream", boot="boot", hem=.12), dict(top="denim", bot="dark", hat="hair", nape=-.19, hatc="hair", boot="boot", hem=.14), dict(top="mustard", bot="denim", hat="beanie", nape=-.19, hatc="teal", boot="boot", hem=.10), dict(top="khaki", bot="dark", hat="cap", hatc="khaki", boot="boot", hem=.16))
    for i, (x, y, a, sc_, f) in enumerate(((-.55, -.4, 82, .72, .1), (.15, -.7, 88, 1.0, .6), (.95, -.3, 97, .97, .35), (2.9, 3.2, 70, .96, .8))): person(nm("v"), walk(f, .24), ci[(2, 1, 0, 3)[i]], ("scarf",) if i != 1 else (), M=T3(x, y, float(g(x, y)) + .08) @ E(0, 0, a) @ Matrix.Scale(sc_, 4), res=.014)
    [pine(x, y, float(g(x, y)), h, 60 + i, "web", True) for i, (x, y, h) in enumerate(((-8.5, 4.5, 4.6), (7.8, 4.2, 4.2), (10.6, 7, 5.4), (-11.5, 9, 6)))]; return dict(cam=((.4, -8.6, 2.3), (.5, 8, 2.9), 32), a=dict(hz=V((300, 5200, 2.3)), b=V((3, 8.2, 3.4))))
def s_smem():
    """눈 쌓인 추모돌, 국화를 놓은 사람들"""
    g = lambda x, y: (fb(np.asarray(x) * .7, np.asarray(y) * .7, 3, 3) - .5) * .22 - .03 * np.clip(np.asarray(y, float), 0, 60) + sm(30, 260, np.asarray(y, float)) * (12 + 90 * fb(np.asarray(x) * .013, np.asarray(y) * .013, 24, 5) ** 1.2) + sm(260, 900, np.asarray(y, float)) * 120 * fb(np.asarray(x) * .004, np.asarray(y) * .004, 34, 4)
    terrain(g, (-300, 300), (-9, 1100), 420, 420, snow=True, px_=2.4); scatter("f", g, spots(700, (-180, 180), (36, 320), lambda X, Y: fb(X * .04, Y * .04, 3, 2) > .47, 5), 7.5, "web", True)
    fbox("m0", (1.1, 1.9, .12), (2.7, 1.6, .26), "rock", bevel=.03); fbox("m1", (1.1, 1.9, .36), (2.0, 1.1, .26), "wall", bevel=.03); nets("m2", lambda p: rbox(p, T3(1.1, 1.9, 1.52), (.64, .20, 1.06), .08) - .05 * vn(p * 3.2) - .02 * vn(p * 11), (.2, 1.4, .4), (2.0, 2.4, 2.9), "wall", .022); fbox("m3", (1.1, 1.66, 1.6), (.74, .03, 1.1), "steel", bevel=0); nets("m4", lambda p: ell(p, T3(1.1, 1.9, 2.62), (.72, .28, .13)) - .05 * vn(p * 5), (.2, 1.4, 2.3), (2.0, 2.4, 2.95), "snow", .025); nets("m5", lambda p: ell(p, T3(1.1, 1.9, .5), (1.15, .66, .10)) - .05 * vn(p * 5), (-.2, 1.1, .3), (2.4, 2.7, .75), "snow", .03)
    for i in range(24): x, y = .25 + (i % 12) * .155 + .05 * math.sin(i * 2.3), 1.02 - .14 * (i // 12) + .03 * math.sin(i * 1.7); [fbox(nm("fs"), (x + .05 * q, y - .02, .30), (.02, .16, .03), "grass", rot=(0, 0, q * .7), bevel=0) for q in (-1, 1)]; fball(nm("fl"), (x, y - .03, .36), .078, "cream", None, (1, 1, .62), seg=8); fball(nm("fc"), (x, y - .06, .385), .03, "mustard", None, seg=6)
    ci = (dict(top="dark", bot="dark", boot="boot", hat="hair", nape=-.19, hatc="hair", hem=.16), dict(top="denim", bot="dark", boot="boot", hat="hair", nape=-.19, hatc="hair", hem=.14), dict(top="khaki", bot="denim", boot="boot", hat="beanie", nape=-.19, hatc="wall", hem=.12)); bow = pose(hip=(3, 0, 0), chest=(6, 0, 0), head=(30, 0, 0), hl=(.20, .03, .92), hr=(.21, -.03, .94), el=(-.4, 1, -.3), er=(-.4, -1, -.3))
    for i, (x, y) in enumerate(((-1.05, .1), (-.15, -.4), (-1.22, -.78))): person(nm("v"), bow, ci[i], ("scarf",) if i else (), M=T3(x, y, float(g(x, y))) @ E(0, 0, 62 - 6 * i) @ Matrix.Scale((1, .95, .80)[i], 4), res=.013)
    return dict(cam=((-.2, -5.6, 1.85), (.1, 9, 1.55), 36), a=dict(hz=V((300, 5200, 1.85)), st=V((1.1, 1.7, 1.6))))
SH = dict(vil=s_vil, top=s_top, tr=s_tr, tank=s_tank, far=s_far, mus=s_mus, smem=s_smem)
if __name__ == "__main__":
    for k_, f_ in list(SH.items()): SH[k_] = (lambda f=f_: {"pow": 2.6, "amb": .22, **f()})
    main(SH, sun=V((1, -.35, .50)).normalized(), spp=40)
