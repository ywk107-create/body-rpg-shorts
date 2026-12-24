"""MD127 크레모아 3D 장면(화풍 v3, 해 질 녘 숲가 풀밭). 10cm = 1단위. 공개 사진 수준의 개략 외형이며 단면은 '뒤 폭약 층 · 앞 구슬 층' 두 겹만 보인다.
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_clay.py <샷,샷…> out/px3_md127"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(__file__))
import bpy
from mathutils import Vector, Matrix
import assets_px_scene as S
from assets_px_scene import box, cyl, empty, m, R, terrain
from assets_px_scene import A, mat
from assets_px_cold import mt, STL, DK, OLV
import json, time
GL = dict(F="1f 10 10 1e 10 10 10", R="1e 11 11 1e 14 12 11", O="0e 11 11 11 11 11 0e", N="11 19 15 13 11 11 11", T="1f 04 04 04 04 04 04", W="11 11 11 15 15 1b 11", A="0e 11 11 1f 11 11 11", D="1e 11 11 11 11 11 1e", E="1f 10 10 1e 10 10 1f", M="11 1b 15 15 11 11 11", Y="11 11 0a 04 04 04 04")
GL[" "] = "00 " * 7
def rows57(s): return [int("".join(format(int(GL[c].split()[j], 16), "05b") + "0" for c in s), 2) for j in range(7)], len(s) * 6        # 5x7 도트 글자, 사이 1칸
TXT = dict(a=rows57("FRONT TOWARD"), b=rows57("ENEMY"))
def link(name, vs, fs, c):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs], [], fs); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); me.materials.append(c); me.update(); return o
def grass(x, y, h, seed, n=9):
    """풀 한 포기를 메시 하나로(빠름). 잎은 세모기둥"""
    rn = random.Random(seed); vs, fs = [], []
    for _ in range(n):
        bx, by, hh, w = x + rn.uniform(-.2, .2) * h * 1.6, y + rn.uniform(-.2, .2) * h, h * rn.uniform(.5, 1), .035 * h + .006; p = len(vs); a = rn.uniform(0, 6.3)
        vs += [(bx + w * math.cos(a + k * 2.09), by + w * math.sin(a + k * 2.09), -.03) for k in range(3)] + [(bx + rn.uniform(-.35, .35) * hh, by + rn.uniform(-.35, .35) * hh, hh)]; fs += [(p, p + 1, p + 3), (p + 1, p + 2, p + 3), (p + 2, p, p + 3)]
    return link(f"gr{seed}", vs, fs, m("grass"))
def ball(sub=2):
    """단위 공 메시(정이십면체를 나눔). 물체끼리 함께 씀"""
    import bmesh
    n = f"ball{sub}"
    if n not in bpy.data.meshes: b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub, radius=1); me = bpy.data.meshes.new(n); b.to_mesh(me); b.free()
    return bpy.data.meshes[n]
def rock(x, y, r, seed):
    rn = random.Random(seed); b = ball(2); o = link(f"rk{seed}", [Vector((v.co.x * 1.3, v.co.y, v.co.z * .65)) * r * rn.uniform(.78, 1.12) for v in b.vertices], [tuple(p.vertices) for p in b.polygons], m("rock")); o.location = (x, y, r * .25); return o
RR, HA, DEP = 2.16, R(30), .36                                  # 앞면 휨 반지름 = 폭(60도 활꼴), 두께
P0 = lambda r, a, z: Vector((r * math.sin(a), RR - r * math.cos(a), z))        # 앞면이 -y를 보는 활꼴 좌표

def arc(name, r0, r1, z0, z1, a0, a1, mats, par=None, n=28):
    """활꼴 판. mats=(겉, 윗면)"""
    vs, fs, mi = [], [], []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        for r in (r0, r1):
            for z in (z0, z1): vs.append(P0(r, a, z))
    for i in range(n):
        p = i * 4; fs += [(p, p + 1, p + 5, p + 4), (p + 2, p + 6, p + 7, p + 3), (p, p + 4, p + 6, p + 2), (p + 1, p + 3, p + 7, p + 5)]; mi += [0, 0, 0, 1]
    fs += [(0, 2, 3, 1), (4 * n, 4 * n + 1, 4 * n + 3, 4 * n + 2)]; mi += [0, 0]
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs], [], fs); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    for c in mats: me.materials.append(c)
    me.polygons.foreach_set("material_index", mi); me.update()
    if par: o.parent = par
    return o

def rod(name, p, q, r, c, par=None):
    p, q = Vector(p), Vector(q); o = cyl(name, tuple((p + q) / 2), r, (q - p).length, c, "Z", verts=8); o.rotation_euler = (q - p).to_track_quat("Z", "Y").to_euler()
    if par: o.parent = par
    return o

def clay(loc=(0, 0, 0), yaw=0.0, s=1.0, txt=True, wire=True):
    """본체: 휜 상자 + 테두리 + 돋을새김 글자 + 위쪽 조준 틈·마개 2개 + 가위 다리. 바닥 z=0, 상자 아래 z=.42"""
    e = empty("clay", (0, 0, 0)); C, B, T = mt(OLV), m("brick"), mt(STL); z0, z1 = .42, 1.36
    arc("cb", RR - DEP, RR, z0, z1, -HA, HA, (C, C), e)
    for n, a, b in (("t", z1 - .07, z1), ("b", z0, z0 + .07)): arc("rim" + n, RR - .02, RR + .035, a, b, -HA, HA, (B, B), e)
    for sg in (-1, 1): arc(f"rs{sg}", RR - .02, RR + .035, z0, z1, sg * HA - .015 * sg - .018, sg * HA - .015 * sg + .018, (B, B), e, 3)
    for k in range(5): arc(f"bk{k}", RR - DEP - .03, RR - DEP + .01, z0 + .1, z1 - .1, -HA * .8 + k * HA * .4 - .012, -HA * .8 + k * HA * .4 + .012, (B, B), e, 2)
    for sg in (-1, 1):
        p = P0(RR - DEP / 2, sg * R(22), z1); cyl(f"cap{sg}", (p.x, p.y, z1 + .07), .075, .16, m("steel"), "Z", e, verts=14); cyl(f"cp2{sg}", (p.x, p.y, z1 + .16), .05, .06, mt(DK), "Z", e, verts=12)
    arc("sg0", RR - .24, RR - .12, z1, z1 + .05, -R(5), R(5), (B, B), e, 4)
    for sg in (-1, 1): arc(f"sg{sg}", RR - .24, RR - .12, z1, z1 + .16, sg * R(4) - R(1.4), sg * R(4) + R(1.4), (B, B), e, 3)
    for sg in (-1, 1):
        q = P0(RR - DEP / 2, sg * R(20), z0 + .02)
        for k in (-1, 1): rod(f"lg{sg}{k}", q, (q.x + k * .30, q.y + k * .34, -.05), .026, T, e)
    if txt:
        px_, tv, tf = .0245, [], []
        for key, zt, px_, asp in (("a", 1.22, .0268, 1.55), ("b", .82, .036, 1.15)):
            rows, w = TXT[key]
            for j, bits in enumerate(rows):
                for i in range(w):                                          # 도트 하나 = 휜 면을 따르는 작은 판 하나
                    if (bits >> (w - 1 - i)) & 1:
                        q = len(tv); tv += [P0(RR + .012, (i + k - w / 2) * px_ / RR, zt - (j + v) * px_ * asp) for k, v in ((0, 1), (1, 1), (1, 0), (0, 0))]; tf.append((q, q + 1, q + 2, q + 3))
        link("txt", tv, tf, m("white")).parent = e
    if wire:
        q = P0(RR - DEP / 2, R(22), z1 + .18); pts = [q, q + Vector((.10, .25, .10)), q + Vector((.22, .60, -.5)), Vector((q.x + .3, q.y + 1.1, -.0))]
        for i in range(3): rod(f"wr{i}", pts[i], pts[i + 1], .014, mt(DK), e)
    e.scale = (s, s, s); e.rotation_euler[2] = yaw; e.location = loc; bpy.context.view_layer.update(); return e

def tree(x, y, h, seed, r=None):
    rn = random.Random(seed); r = r or h * .26; rod(f"tr{seed}", (x, y, -.2), (x + rn.uniform(-.1, .1) * h, y, h * .62), h * .035, m("secb"))
    for k in range(5):
        a = rn.uniform(0, 6.3); q = (x + math.cos(a) * r * .55 * (k > 0), y + math.sin(a) * r * .55 * (k > 0), h * (.62 + .30 * rn.random()) if k else h * .84)
        b = ball(3); rr = r * rn.uniform(.62, .95); o = link(f"lf{seed}{k}", [v.co * rr * rn.uniform(.84, 1.14) for v in b.vertices], [tuple(p.vertices) for p in b.polygons], m("grass" if k % 2 else "brick")); o.location = q

def meadow3(seed=1, n=46, x=(-6, 7), y=(-4, 9), keep=1.7):
    rn = random.Random(seed)
    for i in range(n):
        X, Y = rn.uniform(*x), rn.uniform(*y)
        if math.hypot(X, Y - .3) > keep: grass(X, Y, rn.uniform(.35, .8), 200 + i, 7)
    for i in range(12):
        X, Y = rn.uniform(*x), rn.uniform(*y)
        if math.hypot(X, Y - .3) > keep: rock(X, Y, rn.uniform(.08, .24), 300 + i)

def woods():
    for i, (x, y, h) in enumerate(((-9.5, 15, 8.5), (-6.8, 17, 7.2), (-12.5, 18, 9.5), (-4.0, 21, 7.5), (-15, 14, 8), (-1.0, 25, 7), (3.0, 29, 7), (12, 30, 7.4), (16, 28, 8.2))): tree(x, y, h, i)

ACAM, AY = ((-.02, -11, 1.75), (.06, 0, 1.52), 74), R(58)
def s_field(dev=True, only=False):
    if dev or only: clay((-.35, 0, 0), AY)
    if not only: terrain(3.4, 7); meadow3(1); woods()
    f = Vector((math.sin(AY), -math.cos(AY), 0)); o = Matrix.Rotation(AY, 3, "Z") @ Vector((0, 0, 0)) + Vector((-.35, 0, 0)); a = dict(front=o + Vector((0, 0, .9)), hz=Vector((0, 9000, 1.75)))
    for i, an in enumerate((-30, -15, 0, 15, 30)): d = Matrix.Rotation(R(an), 3, "Z") @ f; a[f"f{i}"] = o + d * 5.2 + Vector((0, 0, .05)); a[f"n{i}"] = o + d * .5 + Vector((0, 0, .05))
    return dict(cam=ACAM, a=a)

def s_turn(yaw):
    clay((0, -RR * 0, 0), yaw); terrain(3.4, 9); meadow3(5, 60, (-6, 6), (-3.2, 10), 2.0); woods()
    return dict(cam=((0, -8.2, 1.9), (0, 0, .93), 64), a=dict(c=Vector((0, 0, .9)), leg=Vector((.75, .1, .2)), hz=Vector((0, 9000, 1.9))))

# ---- 위에서 비스듬히 본 단면: 앞면이 화면 위쪽 ----
SD, ZC = .62, .52
def flip(e): e.rotation_euler[2] = math.pi; bpy.context.view_layer.update()
def beads():
    """구슬 자리(활꼴 좌표): 앞쪽 층 3줄"""
    return [(RR - .075 - .085 * j, -HA + R(2.0) + (i + .5 * (j % 2)) * R(1.98), 0) for j in range(3) for i in range(29)]
def s_sec(state=0):
    """0=온전한 단면, 1=터진 뒤 남은 뒤판"""
    e = empty("sec", (0, 0, 0)); C = mt(OLV)
    arc("back", RR - SD, RR - SD + .055, 0, ZC, -HA, HA, (C, m("sec")), e); arc("bot", RR - SD, RR + .02, 0, .05, -HA, HA, (C, C), e)
    if not state:
        for sg in (-1, 1): arc(f"side{sg}", RR - SD, RR, 0, ZC, sg * HA - .02, sg * HA + .02, (C, m("sec")), e, 3)
        arc("c4", RR - SD + .055, RR - .29, .05, ZC - .015, -HA + .02, HA - .02, (m("expl"), m("expl")), e); arc("mx", RR - .29, RR - .035, .05, ZC - .05, -HA + .02, HA - .02, (m("copper"), m("copper")), e); arc("fr", RR - .035, RR + .015, 0, ZC, -HA, HA, (C, m("sec")), e)
        for i, (r, a, _) in enumerate(beads()):
            p = P0(r, a, ZC - .035); b = ball(3); b.materials or b.materials.append(m("steel")); o = bpy.data.objects.new(f"bd{i}", b); bpy.context.collection.objects.link(o); o.scale = (.040,) * 3; o.location = p; o.parent = e
    flip(e); terrain(3.4, 12); meadow3(8, 40, (-3.6, 3.6), (-4.5, 5), 2.3)
    a = dict(ex=Vector((0, -RR + RR - .3, ZC)), c4=Vector((.55, -RR + (RR - .42) * .96, ZC)), bd=Vector((-.62, -RR + (RR - .14) * .95, ZC)))
    for i, (x, y) in enumerate(((-1, -1), (1, -1), (1, 1.5), (-1, 1.5))): a[f"h{i}"] = Vector((x, y, ZC))
    return dict(cam=((0, -5.6, 7.4), (0, .72, .2), 62), a=a)

# ---- 하늘에서 내려다본 들판(1단위 = 1m, 물체는 크게 과장) ----
TCAM = ((0, -16, 200), (0, 0, 0), 33.75)
def s_top(kind=None):
    g = terrain(16, 3); g.scale = (1.35, 1.35, 5); g.data.materials.clear(); g.data.materials.append(m("brick")); rn = random.Random(4)
    for i in range(46):
        sx = rn.choice((-1, 1)); x = sx * rn.uniform(38, 62); y = rn.uniform(-110, 112); tree(x, y, rn.uniform(8, 13) if sx < 0 else rn.uniform(5, 8), i, rn.uniform(4, 7))
    for i in range(26): x, y = rn.uniform(-36, 36), rn.uniform(-105, 105); (abs(x) > 6 or y > 60 or y < -40) and rock(x, y, rn.uniform(.6, 1.6), 400 + i)
    for i in range(40): x, y = rn.uniform(-38, 38), rn.uniform(-108, 108); abs(x) > 5 and grass(x, y, rn.uniform(1.6, 3.2), 500 + i, 6)
    if kind == "c": 
        e = empty("tc", (0, 0, 0)); arc("tb", RR - .85, RR, 0, .9, -HA, HA, (mt(OLV), m("brick")), e); arc("tr", RR - .13, RR + .02, 0, 1.0, -HA, HA, (m("white"), m("white")), e); arc("tk", RR - .85, RR - .72, 0, 1.0, -HA, HA, (m("dark"), m("dark")), e)
        for sg in (-1, 1): q = P0(RR - .42, sg * R(20), 1.0); cyl(f"tq{sg}", tuple(q), .13, .3, m("steel"), "Z", e, verts=14)
        e.scale = (8, 8, 8); e.rotation_euler[2] = math.pi; e.location = (0, 3, .6); bpy.context.view_layer.update()
    if kind == "b": bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=16, radius=4.6, location=(0, 0, 4)); o = bpy.context.object; o.data.materials.append(mt(OLV)); bpy.ops.object.shade_smooth(); cyl("bz", (0, 0, 9), 1.6, 1.6, m("steel"), "Z"); [cyl(f"bn{k}", (0, 0, 4), 4.75, .5, m("brick"), "Z") for k in range(1)]
    return dict(cam=TCAM, a=dict(o=Vector((0, 0, 0)), n50=Vector((0, 50, 0)), l50=Vector((-25, 43.3, 0)), r50=Vector((25, 43.3, 0))))

def s_click():
    """풀밭의 격발기(개략)와 땅 위로 이어지는 선, 멀리 등을 보인 본체"""
    e = empty("ck", (0, 0, 0)); C, B, D = mt(OLV), m("brick"), mt(DK)
    box("ckb", (0, 0, .30), (1.5, .52, .50), C, e, bevel=.08); box("ckl", (.06, 0, .72), (1.36, .34, .12), B, e, rot=(0, R(-9), 0), bevel=.05); cyl("ckh", (-.62, 0, .60), .10, .50, m("steel"), "Y", e); box("ckn", (.88, 0, .30), (.30, .30, .26), D, e, bevel=.04)
    rod("ckw", (.42, -.19, .60), (.55, -.19, .95), .022, m("steel"), e); rod("ckw2", (.55, -.19, .95), (.70, -.19, .60), .022, m("steel"), e)
    for k in range(4): box(f"ckr{k}", (-.40 + k * .22, -.27, .30), (.05, .03, .34), B, e, bevel=0)
    e.rotation_euler[2] = R(24); e.location = (-.02, -1.0, .02); bpy.context.view_layer.update()
    p = [e.matrix_world @ Vector((1.03, 0, .28)), Vector((1.0, -.3, .06)), Vector((1.35, 1.2, .05)), Vector((.7, 3.0, .05)), Vector((1.2, 5.2, .06)), Vector((1.35, 7.6, .06)), Vector((1.42, 9.2, .1)), Vector((1.38, 9.7, 1.5))]
    a = {}; q = [p[0]]
    for i in range(len(p) - 1):
        a0, a1, a2, a3 = p[max(0, i - 1)], p[i], p[i + 1], p[min(len(p) - 1, i + 2)]
        for k in range(1, 7): u = k / 6; q.append(.5 * ((2 * a1) + (a2 - a0) * u + (2 * a0 - 5 * a1 + 4 * a2 - a3) * u * u + (3 * a1 - a0 - 3 * a2 + a3) * u ** 3))
    for i in range(len(q) - 1): q[i].z = max(q[i].z, .05); rod(f"w{i}", q[i], q[i + 1], .030, D)
    for i, v in enumerate(q): a[f"w{i:02d}"] = v
    clay((.95, 9.8, 0), R(168), 1.15, False, False); terrain(4.5, 6); meadow3(3, 60, (-5, 6), (-2.6, 12), 1.9); woods()
    a.update(ck=e.matrix_world @ Vector((0, -.2, .7)), dev=Vector((.95, 9.8, 1.1)), hz=Vector((0, 9000, 2.6))); return dict(cam=((.2, -7.6, 2.6), (.25, 0, 1.12), 52), a=a)

def s_dir():
    """뒤에서 내려다본 본체: 앞면이 향한 들판 쪽으로 부채꼴이 펼쳐짐"""
    clay((0, 0, 0), math.pi, 1, False); terrain(6, 11); woods(); rn = random.Random(12)
    for i in range(70):
        x, y = rn.uniform(-8, 9), rn.uniform(-3.5, 14)
        if abs(x) > 1.5 + max(0, y) * .62: grass(x, y, rn.uniform(.35, .8), 200 + i, 7)
    for i in range(12):
        x, y = rn.uniform(-7, 8), rn.uniform(-3, 13)
        if abs(x) > 1.6 + max(0, y) * .62: rock(x, y, rn.uniform(.1, .3), 300 + i)
    a = dict(dev=Vector((0, 0, .9)), hz=Vector((0, 9000, 4.4)))
    for n, an in (("n0", -30), ("n4", 30), ("n2", 0)):
        for r, q in ((2.2, "a"), (9.5, "b")): a[n + q] = Vector((math.sin(R(an)) * r, -RR + math.cos(R(an)) * r, .02))
    for i, (x, y) in enumerate(((-3, 1), (3, 1), (3, 8), (-3, 8))): a[f"h{i}"] = Vector((x, y, .02))
    return dict(cam=((1.6, -12.5, 7.6), (.55, 1.9, 0), 46), a=a)

NT = 15
SHOTS = dict(field=s_field, field0=lambda: s_field(False), sec=s_sec, sec1=lambda: s_sec(1), top0=s_top, topc=lambda: s_top("c"), topb=lambda: s_top("b"), click=s_click, dir=s_dir,
             turn=lambda: s_turn(0))
def render(name, out):
    """장면을 한 번만 짓고 3패스. turn은 본체만 돌려 가며 turn00~14로 저장"""
    t0 = time.time(); A.ENGINE = "CYCLES"; sc = A.reset("day"); k = SHOTS[name](); tb = time.time() - t0
    for l in [o for o in sc.objects if o.type == "LIGHT"]: bpy.data.objects.remove(l, do_unlink=True)
    w = sc.world; w.node_tree.links.clear(); bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (1, 1, 1, 1); bg.inputs["Strength"].default_value = .16
    bpy.ops.object.light_add(type="SUN"); s = bpy.context.object; s.rotation_euler = S.SUN.to_track_quat("Z", "Y").to_euler(); s.data.energy = 3.0; s.data.angle = R(.6)
    sc.cycles.samples = 48; sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; sc.view_settings.exposure = 0; ov = mat((.8, .8, .8), 1.0)
    cam, _ = A.camera(*k["cam"]); cam.data.clip_end = 40000; steps = [(f"{name}{i:02d}", R(52) * (1 - i / (NT - 1))) for i in range(NT)] if name == "turn" else [(name, None)]
    for tag in ("lit", "alb", "oid"):
        if tag == "lit": sc.view_layers[0].material_override = ov
        else:
            sc.view_layers[0].material_override = None; sc.render.engine = "BLENDER_WORKBENCH"; sc.display.render_aa = "OFF"; sh = sc.display.shading; sh.light = "FLAT"; sh.show_cavity = sh.show_shadows = sh.show_object_outline = False; sh.color_type = "MATERIAL" if tag == "alb" else "RANDOM"
        for n, yaw in steps:
            if yaw is not None: bpy.data.objects["clay"].rotation_euler[2] = yaw
            bpy.context.view_layer.update(); sc.render.filepath = f"{out}/{n}_{tag}.png"; bpy.ops.render.render(write_still=True)
    for n, _ in steps: json.dump({q: A.proj(sc, cam, v) for q, v in k["a"].items()}, open(f"{out}/{n}_anchors.json", "w"))
    print("scene done", name, "build", round(tb, 1), "all", round(time.time() - t0, 1))
if __name__ == "__main__":
    out = os.path.abspath(sys.argv[-1]); os.makedirs(out, exist_ok=True)
    for n in sys.argv[-2].split(","): render(n, out)
