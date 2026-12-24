"""MD103 DMZ 생태계 3D: 새벽 습지·두루미(걷기·날갯짓 단계)·산양·반달가슴곰·사향노루·수달·물속 단면(흰수마자·수원청개구리). 특정 장소·초소 위치가 아닌 개략 풍경.
사용: MIL_GPU=OPTIX <bpy python> mil/assets_px_dmz.py <샷,…> out/px3_md103"""
from assets_px_lib import *
def limb(name, pts, rs, c, par=None, seg=10):
    """점들을 잇는 굵기가 변하는 다리·목(공을 촘촘히 이어 붙임)"""
    P = [Vector(p) for p in pts]; b = []
    for i in range(len(P) - 1):
        n = max(2, int((P[i + 1] - P[i]).length / (min(rs[i], rs[i + 1]) * .45)))
        for k in range(n + 1): u = k / n; b.append((tuple(P[i].lerp(P[i + 1], u)), rs[i] + (rs[i + 1] - rs[i]) * u))
    return b
def feather(name, p, d, L_, w, c, up=(0, 0, 1), par=None, bend=0.0):
    """깃 한 장: 뿌리 p, 방향 d, 길이 L_, 폭 w"""
    d = Vector(d).normalized(); s = d.cross(Vector(up)).normalized(); n = s.cross(d); p = Vector(p); v = []; q = [(0, .35), (.25, .9), (.7, 1), (.92, .62), (1, .05)]
    for u, k in q: o = p + d * L_ * u + n * bend * L_ * u * u; v += [tuple(o - s * w * k / 2), tuple(o + n * w * .10 * k), tuple(o + s * w * k / 2)]
    return mesh(name, v, [(i * 3 + j, i * 3 + j + 1, i * 3 + 4 + j, i * 3 + 3 + j) for i in range(4) for j in (0, 1)], m(c), par)
