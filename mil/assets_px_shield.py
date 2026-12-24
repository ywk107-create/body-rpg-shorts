"""MD120(3축 체계)·MD113(장사정포요격체계) 공용 밤 도시 3D: 내려다본 도시·비 갠 광장(젖은 바닥)·발사 차량(세우기 8단계)·레이더 차량·요격미사일·떨어지는 포탄·언덕의 발사 차량·세 기둥과 지붕·시험실.
차량·미사일은 실제 장비 모양이 아닌 개략, 도시·언덕은 특정 장소가 아님. 사용: MIL_GPU=OPTIX <bpy python> mil/assets_px_shield.py <샷,…> <출력폴더>"""
from assets_px_lib import *
import assets_px_city as CT, assets_px_fast as F
from assets_px_city import bldg, lamp_post, car, strip
F.use(globals()); F.use(vars(CT))
MOON = (.62, -.42, .66)
def types(n=8, seed=1):
    ps = []; rn = random.Random(seed)
    for i in range(n):
        with Proto(True) as p: h = (9, 14, 19, 25, 31, 12, 38, 17)[i % 8]; w, d = rn.uniform(8, 13), rn.uniform(8, 12); bldg("t", 0, 0, w, d, h, seed * 10 + i, ("conc", "rock", "steel", "conc", "dark", "bag", "rock", "steel")[i % 8], rn.uniform(.35, .6), 3.2, 1.5, ("f", "r", "l")); (h > 24) and (rod("an", (0, 0, h + 2), (0, 0, h + 9), .12, "dark", verts=6), ball("al", (0, 0, h + 9), .35, "red", seg=8))
        ps.append(p)
    return ps
def s_city():
    """강을 낀 밤 도시를 비스듬히 내려다봄"""
    sun(MOON); ps = types(); rn = random.Random(5); box("gd", (0, 260, -.5), (1600, 900, 1), m("dark"), bevel=0); box("rv", (0, 46, .06), (1600, 26, .1), m("teal"), bevel=0); ls = []
    for ix in range(-7, 8):
        for iy in range(17):
            x, y = ix * 17 + rn.uniform(-1.5, 1.5), -16 + iy * 17 + rn.uniform(-1, 1)
            if 26 < y < 66 or (iy < 3 and rn.random() < .25): continue
            ps[rn.choice((0, 1, 1, 5, 7, 2, 2, 3, 4, 6) if iy > 3 else (0, 1, 5, 0, 7))].at((x, y, 0), rn.choice((0, 0, math.pi / 2 * 0)), rn.uniform(.85, 1.15))
    box("br", (12, 46, 3.2), (6, 34, .7), m("conc"), bevel=0); [box(f"bp{q}", (12, 34 + q * 8, 1.5), (4, 1, 3.4), m("rock"), bevel=0) for q in range(4)]; [rod(f"bc{q}{s}", (12 + s * 2.6, 46, 17), (12 + s * 2.6, 32 + q * 4, 3.6), .10, "steel", verts=5) for q in range(8) for s in (-1, 1)]; [box(f"bt{s}", (12 + s * 2.6, 46, 9), (.7, 1, 18), m("conc"), bevel=0) for s in (-1, 1)]
    for ix in range(-6, 7): [box(f"rl{ix}{q}", (ix * 17 + 8.5, -8 + q * 5.5, .1), (.5, 1.6, .06), m("lamp"), bevel=0) for q in range(6)]
    for q in range(16): box(f"rr{q}", (-90 + q * 12, 31.5, .4), (1.6, .4, .5), m("lamp"), bevel=0); box(f"rq{q}", (-86 + q * 12, 61, .4), (1.6, .4, .5), m("lamp"), bevel=0)
    return dict(cam=((-6, -62, 46), (0, 60, 39), 29), a=dict(hz=Vector((0, 9000, 46)), c=Vector((0, 20, 6)), river=Vector((0, 46, 0)), roof=Vector((-17, 1, 14)), k0=Vector((-20, 85, 28)), k1=Vector((26, 90, 32)), k2=Vector((2, 20, 14))), amb=.12, sun=1.9)
