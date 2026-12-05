"""묶음 A — 지상 장비 3D (K2, K1A1, K21, 천무, 차륜형 장갑차, 레이더 차량)
assets_bpy.py의 도우미(box·cyl·camo·reset·조명)를 그대로 쓰고, SHOTS를 assets_bpy 실행 시 합친다.
사용: <bpy python> mil/assets_bpy.py <샷|all> <출력폴더>   (MIL_PREVIEW=1 이면 샷마다 가운데 프레임 1장만)
모든 형상은 공개된 외형 수준의 단순화 (내부는 개념도 수준)"""
import os, math, json, bpy
from mathutils import Vector
import assets_bpy as A
from assets_bpy import box, cyl, empty, mat, camo, proj, lerp, ease, LIGHTS

R = math.radians
PREVIEW = os.environ.get("MIL_PREVIEW") == "1"

def _mats():
    return dict(C=camo(), DK=mat((0.06, 0.065, 0.05), 0.8), STEEL=mat((0.35, 0.36, 0.34), 0.4, 0.7),
                RUB=mat((0.03, 0.03, 0.03), 0.9), GLASS=mat((0.05, 0.08, 0.1), 0.15),
                LAMP=mat((1, 0.95, 0.8), 0.3, 0, 2.0))

# ---------------- 공통 부품 ----------------
def tracked(root, M, L, yc, n, wr, x_spr, x_idl):
    """궤도 + 보기륜 + 구동륜·유도륜 + 상부 지지륜. 회전 부품 목록 반환"""
    spin = []; zc = wr + 0.17; h = 2 * wr + 0.14
    for s in (-1, 1):
        box(f"track{s}", (0, s * yc, zc), (L, 0.62, h), M["RUB"], root, bevel=0.25)
        for k in range(int(L / 0.25)):
            x = -L / 2 + 0.12 + k * 0.25
            box(f"lk{s}{k}", (x, s * yc, zc + h / 2 + 0.01), (0.12, 0.66, 0.05), M["STEEL"], root, bevel=0)
            box(f"lb{s}{k}", (x, s * yc, 0.06), (0.12, 0.66, 0.05), M["STEEL"], root, bevel=0)
        for i in range(n):
            x = -L / 2 + 0.95 + i * (L - 1.9) / (n - 1)
            w = cyl(f"rw{s}{i}", (x, s * (yc + 0.33), wr + 0.1), wr, 0.12, M["DK"], "Y", root, verts=18); spin.append((w, wr))
            cyl(f"rh{s}{i}", (x, s * (yc + 0.41), wr + 0.1), wr * 0.38, 0.06, M["STEEL"], "Y", w, verts=10)
            box(f"rsp{s}{i}", (x, s * (yc + 0.42), wr + 0.1), (wr * 1.4, 0.03, 0.06), M["DK"], w, bevel=0)  # 회전이 보이게
        for i in range(3): cyl(f"ret{s}{i}", (-L / 3 + i * L / 3, s * (yc + 0.33), zc + h / 2 - 0.12), 0.11, 0.1, M["DK"], "Y", root, verts=10)
        for nm, x in (("spr", x_spr), ("idl", x_idl)):
            w = cyl(f"{nm}{s}", (x, s * (yc + 0.33), zc + 0.12), wr * 1.08, 0.14, M["DK"], "Y", root, verts=12); spin.append((w, wr))
            box(f"{nm}t{s}", (x, s * (yc + 0.42), zc + 0.12), (wr * 1.6, 0.03, 0.08), M["STEEL"], w, bevel=0)
    return spin

def skirts(body, M, L, y, z, hgt, x=0.0, segs=6):
    for s in (-1, 1):
        box(f"skirt{s}", (x, s * y, z), (L, 0.1, hgt), M["C"], body, bevel=0.03)
        box(f"flap{s}", (x, s * y, z - hgt / 2 - 0.06), (L, 0.08, 0.14), M["RUB"], body, bevel=0)
        for k in range(1, segs): box(f"sseam{s}{k}", (x - L / 2 + k * L / segs, s * (y + 0.06), z), (0.03, 0.02, hgt - 0.05), M["DK"], body, bevel=0)

def wheels(root, M, xs, y, r, w):
    spin = []
    for s in (-1, 1):
        for i, x in enumerate(xs):
            t = cyl(f"tire{s}{i}", (x, s * y, r), r, w, M["RUB"], "Y", root, verts=24); spin.append((t, r))
            cyl(f"rim{s}{i}", (x, s * (y + w / 2), r), r * 0.55, 0.04, M["DK"], "Y", t, verts=16)
            for b in range(6):
                a = b * math.pi / 3
                cyl(f"nut{s}{i}{b}", (x + math.cos(a) * r * 0.32, s * (y + w / 2 + 0.03), r + math.sin(a) * r * 0.32), 0.035, 0.04, M["STEEL"], "Y", t, verts=6)
    return spin

