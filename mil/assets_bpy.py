"""3D 장비 모델 + 샷 렌더 (Blender bpy로 실행)
사용: <bpy python> assets_bpy.py <샷이름|all> <출력폴더>
각 샷 → <출력>/<샷>/0000.png ... + anchors.json (프레임별 화면 좌표: 포구·포탑 등 2D 효과/라벨용)
모든 모델은 공개된 외형 수준의 단순화 형상 (내부 실제 구조 아님)
새 장비 추가법 (파일 전체를 읽지 말 것): 묶음 파일 하나 새로 → build_<장비>() + 샷 함수 → 파일 끝 SHOTS={이름: lambda out: run(...)}
  → 아래 __main__에 import 한 줄. 예시는 assets_air.py의 build_surion(115행~)·surion_hover·SHOTS(258행~)만 보면 충분.
  도우미: 여기 box/cyl/empty/mat/camo/reset/camera, assets_ground의 run/orbit/wheels, assets_sea의 mesh/sph/sea.
  렌더 로그는 <출력폴더>/bpy.log, 화면엔 'shot done <샷>'만."""
import sys, os, math, json, bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

RW, RH, FPS3D = 270, 480, 15
OLIVE, OLIVE_D, OLIVE_L = (0.30, 0.34, 0.17), (0.17, 0.19, 0.10), (0.42, 0.46, 0.25)
TRACK, METAL, SHELL, BRASS = (0.07, 0.07, 0.07), (0.45, 0.47, 0.48), (0.42, 0.44, 0.30), (0.80, 0.62, 0.25)
WHITE, RED = (0.85, 0.85, 0.80), (0.75, 0.12, 0.10)
_mats = {}
ENGINE = os.environ.get("MIL_ENGINE", "CYCLES")  # CYCLES(자연광) | WORKBENCH(빠른 미리보기)
GPU = os.environ.get("MIL_GPU", "")  # OPTIX | CUDA | HIP | METAL (비우면 CPU)

def use_gpu(sc):
    """factory reset 때마다 환경설정이 초기화되므로 매 샷 다시 켠다. 실패하면 CPU"""
    if not GPU: return
    try:
        pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = GPU; pr.get_devices()
        devs = [d for d in pr.devices if d.type == GPU]
        for d in pr.devices: d.use = d.type == GPU
        if devs: sc.cycles.device = "GPU"
        else: print("MIL_GPU: 장치 없음 → CPU", file=sys.stderr, flush=True)
    except Exception as e: print("MIL_GPU 실패 → CPU:", e, file=sys.stderr, flush=True)

def _bsdf(m):
    m.use_nodes = True; return m.node_tree.nodes["Principled BSDF"]

def mat(rgb, rough=0.68, metal=0.0, emit=0.0):
    k = (tuple(round(c, 3) for c in rgb), rough, metal, emit)
    if k not in _mats:
        m = bpy.data.materials.new(str(k)); m.diffuse_color = (*rgb, 1); b = _bsdf(m)
        b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
        if emit: b.inputs["Emission Color"].default_value = (*rgb, 1); b.inputs["Emission Strength"].default_value = emit
        _mats[k] = m
    return _mats[k]

def camo(name="camo", cols=((0.13, 0.21, 0.06), (0.20, 0.13, 0.06), (0.03, 0.03, 0.025)), scale=0.55):
    """한국군 3색 위장 느낌의 절차적 무늬 (녹·갈·흑)"""
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new(name); m.diffuse_color = (*cols[0], 1); b = _bsdf(m); nt = m.node_tree
    tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 3
    nz.inputs["Distortion"].default_value = 0.6
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = "CONSTANT"
    el = cr.color_ramp.elements; el[0].position = 0.0; el[0].color = (*cols[0], 1); el[1].position = 0.52; el[1].color = (*cols[1], 1)
    e3 = el.new(0.62); e3.color = (*cols[2], 1)
    # box()가 저장한 생성 시 좌표가 있으면 그걸, 없으면(원기둥 등) 물체 좌표를 쓴다
    ac = nt.nodes.new("ShaderNodeAttribute"); ac.attribute_name = "camo_co"; ao = nt.nodes.new("ShaderNodeAttribute"); ao.attribute_name = "camo_on"
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "VECTOR"
    nt.links.new(ao.outputs["Fac"], mx.inputs[0]); nt.links.new(tc.outputs["Object"], mx.inputs[4]); nt.links.new(ac.outputs["Vector"], mx.inputs[5])
    nt.links.new(mx.outputs[1], nz.inputs["Vector"]); nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.75; _mats[name] = m
    return m

