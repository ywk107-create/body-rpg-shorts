"""묶음 C — 항공·미사일 3D (FA-50, KF-21, 수리온, 미사일 범용)
assets_bpy.py 도우미 + assets_ground.run()/orbit() + assets_sea.mesh()/sph() 재사용. SHOTS를 assets_bpy 실행 시 합친다.
축척 1단위 = 1m. x = 기수 방향, z = 위. 비행 샷은 배경 투명(하늘은 2D에서), 이착륙·착륙 샷만 지면.
모든 형상은 공개된 외형 수준의 단순화 (국가 표식·기번 없음, 미사일은 특정 기종이 아닌 일반형, 내부는 개념도)"""
import math, bpy
import assets_bpy as A
from assets_bpy import box, cyl, empty, mat, lerp, ease
from assets_ground import run, orbit
from assets_sea import mesh, sph

R = math.radians

def _m():
    return dict(G=mat((0.20, 0.22, 0.24), 0.45, 0.15), GL=mat((0.30, 0.32, 0.34), 0.5, 0.1), DK=mat((0.03, 0.032, 0.035), 0.8),
                STEEL=mat((0.35, 0.34, 0.32), 0.35, 0.8), RUB=mat((0.03, 0.03, 0.03), 0.9), GLASS=mat((0.03, 0.05, 0.07), 0.05, 0.4),
                OD=mat((0.10, 0.12, 0.085), 0.7), WH=mat((0.62, 0.63, 0.6), 0.5), FL1=mat((1.0, 0.45, 0.12), 0.5, 0, 14),
                FL2=mat((0.65, 0.75, 1.0), 0.5, 0, 22), SMK=mat((0.55, 0.55, 0.53), 0.95), ASP=mat((0.07, 0.07, 0.072), 0.85),
                LINE=mat((0.7, 0.7, 0.66), 0.8), RED=mat((0.45, 0.06, 0.04), 0.7), GRN=mat((0.08, 0.30, 0.14), 0.5),
                YEL=mat((0.7, 0.55, 0.1), 0.6))

def loft(name, secs, m, par, n=20, p=2.0):
    """단면(x, 반폭, 반높이, 중심z[, 중심y]) 을 이어 붙인 매끈한 동체. p>2면 각진 단면"""
    vs, fs = [], []
    for s in secs:
        x, w, h, zc = s[:4]; yc = s[4] if len(s) > 4 else 0
        for i in range(n):
            a = 2 * math.pi * i / n; c, si = math.cos(a), math.sin(a)
            vs.append((x, yc + w * math.copysign(abs(c) ** (2 / p), c), zc + h * math.copysign(abs(si) ** (2 / p), si)))
    for j in range(len(secs) - 1):
        for i in range(n): fs.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    fs.append(tuple(range(n))[::-1]); fs.append(tuple(range((len(secs) - 1) * n, len(secs) * n)))
    o = mesh(name, vs, fs, m, par)
    for pl in o.data.polygons: pl.use_smooth = True
    return o

def slab(name, pts, base, t, m, par, roll=0.0):
    """얇은 판(날개·꼬리날개·핀). pts=(x, 뿌리에서 거리), base=(y0, z0), roll: 0=위, 90=오른쪽(+y), -90=왼쪽"""
    ry, rz = math.sin(R(roll)), math.cos(R(roll)); ny, nz = rz, -ry; y0, z0 = base; k = len(pts)
    vs = [(x, y0 + ry * h + ny * t / 2 * sg, z0 + rz * h + nz * t / 2 * sg) for sg in (1, -1) for x, h in pts]
    fs = [tuple(range(k)), tuple(range(k, 2 * k))[::-1]] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)]
    return mesh(name, vs, fs, m, par)

def point_light(name, loc, par, col, energy):
    if A.ENGINE != "CYCLES": return
    bpy.ops.object.light_add(type="POINT", location=loc); l = bpy.context.object; l.name = name
    l.data.color = col; l.data.energy = energy; l.data.shadow_soft_size = 0.5
    l.parent = par; l.matrix_parent_inverse = par.matrix_world.inverted()

