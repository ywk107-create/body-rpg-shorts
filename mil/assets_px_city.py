"""밤 도시·밤 마을 3D 부품과 샷(MD128 EMP의 섬마을, MD120·MD113의 큰 도시가 돌려씀). 실제 장소·시설이 아닌 가상의 거리.
불 켜진 층은 render(lights=…)가 <샷><층>_lit로 따로 뽑아, 편에서 L.firelight로 켰다 껐다 한다.
사용: MIL_GPU=OPTIX <bpy python> mil/assets_px_city.py <샷,…> <출력폴더>"""
from assets_px_lib import *

def quads(name, qs, c, par=None):
    v = [p for q in qs for p in q]; return mesh(name, v, [(i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 3) for i in range(len(qs))], m(c), par) if qs else None
def bldg(i, x, y, w, d, h, seed, c="conc", lit=.45, fl=3.2, ww=1.5, sides=("f", "r", "l"), roof=True):
    """창문 줄이 있는 건물: 앞면은 -Y. lit=불 켜진 창 비율"""
    rn = random.Random(seed); box(f"b{i}", (x, y, h / 2), (w, d, h), m(c), bevel=0); on, off = [], []; n = max(1, int(h / fl)); e = .06
    for side in sides:
        L_ = w if side == "f" else d; k = max(1, int(L_ / (ww * 1.7))); row_on = rn.random()
        for f in range(n):
            z = f * fl + fl * .35; z1 = z + fl * .48
            for q in range(k):
                u = -L_ / 2 + L_ * (q + .5) / k; a, b = u - ww / 2, u + ww / 2
                Q_ = [(x + a, y - d / 2 - e, z), (x + b, y - d / 2 - e, z), (x + b, y - d / 2 - e, z1), (x + a, y - d / 2 - e, z1)] if side == "f" else [((x + (w / 2 + e) * (1 if side == "r" else -1)), y + p, zz) for p, zz in ((a, z), (b, z), (b, z1), (a, z1))]
                (on if rn.random() < lit * (.6 + .8 * row_on) else off).append(Q_)
    quads(f"wo{i}", on, "lamp"); quads(f"wf{i}", off, "burnt")
    for f in range(0, n + 1, 1 if fl > 3 else 2): box(f"ld{i}_{f}", (x, y, f * fl + .06), (w + .24, d + .24, .16), m("rock" if c == "conc" else "conc"), bevel=0)
    if roof:
        box(f"rp{i}", (x, y, h + .3), (w + .2, d + .2, .6), m("rock"), bevel=0); box(f"rh{i}", (x + w * rn.uniform(-.2, .2), y, h + 1.5), (w * .35, d * .4, 2.6), m(c), bevel=0)
        for q in range(3): box(f"ac{i}{q}", (x - w * .35 + q * w * .22, y - d * .3, h + 1.0), (w * .12, d * .12, .9), m("steel"), bevel=0)
        rod(f"an{i}", (x + w * .3, y, h), (x + w * .3, y, h + 5 + rn.random() * 5), .09, "dark")
def lamp_post(i, x, y, side=1, h=5.2, c="dark"):
    """가로등(길 쪽으로 팔). → 등 위치"""
    rod(f"lp{i}", (x, y, 0), (x, y, h), .085, c, r2=.055); rod(f"la{i}", (x, y, h), (x + side * 1.1, y, h + .35), .045, c); cyl(f"lb{i}", (x, y, .3), .16, .6, m(c), verts=8); cyl(f"lh{i}", (x + side * 1.2, y, h + .34), .34, .16, m("steel"), verts=12, r2=.12); ball(f"lg{i}", (x + side * 1.2, y, h + .18), .19, "lamp", seg=10); return Vector((x + side * 1.2, y, h + .05))
def utility(i, x, y, h=7.6):
    """나무 전봇대. → 전선 자리 4개"""
    rod(f"up{i}", (x, y, 0), (x, y, h), .13, "soil" if False else "bag", r2=.10); ps = []
    for z, w in ((h - .35, 1.5), (h - 1.2, 1.15)):
        box(f"ub{i}{z}", (x, y, z), (w * 2, .12, .14), m("bag"), bevel=0)
        for s in (-1, 1): cyl(f"in{i}{z}{s}", (x + s * w * .9, y, z + .18), .06, .22, m("white"), verts=8); ps.append((x + s * w * .9, y, z + .3))
    cyl(f"tr{i}", (x + .32, y, h - 2.4), .26, .8, m("steel"), verts=12); return ps
