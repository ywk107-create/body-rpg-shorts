"""화풍 v3 하늘 3D 장면(MD101 극초음속) — X-43A(assets_px_hyper 모형 그대로)·부스터·B-52·코끝 단면·전파 접시를 '같은 노을 해'로 비춘다.
출력 형식·해·재질 이름은 assets_px_scene.py와 같다(_lit·_alb·_oid·_anchors.json). 형상은 공개 사진 수준 단순화, 내부 구조 아님.
사용: MIL_GPU=OPTIX <bpy python> mil/assets_px_sky.py <샷,샷,…> out/MD101/px3
샷: open0~4(앞 3/4, 기울기 5단계) side(옆) nose(코끝 단면) dish(전파 접시 언덕) b52 stk(부스터+시험기, 멀리) stkc(가까이) bstc(부스터만) hxc(시험기만, stkc와 같은 자리) hxd(접시 장면용, 조금 크게)"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(__file__))
import bpy
from mathutils import Vector
import assets_px_scene as SC
import assets_px_hyper as HX
import assets_sea as S
from assets_bpy import box, cyl, empty
m, R = SC.m, math.radians
HX.mat = lambda c, *a: m("white" if c[0] > .7 else "steel" if c[0] > .3 else "dark" if c[0] > .1 else "burnt")       # 모형 재질을 v3 재질 이름으로

SEC = [(1.85, .03, 0, .02), (1.3, .32, -.06, .10), (.6, .58, -.14, .22), (0, .72, -.18, .28), (-1.2, .74, -.18, .26), (-1.85, .70, -.04, .20)]
def hx_at(x):
    for a, b in zip(SEC, SEC[1:]):
        if b[0] <= x <= a[0]: u = (a[0] - x) / (a[0] - b[0]); return [a[i] + (b[i] - a[i]) * u for i in range(1, 4)]
def ring(x, k=1.0):
    hw, zb, zt = hx_at(x); c = hw * .25
    return [(x, y * k, z * k) for y, z in ((-hw, zb + .02), (-hw + c, zb), (hw - c, zb), (hw, zb + .02), (hw * .8, zt * .7), (hw * .35, zt), (-hw * .35, zt), (-hw * .8, zt * .7))]
def hyper(par=None, loc=(0, 0, 0), rot=(0, 0, 0), s=1.0):
    """시험기 + 판 이음선·점검창(결)"""
    k = HX.build_hx(); r = k["root"]; r.location = (0, 0, 0); bpy.context.view_layer.update()                    # 모형은 z=3에 떠 있음 → 원점에서 덧붙인다
    for i, x in enumerate((1.25, .75, .2, -.4, -1.0, -1.5)):
        a, b = ring(x + .007, 1.01), ring(x - .007, 1.01); S.mesh(f"seam{i}", a + b, [(j, (j + 1) % 8, (j + 1) % 8 + 8, j + 8) for j in range(8)], m("burnt"), r)
    for i, (x, y, w) in enumerate(((.45, 0, .16), (-.1, .12, .2), (-.1, -.12, .2), (-.7, 0, .3), (-1.25, .14, .14), (-1.25, -.14, .14))):
        zt = hx_at(x)[2]; box(f"hatch{i}", (x, y, zt + .004), (w, .16, .02), m("white" if i in (0, 3) else "steel"), r, bevel=0)
    for sgn in (-1, 1):                                                                                                          # 옆 모서리 검은 내열 띠
        v = [];
        for x in (1.3, .6, 0, -1.2, -1.8): hw, zb, zt = hx_at(x); v += [(x, sgn * hw * 1.012, zb + .015), (x, sgn * (hw * .96 + .008), zb + (zt * .7 - zb) * .35)]
        S.mesh(f"chine{sgn}", v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(4)], m("dark"), r)
    r.location = loc; r.rotation_euler = rot; r.scale = (s,) * 3
    if par: r.parent = par
    bpy.context.view_layer.update(); return k
def kv(k, *n): return {q: k[q].matrix_world.translation.copy() for q in n}

def s_open(roll):
    k = hyper(rot=(R(roll), R(-4), 0)); return dict(cam=((4.6, -5.2, 2.1), (.05, 0, .05), 33), a=kv(k, "nose", "tail", "top", "belly", "noz", "inlet"))
def s_side(): k = hyper(rot=(R(9), 0, 0)); return dict(cam=((0, -9, .9), (.05, 0, .1), 40), a=kv(k, "nose", "tail", "top", "belly", "noz", "inlet"))

# ---- 코끝 단면: 둥근 쐐기를 잘라 껍질·단열층·속이 보임 ----
def wedge(off, L=2.3, r=.34, half=17, n=14):
    """둥근 코 쐐기 외곽(off만큼 안쪽), 코끝이 x=0"""
    r2 = r - off; a = R(90 - half); c, s = math.cos(R(half)), math.sin(R(half)); P = [(-r + r2 * math.cos(-a + 2 * a * i / n), r2 * math.sin(-a + 2 * a * i / n)) for i in range(n + 1)]
    x, z = P[-1]; q = (z + (x + L) * math.tan(R(half))); return [(-L, -q)] + P + [(-L, q)]
def s_nose():
    root = empty("n", (0, 0, 0)); D = 2.0; P = wedge(0); n = len(P)
    for i in range(n - 1):                                                                                                        # 바깥 껍질(뒤로 물러나는 면), 판마다 따로 → 이음선
        (x0, z0), (x1, z1) = P[i], P[i + 1]
        for j in range(4 if i in (0, n - 2) else 1):
            y0, y1 = D * j / 4, D * (j + 1) / 4
            if i not in (0, n - 2): y0, y1 = 0, D
            S.mesh(f"sk{i}_{j}", [(x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0)], [(0, 1, 2, 3)], m("steel" if i in (0, n - 2) else "dark"), root)
    for k, (off, c) in enumerate(((0, "sec"), (.075, "secb"), (.17, "sec"), (.215, "dark"))): S.mesh(f"f{k}", [(x, -.004 * k, z) for x, z in wedge(off, r=.34 if k < 3 else .34)], [tuple(range(n))[::-1]], m(c), root)
    for i, x in enumerate((-.85, -1.35, -1.85)):                                                                                 # 칸막이 뼈대 + 구멍
        h = (.34 - .215) + (-x - .34) * math.tan(R(17)) + .02; box(f"rib{i}", (x, -.02, 0), (.05, .03, h * 2), m("steel"), root, bevel=0)
        for q in (-1, 1): box(f"rf{i}{q}", (x, -.03, q * (h - .03)), (.16, .03, .05), m("sec"), root, bevel=0)
    for i, x in enumerate((-.6, -1.1, -1.6)): box(f"bx{i}", (x, -.03, -.02 - .03 * i), (.22, .05, .12 + .05 * i), m("brick"), root, bevel=.01); cyl(f"wire{i}", (x - .25, -.05, .06 + .02 * i), .012, .3, m("copper"), "X", root, verts=8)
    return dict(cam=((-.35, -6.0, 1.35), (-.35, 0, .06), 66), a=dict(tip=Vector((0, 0, 0)), top=Vector((-1.2, 0, .6)), skin=Vector((-.9, 0, .47)), ins=Vector((-.9, 0, .36))))

# ---- 전파 접시 언덕 ----
def s_dish(az=0.0):
    SC.terrain(flat=4, seed=9); root = empty("d", (0, 0, 0)); W_, G_ = m("white"), m("steel")
    cyl("base", (0, 0, .35), 1.15, .7, m("rock"), "Z", None, verts=10); cyl("ped", (0, 0, 1.3), .55, 1.3, G_, "Z", None, verts=12, r2=.42); cyl("collar", (0, 0, 1.95), .62, .16, m("dark"), "Z", None, verts=16)
    for s in (-1, 1): box(f"yoke{s}", (0, s * .62, 2.5), (.5, .16, 1.2), G_, root)
    dish = empty("dish", (0, 0, 0)); n, rr = 28, 6; Rm = 2.35; f = 1.5; V = [(-.05, 0, 0)]; F = []
    for i in range(1, rr + 1):
        q = Rm * i / rr; V += [(q * q / (4 * f), q * math.cos(6.2832 * j / n), q * math.sin(6.2832 * j / n)) for j in range(n)]
    for p in range(0, n, 2):                                                                                                     # 꽃잎판 14장
        vs = [V[0]]; fs = []
        for i in range(rr): vs += [V[1 + i * n + (p + e) % n] for e in (0, 1, 2)]
        fs = [(0, 1, 2), (0, 2, 3)] + [(1 + i * 3 + e, 4 + i * 3 + e, 5 + i * 3 + e, 2 + i * 3 + e) for i in range(rr - 1) for e in (0, 1)]
        S.mesh(f"pet{p}", vs, fs, W_, dish)
    bpy.ops.mesh.primitive_torus_add(major_radius=Rm, minor_radius=.05, major_segments=40, minor_segments=8, location=(Rm * Rm / (4 * f), 0, 0), rotation=(0, R(90), 0)); o = bpy.context.object; o.data.materials.append(m("dark")); o.parent = dish
    for j in range(3):
        a = R(90 + j * 120); p = Vector((Rm * Rm * .72 / (4 * f), Rm * .85 * math.cos(a), Rm * .85 * math.sin(a))); q = Vector((1.75, 0, 0)); o = cyl(f"leg{j}", (p + q) / 2, .035, (q - p).length, m("dark"), "Z", None, verts=8); o.rotation_euler = (q - p).to_track_quat("Z", "Y").to_euler(); o.parent = dish
    cyl("feed", (1.72, 0, 0), .16, .3, m("steel"), "X", dish, verts=14); cyl("hub", (-.28, 0, 0), .5, .5, m("steel"), "X", dish, verts=14)
    dish.location = (0, 0, 2.9); dish.rotation_euler = (0, R(-47), R(-28)); bpy.context.view_layer.update()
    box("cab", (-3.6, 1.2, .75), (2.2, 1.6, 1.5), m("brick")); box("roof", (-3.6, 1.2, 1.56), (2.4, 1.8, .14), m("dark")); box("door", (-3.3, .38, .6), (.5, .06, 1.1), m("dark"), bevel=0); box("win", (-4.1, .38, .95), (.5, .06, .4), m("expl"), bevel=0)
    for i in range(3): cyl(f"mast{i}", (-4.4 + i * .5, 1.7, 2.3 + i * .3), .03, 1.6 + i * .5, m("steel"), "Z", None, verts=6)
    for i in range(9): x = -6 + i * 1.6; cyl(f"post{i}", (x, -2.9 + .1 * (i % 2), .45), .04, 1.0, m("dark"), "Z", None, verts=6); (i < 8) and [box(f"rail{i}{z}", (x + .8, -2.85, z), (1.6, .025, .03), m("dark"), bevel=0) for z in (.5, .85)]
    for i, (x, y, r) in enumerate(((2.4, -2.0, .4), (3.4, -1, .3), (-1.8, -2.3, .28), (4.6, .5, .5), (1.2, -3.8, .3), (-3.4, -4, .4))): SC.rock(x, y, r, i)
    for i, (x, y, h) in enumerate(((2.0, -2.8, .5), (3.0, -3.3, .5), (-1.0, -3.6, .5), (-2.6, -2.4, .4), (4.4, -2.4, .5), (.3, -4.6, .5))): SC.grass(x, y, h, i, 12)
    return dict(cam=((1.6, -12.5, 1.35), (1.35, 0, 4.15), 27), a=dict(feed=dish.matrix_world @ Vector((1.8, 0, 0)), rim=dish.matrix_world @ Vector((1, 0, 0)), hz=Vector((0, 9000, 1.35))))

# ---- B-52(개략)·부스터 ----
def lathe(name, prof, c, par, n=20, axis_z=0.0, sy=1.0, y=0.0):
    v = [(x, y + r * sy * math.cos(6.2832 * j / n), axis_z + r * math.sin(6.2832 * j / n)) for x, r in prof for j in range(n)]
    o = S.mesh(name, v, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(prof) - 1) for j in range(n)] + [tuple(range(n))[::-1], tuple(range((len(prof) - 1) * n, len(prof) * n))], m(c), par)
    for p in o.data.polygons: p.use_smooth = len(p.vertices) == 4
    return o
def slab(name, P, th, c, par):
    """평면 다각형 P[(x,y,z)] 4점을 두께 th 판으로"""
    n = len(P); v = [(x, y, z - th / 2) for x, y, z in P] + [(x, y, z + th / 2) for x, y, z in P]; return S.mesh(name, v, [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], m(c), par)
def fin(name, P, y, th, c, par):
    n = len(P); v = [(x, y - th / 2, z) for x, z in P] + [(x, y + th / 2, z) for x, z in P]; return S.mesh(name, v, [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], m(c), par)
PYL = Vector((3.5, -5.6, -.95))                                                                                                  # 오른쪽 날개 안쪽 매다는 자리
def b52():
    r = empty("b", (0, 0, 0))
    for i, (a, b, c) in enumerate(((24, 21.5, "dark"), (21.5, 14, "steel"), (14, 4, "steel"), (4, -8, "steel"), (-8, -16, "steel"), (-16, -24, "steel"))):   # 동체 마디(이음선)
        rad = lambda x: 1.85 * min(1, ((24.2 - x) / 5.5) ** .55) if x > 18 else 1.85 if x > -8 else 1.85 - (-8 - x) / 16 * 1.15
        xs = [a + (b - a) * q / 6 for q in range(7)]; lathe(f"fus{i}", [(x, max(.08, rad(x))) for x in xs], c, r, axis_z=0 if i < 4 else 0)
    box("wind", (21.0, 0, 1.25), (1.5, 1.7, .5), m("burnt"), r, rot=(0, R(24), 0), bevel=.1); lathe("strip", [(17.5, 1.9), (17.2, 1.9)], "burnt", r); box("belly", (2, 0, -1.7), (22, 1.9, .5), m("dark"), r, bevel=.2)
    for s in (-1, 1):
        w = [(7.5, s * 1.2, 1.2), (-3.0, s * 1.2, 1.2), (-9.2, s * 14, .75), (-14.0, s * 28, .1), (-11.2, s * 28, .1)]; slab(f"wing{s}", w, .55, "steel", r)
        slab(f"flap{s}", [(-1.9, s * 2, .86), (-3.1, s * 2, .86), (-9.2, s * 13.8, .4), (-8.0, s * 13.8, .4)], .3, "dark", r)
        for j, (y, x, z) in enumerate(((10.2, 3.3, -1.3), (17.5, -2.6, -1.35))):
            fin(f"py{s}{j}", [(x + 1.5, z + .5), (x - 3.2, z + .5), (x - 4.0, z + 2.0), (x - .6, z + 2.0)], s * y, .3, "dark", r)
            for e in (-1, 1): lathe(f"eng{s}{j}{e}", [(x + 2.4, .52), (x + 2.2, .68), (x + .4, .74), (x - 1.8, .60), (x - 2.6, .40)], "steel", r, n=16, axis_z=z, y=s * y + e * .74); lathe(f"in{s}{j}{e}", [(x + 2.43, .5), (x + 2.40, .5)], "burnt", r, n=16, axis_z=z, y=s * y + e * .74)
        slab(f"stab{s}", [(-17.5, s * .5, .9), (-21.6, s * .5, .9), (-25.2, s * 8, 1.0), (-23.0, s * 8, 1.0)], .3, "steel", r); lathe(f"tank{s}", [(-9, .1), (-10.4, .45), (-14, .45), (-16, .1)], "white", r, n=12, axis_z=-.7, y=s * 23)
    fin("tailf", [(-15.2, 1.3), (-23.6, 1.0), (-25.4, 9.6), (-22.6, 9.6)], 0, .4, "steel", r); fin("rud", [(-22.7, 1.2), (-24.0, 1.1), (-25.6, 9.4), (-24.5, 9.4)], 0, .45, "dark", r)
    fin("pylon", [(8.4, -.95), (-3.5, -.95), (-2.6, .9), (6.4, .9)], PYL.y, .35, "white", r); return r
def booster(par):
    """페가수스 계열 부스터(개략): 흰 통 + 삼각날개 + 꼬리날개 3장 + 앞 연결부. 길이 약 11m, 앞이 +X"""
    lathe("bs1", [(-5.0, .64), (-1.2, .64)], "white", par); lathe("bs2", [(-1.2, .645), (-1.0, .645)], "burnt", par); lathe("bs3", [(-1.0, .64), (2.6, .64)], "white", par); lathe("bs4", [(2.6, .64), (2.85, .645)], "burnt", par); lathe("bs5", [(2.85, .64), (4.2, .40), (4.9, .34)], "dark", par)
    lathe("noz", [(-5.0, .34), (-5.7, .55)], "burnt", par); slab("bw", [(1.4, 0, .66), (-2.6, -3.1, .66), (-3.6, -3.1, .66), (-3.6, 3.1, .66), (-2.6, 3.1, .66)], .14, "steel", par)
    fin("bf", [(-3.7, .6), (-4.9, .6), (-5.1, 1.9), (-4.6, 1.9)], 0, .1, "dark", par)
    for s in (-1, 1): slab(f"bf{s}", [(-3.7, s * .55, -.1), (-4.9, s * .55, -.1), (-5.1, s * 1.8, -.4), (-4.6, s * 1.8, -.4)], .1, "dark", par)
    for i in range(3): box(f"bmark{i}", (-.2 + i * .9, -.645, 0), (.45, .02, .5), m("dark" if i == 1 else "steel"), par, bevel=0)
def stack(boost=True, hx=True):
    r = empty("st", (0, 0, 0)); k = None
    if boost: booster(r)
    if hx: k = hyper(r, (6.6, 0, .0))
    return r, k
BC = ((34, -52, -21), (-1.5, 0, 0), 21)
def s_b52(): b52(); return dict(cam=BC, a=dict(pyl=PYL, nose=Vector((24, 0, 0)), tail=Vector((-24, 0, 1))))
def s_stk(): r, k = stack(); r.location = PYL + Vector((-1, 0, -.72)); bpy.context.view_layer.update(); return dict(cam=BC, a=dict(c=r.location.copy(), noz=r.location + Vector((-5.7, 0, 0)), nose=r.location + Vector((8.5, 0, 0))))
def s_close(b, h, lens=23):
    r, k = stack(b, h); r.rotation_euler = (R(4), R(-9), 0); bpy.context.view_layer.update(); W_ = r.matrix_world
    return dict(cam=((9.0, -20, -3.2), (1.7, 0, .3), lens), a={n: W_ @ Vector(v) for n, v in dict(noz=(-5.7, 0, 0), nose=(8.5, 0, 0), join=(4.8, 0, 0), hnoz=(5.35, 0, -.27), c=(0, 0, 0), hc=(6.6, 0, .1)).items()})

SC.SHOTS.update({**{f"open{i}": (lambda q=q: s_open(q)) for i, q in enumerate((-2, 2, 6, 10, 14))}, "side": s_side, "nose": s_nose, "dish": s_dish, "b52": s_b52, "stk": s_stk,
                 "stkc": lambda: s_close(True, True), "bstc": lambda: s_close(True, False), "hxc": lambda: s_close(False, True), "hxd": lambda: s_close(False, True, 29)})
if __name__ == "__main__":
    out = os.path.abspath(sys.argv[-1]); os.makedirs(out, exist_ok=True)
    for n in sys.argv[-2].split(","): SC.render(n, out)
