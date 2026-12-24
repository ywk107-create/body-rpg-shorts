"""화풍 v3 바다 3D 장면(MD105 홍상어) — 구축함·홍상어·낙하산·잠수함을 '같은 노을 해'로 비춘다(모형 함수는 assets_sea·assets_px_shark 그대로).
물 자리는 z=0 흙(soil) 판으로 두고, 그림 쪽(px_look.ocean)이 물결로 바꿔 칠한다(판에 진 그림자 = 물 위 그림자). 형상은 공개 사진 수준 단순화, 내부 배치는 개념.
사용: MIL_GPU=OPTIX <bpy python> mil/assets_px_sea.py <샷,…> out/px3_md105
샷: ship(전경 3/4) deck(발사대 가까이) up(세로 홍상어) ups(작게) fly(비행 3/4) side(옆) in0~2(껍질 벗긴 속, 가로 타일) sh0·sh1·sh2a·sh2b(앞·가운데·뒤 껍질) frt(어뢰+낙하산 통) mot(로켓부)
     para0~4(낙하산 펼침) can(빈 낙하산) torp(물속 어뢰) sub(잠수함) subs(작게)"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(__file__))
import bpy
from mathutils import Vector
import assets_px_scene as SC
import assets_px_shark as SH
import assets_sea as S
from assets_bpy import box, cyl, empty
m, R = SC.m, math.radians
def bymat(c, *a, **k):
    r, g, b = c[:3]; y = (r + g + b) / 3
    if r > .4 and b < .2: return m("copper")
    return m("white" if y > .6 else "steel" if y > .12 else "dark" if y > .04 else "burnt")
S.mat = SH.mat = bymat; S.sea = lambda k, *a, **kw: k                                                                         # 재질 이름 통일, 옛 바다·항적은 만들지 않음
HZ = Vector((-9000, 9000, 2.0))
def drop(*pre):
    for o in list(bpy.context.scene.objects):
        if o.name.startswith(pre): bpy.data.objects.remove(o, do_unlink=True)
def keep(*pre):
    for o in list(bpy.context.scene.objects):
        if o.type == "MESH" and not o.name.startswith(pre): bpy.data.objects.remove(o, do_unlink=True)
def water(z=0.0, s=4000): bpy.ops.mesh.primitive_plane_add(size=s, location=(0, 0, z)); bpy.context.object.name = "water"; bpy.context.object.data.materials.append(m("soil"))

# ---- 구축함 ----
def ddg():
    k = S.build_ddg(); drop("sm_", "vls_hole"); r = k["root"]
    for s in (-1, 1):                                                                                                            # 난간·현창·물때 줄(결)
        for i in range(26): x = -7.9 + i * .60; cyl(f"rl{s}{i}", (x, s * .99 * min(1, max(.03, (8.3 - x) / 4.98) ** .62 if x > 3.3 else 1), .75 + .35 * max(0, ((x + 8.3) / 16.6 - .55) / .45) ** 2 + .10), .008, .2, m("dark"), "Z", r, verts=5)
        for i in range(9): box(f"pw{s}{i}", (1.4 + i * .2, s * .885, 1.12), (.07, .01, .07), m("burnt"), r, bevel=0)
    for i, x in enumerate((-6.2, -3.4, -.4, 3.2)): box(f"seam{i}", (x, -1.045, .38), (.02, .02, .6), m("dark"), r, bevel=0)
    return k
VLS = Vector((4.36, .165, 1.02))
def s_ship(): ddg(); water(); return dict(cam=((15.5, -10.5, 1.9), (2.6, 0, 2.55), 30), a=dict(vls=VLS, bow=Vector((8.2, 0, 1.2)), wl=Vector((8.0, -.1, 0)), wl2=Vector((-8, -1, 0)), up1=VLS + Vector((0, 0, 1)), mast=Vector((1.75, 0, 3.9)), hz=HZ))
def s_deck(): ddg(); water(); return dict(cam=((7.5, -3.3, 1.75), (3.75, .1, 1.95), 30), a=dict(vls=VLS, up1=VLS + Vector((0, 0, 1)), hz=HZ))

# ---- 홍상어 ----
def rs(rot=(0, 0, 0), loc=(0, 0, 0), s=1.0, torp=False):
    k = SH.build_rs(torp); r = k["root"]; r.location = (0, 0, 0); bpy.context.view_layer.update()
    if not torp:                                                                                                                 # 뼈대 띠·점검창·볼트
        for i, x in enumerate((-1.75, -.75, -.42, .22)): cyl(f"zz_band{i}", (x, 0, 0), .187, .035, m("dark" if i % 2 else "steel"), "X", r, verts=24)
        for i, x in enumerate((-1.45, -1.05, .05)): box(f"zz_p{i}", (x, -.178, .02), (.16, .02, .09), m("steel"), r, bevel=0)
    drop("t_band"); cyl("t_bandc", ((.55 if torp else 1.90), 0, 0), .166, .08, m("copper"), "X", r, verts=24)
    for i, x in enumerate((-.5, .1, .35) if torp else (.95, 1.45, 1.7)): cyl(f"tz_band{i}", (x, 0, 0), .164, .02, m("steel"), "X", r, verts=24)
    r.location = loc; r.rotation_euler = rot; r.scale = (s,) * 3; bpy.context.view_layer.update(); return k
def kv(k, *n): return {q: k[q].matrix_world.translation.copy() for q in n if q in k}
KS = ("nose", "band", "ttail", "tmid", "tail", "chute", "motor", "sep")
def s_up(s, lens): k = rs((0, R(-90), 0), s=s); return dict(cam=((3.2, -8.5, -1.0), (0, 0, .1), lens), a=kv(k, *KS))
def s_fly(): k = rs((R(10), R(-6), 0)); return dict(cam=((4.6, -6.2, -1.7), (.02, 0, 0), 32), a=kv(k, *KS))
SIDE = ((.2, -9, .9), (.16, 0, 0), 41)
def s_side(only=None):
    k = rs((R(8), 0, 0))
    if only: keep(*only)
    return dict(cam=SIDE, a=kv(k, *KS))
def half(name, x0, x1, r, c, par, a0, a1, n=18, r1=None, sec="sec"):
    """반쪽 껍질(각 a0~a1도가 남는 부분). 두께 있는 통, 잘린 가장자리는 단면색"""
    r1 = r1 or r; t = .028; vs = []; fs = []; mi = []
    for i in range(n + 1):
        a = R(a0 + (a1 - a0) * i / n); c_, s_ = math.cos(a), math.sin(a)
        for x, q in ((x0, r), (x1, r1), (x1, r1 - t), (x0, r - t)): vs.append((x, c_ * q, s_ * q))
    for i in range(n):
        p, q = i * 4, i * 4 + 4
        for e in range(4): fs.append((p + e, p + (e + 1) % 4, q + (e + 1) % 4, q + e)); mi.append(0 if e == 0 else 1 if e in (1, 3) else 2)
    for e in (0, n * 4): fs.append((e, e + 1, e + 2, e + 3)); mi.append(1)
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    for q in (c, sec, "dark"): me.materials.append(m(q))
    for p, q in zip(me.polygons, mi): p.material_index = q
    me.update(); o.parent = par; return o
PARTS = ((.32, 1.62), (-.42, .29), (-2.0, -.45))
PU = 183.0; TILE = 360 / PU; CX0 = 1.28                                                                      # 단면은 가로로 길어 360칸 타일 3장으로 나눠 렌더(거의 평행 투영)
def cutc(i): x = CX0 - TILE * i; return ((x, -39.5, 6.2), (x, 0, 0), PU * 36 / 640 * 40)
def s_in(tile):
    """앞이 +X: 덮개 안의 경어뢰 / 접힌 낙하산 / 로켓(추진제 단면·노즐) — 배치 순서만 보이는 개념"""
    root = empty("c", (0, 0, 0))
    for i, (a, b) in enumerate(PARTS): half(f"bk{i}", a, b, .30, "white", root, -110, 110)
    half("nose_s", 1.62, 1.95, .30, "white", root, -110, 110, r1=.12)
    cyl("t_b", (.98, 0, 0), .19, 1.02, m("steel"), "X", root, verts=26); S.sph("t_n", (1.49, 0, 0), .19, (1.5, 1, 1), m("steel"), root); cyl("t_o", (1.30, 0, 0), .196, .07, m("copper"), "X", root, verts=26)
    for i, x in enumerate((.62, .86, 1.1)): cyl(f"t_s{i}", (x, 0, 0), .195, .025, m("dark"), "X", root, verts=26)
    c = cyl("t_t", (.40, 0, 0), .19, .16, m("dark"), "X", root, verts=26, r2=.10); c.rotation_euler[1] = -math.pi / 2
    rn = random.Random(3)
    for i in range(7):                                                                                                           # 접힌 천 주름
        x = -.36 + i * .095; o = cyl(f"p{i}", (x, 0, 0), .235 + .02 * (i % 2), .088, m("bag" if i % 2 else "white"), "X", root, verts=9); o.rotation_euler = (rn.uniform(0, 1), math.pi / 2 + rn.uniform(-.12, .12), 0)
    for i in range(3): cyl(f"cord{i}", (-.05, -.24, -.1 + i * .1), .012, .62, m("copper"), "X", root, verts=6)
    cyl("g_o", (-1.12, 0, 0), .24, 1.18, m("steel"), "X", root, verts=26); box("g_cut", (-1.12, -.245, 0), (1.1, .03, .30), m("expl"), root, bevel=0); box("g_core", (-1.12, -.268, 0), (1.12, .02, .085), m("burnt"), root, bevel=0)
    for i in range(5): box(f"g_l{i}", (-1.55 + i * .22, -.264, 0), (.012, .02, .30), m("copper"), root, bevel=0)
    c = cyl("nz", (-1.86, 0, 0), .10, .24, m("copper"), "X", root, verts=22, r2=.2); c.rotation_euler[1] = -math.pi / 2; cyl("nz2", (-1.99, 0, 0), .2, .03, m("dark"), "X", root, verts=22)
    for i in (0, 1, 3):
        a = i * math.pi / 2 + R(45); o = box(f"fin{i}", (-1.72, math.cos(a) * .42, math.sin(a) * .42), (.42, .02, .28), m("steel"), root, rot=(a - math.pi / 2, 0, 0), bevel=0)
    return dict(cam=cutc(tile), a=dict(torp=Vector((.98, -.19, .06)), chute=Vector((-.08, -.24, .06)), rocket=Vector((-1.12, -.27, .1)), sep=Vector((.3, 0, .3)), nose=Vector((1.95, 0, 0)), tail=Vector((-2.0, 0, 0))))
def s_shell(i, tile):
    root = empty("c", (0, 0, 0)); a, b = PARTS[i]; half(f"f{i}", a, b, .30, "white", root, 110, 250)
    if i == 0: half("f_n", 1.62, 1.95, .30, "white", root, 110, 250, r1=.12)
    for q in range(3): box(f"w{q}", (a + (b - a) * (.2 + .3 * q), -.300, .02), (.09, .02, .07), m("steel"), root, bevel=0)
    return dict(cam=cutc(tile), a=dict(c=Vector(((a + b) / 2, -.3, 0))))
# ---- 낙하산에 매달린 경어뢰(코가 아래) ----
def s_para(u, torp=True):
    """u: 0=막 꺼낸 천 → 1=활짝"""
    n, rr = 24, 6; Rm = .28 + 1.0 * u; h = 1.25 - .55 * u; zt = 2.2
    for p in range(0, n, 2):
        vs = [(0, 0, zt + h * .98)]; fs = []
        for i in range(1, rr + 1):
            a = R(90 * i / rr)
            for e in range(3): th = 6.2832 * (p + e) / n; q = Rm * math.sin(a) * (1 - .07 * (e != 1) * (i / rr)); vs.append((q * math.cos(th), q * math.sin(th), zt + h * math.cos(a) - .05 * (e == 1) * (i == rr)))
        fs = [(0, 1, 2), (0, 2, 3)] + [(1 + i * 3 + e, 4 + i * 3 + e, 5 + i * 3 + e, 2 + i * 3 + e) for i in range(rr - 1) for e in (0, 1)]; S.mesh(f"pt{p}", vs, fs, m("white" if (p // 2) % 3 else "copper"))
    for p in range(0, n, 3):
        th = 6.2832 * p / n; a, b = Vector((Rm * .95 * math.cos(th), Rm * .95 * math.sin(th), zt)), Vector((0, 0, .55)); o = cyl(f"ln{p}", (a + b) / 2, .008, (a - b).length, m("dark"), "Z", None, verts=5); o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    k = rs((R(0), R(90), 0), (0, 0, -.68), 1.0, True) if torp else {}
    return dict(cam=((2.6, -9.6, 2.3), (0, 0, 1.0), 41), a={**kv(k, "nose", "ttail"), "top": Vector((0, 0, zt + h)), "knot": Vector((0, 0, .55))})
def s_torp(lens=46): k = rs((R(12), R(7), 0), torp=True); return dict(cam=((1.9, -5.6, 1.3), (0, 0, 0), lens), a=kv(k, "nose", "band", "ttail"))
def s_sub(lens):
    S.mat = lambda c, *a, **k: m("burnt") if sum(c) < .02 else m("steel"); k = S.build_sub(); S.mat = bymat; r = k["root"]
    for i, x in enumerate((-1.6, -.5, .6, 2.2)): cyl(f"sz{i}", (x, 0, 0), .484, .02, m("burnt"), "X", r, verts=32)
    for i in range(5): box(f"hs{i}", (-1.4 + i * .75, -.40, .27), (.16, .02, .1), m("burnt"), r, rot=(R(-34), 0, 0), bevel=0)
    for a in range(7): t = a * 6.2832 / 7; o = box(f"bl{a}", (-4.42, math.cos(t) * .24, math.sin(t) * .24), (.03, .13, .42), m("copper"), r, rot=(t - 1.57, .5, 0), bevel=0)
    r.rotation_euler = (0, R(3), R(14)); bpy.context.view_layer.update(); W_ = r.matrix_world
    return dict(cam=((-7.5, -13.5, 3.2), (-.2, 0, .2), lens), a=dict(prop=W_ @ Vector((-4.45, 0, 0)), bow=W_ @ Vector((3.9, 0, .1)), sail=W_ @ Vector((1.5, 0, 1.3)), mid=W_ @ Vector((0, 0, 0))))

SC.SHOTS.update({"ship": s_ship, "deck": s_deck, "up": lambda: s_up(1.0, 39), "ups": lambda: s_up(1.0, 6), "fly": s_fly, "side": s_side, "frt": lambda: s_side(("t_", "tz", "chute", "seam", "wg", "zz_band2", "zz_band3", "zz_p2")),
                 "mot": lambda: s_side(("motor", "noz", "fin", "zz_band0", "zz_band1", "zz_p0", "zz_p1", "seam2")), **{f"in{i}": (lambda i=i: s_in(i)) for i in range(3)}, "sh0": lambda: s_shell(0, 0), "sh1": lambda: s_shell(1, 1), "sh2a": lambda: s_shell(2, 1), "sh2b": lambda: s_shell(2, 2),
                 **{f"para{i}": (lambda u=u: s_para(u)) for i, u in enumerate((0, .2, .5, .85, 1.0))}, "can": lambda: s_para(.75, False), "torp": s_torp, "torps": lambda: s_torp(19), "sub": lambda: s_sub(37), "subs": lambda: s_sub(20)})
if __name__ == "__main__":
    out = os.path.abspath(sys.argv[-1]); os.makedirs(out, exist_ok=True)
    for n in sys.argv[-2].split(","): SC.render(n, out)
