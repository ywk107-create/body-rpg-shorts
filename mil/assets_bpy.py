"""3D 장비 모델 + 샷 렌더 (Blender bpy로 실행)
사용: <bpy python> assets_bpy.py <샷이름|all> <출력폴더>
각 샷 → <출력>/<샷>/0000.png ... + anchors.json (프레임별 화면 좌표: 포구·포탑 등 2D 효과/라벨용)
모든 모델은 공개된 외형 수준의 단순화 형상 (내부 실제 구조 아님)"""
import sys, os, math, json, bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

RW, RH, FPS3D = 270, 480, 15
OLIVE, OLIVE_D, OLIVE_L = (0.30, 0.34, 0.17), (0.17, 0.19, 0.10), (0.42, 0.46, 0.25)
TRACK, METAL, SHELL, BRASS = (0.07, 0.07, 0.07), (0.45, 0.47, 0.48), (0.42, 0.44, 0.30), (0.80, 0.62, 0.25)
WHITE, RED = (0.85, 0.85, 0.80), (0.75, 0.12, 0.10)
_mats = {}

def mat(rgb):
    k = tuple(round(c, 3) for c in rgb)
    if k not in _mats:
        m = bpy.data.materials.new(str(k)); m.diffuse_color = (*rgb, 1); _mats[k] = m
    return _mats[k]

def box(name, loc, size, rgb, parent=None, rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = size; o.data.materials.append(mat(rgb))
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        m = o.modifiers.new("b", "BEVEL"); m.width = bevel; m.segments = 1
    if parent: o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o

def cyl(name, loc, r, depth, rgb, axis="Z", parent=None, verts=24, r2=None):
    rot = {"Z": (0, 0, 0), "X": (0, math.pi / 2, 0), "Y": (math.pi / 2, 0, 0)}[axis]
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    else: bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.data.materials.append(mat(rgb))
    bpy.ops.object.shade_smooth()
    if parent: o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o

def empty(name, loc, parent=None):
    bpy.ops.object.empty_add(location=loc); o = bpy.context.object; o.name = name
    if parent: o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); _mats.clear()
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"; sc.view_settings.view_transform = "Standard"
    sh = sc.display.shading
    sh.light = "STUDIO"; sh.color_type = "MATERIAL"
    sh.show_cavity = True; sh.cavity_type = "BOTH"; sh.cavity_ridge_factor = 1.0; sh.cavity_valley_factor = 1.6
    sh.curvature_ridge_factor = 1.0; sh.curvature_valley_factor = 1.0
    sh.show_shadows = True; sh.shadow_intensity = 0.55
    sh.show_object_outline = True; sh.object_outline_color = (0.04, 0.04, 0.03)
    sh.show_specular_highlight = False
    sc.display.light_direction = (-0.45, -0.35, 0.82)
    sc.render.resolution_x, sc.render.resolution_y = RW, RH
    sc.display.render_aa = "OFF"; sc.render.film_transparent = True
    return sc

def camera(loc, target, lens=40):
    bpy.ops.object.camera_add(location=loc); cam = bpy.context.object
    t = empty("cam_tgt", target)
    c = cam.constraints.new("TRACK_TO"); c.target = t; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    cam.data.lens = lens; bpy.context.scene.camera = cam
    return cam, t

def ground(rgb=(0.36, 0.33, 0.22), size=80):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, 0)); g = bpy.context.object; g.data.materials.append(mat(rgb)); return g

def proj(sc, cam, obj_or_vec):
    v = obj_or_vec.matrix_world.translation if hasattr(obj_or_vec, "matrix_world") else obj_or_vec
    p = world_to_camera_view(sc, cam, v)
    return [round(p.x * RW), round((1 - p.y) * RH)]