def burner(name, x, y, z, r, L, M, par):
    f1 = cyl(name, (x - L / 2, y, z), r * 0.12, L, M["FL1"], "X", par, verts=16, r2=r * 0.9)
    f2 = cyl(name + "c", (x - L * 0.28, y, z), r * 0.08, L * 0.55, M["FL2"], "X", par, verts=16, r2=r * 0.62)
    return [f1, f2]

def flicker(fl, t, amp=0.12):
    for i, f in enumerate(fl): s = 1 + amp * math.sin(t * 47 + i * 1.7) + amp * 0.6 * math.sin(t * 83); f.scale = (s, 1 + amp * 0.3 * math.sin(t * 61), 1 + amp * 0.3 * math.sin(t * 61))

def gear_leg(nm, x, y, top, r, w, M, par):
    cyl(nm + "s", (x, y, (r + top) / 2), 0.06, top - r, M["STEEL"], "Z", par, verts=10)
    cyl(nm + "w", (x, y, r), r, w, M["RUB"], "Y", par, verts=18)
    cyl(nm + "h", (x, y, r), r * 0.5, w + 0.02, M["GL"], "Y", par, verts=12)

# ---------------- FA-50 (T-50 계열 경공격기, 단발·단일 수직꼬리) ----------------
def build_fa50(gear=False, ab=True, Z=1.7):
    M = _m(); ac = empty("ac", (0, 0, 0)); k = {"ac": ac}
    loft("fus", [(6.7, 0.01, 0.01, Z), (6.2, 0.17, 0.17, Z), (5.4, 0.32, 0.35, Z + 0.02), (4.4, 0.44, 0.5, Z + 0.08), (3.2, 0.52, 0.58, Z + 0.12),
                 (2.0, 0.62, 0.6, Z + 0.1), (1.0, 0.9, 0.6, Z), (-1.0, 0.94, 0.62, Z), (-3.0, 0.82, 0.6, Z), (-4.8, 0.6, 0.52, Z),
                 (-6.0, 0.46, 0.46, Z), (-6.4, 0.43, 0.43, Z)], M["G"], ac)
    sph("canopy", (3.3, 0, Z + 0.52), 1.0, (1.85, 0.38, 0.36), M["GLASS"], ac)
    box("cframe", (3.0, 0, Z + 0.86), (0.08, 0.5, 0.08), M["DK"], ac, bevel=0)
    cyl("pitot", (7.0, 0, Z), 0.02, 0.8, M["STEEL"], "X", ac, verts=8)
    for s in (1, -1):
        box(f"intk{s}", (1.3, s * 0.92, Z - 0.12), (1.3, 0.38, 0.62), M["G"], ac, bevel=0.08)
        box(f"intkm{s}", (1.96, s * 0.95, Z - 0.12), (0.04, 0.28, 0.5), M["DK"], ac, bevel=0)
        slab(f"wing{s}", [(2.9, 0.5), (0.9, 0.95), (-1.5, 4.55), (-2.8, 4.55), (-2.75, 0.8)], (0, Z), 0.12, M["G"], ac, roll=s * 90)
        cyl(f"rail{s}", (-2.0, s * 4.62, Z), 0.05, 1.8, M["GL"], "X", ac, verts=8)
        cyl(f"tipm{s}", (-2.0, s * 4.62, Z - 0.13), 0.065, 2.6, M["WH"], "X", ac, verts=12)
        cyl(f"tipn{s}", (-0.45, s * 4.62, Z - 0.13), 0.065, 0.35, M["WH"], "X", ac, verts=12, r2=0.01)
        box(f"pyl{s}", (-1.3, s * 2.6, Z - 0.22), (1.0, 0.06, 0.3), M["G"], ac, bevel=0)
        cyl(f"store{s}", (-1.2, s * 2.6, Z - 0.48), 0.17, 2.0, M["GL"], "X", ac, verts=14)
        slab(f"hs{s}", [(-4.5, 0.42), (-5.7, 2.45), (-6.4, 2.45), (-6.3, 0.42)], (0, Z), 0.08, M["G"], ac, roll=s * 90)
    slab("vt", [(-3.0, 0.0), (-5.35, 2.5), (-6.05, 2.5), (-6.35, 0.0)], (0, Z + 0.45), 0.1, M["G"], ac)
    cyl("noz", (-6.6, 0, Z), 0.38, 0.5, M["STEEL"], "X", ac, verts=20, r2=0.42)
    cyl("nozin", (-6.86, 0, Z), 0.33, 0.02, M["DK"], "X", ac, verts=20)
    if ab: k["flame"] = burner("flame", -6.85, 0, Z, 0.36, 2.4, M, ac); point_light("ablight", (-7.6, 0, Z), ac, (1, 0.6, 0.3), 1500)
    if gear:
        gear_leg("ng", 4.2, 0, Z - 0.4, 0.27, 0.16, M, ac)
        for s in (1, -1): gear_leg(f"mg{s}", -0.9, s * 1.25, Z - 0.4, 0.33, 0.2, M, ac)
    k["nose"] = empty("nose", (6.8, 0, Z), ac); k["cockpit"] = empty("cockpit", (3.3, 0, Z + 0.7), ac); k["tail"] = empty("tail", (-6.9, 0, Z), ac)
    return k

