"""MD135 레이저 유도폭탄 3D(개략, 특정 무기 아님): 앞머리에 빛 감지기 유리 + 작은 조종 날개 4개 + 뒷날개 4개가 달린 폭탄,
훈련장 표적판, 삼각대 위 레이저 지시기, 감지기 정면(4칸). 실제 구조·치수 아님. 표식 없음. 앞이 +X, 1단위=1m.
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_lgb.py 샷,샷 out/MD135/px3"""
from assets_px_lib import *
SUNV = (.55, -.60, .48)
def bombshape():
    r = empty("bm", (0, 0, 0))
    lathe("body", [(-1.38, .12), (-1.0, .24), (-.6, .28), (.55, .28), (.95, .20)], "brick", r, n=32)
    lathe("band", [(.20, .287), (.34, .287)], "expl", r, n=32); lathe("band2", [(-.55, .287), (-.48, .287)], "dark", r, n=32)
    lathe("neck", [(.95, .17), (1.12, .17), (1.14, .20), (1.34, .19), (1.40, .15)], "steel", r, n=32)
    ball("dome", (1.40, 0, 0), .145, "glass", r, (1.0, 1, 1), seg=24); torus("lip", (1.40, 0, 0), .15, .022, "dark", r, (0, R(90), 0))
    for q in range(8): a = R(45 * q + 22); cyl(f"sc{q}", (1.02, .185 * math.cos(a), .185 * math.sin(a)), .016, .02, m("dark"), "X", r, verts=6)
    for q in range(10): x = -.95 + q * .17; rod(f"seam{q}", (x, 0, .281), (x + .06, 0, .281), .006, "dark", r, verts=4)
    can = []
    for q in range(4):
        a = R(45 + 90 * q); h = empty(f"ch{q}", (1.02, .15 * math.cos(a), .15 * math.sin(a))); h.parent = r; h.rotation_mode = "AXIS_ANGLE"; h.rotation_axis_angle = (0, 0, math.cos(a), math.sin(a))
        u = (math.cos(a), math.sin(a)); P = [(x, u[0] * s, u[1] * s) for x, s in ((.14, -.05), (-.04, .34), (-.16, .34), (-.14, -.05))]
        t = (-u[1] * .014, u[0] * .014); o = prism(f"cf{q}", [(x, y - t[0], z - t[1]) for x, y, z in P], (0, t[0] * 2, t[1] * 2), "sec"); o.parent = h; o.matrix_parent_inverse = Matrix(); can.append((h, u))
    for q in range(4):
        a = R(45 + 90 * q); u = (math.cos(a), math.sin(a)); t = (-u[1] * .016, u[0] * .016)
        for n, P, c in (("w", ((-.55, .26), (-1.15, .62), (-1.48, .62), (-1.42, .12)), "steel"), ("we", ((-1.36, .60), (-1.48, .60), (-1.47, .48), (-1.35, .48)), "expl")):
            prism(f"{n}{q}", [(x, u[0] * s - t[0] * (1 + (n == "we")), u[1] * s - t[1] * (1 + (n == "we"))) for x, s in P], (0, t[0] * 2 * (1 + (n == "we")), t[1] * 2 * (1 + (n == "we"))), c, r)
    lathe("tail", [(-1.55, .08), (-1.38, .12)], "dark", r, n=20)
    return r, can
def defl(can, deg):
    for h, u in can: h.rotation_axis_angle = (R(deg), 0, u[0], u[1])
AN = lambda r: {n: r.matrix_world @ Vector(p) for n, p in dict(nose=(1.54, 0, 0), canard=(.98, -.34, .34), body=(-.1, -.28, .06), wing=(-1.2, -.44, .44), tail=(-1.55, 0, 0), c=(0, 0, 0)).items()}
CANS = (-22, -11, 0, 11, 22)
def s_air(cam, pit=-20.0, yaw=0.0):
    sun(SUNV); r, can = bombshape(); r.rotation_euler = (0, R(-pit), R(yaw)); upd()
    def f(d): 
        def g(): defl(can, d); upd(); return AN(r)
        return g
    return dict(cam=cam, a={}, amb=.24, anim=[(f"{{n}}{i}", f(d)) for i, d in enumerate(CANS)])
def named(name, k):
    k["anim"] = [(n.format(n=name), fn) for n, fn in k["anim"]]; return k
def board(x, y):
    """훈련장 표적판: 흰 판 + 빨간 고리 + 말뚝"""
    box("bd", (x, y, 2.0), (2.6, .12, 2.6), m("white"), bevel=.03)
    for k, rr in enumerate((1.0, .62)): torus(f"rg{k}", (x, y - .08, 2.0), rr, .09, "red", None, (R(90), 0, 0))
    cyl("dot", (x, y - .09, 2.0), .2, .04, m("red"), "Y", verts=24)
    for s in (-1, 1): box(f"pt{s}", (x + s * 1.05, y + .1, .6), (.18, .18, 1.6), m("bag"), bevel=.02); rod(f"br{s}", (x + s * 1.05, y + .2, 1.3), (x + s * 1.05, y + 1.2, 0), .07, "bag")
    for s in (-1, 1): rod(f"fr{s}", (x - 1.34, y - .08, 2.0 + s * 1.3), (x + 1.34, y - .08, 2.0 + s * 1.3), .05, "dark"); rod(f"fs{s}", (x + s * 1.34, y - .08, .7), (x + s * 1.34, y - .08, 3.3), .05, "dark")
