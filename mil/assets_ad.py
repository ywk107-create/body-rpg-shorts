"""묶음 D — 방공·지상 장비 3D (비호복합, 천마, 신궁, 현궁, PAC-3 발사대, K10, 레드백, 소형전술차량, K105A1)
assets_bpy 도우미(box·cyl·empty·mat·camo) + assets_ground(run·orbit·wheels·tracked·skirts) + assets_air(burner·smoke)를 재사용.
모든 형상은 공개 사진 수준의 단순화 (내부 구조·비공개 제원 아님). 특징 수치만 공개 자료 기준:
비호복합 30mm 2문+신궁 2발×좌우, 천마 발사관 4×좌우, PAC-3 발사대 캐니스터 4개(PAC-3 4발씩), K10 전면 컨베이어,
K105A1 6×6 트럭+105mm 후방 사격, 레드백 보기륜 6개, 소형전술차량 4×4"""
import math, bpy
from mathutils import Vector, Matrix
import assets_bpy as A
from assets_bpy import box, cyl, empty, mat, camo, lerp, ease
import assets_ground as G
from assets_ground import run, orbit, wheels, tracked, skirts, spin_wheels, recoil, drive_cam
import assets_air as AIR

R = math.radians

def _M():
    M = {**AIR._m(), **G._mats()}
    M.update(U=camo("camo_u", scale=3.0), SKIN=mat((0.55, 0.42, 0.32), 0.7), HELM=mat((0.16, 0.19, 0.10), 0.6),
             BOOT=mat((0.04, 0.04, 0.035), 0.8), OD2=mat((0.20, 0.23, 0.13), 0.65), SAND=mat((0.50, 0.45, 0.32), 0.7),
             ENEMY=mat((0.22, 0.23, 0.21), 0.7), BRASS=mat((0.70, 0.55, 0.22), 0.35, 0.8))
    return M

# ---------------- 공통 부품 ----------------
def rod(name, p0, p1, r, m, par=None):
    """두 점을 잇는 각진 막대 (다리·팔·삼각대)"""
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0; L = d.length
    return box(name, tuple((p0 + p1) / 2), (r, r, L), m, par, rot=(0, math.acos(max(-1, min(1, d.z / L))), math.atan2(d.y, d.x)), bevel=0)

def soldier(name, par, x, y, M, pose="sit", z0=0.0, reach=(0.45, 0.0, 0.55)):
    """단순화 병사: sit(삼각대 의자에 앉음) / kneel(무릎 쏴). +X를 바라봄. 반환: 회전용 empty"""
    s = empty(name, (x, y, z0), par); U = M["U"]
    hip = (x, y, z0 + (0.55 if pose == "sit" else 0.45))
    for k in (-1, 1):
        yy = y + k * 0.12
        if pose == "sit":
            rod(f"{name}th{k}", (x, yy, hip[2]), (x + 0.42, yy, hip[2]), 0.15, U, s)
            rod(f"{name}sh{k}", (x + 0.42, yy, hip[2]), (x + 0.45, yy, z0 + 0.06), 0.13, U, s)
            box(f"{name}bt{k}", (x + 0.5, yy, z0 + 0.05), (0.26, 0.12, 0.1), M["BOOT"], s, bevel=0)
        elif k < 0:  # 무릎 꿇은 다리
            rod(f"{name}th{k}", (x, yy, hip[2]), (x + 0.1, yy, z0 + 0.08), 0.15, U, s)
            rod(f"{name}sh{k}", (x + 0.1, yy, z0 + 0.08), (x - 0.35, yy, z0 + 0.08), 0.13, U, s)
        else:  # 세운 다리
            rod(f"{name}th{k}", (x, yy, hip[2]), (x + 0.4, yy, hip[2] - 0.02), 0.15, U, s)
            rod(f"{name}sh{k}", (x + 0.4, yy, hip[2] - 0.02), (x + 0.4, yy, z0 + 0.06), 0.13, U, s)
            box(f"{name}bt{k}", (x + 0.45, yy, z0 + 0.05), (0.26, 0.12, 0.1), M["BOOT"], s, bevel=0)
    sh = (x + 0.12, y, hip[2] + 0.55)
    rod(f"{name}tor", hip, sh, 0.34, U, s)
    box(f"{name}vest", (x + 0.1, y, hip[2] + 0.3), (0.3, 0.38, 0.4), M["OD2"], s, bevel=0.03)
    cyl(f"{name}hd", (sh[0] + 0.03, y, sh[2] + 0.15), 0.1, 0.2, M["SKIN"], "Z", s, verts=10)
    cyl(f"{name}hl", (sh[0] + 0.02, y, sh[2] + 0.27), 0.14, 0.13, M["HELM"], "Z", s, verts=12, r2=0.09)
    hand = (x + reach[0], y + reach[1], hip[2] + reach[2])
    for k in (-1, 1):
        el = (x + 0.28, y + k * 0.2, hip[2] + 0.3)
        rod(f"{name}ua{k}", (sh[0], y + k * 0.2, sh[2] - 0.05), el, 0.09, U, s)
        rod(f"{name}fa{k}", el, (hand[0], hand[1] + k * 0.08, hand[2]), 0.08, U, s)
    return s

def mini_msl(name, x, y, z, L, r, par, M, body="WH", d=1, fl=1.2):
    """+X(d=1) 또는 -X(d=-1)를 향한 미사일 + 꺼둔 불꽃. 반환 empty (k['flame'] 목록은 empty['fl']에 이름으로)"""
    e = empty(name, (x, y, z), par); B = M[body]
    cyl(f"{name}b", (x, y, z), r, L * 0.82, B, "X", e, verts=14)
    cyl(f"{name}n", (x + d * L * 0.5, y, z), r if d > 0 else r * 0.15, L * 0.18, B, "X", e, verts=14, r2=r * 0.15 if d > 0 else r)
    for i in range(4):
        a = i * math.pi / 2
        box(f"{name}f{i}", (x - d * L * 0.36, y + math.cos(a) * r * 1.6, z + math.sin(a) * r * 1.6), (L * 0.12, 0.02 + abs(math.cos(a)) * r * 1.4, 0.02 + abs(math.sin(a)) * r * 1.4), M["DK"], e, bevel=0)
    tx = x - d * L * 0.41
    f1 = cyl(f"{name}fl", (tx - d * fl / 2, y, z), r * (0.15 if d > 0 else 1.1), fl, M["FL1"], "X", e, verts=12, r2=r * (1.1 if d > 0 else 0.15))
    f2 = cyl(f"{name}fc", (tx - d * fl * 0.28, y, z), r * (0.1 if d > 0 else 0.8), fl * 0.55, M["FL2"], "X", e, verts=12, r2=r * (0.8 if d > 0 else 0.1))
    for f in (f1, f2): f.hide_render = True
    e["fl"] = [f1.name, f2.name]; e["L"] = L
    return e

def flames(e, on, t):
    fl = [bpy.data.objects[n] for n in e["fl"]]
    for f in fl: f.hide_render = not on
    if on: AIR.flicker(fl, t, 0.2)

