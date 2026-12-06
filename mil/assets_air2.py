"""묶음 E — 항공 2 (F-15K, KF-16, 피스아이 E-737, P-8 포세이돈, C-130, KT-1 웅비)
assets_air(loft·slab·burner·flicker·gear_leg·flight·track·build_runway) + assets_ground(run·orbit) + assets_sea(mesh·sph·sea·sea_anim) 재사용.
축척 1단위 = 1m, x = 기수 방향, z = 위. 비행 샷은 배경 투명(하늘은 2D에서), 이륙은 활주로, P-8은 바다.
모든 형상은 공개 사진 수준의 단순화 (국가 표식·기번 없음). 특징만 공개 자료 기준:
F-15K 쌍발·쌍수직꼬리·복좌·동체 옆 컨포멀 연료탱크 / KF-16 단발·동체 아래 공기흡입구·단일 꼬리 /
피스아이·P-8 같은 737 계열 쌍발 동체(피스아이는 등 위 판형 MESA 레이더, P-8은 끝이 뒤로 젖힌 날개끝) /
C-130 고익·터보프롭 4발·뒤 램프 / KT-1 저익·단발 터보프롭·탠덤 복좌"""
import math, bpy
import assets_bpy as A
from assets_bpy import box, cyl, empty, mat, lerp, ease
from assets_ground import run, orbit
from assets_sea import mesh, sph, sea, sea_anim
from assets_air import _m, loft, slab, burner, flicker, gear_leg, flight, track, point_light, build_runway

R = math.radians
from assets_bpy import LIGHTS
# 선회(hook) 샷 조명: 낮은 해지만 노을색 없이 중성광 → 다른 샷과 같은 공군 회색으로 보이게
LIGHTS.setdefault("air_hook", dict(sun_el=22, sun_az=120, sun_col=(1.0, 0.97, 0.94), sun_str=1.9, sky=0.45, rim_col=(0.85, 0.92, 1.0), rim=650))

def ghost(rgb, a):
    m = bpy.data.materials.new(f"ghost{rgb}{a}"); m.diffuse_color = (*rgb, a); b = A._bsdf(m)
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Alpha"].default_value = a; b.inputs["Roughness"].default_value = 0.8
    return m

def prop(name, x, y, z, r, nb, M, par, k):
    """프로펠러: 허브(x축 회전) + 날개 nb개 + 반투명 회전 원판"""
    hub = empty(name, (x, y, z), par)
    cyl(name + "sp", (x + 0.25, y, z), r * 0.16, 0.6, M["DK"], "X", hub, verts=16, r2=0.03)
    for i in range(nb):
        a = 2 * math.pi * i / nb
        box(f"{name}b{i}", (x, y + math.cos(a) * r * 0.55, z + math.sin(a) * r * 0.55), (0.06, max(0.16, r * 0.09), r * 0.9), M["DK"], hub,
            rot=(a - math.pi / 2, 0, 0), bevel=0)
    cyl(name + "disc", (x - 0.02, y, z), r, 0.02, ghost((0.15, 0.15, 0.15), 0.22), "X", par, verts=32)
    k.setdefault("props", []).append(hub)

def spin(k, t, w=8.3):
    for i, h in enumerate(k.get("props", ())): h.rotation_euler[0] = t * w + i * 0.7

def loft_cut(name, secs, m, par, cut, n=24, p=2.0):
    """loft와 같지만 cut(x, 각도사인)이 참인 꼭짓점만으로 된 면을 뺀다 (C-130 램프 구멍)"""
    vs, fs, fl = [], [], []
    for s in secs:
        x, w, h, zc = s[:4]
        for i in range(n):
            a = 2 * math.pi * i / n; c, si = math.cos(a), math.sin(a)
            vs.append((x, w * math.copysign(abs(c) ** (2 / p), c), zc + h * math.copysign(abs(si) ** (2 / p), si))); fl.append(cut(x, si))
    for j in range(len(secs) - 1):
        for i in range(n):
            q = (j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)
            if not all(fl[v] for v in q): fs.append(q)
    fs.append(tuple(range(n))[::-1]); fs.append(tuple(range((len(secs) - 1) * n, len(secs) * n)))
    o = mesh(name, vs, fs, m, par)
    for pl in o.data.polygons: pl.use_smooth = True
    return o