def crane(ph=0.0, flap=None, neck=0.0, par=None):
    """두루미(앞 -X, 발 z=0, 키 1.5m): 흰 몸, 검은 목·셋째날개깃, 붉은 정수리. flap=None이면 접은 날개(ph=걷기 위상), 값이면 날갯짓 각(라디안)"""
    fly = flap is not None; bz = 1.02; bd = [((-.02, 0, bz), .17, (1.55, .88, .95)), ((.20, 0, bz + .01), .14, (1.4, .85, .85)), ((-.22, 0, bz + .06), .11), ((.40, 0, bz + .0), .07, (1.6, .8, .6))]; blob("body", bd, "white", par, .016, 5, .006)
    if fly: nk = [(-.26, 0, bz + .07), (-.48, 0, bz + .11), (-.72, 0, bz + .12), (-.92, 0, bz + .15)]
    else: nk = [(-.25, 0, bz + .09), (-.38, 0, bz + .22 - neck * .15), (-.36, 0, bz + .40 - neck * .5), (-.40 - neck * .25, 0, bz + .56 - neck * 1.1)]
    blob("neck", limb("n", nk, [.062, .046, .036, .036], "dark"), "dark", par, .013, 3); h = Vector(nk[-1]) + Vector((-.035, 0, .01)); dz = -neck * .8
    ball("head", tuple(h), .052, "white", par, (1.35, .85, .9)); ball("crown", (h.x + .005, 0, h.z + .032), .034, "red", par, (1.3, .8, .55)); lathe("bill", [(h.x - .055, .017), (h.x - .20, .004)], "burnt", par, n=8, z=h.z - .006); [ball(f"eye{s}", (h.x - .03, s * .040, h.z + .008), .009, "dark", par, seg=8) for s in (-1, 1)]
    if fly:
        for s in (-1, 1): a = [(.38, s * .05, bz), (.75, s * .05, bz - .02), (1.12, s * .05, bz + .0)]; blob(f"leg{s}", limb("l", a, [.028, .016, .013], "dark"), "dark", par, .009, 2); rod(f"toe{s}", a[-1], (1.26, s * .05, bz + .02), .010, "dark", par)
        for s in (-1, 1):                                                                       # 어깨→팔꿈치→손목→끝: 안쪽은 flap, 바깥은 뒤따라 늦게
            f1, f2 = flap * .75, flap * 1.15 - .28 * math.cos(flap * 1.8); q0 = Vector((-.12, s * .11, bz + .08)); q1 = q0 + Vector((-.10, s * .46 * math.cos(f1), .46 * math.sin(f1))); q2 = q1 + Vector((-.02, s * .42 * math.cos(f2), .42 * math.sin(f2))); q3 = q2 + Vector((.18, s * .22 * math.cos(f2), .22 * math.sin(f2)))
            blob(f"arm{s}", limb("a", [q0, q1, q2, q3], [.065, .050, .036, .018], "white"), "white", par, .013, 3); pts = [q0.lerp(q1, u) for u in np.linspace(0, 1, 9)] + [q1.lerp(q2, u) for u in np.linspace(.1, 1, 9)] + [q2.lerp(q3, u) for u in np.linspace(.2, 1, 6)]
            for i, p in enumerate(pts):
                u = i / (len(pts) - 1); up = Vector((0, -s * math.sin(f1 if u < .4 else f2), math.cos(f1 if u < .4 else f2))); out = Vector((0, s * math.cos(f2), math.sin(f2))); d = Vector((1, 0, -.05)) + out * (max(0, u - .45) * 2.6); L_ = .46 + .16 * math.sin(u * 3.1); feather(f"w{s}{i}", p, d, L_, .085, "dark" if u < .42 else "white", up, par, -.06); feather(f"c{s}{i}", p + up * .014, d, L_ * .48, .08, "snow", up, par, -.05)
    else:
        for s in (-1, 1):
            for i in range(12): u = i / 11; feather(f"w{s}{i}", (-.16 + u * .34, s * (.14 - .03 * u), bz + .12 - .05 * u), (1, -s * .05, -.20 - .10 * u), .34 - .04 * u, .10, "white" if i % 2 else "snow", (0, s, .55), par, .04)
            for i in range(9): u = i / 8; feather(f"t{s}{i}", (.16 + u * .16, s * (.11 - .07 * u), bz + .10 - .02 * i / 8), (1, 0, -.50 - .55 * u), .36, .085, "dark", (0, s, .4), par, .22)
            a = math.sin(ph + (0 if s > 0 else math.pi)) * .20; lift = max(0, math.cos(ph + (0 if s > 0 else math.pi))) * .16; hip = (.05, s * .06, bz - .10); kn = (.08 - a * .5, s * .06, .55 + lift * .8); ft = (-a - .02 + lift * .5, s * .06, .03 + lift)
            ball(f"th{s}", (.05, s * .06, bz - .15), .062, "white", par, (1, .8, 1.6)); blob(f"leg{s}", limb("l", [hip, kn, ft], [.026, .019, .014], "dark"), "dark", par, .009, 2); [rod(f"toe{s}{q}", ft, (ft[0] - .13 * math.cos(q), ft[1] + .13 * math.sin(q), ft[2] - .02 * (lift < .02)), .009, "dark", par) for q in (-.45, 0, .45, 3.0)]
def marsh(seed=3, w=0.0):
    """습지: 낮은 둔덕 + 물웅덩이(유리 재질=물, 그림 쪽에서 물결) + 갈대 + 얼음 조각"""
    n = 260; xs = np.sign(np.linspace(-1, 1, n)) * np.abs(np.linspace(-1, 1, n)) ** 1.8 * 60; ys = -8 + np.linspace(0, 1, n) ** 2.2 * 100; X, Y = np.meshgrid(xs, ys, indexing="ij"); Z = (sum(SC.noise2(X * .35 * 2 ** q + 40, Y * .5 * 2 ** q + 40, seed + q) / 2 ** (q + 1) for q in range(4)) - .47) * 1.1; Z = np.clip(Z, -.4, .55); i = np.arange(n * n).reshape(n, n)
    o = mesh("mud", np.stack([X, Y, Z], -1).reshape(-1, 3).tolist(), np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4).tolist(), m("soil")); o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); box("water", (0, 40, w - .5), (160, 120, 1.0), m("glass"), bevel=0); rn = random.Random(seed)
    zz = lambda x, y: float(Z[np.abs(xs - x).argmin(), np.abs(ys - y).argmin()]); reeds = []
    with Proto() as p:
        for k in range(11): a = rn.uniform(0, 6.28); r = rn.uniform(0, .16); x, y = r * math.cos(a), r * math.sin(a); h = rn.uniform(.9, 1.5); q = rn.uniform(.05, .28); rod(f"st{k}", (x, y, 0), (x + q, y, h), .010, "soil" if k % 3 else "bag", r2=.006, verts=5); lathe(f"pl{k}", [(0, .004), (.06, .030), (.22, .006)], "bag", None, n=5); o = bpy.context.scene.objects[f"pl{k}"]; o.rotation_euler = (0, R(-62), 0); o.location = (x + q, y, h - .03)
    for k in range(190):
        x, y = rn.uniform(-9, 9) * (1 + max(0, k - 80) * .02), rn.uniform(2.2, 34); z = zz(x, y)
        if z > w - .06: p.at((x, y, max(z, w) - .05), rn.uniform(-.5, .5), rn.uniform(.7, 1.15))
    for k in range(26): x, y = rn.uniform(-7, 7), rn.uniform(-2, 9); z = zz(x, y); (z < w - .04) and prism(f"ice{k}", [(x + rn.uniform(.2, .5) * math.cos(a), y + rn.uniform(.2, .5) * math.sin(a), w) for a in np.linspace(0, 5.4, 6)], (0, 0, .035), "snow")
    return zz
