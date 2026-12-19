"""픽셀 v2 해군 3D — 검독수리-B급 고속정(PKMR, 길이 44m·폭 7m·76mm 함포·130mm 유도로켓 발사대) + 130mm 유도로켓 비룡(·비교용 70mm 비궁). px_bpy.py의 SHOTS에서 렌더.
모든 형상은 공개 사진 수준의 단순화(내부 구조·비공개 제원 아님). 축척: 함정 1단위=10m(assets_navy와 같음), 로켓 1단위=1m.
px.toon()이 Workbench 평면색으로 재질을 나누므로 재질마다 밝기를 뚜렷하게 다르게 둔다(회색 선체·짙은 갑판·검정 기계류·흰 구명뗏목).
선체는 물 아래를 만들지 않는다(흘수 0): 바다·항적은 2D로 그린다. 그림자 캐처(z=0)가 물 위 그림자가 된다."""
import math, bpy
import assets_bpy as A
from assets_bpy import box, cyl, empty, mat
import assets_sea as S
from assets_sea import hull

R = math.radians

def _M():
    return dict(HULL=mat((0.42, 0.44, 0.46), 0.55, 0.1), DECK=mat((0.16, 0.17, 0.18), 0.9), DK=mat((0.03, 0.032, 0.035), 0.8),
                GLASS=mat((0.02, 0.09, 0.16), 0.1), WHITE=mat((0.85, 0.85, 0.82), 0.6), CELL=mat((0.08, 0.085, 0.09), 0.7),
                RK=mat((0.78, 0.76, 0.68), 0.5), SEEK=mat((0.05, 0.16, 0.22), 0.1, 0.3), BAND=mat((0.55, 0.42, 0.08), 0.6))