# ---------------- K9 자주포 (외형 단순화) ----------------
def build_k9(cut=False):
    root = empty("k9", (0, 0, 0))
    # 차체: 경사진 전면
    hull = box("hull", (0, 0, 1.05), (7.2, 3.3, 1.1), OLIVE, root, bevel=0.06)
    box("glacis", (3.75, 0, 1.25), (0.9, 3.3, 0.7), OLIVE, root, rot=(0, math.radians(32), 0))
    for s in (-1, 1):
        box(f"skirt{s}", (0, s * 1.72, 1.05), (7.0, 0.12, 0.55), OLIVE_D, root)
        box(f"track{s}", (0, s * 1.45, 0.55), (7.4, 0.62, 0.9), TRACK, root, bevel=0.2)
        for i in range(7):
            cyl(f"wheel{s}{i}", (-2.9 + i * 0.95, s * 1.78, 0.48), 0.38, 0.12, OLIVE_D, "Y", root, verts=14)
        cyl(f"sprocket{s}", (3.45, s * 1.78, 0.75), 0.42, 0.14, OLIVE_D, "Y", root, verts=12)
    # 포탑 (뒤쪽)
    tur = empty("turret", (-0.9, 0, 1.6), root)
    if not cut:
        box("tur_body", (-1.0, 0, 2.35), (4.4, 3.1, 1.5), OLIVE, tur, bevel=0.08)
    else:  # 절개도: 좌측 벽 제거, 내부 공개
        box("tur_floor", (-1.0, 0, 1.65), (4.4, 3.1, 0.1), OLIVE_D, tur)
        box("tur_back", (-3.15, 0, 2.35), (0.12, 3.1, 1.5), OLIVE, tur)
        box("tur_right", (-1.0, 1.5, 2.35), (4.4, 0.12, 1.5), OLIVE, tur)
        box("tur_roof", (-1.0, 0, 3.1), (4.4, 3.1, 0.1), OLIVE_L, tur)
        box("tur_front", (1.15, 0.4, 2.35), (0.12, 2.3, 1.5), OLIVE, tur)
        for r in range(3):  # 포탄 랙
            for c in range(6):
                cyl(f"rack{r}{c}", (-2.95, -0.9 + c * 0.42, 1.95 + r * 0.38), 0.15, 0.7, SHELL, "X", tur, verts=12)
                cyl(f"rackn{r}{c}", (-2.45, -0.9 + c * 0.42, 1.95 + r * 0.38), 0.15, 0.3, OLIVE_D, "X", tur, verts=12, r2=0.04)
        box("tray", (-0.6, -0.2, 2.25), (2.4, 0.4, 0.08), METAL, tur)
        box("breech", (0.75, 0, 2.3), (0.6, 0.7, 0.7), METAL, tur, bevel=0.05)
        for k in range(3):  # 장약통
            cyl(f"charge{k}", (-1.6 + k * 0.35, 0.9, 1.9), 0.12, 0.45, BRASS, "Z", tur, verts=12)
        box("seat", (0.0, 1.0, 1.95), (0.5, 0.5, 0.5), OLIVE_D, tur)
    box("cupola", (-1.8, -0.8, 3.2), (0.7, 0.7, 0.3), OLIVE_D, tur)
    cyl("mg", (-1.4, -0.8, 3.45), 0.05, 0.9, TRACK, "X", tur)
    for s in (-1, 1): box(f"smoke{s}", (0.6, s * 1.45, 2.95), (0.5, 0.2, 0.25), OLIVE_D, tur)
    # 포신 (피벗 = 포이)
    gun = empty("gun", (1.2, 0, 2.35), tur)
    cyl("mantlet", (1.45, 0, 2.35), 0.55, 0.6, OLIVE_D, "X", gun)
    bar = empty("barrel_slide", (1.2, 0, 2.35), gun)
    cyl("barrel", (5.4, 0, 2.35), 0.17, 8.0, OLIVE, "X", bar, verts=16)
    cyl("fume", (4.2, 0, 2.35), 0.27, 0.9, OLIVE, "X", bar, verts=16)
    box("brake", (9.5, 0, 2.35), (0.6, 0.55, 0.42), OLIVE_D, bar, bevel=0.05)
    muzzle = empty("muzzle", (9.85, 0, 2.35), bar)
    return dict(root=root, tur=tur, gun=gun, bar=bar, muzzle=muzzle)

def k9_shot(name, out, dur, cut=False, cam_path=None, anim=None, ground_on=True):
    sc = reset()
    if ground_on: ground()
    k = build_k9(cut)
    cam, tgt = camera((0, 0, 0), (0, 0, 2))
    n = int(dur * FPS3D); anchors = []
    for f in range(n):
        t = f / FPS3D
        cam.location, tgt.location, lens = cam_path(t); cam.data.lens = lens
        extra = anim(k, t) if anim else {}
        bpy.context.view_layer.update()
        a = {"muzzle": proj(sc, cam, k["muzzle"]), "turret": proj(sc, cam, k["tur"])}
        for key, ob in extra.items(): a[key] = proj(sc, cam, ob)
        anchors.append(a)
        sc.render.filepath = f"{out}/{name}/{f:04d}.png"; bpy.ops.render.render(write_still=True)
    json.dump(anchors, open(f"{out}/{name}/anchors.json", "w"))

FIRE_T = (1.3, 2.0, 2.7)
def k9_fire_anim(k, t):
    el = min(1, t / 1.1) * math.radians(28)
    k["gun"].rotation_euler = (0, -el, 0)
    rec = 0.0
    for ft in FIRE_T:
        if ft <= t < ft + 0.5: rec = max(rec, 1.1 * (1 - (t - ft) / 0.5) ** 2)
    k["bar"].location = (1.2 - rec, 0, 2.35)
    k["root"].location = (0, 0, 0)
    return {}

