"""묶음 E — 해군 소형 3D (참수리 고속정, 윤영하급 유도탄고속함, 해성 함대함 미사일, 경어뢰, KAAV, 양양급 소해함)
assets_sea의 바다·선체 도우미(hull·sea·mesh·sph·bob·sea_anim) + assets_ground(run·orbit) + assets_ad(mini_msl·flames)를 재사용.
축척: 함정은 1/10(1단위=10m, assets_sea와 같음), 해성·어뢰·KAAV는 1단위=1m.
모든 형상은 공개 사진 수준의 단순화 (내부 구조·비공개 제원 아님). 특징만 공개 자료 기준:
참수리 함수 40mm 1문+20mm 발칸, 윤영하급 76mm(함수)+40mm 쌍열(함미)+해성 경사 발사대 2기(4발),
KAAV 상부 포탑 40mm 유탄기관총+12.7mm·후방 워터젯·후방 램프, 양양급 소해함 20mm+함미 크레인·기뢰처리 무인잠수정"""
import math, bpy
from mathutils import Vector
import assets_bpy as A
from assets_bpy import box, cyl, empty, mat, camo, lerp, ease, LIGHTS
from assets_ground import run, orbit
import assets_sea as S
from assets_sea import mesh, sph, hull, sea, bob, sea_anim, foam_mat
import assets_air as AIR
import assets_ad as AD

R = math.radians
LIGHTS.setdefault("under", dict(sun_el=72, sun_az=150, sun_col=(0.55, 0.85, 0.95), sun_str=2.2, sky=0.0, rim_col=(0.45, 0.85, 1.0), rim=420,
                                world=(0.012, 0.07, 0.085)))

def _M():
    M = {**AIR._m(), **S._mats()}
    M.update(NAVY=mat((0.30, 0.32, 0.34), 0.55, 0.1), NAVY_L=mat((0.40, 0.42, 0.44), 0.5, 0.1), SAND=mat((0.55, 0.49, 0.35), 0.9),
             ORG=mat((0.85, 0.42, 0.06), 0.5), BUB=mat((0.75, 0.88, 0.92), 0.2), TORP=mat((0.08, 0.09, 0.08), 0.45, 0.3))
    return M

# ---------------- 공통 ----------------
def spray(k, name, pts, par=None):
    """물보라 판(거품 재질, 흐름 애니메이션)"""
    fm, fmp, fnz = foam_mat(); k["flow"].append((fmp, fnz))
    o = mesh(name, pts, [(0, 1, 2, 3)], fm, par); k.setdefault("spray", []).append(o); return o

def tube_launch(k, key, t, t0, acc, v0, far, dt=0.02, r0=1.0, grow=3.0):
    """발사관(부모 empty) 축을 따라 미사일 가속 + 세계 경로에 연기. assets_ad.fly_out의 축척 조절판"""
    rk = k[key]; L = rk["L"]
    dist = lambda tau: 0.0 if tau < t0 else v0 * (tau - t0) + acc * (tau - t0) ** 2
    rk.location = Vector(rk["loc0"]) + Vector((dist(t), 0, 0))
    AD.hide_tree(rk, dist(t) > far); AD.flames(rk, t0 <= t and dist(t) < far, t)
    bpy.context.view_layer.update()
    Mw = rk.parent.matrix_world @ rk.matrix_parent_inverse
    AD.smoke_path(k, lambda tau: Mw @ (Vector(rk["loc0"]) + Vector((dist(tau) - L * 0.55, 0, 0))), t, t0, dt=dt, grow=grow, r0=r0)
    return t >= t0

def gun40(name, x, z, M, par, s=1.0):
    """단열 40mm 함포(방패형 포탑, 단순화)"""
    g = empty(name, (x, 0, z), par)
    cyl(f"{name}_b", (x, 0, z + 0.03 * s), 0.09 * s, 0.06 * s, M["NAVY"], "Z", g, verts=14)
    box(f"{name}_h", (x, 0, z + 0.1 * s), (0.2 * s, 0.16 * s, 0.1 * s), M["NAVY"], g, bevel=0.02 * s)
    cyl(f"{name}_br", (x + 0.25 * s, 0, z + 0.12 * s), 0.012 * s, 0.32 * s, M["DK"], "X", g, verts=8)
    return g

def vulcan(name, x, z, M, par, s=1.0):
    """20mm 발칸(개방형 포가, 단순화)"""
    g = empty(name, (x, 0, z), par)
    cyl(f"{name}_b", (x, 0, z + 0.04 * s), 0.05 * s, 0.08 * s, M["NAVY"], "Z", g, verts=12)
    box(f"{name}_c", (x, 0, z + 0.1 * s), (0.12 * s, 0.1 * s, 0.06 * s), M["NAVY_L"], g, bevel=0.01 * s)
    cyl(f"{name}_br", (x + 0.13 * s, 0, z + 0.1 * s), 0.02 * s, 0.18 * s, M["DK"], "X", g, verts=8)
    return g