SN = (.72, -.30, .46)
CM = ((-.6, -7.4, 1.55), (-.05, 0, 1.32), 47)
def s_marsh(): sun(SN); marsh(); return dict(cam=CM, a=dict(hz=Vector((9000 * .07, 9000, 1.55)), foot=Vector((0, 0, 0)), w0=Vector((-1.2, -1.5, 0))), amb=.26, sun=2.4)
def s_walk(i, n=12):
    sun((.42, -.75, .55)); r = empty("cr", (0, 0, 0)); crane(i / n * 6.2832, None, .10 + .10 * math.sin(i / n * 6.2832), r); r.scale = (1.45,) * 3; return dict(cam=CM, a=dict(foot=Vector((0, 0, 0)), head=Vector((-.6, 0, 2.2))), amb=.24, sun=2.6)
def s_fly(i, n=12):
    sun((.42, -.75, .55)); r = empty("cr", (0, 0, 0)); a = i / n * 6.2832; crane(0, .10 + .62 * math.sin(a), 0, r); r.location = (0, 0, -1.0 - .06 * math.sin(a)); r.rotation_euler = (R(4), 0, R(24)); return dict(cam=((-1.0, -6.2, -1.15), (.02, 0, .02), 50), a=dict(c=Vector((0, 0, 0)), head=Vector((-.9, -.4, .15))), amb=.30, sun=2.6)
def quad4(name, c, spec, legs, par, vox=.02, wr=.02): blob(name, spec, c, par, vox, 4, wr); [blob(f"{name}l{i}", limb("l", p, r, c), c, par, vox * .8, 3, wr * .5) for i, (p, r) in enumerate(legs)]
def crag(seed=2, top=0.0, fir=True):
    """바위 벼랑: 켜가 진 바위 덩이 + 소나무 + 뒤 골짜기"""
    rn = random.Random(seed)
    for k in range(34):
        x, y = rn.uniform(-2.6, 3.4), rn.uniform(-.7, 2.6); h = rn.uniform(.5, 1.5); w = rn.uniform(.5, 1.0); z = top - .12 * abs(x) * (x < 0) - (.55 if y < -.25 else 0) - .02 * k % .14; P = [(x + w * rn.uniform(.75, 1.1) * math.cos(a), y + w * .8 * rn.uniform(.75, 1.1) * math.sin(a), z - h - 1.2) for a in np.linspace(0, 5.5, 7)]; prism(f"rk{k}", P, (rn.uniform(-.12, .12), rn.uniform(-.1, .1), h + 1.2), "rock" if k % 4 else "conc")
    for k in range(9): SC.grass(rn.uniform(-2.2, 2.6), rn.uniform(-.2, 1.6), .22, seed * 10 + k, 8); bpy.context.scene.objects[-1].location.z += top
    if fir:
        for x, y, h in ((2.9, 1.2, 3.4), (-3.0, 1.9, 2.6), (3.9, 2.4, 4.2)): cyl(f"tk{x}", (x, y, top + h * .3 - .6), .10, h * .7, m("dark"), verts=7); [cyl(f"fi{x}{k}", (x + .05 * k, y, top - .4 + h * (.28 + k * .15)), h * .26 * (1 - k * .16), h * .24, m("grass" if k % 2 else "brick"), verts=9, r2=.02) for k in range(5)]
