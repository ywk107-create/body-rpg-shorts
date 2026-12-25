"""MD124 콜드 런치 3D 장면(화풍 v3, 밤). 달빛 층과 '불빛만 있는 층(이름F)'을 따로 렌더해 점화 순간 땅·차량이 물드는 것을 2D에서 섞는다.
차량·함정·잠수함·미사일은 특정 무기가 아닌 개략 형상. 단면은 y=0에서 자른 반쪽.
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_cold.py <샷,샷…> out/MD124/px3"""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(__file__))
import bpy
from mathutils import Vector
import assets_px_scene as S
from assets_px_scene import A, box, cyl, empty, mat, m, R, terrain, rock, grass, shard
OLV, DK, STL, RUB, GLS, LMP = (0.30, .34, .17), (.06, .065, .05), (.35, .36, .34), (.03, .03, .03), (.05, .08, .10), (1, .95, .8)
def mt(c): return mat(c, .8)

def shell(name, x, y, r, th, z0, z1, amp=0.0, zc=0.0, wd=.8, inner="dark", outer=None, half=True, n=40, nz=36, jag=0.0):
    """원통 껍질. half면 앞쪽(-y) 절반을 잘라 속이 보임. amp=가운데가 부풀어 찌그러짐. 안쪽·바깥·잘린 면 재질을 따로"""
    a0, a1 = (0, math.pi) if half else (0, 2 * math.pi); vs, fs, mi = [], [], []
    for k in range(nz + 1):
        z = z0 + (z1 - z0) * k / nz; b = amp * math.exp(-((z - zc) / wd) ** 2)
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n; q = b * (1 + jag * math.sin(z * 17 + i * .9)); c, s = math.cos(a), math.sin(a)
            vs += [(x + c * (r + q), y + s * (r + q), z), (x + c * (r + th + q), y + s * (r + th + q), z)]
    w = 2 * (n + 1); f = lambda *v, c: (fs.append(v), mi.append(c))
    for k in range(nz):
        for i in range(n):
            p = k * w + i * 2; f(p, p + w, p + w + 2, p + 2, c=0); f(p + 1, p + 3, p + w + 3, p + w + 1, c=1)
        if half:
            for i in (0, n): p = k * w + i * 2; f(p, p + 1, p + w + 1, p + w, c=2)
    for k in (0, nz):
        for i in range(n): p = k * w + i * 2; f(p, p + 2, p + 3, p + 1, c=2)
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    for c in (m(inner), outer or mt(OLV), m("sec")): me.materials.append(c)
    me.polygons.foreach_set("material_index", mi); me.update(); return o

def missile(x, y, z, L=3.4, r=.40):
    """세운 미사일(개략): 뾰족한 앞 + 통 + 띠 + 이음 고리 + 노즐 + 접힌 날개. z=꼬리 끝"""
    e = empty("ms", (0, 0, 0)); nl = r * 2.6; W_ = m("white")
    cyl("ms_noz", (x, y, z + .16), r * .72, .32, mt(DK), "Z", e, r2=r * .42); cyl("ms_b", (x, y, z + .3 + (L - nl - .3) / 2), r, L - nl - .3, W_, "Z", e, verts=32)
    for k, h, c in ((.36, .10, "burnt"), (.52, .05, "steel"), (.80, .16, "copper"), (.965, .06, "burnt")): cyl(f"ms_r{k}", (x, y, z + .3 + (L - nl - .3) * k), r * 1.03, h, m(c), "Z", e, verts=32)
    z1 = z + L - nl; cyl("ms_n1", (x, y, z1 + nl * .25), r, nl * .5, W_, "Z", e, verts=32, r2=r * .70); cyl("ms_n2", (x, y, z1 + nl * .70), r * .70, nl * .4, m("copper"), "Z", e, verts=32, r2=r * .22); cyl("ms_n3", (x, y, z1 + nl * .95), r * .22, nl * .1, mt(DK), "Z", e, verts=24, r2=.01)
    for i in range(4):
        a = R(35 + i * 90); box(f"ms_f{i}", (x + math.cos(a) * r * 1.35, y + math.sin(a) * r * 1.35, z + .62), (r * .9, .05, .62), m("steel"), e, rot=(0, 0, a), bevel=0)
    box("ms_line", (x + r * .25, y - r * .97, z + L * .38), (.05, .05, L * .42), m("steel"), e, bevel=0); return e

