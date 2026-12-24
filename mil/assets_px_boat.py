"""화풍 v3 고속정 3D 장면(MD100 검독수리) — 검독수리-B급·유도로켓(assets_px_navy 모형 그대로)·작은 표적 배·차량형 발사대(개념)를 '같은 노을 해'로 비춘다.
물 자리는 z=0 흙(soil) 판 → 그림 쪽에서 px_look.ocean으로 바꿔 칠한다. 발사대 앞면은 칸 없는 덮개(발수 비공개). 형상은 공개 사진 수준 단순화.
사용: MIL_GPU=OPTIX <bpy python> mil/assets_px_boat.py <샷,…> out/px3_md100
샷: boat0~4(앞 3/4, 앞들림 5단계) side(옆) pod(발사대 가까이) rk·rks·rkp(로켓 크게·작게·발사대용 45도) tb0~2·tbs(작은 표적 배, 출렁임·멀리) trk0~6(차량형, 발사 상자 들림)"""
import sys, os, math, random, json
sys.path.insert(0, os.path.dirname(__file__))
import bpy
from mathutils import Vector
import assets_bpy as A
import assets_px_scene as SC
import assets_px_navy as PN
import assets_sea as S
from assets_bpy import box, cyl, empty
m, R = SC.m, math.radians
def bymat(c, *a, **k):
    r, g, b = c[:3]; y = (r + g + b) / 3; return m("copper" if r > .5 and b < .2 else "white" if y > .6 else "steel" if y > .3 else "dark" if y > .1 else "burnt")
PN.mat = S.mat = bymat
def water(): bpy.ops.mesh.primitive_plane_add(size=600, location=(0, 0, 0)); bpy.context.object.name = "water"; bpy.context.object.data.materials.append(m("soil"))
HZ = Vector((-9000, 9000, .6))

def boat(pitch=0.0, roll=0.0, yaw=-38, el=28, z=-.02):
    k = PN.build_pkmr(yaw, el); r = k["root"]; box("keel", (-.25, 0, -.14), (3.5, .56, .28), m("dark"), r, bevel=.05); box("keelf", (1.55, 0, -.06), (.9, .16, .2), m("dark"), r, bevel=.03)
    zd = lambda x: .3 + .1 * max(0, ((x + 2.2) / 4.4 - .55) / .45) ** 2; hw = lambda x: .36 * (max(.03, ((2.2 - x) / 4.4 / .34)) ** .62 if x > .704 else 1)
    for s in (-1, 1):                                                                                                            # 난간·띠·이음선·통풍구(결)
        for i in range(24): x = -2.1 + i * .175; w = hw(x) - .012; cyl(f"rl{s}{i}", (x, s * w, zd(x) + .045), .0045, .09, m("dark"), "Z", r, verts=5)
        for i in range(23):
            x = -2.1 + i * .175; a, b = Vector((x, s * (hw(x) - .012), zd(x) + .088)), Vector((x + .175, s * (hw(x + .175) - .012), zd(x + .175) + .088)); o = cyl(f"rw{s}{i}", (a + b) / 2, .0035, (b - a).length, m("dark"), "Z", r, verts=4); o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
        for i, x in enumerate((-1.5, -.8, -.1, .55)): box(f"seam{s}{i}", (x, s * .357, .16), (.012, .01, .26), m("dark"), r, bevel=0)
        for i in range(3): box(f"vent{s}{i}", (-.45 + i * .16, s * .333, zd(0) + .2), (.10, .01, .08), m("burnt"), r, bevel=0)
        box(f"door{s}", (.12, s * .333, zd(0) + .15), (.10, .012, .2), m("white"), r, bevel=0); cyl(f"whip{s}", (-.35, s * .2, zd(0) + .72), .006, .8, m("dark"), "Z", r, verts=5); cyl(f"jet{s}", (-2.2, s * .17, .07), .07, .08, m("burnt"), "X", r, verts=14)
    for z_, w in ((.95, .34), (.84, .46)): box(f"yard{z_}", (.25, 0, zd(.25) + z_), (.03, w, .02), m("dark"), r, bevel=0)
    r.location = (0, 0, z); r.rotation_euler = (R(roll), -R(pitch), 0); bpy.context.view_layer.update(); return k