CA = ((-1.2, -6.2, 1.25), (-.02, 0, .62), 50)
def s_goral():
    """산양: 회갈색 털, 짧은 뿔, 흰 목, 벼랑 위"""
    sun((.60, -.55, .55)); crag(); r = empty("g", (0, 0, 0)); B = [((.05, 0, .72), .20, (1.7, .85, 1)), ((.36, 0, .74), .19, (1.2, .85, 1.05)), ((-.24, 0, .76), .18, (1.1, .85, 1.1)), *limb("n", [(-.32, 0, .86), (-.50, 0, 1.08)], [.13, .095], "")]; L4 = [([(-.24, s * .10, .62), (-.27 + .05 * s, s * .10, .34), (-.26 + .08 * s, s * .10, .05)], [.085, .048, .038]) for s in (-1, 1)] + [([(.42, s * .11, .64), (.52, s * .11, .36), (.46 - .06 * s, s * .11, .05)], [.115, .05, .038]) for s in (-1, 1)]
    quad4("gb", "bag", B, L4, r, .02, .035); blob("gh", limb("h", [(-.52, 0, 1.13), (-.70, 0, 1.03)], [.090, .050], ""), "bag", r, .014, 3, .01); blob("gt", [((-.40, 0, .90), .085, (.8, .9, 1.4)), ((-.62, 0, 1.0), .05, (1.3, .8, .7))], "white", r, .016, 3); ball("gn", (-.745, 0, 1.03), .028, "dark", r)
    for s in (-1, 1): lathe(f"hn{s}", [(0, .026), (.08, .020), (.17, .006)], "dark", r, n=8); o = bpy.context.scene.objects[f"hn{s}"]; o.location = (-.48, s * .035, 1.19); o.rotation_euler = (0, R(-58), 0); fin(f"er{s}", [(-.44, 1.16), (-.33, 1.25), (-.34, 1.13)], s * .085, .02, "bag", r); ball(f"ey{s}", (-.585, s * .072, 1.115), .015, "dark", r, seg=8)
    for q in range(4): ball(f"hf{q}", ((-.31, -.21, .46, .40)[q], (-.1, .1)[q % 2] * 1.0, .03), .048, "dark", r, (1.1, .9, .7), seg=10)
    rod("tl", (.56, 0, .82), (.66, 0, .66), .035, "dark", r); r.scale = (1.15,) * 3; return dict(cam=CA, a=dict(head=Vector((-.70, 0, 1.25)), hz=Vector((9000 * .19, 9000, 1.25))))
def forest(seed=5):
    SC.terrain(flat=5, seed=seed); rn = random.Random(seed)
    for k in range(15): x, y = rn.uniform(-7, 7), rn.uniform(2.6, 13); h = rn.uniform(5, 8); lathe(f"tr{k}", [(0, .22), (.4, .15), (h, .09)], "dark" if k % 3 else "burnt", None, n=9); o = bpy.context.scene.objects[f"tr{k}"]; o.rotation_euler = (0, R(-90 + rn.uniform(-4, 4)), 0); o.location = (x, y, -.1); [rod(f"tb{k}{q}", (x, y, h * (.45 + q * .14)), (x + rn.uniform(-1.2, 1.2), y + rn.uniform(-.4, .4), h * (.55 + q * .15)), .045, "dark", verts=6) for q in range(3)]
    for k in range(20): SC.grass(rn.uniform(-3, 3), rn.uniform(-1.4, 2.4), .35, k, 10)
    for k in range(9): SC.rock(rn.uniform(-3, 3), rn.uniform(.9, 3), rn.uniform(.1, .35), k)
    lathe("fall", [(-1.9, .17), (1.9, .20)], "burnt", None, n=12); o = bpy.context.scene.objects["fall"]; o.location = (.8, 1.5, .18); o.rotation_euler = (0, 0, R(12))