def aam(nm, x, y, z, L, r, M, par, fins=True):
    """공대공·공대지 무장 일반형 (특정 탄 아님)"""
    cyl(nm, (x, y, z), r, L, M["WH"], "X", par, verts=12)
    cyl(nm + "n", (x + L / 2 + r * 1.2, y, z), r, r * 2.4, M["WH"], "X", par, verts=12, r2=0.01)
    if fins:
        for rl in (45, 135, 225, 315): slab(f"{nm}f{rl}", [(x - L / 2 + 0.35, r), (x - L / 2, r + 0.22), (x - L / 2 - 0.05, r)], (y, z), 0.015, M["WH"], par, roll=rl)

# ---------------- F-15K (쌍발·쌍수직꼬리·복좌·컨포멀 연료탱크) ----------------
def build_f15k(stores=True, Z=2.0):
    M = _m(); ac = empty("ac", (0, 0, 0)); k = {"ac": ac}; G = M["G"]
    loft("fus", [(9.8, 0.01, 0.01, Z), (9.1, 0.28, 0.26, Z), (7.9, 0.52, 0.48, Z + 0.06), (6.3, 0.7, 0.62, Z + 0.14), (4.6, 0.85, 0.68, Z + 0.16),
                 (3.2, 1.75, 0.7, Z), (0.0, 1.95, 0.72, Z), (-4.0, 1.9, 0.68, Z), (-6.5, 1.55, 0.6, Z), (-9.0, 1.2, 0.5, Z)], G, ac, n=24, p=2.8)
    sph("canopy", (5.4, 0, Z + 0.66), 1.0, (2.5, 0.46, 0.46), M["GLASS"], ac)
    cyl("pitot", (10.0, 0, Z), 0.02, 0.5, M["STEEL"], "X", ac, verts=8)
    for s in (1, -1):
        box(f"intk{s}", (2.0, s * 1.55, Z - 0.1), (3.6, 0.95, 1.25), G, ac, bevel=0.08)
        box(f"intkm{s}", (3.82, s * 1.58, Z - 0.1), (0.04, 0.8, 1.08), M["DK"], ac, rot=(0, R(-14), 0), bevel=0)
        box(f"cft{s}", (-1.2, s * 2.0, Z - 0.3), (6.5, 0.6, 0.7), G, ac, bevel=0.25)
        slab(f"wing{s}", [(2.4, 1.7), (-2.6, 6.55), (-4.5, 6.55), (-5.4, 1.7)], (0, Z + 0.32), 0.14, G, ac, roll=s * 91)
        slab(f"hs{s}", [(-6.8, 1.3), (-8.7, 4.3), (-9.9, 4.3), (-9.7, 1.3)], (0, Z), 0.09, G, ac, roll=s * 90)
        slab(f"vt{s}", [(-6.0, 0), (-8.5, 3.1), (-9.7, 3.1), (-9.6, 0)], (s * 1.45, Z + 0.55), 0.1, G, ac, roll=s * 3)
        cyl(f"noz{s}", (-9.4, s * 0.62, Z), 0.48, 0.8, M["STEEL"], "X", ac, verts=20, r2=0.52)
        cyl(f"nozin{s}", (-9.81, s * 0.62, Z), 0.45, 0.02, M["DK"], "X", ac, verts=20)
        if stores:
            zw = Z + 0.2
            box(f"wpyl{s}", (-1.2, s * 4.4, zw - 0.25), (1.6, 0.08, 0.35), G, ac, bevel=0)
            aam(f"aim9{s}a", -1.1, s * 4.75, zw - 0.5, 2.6, 0.065, M, ac); aam(f"aim9{s}b", -1.1, s * 4.05, zw - 0.5, 2.6, 0.065, M, ac)
            box(f"ipyl{s}", (-0.4, s * 2.95, zw - 0.25), (1.8, 0.08, 0.35), G, ac, bevel=0)
            aam(f"amr{s}", -0.4, s * 2.95, zw - 0.55, 3.0, 0.09, M, ac)
            for i in range(3): aam(f"bomb{s}{i}", 0.6 - i * 2.0, s * 2.15, Z - 0.88, 1.6, 0.17, M | {"WH": M["OD"]}, ac)
    if stores:
        k["store"] = empty("store", (0.4, 0, Z - 1.05), ac)
        aam("slam", 0.0, 0, Z - 1.05, 4.0, 0.3, M | {"WH": M["GL"]}, ac)
        for s in (1, -1): slab(f"slamw{s}", [(0.6, 0.3), (-0.2, 1.3), (-0.6, 1.3), (-0.7, 0.3)], (0, Z - 1.05), 0.03, M["GL"], ac, roll=s * 90)
    for s in (1, -1): k.setdefault("flame", []).extend(burner(f"flame{s}", -9.82, s * 0.62, Z, 0.46, 2.8, M, ac))
    point_light("ablight", (-10.8, 0, Z), ac, (1, 0.6, 0.3), 2400)
    k["nose"] = empty("nose", (9.9, 0, Z), ac); k["cockpit"] = empty("cockpit", (5.4, 0, Z + 0.8), ac); k["tail"] = empty("tail", (-9.9, 0, Z), ac)
    return k

