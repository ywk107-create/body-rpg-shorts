"""MD112 비행운 3D: 특정 기종이 아닌 쌍발 여객기(개략)·엔진 단면·그을음에 자라는 얼음 결정·입김 부는 사람(겨울 들판).
사용: MIL_GPU=OPTIX <bpy python> mil/assets_px_contrail.py <샷,…> out/px3_md112   (jet0~3 앞 3/4, top0~1 아래에서 본 작은 비행기, eng, ice00~29, icf0~5, man0~5, hill)"""
from assets_px_lib import *

def liner():
    r = empty("jet", (0, 0, 0)); rad = lambda x: 1.0 * (max(0, (10.3 - x) / 3.6) ** .52 if x > 6.7 else 1 if x > -4 else 1 - ((-4 - x) / 7) ** 1.35 * .86)
    for i, (a, b, c) in enumerate(((10.25, 8.4, "white"), (8.4, 4, "white"), (4, -.5, "white"), (-.5, -4.6, "white"), (-4.6, -8, "white"), (-8, -10.8, "secb"))):
        xs = [a + (b - a) * q / 8 for q in range(9)]; lathe(f"fus{i}", [(x, max(.05, rad(x))) for x in xs], c, r, n=28, z=0)
    lathe("belly", [(x, max(.05, rad(x)) * 1.012) for x in np.linspace(9.6, -9, 22)], "steel", r, n=14, a0=205, a1=335, caps=False)
    for s in (-1, 1):
        for i in range(24):
            x = 7.2 - i * .56
            if abs(x - 1.9) > .2: q = rad(x); box(f"w{s}{i}", (x, s * q * .985, q * .20), (.20, .05, .26), m("burnt"), r, bevel=0)
        for x in (7.9, -7.0): box(f"dr{s}{x}", (x, s * rad(x) * .985, .02), (.42, .05, .95), m("steel"), r, bevel=0)
        prism(f"cw{s}", [(9.42, s * .10, .56), (8.75, s * .10, .84), (8.62, s * .66, .62), (9.12, s * .62, .38)], (0, 0, .05), "burnt", r)
        W_ = [(2.7, s * .7, -.45), (-1.7, s * .7, -.45), (-2.0, s * 4.0, -.25), (-3.5, s * 9.8, .25), (-2.5, s * 9.8, .25)]; slab(f"wing{s}", W_, .22, "steel", r); slab(f"flap{s}", [(-1.35, s * 1.0, -.28), (-1.85, s * 1.0, -.28), (-3.45, s * 9.0, .32), (-3.1, s * 9.0, .32)], .10, "dark", r); slab(f"lead{s}", [(2.72, s * .72, -.36), (2.4, s * .72, -.36), (-2.55, s * 9.7, .36), (-2.42, s * 9.7, .36)], .12, "white", r)
        prism(f"wl{s}", [(-2.5, s * 9.8, .2), (-3.5, s * 9.8, .2), (-4.0, s * 10.2, 1.6), (-3.5, s * 10.2, 1.6)], (0, s * .1, 0), "secb", r); slab(f"stab{s}", [(-8.2, s * .3, .25), (-9.6, s * .3, .25), (-10.9, s * 3.6, .5), (-10.2, s * 3.6, .5)], .12, "steel", r)
        y, z = s * 3.4, -1.25
        lathe(f"nac{s}", [(2.75, .56), (2.62, .70), (1.6, .76), (.2, .66), (-.4, .52)], "white", r, n=24, y=y, z=z); lathe(f"lip{s}", [(2.78, .57), (2.66, .715), (2.45, .735)], "sec", r, n=24, y=y, z=z, caps=False); lathe(f"fan{s}", [(2.77, .55), (2.74, .55)], "burnt", r, n=24, y=y, z=z); lathe(f"spin{s}", [(2.95, .03), (2.75, .18)], "sec", r, n=12, y=y, z=z)
        lathe(f"core{s}", [(-.4, .44), (-1.05, .30)], "dark", r, n=20, y=y, z=z); lathe(f"plug{s}", [(-1.0, .2), (-1.5, .04)], "steel", r, n=12, y=y, z=z); prism(f"pyl{s}", [(1.7, y - .08, -.55), (-1.0, y - .08, -.55), (-1.4, y - .08, -.25), (.9, y - .08, -.25)], (0, .16, 0), "white", r)
    fin("tail", [(-7.2, .75), (-9.9, .45), (-11.3, 4.4), (-10.0, 4.4)], 0, .22, "secb", r); fin("rud", [(-9.55, .6), (-10.0, .5), (-11.35, 4.3), (-10.95, 4.3)], 0, .26, "white", r); return r