# ---------------- KF-21 (쌍발·외측으로 기운 쌍수직꼬리) ----------------
def build_kf21(gear=False, ab=True, Z=1.8):
    M = _m(); ac = empty("ac", (0, 0, 0)); k = {"ac": ac}
    loft("fus", [(8.5, 0.01, 0.01, Z), (7.8, 0.22, 0.18, Z), (6.8, 0.48, 0.36, Z + 0.03), (5.4, 0.68, 0.5, Z + 0.08), (4.0, 0.95, 0.55, Z + 0.08),
                 (2.6, 1.45, 0.58, Z), (0.0, 1.55, 0.6, Z), (-3.5, 1.5, 0.56, Z), (-6.0, 1.3, 0.5, Z), (-7.6, 1.15, 0.42, Z)], M["G"], ac, n=24, p=2.8)
    sph("canopy", (4.9, 0, Z + 0.5), 1.0, (1.75, 0.42, 0.4), M["GLASS"], ac)
    cyl("pitot", (8.6, 0, Z), 0.02, 0.3, M["STEEL"], "X", ac, verts=8)
    for s in (1, -1):
        box(f"intk{s}", (2.0, s * 1.4, Z - 0.22), (2.2, 0.55, 0.7), M["G"], ac, rot=(0, 0, s * R(-4)), bevel=0.06)
        box(f"intkm{s}", (3.12, s * 1.48, Z - 0.22), (0.04, 0.42, 0.58), M["DK"], ac, rot=(R(s * 8), R(-12), 0), bevel=0)
        slab(f"wing{s}", [(4.4, 0.7), (1.6, 1.5), (-3.6, 5.6), (-5.1, 5.6), (-4.7, 1.4)], (0, Z), 0.12, M["G"], ac, roll=s * 90)
        slab(f"hs{s}", [(-5.6, 1.1), (-7.0, 3.35), (-8.1, 3.35), (-7.9, 1.1)], (0, Z), 0.08, M["G"], ac, roll=s * 90)
        slab(f"vt{s}", [(-4.0, 0), (-6.3, 2.55), (-7.3, 2.55), (-7.7, 0)], (s * 1.05, Z + 0.45), 0.09, M["G"], ac, roll=s * 25)
        cyl(f"noz{s}", (-7.85, s * 0.58, Z), 0.42, 0.55, M["STEEL"], "X", ac, verts=20, r2=0.47)
        cyl(f"nozin{s}", (-8.13, s * 0.58, Z), 0.37, 0.02, M["DK"], "X", ac, verts=20)
        if ab: k.setdefault("flame", []).extend(burner(f"flame{s}", -8.12, s * 0.58, Z, 0.4, 2.6, M, ac))
        if gear: gear_leg(f"mg{s}", -1.2, s * 1.4, Z - 0.45, 0.36, 0.22, M, ac)
    if ab: point_light("ablight", (-9.0, 0, Z), ac, (1, 0.6, 0.3), 2200)
    if gear: gear_leg("ng", 5.6, 0, Z - 0.45, 0.28, 0.16, M, ac)
    k["nose"] = empty("nose", (8.6, 0, Z), ac); k["cockpit"] = empty("cockpit", (4.9, 0, Z + 0.7), ac); k["tail"] = empty("tail", (-8.2, 0, Z), ac)
    k["intake"] = empty("intake", (3.1, -1.45, Z - 0.22), ac)
    return k