def s_bear():
    """반달가슴곰: 검은 털, 가슴의 흰 반달"""
    sun((.42, -.75, .55)); forest(); r = empty("b", (0, 0, 0)); B = [((.20, 0, .66), .32, (1.5, .95, 1.0)), ((.62, 0, .64), .30, (1, .95, 1)), ((-.22, 0, .72), .30, (1, .95, 1.05)), *limb("n", [(-.42, 0, .82), (-.62, 0, .92)], [.24, .20], "")]; L4 = [([(-.30, s * .20, .55), (-.36 - .10 * s, s * .20, .28), (-.38 - .16 * s, s * .20, .10)], [.16, .12, .11]) for s in (-1, 1)] + [([(.66, s * .19, .52), (.74 + .08 * s, s * .19, .28), (.68 + .12 * s, s * .19, .09)], [.20, .12, .11]) for s in (-1, 1)]
    quad4("bb", "dark", B, L4, r, .028, .06); blob("bh", [((-.72, -.05, .96), .185), ((-.88, -.10, .90), .10, (1.3, .9, .85))], "dark", r, .02, 4, .02); ball("bm", (-.98, -.13, .885), .070, "bag", r, (1.1, .9, .8)); ball("bn", (-1.045, -.15, .91), .032, "dark", r)
    for s in (-1, 1): ball(f"be{s}", (-.64, -.02 + s * .165, 1.11), .075, "dark", r, (.6, 1, 1)); ball(f"bi{s}", (-.835, -.09 + s * .085, .985), .017, "copper", r, seg=8)
    tube("moon", [(-.665 + .10 * (1 - math.cos(a)), .21 * math.sin(a), .66 + .16 * (1 - math.cos(a))) for a in np.linspace(-1.35, 1.35, 13)], .034, "white", r); r.rotation_euler[2] = R(28); return dict(cam=((-2.4, -5.4, 1.15), (-.05, 0, .72), 47), a=dict(head=Vector((-.7, -.45, 1.15)), hz=Vector((9000 * .42, 9000, 1.15))))
def s_musk():
    """사향노루: 작은 몸, 엉덩이가 높고 뿔 없이 송곳니"""
    sun((.60, -.55, .55)); crag(6, 0, True); r = empty("m", (0, 0, 0)); B = [((.05, 0, .52), .14, (1.6, .85, 1)), ((.26, 0, .57), .155, (1.1, .85, 1.05)), ((-.16, 0, .50), .125, (1.1, .85, 1.05)), *limb("n", [(-.22, 0, .57), (-.34, 0, .76)], [.085, .06], "")]; L4 = [([(-.16, s * .07, .42), (-.18 + .03 * s, s * .07, .22), (-.17 + .06 * s, s * .07, .04)], [.055, .028, .023]) for s in (-1, 1)] + [([(.31, s * .08, .50), (.42, s * .08, .27), (.34 - .05 * s, s * .08, .04)], [.10, .034, .024]) for s in (-1, 1)]
    quad4("mb", "soil", B, L4, r, .015, .02); blob("mh", limb("h", [(-.36, 0, .80), (-.50, 0, .735)], [.062, .032], ""), "soil", r, .011, 3); ball("mn", (-.53, 0, .735), .018, "dark", r); rn = random.Random(3); [ball(f"sp{k}", (rn.uniform(-.12, .36), -.128 + rn.uniform(0, .012), rn.uniform(.46, .66)), .017, "bag", r, (1.4, .5, .9), seg=8) for k in range(14)]
    for s in (-1, 1): fin(f"er{s}", [(-.36, .84), (-.30, .985), (-.26, .83)], s * .055, .016, "soil", r); ball(f"ey{s}", (-.405, s * .053, .805), .013, "dark", r, seg=8); rod(f"tk{s}", (-.475, s * .022, .715), (-.462, s * .024, .645), .009, "white", r, r2=.002, verts=6)
    r.scale = (1.55,) * 3; return dict(cam=((-1.1, -6.0, 1.35), (.02, 0, .72), 50), a=dict(head=Vector((-.62, 0, 1.35)), hz=Vector((9000 * .185, 9000, 1.35))))