def muzzle_flash(name, x, y, z, par, M, d=1, L=0.9, r=0.35):
    """포구 섬광(원뿔 2겹, 기본 숨김)"""
    a = cyl(name, (x + d * L / 2, y, z), r * (0.1 if d > 0 else 1), L, M["FL1"], "X", par, verts=10, r2=r * (1 if d > 0 else 0.1))
    b = cyl(name + "c", (x + d * L * 0.3, y, z), r * (0.06 if d > 0 else 0.6), L * 0.6, M["FL2"], "X", par, verts=10, r2=r * (0.6 if d > 0 else 0.06))
    for o in (a, b): o.hide_render = True
    return [a, b]

def hide_tree(e, hidden):
    for c in e.children_recursive:
        if c.name not in e.get("fl", ()): c.hide_render = hidden

def show(objs, on):
    for o in objs: o.hide_render = not on

def fly_out(k, key, t, t0, acc=60.0, v0=8.0, far=160):
    """발사관(부모) 축을 따라 미사일 가속. 부모 기준 이동 → 세계 경로를 연기로 남김"""
    rk = k[key]; d = k.get("dir", 1); L = rk["L"]
    dist = lambda tau: 0.0 if tau < t0 else v0 * (tau - t0) + acc * (tau - t0) ** 2
    rk.location = Vector(rk["loc0"]) + Vector((d * dist(t), 0, 0))
    hide_tree(rk, dist(t) > far); flames(rk, t >= t0 and dist(t) < far, t)
    bpy.context.view_layer.update()
    Mw = rk.parent.matrix_world @ rk.matrix_parent_inverse
    smoke_path(k, lambda tau: Mw @ (Vector(rk["loc0"]) + Vector((d * (dist(tau) - L * 0.55), 0, 0))), t, t0)

def smoke_path(k, path, t, t0, dt=0.018, grow=0.9, r0=0.45):
    for i, s in enumerate(k["smoke"]):
        tau = t - i * dt
        if tau < t0: s.location = (0, 0, -60); continue
        s.location = path(tau); g = r0 + grow * (i * dt); s.scale = (g, g, g)

def prep_msl(k, key, d=1):
    k[key]["loc0"] = tuple(k[key].location); k["dir"] = d

def k200_hull(root, M, L=6.6, W=3.0, n=6, wr=0.3, top=1.85):
    """K200 계열 장갑 차체(비호·천마 공용, 형태 단순화). 회전 부품 목록 반환"""
    C = M["C"]; yc = W / 2 - 0.25
    zb = 2 * wr + 0.24
    box("hull", (-0.2, 0, (zb + top) / 2), (L - 0.7, W, top - zb), C, root, bevel=0.08)
    box("glacis", (L / 2 - 0.55, 0, zb + 0.45), (1.2, W, 0.75), C, root, rot=(0, R(58), 0), bevel=0.05)
    box("deck", (-0.4, 0, top + 0.02), (L - 1.4, W - 0.2, 0.05), C, root)
    for s in (-1, 1):
        box(f"fend{s}", (0.0, s * (yc + 0.12), zb + 0.02), (L - 0.3, 0.78, 0.06), C, root)
        box(f"hl{s}", (L / 2 - 0.25, s * (W / 2 - 0.25), zb + 0.25), (0.1, 0.22, 0.12), M["LAMP"], root)
        box(f"tool{s}", (0.8, s * (W / 2 + 0.03), top - 0.3), (1.6, 0.06, 0.12), M["DK"], root, bevel=0)
    box("dhatch", (L / 2 - 1.6, 0.8, top + 0.06), (0.6, 0.6, 0.06), M["DK"], root)
    return tracked(root, M, L, yc, n, wr, L / 2 - 0.45, -L / 2 + 0.4)

# ================= 비호복합 (30mm 쌍열 + 신궁 2발×좌우) =================
def build_biho():
    M = _M(); C, DK = M["C"], M["DK"]
    root = empty("biho", (0, 0, 0)); spin = k200_hull(root, M, 6.8, 3.0, 6, 0.3)
    tur = empty("tur", (-0.6, 0, 1.85), root)
    cyl("ring", (-0.6, 0, 1.92), 1.1, 0.12, DK, "Z", tur, verts=24)
    box("t_body", (-0.7, 0, 2.38), (2.8, 2.1, 0.9), C, tur, bevel=0.08)
    box("t_nose", (0.75, 0, 2.3), (0.6, 1.9, 0.7), C, tur, rot=(0, R(-28), 0), bevel=0.05)
    box("t_bust", (-2.25, 0, 2.4), (0.5, 1.9, 0.7), C, tur, bevel=0.05)
    box("eo", (0.2, -0.45, 2.98), (0.55, 0.45, 0.38), C, tur); box("eo_g", (0.48, -0.45, 2.98), (0.03, 0.34, 0.24), M["GLASS"], tur, bevel=0)
    rad = empty("radar", (-1.5, 0, 2.83), tur)
    cyl("r_post", (-1.5, 0, 3.05), 0.09, 0.45, DK, "Z", rad, verts=10)
    box("r_ant", (-1.5, 0, 3.5), (0.22, 1.7, 0.6), DK, rad, rot=(0, R(-15), 0), bevel=0.03)
    box("r_face", (-1.39, 0, 3.52), (0.02, 1.55, 0.48), mat((0.12, 0.13, 0.11), 0.5), rad, rot=(0, R(-15), 0), bevel=0)
    gun = empty("gun", (0.2, 0, 2.35), tur); fl, bars, muz = [], [], []
    for s in (-1, 1):
        box(f"g_house{s}", (0.25, s * 1.3, 2.35), (1.5, 0.42, 0.5), C, gun, bevel=0.05)
        bar = empty(f"bar{s}", (1.0, s * 1.3, 2.35), gun); bars.append(bar)
        cyl(f"barrel{s}", (2.45, s * 1.3, 2.35), 0.06, 2.9, DK, "X", bar, verts=10)
        cyl(f"brake{s}", (3.85, s * 1.3, 2.35), 0.09, 0.22, DK, "X", bar, verts=10)
        m = empty(f"muz{s}", (3.98, s * 1.3, 2.35), bar); muz.append(m)
        fl += muzzle_flash(f"mf{s}", 3.98, s * 1.3, 2.35, bar, M, 1, 1.1, 0.3)
        box(f"pod{s}", (0.6, s * 1.42, 2.97), (1.7, 0.3, 0.52), M["OD2"], gun, bevel=0.03)  # 신궁 발사관 2발(위아래)
        for j in (0, 1): cyl(f"cap{s}{j}", (1.46, s * 1.42, 2.84 + j * 0.26), 0.1, 0.04, M["WH"], "X", gun, verts=12)
    return dict(root=root, tur=tur, gun=gun, radar=rad, bars=bars, flash=fl, muzzle=muz[1], muzzle2=muz[0], spin=spin)

def biho_hook(k, t):
    k["radar"].rotation_euler[2] = t * 3.2
    k["tur"].rotation_euler[2] = R(-18) * math.sin(t * 1.1); k["gun"].rotation_euler[1] = -R(18) * ease(t / 2.2)
    return {}

BURSTS = ((1.3, 1.95), (2.4, 3.05))
def biho_fire(k, t):
    k["radar"].rotation_euler[2] = t * 3.2
    k["tur"].rotation_euler[2] = R(35) * ease(t / 1.1); k["gun"].rotation_euler[1] = -R(32) * ease(t / 1.2)
    on = any(a <= t < b for a, b in BURSTS); f = int(round(t * A.FPS3D))
    for i, b in enumerate(k["bars"]): b.location.x = -0.12 if on and (f + i) % 2 == 0 else 0.0
    show(k["flash"][:2], on and f % 2 == 0); show(k["flash"][2:], on and f % 2 == 1)
    return {"fire": on}

