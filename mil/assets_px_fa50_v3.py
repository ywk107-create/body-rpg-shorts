"""MD129 FA-50 화풍 v3 장면: 기존 모형(assets_air.build_fa50)에 v3 재질·판 이음새·무장(개략)을 더해 새벽 활주로·정비고·비행·기수 단면에 놓는다.
공개 사진 수준 단순화, 실제 제원·내부 구조 아님. 표식·기번 없음. 사용: MIL_GPU=OPTIX <bpy python> mil/assets_px_fa50_v3.py <샷,…> out/px3_md129"""
from assets_px_lib import *
import assets_air as AIR
from assets_px_kaav_v3 import FL, hall as _hall
AIR._m = lambda: dict(G=m("rock"), GL=m("steel"), DK=m("dark"), STEEL=m("steel"), RUB=m("dark"), GLASS=m("glass"), OD=m("brick"), WH=m("white"), FL1=m("lamp"), FL2=m("lamp"), SMK=m("steel"), ASP=m("dark"), LINE=m("white"), RED=m("red"), GRN=m("grass"), YEL=m("expl"))
def bomb(p, s=1.0, par=None, nm="bm"):
    """정밀유도폭탄(개략): 둥근 앞, 띠, 꼬리 날개"""
    r = empty(nm, (0, 0, 0)); lathe(nm + "a", [(1.25, .02), (1.1, .10), (.8, .18), (.3, .225), (-.4, .225), (-.8, .17)], "brick", r, n=18); lathe(nm + "b", [(-.75, .175), (-1.35, .15), (-1.4, .10)], "steel", r, n=18); lathe(nm + "c", [(.62, .215), (.72, .205)], "expl", r, n=18); [fin(nm + f"s{q}", [(.35, .20), (-.45, .20), (-.45, .27), (.2, .27)], 0, .02, "steel", r) for q in (0,)]
    for q in range(4): a = R(45 + 90 * q); o = prism(nm + f"f{q}", [(-1.0, 0, .15), (-1.32, 0, .42), (-1.42, 0, .42), (-1.38, 0, .12)], (0, .02, 0), "steel", r); o.rotation_euler = (a, 0, 0)
    [box(nm + f"l{q}", (.2 - q * .4, 0, .25), (.06, .04, .08), m("dark"), r, bevel=0) for q in range(2)]; r.location = p; r.scale = (s,) * 3; r.parent = par; return r
def jet(gear=False, arm=True, Z=1.7):
    k = AIR.build_fa50(gear=gear, ab=False, Z=Z); r = k["ac"]; drop("store", "canopy")
    ball("cano", (3.3, 0, Z + .50), 1.0, "glass", r, (1.85, .40, .42), seg=28); [torus(f"cf{q}", (x, 0, Z + .48), .39 - .03 * (q != 1), .022, "dark", r, (0, R(90), 0), (1.12, 1, 1)) for q, x in enumerate((4.35, 3.05, 2.1))]; [ball(f"pl{q}", (x, 0, z), .15, "white", r, (1, .95, 1), seg=12) for q, (x, z) in enumerate(((3.85, Z + .58), (2.6, Z + .66)))]; [box(f"st{q}", (x, 0, z), (.18, .34, .5), m("dark"), r, bevel=.02) for q, (x, z) in enumerate(((3.55, Z + .45), (2.3, Z + .52)))]
    for s in (-1, 1):
        for q, (p, e) in enumerate((((-2.05, .95), (-2.15, 4.3)), ((-2.05, 2.7), (-2.75, 2.7)), ((1.05, 1.1), (-1.25, 4.4)), ((-.2, 1.7), (-2.0, 1.7)))): [rod(f"wl{s}{q}{u}", (p[0], s * p[1], Z + u * .062), (e[0], s * e[1], Z + u * .062), .014, "dark", r, verts=4) for u in (-1, 1)]
        for q, x in enumerate((4.9, 1.6, .2, -1.4, -3.0, -4.6)): w = np.interp(x, (-4.8, -3, -1, 1, 2, 3.2, 4.4, 5.4), (.6, .82, .94, .9, .62, .52, .44, .32)); [rod(f"fl{s}{q}{u}", (x, s * w * 1.004, Z - .22), (x, s * w * 1.004, Z + .22), .012, "dark", r, verts=4) for u in (0,)]
        rod(f"sl{s}", (4.6, s * .43, Z + .16), (-5.4, s * .54, Z + .18), .010, "dark", r, verts=4); box(f"nv{s}", (-1.8, s * 4.68, Z), (.20, .06, .10), m("red" if s > 0 else "grass"), r, bevel=0); ball(f"rw{s}", (-6.0, s * .16, Z + 1.9), .075, "expl", r, seg=8)
        box(f"gp{s}", (2.25, s * .60, Z + .34), (.9, .10, .14), m("dark"), r, bevel=.02) if s > 0 else (cyl("gun", (2.75, -.60, Z + .30), .055, .5, m("dark"), "X", r, verts=8), box("gunp", (2.15, -.60, Z + .30), (1.0, .10, .24), m("steel"), r, bevel=.03), [box(f"gs{q}", (1.8 + q * .16, -.655, Z + .30), (.05, .02, .16), m("dark"), r, bevel=0) for q in range(5)])
        if arm: bomb((-1.05, s * 2.6, Z - .60), .95, r, f"ba{s}"); box(f"py2{s}", (-.7, s * 1.75, Z - .22), (1.1, .07, .32), m("rock"), r, bevel=0); bomb((-.55, s * 1.75, Z - .60), .95, r, f"bb{s}")
    if arm: lathe("tk", [(1.7, .02), (1.2, .20), (.4, .27), (-.8, .27), (-1.6, .10)], "steel", r, n=18, z=Z - .95); box("tkp", (0, 0, Z - .66), (1.2, .08, .2), m("rock"), r, bevel=0)
    tube("ant", [(.6, 0, Z + .72), (.3, 0, Z + .98), (.05, 0, Z + .98), (.05, 0, Z + .66)], .025, "dark", r); box("dl", (-1.6, 0, Z + .74), (.5, .06, .24), m("dark"), r, bevel=.02); upd(); return k