def smoke_bank(par, M, x, y, z, s, n=4, tag=""):
    for k in range(n):
        o = cyl(f"smk{tag}{s}{k}", (x - k * 0.2, s * y, z + (k % 2) * 0.12), 0.07, 0.32, M["DK"], "Y", par, verts=8)
        o.rotation_euler[2] += s * R(20)

def spin_wheels(k, dist):
    for o, r in k.get("spin", ()): o.rotation_euler[1] = dist / r

def orbit(tgt, rad, h, a0, a1, dur, lens):
    def f(t):
        a = R(a0 + (a1 - a0) * ease(t / dur))
        return (tgt[0] + rad * math.cos(a), tgt[1] + rad * math.sin(a), h), tgt, lens
    return f

def run(name, out, dur, build, cam_path, anim=None, light="day", gnd=(0.12, 0.14, 0.07), keys=(), extra_light=None):
    sc = A.reset(light)
    if gnd: A.ground(gnd)
    k = build()
    if extra_light and A.ENGINE == "CYCLES": extra_light(k)
    cam, tgt = A.camera((0, 0, 0), (0, 0, 2))
    c0, t0, _ = cam_path(0)
    if A.ENGINE == "CYCLES": A.add_rim(LIGHTS[light], c0, t0)
    n = int(dur * A.FPS3D); anchors = []
    frames = [n // 2] if PREVIEW else range(n)
    for f in frames:
        t = f / A.FPS3D
        c, g, lens = cam_path(t); cam.location = c; tgt.location = g; cam.data.lens = lens
        ex = anim(k, t) if anim else {}
        bpy.context.view_layer.update()
        a = {key: proj(sc, cam, k[key]) for key in keys}
        for key, ob in (ex or {}).items(): a[key] = ob if isinstance(ob, (bool, int, float)) else proj(sc, cam, ob)
        anchors.append(a)
        sc.render.filepath = f"{out}/{name}/{f:04d}.png"; bpy.ops.render.render(write_still=True)
    json.dump(anchors, open(f"{out}/{name}/anchors.json", "w"))

def recoil(t, shots, dist=0.9, back=0.5):
    r = 0.0
    for ft in shots:
        if ft <= t < ft + back: r = max(r, dist * (1 - (t - ft) / back) ** 2)
    return r

# ---------------- K2 전차 ----------------
def build_k2():
    M = _mats(); C, DK, STEEL = M["C"], M["DK"], M["STEEL"]
    root = empty("k2", (0, 0, 0)); body = empty("body", (0, 0, 0.9), root)
    box("hull", (0, 0, 1.0), (7.0, 3.3, 0.9), C, body, bevel=0.08)
    box("glacis", (3.55, 0, 1.15), (1.1, 3.3, 0.62), C, body, rot=(0, R(40), 0), bevel=0.05)
    box("lowfront", (3.55, 0, 0.72), (0.5, 3.0, 0.45), C, body, rot=(0, R(-30), 0))
    box("deck", (-1.9, 0, 1.47), (3.0, 2.9, 0.05), DK, body, bevel=0)
    for g in range(8): box(f"grill{g}", (-3.15 + g * 0.36, 0, 1.51), (0.08, 2.4, 0.03), STEEL, body, bevel=0)
    for s in (-1, 1):
        box(f"hl{s}", (3.75, s * 1.35, 1.38), (0.1, 0.25, 0.14), M["LAMP"], body)
        box(f"tow{s}", (3.85, s * 0.9, 0.75), (0.2, 0.15, 0.2), STEEL, body)
        box(f"tools{s}", (-2.2, s * 1.4, 1.52), (1.6, 0.16, 0.1), DK, body)
    box("dhatch", (2.6, 0, 1.47), (0.6, 0.7, 0.06), DK, body)
    spin = tracked(root, M, 7.2, 1.35, 6, 0.36, -3.45, 3.35)
    skirts(body, M, 7.0, 1.72, 1.08, 0.72, x=0.15)
    tur = empty("turret", (-0.2, 0, 1.5), body)
    box("t_body", (-0.6, 0, 2.0), (3.8, 3.1, 0.85), C, tur, bevel=0.1)
    for s in (-1, 1):
        box(f"t_wedge{s}", (1.55, s * 0.95, 1.95), (1.7, 1.25, 0.75), C, tur, rot=(0, 0, s * R(-22)), bevel=0.06)
        box(f"bin{s}", (-1.6, s * 1.62, 2.05), (1.7, 0.25, 0.55), C, tur)
        box(f"lwr{s}", (0.5, s * 1.38, 2.47), (0.16, 0.16, 0.1), STEEL, tur)  # 경보 센서
        smoke_bank(tur, M, 0.25, 1.62, 2.3, s)
    box("bustle", (-2.95, 0, 2.05), (1.1, 2.7, 0.7), C, tur, bevel=0.06)
    box("basket", (-3.6, 0, 2.05), (0.3, 2.6, 0.5), DK, tur, bevel=0)
    for hy in (-0.8, 0.8): cyl(f"hatch{hy}", (-1.0, hy, 2.45), 0.33, 0.08, C, "Z", tur, verts=16)
    cyl("cps_base", (-0.3, -0.85, 2.55), 0.22, 0.25, DK, "Z", tur)
    box("cps_head", (-0.3, -0.85, 2.82), (0.45, 0.38, 0.32), C, tur)
    box("cps_glass", (-0.07, -0.85, 2.82), (0.03, 0.3, 0.2), M["GLASS"], tur, bevel=0)
    gps = box("gps", (0.9, 0.85, 2.58), (0.7, 0.55, 0.32), C, tur)
    box("gps_glass", (1.26, 0.85, 2.58), (0.03, 0.42, 0.22), M["GLASS"], tur, bevel=0)
    cyl("mg", (-0.6, -0.6, 2.78), 0.04, 1.0, DK, "X", tur)
    cyl("wind", (-2.6, 0.6, 2.85), 0.03, 0.9, DK, "Z", tur, verts=6)
    cyl("wind_h", (-2.6, 0.6, 3.32), 0.08, 0.14, STEEL, "Z", tur, verts=8)
    for ay in (-1.0, 1.1): cyl(f"ant{ay}", (-2.9, ay, 3.4), 0.02, 2.0, DK, "Z", tur, verts=6)
    gun = empty("gun", (1.6, 0, 2.0), tur)
    box("mantlet", (1.75, 0, 2.0), (0.7, 0.85, 0.55), C, gun, bevel=0.06)
    bar = empty("barrel_slide", (1.6, 0, 2.0), gun)
    cyl("barrel", (5.0, 0, 2.0), 0.12, 6.6, C, "X", bar, verts=20)
    for b in range(4): cyl(f"sleeve{b}", (2.6 + b * 1.4, 0, 2.0), 0.14, 0.08, DK, "X", bar, verts=20)
    cyl("mtip", (8.25, 0, 2.0), 0.135, 0.12, DK, "X", bar)
    box("mrs", (8.0, 0, 2.17), (0.15, 0.08, 0.08), STEEL, bar, bevel=0)  # 포구 기준 센서
    muzzle = empty("muzzle", (8.35, 0, 2.0), bar)
    return dict(root=root, body=body, tur=tur, gun=gun, bar=bar, muzzle=muzzle, sight=gps, spin=spin)

def k2_hook_anim(k, t):
    k["tur"].rotation_euler[2] = R(-8) + R(8) * ease(t / 1.5)
    k["gun"].rotation_euler[1] = -R(4) * ease(t / 1.5)
    k["bar"].location = (1.6 - recoil(t, (2.3,)), 0, 2.0)
    return {"fire": 2.3 <= t < 2.4}

def k2_drive_anim(k, t):
    x = 4.0 * t; k["root"].location = (x, 0, 0); spin_wheels(k, x)
    k["body"].rotation_euler[1] = R(3.5) * math.sin(t * 2.2)  # 유기압 현수장치 자세 제어
    k["tur"].rotation_euler[2] = 0
    return {}

# ---------------- K1A1 전차 ----------------
def build_k1():
    M = _mats(); C, DK, STEEL = M["C"], M["DK"], M["STEEL"]
    root = empty("k1", (0, 0, 0)); body = empty("body", (0, 0, 0.9), root)
    box("hull", (0, 0, 1.0), (7.1, 3.4, 0.85), C, body, bevel=0.08)
    box("glacis", (3.6, 0, 1.12), (1.2, 3.4, 0.55), C, body, rot=(0, R(55), 0), bevel=0.05)
    box("deck", (-2.0, 0, 1.44), (2.8, 3.0, 0.05), DK, body, bevel=0)
    for g in range(6): box(f"grill{g}", (-3.1 + g * 0.42, 0, 1.48), (0.1, 2.6, 0.03), STEEL, body, bevel=0)
    for s in (-1, 1):
        box(f"hl{s}", (3.7, s * 1.4, 1.36), (0.1, 0.22, 0.14), M["LAMP"], body)
        box(f"fender{s}", (3.75, s * 1.55, 1.3), (0.5, 0.35, 0.05), C, body)
    spin = tracked(root, M, 7.3, 1.4, 6, 0.36, -3.5, 3.4)
    skirts(body, M, 6.6, 1.78, 1.12, 0.62, x=0.4, segs=5)
    tur = empty("turret", (-0.1, 0, 1.45), body)
    box("t_body", (-0.7, 0, 1.92), (4.2, 3.2, 0.72), C, tur, bevel=0.1)
    box("t_front", (1.55, 0, 1.92), (0.8, 3.0, 0.62), C, tur, rot=(0, R(30), 0), bevel=0.05)
    box("bustle", (-3.15, 0, 1.95), (0.8, 2.8, 0.6), C, tur, bevel=0.06)
    box("basket", (-3.7, 0, 2.05), (0.35, 2.9, 0.45), DK, tur, bevel=0)
    for b in range(5): box(f"bk{b}", (-3.7, -1.2 + b * 0.6, 2.3), (0.4, 0.05, 0.08), STEEL, tur, bevel=0)
    for s in (-1, 1):
        box(f"bin{s}", (-1.8, s * 1.68, 1.98), (1.8, 0.2, 0.5), C, tur)
        smoke_bank(tur, M, 0.7, 1.55, 2.2, s, n=6)
    gps = box("gps", (0.6, 0.95, 2.42), (0.9, 0.6, 0.35), C, tur)
    box("gps_glass", (1.06, 0.95, 2.42), (0.03, 0.45, 0.22), M["GLASS"], tur, bevel=0)
    cyl("cupola", (-0.9, -0.85, 2.38), 0.42, 0.22, DK, "Z", tur, verts=10)
    cyl("hmg", (-0.6, -0.85, 2.62), 0.05, 1.3, DK, "X", tur)
    cyl("lhatch", (-0.9, 0.85, 2.32), 0.32, 0.08, C, "Z", tur, verts=16)
    cyl("lmg", (-0.7, 0.85, 2.48), 0.035, 0.9, DK, "X", tur)
    cyl("wind", (-2.4, 0.5, 2.7), 0.03, 0.8, DK, "Z", tur, verts=6)
    for ay in (-1.2, 1.2): cyl(f"ant{ay}", (-2.9, ay, 3.2), 0.02, 1.9, DK, "Z", tur, verts=6)
    gun = empty("gun", (1.75, 0, 1.92), tur)
    box("mantlet", (1.95, 0, 1.92), (0.6, 0.8, 0.5), C, gun, bevel=0.05)
    bar = empty("barrel_slide", (1.75, 0, 1.92), gun)
    cyl("barrel", (4.75, 0, 1.92), 0.12, 5.4, C, "X", bar, verts=20)
    cyl("evac", (4.4, 0, 1.92), 0.18, 0.75, C, "X", bar, verts=20)  # 배연기
    cyl("mtip", (7.4, 0, 1.92), 0.13, 0.1, DK, "X", bar)
    muzzle = empty("muzzle", (7.5, 0, 1.92), bar)
    return dict(root=root, body=body, tur=tur, gun=gun, bar=bar, muzzle=muzzle, sight=gps, spin=spin)

def k1_hook_anim(k, t):
    k["tur"].rotation_euler[2] = R(10) * (1 - ease(t / 1.6))
    k["gun"].rotation_euler[1] = -R(3)
    k["bar"].location = (1.75 - recoil(t, (2.2,), 0.8), 0, 1.92)
    return {"fire": 2.2 <= t < 2.3}

def k1_drive_anim(k, t):
    x = 4.5 * t; k["root"].location = (x, 0, 0); spin_wheels(k, x)
    k["body"].rotation_euler[1] = R(1.2) * math.sin(t * 5)  # 주행 진동
    return {}

# ---------------- K21 보병전투차 ----------------
def build_k21():
    M = _mats(); C, DK, STEEL = M["C"], M["DK"], M["STEEL"]
    IN = mat((0.36, 0.40, 0.33), 0.7); SEAT = mat((0.12, 0.13, 0.10), 0.8)
    root = empty("k21", (0, 0, 0))
    box("hull_f", (1.05, 0, 1.25), (3.9, 3.2, 1.3), C, root, bevel=0.08)
    box("nose", (3.25, 0, 1.15), (1.1, 3.2, 0.95), C, root, rot=(0, R(38), 0), bevel=0.05)
    box("trim", (3.05, 0, 1.78), (0.6, 2.8, 0.05), DK, root, rot=(0, R(10), 0))  # 접힌 파도막이판
    box("floor", (-2.0, 0, 0.65), (2.2, 3.2, 0.1), IN, root, bevel=0)
    box("roof", (-2.0, 0, 1.86), (2.2, 3.2, 0.1), C, root, bevel=0.03)
    for s in (-1, 1):
        box(f"wall{s}", (-2.0, s * 1.55, 1.25), (2.2, 0.1, 1.3), C, root, bevel=0)
        box(f"iwall{s}", (-2.0, s * 1.48, 1.25), (2.1, 0.04, 1.15), IN, root, bevel=0)
        box(f"post{s}", (-3.12, s * 1.35, 1.25), (0.16, 0.5, 1.3), C, root, bevel=0.03)
        box(f"bench{s}", (-2.0, s * 0.95, 0.92), (1.9, 0.45, 0.12), SEAT, root, bevel=0)
        box(f"back{s}", (-2.0, s * 1.3, 1.25), (1.9, 0.1, 0.6), SEAT, root, bevel=0)
        box(f"hl{s}", (3.55, s * 1.3, 1.45), (0.08, 0.22, 0.12), M["LAMP"], root)
        for v in range(3): box(f"vb{s}{v}", (0.6 - v * 0.9, s * 1.62, 1.75), (0.25, 0.04, 0.12), M["GLASS"], root, bevel=0)
    box("bulk", (-0.92, 0, 1.25), (0.06, 3.0, 1.2), IN, root, bevel=0)
    box("lintel", (-3.12, 0, 1.82), (0.16, 3.2, 0.18), C, root, bevel=0)
    box("dhatch", (2.2, -0.9, 1.92), (0.6, 0.6, 0.06), DK, root)
    ramp = empty("ramp", (-3.2, 0, 0.62), root)
    box("ramp_p", (-3.22, 0, 1.25), (0.12, 2.2, 1.26), C, ramp, bevel=0.03)
    for g in range(4): box(f"rg{g}", (-3.15, -0.75 + g * 0.5, 1.25), (0.04, 0.06, 1.1), DK, ramp, bevel=0)  # 램프 안쪽 리브
    spin = tracked(root, M, 6.6, 1.3, 6, 0.34, 3.05, -3.05)
    skirts(root, M, 6.4, 1.66, 1.18, 0.5, x=0.1)
    tur = empty("turret", (-0.1, 0.1, 1.9), root)
    box("t_body", (-0.2, 0.1, 2.25), (2.2, 2.0, 0.65), C, tur, bevel=0.08)
    for s in (-1, 1):
        box(f"t_w{s}", (0.95, 0.1 + s * 0.55, 2.22), (0.8, 0.9, 0.55), C, tur, rot=(0, 0, s * R(-25)), bevel=0.05)
        smoke_bank(tur, M, 0.2, 1.15, 2.4, s, n=4, tag="t")
    box("sight", (0.4, 0.85, 2.72), (0.55, 0.42, 0.32), C, tur)
    box("sight_g", (0.68, 0.85, 2.72), (0.03, 0.32, 0.2), M["GLASS"], tur, bevel=0)
    box("csight", (-0.8, -0.45, 2.72), (0.35, 0.35, 0.3), C, tur)
    for ay in (-0.6, 0.9): cyl(f"ant{ay}", (-1.2, ay, 3.3), 0.02, 1.6, DK, "Z", tur, verts=6)
    gun = empty("gun", (1.0, 0.1, 2.2), tur)
    box("mantlet", (1.15, 0.1, 2.2), (0.4, 0.5, 0.35), C, gun, bevel=0.04)
    cyl("barrel", (2.75, 0.1, 2.2), 0.075, 3.0, DK, "X", gun, verts=14)
    cyl("brake", (4.2, 0.1, 2.2), 0.1, 0.25, DK, "X", gun, verts=12)
    cyl("coax", (1.7, 0.35, 2.15), 0.03, 1.0, DK, "X", gun, verts=8)
    muzzle = empty("muzzle", (4.35, 0.1, 2.2), gun)
    door = empty("door", (-2.4, 0, 1.25), root)
    return dict(root=root, tur=tur, gun=gun, muzzle=muzzle, ramp=ramp, door=door, spin=spin)

def k21_light(k):
    bpy.ops.object.light_add(type="POINT", location=(-1.8, 0, 1.6)); l = bpy.context.object
    l.data.energy = 180; l.data.color = (1.0, 0.9, 0.75); l.data.shadow_soft_size = 0.8

def k21_hook_anim(k, t):
    k["tur"].rotation_euler[2] = R(-20) * math.sin(t * 1.4)
    k["gun"].rotation_euler[1] = -R(8) * ease(t / 2)
    return {}

def k21_ramp_anim(k, t):
    k["ramp"].rotation_euler[1] = -R(82) * ease((t - 0.3) / 1.5)
    k["tur"].rotation_euler[2] = 0
    return {}

# ---------------- 천무 다연장 (차륜형 발사대, 형태 단순화) ----------------
def build_chunmoo():
    M = _mats(); C, DK, STEEL = M["C"], M["DK"], M["STEEL"]
    root = empty("chunmoo", (0, 0, 0))
    box("cab", (4.05, 0, 1.85), (1.9, 2.7, 1.9), C, root, bevel=0.12)
    box("cab_nose", (5.05, 0, 1.25), (0.35, 2.6, 0.7), C, root, bevel=0.05)
    box("wind", (5.0, 0, 2.3), (0.05, 2.2, 0.55), M["GLASS"], root, rot=(0, R(-10), 0), bevel=0)
    for s in (-1, 1):
        box(f"swin{s}", (4.3, s * 1.36, 2.3), (0.8, 0.03, 0.45), M["GLASS"], root, bevel=0)
        box(f"hl{s}", (5.2, s * 1.1, 1.15), (0.06, 0.25, 0.14), M["LAMP"], root)
        box(f"mir{s}", (5.0, s * 1.55, 2.4), (0.06, 0.12, 0.35), DK, root, bevel=0)
    box("frame", (-0.4, 0, 1.0), (7.8, 2.2, 0.45), DK, root, bevel=0.03)
    box("bed", (-1.2, 0, 1.38), (6.0, 2.7, 0.25), C, root, bevel=0.04)
    for s in (-1, 1):
        box(f"guard{s}", (-2.3, s * 1.28, 1.3), (2.6, 0.3, 0.12), C, root)
        box(f"gbox{s}", (1.7, s * 1.2, 1.15), (1.6, 0.35, 0.5), C, root)  # 측면 보관함
        box(f"jack{s}", (-4.0, s * 1.2, 0.6), (0.25, 0.25, 0.9), STEEL, root)
    spin = wheels(root, M, (4.0, 2.55, -1.6, -3.0), 1.2, 0.6, 0.45)
    trav = empty("trav", (-1.0, 0, 1.5), root)
    cyl("turntable", (-1.0, 0, 1.6), 1.0, 0.2, DK, "Z", trav, verts=20)
    box("cradle_b", (-0.5, 0, 1.85), (0.5, 1.4, 0.45), DK, trav)
    elev = empty("elev", (-0.1, 0, 2.05), trav)
    box("cradle", (-0.2, 0, 2.0), (0.5, 2.6, 0.3), DK, elev)
    rockets, tails = [], []
    for p, y in ((0, -0.62), (1, 0.62)):
        box(f"pod{p}", (-1.7, y, 2.6), (4.0, 1.15, 1.05), C, elev, bevel=0.05)
        for b in range(3): box(f"pband{p}{b}", (-0.2 - b * 1.4, y, 2.6), (0.08, 1.2, 1.1), DK, elev, bevel=0)
        for i in range(2):
            for j in range(3):
                cyl(f"tube{p}{i}{j}", (-3.71, y + (j - 1) * 0.34, 2.6 + (i - 0.5) * 0.46), 0.15, 0.04, DK, "X", elev, verts=14)
    for n, (y, z) in enumerate(((-0.62, 2.37), (0.62, 2.83), (-0.96, 2.83))):
        rk = empty(f"rocket{n}", (-1.6, y, z), elev)
        cyl(f"rk_b{n}", (-1.6, y, z), 0.12, 3.0, WHITE_, "X", rk, verts=14)
        cyl(f"rk_n{n}", (-3.4, y, z), 0.12, 0.6, WHITE_, "X", rk, verts=14, r2=0.02)
        for f_ in range(2): box(f"rk_f{n}{f_}", (-0.3, y, z), (0.35, 0.03 if f_ else 0.36, 0.36 if f_ else 0.03), DK, rk, bevel=0)
        rk["base"] = (-1.6, y, z); rockets.append(rk); tails.append(empty(f"rk_tail{n}", (-0.1, y, z), rk))
    return dict(root=root, trav=trav, elev=elev, pod=bpy.data.objects["pod0"], rockets=rockets, tails=tails, spin=spin)

WHITE_ = (0.78, 0.78, 0.72)
CM_FIRE = (0.6, 1.25, 1.9)

def chunmoo_deploy(k, t):
    k["trav"].rotation_euler[2] = R(28) * ease((t - 0.2) / 1.6)
    k["elev"].rotation_euler[1] = R(42) * ease((t - 0.4) / 1.8)
    return {}

def chunmoo_fire(k, t):
    k["trav"].rotation_euler[2] = R(28); k["elev"].rotation_euler[1] = R(42)
    ex = {}
    for n, (rk, ft) in enumerate(zip(k["rockets"], CM_FIRE)):
        d = 0 if t < ft else (t - ft) ** 2 * 40 + (t - ft) * 6
        rk.location = Vector(rk["base"]) + Vector((-d, 0, 0)); rk.hide_render = d > 120
        ex[f"tail{n}"] = k["tails"][n]; ex[f"ign{n}"] = t >= ft
    return ex

# ---------------- 차륜형 장갑차 (8x8, 형태 단순화) ----------------
def build_k808():
    M = _mats(); C, DK, STEEL = M["C"], M["DK"], M["STEEL"]
    root = empty("k808", (0, 0, 0)); body = empty("body", (0, 0, 1.2), root)
    box("hull", (-0.2, 0, 1.6), (6.2, 2.75, 1.25), C, body, bevel=0.15)
    box("nose", (3.0, 0, 1.75), (1.0, 2.75, 0.9), C, body, rot=(0, R(48), 0), bevel=0.06)
    box("chin", (3.05, 0, 1.15), (0.8, 2.5, 0.45), C, body, rot=(0, R(-35), 0), bevel=0.05)
    box("belly", (0, 0, 0.95), (6.0, 2.2, 0.3), DK, body, bevel=0.05)
    for s in (-1, 1):
        box(f"hl{s}", (3.15, s * 1.05, 1.55), (0.06, 0.22, 0.12), M["LAMP"], body)
        box(f"exh{s}", (2.0, s * 1.39, 1.85), (0.7, 0.03, 0.3), DK, body, bevel=0)
        for v in range(3): box(f"vb{s}{v}", (0.8 - v * 1.3, s * 1.39, 2.0), (0.28, 0.03, 0.12), M["GLASS"], body, bevel=0)
        for x in (2.55, 1.2, -1.1, -2.45): box(f"arch{s}{x}", (x, s * 1.32, 1.18), (1.4, 0.16, 0.08), C, body)
        box(f"tools{s}", (-1.0, s * 1.4, 1.45), (2.0, 0.06, 0.12), DK, body, bevel=0)
    box("rdoor", (-3.31, 0, 1.55), (0.06, 1.1, 1.0), C, body)
    box("rdoor_h", (-3.36, 0.35, 1.55), (0.04, 0.05, 0.25), STEEL, body, bevel=0)
    box("dhatch", (2.0, -0.7, 2.25), (0.55, 0.55, 0.06), DK, body)
    box("dvb", (2.42, -0.7, 2.24), (0.05, 0.4, 0.1), M["GLASS"], body, bevel=0)
    for hx in (-1.6, -0.4): box(f"rhatch{hx}", (hx, 0.6, 2.25), (0.8, 0.6, 0.05), DK, body)
    for ay in (-1.0, 1.0): cyl(f"ant{ay}", (-2.8, ay, 3.1), 0.02, 1.8, DK, "Z", body, verts=6)
    spin = wheels(root, M, (2.55, 1.2, -1.1, -2.45), 1.22, 0.58, 0.42)
    tur = empty("rcws", (0.6, 0, 2.25), body)
    cyl("rc_base", (0.6, 0, 2.35), 0.45, 0.2, DK, "Z", tur, verts=16)
    box("rc_body", (0.6, 0, 2.62), (0.7, 0.5, 0.4), C, tur)
    box("rc_eo", (0.75, -0.42, 2.7), (0.35, 0.3, 0.32), DK, tur)
    box("rc_eog", (0.94, -0.42, 2.7), (0.03, 0.24, 0.18), M["GLASS"], tur, bevel=0)
    cyl("rc_gun", (1.6, 0.08, 2.62), 0.045, 1.6, DK, "X", tur, verts=10)
    box("rc_ammo", (0.5, 0.38, 2.55), (0.4, 0.2, 0.3), C, tur)
    muzzle = empty("muzzle", (2.4, 0.08, 2.62), tur)
    smoke_bank(body, M, 2.3, 1.25, 2.15, 1, n=3, tag="h"); smoke_bank(body, M, 2.3, 1.25, 2.15, -1, n=3, tag="h")
    return dict(root=root, body=body, tur=tur, muzzle=muzzle, spin=spin)

def k808_hook_anim(k, t):
    k["tur"].rotation_euler[2] = R(-35) * math.sin(t * 1.2)
    return {}

def k808_drive_anim(k, t):
    x = 6.0 * t; k["root"].location = (x, 0, 0); spin_wheels(k, x)
    k["body"].rotation_euler[1] = R(1.0) * math.sin(t * 4); k["body"].rotation_euler[0] = R(0.8) * math.sin(t * 3)
    return {}

# ---------------- 레이더 차량 (일반형 위상배열 레이더, 형태 단순화) ----------------
def build_radar():
    M = _mats(); C, DK, STEEL = M["C"], M["DK"], M["STEEL"]
    TILE = mat((0.16, 0.18, 0.16), 0.45, 0.3)
    root = empty("radar", (0, 0, 0))
    box("cab", (4.05, 0, 1.75), (1.7, 2.5, 1.7), C, root, bevel=0.12)
    box("hood", (5.15, 0, 1.3), (0.7, 2.3, 0.75), C, root, bevel=0.08)
    box("wind", (4.92, 0, 2.15), (0.05, 2.1, 0.6), M["GLASS"], root, rot=(0, R(-12), 0), bevel=0)
    for s in (-1, 1):
        box(f"swin{s}", (4.1, s * 1.26, 2.15), (0.8, 0.03, 0.45), M["GLASS"], root, bevel=0)
        box(f"hl{s}", (5.5, s * 0.9, 1.25), (0.05, 0.22, 0.14), M["LAMP"], root)
        for jx in (-3.5, 2.4): box(f"jack{s}{jx}", (jx, s * 1.45, 0.65), (0.22, 0.22, 1.0), STEEL, root)
    box("frame", (0, 0, 0.95), (8.6, 2.0, 0.4), DK, root, bevel=0.03)
    box("bed", (-0.6, 0, 1.3), (6.2, 2.5, 0.2), C, root, bevel=0.03)
    box("shelter", (1.6, 0, 2.15), (2.0, 2.5, 1.5), C, root, bevel=0.06)
    for l in range(5): box(f"louver{l}", (1.2 + l * 0.2, -1.26, 2.4), (0.08, 0.03, 0.6), DK, root, bevel=0)
    box("gen", (1.6, 0, 3.0), (0.9, 1.2, 0.25), DK, root)
    spin = wheels(root, M, (4.1, -1.0, -2.4), 1.1, 0.55, 0.4)
    az = empty("az", (-2.2, 0, 1.4), root)
    cyl("ped", (-2.2, 0, 1.6), 0.55, 0.4, DK, "Z", az, verts=18)
    tilt = empty("tilt", (-2.2, 0, 1.95), az)
    box("arr_back", (-1.0, 0, 1.95), (2.6, 2.4, 0.25), C, tilt, bevel=0.05)
    for i in range(6):
        for j in range(5):
            box(f"tile{i}{j}", (-2.05 + i * 0.42, -0.96 + j * 0.48, 2.09), (0.38, 0.44, 0.04), TILE, tilt, bevel=0)
    box("arr_edge", (-1.0, 0, 2.08), (2.66, 2.46, 0.02), DK, tilt, bevel=0)
    for s in (-1, 1): box(f"strut{s}", (-1.2, s * 1.0, 1.75), (1.6, 0.12, 0.12), STEEL, tilt, bevel=0)
    face = empty("array", (-1.0, 0, 2.12), tilt)
    return dict(root=root, az=az, tilt=tilt, array=face, spin=spin)

def radar_deploy(k, t):
    k["tilt"].rotation_euler[1] = -R(72) * ease((t - 0.3) / 1.7)
    k["az"].rotation_euler[2] = R(40) * ease((t - 2.0) / 1.4)
    return {}

def radar_scan(k, t):
    k["tilt"].rotation_euler[1] = -R(72)
    k["az"].rotation_euler[2] = R(-30) + t * 1.3
    return {}

def drive_cam(speed, off, tgt_off, lens):
    return lambda t: (tuple(off[i] + (speed * t if i == 0 else 0) for i in range(3)), tuple(tgt_off[i] + (speed * t if i == 0 else 0) for i in range(3)), lens)

SHOTS = {
    "k2_hook": lambda out: run("k2_hook", out, 3.4, build_k2, orbit((1.8, 0, 1.6), 12.5, 2.4, -35, -78, 3.4, 28), k2_hook_anim, "dawn", keys=("muzzle", "tur")),
    "k2_front": lambda out: run("k2_front", out, 3.0, build_k2, lambda t: (lerp((11, -3.6, 1.4), (8.6, -2.8, 1.6), ease(t / 3)), (2.2, 0, 2.2), 32),
                                lambda k, t: (k["tur"].rotation_euler.__setitem__(2, -R(12) * ease(t / 2.5)), {})[1], "day", keys=("muzzle", "sight")),
    "k2_drive": lambda out: run("k2_drive", out, 3.0, build_k2, drive_cam(4.0, (1.5, -11.5, 2.0), (0.8, 0, 1.5), 30), k2_drive_anim, "day", keys=("tur",)),
    "k1_hook": lambda out: run("k1_hook", out, 3.4, build_k1, orbit((1.4, 0, 1.5), 12.5, 2.2, -62, -28, 3.4, 28), k1_hook_anim, "dawn", keys=("muzzle", "tur")),
    "k1_drive": lambda out: run("k1_drive", out, 3.0, build_k1, drive_cam(4.5, (8, -9.5, 1.8), (0.5, 0, 1.4), 30), k1_drive_anim, "day", keys=("tur",)),
    "k21_hook": lambda out: run("k21_hook", out, 3.4, build_k21, orbit((0.6, 0, 1.6), 11, 2.4, -30, -70, 3.4, 28), k21_hook_anim, "day", keys=("muzzle", "tur")),
    "k21_ramp": lambda out: run("k21_ramp", out, 3.0, build_k21, lambda t: (lerp((-10, -6, 2.6), (-8.5, -5, 2.3), ease(t / 3)), (-2.6, 0, 1.3), 30),
                                k21_ramp_anim, "day", keys=("door",), extra_light=k21_light),
    "chunmoo_hook": lambda out: run("chunmoo_hook", out, 3.4, build_chunmoo, orbit((0.2, 0, 2.3), 12.5, 2.8, -50, -75, 3.4, 28), chunmoo_deploy, "dawn", keys=("pod",)),
    "chunmoo_fire": lambda out: run("chunmoo_fire", out, 3.4, build_chunmoo, lambda t: ((4, -16, 2.0), (-1.5, 0, 4.5 + t * 1.2), 26), chunmoo_fire, "night", keys=("pod",)),
    "k808_hook": lambda out: run("k808_hook", out, 3.4, build_k808, orbit((0.6, 0, 1.6), 11.5, 2.2, -35, -75, 3.4, 28), k808_hook_anim, "day", keys=("muzzle", "tur")),
    "k808_drive": lambda out: run("k808_drive", out, 3.0, build_k808, drive_cam(6.0, (8, -8, 1.2), (0, 0, 1.5), 28), k808_drive_anim, "day", keys=("tur",)),
    "radar_hook": lambda out: run("radar_hook", out, 3.4, build_radar, orbit((0.3, 0, 2.4), 13, 3.2, -55, -70, 3.4, 28), radar_deploy, "dawn", keys=("array",)),
    "radar_scan": lambda out: run("radar_scan", out, 3.0, build_radar, lambda t: ((2, -9, 1.5), (-2.0, 0, 3.0), 30), radar_scan, "night", keys=("array",)),
}