TX = 3.45
def truck(tube=True):
    """8륜 발사 차량(개략): 왼쪽이 앞. 뒤에 세운 발사관"""
    C, D, T, Q = mt(OLV), mt(DK), mt(STL), mt(RUB); H_ = m("brick")
    box("ch", (-1.1, 0, 1.18), (7.6, 1.5, .34), D); box("dk", (-.6, 0, 1.46), (6.4, 2.7, .22), C)
    box("cab", (-4.0, 0, 2.0), (1.7, 2.7, 1.5), C, bevel=.1); box("cabt", (-3.85, 0, 2.86), (1.3, 2.4, .26), C, bevel=.08); box("wsh", (-4.86, 0, 2.3), (.06, 2.2, .62), mt(GLS), bevel=0)
    for k, x in enumerate((-4.35, -3.55)): box(f"win{k}", (x, -1.36, 2.32), (.62, .05, .56), mt(GLS), bevel=0); box(f"dr{k}", (x, -1.37, 1.66), (.70, .03, .56), H_, bevel=.02); box(f"hd{k}", (x + .2, -1.40, 1.86), (.16, .04, .05), T, bevel=0)
    box("bmp", (-4.98, 0, 1.22), (.22, 2.7, .42), D); box("lamp", (-5.10, -1.05, 1.30), (.06, .30, .2), mt(LMP), bevel=0)
    for k, x in enumerate((-2.45, -1.35, -.1, 1.1)): box(f"bx{k}", (x, -.95, 2.02), (1.02, .75, .86), (C, H_)[k % 2], bevel=.05); box(f"bxl{k}", (x, -1.34, 2.2), (.3, .04, .08), T, bevel=0)
    for k in range(3): cyl(f"tank{k}", (-2.2 + k * 1.5, .5, 2.05), .36, 1.1, H_, "X")
    for s in (-1, 1):
        for k, x in enumerate((-4.0, -2.55, .1, 1.55)):
            cyl(f"wh{s}{k}", (x, s * 1.25, .64), .64, .46, Q, "Y", verts=28); cyl(f"wr{s}{k}", (x, s * 1.49, .64), .36, .06, C, "Y", verts=20); cyl(f"wc{s}{k}", (x, s * 1.54, .64), .14, .08, T, "Y", verts=10)
            box(f"fd{s}{k}", (x, s * 1.25, 1.36), (1.3, .5, .06), D, bevel=0)
        for k, x in enumerate((-1.2, 2.45)): cyl(f"jk{s}{k}", (x, s * 1.45, .62), .11, 1.2, T, "Z"); cyl(f"jp{s}{k}", (x, s * 1.45, .06), .36, .12, D, "Z")
    cyl("mast", (-3.2, .9, 4.0), .03, 2.2, D, "Z", verts=6)
    box("er1", (2.35, 0, 1.75), (.5, 1.2, .9), D); cyl("ram", (2.35, -.55, 2.4), .13, 2.1, T, "Z").rotation_euler = (0, R(42), 0)
    if tube:
        cyl("tb", (TX, 0, 3.05), .66, 4.7, C, "Z", verts=40)
        for k in range(5): cyl(f"tr{k}", (TX, 0, .85 + k * 1.08), .73, .13, H_ if k % 2 else D, "Z", verts=40)
        cyl("tm", (TX, 0, 5.38), .74, .16, T, "Z", verts=40); cyl("tin", (TX, 0, 5.47), .60, .02, m("dark"), "Z", verts=32)
        box("tpl", (TX - .1, -.72, 3.6), (.42, .05, .5), m("white"), bevel=0); box("cab1", (TX + .5, -.5, 2.6), (.09, .09, 3.4), D, bevel=0)
        cyl("lid", (TX + 1.02, .1, 5.78), .70, .12, H_, "X", verts=32); box("hng", (TX + .82, .1, 5.36), (.4, .3, .14), T, bevel=0)
    cyl("tft", (TX, 0, .45), .84, .55, D, "Z", verts=32)

