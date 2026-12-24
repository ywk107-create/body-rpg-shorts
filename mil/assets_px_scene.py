"""픽셀 v3 시험 3D 장면(반응장갑) — 장비만이 아니라 땅·바위·모래주머니까지 3D로 놓고 '한 개의 노을 해'로 비춘다.
네 장면이 같은 SUN을 쓰므로 명암·땅 그림자 방향이 늘 같다. 출력: <샷>_lit(흰 재질 명암+그림자) _alb(재질 색) _oid(부품별 색=부품 외곽선용) _anchors.json
형상은 공개 사진 수준 단순화(특정 전차의 실제 제원·내부 구조 아님).
사용: MIL_GPU=OPTIX <bpy python> mil/assets_px_scene.py <open|freeze|cut|end> out/px3"""
import sys, os, json, math, random
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import numpy as np
from mathutils import Vector, Matrix
import px_bpy as P            # 360x640, 단색 위장
import assets_bpy as A
import assets_ground as G
from assets_bpy import box, cyl, empty, mat
R = math.radians
SUN = Vector((1.0, -0.42, 0.46)).normalized()     # 해가 있는 쪽: 화면 오른쪽·조금 앞·낮게(약 23도). 그림자는 늘 왼쪽 뒤로
# 재질 대표색(px_scene.py의 램프 표와 같은 이름)
M = dict(soil=(0.33, 0.24, 0.14), rock=(0.50, 0.45, 0.42), bag=(0.62, 0.52, 0.30), brick=(0.46, 0.50, 0.24), grass=(0.12, 0.30, 0.05),
         steel=(0.55, 0.57, 0.60), sec=(0.80, 0.82, 0.86), secb=(0.80, 0.35, 0.10), expl=(0.95, 0.75, 0.10), burnt=(0.02, 0.01, 0.03), copper=(0.60, 0.20, 0.05), white=(0.95, 0.93, 0.85), dark=(0.10, 0.05, 0.16))
def m(n): return mat(M[n], 0.85)

def noise2(x, y, seed=0):
    r = np.random.default_rng(seed); t = r.random((64, 64))
    xi, yi = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - xi, y - yi; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    g = lambda a, b: t[a % 64, b % 64]
    return (g(xi, yi) * (1 - u) + g(xi + 1, yi) * u) * (1 - v) + (g(xi, yi + 1) * (1 - u) + g(xi + 1, yi + 1) * u) * v

def terrain(flat=5.5, seed=4):
    """울퉁불퉁한 땅 + 궤도 자국 2줄. 전차 밑은 평평"""
    n = 420; s = np.linspace(-1, 1, n); s = np.sign(s) * np.abs(s) ** 1.7 * 90; X, Y = np.meshgrid(s, s, indexing="ij")
    Z = (noise2(X * .22 + 9, Y * .22 + 9, seed) - .5) * 1.0 + (noise2(X * .9 + 5, Y * .9 + 5, seed + 1) - .5) * .28 + (noise2(X * 3.1, Y * 3.1, seed + 2) - .5) * .09
    d = np.hypot(X / 1.5, Y); Z *= np.clip((d - flat * .55) / flat, 0.10, 1)
    for yc in (-1.35, 1.35): Z -= 0.10 * np.exp(-((Y - yc) / .30) ** 4) * (X < 4)        # 지나온 궤도 자국
    far = np.clip((np.hypot(X, Y) - 30) / 50, 0, 1); Z = Z * (1 - far) - far * .3
    me = bpy.data.meshes.new("ground"); v = np.stack([X, Y, Z], -1).reshape(-1, 3)
    i = np.arange(n * n).reshape(n, n); f = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    me.from_pydata(v.tolist(), [], f.tolist()); o = bpy.data.objects.new("ground", me); bpy.context.collection.objects.link(o); me.materials.append(m("soil")); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return o

def rock(x, y, r, seed, z=0.0, c="rock"):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r, location=(x, y, z + r * .25)); o = bpy.context.object; o.name = f"rock{seed}"; rn = random.Random(seed)
    for v in o.data.vertices: v.co *= rn.uniform(.78, 1.12)
    o.scale = (1.3, 1, .65); o.rotation_euler[2] = rn.uniform(0, 6); o.data.materials.append(m(c)); return o

