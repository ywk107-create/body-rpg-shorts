"""묶음 B — 해상 장비 3D (이지스 구축함, 잠수함, 대형수송함)
assets_bpy.py의 도우미와 assets_ground.py의 run()·orbit()을 그대로 쓰고, SHOTS를 assets_bpy 실행 시 합친다.
축척 1/10 (1단위 = 10m). 물은 지면 대신 물결 재질 평면 + 항적(거품) 평면. 배는 제자리, 물결 무늬가 흘러 항해를 표현
모든 형상은 공개된 외형 수준의 단순화 (함번·세부 무장 배치는 일반형)"""
import math, bpy
from mathutils import Vector
import assets_bpy as A
from assets_bpy import box, cyl, empty, mat, lerp, ease, LIGHTS
from assets_ground import run, orbit

R = math.radians
# 회색 함정이 낮 햇빛에 바래지 않도록 태양을 조금 낮추고 약하게
LIGHTS.setdefault("sea", dict(sun_el=26, sun_az=140, sun_col=(1.0, 0.93, 0.84), sun_str=1.45, sky=0.5, rim_col=(0.85, 0.92, 1.0), rim=450))
# 선회(hook) 샷 조명: 낮은 해지만 노을색 없이 중성광 → 낮 샷과 같은 해군 회색으로 보이게 (항공 2 air_hook과 같은 방식)
LIGHTS.setdefault("sea_hook", dict(sun_el=22, sun_az=120, sun_col=(1.0, 0.97, 0.94), sun_str=1.6, sky=0.45, rim_col=(0.85, 0.92, 1.0), rim=550))
LIGHTS.setdefault("dusk", dict(sun_el=5, sun_az=60, sun_col=(1.0, 0.72, 0.5), sun_str=2.6, sky=0.35, rim_col=(1.0, 0.5, 0.3), rim=1100))

def _mats():
    return dict(HULL=mat((0.115, 0.125, 0.135), 0.6, 0.1), DECK=mat((0.07, 0.075, 0.08), 0.9), DK=mat((0.03, 0.032, 0.035), 0.8),
                LT=mat((0.19, 0.2, 0.21), 0.55, 0.1), GLASS=mat((0.03, 0.06, 0.09), 0.1), WHITE=mat((0.75, 0.76, 0.74), 0.6),
                SPY=mat((0.045, 0.05, 0.055), 0.35, 0.3), RED=mat((0.35, 0.05, 0.04), 0.7), YEL=mat((0.75, 0.6, 0.12), 0.6),
                SUB=mat((0.035, 0.037, 0.04), 0.5, 0.1), LAMP=mat((1, 0.95, 0.8), 0.3, 0, 2.0))

def _link(o, m, parent):
    bpy.context.collection.objects.link(o)
    for x in (m if isinstance(m, (list, tuple)) else [m]): o.data.materials.append(x)
    if parent: o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o

def mesh(name, verts, faces, m, parent=None):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    return _link(bpy.data.objects.new(name, me), m, parent)

def sph(name, loc, r, scale, m, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=r, location=loc)
    o = bpy.context.object; o.name = name; o.scale = scale; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); bpy.ops.object.shade_smooth()  # scale만: 기본값은 위치까지 메시에 구워 원점이 (0,0,0)이 됨
    o.data.materials.append(m)
    if parent: o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o

def hull(name, L, B, H, draft, M, parent, sheer=0.3, bow_len=0.28, bow_min=0.02, flare=0.92, n=28):
    """선체: 단면을 이어 붙인 메시. 갑판 면만 DECK 재질. 반환: 위치 x의 갑판 높이 함수"""
    def f(u): return max(0.015, ((1 - u) / bow_len) ** 0.62) if u > 1 - bow_len else 1.0
    def zd(x): u = (x + L / 2) / L; return H + sheer * max(0, (u - 0.55) / 0.45) ** 2
    vs, fs = [], []
    for i in range(n + 1):
        u = i / n; x = -L / 2 + u * L; w = B / 2 * f(u); wd = max(B / 2 * bow_min, w); z = zd(x)
        kd = -draft * (1 if u < 0.93 else max(0.25, (1 - u) / 0.07))  # 앞쪽 용골이 올라감
        vs += [(x, -wd, z), (x, -w * flare, 0), (x, -w * 0.45, kd), (x, w * 0.45, kd), (x, w * flare, 0), (x, wd, z)]
    for i in range(n):
        for j in range(6): fs.append((i * 6 + j, i * 6 + (j + 1) % 6, (i + 1) * 6 + (j + 1) % 6, (i + 1) * 6 + j))
    fs.append(tuple(range(5, -1, -1))); fs.append(tuple(n * 6 + j for j in range(6)))
    o = mesh(name, vs, fs, [M["HULL"], M["DECK"]], parent)
    for p in o.data.polygons: p.material_index = 1 if (p.index < n * 6 and p.index % 6 == 5) else 0
    return zd