def wires(i, a, b, sag=.5):
    for k, (p, q) in enumerate(zip(a, b)): p, q = Vector(p), Vector(q); tube(f"wi{i}{k}", [tuple(p.lerp(q, u / 8) - Vector((0, 0, sag * 4 * (u / 8) * (1 - u / 8)))) for u in range(9)], .022, "burnt")
def palm(i, x, y, h, seed):
    rn = random.Random(seed); b = Vector((rn.uniform(-.8, .8), rn.uniform(-.4, .4), 0)); pt = [Vector((x, y, 0)) + b * (u / 6) ** 2 + Vector((0, 0, h * u / 6)) for u in range(7)]
    for u in range(6): rod(f"pt{i}{u}", pt[u], pt[u + 1], .17 - u * .014, "bag", r2=.15 - u * .014, verts=8)
    t = pt[-1]
    for k in range(11):
        a = k * .571 + rn.uniform(-.2, .2); L_ = h * .34 * rn.uniform(.85, 1.15); d = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-d.y, d.x, 0)); v = []
        for u in range(6): q = u / 5; c = t + d * L_ * q + Vector((0, 0, L_ * (.42 * q - .85 * q * q))); ww = L_ * .13 * math.sin(math.pi * min(1, q + .12)) ** .6; v += [tuple(c + s * ww - Vector((0, 0, ww * .6))), tuple(c), tuple(c - s * ww - Vector((0, 0, ww * .6)))]
        mesh(f"fr{i}{k}", v, [f for u in range(5) for f in ((u * 3, u * 3 + 1, u * 3 + 4, u * 3 + 3), (u * 3 + 1, u * 3 + 2, u * 3 + 5, u * 3 + 4))], m("grass" if k % 3 else "brick"))
def cottage(i, x, y, seed, s=1.0, face=1, lit=True):
    """섬마을 나무집: 판자벽·현관·박공지붕. face=1이면 +X(길) 쪽이 앞"""
    rn = random.Random(seed); r = empty(f"co{i}", (0, 0, 0)); c = ("white", "conc", "teal", "bag")[seed % 4]; w, d, h = 5.2, 6.4, 2.8
    box(f"cw{i}", (0, 0, h / 2 + .4), (w, d, h), m(c), r, bevel=0); box(f"cb{i}", (0, 0, .2), (w + .1, d + .1, .4), m("rock"), r, bevel=0)
    for k in range(7): box(f"cl{i}{k}", (w / 2 + .02, 0, .7 + k * .4), (.05, d + .04, .05), m("dark"), r, bevel=0); box(f"cm{i}{k}", (0, -d / 2 - .02, .7 + k * .4), (w + .04, .05, .05), m("dark"), r, bevel=0)
    for q in (-1, 1): prism(f"ro{i}{q}", [(q * (w / 2 + .7), -d / 2 - .5, h + .15), (q * (w / 2 + .7), d / 2 + .5, h + .15), (0, d / 2 + .5, h + 1.9), (0, -d / 2 - .5, h + 1.9)], (0, 0, .16), ("red", "steel", "secb")[seed % 3], r)
    prism(f"ga{i}", [(-w / 2, -d / 2, h + .3), (w / 2, -d / 2, h + .3), (0, -d / 2, h + 1.8)], (0, .1, 0), c, r)
    for q, yy in enumerate((-1.9, 1.7)): box(f"wf{i}{q}", (w / 2 + .03, yy, 1.95), (.10, 1.5, 1.3), m("white"), r, bevel=0); box(f"wi{i}{q}", (w / 2 + .07, yy, 1.95), (.08, 1.25, 1.05), m("lamp" if lit and rn.random() < .8 else "burnt"), r, bevel=0); box(f"wx{i}{q}", (w / 2 + .12, yy, 1.95), (.04, .07, 1.05), m("dark"), r, bevel=0)
    box(f"dw{i}", (w / 2 + .05, -.1, 1.4), (.08, 1.0, 2.0), m("dark"), r, bevel=0); box(f"st{i}", (w / 2 + .5, -.1, .2), (.9, 1.4, .36), m("rock"), r, bevel=0)
    box(f"wg{i}", (-.4, -d / 2 - .05, 1.95), (1.4, .08, 1.0), m("lamp" if lit else "burnt"), r, bevel=0); box(f"wh{i}", (-.4, -d / 2 - .1, 1.95), (.07, .06, 1.0), m("dark"), r, bevel=0)
    r.location = (x, y, 0); r.scale = (s,) * 3; r.rotation_euler[2] = 0 if face > 0 else math.pi; upd(); return r