CP = ((-3.5, -17.5, 1.85), (1.0, 6, 5.1), 29)
def s_plaza():
    """비 갠 광장(바닥은 청록 판 → 그림에서 반사): 뒤에 빌딩, 가로등"""
    sun(MOON); box("wet", (0, 60, -.5), (400, 180, 1), m("teal"), bevel=0); ps = types(8, 3); rn = random.Random(8)
    for q in range(26): x = -84 + (q % 13) * 14 + rn.uniform(-2, 2); y = 92 + (q // 13) * 24; ps[(q * 5) % 8].at((x, y, .1), 0, rn.uniform(.8, 1.1))
    strip("curb", (-160, 160), 84, 86, .18, "conc"); ls = []
    for i, x in enumerate((-13, -4.5, 5, 14)): p = lamp_post(f"p{i}", x, 25, -1 if i % 2 else 1); ls.append((p - Vector((0, 0, .4)), 1500, .15))
    for q in range(8): x, y = rn.uniform(-9, 11), rn.uniform(-9, 16); prism(f"dry{q}", [(x + rn.uniform(1.2, 2.6) * math.cos(a), y + rn.uniform(.8, 1.8) * math.sin(a), .004) for a in np.linspace(0, 5.6, 9)], (0, 0, .02), "dark")
    [cyl(f"cn{q}", (-7.5 + q * 3.6, 1.5 + (q % 2), .35), .22, .7, m("red"), verts=12, r2=.05) for q in range(5) if q not in (2,)]; return dict(cam=CP, a=dict(hz=Vector((0, 9000, 1.85)), gy=Vector((0, 84, 0))), lights={"F": ls}, amb=.10, sun=1.5)
def wheels(xs, w=1.25, r=.55):
    with Proto() as p: cyl("wh", (0, 0, 0), r, .42, m("dark"), "Y", verts=20); cyl("wc", (0, -.22, 0), r * .5, .05, m("steel"), "Y", verts=10); cyl("wd", (0, .22, 0), r * .5, .05, m("steel"), "Y", verts=10); [cyl(f"wb{q}", (r * .32 * math.cos(q * 1.05), -.25, r * .32 * math.sin(q * 1.05)), .05, .04, m("dark"), "Y", verts=6) for q in range(6)]
    [p.at((x, s * w, r)) for x in xs for s in (-1, 1)]
def cab(x, c="brick"):
    pl_ = [(x - 1.0, .9), (x + 1.25, .9), (x + 1.30, 1.9), (x + .95, 2.95), (x - 1.0, 2.95)]; fin("cab", pl_, 0, 2.5, c); prism("ws", [(x + 1.32, -1.05, 1.98), (x + 1.32, 1.05, 1.98), (x + 1.0, 1.05, 2.82), (x + 1.0, -1.05, 2.82)], (.03, 0, .01), "glass"); [fin(f"sw{s}", [(x - .6, 1.95), (x + .85, 1.95), (x + .62, 2.75), (x - .6, 2.75)], s * 1.26, .04, "glass") for s in (-1, 1)]; [box(f"hl{s}", (x + 1.30, s * .95, 1.25), (.08, .32, .22), m("lamp"), bevel=0) for s in (-1, 1)]; box("bmp", (x + 1.35, 0, .85), (.25, 2.5, .4), m("dark"), bevel=.03); [box(f"gl{q}", (x + 1.31, 0, 1.15 + q * .14), (.04, 1.2, .06), m("dark"), bevel=0) for q in range(4)]; [box(f"dr{s}", (x - .1, s * 1.27, 1.45), (.04, .03, .9), m("dark"), bevel=0) for s in (-1, 1)]; [rod(f"mr{s}", (x + 1.1, s * 1.3, 2.6), (x + 1.25, s * 1.65, 2.5), .03, "dark") for s in (-1, 1)]; [box(f"mm{s}", (x + 1.25, s * 1.68, 2.35), (.08, .2, .42), m("dark"), bevel=0) for s in (-1, 1)]
def bed(x0, x1): box("ch", ((x0 + x1) / 2, 0, .95), (x1 - x0, 1.1, .3), m("dark"), bevel=.02); box("dk", ((x0 + x1) / 2, 0, 1.18), (x1 - x0, 2.5, .16), m("brick"), bevel=.02); [box(f"tb{s}{q}", (x0 + 1.4 + q * 1.9, s * 1.15, .8), (1.0, .35, .5), m("brick"), bevel=.03) for s in (-1, 1) for q in range(2)]
def jacks(xs): [(cyl(f"jk{x}{s}", (x, s * 1.6, .55), .10, 1.1, m("steel"), verts=10), cyl(f"jp{x}{s}", (x, s * 1.6, .05), .35, .1, m("dark"), verts=14), box(f"ja{x}{s}", (x, s * 1.35, 1.0), (.2, .6, .2), m("brick"), bevel=0)) for x in xs for s in (-1, 1)]
def launcher():
    """요격미사일 발사 차량(개략): 상자 발사관 4×2"""
    wheels((3.4, .3, -1.2, -2.7)); bed(-3.6, 2.6); cab(3.6); jacks((-3.3, 1.7)); box("tt", (-2.4, 0, 1.45), (1.6, 1.8, .5), m("steel"), bevel=.04); rod("hy", (-.9, 0, 1.3), (-1.3, 0, 2.5), .10, "steel"); g = empty("pod", (0, 0, 0)); box("px", (2.4, 0, .55), (4.9, 2.5, 1.35), m("brick"), g, bevel=.05)
    for q in range(4): [box(f"pr{q}", (.35 + q * 1.35, 0, .55), (.10, 2.58, 1.43), m("grass"), g, bevel=0)]; [(box(f"pc{q}{w}", (4.87, -.92 + q * .61, .24 + w * .62), (.06, .50, .50), m("dark"), g, bevel=.02), box(f"pd{q}{w}", (4.91, -.92 + q * .61, .24 + w * .62), (.03, .34, .34), m("burnt"), g, bevel=0)) for w in range(2)]
    g.location = (-2.5, 0, 1.75); return g
def turn(r, z=0.0):
    """지금까지 만든 부모 없는 것들을 돌려 놓음"""
    e = empty("trn", (0, 0, 0))
    for o in list(bpy.data.objects):
        if o.parent is None and o is not e and o.type in ("MESH", "CURVE", "EMPTY"): o.parent = e
    e.rotation_euler[2] = R(r); return e
def s_lau(n=8):
    sun(MOON); g = launcher(); e = turn(38); e.location = (.75, -3.2, 0)
    def go(i): g.rotation_euler = (0, R(-68 * i / (n - 1)), 0); upd(); M_ = g.matrix_world; return dict(mz=M_ @ Vector((4.95, 0, .55)), up=M_ @ Vector((7, 0, .55)), base=e.matrix_world @ Vector((0, -1.3, 0)), cab=e.matrix_world @ Vector((4.6, -1.2, 2.4)))
    return dict(cam=CP, anim=[(f"lau{i}", lambda i=i: go(i)) for i in range(n)], amb=.14, sun=2.4)
def s_rad(n=8):
    """레이더 차량(개략): 네모난 판이 천천히 돎"""
    sun(MOON); wheels((3.4, .3, -1.2, -2.7)); bed(-3.6, 2.6); cab(3.6); jacks((-3.3, 1.7)); box("sh", (1.3, 0, 2.0), (2.0, 2.2, 1.5), m("brick"), bevel=.05); [box(f"vl{q}", (1.0 + q * .2, -1.12, 2.1), (.08, .03, .8), m("dark"), bevel=0) for q in range(4)]; cyl("ped", (-1.9, 0, 1.75), .55, 1.1, m("steel"), verts=18); g = empty("pan", (0, 0, 0)); box("pb", (0, .16, 1.55), (3.3, .4, 3.1), m("brick"), g, bevel=.05); box("pf", (0, -.06, 1.55), (3.0, .06, 2.8), m("dark"), g, bevel=0)
    for a in range(9): [box(f"pe{a}{b}", (-1.32 + a * .33, -.10, .32 + b * .31), (.24, .03, .22), m("steel"), g, bevel=0) for b in range(9)]
    rod("bk", (0, .3, .4), (0, .9, -.1), .12, "steel", g); e = turn(30); e.location = (.3, -3.4, 0); g.location = (-1.9, 0, 2.35)
    def go(i): g.rotation_euler = (R(-14), 0, R(-34 + 16 * math.sin(i / n * 6.2832))); upd(); M_ = g.matrix_world; c = M_ @ Vector((0, -.1, 1.55)); return dict(face=c, dir=c + (M_.to_3x3() @ Vector((0, -1, 0))) * 4, base=e.matrix_world @ Vector((0, -1.3, 0)))
    return dict(cam=CP, anim=[(f"rad{i}", lambda i=i: go(i)) for i in range(n)], amb=.14, sun=2.4)
def dart(L_=3.2, r=.16, c="white", par=None):
    """요격미사일(개략)"""
    e = empty("dt", (0, 0, 0)); lathe("d1", [(L_ * .5, .01), (L_ * .42, r * .6), (L_ * .30, r)], "steel", e, n=18); lathe("d2", [(L_ * .30, r), (-L_ * .5, r)], c, e, n=18); lathe("d3", [(L_ * .16, r * 1.04), (L_ * .13, r * 1.04)], "expl", e, n=18); lathe("d4", [(-L_ * .5, r * .8), (-L_ * .54, r * .9)], "dark", e, n=18)
    for q in range(4): a = R(45 + 90 * q); [setattr(prism(f"df{q}{w}", [(x0, 0, r * .9), (x0 - .10 * L_, 0, r * k), (x0 - .13 * L_, 0, r * k), (x0 - .13 * L_, 0, r * .9)], (0, .03, 0), "steel", e), "rotation_euler", (a, 0, 0)) for w, (x0, k) in enumerate(((-L_ * .36, 3.0), (L_ * .10, 2.2)))]
    return e
def s_dart(ang, dist=9.0): sun((.55, -.6, .5)); e = dart(); e.rotation_euler = (R(20), R(-ang), 0); upd(); return dict(cam=((0, -dist, 0), (0, 0, 0), 50), a=dict(nose=e.matrix_world @ Vector((1.6, 0, 0)), tail=e.matrix_world @ Vector((-1.75, 0, 0)), c=Vector((0, 0, 0))))
def s_round(ang, dist):
    """떨어지는 포탄·로켓탄(개략)"""
    sun((.55, -.6, .5)); e = empty("e", (0, 0, 0)); lathe("r1", [(1.7, .02), (1.3, .15), (.7, .27), (.3, .30)], "burnt", e, n=18); lathe("r2", [(.3, .30), (-1.3, .30)], "brick", e, n=18); lathe("r3", [(-1.3, .30), (-1.55, .24)], "steel", e, n=18); lathe("r4", [(.05, .315), (-.10, .315)], "red", e, n=18, caps=False); [setattr(prism(f"rf{q}", [(-1.0, 0, .27), (-1.35, 0, .62), (-1.6, 0, .62), (-1.55, 0, .24)], (0, .03, 0), "steel", e), "rotation_euler", (R(45 + 90 * q), 0, 0)) for q in range(4)]
    e.rotation_euler = (0, R(-ang), 0); upd(); return dict(cam=((0, -dist, 0), (0, 0, 0), 50), a=dict(nose=e.matrix_world @ Vector((1.7, 0, 0)), tail=e.matrix_world @ Vector((-1.6, 0, 0)), c=Vector((0, 0, 0))))
def s_hill():
    """밤 언덕(특정 장소 아님)"""
    sun(MOON); o = SC.terrain(flat=7, seed=21); rn = random.Random(3); [SC.grass(rn.uniform(-9, 9), rn.uniform(-7, 6), .5, k, 9) for k in range(26)]; [SC.rock(rn.uniform(-9, 9), rn.uniform(3, 8), rn.uniform(.2, .8), k) for k in range(10)]
    for k in range(9): x, y, h = rn.uniform(-14, 14), rn.uniform(9, 18), rn.uniform(4, 7); cyl(f"tk{k}", (x, y, .8), .16, 1.8, m("dark"), verts=6); [cyl(f"pi{k}{q}", (x, y, h * (.25 + q * .17)), h * .19 * (1 - q * .19), h * .27, m("brick"), verts=9, r2=.02) for q in range(4)]
    return dict(cam=CH, a=dict(hz=Vector((-9000 * .33, 9000 * .94, 2.3))), amb=.12, sun=2.0)
CH = ((5.6, -16.5, 2.3), (.2, 0, 3.7), 31)
def s_tel(n=10):
    """발사 차량(개략): 큰 미사일이 눕혀 있다 선다"""
    sun(MOON); wheels((3.6, 1.9, -.2, -1.7, -3.2)); bed(-4.2, 2.8); cab(3.8, "bag"); jacks((-3.9, 1.9)); g = empty("g", (0, 0, 0)); lathe("m1", [(6.3, .02), (5.7, .22), (4.9, .43), (4.4, .52)], "white", g, n=24, z=.75); lathe("m2", [(4.4, .54), (0, .54)], "bag", g, n=24, z=.75); lathe("m3", [(3.0, .555), (2.8, .555)], "dark", g, n=24, z=.75, caps=False); lathe("m4", [(1.0, .555), (.9, .555)], "red", g, n=24, z=.75, caps=False); lathe("m5", [(0, .46), (-.3, .52)], "dark", g, n=24, z=.75); [box(f"cl{q}", (.6 + q * 1.9, 0, .30), (.3, 1.2, .5), m("steel"), g, bevel=.03) for q in range(3)]; box("rl", (2.3, 0, .06), (5.0, .5, .2), m("steel"), g, bevel=.02); rod("hy", (.6, .4, 1.3), (-1.6, .4, 2.6), .11, "steel"); g.location = (-3.7, 0, 1.4); e = turn(0)
    def go(i): g.rotation_euler = (0, R(-86 * i / (n - 1)), 0); upd(); M_ = g.matrix_world; return dict(nose=M_ @ Vector((6.3, 0, .75)), tail=M_ @ Vector((-.3, 0, .75)), base=Vector((0, -1.3, 0)), cab=Vector((4.4, -1.2, 2.4)))
    return dict(cam=CH, anim=[(f"tel{i}", lambda i=i: go(i)) for i in range(n)], amb=.14, sun=2.4)
CI = ((-2.2, -17, 6.2), (.1, 0, 3.05), 38)
def base(q):
    x = (q - 1) * 3.1; box("p0", (x, 0, .2), (2.3, 2.3, .4), m("rock"), bevel=.05); box("p1", (x, 0, .55), (1.9, 1.9, .3), m("conc"), bevel=.05); lathe("p2", [(0, .72), (3.4, .62)], "conc", None, n=20); o = bpy.context.scene.objects["p2"]; o.rotation_euler = (0, R(-90), 0); o.location = (x, 0, .7)
    for k in range(14): a = k / 14 * 6.2832; rod(f"fl{k}", (x + .72 * math.cos(a), .72 * math.sin(a), .8), (x + .63 * math.cos(a), .63 * math.sin(a), 4.0), .055, "rock", verts=6)
    torus("p3", (x, 0, .78), .76, .09, "copper"); torus("p4", (x, 0, 4.08), .68, .09, "copper"); box("p5", (x, 0, 4.3), (1.8, 1.8, .28), m("conc"), bevel=.05); return x
def s_pil(q):
    """기둥 셋: 1 찾는 눈(접시 안테나) · 2 막는 방패 · 3 되갚는 큰 화살"""
    sun((.55, -.62, .56)); x = base(q); z = 4.45
    if q == 0: rod("a0", (x, 0, z), (x, 0, z + .55), .12, "steel"); lathe("a1", [(0, .10), (.12, .50), (.34, .80), (.36, .80), (.16, .48), (.05, .05)], "white", None, n=28, caps=False); o = bpy.context.scene.objects["a1"]; o.rotation_euler = (0, R(-35), R(-125)); o.location = (x + .1, .15, z + .85); [rod(f"a2{k}", (x + .1 + .5 * math.cos(k * 2.1), -.15, z + .95 + .5 * math.sin(k * 2.1)), (x - .25, -.75, z + 1.25), .03, "steel") for k in range(3)]; ball("a3", (x - .25, -.75, z + 1.25), .10, "red")
    if q == 1: P = [(-.75, 1.55), (0, 1.75), (.75, 1.55), (.72, .85), (.42, .35), (0, .05), (-.42, .35), (-.72, .85)]; prism("s0", [(x + a, -.10, z + b) for a, b in P], (0, .22, 0), "steel"); prism("s1", [(x + a * .82, -.16, z + .14 + b * .84) for a, b in P], (0, .1, 0), "navy"); prism("s2", [(x - .07, -.20, z + .35), (x + .07, -.20, z + .35), (x + .07, -.20, z + 1.45), (x - .07, -.20, z + 1.45)], (0, .1, 0), "expl"); prism("s3", [(x - .48, -.20, z + .92), (x + .48, -.20, z + .92), (x + .48, -.20, z + 1.06), (x - .48, -.20, z + 1.06)], (0, .1, 0), "expl")
    if q == 2: [(rod(f"r{k}", (x + (k - 1) * .5, .1 * abs(k - 1), z), (x + (k - 1) * .5, .1 * abs(k - 1), z + 1.15 + .3 * (k == 1)), .16, "white"), cyl(f"rn{k}", (x + (k - 1) * .5, .1 * abs(k - 1), z + 1.40 + .3 * (k == 1)), .16, .5, m("red"), verts=14, r2=.01), [box(f"rf{k}{s}", (x + (k - 1) * .5 + s * .2, .1 * abs(k - 1), z + .22), (.16, .05, .4), m("steel"), bevel=0) for s in (-1, 1)]) for k in range(3)]
    return dict(cam=CI, a=dict(top=Vector((x, 0, z + 1.8)), mid=Vector((x, -.8, 2.6)), foot=Vector((x, -1.1, 0)), gz=Vector((0, 0, 0))), amb=.18, sun=2.6)
def s_lintel(): sun((.55, -.62, .56)); z = 6.35; box("l0", (0, 0, z), (9.6, 2.1, .5), m("conc"), bevel=.05); box("l1", (0, 0, z + .36), (10.1, 2.4, .24), m("copper"), bevel=.04); prism("l2", [(-4.9, -1.0, z + .48), (4.9, -1.0, z + .48), (0, -1.0, z + 1.75)], (0, 2.0, 0), "conc"); prism("l3", [(-3.7, -1.06, z + .60), (3.7, -1.06, z + .60), (0, -1.06, z + 1.5)], (0, .1, 0), "rock"); [box(f"ld{q}", (-4.4 + q * .8, -1.08, z), (.28, .06, .28), m("rock"), bevel=0) for q in range(12)]; return dict(cam=CI, a=dict(c=Vector((0, -1, z + .9)), b=Vector((0, -1, z))), amb=.18, sun=2.6)
def s_plinth():
    """기둥이 솟는 바닥(돌 단)과 뒤 도시"""
    sun(MOON); box("wet", (0, 90, -.55), (500, 260, 1), m("dark"), bevel=0); box("s0", (0, 0, -.1), (11.4, 4.2, .2), m("rock"), bevel=.03); box("s1", (0, -.3, -.28), (12.4, 5.4, .3), m("conc"), bevel=.03); [box(f"sj{q}", (-5 + q * 1.7, -2.12, -.1), (.04, .04, .2), m("dark"), bevel=0) for q in range(7)]; [box(f"tj{q}", (0, -14 + q * 2, -.045), (60, .05, .02), m("steel"), bevel=0) for q in range(14)]; ps = types(8, 3); rn = random.Random(8); [ps[(q * 5) % 8].at((-91 + (q % 14) * 14 + rn.uniform(-2, 2), 150 + (q // 14) * 26, -.05), 0, rn.uniform(.5, .72)) for q in range(42)]; [box(f"fl{q}{w}", (-84 + q * 9 + w * 4, 134 - w * 30, .5), (.9, .5, 1.0), m("lamp"), bevel=0) for q in range(20) for w in range(3)]; return dict(cam=CI, a=dict(hz=Vector((0, 9000, -1400))), amb=.12, sun=2.0)
def s_lab():
    """시험실: 받침 위 요격미사일 시제품(개략), 측정 화면"""
    sun((.4, -.7, .6)); box("fl", (0, 5, -.1), (30, 30, .2), m("steel"), bevel=0); box("bw", (0, 7, 5), (30, .2, 11), m("navy"), bevel=0); [box(f"bp{q}", (-9 + q * 3, 6.86, 5), (.08, .06, 10), m("dark"), bevel=0) for q in range(7)]; e = dart(6.4, .36); e.location = (.1, 0, 2.35); [(box(f"st{s}", (s * 1.7, 0, .9), (.3, .8, 1.8), m("expl"), bevel=.03), box(f"sb{s}", (s * 1.7, 0, .06), (.9, 1.6, .12), m("dark"), bevel=.02), torus(f"sr{s}", (s * 1.7, 0, 2.35), .44, .07, "dark", rot=(0, R(90), 0))) for s in (-1, 1)]
    for q, x in enumerate((-2.9, 0, 2.9)): box(f"mn{q}", (x, 5.2, 4.6), (2.5, .2, 1.7), m("dark"), bevel=.04); box(f"ms{q}", (x, 5.08, 4.6), (2.3, .04, 1.5), m("glass"), bevel=0)
    box("ds", (0, 4.6, .9), (9.5, 1.2, .16), m("conc"), bevel=.02); [box(f"dl{q}", (-4.4 + q * 2.9, 4.6, .45), (.14, 1.0, .9), m("dark"), bevel=0) for q in range(4)]; [box(f"pc{q}", (-3.6 + q * 2.4, 4.5, 1.25), (.9, .3, .55), m("conc"), bevel=.03) for q in range(4)]; [tube(f"cb{q}", [(.6 * q - .8, -.3, 2.1), (.7 * q - .9, -.9, .6), (.9 * q - 1.2, -1.4, .04), (q - 3.6, -1.0, .04), (q - 4.6, 3.5, .04)], .035, ("red", "expl", "dark")[q]) for q in range(3)]; [box(f"lt{q}", (-3 + q * 3, 1.5, 8.6), (2.0, .5, .14), m("lamp"), bevel=0) for q in range(3)]
    return dict(cam=((-2.4, -13.5, 4.0), (0, 0, 3.1), 41), a=dict(c=Vector((0, 0, 2.35)), nose=Vector((3.3, 0, 2.35)), scr=Vector((0, 5, 4.6)), **{f"s{q}{k}": Vector((x + (k % 2 * 2 - 1) * 1.1, 5.05, 4.6 + (1 - k // 2 * 2) * .7)) for q, x in enumerate((-2.9, 0, 2.9)) for k in range(4)}), lights={"F": [(Vector((x, -1.5, 7.8)), 420, .5) for x in (-3, 0, 3)]})
SHOTS = {"city": s_city, "plaza": s_plaza, "lau": s_lau, "rad": s_rad, "hill": s_hill, "tel": s_tel, "lintel": s_lintel, "plinth": s_plinth, "lab": s_lab, **{f"pil{q}": (lambda q=q: s_pil(q)) for q in range(3)}, "dart": lambda: s_dart(52), "darts": lambda: s_dart(62, 30), "dartu": lambda: s_dart(68, 26), "dartl": lambda: s_dart(128, 30), "rnd": lambda: s_round(-135, 9.5), "rnds": lambda: s_round(-128, 34), "rndm": lambda: s_round(-128, 20)}
if __name__ == "__main__": main(SHOTS, 40)