def build_f15k_clean(): return build_f15k(stores=False)

# ---------------- KF-16 (단발·배꼽 공기흡입구·단일 수직꼬리·물방울 캐노피) ----------------
def build_kf16(Z=1.8):
    M = _m(); ac = empty("ac", (0, 0, 0)); k = {"ac": ac}; G = M["GL"]
    loft("fus", [(7.6, 0.01, 0.01, Z), (7.0, 0.22, 0.22, Z), (6.0, 0.42, 0.42, Z + 0.04), (4.6, 0.58, 0.55, Z + 0.06), (3.0, 0.7, 0.62, Z + 0.06),
                 (1.0, 0.78, 0.62, Z), (-2.0, 0.78, 0.6, Z), (-4.6, 0.62, 0.55, Z), (-6.6, 0.5, 0.5, Z)], G, ac, n=22, p=2.4)
    sph("canopy", (3.9, 0, Z + 0.55), 1.0, (1.9, 0.38, 0.42), M["GLASS"], ac)
    box("intk", (1.2, 0, Z - 0.72), (3.6, 1.05, 0.7), G, ac, bevel=0.15)
    box("intkm", (3.02, 0, Z - 0.75), (0.04, 0.9, 0.55), M["DK"], ac, rot=(0, R(-20), 0), bevel=0)
    slab("vt", [(-3.0, 0), (-5.5, 3.05), (-6.4, 3.05), (-6.6, 0)], (0, Z + 0.45), 0.1, G, ac)
    for s in (1, -1):
        slab(f"lerx{s}", [(4.6, 0.5), (1.6, 1.3), (0.6, 0.6)], (0, Z), 0.08, G, ac, roll=s * 90)
        slab(f"wing{s}", [(1.6, 0.7), (-1.7, 4.95), (-2.9, 4.95), (-3.2, 0.7)], (0, Z), 0.12, G, ac, roll=s * 90)
        cyl(f"rail{s}", (-2.2, s * 5.02, Z), 0.05, 1.8, G, "X", ac, verts=8)
        aam(f"tipm{s}", -2.0, s * 5.02, Z - 0.12, 2.6, 0.065, M, ac)
        box(f"pyl{s}", (-1.2, s * 2.7, Z - 0.22), (1.0, 0.06, 0.3), G, ac, bevel=0)
        cyl(f"tank{s}", (-1.1, s * 2.7, Z - 0.55), 0.3, 4.2, G, "X", ac, verts=16)
        slab(f"hs{s}", [(-4.6, 0.45), (-6.0, 2.75), (-6.9, 2.75), (-6.8, 0.45)], (0, Z - 0.05), 0.08, G, ac, roll=s * 100)
        slab(f"vf{s}", [(-3.6, 0), (-4.6, 0.55), (-5.1, 0.55), (-5.1, 0)], (s * 0.45, Z - 0.4), 0.05, G, ac, roll=s * 150)
    cyl("noz", (-6.9, 0, Z), 0.45, 0.7, M["STEEL"], "X", ac, verts=20, r2=0.5)
    cyl("nozin", (-7.26, 0, Z), 0.42, 0.02, M["DK"], "X", ac, verts=20)
    k["flame"] = burner("flame", -7.27, 0, Z, 0.42, 2.6, M, ac); point_light("ablight", (-8.1, 0, Z), ac, (1, 0.6, 0.3), 1500)
    k["nose"] = empty("nose", (7.7, 0, Z), ac); k["cockpit"] = empty("cockpit", (3.9, 0, Z + 0.7), ac); k["tail"] = empty("tail", (-7.3, 0, Z), ac)
    return k