def yard_props():
    for i, (x, y, r) in enumerate(((5.6, -3.4, .28), (-6.6, -2.6, .35), (.8, -4.4, .24), (-3.0, -5.2, .30), (6.8, 3.5, .5), (4.2, -6.0, .22), (-7.5, 5, .6))): rock(x, y, r, i)
    for i, (x, y, h) in enumerate(((-1.8, -4.1, .4), (5.2, -4.6, .45), (2.6, -5.2, .4), (-5.6, -4.4, .5), (7.0, -2.0, .5))): grass(x, y, h, i)
    for k in range(9): box(f"fp{k}", (-14 + k * 3.6, 11, 1.1), (.12, .12, 2.2), mt(STL), bevel=0)
    for z in (.7, 1.4, 2.1): box(f"fw{z}", (0, 11, z), (34, .04, .05), mt(DK), bevel=0)
    for x in (-7.4, 9.0): cyl(f"lm{x}", (x, 8, 3.2), .09, 6.4, mt(STL), "Z", verts=8); box(f"lh{x}", (x, 7.9, 6.4), (1.1, .2, .36), mt(LMP), bevel=0)

YCAM = ((3.4, -20, 1.75), (.35, 0, 5.15), 32)
far = lambda c: Vector(c[0]) + Vector((c[1][0] - c[0][0], c[1][1] - c[0][1], 0)) * 900
def s_yard():
    truck(); terrain(7.5); yard_props(); return dict(cam=YCAM, a=dict(mouth=Vector((TX, 0, 5.46)), base=Vector((TX, 0, .2)), hz=far(YCAM)), fire=((TX - .4, -1.9, 7.2), 1500))
def s_yardm(): missile(TX, 0, 5.46, 3.5, .52); return dict(cam=YCAM, a=dict(tail=Vector((TX, 0, 5.46)), nose=Vector((TX, 0, 8.96))))

