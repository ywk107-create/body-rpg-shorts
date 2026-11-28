"""3D→픽셀 파이프라인 시험: 허벅지 단면 (대퇴사두근 4갈래 + 대퇴골 + 햄스트링 + 지방/피부)
실행: <bpy가 설치된 python> blender_thigh.py <출력.png> [카메라각도]"""
import sys, math, bpy

out = sys.argv[1]; ang = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def mat(name, rgb):
    m = bpy.data.materials.new(name); m.diffuse_color = (*rgb, 1); return m

def cyl(name, x, y, r, depth, rgb, sx=1.0, sy=1.0, z=0.0, verts=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=(x, y, z - depth / 2))
    o = bpy.context.object; o.name = name; o.scale = (sx, sy, 1); o.data.materials.append(mat(name, rgb))
    if verts >= 40:  # 해부학적으로 불규칙한 단면 윤곽
        import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); ph = (hash(name) % 100) / 15.0
        for v in bm.verts:
            th = math.atan2(v.co.y, v.co.x)
            k = 1 + 0.10 * math.sin(3 * th + ph) + 0.05 * math.sin(5 * th + 2 * ph)
            v.co.x *= k; v.co.y *= k
        bm.to_mesh(o.data); bm.free()
    bpy.ops.object.shade_smooth()
    return o

L = 3.2  # 허벅지 길이(뒤로 뻗음)
# 피부·지방 (뒤쪽으로 갈수록 보이도록 살짝 짧은 링)
cyl("skin", 0, 0, 1.55, L, (0.96, 0.60, 0.42), sx=1.0, sy=0.92, z=-0.06)
cyl("fat", 0, 0, 1.47, L, (1.0, 0.80, 0.30), sx=1.0, sy=0.92, z=-0.03)
# 근육 (단면이 z=0 평면 = 카메라 쪽)
Q = (0.78, 0.07, 0.11); Q2 = (0.66, 0.05, 0.09)
cyl("rectus_femoris", 0.0, 0.82, 0.42, L, (0.86, 0.10, 0.14), sx=1.15, sy=0.85)
cyl("vastus_intermedius", 0.0, 0.25, 0.48, L, Q2, sx=1.25, sy=0.7)
cyl("vastus_lateralis", 0.88, 0.15, 0.50, L, Q, sx=0.85, sy=1.15)
cyl("vastus_medialis", -0.86, 0.22, 0.40, L, Q, sx=0.85, sy=1.0)
cyl("hamstring_bf", 0.55, -0.85, 0.42, L, (0.55, 0.12, 0.16))
cyl("hamstring_st", -0.30, -0.95, 0.40, L, (0.55, 0.12, 0.16))
cyl("adductor", -1.0, -0.42, 0.40, L, (0.60, 0.15, 0.20), sx=0.9, sy=1.1)
# 대퇴골 (피질 + 골수)
cyl("femur", 0.05, -0.22, 0.30, L + 0.4, (0.95, 0.92, 0.82), z=0.12)
cyl("marrow", 0.05, -0.22, 0.17, 0.05, (0.85, 0.45, 0.35), z=0.13)
# 근다발(fascicle) 단면 점: 각 근육 단면에 살짝 튀어나온 작은 원기둥
import random
rnd = random.Random(2)
for o in list(bpy.data.objects):
    if o.name.startswith(("rectus", "vastus", "hamstring", "adductor")):
        r = o.dimensions.x / 2 * 0.8; ry = o.dimensions.y / 2 * 0.8
        for _ in range(int(40 * r)):
            a, d = rnd.uniform(0, 6.28), math.sqrt(rnd.random())
            px, py = o.location.x + math.cos(a) * d * r, o.location.y + math.sin(a) * d * ry
            c = cyl("fasc", px, py, rnd.uniform(0.06, 0.11), 0.004, tuple(min(1, v * 1.3 + 0.05) for v in o.data.materials[0].diffuse_color[:3]), z=0.004, verts=12)
# 근막(perimysium) 테두리: 각 근육보다 살짝 큰 밝은 링
for o in list(bpy.data.objects):
    if o.name.startswith(("rectus", "vastus", "hamstring", "adductor")):
        c = cyl("fascia", o.location.x, o.location.y, 1.0, L - 0.02, (0.96, 0.90, 0.85), z=-0.01)
        c.scale = (o.dimensions.x / 2 + 0.035, o.dimensions.y / 2 + 0.035, 1)

# 카메라: 단면을 3/4 각도에서
bpy.ops.object.camera_add()
cam = bpy.context.object; sc.camera = cam
r = 7.2; a = math.radians(-28 + ang)
cam.location = (math.sin(a) * 4.2, -5.2, 3.6)
bpy.ops.object.empty_add(location=(0, 0.6, -1.3)); tgt = bpy.context.object
con = cam.constraints.new("TRACK_TO"); con.target = tgt; con.track_axis = "TRACK_NEGATIVE_Z"; con.up_axis = "UP_Y"
cam.data.lens = 34

sc.render.engine = "BLENDER_WORKBENCH"
sh = sc.display.shading
sh.light = "STUDIO"; sh.color_type = "MATERIAL"
sh.show_cavity = True; sh.cavity_type = "WORLD"; sh.cavity_ridge_factor = 0.3; sh.cavity_valley_factor = 1.2
sh.show_shadows = True; sh.shadow_intensity = 0.6
sh.show_object_outline = True; sh.object_outline_color = (0.1, 0.03, 0.05)
sh.show_specular_highlight = False
sh.background_type = "VIEWPORT"; sh.background_color = (0.10, 0.11, 0.07)
sc.display.light_direction = (-0.5, 0.4, 0.8)
sc.render.resolution_x, sc.render.resolution_y = 360, 640
sc.display.render_aa = "OFF"
sc.view_settings.view_transform = "Standard"
sc.render.film_transparent = True
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print("rendered", out)
# 라벨 좌표 내보내기 (단면 중심을 화면 좌표로)
import json
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
pts = {}
for n in ("rectus_femoris", "vastus_lateralis", "vastus_medialis", "vastus_intermedius", "femur", "hamstring_bf", "fat"):
    o = bpy.data.objects[n]; v = world_to_camera_view(sc, cam, Vector((o.location.x, o.location.y, 0.0)))
    pts[n] = (round(v.x * sc.render.resolution_x), round((1 - v.y) * sc.render.resolution_y))
json.dump(pts, open(out + ".json", "w"))