# ---------------- 737 계열 동체 (피스아이 E-737 = 737-700급, P-8 = 737-800급) ----------------
def build_737(kind="aew", Z=0.0):
    M = _m(); ac = empty("ac", (0, 0, 0)); k = {"ac": ac}
    L, span = (33.6, 17.2) if kind == "aew" else (39.5, 18.9)
    G = mat((0.47, 0.49, 0.51), 0.5, 0.1) if kind == "aew" else mat((0.36, 0.38, 0.40), 0.5, 0.1)
    xn, xt = L / 2, -L / 2
    loft("fus", [(xn, 0.05, 0.05, Z - 0.35), (xn - 0.8, 0.95, 1.0, Z - 0.2), (xn - 2.4, 1.6, 1.7, Z - 0.05), (xn - 4.5, 1.88, 1.95, Z),
                 (xt + 8.0, 1.88, 1.95, Z), (xt + 4.5, 1.35, 1.35, Z + 0.55), (xt + 1.5, 0.6, 0.62, Z + 1.15), (xt, 0.15, 0.2, Z + 1.4)], G, ac, n=26)
    for s in (1, -1): box(f"wsd{s}", (xn - 1.75, s * 0.55, Z + 0.72), (0.9, 0.75, 0.32), M["GLASS"], ac, rot=(R(-s * 20), R(-28), 0), bevel=0.05)
    zw = Z - 1.05
    if kind == "aew":
        wp = [(3.0, 1.6), (-4.2, span), (-5.8, span), (-4.2, 1.6)]
    else:  # 끝이 뒤로 젖힌 날개끝(raked wingtip)
        wp = [(3.4, 1.6), (-4.3, 17.0), (-6.4, span), (-6.9, span), (-5.9, 17.0), (-4.4, 1.6)]
    for s in (1, -1):
        slab(f"wing{s}", wp, (0, zw), 0.22, G, ac, roll=s * 84)
        y = s * 5.0; ze = zw - 0.45 + 5.0 * math.tan(R(6))
        box(f"epyl{s}", (3.0, y, ze + 0.75), (2.6, 0.18, 0.7), G, ac, bevel=0.05)
        loft(f"nac{s}", [(7.2, 0.95, 0.95, ze, y), (6.6, 1.0, 0.98, ze, y), (4.5, 0.95, 0.9, ze - 0.05, y), (3.2, 0.62, 0.62, ze, y), (2.3, 0.35, 0.35, ze, y)], G, ac, n=20)
        cyl(f"fan{s}", (7.22, y, ze), 0.82, 0.04, M["DK"], "X", ac, verts=20)
        slab(f"hs{s}", [(xt + 5.6, 0.8), (xt + 2.2, 7.0), (xt + 0.9, 7.0), (xt + 0.9, 0.8)], (0, Z + 0.75), 0.14, G, ac, roll=s * 83)
    slab("vt", [(xt + 9.5, 0), (xt + 4.2, 6.0), (xt + 2.0, 6.0), (xt + 0.6, 0)], (0, Z + 1.2), 0.16, G, ac)
    if kind == "aew":  # 등 위 MESA 판형 레이더 (가운데 '톱햇') + 꼬리 아래 안정핀
        rz = Z + 2.0
        for i, x in enumerate((-0.8, -5.4)): box(f"rpyl{i}", (x, 0, rz + 0.55), (1.6, 0.45, 1.2), G, ac, bevel=0.1)
        box("radar", (-3.1, 0, rz + 2.15), (10.6, 0.62, 2.1), G, ac, bevel=0.2)
        box("tophat", (-3.1, 0, rz + 3.35), (3.8, 1.35, 0.55), G, ac, bevel=0.18)
        k["scan"] = [box(f"scan{s}", (-6.5, s * 0.33, rz + 2.15), (0.55, 0.02, 1.7), mat((0.55, 0.85, 1.0), 0.4, 0, 6), ac, bevel=0) for s in (1, -1)]
        k["radar"] = empty("radar_a", (-3.1, 0, rz + 2.6), ac)
        for s in (1, -1): slab(f"vfin{s}", [(xt + 9.0, 0), (xt + 6.5, 1.3), (xt + 5.6, 1.3), (xt + 5.8, 0)], (s * 0.7, Z - 1.4), 0.08, G, ac, roll=s * 145)
    else:
        sph("turret", (xn - 4.0, 0, Z - 1.85), 0.42, (1, 1, 1), M["DK"], ac)
        sph("satcom", (2.0, 0, Z + 1.9), 1.0, (2.2, 0.55, 0.35), G, ac)
        box("bay", (-6.5, 0, Z - 1.93), (5.5, 1.2, 0.04), M["DK"], ac, bevel=0)
        for s in (1, -1):
            box(f"hp{s}", (0.0, s * 8.5, zw - 0.25 + 8.5 * math.tan(R(6))), (1.6, 0.12, 0.45), G, ac, bevel=0)
            aam(f"asm{s}", 0.2, s * 8.5, zw - 0.75 + 8.5 * math.tan(R(6)), 3.8, 0.17, M, ac)
    k["nose"] = empty("nose", (xn, 0, Z), ac); k["cockpit"] = empty("cockpit", (xn - 1.8, 0, Z + 0.8), ac); k["tail"] = empty("tail", (xt + 2.0, 0, Z + 4.0), ac)
    return k

