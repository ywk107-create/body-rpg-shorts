"""MD119 연평도 조기 3D(화풍 v3) — 어선(널판 뱃전·조타실·돛대)·포구·어부·어린 조기·꽃게. 옛 파시 장면은 상상도(특정 배·깃발 아님). 1단위=1m, 물은 z=0 흙 판 → px_look.ocean으로 칠함.
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_fish.py <port,pour,fa,pasi,trade,crab> out/MD119/px3 [장 번호,…]"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from assets_px_lib import *
import assets_px_people as PP
import assets_px_fast as F; F.use(globals())
from assets_px_people import person, pose, T3
EU = PP.E; NM = [0]
def nm(s): NM[0] += 1; return f"{s}{NM[0]}"
def water(z=0.0, s=4000): bpy.ops.mesh.primitive_plane_add(size=s, location=(0, 0, z)); bpy.context.object.data.materials.append(m("soil"))
def boat(M, Ln=9.0, B=2.7, cols=("teal", "white", "wood"), house=True, mast=3.6, lamps=0, flags=0, old=False, nets_=True, sail=False):
    """어선: 뱃머리가 +X. cols=(아래 띠, 가운데 띠, 갑판)"""
    r = empty(nm("boat"), (0, 0, 0)); n = 22; X = [-Ln / 2 + Ln * i / n for i in range(n + 1)]
    hw = lambda x: B / 2 * (min(1, max(.02, (Ln / 2 - x) / (Ln * .42)) ** .58) * (1 if x > -Ln * .3 else 1 - (-Ln * .3 - x) / Ln * .7)); sh = lambda x: .78 + .95 * max(0, x / (Ln / 2)) ** 2.2 + .22 * max(0, -x / (Ln / 2)) ** 2
    lv = [(-.35, .55), (.10, .80), (.40, .92), (.70, .985), (1.0, 1.02)]
    for j in range(4):
        (a, wa), (b, wb) = lv[j], lv[j + 1]; c = (cols[0], cols[1], cols[1], cols[0])[j] if not old else ("wood", "bag", "wood", "bag")[j]
        for s in (-1, 1): mesh(nm("st"), [(x + (.12 * z if x > Ln * .45 else 0), s * hw(x) * w, sh(x) * z if z > 0 else z) for x in X for z, w in ((a, wa), (b, wb))], [(i * 2, i * 2 + 2, i * 2 + 3, i * 2 + 1) for i in range(n)], m(c), r)
    mesh(nm("tr"), [(X[0], s * hw(X[0]) * w, sh(X[0]) * z if z > 0 else z) for s in (-1, 1) for z, w in lv], [(0, 5, 6, 1), (1, 6, 7, 2), (2, 7, 8, 3), (3, 8, 9, 4)], m(cols[1] if not old else "wood"), r); dz = .52
    mesh(nm("deck"), [(x, s * hw(x) * .95, dz + (sh(x) - .78) * .6) for x in X for s in (-1, 1)], [(i * 2, i * 2 + 2, i * 2 + 3, i * 2 + 1) for i in range(n)], m(cols[2]), r)
    for s in (-1, 1):
        tube(nm("gw"), [(x, s * hw(x) * 1.03, sh(x) + .02) for x in X], .055, "bag" if old else "white", r)
        for i in range(2, n - 2, 3): box(nm("rb"), (X[i], s * hw(X[i]) * 1.0, .60), (.07, .08, .34), m("dark" if not old else "wood"), r, bevel=0)
        if not old:
            for i in range(4): torus(nm("ty"), (-Ln * .3 + i * Ln * .19, s * (hw(-Ln * .3 + i * Ln * .19) + .10), .45), .20, .075, "burnt", r, rot=(R(90), 0, 0))
    if house and not old:
        hx = -Ln * .17; box(nm("hs"), (hx, 0, dz + .85), (2.0, B * .58, 1.7), m("white"), r, bevel=.06); box(nm("rf"), (hx + .08, 0, dz + 1.76), (2.4, B * .68, .12), m(cols[0]), r, bevel=.03)
        for s in (-1, 1): [box(nm("wn"), (hx - .5 + i * .62, s * B * .292, dz + 1.18), (.46, .04, .46), m("glass" if i else "lamp"), r, bevel=0) for i in range(3)]; box(nm("bs"), (hx, s * B * .292, dz + .34), (2.02, .04, .14), m(cols[0]), r, bevel=0)
        [box(nm("fw"), (hx + 1.01, y, dz + 1.18), (.04, .42, .46), m("glass"), r, bevel=0) for y in (-.5, 0, .5)]; cyl(nm("rad"), (hx, 0, dz + 2.0), .22, .28, m("white"), "Z", r, verts=14); rod(nm("ant"), (hx - .7, .4, dz + 1.8), (hx - .7, .4, dz + 3.4), .02, "dark", r); torus(nm("rg"), (hx + .3, -B * .31, dz + .72), .22, .06, "red", r, rot=(R(90), 0, 0)); cyl(nm("ex"), (hx - 1.15, .3, dz + 1.2), .08, 2.2, m("burnt"), "Z", r, verts=10)
    if old: box(nm("hs"), (-Ln * .27, 0, dz + .55), (1.5, B * .55, 1.1), m("wood"), r, bevel=.03); slab(nm("rf"), [(-Ln * .27 - .95, -B * .36, dz + 1.15), (-Ln * .27 + .95, -B * .36, dz + 1.15), (-Ln * .27 + .95, B * .36, dz + 1.15), (-Ln * .27 - .95, B * .36, dz + 1.15)], .1, "bag", r); box(nm("wd"), (-Ln * .27, -B * .28, dz + .65), (.5, .04, .4), m("lamp"), r, bevel=0)
    mx = Ln * .12; rod(nm("ms"), (mx, 0, dz), (mx, 0, dz + mast), .07, "wood" if old else "white", r, r2=.045); rod(nm("bm"), (mx, 0, dz + .8), (mx + 2.4, 0, dz + mast * .82), .045, "wood" if old else "white", r); tube(nm("l1"), [(Ln * .47, 0, sh(Ln * .47)), (mx, 0, dz + mast * .97), (-Ln * .47, 0, sh(-Ln * .47))], .014, "dark", r)
    if sail: fin(nm("sl"), [(mx - .1, dz + mast * .95), (mx - .1, dz + .9), (mx - 2.5, dz + 1.1), (mx - 2.2, dz + mast * .72)], .05, .03, "khaki", r); [rod(nm("sb"), (mx - .1, 0, dz + .9 + k * mast * .16), (mx - 2.45, 0, dz + 1.05 + k * mast * .13), .025, "wood", r) for k in range(5)]
    for i in range(lamps): u = (i + 1) / (lamps + 1); ball(nm("lp"), (Ln * .47 + (mx - Ln * .47) * u, 0, sh(Ln * .47) + (dz + mast * .97 - sh(Ln * .47)) * u - .12), .13, "lamp", r, seg=10)
    for i in range(flags): c = ("red", "mustard", "cream", "blue", "teal")[i % 5]; z = dz + mast * (.98 - i * .13); mesh(nm("fg"), [(mx - q * .22, .05 * math.sin(q * 1.6 + i), z + dv + .04 * math.sin(q * 1.3 + i)) for q in range(6) for dv in (0, -.36)], [(q * 2, q * 2 + 2, q * 2 + 3, q * 2 + 1) for q in range(5)], m(c), r)
    if nets_: blob(nm("nt"), [((Ln * .24 + q * .25, (-.35, .1, .3)[q % 3], dz + .2), .34, (1.2, 1, .7)) for q in range(4)], "teal" if not old else "khaki", r, vox=.05, smooth=3, wrinkle=.10); [ball(nm("fl"), (Ln * .20 + q * .2, -.5 + (q * .37) % .9, dz + .42), .085, "red" if q % 2 else "mustard", r, seg=10) for q in range(7)]
    r.matrix_world = M; upd(); r["dz"] = dz; return r
def basket(M, c="wood", fill=None):
    r = empty(nm("bk"), (0, 0, 0))
    for i in range(4): torus(nm("bt"), (0, 0, .05 + i * .085), .24 + i * .02, .045, c, r)
    cyl(nm("bb"), (0, 0, .15), .24, .3, m(c), "Z", r, verts=16)
    if fill == "fish": [fishm(T3(.10 * math.cos(q * 1.3), .10 * math.sin(q * 1.3), .36 + .012 * q) @ EU(90, 0, q * 47), .30, r) for q in range(9)]
    r.matrix_world = M; return r
def fishm(M, L=.09, par=None, ph=0.0, amp=0.0):
    """조기: 통통한 금빛 몸 + 등·꼬리지느러미. 길이 L, 머리 +X, 꼬리 흔들림(ph)"""
    r = empty(nm("fi"), (0, 0, 0)); n = 14; P = lambda u: amp * u ** 1.8 * math.sin(ph - u * 2.6); hh = lambda u: .145 * math.sin(math.pi * min(1, (u + .015) ** .62)) ** .85 + .018 if u < .9 else .032
    for nme, c, a0, a1 in (("top", "steel", 25, 155), ("mid", "mustard", 155, 385), ("bel", "cream", 205, 335)):
        k = 10; v = []
        for i in range(n + 1):
            u = i / n * .9
            for j in range(k + 1): a = R(a0 + (a1 - a0) * j / k); g = 1.02 if nme != "mid" else 1; v.append((.5 - u, P(u) + hh(u) * .52 * g * math.cos(a), hh(u) * g * math.sin(a)))
        o = mesh(nm(nme), v, [(i * (k + 1) + j, i * (k + 1) + j + 1, (i + 1) * (k + 1) + j + 1, (i + 1) * (k + 1) + j) for i in range(n) for j in range(k)], m(c), r)
        for p in o.data.polygons: p.use_smooth = True
    t = P(1.0); fin(nm("tl"), [(-.38, .03), (-.38, -.03), (-.53, -.115), (-.49, 0), (-.53, .115)], 0, .012, "mustard", r).rotation_euler[2] = 0; bpy.context.object
    fin(nm("df"), [(.22, .125), (.02, .20), (-.12, .13), (-.30, .085), (-.30, .05), (.2, .10)], P(.45), .012, "steel", r); fin(nm("af"), [(-.10, -.10), (-.2, -.155), (-.24, -.07)], P(.68), .012, "mustard", r)
    for s in (-1, 1): ball(nm("ey"), (.40, s * .052, .028), .024, "white", r, seg=10); ball(nm("ep"), (.404, s * .068, .028), .014, "burnt", r, seg=8); fin(nm("pf"), [(.18, -.02), (.02, .0), (.0, -.06)], s * .078, .01, "mustard", r)
    r.scale = (L, L, L)
    if par: r.parent = par
    r.matrix_local = M @ Matrix.Diagonal((L, L, L, 1)); return r
FISHER = [dict(top="red", bot="mustard", boot="boot", hand="cream", hat="bucket", hatc="cream", cargo=False), dict(top="blue", bot="uni2", boot="boot", hand="cream", hat="cap", hatc="red", cargo=False), dict(top="teal", bot="mustard", boot="boot", hand="cream", hat="beanie", hatc="blue", cargo=False)]
OLDW = [dict(top="cream", bot="khaki", boot="boot", hat="bucket", hatc="khaki", cargo=False), dict(top="khaki", bot="denim", boot="boot", hat="hair", cargo=False), dict(top="denim", bot="cream", boot="boot", hat="cap", hatc="khaki", cargo=False), dict(top="cream", bot="denim", boot="boot", hat="beanie", hatc="cream", cargo=False)]
def pier(x0=-14, x1=14, y=3.2):
    box("pier", (0, y + 4, .35), (x1 - x0, 8, 1.9), m("conc"), bevel=.06); [box(nm("ps"), (x0 + i * 2.8, y - .02, .35), (.05, .06, 1.9), m("dark"), bevel=0) for i in range(int((x1 - x0) / 2.8) + 1)]; box("pe", (0, y + .12, 1.34), (x1 - x0, .3, .12), m("mustard"), bevel=0)
    for i in range(4): cyl(nm("bo"), (x0 + 4 + i * 6, y + .8, 1.55), .2, .5, m("dark"), "Z", None, verts=14); cyl(nm("bo"), (x0 + 4 + i * 6, y + .8, 1.84), .28, .12, m("dark"), "Z", None, verts=14)
def hills():
    """먼 섬 언덕(개략)"""
    for i, (x, y, a, b, h) in enumerate(((-90, 210, 80, 30, 16), (-20, 260, 60, 30, 11), (95, 330, 80, 40, 14))): o = SC.rock(x, y, 1, 60 + i, 0, "grass"); o.scale = (a, b, h); o.modifiers.new("s", "SUBSURF").levels = 2
def pourer(tilt):
    k = pose(hip=(10, 0, 0), chest=(8, 0, 0), hl=(.56, .20, 1.02 + tilt * .10), hr=(.56, -.20, 1.02 + tilt * .10), el=(-.3, 1, -.6), er=(-.3, -1, -.6), gl=(1, 0, -.2), gr=(1, 0, -.2), fl=(.22, .13, .09), fr=(-.14, -.15, .09)); return k
def bucket(M, par=None):
    r = empty(nm("bu"), (0, 0, 0)); o = cyl(nm("bc"), (0, 0, 0), .17, .40, m("blue"), "Z", r, verts=20, r2=.225); torus(nm("br"), (0, 0, .2), .225, .022, "cream", r); cyl(nm("bw"), (0, 0, .19), .205, .02, m("glass"), "Z", r, verts=20); r.matrix_world = M; return r
def s_port():
    water(); pier(); hills(); boat(T3(-1.2, -.9, 0) @ EU(0, 0, 6), 10, 3.0, ("teal", "white", "wood"), flags=3); boat(T3(7.5, .9, 0) @ EU(0, 0, -4), 8.5, 2.6, ("navy", "cream", "wood")); boat(T3(-11, 1.0, 0) @ EU(0, 0, 3), 8.5, 2.6, ("red", "white", "wood"), mast=3)
    person("a", PP.walk(.12), FISHER[1], M=T3(3.6, 5.2, 1.3) @ EU(0, 0, 200), res=.016); person("b", pose(hl=(.35, .25, 1.0), hr=(.35, -.25, 1.0)), FISHER[2], M=T3(-3.4, -1.0, .58) @ EU(0, 0, -70), res=.016)
    for i, (x, y) in enumerate(((1.2, 4.4), (1.9, 4.7), (-4.5, 4.6))): basket(T3(x, y, 1.3), "mustard" if i % 2 else "blue", "fish")
    return dict(cam=((5.5, -15.5, 2.7), (-.9, 0, 2.05), 33), a=dict(hz=V3(-5500, 15500, 3.0), bow=V3(3.8, -.9, 0), stern=V3(-6, -1.4, 0)))
V3 = lambda *v: Vector(v)
def s_pour():
    """어린 조기를 바다로 놓아주는 뱃전 가까이(양동이 기울기 8단계)"""
    boat(T3(-1.0, 1.35, 0), 11, 3.0, ("teal", "white", "wood"), mast=4); p = person("p", pourer(.5), FISHER[0], M=T3(1.55, .72, .60) @ EU(0, 0, -78)); q = person("q", pose(hip=(8, 0, 0), chest=(6, 0, 0), hl=(.42, .16, .92), hr=(.42, -.16, .92), el=(-.3, 1, -.8), er=(-.3, -1, -.8), gl=(1, 0, 0), gr=(1, 0, 0)), FISHER[1], M=T3(.15, .75, .60) @ EU(0, 0, -60)); mid = lambda w, r, f, z=0.0: (w["hl"] + w["hr"]) / 2 + EU(0, 0, r) @ V3(f, 0, z); pb = mid(p, -78, .16, .02); bucket(Matrix.Translation(mid(q, -60, .16, .06))); water(); b = bucket(T3(0, 0, 0))
    def anim(i):
        a = 40 + i * 9; M = Matrix.Translation(pb) @ EU(a, 0, 12); b.matrix_world = M; upd(); return dict(a=dict(lip=M @ V3(0, -.21, .2), hz=V3(-2600, 5800, 1.9)))
    return dict(cam=((3.6, -5.6, 1.75), (.70, .5, 1.42), 32), n=8, anim=anim)
def s_fa():
    """헤엄치는 어린 조기 옆모습 8단계"""
    box("dm", (0, 50, 0), (.01, .01, .01), m("dark"), bevel=0); st = [None]
    def anim(i):
        if st[0]:
            for o in list(st[0].children_recursive) + [st[0]]: bpy.data.objects.remove(o, do_unlink=True)
        st[0] = fishm(EU(4, 0, 0), 1.0, None, i / 8 * 6.2832, .085); return {}
    return dict(cam=((.35, -5, .7), (0, 0, 0), 84), n=8, anim=anim)
def s_pasi():
    """옛 조기 파시(상상도): 돛배·목선이 맞대어 바다 위 시장"""
    water(); hills(); rn = random.Random(4); spots = [(-1.4, 0, 14, 9, 1), (5.2, 4.2, -160, 8.5, 0), (-7.6, 4.8, 28, 8.5, 0), (.6, 8.6, 176, 9, 1), (10.8, 10.5, 15, 8, 0), (-13.5, 12, -12, 8.5, 1), (-3.4, 15, 8, 8.5, 0), (6.5, 18.5, 188, 8.5, 1), (17, 21, 5, 8, 0), (-19, 23, 170, 8, 1), (-9, 27, 12, 8, 0), (2, 31, 0, 8, 1), (14, 36, 175, 8, 0), (-25, 40, 8, 8, 1), (-6, 46, 0, 8, 0), (26, 48, 184, 8, 1), (8, 58, 5, 8, 0), (-18, 64, 176, 8, 0), (20, 78, 0, 8, 1)]
    for i, (x, y, a, l, s) in enumerate(spots):
        boat(T3(x, y, 0) @ EU(rn.uniform(-2, 2), 0, a), l, 2.6, old=True, house=False, mast=4.4 + rn.random(), lamps=3 if y < 24 else 1, flags=4 if i % 2 == 0 and y < 30 else 0, sail=bool(s), nets_=y < 16)
        if y < 20:
            for q in range(3 if y < 9 else 1): u = (-.8, 1.7, 2.9)[q]; M = T3(x, y, 0) @ EU(0, 0, a) @ T3(u, (.4, -.45, .2)[q], .56) @ EU(0, 0, rn.uniform(0, 360)); person(nm("p"), pose(hl=(.38, .18, 1.0 + .3 * (q % 2)), hr=(.38, -.18, 1.0), gl=(1, 0, 0), gr=(1, 0, 0), chest=(8 + q * 5, 0, 0)), OLDW[(i + q) % 4], M=M, res=.02 if y < 5 else .026)
            basket(T3(x, y, 0) @ EU(0, 0, a) @ T3(1.0, .1, .56), "wood", "fish")
    return dict(cam=((3.0, -13.5, 4.6), (-.3, 6, 2.3), 26), a=dict(hz=V3(-3000, 13500 * 1, 4.6), l0=V3(-1.4, 0, 0)))
def s_trade():
    """뱃전 너머로 조기 광주리를 건넨다"""
    water(); hills(); boat(T3(-2.35, .6, 0) @ EU(0, 0, 78), 9, 2.8, old=True, house=False, mast=4.4, lamps=3, flags=4); boat(T3(1.62, 1.2, 0) @ EU(0, 0, 96), 9, 2.8, old=True, house=False, mast=4.8, lamps=3, flags=0, sail=True); boat(T3(-9, 14, 0) @ EU(0, 0, 10), 8.5, 2.6, old=True, house=False, mast=4.6, lamps=2, flags=3); boat(T3(6, 17, 0) @ EU(0, 0, 175), 8.5, 2.6, old=True, house=False, mast=4.6, lamps=2, sail=True)
    reach = lambda z: pose(hip=(10, 0, 0), chest=(8, 0, 0), hl=(.55, .18, z), hr=(.55, -.18, z), el=(-.2, 1, -.7), er=(-.2, -1, -.7), gl=(1, 0, .2), gr=(1, 0, .2), fl=(.2, .12, .09), fr=(-.15, -.12, .09))
    a_ = person("a", reach(1.10), OLDW[0], M=T3(-1.28, -.9, .56) @ EU(0, 0, 0)); b_ = person("b", reach(1.10), OLDW[2], M=T3(.78, -.72, .56) @ EU(0, 0, 184)); person("c", pose(hl=(.1, .25, .9), hr=(.3, -.2, 1.25)), OLDW[3], M=T3(-2.6, .9, .56) @ EU(0, 0, -40)); person("d", PP.walk(.2), OLDW[1], M=T3(1.95, 1.6, .56) @ EU(0, 0, 210))
    basket(T3(-2.65, -1.2, .56), "wood", "fish"); basket(T3(1.75, -1.5, .56), "wood", "fish"); k = basket(T3(-.9, -.88, 1.52), "wood", "fish")
    pa, pb = (a_["hl"] + a_["hr"]) / 2 + V3(.24, 0, -.12), (b_["hl"] + b_["hr"]) / 2 + V3(-.24, 0, -.12)
    def anim(i): k.matrix_world = Matrix.Translation(pa.lerp(pb, i / 5) + V3(0, 0, .05 * math.sin(i / 5 * 3.14))); upd(); return {}
    return dict(cam=((.6, -7.6, 2.5), (-.1, .8, 1.72), 32), a=dict(hz=V3(-600, 76000, 2.5), k=V3(-.3, -.9, 1.7)), n=6, anim=anim)
def crab(M, s=1.0, fold=False):
    """꽃게(머리가 +Y): 양옆이 뾰족한 마름모꼴 등딱지 + 앞으로 든 집게 2 + 걷는 다리 3쌍 + 넓적한 헤엄 다리. fold=상자 속(집게·다리를 접음). 색은 px_md119의 CRABC에서 푸른 갈색·자주로 바꾼다"""
    r = empty(nm("cr"), (0, 0, 0)); H = [(0, .40), (.10, .45), (.18, .40), (.28, .43), (.35, .36), (.45, .37), (.51, .29), (.61, .29), (.68, .22), (.82, .19), (1.30, .17), (.88, -.02), (.68, -.20), (.50, -.37), (.32, -.47), (.15, -.50), (0, -.50)]
    P = H + [(-x, y) for x, y in H[-2:0:-1]]; n = len(P); C, D, W, T_ = "canopy2", "blue", "muscle", "cream"
    v = [(0, -.02, .27)] + [(x * q if q < 1 else x, y * q if q < 1 else y, z) for q, z in ((.40, .25), (.68, .19), (.88, .10), (1, .02), (.86, -.10)) for x, y in P]; o = mesh(nm("sh"), v, [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)] + [(1 + k * n + i, 1 + k * n + (i + 1) % n, 1 + (k + 1) * n + (i + 1) % n, 1 + (k + 1) * n + i) for k in range(4) for i in range(n)], m(C), r)
    for q in o.data.polygons: q.use_smooth = True
    for a in (-1, 1):
        for x, y, w in ((.16, .20, .040), (.46, .10, .045), (.28, -.16, .040), (.66, .10, .030), (.12, -.32, .032)): ball(nm("dt"), (a * x, y, .262 - .24 * (x * x + y * y)), w * 1.35, T_, r, seg=8, scale=(1, 1, .3))
        rod(nm("e"), (a * .13, .38, .06), (a * .17, .56, .20), .028, T_, r); ball(nm("ee"), (a * .17, .58, .22), .058, "burnt", r, seg=10)
        if fold: J = ((a * .52, .24, 0), (a * .74, .44, .06), (a * .66, .56, .08), (a * .36, .62, .10)); tips = ((a * .10, .66, .12), (a * .12, .56, .16))
        else: J = ((a * .52, .24, 0), (a * 1.00, .50, .14), (a * .98, .70, .22), (a * .90, .98, .30)); tips = ((a * .54, 1.50, .34), (a * 1.00, 1.56, .38))
        rod(nm("c1"), J[0], J[1], .085, C, r, r2=.11); ball(nm("cj"), J[1], .12, D, r, seg=10); rod(nm("c2"), J[1], J[2], .11, C, r, r2=.12); rod(nm("c3"), J[2], J[3], .15, C, r, r2=.25 if not fold else .14); ball(nm("ck"), J[3], .245 if not fold else .13, C, r, seg=12)
        for k, e in enumerate(tips): rod(nm("c4"), J[3], e, (.17, .14)[k] * (1 if not fold else .75), W, r, r2=.018)
        for k in range(3):
            y = -.06 - k * .12; q = .52 if fold else 1; p1 = (a * .60, y, -.02); p2 = (a * (.60 + .56 * q), y + (.10 - k * .15) * q, .16); p3 = (a * (.60 + (.92 - k * .08) * q), y - (.06 + k * .20) * q, -.14); rod(nm("l1"), p1, p2, .062, C, r, r2=.052); rod(nm("l2"), p2, p3, .055, D, r, r2=.014)
        q = .6 if fold else 1; rod(nm("s1"), (a * .38, -.40, -.02), (a * (.38 + .34 * q), -.40 - .28 * q, .06), .065, C, r); o = ball(nm("s2"), (a * (.38 + .54 * q), -.40 - .44 * q, .07), .19 * (1 if not fold else .8), D, r, scale=(1.35, .80, .22), seg=16); o.rotation_euler[2] = R(-a * 40)
    r.matrix_world = M @ Matrix.Scale(s, 4); return r
def s_crab():
    """갑판 위 꽃게: 앞에 큰 한 마리, 뒤 상자에 세 마리가 가지런히"""
    for i in range(9): box(nm("dk"), (-2.0 + i * .5, 0, -.06), (.48, 8, .1), m("wood"), bevel=.015)
    bx, by, bw, bd = -.05, .52, 2.36, 1.02
    for a, b in (((0, -bd / 2), (bw, .07)), ((0, bd / 2), (bw, .07)), ((-bw / 2, 0), (.07, bd)), ((bw / 2, 0), (.07, bd))):
        for z in (.09, .25): box(nm("bx"), (bx + a[0], by + a[1], z), (*b, .13), m("mustard"), bevel=.01)
    box("bt", (bx, by, .04), (bw, bd, .04), m("dark"), bevel=0)
    for i in range(3): crab(T3(bx - .72 + i * .72, by - .04, .27) @ EU(16, 0, (4, -3, 5)[i]), .30, True)
    crab(T3(-.10, -1.04, .22) @ EU(16, 0, 6), .66); blob("nt", [((-1.9 + q * .3, 1.75 + (q % 3) * .15, .12), .32, (1.2, 1, .7)) for q in range(12)], "blue", None, vox=.05, smooth=3, wrinkle=.12); [ball(nm("f"), (-1.6 + q * .42, 1.6 + (q % 2) * .2, .42), .13, "red" if q % 2 else "mustard", seg=12) for q in range(8)]
    torus("rp", (-1.5, -1.95, .05), .30, .06, "khaki"); torus("rp2", (-1.5, -1.95, .15), .26, .06, "khaki"); box("gun", (0, 2.6, .45), (8, .25, 1.0), m("teal"), bevel=.04); box("gun2", (0, 2.6, 1.0), (8, .4, .12), m("white"), bevel=.03)
    return dict(cam=((.35, -5.0, 5.8), (.0, -.35, .15), 46), a=dict(crab=V3(-.13, -.72, .42)))
SH = dict(port=s_port, pour=s_pour, fa=s_fa, pasi=s_pasi, trade=s_trade, crab=s_crab)
def s_lone():
    """떠나는 배 한 척(작게 줄여 쓴다)"""
    water(); boat(T3(0, 0, 0) @ EU(0, 0, 150), 10, 3.0, ("teal", "white", "wood"), mast=4); return dict(cam=((0, -22, 4), (0, 0, 2.0), 50), a=dict(hz=V3(0, 9000, 4)))
SH["lone"] = s_lone
if __name__ == "__main__": PP.main(SH, sun=Vector((1, -.55, .38)).normalized())