W3 = lambda k, v: k["root"].matrix_world @ Vector(v)
def s_boat(p, ro):
    k = boat(p, ro); water(); g = lambda n: k[n].matrix_world.translation.copy()
    return dict(cam=((5.0, -4.5, .60), (.0, 0, .60), 33), a=dict(pod=g("pod"), cell=g("cell"), muzzle=g("muzzle"), mast=g("mast"), bow=W3(k, (2.2, 0, .1)), stern=W3(k, (-2.2, -.3, .05)), hz=HZ))
def s_side():
    k = boat(1.0, 0); water(); g = lambda n: k[n].matrix_world.translation.copy()
    return dict(cam=((.05, -13, .95), (.05, 0, .55), 46), a=dict(pod=g("pod"), gun=g("gun"), muzzle=g("muzzle"), mast=g("mast"), bow=W3(k, (2.2, 0, .3)), stern=W3(k, (-2.2, 0, .1)), hz=HZ))
def s_pod():
    k = boat(0, 0, -30, 30); water(); g = lambda n: k[n].matrix_world.translation.copy(); f = g("cell"); d = (g("cell") - g("pod")).normalized()
    for i, (dx, dz) in enumerate(((-.2, .12), (.2, .12), (-.2, -.12), (.2, -.12))): o = box(f"lug{i}", (-1.45 + dx * 1.15, -.262, .3 + .3 + dz * 1.05), (.03, .02, .03), m("steel"), None, bevel=0); o.parent = k["pod"]; o.matrix_parent_inverse = bpy.data.objects["pod_face"].matrix_parent_inverse.copy()
    return dict(cam=((.02, -2.55, .92), (-1.12, 0, .80), 42), a=dict(cell=f, out=f + (k["pod"].matrix_world.to_quaternion() @ Vector((0, -1, 0))) * .8, pod=g("pod"), hz=HZ, **{f"c{i}": g(f"c{i}") for i in range(12)}))
def s_rk(lens, el=24):
    k = PN.rocket("rk", 3.2, .19); r = k["root"]; r.rotation_euler = (R(20), -R(el), R(-18)); bpy.context.view_layer.update(); return dict(cam=((0, -9, 0), (0, 0, 0), lens), a={n: k[n].matrix_world.translation.copy() for n in ("head", "mid", "tail")})
def s_tb(p, lens=25):
    """작은 고속 보트(특정 국가·기종 아님): 뱃머리가 왼쪽 앞"""
    r = empty("tb", (0, 0, 0)); M = {"HULL": m("dark"), "DECK": m("rock")}; S.hull("h", 3.0, .82, .30, .001, M, r, sheer=.22, bow_len=.5, flare=.8); box("kl", (-.2, 0, -.1), (2.0, .5, .2), m("dark"), r)
    box("cab", (-.25, 0, .47), (.7, .52, .34), m("rock"), r, bevel=.05); box("cw", (.12, 0, .52), (.05, .44, .15), m("burnt"), r, rot=(0, R(-25), 0), bevel=0); box("roof", (-.3, 0, .66), (.72, .56, .04), m("dark"), r); cyl("an", (-.5, 0, .95), .012, .6, m("dark"), "Z", r, verts=5); box("rail", (-.62, 0, .8), (.03, .5, .03), m("steel"), r, bevel=0)
    for s in (-1, 1): box(f"eng{s}", (-1.5, s * .18, .24), (.22, .16, .36), m("burnt"), r, bevel=.03); box(f"st{s}", (.1, s * .40, .27), (1.7, .02, .05), m("copper"), r, bevel=0)
    r.rotation_euler = (R(4), -R(p), R(205)); bpy.context.view_layer.update(); water(); return dict(cam=((.0, -9.5, 1.5), (0, 0, .35), lens), a=dict(c=Vector((0, 0, .35)), bow=r.matrix_world @ Vector((1.4, 0, .05)), stern=r.matrix_world @ Vector((-1.5, 0, 0)), hz=HZ))