def grass(x, y, h, seed, n=9, z=0.0):
    rn = random.Random(seed)
    for k in range(n):
        a = rn.uniform(0, 6.28); hh = h * rn.uniform(.5, 1); o = cyl(f"gr{seed}_{k}", (x + rn.uniform(-.2, .2) * h * 1.6, y + rn.uniform(-.2, .2) * h, z + hh / 2), .035 * h + .008, hh, m("grass"), "Z", None, verts=4, r2=.002)
        o.rotation_euler = (rn.uniform(-.35, .35), rn.uniform(-.35, .35), a)

def bag(x, y, z, yaw, s=1.0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=1, location=(x, y, z)); o = bpy.context.object; o.name = f"bag{x:.2f}{z:.2f}{y:.2f}"
    for v in o.data.vertices:                                             # 네모난 자루 모양
        for i in range(3): v.co[i] = math.copysign(abs(v.co[i]) ** .62, v.co[i])
    o.scale = (.36 * s, .2 * s, .12 * s); o.rotation_euler = (0, 0, yaw); o.data.materials.append(m("bag")); bpy.ops.object.shade_smooth()

def era(k, skip=()):
    """반응장갑 벽돌: 앞 경사판·포탑 앞 빗면·옆치마 (위치 개략). skip: 빠진(터진) 벽돌 이름"""
    b = m("brick"); body, tur = k["body"], k["tur"]; pts = {}
    def put(name, loc, size, rot, par):
        pts[name] = loc
        if name in skip: box(name + "_scorch", tuple(Vector(loc) - Matrix.Rotation(rot[2], 3, "Z") @ Vector((0, -.055, 0))), (size[0] * .98, .03, size[2] * .98), m("burnt"), par, rot=rot, bevel=0); return
        box(name, loc, size, b, par, rot=rot, bevel=.03)
        q = Matrix.Rotation(rot[2], 3, "Z") if not rot[1] else Matrix.Rotation(rot[1], 3, "Y")
        for sx in (-1, 1):                                               # 볼트
            off = q @ (Vector((sx * size[0] * .33, -size[1] / 2 - .01, size[2] * .28)) if not rot[1] else Vector((sx * size[0] * .33, -size[1] * .3, size[2] / 2 + .01)))
            box(f"{name}_b{sx}", tuple(Vector(loc) + off), (.05, .05, .05), m("steel"), par, rot=rot, bevel=0)
    for i in range(5):
        for j in range(2):
            q = Matrix.Rotation(R(40), 3, "Y"); p = Vector((3.55, 0, 1.15)) + q @ Vector((-.27 + j * .5, -1.24 + i * .62, .36)); put(f"g{i}{j}", tuple(p), (.44, .56, .13), (0, R(40), 0), body)
    for s in (-1, 1):
        q = Matrix.Rotation(s * R(-22), 3, "Z"); c = Vector((1.55, s * .95, 1.95))
        for i in range(3):
            for j in range(2): put(f"t{s}{i}{j}", tuple(c + q @ Vector((-.5 + i * .5, s * .70, -.19 + j * .38))), (.45, .13, .34), (0, 0, s * R(-22)), tur)
    for i in range(8):
        for j in range(2): put(f"s{i}{j}", (-.75 + i * .52, -1.84, .92 + j * .38), (.47, .12, .34), (0, 0, 0), body)
    return pts

def rocket(tip, d, s=1.0):
    """성형작약 로켓탄(개략): 뾰족한 앞 + 통 + 가는 꼬리 + 날개"""
    d = Vector(d).normalized(); e = empty("rk", (0, 0, 0)); o = []
    c = cyl("rk_nose", (-.20, 0, 0), .012, .40, m("copper"), "X", e, verts=20, r2=.085); o.append(c)       # +X가 뒤
    cyl("rk_body", (.16, 0, 0), .085, .32, m("white"), "X", e, verts=20); cyl("rk_ring", (.06, 0, 0), .092, .04, m("burnt"), "X", e, verts=20)
    cyl("rk_cone", (.41, 0, 0), .085, .18, m("steel"), "X", e, verts=20, r2=.045); cyl("rk_tail", (.75, 0, 0), .042, .5, m("steel"), "X", e, verts=16)
    for a in range(4):
        f = box(f"rk_fin{a}", (.93, 0, 0), (.24, .012, .20), m("white"), e, bevel=0); q = Matrix.Rotation(R(45 + a * 90), 4, "X"); f.matrix_basis = q @ Matrix.Translation((.93, 0, .13))
    e.scale = (s, s, s); e.rotation_euler = (-d).to_track_quat("X", "Z").to_euler(); e.location = Vector(tip) - d * -.40 * s * 0 + (-d) * .40 * s
    bpy.context.view_layer.update(); return e