def car(i, x, y, rot, c="teal"):
    """1960년대풍 둥근 승용차(개략)"""
    r = empty(f"ca{i}", (0, 0, 0)); blob(f"cb{i}", [((-1.3 + k * .65, s * .42, .62), .42, (1, 1, .72)) for k in range(5) for s in (-1, 1)], c, r, vox=.05); blob(f"ct{i}", [((-.55 + k * .45, s * .30, 1.12), .40, (1, 1, .85)) for k in range(3) for s in (-1, 1)], c, r, vox=.05)
    for s in (-1, 1):
        box(f"cg{i}{s}", (-.1, s * .665, 1.14), (1.35, .06, .32), m("burnt"), r, bevel=0); box(f"cr{i}{s}", (.02, s * .76, .72), (3.1, .05, .05), m("sec"), r, bevel=0)
        for xx in (-1.0, 1.05): cyl(f"wh{i}{s}{xx}", (xx, s * .74, .34), .34, .2, m("burnt"), "Y", r, verts=16); cyl(f"wc{i}{s}{xx}", (xx, s * .85, .34), .17, .04, m("sec"), "Y", r, verts=12)
        cyl(f"hl{i}{s}", (1.72, s * .5, .68), .12, .06, m("white"), "X", r, verts=10); cyl(f"tl{i}{s}", (-1.74, s * .5, .68), .10, .06, m("red"), "X", r, verts=10)
    box(f"ws{i}", (.78, 0, 1.14), (.06, 1.0, .34), m("burnt"), r, rot=(0, R(-24), 0), bevel=0); box(f"wr{i}", (-.98, 0, 1.12), (.06, 1.0, .32), m("burnt"), r, rot=(0, R(24), 0), bevel=0); box(f"bf{i}", (1.80, 0, .45), (.1, 1.5, .12), m("sec"), r); box(f"bb{i}", (-1.80, 0, .45), (.1, 1.5, .12), m("sec"), r)
    r.location = (x, y, 0); r.rotation_euler[2] = rot; upd()

# ---------------- MD128 섬마을 ----------------
def strip(name, xs, y0, y1, z, c):
    return prism(name, [(xs[0], y0, z - .3), (xs[1], y0, z - .3), (xs[1], y1, z - .3), (xs[0], y1, z - .3)], (0, 0, .3), c)