# ================= 천마 (발사관 4×좌우 + 탐지·추적 레이더) =================
def build_chunma():
    M = _M(); C, DK = M["C"], M["DK"]
    root = empty("chunma", (0, 0, 0)); spin = k200_hull(root, M, 7.0, 3.1, 6, 0.32, top=1.9)
    tur = empty("tur", (-0.5, 0, 1.9), root)
    box("t_body", (-0.6, 0, 2.5), (2.6, 1.9, 1.15), C, tur, bevel=0.08)
    box("t_nose", (0.85, 0, 2.4), (0.6, 1.7, 0.9), C, tur, rot=(0, R(-20), 0), bevel=0.05)
    trk = empty("trk", (1.2, 0, 2.55), tur)
    cyl("trk_d", (1.25, 0, 2.62), 0.42, 0.14, DK, "X", trk, verts=20); cyl("trk_f", (1.33, 0, 2.62), 0.34, 0.03, mat((0.14, 0.15, 0.13), 0.5), "X", trk, verts=20)
    box("eo", (0.9, 0.62, 3.0), (0.45, 0.35, 0.32), C, tur); box("eo_g", (1.13, 0.62, 3.0), (0.03, 0.26, 0.2), M["GLASS"], tur, bevel=0)
    rad = empty("radar", (-1.0, 0, 3.08), tur)
    cyl("r_mast", (-1.0, 0, 3.3), 0.12, 0.5, DK, "Z", rad, verts=10)
    box("r_ant", (-1.0, 0, 3.75), (0.25, 2.0, 0.55), DK, rad, rot=(0, R(-12), 0), bevel=0.03)
    box("r_face", (-0.88, 0, 3.77), (0.02, 1.85, 0.44), mat((0.12, 0.13, 0.11), 0.5), rad, rot=(0, R(-12), 0), bevel=0)
    laus = []
    for s in (-1, 1):
        lau = empty(f"lau{s}", (0.2, s * 1.55, 2.5), tur); laus.append(lau)
        box(f"l_arm{s}", (-0.1, s * 1.08, 2.5), (0.5, 0.3, 0.3), DK, tur)
        for i in range(2):
            for j in range(2):
                yy, zz = s * (1.39 + j * 0.33), 2.33 + i * 0.34
                box(f"can{s}{i}{j}", (-0.1, yy, zz), (2.5, 0.31, 0.31), M["OD2"], lau, bevel=0.02)
                cyl(f"ccap{s}{i}{j}", (1.16, yy, zz), 0.12, 0.03, M["WH"], "X", lau, verts=12)
    rk = mini_msl("msl", 0.0, 1.72, 2.67, 2.3, 0.08, laus[1], M)
    k = dict(root=root, tur=tur, radar=rad, laus=laus, msl=rk, can=bpy.data.objects["ccap111"], spin=spin)
    AIR.smoke(k, 70, M, 0.3); prep_msl(k, "msl"); return k

def chunma_hook(k, t):
    k["radar"].rotation_euler[2] = t * 3.0
    for l in k["laus"]: l.rotation_euler[1] = -R(22) * ease((t - 0.3) / 1.8)
    k["tur"].rotation_euler[2] = R(15) * ease(t / 3); fly_out(k, "msl", t, 99)
    return {}

def chunma_fire(k, t):
    k["radar"].rotation_euler[2] = t * 3.0; k["tur"].rotation_euler[2] = R(25) * ease(t / 1.2)
    for l in k["laus"]: l.rotation_euler[1] = -R(30) * ease(t / 1.2)
    fly_out(k, "msl", t, 1.5, acc=45, v0=6); k["can"].hide_render = t >= 1.5
    return {"ign": t >= 1.5}

# ================= 신궁 (삼각대 발사기 + 앉은 사수) =================
def tripod(nm, par, M, h=1.0, rad=0.62, seat=None):
    for i, a in enumerate((R(0), R(120), R(240))):
        rod(f"{nm}leg{i}", (math.cos(a) * rad, math.sin(a) * rad, 0.02), (0, 0, h), 0.05, M["DK"], par)
        box(f"{nm}foot{i}", (math.cos(a) * rad, math.sin(a) * rad, 0.02), (0.12, 0.12, 0.03), M["DK"], par, bevel=0)
    cyl(f"{nm}head", (0, 0, h + 0.03), 0.09, 0.12, M["DK"], "Z", par, verts=12)
    if seat:
        rod(f"{nm}sarm", (0, 0, h - 0.05), (-0.55, 0, 0.55), 0.05, M["DK"], seat)  # 의자는 발사기와 함께 돈다
        box(f"{nm}seat", (-0.55, 0, 0.53), (0.36, 0.34, 0.06), M["BOOT"], seat, bevel=0.02)

def build_shingung():
    M = _M(); root = empty("shingung", (0, 0, 0))
    trav = empty("trav", (0, 0, 1.05), root); tripod("sg", root, M, 1.0, seat=trav)
    elev = empty("elev", (0, 0, 1.15), trav)
    box("yoke", (0, 0, 1.12), (0.16, 0.3, 0.12), M["DK"], trav, bevel=0)
    cyl("tube", (0.15, 0, 1.2), 0.06, 1.7, M["OD2"], "X", elev, verts=14)
    cyl("tcap", (1.0, 0, 1.2), 0.068, 0.06, M["DK"], "X", elev, verts=14); cyl("tcap2", (-0.7, 0, 1.2), 0.068, 0.06, M["DK"], "X", elev, verts=14)
    box("sight", (-0.05, 0.14, 1.27), (0.28, 0.1, 0.14), M["DK"], elev, bevel=0.02)
    box("sight_g", (-0.2, 0.14, 1.27), (0.02, 0.07, 0.08), M["GLASS"], elev, bevel=0)
    box("iff", (0.55, -0.14, 1.27), (0.02, 0.26, 0.26), M["DK"], elev, bevel=0)  # 피아식별 안테나(격자판 단순화)
    for g in range(3): box(f"iffg{g}", (0.55, -0.14, 1.19 + g * 0.08), (0.025, 0.26, 0.015), M["STEEL"], elev, bevel=0)
    box("bcu", (-0.45, 0, 1.11), (0.22, 0.12, 0.12), M["OD2"], elev, bevel=0.02)  # 전지·냉각부
    box("grip", (-0.25, 0, 1.08), (0.06, 0.06, 0.14), M["BOOT"], elev, bevel=0)
    gun = soldier("sgman", trav, -0.62, 0.0, M, "sit", z0=0.0, reach=(0.36, 0.0, 0.52))
    rk = mini_msl("msl", 0.25, 0, 1.2, 1.5, 0.045, elev, M, fl=0.7)
    k = dict(root=root, trav=trav, elev=elev, msl=rk, man=gun, front=bpy.data.objects["tcap"])
    AIR.smoke(k, 70, M, 0.1); prep_msl(k, "msl"); return k

def shingung_hook(k, t):
    k["elev"].rotation_euler[1] = -R(14); k["trav"].rotation_euler[2] = R(6) * math.sin(t * 1.2); fly_out(k, "msl", t, 99)
    return {}