AN = lambda k, Z=1.7: {n: k["ac"].matrix_world @ Vector(p) for n, p in dict(nose=(6.6, 0, Z), cock=(3.4, 0, Z + .9), tail=(-6.9, 0, Z), gun=(2.7, -.62, Z + .3), rwr=(-6.0, 0, Z + 1.95), dl=(-1.6, 0, Z + .85), wing=(-1.05, -2.6, Z), bomb=(-1.0, -2.6, Z - .6), nvg=(3.85, 0, Z + .75), tip=(-1.8, -4.65, Z)).items()}
def s_fly(roll, clean=False, lens=31, pit=6):
    """비행(앞 아래에서 올려다봄)"""
    sun((.60, -.55, .40)); k = jet(arm=not clean, Z=0); k["ac"].rotation_euler = (R(roll), R(-pit), 0); upd(); return dict(cam=((12.5, -13.5, -5.2), (.75, 0, .2), lens), a=AN(k, 0), amb=.22)
def runway():
    box("rw", (0, 20, -.15), (400, 26, .3), m("dark"), bevel=0); 
CR = ((14.5, -11.0, 1.35), (-.4, 0, 2.2), 31)
def s_rwy():
    """새벽 활주로(비스듬히 뻗음): 등불·이음새·풀밭"""
    SC.terrain(flat=60, seed=4); box("rw", (0, 0, -.06), (900, 20, .30), m("dark"), bevel=0); [box(f"cl{q}", (-150 + q * 9, 0, .10), (4.5, .35, .02), m("white"), bevel=0) for q in range(40)]; [box(f"ed{s}", (0, s * 9.3, .10), (900, .25, .02), m("white"), bevel=0) for s in (-1, 1)]; [box(f"jt{q}", (-150 + q * 6, 0, .096), (.06, 20, .01), m("steel"), bevel=0) for q in range(60)]; ls = []
    for q in range(26):
        for s in (-1, 1): x = 12 - q * 9; cyl(f"lb{q}{s}", (x, s * 10.4, .22), .10, .4, m("dark"), verts=8); ball(f"lt{q}{s}", (x, s * 10.4, .48), .16, "lamp", seg=10); q < 9 and ls.append((Vector((x, s * 10.1, 1.0)), 90, .1))
    [SC.grass(8 - k * 1.3, -11.4 - (k * 7 % 5) * .5, .4, k, 8) for k in range(14)]
    for q in range(4): x = -60 - q * 26; box(f"hb{q}", (x, 60, 4), (20, 14, 8), m("rock"), bevel=0); cyl(f"ha{q}", (x, 60, 8), 7, 20, m("steel"), "X", verts=24)
    box("tw", (-34, 52, 7), (3.4, 3.4, 14), m("white"), bevel=0); cyl("tw2", (-34, 52, 15.6), 3.4, 3, m("glass"), verts=8, r2=4.2); cyl("tw3", (-34, 52, 17.5), 4.4, .8, m("dark"), verts=8); return dict(cam=CR, a=dict(hz=Vector((-9000 * .80, 9000 * .60, 1.35))), lights={"F": ls})