def mast(name, x, z, h, M, par, rad_w=0.22):
    box(f"{name}_l", (x, 0, z + h / 2), (0.06, 0.08, h), M["NAVY_L"], par, bevel=0)
    box(f"{name}_y", (x, 0, z + h * 0.7), (0.03, 0.34, 0.02), M["NAVY_L"], par, bevel=0)
    r = empty(f"{name}_rad", (x, 0, z + h + 0.03), par)
    box(f"{name}_ra", (x, 0, z + h + 0.03), (0.03, rad_w, 0.04), M["DK"], r, bevel=0)
    return r

# ================= 참수리 고속정 (PKM, 약 33m, 외형 단순화) =================
def build_pkm(speed=4.0, wake=True):
    M = _M(); N = M["NAVY"]
    root = empty("pkm", (0, 0, 0)); L, B = 3.3, 0.68
    zd = hull("hull", L, B, 0.24, 0.16, {**M, "HULL": N}, root, sheer=0.08, bow_len=0.36, flare=0.95)
    # 함교·상부 구조
    box("sup", (-0.05, 0, zd(-0.05) + 0.14), (1.2, 0.5, 0.28), N, root, bevel=0.03)
    box("brg", (0.25, 0, zd(0.25) + 0.36), (0.55, 0.44, 0.2), N, root, bevel=0.03)
    box("brg_f", (0.56, 0, zd(0.5) + 0.34), (0.12, 0.42, 0.18), N, root, rot=(0, R(-28), 0), bevel=0.02)
    box("win", (0.58, 0, zd(0.5) + 0.38), (0.06, 0.4, 0.05), M["GLASS"], root, rot=(0, R(-28), 0), bevel=0)
    for s in (-1, 1): box(f"swin{s}", (0.28, s * 0.222, zd(0.25) + 0.4), (0.4, 0.005, 0.05), M["GLASS"], root, bevel=0)
    rad = mast("mast", 0.1, zd(0.1) + 0.46, 0.38, M, root)
    box("dome", (0.32, 0, zd(0.25) + 0.5), (0.12, 0.12, 0.08), M["WHITE"], root, bevel=0.03)
    # 함수 40mm, 함미 20mm 발칸
    g40 = gun40("g40", 1.0, zd(1.0), M, root)
    v20 = vulcan("v20", -1.25, zd(-1.25), M, root)
    for s in (-1, 1): cyl(f"raft{s}", (-0.6, s * 0.26, zd(-0.6) + 0.33), 0.045, 0.14, M["WHITE"], "X", root, verts=10)
    box("ens", (-1.62, 0, zd(-1.62) + 0.06), (0.04, 0.3, 0.05), M["DK"], root, bevel=0)
    k = dict(root=root, gun=g40, v20=v20, radar=rad, bridge=bpy.data.objects["brg"], bow_pt=empty("bow_pt", (1.6, 0, 0.12), root))
    sea(k, -L / 2, L / 2, B, speed, wake)
    # 고속 항주 물보라: 선수 양옆 판 + 선미 물기둥
    for s in (-1, 1):
        spray(k, f"bspray{s}", [(0.2, s * 0.36, 0.02), (1.05, s * 0.3, 0.02), (0.75, s * 0.75, 0.32), (-0.1, s * 0.95, 0.22)][::s], root)
    spray(k, "rooster", [(-1.65, -0.2, 0.05), (-1.65, 0.2, 0.05), (-3.2, 0.35, 0.35), (-3.2, -0.35, 0.35)], root)
    return k

def pkm_cruise(k, t):
    bob(k, t, roll=1.5, pitch=0.8, heave=0.012)
    k["root"].rotation_euler[1] = -R(3.5) + R(0.8) * math.sin(t * 2.3)  # 활주: 선수 들림
    k["radar"].rotation_euler[2] = t * 4.0
    return {}

def pkm_hook(k, t):
    r = pkm_cruise(k, t); k["gun"].rotation_euler[2] = R(28) * ease((t - 0.8) / 1.6); return r