SG_FIRE = 2.3
def shingung_aim(k, t):
    u = ease(t / 2.0)
    k["trav"].rotation_euler[2] = R(-28 + 40 * u) + (R(1.2) * math.sin(t * 9) if t < 2.0 else 0)
    k["elev"].rotation_euler[1] = -R(12 + 16 * u)
    fly_out(k, "msl", t, SG_FIRE, acc=40, v0=12, far=120)
    return {"ign": t >= SG_FIRE, "lock": 1.6 <= t < SG_FIRE}

# ================= 현궁 (삼각대 발사기 + 상부 공격 궤적) =================
def build_hyungung(target=False):
    M = _M(); root = empty("hyungung", (0, 0, 0))
    trav = empty("trav", (0, 0, 0.75), root); tripod("hg", root, M, 0.7, 0.55)
    elev = empty("elev", (0, 0, 0.85), trav)
    box("cradle", (0, 0, 0.8), (0.4, 0.3, 0.12), M["DK"], trav, bevel=0)
    cyl("tube", (0.2, 0, 0.92), 0.095, 1.5, M["OD2"], "X", elev, verts=16)
    cyl("tcap", (0.96, 0, 0.92), 0.105, 0.07, M["DK"], "X", elev, verts=16); cyl("tcap2", (-0.56, 0, 0.92), 0.105, 0.07, M["DK"], "X", elev, verts=16)
    box("cu", (-0.1, 0.24, 0.98), (0.42, 0.22, 0.26), M["OD2"], elev, bevel=0.03)  # 조준·사격통제기 (단순화)
    box("cu_g", (0.12, 0.24, 1.0), (0.02, 0.16, 0.14), M["GLASS"], elev, bevel=0)
    box("cu_e", (-0.33, 0.24, 1.0), (0.06, 0.12, 0.1), M["BOOT"], elev, bevel=0)
    soldier("hgman", root, -0.75, 0.25, M, "kneel", reach=(0.4, -0.02, 0.48))
    rk = mini_msl("msl", 0.3, 0, 0.92, 1.25, 0.075, None if target else elev, M, fl=0.8)
    k = dict(root=root, trav=trav, elev=elev, msl=rk, front=bpy.data.objects["tcap"])
    if target:
        tk = empty("tank", (TK_X, 0, 0))
        box("tk_hull", (TK_X, 0, 1.1), (6.4, 3.2, 1.0), M["ENEMY"], tk, bevel=0.08)
        box("tk_gl", (TK_X + 3.3, 0, 1.0), (0.9, 3.2, 0.7), M["ENEMY"], tk, rot=(0, R(40), 0), bevel=0.05)
        A.ground((0.12, 0.14, 0.07)).location.x = TK_X  # 표적 쪽 지면 연장
        for s in (-1, 1): box(f"tk_tr{s}", (TK_X, s * 1.3, 0.45), (6.6, 0.62, 0.85), M["RUB"], tk, bevel=0.25)
        cyl("tk_tur", (TK_X - 0.4, 0, 1.95), 1.4, 0.75, M["ENEMY"], "Z", tk, verts=20, r2=1.05)
        cyl("tk_gun", (TK_X + 2.4, 0, 2.0), 0.08, 4.4, M["ENEMY"], "X", tk, verts=10)
        k["tank"] = empty("tk_top", (TK_X - 0.4, 0, 2.35))
        k["boom"] = AIR.sph("boom", (0, 0, 0), 1.0, (1, 1, 1), mat((1.0, 0.42, 0.12), 0.5, 0, 3.0), None); k["boom"].location = (0, 0, -60)
        AIR.smoke(k, 80, M, 0.25)
    return k

TK_X = 24.0
HG_T0, HG_T1 = 0.5, 3.0
def hg_path(u):
    """상부 공격: 떠오른 뒤 높이 날다 전차 지붕으로 급강하 (3차 베지어, 개념 궤적)"""
    P = [Vector((0.95, 0, 1.15)), Vector((6, 0, 13)), Vector((TK_X - 5, 0, 15)), Vector((TK_X - 0.4, 0, 2.4))]
    v = 1 - u
    return P[0] * v ** 3 + P[1] * 3 * v * v * u + P[2] * 3 * v * u * u + P[3] * u ** 3

def hg_u(t): return max(0.0, min(1.0, (t - HG_T0) / (HG_T1 - HG_T0))) ** 0.9

def hyungung_hook(k, t):
    k["elev"].rotation_euler[1] = -R(8); k["trav"].rotation_euler[2] = R(4) * math.sin(t * 1.3)
    return {}

def hyungung_top(k, t):
    k["elev"].rotation_euler[1] = -R(12)
    u = hg_u(t); p = hg_path(u); q = hg_path(min(1, u + 0.01)); d = q - p
    rk = k["msl"]; rk.location = p if t >= HG_T0 else Vector((0.25, 0, 0.98))
    if t >= HG_T0: rk.rotation_euler = (0, -math.atan2(d.z, d.x), 0)
    else: rk.rotation_euler = (0, -R(12), 0)
    hit = t >= HG_T1; hide_tree(rk, hit); flames(rk, HG_T0 <= t < HG_T1, t)
    smoke_path(k, lambda tau: hg_path(hg_u(min(tau, HG_T1))), min(t, HG_T1), HG_T0, dt=0.03, grow=0.35, r0=0.4)
    b = k.get("boom")
    if b:
        g = (t - HG_T1) if hit else 0
        b.location = (TK_X - 0.4, 0, 2.4 + g * 1.5) if hit else (0, 0, -60); s = 0.3 + 3.5 * min(g, 0.6) ** 0.7; b.scale = (s, s, s * 0.8)
    return {"ign": t >= HG_T0, "hit": hit, "msl": rk}

def hg_cam(t):
    """발사기 근접 → 옆에서 본 전체 궤적으로 빠짐"""
    u = ease((t - 0.35) / 1.3)
    return lerp((-3.2, -5.5, 1.6), (12, -27, 6.5), u), lerp((0.3, 0, 1.0), (12, 0, 7.5), u), 30 - 14 * u