def tank(skip=()):
    k = G.build_k2(); k["era"] = era(k, skip); return k

OPEN_CAM = ((13.6, -10.2, 1.45), (1.75, 0, 2.80), 28)
def s_open(bags=True, rk_on=True, skip=()):
    k = tank(skip); terrain(); k["gun"].rotation_euler[1] = -R(5)
    for i, (x, y, r) in enumerate(((6.5, -3.4, .32), (4.9, -5.2, .42), (-3.0, -3.6, .28), (9, 3, .5), (1.4, -4.9, .2), (-6, 4, .6), (12, 8, .7), (7.6, -6.9, .16))): rock(x, y, r, i)
    for i, (x, y, h) in enumerate(((5.6, -5.0, .5), (2.4, -5.7, .5), (8.0, -4.4, .4), (11.6, -5.9, .42), (12.1, -6.5, .5), (9.6, -2.4, .4), (10, 4, .6))): grass(x, y, h, i)
    # 전경: 카메라 바로 앞 모래주머니 벽(왼쪽 아래로 크게 잘림)
    for row in range(4 if bags else 0):
        for i in range(5 - row):
            q = Vector((13.6, -10.2, 0)) + Vector((-.76, .65, 0)) * 3.1 + Vector((.65, .76, 0)) * (-1.25 + i * .46 + (row % 2) * .22); bag(q.x, q.y, .02 + row * .195, R(49 + (i * 37 + row * 13) % 9), .92)
    if not rk_on: return dict(cam=OPEN_CAM, a=dict(brick=Vector(k["era"]["t-111"]), b2=Vector(k["era"]["t-110"]), muzzle=k["muzzle"]))
    rk = rocket((6.82, -1.75, 4.02), (-1, .10, -.24), 1.3)
    return dict(cam=OPEN_CAM, a=dict(muzzle=k["muzzle"], rk=Vector((6.82, -1.75, 4.02)), rktail=rk.matrix_world @ Vector((1, 0, 0)), brick=Vector(k["era"]["t-111"]), side=Vector(k["era"]["s30"]), hz=Vector((-9000, 9000, 2.05))))

def s_freeze(only=None):
    """only: "tank"=로켓·먼지 없이 / "rk"=로켓만(움직이는 층)"""
    k = tank(); terrain(); k["gun"].rotation_euler[1] = -R(13); b = Vector(k["era"]["t-111"]); d = Vector((-.80, .60, -.10)).normalized(); tip = b + Vector((.375, -.927, 0)) * .065 - d * .10   # 벽돌 앞면에서 정확히 10cm
    if only == "rk":
        for o in list(bpy.context.scene.objects): bpy.data.objects.remove(o, do_unlink=True)
    if only != "tank": rocket(tip, d, 1.25)
    side = Vector((-.6, -.8, 0)); c = b - d * .42
    rn = random.Random(5)
    for i in range(0 if only else 16):                                                    # 멈춘 흙먼지 알갱이·부스러기
        p = tip - d * rn.uniform(.1, 1.3) + Vector((rn.uniform(-.2, .2), rn.uniform(-.2, .2), rn.uniform(-.5, .5))); rock(p.x, p.y, rn.uniform(.008, .022), 50 + i, p.z)
    return dict(cam=(tuple(c - d * .22 + side * 3.5 + Vector((0, 0, .42))), tuple(c - d * .22 + Vector((0, 0, .16))), 31), a=dict(tip=tip, brick=b, tail=tip - d * 1.6, body=tip - d * .75, hz=Vector((9000, 12000, 2.4))))

def shard(p, r, seed, c="steel"):
    rn = random.Random(seed); vs = [Vector((rn.uniform(-1, 1), rn.uniform(-1, 1), rn.uniform(-1, 1))).normalized() * r * rn.uniform(.6, 1.5) for _ in range(4)]
    me = bpy.data.meshes.new(f"sh{seed}"); me.from_pydata([tuple(v) for v in vs], [], [(0, 1, 2), (0, 2, 3), (0, 3, 1), (1, 3, 2)]); o = bpy.data.objects.new(f"sh{seed}", me); o.location = p; bpy.context.collection.objects.link(o); me.materials.append(m(c)); me.update()