# ---------------- 바다: 물결 평면 + 항적 ----------------
def water_mat():
    m = bpy.data.materials.new("sea"); m.diffuse_color = (0.03, 0.08, 0.1, 1); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.12; b.inputs["IOR"].default_value = 1.33
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.noise_dimensions = "4D"; nz.inputs["Scale"].default_value = 1.6; nz.inputs["Detail"].default_value = 6
    nz2 = nt.nodes.new("ShaderNodeTexNoise"); nz2.noise_dimensions = "4D"; nz2.inputs["Scale"].default_value = 0.12; nz2.inputs["Detail"].default_value = 2
    cr = nt.nodes.new("ShaderNodeValToRGB"); el = cr.color_ramp.elements
    el[0].position = 0.3; el[0].color = (0.008, 0.035, 0.05, 1); el[1].position = 0.75; el[1].color = (0.03, 0.10, 0.12, 1)
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35; bp.inputs["Distance"].default_value = 0.05
    L = nt.links.new
    L(tc.outputs["Object"], mp.inputs["Vector"]); L(mp.outputs["Vector"], nz.inputs["Vector"]); L(mp.outputs["Vector"], nz2.inputs["Vector"])
    L(nz2.outputs["Fac"], cr.inputs["Fac"]); L(cr.outputs["Color"], b.inputs["Base Color"])
    L(nz.outputs["Fac"], bp.inputs["Height"]); L(bp.outputs["Normal"], b.inputs["Normal"])
    return m, mp, (nz, nz2)

def foam_mat():
    m = bpy.data.materials.new("foam"); m.diffuse_color = (0.7, 0.75, 0.75, 1); m.use_nodes = True; nt = m.node_tree
    out = nt.nodes["Material Output"]; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.72, 0.76, 0.76, 1); b.inputs["Roughness"].default_value = 0.9
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.noise_dimensions = "4D"; nz.inputs["Scale"].default_value = 5.0; nz.inputs["Detail"].default_value = 5
    cr = nt.nodes.new("ShaderNodeValToRGB"); el = cr.color_ramp.elements; el[0].position = 0.42; el[1].position = 0.62
    sx = nt.nodes.new("ShaderNodeSeparateXYZ"); pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 1.6
    mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.use_clamp = True
    mu2 = nt.nodes.new("ShaderNodeMath"); mu2.operation = "MULTIPLY"; mu2.use_clamp = True; mu2.inputs[1].default_value = 1.5
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
    L = nt.links.new
    L(tc.outputs["Object"], mp.inputs["Vector"]); L(mp.outputs["Vector"], nz.inputs["Vector"]); L(nz.outputs["Fac"], cr.inputs["Fac"])
    L(tc.outputs["Generated"], sx.inputs["Vector"]); L(sx.outputs["X"], pw.inputs[0])
    L(cr.outputs["Color"], mu.inputs[0]); L(pw.outputs["Value"], mu.inputs[1]); L(mu.outputs["Value"], mu2.inputs[0])
    L(mu2.outputs["Value"], mx.inputs["Fac"]); L(tr.outputs["BSDF"], mx.inputs[1]); L(b.outputs["BSDF"], mx.inputs[2])
    L(mx.outputs["Shader"], out.inputs["Surface"])
    return m, mp, (nz,)

def sea(k, xs, xb, B, speed=1.0, wake=True):
    """물 평면 + (선택) 선미 항적·켈빈 파 + 선수파. k에 흐름 정보 저장"""
    wm, wmp, wnz = water_mat()
    bpy.ops.mesh.primitive_plane_add(size=900, location=(0, 0, 0)); w = bpy.context.object; w.name = "water"; w.data.materials.append(wm)
    k["flow"] = [(wmp, wnz)]; k["speed"] = speed; k["foam"] = []
    if wake:
        fm, fmp, fnz = foam_mat(); k["flow"].append((fmp, fnz)); D = 22.0; z = 0.012
        k["foam"].append(mesh("wake", [(xs - D, -B * 1.7, z), (xs, -B * 0.42, z), (xs, B * 0.42, z), (xs - D, B * 1.7, z)], [(0, 1, 2, 3)], fm))
        a = math.tan(R(19.5))
        for s in (-1, 1):  # 켈빈 파(선수에서 퍼지는 V자)
            x0, x1 = xb - 0.2, xs - D * 0.5; y0 = B * 0.5; y1 = y0 + a * (x0 - x1)
            vs = [(x1, s * y1, z), (x0, s * y0, z), (x0, s * (y0 + 0.25), z), (x1, s * (y1 + 1.2), z)]
            k["foam"].append(mesh(f"kelvin{s}", vs if s > 0 else vs[::-1], [(0, 1, 2, 3)], fm))
    return k