# ================= 검독수리-B급 고속정 (PKMR, 외형 단순화) =================
def build_pkmr(launcher_yaw=-90, launcher_el=24):
    M = _M(); N = M["HULL"]
    root = empty("pkmr", (0, 0, 0)); L, B = 4.4, 0.72
    zd = hull("hull", L, B, 0.3, 0.001, {**M, "HULL": N}, root, sheer=0.1, bow_len=0.34, flare=0.96)
    # 상부 구조: 낮고 각진 덩어리 + 경사진 함교 + 각뿔형 통합 마스트
    box("sup", (0.1, 0, zd(0.1) + 0.17), (1.5, 0.66, 0.34), N, root, bevel=0.03)
    box("sup_f", (0.86, 0, zd(0.85) + 0.15), (0.2, 0.62, 0.3), N, root, rot=(0, R(-32), 0), bevel=0.02)
    box("brg", (0.45, 0, zd(0.45) + 0.43), (0.62, 0.56, 0.2), N, root, bevel=0.03)
    box("brg_f", (0.78, 0, zd(0.75) + 0.42), (0.14, 0.54, 0.2), N, root, rot=(0, R(-34), 0), bevel=0.02)
    box("win", (0.8, 0, zd(0.75) + 0.46), (0.06, 0.5, 0.05), M["GLASS"], root, rot=(0, R(-34), 0), bevel=0)
    for s in (-1, 1): box(f"swin{s}", (0.5, s * 0.282, zd(0.45) + 0.46), (0.44, 0.005, 0.045), M["GLASS"], root, bevel=0)
    m = cyl("mast", (0.25, 0, zd(0.25) + 0.78), 0.2, 0.5, N, "Z", root, verts=4, r2=0.07); m.rotation_euler[2] = R(45)
    cyl("mast_t", (0.25, 0, zd(0.25) + 1.06), 0.03, 0.12, M["DK"], "Z", root, verts=8)
    rad = empty("rad", (0.25, 0, zd(0.25) + 1.14), root); box("rad_a", (0.25, 0, zd(0.25) + 1.14), (0.04, 0.3, 0.05), M["DK"], rad, bevel=0)
    box("dome", (0.25, 0, zd(0.25) + 0.62), (0.16, 0.16, 0.1), M["WHITE"], root, bevel=0.04)
    # 함수 76mm 함포(스텔스 포탑)
    gx = 1.45; gz = zd(gx); gun = empty("gun", (gx, 0, gz), root)
    cyl("g_b", (gx, 0, gz + 0.03), 0.15, 0.06, N, "Z", gun, verts=16)
    box("g_h", (gx, 0, gz + 0.12), (0.34, 0.26, 0.14), N, gun, bevel=0.05)
    box("g_f", (gx + 0.17, 0, gz + 0.11), (0.1, 0.24, 0.11), N, gun, rot=(0, R(35), 0), bevel=0.02)
    cyl("g_br", (gx + 0.44, 0, gz + 0.14), 0.016, 0.46, M["DK"], "X", gun, verts=10)
    muzzle = empty("muzzle", (gx + 0.68, 0, gz + 0.14), gun)
    # 유도로켓 발사대(위치·형상 단순화): 회전 받침 + 상자, 옆(카메라 쪽 -Y)을 향해 들어 올림
    lx = -1.45; lz = zd(lx); base = empty("lbase", (lx, 0, lz), root)
    cyl("lb_c", (lx, 0, lz + 0.05), 0.2, 0.1, M["DECK"], "Z", base, verts=16)
    box("lb_y", (lx, 0, lz + 0.16), (0.16, 0.36, 0.14), N, base, bevel=0.02)
    pod = empty("pod", (lx, 0, lz + 0.3), base)
    box("pod_b", (lx, 0, lz + 0.3), (0.56, 0.5, 0.34), N, pod, bevel=0.03)
    # 앞면은 한 장 덮개로만(발수는 공식 자료에서 가려져 있어 칸을 나눠 그리지 않음). cp* 빈 점은 발사 위치 표시용
    box("pod_face", (lx, -0.252, lz + 0.3), (0.5, 0.01, 0.28), M["CELL"], pod, bevel=0)
    cells = []
    for r in range(3):
        for c in range(4):
            x = lx - 0.195 + c * 0.13; z = lz + 0.2 + r * 0.1
            cells.append(empty(f"cp{r}{c}", (x, -0.26, z), pod))
    pod.rotation_euler = (R(-launcher_el), 0, 0)  # 셀 면(-Y)이 위로 들림
    base.rotation_euler[2] = R(launcher_yaw + 90)
    # 소품: 구명뗏목·12.7mm 기관총(단순화)·함미 난간
    for s in (-1, 1): cyl(f"raft{s}", (-0.55, s * 0.36, zd(-0.55) + 0.37), 0.045, 0.16, M["WHITE"], "X", root, verts=10)
    for s in (-1, 1):
        mg = empty(f"mg{s}", (-0.2, s * 0.36, zd(-0.2) + 0.36), root)
        box(f"mg_b{s}", (-0.2, s * 0.36, zd(-0.2) + 0.36), (0.05, 0.05, 0.08), M["DK"], mg, bevel=0)
        cyl(f"mg_br{s}", (-0.08, s * 0.36, zd(-0.2) + 0.4), 0.008, 0.2, M["DK"], "X", mg, verts=6)
    for i in range(7): cyl(f"rail{i}", (-2.0 + i * 0.07, -0.4, zd(-2.0) + 0.05), 0.005, 0.1, M["DK"], "Z", root, verts=6)
    return dict(root=root, gun=gun, muzzle=muzzle, radar=rad, pod=pod, bridge=bpy.data.objects["brg"], cell=cells[5], bow=empty("bow_pt", (2.2, 0, 0.3), root),
                stern=empty("stern_pt", (-2.2, 0, 0.1), root), mast=empty("mast_pt", (0.25, 0, zd(0.25) + 1.14), root),
                **{f"c{i}": c for i, c in enumerate(cells)})