# ================= 윤영하급 유도탄고속함 (PKG, 약 63m, 외형 단순화) =================
def build_pkg(speed=2.6, wake=True, fire=False):
    M = _M(); N = M["NAVY"]
    root = empty("pkg", (0, 0, 0)); L, B = 6.3, 0.9
    zd = hull("hull", L, B, 0.34, 0.27, {**M, "HULL": N}, root, sheer=0.14, bow_len=0.32, flare=0.9)
    # 76mm 스텔스 포탑(함수)
    gz = zd(2.0); gun = empty("gun", (2.0, 0, gz), root)
    cyl("g76_b", (2.0, 0, gz + 0.03), 0.17, 0.06, N, "Z", gun, verts=16)
    box("g76_h", (2.0, 0, gz + 0.13), (0.4, 0.3, 0.16), N, gun, bevel=0.05)
    box("g76_f", (2.2, 0, gz + 0.12), (0.12, 0.28, 0.13), N, gun, rot=(0, R(35), 0), bevel=0.02)
    cyl("g76_br", (2.52, 0, gz + 0.15), 0.017, 0.55, M["DK"], "X", gun, verts=10)
    # 상부 구조(경사면 스텔스형)
    box("sup1", (0.45, 0, zd(0.45) + 0.2), (2.0, 0.74, 0.4), N, root, bevel=0.04)
    box("brg", (0.95, 0, zd(0.95) + 0.5), (0.85, 0.66, 0.28), N, root, bevel=0.03)
    box("brg_f", (1.42, 0, zd(1.4) + 0.46), (0.18, 0.64, 0.3), N, root, rot=(0, R(-30), 0), bevel=0.02)
    box("win", (1.45, 0, zd(1.4) + 0.53), (0.07, 0.6, 0.06), M["GLASS"], root, rot=(0, R(-30), 0), bevel=0)
    rad = mast("mast", 0.65, zd(0.65) + 0.64, 0.55, M, root, rad_w=0.3)
    box("mastb", (0.65, 0, zd(0.65) + 0.7), (0.3, 0.3, 0.14), M["NAVY_L"], root, bevel=0.03)
    box("stack", (-0.35, 0, zd(-0.35) + 0.48), (0.45, 0.4, 0.22), N, root, bevel=0.04)
    # 해성 경사 발사대 2기(좌우, 2발씩) — 함미 쪽에서 앞·바깥을 향함
    cans = []
    for s in (-1, 1):
        x0, y0, z0 = -1.25, s * 0.2, zd(-1.25) + 0.12
        box(f"lb{s}", (x0, y0, z0 - 0.06), (0.4, 0.26, 0.06), M["NAVY_L"], root, bevel=0.01)
        for j in range(2):
            e = empty(f"can{s}{j}", (x0 - 0.3, y0, z0 + 0.06 + j * 0.1), root)
            box(f"canb{s}{j}", (x0, y0, z0 + 0.06 + j * 0.1), (0.68, 0.1, 0.095), N, e, bevel=0.01)
            box(f"cap{s}{j}", (x0 + 0.345, y0, z0 + 0.06 + j * 0.1), (0.01, 0.085, 0.08), M["NAVY_L"], e, bevel=0)
            e.rotation_euler = (0, R(-14), R(s * 30)); cans.append(e)
    # 함미 40mm 쌍열
    az = zd(-2.4); g2 = empty("g40", (-2.4, 0, az), root)
    cyl("g40_b", (-2.4, 0, az + 0.04), 0.13, 0.08, N, "Z", g2, verts=14)
    box("g40_h", (-2.4, 0, az + 0.15), (0.3, 0.24, 0.16), N, g2, bevel=0.04)
    for s in (-1, 1): cyl(f"g40_br{s}", (-2.72, s * 0.05, az + 0.18), 0.012, 0.36, M["DK"], "X", g2, verts=8)
    k = dict(root=root, gun=gun, g40=g2, radar=rad, bridge=bpy.data.objects["brg"], cans=cans)
    if fire:  # 오른쪽 위 발사관에서 해성 1발
        c = cans[3]; bpy.context.view_layer.update(); p = c.matrix_world.translation
        rot = tuple(c.rotation_euler); c.rotation_euler = (0, 0, 0); bpy.context.view_layer.update()
        ms = AD.mini_msl("msl", p.x + 0.3, p.y, p.z + 0.0, 0.55, 0.018, c, M, body="WH", fl=0.35)
        c.rotation_euler = rot; k["msl"] = ms; ms["loc0"] = tuple(ms.location); k["cap"] = bpy.data.objects["cap11"]
        AIR.smoke(k, 60, M, 0.06)
    return sea(k, -L / 2, L / 2, B, speed, wake)

def pkg_cruise(k, t):
    bob(k, t, roll=1.0, pitch=0.5, heave=0.012); k["radar"].rotation_euler[2] = t * 3.0
    k["root"].rotation_euler[1] -= R(1.2); return {}

def pkg_hook(k, t):
    r = pkg_cruise(k, t); k["gun"].rotation_euler[2] = R(-30) * ease((t - 0.7) / 1.8); return r

PKG_IGN = 1.0
def pkg_fire(k, t):
    bob(k, t, roll=0.6, pitch=0.3, heave=0.008); k["radar"].rotation_euler[2] = t * 3.0
    k["cap"].hide_render = t >= PKG_IGN
    ign = tube_launch(k, "msl", t, PKG_IGN, acc=9.0, v0=2.0, far=40, r0=0.8, grow=1.5)
    return {"ign": ign, "msl": k["msl"]}