def dirt_mat(c1=(0.30, 0.27, 0.17), c2=(0.20, 0.24, 0.12)):
    if "dirt" in _mats: return _mats["dirt"]
    m = bpy.data.materials.new("dirt"); b = _bsdf(m); nt = m.node_tree
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.35; nz.inputs["Detail"].default_value = 6
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (*c1, 1); cr.color_ramp.elements[1].color = (*c2, 1)
    nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.95
    _mats["dirt"] = m; return m

# 조명 프리셋: 장면 분위기에 맞춰 자동 (하늘광 + 태양 + 림라이트)
LIGHTS = {
    "dawn":  dict(sun_el=8,  sun_az=120, sun_col=(1.0, 0.88, 0.76), sun_str=2.4, sky=0.45, rim_col=(1.0, 0.55, 0.35), rim=900),
    "day":   dict(sun_el=40, sun_az=150, sun_col=(1.0, 0.95, 0.88), sun_str=1.7, sky=0.5,  rim_col=(1.0, 0.95, 0.9),  rim=500),
    "night": dict(sun_el=35, sun_az=210, sun_col=(0.60, 0.70, 1.0), sun_str=3.2, sky=0.0,  rim_col=(0.5, 0.65, 1.0),  rim=1800, world=(0.05, 0.06, 0.11), work=True),
    "studio": dict(sun_el=50, sun_az=135, sun_col=(1.0, 0.97, 0.92), sun_str=2.2, sky=0.0, rim_col=(0.7, 0.85, 1.0), rim=600, world=(0.07, 0.075, 0.06)),
}