def s_jet(roll):
    r = liner(); r.rotation_euler = (R(roll), R(-2), 0); upd(); Q_ = lambda *v: r.matrix_world @ Vector(v); a = dict(nose=Q_(10, 0, 0), tail=Q_(-10, 0, 0))
    for i, x in enumerate((-1.6, -8, -16, -26, -40, -60, -90, -150)): a[f"n{i}"] = Q_(x, -3.4, -1.25); a[f"f{i}"] = Q_(x, 3.4, -1.25)
    return dict(cam=((17.5, -21.5, 6.0), (.6, 0, .3), 25), a=a)
def s_top(roll, dist=70):
    r = liner(); r.rotation_euler = (R(roll), R(-3), 0); upd(); return dict(cam=((dist * .10, -dist, -dist * .22), (0, 0, 0), 36), a=dict(e=r.matrix_world @ Vector((-1.6, -3.4, -1.25)), t=Vector((-10, 0, 0))))

def s_eng():
    """엔진을 세로로 자른 개략(원리용): 앞(+X) 큰 팬 → 압축 → 연소 → 뒤 노즐"""
    r = empty("e", (0, 0, 0)); A0, A1 = 0, 180                                                              # 카메라(-Y) 쪽 반을 잘라냄
    def half(n, pf, c, z=0.0): return lathe(n, pf, c, r, n=28, a0=-90, a1=90, caps=False)
    half("cowl", [(3.0, 1.62), (2.8, 1.78), (1.4, 1.86), (-.6, 1.66), (-1.7, 1.36)], "white"); half("cin", [(3.0, 1.60), (2.7, 1.48), (.6, 1.46), (-1.7, 1.30)], "dark")
    for s in (-1, 1): prism(f"cs{s}", [(3.0, -.01, s * 1.61), (2.8, -.01, s * 1.78), (1.4, -.01, s * 1.86), (-.6, -.01, s * 1.66), (-1.7, -.01, s * 1.36), (-1.7, -.01, s * 1.27), (.6, -.01, s * 1.46), (2.7, -.01, s * 1.48)], (0, .02, 0), "sec", r)
    half("core", [(1.5, .74), (.4, .66), (-1.3, .72), (-2.3, .56), (-2.9, .46)], "steel")
    for s in (-1, 1): prism(f"cc{s}", [(1.5, -.02, s * .76), (.4, -.02, s * .70), (-1.3, -.02, s * .76), (-2.3, -.02, s * .60), (-2.9, -.02, s * .48), (-2.9, -.02, s * .42), (-2.3, -.02, s * .50), (-1.3, -.02, s * .66), (.4, -.02, s * .60), (1.5, -.02, s * .68)], (0, .02, 0), "secb", r)
    lathe("shaft", [(2.4, .10), (-2.0, .10)], "steel", r, n=12); lathe("spin", [(2.95, .02), (2.7, .20), (2.3, .34), (2.0, .36)], "white", r, n=20); lathe("plug", [(-2.0, .24), (-2.9, .20), (-3.5, .03)], "dark", r, n=16)
    for i in range(18): a = R(i * 20); b = box(f"fb{i}", (2.15, math.cos(a) * .92, math.sin(a) * .92), (.10, .20, 1.12), m("sec" if i % 2 else "steel"), r, rot=(a - R(90), 0, 0), bevel=0)
    for k in range(6):
        x = 1.25 - k * .2; q = .58 - k * .02
        for i in range(14): a = R(i * 180 / 13 - 90); box(f"cb{k}{i}", (x, math.cos(a) * (q * .68), math.sin(a) * (q * .68)), (.07, .09, q * .72), m("sec" if k % 2 else "steel"), r, rot=(a - R(90), 0, 0), bevel=0)
    for k in range(3):
        x = -1.35 - k * .24
        for i in range(12): a = R(i * 180 / 11 - 90); box(f"tb{k}{i}", (x, math.cos(a) * .40, math.sin(a) * .40), (.09, .10, .38), m("copper"), r, rot=(a - R(90), 0, 0), bevel=0)
    for s in (-1, 1): ball(f"burn{s}", (-.55, .12, s * .42), .19, "expl", r, (2.0, .8, .8))
    upd()
    return dict(cam=((.1, -9.5, .5), (-.95, 0, .05), 28), a=dict(noz=Vector((-3.0, 0, 0)), burn=Vector((-.55, 0, .42)), fan=Vector((2.1, 0, .9)), core=Vector((.7, 0, .5))))