def s_taxi(): k = jet(gear=True, Z=1.62); box("gd", (0, 0, .04), (60, 60, .1), m("dark"), bevel=0); return dict(cam=CR, a={**AN(k, 1.62), "wh": Vector((4.2, 0, .1))})
def s_up(i, n=5):
    """활주로를 박차고 오름(옆 뒤로 지나감)"""
    k = jet(gear=i < 3, arm=False, Z=0); k["ac"].rotation_euler = (R(-3 * i), R(-10 - 2 * i), 0); upd(); return dict(cam=((9.5, -17, -1.5), (.6, 0, .1), 31), a=AN(k, 0))
CH = ((11.2, -12.4, 3.4), (.2, 0, 2.3), 31)
def s_hg():
    """정비고: 정비대·공구 수레·무장 수레"""
    _hall(); drop("bn", "bt", "bx", "cr", "hk"); k = jet(gear=True, Z=1.62); box("ld", (3.6, -1.7, .9), (.7, .5, 1.8), m("expl"), bevel=.02); [box(f"ls{q}", (3.6, -2.0 - q * .10, 1.5 - q * .45), (.7, .3, .06), m("steel"), bevel=0) for q in range(4)]; box("tc", (6.2, -4.0, .55), (1.1, .7, .9), m("red"), bevel=.03); [box(f"td{q}", (6.2, -4.36, .28 + q * .22), (1.0, .02, .03), m("steel"), bevel=0) for q in range(4)]; [cyl(f"tw{q}", (6.2 + (q % 2 - .5) * .8, -4.0 + (q // 2 - .5) * .5, .1), .10, .08, m("dark"), "Y", verts=10) for q in range(4)]; [torus(f"ho{q}", (-4.6, -3.6, .06 + q * .09), .55 - .02 * q, .05, "burnt") for q in range(4)]; tube("hoz", [(-4.1, -3.6, .1), (-2.4, -3.0, .06), (-1.2, -1.6, .06), (-1.0, -.7, 1.0)], .05, "burnt")
    return dict(cam=CH, a=AN(k, 1.62), lights=FL)
def s_nose(i, n=12):
    """기수 옆 단면(개념): 앞 덮개가 앞으로 벗겨지고, 둥근 판 안테나가 고개를 돌림"""
    sun((.45, -.75, .55)); e = 1.0; th = 22 + 34 * math.sin(i / n * 6.2832); r = empty("n", (0, 0, 0)); lathe("ra", [(3.55, .02), (3.1, .19), (2.4, .40), (1.6, .56), (.9, .66)], "steel", r, n=36, a0=252, a1=474); lathe("rb", [(3.55, .025), (3.1, .165), (2.4, .37), (1.6, .53), (.9, .63)], "sec", r, n=36, a0=252, a1=474, caps=False); [lathe(f"rg{q}", [(x, rr + .012), (x - .05, rr + .016)], "copper", r, n=36, a0=252, a1=474, caps=False) for q, (x, rr) in enumerate(((2.9, .255), (1.9, .52), (1.1, .635)))]
    lathe("fb", [(.72, .69), (0, .76), (-1.6, .86), (-3.4, .92)], "rock", r, n=36, sy=.95); lathe("bh", [(.74, .02), (.74, .69)], "dark", r, n=36, caps=False); torus("rim", (.74, 0, 0), .67, .035, "copper", r, (0, R(90), 0)); [cyl(f"rv{q}", (.77, .56 * math.cos(q * .5236), .56 * math.sin(q * .5236)), .030, .04, m("steel"), "X", r, verts=6) for q in range(12)]
    [box(f"ub{q}", (.98, y, z), (.46, .24, .30), m(c), r, bevel=.02) for q, (y, z, c) in enumerate(((-.30, -.30, "brick"), (.28, -.28, "copper"), (-.02, -.42, "steel")))]; [tube(f"wr{q}", [(1.1, -.3 + q * .2, -.25), (1.35, -.1 + q * .1, -.35 + q * .05), (1.5, 0, -.1)], .025, ("red", "expl", "teal")[q]) for q in range(3)]
    g = empty("gim", (1.62, 0, 0)); g.parent = r; rod("arm", (.75, 0, 0), (1.55, 0, 0), .11, "steel", r); ball("jnt", (1.55, 0, 0), .17, "copper", r); lathe("dish", [(.02, .05), (.05, .44), (.12, .45), (.13, .02)], "expl", g, n=32); [box(f"sl{q}{w}", (.145, -.30 + q * .15, -.32 + w * .16), (.02, .09, .035), m("dark"), g, bevel=0) for q in range(5) for w in range(5) if (q - 2) ** 2 + (w - 2) ** 2 < 6.5]; g.rotation_euler = (0, 0, R(-th)); upd()
    [rod(f"pn{q}", (x, -.80 - .02 * q, -.5), (x, -.80 - .02 * q, .5), .012, "dark", r, verts=4) for q, x in enumerate((-.4, -1.5, -2.6))]; ball("cano", (-3.3, 0, .72), 1.0, "glass", r, (1.5, .5, .55), seg=28); torus("cf", (-2.4, 0, .75), .42, .035, "dark", r, (0, R(90), 0)); rod("pit", (3.5, 0, 0), (4.1, 0, 0), .022, "dark", r); d = Vector((math.cos(R(th)), -math.sin(R(th)), 0)); c = Vector((1.75, 0, 0)); return dict(cam=((3.4, -9.4, 2.1), (1.05, 0, .0), 43), a=dict(dish=c, dir=c + d * 1.6, tip=Vector((3.5, 0, 0)), body=Vector((-1.5, -.8, .2))), lights={"F": [(Vector((2.2, -1.8, 1.4)), 90, .3)]})
def s_back(): _hall(); drop("bn", "bt", "bx", "cr", "hk"); return dict(cam=((3.0, -9.2, 3.1), (.72, 3, 2.2), 34), a=dict(c=Vector((0, 0, 0))), lights=FL)
CW = ((4.6, -10.4, 1.05), (-.75, -2.0, 1.28), 47)
def s_wing(): _hall(); drop("bn", "bt", "bx", "cr", "hk"); k = jet(gear=True, arm=False, Z=2.2); [box(f"py{q}", (-.7 - .35 * q, -1.75 - .85 * q, 1.98), (1.1, .07, .32), m("rock"), bevel=0) for q in (0, 1)]; bomb((-.55, -1.75, 1.62), .95); box("lk", (-1.05, -2.6, 1.80), (.5, .10, .10), m("dark"), bevel=0); return dict(cam=CW, a=dict(pyl=Vector((-1.05, -2.6, 1.72))), lights=FL)
def s_jd(): bomb((-1.05, -2.6, 1.60), .95); return dict(cam=CW, a=dict(c=Vector((-1.05, -2.6, 1.60))))
def s_cart(): r = empty("ct", (0, 0, 0)); box("cb", (-1.05, -2.6, .42), (2.0, .7, .12), m("expl"), bevel=.02); [box(f"cs{q}", (-1.55 + q, -2.6, .60), (.12, .56, .26), m("dark"), bevel=.02) for q in range(2)]; [cyl(f"cw{q}", (-1.75 + (q % 2) * 1.4, -2.98 + (q // 2) * .76, .2), .2, .12, m("dark"), "Y", verts=16) for q in range(4)]; rod("ch", (-.05, -2.6, .42), (.75, -2.9, .95), .03, "steel"); [rod(f"cx{q}", (-1.5 + q * .9, -2.6, .5), (-.6 - q * .9, -2.6, .8), .04, "steel") for q in range(2)]; return dict(cam=CW, a=dict(c=Vector((-1.05, -2.6, .8))))
SHOTS = {"rwy": s_rwy, "taxi": s_taxi, "hg": s_hg, "wing": s_wing, "jd": s_jd, "cart": s_cart, "back": s_back, "fly0": lambda: s_fly(-10), "fly1": lambda: s_fly(-4), "fly2": lambda: s_fly(2), "fly3": lambda: s_fly(8), "fly4": lambda: s_fly(14), "t50": lambda: s_fly(4, True, 22), "f50": lambda: s_fly(4, False, 22), **{f"up{i}": (lambda q=i: s_up(q)) for i in range(5)}, **{f"nose{i:02d}": (lambda q=i: s_nose(q)) for i in range(12)}}
if __name__ == "__main__": main(SHOTS, 40)