def s_street(cam=((-.6, -10.5, 2.55), (1.1, 12, 3.7), 25)):
    """바닷가 길: 왼쪽 집, 오른쪽 모래사장과 바다(수평선). 가로등 묶음 A~F(앞→뒤)"""
    strip("road", (-3.6, 3.4), -14, 160, 0, "steel"); strip("walkl", (-5.0, -3.6), -14, 160, .14, "conc"); strip("walkr", (3.4, 4.6), -14, 160, .14, "conc"); strip("lawn", (-60, -5.0), -14, 160, .06, "grass"); strip("sand", (4.6, 13), -14, 160, .02, "bag"); strip("sand2", (13, 17), -14, 160, -.25, "bag")
    for k in range(18): box(f"dl{k}", (-.1, -8 + k * 6, .015), (.16, 2.6, .02), m("white"), bevel=0)
    for k in range(16): box(f"cv{k}", (4.62, -12 + k * 5, .3), (.18, 3.4, .5), m("rock"), bevel=.04)
    for i, y in enumerate((1, 10.5, 20, 31, 43, 58, 76)): cottage(i, -10.6 - (i % 2) * .7, y, i + 1)
    G_ = {}; a = {}; ps = []
    for i, y in enumerate((-2.5, 6.5, 16, 27, 41, 60)):
        p1 = lamp_post(f"r{i}", 4.0, y, -1); p2 = lamp_post(f"l{i}", -4.3, y + 4.2, 1); g = "ABCDEF"[i]; G_[g] = [(p1 - Vector((0, 0, .35)), 1500, .12), (p2 - Vector((0, 0, .35)), 1500, .12)]; a[f"r{i}"] = p1; a[f"l{i}"] = p2
    for i, y in enumerate((-6, 11, 28, 45, 62, 80)): ps.append(utility(i, -6.0, y))
    for i in range(5): wires(i, ps[i], ps[i + 1])
    for k in range(4): a[f"w{k}a"] = Vector(ps[0][k]); a[f"w{k}b"] = Vector(ps[1][k]); a[f"w{k}c"] = Vector(ps[2][k]); a[f"w{k}d"] = Vector(ps[4][k])
    for i, (x, y, h) in enumerate(((7.5, 4, 7.5), (9, 15, 8.5), (7.8, 25, 7), (10, 38, 8), (8.6, 54, 8), (-7.6, 37, 8), (-15, 14, 9))): palm(i, x, y, h, i + 3)
    car(0, 1.75, 4.6, R(90)); car(1, -2.3, 22, R(-90), "red"); a["hz"] = Vector((0, 9000, cam[0][2])); a["sea"] = Vector((9000, 9000, cam[0][2]))
    for i in range(10): SC.grass(-5.5 - (i % 3) * .5, -8 + i * 1.5, .4, i, 7)
    return dict(cam=cam, a=a, lights=G_, amb=.10, sun=2.2)
def s_pole(): k = s_street(((-1.4, .5, 1.6), (-5.0, 12.5, 6.0), 22)); k["lights"] = {"F": sum(k["lights"].values(), [])}; return k
def s_town():
    """언덕에서 내려다본 섬마을: 길마다 가로등(점)"""
    rn = random.Random(9); base = strip("land", (-70, 70), -30, 95, 0, "grass"); a = {}; Ls = []; n = 0
    cot = []; pal = []
    for q in range(8):
        with Proto() as z: cottage(f"z{q}", 0, 0, q, .95, 1)
        cot.append(z)
    for q in range(3):
        with Proto() as z: palm(f"z{q}", 0, 0, 7.5, q)
        pal.append(z)
    with Proto() as lp: lamp_post("z", 0, 0, 0, 4.6)
    strip("beach", (-70, 70), 95, 101, -.1, "bag")
    for j, y in enumerate((-12, 4, 20, 36, 52, 68, 84)):
        strip(f"rd{j}", (-70, 70), y - 2.4, y + 2.4, .05, "steel")
        for i in range(13):
            x = -58 + i * 9.6 + (j % 2) * 4.5; p = Vector((x, y - 3, 4.65)); lp.at((x, y - 3, 0)); a[f"p{n}"] = p; n += 1; Ls.append((p - Vector((0, 0, .5)), 1300, .15))
            if (i + j) % 5 != 2: rn.choice(cot).at((x + 4.4, y + 7.6, 0), 0 if rn.random() < .5 else math.pi)
            elif rn.random() < .8: rn.choice(pal).at((x + 4, y + 7, 0), rn.uniform(0, 6))
    for i, x in enumerate((-28, 2, 31)): strip(f"rv{i}", (x - 2.2, x + 2.2), -30, 95, .055, "steel")
    a["hz"] = Vector((0, 9000, 26)); a["shore"] = Vector((0, 101, 0)); return dict(cam=((-4, -44, 26), (2, 30, 3), 27), a=a, lights={"F": Ls}, amb=.10, sun=2.0)

