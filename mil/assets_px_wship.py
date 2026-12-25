"""MD123 함정 3D(화풍 v3, 흐린 새벽) — 고속정·초계함·상대 경비정의 개략 형상(함번·깃발·부대 표시 없음, 실제 제원 아님) + 갑판의 수병 뒷모습. 1단위=1m, 물은 z=0 흙 판.
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_wship.py <pk,duo,pa,pb,gun,en,watch,buoy> out/px3_md123"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from assets_px_lib import *
import assets_px_people as PP
import assets_px_fast as F; F.use(globals())
from assets_px_people import person, pose, T3
EU = PP.E; V3 = lambda *v: Vector(v); NM = [0]
def nm(s): NM[0] += 1; return f"{s}{NM[0]}"
def water(): mesh("water", [(-4000, -4000, 0), (4000, -4000, 0), (4000, 9000, 0), (-4000, 9000, 0)], [(0, 1, 2, 3)], m("soil"))
def hull(r, Ln, B, F0, sheer, side="steel", low="dark", deck="dark", n=26):
    """뱃머리 +X. 마디마다 갈라 이음선이 보이는 선체. 반환: 너비(x)·갑판 높이(x)"""
    hw = lambda x: B / 2 * min(1, max(.012, (Ln / 2 - x) / (Ln * .40)) ** .62) * (1 if x > -Ln * .3 else 1 - (-Ln * .3 - x) / Ln * .35); zd = lambda x: F0 + sheer * max(0, (x + Ln * .05) / (Ln * .55)) ** 1.8
    X = [-Ln / 2 + Ln * i / n for i in range(n + 1)]; rake = lambda x, z: x + max(0, (x / (Ln / 2) - .55) / .45) * z * .55
    lv = [(-.6, .62), (.12, .74), (.55, .90), (1.0, 1.0)]
    for j in range(3):
        for s in (-1, 1):
            for a in range(0, n, 5):
                xs = X[a:a + 6]; (z0, w0), (z1, w1) = lv[j], lv[j + 1]; f = lambda x, z: zd(x) * z if z > 0 else z
                mesh(nm("hl"), [(rake(x, f(x, z)), s * hw(x) * w, f(x, z)) for x in xs for z, w in ((z0, w0), (z1, w1))], [(i * 2, i * 2 + 2, i * 2 + 3, i * 2 + 1) for i in range(len(xs) - 1)], m(low if j == 0 else side), r)
    mesh(nm("tr"), [(X[0], s * hw(X[0]) * w, zd(X[0]) * z if z > 0 else z) for s in (-1, 1) for z, w in lv], [(i, i + 4, i + 5, i + 1) for i in range(3)], m(side), r); mesh(nm("dk"), [(rake(x, zd(x)), s * hw(x) * .99, zd(x) - .02) for x in X for s in (-1, 1)], [(i * 2, i * 2 + 2, i * 2 + 3, i * 2 + 1) for i in range(n)], m(deck), r)
    for s in (-1, 1):
        P = [V3(rake(x, zd(x)), s * hw(x) * .97, zd(x)) for x in X]
        for a, b in zip(P, P[1:]):
            rod(nm("st"), a, a + V3(0, 0, 1.0), .028, "white", r, verts=4)
            for h in (.5, 1.0): rod(nm("rl"), a + V3(0, 0, h), b + V3(0, 0, h), .018, "white", r, verts=4)
        for i in range(4): cyl(nm("ph"), (-Ln * .2 + i * Ln * .09, s * hw(0) * .96, F0 * .72), .16, .12, m("burnt"), "Y", r, verts=10)
        o = box(nm("an"), (Ln * .40, s * hw(Ln * .40) * .97, F0 * .95), (.7, .12, .6), m("burnt"), r, bevel=.02)
    return hw, zd
def house(r, x, y, z, sx, sy, sz, c="steel", slope=.12, win=0, wc="burnt", trim=True):
    a, b = sx / 2, sy / 2; q = [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (-a + sx * slope * .5, -b * (1 - slope), sz), (a - sx * slope, -b * (1 - slope), sz), (a - sx * slope, b * (1 - slope), sz), (-a + sx * slope * .5, b * (1 - slope), sz)]
    o = mesh(nm("hs"), [(x + u, y + v, z + w) for u, v, w in q], [(3, 2, 1, 0), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], m(c), r)
    if trim: box(nm("tm"), (x - sx * slope * .25, y, z + sz + .04), (sx * (1 - slope * 1.4), sy * (1 - slope) + .12, .08), m("dark"), r, bevel=0)
    zz = z + sz * .68; k = 1 - slope * .68
    if win:
        n = max(2, int(sy * k / win)); [box(nm("wf"), (x + a - sx * slope * .68 + .02, y - b * k + (i + .5) * sy * k / n, zz), (.06, sy * k / n * .72, sz * .26), m(wc), r, bevel=0) for i in range(n)]; n = max(2, int(sx * k / win / 1.2))
        for s in (-1, 1): [box(nm("ws"), (x - a * .9 + (i + .5) * sx * k * .9 / n, y + s * (b * k + .02), zz), (sx * k * .9 / n * .62, .06, sz * .24), m(wc), r, bevel=0) for i in range(n)]
    return z + sz
def gun(r, x, y, z, s=1.0, el=6, yaw=0, twin=False):
    e = empty(nm("ge"), (0, 0, 0), None); cyl(nm("gb"), (0, 0, .15), .75, .3, m("dark"), "Z", e, verts=20); o = ball(nm("gd"), (0, 0, .75), .82, "steel", e, (1.05, .95, .85), seg=20); box(nm("gs"), (.55, 0, .8), (.5, .5, .5), m("dark"), e, bevel=.05)
    for d in ((-.16, .16) if twin else (0,)): q = V3(math.cos(R(el)), 0, math.sin(R(el))); rod(nm("gr"), V3(.5, d, .85), V3(.5, d, .85) + q * 2.7, .10, "steel", e, verts=10); rod(nm("gm"), V3(.5, d, .85) + q * 2.4, V3(.5, d, .85) + q * 2.95, .15, "dark", e, verts=10)
    e.scale = (s, s, s); e.rotation_euler[2] = R(yaw); e.location = (x, y, z); e.parent = r; upd(); return e
def mast(r, x, z, h, c="steel"):
    for a in range(3): q = R(a * 120 + 60); rod(nm("ml"), (x + .7 * math.cos(q), .7 * math.sin(q), z), (x + .16 * math.cos(q), .16 * math.sin(q), z + h), .07, c, r, verts=6)
    for i in range(1, 5): u = i / 5; w = .7 * (1 - u) + .16 * u; torus(nm("mr"), (x, 0, z + h * u), w * .8, .035, c, r)
    box(nm("rd"), (x + .1, 0, z + h * .62), (.25, 2.0, .28), m("white"), r, rot=(0, 0, R(25)), bevel=.03); box(nm("yd"), (x, 0, z + h * .82), (.1, 2.6, .08), m(c), r, bevel=0); rod(nm("tp"), (x, 0, z + h), (x, 0, z + h + 1.5), .03, "dark", r, verts=5); ball(nm("lt"), (x, 0, z + h + .1), .16, "lamp", r, seg=10)
    for y in (-1.2, 1.2): rod(nm("wp"), (x, y, z + h * .82), (x, y, z + h * .82 + 1.0), .025, "dark", r, verts=4)
def crew(r, x, y, z, yaw, i=0, arm=False): k = pose(hl=(.32, .16, 1.0), hr=(.32, -.16, 1.0), gl=(1, 0, 0), gr=(1, 0, 0), chest=(6, 0, 0)) if arm else pose(); person(nm("cw"), k, NAVY[i % 2], ("vest",), M=r.matrix_world @ T3(x, y, z) @ EU(0, 0, yaw), res=.03)
NAVY = [dict(top="blue", bot="denim", boot="boot", hand="glove", hat="helm", hatc="helm", cargo=False), dict(top="denim", bot="denim", boot="boot", hand="glove", hat="helm", hatc="gun", cargo=False)]
def pkm(M=None, yaw=0):
    """고속정(개략): 앞 40mm급 함포·조타실·가운데 돛대·뒤쪽 작은 포 둘"""
    r = empty(nm("pk"), (0, 0, 0)); hw, zd = hull(r, 33, 6.6, 2.0, 1.7); g = gun(r, 8.6, 0, zd(8.6), 1.25, 5, yaw); z1 = house(r, 1.0, 0, zd(1), 9.5, 4.4, 2.1, win=1.0); house(r, 2.0, 0, z1, 5.0, 3.4, 1.9, win=.7, slope=.16); z2 = z1 + 1.9; box(nm("br"), (.6, 0, z2 + .5), (2.6, 2.8, .9), m("steel"), r, bevel=.05); mast(r, -1.2, z2, 5.0); house(r, -7.0, 0, zd(-7), 4.5, 3.0, 1.4, slope=.1); g2 = gun(r, -7.0, 0, zd(-7) + 1.45, .8, 8, 180 + yaw * .3, True); gun(r, -12.6, 0, zd(-12), .8, 8, 180, True)
    for s in (-1, 1): cyl(nm("lr"), (-3.6, s * 2.3, zd(-3) + .9), .45, 1.5, m("white"), "X", r, verts=16); [box(nm("vt"), (-1.6 + i * 1.1, s * 2.18, zd(0) + .75), (.7, .06, .5), m("burnt"), r, bevel=0) for i in range(3)]; torus(nm("bu"), (3.6, s * 2.06, zd(2) + 1.0), .34, .09, "red", r, rot=(R(90), 0, 0)); cyl(nm("ex"), (-15.9, s * 1.5, .9), .34, .5, m("burnt"), "X", r, verts=14); box(nm("bl"), (6.4, s * 1.9, zd(6) + .5), (1.0, .7, .9), m("steel"), r, bevel=.05)
    r["g"] = g.name; r.matrix_world = M or Matrix.Identity(4); upd(); return r
def corvette(M):
    r = empty(nm("cv"), (0, 0, 0)); hw, zd = hull(r, 78, 9.4, 4.0, 3.0, n=34); gun(r, 24, 0, zd(24), 1.9, 4); house(r, 9, 0, zd(9), 20, 7.4, 3.0, win=1.5); house(r, 12.5, 0, zd(9) + 3.0, 9, 6.0, 2.6, win=.8, slope=.15); mast(r, 7.5, zd(9) + 5.6, 9); house(r, -6, 0, zd(0), 7, 5.0, 4.4, slope=.2); box(nm("fc"), (-6, 0, zd(0) + 4.9), (3.4, 2.6, 1.0), m("burnt"), r); house(r, -18, 0, zd(0), 13, 6.4, 2.6, win=1.6); gun(r, -17, 0, zd(0) + 2.7, 1.2, 8, 180, True); gun(r, -29, 0, zd(-29), 1.9, 4, 180); mast(r, -12.5, zd(0) + 2.6, 5)
    for s in (-1, 1): [cyl(nm("lr"), (-1.5 - i * 1.9, s * 3.9, zd(0) + .9), .5, 1.5, m("white"), "X", r, verts=14) for i in range(3)]; box(nm("bt"), (2.5, s * 4.2, zd(0) + 1.7), (4.4, 1.3, 1.0), m("copper"), r, bevel=.3)
    r.matrix_world = M; upd(); return r
def enemy(M=None, yaw=0):
    """상대 경비정(개략): 낮고 짙은 선체, 앞뒤 작은 포탑"""
    r = empty(nm("en"), (0, 0, 0)); hw, zd = hull(r, 34, 6.2, 1.8, 1.5, "brick", "copper", "dark"); g = gun(r, 9, 0, zd(9), 1.3, 4, yaw, True); z = house(r, 1.6, 0, zd(1), 8.5, 4.0, 2.0, "brick", win=1.1); house(r, 2.4, 0, z, 4.0, 3.0, 1.8, "brick", win=.8); mast(r, -.8, z + 1.8, 4.2); house(r, -6.5, 0, zd(-6), 4.5, 2.8, 1.3, "brick"); gun(r, -11.5, 0, zd(-11), 1.1, 6, 180, True); r["g"] = g.name; r.matrix_world = M or Matrix.Identity(4); upd(); return r
def muz(r, el=5, s=1.25): g = bpy.data.objects[r["g"]]; return g.matrix_world @ V3(.5 + 2.75 * math.cos(R(el)), 0, .85 + 2.75 * math.sin(R(el)))
PKM_M = T3(0, 0, 0) @ EU(0, -1.2, 24)
def s_pk(): water(); r = pkm(PKM_M); [crew(r, *q) for q in ((5.6, -1.9, 3.0 - .7, 0, 0, True), (-9.8, .9, 2.0, 180, 1, True))]; return dict(cam=((26, -46, 6.0), (2.2, 0, 5.4), 34), a=dict(hz=V3(-2600, 4600, 6), bow=r.matrix_world @ V3(17.6, 0, 0), st=r.matrix_world @ V3(-16.5, -2.4, 0), mid=r.matrix_world @ V3(0, -3, 0), muz=muz(r)))
def s_duo(): water(); r = pkm(T3(3, 0, 0) @ EU(0, -1.0, 16)); corvette(T3(-6, 62, 0) @ EU(0, 0, 8)); return dict(cam=((22, -52, 7.5), (0, 8, 6.4), 35), a=dict(hz=V3(-2200, 5200, 7.5), bow=r.matrix_world @ V3(17.6, 0, 0), st=r.matrix_world @ V3(-16.5, -2.4, 0), mid=r.matrix_world @ V3(0, -3, 0), cv=V3(-6, 58, 0)))
CP = ((29, -42, 20), (5, 4, 4.6), 45)
def s_pa(): water(); r = pkm(T3(-9.6, -3.6, 0) @ EU(0, -1.5, 34)); return dict(cam=CP, a=dict(bow=r.matrix_world @ V3(17.8, 0, 1), st=r.matrix_world @ V3(-16.5, -2.4, 0), hz=V3(-2400, 4400, 21)))
def s_pb(): water(); r = enemy(T3(15.5, 9.5, 0) @ EU(0, 0, 8)); return dict(cam=CP, a=dict(hit=r.matrix_world @ V3(-13, -3, 1), st=r.matrix_world @ V3(-17, 0, 0), hz=V3(-2400, 4400, 21)))
def s_gun(): water(); r = pkm(EU(0, -1, 10), 0); crew(r, 4.9, -2.55, 2.2, 0, 0, True); crew(r, 3.6, -2.55, 2.1, 0, 1, False); return dict(cam=((17.5, -17, 5.6), (6.6, 0, 4.5), 33), a=dict(hz=V3(-1100, 1700, 5.6), muz=muz(r), side=r.matrix_world @ V3(5, -3.3, 0)))
def s_en(): water(); r = enemy(EU(0, 0, 205), -10); return dict(cam=((-6, -52, 5.5), (-1, 0, 5.0), 36), a=dict(hz=V3(-60, 5200, 5.5), muz=muz(r, 4), mid=r.matrix_world @ V3(0, 3, 0), st=r.matrix_world @ V3(-17, 0, 0), bow=r.matrix_world @ V3(17, 0, 0)))
def s_watch():
    """동트는 갑판 난간에 선 수병들 뒷모습"""
    water(); mesh("dk", [(-9, -7, 3), (9, -7, 3), (9, 1.0, 3), (-9, 1.0, 3)], [(0, 1, 2, 3)], m("dark")); [box(nm("pl"), (-9 + i * 1.5, -3, 3.005), (.03, 8, .02), m("steel"), bevel=0) for i in range(13)]; box("cm", (0, 1.0, 3.12), (18, .12, .26), m("steel"), bevel=.02)
    for i in range(13): rod(nm("st"), (-9 + i * 1.5, 1.0, 3), (-9 + i * 1.5, 1.0, 4.1), .035, "white", verts=8)
    for h in (3.45, 3.8, 4.1): rod(nm("rl"), (-9, 1.0, h), (9, 1.0, h), .022, "white", verts=6)
    torus("rg", (2.9, .92, 3.62), .34, .085, "red", rot=(R(90), 0, 0)); [box(nm("rw"), (2.9 + .34 * math.cos(a), .92, 3.62 + .34 * math.sin(a)), (.12, .19, .12), m("white"), bevel=0) for a in (0, 1.571, 3.142, 4.712)]
    cyl("bt", (-3.5, .1, 3.2), .16, .5, m("dark"), "Z", None, verts=14); cyl("bt2", (-3.0, .1, 3.2), .16, .5, m("dark"), "Z", None, verts=14); [torus(nm("rp"), (2.4, -1.6, 3.06 + i * .09), .42 - i * .02, .06, "khaki") for i in range(3)]
    st = dict(top="blue", bot="denim", boot="boot", hat="cap", hatc="denim", nape=-.19, cargo=False)
    for i, (x, y, k) in enumerate(((-1.35, .35, pose(hl=(.36, .25, 1.12), hr=(.36, -.25, 1.12), el=(-.3, 1, -.4), er=(-.3, -1, -.4), hip=(4, 0, 0))), (-.45, .15, pose(hl=(-.17, .07, 1.08), hr=(-.17, -.07, 1.08), el=(-.5, 1, 0), er=(-.5, -1, 0))), (.5, .25, pose(hl=(-.17, .07, 1.08), hr=(-.17, -.07, 1.08), el=(-.5, 1, 0), er=(-.5, -1, 0))), (1.4, .4, pose(hl=(.36, .25, 1.12), hr=(.05, -.27, .84), el=(-.3, 1, -.4))))): person(nm("s"), k, {**st, "top": ("blue", "denim")[i % 2]}, M=T3(x, y, 3) @ EU(0, 0, 90 + (i - 1.5) * 7), res=.013)
    return dict(cam=((.2, -5.6, 5.0), (.05, 1, 4.62), 46), a=dict(hz=V3(0, 9000, 5.0)))
def s_buoy():
    """빈 바다의 부표"""
    water(); r = empty("b", (0, 0, 0)); cyl("b1", (0, 0, .5), 1.5, 1.1, m("red"), "Z", r, verts=28); torus("b2", (0, 0, .6), 1.5, .16, "dark", r)
    for k in range(4): a = R(45 + k * 90); rod(nm("l"), (1.0 * math.cos(a), 1.0 * math.sin(a), 1.0), (.35 * math.cos(a), .35 * math.sin(a), 4.2), .07, "red", r); rod(nm("d"), (1.0 * math.cos(a), 1.0 * math.sin(a), 1.0), (.62 * math.cos(a + 1.571), .62 * math.sin(a + 1.571), 2.8), .045, "red", r)
    for z, w in ((2.8, .62), (4.2, .35)): torus(nm("t"), (0, 0, z), w, .05, "red", r)
    cyl("b3", (0, 0, 4.35), .42, .16, m("dark"), "Z", r); cyl("b4", (0, 0, 4.7), .2, .55, m("lamp"), "Z", r); cyl("b5", (0, 0, 5.05), .26, .12, m("dark"), "Z", r); r.rotation_euler = (R(5), R(-7), 0); return dict(cam=((0, -15, 2.4), (.2, 0, 3.3), 34), a=dict(hz=V3(0, 9000, 2.4), lamp=V3(-.5, 0, 4.7)))
if __name__ == "__main__": PP.main(dict(pk=s_pk, duo=s_duo, pa=s_pa, pb=s_pb, gun=s_gun, en=s_en, watch=s_watch, buoy=s_buoy), sun=Vector((1, -.30, .34)).normalized(), spp=40)