def lerp(a, b, u): return tuple(a[i] + (b[i] - a[i]) * u for i in range(3))
def ease(u): u = max(0, min(1, u)); return u * u * (3 - 2 * u)

# ---------------- 탄도미사일 이동식 발사대(TEL) — 일반형 ----------------
def build_tel():
    root = empty("tel", (0, 0, 0))
    box("cab", (4.2, 0, 1.4), (1.8, 2.6, 1.8), OLIVE_D, root, bevel=0.1)
    box("bed", (-0.5, 0, 1.0), (8.0, 2.6, 0.6), OLIVE_D, root)
    for i in range(4):
        for s in (-1, 1): cyl(f"tw{i}{s}", (3.6 - i * 2.2, s * 1.25, 0.55), 0.55, 0.4, TRACK, "Y", root, verts=14)
    er = empty("erector", (-4.3, 0, 1.4), root)
    box("rail", (-0.3, 0, 1.55), (7.6, 0.5, 0.2), METAL, er)
    mis = empty("missile", (-4.3, 0, 1.95), er)
    cyl("m_body", (-0.6, 0, 1.95), 0.45, 7.0, WHITE, "X", mis, verts=20)
    cyl("m_nose", (3.6, 0, 1.95), 0.45, 1.4, WHITE, "X", mis, verts=20, r2=0.02)
    for s in (-1, 1):
        box(f"fin{s}", (-3.8, s * 0.55, 1.95), (0.7, 0.5, 0.06), OLIVE_D, mis)
        box(f"finv{s}", (-3.8, 0, 1.95 + s * 0.55), (0.7, 0.06, 0.5), OLIVE_D, mis)
    tail = empty("tail", (-4.15, 0, 1.95), mis); nose = empty("nose", (4.3, 0, 1.95), mis)
    return dict(root=root, er=er, mis=mis, tail=tail, nose=nose)

def tel_shot(out, dur=3.6):
    sc = reset(); ground((0.20, 0.21, 0.15)); k = build_tel()
    cam, tgt = camera((0, 0, 0), (0, 0, 3))
    n = int(dur * FPS3D); anchors = []
    for f in range(n):
        t = f / FPS3D
        cam.location = lerp((13, -17, 4.5), (11, -15, 6.5), t / dur); tgt.location = (-1, 0, 4 + t * 1.5); cam.data.lens = 34
        up = ease((t - 0.2) / 1.4) * math.radians(88)
        k["er"].rotation_euler = (0, -up, 0)
        lift = 0.0 if t < 2.2 else ((t - 2.2) ** 2) * 9
        k["mis"].location = (-4.3, 0, 1.95); k["mis"].location.x += 0;
        k["mis"].location = Vector((-4.3, 0, 1.95)) + Vector((math.cos(up) * lift, 0, math.sin(up) * lift))
        bpy.context.view_layer.update()
        anchors.append({"tail": proj(sc, cam, k["tail"]), "nose": proj(sc, cam, k["nose"])})
        sc.render.filepath = f"{out}/tel/{f:04d}.png"; bpy.ops.render.render(write_still=True)
    json.dump(anchors, open(f"{out}/tel/anchors.json", "w"))

# ---------------- 수직발사 요격체계 발사대 (천궁-II 형태 단순화) ----------------
def build_vls():
    root = empty("vls", (0, 0, 0))
    box("cab", (4.0, 0, 1.5), (2.0, 2.6, 2.0), OLIVE_D, root, bevel=0.1)
    box("bed", (-0.6, 0, 1.0), (7.6, 2.6, 0.6), OLIVE_D, root)
    for i in range(4):
        for s in (-1, 1): cyl(f"vw{i}{s}", (3.6 - i * 2.0, s * 1.25, 0.55), 0.55, 0.4, TRACK, "Y", root, verts=14)
    pod = empty("pod", (-1.0, 0, 1.4), root)
    for i in range(2):
        for j in range(4):
            box(f"can{i}{j}", (-1.0 + i * 1.0 - 0.5, -1.05 + j * 0.7, 4.3), (0.9, 0.62, 5.8), OLIVE, pod, bevel=0.04)
    ms = empty("int_missile", (-1.5, -0.35, 4.3), root)
    cyl("i_body", (-1.5, -0.35, 4.3), 0.25, 4.6, WHITE, "Z", ms, verts=16)
    cyl("i_nose", (-1.5, -0.35, 7.0), 0.25, 0.8, WHITE, "Z", ms, verts=16, r2=0.02)
    lid = box("lid", (-1.5, -0.35, 7.25), (0.9, 0.62, 0.08), OLIVE_L, root)
    tail = empty("i_tail", (-1.5, -0.35, 2.0), ms)
    return dict(root=root, ms=ms, lid=lid, tail=tail)