# ================= 해성 함대함 미사일 (1단위=1m, 외형 단순화) =================
def haesung(name, M, par=None, x=0.0, z=0.0, booster=False):
    """+X를 향한 해성: 원통 동체·오자이브 머리·배 아래 공기흡입구·중간 날개 4·꼬리날개 4 (단순화)"""
    e = empty(name, (x, 0, z), par); r, L = 0.17, 5.0
    B = M["WH"]
    cyl(f"{name}_b", (x, 0, z), r, L * 0.78, B, "X", e, verts=20)
    cyl(f"{name}_n", (x + L * 0.47, 0, z), r, L * 0.16, M["GL"], "X", e, verts=20, r2=0.02)
    box(f"{name}_in", (x - 0.4, 0, z - r - 0.06), (1.2, 0.2, 0.14), B, e, bevel=0.03)
    box(f"{name}_inm", (x + 0.21, 0, z - r - 0.06), (0.02, 0.16, 0.1), M["DK"], e, bevel=0)
    for i in range(4):
        a = R(45) + i * math.pi / 2; ca, sa = math.cos(a), math.sin(a)
        box(f"{name}_w{i}", (x + 0.2, ca * (r + 0.18), z + sa * (r + 0.18)), (0.45, 0.04 + abs(ca) * 0.32, 0.04 + abs(sa) * 0.32), B, e, bevel=0.01)
        box(f"{name}_t{i}", (x - L * 0.36, ca * (r + 0.16), z + sa * (r + 0.16)), (0.32, 0.03 + abs(ca) * 0.3, 0.03 + abs(sa) * 0.3), B, e, bevel=0.01)
    cyl(f"{name}_noz", (x - L * 0.4, 0, z), 0.11, 0.12, M["DK"], "X", e, verts=14)
    box(f"{name}_band", (x + 1.2, 0, z), (0.04, 2 * r + 0.01, 2 * r + 0.01), M["RED"], e, bevel=0)
    e["L"] = L
    if booster:  # 발사용 부스터(꼬리 뒤) + 불꽃
        cyl(f"{name}_bst", (x - L * 0.5 - 0.4, 0, z), 0.19, 0.8, M["GL"], "X", e, verts=16)
        f1 = cyl(f"{name}_fl", (x - L * 0.5 - 0.8 - 1.2, 0, z), 0.04, 2.4, M["FL1"], "X", e, verts=12, r2=0.26)
        f2 = cyl(f"{name}_fc", (x - L * 0.5 - 0.8 - 0.7, 0, z), 0.03, 1.4, M["FL2"], "X", e, verts=12, r2=0.17)
        for f in (f1, f2): f.hide_render = True
        e["fl"] = [f1.name, f2.name]
    return e

def build_hs_skim(speed=14.0):
    M = _M(); k = dict(root=empty("root", (0, 0, 0)))
    m = haesung("hs", M, None, 0, 2.2); k["msl"] = m; k["nose"] = bpy.data.objects["hs_n"]
    k["root"] = m
    sea(k, -2.5, 2.5, 0.35, speed, False)
    # 꼬리 열기 흔적(옅은 아지랑이) 대신 가는 연기 조금
    AIR.smoke(k, 24, M, 0.07)
    return k

def hs_skim(k, t):
    m = k["msl"]; m.location.z = 2.2 + 0.06 * math.sin(t * 5.0); m.rotation_euler = (R(0.6) * math.sin(t * 7), R(0.5) * math.sin(t * 3), 0)
    for i, s in enumerate(k["smoke"]):  # 미사일 뒤로 흩어지는 배기
        d = (t * 6 + i * 0.6) % 14.0; s.location = (-2.6 - d, 0.02 * math.sin(i), 2.2 + 0.05 * math.sin(i * 1.3)); g = 0.6 + d * 0.18; s.scale = (g, g, g)
    return {}

def build_hs_launch():
    """발사대 근접: 갑판 일부 + 경사 발사관 2개, 위쪽 관에서 부스터 점화 발사"""
    M = _M(); N = M["NAVY"]; k = {}
    root = empty("deck", (0, 0, 0)); k["root"] = root
    box("deck", (0, 0, -0.1), (16, 8, 0.2), M["DECK"], root, bevel=0)
    box("rail", (0, -3.9, 0.45), (16, 0.06, 0.06), M["NAVY_L"], root, bevel=0)
    for i in range(9): box(f"post{i}", (-7 + i * 1.75, -3.9, 0.22), (0.05, 0.05, 0.45), M["NAVY_L"], root, bevel=0)
    box("lbase", (0, 0, 0.35), (4.2, 2.6, 0.7), M["NAVY_L"], root, bevel=0.06)
    piv = empty("lpiv", (-2.6, 0, 0.9), root)
    for j in range(2):
        zc = 1.25 + j * 1.0
        box(f"can{j}", (0.6, 0, zc), (6.6, 1.0, 0.9), N, piv, bevel=0.06)
        for xx in (-1.8, 0.6, 3.0): box(f"ring{j}{xx}", (xx, 0, zc), (0.12, 1.06, 0.96), M["NAVY_L"], piv, bevel=0.02)
        box(f"cap{j}", (3.93, 0, zc), (0.06, 0.82, 0.74), mat((0.6, 0.6, 0.58), 0.7), piv, bevel=0)
    m = haesung("hs", M, piv, 0.75, 2.25, booster=True); m["L"] = 6.0
    piv.rotation_euler = (0, R(-16), 0)
    m["loc0"] = tuple(m.location); k["msl"] = m; k["cap"] = bpy.data.objects["cap1"]; k["front"] = bpy.data.objects["cap0"]
    AIR.smoke(k, 70, M, 0.32)
    bpy.ops.object.light_add(type="POINT", location=(-4.5, 0, 3.0)); fl = bpy.context.object; fl.data.energy = 0; fl.data.color = (1, 0.6, 0.3)
    fl.data.shadow_soft_size = 1.0; k["fl_light"] = fl
    return k