# ================= PAC-3 발사대 (견인 트럭 + 반트레일러, 캐니스터 4개) =================
def build_pac3():
    M = _M(); C, DK, ST = M["SAND"], M["DK"], M["STEEL"]
    TC = mat((0.30, 0.31, 0.20), 0.7)
    root = empty("pac3", (0, 0, 0))
    # 견인 트럭 (8×8)
    box("tr_frame", (4.9, 0, 1.0), (5.6, 1.6, 0.35), DK, root, bevel=0.02)
    box("cab", (6.55, 0, 2.05), (1.75, 2.45, 1.5), TC, root, bevel=0.08)
    box("hood", (7.75, 0, 1.55), (0.8, 2.35, 0.9), TC, root, bevel=0.06)
    box("grille", (8.17, 0, 1.55), (0.03, 1.6, 0.6), DK, root, bevel=0)
    box("wind", (7.44, 0, 2.4), (0.04, 2.1, 0.55), M["GLASS"], root, bevel=0)
    for s in (-1, 1):
        box(f"swin{s}", (6.6, s * 1.23, 2.4), (0.9, 0.03, 0.5), M["GLASS"], root, bevel=0)
        box(f"hl{s}", (8.18, s * 0.95, 1.25), (0.05, 0.22, 0.14), M["LAMP"], root)
        box(f"fend{s}", (6.3, s * 1.15, 1.45), (3.4, 0.3, 0.08), TC, root)
        box(f"tank{s}", (4.7, s * 1.0, 1.25), (1.0, 0.45, 0.5), TC, root)
    box("fifth", (3.0, 0, 1.25), (1.2, 1.4, 0.12), DK, root)
    spin = wheels(root, M, (7.4, 5.9, 3.7, 2.3), 1.05, 0.6, 0.42)
    # 반트레일러
    box("goose", (2.4, 0, 1.6), (2.0, 2.2, 0.35), TC, root, bevel=0.04)
    box("bed", (-2.4, 0, 1.3), (8.0, 2.5, 0.3), TC, root, bevel=0.04)
    box("gen", (1.0, 0, 1.95), (1.1, 2.1, 0.95), TC, root, bevel=0.05)  # 발전기·장비함
    box("gen_v", (0.44, 0, 2.0), (0.03, 1.6, 0.5), DK, root, bevel=0)
    for s in (-1, 1):
        box(f"jack{s}", (1.6, s * 1.15, 0.75), (0.2, 0.2, 0.9), ST, root, bevel=0)
        box(f"jfoot{s}", (1.6, s * 1.15, 0.33), (0.4, 0.4, 0.06), DK, root, bevel=0)
        box(f"rjack{s}", (-6.1, s * 1.15, 0.75), (0.2, 0.2, 0.9), ST, root, bevel=0)
        box(f"rjfoot{s}", (-6.1, s * 1.15, 0.33), (0.4, 0.4, 0.06), DK, root, bevel=0)
    spin += wheels(root, M, (-4.1, -5.3), 1.0, 0.55, 0.4)
    # 발사기: 앞쪽 아래 축을 중심으로 뒤 끝이 들림 (발사구는 트레일러 뒤쪽)
    elev = empty("elev", (0.2, 0, 1.55), root)
    box("l_base", (-2.5, 0, 1.6), (5.4, 2.3, 0.12), DK, elev, bevel=0)
    for s in (-1, 1): rod(f"ram{s}", (-0.3, s * 0.9, 1.45), (-1.8, s * 0.9, 1.62), 0.12, ST, elev)
    for i in range(2):
        for j in range(2):
            y, z = (j - 0.5) * 1.12, 2.08 + i * 0.86
            box(f"can{i}{j}", (-2.6, y, z), (5.6, 1.08, 0.84), TC, elev, bevel=0.03)
            for b in range(3): box(f"cband{i}{j}{b}", (-0.6 - b * 2.0, y, z), (0.06, 1.12, 0.88), DK, elev, bevel=0)
            for p in range(2):
                for q in range(2):  # PAC-3는 캐니스터 하나에 4발 → 뒤 끝 마개 2×2
                    cyl(f"cc{i}{j}{p}{q}", (-5.42, y + (p - 0.5) * 0.5, z + (q - 0.5) * 0.4), 0.17, 0.04, M["WH"], "X", elev, verts=12)
    rk = mini_msl("msl", -2.85, 0.81, 3.14, 5.0, 0.13, elev, M, d=-1, fl=2.4)
    k = dict(root=root, elev=elev, msl=rk, pod=bpy.data.objects["cc1100"], cab=bpy.data.objects["cab"], spin=spin)
    AIR.smoke(k, 70, M, 0.4); prep_msl(k, "msl", d=-1); return k

PAC_EL = 38
def pac3_hook(k, t):
    k["elev"].rotation_euler[1] = R(PAC_EL); fly_out(k, "msl", t, 99)
    return {}

PAC_FIRE = 2.45
def pac3_raise(k, t):
    k["elev"].rotation_euler[1] = R(PAC_EL) * ease((t - 0.2) / 1.8)
    fly_out(k, "msl", t, PAC_FIRE, acc=70, v0=10)
    return {"ign": t >= PAC_FIRE}

# ================= K10 탄약운반장갑차 (K9 차대 + 전면 컨베이어) =================
def build_k10(x0=0.0):
    M = _M(); C, DK, ST = M["C"], M["DK"], M["STEEL"]
    root = empty("k10", (x0, 0, 0))
    box("hull", (x0, 0, 1.05), (7.2, 3.3, 1.1), C, root, bevel=0.08)
    box("glacis", (x0 + 3.75, 0, 1.25), (0.9, 3.3, 0.7), C, root, rot=(0, R(32), 0), bevel=0.06)
    spin = tracked(root, M, 7.4, 1.45, 7, 0.38, x0 + 3.45, x0 - 3.3)
    skirts(root, M, 7.0, 1.72, 1.05, 0.55, x=x0)
    box("box", (x0 - 0.75, 0, 2.45), (5.7, 3.2, 1.75), C, root, bevel=0.1)  # 탄약 적재함(상부 구조)
    for s in (-1, 1):
        for q in range(4): box(f"bseam{s}{q}", (x0 - 3.0 + q * 1.45, s * 1.61, 2.45), (0.03, 0.02, 1.55), DK, root, bevel=0)
        box(f"hl{s}", (x0 + 3.9, s * 1.3, 1.45), (0.12, 0.28, 0.16), M["LAMP"], root)
        for q in range(3): cyl(f"smk{s}{q}", (x0 + 1.6, s * (1.35 + q * 0.07), 3.35 + q * 0.05), 0.07, 0.3, DK, "X", root, verts=8)
    box("drv", (x0 + 2.75, -0.9, 1.75), (1.3, 1.1, 0.45), C, root, bevel=0.05)
    box("dvb", (x0 + 3.4, -0.9, 1.82), (0.04, 0.6, 0.12), M["GLASS"], root, bevel=0)
    box("chouse", (x0 + 2.55, 0.65, 2.35), (1.0, 1.4, 1.1), C, root, bevel=0.06)  # 컨베이어 장갑 덮개
    box("cdoor", (x0 + 3.06, 0.65, 2.45), (0.04, 1.0, 0.6), DK, root, bevel=0)
    for ay in (-1.2, 1.2): cyl(f"ant{ay}", (x0 - 3.2, ay, 4.0), 0.02, 1.4, DK, "Z", root, verts=6)
    box("rcws", (x0 - 1.8, -0.8, 3.5), (0.7, 0.6, 0.35), C, root)
    conv = empty("conv", (x0 + 2.9, 0.65, 2.45), root)
    box("c_beam", (x0 + 2.9 + 2.6, 0.65, 2.45), (5.2, 0.75, 0.3), C, conv, bevel=0.03)
    box("c_belt", (x0 + 2.9 + 2.6, 0.65, 2.62), (5.2, 0.6, 0.04), M["RUB"], conv, bevel=0)
    for s in (-1, 1): box(f"c_rail{s}", (x0 + 2.9 + 2.6, 0.65 + s * 0.36, 2.72), (5.2, 0.05, 0.22), DK, conv, bevel=0)
    conv.scale.x = 0.05
    shells = []
    for i in range(6):
        e = empty(f"sh{i}", (0, 0, 0), root)
        cyl(f"shb{i}", (0, 0, 0), 0.08, 0.55, M["OD2"], "Y", e, verts=12); cyl(f"shn{i}", (0, 0.36, 0), 0.08, 0.18, M["OD2"], "Y", e, verts=12, r2=0.015)
        cyl(f"shr{i}", (0, -0.2, 0), 0.085, 0.05, M["BRASS"], "Y", e, verts=12); e.hide_render = True
        for c in e.children: c.hide_render = True
        shells.append(e)
    return dict(root=root, conv=conv, shells=shells, x0=x0, tip=empty("tip", (x0 + 8.1, 0.65, 2.7), conv), spin=spin)