def build_e737(): return build_737("aew")

def build_p8_sea():
    k = build_737("p8", Z=12.0); sea(k, 0, 0, 1, speed=-55.0, wake=False); return k

# ---------------- C-130 (고익·터보프롭 4발·뒤 램프) ----------------
RAMP_X0, RAMP_X1 = -3.2, -9.5

def build_c130(Z=0.0):
    M = _m(); ac = empty("ac", (0, 0, 0)); k = {"ac": ac}; G = mat((0.22, 0.24, 0.26), 0.55, 0.1)
    cut = lambda x, si: RAMP_X1 - 0.01 <= x <= RAMP_X0 + 0.01 and si < -0.3
    loft_cut("fus", [(14.9, 0.1, 0.1, Z - 0.5), (14.2, 1.2, 1.15, Z - 0.3), (13.0, 1.9, 1.9, Z - 0.05), (11.5, 2.15, 2.2, Z), (RAMP_X0, 2.15, 2.2, Z),
                     (-6.3, 1.85, 1.6, Z + 0.6), (RAMP_X1, 1.25, 1.1, Z + 1.35), (-12.5, 0.75, 0.7, Z + 1.9), (-14.9, 0.25, 0.3, Z + 2.2)], G, ac, cut, n=28, p=2.6)
    box("floor", (-0.5, 0, Z - 2.05), (8.0, 3.6, 0.1), M["DK"], ac, bevel=0)
    for s in (1, -1):
        box(f"wsd{s}", (13.4, s * 0.8, Z + 1.05), (0.9, 1.2, 0.5), M["GLASS"], ac, rot=(R(-s * 18), R(-35), 0), bevel=0.05)
        box(f"spon{s}", (-0.3, s * 2.05, Z - 1.5), (6.5, 0.9, 1.3), G, ac, bevel=0.35)
        slab(f"wing{s}", [(3.0, 0.9), (2.1, 20.2), (-0.6, 20.2), (-1.9, 0.9)], (0, Z + 2.05), 0.45, G, ac, roll=s * 87.5)
        slab(f"hs{s}", [(-10.6, 0.4), (-12.2, 8.1), (-13.9, 8.1), (-14.6, 0.4)], (0, Z + 2.1), 0.2, G, ac, roll=s * 90)
        for j, yy in enumerate((5.2, 10.0)):
            y = s * yy; zn = Z + 1.75 + yy * math.tan(R(2.5))
            loft(f"nac{s}{j}", [(5.4, 0.35, 0.4, zn, y), (4.8, 0.62, 0.68, zn, y), (1.5, 0.66, 0.8, zn + 0.05, y), (-1.5, 0.45, 0.55, zn + 0.15, y), (-3.0, 0.15, 0.2, zn + 0.3, y)], G, ac, n=16)
            prop(f"prop{s}{j}", 5.7, y, zn, 2.05, 4, M, ac, k)
    slab("vt", [(-7.4, 0), (-11.6, 6.8), (-13.7, 6.8), (-14.7, 0)], (0, Z + 2.2), 0.25, G, ac)
    slab("dfin", [(-5.0, 0), (-8.5, 0.6), (-8.5, 0)], (0, Z + 2.0), 0.2, G, ac)
    # 램프(앞쪽 경첩, 아래로 열림) + 위 문(뒤쪽 경첩, 동체 안으로 들림)
    k["ramp"] = rp = empty("ramp", (RAMP_X0, 0, Z - 2.2), ac); box("rampb", (RAMP_X0 - 1.7, 0, Z - 2.15), (3.4, 3.1, 0.12), G, rp, bevel=0)
    k["door"] = dr = empty("door", (RAMP_X1, 0, Z + 0.25), ac); box("doorb", (RAMP_X1 + 1.65, 0, Z + 0.25), (3.3, 2.5, 0.1), G, dr, bevel=0)
    rp.rotation_euler[1] = R(21); dr.rotation_euler[1] = R(21)
    k["cargo"] = cg = empty("cargo", (-1.0, 0, Z - 1.3), ac)
    box("pallet", (-1.0, 0, Z - 1.3), (2.4, 2.2, 1.4), M["OD"], cg, bevel=0.08)
    box("palb", (-1.0, 0, Z - 1.95), (2.5, 2.3, 0.12), mat((0.30, 0.25, 0.17), 0.8), cg, bevel=0)
    for i in (-0.6, 0.6): box(f"strap{i}", (-1.0 + i, 0, Z - 1.28), (0.08, 2.24, 1.42), M["DK"], cg, bevel=0)
    k["chute"] = ch = empty("chute", (-2.4, 0, Z - 1.0), cg)
    sph("canopy_c", (-2.4, 0, Z - 1.0), 1.0, (0.5, 1.0, 1.0), mat((0.30, 0.32, 0.20), 0.85), ch)
    ch.scale = (0.01, 0.01, 0.01)
    point_light("hold", (-2.0, 0, Z - 0.5), ac, (1.0, 0.85, 0.6), 250)
    k["nose"] = empty("nose", (14.9, 0, Z), ac); k["cockpit"] = empty("cockpit", (13.4, 0, Z + 1.2), ac); k["tail"] = empty("tail", (-12.5, 0, Z + 6.0), ac)
    return k