HS_IGN = 0.9
def hs_launch(k, t):
    k["cap"].hide_render = t >= HS_IGN
    ign = tube_launch(k, "msl", t, HS_IGN, acc=34.0, v0=6.0, far=260, dt=0.022, r0=0.8, grow=1.4)
    k["fl_light"].data.energy = (3000 + 800 * math.sin(t * 40)) * max(0.0, 1 - (t - HS_IGN) / 1.6) if ign else 0
    return {"ign": ign, "msl": k["msl"]}

# ================= 경어뢰 (1단위=1m, 일반형 단순화) =================
def build_torp(run_mode=False):
    sc = bpy.context.scene; sc.render.film_transparent = False  # 물속은 배경색까지 그림
    M = _M(); T = M["TORP"]; k = {}
    e = empty("torp", (0, 0, 0)); r, L = 0.17, 2.8
    cyl("t_body", (0.05, 0, 0), r, L * 0.72, T, "X", e, verts=24)
    sph("t_nose", (0, 0, 0), r, (1.25, 1, 1), M["GL"], None).parent = e
    bpy.data.objects["t_nose"].location = (L * 0.41, 0, 0)
    cyl("t_tail", (-L * 0.42, 0, 0), r, 0.42, T, "X", e, verts=24, r2=0.08)
    bpy.data.objects["t_tail"].rotation_euler[1] = -math.pi / 2
    box("t_band", (0.6, 0, 0), (0.05, 2 * r + 0.006, 2 * r + 0.006), M["ORG"], e, bevel=0)
    box("t_band2", (-0.3, 0, 0), (0.03, 2 * r + 0.006, 2 * r + 0.006), M["DK"], e, bevel=0)
    for i in range(4):
        a = i * math.pi / 2; ca, sa = math.cos(a), math.sin(a)
        box(f"t_fin{i}", (-1.48, ca * 0.13, sa * 0.13), (0.22, 0.02 + abs(ca) * 0.16, 0.02 + abs(sa) * 0.16), T, e, bevel=0.005)
    duct = cyl("t_duct", (-1.62, 0, 0), 0.12, 0.14, T, "X", e, verts=20)
    prop = empty("prop", (-1.66, 0, 0), e)
    for i in range(5):
        a = i * 2 * math.pi / 5; box(f"t_bl{i}", (-1.66, math.cos(a) * 0.06, math.sin(a) * 0.06), (0.02, 0.025, 0.1), M["STEEL"], prop, rot=(a, R(25), 0), bevel=0)
    k.update(root=e, torp=e, prop=prop, nose=bpy.data.objects["t_nose"], tail=empty("tail", (-1.75, 0, 0), e))
    # 해저(모래)·물속 안개
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, -3.2)); bed = bpy.context.object
    bm = A.dirt_mat((0.16, 0.17, 0.12), (0.09, 0.11, 0.08)); bed.data.materials.append(bm); k["bed"] = bed
    for i in range(14):  # 바위
        x = -30 + i * 4.6 + (i * 7 % 3); y = (i * 5 % 7) - 3 + (4 if i % 2 else -4)
        sph(f"rock{i}", (0, 0, 0), 0.5 + (i % 3) * 0.3, (1.4, 1, 0.6), mat((0.08, 0.09, 0.08), 0.9), bed).location = (x, y, -3.2)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 2)); v = bpy.context.object; v.scale = (120, 120, 14)
    vm = bpy.data.materials.new("fog"); vm.use_nodes = True; nt = vm.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"])
    pv = nt.nodes.new("ShaderNodeVolumePrincipled"); pv.inputs["Color"].default_value = (0.1, 0.45, 0.5, 1); pv.inputs["Density"].default_value = 0.045
    nt.links.new(pv.outputs["Volume"], nt.nodes["Material Output"].inputs["Volume"]); v.data.materials.append(vm)
    k["bub"] = [sph(f"bub{i}", (0, 0, 0), 0.03, (1, 1, 1), M["BUB"], None) for i in range(40)]
    return k

def torp_anim(spd):
    def f(k, t):
        k["prop"].rotation_euler[0] = t * 30; k["torp"].rotation_euler[0] = R(1.5) * math.sin(t * 2)
        k["torp"].location.z = 0.04 * math.sin(t * 1.7)
        k["bed"].location.x = -spd * t  # 해저가 뒤로 흐름 = 전진
        for i, b in enumerate(k["bub"]):  # 추진기 뒤 기포 줄기
            d = (t * 4.0 + i * 0.25) % 10.0
            b.location = (-1.75 - d, 0.06 * math.sin(i * 2.3) * (1 + d * 0.4), 0.06 * math.cos(i * 1.7) * (1 + d * 0.4) + d * 0.05)
            g = 0.6 + 0.12 * (i % 4) + d * 0.08; b.scale = (g, g, g)
        return {}
    return f