def k10_hook(k, t):
    k["conv"].scale.x = 0.05 + 0.1 * ease((t - 1.5) / 1.5)
    return {}

CONV_A = R(-4)
def k10_feed(k, t):
    u = ease((t - 0.2) / 1.2); c = k["conv"]; c.scale.x = 0.05 + 0.95 * u; c.rotation_euler[1] = CONV_A * u
    L = 5.2 * c.scale.x; o = Vector((k["x0"] + 3.2, 0.65, 2.72))
    dvec = Vector((math.cos(-CONV_A), 0, math.sin(-CONV_A)))
    for i, e in enumerate(k["shells"]):
        s = (t - 1.4) * 2.2 - i * 0.95; on = t > 1.4 and 0 <= s <= L - 0.4
        e.location = o + dvec * max(0, s); e.hide_render = not on
        for ch in e.children: ch.hide_render = not on
    return {"tip": k["tip"]}

def k10_pair():
    k = build_k10(-11.7); k9 = A.build_k9(); k9["tur"].rotation_euler[2] = 0
    k["k9"] = k9["tur"]; return k

# ================= 레드백 (보기륜 6개, 30mm 포탑, 후방 램프) =================
def build_redback():
    M = _M(); C, DK, ST = M["C"], M["DK"], M["STEEL"]
    IN = mat((0.36, 0.40, 0.33), 0.7); SEAT = mat((0.12, 0.13, 0.10), 0.8)
    root = empty("redback", (0, 0, 0))
    spin = tracked(root, M, 7.2, 1.35, 6, 0.36, 3.3, -3.25)
    box("hull_f", (1.4, 0, 1.45), (4.4, 3.3, 1.3), C, root, bevel=0.08)
    box("nose", (3.75, 0, 1.3), (1.1, 3.3, 1.0), C, root, rot=(0, R(42), 0), bevel=0.05)
    box("eng_g", (2.6, 0.95, 2.12), (1.4, 0.9, 0.05), DK, root, bevel=0)  # 엔진 그릴
    box("floor", (-1.9, 0, 0.85), (2.8, 3.1, 0.1), IN, root, bevel=0)
    box("roof", (-1.9, 0, 2.06), (2.8, 3.3, 0.12), C, root, bevel=0.03)
    for s in (-1, 1):
        box(f"wall{s}", (-1.9, s * 1.6, 1.45), (2.8, 0.1, 1.3), C, root, bevel=0)
        box(f"iwall{s}", (-1.9, s * 1.53, 1.45), (2.7, 0.04, 1.15), IN, root, bevel=0)
        box(f"post{s}", (-3.32, s * 1.38, 1.45), (0.16, 0.5, 1.3), C, root, bevel=0.03)
        box(f"bench{s}", (-1.9, s * 1.0, 1.1), (2.5, 0.45, 0.12), SEAT, root, bevel=0)
        box(f"back{s}", (-1.9, s * 1.35, 1.45), (2.5, 0.1, 0.6), SEAT, root, bevel=0)
        box(f"hl{s}", (4.05, s * 1.3, 1.5), (0.08, 0.24, 0.12), M["LAMP"], root)
    box("bulk", (-0.48, 0, 1.45), (0.06, 3.1, 1.2), IN, root, bevel=0)
    box("lintel", (-3.32, 0, 2.0), (0.16, 3.3, 0.2), C, root, bevel=0)
    skirts(root, M, 7.0, 1.75, 1.3, 0.8, x=0.1, segs=5)
    ramp = empty("ramp", (-3.4, 0, 0.82), root)
    box("ramp_p", (-3.42, 0, 1.43), (0.12, 2.3, 1.22), C, ramp, bevel=0.03)
    for g in range(4): box(f"rg{g}", (-3.35, -0.75 + g * 0.5, 1.43), (0.04, 0.06, 1.05), DK, ramp, bevel=0)
    tur = empty("tur", (0.2, 0, 2.1), root)
    box("t_body", (-0.1, 0, 2.45), (2.7, 2.3, 0.7), C, tur, bevel=0.06)
    for s in (-1, 1): box(f"t_ch{s}", (1.25, s * 0.6, 2.42), (0.9, 1.0, 0.6), C, tur, rot=(0, 0, s * R(-28)), bevel=0.05)
    box("t_bust", (-1.6, 0, 2.5), (0.6, 2.1, 0.55), C, tur, bevel=0.04)
    box("spike", (-0.3, 1.4, 2.62), (1.5, 0.38, 0.5), M["OD2"], tur, bevel=0.03)  # 대전차미사일 발사기(2발)
    for j in (0, 1): cyl(f"spc{j}", (0.46, 1.4, 2.5 + j * 0.24), 0.09, 0.03, DK, "X", tur, verts=12)
    box("gsight", (0.5, -0.75, 2.98), (0.5, 0.42, 0.32), C, tur); box("gsg", (0.76, -0.75, 2.98), (0.03, 0.32, 0.2), M["GLASS"], tur, bevel=0)
    box("csight", (-0.6, 0.45, 3.0), (0.4, 0.4, 0.4), C, tur)
    gun = empty("gun", (1.3, 0, 2.45), tur)
    box("mantlet", (1.45, 0, 2.45), (0.45, 0.5, 0.4), C, gun, bevel=0.04)
    cyl("barrel", (3.0, 0, 2.45), 0.065, 3.0, DK, "X", gun, verts=12)
    cyl("brake", (4.45, 0, 2.45), 0.09, 0.2, DK, "X", gun, verts=10)
    muzzle = empty("muzzle", (4.6, 0, 2.45), gun)
    G.smoke_bank(tur, M, 0.4, 1.25, 2.9, -1, n=4, tag="t")
    return dict(root=root, tur=tur, gun=gun, muzzle=muzzle, ramp=ramp, door=empty("door", (-2.6, 0, 1.45), root), spin=spin)

def redback_light(k):
    bpy.ops.object.light_add(type="POINT", location=(-1.9, 0, 1.8)); l = bpy.context.object
    l.data.energy = 200; l.data.color = (1.0, 0.9, 0.75); l.data.shadow_soft_size = 0.8

def redback_hook(k, t):
    k["tur"].rotation_euler[2] = R(-22) * math.sin(t * 1.2); k["gun"].rotation_euler[1] = -R(7) * ease(t / 2)
    return {}

def redback_ramp(k, t):
    k["ramp"].rotation_euler[1] = -R(80) * ease((t - 0.3) / 1.6)
    return {}

