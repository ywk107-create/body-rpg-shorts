"""MD146 전투기 세대 3D: F-86(공개 치수 11.4 x 11.3 x 4.5 m, 표식 없음)과 특정 기종이 아닌 세대별 개략 전투기 5대, 1~5번 칸(원판 + 입체 숫자), 팝업북 두 권.
샷: a(1→2번 칸으로 튕김 60장) i(머뭇거리다 1→2, 첫 장면으로 60) b(프로펠러기를 앞지르는 제트기 60) c(옆모습 12) d(조종석 48) e(전기 신호 배선 60) f0·f1(정면 12·12) sc(레이더 화면 1) g(다섯 칸 52) h(팝업북 54)
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_gen.py 샷,샷 out/MD146/px3 [장번호]"""
from assets_px_notch import *
import assets_px_land as LD
from px_gen_mat import GM
S.M.update({k: c for k, (c, _) in GM.items()})
FPS = 15
class J:
    """뿌리(empty) 하나로 움직이는 덩이"""
    def __init__(s, r): s.r = r; r["keep_"] = 1; s.o = [r] + list(r.children_recursive); [o.__setitem__("keep_", 1) for o in s.o]; s.kids = [o for o in s.o if o.type == "MESH"]
    def set(s, M): s.r.matrix_world = M
    def show(s, on=True):
        for o in s.kids: o.hide_render = not on
def mv(x, y, z, yaw=0, pit=0, ro=0, s=1.0, sq=1.0):
    """자리·기수 방향·숙임·기울기·크기·눌림(1보다 작으면 납작)"""
    w = 1 / math.sqrt(sq); return Matrix.Translation((x, y, z)) @ Matrix.Diagonal((w, w, sq, 1)) @ E(0, 0, yaw) @ E(0, pit, 0) @ E(ro, 0, 0) @ Matrix.Scale(s, 4)
def grp(fn):
    """fn이 만든 것 전부를 empty 하나에 매단다"""
    b = set(bpy.data.objects); fn(); bpy.context.view_layer.update(); r = empty("gr", (0, 0, 0))
    for o in [o for o in bpy.data.objects if o not in b and o is not r]:
        if o.parent is None: o.parent = r
    return J(r)

# ---------------- 비행기 ----------------
def gear(r, nx, mx, my, z=-1.75, c="steel"):
    for x, y, q in ((nx, 0, .30), (mx, my, .40), (mx, -my, .40)): rod("gl", (x, y, -.5), (x, y, z + q), .09, c, r); cyl("gw", (x, y, z + q), q, .26, "rub", "Y", r, 18); cyl("gh", (x, y, z + q), q * .45, .30, "silv", "Y", r, 12)
def sabre(g=True):
    """F-86: 뚫린 둥근 코, 혼자 솟은 물방울 덮개, 35도 젖힌 날개·꼬리, 통통한 몸통. 글자·표식 없음"""
    r = empty("sb", (0, 0, 0)); c = "silv"
    sec("fu", [(5.62, .46, .44, -.10, 2), (5.35, .56, .56, -.08, 2), (4.3, .70, .78, -.02, 2.1), (2.6, .80, .95, .03, 2.2), (.4, .84, 1.0, .05, 2.2), (-1.8, .78, .90, .08, 2.1), (-3.8, .60, .68, .14, 2), (-5.3, .46, .47, .18, 2)], c, r, 32)
    torus("lip", (5.60, 0, -.10), .43, .075, "xwh", r, (0, R(84), 0), (1.02, 1.0, 1)); ball("ink", (5.60, 0, -.10), .40, "rub", r, (.22, 1, 1), seg=22); rod("spl", (5.62, 0, -.46), (5.62, 0, .26), .03, "steel", r)
    sec("ag", [(5.2, .20, .09, .44, 2), (4.0, .30, .10, .72, 2), (2.95, .34, .10, .90, 2)], "offl", r, 14)
    ball("can", (1.95, 0, .92), 1.0, "glass", r, (1.35, .46, .62), seg=30); [torus("cf", (x, 0, .92), q, .045, c, r, (0, R(90), 0), (1.28, 1, 1)) for x, q in ((2.72, .40), (1.0, .34))]; ball("hl", (2.0, 0, 1.12), .22, "xor", r, seg=12)
    for s in (-1, 1):
        wing("wg", [(2.1, s * .55, -.42), (-1.55, s * 5.65, -.22), (-2.75, s * 5.65, -.22), (-1.45, s * .55, -.42)], .30, c, r)
        for a, b, c_, d_ in ((-.95, 1.0, -2.25, 5.3), (.9, 1.2, -1.75, 5.3)): rod("wl", (a, s * b, -.245), (c_, s * d_, -.115), .026, "seam", r, verts=4)
        for y in (2.2, 3.7): rod("wc", (2.1 - (y - .55) * .71 - .3, s * y, -.20), (-1.45 - (y - .55) * .25, s * y, -.20), .02, "seam", r, verts=4)
        wing("tl", [(-3.55, s * .30, .56), (-4.75, s * 1.95, .74), (-5.45, s * 1.95, .74), (-4.95, s * .30, .56)], .14, c, r)
        for j, z in enumerate((.16, -.08, -.32)): rod("gn", (4.55, s * (.67 - .02 * j), z), (3.75, s * (.755 - .01 * j), z), .055, "seam", r, verts=8)
        rod("sl", (4.9, s * .62, -.02), (-4.9, s * .50, .16), .018, "seam", r, verts=4); ball("nl", (-2.1, s * 5.70, -.22), .12, "boxr" if s > 0 else "lampo", r, seg=10); box("bk", (-3.3, s * .66, .10), (1.1, .06, .62), "steel", r, bevel=0)
    vfin("vt", [(-2.75, .78), (-4.75, 2.95), (-5.65, 2.95), (-5.15, .50)], 0, .17, c, r); vfin("vr", [(-4.55, .80), (-4.62, .80), (-5.22, 2.9), (-5.15, 2.9)], 0, .20, "seam", r)
    e = empty("en", (0, 0, .18)); e.parent = r; lathe("ng", [(-5.25, .47), (-5.72, .40)], "steel", e, 22); cyl("nh", (-5.73, 0, 0), .32, .02, "hot", "X", e, 18)
    for x, w, h, z in ((3.3, .765, .875, .01), (-.7, .825, .965, .06), (-2.4, .74, .845, .10)): torus("rg", (x, 0, z), 1.0, .014, "seam", r, (0, R(90), 0), (h * 1.01, w * 1.01, 1))
    if g: gear(r, 3.9, -.6, 1.55)
    return r