# ---------------- 수리온 (기동헬기: 주로터 4엽, 꼬리로터 4엽, 고정식 바퀴) ----------------
def build_surion():
    M = _m(); ac = empty("ac", (0, 0, 0)); k = {"ac": ac}; Z = 1.7; G = M["OD"]
    loft("fus", [(5.0, 0.05, 0.05, Z - 0.2), (4.6, 0.6, 0.6, Z - 0.05), (3.6, 0.95, 0.95, Z + 0.15), (1.5, 1.05, 1.1, Z + 0.25), (-2.2, 1.0, 1.08, Z + 0.3),
                 (-3.6, 0.55, 0.6, Z + 0.75), (-6.5, 0.32, 0.36, Z + 1.0), (-8.8, 0.22, 0.26, Z + 1.15)], G, ac, n=22, p=2.6)
    box("cowl", (-0.4, 0, Z + 1.45), (3.6, 1.3, 0.55), G, ac, bevel=0.2)
    for s in (1, -1):
        box(f"exh{s}", (-1.9, s * 0.62, Z + 1.5), (0.5, 0.25, 0.3), M["DK"], ac, bevel=0.05)
        box(f"wsd{s}", (4.05, s * 0.55, Z + 0.45), (0.7, 0.55, 0.55), M["GLASS"], ac, rot=(0, R(-38), 0), bevel=0.04)
        box(f"swin{s}", (3.0, s * 1.02, Z + 0.55), (0.9, 0.06, 0.45), M["GLASS"], ac, bevel=0.03)
        box(f"door{s}", (0.6, s * 1.07, Z + 0.2), (1.8, 0.04, 1.3), mat((0.085, 0.10, 0.07), 0.7), ac, bevel=0.02)
        box(f"dwin{s}", (0.6, s * 1.09, Z + 0.5), (0.6, 0.03, 0.4), M["GLASS"], ac, bevel=0)
        box(f"spon{s}", (-0.9, s * 1.2, Z - 0.6), (1.6, 0.5, 0.45), G, ac, bevel=0.15)
        gear_leg(f"mg{s}", -0.9, s * 1.35, Z - 0.7, 0.33, 0.2, M, ac)
        slab(f"hs{s}", [(-7.9, 0.2), (-8.3, 1.3), (-8.8, 1.3), (-8.9, 0.2)], (0, Z + 1.05), 0.06, G, ac, roll=s * 90)
    gear_leg("ng", 3.6, 0, Z - 0.8, 0.25, 0.15, M, ac)
    slab("fin", [(-8.4, 0), (-9.3, 2.2), (-9.9, 2.2), (-9.6, 0)], (0, Z + 1.1), 0.12, G, ac, roll=-8)
    cyl("mast", (0, 0, Z + 1.95), 0.16, 0.5, M["DK"], "Z", ac, verts=12)
    rot = empty("rotor", (0, 0, Z + 2.25), ac); cyl("hub", (0, 0, Z + 2.25), 0.32, 0.2, M["DK"], "Z", rot, verts=14)
    for b in range(4):
        a = R(b * 90 + 20); box(f"blade{b}", (math.cos(a) * 4.1, math.sin(a) * 4.1, Z + 2.28), (7.5, 0.5, 0.05), M["DK"], rot, rot=(0, 0, a), bevel=0)
    tr = empty("trotor", (-9.5, 0.28, Z + 2.25), ac)
    for b in range(4): box(f"tblade{b}", (-9.5, 0.28, Z + 2.25), (2.6, 0.03, 0.2), M["DK"], tr, rot=(0, R(b * 45), 0), bevel=0)
    k.update(rotor=rot, trotor=tr, door=empty("doorp", (0.6, -1.1, Z + 0.2), ac), cockpit=empty("cockpit", (3.6, 0, Z + 0.6), ac), tail=empty("tailp", (-9.5, 0, Z + 2.2), ac))
    return k

def heli_spin(k, t):
    k["rotor"].rotation_euler[2] = t * 13.3; k["trotor"].rotation_euler[1] = t * 41.0

# ---------------- 미사일 범용 (특정 기종 아님: 십자 날개·꼬리핀, 고체 추진) ----------------
SEGS = (("seeker", 1.4, 2.2), ("guide", 0.6, 1.4), ("warhead", -0.2, 0.6), ("motor", -2.0, -0.2))