def setup_light(preset):
    L = LIGHTS[preset]; sc = bpy.context.scene
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]
    if L["sky"] > 0:
        sky = w.node_tree.nodes.new("ShaderNodeTexSky")
        try: sky.sky_type = "NISHITA"
        except Exception: pass
        try: sky.sun_elevation = math.radians(L["sun_el"]); sky.sun_rotation = math.radians(L["sun_az"])
        except Exception: pass
        w.node_tree.links.new(sky.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = L["sky"] * 0.12
    else:
        bg.inputs["Color"].default_value = (*L["world"], 1); bg.inputs["Strength"].default_value = 1.0
    bpy.ops.object.light_add(type="SUN"); sun = bpy.context.object
    sun.rotation_euler = (math.radians(90 - L["sun_el"]), 0, math.radians(L["sun_az"]))
    sun.data.energy = L["sun_str"]; sun.data.color = L["sun_col"]; sun.data.angle = math.radians(3)
    return L

def add_rim(L, cam_loc, target):
    """카메라 반대편 위쪽에서 실루엣을 살리는 림라이트"""
    d = Vector(target) - Vector(cam_loc); d.z = 0
    if d.length == 0: return
    p = Vector(target) + d.normalized() * 9 + Vector((0, 0, 6))
    bpy.ops.object.light_add(type="AREA", location=p); r = bpy.context.object
    r.data.energy = L["rim"]; r.data.color = L["rim_col"]; r.data.size = 5
    if L.get("work"):  # 야간: 작업등(따뜻한 보조광)으로 형태 드러내기
        bpy.ops.object.light_add(type="POINT", location=(Vector(target) - d.normalized() * 6 + Vector((0, 0, 3)))); wl = bpy.context.object
        wl.data.energy = 900; wl.data.color = (1.0, 0.75, 0.45); wl.data.shadow_soft_size = 1.5
    c = r.constraints.new("TRACK_TO"); c.target = empty("rim_tgt", target); c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"

def box(name, loc, size, rgb, parent=None, rot=(0, 0, 0), bevel=0.03):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = size; o.data.materials.append(rgb if isinstance(rgb, bpy.types.Material) else mat(rgb))
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)  # 크기만 적용 (기본값은 위치·회전까지 구워 중심점이 원점에 남음)
    mw = o.matrix_basis.copy(); me = o.data  # 위장무늬가 예전처럼 장면 좌표 기준으로 이어지도록 만들 때의 위치를 저장 (camo()가 읽음)
    me.attributes.new("camo_co", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", [c for v in me.vertices for c in (mw @ v.co)])
    me.attributes.new("camo_on", "FLOAT", "POINT").data.foreach_set("value", [1.0] * len(me.vertices))
    if bevel:
        m = o.modifiers.new("b", "BEVEL"); m.width = min(bevel, min(size) * 0.3); m.segments = 2
    if parent: o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o

def cyl(name, loc, r, depth, rgb, axis="Z", parent=None, verts=24, r2=None):
    rot = {"Z": (0, 0, 0), "X": (0, math.pi / 2, 0), "Y": (math.pi / 2, 0, 0)}[axis]
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    else: bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.data.materials.append(rgb if isinstance(rgb, bpy.types.Material) else mat(rgb))
    bpy.ops.object.shade_smooth()
    if parent: o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o

def empty(name, loc, parent=None):
    bpy.ops.object.empty_add(location=loc); o = bpy.context.object; o.name = name
    if parent: o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o

def reset(light="day"):
    bpy.ops.wm.read_factory_settings(use_empty=True); _mats.clear()
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = RW, RH; sc.render.film_transparent = True
    sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
    if ENGINE == "CYCLES":
        sc.view_settings.view_transform = "AgX"
        try: sc.view_settings.look = "AgX - Medium High Contrast"
        except Exception: pass
        sc.view_settings.exposure = -0.3
        sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; use_gpu(sc); sc.cycles.samples = 10
        sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.render.use_persistent_data = True
        sc.cycles.pixel_filter_type = "BOX"; sc.cycles.filter_width = 0.01  # 픽셀아트용: 안티에일리어싱 최소
        setup_light(light)
    else:
        sc.render.engine = "BLENDER_WORKBENCH"; sh = sc.display.shading
        sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_cavity = True; sh.show_shadows = True
        sh.show_object_outline = True; sh.object_outline_color = (0.04, 0.04, 0.03); sc.display.render_aa = "OFF"
    return sc

def camera(loc, target, lens=40):
    bpy.ops.object.camera_add(location=loc); cam = bpy.context.object
    t = empty("cam_tgt", target)
    c = cam.constraints.new("TRACK_TO"); c.target = t; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    cam.data.lens = lens; bpy.context.scene.camera = cam
    return cam, t

def ground(rgb=(0.36, 0.33, 0.22), size=80):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, 0)); g = bpy.context.object
    g.data.materials.append(dirt_mat(rgb, tuple(c * 0.75 for c in rgb)) if ENGINE == "CYCLES" else mat(rgb)); return g

def proj(sc, cam, obj_or_vec):
    v = obj_or_vec.matrix_world.translation if hasattr(obj_or_vec, "matrix_world") else obj_or_vec
    p = world_to_camera_view(sc, cam, v)
    return [round(p.x * RW), round((1 - p.y) * RH)]