def g1(c="gmint", g=True):
    """1번 칸: 곧은 날개 제트기(개략)"""
    r = empty("g1", (0, 0, 0)); sec("fu", [(5.0, .46, .46, 0, 2), (4.0, .66, .70, 0, 2), (1.5, .84, .92, .02, 2), (-1.5, .74, .82, .04, 2), (-4.8, .42, .44, .12, 2)], c, r, 28); torus("lip", (4.98, 0, 0), .43, .08, "xwh", r, (0, R(90), 0)); ball("ink", (5.0, 0, 0), .40, "rub", r, (.2, 1, 1), seg=18); ball("can", (1.6, 0, .86), 1.0, "glass", r, (1.25, .46, .60), seg=24); torus("cf", (2.2, 0, .86), .42, .05, c, r, (0, R(90), 0), (1.2, 1, 1)); ball("hl", (1.6, 0, 1.05), .22, "xor", r, seg=12)
    for s in (-1, 1): wing("wg", [(1.6, s * .6, -.2), (.9, s * 5.3, 0), (-.6, s * 5.3, 0), (-1.2, s * .6, -.2)], .30, c, r); ball("tk", (.2, s * 5.5, 0), .42, "xor", r, (3.4, 1, 1), seg=16); wing("tl", [(-3.3, s * .3, .5), (-3.8, s * 2.1, .55), (-4.7, s * 2.1, .55), (-4.8, s * .3, .5)], .14, c, r); rod("wl", (-.6, s * .9, .0), (-.2, s * 5.0, .13), .03, "seam", r, verts=4)
    vfin("vt", [(-2.9, .6), (-3.9, 2.5), (-4.9, 2.5), (-4.9, .4)], 0, .16, c, r); vfin("vp", [(-3.65, 2.02), (-3.9, 2.5), (-4.9, 2.5), (-4.9, 2.02)], 0, .18, "xwh", r); cyl("nh", (-4.85, 0, .12), .34, .06, "hot", "X", r, 18); torus("rg", (0, 0, .03), .91, .016, "seam", r, (0, R(90), 0), (1, .92, 1))
    if g: gear(r, 3.6, -.4, 1.4)
    return r
def g2(c="gred", g=True):
    """2번 칸: 코에 뾰족한 뿔이 든 삼각날개(개략)"""
    r = empty("g2", (0, 0, 0)); sec("fu", [(6.0, .52, .52, 0, 2), (4.6, .66, .70, 0, 2), (1.5, .74, .84, .02, 2), (-2.5, .74, .80, .04, 2), (-6.0, .56, .58, .06, 2)], c, r, 28); torus("lip", (5.98, 0, 0), .50, .07, "xwh", r, (0, R(90), 0)); cyl("ink", (5.96, 0, 0), .47, .02, "rub", "X", r, 22); lathe("cone", [(5.7, .34), (7.1, .02)], "steel", r, 20); rod("pt", (6.9, .0, 0), (7.9, 0, 0), .035, "xwh", r)
    ball("can", (3.0, 0, .74), 1.0, "glass", r, (1.25, .40, .48), seg=24); torus("cf", (3.7, 0, .72), .35, .045, c, r, (0, R(90), 0), (1.2, 1, 1)); sec("sp", [(2.4, .36, .34, .76, 2), (-.5, .30, .28, .74, 2), (-4.2, .16, .14, .62, 2)], c, r, 18); ball("hl", (3.0, 0, .92), .18, "xor", r, seg=12)
    for s in (-1, 1): wing("wg", [(2.1, s * .6, -.05), (-3.3, s * 4.2, -.08), (-3.75, s * 4.2, -.08), (-3.75, s * .6, -.05)], .24, c, r); wing("wt", [(-2.55, s * 3.70, -.07), (-3.32, s * 4.22, -.08), (-3.77, s * 4.22, -.08), (-3.77, s * 3.70, -.07)], .26, "xwh", r); rod("wl", (-2.95, s * .9, .09), (-3.2, s * 3.6, .05), .026, "seam", r, verts=4); wing("tl", [(-4.6, s * .5, 0), (-6.2, s * 2.1, 0), (-6.8, s * 2.1, 0), (-6.1, s * .5, 0)], .13, c, r); rod("sl", (5.0, s * .66, .05), (-5.8, s * .58, .06), .018, "seam", r, verts=4)
    vfin("vt", [(-2.6, .72), (-5.5, 3.0), (-6.6, 3.0), (-6.1, .55)], 0, .16, c, r); vfin("vp", [(-4.95, 2.55), (-5.5, 3.0), (-6.6, 3.0), (-6.5, 2.55)], 0, .18, "xwh", r); lathe("ng", [(-5.95, .57), (-6.5, .48)], "steel", r, 20); cyl("nh", (-6.51, 0, 0), .40, .02, "hot", "X", r, 18); [torus("rg", (x, 0, .02), q, .016, "seam", r, (0, R(90), 0), (1, .92, 1)) for x, q in ((3.9, .76), (.2, .845), (-2.2, .825))]
    if g: gear(r, 4.4, -1.2, 1.5)
    return r
def g3(c="gyel", g=True):
    """3번 칸: 덩치 큰 쌍발·복좌(개략). 코에 레이더 덮개"""
    r = empty("g3", (0, 0, 0)); sec("fu", [(6.4, .38, .40, -.05, 2), (5.0, .60, .66, 0, 2), (2.5, .72, .86, .06, 2.3), (-2.0, .72, .80, .08, 2.3), (-6.4, .26, .30, .22, 2)], c, r, 28); sec("nz", [(8.0, .02, .02, -.14, 2), (7.4, .20, .20, -.11, 2), (6.38, .385, .405, -.05, 2)], "offl", r, 22)
    ball("can", (3.5, 0, .80), 1.0, "glass", r, (1.95, .44, .50), seg=26); [torus("cf", (x, 0, .78), q, .05, c, r, (0, R(90), 0), (1.15, 1, 1)) for x, q in ((4.7, .36), (3.5, .45), (2.4, .38))]; [ball("hl", (x, 0, 1.02), .18, "xor", r, seg=12) for x in (4.1, 2.9)]
    for s in (-1, 1):
        o = sec("in", [(3.0, .40, .62, .02, 3.4), (1.0, .48, .66, 0, 3), (-3.0, .52, .60, 0, 2.3), (-5.6, .46, .46, 0, 2)], c, r, 22); o.location.y = s * 1.02; box("ih", (3.01, s * 1.02, .02), (.04, .62, .98), "rub", r, bevel=0); e = empty("en", (0, s * 1.02, 0)); e.parent = r; lathe("ng", [(-5.55, .48), (-6.2, .42)], "steel", e, 18); cyl("nh", (-6.21, 0, 0), .34, .02, "hot", "X", e, 16)
        wing("wg", [(1.6, s * 1.3, -.20), (-1.5, s * 4.0, -.15), (-2.6, s * 5.4, .22), (-3.4, s * 5.4, .22), (-3.2, s * 1.3, -.20)], .24, c, r); wing("wt", [(-2.05, s * 4.75, .06), (-2.62, s * 5.42, .22), (-3.42, s * 5.42, .22), (-3.38, s * 4.75, .06)], .27, "xwh", r); rod("wl", (-2.5, s * 1.5, -.05), (-2.7, s * 4.6, .12), .026, "seam", r, verts=4); wing("tl", [(-5.4, s * .4, .30), (-7.0, s * 2.6, -.15), (-7.7, s * 2.6, -.15), (-7.2, s * .4, .30)], .13, c, r)
    vfin("vt", [(-3.6, .7), (-6.2, 2.7), (-7.3, 2.7), (-6.9, .5)], 0, .16, c, r); vfin("vp", [(-5.7, 2.3), (-6.2, 2.7), (-7.3, 2.7), (-7.22, 2.3)], 0, .18, "xwh", r)
    if g: gear(r, 4.8, -1.0, 1.9)
    return r
def g4(g=True):
    r = fighter("gblue", "xwh", "xwh"); r.scale = (.80,) * 3; o = empty("g4", (0, 0, 0)); r.parent = o
    if g: gear(o, 4.6, -1.4, 1.5)
    return o
