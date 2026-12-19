"""픽셀 v2 MD105 홍상어 3D — 장거리 대잠어뢰 '홍상어' 공개 사진 수준 단순화 형상(내부 구조 아님). 1단위=1m.
앞: 경어뢰(둥근 머리·주황 띠·꼬리 추진기) / 가운데: 낙하산 통 / 뒤: 로켓 추진부(+ 십자 꼬리날개). 비율은 개략.
사용: <bpy python> mil/assets_px_shark.py <샷> <출력폴더>   (px_bpy.render를 그대로 씀: lit/alb 2패스 + anchors)"""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import px_bpy as P
import assets_bpy as A
from assets_bpy import box, cyl, empty, mat
import assets_sea as S

R = math.radians

def build_rs(torp_only=False):
    BODY = mat((0.78, 0.78, 0.74), 0.55); TORP = mat((0.16, 0.17, 0.18), 0.6, 0.1); ORG = mat((0.85, 0.42, 0.08), 0.6)
    DK = mat((0.05, 0.05, 0.055), 0.8); FIN = mat((0.40, 0.42, 0.45), 0.5, 0.1)
    root = empty("rs", (0, 0, 0)); r = 0.16
    # 경어뢰(앞, +X): 몸통 + 둥근 머리 + 주황 띠 + 꼬리 원뿔·추진기 덕트
    tx = 1.35 if not torp_only else 0.0
    cyl("t_body", (tx, 0, 0), r, 1.6, TORP, "X", root, verts=24)
    S.sph("t_nose", (tx + 0.8, 0, 0), r, (1.3, 1, 1), TORP, root)
    box("t_band", (tx + 0.55, 0, 0), (0.06, 2 * r + 0.01, 2 * r + 0.01), ORG, root, bevel=0)
    c = cyl("t_tail", (tx - 0.98, 0, 0), r, 0.36, TORP, "X", root, verts=24, r2=0.07); c.rotation_euler[1] = -math.pi / 2
    cyl("t_duct", (tx - 1.18, 0, 0), 0.1, 0.1, DK, "X", root, verts=18)
    for i in range(4):
        a = i * math.pi / 2; ca, sa = math.cos(a), math.sin(a)
        box(f"t_fin{i}", (tx - 1.06, ca * 0.1, sa * 0.1), (0.16, 0.015 + abs(ca) * 0.12, 0.015 + abs(sa) * 0.12), TORP, root, bevel=0)
    k = dict(root=root, nose=empty("nose_pt", (tx + 1.02, 0, 0), root), band=empty("band_pt", (tx + 0.55, 0, r), root),
             ttail=empty("ttail_pt", (tx - 1.22, 0, 0), root), tmid=empty("tmid_pt", (tx, 0, r), root))
    if not torp_only:
        # 낙하산 통(어뢰 꼬리를 감싸는 덮개) + 로켓 추진부 + 꼬리날개
        cyl("chute", (-0.05, 0, 0), r + 0.02, 0.7, BODY, "X", root, verts=24)
        box("seam", (0.3, 0, 0), (0.03, 2 * r + 0.05, 2 * r + 0.05), DK, root, bevel=0)
        cyl("motor", (-1.15, 0, 0), r + 0.02, 1.5, BODY, "X", root, verts=24)
        box("seam2", (-0.4, 0, 0), (0.03, 2 * r + 0.05, 2 * r + 0.05), DK, root, bevel=0)
        cyl("noz", (-1.98, 0, 0), 0.12, 0.16, DK, "X", root, verts=18, r2=None)
        for i in range(4):
            a = i * math.pi / 2 + R(45); ca, sa = math.cos(a), math.sin(a); rr = r + 0.14
            fn = box(f"fin{i}", (-1.6, ca * rr, sa * rr), (0.42, 0.02, 0.26), FIN, root, rot=(a - math.pi / 2, 0, 0), bevel=0)
        for i in range(4):  # 가운데 작은 안정 날개
            a = i * math.pi / 2 + R(45); ca, sa = math.cos(a), math.sin(a); rr = r + 0.07
            box(f"wg{i}", (-0.05, ca * rr, sa * rr), (0.3, 0.02, 0.12), FIN, root, rot=(a - math.pi / 2, 0, 0), bevel=0)
        k.update(tail=empty("tail_pt", (-2.08, 0, 0), root), chute=empty("chute_pt", (-0.05, 0, r + 0.02), root),
                 motor=empty("motor_pt", (-1.15, 0, r + 0.02), root), fin=empty("fin_pt", (-1.7, 0, r + 0.3), root),
                 sep=empty("sep_pt", (0.3, 0, r + 0.03), root))
    root.location.z = 3.0  # 그림자 캐처보다 위(비행체)
    bpy.context.view_layer.update(); return k

KEYS = ("nose", "band", "ttail", "tmid", "tail", "chute", "motor", "fin", "sep")
TKEYS = ("nose", "band", "ttail", "tmid")
P.SHOTS.update({
    # 정확히 옆(비행·단면 줌용)
    "rs_side": (build_rs, (0.15, -9.0, 3.0), (0.15, 0, 3.0), 32, "day", KEYS, 0, None),
    # 앞 왼쪽 아래에서 올려다본 3/4(주인공 샷)
    "rs_34": (build_rs, (3.4, -5.6, 4.2), (0.1, 0, 3.0), 25, "day", KEYS, 0, None),
    # 분리된 경어뢰만 옆(물속)
    "rs_torp": (lambda: build_rs(True), (0.0, -6.0, 3.0), (0.0, 0, 3.0), 40, "day", TKEYS, 0, None),
})

if __name__ == "__main__":
    import json
    name, out = sys.argv[-2], os.path.abspath(sys.argv[-1]); os.makedirs(out, exist_ok=True)
    anc = P.render(name, out, "CYCLES"); P.render(name, out, "WORKBENCH")
    json.dump(anc, open(f"{out}/{name}_anchors.json", "w")); print("px shot done", name)