def truck(el):
    r = empty("t", (0, 0, 0)); O_ = m("brick"); D_ = m("dark"); G_ = m("steel")
    box("frame", (0, 0, 1.0), (8.4, .95, .32), D_, r); box("bed", (-1.2, 0, 1.30), (5.8, 2.5, .22), O_, r)
    box("cab", (3.35, 0, 1.95), (1.9, 2.5, 1.55), O_, r, bevel=.14); box("nose", (4.32, 0, 1.42), (.35, 2.4, .62), O_, r, bevel=.06); box("ws", (4.28, 0, 2.28), (.06, 2.1, .58), m("burnt"), r, rot=(0, R(-9), 0), bevel=0); box("roofh", (3.2, 0, 2.77), (.8, 1.0, .12), D_, r)
    for s in (-1, 1):
        box(f"win{s}", (3.45, s * 1.26, 2.28), (.75, .03, .5), m("burnt"), r, bevel=0); box(f"dr{s}", (3.35, s * 1.262, 1.75), (1.1, .015, .03), D_, r, bevel=0); box(f"hd{s}", (3.05, s * 1.27, 1.88), (.16, .03, .05), G_, r, bevel=0); box(f"lt{s}", (4.51, s * .9, 1.42), (.04, .3, .18), m("expl"), r, bevel=0); box(f"mr{s}", (4.25, s * 1.42, 2.4), (.06, .14, .36), D_, r, bevel=0); box(f"stp{s}", (3.35, s * 1.2, .85), (.8, .2, .08), G_, r, bevel=0)
        for i, x in enumerate((.9, -.35)): box(f"bx{s}{i}", (x, s * 1.12, 1.02), (.95, .34, .42), O_, r); box(f"bl{s}{i}", (x, s * 1.30, 1.05), (.08, .02, .1), G_, r, bevel=0)
        for i, x in enumerate((3.2, -1.7, -3.0)):
            cyl(f"wh{s}{i}", (x, s * 1.02, .6), .6, .42, m("burnt"), "Y", r, verts=28); cyl(f"hb{s}{i}", (x, s * 1.24, .6), .30, .04, O_, "Y", r, verts=18); cyl(f"hc{s}{i}", (x, s * 1.27, .6), .11, .05, G_, "Y", r, verts=10)
            box(f"fd{s}{i}", (x, s * 1.1, 1.27), (1.35, .36, .07), D_, r, bevel=0)
        box(f"jk{s}", (-4.0, s * 1.05, .55), (.2, .2, 1.1), G_, r); cyl(f"jp{s}", (-4.0, s * 1.05, .05), .28, .1, D_, "Z", r, verts=12)
    cyl("tt", (-2.4, 0, 1.5), .95, .22, D_, "Z", r, verts=22); e = empty("elv", (-3.3, 0, 1.75), r)
    box("podb", (-1.25, 0, 2.42), (4.1, 2.1, 1.15), O_, e, bevel=.06)
    for i in range(5): box(f"rib{i}", (-3.05 + i * .9, 0, 2.42), (.09, 2.18, 1.23), m("dark") if i in (0, 4) else O_, e, bevel=0)
    box("face", (.81, 0, 2.42), (.03, 1.86, .92), m("burnt"), e, bevel=0); box("cradle", (-1.6, 0, 1.78), (3.4, 1.2, .14), D_, e)
    for s in (-1, 1): box(f"pl{s}", (-1.2, s * 1.06, 2.42), (1.2, .03, .5), G_, e, bevel=0)
    e.rotation_euler = (0, -R(el), 0); bpy.context.view_layer.update()
    for s in (-1, 1):                                                                                                            # 유압 기둥
        a, b = Vector((-.6, s * .72, 1.45)), e.matrix_world @ Vector((1.55, s * .72, .08)); o = cyl(f"hy{s}", (a + b) / 2, .075, max(.05, (b - a).length), G_, "Z", None, verts=10); o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    return r, e
