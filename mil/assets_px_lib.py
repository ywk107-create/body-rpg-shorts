"""화풍 v3 3D 공용 부품(그룹 C 편들이 돌려씀): assets_px_scene의 땅·풀·바위·렌더 + 돌림체·판·관·덩어리(사람 몸) + 추가 재질.
편 파일은 SHOTS에 함수(→ dict(cam, a))를 넣고 main()만 부른다. 해 방향은 편마다 sun((x, y, z))로 바꾼다(화면 오른쪽 유지)."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import numpy as np
from mathutils import Vector, Matrix
import assets_px_scene as SC
import assets_sea as S
from assets_bpy import box, cyl, empty, mat
R = math.radians; mesh = S.mesh
SC.M.update(skin=(.78, .48, .30), snow=(.70, .78, .92), red=(.62, .06, .04), navy=(.06, .12, .30), glass=(.10, .45, .55), lamp=(1.0, .60, .02), conc=(.42, .40, .36), teal=(.02, .30, .28))
m = SC.m
def sun(v): SC.SUN = Vector(v).normalized()
def drop(*pre):
    for o in list(bpy.context.scene.objects):
        if o.name.startswith(pre): bpy.data.objects.remove(o, do_unlink=True)
def upd(): bpy.context.view_layer.update()

def lathe(name, prof, c, par=None, n=20, y=0.0, z=0.0, sy=1.0, a0=0.0, a1=360.0, caps=True, smooth=True):
    """X축 돌림체 [(x, r)]. a0~a1만 남기면 잘린 통"""
    full = a1 - a0 >= 360; k = n if full else n + 1; v = []
    for x, r in prof:
        for j in range(k): a = R(a0 + (a1 - a0) * j / n); v.append((x, y + r * sy * math.cos(a), z + r * math.sin(a)))
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(prof) - 1) for j in range(n if full else n)]
    if full and caps: f += [tuple(range(k))[::-1], tuple(range((len(prof) - 1) * k, len(prof) * k))]
    o = mesh(name, v, f, m(c) if isinstance(c, str) else c, par)
    for p in o.data.polygons: p.use_smooth = smooth and len(p.vertices) == 4
    return o
def prism(name, P, d, c, par=None):
    """평면 다각형 P[(x,y,z)]를 벡터 d만큼 밀어낸 덩이"""
    n = len(P); d = Vector(d); v = [tuple(Vector(p)) for p in P] + [tuple(Vector(p) + d) for p in P]
    return mesh(name, v, [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], m(c), par)
def slab(name, P, th, c, par=None): return prism(name, [(x, y, z - th / 2) for x, y, z in P], (0, 0, th), c, par)
def fin(name, P, y, th, c, par=None): return prism(name, [(x, y - th / 2, z) for x, z in P], (0, th, 0), c, par)
def rod(name, p, q, r, c, par=None, r2=None, verts=10):
    p, q = Vector(p), Vector(q); o = cyl(name, tuple((p + q) / 2), r, (q - p).length, m(c), "Z", None, verts=verts, r2=r2); o.rotation_euler = (q - p).to_track_quat("Z", "Y").to_euler()
    if par: o.parent = par
    return o
def tube(name, pts, r, c, par=None):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 3; sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o); cu.materials.append(m(c)); o.parent = par; return o
def ball(name, loc, r, c, par=None, scale=(1, 1, 1), rot=(0, 0, 0), seg=20):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=loc, rotation=rot); o = bpy.context.object; o.name = name; o.scale = scale; o.data.materials.append(m(c)); bpy.ops.object.shade_smooth(); o.parent = par; return o
def torus(name, loc, r, w, c, par=None, rot=(0, 0, 0), scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=w, major_segments=36, minor_segments=10, location=loc, rotation=rot); o = bpy.context.object; o.name = name; o.scale = scale; o.data.materials.append(m(c)); bpy.ops.object.shade_smooth(); o.parent = par; return o
def blob(name, balls, c, par=None, vox=.02, smooth=6, wrinkle=0.0, seed=1):
    """공 [(loc, r, (sx,sy,sz))]을 하나로 녹여 붙인 덩어리(얼굴·옷). wrinkle=옷 주름 깊이"""
    obs = [ball(f"{name}{i}", b[0], b[1], c, None, b[2] if len(b) > 2 else (1, 1, 1), b[3] if len(b) > 3 else (0, 0, 0)) for i, b in enumerate(balls)]
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bpy.ops.object.join(); o = bpy.context.object; o.name = name
    q = o.modifiers.new("r", "REMESH"); q.mode = "VOXEL"; q.voxel_size = vox; q.use_smooth_shade = True; s = o.modifiers.new("s", "SMOOTH"); s.iterations = smooth; s.factor = .5
    if wrinkle:
        tx = bpy.data.textures.new(name, "CLOUDS"); tx.noise_scale = vox * 9; tx.noise_depth = 2; d = o.modifiers.new("d", "DISPLACE"); d.texture = tx; d.strength = wrinkle; d.texture_coords = "GLOBAL"
    o.parent = par; return o
def snowfield(seed=4, amp=1.0, c="snow", size=90, flat=3.0):
    o = SC.terrain(flat=flat, seed=seed); o.name = "field"; o.data.materials.clear(); o.data.materials.append(m(c)); o.scale[2] = amp; return o
class Proto:
    """한 번 만든 소품을 옮겨 찍기(빠름): with Proto() as p: …만들기…  →  p.at((x, y, z), 회전, 크기)"""
    def __enter__(s): s.b = set(bpy.data.objects); return s
    def __exit__(s, *e):
        upd(); s.o = [(o, o.matrix_world.copy()) for o in bpy.data.objects if o not in s.b and o.data]; s.n = 0; dg = bpy.context.evaluated_depsgraph_get(); s.m = [(bpy.data.meshes.new_from_object(o.evaluated_get(dg)), q) for o, q in s.o]
        for o in [o for o in bpy.data.objects if o not in s.b]: bpy.data.objects.remove(o, do_unlink=True)
        if s.j: s.merge()
    def __init__(s, join=False): s.j = join                                                       # join=재질별로 한 덩이로 합침(수백 번 찍을 건물용)
    def merge(s):
        G_ = {}
        for d, w in s.m:
            nm = d.materials[0].name if d.materials else ""; g = G_.setdefault(nm, ([], [], d.materials[0] if d.materials else None)); b = len(g[0]); g[0].extend(tuple(w @ v.co) for v in d.vertices); g[1].extend(tuple(b + i for i in f.vertices) for f in d.polygons)
        s.m = []
        for nm, (v, f, mt) in G_.items(): d = bpy.data.meshes.new("j" + nm); d.from_pydata(v, [], f); d.update(); mt and d.materials.append(mt); s.m.append((d, Matrix.Identity(4)))
    def at(s, loc, rot=0.0, k=1.0):
        q = Matrix.Translation(loc) @ Matrix.Rotation(rot, 4, "Z") @ Matrix.Scale(k, 4)
        for d, w in s.m: o = bpy.data.objects.new(f"{d.name}_{s.n}", d); s.n += 1; o.matrix_world = q @ w; bpy.context.collection.objects.link(o)
def render(name, k, out, spp=48):
    """한 번만 만들어 3패스를 뽑는다(명암 → 재질 색 → 부품 색). k: cam, a(앵커), lights={층이름: [(위치, 세기, 반지름)]}(해 없이 등불만 켠 명암 → <샷><층>_lit), amb=주변광
    k["anim"]=[(이름, fn)]: 한 번 만든 장면을 fn()으로 움직여 가며 여러 장(fn이 앵커 dict를 돌려줌)"""
    if "anim" in k:
        for n, fn in k["anim"]: a = fn(); upd(); render(n, {**{q: v for q, v in k.items() if q != "anim"}, "a": a}, out, spp)
        return
    import assets_bpy as A, shutil
    sc = bpy.context.scene
    for l in [o for o in sc.objects if o.type == "LIGHT"]: bpy.data.objects.remove(l, do_unlink=True)
    w = sc.world; w.node_tree.links.clear(); bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (1, 1, 1, 1); bg.inputs["Strength"].default_value = k.get("amb", .16)
    bpy.ops.object.light_add(type="SUN"); s = bpy.context.object; s.rotation_euler = SC.SUN.to_track_quat("Z", "Y").to_euler(); s.data.energy = k.get("sun", 3.0); s.data.angle = R(.6)
    sc.cycles.samples = spp; sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; sc.view_settings.exposure = 0; vl = sc.view_layers[0]; vl.material_override = mat((.8, .8, .8), 1.0)
    sc.render.engine = "CYCLES"; [bpy.data.objects.remove(o, do_unlink=True) for o in list(sc.objects) if o.type == "CAMERA"]
    cam, _ = A.camera(*k["cam"]); cam.data.clip_end = 20000; upd()
    def go(tag): sc.render.filepath = f"{out}/{name}{tag}.png"; bpy.ops.render.render(write_still=True)
    go("_lit")
    if k.get("lights"):
        s.hide_render = True; bg.inputs["Strength"].default_value = 0
        for g, ls in k["lights"].items():
            obs = []
            for p, e, rad in ls: bpy.ops.object.light_add(type="POINT", location=p); o = bpy.context.object; o.data.energy = e; o.data.shadow_soft_size = rad; obs.append(o)
            go(f"{g}_lit"); [bpy.data.objects.remove(o, do_unlink=True) for o in obs]
    vl.material_override = None; sc.render.engine = "BLENDER_WORKBENCH"; sc.display.render_aa = "OFF"; sh = sc.display.shading; sh.light = "FLAT"; sh.show_cavity = sh.show_shadows = sh.show_object_outline = False
    for tag, c in (("_alb", "MATERIAL"), ("_oid", "RANDOM")): sh.color_type = c; go(tag)
    for g in k.get("lights", {}): [shutil.copy(f"{out}/{name}{t}.png", f"{out}/{name}{g}{t}.png") for t in ("_alb", "_oid")]
    import json; json.dump({n: A.proj(sc, cam, v) for n, v in k["a"].items()}, open(f"{out}/{name}_anchors.json", "w")); print("scene done", name, flush=True)
def main(shots, spp=48):
    """사용: <편 3D 파일> 샷,샷*,… 출력폴더"""
    import assets_bpy as A
    A.RW, A.RH = 360, 640; A.ENGINE = "CYCLES"; out = os.path.abspath(sys.argv[-1]); os.makedirs(out, exist_ok=True)
    names = [n for q in sys.argv[-2].split(",") for n in (sorted(k for k in shots if k.startswith(q[:-1])) if q.endswith("*") else [q])]
    for n in names:
        if n not in shots: continue
        A.reset("day"); render(n, shots[n](), out, spp)