# ================= 소형전술차량 (4×4) =================
KL_XS = (1.5, -1.45)
def build_kltv(mounds=False):
    M = _M(); C, DK = M["C"], M["DK"]
    root = empty("kltv", (0, 0, 0)); body = empty("body", (0, 0, 0.9), root)
    box("chassis", (0, 0, 0.78), (4.6, 1.7, 0.3), DK, body, bevel=0.03)
    box("hood", (1.6, 0, 1.12), (1.5, 2.05, 0.55), C, body, bevel=0.1)
    box("bumper", (2.42, 0, 0.82), (0.18, 2.15, 0.3), DK, body, bevel=0.03)
    box("grille", (2.36, 0, 1.12), (0.04, 1.3, 0.38), DK, body, bevel=0)
    box("cabin", (-0.35, 0, 1.55), (2.6, 2.1, 0.95), C, body, bevel=0.08)
    box("wind", (0.98, 0, 1.68), (0.05, 1.85, 0.55), M["GLASS"], body, rot=(0, R(-16), 0), bevel=0)
    box("cargo", (-2.0, 0, 1.25), (0.75, 2.1, 0.5), C, body, bevel=0.05)
    cyl("spare", (-2.42, 0, 1.25), 0.38, 0.22, M["RUB"], "X", body, verts=18)
    cyl("ring", (-0.6, 0, 2.05), 0.45, 0.08, DK, "Z", body, verts=18)  # 지붕 해치
    for s in (-1, 1):
        for q, x in enumerate((0.25, -0.95)):
            box(f"win{s}{q}", (x, s * 1.06, 1.75), (0.85, 0.03, 0.42), M["GLASS"], body, bevel=0)
            box(f"dseam{s}{q}", (x - 0.5, s * 1.06, 1.45), (0.03, 0.02, 0.85), DK, body, bevel=0)
            box(f"dh{s}{q}", (x + 0.25, s * 1.08, 1.45), (0.14, 0.03, 0.04), M["STEEL"], body, bevel=0)
        box(f"hl{s}", (2.37, s * 0.8, 1.15), (0.04, 0.2, 0.14), M["LAMP"], body)
        for x in KL_XS: box(f"arch{s}{x}", (x, s * 0.99, 1.02), (1.15, 0.2, 0.1), C, body)
        box(f"mir{s}", (0.95, s * 1.18, 1.75), (0.06, 0.12, 0.25), DK, body, bevel=0)
        box(f"step{s}", (-0.35, s * 0.98, 0.8), (1.9, 0.18, 0.05), DK, body, bevel=0)
        box(f"rock{s}", (-0.35, s * 1.02, 0.98), (1.85, 0.08, 0.2), C, body, bevel=0.02)
    cyl("ant", (-1.9, -0.8, 2.4), 0.015, 1.4, DK, "Z", body, verts=6)
    spin = wheels(root, M, KL_XS, 0.93, 0.45, 0.32)
    k = dict(root=root, body=body, spin=spin, cab=bpy.data.objects["cabin"], front=bpy.data.objects["grille"])
    k["tires"] = {(s, i): bpy.data.objects[f"tire{s}{i}"] for s in (-1, 1) for i in range(2)}
    for o in k["tires"].values(): o["z0"] = o.location.z
    for i, (mx, my) in enumerate(MOUNDS if mounds else ()):
        m = AIR.sph(f"mound{i}", (0, 0, 0), 1.0, (1, 1, 1), A.dirt_mat(), None); m.location = (mx, my, -0.05); m.scale = (1.3, 0.8, 0.38)
    return k

MOUNDS = ((7.2, 0.93), (12.5, -0.93), (17.5, 0.93), (17.5, -0.93))
def mound_h(x, y):
    h = 0.0
    for mx, my in MOUNDS:
        q = 1 - ((x - mx) / 1.3) ** 2 - ((y - my) / 0.8) ** 2
        if q > 0: h = max(h, 0.38 * math.sqrt(q) - 0.05)
    return max(0.0, h)

def kltv_hook(k, t):
    k["body"].rotation_euler[0] = R(0.6) * math.sin(t * 2); return {}

def kltv_drive(k, t):
    X = 6.5 * t; k["root"].location.x = X; spin_wheels(k, X); hs = {}
    for (s, i), o in k["tires"].items():
        h = mound_h(X + KL_XS[i], s * 0.93); hs[(s, i)] = h; o.location.z = o["z0"] + h
    f = (hs[(-1, 0)] + hs[(1, 0)]) / 2; r = (hs[(-1, 1)] + hs[(1, 1)]) / 2
    l = (hs[(1, 0)] + hs[(1, 1)]) / 2; rr = (hs[(-1, 0)] + hs[(-1, 1)]) / 2
    b = k["body"]; b.location.z = 0.9 + (f + r) / 2 * 0.8
    b.rotation_euler[1] = -math.atan2(f - r, 2.95) * 0.85; b.rotation_euler[0] = math.atan2(l - rr, 1.86) * 0.85
    return {}

# ================= K105A1 차륜형 자주포 (6×6 트럭 + 105mm, 후방 사격) =================
def build_k105():
    M = _M(); C, DK, ST = M["C"], M["DK"], M["STEEL"]
    root = empty("k105", (0, 0, 0))
    box("frame", (0.2, 0, 1.0), (7.2, 1.5, 0.35), DK, root, bevel=0.02)
    box("cab", (2.85, 0, 1.95), (1.9, 2.45, 1.45), C, root, bevel=0.07)  # 방호 운전실
    box("cab_n", (4.15, 0, 1.55), (0.8, 2.35, 0.75), C, root, bevel=0.06)
    box("cab_w", (3.82, 0, 2.25), (0.05, 2.0, 0.38), M["GLASS"], root, rot=(0, R(-12), 0), bevel=0)
    box("grille", (4.56, 0, 1.55), (0.03, 1.4, 0.45), DK, root, bevel=0)
    for s in (-1, 1):
        box(f"swin{s}", (2.95, s * 1.23, 2.3), (0.7, 0.03, 0.35), M["GLASS"], root, bevel=0)
        box(f"hl{s}", (4.57, s * 0.95, 1.3), (0.04, 0.2, 0.14), M["LAMP"], root)
        box(f"fend{s}", (3.4, s * 1.12, 1.55), (1.5, 0.35, 0.08), C, root)
        box(f"abox{s}", (1.35, s * 0.75, 1.65), (0.9, 0.9, 0.9), C, root, bevel=0.04)  # 탄약 보관함
        box(f"rguard{s}", (-1.6, s * 1.12, 1.35), (2.4, 0.35, 0.08), C, root)
    box("bed", (-1.1, 0, 1.25), (4.6, 2.45, 0.2), C, root, bevel=0.03)
    spin = wheels(root, M, (3.3, -0.95, -2.3), 1.0, 0.55, 0.42)
    jacks = []
    for s in (-1, 1):
        box(f"jhouse{s}", (-3.25, s * 1.0, 1.15), (0.35, 0.35, 0.5), DK, root, bevel=0.02)
        j = empty(f"jack{s}", (-3.25, s * 1.0, 1.0), root); jacks.append(j)
        box(f"jleg{s}", (-3.25, s * 1.0, 0.95), (0.18, 0.18, 0.75), ST, j, bevel=0)
        box(f"jpad{s}", (-3.25, s * 1.0, 0.55), (0.45, 0.45, 0.06), DK, j, bevel=0)
    trav = empty("trav", (-1.3, 0, 1.35), root)
    cyl("tt", (-1.3, 0, 1.42), 0.75, 0.14, DK, "Z", trav, verts=20)
    for s in (-1, 1): box(f"cheek{s}", (-1.2, s * 0.42, 1.85), (0.7, 0.1, 0.8), C, trav, bevel=0.02)
    elev = empty("elev", (-1.2, 0, 2.05), trav)
    bar = empty("bar", (-1.2, 0, 2.05), elev)
    box("breech", (-0.55, 0, 2.05), (0.6, 0.42, 0.42), DK, bar, bevel=0.03)
    cyl("barrel", (-2.6, 0, 2.08), 0.075, 3.2, DK, "X", bar, verts=14)
    cyl("muzz", (-4.2, 0, 2.08), 0.095, 0.12, DK, "X", bar, verts=12)
    cyl("recup", (-1.6, 0, 1.86), 0.11, 1.6, C, "X", elev, verts=12)  # 주퇴복좌기
    box("shield", (-1.95, 0, 2.15), (0.06, 1.3, 0.85), C, elev, bevel=0.02)
    muzzle = empty("muzzle", (-4.3, 0, 2.08), bar)
    fl = muzzle_flash("mf", -4.3, 0, 2.08, bar, M, -1, 1.5, 0.55)
    return dict(root=root, trav=trav, elev=elev, bar=bar, muzzle=muzzle, jacks=jacks, flash=fl, spin=spin)