# ---------------- K9 자주포 (외형 단순화) ----------------
def build_k9(cut=False):
    C = camo(); DK = mat((0.06, 0.065, 0.05), 0.8); STEEL = mat((0.35, 0.36, 0.34), 0.4, 0.7)
    RUB = mat((0.03, 0.03, 0.03), 0.9); GLASS = mat((0.05, 0.08, 0.1), 0.15)
    root = empty("k9", (0, 0, 0))
    # 차체
    box("hull", (0, 0, 1.05), (7.2, 3.3, 1.1), C, root, bevel=0.08)
    box("glacis", (3.75, 0, 1.25), (0.9, 3.3, 0.7), C, root, rot=(0, math.radians(32), 0), bevel=0.06)
    box("deck", (-1.2, 0, 1.62), (4.6, 3.1, 0.05), C, root)
    for i in range(7): cyl(f"bolt{i}", (3.55 + 0.02 * i, -1.2 + i * 0.4, 1.55), 0.035, 0.04, STEEL, "Z", root, verts=6)  # 전면 볼트
    for s_ in (-1, 1):
        box(f"hl{s_}", (3.9, s_ * 1.3, 1.45), (0.12, 0.28, 0.16), mat((1, 0.95, 0.8), 0.3, 0, 2.0), root)  # 전조등
        box(f"tool{s_}", (2.6, s_ * 1.2, 1.7), (1.4, 0.18, 0.12), DK, root)  # 공구
        box(f"skirt{s_}", (0, s_ * 1.72, 1.05), (7.0, 0.12, 0.55), C, root, bevel=0.03)
        for k in range(6): box(f"seam{s_}{k}", (-3.0 + k * 1.2, s_ * 1.79, 1.05), (0.03, 0.02, 0.5), DK, root, bevel=0)  # 패널 이음새
        box(f"track{s_}", (0, s_ * 1.45, 0.55), (7.4, 0.62, 0.9), RUB, root, bevel=0.25)
        for k in range(30):  # 궤도 링크(상·하)
            x = -3.6 + k * 0.25
            box(f"lk{s_}{k}", (x, s_ * 1.45, 1.01), (0.12, 0.66, 0.05), STEEL, root, bevel=0)
            box(f"lb{s_}{k}", (x, s_ * 1.45, 0.09), (0.12, 0.66, 0.05), STEEL, root, bevel=0)
        for i in range(7):
            cyl(f"wheel{s_}{i}", (-2.9 + i * 0.95, s_ * 1.78, 0.48), 0.38, 0.12, DK, "Y", root, verts=18)
            cyl(f"hub{s_}{i}", (-2.9 + i * 0.95, s_ * 1.86, 0.48), 0.14, 0.06, STEEL, "Y", root, verts=10)
        for i in range(3): cyl(f"ret{s_}{i}", (-2.0 + i * 2.0, s_ * 1.78, 0.98), 0.12, 0.1, DK, "Y", root, verts=10)
        cyl(f"sprocket{s_}", (3.45, s_ * 1.78, 0.75), 0.42, 0.14, DK, "Y", root, verts=12)
    # 포탑
    tur = empty("turret", (-0.9, 0, 1.6), root)
    if not cut:
        box("tur_body", (-1.0, 0, 2.35), (4.4, 3.1, 1.5), C, tur, bevel=0.1)
        box("tur_cheek", (1.0, 0, 2.2), (0.6, 2.6, 1.1), C, tur, rot=(0, math.radians(-20), 0), bevel=0.06)
        for s_ in (-1, 1):
            for k in range(4): box(f"tseam{s_}{k}", (-2.6 + k * 1.0, s_ * 1.56, 2.35), (0.03, 0.02, 1.3), DK, tur, bevel=0)
    else:
        box("tur_floor", (-1.0, 0, 1.65), (4.4, 3.1, 0.1), DK, tur)
        box("tur_back", (-3.15, 0, 2.35), (0.12, 3.1, 1.5), C, tur)
        box("tur_right", (-1.0, 1.5, 2.35), (4.4, 0.12, 1.5), C, tur)
        box("tur_roof", (-1.0, 0, 3.1), (4.4, 3.1, 0.1), C, tur)
        box("tur_front", (1.15, 0.4, 2.35), (0.12, 2.3, 1.5), C, tur)
        box("cut_edge", (-1.0, -1.55, 3.05), (4.4, 0.06, 0.06), mat((0.85, 0.2, 0.1), 0.5), tur, bevel=0)  # 절개면 표시
        for r in range(3):
            for c in range(6):
                cyl(f"rack{r}{c}", (-2.95, -0.9 + c * 0.42, 1.95 + r * 0.38), 0.15, 0.7, mat((0.42, 0.44, 0.30), 0.5), "X", tur, verts=14)
                cyl(f"rackn{r}{c}", (-2.45, -0.9 + c * 0.42, 1.95 + r * 0.38), 0.15, 0.3, DK, "X", tur, verts=14, r2=0.04)
                cyl(f"band{r}{c}", (-2.75, -0.9 + c * 0.42, 1.95 + r * 0.38), 0.155, 0.05, mat((0.7, 0.5, 0.25), 0.3, 0.8), "X", tur, verts=14)
        box("tray", (-0.6, -0.2, 2.25), (2.4, 0.4, 0.08), STEEL, tur)
        box("rammer", (-1.9, -0.2, 2.35), (0.5, 0.3, 0.2), STEEL, tur)
        box("breech", (0.75, 0, 2.3), (0.6, 0.7, 0.7), STEEL, tur, bevel=0.05)
        for k in range(3): cyl(f"charge{k}", (-1.6 + k * 0.35, 0.9, 1.9), 0.12, 0.45, mat((0.80, 0.62, 0.25), 0.35, 0.6), "Z", tur, verts=14)
        box("seat", (0.0, 1.0, 1.95), (0.5, 0.5, 0.5), DK, tur)
        box("screen", (0.3, 1.38, 2.6), (0.5, 0.05, 0.35), mat((0.4, 1.0, 0.5), 0.3, 0, 3.0), tur, bevel=0)
    for hx, hy in ((-1.8, -0.8), (-1.8, 0.8)):  # 해치·잠망경
        cyl(f"hatch{hx}{hy}", (hx, hy, 3.13), 0.32, 0.08, C, "Z", tur, verts=16)
        box(f"peri{hx}{hy}", (hx + 0.45, hy, 3.15), (0.15, 0.25, 0.1), GLASS, tur, bevel=0)
    box("cupola", (-1.8, -0.8, 3.25), (0.55, 0.55, 0.22), DK, tur)
    cyl("mg", (-1.4, -0.8, 3.45), 0.05, 0.9, DK, "X", tur)
    cyl("antenna", (-2.9, 1.2, 4.1), 0.02, 2.2, DK, "Z", tur, verts=6)
    box("basket", (-3.45, 0, 2.6), (0.5, 2.8, 0.6), DK, tur, bevel=0)  # 후방 적재함
    for k in range(5): box(f"bk{k}", (-3.45, -1.2 + k * 0.6, 2.95), (0.55, 0.05, 0.1), STEEL, tur, bevel=0)
    for s_ in (-1, 1):
        for k in range(3): cyl(f"smk{s_}{k}", (0.6, s_ * (1.35 + k * 0.08), 2.95 + k * 0.05), 0.07, 0.3, DK, "X", tur, verts=8)
    # 포신
    gun = empty("gun", (1.2, 0, 2.35), tur)
    cyl("mantlet", (1.45, 0, 2.35), 0.55, 0.6, DK, "X", gun)
    bar = empty("barrel_slide", (1.2, 0, 2.35), gun)
    cyl("barrel", (5.4, 0, 2.35), 0.17, 8.0, C, "X", bar, verts=20)
    cyl("fume", (4.2, 0, 2.35), 0.27, 0.9, C, "X", bar, verts=20)
    cyl("brake_r", (9.3, 0, 2.35), 0.22, 0.2, DK, "X", bar, verts=16)
    box("brake", (9.5, 0, 2.35), (0.6, 0.55, 0.42), DK, bar, bevel=0.05)
    for k in range(3): box(f"bslot{k}", (9.35 + k * 0.15, 0, 2.35), (0.05, 0.6, 0.3), mat((0.02, 0.02, 0.02)), bar, bevel=0)
    muzzle = empty("muzzle", (9.85, 0, 2.35), bar)
    return dict(root=root, tur=tur, gun=gun, bar=bar, muzzle=muzzle)