def g5(c="gdark", g=True):
    """5번 칸: 각진 면으로 이루어진 전투기(개략). 실제 형상 아님"""
    r = empty("g5", (0, 0, 0)); st = [(7.2, .04, .02, -.02), (5.2, .62, .34, .30), (3.0, 1.10, .50, .55), (.5, 1.75, .56, .62), (-3.5, 1.60, .50, .46), (-6.2, 1.15, .30, .28)]; v = []
    for x, w, lo, hi in st: v += [(x, w, .02), (x, w * .42, hi), (x, -w * .42, hi), (x, -w, .02), (x, -w * .52, -lo), (x, w * .52, -lo)]
    n = len(st); link("fu", v, [(i * 6 + j, i * 6 + (j + 1) % 6, (i + 1) * 6 + (j + 1) % 6, (i + 1) * 6 + j) for i in range(n - 1) for j in range(6)] + [tuple(range(6))[::-1], tuple(range((n - 1) * 6, n * 6))], c, par=r)
    link("can", [(4.9, 0, .34), (3.6, .40, .52), (3.6, 0, 1.10), (3.6, -.40, .52), (1.5, .34, .62), (1.5, 0, .84), (1.5, -.34, .62)], [(0, 1, 2), (0, 2, 3), (1, 4, 5, 2), (3, 2, 5, 6), (0, 3, 6, 4, 1), (4, 6, 5)], "gyel", par=r)
    for s in (-1, 1):
        wing("wg", [(2.6, s * 1.15, .02), (-2.2, s * 5.2, 0), (-3.3, s * 5.2, 0), (-4.6, s * 1.4, .02)], .16, c, r); wing("tl", [(-4.6, s * 1.2, .02), (-6.6, s * 3.0, .02), (-7.5, s * 3.0, .02), (-7.0, s * 1.0, .02)], .12, c, r); vfin("vt", [(-3.6, .3), (-5.7, 2.0), (-6.6, 2.0), (-6.4, .2)], s * 1.15, .10, c, r, s * -28)
        link("ih", [(2.75, s * 1.16, .0), (2.75, s * .72, .46), (2.60, s * .62, -.40), (2.70, s * .98, -.30)], [(0, 1, 2, 3), (3, 2, 1, 0)], "rub", par=r); rod("wl", (-3.7, s * 1.9, .10), (-2.9, s * 4.7, .07), .024, "xbl", r, verts=4); rod("w2", (2.5, s * 1.3, .10), (-2.1, s * 5.0, .06), .022, "xbl", r, verts=4); rod("ps", (4.8, s * .28, .33), (-6.0, s * .5, .30), .02, "xbl", r, verts=4); box("nz", (-6.3, s * .52, .02), (.5, .7, .34), "steel", r, bevel=0); box("nh", (-6.56, s * .52, .02), (.03, .5, .20), "hot", r, bevel=0)
    if g: gear(r, 4.4, -1.6, 1.4)
    return r
def prop1():
    """1940년대풍 프로펠러기(개략, 특정 기종 아님). 반환 (뿌리, 프로펠러 축)"""
    r = empty("pp", (0, 0, 0)); c = "gyel"; sec("fu", [(4.6, .52, .52, 0, 2), (3.8, .70, .74, 0, 2), (1.0, .74, .86, 0, 2), (-1.5, .60, .70, .06, 2), (-4.8, .16, .24, .22, 2)], c, r, 26); torus("ck", (4.55, 0, 0), .55, .10, "boxr", r, (0, R(90), 0)); ball("sp", (4.75, 0, 0), .34, "xwh", r, (1.9, 1, 1), seg=18); ball("can", (.6, 0, .78), 1.0, "glass", r, (1.5, .42, .52), seg=22); [torus("cf", (x, 0, .76), .42, .04, c, r, (0, R(90), 0), (1.15, 1, 1)) for x in (.0, 1.1)]; ball("hl", (.6, 0, .98), .20, "wood", r, seg=12)
    for s in (-1, 1): wing("wg", [(2.4, s * .5, -.35), (1.9, s * 4.6, -.05), (1.3, s * 5.4, .02), (.5, s * 5.4, .02), (0, s * .5, -.35)], .26, c, r); wing("wt", [(1.95, s * 4.5, -.05), (1.3, s * 5.42, .02), (.48, s * 5.42, .02), (.42, s * 4.5, -.05)], .29, "boxr", r); rod("wl", (.5, s * .9, -.18), (.85, s * 5.0, .1), .028, "seam", r, verts=4); wing("tl", [(-3.7, s * .1, .3), (-4.0, s * 1.8, .3), (-4.7, s * 1.8, .3), (-4.8, s * .1, .3)], .12, c, r); [rod("ex", (3.6 - .35 * j, s * .66, .22), (3.4 - .35 * j, s * .84, .16), .07, "rub", r) for j in range(4)]
    vfin("vt", [(-3.5, .4), (-4.2, 1.9), (-4.9, 1.7), (-5.0, .2)], 0, .13, "boxr", r); p = empty("ax", (4.9, 0, 0)); p.parent = r
    for a in range(0, 360, 120): b = link("bl", [(0, -.14, .2), (.05, .16, .9), (0, .13, 1.75), (0, -.10, 1.75), (-.05, -.20, .9)], [(0, 1, 2, 3, 4), (4, 3, 2, 1, 0)], "rub", rot=(R(a), 0, 0), par=p); link("bt", [(.02, .14, 1.5), (.02, .13, 1.77), (.02, -.10, 1.77), (.02, -.13, 1.5)], [(0, 1, 2, 3), (3, 2, 1, 0)], "lampo", rot=(R(a), 0, 0), par=p)
    return r, p

# ---------------- 1~5번 칸 ----------------
SEG = {1: "bc", 2: "abged", 3: "abgcd", 4: "fgbc", 5: "afgcd"}
def digit(n, c, M, h=3.4, w=1.9, th=.46, d=.55, par=None):
    """두툼한 입체 숫자(가로 X, 세로 Z, 앞 -Y)"""
    q = dict(a=(0, h, 1), g=(0, h / 2, 1), d=(0, 0, 1), f=(-w / 2, h * .75, 0), b=(w / 2, h * .75, 0), e=(-w / 2, h * .25, 0), c=(w / 2, h * .25, 0)); r = empty("dg", (0, 0, 0)); r.parent = par
    for k in SEG[n]:
        x, z, f = q[k]; x = 0 if n == 1 else x; box("sg", (x, 0, z + th / 2), (w + th, d, th) if f else (th, d, h / 2 + th), c, r, bevel=.05)
    k = h / 3.4
    if n == 1: box("s1", (-.44 * k, 0, h - .10 * k), (.80 * k, d, .44 * k), c, r, (0, R(-34), 0), .04 * k); box("s2", (0, 0, th / 2), (1.7 * k, d, th), c, r, bevel=.05 * k)
    r.matrix_world = M; return r
class Pad:
    def __init__(s, n, x, y, rad=6.0, dx=-3.6, dig=1.0):
        s.p = (x, y); cyl("pb", (x, y, .35), rad + .5, .7, "rampd", "Z", None, 48, rad + .2); cyl("pt", (x, y, .82), rad, .26, "xwh", "Z", None, 48, rad - .15); cyl("pi", (x, y, .96), rad - .9, .03, "ramp", "Z", None, 48); [box("cr", (x, y, .985), z_, "xwh", None, (0, 0, R(35)), 0) for z_ in ((rad * 1.3, .22, .02), (.22, rad * 1.3, .02))]
        [box("fx", (x + (rad + .36) * math.cos(R(a)), y + (rad + .36) * math.sin(R(a)), .40), (.16, .7, .34), "gyel" if q % 2 else "offl", None, (0, 0, R(a)), 0) for q, a in enumerate(range(0, 360, 15))]
        M = Matrix.Translation((x + dx, y - rad - .9, .02)) @ Matrix.Scale(dig, 4); s.on, s.off = [], []; box("bs", (x + dx, y - rad - .9, .12), (3.6 * dig, 1.5, .24), "offl", None, bevel=.05)
        for lst, c in ((s.on, "onl"), (s.off, "offl")):
            b = set(bpy.data.objects); digit(n, c, M @ T3(0, 0, .24)); torus("rg", (x, y, .93), rad - .42, .17, c, None, (0, 0, 0)); lst += [o for o in bpy.data.objects if o not in b]
            for o in lst: o["keep_"] = 1
        s.top = V((x, y, .98)); s.num = V((x + dx, y - rad - 1.4, 2.2 * dig))
    def lit(s, k):
        for o in s.on: o.hide_render = not k
        for o in s.off: o.hide_render = bool(k)
