"""픽셀 v2 MD115 KAAV 3D — 상륙돌격장갑차(미 AAV7A1 계열) 공개 사진 수준 단순화 형상(내부 구조·실제 제원 아님). 1단위=1m, 앞이 +X.
상자형 차체 + 비스듬한 앞코 + 양옆 궤도·바퀴 + 앞 오른쪽 포탑(40mm 유탄발사기·12.7mm 기관총 개략) + 뒤쪽 워터젯 덮개 2개.
위장무늬는 픽셀화에서 노이즈가 되므로 단색 올리브.
사용: <bpy python> mil/assets_px_kaav.py <샷> <출력폴더>   (px_bpy.render 재사용: lit/alb 2패스 + anchors)"""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import px_bpy as P
import assets_bpy as A
from assets_bpy import box, cyl, empty, mat

R = math.radians

def build_kv():
    OLV = mat((0.16, 0.20, 0.09), 0.75); DK = mat((0.04, 0.04, 0.035), 0.8); ST = mat((0.40, 0.41, 0.39), 0.45, 0.5)
    GL = mat((0.05, 0.10, 0.14), 0.2)
    root = empty("kv", (0, 0, 0)); W = 3.2
    box("hull", (-0.4, 0, 1.75), (6.6, W, 2.3), OLV, root, bevel=0.1)
    box("bow", (3.1, 0, 1.25), (1.9, W, 1.3), OLV, root, rot=(0, R(-36), 0), bevel=0.08)
    box("bowl", (3.05, 0, 2.3), (1.3, W - 0.05, 0.9), OLV, root, bevel=0.08)
    box("plane", (3.75, 0, 1.55), (0.1, W - 0.4, 0.8), DK, root, rot=(0, R(-30), 0), bevel=0.02)   # 앞 물막이판(개략)
    box("deck", (-0.7, 0, 2.93), (5.0, W - 0.35, 0.06), OLV, root, bevel=0.02)
    for s in (-1, 1):
        box(f"trk{s}", (0.0, s * (W / 2 - 0.2), 0.55), (7.0, 0.6, 1.1), DK, root, bevel=0.22)
        for i in range(6): cyl(f"rw{s}{i}", (-2.6 + i * 1.05, s * (W / 2 + 0.12), 0.5), 0.34, 0.08, ST, "Y", root, verts=14)
        cyl(f"spr{s}", (3.25, s * (W / 2 + 0.12), 0.75), 0.4, 0.08, ST, "Y", root, verts=14)
        box(f"skirt{s}", (0.1, s * (W / 2 + 0.05), 1.28), (6.9, 0.08, 0.36), OLV, root, bevel=0.02)
        box(f"hl{s}", (3.65, s * 1.2, 2.45), (0.06, 0.28, 0.18), ST, root, bevel=0)
        cyl(f"jet{s}", (-3.72, s * 0.95, 0.95), 0.36, 0.22, DK, "X", root, verts=16)   # 워터젯 덮개
        box(f"jetf{s}", (-3.62, s * 0.95, 0.95), (0.08, 0.95, 0.95), OLV, root, bevel=0.03)
    box("ramp", (-3.75, 0, 1.85), (0.12, W - 0.4, 2.0), OLV, root, bevel=0.04)
    box("ramp_ln", (-3.82, 0, 1.85), (0.02, W - 0.7, 0.05), DK, root, bevel=0)
    tur = empty("tur", (2.0, -0.85, 2.96), root)
    cyl("tur_b", (2.0, -0.85, 3.2), 0.62, 0.48, OLV, "Z", tur, verts=10)
    box("tur_f", (2.55, -0.85, 3.25), (0.3, 0.9, 0.34), OLV, tur, bevel=0.04)
    box("tur_w", (2.45, -0.85, 3.47), (0.24, 0.6, 0.08), GL, tur, bevel=0)
    cyl("g40", (3.25, -0.68, 3.28), 0.08, 1.2, DK, "X", tur, verts=10)
    cyl("g12", (3.2, -1.03, 3.28), 0.045, 1.2, DK, "X", tur, verts=8)
    for i, (x, y) in enumerate(((0.6, 0.85), (-0.7, 0.85), (-1.9, 0.5), (-1.9, -0.6))): cyl(f"hatch{i}", (x, y, 3.0), 0.36, 0.08, OLV, "Z", root, verts=12)
    box("vent", (0.9, 0.0, 3.0), (1.2, 0.8, 0.08), DK, root, bevel=0)
    k = dict(root=root, tur=empty("tur_pt", (2.0, -0.85, 3.5), root), muzzle=empty("mz", (3.85, -0.68, 3.28), root),
             bow=empty("bow_pt", (3.9, 0, 1.6), root), top=empty("top_pt", (-0.5, 0, 3.0), root),
             jet=empty("jet_pt", (-3.8, -0.95, 0.95), root), jet2=empty("jet2_pt", (-3.8, 0.95, 0.95), root),
             rear=empty("rear_pt", (-3.8, 0, 1.9), root), trk=empty("trk_pt", (0.0, -1.8, 0.5), root),
             side=empty("side_pt", (0.0, -1.65, 1.9), root), gnd=empty("gnd_pt", (0, 0, 0), root))
    bpy.context.view_layer.update(); return k

KEYS = ("tur", "muzzle", "bow", "top", "jet", "jet2", "rear", "trk", "side", "gnd")
P.SHOTS.update({
    "kv_34": (build_kv, (11.5, -10.5, 3.6), (0.3, 0, 1.6), 30, "day", KEYS, 0, None),     # 앞 왼쪽 3/4(주인공)
    "kv_side": (build_kv, (0.0, -21.0, 2.0), (0.0, 0, 1.6), 36, "day", KEYS, 0, None),    # 옆(왼쪽)
    "kv_rear": (build_kv, (-10.5, -8.5, 3.0), (-1.2, 0, 1.4), 30, "day", KEYS, 0, None),  # 뒤 왼쪽 3/4(워터젯)
})

if __name__ == "__main__":
    import json
    name, out = sys.argv[-2], os.path.abspath(sys.argv[-1]); os.makedirs(out, exist_ok=True)
    anc = P.render(name, out, "CYCLES"); P.render(name, out, "WORKBENCH")
    json.dump(anc, open(f"{out}/{name}_anchors.json", "w")); print("px shot done", name)