RE = 63.7
def fb(x, y, seed): return sum(SC.noise2(x * 2 ** i, y * 2 ** i, seed + i) / 2 ** (i + 1) for i in range(5))
def s_earth():
    """지구 가장자리: 구름과 바다(높낮이로 구름이 도드라짐). 폭발 자리 등불층 F"""
    n = 520; th = np.linspace(-.9, .9, n); ph = np.linspace(-.05, .72, n); T_, P_ = np.meshgrid(th, ph, indexing="ij"); u, v = T_ * 13 + 40, P_ * 26 + 40; cl = fb(u + fb(u, v, 3) * 2.4, v + fb(v, u, 8) * 1.6, 5); up_ = np.clip((cl - .50) * 9, 0, 1) * .16; r = RE + up_
    X, Y, Z = r * np.sin(T_) * np.cos(P_), r * np.sin(P_), r * np.cos(T_) * np.cos(P_) - RE; i = np.arange(n * n).reshape(n, n); f = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    o = mesh("earth", np.stack([X, Y, Z], -1).reshape(-1, 3).tolist(), f.tolist(), m("navy")); o.data.materials.append(m("snow")); mi = (cl[:-1, :-1] > .515).reshape(-1).astype(int); o.data.polygons.foreach_set("material_index", mi.tolist()); o.data.polygons.foreach_set("use_smooth", [True] * len(mi)); o.data.update()
    P0 = lambda t, h, x=0: Vector((x, (RE + h) * math.sin(t), (RE + h) * math.cos(t) - RE)); B = P0(.33, 7.4)
    return dict(cam=((0, 0, 9), (0, 20, 9 - 20 * math.tan(R(14))), 24), a=dict(burst=B, sub=P0(.33, 0), hawaii=P0(.30, 0, 9.5), g0=P0(.33, 1.2), l=P0(.33, 0, -12), r=P0(.33, 0, 12), near=P0(.12, 0)), lights={"F": [(B, 14000, .4)]}, amb=.05, sun=1.6)
def s_rkt():
    """로켓(개략, 표식 없음)"""
    r = empty("r", (0, 0, 0)); lathe("b0", [(-4, .62), (-1, .62)], "white", r); lathe("b1", [(-1, .625), (-.7, .625)], "burnt", r); lathe("b2", [(-.7, .62), (2.2, .60)], "white", r); lathe("b3", [(2.2, .60), (2.4, .60)], "burnt", r); lathe("b4", [(2.4, .60), (3.6, .36), (4.4, .05)], "steel", r); lathe("nz", [(-4, .3), (-4.6, .48)], "burnt", r)
    for k in range(4): a = R(45 + 90 * k); f = box(f"f{k}", (-3.6, math.cos(a) * .8, math.sin(a) * .8), (.9, .08, .6), m("steel"), r, rot=(a - R(90), 0, 0), bevel=0)
    for k in range(3): box(f"p{k}", (-3 + k * 1.5, -.6, .1), (.7, .06, .22), m("dark"), r, bevel=0)
    r.rotation_euler = (0, R(-90), 0); upd(); return dict(cam=((3, -30, -4), (0, 0, 0), 28), a=dict(noz=Vector((0, 0, -4.7)), nose=Vector((0, 0, 4.4))))
def s_rkts(): k = s_rkt(); k["cam"] = ((3, -30, -4), (0, 0, 0), 12); return k
def s_mol(i):
    """공기 분자(원자 2개)"""
    r = empty("mo", (0, 0, 0)); [ball(f"a{s}", (s * .52, 0, 0), .78, "teal", r) for s in (-1, 1)]; torus("rg", (0, 0, 0), .56, .05, "sec", r, (0, R(90), 0)); r.rotation_euler = (R(20 * i), R(30 * i + 15), R(24 * i)); upd(); return dict(cam=((0, -20, 2), (0, 0, 0), 18), a=dict(c=Vector((0, 0, 0))))