# ---- 핫 런치: 함정 갑판 아래 발사관 단면 ----
HCAM = ((1.9, -22, 2.5), (.35, 0, -1.62), 60); HX, HR, HZ = -.25, .60, -4.5
def ship(amp=0.0, load=True):
    D = 3.0; deck = mt(STL); C = mt(OLV)
    for a, b in ((-4.2, -2.62), (-1.38, HX - HR - .12), (HX + HR + .12, 1.02), (1.62, 4.6)):           # 갑판: 구멍 사이 판
        box(f"dk{a}", ((a + b) / 2, D, -.09), (b - a, 2 * D, .18), deck, bevel=0); box(f"dc{a}", ((a + b) / 2, -.01, -.09), (b - a, .03, .17), m("sec"), bevel=0)
    box("dkb", (0, 9, -.09), (12, 9.4, .18), deck, bevel=0)
    for k in range(8): cyl(f"rl{k}", (-4 + k * 1.15, 12, .5), .03, 1.0, m("white"), "Z", verts=6)
    for z in (.55, 1.0): box(f"rw{z}", (0, 12, z), (10, .03, .03), m("white"), bevel=0)
    shell("tubeA", HX, 0, HR, .12, HZ, 0, amp, -2.5, .75, jag=.10 if amp else 0)
    shell("tubeB", -2.0, 0, .50, .12, HZ + .5, 0); cyl("capB", (-2.0, .32, .06), .64, .12, C, "Z", verts=32)
    if load: missile(-2.0, .04, HZ + .75, 3.0, .33)
    cyl("lidA", (HX + .86, .5, .66), .62, .12, C, "X", verts=32); box("lh", (HX + .80, .5, .06), (.2, .5, .12), mt(DK), bevel=0)
    # 배기 통로: 아래 방 → 오른쪽 수직 굴뚝 → 갑판
    box("pl_b", (.3, .7, HZ - .02), (.0, .0, .0), C, bevel=0)
    box("pbk", (.35, .72, HZ - .36), (2.56, .06, .72), m("dark"), bevel=0); box("pfl", (.35, .36, HZ - .78), (2.8, .72, .12), m("sec"), bevel=0); box("pl", (-1.0, .36, HZ - .36), (.12, .72, .72), m("sec"), bevel=0)
    box("ubk", (1.32, .72, (HZ - .7) / 2), (.60, .06, -HZ + .7), m("dark"), bevel=0); box("ul", (.99, .36, HZ / 2 - .0), (.10, .72, -HZ - .02), m("sec"), bevel=0); box("ur", (1.67, .36, (HZ - .8) / 2), (.12, .72, -HZ + .8), m("sec"), bevel=0)
    box("ptop", (.72, .36, HZ + .03), (.44, .72, .10), m("sec"), bevel=0)
    # 뒤편 함정 내부: 칸막이·층 바닥·관·상자
    box("back", (0, 2.2, -3.2), (12, .1, 6.2), mt(DK), bevel=0)
    for k in range(11): box(f"rib{k}", (-4.8 + k * .96, 2.05, -3.2), (.10, .2, 6.2), mt(STL) if k % 3 == 0 else mt(DK), bevel=0)
    for z in (-1.55, -3.1, -4.65): box(f"fl{z}", (0, 1.4, z), (12, 1.4, .10), mt(STL), bevel=0); [box(f"fc{z}{a}", ((a + b) / 2, .69, z), (b - a, .03, .10), m("sec"), bevel=0) for a, b in ((-4.6, -2.7), (1.75, 4.6))]
    for k, (y, r, c) in enumerate(((-.42, .09, "copper"), (-.68, .06, "steel"), (-2.0, .08, "steel"), (-3.45, .10, "copper"), (-3.75, .06, "steel"))): cyl(f"pp{k}", (0, 1.7, y), r, 12, m(c), "X", verts=12)
    for k, (x, z, w, h) in enumerate(((2.45, -1.12, .7, .72), (3.3, -1.2, .6, .56), (2.6, -2.62, .9, .82), (3.55, -2.72, .5, .62), (2.4, -4.22, .6, .74), (3.2, -4.3, .8, .58), (-3.15, -1.15, .5, .7), (-3.2, -2.7, .55, .66), (-3.1, -4.25, .5, .7))):
        box(f"cb{k}", (x, 1.15, z), (w, .6, h), C if k % 2 else m("brick"), bevel=.03)
        for j in range(3): box(f"cl{k}{j}", (x - w * .28 + j * w * .28, .84, z + h * .22), (.09, .03, .09), (m("copper"), mt(LMP), m("steel"))[j], bevel=0)
    box("hull", (0, 1.2, -5.62), (12, 2.4, .2), m("steel"), bevel=0); box("hullc", (0, -.01, -5.62), (12, .03, .19), m("sec"), bevel=0)
    for k in range(9): box(f"hf{k}", (-4.4 + k * 1.1, .9, -5.4), (.08, 1.4, .30), mt(STL), bevel=0)
HF = ((HX, -.35, HZ + .4), 130)
def s_hot(amp=0.0): ship(amp); return dict(cam=HCAM, a=dict(mouth=Vector((HX, 0, 0)), bot=Vector((HX, 0, HZ)), wl=Vector((HX - HR, 0, -2)), wr=Vector((HX + HR, 0, -2)), up=Vector((1.32, 0, 0)), upb=Vector((1.32, 0, HZ - .36)), pl=Vector((HX, 0, HZ - .4)), dk=Vector((-3.4, 0, -.05)), hz=far(HCAM)), fire=HF)
def s_hotm(): missile(HX, 0, HZ + .35, 3.0, .43); return dict(cam=HCAM, a=dict(tail=Vector((HX, 0, HZ + .35)), nose=Vector((HX, 0, HZ + 3.35))))