def bent(name, x, z0, z1, th, depth, amp, c, sec, par, tilt=0.0):
    """폭발에 휜 철판: z를 따라 가운데가 amp만큼 불룩. 앞면(y=0)은 잘린 단면색"""
    n = 24; vs = []; fs = []; zs = np.linspace(z0, z1, n); zc = (z0 + z1) / 2; hh = (z1 - z0) / 2
    for z in zs:
        dx = amp * (1 - ((z - zc) / hh) ** 2) + tilt * (z - zc)
        for y in (0, depth):
            for t in (0, th): vs.append((x + dx + t, y, z))
    for i in range(n - 1):
        a, b = i * 4, i * 4 + 4; fs += [(a, a + 1, b + 1, b), (a + 2, b + 2, b + 3, a + 3), (a, b, b + 2, a + 2), (a + 1, a + 3, b + 3, b + 1)]
    fs += [(0, 2, 3, 1), (4 * n - 4, 4 * n - 3, 4 * n - 1, 4 * n - 2)]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    me.materials.append(m(c)); me.materials.append(m(sec))
    for i, p in enumerate(me.polygons): p.material_index = 1 if i < 4 * (n - 1) and i % 4 == 0 else 0
    me.update(); bpy.context.view_layer.update(); o.parent = par; return o

def s_cut(u=1.0):
    """u: 0=안 터진 벽돌, 1=승인 스틸, 그 위=철판이 더 날아감"""
    root = empty("sec", (0, 0, 0)); D = 1.5
    # 주장갑(차체 벽) 단면: 바깥판·속층·안쪽판 — 층 구분만 보이는 개략
    for n, x, w, cc in (("ma_out", -.50, .20, "sec"), ("ma_mid", -.72, .24, "secb"), ("ma_in", -.90, .12, "sec")):
        box(n, (x, D / 2 + .012, 0), (w - .006, D, 3.6), mat(A.OLIVE, .75), root, bevel=0); box(n + "_c", (x, 0, 0), (w - .012, .02, 3.6), m(cc), root, bevel=0)
    # 안 터진 벽돌(위·아래) 단면: 철판 | 폭약 | 철판
    for i, z in enumerate((-1.36, -.80, .80, 1.36)):
        box(f"bk{i}", (-.255, D / 2 + .02, z), (.29, D, .50), m("brick"), root, bevel=0)
        for n, x, w, cc in (("a", -.365, .07, "sec"), ("e", -.255, .13, "expl"), ("b", -.145, .07, "sec")): box(f"bk{i}{n}", (x, 0, z), (w, .03, .46), m(cc), root, bevel=0)
        for y in (.3, .9): box(f"bt{i}{y}", (-.10, y, z + .15), (.04, .07, .07), m("steel"), root, bevel=0)
    if u == 0:                                                              # 가운데 벽돌도 멀쩡한 3겹
        box("bkc", (-.255, D / 2 + .02, 0), (.29, D, 1.04), m("brick"), root, bevel=0)
        for n, x, w, cc in (("a", -.365, .07, "sec"), ("e", -.255, .13, "expl"), ("b", -.145, .07, "sec")): box(f"bkc{n}", (x, 0, 0), (w, .03, 1.0), m(cc), root, bevel=0)
        for y in (.3, .9):
            for z in (-.3, .3): box(f"btc{z}{y}", (-.10, y, z), (.04, .07, .07), m("steel"), root, bevel=0)
    else: bent("pl_in", -.385, -.46, .46, .075, .9, .05 * min(u, 1), "steel", "sec", root)                     # 안쪽 철판: 주장갑 쪽으로
    xo = -.18 + .38 * u; amp = .20 * min(u, 1.3)
    if u: bent("pl_out", xo, -.50, .50, .075, .9, amp, "steel", "sec", root, tilt=.22 * u)            # 바깥 철판: 밖으로 날아감
    rn = random.Random(8)
    for i in range(34 if u else 0):
        a = rn.uniform(-1.25, 1.25); r = rn.uniform(.35, 1.15) * u; p = (.05 + math.cos(a) * r, rn.uniform(-.45, .5), math.sin(a) * r); shard(p, rn.uniform(.018, .055), i, rn.choice(("steel", "steel", "sec", "burnt")))
    # 전경: 크게 잘린 바깥 장갑 모서리
    box("fg", (1.10, -1.7, -1.05), (1.0, .3, .55), mat(A.OLIVE, .75), None, rot=(0, R(24), 0), bevel=.03)
    for i in range(3): box(f"fgb{i}", (.86 + i * .22, -1.88, -.93 - i * .095), (.05, .05, .05), m("steel"), None, rot=(0, R(24), 0), bevel=0)
    root.rotation_euler[1] = R(-14); bpy.context.view_layer.update()        # 비스듬한 장갑
    W_ = lambda *v: root.matrix_world @ Vector(v)
    return dict(cam=((.95, -5.6, .85), (-.12, 0, .12), 47), a=dict(c=W_(-.05, 0, 0), pin=W_(-.30, 0, .30), pout=W_(.45, 0, .34), jet0=Vector((2.6, 0, .62)), hit=W_(xo + amp + .04, 0, .02), face=W_(-.09, 0, .02), jet1=W_(-.38, 0, -.10), main=W_(-.50, 0, -.62), top=W_(-.255, 0, .92), b1=W_(-.365, 0, .80), b2=W_(-.255, 0, .80), b3=W_(-.145, 0, .80), ex=W_(.02, 0, 0)))