def fish(name, x, y, z, L_=1.0, ph=0.0, par=None):
    """흰수마자(개략): 은백색 가는 몸, 입가 수염, 등 점무늬"""
    r = empty(name, (0, 0, 0)); xs = np.linspace(0, 1, 16); v, f = [], []; k = 14
    for i, u in enumerate(xs):
        w = .105 * (math.sin(min(1, u * 2.6 + .12) * 1.57)) * (1 - .82 * max(0, u - .38) / .62); dy = .07 * u * u * math.sin(ph + u * 3.2)
        for j in range(k): a = 6.2832 * j / k; v.append((u, dy + w * .72 * math.cos(a), w * math.sin(a) * (1 if math.sin(a) > 0 else .72)))
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(15) for j in range(k)]; o = mesh(name + "b", v, f + [tuple(range(k))], m("snow"), r); [setattr(p, "use_smooth", True) for p in o.data.polygons]; o.data.materials.append(m("rock")); [setattr(p, "material_index", 1) for p in o.data.polygons if len(p.vertices) == 4 and sum(o.data.vertices[q].co.z for q in p.vertices) / 4 > .045]
    e = .07 * math.sin(ph + 3.2); fin(name + "t", [(0, 0), (.20, .13), (.15, 0), (.20, -.13)], 0, .012, "bag", r); bpy.context.scene.objects[name + "t"].location = (.97, e, 0); fin(name + "d", [(.32, .09), (.42, .22), (.52, .07)], .01, .012, "bag", r); [fin(name + f"p{s}", [(.26, -.06), (.42, -.15), (.36, -.05)], s * .07, .01, "bag", r) for s in (-1, 1)]; [ball(name + f"e{s}", (.085, s * .058, .030), .022, "dark", r, seg=10) for s in (-1, 1)]; [ball(name + f"g{s}", (.078, s * .068, .036), .008, "white", r, seg=8) for s in (-1, 1)]; [tube(name + f"h{s}{q}", [(.03 + q * .03, s * .03, -.045), (-.03 + q * .03, s * .06, -.10), (-.02 + q * .05, s * .07, -.13)], .0045, "white", r) for s in (-1, 1) for q in range(2)]
    [ball(name + f"s{q}", (.2 + q * .105, .07 * (.2 + q * .105) ** 2 * math.sin(ph + (.2 + q * .105) * 3.2), .092 - .008 * q), .020, "dark", r, (1.5, 1, .5), seg=8) for q in range(7)]; r.scale = (L_,) * 3; r.location = (x, y, z); r.parent = par; return r
CW = ((0, -9.5, .1), (0, 0, -.35), 40)
def s_brook():
    """개울 단면: 위는 둑과 갈대, 아래는 물속 모래·자갈·물풀. 물 자체는 그림에서"""
    sun((.5, -.6, .62)); rn = random.Random(5); n = 120; xs = np.linspace(-5, 5, n); ys = np.linspace(-.4, 4, 40); X, Y = np.meshgrid(xs, ys, indexing="ij"); Z = -2.15 + .16 * np.sin(X * 1.3) + .3 * Y * .35 + (SC.noise2(X * 2 + 40, Y * 2 + 40, 3) - .5) * .25; i = np.arange(n * 40).reshape(n, 40); mesh("bed", np.stack([X, Y, Z], -1).reshape(-1, 3).tolist(), np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4).tolist(), m("bag")); prism("cut", [(x, -.4, z) for x, z in zip(xs, Z[:, 0])] + [(5, -.4, -5), (-5, -.4, -5)], (0, .2, 0), "soil")
    for k in range(70): x, y = rn.uniform(-3, 3), rn.uniform(-.35, 2.2); r = rn.uniform(.06, .24); ball(f"st{k}", (x, y, -2.12 + .1 * y + .16 * math.sin(x * 1.3) + r * .3), r, rn.choice(("rock", "conc", "bag", "dark")), None, (1.3, 1, .7), (0, 0, rn.uniform(0, 3)), 12)
    for k in range(18): x, y = rn.uniform(-2.8, 2.8), rn.uniform(.4, 2.4); [tube(f"wd{k}{q}", [(x + q * .05, y, -2.1), (x + q * .09 + .08, y, -1.7), (x + q * .13 - .02, y, -1.25 - .1 * q), (x + q * .2 + .10, y, -.95 - .15 * q)], .018, "grass" if q % 2 else "brick") for q in range(3)]
    for s, w in ((-1, 1.35), (1, .75)): prism(f"bk{s}", [(s * 5, .9, -2.6), (s * (2.3 - w), .9, -2.4), (s * (2.6 - w), .9, -.6), (s * (3.0 - w), .9, .16), (s * 3.4, .9, .42), (s * 5, .9, .5)], (0, 6, 0), "soil")
    for k in range(26): s = -1 if k % 3 else 1; x = s * rn.uniform(1.9 if s < 0 else 2.5, 3.0); SC.grass(x, rn.uniform(1.1, 3), .8, k, 9); bpy.context.scene.objects[-1].location.z += .25
    return dict(cam=CW, a=dict(wl=Vector((0, 0, 0)), wb=Vector((0, .9, 0)), bed=Vector((0, 0, -2.1)), leaf=Vector((1.05, 0, .05))))