def k9_shot(name, out, dur, cut=False, cam_path=None, anim=None, ground_on=True, light="dawn"):
    sc = reset(light)
    if ground_on: ground((0.12, 0.14, 0.07))
    k = build_k9(cut)
    if cut and ENGINE == "CYCLES":  # 절개도 내부 조명
        bpy.ops.object.light_add(type="POINT", location=(-1.2, -1.0, 2.6)); il = bpy.context.object; il.data.energy = 320; il.data.color = (1.0, 0.92, 0.8)
    cam, tgt = camera((0, 0, 0), (0, 0, 2))
    c0, t0_, _ = cam_path(0)
    if ENGINE == "CYCLES": add_rim(LIGHTS[light], c0, t0_)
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
    G = mat((0.13, 0.16, 0.09), 0.7); DK = mat((0.04, 0.04, 0.035), 0.85); STEEL = mat((0.35, 0.36, 0.34), 0.4, 0.7)
    box("cab", (4.2, 0, 1.4), (1.8, 2.6, 1.8), G, root, bevel=0.12)
    box("win", (5.12, 0, 1.75), (0.05, 2.2, 0.6), mat((0.08, 0.12, 0.15), 0.1), root, bevel=0)
    box("bed", (-0.5, 0, 1.0), (8.0, 2.6, 0.6), G, root)
    box("jack", (-4.2, 0, 0.5), (0.4, 2.8, 0.2), STEEL, root)
    for i in range(4):
        for s in (-1, 1):
            cyl(f"tw{i}{s}", (3.6 - i * 2.2, s * 1.25, 0.55), 0.55, 0.4, DK, "Y", root, verts=18)
            cyl(f"th{i}{s}", (3.6 - i * 2.2, s * 1.46, 0.55), 0.2, 0.05, STEEL, "Y", root, verts=10)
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
    sc = reset("night"); ground((0.14, 0.15, 0.10)); k = build_tel()
    if ENGINE == "CYCLES": add_rim(LIGHTS["night"], (13, -17, 4.5), (-1, 0, 4))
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
    C = camo(); DK = mat((0.04, 0.04, 0.035), 0.85); STEEL = mat((0.35, 0.36, 0.34), 0.4, 0.7)
    box("cab", (4.0, 0, 1.5), (2.0, 2.6, 2.0), C, root, bevel=0.12)
    box("win", (5.02, 0, 1.9), (0.05, 2.2, 0.6), mat((0.08, 0.12, 0.15), 0.1), root, bevel=0)
    box("bed", (-0.6, 0, 1.0), (7.6, 2.6, 0.6), C, root)
    for i in range(4):
        for s in (-1, 1):
            cyl(f"vw{i}{s}", (3.6 - i * 2.0, s * 1.25, 0.55), 0.55, 0.4, DK, "Y", root, verts=18)
            cyl(f"vh{i}{s}", (3.6 - i * 2.0, s * 1.46, 0.55), 0.2, 0.05, STEEL, "Y", root, verts=10)
    pod = empty("pod", (-1.0, 0, 1.4), root)
    for i in range(2):
        for j in range(4):
            box(f"can{i}{j}", (-1.0 + i * 1.0 - 0.5, -1.05 + j * 0.7, 4.3), (0.9, 0.62, 5.8), C, pod, bevel=0.05)
            for r in range(4): box(f"rib{i}{j}{r}", (-1.0 + i * 1.0 - 0.5, -1.05 + j * 0.7, 2.0 + r * 1.5), (0.94, 0.66, 0.06), DK, pod, bevel=0)
    ms = empty("int_missile", (-1.5, -0.35, 4.3), root)
    cyl("i_body", (-1.5, -0.35, 4.3), 0.25, 4.6, WHITE, "Z", ms, verts=16)
    cyl("i_nose", (-1.5, -0.35, 7.0), 0.25, 0.8, WHITE, "Z", ms, verts=16, r2=0.02)
    lid = box("lid", (-1.5, -0.35, 7.25), (0.9, 0.62, 0.08), OLIVE_L, root)
    tail = empty("i_tail", (-1.5, -0.35, 2.0), ms)
    return dict(root=root, ms=ms, lid=lid, tail=tail)