# ================= KAAV 상륙돌격장갑차 (1단위=1m, 외형 단순화) =================
def build_kaav(beach=False, speed=0.6):
    M = _M(); C = camo("camo_k", cols=((0.05, 0.075, 0.03), (0.07, 0.055, 0.03), (0.018, 0.018, 0.016)), scale=0.35); k = {}
    root = empty("kaav", (0, 0, 0)); L, W, Hh = 8.0, 3.2, 3.0
    box("hull", (-0.3, 0, 1.75), (6.6, W, 2.5), C, root, bevel=0.12)
    box("bow", (3.25, 0, 1.3), (1.9, W, 1.4), C, root, rot=(0, R(-38), 0), bevel=0.1)
    box("bowl", (3.3, 0, 2.35), (1.4, W - 0.05, 0.9), C, root, bevel=0.1)
    box("plow", (3.85, 0, 1.6), (0.12, W - 0.3, 0.9), C, root, rot=(0, R(-30), 0), bevel=0.04)
    box("top", (-0.6, 0, 3.02), (5.2, W - 0.3, 0.06), C, root, bevel=0.02)
    # 궤도(측면, 대부분 흘수선 아래)
    for s in (-1, 1):
        box(f"trk{s}", (0.0, s * (W / 2 - 0.25), 0.55), (7.0, 0.55, 1.1), M["DK"], root, bevel=0.2)
        for i in range(6): cyl(f"rw{s}{i}", (-2.6 + i * 1.05, s * (W / 2 + 0.03), 0.5), 0.33, 0.08, M["DK"], "Y", root, verts=14)
        box(f"skirt{s}", (0.2, s * (W / 2 + 0.02), 1.3), (6.8, 0.06, 0.5), C, root, bevel=0.02)
        box(f"hl{s}", (3.7, s * 1.25, 2.3), (0.06, 0.24, 0.16), M["LAMP"], root, bevel=0)
        cyl(f"jet{s}", (-3.65, s * 0.95, 1.0), 0.33, 0.25, M["DK"], "X", root, verts=16)  # 워터젯 덮개
    # 포탑(앞 오른쪽): 40mm 유탄기관총 + 12.7mm
    tur = empty("tur", (2.0, -0.85, 3.05), root)
    cyl("tur_b", (2.0, -0.85, 3.25), 0.62, 0.42, C, "Z", tur, verts=10)
    box("tur_f", (2.55, -0.85, 3.3), (0.3, 0.9, 0.3), C, tur, bevel=0.04)
    cyl("g40", (3.25, -0.7, 3.32), 0.07, 1.1, M["DK"], "X", tur, verts=10)
    cyl("g12", (3.2, -1.02, 3.32), 0.04, 1.1, M["DK"], "X", tur, verts=8)
    for i, (x, y) in enumerate(((0.6, 0.9), (-0.6, 0.9), (-1.8, 0.5))): cyl(f"hatch{i}", (x, y, 3.1), 0.35, 0.08, C, "Z", root, verts=12)
    box("ramp", (-3.62, 0, 1.6), (0.12, W - 0.2, 2.6), C, root, bevel=0.05)
    k.update(root=root, tur=tur, muzzle=empty("mz", (3.8, -0.7, 3.32), tur), bow_pt=empty("bowp", (4.0, 0, 2.0), root))
    sea(k, -3.7, 4.0, W, speed, wake=not beach)
    if beach:
        # 모래 해변: 물 아래에서 올라오는 경사(x=4부터)
        vs = [(4, -60, -2.4), (16, -60, 0.9), (16, 60, 0.9), (4, 60, -2.4), (60, -60, 1.4), (60, 60, 1.4)]
        mesh("beach", vs, [(0, 1, 2, 3), (1, 4, 5, 2)], A.dirt_mat((0.55, 0.49, 0.34), (0.45, 0.40, 0.28)))
        for i in range(3):  # 파도 거품 줄
            spray(k, f"surf{i}", [(12.2 + i * 0.9, -60, 0.02), (13.0 + i * 0.9, -60, 0.03), (13.0 + i * 0.9, 60, 0.03), (12.2 + i * 0.9, 60, 0.02)])
    else:
        for s in (-1, 1): spray(k, f"bw{s}", [(4.4, s * 0.5, 0.05), (4.3, s * 1.6, 0.05), (2.0, s * 2.6, 0.35), (2.8, s * 1.7, 0.4)][::s])
    return k

KZ = -1.35  # 물에 뜬 높이(차체 대부분이 잠김)
def kaav_float(k, t):
    bob(k, t, roll=1.6, pitch=1.0, heave=0.06, z0=KZ)
    k["tur"].rotation_euler[2] = R(-25) * ease((t - 0.8) / 1.6)
    return {}