def s_ice(i, n=30, far=False):
    """그을음 알갱이 → 물방울이 맺힘 → 육각 얼음이 자람. i=단계"""
    u = i / (n - 1); r = empty("ic", (0, 0, 0)); rn = random.Random(3)
    for k in range(16): v = Vector((rn.gauss(0, 1), rn.gauss(0, 1), rn.gauss(0, 1))).normalized() * rn.uniform(.10, .42); o = ball(f"so{k}", v, rn.uniform(.18, .27), "burnt" if k % 3 else "dark", r, seg=12)
    drops = [Vector((rn.gauss(0, 1), rn.gauss(0, 1), rn.gauss(0, 1))).normalized() for _ in range(26)]; w = min(1, u / .35); fz = max(0, (u - .32) / .68)
    for k, v in enumerate(drops):
        g = min(1, max(0, w * 1.6 - k / 26 * .6))
        if g > 0 and fz < .98: ball(f"dr{k}", v * (.52 + .02 * g), .16 * g * (1 - .3 * fz), "glass", r, seg=12)
    if fz > 0:
        for k, v in enumerate([Vector(q).normalized() for q in ((1, 0, .1), (-1, .1, 0), (.1, 1, .2), (0, -1, .1), (.1, .1, 1), (0, .1, -1), (.7, -.7, .6), (-.7, -.7, .5), (-.6, -.6, -.7), (.7, -.6, -.6), (.1, -.7, .8), (-.2, -.7, -.8))]):
            g = min(1, max(0, fz * 1.5 - k * .05)) ** .8; Ln = .35 + 1.0 * g * (1 if k < 6 else .7); ra = .10 + .26 * g * (1 if k < 6 else .7)
            if g <= 0: continue
            q = empty(f"q{k}", (0, 0, 0)); q.rotation_euler = v.to_track_quat("X", "Z").to_euler(); q.parent = r
            lathe(f"hx{k}", [(.12, ra * .30), (.12 + Ln * .45, ra), (Ln, ra * 1.02), (Ln + ra * .5, ra * .55)], "snow", q, n=6, smooth=False); lathe(f"hr{k}", [(Ln * .62, ra * .96), (Ln * .62 + .05, ra * 1.03), (Ln * .62 + .10, ra * .98)], "sec", q, n=6, smooth=False, caps=False)
    r.rotation_euler = (R(20 + i * 2.4), R(i * 3.0), R(i * 4.2)); upd(); return dict(cam=((0, -9, .6), (0, 0, 0), 40 if not far else 11), a=dict(c=Vector((0, 0, 0))))
def s_icf(i): return s_ice([4, 9, 16, 22, 26, 29][i], far=True)