# ---- 콜드 런치: 세운 발사관 단면 ----
CCAM = ((3.6, -20, 1.9), (2.35, 0, 4.62), 40); CB, CT = .75, 4.75
def s_cold():
    truck(False); terrain(7.5); yard_props(); shell("ctube", TX, 0, .62, .15, CB, CT)
    for k in range(4): shell(f"cr{k}", TX, 0, .77, .08, CB + .25 + k * 1.15, CB + .42 + k * 1.15, outer=mt(DK), nz=1)
    shell("cm", TX, 0, .62, .24, CT - .12, CT + .08, outer=mt(STL), nz=1)
    cyl("cflo", (TX, 0, CB - .06), .77, .12, m("sec"), "Z", verts=32)
    shell("gg", TX, 0, .26, .08, CB, CB + .46, inner="expl", outer=m("steel"), nz=2); cyl("ggc", (TX, .02, CB + .2), .25, .38, m("expl"), "Z", verts=24); cyl("ggn", (TX, 0, CB + .52), .16, .14, m("copper"), "Z", verts=20, r2=.26)
    cyl("lid", (TX + 1.12, .3, CT + .42), .72, .12, m("brick"), "X", verts=32)
    return dict(cam=CCAM, a=dict(mouth=Vector((TX, 0, CT)), bot=Vector((TX, 0, CB)), gg=Vector((TX + .3, 0, CB + .25)), wl=Vector((TX - .62, 0, 2)), wr=Vector((TX + .62, 0, 2)), hz=far(CCAM)), fire=((TX - .3, -1.9, 6.6), 1300))
def s_coldm():
    missile(TX, 0, CB + .85, 2.75, .44); cyl("sab", (TX, 0, CB + .78), .60, .14, m("steel"), "Z", verts=32); cyl("sab2", (TX, 0, CB + .69), .56, .06, mt(DK), "Z", verts=32)
    return dict(cam=CCAM, a=dict(tail=Vector((TX, 0, CB + .85)), sab=Vector((TX, 0, CB + .66)), nose=Vector((TX, 0, CB + 3.6))))

# ---- 잠수함(개략) ----
SCAM = ((3.9, -26, 7.5), (.45, 0, 3.3), 40); SX = 1.5
def s_sub():
    D, T = m("steel"), mt(STL); H_ = 1.15
    cyl("hl", (0, 0, 0), H_, 8.2, D, "X", verts=48); bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, radius=H_, location=(-4.1, 0, 0)); o = bpy.context.object; o.scale = (1.25, 1, 1); o.data.materials.append(D); bpy.ops.object.shade_smooth()
    cyl("tl", (5.35, 0, 0), H_, 2.5, D, "X", verts=48, r2=.22); cyl("pr", (6.7, 0, 0), .20, .3, T, "X")
    for a in range(5): b = box(f"pb{a}", (6.75, math.sin(a * 1.257) * .5, math.cos(a * 1.257) * .5), (.08, .22, .85), m("copper"), rot=(-a * 1.257, 0, 0), bevel=0)
    for z in (.85, -.85): box(f"rd{z}", (5.9, 0, z), (.7, .10, 1.2), D, bevel=.03)
    for y in (.85, -.85): box(f"rh{y}", (5.9, y, 0), (.7, 1.2, .10), D, bevel=.03)
    box("dkc", (1.3, 0, 1.12), (5.4, 1.3, .32), D, bevel=.1); box("sail", (-2.35, 0, 1.75), (1.7, .52, 1.6), D, bevel=.16); box("sf", (-2.45, 0, 2.05), (.7, 2.2, .09), D, bevel=.03)
    for k, x in enumerate((-2.7, -2.35, -2.0)): cyl(f"ps{k}", (x, 0, 2.8), .045, .7 + .3 * (k % 2), T, "Z", verts=8)
    for k in range(6):
        x = -.75 + k * .75
        cyl(f"ht{k}", (x, 0, 1.30), .27, .05, T if k != 3 else m("dark"), "Z", verts=24)
        if k == 3: cyl("hopen", (x + .30, .1, 1.56), .27, .05, T, "X", verts=24)
    for k in range(9): box(f"sm{k}", (-3.6 + k * .95, -1.13, .1), (.03, .06, .9), mt(DK), bevel=0)
    box("wl", (.3, -1.08, -.42), (9, .06, .05), m("copper"), bevel=0)
    return dict(cam=SCAM, a=dict(hat=Vector((SX, 0, 1.32)), sail=Vector((-2.35, 0, 2.5)), c=Vector((0, 0, 0))), fire=((SX, -1.5, 9), 1500))