def beach_h(x): return max(-9.0, min(0.9, -2.4 + (x - 4.0) * 3.3 / 12.0))
def kaav_x(t): return -6.0 + 3.3 * t + 0.55 * t * t
def kaav_land(k, t):
    """앞바다 → 모래 경사 → 해변: 바닥(궤도 밑)이 땅에 닿으면 땅 높이를 따라 올라감"""
    r = k["root"]; x = kaav_x(t); r.location.x = x
    zf, zb = beach_h(x + 3.0), beach_h(x - 3.0)
    if max(zf, zb) > KZ:  # 궤도가 모래에 닿음: 앞·뒤 접지점으로 높이·자세
        zf, zb = max(zf, KZ), max(zb, KZ)
        r.location.z = (zf + zb) / 2; r.rotation_euler = (0, -math.atan2(zf - zb, 6.0), 0)
    else: bob(k, t, roll=1.2, pitch=0.8, heave=0.05, z0=KZ)
    return {"wet": r.location.z < KZ + 0.3}

# ================= 양양급 소해함 (약 60m, 외형 단순화) =================
def build_mcm(speed=0.6, wake=True):
    M = _M(); N = M["NAVY"]
    root = empty("mcm", (0, 0, 0)); L, B = 6.0, 1.05
    zd = hull("hull", L, B, 0.44, 0.3, {**M, "HULL": N}, root, sheer=0.12, bow_len=0.3, flare=0.95)
    v20 = vulcan("v20", 2.15, zd(2.15), M, root, s=1.5)
    box("sup1", (0.75, 0, zd(0.75) + 0.24), (2.2, 0.92, 0.48), N, root, bevel=0.04)
    box("brg", (1.15, 0, zd(1.15) + 0.6), (1.0, 0.86, 0.26), N, root, bevel=0.03)
    box("win", (1.66, 0, zd(1.6) + 0.62), (0.02, 0.8, 0.07), M["GLASS"], root, bevel=0)
    rad = mast("mast", 0.7, zd(0.7) + 0.74, 0.65, M, root, rad_w=0.32)
    box("stack", (-0.1, 0, zd(-0.1) + 0.6), (0.45, 0.4, 0.3), N, root, bevel=0.04)
    # 함미 작업 갑판: 크레인 + 기뢰처리 무인잠수정(주황)
    sz = zd(-2.2)
    cpiv = empty("crane", (-1.6, 0.25, sz + 0.25), root)
    cyl("cr_post", (-1.6, 0.25, sz + 0.15), 0.06, 0.3, M["YEL"], "Z", cpiv, verts=10)
    arm = box("cr_arm", (-2.25, 0.25, sz + 0.42), (1.35, 0.07, 0.07), M["YEL"], cpiv, rot=(0, R(-14), 0), bevel=0.01)
    tip = empty("cr_tip", (-2.9, 0.25, sz + 0.58), cpiv)
    rov = empty("rov", (-2.3, 0.0, sz + 0.1), root)
    box("rov_b", (-2.3, 0.0, sz + 0.1), (0.34, 0.18, 0.14), M["ORG"], rov, bevel=0.02)
    for s in (-1, 1): cyl(f"rov_t{s}", (-2.47, s * 0.08, sz + 0.1), 0.03, 0.06, M["DK"], "X", rov, verts=10)
    cable = cyl("cable", (0, 0, 0), 0.006, 1.0, M["DK"], "Z", None, verts=6)
    for s in (-1, 1): box(f"reel{s}", (-2.6, s * 0.35, sz + 0.08), (0.2, 0.16, 0.16), M["NAVY_L"], root, bevel=0.02)
    k = dict(root=root, radar=rad, crane=cpiv, tip=tip, rov=rov, rov0=tuple(rov.location), cable=cable, bridge=bpy.data.objects["brg"], sz=sz)
    return sea(k, -L / 2, L / 2, B, speed, wake)

def mcm_cruise(k, t):
    bob(k, t, roll=1.4, pitch=0.6, heave=0.015); k["radar"].rotation_euler[2] = t * 3.0
    k["cable"].hide_render = True; return {}

def mcm_rov(k, t):
    """크레인이 바깥으로 돌아 무인잠수정을 들어 물에 내림"""
    bob(k, t, roll=0.7, pitch=0.3, heave=0.008); k["radar"].rotation_euler[2] = t * 3.0
    k["crane"].rotation_euler[2] = R(80) * ease((t - 0.2) / 1.2)
    bpy.context.view_layer.update(); tp = k["tip"].matrix_world.translation.copy()
    lift = ease(t / 0.6) * 0.45; down = 1.25 * ease((t - 1.5) / 1.8)
    if t < 1.4:  # 들어 올려 크레인과 함께 돎
        u = ease((t - 0.2) / 1.2); p0 = Vector(k["rov0"]) + Vector((0, 0, lift))
        tgt = Vector((tp.x, tp.y, tp.z - 0.35)); pos = p0.lerp(tgt, u)
    else: pos = Vector((tp.x, tp.y, tp.z - 0.35 - down))
    rov = k["rov"]; rov.matrix_world.translation = pos
    c = k["cable"]; top = tp; ln = max(0.01, top.z - pos.z - 0.07)
    c.location = (top.x, top.y, top.z - ln / 2); c.scale = (1, 1, ln); c.hide_render = False
    return {"rov": rov, "wet": pos.z < 0.05}