def s_scope():
    import assets_px_fast as F; F.use(globals())
    """옛 오실로스코프: 둥근 화면·손잡이·통풍구, 나무 책상"""
    box("desk", (0, .4, -1.75), (9, 4.4, .3), m("bag"), bevel=.05)
    for k in range(4): box(f"dk{k}", (0, -1.1 + k * .85, -1.59), (9, .03, .02), m("dark"), bevel=0)
    box("body", (0, 1.0, 0), (3.5, 3.0, 3.1), m("teal"), bevel=.14); box("face", (0, -.52, 0), (3.2, .08, 2.8), m("conc"), bevel=.05); cyl("bez", (0, -.62, .42), 1.02, .22, m("dark"), "Y", verts=40); cyl("scr", (0, -.70, .42), .90, .12, m("burnt"), "Y", verts=40)
    for i in range(5): x = -1.2 + i * .6; cyl(f"kn{i}", (x, -.68, -1.02), .17, .24, m("dark"), "Y", verts=16); cyl(f"kc{i}", (x, -.82, -1.02), .09, .05, m("sec"), "Y", verts=12); box(f"km{i}", (x + .05, -.85, -.96), (.03, .03, .12), m("white"), bevel=0)
    for i, c in enumerate(("red", "lamp", "white")): cyl(f"pl{i}", (1.32, -.60, 1.02 - i * .32), .07, .1, m(c), "Y", verts=10); cyl(f"pk{i}", (-1.34, -.60, 1.02 - i * .32), .07, .1, m("sec"), "Y", verts=10)
    for i in range(7): box(f"vt{i}", (1.77, .1 + i * .28, .2), (.04, .12, 1.6), m("burnt"), bevel=0)
    tube("hd", [(-.9, .9, 1.55), (-.8, .9, 1.95), (.8, .9, 1.95), (.9, .9, 1.55)], .08, "sec"); tube("cable", [(-1.0, -.7, -1.02), (-1.3, -1.1, -1.3), (-2.0, -1.3, -1.56), (-3.4, -1.0, -1.56), (-4.4, -.2, -1.56)], .05, "burnt")
    box("bk", (2.9, -.2, -1.42), (1.3, 1.0, .22), m("red"), rot=(0, 0, R(14)), bevel=.02); box("bk2", (2.85, -.15, -1.22), (1.2, .95, .18), m("navy"), rot=(0, 0, R(-6)), bevel=.02); cyl("mug", (-2.6, -.4, -1.32), .26, .55, m("white"), verts=18); torus("mh", (-2.9, -.4, -1.3), .16, .04, "white", rot=(R(90), 0, 0))
    # 관측실: 뒤 벽과 계기 선반 둘, 갓등 하나, 책상 서랍·공책·헤드폰·의자 등받이
    box("ww", (0, 5.0, 0), (22, .2, 18), m("navy"), bevel=0); [box(f"wp{q}", (-9 + q * 1.8, 4.88, 0), (.07, .06, 18), m("dark"), bevel=0) for q in range(11)]; [rod(f"cd{q}", (-11, 4.7, 3.0 + q * .24), (11, 4.7, 3.0 + q * .24), .07, ("steel", "copper")[q]) for q in range(2)]; rn = random.Random(4)
    for s, x in ((0, -3.55), (1, 3.75)):
        box(f"rk{s}", (x, 3.7, .4), (3.0, 1.6, 5.2), m("dark"), bevel=.04)
        for u in range(4):
            z = -1.45 + u * 1.24; box(f"un{s}{u}", (x, 2.86, z), (2.75, .12, 1.12), m(("conc", "teal", "steel", "brick")[(u + s) % 4]), bevel=.03); [cyl(f"us{s}{u}{q}", (x + (q % 2 * 2 - 1) * 1.28, 2.78, z + (q // 2 * 2 - 1) * .46), .05, .05, m("dark"), "Y", verts=8) for q in range(4)]
            if (u + s) % 3 == 0: [(cyl(f"dl{s}{u}{q}", (x - .85 + q * .85, 2.76, z + .12), .34, .10, m("dark"), "Y", verts=24), cyl(f"df{s}{u}{q}", (x - .85 + q * .85, 2.70, z + .12), .28, .05, m("white"), "Y", verts=24), rod(f"dn{s}{u}{q}", (x - .85 + q * .85, 2.66, z + .02), (x - .98 + q * .85 + .12 * q, 2.66, z + .32), .02, "red", verts=5)) for q in range(3)]
            elif (u + s) % 3 == 1: [(cyl(f"rl{s}{u}{q}", (x - .66 + q * 1.32, 2.72, z), .48, .10, m("burnt"), "Y", verts=28), cyl(f"rh{s}{u}{q}", (x - .66 + q * 1.32, 2.66, z), .20, .06, m("white"), "Y", verts=18)) for q in range(2)]; rod(f"tp{s}{u}", (x - .66, 2.66, z - .47), (x + .66, 2.66, z - .47), .02, "burnt", verts=5)
            else: [box(f"sw{s}{u}{q}", (x - 1.05 + (q % 8) * .3, 2.76, z + .24 - (q // 8) * .42), (.12, .08, .20), m(rn.choice(("lamp", "red", "white", "dark", "lamp"))), bevel=0) for q in range(16)]
    o = lathe("lsh", [(0, .14), (.30, .26), (.80, .80), (.84, .80)], "red", None, n=26, caps=False); o.rotation_euler = (0, R(90), 0); o.location = (-2.35, .6, 3.05); ball("lbb", (-2.35, .6, 2.25), .24, "lamp"); rod("lwr", (-2.35, .6, 3.0), (-2.35, .6, 9), .035, "dark")
    box("dfr", (0, -1.72, -3.4), (9, .2, 3.0), m("brick"), bevel=0); [(box(f"dw{q}", (-3 + q * 2.0, -1.86, -2.75), (1.8, .10, 1.1), m("copper"), bevel=.04), box(f"dh{q}", (-3 + q * 2.0, -1.96, -2.7), (.5, .08, .10), m("steel"), bevel=.02)) for q in range(4)]
    prism("nb", [(-2.55, -1.55, -1.585), (-1.25, -1.45, -1.585), (-1.35, -.62, -1.585), (-2.6, -.75, -1.585)], (0, 0, .07), "white"); rod("pen", (-1.75, -1.25, -1.47), (-1.05, -1.0, -1.47), .035, "expl", verts=6); torus("hp", (1.75, -1.15, -1.50), .34, .06, "dark"); [cyl(f"he{s}", (1.75 + s * .34, -1.2, -1.46), .17, .16, m("dark"), verts=16) for s in (-1, 1)]
    rod("ch0", (-.2, -4.2, -2.55), (3.0, -4.2, -2.45), .16, "bag"); [rod(f"ch{q + 1}", (.1 + q * .65, -4.2, -2.6), (.15 + q * .62, -4.1, -6), .09, "bag") for q in range(5)]
    a = dict(c=Vector((0, -.77, .42)), r=Vector((.9, -.77, .42)), t=Vector((0, -.77, 1.32))); return dict(cam=((1.1, -10, 1.9), (.0, 0, .15), 34), a=a, lights={"F": [(Vector((0, -2.0, .5)), 90, .3)], "G": [(Vector((-2.35, .1, 1.9)), 420, .3), (Vector((-1.5, -3.5, 4)), 160, .6)]}, amb=.12, sun=1.6)
def s_phone():
    """다이얼 전화기와 창가 탁자"""
    box("tb", (0, .5, -.95), (9, 4.2, .28), m("bag"), bevel=.05); [box(f"tk{k}", (0, -1.2 + k * .8, -.80), (9, .03, .02), m("dark"), bevel=0) for k in range(5)]
    prism("ba", [(-1.25, -.85, -.8), (1.25, -.85, -.8), (1.05, -.35, .02), (-1.05, -.35, .02)], (0, 0, .01), "burnt"); mesh("bod", [(-1.3, -.95, -.8), (1.3, -.95, -.8), (1.3, .95, -.8), (-1.3, .95, -.8), (-.85, .05, .35), (.85, .05, .35), (.85, .8, .35), (-.85, .8, .35)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)], m("dark"))
    q = empty("dial", (0, 0, 0)); cyl("d0", (0, 0, 0), .66, .10, m("sec"), "Z", q, verts=36); cyl("d1", (0, 0, .07), .60, .06, m("dark"), "Z", q, verts=36); cyl("d2", (0, 0, .12), .24, .05, m("white"), "Z", q, verts=20)
    for k in range(10): a_ = R(-30 + k * 30); cyl(f"dh{k}", (math.cos(a_) * .43, math.sin(a_) * .43, .105), .085, .03, m("white"), "Z", q, verts=12)
    q.rotation_euler = (R(48), 0, 0); q.location = (0, -.52, -.20); upd()
    for s in (-1, 1): box(f"cr{s}", (s * .62, .42, .48), (.22, .5, .32), m("dark"), bevel=.05)
    blob("hs", [((-1.35 + k * .27, .42, .86 + .10 * math.sin(math.pi * k / 10)), .17, (1, 1, 1)) for k in range(11)] + [((s * 1.4, .42, .66), .30, (.9, 1.05, .75)) for s in (-1, 1)], "dark", vox=.035)
    tube("cord", [(1.5 + .10 * math.sin(k * 1.1) + k * .012, .3 + .10 * math.cos(k * 1.1) - k * .008, .5 - 1.28 * min(1, k / 40) + max(0, k - 40) * .001) for k in range(70)], .035, "burnt")
    box("nt", (-2.5, -.5, -.77), (1.2, .9, .08), m("white"), rot=(0, 0, R(12)), bevel=0); rod("pen", (-2.9, -.8, -.70), (-2.1, -.3, -.70), .04, "secb"); cyl("cnd", (2.6, .4, -.4), .16, .8, m("white"), verts=14); cyl("cdd", (2.6, .4, -.79), .42, .06, m("copper"), verts=20); rod("wk", (2.6, .4, 0), (2.6, .4, .10), .02, "burnt")
    a = dict(ph=Vector((0, -.9, .2)), wick=Vector((2.6, .4, .1)), ear=Vector((-1.4, .4, .7))); return dict(cam=((1.3, -9.5, 2.6), (.25, 0, -.05), 42), a=a, lights={"F": [(Vector((2.6, .2, .45)), 170, .1)]}, amb=.10, sun=1.6)
def s_bell(i):
    """벽에 달린 도난경보기: 종이 떨림(i=0·1)"""
    box("wall", (0, .6, 0), (12, .4, 14), m("rock"), bevel=0); bk = []
    for c in ("rock", "secb", "conc"):
        with Proto() as z: box("br", (0, 0, 0), (1.58, .10, .62), m(c), bevel=.02)
        bk.append(z)
    for z in range(16):
        for x in range(7): bk[(0, 1, 0, 2)[(x * 3 + z * 5) % 4]].at((-5 + x * 1.7 + (z % 2) * .8, .38, -5.6 + z * .74))
    box("bx", (0, .1, -1.35), (1.7, .7, 1.2), m("steel"), bevel=.06); box("bl", (0, -.28, -1.35), (1.2, .06, .7), m("red"), bevel=0); s = (-.06, .06)[i]; q = empty("q", (0, 0, 0)); ball("gong", (0, -.10, 0), 1.25, "sec", q, (1, .42, 1), seg=40); torus("rim", (0, -.02, 0), 1.24, .07, "steel", q, (R(90), 0, 0)); cyl("nut", (0, -.68, 0), .16, .14, m("copper"), "Y", q, verts=8); q.rotation_euler = (0, s, 0); q.location = (s * .8, 0, .25)
    rod("ham", (.9, -.35, -.9), (1.28 + s * 2, -.35, .1), .05, "dark"); ball("hh", (1.30 + s * 2, -.35, .12), .16, "copper"); tube("cb", [(-.7, .2, -1.9), (-.9, .2, -2.6), (-1.6, .2, -3.2), (-1.7, .2, -6)], .07, "burnt"); cyl("rl", (0, -.45, -2.35), .26, .4, m("red"), "Y", verts=16); upd()
    return dict(cam=((1.6, -10, -1.4), (0, 0, -.35), 40), a=dict(c=Vector((0, -.7, .25)), rl=Vector((0, -.7, -2.35))), lights={"F": [(Vector((0, -2.0, -2.2)), 420, .2)]}, amb=.10, sun=2.0)
SHOTS = {"street": s_street, "pole": s_pole, "town": s_town, "earth": s_earth, "rkt": s_rkt, "rkts": s_rkts, "scope": s_scope, "phone": s_phone, "bell0": lambda: s_bell(0), "bell1": lambda: s_bell(1), **{f"mol{i}": (lambda q=i: s_mol(q)) for i in range(6)}}
if __name__ == "__main__": main(SHOTS)