def s_subm(): missile(SX, 0, 1.32, 2.9, .30); return dict(cam=SCAM, a=dict(tail=Vector((SX, 0, 1.32)), nose=Vector((SX, 0, 4.22))))

# ---- 하늘을 오르는 대형 미사일 ----
def s_fly():
    e = missile(0, 0, 0, 6.4, .80); bpy.context.view_layer.update(); e.rotation_euler = (R(16), R(24), 0); bpy.context.view_layer.update()
    return dict(cam=((0, -20, 2.4), (.8, 0, 1.9), 50), a=dict(tail=e.matrix_world @ Vector((0, 0, 0)), nose=e.matrix_world @ Vector((0, 0, 6.4))), fire=((-.7, -1.6, -1.6), 420))

SHOTS = dict(yard=s_yard, yardm=s_yardm, hot=s_hot, hotm=s_hotm, cold=s_cold, coldm=s_coldm, sub=s_sub, subm=s_subm, fly=s_fly, **{f"brk{i}": (lambda i=i: s_hot(.022 * i)) for i in range(1, 9)})

def render(name, out, shots=None, sun=None, energy=3.0, amb=.16):
    """<샷>_lit·_alb·_oid + (불빛 정보가 있으면) <샷>F_lit·_alb·_oid = 점광원만 켠 층"""
    f = (shots or SHOTS)[name]; fire = None
    for tag in ("lit", "alb", "oid", "fir"):
        if tag == "fir" and not fire: break
        A.ENGINE = "CYCLES" if tag in ("lit", "fir") else "WORKBENCH"; sc = A.reset("day"); k = f(); fire = k.get("fire")
        for l in [o for o in sc.objects if o.type == "LIGHT"]: bpy.data.objects.remove(l, do_unlink=True)
        if tag in ("lit", "fir"):
            w = sc.world; w.node_tree.links.clear(); bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (1, 1, 1, 1); bg.inputs["Strength"].default_value = amb if tag == "lit" else 0
            if tag == "lit": bpy.ops.object.light_add(type="SUN"); s = bpy.context.object; s.rotation_euler = (sun or S.SUN).to_track_quat("Z", "Y").to_euler(); s.data.energy = energy; s.data.angle = R(.6)
            else: bpy.ops.object.light_add(type="POINT", location=fire[0]); s = bpy.context.object; s.data.energy = fire[1]; s.data.shadow_soft_size = .15
            sc.cycles.samples = 64; sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; sc.view_settings.exposure = 0; sc.view_layers[0].material_override = mat((.8, .8, .8), 1.0)
        else:
            sh = sc.display.shading; sh.light = "FLAT"; sh.show_cavity = sh.show_shadows = sh.show_object_outline = False; sh.color_type = "MATERIAL" if tag == "alb" else "RANDOM"
        cam, _ = A.camera(*k["cam"]); cam.data.clip_end = 40000; bpy.context.view_layer.update()
        sc.render.filepath = f"{out}/{name}F_lit.png" if tag == "fir" else f"{out}/{name}_{tag}.png"; bpy.ops.render.render(write_still=True)
    if fire:
        import shutil
        for q in ("alb", "oid"): shutil.copy2(f"{out}/{name}_{q}.png", f"{out}/{name}F_{q}.png")
    json.dump({n: A.proj(sc, cam, v) for n, v in k["a"].items()}, open(f"{out}/{name}_anchors.json", "w")); print("scene done", name, json.load(open(f"{out}/{name}_anchors.json")))

if __name__ == "__main__":
    out = os.path.abspath(sys.argv[-1]); os.makedirs(out, exist_ok=True)
    for n in sys.argv[-2].split(","): render(n, out)