def field(cy=3, hw=17, y1=26, hang=True, seed=5):
    """맑은 날 비행장: 이음새 있는 콘크리트 주기장 + 잔디 + 격납고 + 나무"""
    nz = lambda x, y: (S.noise2(np.asarray(x) * .22 + 50, np.asarray(y) * .22 + 50, 4) - .5)
    def h(x, y): g = np.clip((np.abs(x) - hw) / 3, 0, 1); q = np.maximum(g, np.clip((y - y1) / 3, 0, 1)); return -.12 * q + q * (nz(x, y) * .7 + (S.noise2(x * 1.7 + 50, y * 1.7 + 50, 6) - .5) * .35)
    def fn(x, y):
        g = (np.abs(x) > hw + nz(x, y) * .8) | (y > y1 + nz(x, y)); j = (np.abs(x % 5.6) < .13) | (np.abs(y % 5.6) < .13); st = S.noise2(x * .5 + 40, y * .5 + 40, 9); return np.where(g, np.where(S.noise2(x * .35 + 9, y * .35 + 9, 12) > .55, 3, 2), np.where(j, 4, np.where(st > .66, 1, 0)))
    LD.ground(h, (-90, 90), (-40, 150), (fn, ["ramp", "rampd", "lawn", "lawn2", "rampd"]), 520, 520, cx=0, cy=cy, px_=1.25)
    rn = random.Random(seed); LD.tufts("tf", [(x, y, 0) for x, y in ((rn.uniform(-40, 40), rn.uniform(-30, 60)) for _ in range(1500)) if abs(x) > hw + 1 or y > y1 + 1], .55, "lawn2", 6, seed)
    if hang:
        for k, (x, c) in enumerate(((-17, "gblue"), (1, "gred"), (19, "gmint"))):
            y = y1 + 16; q = [(x + 7.6 * math.cos(R(a)), 6.4 * math.sin(R(a))) for a in range(0, 181, 12)]; link("hg", [(a, y, b) for a, b in q] + [(a, y + 16, b) for a, b in q], [(i, i + 1, i + 1 + len(q), i + len(q)) for i in range(len(q) - 1)] + [tuple(range(len(q)))], "xwh"); link("ho", [(x + (a - x) * .84, y - .06, b * .80) for a, b in q], [tuple(range(len(q)))], "rub")
            [link("hr", [(x + (a - x) * s_, y - .1 + yy, b * s_) for s_ in (1.0, 1.05) for a, b in q for yy in (0,)], [(i, i + 1, i + 1 + len(q), i + len(q)) for i in range(len(q) - 1)], c)for yy in (0,)]; [box("hd", (x + s_ * 5.2, y - .5, 2.4), (2.6, .3, 4.8), c, None, bevel=.03) for s_ in (-1, 1)]
    for k in range(26): x = rn.uniform(-46, 46); LD.pine(x, y1 + rn.uniform(34, 52), 0, rn.uniform(6, 10), 300 + k, c="leafb" if k % 3 else "lawn")
def flagman(name, M, phase, side, c, up):
    """자기 칸을 가리키며 팔을 흔드는 안내원. up=손 흔드는 세기"""
    a = math.sin(phase * 2 * math.pi); hi = 1.52 + .12 * a * up; k = pose(hl=(.18, .34 + .10 * a, hi), hr=(.42, -.38, 1.18 + .10 * a) if side < 0 else (.20, -.34 + .10 * a, hi), el=(-.2, 1, -.2), er=(-.2, -1, -.2), gl=(.1, .1, 1), gr=(.3, -.3, .8), head=(-10, 5 * a, 0), chest=(0, 4 * a, 0)); q = person(name, k, dict(top=c, bot="denim", hat="helm", hatc="xwh"), ("vest",), res=.016)
    return q
def men(i, spots):
    for k, (M, side, c) in enumerate(spots):
        ph = (i + 3 * k) % 8
        q = cached((k, ph), M, lambda: flagman(f"m{k}{ph}", None, ph / 8, side, c, 1))
        for h in (q["hl"], q["hr"]): d = (h - q["chest"]); d = V((d.x, d.y, abs(d.z) + .3)).normalized(); prod("pd", h, h + d * .55 * 2.5, .05 * 2.5, "gred"); 
def arc(u, p, q, h): return [a + (b - a) * u for a, b in zip(p, q)][:2] + [p[2] + (q[2] - p[2]) * u + 4 * h * u * (1 - u)]
def bounce(t, keys):
    """keys=[(시각, 자리, 다음까지 높이)] → 자리, 눌림. 닿은 직후 납작 → 늘어남"""
    for (t0, p, h), (t1, q, _) in zip(keys, keys[1:]):
        if t < t1: break
    u = clamp01((t - t0) / (t1 - t0)); pos = arc(u, p, q, h) if h else list(q if p is None else p)
    d = min([abs(9)] + [t - k[0] for k in keys if k[2] is not None and t >= k[0] and k[0] > 0]); sq = 1 - .36 * math.exp(-d * 9) * math.cos(d * 17) if d < 1 else 1.0; return pos, sq, u
clamp01 = lambda x: max(0.0, min(1.0, x))
P1, P2 = (-3.0, -4.5), (3.6, 11.0); ZG = .98 + 1.75; CA = ((-1.5, -39, 22.5), (.2, 2.2, 2.2), 40)
def yawkey(t, ks):
    for (a, x), (b, y) in zip(ks, ks[1:]):
        if t <= b: return x + (y - x) * ease((t - a) / (b - a))
    return ks[-1][1]
def hopshot(n, keys, yaws, lit, tilt=None, menup=1):
    def f():
        field(); p1, p2 = Pad(1, *P1, dig=1.25), Pad(2, *P2, dx=-3.4, dig=1.35); jt = J(sabre()); sp = [(T3(-7.6, 6.6, 0) @ E(0, 0, -62) @ Matrix.Scale(2.5, 4), 1, "gmint"), (T3(6.3, 1.6, 0) @ E(0, 0, -112) @ Matrix.Scale(2.5, 4), 1, "gred")]
        def an(i):
            hide_cached(); [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects) if o.name.startswith("pd") and not o.get("keep_")]; t = i / FPS; (x, y, z), sq, u = bounce(t, keys); yw = yawkey(t, yaws); pt, ro = tilt(t) if tilt else (0, 0)
            M = Matrix.Translation((x, y, z - ZG)) @ mv(0, 0, 0, sq=sq) @ T3(0, 0, ZG) @ E(0, 0, yw) @ E(0, pt, 0) @ E(ro, 0, 0) if z - ZG < .3 else mv(x, y, z, yw, pt, ro, sq=sq); jt.set(M); k = lit(t); p1.lit(k == 1); p2.lit(k == 2); men(i, sp); bpy.context.view_layer.update()
            return dict(a=dict(c=M @ V((0, 0, 0)), nose=M @ V((5.6, 0, 0)), tail=M @ V((-5.7, 0, .2)), top=M @ V((0, 0, 3)), n1=p1.num, n2=p2.num, q1=p1.top, q2=p2.top))
        return dict(cam=CA, a=dict(hz=HZ(CA)), n=n, anim=an, amb=.34)
    return f