def designator(x, y, tgt):
    """삼각대 위 레이저 지시기(개략)"""
    top = Vector((x, y, 1.55))
    for a in (90, 210, 330): rod(f"lg{a}", top, (x + .62 * math.cos(R(a)), y + .62 * math.sin(R(a)), 0), .045, "dark"); ball(f"ft{a}", (x + .62 * math.cos(R(a)), y + .62 * math.sin(R(a)), .03), .07, "dark")
    cyl("col", (x, y, 1.62), .10, .22, m("steel"), "Z", verts=14)
    h = empty("dh", (x, y, 1.95)); d = Vector(tgt) - Vector((x, y, 1.95)); h.rotation_euler = d.to_track_quat("X", "Z").to_euler(); upd(); before = set(bpy.data.objects)
    box("hb", (0, 0, 0), (.85, .46, .46), m("brick"), None, bevel=.07); box("hbk", (-.48, 0, .0), (.10, .34, .34), m("dark"), None, bevel=.03); cyl("lens", (.47, -.08, .02), .16, .12, m("dark"), "X", None, verts=20); cyl("lensg", (.535, -.08, .02), .12, .02, m("glass"), "X", None, verts=20); cyl("ey", (.45, .14, .10), .07, .12, m("dark"), "X", None, verts=12)
    box("tp", (.0, 0, .27), (.5, .26, .10), m("dark"), None, bevel=.02); cyl("knob", (0, -.26, 0), .08, .08, m("steel"), "Y", None, verts=10); upd()
    for o in set(bpy.data.objects) - before: o.matrix_world = h.matrix_world @ o.matrix_world
    upd(); return h.matrix_world @ Vector((.56, -.08, .02))
TG = (6.6, 5.0, 2.0)
def range_(seed=6):
    SC.terrain(flat=26, seed=seed); board(TG[0], TG[1]); rn = random.Random(3)
    for k in range(40):
        x, y = rn.uniform(-14, 18), rn.uniform(-7, 26)
        if abs(x - TG[0]) > 2.2 or abs(y - TG[1]) > 2.5: SC.grass(x, y, rn.uniform(.25, .6), k, 8)
    for k in range(16): SC.rock(rn.uniform(-12, 16), rn.uniform(-7, 20), rn.uniform(.08, .3), 100 + k)
    for k in range(9): x = -40 + k * 10 + rn.uniform(-3, 3); ball(f"hill{k}", (x, 48 + rn.uniform(-6, 8), -1.5), rn.uniform(4, 7.5), "soil", None, (1.8, 1, .55), seg=18)
def s_rng():
    sun(SUNV); range_(); lens = designator(-1.1, -6.2, TG)
    for k in range(9): a = Vector((-3.0 + k * .33, -7.3 + .12 * math.sin(k * 2.1), .12)); box(f"sb{k}", a, (.36, .24, .2), m("bag"), None, (0, 0, R(9 * math.sin(k))), .08)
    return dict(cam=((0.2, -15.0, 3.7), (1.5, 0, 3.5), 31), a=dict(lens=lens, tgt=Vector((TG[0], TG[1] - .1, TG[2])), gnd=Vector((0, 0, 0)), hz=Vector((0, 9000, 3.7))), amb=.2)
def s_tgt():
    sun(SUNV); range_(9)
    return dict(cam=((9.4, -7.6, 3.0), (6.2, 5.0, 2.5), 40), a=dict(tgt=Vector((TG[0], TG[1] - .1, TG[2])), hz=Vector((6.2 - 2000, 9000, 3.0))), amb=.2)
def s_face():
    """감지기를 정면에서: 테두리 + 4칸 유리"""
    sun((.8, -.3, .5))
    for q in range(4):
        P = [(0, .05 * (1 if q in (0, 3) else -1), .05 * (1 if q < 2 else -1))]
        for j in range(17): a = R(90 * q + 3.5 + 83 * j / 16); P.append((0, .86 * math.cos(a), .86 * math.sin(a)))
        prism(f"qd{q}", P, (.07, 0, 0), "glass")
    torus("rim", (.04, 0, 0), .96, .085, "steel", None, (0, R(90), 0)); torus("rim2", (-.05, 0, 0), 1.12, .075, "brick", None, (0, R(90), 0)); cyl("back", (-.12, 0, 0), 1.14, .14, m("dark"), "X", verts=40)
    for q in range(12): a = R(30 * q + 15); cyl(f"bt{q}", (.10, 1.12 * math.cos(a), 1.12 * math.sin(a)), .035, .06, m("sec"), "X", verts=8)
    return dict(cam=((9.0, 0.001, 0), (0, 0, 0), 72), a=dict(c=Vector((.08, 0, 0)), top=Vector((.08, 0, .86)), side=Vector((.08, .86, 0))), amb=.3)
SHOTS = dict(air=lambda: named("air", s_air(((-3.2, -9.0, 2.6), (0, 0, 0), 52))), head=lambda: named("head", s_air(((4.9, -4.3, 1.5), (.2, 0, -.1), 36), -8)), rng=s_rng, tgt=s_tgt, face=s_face)
if __name__ == "__main__": main(SHOTS, 40)