def build_msl(cut=False, flame=True, r=0.17):
    M = _m(); ac = empty("ac", (0, 0, 0)); k = {"ac": ac}
    col = dict(seeker=M["WH"], guide=M["GRN"] if cut else M["WH"], warhead=M["YEL"] if cut else M["WH"], motor=M["GL"] if cut else M["WH"])
    for nm, x0, x1 in SEGS:
        g = empty(f"g_{nm}", ((x0 + x1) / 2, 0, 0), ac); k[nm] = g
        if nm == "seeker":
            loft("nosecone", [(x0, r, r, 0), (x0 + 0.3, r * 0.93, r * 0.93, 0), (x0 + 0.55, r * 0.68, r * 0.68, 0), (x0 + 0.72, r * 0.34, r * 0.34, 0)], col[nm], g)
            sph("dome", (x0 + 0.72, 0, 0), r * 0.34, (1.6, 1, 1), M["GLASS"], g)
        else:
            cyl(f"b_{nm}", ((x0 + x1) / 2, 0, 0), r, x1 - x0 - (0.04 if cut else 0), col[nm], "X", g, verts=24)
        if cut and nm == "guide":
            for i in range(3): box(f"pcb{i}", (x0 + 0.15 + i * 0.25, 0, 0), (0.03, r * 1.4, r * 1.4), mat((0.05, 0.2, 0.08), 0.4, 0.3), g, bevel=0)
        if nm == "warhead": cyl("band", ((x0 + x1) / 2, 0, 0), r * 1.01, 0.08, M["RED"], "X", g, verts=24)
    for i in range(4):
        rl = i * 90 + 45
        slab(f"wing{i}", [(0.9, r), (0.25, r + 0.28), (-0.05, r + 0.28), (-0.1, r)], (0, 0), 0.02, M["WH"], k["warhead"], roll=rl)
        slab(f"fin{i}", [(-1.4, r), (-1.9, r + 0.34), (-2.05, r + 0.34), (-2.05, r)], (0, 0), 0.025, M["WH"], k["motor"], roll=rl)
    cyl("noz", (-2.07, 0, 0), r * 0.7, 0.14, M["DK"], "X", k["motor"], verts=16, r2=r * 0.9)
    if flame: k["flame"] = burner("flame", -2.14, 0, 0, r * 1.1, 1.6, M, k["motor"]); point_light("mlight", (-2.8, 0, 0), k["motor"], (1, 0.6, 0.3), 900)
    k["nose"] = empty("nose", (2.25, 0, 0), ac); k["tail"] = empty("tail", (-2.15, 0, 0), ac)
    return k

def smoke(k, n, M=None, r=0.25):
    M = M or _m(); k["smoke"] = [sph(f"smk{i}", (0, 0, 0), r, (1, 1, 1), M["SMK"], None) for i in range(n)]

# ---------------- 애니메이션 ----------------
def flight(roll=(0, 0), pitch=0.0, dur=3.4, bob=0.15):
    def f(k, t):
        u = ease(t / dur); ac = k["ac"]
        ac.rotation_euler = (R(roll[0] + (roll[1] - roll[0]) * u), R(-pitch), 0); ac.location.z = bob * math.sin(t * 1.9)
        if "flame" in k: flicker(k["flame"], t)
        return {}
    return f

def track(xf, cam, off=(0, 0, 0), lens=30):
    """움직이는 기체를 따라가는 카메라. xf(t) = 기체 x 위치"""
    return lambda t: (cam(t), (xf(t) + off[0], off[1], off[2]), lens)

FLY_X = lambda t: -16 + 6.0 * t
def fa50_fly(k, t):
    k["ac"].location.x = FLY_X(t); k["ac"].rotation_euler = (R(-12 * ease(t / 3.4)), 0, 0); flicker(k["flame"], t); return {}

TO_X = lambda t: -20 + 30 * (t / 3.4) ** 2
def fa50_to(k, t):
    ac = k["ac"]; ac.location.x = TO_X(t)
    u = ease((t - 2.2) / 1.0); ac.rotation_euler[1] = -R(11) * u; ac.location.z = max(0, (t - 2.8)) * 2.2
    flicker(k["flame"], t); return {}