def flow(k, t):
    sp = k.get("speed", 1.0)
    for mp, nzs in k.get("flow", ()):
        mp.inputs["Location"].default_value[0] = sp * t
        for nz in nzs: nz.inputs["W"].default_value = t * 0.35

def bob(k, t, roll=1.2, pitch=0.5, heave=0.02, z0=0.0):
    r = k["root"]; r.rotation_euler[0] = R(roll) * math.sin(t * 1.3); r.rotation_euler[1] = R(pitch) * math.sin(t * 0.9 + 1)
    r.location.z = z0 + heave * math.sin(t * 1.1)

def sea_anim(fn=None):
    def f(k, t):
        bpy.context.scene.camera.data.clip_end = 2000
        if not k.get("_lit"):  # 림라이트(넓은 사각 조명)가 물에 커다란 사각형으로 비치지 않게
            for o in bpy.context.scene.objects:
                if o.type == "LIGHT" and o.data.type == "AREA": o.visible_glossy = False
            k["_lit"] = True
        flow(k, t)
        return (fn(k, t) if fn else None) or {}
    return f

def ciws(name, x, y, z, M, par):
    cyl(f"{name}_b", (x, y, z + 0.06), 0.09, 0.12, M["LT"], "Z", par, verts=12)
    sph(f"{name}_d", (x, y, z + 0.2), 0.08, (1, 1, 1.25), M["WHITE"], par)
    cyl(f"{name}_g", (x + 0.12, y, z + 0.12), 0.015, 0.16, M["DK"], "X", par, verts=8)

def vls_grid(name, x, y, z, nx, ny, M, par, cell=0.11):
    box(f"{name}_plate", (x, y, z), (nx * cell + 0.06, ny * cell + 0.06, 0.04), M["LT"], par, bevel=0)
    for i in range(nx):
        for j in range(ny):
            box(f"{name}_{i}_{j}", (x - (nx - 1) * cell / 2 + i * cell, y - (ny - 1) * cell / 2 + j * cell, z + 0.025), (cell * 0.82, cell * 0.82, 0.012), M["HULL"], par, bevel=0)