A1, A2 = (*P1, ZG), (*P2, ZG); UP = (P1[0] + .3, P1[1] + .5, ZG + 5.2)
def til_a(t): return (22 * (1 - ease(t / .30)), 0) if t < .30 else (-14 * math.sin(math.pi * clamp01((t - .52) / .62)), 16 * math.sin(math.pi * 2 * clamp01((t - .52) / .62))) if t < 1.14 else (-10 * math.sin(math.pi * clamp01((t - 2.0) / .62)), -14 * math.sin(2 * math.pi * clamp01((t - 2.0) / .62))) if t < 2.7 else (-10 * math.sin(math.pi * clamp01((t - 2.95) / .6)), 14 * math.sin(2 * math.pi * clamp01((t - 2.95) / .6)))
KA = [(0, UP, 0.001), (.30, A1, None), (.52, A1, 3.6), (1.14, A2, None), (2.0, A2, 3.4), (2.62, A1, None), (2.95, A1, 3.6), (3.55, A2, None), (9, A2, None)]
def fixk(K): return [(t, p, h if h is not None else 0) for t, p, h in K]
def bounce(t, keys):
    for (t0, p, h), (t1, q, _) in zip(keys, keys[1:]):
        if t < t1: break
    u = clamp01((t - t0) / (t1 - t0))
    if t0 == 0 and h == .001: u = u ** 1.5
    pos = arc(u, p, q, h or 0); lands = [b[0] for a, b in zip(keys, keys[1:]) if a[2] and t >= b[0] and b[1][2] < ZG + .1]; d = t - lands[-1] if lands else 9; sq = 1 - .40 * math.exp(-d * 8) * math.cos(d * 19) if d < 1.2 and pos[2] < ZG + .3 else 1 + (.10 * math.sin(math.pi * u) if h else 0); return pos, sq, u
s_a = hopshot(60, KA, [(0, -128), (.3, -128), (.52, -128), (1.14, -52), (2.0, -52), (2.62, -128), (2.95, -128), (3.55, -52), (9, -52)], lambda t: 1 if .30 <= t < .75 or 2.62 <= t < 3.2 else 2 if 1.14 <= t < 2.25 or t >= 3.55 else 0, til_a)
MID = ((P1[0] + P2[0]) / 2, (P1[1] + P2[1]) / 2, ZG + 3.0)
KI = [(0, MID, None), (1.15, MID, 1.2), (1.75, A1, None), (2.15, A1, 3.6), (2.75, A2, None), (3.05, A2, 3.0), (4.0, UP, None), (9, UP, None)]
def yaw_i(t): return -90 + 46 * math.sin(t * 5.4) if t < 1.15 else yawkey(t, [(1.15, -92), (1.75, -128), (2.15, -128), (2.75, -52), (3.05, -52), (4.0, -128), (9, -128)])
def s_i():
    f = hopshot(60, KI, None, lambda t: 1 if 1.75 <= t < 2.4 else 2 if 2.75 <= t < 3.3 else 0, lambda t: (3 * math.sin(t * 6), 16 * math.sin(t * 5.4)) if t < 1.15 else (-12 * math.sin(math.pi * clamp01((t - 2.15) / .6)) + 22 * ease((t - 3.5) / .5), 0))
    global yawkey; old = yawkey
    def yk(t, ks): return yaw_i(t) if ks is None else old(t, ks)
    globals()["yawkey"] = yk; return f()

# ---------------- 2세대~: 하늘 장면(배경은 2D) ----------------
CB = ((-19, -10.5, 8.6), (5, .6, -.6), 30)
def s_b():
    """프로펠러기 뒤에서 제트기가 따라붙어 앞질러 간다"""
    p, ax_ = prop1(); jp = J(p); jj = J(g1(g=False))
    def an(i):
        t = i / FPS; w = math.sin(t * 2.6); M = mv(2.0 + .35 * math.sin(t * 1.7), 3.4 + .3 * w, .9 + .25 * math.sin(t * 3.1), 0, -1, 3 * w); jp.set(M); ax_.rotation_euler[0] = R(i * 47); u = clamp01((t - .55) / 2.9); x = -16 + 33 * u ** 1.25 + (0 if u < 1 else (t - 3.45) * 5); N_ = mv(x, -4.6 + 2.4 * u, -2.6 + 2.6 * u, 1.5, -2.5 * u, -14 * math.sin(math.pi * clamp01(u * 1.2))); jj.set(N_); bpy.context.view_layer.update()
        return dict(a=dict(pc=M @ V((0, 0, 0)), pn=M @ V((4.9, 0, 0)), pt=M @ V((0, 0, 1.4)), jc=N_ @ V((0, 0, 0)), je=N_ @ V((-4.9, 0, .12)), jn=N_ @ V((5, 0, 0)), jt=N_ @ V((0, 0, 1.6))))
    return dict(cam=CB, a={}, n=60, anim=an, amb=.32)
def wobj(mk, cam, base, keys, k=5.0, **kw):
    def f():
        j = J(mk())
        def an(i): w = 6.2832 * i / 12; M = mv(0, 0, .16 * math.sin(w + 1), base[0], base[1] + 1.2 * math.cos(w), base[2] + k * math.sin(w)); j.set(M); bpy.context.view_layer.update(); return dict(a={q: M @ V(v) for q, v in keys.items()})
        return dict(cam=cam, a={}, n=12, anim=an, **{"amb": .32, **kw})
    return f
K2 = dict(c=(0, 0, 0), nose=(7.6, 0, 0), e=(-6.55, 0, .02), w=(-3.5, -4.2, 0), top=(-5.5, 0, 3))