def surion_hover(k, t):
    heli_spin(k, t); k["ac"].location.z = 4.0 + 0.12 * math.sin(t * 2.1); k["ac"].rotation_euler = (R(2 * math.sin(t * 1.3)), R(-2), 0); return {}

LAND_Z = lambda t: 5.5 * (1 - ease(t / 3.0))
def surion_land(k, t):
    heli_spin(k, t); z = LAND_Z(t); k["ac"].location.z = z; k["ac"].rotation_euler[1] = R(3) * (z / 5.5)
    for i, s in enumerate(k["smoke"]):  # 로터 하강풍 먼지 고리
        a = i * 2 * math.pi / len(k["smoke"]); g = max(0.0, 1 - z / 3.5); rr = 2.5 + 4.5 * g + 0.3 * math.sin(t * 5 + i)
        s.location = (math.cos(a) * rr, math.sin(a) * rr, 0.35 if g > 0 else -50); s.scale = (3.0 * g + 0.01,) * 2 + (1.1 * g + 0.01,)
    return {}

def msl_fly(k, t):
    flicker(k["flame"], t, 0.18); k["ac"].rotation_euler[0] = t * 0.9  # 비행 중 느린 롤
    L = 22.0
    for i, s in enumerate(k["smoke"]):
        d = (i * L / len(k["smoke"]) + t * 14) % L
        s.location = (-2.6 - d, 0.15 * math.sin(i * 1.3), 0.1 * math.cos(i * 0.7)); g = 0.7 + d * 0.16; s.scale = (g, g * 0.9, g * 0.9)
    return {}