# ================= 유도로켓 (비룡 130mm / 비궁 70mm, 외형 단순화) =================
def rocket(name, L, D, par=None, x=0.0, y=0.0, z=0.0, M=None, seeker=True):
    """+X를 향한 유도로켓: 몸통·둥근 탐색기 창(머리)·앞 조종날개 4·뒤 날개 4·띠. 반환 dict(머리·몸통 가운데·꼬리 empty)"""
    M = M or _M(); r = D / 2; e = empty(name, (x, y, z), par)
    cyl(f"{name}_b", (x - L * 0.04, y, z), r, L * 0.84, M["RK"], "X", e, verts=20)
    cyl(f"{name}_n", (x + L * 0.42, y, z), r, L * 0.08, M["RK"], "X", e, verts=20, r2=r * 0.72)
    if seeker:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=10, radius=r * 0.72, location=(x + L * 0.46, y, z))
        s = bpy.context.object; s.name = f"{name}_s"; s.scale = (0.9, 1, 1); s.data.materials.append(M["SEEK"]); s.parent = e; s.matrix_parent_inverse = e.matrix_world.inverted()
    for k, xx in enumerate((x + L * 0.25, x - L * 0.3)):
        box(f"{name}_band{k}", (xx, y, z), (L * 0.02, D * 1.02, D * 1.02), M["BAND"], e, bevel=0)
    for i in range(4):
        a = i * math.pi / 2 + math.pi / 4; cy, cz = math.cos(a), math.sin(a)
        box(f"{name}_c{i}", (x + L * 0.32, y + cy * r * 1.25, z + cz * r * 1.25), (L * 0.05, 0.004 + abs(cy) * r * 0.6, 0.004 + abs(cz) * r * 0.6), M["DK"], e, bevel=0)
        box(f"{name}_f{i}", (x - L * 0.42, y + cy * r * 1.6, z + cz * r * 1.6), (L * 0.09, 0.004 + abs(cy) * r * 1.3, 0.004 + abs(cz) * r * 1.3), M["DK"], e, bevel=0)
    cyl(f"{name}_noz", (x - L * 0.47, y, z), r * 0.7, L * 0.03, M["DK"], "X", e, verts=16)
    return dict(root=e, head=empty(f"{name}_head", (x + L * 0.5, y, z), e), mid=empty(f"{name}_mid", (x, y, z), e),
                tail=empty(f"{name}_tail", (x - L * 0.5, y, z), e), top=empty(f"{name}_top", (x, y, z + r), e))

def cradle(name, x, y, z, D, M):
    """로켓 받침대 2개(받침 위에 올린 로켓이 바닥에 그림자를 드리우게)"""
    for k, xx in enumerate((x - 0.9, x + 0.9)):
        box(f"{name}{k}", (xx, y, (z - D / 2) / 2), (0.12, D * 1.6, z - D / 2), M["DECK"], None, bevel=0.01)

def build_rk_side():
    """비룡 1발 옆모습(길이 3.2m·지름 130mm 공개 제원 비율). 단면 장면의 바탕"""
    M = _M(); k = rocket("by", 3.2, 0.13, z=0.32, M=M); cradle("cr", 0, 0, 0.32, 0.13, M); return k

def build_rk_cmp():
    """크기 비교: 뒤 비룡(130mm·3.2m) / 앞 비궁(70mm, 길이는 대략)"""
    M = _M(); a = rocket("by", 3.2, 0.13, y=0.55, z=0.3, M=M); cradle("cra", 0, 0.55, 0.3, 0.13, M)
    b = rocket("bg", 1.9, 0.07, x=-0.65, y=-0.45, z=0.24, M=M); cradle("crb", -0.65, -0.45, 0.24, 0.07, M)
    return dict(by_head=a["head"], by_tail=a["tail"], by_top=a["top"], bg_head=b["head"], bg_tail=b["tail"], bg_top=b["top"])
