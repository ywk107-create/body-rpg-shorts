"""픽셀 v2용 3D 장비 렌더 (360x640, 2패스). 사용: <bpy python> mil/px_bpy.py <샷> <출력폴더>
lit = Cycles 조명, 전부 흰 재질(=명암만, 바닥 그림자 캐처, 투명 배경)  /  alb = Workbench 평면색(그림자 없음)
→ px.toon()이 lit/alb 비율로 명암 3단계 + 디더 + 외곽선을 만든다. 위장무늬는 픽셀화에서 노이즈가 되므로 단색 올리브.
움직이는 샷은 15fps(오브젝트 변형은 끊어서) → <샷>/lit_0000.png, alb_0000.png ..."""
import sys, os
if os.path.basename(sys.argv[0]).startswith("assets_px_"): sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import px_gate; px_gate.low(); px_gate.wait("3d", 2)   # 3D 렌더는 컴퓨터 전체에서 2개까지
import json, math, bpy
sys.path.insert(0, os.path.dirname(__file__))
import assets_bpy as A
A.RW, A.RH = 360, 640
import assets_ground as G
import assets_px_navy as PN
G.camo = lambda *a, **k: A.mat(A.OLIVE, 0.75)
R = math.radians

def k2_fire(k, t):  # 0.2초에 발사: 포신 후퇴(빠르게)·복귀(천천히) + 차체 뒤로 끄덕
    k["bar"].location = (1.6 - G.recoil(t, (0.2,), 0.8, 0.6), 0, 2.0)
    u = max(0.0, t - 0.2); k["body"].rotation_euler[1] = -R(2.2) * math.exp(-u * 5) * math.sin(u * 14) if t >= 0.2 else 0

CELLS = tuple(f"c{i}" for i in range(12))
SHOTS = {  # 이름: (빌드, 카메라 위치, 바라볼 점, 렌즈, 조명, 앵커 키, 길이(초, 0=정지 1장), 애니)
    "k2_side": (G.build_k2, (2.6, -12.5, 1.0), (2.6, 0, 2.0), 17, "day", ("muzzle", "tur"), 0, None),
    "k2_open": (G.build_k2, (6.6, -5.2, 0.85), (0.6, 0.4, 1.9), 20, "day", ("muzzle", "tur"), 0, None),
    "k2_fire": (G.build_k2, (6.6, -5.2, 0.85), (0.6, 0.4, 1.9), 20, "day", ("muzzle", "tur"), 1.2, k2_fire),
    # MD99·MD100 검독수리-B(PKMR)·비룡 (assets_px_navy.py)
    "pkmr_open": (PN.build_pkmr, (3.3, -3.6, 0.75), (-0.1, 0, 0.5), 22, "day", ("pod", "cell", "bow", "stern", "mast", "muzzle") + CELLS, 0, None),
    "pkmr_side": (PN.build_pkmr, (0.0, -14.0, 1.4), (0.0, 0, 0.55), 55, "day", ("pod", "cell", "bow", "stern", "mast", "muzzle") + CELLS, 0, None),
    "pkmr_stern": (PN.build_pkmr, (-4.0, -3.4, 1.7), (-1.2, 0, 0.45), 22, "day", ("pod", "cell", "bow", "stern", "mast") + CELLS, 0, None),
    "pkmr_pod": (PN.build_pkmr, (-1.7, -1.35, 0.9), (-1.42, 0, 0.6), 30, "day", ("pod", "stern", "mast") + CELLS, 0, None),
    "rk_side": (PN.build_rk_side, (0.0, -9.0, 0.6), (0.0, 0, 0.36), 50, "day", ("head", "mid", "tail", "top"), 0, None),
    "rk_cmp": (PN.build_rk_cmp, (0.0, -8.0, 3.0), (0.0, 0, 0.2), 46, "day", ("by_head", "by_tail", "by_top", "bg_head", "bg_tail", "bg_top"), 0, None),
}

def render(name, out, engine):
    build, cl, ct, lens, light, keys, dur, anim = SHOTS[name]
    A.ENGINE = engine; sc = A.reset(light)
    if engine == "CYCLES":
        bpy.ops.mesh.primitive_plane_add(size=60); g = bpy.context.object; g.is_shadow_catcher = True
        sc.cycles.samples = 24; sc.view_settings.view_transform = "Standard"; sc.view_settings.exposure = -1.8
        sc.view_layers[0].material_override = A.mat((0.8, 0.8, 0.8), 0.9)  # 흰 재질로 명암만
    else:
        sh = sc.display.shading; sh.light = "FLAT"; sh.show_cavity = False; sh.show_shadows = False; sh.show_object_outline = False
    k = build(); cam, tgt = A.camera(cl, ct, lens)
    if engine == "CYCLES": A.add_rim(A.LIGHTS[light], cl, ct)
    tag = "lit" if engine == "CYCLES" else "alb"; anc = []
    for f in range(max(1, int(dur * A.FPS3D))):
        if anim: anim(k, f / A.FPS3D)
        bpy.context.view_layer.update()
        sc.render.filepath = f"{out}/{name}_{tag}.png" if not dur else f"{out}/{name}/{tag}_{f:04d}.png"
        bpy.ops.render.render(write_still=True); anc.append({key: A.proj(sc, cam, k[key]) for key in keys})
    return anc if dur else anc[0]

if __name__ == "__main__":
    name, out = sys.argv[-2], os.path.abspath(sys.argv[-1]); os.makedirs(out, exist_ok=True)
    anc = render(name, out, "CYCLES"); render(name, out, "WORKBENCH")
    json.dump(anc, open(f"{out}/{name}_anchors.json", "w")); print("px shot done", name)
