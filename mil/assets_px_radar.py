"""픽셀 v2 MD107 대포병탐지레이더 3D — 바퀴 8개 트럭 + 짐칸 뒤에 세운 평판 레이더(능동위상배열, 공개 사진 수준 단순화).
실제 제원·내부 구조 아님. 1단위=1m, 앞이 +X, 레이더 면은 뒤(-X)를 보고 위로 젖혀 있음.
사용: <bpy python> mil/assets_px_radar.py <샷> <출력폴더>   (px_bpy.render 재사용: lit/alb 2패스 + anchors)"""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import px_bpy as P
import assets_bpy as A
from assets_bpy import box, cyl, empty, mat
import assets_ground as G

R = math.radians

def build_radar(up=1.0):
    OLV = mat((0.16, 0.20, 0.09), 0.75); DK = mat((0.04, 0.04, 0.035), 0.8); ST = mat((0.40, 0.41, 0.39), 0.45, 0.5)
    FACE = mat((0.30, 0.32, 0.33), 0.6); GL = mat((0.05, 0.10, 0.14), 0.2)
    M = dict(RUB=DK, DK=DK, STEEL=ST, C=OLV)
    root = empty("rd", (0, 0, 0))
    # 차대·짐칸
    box("frame", (0.0, 0, 0.95), (9.6, 1.1, 0.35), DK, root, bevel=0.02)
    box("bed", (-1.2, 0, 1.3), (6.6, 2.5, 0.25), OLV, root)
    # 운전석(앞)
    box("cab", (3.75, 0, 2.05), (2.1, 2.5, 1.9), OLV, root, bevel=0.08)
    box("cab_top", (3.55, 0, 3.05), (1.6, 2.3, 0.14), OLV, root)
    box("wind", (4.78, 0, 2.45), (0.06, 2.1, 0.8), GL, root, bevel=0)
    for s in (-1, 1): box(f"win{s}", (3.75, s * 1.26, 2.45), (1.2, 0.04, 0.7), GL, root, bevel=0)
    box("grille", (4.82, 0, 1.45), (0.08, 2.0, 0.6), DK, root, bevel=0)
    box("bumper", (4.9, 0, 1.0), (0.2, 2.5, 0.25), DK, root, bevel=0)
    # 장비 상자(쉘터)·발전기
    box("shelter", (1.2, 0, 2.15), (2.4, 2.45, 1.5), OLV, root, bevel=0.05)
    box("door", (1.2, -1.24, 2.05), (0.9, 0.04, 1.2), DK, root, bevel=0)
    box("gen", (-0.6, 0.55, 1.85), (1.0, 1.2, 0.85), ST, root)
    for k in range(4): box(f"vent{k}", (-0.6, -0.08 + 0.0, 1.6 + k * 0.18), (0.8, 0.02, 0.06), DK, root, bevel=0)
    # 바퀴 4축(양쪽 8개)
    G.wheels(root, M, (3.7, 2.2, -1.9, -3.4), 1.12, 0.6, 0.42)
    for s in (-1, 1): box(f"fender{s}", (-2.65, s * 1.15, 1.25), (2.6, 0.35, 0.12), OLV, root)
    # 레이더: 힌지 위 평판. up=0이면 눕혀 둠, 1이면 세움(뒤로 젖힌 각)
    hinge = empty("hinge", (-2.9, 0, 1.6), root)
    tilt = R(90 - 72 * up)  # 세웠을 때 72도(뒤로 18도 젖힘)
    hinge.rotation_euler = (0, -tilt, 0)
    box("panel", (-3.05, 0, 2.95), (0.28, 2.9, 2.7), OLV, hinge, bevel=0.04)
    box("face", (-3.21, 0, 2.95), (0.04, 2.7, 2.5), FACE, hinge, bevel=0)
    for k in range(1, 6): box(f"sv{k}", (-3.235, -1.35 + k * 0.45, 2.95), (0.02, 0.03, 2.5), DK, hinge, bevel=0)  # 타일 줄눈(개략)
    for k in range(1, 6): box(f"sh{k}", (-3.235, 0, 1.7 + k * 0.417), (0.02, 2.7, 0.03), DK, hinge, bevel=0)
    for s in (-1, 1): box(f"strut{s}", (-2.55, s * 1.0, 2.2), (0.12, 0.12, 1.6), ST, root, rot=(0, R(-24), 0), bevel=0)
    # 받침다리(아웃리거)
    for s in (-1, 1):
        for x in (-4.3, 2.6): cyl(f"jack{s}{x}", (x, s * 1.5, 0.55), 0.09, 1.0, ST, "Z", root, verts=8); box(f"pad{s}{x}", (x, s * 1.5, 0.05), (0.45, 0.45, 0.08), DK, root, bevel=0)
    k = dict(root=root, face=empty("face_pt", (-3.3, 0, 2.95), hinge), top=empty("top_pt", (-3.1, 0, 4.3), hinge),
             cab=empty("cab_pt", (3.75, 0, 3.1), root), wheel=empty("wheel_pt", (-1.9, -1.4, 0.6), root),
             shelter=empty("sh_pt", (1.2, -1.3, 2.6), root), front=empty("front_pt", (4.9, 0, 1.4), root),
             rear=empty("rear_pt", (-4.6, 0, 1.2), root), gnd=empty("gnd_pt", (0, 0, 0), root))
    bpy.context.view_layer.update(); return k

KEYS = ("face", "top", "cab", "wheel", "shelter", "front", "rear", "gnd")
P.SHOTS.update({
    # 뒤 왼쪽 3/4 — 레이더 면이 보임(주인공)
    "rd_34": (build_radar, (-11.5, -9.5, 3.2), (-0.4, 0, 2.0), 30, "day", KEYS, 0, None),
    # 옆(왼쪽) — 크기·세우기 비교
    "rd_side": (build_radar, (0.0, -20.0, 2.4), (-0.2, 0, 2.0), 36, "day", KEYS, 0, None),
})

if __name__ == "__main__":
    import json
    name, out = sys.argv[-2], os.path.abspath(sys.argv[-1]); os.makedirs(out, exist_ok=True)
    anc = P.render(name, out, "CYCLES"); P.render(name, out, "WORKBENCH")
    json.dump(anc, open(f"{out}/{name}_anchors.json", "w")); print("px shot done", name)