K105_FIRE = 2.4
def k105_hook(k, t):
    k["elev"].rotation_euler[1] = R(8) + R(10) * ease(t / 3.0); return {}

def k105_deploy(k, t):
    for j in k["jacks"]: j.location.z = -0.48 * ease((t - 0.15) / 0.8)  # 지지대 내림
    k["trav"].rotation_euler[2] = R(-10) * ease((t - 0.8) / 1.2)
    k["elev"].rotation_euler[1] = R(35) * ease((t - 0.9) / 1.2)
    k["bar"].location.x = k["bar"]["x0"] + recoil(t, (K105_FIRE,), 0.6, 0.5)
    show(k["flash"], K105_FIRE <= t < K105_FIRE + 0.14)
    return {"fire": K105_FIRE <= t < K105_FIRE + 0.14}

def k105_b():
    k = build_k105(); k["bar"]["x0"] = k["bar"].location.x; return k

# ---------------- 샷 ----------------
SHOTS = {
    # 비호복합: 선회 / 포탑 회전·연사
    "biho_hook": lambda out: run("biho_hook", out, 3.4, build_biho, orbit((0.4, 0, 2.0), 12.5, 2.4, -32, -72, 3.4, 28), biho_hook, "dawn", keys=("muzzle", "radar", "tur")),
    "biho_fire": lambda out: run("biho_fire", out, 3.4, build_biho, lambda t: (lerp((9.5, -9.5, 1.6), (8.5, -8.8, 1.8), ease(t / 3.4)), (0.8, 0, 2.6), 28),
                                 biho_fire, "dawn", keys=("muzzle", "muzzle2", "radar")),
    # 천마: 선회(레이더 회전·발사관 들기) / 발사
    "chunma_hook": lambda out: run("chunma_hook", out, 3.4, build_chunma, orbit((0.0, 0, 2.2), 12.5, 2.6, -40, -78, 3.4, 28), chunma_hook, "dawn", keys=("radar", "can")),
    "chunma_fire": lambda out: run("chunma_fire", out, 3.4, build_chunma, lambda t: (lerp((5, -12.5, 1.4), (4.5, -12, 1.6), t / 3.4), lerp((0.5, 0, 3.0), (3.5, 0, 4.6), ease((t - 1.5) / 1.9)), 26),
                                   chunma_fire, "day", keys=("radar", "can")),
    # 신궁: 사수와 발사기 선회 / 추적 조준 후 발사
    "shingung_hook": lambda out: run("shingung_hook", out, 3.4, build_shingung, orbit((0.0, 0, 1.0), 4.6, 1.5, -40, -85, 3.4, 30), shingung_hook, "dawn", keys=("front", "man")),
    "shingung_aim": lambda out: run("shingung_aim", out, 3.4, build_shingung, lambda t: (lerp((-2.6, -2.4, 1.6), (-2.3, -2.2, 1.55), t / 3.4), lerp((0.4, 0, 1.25), (2.0, 0.6, 1.9), ease((t - SG_FIRE) / 1.0)), 30),
                                    shingung_aim, "day", keys=("front", "man")),
    # 현궁: 발사기 선회 / 상부 공격 궤적 (떠올랐다 전차 지붕으로 급강하)
    "hyungung_hook": lambda out: run("hyungung_hook", out, 3.4, build_hyungung, orbit((0.0, 0, 0.75), 4.2, 1.3, -30, -75, 3.4, 30), hyungung_hook, "dawn", keys=("front",)),
    "hyungung_top": lambda out: run("hyungung_top", out, 3.6, lambda: build_hyungung(True), hg_cam, hyungung_top, "day", keys=("front", "tank")),
    # PAC-3 발사대: 선회(38° 기립) / 기립 후 발사
    "pac3_hook": lambda out: run("pac3_hook", out, 3.4, build_pac3, orbit((-0.5, 0, 2.6), 17, 2.4, -128, -160, 3.4, 26), pac3_hook, "dawn", keys=("pod", "cab")),
    "pac3_raise": lambda out: run("pac3_raise", out, 3.4, build_pac3, lambda t: (lerp((-6, -15.5, 1.8), (-6, -15.5, 2.4), t / 3.4), lerp((-1.5, 0, 2.8), (-4, 0, 5.0), ease((t - PAC_FIRE) / 0.95)), 26),
                                  pac3_raise, "dawn", keys=("pod", "cab")),
    # K10: 선회 / K9 뒤에 붙어 컨베이어로 급탄
    "k10_hook": lambda out: run("k10_hook", out, 3.4, build_k10, orbit((0.3, 0, 1.9), 13, 2.6, -35, -72, 3.4, 28), k10_hook, "dawn", keys=("tip",)),
    "k10_feed": lambda out: run("k10_feed", out, 3.4, k10_pair, lambda t: (lerp((-19, -17.5, 7.5), (-18, -18.5, 7.0), ease(t / 3.4)), (-5.8, 0, 2.3), 22),
                                k10_feed, "day", keys=("tip", "k9")),
    # 레드백: 선회 / 후방 램프 개방
    "redback_hook": lambda out: run("redback_hook", out, 3.4, build_redback, orbit((0.6, 0, 1.8), 12, 2.4, -30, -70, 3.4, 28), redback_hook, "dawn", keys=("muzzle", "tur")),
    "redback_ramp": lambda out: run("redback_ramp", out, 3.0, build_redback, lambda t: (lerp((-10.5, -6, 2.6), (-9, -5, 2.3), ease(t / 3)), (-2.8, 0, 1.4), 30),
                                    redback_ramp, "day", keys=("door",), extra_light=redback_light),
    # 소형전술차량: 선회 / 둔덕 넘기(바퀴 독립 상하)
    "kltv_hook": lambda out: run("kltv_hook", out, 3.4, build_kltv, orbit((0.2, 0, 1.2), 8.5, 1.6, -30, -72, 3.4, 28), kltv_hook, "dawn", keys=("front", "cab")),
    "kltv_drive": lambda out: run("kltv_drive", out, 3.0, lambda: build_kltv(True), drive_cam(6.5, (5.5, -8.5, 1.2), (0.3, 0, 1.1), 28), kltv_drive, "day", keys=("cab",)),
    # K105A1: 선회 / 지지대 내리고 포 들어 사격 (포는 뒤쪽)
    "k105_hook": lambda out: run("k105_hook", out, 3.4, k105_b, orbit((-0.5, 0, 1.8), 12.5, 2.4, -120, -160, 3.4, 28), k105_hook, "dawn", keys=("muzzle",)),
    "k105_deploy": lambda out: run("k105_deploy", out, 3.4, k105_b, lambda t: (lerp((-6.5, -11.5, 1.6), (-6.0, -11, 1.8), t / 3.4), (-1.6, 0, 2.2), 28),
                                   k105_deploy, "dawn", keys=("muzzle",)),
}