# ---------------- 3세대: 조종석에서 본 하늘과 레이더 화면 ----------------
CD = ((-2.75, .80, 1.95), (1.2, .02, .98), 27)
def s_d():
    c = "xgr"; box("ds", (1.25, 0, .52), (.35, 2.6, .95), "gdark", None, bevel=.05); box("dt", (1.30, 0, 1.02), (.62, 2.7, .10), "offl", None, bevel=.04); box("dc", (1.02, .32, .60), (.08, 1.0, .92), "offl", None, bevel=.03)
    cyl("sb", (.985, .32, .64), .40, .07, "steel", "X", None, 40); cyl("sc", (.955, .32, .64), .345, .05, "rub", "X", None, 40); torus("sr", (.94, .32, .64), .36, .035, "xgr", None, (0, R(90), 0)); [cyl("bt", (.94, .32 + .43 * math.cos(R(a)), .64 + .43 * math.sin(R(a))), .025, .04, "steel", "X", None, 8) for a in (45, 135, 225, 315)]
    for q, (y, z) in enumerate(((1.02, .82), (1.02, .46), (-.40, .82), (-.40, .46), (-.78, .82), (-.78, .46))): cyl("ga", (1.05, y, z), .145, .05, "steel", "X", None, 24); cyl("gf", (1.02, y, z), .118, .04, "xwh", "X", None, 24); rod("gn", (.99, y, z), (.99, y + .08 * math.cos(q * 1.7 + .6), z + .08 * math.sin(q * 1.7 + .6)), .012, "gred"); 
    for q in range(6): box("sw", (1.0, -.28 + .23 * q, .12), (.05, .09, .09), ("onl", "gred", "gmint")[q % 3], None, bevel=.01)
    # 앞유리 틀: 가운데 기둥 없이 아치 두 개와 옆 레일
    tube("ar", [(1.55, 1.02 * math.cos(R(a)), 1.02 + 1.22 * math.sin(R(a))) for a in range(0, 181, 10)], .075, "gblue"); tube("a2", [(.1, 1.28 * math.cos(R(a)), .95 + 1.52 * math.sin(R(a))) for a in range(0, 181, 10)], .06, "gblue"); [rod("rl", (-2.4, s * 1.28, .92), (1.55, s * 1.04, 1.02), .09, "gblue") for s in (-1, 1)]; [box("wl", (-.6, s * 1.36, .35), (4.4, .16, 1.15), "xgr", None, bevel=.04) for s in (-1, 1)]
    ball("nos", (4.6, 0, .30), 1.0, "gyel", None, (3.6, .95, .66), seg=30); rod("pt", (8.1, 0, .30), (9.4, 0, .30), .05, "xwh"); [torus("nr", (x, 0, .30), q, .015, "seam", None, (0, R(90), 0), (.70, 1, 1)) for x, q in ((3.4, .90), (5.4, .925))]
    box("se", (-1.0, -.42, .38), (.26, .72, 1.0), "wood", None, (0, R(-8), 0), .08); [box("sq", (-1.15, -.42, .10 + .24 * q), (.05, .60, .05), "boot", None, (0, R(-8), 0), 0) for q in range(4)]; box("flr", (-1.0, 0, -.42), (5.4, 2.8, .1), "offl", None, bevel=0); [box("fr2", (-2.4 + .45 * q, 0, -.36), (.05, 2.6, .04), "gdark", None, bevel=0) for q in range(10)]; [box("sc2", (-.2, s * 1.12, .32), (2.2, .34, .5), "gdark", None, bevel=.04) for s in (-1, 1)]; [box("sk", (-.9 + .22 * q, s * 1.08, .59), (.10, .10, .05), ("onl", "gred", "gmint", "xwh")[q % 4], None, bevel=.01) for q in range(8) for s in (-1, 1)]; hdj = [None]
    def build(p, i):
        t = i / 12; up = ease((t - .15) / .4) * (1 - ease((t - 1.15) / .35)) + ease((t - 2.4) / .4); w = math.sin(t * 2.2)
        q = person("p", pose(pel=(0, 0, .6), hl=(.52, .20, .98), hr=(.50, -.16, .92), head=(14 - 24 * up, 3 * w, 10 * w * (1 - up)), hip=(-2, 0, 0)), dict(anchor="pel", top="xor", bot="xor", hat="helm", hatc="xwh"), ("harness",), M=T3(-.55, -.42, -.24) @ Matrix.Scale(.98, 4), res=.013)
        return dict(a=dict(head=q["head"]))
    return loop(48, build, CD, a=dict(hz=HZ(CD), s=V((.93, .32, .64)), sy=V((.93, -.02, .64)), sz=V((.93, .32, .98)), nose=V((9.4, 0, .30))), amb=.36, sun=(-.55, -.60, .75))