def man(open_=0.0):
    """방한모·목도리·누비 점퍼 입은 옆모습(오른쪽 봄)"""
    r = empty("man", (0, 0, 0))
    blob("face", [((0, 0, 0), .100, (1.05, .80, 1.18)), ((.045, 0, -.055), .070, (1, .82, 1)), ((.085, 0, -.105), .030, (1, 1, .85)), ((.095, 0, .045), .028, (.9, 1.9, .7)), ((.113, 0, .012), .0165, (1, .9, 1.5)), ((.128, 0, -.012), .0175, (1.05, 1, .85)), ((.105, .0, -.045 + .004 * open_), .0165, (1, 1.6, .55)), ((.100, .0, -.068 - .012 * open_), .0165, (1, 1.5, .6)), ((.055, -.055, -.02), .034, (1, .8, 1)), ((-.03, 0, -.13), .062, (1, 1, 1.4))], "skin", r, vox=.006, smooth=4)
    ball("eye", (.088, -.036, .020), .0085, "burnt", r, (1.5, 1, .8)); rod("brow", (.074, -.050, .043), (.106, -.030, .046), .0055, "burnt", r); ball("mouth", (.112, -.006, -.057 - .004 * open_), .0125, "burnt", r, (.9, 1.5, .35 + .5 * open_)); ball("cheek", (.066, -.066, -.030), .016, "copper", r, (1, .35, .8))
    for k in range(9): a = k / 8; torus(f"kn{k}", (-.012 - .010 * a, 0, .060 + .100 * a), .108 * math.sqrt(max(.03, 1 - (a * .93) ** 2)), .0105, "navy" if k not in (3, 4) else "secb", r, (0, R(-6), 0), (1.03, .86, 1))
    torus("cuff", (-.010, 0, .052), .111, .020, "navy", r, (0, R(-6), 0), (1.02, .86, 1.1)); ball("pom", (-.032, 0, .182), .034, "white", r); blob("flap", [((-.022, -.080, .015), .042, (.8, .35, 1.1)), ((-.018, -.080, -.045), .032, (.75, .35, 1.1))], "navy", r, vox=.006)
    for k, (z, w, x) in enumerate(((-.165, .100, -.015), (-.195, .118, -.012), (-.228, .130, -.015))): torus(f"sc{k}", (x, 0, z), w, .028, "red" if k != 1 else "white", r, (R(4 * (k - 1)), R(8 - 5 * k), 0), (1, .86, 1))
    prism("sce", [(.07, -.115, -.23), (.13, -.100, -.23), (.17, -.13, -.47), (.10, -.145, -.48)], (0, -.022, 0), "red", r)
    for k in range(4): rod(f"fr{k}", (.108 + k * .018, -.15, -.475), (.106 + k * .020, -.152, -.515), .006, "red", r)
    for k in range(6): torus(f"ja{k}", (-.045 + .004 * k, 0, -.29 - k * .085), .105 + .012 * min(k, 3), .050, "brick", r, (0, 0, 0), (1.05, 1.35, 1.0))
    blob("core", [((-.045, 0, -.32 - k * .1), .115 + .006 * k, (1.05, 1.35, .9)) for k in range(5)], "brick", r, vox=.02)
    for k in range(7): u = k / 6; torus(f"ar{k}", (-.055 + .13 * u * u, -.205 - .010 * u, -.29 - .066 * k), .046 - .006 * u, .029, "brick", r, (0, R(-24 * u), 0), (1.15, 1.0, 1.0))
    for k in range(5): box(f"zip{k}", (.168 + k * .004, -.02, -.34 - k * .085), (.012, .012, .05), m("steel"), r, bevel=0)
    ball("glove", (.085, -.215, -.735), .052, "dark", r, (1.1, .8, 1.2)); torus("cuffg", (.078, -.215, -.70), .040, .016, "white", r, (0, R(-24), 0)); return r
def s_man(o): r = man(o); r.rotation_euler = (0, R(-3 - 4 * o), R(-14)); upd(); return dict(cam=((.10, -2.6, .02), (.13, 0, -.055), 50), a=dict(mouth=r.matrix_world @ Vector((.128, -.02, -.055))))

def pine(x, y, h, seed, z=0.0):
    rn = random.Random(seed); cyl(f"tk{seed}", (x, y, z + h * .1), h * .03, h * .25, m("dark"), verts=6)
    for k in range(5): q = k / 5; cyl(f"pi{seed}{k}", (x, y, z + h * (.22 + q * .68)), h * .21 * (1 - q * .8), h * .26, m("grass" if k % 2 else "brick"), verts=9, r2=.01).rotation_euler[2] = rn.uniform(0, 1); cyl(f"ps{seed}{k}", (x + .02 * h, y, z + h * (.265 + q * .68)), h * .15 * (1 - q * .8), h * .17, m("snow"), verts=9, r2=.005)
