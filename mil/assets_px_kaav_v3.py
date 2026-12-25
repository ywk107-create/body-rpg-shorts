"""MD115 KAAV 화풍 v3 장면: 기존 모형(assets_px_kaav.build_kv)에 v3 재질·잔부품을 입혀 상륙함 뒤 문·노을 바다·모래 해안·공장·단면에 놓는다. 물 자리는 청록(teal) 판 → 그림 쪽에서 물결로 바꿈.
공개 사진 수준 단순화, 실제 제원·내부 구조 아님. 사용: MIL_GPU=OPTIX <bpy python> mil/assets_px_kaav_v3.py <샷,…> out/px3_md115"""
from assets_px_lib import *
import assets_px_kaav as KV
import assets_px_people as PL
def by(c, *a, **k):
    r, g, b = c[:3]; return m("glass" if b > g * 1.3 and b > .1 else "brick" if g > b * 1.6 else "steel" if r > .3 else "dark")
KV.mat = by; HZ = Vector((0, 0, 0))
def kv(tr=0.0, clean=False):
    """tr=궤도 돌기 0~1"""
    k = KV.build_kv(); r = k["root"]; drop("trk", "rw", "spr")
    for s in (-1, 1):
        y = s * 1.42; w = .52; P = [(-3.05, .42), (-2.7, .08), (2.45, .08), (3.35, .50), (3.52, .85), (3.25, 1.16), (-3.0, 1.10), (-3.3, .80)]; S_ = [Vector((x, 0, z)) for x, z in P]; ln = [(S_[(i + 1) % 8] - S_[i]).length for i in range(8)]; T_ = sum(ln); n = 56; v0 = set(bpy.data.objects)
        with Proto() as pr: box("tl", (0, 0, 0), (T_ / n * .86, w, .10), m("dark"), bevel=.01); box("tg", (0, 0, -.06), (.05, w, .06), m("burnt"), bevel=0)
        for j in range(n):
            q = ((j + tr) / n) * T_; i = 0
            while q > ln[i]: q -= ln[i]; i += 1
            d = (S_[(i + 1) % 8] - S_[i]).normalized(); p = S_[i] + d * q; e = set(bpy.data.objects); pr.at((0, 0, 0)); M_ = Matrix.Translation((p.x, y, p.z)) @ Matrix.Rotation(-math.atan2(d.z, d.x), 4, "Y"); [(setattr(o, "matrix_world", M_ @ o.matrix_world)) for o in bpy.data.objects if o not in e]
        with Proto() as wh:
            lathe("rw", [(0, .33), (.10, .33), (.13, .20), (.15, .10)], "dark", None, n=18); o = bpy.context.scene.objects["rw"]; o.rotation_euler = (0, 0, R(90 * s)); cyl("rh", (0, s * .12, 0), .17, .07, m("steel"), "Y", verts=12); [cyl(f"rb{q}", (.11 * math.cos(q * 1.257), s * .165, .11 * math.sin(q * 1.257)), .022, .03, m("dark"), "Y", verts=6) for q in range(5)]
        for i in range(6): wh.at((-2.55 + i * .98, s * 1.58, .50))
        for o in bpy.data.objects:
            if o not in v0 and o.parent is None: mw = o.matrix_world.copy(); o.parent = r; o.matrix_world = mw
        cyl(f"sp{s}", (3.12, s * 1.62, .78), .36, .16, m("steel"), "Y", r, verts=12); [box(f"st{s}{q}", (3.12 + .38 * math.cos(q * .628), s * 1.62, .78 + .38 * math.sin(q * .628)), (.09, .14, .09), m("steel"), r, rot=(0, -q * .628, 0), bevel=0) for q in range(10)]
        for i in range(7): x = -3.2 + i * 1.0; [box(f"pl{s}{i}{z}", (x + .42, s * 1.625, z), (.84, .06, .62), m("brick"), r, bevel=.03) for z in (2.0, 2.62)]; [cyl(f"pb{s}{i}{q}", (x + .10 + (q % 2) * .64, s * 1.665, 1.80 + (q // 2) * .40), .025, .03, m("steel"), "Y", r, verts=6) for q in range(4)]
        rod(f"hr{s}", (-3.2, s * 1.66, 2.96), (2.6, s * 1.66, 2.96), .025, "steel", r); [box(f"cl{s}{q}", (-2.4 + q * 1.7, s * 1.68, 1.42), (.30, .10, .10), m("dark"), r, bevel=0) for q in range(4)]
    box("jr1", (-3.86, 0, 2.55), (.06, 2.5, .06), m("dark"), r, bevel=0); [box(f"rv{q}", (-3.84, -1.05 + q * .42, 1.75), (.04, .05, 1.5), m("brick"), r, bevel=0) for q in range(6)]; [box(f"lg{s}", (-3.86, s * 1.35, 2.72), (.06, .2, .12), m("red"), r, bevel=0) for s in (-1, 1)]; tube("tow", [(-2.6, .2, 3.0), (-1.2, .3, 3.05), (-.2, .05, 3.0), (.2, -.3, 3.0)], .035, "steel", r); rod("ant", (-1.5, 1.2, 2.96), (-1.7, 1.2, 5.6), .022, "dark", r); rod("ant2", (-2.6, -1.2, 2.96), (-2.9, -1.2, 5.0), .022, "dark", r); box("bg1", (-2.8, .7, 3.12), (.7, .5, .32), m("bag"), r, bevel=.10); box("bg2", (-2.0, -1.0, 3.10), (.6, .4, .28), m("bag"), r, bevel=.10); return k
def pose(k, loc, rot=(0, 0, 0)): k["root"].location = loc; k["root"].rotation_euler = rot; upd(); return k
def kp(k, *n): return {q: k[q].matrix_world.translation.copy() for q in n}
def water(z=0.0): box("water", (0, 0, z - 5), (4000, 4000, 10), m("teal"), bevel=0)
KS = ("tur", "bow", "top", "jet", "jet2", "rear", "side", "gnd")
SF = {"F": [(Vector((-8.2 - 2.4 * q, 0, 6.0)), 260, .3) for q in range(3)]}
CSH = ((9.5, -13.5, 3.0), (-.9, 0, 3.1), 31)
def ship():
    """상륙함 뒤쪽(개략): 회색 선미, 열린 큰 문과 물로 내린 경사판"""
    G = m("conc"); x0 = -6.4
    for s in (-1, 1): box(f"sd{s}", (x0 - 9, s * 4.6, 3.6), (18, 2.4, 8.6), G, bevel=.10); [box(f"sr{s}{q}", (x0 + .04, s * 4.6, 1.2 + q * 1.5), (.12, 2.3, .10), m("steel"), bevel=0) for q in range(5)]; [cyl(f"bl{s}{q}", (x0 + .10, s * 4.4, 1.9 + q * 2.3), .22, .12, m("dark"), "X", verts=12) for q in range(3)]; tube(f"ch{s}", [(x0 + .1, s * 3.4, 6.3), (x0 + 1.8, s * 3.0, 3.6), (x0 + 3.6, s * 2.9, .7)], .06, "steel"); rod(f"rw{s}x", (x0, s * 5.7, 8.7), (x0 - 14, s * 5.7, 8.7), .04, "steel")
    box("tp", (x0 - 9, 0, 7.4), (18, 7.2, 1.6), G, bevel=.05); box("dk", (x0 - 8, 0, 8.1), (20, 11.6, .3), m("dark"), bevel=.02); box("ty", (x0 + .06, 0, 7.4), (.08, 6.4, .22), m("expl"), bevel=0); box("in", (x0 - 12, 0, 3), (.3, 7.0, 7), m("dark"), bevel=0); box("fl", (x0 - 6, 0, .15), (12, 7, .5), m("dark"), bevel=0); [box(f"lp{q}", (x0 - 1.4 - q * 2.4, 0, 6.52), (.25, 3.4, .10), m("lamp"), bevel=0) for q in range(4)]
    for s in (-1, 1): [box(f"wl{s}{q}", (x0 - 1.0 - q * 2, s * 3.36, 3.4), (.14, .1, 5.6), m("steel"), bevel=0) for q in range(5)]
    prism("rmp", [(x0, -3.1, .45), (x0, 3.1, .45), (x0 + 4.6, 3.1, -.35), (x0 + 4.6, -3.1, -.35)], (0, 0, -.35), "steel"); [prism(f"rc{q}", [(x0 + .3 + q * .5, -2.9, .47 - .087 * q), (x0 + .3 + q * .5, 2.9, .47 - .087 * q), (x0 + .42 + q * .5, 2.9, .45 - .087 * q), (x0 + .42 + q * .5, -2.9, .45 - .087 * q)], (0, 0, .06), "dark") for q in range(8)]; box("sup", (x0 - 14, 0, 10.6), (7, 7, 5), G, bevel=.06); [box(f"sw{q}", (x0 - 10.46, -2.4 + q * 1.2, 11.6), (.06, .7, .6), m("glass"), bevel=0) for q in range(5)]; cyl("mst", (x0 - 13, 0, 15.5), .3, 6, m("steel"), verts=8); rod("ms2", (x0 - 13, -2, 16.5), (x0 - 13, 2, 16.5), .08, "steel")
def s_plunge(n=16):
    """경사판을 내려와 물에 처박힘: 앞으로 기울었다가 떠오른다"""
    k = kv(); ship(); water(-.15); return dict(cam=CSH, lights=SF, anim=[(f"plg{i:02d}", lambda i=i: plg(k, i / (n - 1))) for i in range(n)])
def plg(k, u):
    x = -7.8 + 8.6 * u ** .85; pt = np.interp(u, (0, .22, .5, .7, .86, 1), (0, 10, 16, 9, -5, -1)); z = np.interp(u, (0, .22, .5, .7, .86, 1), (.45, .35, -.75, -1.75, -1.15, -1.35)); pose(k, (x, 0, z), (0, R(pt), 0)); return dict(hz=Vector((-9000 * .61, 9000 * .79, 3.0)), c=Vector((x, 0, .2)), bow=Vector((x + 3.8, 0, 0)), top=Vector((x, 0, z + 3)))
def s_swim(n=12):
    """바다를 헤엄침(앞 3/4): 물결에 끄덕임"""
    k = kv(); water(); return dict(cam=((12.0, -10.0, 2.4), (.2, 0, 1.0), 33), anim=[(f"swim{i:02d}", lambda i=i: swm(k, i / n * 6.2832)) for i in range(n)])
def swm(k, a):
    pose(k, (0, 0, -1.62 + .10 * math.sin(a)), (R(1.6 * math.cos(a)), R(-3 + 2.4 * math.sin(a + 1)), 0)); return {**kp(k, *KS), "hz": Vector((-9000 * .77, 9000 * .64, 2.4)), "wb": Vector((3.6, 0, 0)), "ws": Vector((0, -1.7, 0)), "wr": Vector((-3.8, 0, 0))}
def s_rear(n=8):
    """뒤에서 본 모습: 물에 잠긴 분사구 2개"""
    k = kv(); water(); return dict(cam=((-13.0, -5.2, 2.7), (-1.4, 0, 1.25), 38), anim=[(f"rear{i}", lambda i=i: rer(k, i / n * 6.2832)) for i in range(n)])
def rer(k, a):
    pose(k, (0, 0, -.72 + .06 * math.sin(a)), (R(1.2 * math.cos(a)), R(-2 + 1.2 * math.sin(a + 1)), 0)); return {**kp(k, *KS), "hz": Vector((9000 * .92, 9000 * .41, 2.7)), "wl": Vector((-3.8, 0, 0))}
def soldier(p, c="soil"):
    """앉은 병력(개략): 방탄모·몸·무릎"""
    x, y, z = p; nv = c == "navy"; sz = .74; PL.person(f"so{p}", PL.pose(pel=(0, 0, .42), hip=(4, 0, 0), chest=(6, 0, 0), head=(2, 0, 7 * math.sin(x * 9 + y * 5)), fl=(.42, .12, .09), fr=(.42, -.12, .09), hl=(.34, .10, .62), hr=(.34, -.10, .62)), dict(hat="helm", hatc="helm", top="blue" if nv else "uni", bot="denim" if nv else "uni2", size=sz), ("vest",), PL.T3(x, y + .04, z - .24) @ PL.E(0, 0, -90), res=.013)
def s_seats():
    """옆면과 지붕을 걷어낸 그림: 앞 승무원 3 + 뒤 병력 21(7×3줄)"""
    kv(); drop("pl-1", "pb-1", "hr-1", "cl-1", "hull", "deck", "hatch", "vent", "tow", "bg", "ant", "tur", "g40", "g12"); box("fl", (-.4, .1, 1.12), (6.6, 2.9, .12), m("steel"), bevel=0); box("bk", (-.4, 1.56, 2.0), (6.6, .10, 1.7), m("brick"), bevel=0); box("fr", (2.9, .1, 1.9), (.12, 2.9, 1.5), m("brick"), bevel=0); [box(f"rb{q}", (-3.4 + q * .95, 1.48, 2.0), (.08, .08, 1.7), m("steel"), bevel=0) for q in range(7)]
    for r_, y in enumerate((-.85, .15, 1.1)): box(f"bn{r_}", (-1.75, y, 1.22 + .38 * r_), (3.7, .42, .10), m("copper"), bevel=.02); box(f"bs{r_}", (-1.75, y + .1, .98 + .38 * r_), (3.6, .06, .38 + .3 * r_), m("dark"), bevel=0); [soldier((-3.35 + q * .53, y, 1.25 + .38 * r_)) for q in range(7)]
    for q, (x, y, z) in enumerate(((2.15, .9, 1.55), (1.35, .3, 1.75), (2.05, -.8, 1.45))): box(f"cs{q}", (x, y, z - .06), (.5, .45, .10), m("dark"), bevel=.02); box(f"cb{q}", (x - .28, y, z + .3), (.08, .45, .7), m("dark"), bevel=.02); soldier((x, y, z), "navy"); box(f"cp{q}", (x + .62, y, z + .42), (.10, .5, .4), m("glass"), bevel=.02)
    return dict(cam=((3.2, -12.6, 5.2), (-.25, 0, 1.75), 41), a=dict(crew=Vector((1.9, -.8, 2.6)), men=Vector((-1.8, -.8, 2.3)), top=Vector((0, 0, 3))), lights={"F": [(Vector((-1.5, -1.0, 4.0)), 300, .5), (Vector((1.8, -1.2, 3.8)), 180, .4)]})
def impeller(u, c=(-1.02, .50, -.20), yaw=64, nb=5):
    """날개바퀴: 축을 카메라 쪽으로 틀어 프로펠러 얼굴이 보이게. 끝이 둥글고 비틀린 날개 nb장을 밝은 반·어두운 반으로. u=0~1이 날개 한 칸(이어서 반복)"""
    C = Vector(c); F = Vector((-math.cos(R(yaw)), -math.sin(R(yaw)), 0)); E1 = Vector((0, 0, 1)); E2 = F.cross(E1); at = lambda ax, r, a: tuple(C + F * ax + (E1 * math.cos(a) + E2 * math.sin(a)) * r)
    prof = [(-.16, .02), (-.16, .13), (.10, .14), (.17, .13), (.26, .095), (.33, .05), (.36, .008)]; ns = 20; v = [at(ax, r, 6.2832 * k / ns) for ax, r in prof for k in range(ns)]
    fc = lambda j0, j1: [(j * ns + k, j * ns + (k + 1) % ns, (j + 1) * ns + (k + 1) % ns, (j + 1) * ns + k) for j in range(j0, j1) for k in range(ns)]
    mesh("ihub", v, fc(0, 2), m("steel")); mesh("icone", v, fc(2, 6), m("white"))
    rs = [.10, .17, .24, .31, .38, .44, .48, .505]; wd = [.10, .17, .235, .275, .28, .235, .155, .05]
    for q in range(nb):
        a0 = (q + u) * 6.2832 / nb
        for h, mt in ((-1, "lamp"), (1, "expl")):
            v = []
            for r, w in zip(rs, wd):
                p = R(40 - 34 * r); sk = .55 * max(0, r - .2)                                          # 끝으로 갈수록 눕는 비틀림 + 뒤로 젖힌 끝
                for e in (0, .5, 1): b = h * e * w * .56; v.append(at(b * math.sin(p) + .035 * (1 - e), r, a0 + sk + b * math.cos(p) / max(r, .13)))
            o = mesh(f"ib{q}{h}", v, [(j * 3 + k, j * 3 + k + 1, j * 3 + k + 4, j * 3 + k + 3) for j in range(len(rs) - 1) for k in range(2)], m(mt)); w_ = o.modifiers.new("s", "SOLIDIFY"); w_.thickness = .022; w_.offset = 0
def s_cut(i, n=6):
    """워터젯 옆 단면(개념): 바닥 흡입구 → 휘어진 관 → 돌아가는 날개 → 뒤 분사구"""
    P = [(1.9, -1.55), (1.55, -1.15), (1.1, -.70), (.5, -.34), (-.2, -.20), (-1.2, -.20), (-2.0, -.20), (-2.6, -.20)]; Rr = [.72, .66, .60, .58, .58, .58, .48, .36]
    up, lo = [], []
    for j, (x, z) in enumerate(P): a = P[max(0, j - 1)]; b = P[min(7, j + 1)]; d = Vector((b[0] - a[0], 0, b[1] - a[1])).normalized(); nn = Vector((-d.z, 0, d.x)); up.append((x - nn.x * Rr[j], z - nn.z * Rr[j])); lo.append((x + nn.x * Rr[j], z + nn.z * Rr[j]))
    top = up if up[4][1] > lo[4][1] else lo; bot = lo if top is up else up
    def sheet_(nm, Q, off, c, y0=0.0, y1=1.5): v = []; f = []; n2 = 12
    prism("hu", [(x, 0, z) for x, z in top] + [(-2.6, 0, 1.75), (3.6, 0, 1.75), (3.6, 0, -1.35), (2.7, 0, -1.55)], (0, .16, 0), "sec"); prism("hd", [(x, 0, z) for x, z in bot] + [(-2.6, 0, -1.55)], (0, .16, 0), "sec")
    for nm, Q in (("a", top), ("b", bot)): [prism(f"du{nm}{j}", [(Q[j][0], -.03, Q[j][1]), (Q[j + 1][0], -.03, Q[j + 1][1]), (Q[j + 1][0], -.03, Q[j + 1][1] + (.10 if nm == "a" else -.10)), (Q[j][0], -.03, Q[j][1] + (.10 if nm == "a" else -.10))], (0, 1.3, 0), "steel") for j in range(7)]
    box("bk", (.4, 1.4, 0), (7, .1, 4), m("dark"), bevel=0); prism("sk", [(-2.6, -.05, 1.75), (3.6, -.05, 1.75), (3.6, -.05, 1.95), (-2.6, -.05, 1.95)], (0, 1.5, 0), "brick"); prism("tr", [(-2.75, -.05, 1.95), (-2.6, -.05, 1.95), (-2.6, -.05, .32), (-2.75, -.05, .32)], (0, 1.5, 0), "brick"); prism("tr2", [(-2.75, -.05, -.72), (-2.6, -.05, -.72), (-2.6, -.05, -1.65), (-2.75, -.05, -1.65)], (0, 1.5, 0), "brick"); prism("bt", [(-2.6, -.05, -1.55), (1.2, -.05, -1.55), (1.2, -.05, -1.72), (-2.6, -.05, -1.72)], (0, 1.5, 0), "brick"); prism("bt2", [(2.75, -.05, -1.50), (3.6, -.05, -1.30), (3.6, -.05, -1.47), (2.75, -.05, -1.68)], (0, 1.5, 0), "brick"); [rod(f"gr{q}", (1.35 + q * .28, .1, -1.66), (1.35 + q * .28, 1.2, -1.66), .035, "dark") for q in range(5)]
    rod("sh", (-.98, .55, -.20), (1.9, .55, -.20), .06, "steel"); box("gb", (2.35, .55, .10), (1.0, .7, .8), m("rock"), bevel=.06); [box(f"gf{q}", (2.0 + q * .22, .18, .10), (.08, .06, .76), m("dark"), bevel=0) for q in range(4)]; cyl("en", (2.4, .55, .85), .30, .8, m("copper"), "X", verts=16)
    impeller(i / n)
    for q in range(5): a = q * 1.2566 + .3; prism(f"sv{q}", [(-1.75, .55 + .1 * math.cos(a), -.2 + .1 * math.sin(a)), (-1.45, .55 + .1 * math.cos(a), -.2 + .1 * math.sin(a)), (-1.45, .55 + .48 * math.cos(a), -.2 + .48 * math.sin(a)), (-1.75, .55 + .44 * math.cos(a), -.2 + .44 * math.sin(a))], (0, .03, .03), "steel")
    [cyl(f"rv{q}", (-2.3 + q * .52, -.04, 1.85), .04, .05, m("steel"), "Y", verts=6) for q in range(11)]
    return dict(cam=((.2, -13.5, .9), (.25, 0, .02), 62), a={**{f"p{j}": Vector((x, 0, z)) for j, (x, z) in enumerate(P)}, "noz": Vector((-2.7, 0, -.2)), "inl": Vector((2.0, 0, -1.7)), "fan": Vector((-1.05, 0, .3)), "wt": Vector((0, 0, .95))})
def shore():
    """노을 해안: 모래 비탈이 물에서 올라온다(+X가 뭍)"""
    n = 240; xs = np.sign(np.linspace(-1, 1, n)) * np.abs(np.linspace(-1, 1, n)) ** 1.7 * 70; ys = -14 + np.linspace(0, 1, n) ** 1.8 * 150; X, Y = np.meshgrid(xs, ys, indexing="ij"); Z = np.clip((X + 1.2 + 1.2 * np.sin(Y * .22) + .5 * np.sin(Y * .7)) * .105, -2.5, 2.2) + (SC.noise2(X * .8 + 90, Y * .8 + 40, 3) - .5) * .20 + (SC.noise2(X * 3 + 90, Y * 3 + 40, 4) - .5) * .07 + np.clip(X - 22, 0, 60) * .10 * (.6 + SC.noise2(X * .15 + 90, Y * .15 + 40, 5)); i = np.arange(n * n).reshape(n, n); o = mesh("sand", np.stack([X, Y, Z], -1).reshape(-1, 3).tolist(), np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4).tolist(), m("bag")); o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); rn = random.Random(4); zz = lambda x, y: float(Z[np.abs(xs - x).argmin(), np.abs(ys - y).argmin()])
    for k in range(16): x, y = rn.uniform(-2, 12), rn.uniform(-8, -3.2); SC.rock(x, y, rn.uniform(.10, .32), k); bpy.context.scene.objects[-1].location.z += zz(x, y)
    for k in range(18): x, y = rn.uniform(5, 16), rn.uniform(3, 16); SC.grass(x, y, .6, k, 9); bpy.context.scene.objects[-1].location.z += zz(x, y)
    water(-.02); return zz
CB = ((13.0, -13.5, 2.8), (.6, 0, 1.5), 31)
def s_climb(n=16):
    """물에서 모래로 올라섬(해안까지 한 장으로)"""
    k = kv(); shore(); return dict(cam=CB, anim=[(f"clm{i:02d}", lambda i=i: clm(k, i / (n - 1))) for i in range(n)])
def clm(k, u):
    x = -6.5 + 8.6 * u; z = np.interp(x, (-6.5, -3.5, -1, 2.1), (-1.45, -.80, -.14, .24)); pose(k, (x, 0, z), (0, R(np.interp(x, (-6.5, -4, -2, 2.1), (-2, -7, -6.5, -6))), 0)); return dict(hz=Vector((-9000 * .68, 9000 * .74, 2.8)), c=Vector((x, 0, .1)), rear=Vector((x - 3.6, -1.4, .1)), bow=Vector((x + 3.4, -1.5, .3)), top=Vector((x, 0, z + 3)))
def s_road(): SC.terrain(flat=9, seed=8); rn = random.Random(2); [SC.grass(rn.uniform(-12, 10), rn.uniform(2.6, 9), .5, k, 9) for k in range(24)]; [SC.rock(rn.uniform(-9, 8), rn.uniform(-6, 6), rn.uniform(.1, .3), k) for k in range(12)]; return dict(cam=((6.8, -15.5, 2.3), (.2, 0, 1.75), 38), a=dict(hz=Vector((-9000 * .39, 9000 * .92, 2.3))))
def s_run(i, n=4): k = kv(i / n); return dict(cam=((6.8, -15.5, 2.3), (.2, 0, 1.75), 38), a={**kp(k, *KS), "tr": Vector((-3.2, -1.6, .1))})
def hall():
    box("fl", (0, 4, -.1), (30, 40, .2), m("conc"), bevel=0); [box(f"fj{q}", (0, -6 + q * 3, .01), (30, .05, .02), m("dark"), bevel=0) for q in range(8)]; [box(f"yl{s}", (s * 3.9, 4, .012), (.16, 30, .02), m("expl"), bevel=0) for s in (-1, 1)]; box("bw", (0, 20, 6), (30, .3, 12), m("dark"), bevel=0); [box(f"bc{q}", (-13 + q * 3.2, 19.7, 6), (.4, .3, 12), m("steel"), bevel=0) for q in range(9)]
    for q in range(3): y = 1 + q * 7; [box(f"cl{q}{s}", (s * 8.4, y, 5), (.6, .6, 10), m("steel"), bevel=.02) for s in (-1, 1)]; box(f"tb{q}", (0, y, 9.4), (17.4, .5, .7), m("burnt"), bevel=.02); [rod(f"tx{q}{j}", (-8 + j * 2, y, 9.7), (-7 + j * 2, y, 10.9), .07, "burnt") for j in range(8)]; [box(f"lm{q}{s}", (s * 3.4, y - 1.4, 8.7), (1.7, .5, .18), m("lamp"), bevel=0) for s in (-1, 1)]
    box("cr", (0, 3.4, 8.2), (17, .7, .7), m("expl"), bevel=.03); rod("hk", (1.2, 3.4, 7.8), (1.2, 3.4, 5.0), .04, "dark"); box("hk2", (1.2, 3.4, 4.8), (.4, .3, .5), m("expl"), bevel=.03)
    for s in (-1, 1): box(f"bn{s}", (s * 6.2, -.8, .5), (2.0, 1.1, 1.0), m("brick"), bevel=.03); box(f"bt{s}", (s * 6.2, -.8, 1.04), (2.1, 1.2, .08), m("steel"), bevel=0); [cyl(f"bx{s}{q}", (s * 6.2 - .6 + q * .4, -.8, 1.2), .10, .24, m(("red", "copper", "white")[q % 3]), verts=10) for q in range(4)]
FL = {"F": [(Vector((s * 3.4, y, 8.2)), 900, .5) for y in (-3.5, 2.5) for s in (-1, 1)] + [(Vector((0, -9, 6)), 700, 1.0)]}
def s_fac():
    """공장(개략): 줄지어 선 같은 장갑차 — 맨 앞은 완성, 뒤는 조립 중"""
    with Proto() as p: pose(kv(), (0, 0, 0), (0, 0, R(-62)))
    [p.at((-.4 * q, 7.2 * q, 0)) for q in range(3)]; hall()
    upd(); return dict(cam=((2.6, -13.5, 4.2), (0, 0, 2.6), 31), a=dict(c=Vector((0, 0, 2))), lights=FL)
def s_bay():
    """함정 안 차량 갑판(개략): 뼈대 벽·배관·등·쇠사슬·상자"""
    import assets_px_fast as F; B, C_, D_, T_ = F.box, F.cyl, F.rod, F.torus
    B("fl", (0, 4, -.1), (40, 40, .2), m("rock")); [B(f"fs{q}", (0, -7 + q * 2.2, .01), (40, .06, .03), m("dark"), bevel=0) for q in range(9)]; [C_(f"td{q}", (-9 + (q % 10) * 2, -4 + (q // 10) * 2.6, .02), .14, .05, m("dark")) for q in range(40)]; B("bw", (0, 9, 6), (40, .3, 14), m("navy"), bevel=0)
    [B(f"rb{q}", (-14 + q * 2.6, 8.6, 6), (.35, .7, 14), m("rock"), bevel=.03) for q in range(12)]; [B(f"st{q}", (0, 8.7, 1.6 + q * 2.4), (40, .4, .22), m("rock"), bevel=0) for q in range(4)]; [D_(f"pp{q}", (-20, 8.1, 5.6 + q * .5), (20, 8.1, 5.6 + q * .5), (.17, .11, .14)[q], ("copper", "steel", "red")[q]) for q in range(3)]
    [(B(f"lm{q}", (-6 + q * 4.2, 7.9, 7.6), (1.8, .4, .22), m("lamp"), bevel=0), B(f"lh{q}", (-6 + q * 4.2, 8.0, 7.8), (2.0, .6, .16), m("dark"), bevel=0)) for q in range(4)]; [T_(f"lr{q}", (-7.3 + q * 7.4, 8.2, 3.6), .55, .15, "white", rot=(R(90), 0, 0)) for q in range(3)]
    for q, (x, y, s, c) in enumerate(((-5.6, 5.6, 1.6, "brick"), (-3.9, 6.0, 1.2, "bag"), (5.2, 5.8, 1.7, "brick"), (3.5, 6.2, 1.1, "bag"), (-5.4, 5.6, .9, "bag"))): z = s / 2 + (1.6 if q == 4 else 0); B(f"cr{q}", (x, y, z), (s, s, s), m(c), bevel=.03); [B(f"cs{q}{w}", (x, y - s / 2 - .03, z + (w - .5) * s * .6), (s, .05, .10), m("dark"), bevel=0) for w in range(2)]
    for w, (x0, x1) in enumerate(((-6.5, -3.0), (6.5, 3.2))): [T_(f"ln{w}{q}", (x0 + (x1 - x0) * q / 13, -2.2 + .8 * q / 13, .1 + 1.0 * q / 13), .15, .045, "steel", rot=(R(90) * (q % 2), R(20), 0), scale=(1.4, .8, 1)) for q in range(14)]
    return dict(cam=((3.2, -12.6, 5.2), (-.25, 0, 1.75), 41), a=dict(c=Vector((0, 0, 2))), lights={"F": [(Vector((-6 + q * 4.2, 6.6, 7.2)), 700, .5) for q in range(4)] + [(Vector((0, -8, 7)), 500, 1.0)]})
def s_tarp():
    """덮개를 씌운 시제품(모양을 지어내지 않으려고 천으로 덮음)"""
    hall(); n = 110; xs = np.linspace(-4.9, 4.9, n); ys = np.linspace(-2.8, 2.8, n); X, Y = np.meshgrid(xs, ys, indexing="ij"); d = np.maximum(np.abs(X) - 3.9 + .5 * np.clip(X - 2, 0, 9) ** 1.2 * 0, np.abs(Y) - 1.75); tp = 2.9 - .45 * np.clip(X - 1.6, 0, 9) ** 1.1 + .75 * np.exp(-(((X - .6) / 1.0) ** 2 + ((Y) / .9) ** 2) ** 2) + (SC.noise2(X * 1.4 + 40, Y * 1.4 + 40, 3) - .5) * .12; an = np.arctan2(Y * 1.8, X); e = np.clip(d / .85, 0, 1); Z = tp * (1 - e ** .8) + .06; pl = np.sin(an * 26 + SC.noise2(X + 40, Y + 40, 8) * 5) * .10 * e * (1 - e * .3); X2, Y2 = X * (1 + pl * .5), Y * (1 + pl); i = np.arange(n * n).reshape(n, n); o = mesh("tarp", np.stack([X2, Y2, Z], -1).reshape(-1, 3).tolist(), np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4).tolist(), m("bag")); o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); [tube(f"rp{q}", [(x, -2.2, .7), (x, -1.80, 2.4), (x, -1.4, 3.02 if x < 1 else 2.75), (x, 1.4, 3.02 if x < 1 else 2.75)], .035, "dark") for q, x in enumerate((-2.4, -.9, 2.2))]
    r = empty("tq", (0, 0, 0)); [setattr(q, "parent", r) for q in bpy.data.objects if q.name.startswith(("tarp", "rp"))]; r.rotation_euler[2] = R(-58); upd(); [cyl(f"ps{q}", (-4.6 + q * 3.1, -4.6, .55), .05, 1.1, m("copper"), verts=8) for q in range(4)]; [tube(f"pr{q}", [(-4.6 + q * 3.1, -4.6, 1.0), (-3.05 + q * 3.1, -4.6, .78), (-1.5 + q * 3.1, -4.6, 1.0)], .035, "red") for q in range(3)]; return dict(cam=((2.6, -13.5, 4.2), (0, 0, 2.5), 32), a=dict(c=Vector((0, 0, 2))), lights=FL)
SHOTS = {"seats": s_seats, "road": s_road, "fac": s_fac, "tarp": s_tarp, "bay": s_bay, "plg": s_plunge, "swim": s_swim, "rear": s_rear, "clm": s_climb, **{f"cut{i}": (lambda q=i: s_cut(q)) for i in range(6)}, **{f"run{i}": (lambda q=i: s_run(q)) for i in range(4)}}
if __name__ == "__main__": main(SHOTS, 40)
