"""픽셀 v2 MD101 극초음속 3D — 극초음속 시험기 X-43A(무인, 길이 약 3.7m) 공개 사진 수준 단순화 형상.
쐐기형 앞몸통·납작한 아랫면·배 밑 스크램제트 흡입구·쌍수직꼬리·작은 날개. 내부 구조 아님. 1단위=1m.
사용: <bpy python> mil/assets_px_hyper.py <샷> <출력폴더>   (px_bpy.render를 그대로 씀: lit/alb 2패스 + anchors)"""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import px_bpy as P
import assets_bpy as A
from assets_bpy import box, cyl, empty, mat
import assets_sea as S

R = math.radians

def build_hx():
    BODY = mat((0.40, 0.42, 0.45), 0.5, 0.1); NOSE = mat((0.85, 0.84, 0.80), 0.6); DK = mat((0.05, 0.05, 0.055), 0.8)
    FIN = mat((0.16, 0.17, 0.18), 0.7)
    root = empty("hx", (0, 0, 0))
    # 단면 (x, 반폭, 아래 z, 위 z) — 앞이 +X
    SEC = [(1.85, 0.03, 0.0, 0.02), (1.3, 0.32, -0.06, 0.10), (0.6, 0.58, -0.14, 0.22), (0.0, 0.72, -0.18, 0.28),
           (-1.2, 0.74, -0.18, 0.26), (-1.85, 0.70, -0.04, 0.20)]
    vs, fs = [], []
    for x, hw, zb, zt in SEC:
        c = hw * 0.25
        vs += [(x, -hw, zb + 0.02), (x, -hw + c, zb), (x, hw - c, zb), (x, hw, zb + 0.02), (x, hw * 0.8, zt * 0.7), (x, hw * 0.35, zt),
               (x, -hw * 0.35, zt), (x, -hw * 0.8, zt * 0.7)]
    n = 8
    for i in range(len(SEC) - 1):
        for j in range(n):
            a, b = i * n + j, i * n + (j + 1) % n; fs.append((a, b, b + n, a + n))
    fs.append(tuple(range(n))[::-1]); fs.append(tuple(range((len(SEC) - 1) * n, len(SEC) * n)))
    body = S.mesh("hx_body", vs, fs, BODY, root)
    bpy.context.view_layer.objects.active = body; body.select_set(True); bpy.ops.object.shade_flat()
    cyl("hx_nose", (1.78, 0, 0.01), 0.035, 0.18, NOSE, "X", root, verts=10, r2=0.01)
    # 앞 가장자리 흰 띠(내열 앞전, 단순화)
    for s in (-1, 1): box(f"hx_le{s}", (1.15, s * 0.3, 0.0), (0.9, 0.03, 0.03), NOSE, root, rot=(0, 0, R(-s * 24)), bevel=0)
    # 배 밑 스크램제트: 흡입구 + 덮개
    box("hx_cowl", (-0.55, 0, -0.27), (1.3, 0.86, 0.12), FIN, root, bevel=0.01)
    box("hx_inlet", (0.12, 0, -0.25), (0.04, 0.82, 0.08), DK, root, bevel=0)
    box("hx_noz", (-1.22, 0, -0.27), (0.04, 0.82, 0.1), DK, root, bevel=0)
    # 쌍수직꼬리(바깥으로 기울임) + 작은 날개
    for s in (-1, 1):  # 뒤로 젖힌 사다리꼴 꼬리(두께 있는 판 메시), 바깥으로 약간 기울임
        y0, t_ = s * 0.6, 0.025; lean = s * 0.08
        P2 = [(-1.85, 0.18), (-1.3, 0.24), (-1.62, 0.62), (-1.88, 0.62)]
        v = [(x, y0 - t_ + lean * (z - 0.2) / 0.42, z) for x, z in P2] + [(x, y0 + t_ + lean * (z - 0.2) / 0.42, z) for x, z in P2]
        fn = S.mesh(f"hx_fin{s}", v, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], FIN, root)
        W2 = [(-0.95, s * 0.7), (-1.5, s * 1.12), (-1.62, s * 1.12), (-1.55, s * 0.7)]
        v = [(x, y, -0.07) for x, y in W2] + [(x, y, -0.04) for x, y in W2]
        S.mesh(f"hx_wing{s}", v, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], FIN, root)
    k = dict(root=root, nose=empty("nose_pt", (1.9, 0, 0.01), root), tail=empty("tail_pt", (-1.9, 0, 0.1), root),
                top=empty("top_pt", (0.0, 0, 0.3), root), belly=empty("belly_pt", (-0.55, 0, -0.33), root),
                inlet=empty("inlet_pt", (0.12, 0, -0.29), root), fin=empty("fin_pt", (-1.7, -0.64, 0.62), root),
                noz=empty("noz_pt", (-1.25, 0, -0.29), root))
    root.location.z = 3.0  # 그림자 캐처(z=0)보다 위로 띄움(비행체라 바닥 그림자는 쓰지 않음)
    bpy.context.view_layer.update(); return k

KEYS = ("nose", "tail", "top", "belly", "inlet", "fin", "noz")
P.SHOTS.update({
    # 앞 왼쪽 아래에서 올려다본 3/4 (주인공 비행 샷)
    "hx_34": (build_hx, (3.4, -6.2, 4.6), (-0.1, 0, 3.0), 31, "day", KEYS, 0, None),
    # 정확히 옆 (단면 줌·스케일용)
    "hx_side": (build_hx, (0.0, -9.0, 3.0), (0.0, 0, 3.05), 42, "day", KEYS, 0, None),
})

if __name__ == "__main__":
    import json
    name, out = sys.argv[-2], os.path.abspath(sys.argv[-1]); os.makedirs(out, exist_ok=True)
    anc = P.render(name, out, "CYCLES"); P.render(name, out, "WORKBENCH")
    json.dump(anc, open(f"{out}/{name}_anchors.json", "w")); print("px shot done", name)
