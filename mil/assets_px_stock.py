"""픽셀 v2 3D 비축 샷 — 대기 소재에 자주 나오는 장비를 미리 v2 2패스(lit/alb)로 뽑아 둔다 (2026-12-21).
예전 형식(270x480) 빌더를 그대로 쓰고 v2 규칙에 맞게만 손봄: 위장무늬→단색 올리브, 바다 평면·항적 제거(물은 편에서 2D로),
애프터버너 끔, 나는 비행기는 높이 띄워 바닥 그림자가 화면 밖으로. 형상은 공개 사진 수준 단순화(내부·실제 제원 아님).
  K1 전차 k1_34·k1_side  /  K9 자주포 k9_34·k9_side  /  구축함(세종대왕급 외형) ddg_34·ddg_side  /  FA-50 fa50_34(착륙장치)·fa50_fly(옆, 비행)
사용: <bpy python> mil/assets_px_stock.py <샷> <출력폴더>   (기본 출력 out/3d_stock, 결과 <샷>_lit.png·_alb.png·_anchors.json)
편에서: px.toon(lit, alb, ramps)로 명암 3단+디더+외곽선 → 앵커 좌표로 지시선·명판."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import px_bpy as P
import assets_bpy as A
import assets_ground as G
import assets_sea as S
import assets_air as AIR

A.camo = lambda *a, **k: A.mat(A.OLIVE, 0.75)   # build_k9이 쓰는 위장무늬도 단색으로

def k1(): return G.build_k1()

def k9(): return A.build_k9()

def ddg():
    k = S.build_ddg(speed=0.0, wake=False)
    bpy.data.objects.remove(bpy.data.objects["water"], do_unlink=True)   # 흰 판이 되어 배경을 덮으므로
    for n in ("flame", "flame_light"): k[n].hide_render = True
    return k

def fa50_gear(): return AIR.build_fa50(gear=True, ab=False)

FLY_Z = 30.0
def fa50_fly(): return AIR.build_fa50(gear=False, ab=False, Z=FLY_Z)

TANK = ("muzzle", "tur")
SHIP = ("gun", "radar", "hatch", "uptake", "bridge")
JET = ("nose", "cockpit", "tail")
P.SHOTS.update({   # 이름: (빌드, 카메라, 바라볼 점, 렌즈, 조명, 앵커, 길이, 애니)
    "k1_34": (k1, (13.5, -12.5, 2.8), (2.4, 0, 1.4), 30, "day", TANK, 0, None),         # 앞 왼쪽 3/4(주인공)
    "k1_side": (k1, (1.6, -24.0, 1.6), (1.6, 0, 1.4), 36, "day", TANK, 0, None),      # 옆
    "k9_34": (k9, (16.5, -15.0, 3.4), (3.2, 0, 1.8), 30, "day", TANK, 0, None),
    "k9_side": (k9, (3.0, -31.0, 2.0), (3.0, 0, 1.8), 36, "day", TANK, 0, None),
    "ddg_34": (ddg, (16.5, -14.5, 4.4), (1.0, 0, 1.6), 30, "day", SHIP, 0, None),     # 뱃머리 왼쪽 3/4
    "ddg_side": (ddg, (0.0, -40.0, 2.4), (0.0, 0, 1.8), 36, "day", SHIP, 0, None),
    "fa50_34": (fa50_gear, (14.0, -13.5, 2.6), (1.0, 0, 1.6), 30, "day", JET, 0, None),
    "fa50_fly": (fa50_fly, (0.0, -25.0, FLY_Z + 1.5), (0.0, 0, FLY_Z), 30, "day", JET, 0, None),
})
SHOT_NAMES = ("k1_34", "k1_side", "k9_34", "k9_side", "ddg_34", "ddg_side", "fa50_34", "fa50_fly")

if __name__ == "__main__":
    import json
    name, out = sys.argv[-2], os.path.abspath(sys.argv[-1]); os.makedirs(out, exist_ok=True)
    anc = P.render(name, out, "CYCLES"); P.render(name, out, "WORKBENCH")
    json.dump(anc, open(f"{out}/{name}_anchors.json", "w")); print("px shot done", name)