def vls_shot(out, dur=3.4):
    sc = reset("night"); ground((0.20, 0.21, 0.14)); k = build_vls()
    if ENGINE == "CYCLES": add_rim(LIGHTS["night"], (10, -13, 2.2), (-1, 0, 5))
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
    "k9_hook": lambda out: k9_shot("k9_hook", out, 3.4, light="dawn", cam_path=lambda t: (lerp((12.5, -11.5, 2.4), (11, -10.5, 2.0), t / 3.4), (2.6, 0, 3.0), 26), anim=k9_fire_anim),
    "k9_cut": lambda out: k9_shot("k9_cut", out, 3.0, cut=True, light="studio", cam_path=lambda t: (lerp((-2, -12, 6.5), (-1.8, -7.5, 4.4), ease(t / 3.0)), (-1.6, 0, 3.6), 32),
                                 anim=lambda k, t: {"rack": bpy.data.objects["rack11"], "tray": bpy.data.objects["tray"], "breech": bpy.data.objects["breech"], "charge": bpy.data.objects["charge1"]}),
    "k9_load": lambda out: k9_shot("k9_load", out, 3.0, cut=True, light="studio", cam_path=lambda t: ((-0.5, -6.4, 4.2), (-0.8, 0, 3.6), 34), anim=lambda k, t: load_anim(k, t)),
    "k9_scoot": lambda out: k9_shot("k9_scoot", out, 3.0, light="dawn", cam_path=lambda t: ((3.0, -19, 4.0), (3.8, 0, 1.6), 30), anim=lambda k, t: scoot_anim(k, t)),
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
    sys.modules.setdefault("assets_bpy", sys.modules["__main__"])
    import assets_ground; SHOTS.update(assets_ground.SHOTS)  # 묶음 A 지상 장비
    import assets_sea; SHOTS.update(assets_sea.SHOTS)  # 묶음 B 해상 장비
    import assets_air; SHOTS.update(assets_air.SHOTS)  # 묶음 C 항공·미사일
    import assets_ad; SHOTS.update(assets_ad.SHOTS)  # 묶음 D 방공·지상
    import assets_navy; SHOTS.update(assets_navy.SHOTS)  # 묶음 E 해군 소형
    import assets_air2; SHOTS.update(assets_air2.SHOTS)  # 묶음 E 항공 2
    which, out = sys.argv[1], os.path.abspath(sys.argv[2])  # 상대경로면 Blender가 드라이브 루트(C:\out)에 저장하므로 절대경로로
    # 프레임마다 나오는 Blender 'Saved:' 로그는 out/<폴더>/bpy.log로 (화면엔 'shot done'만 → 세션 토큰 절약)
    os.makedirs(out, exist_ok=True); con = os.fdopen(os.dup(1), "w", encoding="utf-8")
    sys.stdout.flush(); os.dup2(os.open(f"{out}/bpy.log", os.O_WRONLY | os.O_CREAT | os.O_TRUNC), 1)
    for nm, fn in SHOTS.items():
        if which == "all" or any(nm == w or (w.endswith("*") and nm.startswith(w[:-1])) for w in which.split(",")):  # 예: k2_*,k21_ramp
            os.makedirs(f"{out}/{nm}", exist_ok=True); fn(out); print("shot done", nm, file=con, flush=True)