def s_fish(i, n=8): sun((.42, -.75, .55)); fish("f", -.5, 0, 0, 1.0, i / n * 6.2832); return dict(cam=((-1.0, -4.6, .35), (0, 0, 0), 60), a=dict(c=Vector((0, 0, 0)), nose=Vector((-.5, 0, 0))))
def s_frog(i, n=6, lens=58):
    """수원청개구리: 연두색 등, 노란 목 울음주머니(i=부푸는 단계)"""
    sun((.42, -.75, .55)); e = i / (n - 1); r = empty("fr", (0, 0, 0)); blob("fb", [((.10, 0, .20), .19, (1.35, 1.0, .82)), ((-.12, 0, .27), .165, (1.15, 1.08, .8)), ((.30, 0, .13), .11)], "grass", r, .018, 5); blob("fu", [((-.02, 0, .13), .15, (1.5, .9, .6)), ((-.20, 0, .20), .11, (1, 1, .6))], "white", r, .018, 3)
    ball("sac", (-.20 - .05 * e, 0, .13 - .02 * e), .075 + .115 * e, "copper", r, (1, 1.05, .95)); 
    for s in (-1, 1): ball(f"fe{s}", (-.17, s * .125, .385), .060, "grass", r); ball(f"fg{s}", (-.185, s * .165, .395), .040, "copper", r); ball(f"fp{s}", (-.195, s * .198, .397), .022, "dark", r, (1.5, .7, .6)); blob(f"fl{s}", limb("l", [(.24, s * .15, .15), (.02, s * .30, .16), (.30, s * .30, .05), (.12, s * .36, .03)], [.075, .060, .042, .03], ""), "grass", r, .016, 3); blob(f"fa{s}", limb("l", [(-.16, s * .15, .18), (-.14, s * .25, .10), (-.24, s * .27, .03)], [.045, .036, .028], ""), "grass", r, .013, 3); [ball(f"tp{s}{q}", (-.30 + .03 * abs(q), s * .27 + q * .05, .02), .022, "bag", r, seg=8) for q in (-1, 0, 1)]; [rod(f"tr{s}{q}", (-.24, s * .27, .03), (-.30 + .03 * abs(q), s * .27 + q * .05, .02), .012, "grass", r) for q in (-1, 0, 1)]
    r.rotation_euler[2] = R(24); slab("leaf", [(1.0 * math.cos(a) * (1 if abs(a - 3.14) > .2 else .25), .62 * math.sin(a), -.01) for a in np.linspace(0, 6.1, 26)], .04, "brick"); [rod(f"lv{q}", (0, 0, .015), (.95 * math.cos(q * .9), .58 * math.sin(q * .9), .015), .010, "grass") for q in range(7)]; return dict(cam=((-1.2, -3.9, 1.0), (0, 0, .16), lens), a=dict(c=Vector((0, 0, 0)), head=Vector((-.2, 0, .4))))