def vls_shot(out, dur=3.4):
    sc = reset(); ground((0.33, 0.33, 0.22)); k = build_vls()
    cam, tgt = camera((0, 0, 0), (0, 0, 4))
    n = int(dur * FPS3D); anchors = []
    for f in range(n):
        t = f / FPS3D
        cam.location = lerp((10, -13, 2.2), (9, -12, 3.2), t / dur); tgt.location = (-1, 0, 5 + max(0, t - 1.0) * 4); cam.data.lens = 30
        if t > 0.6: k["lid"].location = Vector((-1.5 + (t - 0.6) * 3, -0.35, 7.25 + (t - 0.6) * 5)); k["lid"].rotation_euler = (0, (t - 0.6) * 4, 0)
        rise = 0 if t < 0.8 else (ease((t - 0.8) / 0.5) * 3.0 + (max(0, t - 1.4) ** 2) * 14)  # 콜드런치 사출 후 점화 가속
        k["ms"].location = Vector((0, 0, rise))
        bpy.context.view_layer.update()
        anchors.append({"tail": proj(sc, cam, k["tail"]), "ign": t >= 1.4})
        sc.render.filepath = f"{out}/vls/{f:04d}.png"; bpy.ops.render.render(write_still=True)
    json.dump(anchors, open(f"{out}/vls/anchors.json", "w"))

SHOTS = {
    "k9_hook": lambda out: k9_shot("k9_hook", out, 3.4, cam_path=lambda t: (lerp((12, -13, 3.0), (8, -12, 2.4), t / 3.4), (2.0, 0, 2.6), 30), anim=k9_fire_anim),
    "k9_cut": lambda out: k9_shot("k9_cut", out, 3.0, cut=True, cam_path=lambda t: (lerp((-2, -12, 6.5), (-1.8, -7.5, 4.4), ease(t / 3.0)), (-1.6, 0, 3.6), 32),
                                 anim=lambda k, t: {"rack": bpy.data.objects["rack11"], "tray": bpy.data.objects["tray"], "breech": bpy.data.objects["breech"], "charge": bpy.data.objects["charge1"]}),
    "k9_load": lambda out: k9_shot("k9_load", out, 3.0, cut=True, cam_path=lambda t: ((-0.5, -6.4, 4.2), (-0.8, 0, 3.6), 34), anim=lambda k, t: load_anim(k, t)),
    "k9_scoot": lambda out: k9_shot("k9_scoot", out, 3.0, cam_path=lambda t: ((3.0, -19, 4.0), (3.8, 0, 1.6), 30), anim=lambda k, t: scoot_anim(k, t)),
    "tel": tel_shot, "vls": vls_shot,
}

_shell = None
def load_anim(k, t):
    global _shell
    if _shell is None or _shell.name not in bpy.data.objects:
        _shell = empty("moving_shell", (0, 0, 0), k["tur"])
        cyl("ms_body", (0, 0, 0), 0.15, 0.7, (0.55, 0.58, 0.36), "X", _shell, verts=12)
        cyl("ms_nose", (0.5, 0, 0), 0.15, 0.3, OLIVE_D, "X", _shell, verts=12, r2=0.04)
    tur = k["tur"].matrix_world
    p1, p2, p3 = Vector((-2.7, -0.48, 2.33)), Vector((-1.2, -0.2, 2.45)), Vector((0.3, 0, 2.35))
    if t < 1.0: p = p1.lerp(p2, ease(t / 1.0)) + Vector((0, 0, math.sin(ease(t) * math.pi) * 0.4))
    else: p = p2.lerp(p3, ease((t - 1.2) / 0.8))
    _shell.location = p
    if t > 2.0: _shell.hide_render = t > 2.1
    return {"shell": _shell, "breech": bpy.data.objects["breech"], "tray": bpy.data.objects["tray"]}

def scoot_anim(k, t):
    k["root"].location = (ease(t / 3.0) * 7.5, 0, 0)
    k["gun"].rotation_euler = (0, -math.radians(28) * max(0, 1 - t * 1.5), 0)
    for o in bpy.data.objects:
        if o.name.startswith(("wheel", "sprocket")): o.rotation_euler[1] = t * 6
    return {}

if __name__ == "__main__":
    which, out = sys.argv[1], sys.argv[2]
    for nm, fn in SHOTS.items():
        if which in ("all", nm):
            os.makedirs(f"{out}/{nm}", exist_ok=True); fn(out); print("shot done", nm, flush=True)