# ---------------- 4세대: 조종간 → 전선 → 날개 끝 ----------------
CE = ((.5, -9.7, 7.9), (-1.05, -.95, .55), 41)
WIRE = [(.62, -.05, .40), (.42, -.50, .52), (-.2, -.66, .68), (-1.0, -.64, .72), (-1.62, -.30, .76), (-2.05, -.45, .84), (-2.12, -.98, .96), (-2.12, -1.35, .56), (-2.16, -2.3, .46), (-2.62, -2.75, .46)]
def s_e():
    n = 15; r = empty("cu", (0, 0, 0))
    def tray(name, x0, x1, rad, c, rf=lambda x: 1.0): X = np.linspace(x0, x1, 24); o = link(name, [(x, rad * rf(x) * math.cos(R(180 + 180 * j / 20)), .78 + rad * rf(x) * 1.05 * math.sin(R(180 + 180 * j / 20))) for x in X for j in range(21)], [(i * 21 + j, i * 21 + j + 1, (i + 1) * 21 + j + 1, (i + 1) * 21 + j) for i in range(23) for j in range(20)], c, par=r, smooth=True); q = o.modifiers.new("s", "SOLIDIFY"); q.thickness = .09; q.offset = 1; return o
    rf = lambda x: float(np.interp(x, [-4.6, -3.2, 1.2, 2.6, 3.9], [.70, .92, 1.0, .80, .26])); tray("tr", -4.6, 3.9, 1.02, "gblue", rf)
    for s in (-1, 1): tube("rm", [(x, s * 1.05 * rf(x), .80) for x in np.linspace(-4.6, 3.9, 14)], .06, "cutm")
    ball("ns", (3.85, 0, .72), .30, "xwh", r, (2.8, 1, 1), seg=18); lathe("ng", [(-4.6, .74), (-5.5, .60)], "steel", (e := empty("en", (0, 0, .78))), 24); cyl("nh", (-5.0, 0, .78), .55, .05, "hot", "X", None, 20); [box("rib", (x, 0, .02), (.06, 1.35, .10), "xwh", r, bevel=0) for x in (-3.9, -3.2, -1.0, .2, 1.4, 2.3)]
    cyl("eg", (-3.55, 0, .62), .56, 1.7, "steel", "X", None, 26); [torus("er", (x, 0, .62), .57, .045, "gun", None, (0, R(90), 0)) for x in (-4.2, -3.8, -3.3, -2.9)]
    for s in (-1, 1): wing("wg", [(-.2, s * 1.0, .30), (-2.0, s * 3.5, .26), (-2.95, s * 3.5, .26), (-2.95 if s < 0 else -3.2, s * 2.2, .28), (-2.55 if s < 0 else -3.2, s * 1.0, .30)] if s > 0 else [(-.2, -1.0, .30), (-2.05, -3.6, .26), (-2.62, -3.6, .26), (-2.62, -1.0, .30)], .20, "gblue", r)
    fl = empty("fl", (-2.66, 0, .28)); fl["keep_"] = 1; f1 = link("fp", [(0, -1.25, -.07), (0, -3.55, -.07), (-.95, -3.55, 0), (-1.05, -1.25, 0), (0, -1.25, .09), (0, -3.55, .09), (-.95, -3.55, .03), (-1.05, -1.25, .03)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], "xor", par=fl); f1["keep_"] = 1; f2 = link("fs", [(-.35, -1.24, .10), (-.35, -3.56, .10), (-.55, -3.56, .085), (-.55, -1.24, .085)], [(0, 1, 2, 3), (3, 2, 1, 0)], "xwh", par=fl); f2["keep_"] = 1; [cyl("hn", (-2.66, y, .29), .07, .22, "steel", "Y", None, 12) for y in (-1.5, -2.4, -3.3)]
    box("pc", (-1.85, 0, .40), (.62, .72, .46), "gmint", None, bevel=.05); [box("pf", (-1.85 + .14 * k, 0, .66), (.05, .62, .08), "xwh", None, bevel=0) for k in (-1.5, -.5, .5, 1.5)]; [box("pl", (-1.50, -.22 + .15 * k, .46), (.04, .07, .07), "onl", None, bevel=0) for k in range(4)]
    box("se", (-.62, 0, .55), (.24, .66, 1.05), "wood", None, (0, R(-8), 0), .06); box("s2", (-.28, 0, .18), (.62, .62, .16), "wood", None, bevel=.05); box("ct", (.62, 0, .20), (.36, .30, .20), "offl", None, bevel=.03); box("db", (1.35, 0, .72), (.25, 1.30, .55), "gdark", None, (0, R(-12), 0), .05); [cyl("dg", (1.21, y, .80), .13, .05, "xwh", "X", None, 18) for y in (-.40, 0, .40)]
    W_ = [V(p) for p in WIRE]; tube("wr", WIRE, .065, "gyel"); [ball("wk", p, .085, "steel", None, seg=10) for p in WIRE[2:-1]]; D_ = [0]
    for a, b in zip(W_, W_[1:]): D_.append(D_[-1] + (b - a).length)
    def on(s_): s_ = clamp01(s_) * D_[-1]; k = max(j for j in range(len(D_) - 1) if D_[j] <= s_); return W_[k].lerp(W_[k + 1], (s_ - D_[k]) / (D_[k + 1] - D_[k]))
    S.terrain(flat=60, seed=3) if False else None; box("fl0", (0, 0, -.62), (40, 40, .2), "ramp", None, bevel=0); [box("fj", (x * 2.4, 0, -.515), (.05, 40, .01), "rampd", None, bevel=0) for x in range(-7, 8)]; [box("fk", (0, y * 2.4, -.515), (40, .05, .01), "rampd", None, bevel=0) for y in range(-7, 8)]
    for x in (-3.2, 1.6): [rod("jk", (x + .5 * s, .8 * s2, -.52), (x, .35 * s2, -.10), .07, "gyel") for s in (-1, 1) for s2 in (-1, 1)]
    box("wa", (0, 6.6, 3), (30, .3, 8), "xwh", None, bevel=0); box("wb", (0, 6.4, .2), (30, .1, 1.5), "gblue", None, bevel=0); [box("wc", (x * 1.6, 6.42, 3), (.10, .08, 8), "steel", None, bevel=0) for x in range(-8, 9)]; box("rk", (1.9, 5.7, .6), (2.6, .9, .12), "wood", None, bevel=.02); [rod("rkl", (1.9 + a * 1.2, 5.7, -.5), (1.9 + a * 1.2, 5.7, 2.2), .06, "steel") for a in (-1, 1)]; box("rk2", (1.9, 5.7, 1.6), (2.6, .9, .12), "wood", None, bevel=.02); [box("rb", (1.0 + .62 * k, 5.6, z_ + .32), (.46, .5, .44), ("gred", "gmint", "gyel", "gblue")[(k + j) % 4], None, bevel=.03) for j, z_ in enumerate((.6, 1.6)) for k in range(4)]; box("tb", (-1.4, 3.9, .1), (1.6, .8, 1.2), "gred", None, bevel=.04); [box("td", (-1.4, 3.48, -.2 + .28 * k), (1.4, .04, .22), "boxr", None, bevel=.01) for k in range(4)]; box("bx2", (2.6, 3.4, -.1), (1.2, 1.0, .8), "wood", None, bevel=.03); [cyl("cn", (x, y, -.15), .26, .75, "xor", "Z", None, 16, .05) for x, y in ((3.9, -2.6), (4.4, 1.8), (-5.8, -3.6))]
    def st(t): return ease(t / .5) - 2 * ease((t - 2.05) / .45)
    def build(p, i):
        t = i / FPS; a = st(t); M = T3(-.28, 0, -.36) @ Matrix.Scale(1.0, 4); top = V((.62 + .02, -.24 * a, .72))
        q = person("p", AT.reach(pose(pel=(0, 0, .62), hip=(0, 0, 0), head=(8, 9 * a, -14 * a), hl=(.45, .30, .92)), M, hr=top + V((0, 0, .02))), dict(anchor="pel", top="xor", bot="xor", hat="helm", hatc="xwh"), ("harness",), M=M, res=.013); prod("sk", (.62, 0, .28), top + V((0, 0, .10)), .040, "gun"); ball("skb", (.62, 0, .30), .09, "gred", None, seg=12)
        for t0 in (.45, 2.45):
            for j in range(4):
                u = (t - t0 - j * .14) / 1.05
                if 0 <= u <= 1: ball("pu", on(u), .19 - .02 * j, "onl", None, seg=12)
        fa = -26 * ease((t - 1.45) / .30) + 52 * ease((t - 3.40) / .30); fl.rotation_euler[1] = R(fa); bpy.context.view_layer.update(); u0 = next((clamp01((t - t0) / 1.05) for t0 in (2.45, .45) if t >= t0), 0)
        return dict(a=dict(stick=top, pulse=on(u0), flap=fl.matrix_world @ V((-.7, -3.3, 0)), pc=V((-1.85, 0, .7)), wm=on(.35)))
    return loop(60, build, CE, a={}, amb=.32, sun=(.5, -.75, .8))
import assets_px_doll as AT

# ---------------- 5세대: 정면 + 레이더 화면 ----------------
CF = ((21, -11, 9.5), (.6, 0, .1), 34)
def s_sc():
    """지상 레이더 화면 상자(글자 없음)"""
    box("bd", (0, 0, 0), (3.4, 1.1, 2.5), "gmint", None, bevel=.10); box("bf", (0, -.57, 0), (3.1, .06, 2.24), "offl", None, bevel=.04); cyl("sb", (-.42, -.62, .03), .99, .10, "steel", "Y", None, 48); cyl("sc", (-.42, -.68, .03), .87, .05, "rub", "Y", None, 48); torus("sr", (-.42, -.69, .03), .90, .06, "xwh", None, (R(90), 0, 0))
    for k in range(3): cyl("kn", (1.12, -.66, .72 - .55 * k), .19, .16, ("gred", "gyel", "xwh")[k], "Y", None, 20); box("kt", (1.12, -.75, .80 - .55 * k), (.05, .04, .14), "rub", None, bevel=0)
    [box("sw", (.86 + .26 * k, -.62, -.86), (.12, .08, .16), ("onl", "gred", "onl")[k], None, bevel=.02) for k in range(3)]; [cyl("bt", (x, -.62, z), .06, .06, "steel", "Y", None, 8) for x in (-1.42, 1.42) for z in (-1.0, 1.0)]; box("tp", (0, .1, 1.32), (1.2, .5, .16), "steel", None, bevel=.05); [box("ft", (x, 0, -1.4), (.4, .9, .35), "offl", None, bevel=.04) for x in (-1.2, 1.2)]
    return dict(cam=((1.3, -9.2, 2.2), (.12, 0, .75), 27), a=dict(s=V((-.42, -.72, .03)), sx=V((.43, -.72, .03)), sz=V((-.42, -.72, .88)), top=V((0, 0, 1.3))), amb=.34)
K5 = dict(c=(0, 0, 0), nose=(7.2, 0, 0), w0=(-2.6, -5.2, 0), w1=(-2.6, 5.2, 0), top=(-5, 0, 2)); K3 = dict(c=(0, 0, 0), nose=(8, 0, -.1), w0=(-3, -5.4, .2), w1=(-3, 5.4, .2), top=(-6, 0, 2.6))