# ---------------- KT-1 웅비 (저익·단발 터보프롭 4엽·탠덤 복좌) ----------------
def build_kt1(gear=False, Z=1.45):
    M = _m(); ac = empty("ac", (0, 0, 0)); k = {"ac": ac}; G = mat((0.62, 0.63, 0.61), 0.5); DK = M["DK"]
    loft("fus", [(5.0, 0.42, 0.45, Z), (4.2, 0.55, 0.6, Z + 0.02), (2.4, 0.56, 0.68, Z + 0.06), (0.6, 0.52, 0.64, Z + 0.06), (-1.5, 0.4, 0.5, Z + 0.12),
                 (-3.8, 0.2, 0.3, Z + 0.25), (-5.0, 0.07, 0.12, Z + 0.3)], G, ac, n=22, p=2.3)
    box("antiglare", (3.4, 0, Z + 0.56), (1.6, 0.6, 0.1), DK, ac, bevel=0.04)
    sph("canopy", (1.3, 0, Z + 0.64), 1.0, (2.2, 0.42, 0.46), M["GLASS"], ac)
    box("cframe", (1.3, 0, Z + 1.02), (0.07, 0.5, 0.08), DK, ac, bevel=0)
    slab("vt", [(-2.6, 0), (-4.3, 1.6), (-5.0, 1.6), (-5.0, 0)], (0, Z + 0.3), 0.08, G, ac)
    slab("dorsal", [(-1.3, 0), (-3.0, 0.45), (-3.0, 0)], (0, Z + 0.45), 0.06, G, ac)
    for s in (1, -1):
        slab(f"wing{s}", [(2.0, 0.5), (1.15, 5.3), (0.1, 5.3), (-0.7, 0.5)], (0, Z - 0.35), 0.12, G, ac, roll=s * 84)
        slab(f"hs{s}", [(-3.5, 0.2), (-4.3, 2.1), (-4.95, 2.1), (-5.0, 0.2)], (0, Z + 0.28), 0.06, G, ac, roll=s * 90)
        box(f"exh{s}", (3.9, s * 0.55, Z + 0.05), (0.45, 0.22, 0.2), DK, ac, rot=(0, 0, s * R(25)), bevel=0.04)
        if gear: gear_leg(f"mg{s}", 0.25, s * 1.5, Z - 0.4, 0.27, 0.14, M, ac)
    if gear: gear_leg("ng", 3.6, 0, Z - 0.4, 0.2, 0.12, M, ac)
    prop("prop", 5.15, 0, Z, 1.2, 4, M, ac, k)
    k["nose"] = empty("nose", (5.5, 0, Z), ac); k["cockpit"] = empty("cockpit", (1.3, 0, Z + 0.9), ac); k["tail"] = empty("tail", (-4.8, 0, Z + 1.2), ac)
    return k