# ---------------- 이지스 구축함 (세종대왕급 외형 단순화) ----------------
def build_ddg(speed=1.2, wake=True):
    M = _mats(); H, DK, LT = M["HULL"], M["DK"], M["LT"]
    root = empty("ddg", (0, 0, 0)); L, B = 16.6, 2.1
    zd = hull("hull", L, B, 0.75, 0.63, M, root, sheer=0.35, bow_len=0.3)
    # 함수 앞: 함포·닻
    gz = zd(6.0)
    gun = empty("gun", (6.0, 0, gz + 0.2), root)
    box("gun_h", (6.0, 0, gz + 0.18), (0.7, 0.55, 0.32), H, gun, bevel=0.05)
    box("gun_f", (6.38, 0, gz + 0.16), (0.3, 0.5, 0.26), H, gun, rot=(0, R(30), 0), bevel=0.03)
    cyl("gun_b", (6.85, 0, gz + 0.22), 0.035, 0.95, LT, "X", gun, verts=10)
    for s in (-1, 1): box(f"anchor{s}", (6.9, s * 0.62, zd(6.9) - 0.25), (0.14, 0.04, 0.1), DK, root, bevel=0)
    # 전방 수직발사대 + 발사 셀(해치 개방용)
    vz = zd(4.2) + 0.01
    vls_grid("vlsF", 4.2, 0, vz, 8, 6, M, root)
    cx, cy = 4.2 + 0.055 + 0.11, 0.055 + 0.11  # 가운데 근처 한 칸
    hole = box("vls_hole", (cx, cy, vz + 0.03), (0.09, 0.09, 0.008), mat((0.0, 0.0, 0.0), 1.0), root, bevel=0)
    piv = empty("hatch_piv", (cx, cy + 0.045, vz + 0.035), root)
    box("hatch", (cx, cy, vz + 0.04), (0.095, 0.095, 0.014), LT, piv, bevel=0)
    upt = empty("uptake", (cx - 0.33, cy, vz + 0.05), root)  # 배기구(화염이 나오는 곳)
    ms = empty("sm", (cx, cy, vz - 0.45), root)
    cyl("sm_body", (cx, cy, vz - 0.47), 0.034, 0.4, M["WHITE"], "Z", ms, verts=12)
    cyl("sm_nose", (cx, cy, vz - 0.2), 0.034, 0.14, DK, "Z", ms, verts=12, r2=0.004)
    cyl("sm_boost", (cx, cy, vz - 0.73), 0.036, 0.12, M["WHITE"], "Z", ms, verts=12)
    for a in range(4):
        r = R(45 + a * 90); box(f"sm_fin{a}", (cx + math.cos(r) * 0.05, cy + math.sin(r) * 0.05, vz - 0.76), (0.06, 0.012, 0.1), DK, ms, rot=(0, 0, r), bevel=0)
    flame = cyl("sm_flame", (cx, cy, vz - 0.92), 0.03, 0.22, mat((1.0, 0.6, 0.2), 0.5, 0, 25.0), "Z", ms, verts=10, r2=0.002)
    flame.rotation_euler[0] = math.pi  # 끝이 아래로
    tail = empty("sm_tail", (cx, cy, vz - 0.8), ms)
    bpy.ops.object.light_add(type="POINT", location=(cx, cy, vz - 0.85)); fl = bpy.context.object; fl.data.color = (1.0, 0.6, 0.3)
    fl.data.energy = 0; fl.data.shadow_soft_size = 0.3; fl.parent = ms; fl.matrix_parent_inverse = ms.matrix_world.inverted()
    # 함교 + 이지스 레이더 면 4개
    box("sup1", (2.3, 0, 1.08), (2.4, 1.75, 0.66), H, root, bevel=0.04)
    box("sup2", (2.15, 0, 1.62), (1.7, 1.4, 0.46), H, root, bevel=0.03)
    box("bridge", (2.55, 0, 2.0), (0.9, 1.2, 0.3), H, root, bevel=0.03)
    box("bwin", (3.0, 0, 2.02), (0.02, 1.0, 0.09), M["GLASS"], root, bevel=0)
    for s in (-1, 1): box(f"wing{s}", (2.85, s * 0.72, 1.92), (0.25, 0.3, 0.05), H, root, bevel=0)
    for nm, (x, y, az) in {"spyFL": (3.0, 0.5, 45), "spyFR": (3.0, -0.5, -45), "spyAL": (1.3, 0.5, 135), "spyAR": (1.3, -0.5, -135)}.items():
        o = cyl(nm, (x, y, 1.62), 0.4, 0.04, M["SPY"], "X", root, verts=8)
        o.rotation_euler = (0, R(90 - 15), R(az))
    # 마스트·회전 레이더
    box("mast_l", (1.75, 0, 2.6), (0.28, 0.32, 1.3), LT, root, bevel=0.02)
    box("mast_m", (1.75, 0, 3.4), (0.14, 0.16, 0.4), LT, root, bevel=0)
    for z, w in ((2.75, 0.9), (3.15, 0.6)): box(f"yard{z}", (1.75, 0, z), (0.05, w, 0.04), LT, root, bevel=0)
    rad = empty("radar", (1.75, 0, 3.65), root)
    box("radar_a", (1.75, 0, 3.66), (0.06, 0.5, 0.12), LT, rad, bevel=0)
    cyl("mast_top", (1.75, 0, 3.8), 0.04, 0.2, LT, "Z", root, verts=8)
    # 연돌 2개·중앙 구조물·보트
    box("mid", (-1.35, 0, 1.0), (3.6, 1.5, 0.5), H, root, bevel=0.03)
    for x in (0.4, -2.1):
        box(f"stack{x}", (x, 0, 1.55), (0.7, 0.65, 0.7), H, root, bevel=0.05)
        for s in (-0.15, 0.15): box(f"stk{x}{s}", (x + s, 0, 1.92), (0.14, 0.5, 0.06), DK, root, bevel=0)
    for s in (-1, 1):
        for i, x in enumerate((-0.6, -1.4)):
            cyl(f"raft{s}{i}", (x, s * 0.82, 1.12), 0.06, 0.18, M["WHITE"], "Y", root, verts=10)
        box(f"rhib{s}", (-0.95, s * 0.86, 0.92), (0.65, 0.2, 0.12), mat((0.5, 0.25, 0.08), 0.7), root, bevel=0.03)
    # 후방 수직발사대·격납고·비행갑판
    vls_grid("vlsA", -4.3, 0, zd(-4.3) + 0.01, 6, 6, M, root)
    box("hangar", (-5.75, 0, 1.08), (1.5, 1.8, 0.66), H, root, bevel=0.04)
    for s in (-1, 1): box(f"hdoor{s}", (-6.51, s * 0.42, 1.03), (0.02, 0.74, 0.5), LT, root, bevel=0)
    ciws("ciwsA", -5.6, 0, 1.41, M, root); ciws("ciwsF", 3.35, 0, 1.39, M, root)
    cyl("fd_ring", (-7.3, 0, 0.756), 0.42, 0.006, M["WHITE"], "Z", root, verts=24)
    cyl("fd_in", (-7.3, 0, 0.758), 0.39, 0.006, M["DECK"], "Z", root, verts=24)
    box("fd_line", (-7.4, 0, 0.757), (1.6, 0.03, 0.006), M["WHITE"], root, bevel=0)
    k = dict(root=root, gun=gun, radar=rad, hatch=piv, sm=ms, tail=tail, flame=flame, flame_light=fl, uptake=upt,
             bridge=bpy.data.objects["bridge"], spy=bpy.data.objects["spyFR"], vz=vz, sm0=tuple(ms.location))
    return sea(k, -L / 2, L / 2, B, speed, wake)