def s_end():
    gone = ("t-111", "t-110"); k = tank(gone); terrain(seed=4); k["gun"].rotation_euler[1] = -R(2)
    for i, (x, y, r) in enumerate(((6.5, -3.4, .32), (4.9, -5.2, .42), (-3.0, -3.6, .28), (9, 3, .5), (1.4, -4.9, .2), (-6, 4, .6), (12, 8, .7))): rock(x, y, r, i)
    for i, (x, y, h) in enumerate(((5.6, -5.0, .5), (2.4, -5.7, .5), (-1.6, -4.4, .5), (8.0, -4.4, .4), (4.6, -6.9, .4), (7.2, -6.6, .4))): grass(x, y, h, i)
    o = bent("fgplate", 0, -.55, .55, .10, .75, .22, "steel", "sec", None); o.rotation_euler = (R(8), R(62), R(35)); o.location = (5.55, -7.75, .28)
    for i in range(9): shard((4.4 + i * .28, -6.4 - (i * 7 % 5) * .28, .10), .05 + (i % 3) * .035, 90 + i, "steel" if i % 2 else "burnt")
    b = Vector(k["era"]["t-111"])
    return dict(cam=((8.8, -10.2, 1.75), (1.55, 0, 2.02), 29), a=dict(hole=b, muzzle=k["muzzle"], plate=Vector((5.55, -7.75, .4)), keep=Vector(k["era"]["t-101"]), hz=Vector((-9000, 9000, 1.75))))

GONE = ("t-111", "t-110"); CUTS = [round(k * .04, 2) for k in range(38)] + [round(1.6 + k * .12, 2) for k in range(17)]   # 55단계(cut25 = u 1.0): 멈춤 없이 이어지는 슬로 모션용
SHOTS = dict(open=s_open, freeze=s_freeze, cut=s_cut, end=s_end, open0=lambda: s_open(False, False), openhit=lambda: s_open(False, False, GONE),
             frz0=lambda: s_freeze("tank"), frzrk=lambda: s_freeze("rk"), **{f"cut{i:02d}": (lambda u=u: s_cut(u)) for i, u in enumerate(CUTS)})

def render(name, out):
    for tag in ("lit", "alb", "oid"):
        A.ENGINE = "CYCLES" if tag == "lit" else "WORKBENCH"; sc = A.reset("day")
        k = SHOTS[name]()
        for l in [o for o in sc.objects if o.type == "LIGHT"]: bpy.data.objects.remove(l, do_unlink=True)
        if tag == "lit":
            w = sc.world; w.node_tree.links.clear(); bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (1, 1, 1, 1); bg.inputs["Strength"].default_value = .16
            bpy.ops.object.light_add(type="SUN"); s = bpy.context.object; s.rotation_euler = SUN.to_track_quat("Z", "Y").to_euler(); s.data.energy = 3.0; s.data.angle = R(.6)
            sc.cycles.samples = 64; sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; sc.view_settings.exposure = 0; sc.view_layers[0].material_override = mat((.8, .8, .8), 1.0)
        else:
            sh = sc.display.shading; sh.light = "FLAT"; sh.show_cavity = sh.show_shadows = sh.show_object_outline = False; sh.color_type = "MATERIAL" if tag == "alb" else "RANDOM"
        cam, _ = A.camera(*k["cam"]); cam.data.clip_end = 20000; bpy.context.view_layer.update()
        sc.render.filepath = f"{out}/{name}_{tag}.png"; bpy.ops.render.render(write_still=True)
    json.dump({n: A.proj(sc, cam, v) for n, v in k["a"].items()}, open(f"{out}/{name}_anchors.json", "w")); print("scene done", name)

if __name__ == "__main__":
    out = os.path.abspath(sys.argv[-1]); os.makedirs(out, exist_ok=True)
    for n in sys.argv[-2].split(","): render(n, out)