# ---------------- 다섯 칸 ----------------
GP = ((-9.6, 0), (-2.4, 14.5), (-11.0, 29), (-2.6, 43.5), (-11.8, 58)); CG = ((-6.6, -50, 33), (-6.4, 19, 3.6), 41)
def s_g():
    field(20, 26, 86, seed=8); P = [Pad(k + 1, x, y, dx=-3.5 if k % 2 == 0 else 3.6, dig=1.25) for k, (x, y) in enumerate(GP)]; F_ = [None, None, J(g3()), J(g4()), J(g5())]; mk = [J(g1()), J(g2())]; F_[0], F_[1] = mk; jt = J(sabre())
    T0 = (.10, .28, .46, .64, .82)
    def an(i):
        t = i / FPS
        for k, (p, j) in enumerate(zip(P, F_)):
            u = clamp01((t - T0[k]) / .42); d = t - T0[k] - .42; sq = 1 - .30 * math.exp(-d * 8) * math.cos(d * 18) if d > 0 else 1; x, y = p.p; yw = -58 if k % 2 == 0 else -122; q = 1.0
            if k < 2: q = 1 - ease((t - 1.35) / .35)                                                        # 1·2번 칸은 비워 두고(다른 비행기는 물러남) F-86이 그 사이에
            j.set(mv(x + (0 if q == 1 else (-26 if k == 0 else 26) * (1 - q)), y, ZG + 24 * (1 - u ** 1.6) + (9 * (1 - q)), yw, 0, 0, sq=sq)); j.show(q > .02); p.lit(d > 0 and (k > 1 or t < 1.35 or (k == int(t * 3.2) % 2)))
        u = ease((t - 1.45) / .45); w = math.sin((t - 1.9) * 4.6); m = clamp01((t - 1.8) / .4); X = [(a + b) / 2 for a, b in zip(GP[0], GP[1])]; M = mv(X[0] + 2.6 * w * m, X[1] + 6.4 * w * m, ZG + 5.2 + 22 * (1 - u), -90 + 34 * w * m, 0, 14 * math.cos((t - 1.9) * 4.6) * m, 1.22); jt.set(M); jt.show(u > .01); bpy.context.view_layer.update()
        return dict(a=dict(c=M @ V((0, 0, 0)), top=M @ V((0, 0, 3.2)), **{f"n{k + 1}": p.num for k, p in enumerate(P)}, **{f"q{k + 1}": p.top for k, p in enumerate(P)}))
    return dict(cam=CG, a=dict(hz=HZ(CG)), n=52, anim=an, amb=.34)

# ---------------- 팝업북 두 권 ----------------
CH = ((-.4, -11.0, 10.4), (0, .35, .75), 48); BK = ((-.45, -1.55, "gred", 1), (.45, 2.05, "gblue", 2))
def book(k, x, y, c, n):
    """펼쳐지는 책. 반환: 여는 함수(u)"""
    r = empty(f"bk{k}", (x, y, .06)); r.rotation_euler[2] = R(7 if k == 0 else -7); L_, H_ = 2.05, 2.5; box("cb", (L_ / 2, 0, 0), (L_ + .1, H_ + .16, .08), c, r, bevel=.02); [box("pg", (L_ / 2 - .02 * j, 0, .06 + .045 * j), (L_ - .08 - .02 * j, H_ - .04, .04), "paper" if j % 2 else "xwh", r, bevel=0) for j in range(5)]
    h = empty("hg", (0, 0, .10)); h.parent = r; box("cl", (-L_ / 2, 0, -.10), (L_ + .1, H_ + .16, .08), c, h, bevel=.02); [box("pl", (-L_ / 2 + .02 * j, 0, -.04 + .045 * j), (L_ - .08 - .02 * j, H_ - .04, .04), "paper" if j % 2 else "xwh", h, bevel=0) for j in range(4)]
    for j in range(8): w = 1.45 if j % 4 != 3 else .9; box("ln", (-L_ / 2 - (1.45 - w) / 2 + .05, .92 - .25 * j, .135), (w, .06, .012), "xgr", h, bevel=0)
    box("ph", (-L_ / 2 + .05, -.02 - .98, .137), (.01, .01, .01), "xgr", h, bevel=0); p = empty("pp", (L_ / 2, .05, .30)); p.parent = r; cyl("pd", (0, 0, .07), .92, .14, "xwh", "Z", p, 36); cyl("pi", (0, 0, .15), .78, .02, "ramp", "Z", p, 36); torus("pr", (0, 0, .15), .85, .05, "onl", p); dg = digit(n, "onl", Matrix.Identity(4), 1.0, .50, .17, .16); dg.parent = p; dg.matrix_local = T3(-.72, -.78, .03); s = sabre(); s.parent = p; s.scale = (.165,) * 3; s.location = (0, .05, .46); s.rotation_euler[2] = R(-52 if k else -128); ms = [r] + list(r.children_recursive)
    def op(u, v, t): h.rotation_euler[1] = R(180 * (1 - u)); p.scale = (max(.001, v),) * 3; s.location.z = .46 + .16 * abs(math.sin(t * 5 + k)) * (v > .9); s.rotation_euler[2] = R((-52 if k else -128) + 10 * math.sin(t * 3 + k)); [setattr(o, "hide_render", v < .02) for o in p.children_recursive if o.type == "MESH"]; bpy.context.view_layer.update(); return r.matrix_world
    return op, r, p
def s_h():
    for q in range(-6, 7): box("pk", (q * 1.5, 2, -.12), (1.46, 26, .16), "wood", None, bevel=.02); [box("gr", (q * 1.5 + .4 * math.sin(q * 3 + j), -8 + 2.6 * j, -.035), (.05, 1.7, .01), "boot", None, bevel=0) for j in range(9)]
    B = [book(k, *b) for k, b in enumerate(BK)]; box("pw", (-3.2, 4.6, .30), (1.4, 2.0, .5), "gyel", None, (0, 0, R(18)), .05); box("pv", (-3.1, 4.7, .78), (1.3, 1.8, .4), "gmint", None, (0, 0, R(6)), .05); cyl("cup", (3.1, -3.4, .55), .55, 1.2, "xwh", "Z", None, 28); cyl("cf", (3.1, -3.4, 1.13), .47, .06, "boot", "Z", None, 28); torus("ch", (3.7, -3.4, .55), .30, .08, "xwh", None, (R(90), 0, 0)); prod("pc", (-3.6, -3.2, .06), (-1.9, -3.9, .06), .09, "gred"); prod("pcn", (-1.9, -3.9, .06), (-1.6, -4.02, .06), .09, "paper", .01)
    prod("rl1", (2.2, -3.6, .03), (4.4, -4.4, .03), .12, "gyel")
    def an(i):
        t = i / FPS; o = {}
        for k, (op, r, p) in enumerate(B):
            t0 = .05 + 1.15 * k; u = ease((t - t0) / .55); q = clamp01((t - t0 - .42) / .35); v = 1 + 2.7 * (q - 1) ** 3 + 1.7 * (q - 1) ** 2 if q > 0 else 0; W = op(u, v, t); o[f"b{k + 1}"] = W @ V((-1.0, -1.0, .25)); o[f"p{k + 1}"] = p.matrix_world.translation.copy(); o[f"t{k + 1}"] = W @ V((-1.0, 1.2, .3))
        return dict(a=o)
    return dict(cam=CH, a={}, n=60, anim=an, amb=.34, sun=(.8, -.35, .8))

SHOTS = dict(a=s_a, i=s_i, b=s_b, c=wobj(lambda: g2(g=False), ((4.0, -26, 11.0), (0, 0, .2), 33), (12, -4, -14), K2), d=s_d, e=s_e, f0=wobj(lambda: g3("silv", False), CF, (0, -2, -8), K3), f1=wobj(lambda: g5(g=False), CF, (0, -2, -8), K5), sc=s_sc, g=s_g, h=s_h)
if __name__ == "__main__": main(SHOTS)