def ddg_cruise(k, t):
    bob(k, t); k["radar"].rotation_euler[2] = t * 3.0
    k["flame"].hide_render = True; return {}

def ddg_hook(k, t):
    bob(k, t, roll=0.8); k["radar"].rotation_euler[2] = t * 3.0
    k["gun"].rotation_euler[2] = R(-35) * ease((t - 0.6) / 1.8)
    k["flame"].hide_render = True; return {}

VLS_IGN = 1.0
def vls_rise(t): dt = t - VLS_IGN; return 0 if dt < 0 else 0.4 * dt + 3.2 * dt * dt
def ddg_vls(k, t):
    bob(k, t, roll=0.5, pitch=0.3, heave=0.01); k["radar"].rotation_euler[2] = t * 3.0
    k["hatch"].rotation_euler[0] = -R(105) * ease((t - 0.25) / 0.5)
    dt = t - VLS_IGN; rise = vls_rise(t)  # 고온 발사: 셀 안에서 점화 후 상승
    k["sm"].location = Vector(k["sm0"]) + Vector((0, 0, rise))
    ign = dt >= 0; k["flame"].hide_render = not ign
    k["flame_light"].data.energy = (60 + 20 * math.sin(t * 40)) if ign else 0
    return {"ign": ign, "tail": k["tail"], "uptake": k["uptake"]}