# ---------------- 샷 ----------------
def track_x(xf, off, tgt_off, lens):
    def f(t):
        x = xf(t); return (x + off[0], off[1], off[2]), (x + tgt_off[0], tgt_off[1], tgt_off[2]), lens
    return f

SHOTS = {
    # 참수리 고속정: 선회(함포 선회) / 고속 항주(낮은 측면, 물보라)
    "pkm_hook": lambda out: run("pkm_hook", out, 3.4, build_pkm, orbit((0.2, 0, 0.35), 3.8, 0.95, -25, -68, 3.4, 30), sea_anim(pkm_hook), "dawn", gnd=None,
                                keys=("bridge", "gun")),
    "pkm_run": lambda out: run("pkm_run", out, 3.0, lambda: build_pkm(speed=7.0), lambda t: (lerp((3.4, -3.3, 0.45), (2.6, -3.6, 0.4), ease(t / 3)), (0.0, 0, 0.3), 26),
                               sea_anim(pkm_cruise), "sea", gnd=None, keys=("bridge", "bow_pt")),
    # 윤영하급: 선회 / 해성 발사(경사 발사관)
    "pkg_hook": lambda out: run("pkg_hook", out, 3.4, build_pkg, orbit((0.3, 0, 0.6), 7.0, 1.6, -22, -62, 3.4, 30), sea_anim(pkg_hook), "dawn", gnd=None,
                                keys=("bridge", "gun")),
    "pkg_fire": lambda out: run("pkg_fire", out, 3.4, lambda: build_pkg(speed=1.6, fire=True),
                                lambda t: (lerp((-4.6, -5.0, 1.6), (-4.4, -5.4, 1.9), ease(t / 3.4)), lerp((-0.6, 0, 0.7), (1.2, -1.4, 1.5), ease((t - PKG_IGN) / 2.0)), 28),
                                sea_anim(pkg_fire), "dusk", gnd=None, keys=("bridge",)),
    # 해성: 발사관에서 부스터 점화 발사(첫 장면) / 해면 저공 비행
    "haesung_hook": lambda out: run("haesung_hook", out, 3.0, build_hs_launch,
                                    lambda t: (lerp((-1.0, -11.5, 2.2), (-0.5, -12.5, 2.6), ease(t / 3)), lerp((1.0, 0, 2.8), (9.0, 0, 6.0), ease((t - HS_IGN) / 1.6)), 24),
                                    hs_launch, "dusk", gnd=None, keys=("front",)),
    "haesung_skim": lambda out: run("haesung_skim", out, 3.4, build_hs_skim, lambda t: (lerp((5.0, -6.5, 2.1), (2.5, -7.5, 1.7), ease(t / 3.4)), (-0.3, 0, 2.0), 26),
                                    sea_anim(hs_skim), "sea", gnd=None, keys=("nose",)),
    # 경어뢰: 선회(물속) / 해저 위 주행(기포 줄기)
    "torp_hook": lambda out: run("torp_hook", out, 3.4, build_torp, orbit((0.0, 0, 0.0), 4.6, 0.9, -30, -80, 3.4, 30), torp_anim(3.0), "under", gnd=None,
                                 keys=("nose", "tail")),
    "torp_run": lambda out: run("torp_run", out, 3.4, build_torp, lambda t: (lerp((2.6, -3.2, -0.3), (-0.5, -3.6, -0.2), ease(t / 3.4)), lerp((1.0, 0, 0), (-0.8, 0, 0), ease(t / 3.4)), 24),
                                torp_anim(6.0), "under", gnd=None, keys=("nose", "tail")),
    # KAAV: 물 위 선회 / 물 위 → 해안 상륙
    "kaav_hook": lambda out: run("kaav_hook", out, 3.4, build_kaav, orbit((0.5, 0, 0.6), 11.5, 1.8, -25, -65, 3.4, 30), sea_anim(kaav_float), "sea", gnd=None,
                                 keys=("tur", "muzzle")),
    "kaav_land": lambda out: run("kaav_land", out, 3.4, lambda: build_kaav(True, speed=0.0), track_x(kaav_x, (2.5, -15.0, 2.0), (1.5, 0, 0.4), 28),
                                 sea_anim(kaav_land), "day", gnd=None, keys=("tur", "bow_pt")),
    # 양양급 소해함: 선회 / 크레인으로 기뢰처리 무인잠수정 내림
    "mcm_hook": lambda out: run("mcm_hook", out, 3.4, build_mcm, orbit((0.2, 0, 0.7), 6.9, 1.6, -25, -65, 3.4, 30), sea_anim(mcm_cruise), "dawn", gnd=None,
                                keys=("bridge",)),
    "mcm_rov": lambda out: run("mcm_rov", out, 3.4, lambda: build_mcm(speed=0.0, wake=False), lambda t: (lerp((-6.2, -3.6, 1.6), (-5.8, -3.9, 1.3), ease(t / 3.4)), (-2.6, -0.4, 0.3), 30),
                               sea_anim(mcm_rov), "sea", gnd=None, keys=("bridge",)),
}
