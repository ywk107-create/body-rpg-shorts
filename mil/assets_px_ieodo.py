"""MD111 이어도 해양과학기지·물속 암초 3D(화풍 v3) — 공개 사진 수준 개략 형상(다리 4개 철골 + 층층 갑판 + 헬기 이착륙판 + 관측탑). 1단위=1m, 수면 z=0, 바닥 z=-40, 꼭대기 +36.
물 자리는 흙(soil) 판 → 그림 쪽에서 px_look.ocean으로 칠한다.
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_ieodo.py <st,all,reef,dk,sat> out/MD111/px3"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from assets_px_lib import *
import assets_px_people as PP
import assets_px_fast as F; F.use(globals())
def lat(name, x, y, z0, z1, w0, w1, n, c="steel", r=.10):
    """격자 탑"""
    P = lambda i, k: (x + (w0 + (w1 - w0) * i / n) * (-1, 1, 1, -1)[k] / 2, y + (w0 + (w1 - w0) * i / n) * (-1, -1, 1, 1)[k] / 2, z0 + (z1 - z0) * i / n)
    for k in range(4):
        rod(f"{name}l{k}", P(0, k), P(n, k), r, c, verts=6)
        for i in range(n): rod(f"{name}d{k}{i}", P(i, k), P(i + 1, (k + 1) % 4), r * .65, c, verts=5); rod(f"{name}h{k}{i}", P(i + 1, k), P(i + 1, (k + 1) % 4), r * .65, c, verts=5)
def rail(name, x0, x1, y0, y1, z, c="white"):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
    for (a, b), (c_, d) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(c_ - a, d - b) / 1.6))
        for h in (.55, 1.1): rod(f"{name}r{a}{b}{h}", (a, b, z + h), (c_, d, z + h), .05, c, verts=4)
        for i in range(n): u = i / n; rod(f"{name}p{a}{b}{i}", (a + (c_ - a) * u, b + (d - b) * u, z), (a + (c_ - a) * u, b + (d - b) * u, z + 1.1), .05, c, verts=4)
def station(az=0.0, bed=-40):
    L_ = lambda z: 7.0 + (14 - z) * .085; Q4 = ((-1, -1), (1, -1), (1, 1), (-1, 1)); lv = [14, 5.5, -5, -17, -29, bed]
    for k, (a, b) in enumerate(Q4):
        for i in range(5): rod(f"leg{k}{i}", (a * L_(lv[i]), b * L_(lv[i]), lv[i]), (a * L_(lv[i + 1]), b * L_(lv[i + 1]), lv[i + 1]), .85, "copper" if i == 1 else "steel", verts=16)
        rod(f"pile{k}", (a * L_(bed + 6) * 1.06, b * L_(bed + 6) * 1.06, bed + 6), (a * L_(bed) * 1.08, b * L_(bed) * 1.08, bed - 1), 1.5, "steel", verts=16); c, d = Q4[(k + 1) % 4]
        for i in range(5):
            z0, z1 = lv[i], lv[i + 1]; rod(f"x{k}{i}", (a * L_(z0), b * L_(z0), z0), (c * L_(z1), d * L_(z1), z1), .38, "steel", verts=8); rod(f"y{k}{i}", (c * L_(z0), d * L_(z0), z0), (a * L_(z1), b * L_(z1), z1), .38, "steel", verts=8); rod(f"h{k}{i}", (a * L_(z1), b * L_(z1), z1), (c * L_(z1), d * L_(z1), z1), .34, "steel", verts=8)
    for i, (z, w, c) in enumerate(((10.2, 8.6, "steel"), (14.3, 11.0, "copper"), (18.6, 10.4, "steel"), (22.6, 10.4, "white"))): box(f"dk{i}", (0, 0, z), (w * 2, w * 1.8, .7), m(c), bevel=.05); rail(f"ra{i}", -w, w, -w * .9, w * .9, z + .35); [box(f"bm{i}{q}", (-w + 1.4 + q * (w * 2 - 2.8) / 6, -w * .9 - .05, z - .6), (.35, .3, .6), m("dark"), bevel=0) for q in range(7)]
    box("cab1", (-1.5, .6, 16.5), (14, 13.5, 3.6), m("white"), bevel=.1); box("cab2", (1.4, 1.0, 20.7), (11.5, 12, 3.5), m("white"), bevel=.1); box("cab1s", (-1.5, -6.2, 15.3), (14.05, .2, .5), m("navy"), bevel=0); box("cab2s", (1.4, -5.05, 21.9), (11.55, .2, .4), m("navy"), bevel=0)
    for i in range(6): box(f"wa{i}", (-7.2 + i * 2.1, -6.2, 16.9), (1.1, .2, 1.1), m("burnt" if i != 3 else "lamp"), bevel=0)
    for i in range(5): box(f"wb{i}", (-3 + i * 2.1, -5.06, 20.7), (1.1, .2, 1.1), m("burnt" if i != 1 else "lamp"), bevel=0)
    for i in range(3): box(f"wc{i}", (7.2, -3 + i * 3, 20.7), (.2, 1.1, 1.1), m("lamp" if i == 1 else "burnt"), bevel=0); box(f"we{i}", (5.55, -3.5 + i * 3, 16.9), (.2, 1.1, 1.1), m("burnt"), bevel=0)
    for i in range(3): cyl(f"tk{i}", (8.2, -6 + i * 3.4, 16.2), 1.2, 3.0, m("copper" if i == 0 else "white"), "Z", None, verts=16)
    # 헬기 이착륙판(왼쪽으로 내민 팔각)
    c = (-15.5, 0, 25.2); cyl("heli", c, 8.6, .6, m("dark"), "Z", None, verts=8).rotation_euler[2] = R(22.5); cyl("hel2", (c[0], 0, 25.52), 5.4, .06, m("white"), "Z", None, verts=32); cyl("hel3", (c[0], 0, 25.56), 4.8, .06, m("dark"), "Z", None, verts=32); box("H1", (c[0] - 1.2, 0, 25.62), (.6, 4, .06), m("white"), bevel=0); box("H2", (c[0] + 1.2, 0, 25.62), (.6, 4, .06), m("white"), bevel=0); box("H3", (c[0], 0, 25.62), (2.4, .6, .06), m("white"), bevel=0)
    for k in range(8): a = R(k * 45 + 22.5); rod(f"net{k}", (c[0] + 8.6 * math.cos(a), 8.6 * math.sin(a), 25), (c[0] + 9.9 * math.cos(a), 9.9 * math.sin(a), 25.5), .1, "white", verts=5)
    for b in (-4, 0, 4): rod(f"hs{b}", (-9.5, b, 15), (-19, b, 24.8), .32, "steel", verts=8); rod(f"ht{b}", (-9.5, b, 24.6), (-23, b, 24.8), .28, "steel", verts=8); rod(f"hu{b}", (-10, b, 24.6), (-14.2, b, 19.8), .2, "steel", verts=8)
    # 태양광판·관측탑·접시·풍향풍속계·기중기
    for i in range(4): o = box(f"pv{i}", (-3.6 + i * 2.7, -1.6, 23.9), (2.4, 4.4, .16), m("glass"), rot=(R(28), 0, 0), bevel=0); [box(f"pvl{i}{q}", (-3.6 + i * 2.7 - .6 + q * .6, -1.68, 24.0), (.07, 4.4, .1), m("white"), rot=(R(28), 0, 0), bevel=0) for q in range(3)]
    lat("tw", 4.6, 4.2, 22.9, 33.6, 2.6, 1.3, 6, "copper"); box("twp", (4.6, 4.2, 33.7), (2.6, 2.6, .25), m("steel"), bevel=0); rail("twr", 3.3, 5.9, 2.9, 5.5, 33.8); rod("ms", (4.6, 4.2, 33.7), (4.6, 4.2, 36), .12, "white", verts=6); ball("lmp", (4.6, 4.2, 34.5), .55, "lamp")
    rod("arm", (3.2, 4.2, 35.3), (6.0, 4.2, 35.3), .08, "white", verts=5)
    for k in range(3): a = R(az + k * 120); rod(f"cu{k}", (3.2, 4.2, 35.9), (3.2 + 1.0 * math.cos(a), 4.2 + 1.0 * math.sin(a), 35.9), .06, "white", verts=5); ball(f"cb{k}", (3.2 + 1.0 * math.cos(a), 4.2 + 1.0 * math.sin(a), 35.9), .34, "red", seg=10)
    rod("van", (6, 4.2, 35.3), (6, 4.2, 36.1), .06, "white", verts=5); box("vane", (6.3, 4.2, 36.0), (1.5, .08, .55), m("red"), bevel=0)
    o = cyl("dish", (8.2, -4.2, 25.4), .4, .9, m("white"), "Z", None, verts=24, r2=2.0); o.rotation_euler = (R(35), R(25), 0); rod("dsp", (8.2, -4.2, 22.9), (8.2, -4.2, 25), .28, "steel"); q = Vector((8.2, -4.2, 25.4)); d = o.rotation_euler.to_matrix() @ Vector((0, 0, 1)); rod("feed", q, q + d * 2.4, .08, "dark", verts=5)
    lat("cr", 9.6, 6.8, 18.9, 25.6, 1.4, 1.4, 3, "copper"); rod("cb", (9.6, 6.8, 25.4), (20.5, 3.5, 30.5), .3, "copper", verts=6); rod("cbl", (20.5, 3.5, 30.5), (20.5, 3.5, 21.5), .06, "dark", verts=4); box("hk", (20.5, 3.5, 21.2), (.5, .5, .8), m("dark"), bevel=0)
    for i in range(16): box(f"ld{i}", (7.9, -8.2, 1 + i * .8), (1.2, .12, .12), m("white"), bevel=0)
    for s in (-.6, .6): rod(f"ldr{s}", (7.9 + s, -8.2, 0), (7.9 + s, -8.2, 14), .09, "white", verts=5)
    for k in (-1, 1): box(f"bd{k}", (k * 7.9, -7.9, 3.0), (.9, .9, 4.2), m("lamp"), bevel=.1)
    return dict(top=Vector((4.6, 4.2, 36)), an=Vector((3.2, 4.2, 35.9)), dish=q, heli=Vector((c[0], -8, 25.2)), lamp=Vector((4.6, 4.2, 34.5)), **{f"w{k}": Vector((a * 8.2, b * 8.2, 0)) for k, (a, b) in enumerate(Q4)})
def water(): bpy.ops.mesh.primitive_plane_add(size=30000, location=(0, 0, 0)); bpy.context.object.name = "water"; bpy.context.object.data.materials.append(m("soil"))
def reef(x0, x1, y0, y1, f, n=(320, 120), c=("rock", "bag", "grass"), seed=6):
    """암초 땅: f(x)=바깥선 높이"""
    X, Y = np.meshgrid(np.linspace(x0, x1, n[0]), np.linspace(y0, y1, n[1]), indexing="ij"); N = SC.noise2; yr = y0 + 34 + (N(X * .05 + 3, X * 0 + 2, seed) - .5) * 14; front = np.clip(yr - Y, 0, 99); cr = np.abs(N(X * .11 + 5, Y * .05 + front * .02, seed + 3) - .5) * 2                                    # 앞쪽은 골이 팬 바위 비탈
    Z = f(X) - front * 1.5 * (.75 + .5 * N(X * .06, Y * .05, seed + 7)) - np.clip(Y - yr, 0, 999) * .16 - (1 - cr) ** 3 * np.clip(front, 0, 9) * .75 + (N(X * .09 + 3, Y * .09 + 5, seed) - .5) * 5 + (N(X * .27, Y * .27 + 9, seed + 1) - .5) * 3.4 + (N(X * .7, Y * .7, seed + 2) - .5) * 1.5; pk = Z.max(); Z = np.where(Z > -4.6 - 3, -4.6 - 3 * np.exp(-(Z + 7.6) / 3), Z)
    i = np.arange(X.size).reshape(X.shape); F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); me = bpy.data.meshes.new("reef"); me.from_pydata(np.stack([X, Y, Z], -1).reshape(-1, 3).tolist(), [], F.tolist()); o = bpy.data.objects.new("reef", me); bpy.context.collection.objects.link(o)
    for q in c: me.materials.append(m(q))
    k = N(X * .22 + 2, Y * .22 + Z * .2 + 40, seed + 4)[:-1, :-1].ravel(); me.polygons.foreach_set("material_index", np.where(k > .66, 2, np.where(k > .5, 1, 0)).astype(np.int32)); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.update(); return o
def prof(X, xs, zs): return np.interp(X, xs, zs)
def s_st(): k = station(); water(); return dict(cam=((38, -74, 7.5), (-3.5, 0, 17.5), 33), a={**k, "hz": Vector((-38e3, 74e3, 7.5))})
def s_stl(): k = station(); return dict(cam=((38, -74, 7.5), (-3.5, 0, 17.5), 33), a=k)
def s_all():
    k = station(); reef(-90, 90, -40, 60, lambda X: prof(X, (-90, -62, -44, -34, -26, -14, 90), (-34, -16, -4.8, -4.6, -13, -38, -41))); return dict(cam=((-17, -900, 2.6), (-17, 0, 2.6), 172), a={**k, "bed": Vector((9, -9, -40)), "peak": Vector((-38, -30, -4.6)), "sea": Vector((0, 0, 0))})
def s_reef():
    reef(-90, 30, -30, 60, lambda X: prof(X, (-90, -56, -42, -36, -24, 30), (-26, -13, -4.8, -4.6, -14, -34)), (420, 160)); return dict(cam=((-38, -300, -6.6), (-38, 0, -6.6), 190), a=dict(peak=Vector((-38, -24, -4.6)), sea=Vector((-38, -24, 0))))
def s_dk(az): k = station(az); return dict(cam=((30, -40, 26), (1.5, 0, 28.3), 40), a={**k, "hz": Vector((-30e3, 40e3, 26))})
def s_sat():
    r = empty("s", (0, 0, 0)); box("bd", (0, 0, 0), (2, 1.6, 2.2), m("copper"), r); box("bt", (0, -.82, .2), (1.4, .06, 1.2), m("white"), r, bevel=0)
    for s in (-1, 1): rod(f"a{s}", (s, 0, 0), (s * 1.8, 0, 0), .1, "steel", r); [box(f"p{s}{i}", (s * (2.9 + i * 2.1), 0, 0), (2.0, .08, 1.9), m("glass"), r, bevel=0) for i in range(3)]; [box(f"pl{s}{i}", (s * (2.4 + i * 1.05), -.06, 0), (.07, .06, 1.9), m("white"), r, bevel=0) for i in range(6)]
    o = cyl("d", (.2, -.6, -1.7), .2, .5, m("white"), "Z", r, verts=20, r2=1.1); o.rotation_euler = (R(160), 0, 0); r.rotation_euler = (R(18), R(-20), R(24)); return dict(cam=((0, -60, 0), (0, 0, 0), 60), a=dict(d=Vector((0, 0, -1.8))))
DK = {}
def s_dks():
    """풍속계가 도는 6단계(한 장면에서 연속)"""
    k = station(0); cs = [o for o in bpy.data.objects if o.name.startswith(("cu", "cb"))]; e = empty("spin", (3.2, 4.2, 35.9)); upd()
    for o in cs: o.parent = e; o.matrix_parent_inverse = e.matrix_world.inverted()
    def anim(i): e.rotation_euler[2] = R(i * 20); return {}
    return dict(cam=((30, -40, 26), (1.5, 0, 28.3), 40), a={**k, "hz": Vector((-30e3, 40e3, 26))}, n=6, anim=anim)
if __name__ == "__main__": PP.main(dict(st=s_st, all=s_all, reef=s_reef, sat=s_sat, dk=s_dks), sun=Vector((1, -.42, .40)).normalized())