def house(x, y, s=1.0, rot=0.0):
    r = empty("ho", (0, 0, 0)); box("wall", (0, 0, 1.1), (4.2, 3, 2.2), m("bag"), r, bevel=0)
    for k in range(6): box(f"lg{k}", (0, -1.53, .25 + k * .36), (4.3, .08, .05), m("dark"), r, bevel=0)
    for s_ in (-1, 1): prism(f"rf{s_}", [(-2.5, s_ * 2.0, 2.0), (2.5, s_ * 2.0, 2.0), (2.5, 0, 3.5), (-2.5, 0, 3.5)], (0, 0, .28), "snow", r)
    prism("gab", [(2.1, -1.5, 2.2), (2.1, 1.5, 2.2), (2.1, 0, 3.35)], (.05, 0, 0), "bag", r); box("win", (-.9, -1.56, 1.25), (.9, .08, .8), m("lamp"), r, bevel=0); box("winx", (-.9, -1.62, 1.25), (.06, .04, .8), m("dark"), r, bevel=0); box("winy", (-.9, -1.62, 1.25), (.9, .04, .06), m("dark"), r, bevel=0); box("dor", (.9, -1.56, .85), (.8, .08, 1.7), m("dark"), r, bevel=0); box("chim", (-1.2, .5, 3.6), (.5, .5, 1.3), m("rock"), r); box("chs", (-1.2, .5, 4.3), (.6, .6, .12), m("snow"), r)
    r.location = (x, y, 0); r.scale = (s,) * 3; r.rotation_euler[2] = rot
def fence(x0, y0, x1, y1, n):
    for i in range(n + 1): u = i / n; x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u; cyl(f"fp{x0}{i}", (x, y, .45), .06, 1.2, m("dark"), verts=6); cyl(f"fs{x0}{i}", (x, y, 1.08), .09, .08, m("snow"), verts=6)
    for z in (.5, .85): rod(f"fr{x0}{z}", (x0, y0, z), (x1, y1, z), .035, "dark")
def s_wood():
    """입김 장면 배경: 눈 덮인 숲"""
    snowfield(11, .8)
    for i in range(16): pine(-9 + (i * 3.7) % 18, 7 + (i * 5 % 13) * 1.5, 4.5 + (i % 4), i)
    fence(-6, 3, 6, 4.2, 9); house(-4.2, 13, .9, R(18)); return dict(cam=((0, -9.5, 1.7), (0, 0, 2.9), 30), a=dict(hz=Vector((0, 9000, 1.7))))
def s_far(): return s_top(6, 260)
def s_hill():
    """눈 덮인 들판과 오두막(낮은 시점, 하늘이 크게)"""
    snowfield(7, .9); house(3.6, 9, 1.0, R(-24)); fence(-7, 1.5, 1.5, 3.2, 9); fence(3.0, 3.4, 9, 2.2, 6)
    for i, (x, y, h) in enumerate(((-5.5, 14, 6), (-7.8, 12, 4.8), (8.2, 13, 6.5), (10.5, 17, 7), (-3.4, 19, 6.5), (-10, 20, 8), (12, 11, 5), (.3, 24, 6))): pine(x, y, h, i)
    for i, (x, y, r) in enumerate(((-2, -1, .3), (2.6, -.4, .4), (-4, .3, .35))): SC.rock(x, y, r, i, c="rock")
    for i in range(14): SC.grass(-4 + i * .62, -2.6 + (i * 7 % 5) * .3, .45, i, 8)
    return dict(cam=((0, -9.5, 1.5), (0, 0, 3.75), 25), a=dict(hz=Vector((0, 9000, 1.5)), chim=Vector((2.3, 9.7, 4.6)), win=Vector((2.2, 8, 1.2))))

if __name__ == "__main__":
    main({**{f"jet{i}": (lambda q=q: s_jet(q)) for i, q in enumerate((-3, 0, 3, 6))}, **{f"top{i}": (lambda q=q: s_top(q)) for i, q in enumerate((8, 12))}, "eng": s_eng, **{f"ice{i:02d}": (lambda q=i: s_ice(q)) for i in range(30)}, **{f"icf{i}": (lambda q=i: s_icf(q)) for i in range(6)}, **{f"man{i}": (lambda q=i: s_man(q / 5)) for i in range(6)}, "hill": s_hill, "wood": s_wood, "far": s_far})