def kt1_runway():
    build_runway(); return build_kt1(gear=True)

# ---------------- 애니메이션 ----------------
F15_X = lambda t: -14 + 5.5 * t
def f15k_arm(k, t):
    k["ac"].location.x = F15_X(t); k["ac"].rotation_euler = (R(-28 * ease(t / 3.4)), 0, 0); flicker(k["flame"], t); return {}

def eye_turn(k, t):
    ac = k["ac"]; ac.rotation_euler = (R(28 * ease(t / 2.0)), 0, R(-6 * t)); ac.location.z = 0.2 * math.sin(t * 1.5)
    for s in k["scan"]: s.location.x = -6.5 + (t * 4.2) % 6.8  # 레이더 판 위를 훑는 빛줄기 (전자식 주사 표현)
    return {}

def prop_flight(roll=(0, 0), pitch=0.0):
    f0 = flight(roll, pitch)
    def f(k, t): spin(k, t); return f0(k, t)
    return f

def p8_low(k, t):
    ac = k["ac"]; ac.rotation_euler = (R(-6 * math.sin(t * 0.8)), R(-1.5), 0); ac.location.z = 0.25 * math.sin(t * 1.7); return {}

def c130_drop(k, t):
    spin(k, t); k["ac"].location.z = 0.12 * math.sin(t * 1.6)
    u = ease(t / 1.1); k["ramp"].rotation_euler[1] = R(21 - 23 * u); k["door"].rotation_euler[1] = R(21 - 42 * u)
    cg, ch = k["cargo"], k["chute"]; d = max(0.0, t - 1.0)
    x = -5.0 * d * d  # 바닥 따라 뒤로 미끄러짐 (램프 끝 x≈-10에서 떨어지기 시작)
    xe = -6.8  # 화물 중심이 열린 램프 끝(x≈-6.6)을 넘어가는 상대 이동량
    if x > xe: cg.location = (x, 0, 0)
    else:
        te = math.sqrt(-xe / 5.0); dd = d - te
        cg.location = (xe - 5.0 * 2 * te * dd - 3.0 * dd * dd, 0, -0.45 * dd - 4.9 * dd * dd)
        cg.rotation_euler[1] = R(min(35, 50 * dd))
    g = ease((t - 2.35) / 0.5); ch.scale = (0.01 + 1.2 * g, 0.01 + 1.8 * g, 0.01 + 1.8 * g); ch.location.x = -2.4 - 3.5 * g
    ch.hide_render = t < 2.3
    return {"cargo": cg, "out": t > 1.0 + math.sqrt(-xe / 5.0)}

KT_X = lambda t: -16 + 20 * (t / 3.4) ** 2
def kt1_to(k, t):
    spin(k, t, 9.1); ac = k["ac"]; ac.location.x = KT_X(t)
    u = ease((t - 2.0) / 0.9); ac.rotation_euler[1] = -R(10) * u; ac.location.z = max(0, (t - 2.6)) * 1.6
    return {}