# ---------------- 잠수함 (3000톤급 외형 단순화) ----------------
def build_sub(speed=0.7, wake=True):
    M = _mats(); S, DK = M["SUB"], M["DK"]
    root = empty("sub", (0, 0, 0)); r = 0.48
    cyl("p_body", (0.3, 0, 0), r, 5.2, S, "X", root, verts=32)
    sph("p_bow", (2.9, 0, 0), r, (2.6, 1, 1), S, root)
    cyl("p_stern", (-3.4, 0, 0), r, 2.2, S, "X", root, verts=32, r2=0.06)
    bpy.data.objects["p_stern"].rotation_euler[1] = -math.pi / 2  # 뒤로 갈수록 가늘게
    box("casing", (0.4, 0, r - 0.02), (5.6, 0.42, 0.08), S, root, bevel=0.02)
    for i in range(18): box(f"limber{i}", (-2.0 + i * 0.27, -0.21, r - 0.05), (0.12, 0.01, 0.025), mat((0.0, 0.0, 0.0), 1.0), root, bevel=0)
    for i in range(6): cyl(f"svls{i}", (0.05 - (i // 2) * 0.22, (i % 2 - 0.5) * 0.2, r + 0.025), 0.08, 0.01, mat((0.02, 0.022, 0.025), 0.4), "Z", root, verts=16)
    # 함교탑(세일)
    box("sail", (1.45, 0, r + 0.42), (1.15, 0.34, 0.78), S, root, bevel=0.06)
    cyl("sail_f", (2.02, 0, r + 0.42), 0.17, 0.78, S, "Z", root, verts=16)
    box("sail_t", (1.5, 0, r + 0.82), (1.2, 0.3, 0.03), S, root, bevel=0.01)
    masts = empty("masts", (1.5, 0, r + 0.4), root)
    cyl("peri1", (1.9, 0, r + 0.6), 0.025, 0.7, mat((0.15, 0.16, 0.17), 0.4, 0.5), "Z", masts, verts=10)
    box("peri1_h", (1.9, 0, r + 0.97), (0.07, 0.06, 0.08), DK, masts, bevel=0)
    cyl("peri2", (1.6, 0, r + 0.6), 0.03, 0.7, mat((0.15, 0.16, 0.17), 0.4, 0.5), "Z", masts, verts=10)
    box("esm", (1.3, 0, r + 0.65), (0.1, 0.07, 0.75), S, masts, bevel=0)
    box("esm_h", (1.3, 0, r + 1.03), (0.13, 0.13, 0.08), DK, masts, bevel=0)
    # 함수 수평타·X자 꼬리날개
    for s in (-1, 1): box(f"bplane{s}", (3.2, s * 0.52, 0.12), (0.35, 0.22, 0.03), S, root, bevel=0.01)
    for a in (45, 135, 225, 315):
        ra = R(a); box(f"xfin{a}", (-3.75, math.cos(ra) * 0.3, math.sin(ra) * 0.3), (0.55, 0.42, 0.035), S, root, rot=(ra, 0, 0), bevel=0.01)
    cyl("prop_cap", (-4.45, 0, 0), 0.05, 0.12, S, "X", root, verts=10)
    k = dict(root=root, masts=masts, mz=masts.location.z, sail=bpy.data.objects["sail_t"], bow=empty("bow_pt", (3.9, 0, 0.1), root))
    return sea(k, -4.5, 4.0, 1.0, speed, wake)

def sub_hook(k, t):
    bob(k, t, roll=1.5, pitch=0.6, heave=0.025, z0=-0.08)
    k["masts"].location.z = k["mz"] + 0.42 * ease((t - 0.6) / 1.6) - 0.42
    return {}

def sub_dive(k, t):
    d = ease((t - 0.5) / 3.0); k["root"].rotation_euler[0] = R(0.8) * math.sin(t * 1.3)
    k["root"].rotation_euler[1] = R(5) * math.sin(math.pi * min(1, d * 1.4))  # 함수부터 숙임
    k["root"].location.z = 0.04 - 1.6 * d
    k["masts"].location.z = k["mz"] - 0.42
    for o in k["foam"]: o.hide_render = k["root"].location.z < -0.55
    return {"awash": -0.6 < k["root"].location.z < -0.15}

def sub_surface(k, t):
    d = ease((t - 0.2) / 2.4); k["root"].rotation_euler[0] = R(1.2) * math.sin(t * 1.3)
    k["root"].rotation_euler[1] = -R(7) * math.sin(math.pi * d)  # 함수부터 들림
    k["root"].location.z = -1.5 + 1.54 * d
    k["masts"].location.z = k["mz"] - 0.42
    for o in k["foam"]: o.hide_render = k["root"].location.z < -0.5
    return {"breach": -0.5 < k["root"].location.z < 0.0}

# ---------------- 대형수송함 (독도함급 외형 단순화) + 범용 헬기 ----------------
def build_heli(x, y, z, par):
    G = mat((0.10, 0.12, 0.10), 0.65); DK = mat((0.03, 0.03, 0.03), 0.8)
    h = empty("heli", (x, y, z), par)
    box("h_body", (x, y, z + 0.17), (0.62, 0.26, 0.26), G, h, bevel=0.06)
    sph("h_nose", (x + 0.33, y, z + 0.15), 0.13, (1.3, 1, 0.95), G, h)
    box("h_win", (x + 0.42, y, z + 0.2), (0.08, 0.2, 0.08), mat((0.03, 0.06, 0.09), 0.1), h, rot=(0, R(-35), 0), bevel=0)
    box("h_eng", (x - 0.05, y, z + 0.33), (0.36, 0.18, 0.08), G, h, bevel=0.03)
    boom = cyl("h_boom", (x - 0.62, y, z + 0.25), 0.07, 0.7, G, "X", h, verts=12, r2=0.035)
    boom.rotation_euler[1] = -math.pi / 2
    box("h_fin", (x - 0.98, y, z + 0.36), (0.14, 0.03, 0.24), G, h, rot=(0, R(-20), 0), bevel=0.01)
    box("h_stab", (x - 0.94, y, z + 0.26), (0.08, 0.32, 0.02), G, h, bevel=0)
    for s in (-1, 1): cyl(f"h_wheel{s}", (x + 0.15, y + s * 0.16, z + 0.03), 0.035, 0.03, DK, "Y", h, verts=10)
    cyl("h_wheelr", (x - 0.8, y, z + 0.12), 0.025, 0.02, DK, "Y", h, verts=8)
    rot = empty("rotor", (x - 0.02, y, z + 0.42), h)
    cyl("hub", (x - 0.02, y, z + 0.42), 0.04, 0.05, DK, "Z", rot, verts=10)
    for b in range(4):
        a = R(b * 90 + 20); box(f"blade{b}", (x - 0.02 + math.cos(a) * 0.4, y + math.sin(a) * 0.4, z + 0.43), (0.8, 0.05, 0.008), DK, rot, rot=(0, 0, a), bevel=0)
    tr = empty("trotor", (x - 0.98, y + 0.03, z + 0.4), h)
    for b in range(2): box(f"tblade{b}", (x - 0.98, y + 0.03, z + 0.4), (0.24, 0.005, 0.025), DK, tr, rot=(0, R(b * 90), 0), bevel=0)
    return h, rot, tr

def build_lph(speed=1.0, wake=True, heli_x=-5.2):
    M = _mats(); H, DK, LT, W = M["HULL"], M["DK"], M["LT"], M["WHITE"]
    root = empty("lph", (0, 0, 0)); L, B, FD = 19.9, 3.1, 1.3
    hull("hull", L, B * 0.86, FD, 0.7, M, root, sheer=0.0, bow_len=0.26, bow_min=0.42, flare=0.88)
    for s in (-1, 1): box(f"sponson{s}", (-2.0, s * 1.42, FD - 0.25), (13.0, 0.3, 0.4), H, root, bevel=0.03)  # 비행갑판 밑 돌출부
    box("fdeck", (-0.6, 0, FD + 0.02), (18.0, 3.1, 0.04), M["DECK"], root, bevel=0)
    # 갑판 표시: 중앙선·착륙점
    for i in range(16): box(f"cl{i}", (-9.0 + i * 1.12, 0.45, FD + 0.043), (0.6, 0.03, 0.004), W, root, bevel=0)
    for i, x in enumerate((-7.4, -5.2, -3.0, 0.4, 2.6, 4.8)):
        cyl(f"spot{i}", (x, 0.45, FD + 0.043), 0.42, 0.004, W, "Z", root, verts=24)
        cyl(f"spotin{i}", (x, 0.45, FD + 0.045), 0.38, 0.004, M["DECK"], "Z", root, verts=24)
        box(f"spotl{i}", (x, 0.45, FD + 0.047), (0.5, 0.04, 0.004), M["YEL"], root, bevel=0)
    for nm, x in (("elevA", -8.6), ("elevF", 1.8)):
        box(nm, (x, 0.1, FD + 0.042), (1.3, 1.4, 0.004), mat((0.10, 0.105, 0.11), 0.85), root, bevel=0)
    box("edgeline", (-0.6, -1.52, FD + 0.043), (18.0, 0.03, 0.004), W, root, bevel=0)
    # 우현 함교(아일랜드)
    iy = -1.12
    box("isl_f", (2.1, iy, FD + 0.6), (1.9, 0.6, 1.2), H, root, bevel=0.04)
    box("isl_a", (-1.4, iy, FD + 0.52), (2.4, 0.6, 1.0), H, root, bevel=0.04)
    box("isl_br", (2.25, iy, FD + 1.35), (1.4, 0.66, 0.3), H, root, bevel=0.03)
    box("isl_win", (2.96, iy, FD + 1.37), (0.02, 0.6, 0.1), M["GLASS"], root, bevel=0)
    box("isl_win2", (2.25, iy + 0.335, FD + 1.37), (1.2, 0.02, 0.08), M["GLASS"], root, bevel=0)
    for x in (-0.9, -1.7):
        box(f"fun{x}", (x, iy, FD + 1.15), (0.5, 0.45, 0.35), H, root, bevel=0.03)
        box(f"funt{x}", (x, iy, FD + 1.34), (0.4, 0.36, 0.04), DK, root, bevel=0)
    box("mastF", (1.5, iy, FD + 2.0), (0.22, 0.22, 1.1), LT, root, bevel=0.02)
    box("yardF", (1.5, iy, FD + 2.3), (0.05, 0.8, 0.04), LT, root, bevel=0)
    rad = empty("radar", (1.5, iy, FD + 2.62), root)
    box("radar_a", (1.5, iy, FD + 2.64), (0.08, 0.6, 0.2), LT, rad, bevel=0)
    box("mastA", (-0.3, iy, FD + 1.5), (0.3, 0.3, 0.6), LT, root, bevel=0.02)
    rad2 = empty("radar2", (-0.3, iy, FD + 1.9), root)
    box("radar2_a", (-0.3, iy, FD + 1.92), (0.1, 0.9, 0.28), LT, rad2, bevel=0)
    for ax in (-2.6, 3.3): box(f"isl_ant{ax}", (ax, iy, FD + 1.2), (0.04, 0.04, 0.6), DK, root, bevel=0)
    ciws("ciwsF", 8.6, 0, FD + 0.04, M, root); ciws("ciwsA", -9.3, -1.0, FD + 0.04, M, root)
    box("stern_door", (-9.96, 0, 0.45), (0.04, 1.6, 0.7), LT, root, bevel=0)
    for s in (-1, 1):
        for i in range(4): box(f"boatbay{s}{i}", (-5.5 + i * 2.6, s * 1.34, FD - 0.45), (0.9, 0.02, 0.28), DK, root, bevel=0)
    heli, rotor, trotor = build_heli(heli_x, 0.45, FD + 0.04, root)
    k = dict(root=root, radar=rad, radar2=rad2, heli=heli, rotor=rotor, trotor=trotor, island=bpy.data.objects["isl_br"],
             spot=bpy.data.objects["spot1"], hx=heli_x, fd=FD, h0=tuple(heli.location))
    return sea(k, -L / 2, L / 2, B * 0.86, speed, wake)

def lph_cruise(k, t):
    bob(k, t, roll=0.6, pitch=0.3, heave=0.015)
    k["radar"].rotation_euler[2] = t * 2.5; k["radar2"].rotation_euler[2] = -t * 1.6
    k["rotor"].rotation_euler[2] = 0.3
    return {}

def lph_heli(k, t):
    lph_cruise(k, t)
    k["rotor"].rotation_euler[2] = t * (8 + 6 * min(1, t)); k["trotor"].rotation_euler[1] = t * 30
    u = max(0.0, t - 1.0); h = k["heli"]
    h.location = Vector(k["h0"]) + Vector((0.9 * u * u, -0.35 * u * u, 0.9 * ease(u / 1.4) + 0.25 * u * u))  # 이륙 → 상승 → 전진
    h.rotation_euler = (R(-4) * ease(u / 2), R(9) * ease((u - 0.6) / 1.2), R(-12) * ease((u - 0.8) / 1.5))
    return {"lift": u > 0}

def track_heli(k_ref):
    """헬기를 따라가는 카메라 (anim에서 기록한 위치 사용)"""
    def f(t):
        u = max(0.0, t - 1.0); hx = k_ref["hx"] + 0.9 * u * u; hz = 1.35 + 0.9 * ease(u / 1.4) + 0.25 * u * u
        return lerp((-13.0, -5.5, 4.6), (-11.0, -6.5, 4.2), ease(t / 3.4)), (hx * 0.7 - 1.0, 0.1 - 0.25 * u * u, hz * 0.85 + 0.2), 30
    return f

SHOTS = {
    "ddg_sail": lambda out: run("ddg_sail", out, 3.4, build_ddg, lambda t: (lerp((15.5, -10.0, 2.4), (14.0, -9.0, 2.0), ease(t / 3.4)), (2.0, 0, 1.4), 30),
                                sea_anim(ddg_cruise), "sea", gnd=None, keys=("bridge", "spy")),
    "ddg_hook": lambda out: run("ddg_hook", out, 3.4, build_ddg, orbit((1.5, 0, 1.6), 19, 3.4, -20, -62, 3.4, 30), sea_anim(ddg_hook), "sea_hook", gnd=None,
                                keys=("spy", "gun")),
    "ddg_vls": lambda out: run("ddg_vls", out, 3.4, lambda: build_ddg(speed=0.4),
                               lambda t: (lerp((7.3, -1.9, 1.55), (7.0, -1.7, 1.4), ease(t / 3.4)), (4.2, 0.1, 1.1 + vls_rise(t) * 0.55), 26), sea_anim(ddg_vls), "night", gnd=None),
    "sub_hook": lambda out: run("sub_hook", out, 3.4, build_sub, orbit((0.8, 0, 0.6), 11.5, 1.6, -28, -64, 3.4, 30), sea_anim(sub_hook), "dawn", gnd=None,
                                keys=("sail", "masts")),
    "sub_dive": lambda out: run("sub_dive", out, 4.0, build_sub, lambda t: (lerp((7.5, -7.0, 1.4), (7.0, -6.5, 1.1), ease(t / 4)), (0.6, 0, 0.15), 30),
                                sea_anim(sub_dive), "sea", gnd=None, keys=("sail", "bow")),
    "sub_surface": lambda out: run("sub_surface", out, 3.4, lambda: build_sub(speed=0.5), lambda t: ((8.5, -6.0, 1.0), (1.2, 0, 0.35), 30),
                                   sea_anim(sub_surface), "dusk", gnd=None, keys=("sail", "bow")),
    "lph_hook": lambda out: run("lph_hook", out, 3.4, build_lph, orbit((0.5, 0, 1.8), 20, 4.0, -25, -60, 3.4, 30), sea_anim(lph_cruise), "sea_hook", gnd=None,
                                keys=("island", "heli")),
    "lph_heli": lambda out: run("lph_heli", out, 3.4, lambda: build_lph(speed=0.8), track_heli({"hx": -5.2}), sea_anim(lph_heli), "sea", gnd=None,
                                keys=("heli", "spot")),
}