IGN = 0.5
def msl_rise(t): d = t - IGN; return 0 if d < 0 else 1.5 * d + 6.0 * d * d
def msl_launch(k, t):
    z = msl_rise(t); k["ac"].location.z = 3.0 + z
    for f in k["flame"]: f.hide_render = t < IGN
    if t >= IGN: flicker(k["flame"], t, 0.2)
    n = len(k["smoke"]); base = k["smoke"][: n // 2]; trail = k["smoke"][n // 2:]
    for i, s in enumerate(base):  # 발사대 주변으로 퍼지는 연기
        a = i * 2.4; g = max(0.0, t - IGN - i * 0.04) * 1.2
        s.location = (math.cos(a) * (0.6 + 2.2 * g), math.sin(a) * (0.6 + 2.2 * g), 0.4 + 0.5 * g); sc = 0.01 + min(1.5, 1.2 * g); s.scale = (sc,) * 3
    for i, s in enumerate(trail):  # 상승 궤적 연기
        zz = z + 1.6 - i * 0.75  # 미사일 바로 뒤부터 아래로 이어지는 연기 기둥 (멀수록 굵게)
        on = t > IGN and zz > 0.8; sc = (0.35 + 0.07 * i) if on else 0.01
        s.location = (0.08 * math.sin(i), 0.08 * math.cos(i * 1.7), zz if on else -50); s.scale = (sc,) * 3
    return {"ign": t >= IGN}

def msl_cut(k, t):
    u = ease((t - 0.4) / 1.6)
    for (nm, x0, x1), off in zip(SEGS, (1.1, 0.45, -0.2, -0.85)): k[nm].location.x = (x0 + x1) / 2 + off * u
    k["ac"].rotation_euler[0] = R(25) * ease(t / 3.4)
    return {}

def build_msl_launch():
    M = _m(); k = build_msl(); k["ac"].rotation_euler[1] = -math.pi / 2; k["ac"].location.z = 3.0
    box("canister", (0, 0, 2.6), (0.7, 0.7, 5.2), M["OD"], bevel=0.04)
    box("can_top", (0, 0, 5.22), (0.74, 0.74, 0.05), M["DK"], bevel=0)
    box("pad", (0, 0, 0.1), (3.2, 2.4, 0.2), M["ASP"], bevel=0.04)
    smoke(k, 36, M, 0.5); return k

def build_msl_fly():
    k = build_msl(); smoke(k, 56, None, 0.34); return k

def build_runway():
    M = _m(); box("rwy", (0, 0, 0.012), (80, 24, 0.02), M["ASP"], bevel=0)
    for i in range(7): box(f"cl{i}", (-36 + i * 12, 0, 0.026), (6, 0.45, 0.01), M["LINE"], bevel=0)
    for s in (1, -1): box(f"edge{s}", (0, s * 11.5, 0.026), (80, 0.3, 0.01), M["LINE"], bevel=0)

def fa50_runway():
    build_runway(); return build_fa50(gear=True)

def surion_pad():
    M = _m(); box("hpad", (0, 0, 0.012), (16, 16, 0.02), M["ASP"], bevel=0)
    for i, (sx, sz) in enumerate(((0.5, 4), (0.5, 4), (2.6, 0.5))): box(f"H{i}", ((-1.3, 1.3, 0)[i], 0, 0.026), (sx, sz, 0.01), M["LINE"], bevel=0)
    k = build_surion(); smoke(k, 20, M, 0.6); return k

SHOTS = {
    # FA-50: 비행 선회(여명) / 측면 근접 통과 / 활주로 이륙
    "fa50_hook": lambda out: run("fa50_hook", out, 3.4, build_fa50, orbit((-0.5, 0, 1.7), 21, 9.0, -25, -80, 3.4, 30),
                                 flight((0, -14)), "dawn", gnd=None, keys=("nose", "cockpit", "tail")),
    "fa50_fly": lambda out: run("fa50_fly", out, 3.4, build_fa50, track(FLY_X, lambda t: (6.0, -19.0, 1.0), (1.0, 0, 1.7), 28),
                                fa50_fly, "day", gnd=None, keys=("nose", "cockpit", "tail")),
    "fa50_takeoff": lambda out: run("fa50_takeoff", out, 3.4, fa50_runway, track(TO_X, lambda t: (4.0, -17.0, 1.4), (1.5, 0, 2.0), 30),
                                    fa50_to, "dawn", keys=("nose", "tail")),
    # KF-21: 비행 선회 / 정면 클로즈업
    "kf21_hook": lambda out: run("kf21_hook", out, 3.4, build_kf21, orbit((-0.5, 0, 1.8), 25, 10.0, -150, -105, 3.4, 30),
                                 flight((4, -16)), "dawn", gnd=None, keys=("nose", "cockpit", "tail")),
    "kf21_front": lambda out: run("kf21_front", out, 3.4, build_kf21, lambda t: (lerp((24, -6.5, 5.5), (17, -4.5, 4.2), ease(t / 3.4)), (0, 0, 1.6), 32),
                                  flight((-6, 6), bob=0.08), "day", gnd=None, keys=("nose", "cockpit", "intake")),
    # 수리온: 제자리 비행 선회 / 착륙(하강풍 먼지)
    "surion_hook": lambda out: run("surion_hook", out, 3.4, build_surion, orbit((0, 0, 6.0), 22, 6.5, -30, -75, 3.4, 30),
                                   surion_hover, "day", gnd=None, keys=("rotor", "cockpit", "door")),
    "surion_land": lambda out: run("surion_land", out, 3.4, surion_pad, lambda t: ((15, -15, 2.6), (0, 0, 2.6 + LAND_Z(t) * 0.8), 30),
                                   surion_land, "dawn", keys=("rotor", "door")),
    # 미사일 범용: 비행(연기 궤적) / 수직 발사(야간) / 분해도(탐색기·유도부·탄두·추진기관)
    "msl_fly": lambda out: run("msl_fly", out, 3.4, build_msl_fly, orbit((-2.0, 0, 0), 14, 2.4, -40, -95, 3.4, 30),
                               msl_fly, "day", gnd=None, keys=("nose", "tail")),
    "msl_launch": lambda out: run("msl_launch", out, 3.4, build_msl_launch, lambda t: ((11, -13, 1.5), (0, 0, 4.0 + min(msl_rise(t), 16) * 0.55), 26),
                                  msl_launch, "night", keys=("tail", "nose")),
    "msl_cut": lambda out: run("msl_cut", out, 3.4, lambda: build_msl(cut=True, flame=False), lambda t: (lerp((1.2, -10.5, 2.8), (0.6, -9.2, 1.9), ease(t / 3.4)), (0.3, 0, 0), 30),
                               msl_cut, "studio", gnd=None, keys=("seeker", "guide", "warhead", "motor")),
}