def s_trk(el):
    r, e = truck(el); g = SC.terrain(flat=6, seed=14); import bmesh
    bm = bmesh.new(); bm.from_mesh(g.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y > 9 + 1.6 * math.sin(v.co.x * .35) + .7 * math.sin(v.co.x * 1.1)], context="VERTS"); bm.to_mesh(g.data); bm.free()   # 뒤쪽은 바다가 보이게 잘라 냄(바닷가)
    for i, (x, y, q) in enumerate(((6.2, -2.8, .36), (4.4, -4.4, .30), (-5.4, -2.6, .34), (-3.2, -4.2, .26), (7.2, 3.0, .7), (-6.8, 5.2, .9), (1.2, 7.4, .6), (3.8, 7.9, .4))): SC.rock(x, y, q, i)
    for i, (x, y, h) in enumerate(((5.4, -3.6, .6), (2.4, -4.6, .55), (-1.2, -3.8, .5), (-4.6, -3.6, .6), (6.8, -1.2, .5), (-6, 1, .6), (.4, -5.2, .5))): SC.grass(x, y, h, i, 12)
    return dict(cam=((10.5, -12.5, 2.9), (.3, 0, 2.75), 27), a=dict(face=e.matrix_world @ Vector((4.1, 0, .67)), pod=e.matrix_world @ Vector((2, -1.05, .67)), cab=Vector((3.4, -1.3, 2.2)), hz=Vector((-9000, 9000, 2.9))))

SC.SHOTS.update({**{f"boat{i}": (lambda p=p, q=q: s_boat(p, q)) for i, (p, q) in enumerate(((.5, 1.5), (1.8, .5), (3.0, -.5), (4.2, -1.2), (5.2, -2)))}, "side": s_side, "pod": s_pod, "rk": lambda: s_rk(40), "rks": lambda: s_rk(8), "rkp": lambda: s_rk(20, 46), "tbs": lambda: s_tb(6, 11),
                 **{f"tb{i}": (lambda p=p: s_tb(p)) for i, p in enumerate((2, 6, 10))}, **{f"trk{i}": (lambda e=e: s_trk(e)) for i, e in enumerate((0, 5, 10, 15, 20, 25, 29))}})
def render(name, out):
    """SC.render와 같은 3패스지만 모형을 한 번만 만든다(약 3배 빠름)"""
    A.ENGINE = "CYCLES"; sc = A.reset("day"); k = SC.SHOTS[name]()
    for l in [o for o in sc.objects if o.type == "LIGHT"]: bpy.data.objects.remove(l, do_unlink=True)
    w = sc.world; w.node_tree.links.clear(); bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (1, 1, 1, 1); bg.inputs["Strength"].default_value = .16
    bpy.ops.object.light_add(type="SUN"); s = bpy.context.object; s.rotation_euler = SC.SUN.to_track_quat("Z", "Y").to_euler(); s.data.energy = 3.0; s.data.angle = R(.6)
    sc.cycles.samples = 64; sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; sc.view_settings.exposure = 0; sc.view_layers[0].material_override = SC.mat((.8, .8, .8), 1.0)
    cam, _ = A.camera(*k["cam"]); cam.data.clip_end = 20000; bpy.context.view_layer.update()
    for tag in ("lit", "alb", "oid"):
        if tag != "lit":
            sc.view_layers[0].material_override = None; sc.render.engine = "BLENDER_WORKBENCH"; sh = sc.display.shading; sc.display.render_aa = "OFF"; sh.light = "FLAT"; sh.show_cavity = sh.show_shadows = sh.show_object_outline = False; sh.color_type = "MATERIAL" if tag == "alb" else "RANDOM"
        sc.render.filepath = f"{out}/{name}_{tag}.png"; bpy.ops.render.render(write_still=True)
    json.dump({n: A.proj(sc, cam, v) for n, v in k["a"].items()}, open(f"{out}/{name}_anchors.json", "w")); print("scene done", name, flush=True)

if __name__ == "__main__":
    out = os.path.abspath(sys.argv[-1]); os.makedirs(out, exist_ok=True)
    for n in sys.argv[-2].split(","): render(n, out)