def s_otter(i, n=8):
    """수달: 물속을 헤엄치는 물결 몸짓"""
    sun((.42, -.75, .55)); ph = i / n * 6.2832; r = empty("o", (0, 0, 0)); wv = lambda u: .11 * math.sin(ph - u * 4.2) * (.3 + u); P = [(u * 1.55 - .75, 0, wv(u)) for u in np.linspace(0, 1, 9)]; blob("ob", limb("b", P[:7], [.10, .125, .15, .165, .16, .14, .10], ""), "soil", r, .018, 4, .012); blob("ot", limb("t", P[6:] + [(1.15, 0, wv(1.25))], [.10, .07, .045, .02], ""), "soil", r, .014, 3); h = Vector(P[0]); blob("oh", [(tuple(h + Vector((-.06, 0, .03))), .105, (1.15, 1, .85)), (tuple(h + Vector((-.17, 0, .0))), .062, (1.1, 1.15, .8))], "soil", r, .014, 3); ball("om", tuple(h + Vector((-.17, 0, -.03))), .058, "bag", r, (1.1, 1.05, .7)); ball("on", tuple(h + Vector((-.24, 0, .02))), .022, "dark", r); blob("ov", [(tuple(Vector(p) + Vector((0, 0, -.055))), .10, (1.2, .8, .8)) for p in P[1:6]], "bag", r, .018, 3)
    for s in (-1, 1): ball(f"oe{s}", tuple(h + Vector((-.11, s * .075, .075))), .014, "dark", r, seg=8); ball(f"or{s}", tuple(h + Vector((.0, s * .09, .085))), .026, "burnt", r, (.7, 1, 1)); a = .10 * math.sin(ph + s); [blob(f"og{s}{q}", limb("l", [(x, s * .09, z), (x + .10 + a * s, s * .15, z - .13), (x + .20 + a * s, s * .16, z - .17)], [.050, .035, .045], ""), "burnt", r, .014, 3) for q, (x, z) in enumerate(((-.42, wv(.2) - .06), (.28, wv(.66) - .05)))]
    return dict(cam=((-1.4, -4.8, .75), (.13, 0, 0), 60), a=dict(c=Vector((0, 0, 0)), head=h.copy()))
def s_zone():
    """내려다본 산·강·습지와 낡은 철책 길(개략): 사람이 드나들지 않는 띠"""
    sun(SN); n = 320; xs = np.linspace(-60, 60, n); ys = np.linspace(-22, 120, n); X, Y = np.meshgrid(xs, ys, indexing="ij"); fb = sum(SC.noise2(X * .05 * 2 ** q + 40, Y * .05 * 2 ** q + 40, 13 + q) / 2 ** (q + 1) for q in range(5)); rv = np.abs(X - 14 * np.sin(Y / 17) - 5); Z = np.clip(fb - .36, 0, 1) * 30 * np.clip(rv / 16, .06, 1); i = np.arange(n * n).reshape(n, n); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    o = mesh("land", np.stack([X, Y, Z], -1).reshape(-1, 3).tolist(), q.tolist(), m("brick")); [o.data.materials.append(m(c)) for c in ("grass", "rock", "glass", "bag")]; hh = Z[:-1, :-1].reshape(-1); r1 = rv[:-1, :-1].reshape(-1); o.data.polygons.foreach_set("material_index", np.where(r1 < 2.1, 3, np.where(r1 < 4.2, 4, np.where(hh > 9.5, 2, np.where(hh > 4, 1, 0)))).tolist()); o.data.update(); h = lambda x, y: float(Z[np.abs(xs - x).argmin(), np.abs(ys - y).argmin()]); rn = random.Random(4)
    with Proto() as p: [cyl(f"pi{k}", (0, 0, .5 + k * .5), .7 - k * .16, .85, m("grass" if k % 2 else "brick"), verts=7, r2=.05) for k in range(4)]
    for k in range(420):
        x, y = rn.uniform(-30, 30), rn.uniform(-14, 60)
        if abs(x - 14 * math.sin(y / 17) - 5) > 5: p.at((x, y, h(x, y) - .1), 0, rn.uniform(.6, 1.2))
    return dict(cam=((0, -36, 27), (0, 22, 3), 30), a=dict(hz=Vector((0, 9000, 27)), c=Vector((0, 20, 0))))
SHOTS = {"marsh": s_marsh, "goral": s_goral, "bear": s_bear, "musk": s_musk, "brook": s_brook, "zone": s_zone, **{f"walk{i:02d}": (lambda q=i: s_walk(q)) for i in range(12)}, **{f"fly{i:02d}": (lambda q=i: s_fly(q)) for i in range(12)}, **{f"fish{i}": (lambda q=i: s_fish(q)) for i in range(8)}, **{f"frog{i}": (lambda q=i: s_frog(q)) for i in range(6)}, **{f"fgs{i}": (lambda q=i: s_frog(q, 6, 25)) for i in range(6)}, "flys": lambda: s_fly(3), **{f"ott{i}": (lambda q=i: s_otter(q)) for i in range(8)}}
if __name__ == "__main__": main(SHOTS, 40)