KEYS = ("nose", "cockpit", "tail")
SHOTS = {
    # F-15K: 선회(여명, 무장 없음) / 무장 가득 단 근접 통과(아래에서 올려다봄)
    "f15k_hook": lambda out: run("f15k_hook", out, 3.4, build_f15k_clean, orbit((-0.5, 0, 2.0), 38, 12.0, -150, -110, 3.4, 30),
                                 flight((4, -16)), "air_hook", gnd=None, keys=KEYS),
    "f15k_arm": lambda out: run("f15k_arm", out, 3.4, build_f15k, track(F15_X, lambda t: (2.0 + 2.0 * t, -34.0, -3.0), (0.0, 0, 1.6), 26),
                                f15k_arm, "day", gnd=None, keys=KEYS + ("store",)),
    # KF-16: 선회 / 옆으로 한 바퀴 롤
    "kf16_hook": lambda out: run("kf16_hook", out, 3.4, build_kf16, orbit((-0.3, 0, 1.8), 21, 8.0, -25, -75, 3.4, 30),
                                 flight((0, -14)), "air_hook", gnd=None, keys=KEYS),
    "kf16_roll": lambda out: run("kf16_roll", out, 3.4, lambda: build_kf16(Z=0.0), orbit((0.0, 0, 0.0), 29, 1.6, -115, -95, 3.4, 30),
                                 flight((0, -360)), "day", gnd=None, keys=KEYS),
    # 피스아이: 선회 / 위에서 본 기울인 선회 + 레이더 판 주사 빛
    "e737_hook": lambda out: run("e737_hook", out, 3.4, build_e737, orbit((-2.0, 0, 1.5), 68, 13.0, -35, -70, 3.4, 30),
                                 flight((0, -10)), "air_hook", gnd=None, keys=KEYS + ("radar",)),
    "e737_radar": lambda out: run("e737_radar", out, 3.4, build_e737, orbit((-3.0, 0, 2.5), 60, 34.0, -130, -100, 3.4, 30),
                                  eye_turn, "day", gnd=None, keys=KEYS + ("radar",)),
    # P-8: 선회 / 바다 위 저공 비행
    "p8_hook": lambda out: run("p8_hook", out, 3.4, lambda: build_737("p8"), orbit((-2.0, 0, 0), 76, 15.0, -30, -68, 3.4, 30),
                               flight((0, -12)), "air_hook", gnd=None, keys=KEYS),
    "p8_sea": lambda out: run("p8_sea", out, 3.4, build_p8_sea, orbit((-2.0, 0, 8.0), 74, 15.0, -38, -62, 3.4, 30),
                              sea_anim(p8_low), "day", gnd=None, keys=KEYS),
    # C-130: 선회(프로펠러 4개) / 뒤 램프 열고 화물 공중투하
    "c130_hook": lambda out: run("c130_hook", out, 3.4, build_c130, orbit((0.0, 0, 1.0), 70, 16.0, -30, -68, 3.4, 30),
                                 prop_flight((0, -10)), "air_hook", gnd=None, keys=KEYS),
    "c130_drop": lambda out: run("c130_drop", out, 3.6, build_c130, lambda t: (lerp((-34, -42, -7), (-56, -44, -15), ease(t / 3.6)),  # 뒤쪽 아래로 물러나며 기체+낙하 화물을 함께 담음
                                 lerp((-6, 0, -1.0), (-13, 0, -5.0), ease((t - 1.6) / 2.0)), 30 - 4 * ease((t - 1.6) / 2.0)),
                                 c130_drop, "day", gnd=None, keys=("ramp", "tail")),
    # KT-1: 선회 / 활주로 이륙
    "kt1_hook": lambda out: run("kt1_hook", out, 3.4, build_kt1, orbit((0.0, 0, 1.5), 21, 6.0, -30, -72, 3.4, 30),
                                prop_flight((0, -14)), "air_hook", gnd=None, keys=KEYS),
    "kt1_takeoff": lambda out: run("kt1_takeoff", out, 3.4, kt1_runway, track(KT_X, lambda t: (0.5 * KT_X(t) + 2.0, -17.0, 1.4), (0.0, 0, 1.8), 30),
                                   kt1_to, "air_hook", keys=("nose", "tail")),
}
