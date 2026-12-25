"""MD140 항공모함 캐터펄트·착함 갈고리 3D(모두 원리 설명용 개략, 함명·번호·부대 표식 없음). 전투기는 MD139 모형(assets_px_notch.fighter)에 바퀴·갈고리를 더한 것.
샷: z(캐터펄트로 굴러와 섬 42) a(대기→발진 48) b(갑판 아래 단면 54) c(옆에서 따라가는 활주 48) d(바퀴가 닿음 22) p(조종석 30) e(갈고리 확대 54) f(줄 네 개 48) g(V자로 늘어나 멈춤 48) h(줄을 놓치고 다시 뜸 54)
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_carrier.py 샷,샷 out/MD140/px3 [장번호]"""
from assets_px_notch import *
HZ = lambda cam: (lambda a, b: V((a.x + (b.x - a.x) * 9000, a.y + (b.y - a.y) * 9000, a.z)))(V(cam[0]), V(cam[1]))
DZ, GX = 2.42, 6.0                                      # 기체 기준점의 갑판 위 높이, 앞바퀴 x
class Grp:
    def __enter__(s): s.b = set(bpy.data.objects); return s
    def __exit__(s, *e): bpy.context.view_layer.update(); s.o = [(o, o.matrix_world.copy()) for o in bpy.data.objects if o not in s.b and o.parent is None]
    def set(s, M):
        for o, w in s.o: o.matrix_world = M @ w
    def show(s, on=True):
        for o, _ in s.o:
            for q in [o, *o.children_recursive]: q.hide_render = not on
ZK = [1.0]                                              # 칠·이음새를 띄우는 배율(멀리서 보는 샷은 키워 면이 겹쳐 얼룩지는 것을 막는다)
def quads(nm, Q_, z, c):
    """갑판에 칠한 면들 [(x0,x1,y0,y1)]을 한 물체로"""
    return mesh(nm, [p for x0, x1, y0, y1 in Q_ for z_ in (z * ZK[0],) for p in ((x0, y0, z_), (x1, y0, z_), (x1, y1, z_), (x0, y1, z_))], [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(len(Q_))], c)
def discs(nm, P_, r, z, c, n=10): return mesh(nm, [(x + r * math.cos(6.283 * j / n), y + r * math.sin(6.283 * j / n), z * ZK[0]) for x, y in P_ for j in range(n)], [tuple(range(i * n, i * n + n)) for i in range(len(P_))], c)

# ---------------- 전투기: 바퀴·갈고리 ----------------
class Jet:
    def __init__(s, gear=True):
        s.r = r = fighter("xgr", "steel", "xwh", False)
        for o in list(bpy.data.objects):
            if o.name.split("~")[0] in ("bm", "bn", "bf", "pt"): bpy.data.objects.remove(o, do_unlink=True)
        s.g = g = empty("gear", (0, 0, 0)); g.parent = r
        rod("gs", (6.05, 0, -.45), (GX, 0, -1.72), .13, "xwh", g); rod("gs", (GX, 0, -1.5), (GX, 0, -2.08), .085, "steel", g); rod("gd", (4.7, 0, -.5), (GX - .1, 0, -1.45), .06, "xwh", g); rod("ga", (GX - .06, -.36, -2.09), (GX - .06, .36, -2.09), .07, "steel", g)
        rod("lb", (GX + .1, 0, -1.72), (GX + .95, 0, -2.22), .075, "xor", g); [prof("gdr", [(6.7, -.52), (5.2, -.52), (5.3, -1.15), (6.5, -1.15)], y, .05, "xgr", g) for y in (-.42, .42)]; box("lt", (GX + .16, 0, -1.25), (.12, .34, .26), "lampo", g)
        for y in (-.24, .24): s.wheel(g, GX - .06, y, -2.09, .33, .17)
        for q in (-1, 1):
            rod("ms_", (-.9, q * 1.25, -.55), (-1.3, q * 1.86, -1.75), .16, "xwh", g); rod("ms_", (-1.3, q * 1.86, -1.6), (-1.35, q * 1.92, -1.97), .10, "steel", g); rod("md_", (.4, q * 1.3, -.6), (-1.2, q * 1.78, -1.5), .07, "xwh", g); rod("me_", (-1.2, q * 1.0, -.6), (-1.3, q * 1.8, -1.35), .06, "steel", g)
            prof("mdr", [(.1, -.60), (-1.9, -.60), (-1.7, -1.35), (-.1, -1.35)], q * 2.12, .06, "xgr", g); s.wheel(g, -1.35, q * 2.0, -1.96, .46, .30)
        s.h = h = empty("hook", (-7.2, 0, -.42)); h.parent = r; rod("hk", (0, 0, 0), (-2.25, 0, 0), .075, "gun", h, .06); [torus("hs", (x, 0, 0), .078, .02, "xwh", h, (0, R(90), 0)) for x in (-.7, -1.15, -1.6)]
        box("hf", (-2.30, 0, -.02), (.34, .26, .15), "steel", h, bevel=.03); box("hg", (-2.42, 0, .11), (.10, .24, .16), "steel", h, bevel=.02); ball("hp", (0, 0, 0), .15, "steel", h); s.hook(0)
        rod("sb", (-1.5, 0, 1.0), (-4.2, 0, .74), .04, "seam", r)
    def wheel(s, g, x, y, z, r_, w): cyl("wh", (x, y, z), r_, w, "rub", "Y", g, 22); cyl("wr", (x, y, z), r_ * .55, w + .03, "xwh", "Y", g, 14); cyl("wc", (x, y, z), r_ * .22, w + .06, "steel", "Y", g, 8)
    def hook(s, a): s.ha = a; s.h.rotation_euler = (0, -R(a), 0)
    def put(s, x, y=0, z=0, pi=0, ro=0, ya=0):
        M = T3(x, y, DZ + z) @ E(0, 0, ya) @ E(0, pi, 0) @ E(ro, 0, 0); s.r.matrix_world = M; W = lambda *v: M @ V(v); c, q = math.cos(R(s.ha)), math.sin(R(s.ha)); s.tip = W(-7.2 - 2.36 * c, 0, -.42 - 2.36 * q)
        return dict(nose=W(10.1, 0, 0), e0=W(-8.7, -1.22, 0), e1=W(-8.7, 1.22, 0), c=W(0, 0, 0), ng=W(GX, 0, -2.4), ml=W(-1.35, 2, -2.4), mr=W(-1.35, -2, -2.4), hook=s.tip, hp=W(-7.2, 0, -.42), can=W(4.7, 0, 1.0))
DOWN = 52.5                                              # 갈고리를 내린 각도(끝이 갑판에 닿음)

# ---------------- 갑판 ----------------
def deck(x0=-150, x1=95, y0=-30, y1=18, mode="cat", seed=3, tx=(-14, 95), dots=(-20, 40, -14, 16)):
    """거친 숯색 갑판 + 이음새·고정 고리·선·바퀴 자국. mode cat=캐터펄트 홈, land=착함 길"""
    rn = random.Random(seed); link("dk", [(x, y, z) for z in (-.9, 0) for x, y in ((x0, y0), (x1 - 6, y0), (x1, y0 + 7), (x1, y1 - 4), (x1 - 3, y1), (x0, y1))], [(0, 1, 2, 3, 4, 5)[::-1], (6, 7, 8, 9, 10, 11)] + [(i, (i + 1) % 6, (i + 1) % 6 + 6, i + 6) for i in range(6)], "asph")
    pl = [(x, y) for x in np.arange(x0 + 2, x1 - 10, 7.5) for y in np.arange(y0 + 1, y1 - 4, 4.0)]; quads("pt2", [(x + .1, x + 7.4, y + .1, y + 3.9) for x, y in pl if rn.random() < .22 and abs(y + 2) > 3.4], .006, "gun")
    quads("sm", [(x, x1 - 8, y - .035, y + .035) for x in (x0 + 2,) for y in np.arange(y0 + 1, y1, 4.0)] + [(x - .035, x + .035, y0 + 1, y1 - 1) for x in np.arange(x0 + 2, x1 - 8, 7.5)], .010, "seam")
    a, b, c, d = dots; P_ = [(x, y) for x in np.arange(a, b, 2.5) for y in np.arange(c, d, 2.0) if abs(y) > 1.6]; discs("td", P_, .17, .014, "seam"); quads("tc", [(x - .13, x + .13, y - .03, y + .03) for x, y in P_] + [(x - .03, x + .03, y - .13, y + .13) for x, y in P_], .020, "steel")
    quads("sk", [(q := rn.uniform(x0, x1 - 30), q + rn.uniform(5, 24), (w := rn.choice((-2, 2, 0)) + rn.gauss(0, .55)), w + rn.uniform(.07, .26)) for _ in range(150)], .024, "gun")
    def stain(nm, k, c, z, lo, hi, el):                                                          # 거친 도장이 벗겨지고 기름이 밴 얼룩(결)
        vs, fs = [], []
        for _ in range(k):
            x, y, a, e = rn.uniform(max(x0, a_ - 14), min(x1 - 9, b_ + 30)), rn.uniform(y0 + 1, y1 - 1), rn.uniform(lo, hi), rn.uniform(1, el); n = 9; i0 = len(vs)
            vs += [(x + a * e * (w := rn.uniform(.45, 1.1)) * math.cos(6.283 * j / n), y + a * w * math.sin(6.283 * j / n), z * ZK[0]) for j in range(n)]; fs.append(tuple(range(i0, i0 + n)))
        mesh(nm, vs, fs, c)
    a_, b_ = dots[:2]; stain("st0", 520, "seam", .012, .05, .42, 5); stain("st1", 380, "gun", .016, .04, .20, 7); stain("st2", 420, "steel", .018, .02, .06, 6)
    link("eg", [(x, y, z) for z in (0, .22) for x, y in ((x0, y1 - .25), (x1 - 3, y1 - .25), (x1 - 3, y1), (x0, y1))], [(4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6)], "steel")
    if mode == "cat":
        quads("cr", [(tx[0], tx[1], s * .42 - .17, s * .42 + .17) for s in (-1, 1)], .030, "steel"); quads("cp", [(tx[0], tx[1], -1.0, 1.0)], .026, "seam"); quads("cs", [(tx[0], tx[1], -.075, .075)], .040, "rub")
        quads("cb", [(x, x + .05, -1.0, 1.0) for x in np.arange(tx[0], tx[1], 2.4)], .034, "rub"); discs("cd", [(x + 1.2 + e, s * .82) for x in np.arange(max(tx[0], -14), 60, 2.4) for s in (-1, 1) for e in (-.8, 0, .8)], .055, .036, "steel", 6)
        quads("wl", [(tx[0], tx[1], s * 5.4 - .10, s * 5.4 + .10) for s in (-1, 1)] + [(-13.2, -13.0, -5.4, 5.4)], .030, "wall"); quads("yl", [(x, x + 1.5, s * 1.32 - .09, s * 1.32 + .09) for x in np.arange(tx[0], tx[1], 3.0) for s in (-1, 1)], .032, "mustard")
    else:
        quads("wl", [(x0, x1 - 4, s * 11 - .2, s * 11 + .2) for s in (-1, 1)], .030, "wall"); quads("yl", [(x, x + 5, -.18, .18) for x in np.arange(x0, x1 - 6, 9.0)], .028, "mustard")
        quads("fl", [(x, x + 1.6, -15.2, -14.8) for x in np.arange(x0, x1 - 4, 3.2)], .030, "red"); quads("fw", [(x + 1.6, x + 3.2, -15.2, -14.8) for x in np.arange(x0, x1 - 4, 3.2)], .030, "wall")
def jbd(x=-12.4, up=True):
    """배기 막는 판: 앞은 매끈한 판 6장, 뒤는 흰 뼈대·굵은 팔. 반환: 세우는 함수(각도)"""
    h = empty("jbd", (x, 0, .02))
    for i in range(6):
        y = (i - 2.5) * 1.86; box("jp", (-2.1, y, .08), (4.2, 1.80, .10), "steel", h, bevel=.02); [box("jl", (-.7 - 1.0 * k, y, .14), (.05, 1.7, .02), "seam", h, bevel=0) for k in range(4)]; [box("jq", (-4.05, y - .72 + .48 * k, .145), (.26, .24, .03), "xor" if k % 2 else "xwh", h, bevel=0) for k in range(4)]
        [box("jr", (-2.1, y + d, -.05), (4.1, .10, .16), "xwh", h, bevel=0) for d in (-.6, .6)]; [box("jr", (x_, y, -.05), (.10, 1.6, .14), "xwh", h, bevel=0) for x_ in (-.8, -2.0, -3.2)]
    arms = []
    for i in range(6): y = (i - 2.5) * 1.86; arms.append((unit("ja", .13, "xwh"), y))
    def st(a):
        h.rotation_euler = (0, R(a), 0); c, s_ = math.cos(R(a)), math.sin(R(a))
        for o, y in arms: stretch(o, V((x - 2.7 * c, y, 2.7 * s_)), V((x - 2.7 * c - 1.5, y, -.2)))
    st(52 if up else 0); return st
def stretch(o, a, b):
    """(0,0,0)→(0,0,1) 막대를 a→b로"""
    d = b - a; o.matrix_world = Matrix.Translation(a) @ (d.to_track_quat("Z", "Y").to_matrix() @ Matrix.Diagonal((1, 1, max(d.length, 1e-4)))).to_4x4() 
def unit(nm, r, c, verts=8):
    n = verts; return mesh(nm, [(r * math.cos(6.283 * i / n), r * math.sin(6.283 * i / n), z) for z in (0, 1) for i in range(n)], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))], c)
def island(x=-62, y=-22):
    """함교: 층층이 쌓인 상자 + 창 띠 + 마스트·안테나(개략, 번호 없음)"""
    B = lambda n, a, b, z0, z1, w, c="xgr", yy=0: box(n, ((a + b) / 2 + x, y + yy, (z0 + z1) / 2), (b - a, w, z1 - z0), c, bevel=.12)
    B("i0", -14, 14, 0, 6.5, 8); B("i1", -11, 12, 6.5, 10.5, 9.5); B("i2", -8, 13, 10.5, 14, 10.5); B("i3", -4, 11, 14, 17, 9); B("ig", -8.2, 13.2, 11.6, 13.0, 10.7, "glass"); B("ig", -4.2, 11.2, 15.0, 16.2, 9.2, "glass")
    [B("im", -8.3 + k * 1.8, -8.0 + k * 1.8, 11.5, 13.1, 10.9, "xgr") for k in range(13)]; [B("in_", -4.3 + k * 1.72, -4.0 + k * 1.72, 14.9, 16.3, 9.4, "xgr") for k in range(10)]; [B("ir", a, b, z, z + .22, w, "xwh") for a, b, z, w in ((-14.5, 14.5, 6.4, 9), (-11.5, 13.6, 10.4, 11.4), (-8.6, 13.6, 14, 11.2), (-4.6, 11.6, 17, 9.8))]
    [B("id", -12 + k * 4.6, -11 + k * 4.6, .3, 2.4, 8.1, "seam") for k in range(6)]; [B("iv", -9 + 3.4 * k, -7.6 + 3.4 * k, 7.6, 9.2, 9.7, "steel") for k in range(6)]
    rod("mm", (x + 1, y, 17), (x + 1, y, 33), .55, "xgr", None, .28); [rod("my", (x + 1, y - w, z), (x + 1, y + w, z), .16, "steel") for z, w in ((22, 4), (26, 5.2), (30, 2.8))]; [rod("mv", (x + 1, y + w, z), (x + 1, y + w, z + 2.4), .09, "xwh") for z, w in ((22, 4), (22, -4), (26, 5.2), (26, -5.2), (26, 2.6))]
    box("mr", (x - 1, y, 24), (.5, 6.5, 2.6), "steel", bevel=.05); box("mr", (x + 7, y, 19.2), (.6, 5, 4), "seam", bevel=.05); ball("mb", (x + 5, y + 2.5, 18.6), 1.3, "xwh"); ball("mb", (x - 3, y - 2, 18.4), 1.0, "xwh"); [rod("la", (x + 12, y + k, 0), (x + 12, y + k, 5), .05, "wall") for k in ()]
def crew(nm, at, yaw, col, **k):
    p = dict(hr=(.42, -.30, 1.30), er=(-.2, -1, -.5)); p.update(k); return person(nm, pose(**p), dict(top=col, bot="denim", boot="boot", hat="helm", hatc=col, hand="glove", cargo=False), ("goggle", "vest"), M=T3(*at) @ E(0, 0, yaw))
def edge(x0, x1, y=18, z1=-19):
    """갑판 옆: 통로·난간 그물·뱃전 판"""
    link("hu", [(x, yy, z) for x, yy, z in ((x0, y - 3, -.9), (x1 - 8, y - 3, -.9), (x1 - 22, y - 7, z1), (x0, y - 5, z1))], [(0, 1, 2, 3)], "xgr"); link("hb", [(x1 - 8, y - 3, -.9), (x1 - 8, -20, -.9), (x1 - 22, -16, z1), (x1 - 22, y - 7, z1)], [(0, 1, 2, 3)], "xgr")
    box("cw", ((x0 + x1 - 12) / 2, y + .9, -1.9), (x1 - 12 - x0, 2.0, .18), "steel", bevel=0); n = int((x1 - 12 - x0) / 2.5)
    [rod("cr_", (x0 + 2.5 * i, y + 1.85, -1.9), (x0 + 2.5 * i, y + 1.85, -.75), .05, "xwh", None, None, 6) for i in range(n)]; [rod("ch_", (x0, y + 1.85, z), (x1 - 12, y + 1.85, z), .045, "xwh") for z in (-.78, -1.3)]; [prof("cb_", [(x0 + 5 * i, -2), (x0 + 5 * i + .3, -2), (x0 + 5 * i + .3, -4.6), (x0 + 5 * i, -4.6)], y - 1.2, 3.6, "seam", None) for i in range(n // 2)]
    quads_ = [(x0 + 12 * i, x0 + 12 * i + 11.8, -.9 - 4.4 * k) for i in range(int((x1 - 24 - x0) / 12)) for k in range(4)]
    for i, (a, b, z) in enumerate(quads_): f = lambda zz: y - 3 - 2 * (-.9 - zz) / 18.1 + .06; mesh("hp", [(a, f(z), z), (b, f(z), z), (b, f(z - 4.3), z - 4.3), (a, f(z - 4.3), z - 4.3)], [(0, 1, 2, 3)], "xgr" if (i * 7) % 5 else "steel")
    [box("ho", (x0 + 9 + 17 * i, y - 3.4, -7.5), (3.2, .5, 2.6), "rub", bevel=0) for i in range(int((x1 - 30 - x0) / 17))]; [box("li", (x0 + 9 + 17 * i, y - 3.0, -5.8), (.5, .4, .4), "lampo", bevel=0) for i in range(int((x1 - 30 - x0) / 17))]
def shuttle():
    with Grp() as g: box("sh", (0, 0, .13), (1.1, .30, .24), "xor", bevel=.05); box("sn", (.1, 0, .30), (.35, .22, .18), "steel", bevel=.03)
    return g

# ---------------- 1·9) 갑판 끝에서 발진 ----------------
CA = ((21.5, 17.5, 3.9), (.9, 0, 3.9), 30)
ST = {f"s{k}": V((-6 + 3.2 * k, 0, .1)) for k in range(12)}
def cat_set():
    deck(dots=(-14, 92, -12, 18)); island(-49, -24); crew("n1", (14.0, 13.6, 0), 212, "teal", hl=(.30, .42, 1.42), hr=(.12, -.30, .85), el=(-.2, 1, -.4)); crew("y1", (6.5, -8.6, 0), 92, "mustard", hr=(.45, -.45, 1.35)); crew("g1", (-6.5, -8.2, 0), 60, "teal", hr=(.10, -.30, .85)); crew("r1", (1.0, -10.5, 0), 80, "red", hl=(.3, .2, 1.0), hr=(.3, -.2, 1.0)); return Jet(), jbd(), shuttle()
def s_a():
    j, jb, sh = cat_set()
    def an(i):
        """0.6초 만에 튀어 나가고(첫 1초 안의 가장 센 움직임) 카메라가 몸을 틀어 뒤쫓아 갑판 끝까지 본다"""
        q = max(0, i - 7) / 12; x = 24 * q * q if q < 1.9 else 86.6 + 80 * (q - 1.9); up = max(0, x - 88); z = .0016 * up ** 2; b = .035 * math.sin(i * 2.1) * (i < 9); sh.set(T3(min(x, 82) + GX + 1.0, 0, 0)); off = ease((x - 78) / 40)
        a = j.put(x, 0, z - .05 + b * .6, (.9 + b * 6) if i < 9 else -1.0 - 9 * off); w = ease(x / 16); p = (21.5, 17.5, 3.9); far_ = ease((x - 26) / 50); c = (p, (x * .985 + .9 * (1 - w) - 3 * w * (1 - far_), 0, 3.9 - .5 * w + z), 30 - 6 * math.exp(-((x - 20) / 13) ** 2) + 74 * far_)
        fw = (V(c[1]) - V(p)).normalized(); d0 = lambda X: (V((X, 0, .1)) - V(p)).dot(fw); tr = x - 2; tb = tr - 1
        while tb > max(-8, x - 30) and d0(tb - 1) > 9: tb -= 1
        return dict(cam=(V(c[0]), V(c[1]), c[2]), a=dict(**a, hz=HZ(c), t0=V((tr, 0, .1)), t1=V((tb, 0, .1)), t0h=V((tr, 0, 1.3)), t1h=V((tb, 0, 1.9))))
    return dict(cam=CA, n=48, anim=an, a=dict(**ST))
def s_z():
    j, jb, sh = cat_set()
    def an(i):
        u = min(1, i / 24); x = -10.5 * (1 - u) ** 2; w = ease((i - 22) / 15); jb(52 * w); sh.set(T3(GX + 1.0, 0, 0)); return dict(a=j.put(x, 0, -.05 * ease((i - 30) / 8), .9 * ease((i - 30) / 8) + .5 * math.exp(-((i - 24) / 3) ** 2)))
    return dict(cam=CA, n=42, anim=an, a=dict(hz=HZ(CA), **ST))

# ---------------- 2) 갑판 아래 단면 ----------------
def s_b(n=54):
    W_ = 13; box("d0", (0, -5.1, -.42), (2 * W_, 10, .84), "asph", bevel=0); box("d1", (0, -.06, -.42), (2 * W_, .10, .80), "sec", bevel=0); quads("cr", [(-W_, W_, -1.2, -.5)], .02, "steel"); quads("yl", [(x, x + 1.4, -2.0, -1.8) for x in range(-W_, W_, 3)], .02, "mustard"); quads("wl", [(-W_, W_, -6, -5.8)], .02, "wall"); discs("td", [(x, y) for x in range(-12, 13, 2) for y in (-3, -4.4)], .16, .02, "seam")
    [box("bm", (x, -.12, -.42), (.12, .14, .9), "steel", bevel=0) for x in range(-12, 13, 3)]
    # 갑판 아래 방: 벽·뼈대·관
    box("bw", (0, -4.6, -8), (2 * W_, .3, 15), "xgr", bevel=0); [box("bf", (x, -4.1, -6), (.28, .8, 15), "steel", bevel=.03) for x in np.arange(-12, 13, 2.6)]; box("bd", (0, -2.6, -4.35), (2 * W_, 4.6, .30), "sec", bevel=0); box("bk", (0, -2.6, -4.18), (2 * W_, 4.6, .05), "seam", bevel=0)
    [lathe("pp", [(-W_, .16), (W_, .16)], c, empty("pe", (0, -3.5, z)), 12) for z, c in ((-1.3, "copper"), (-3.75, "steel"), (-4.95, "copper"))]
    for x in (-9.2, -4.6, 0, 4.6, 9.2):
        e = empty("tk", (x, -1.7, -6.75)); lathe("tk", [(-2.0, .3), (-1.85, .95), (-1.5, 1.25), (1.5, 1.25), (1.85, .95), (2.0, .3)], "xgr", e, 26); [torus("tb", (q, 0, 0), 1.27, .06, "steel", e, (0, R(90), 0)) for q in (-1.3, 0, 1.3)]; cyl("tg", (.65, 1.15, .45), .26, .16, "xwh", "Y", e, 16); box("tn", (.65, 1.25, .5), (.04, .04, .2), "red", e, bevel=0); [box("tf", (q, 0, -1.4), (.3, 1.2, .5), "seam", e) for q in (-1, 1)]
    # 관(앞쪽 반을 잘라 속이 보임)
    zc, ri, ro = -2.35, .92, 1.14; t = empty("cy", (0, 0, zc)); lathe("co", [(-W_, ro), (W_, ro)], "steel", t, 20, 90, 270, False); lathe("ci", [(-W_, ri), (W_, ri)], "seam", t, 20, 90, 270, False)
    for s_ in (1, -1): box("cc", (0, .02, zc + s_ * (ri + ro) / 2), (2 * W_, .10, ro - ri), "secb", bevel=0)
    [torus("cf", (x, -.03, zc), ro + .05, .09, "xgr", None, (0, R(90), 0)) for x in ()]; [box("cg", (x, -.35, zc + s_ * (ro + .10)), (.34, .8, .22), "xgr", bevel=.03) for x in range(-12, 13, 3) for s_ in (1, -1)]
    # 피스톤 → 연결 쇠 → 갑판 위 고리
    with Grp() as g:
        p = empty("ps", (0, 0, zc)); lathe("p0", [(-.75, .5), (-.70, .86), (.35, .86), (.55, .60), (1.5, .16), (1.7, .05)], "copper", p, 28); [torus("p1", (x, 0, 0), .87, .045, "gun", p, (0, R(90), 0)) for x in (-.5, -.2, .1)]
        box("p2", (-.1, .02, zc / 2 + .35), (.55, .22, -zc - .35), "xor", bevel=.04); box("sh", (.15, .02, .20), (1.35, .42, .36), "xor", bevel=.07); box("sn", (.25, .02, .44), (.45, .34, .2), "steel", bevel=.04)
    j = Jet(); cam = lambda x: ((x, 27, 3.0), (x, 0, .35), 46)
    def an(i):
        u = i / (n - 1); x = -3.6 + 8.0 * (u ** 1.7); g.set(T3(x, 0, 0)); a = j.put(x - GX - 1.0, -.25, -.04, .8 - 1.6 * ease(u * 5) * (1 - .5 * u)); c = cam(-2.9 + 3.7 * ease(u))
        return dict(cam=(V(c[0]), V(c[1]), c[2]), a=dict(**a, hz=HZ(c), pis=V((x - .75, 0, zc)), pt=V((x - .75, 0, zc + ri)), pb=V((x - .75, 0, zc - ri)), st=V((-12, 0, zc + ri)), sb=V((-12, 0, zc - ri)), ring=V((x + .15, 0, .3)), pc=V((x, 0, zc)), dk=V((x + 3, 0, -.4))))
    return dict(cam=cam(-2.9), n=n, anim=an, a={})

# ---------------- 3) 옆에서 따라가는 활주 ----------------
def s_c(n=48):
    deck(-60, 88, dots=(-40, 80, 8, 17)); edge(-60, 88); j, sh = Jet(), shuttle(); [crew(f"c{k}", (x, 12.5, 0), -90, c, hr=(.3, -.35, 1.45), hl=(.3, .35, 1.45)) for k, (x, c) in enumerate(((16, "mustard"), (19, "teal"), (52, "red")))]
    def an(i):
        u = i / 12; x = 13.2 * u ** 1.75; up = max(0, x - 80); off = ease((x - 78) / 22); z = .008 * up ** 1.6; c = ((x - 1 + 6 * i / n, 42, 7.5 + z * .5), (x - .5, 0, 1.6 + z * .6), 36.5)
        sh.set(T3(min(x + GX + 1, 82), 0, 0)); a = j.put(x, 0, z, -7.5 * off + (1 - off) * .15 * math.sin(i * 2.3), 1.0 * math.sin(i / 9)); return dict(cam=(V(c[0]), V(c[1]), c[2]), a=dict(**a, hz=HZ(c), edge=V((82, 0, 0)), bow=V((88, 0, 0)), **{f"s{k}": V((max(-10, x - 6 - 3 * k), 0, .1)) for k in range(12)}))
    return dict(cam=((0, 42, 7.5), (0, 0, 1.6), 36.5), n=n, anim=an, a={})

# ---------------- 착함: 줄 ----------------
WX = (0, 11, 22, 33); WY = 13.0
class Wires:
    """가로줄 4개: 양 끝 둥근 쇠 덮개 + 띄우는 받침 + 두 토막 줄(걸리면 V자)"""
    def __init__(s, xs=WX, r=.075, c="gun"):
        s.xs, s.w = xs, []
        for x in xs:
            s.w.append((unit("wa", r, c), unit("wb", r, c)))
            for q in (-1, 1): cyl("sv", (x, q * (WY + .5), .10), .95, .20, "wall", "Z", None, 24); cyl("sw", (x, q * (WY + .5), .22), .55, .08, "steel", "Z", None, 18); quads("sl", [(x - .5, x + .5, q * WY - .45, q * WY + .45)], .03, "steel")
            [prof("sp", [(x - .55, .02), (x + .55, .02), (x + .3, .12), (x, .16), (x - .3, .12)], y, .10, "steel") for y in (-9, -6, -3, 3, 6, 9)]
        s.set()
    def set(s, k=None, p=None):
        for i, (a, b) in enumerate(s.w): m_ = V(p) if i == k else V((s.xs[i], 0, .20)); stretch(a, V((s.xs[i], WY, .20)), m_); stretch(b, V((s.xs[i], -WY, .20)), m_)
CD = ((-31, 15.5, 5.2), (-1.0, 0, 3.6), 36)
def s_d(n=22):
    deck(-120, 110, mode="land", dots=(-30, 40, -10, 14)); island(48, -24); Wires((-4, 16, 36, 56)); j = Jet(); j.hook(DOWN)
    def an(i):
        u = i / 12; x = -13 + 15 * u; c = ((x - 28 + 2 * u, 15.5, 5.2), (x - .6, 0, 3.7), 41); z = max(0, 1.75 - 2.9 * u) if u < .62 else -.10 * math.exp(-(u - .62) * 7) * math.cos((u - .62) * 16); a = j.put(x, 0, z, -5.5 + 4 * ease((u - .6) / .8), 1.5 * math.cos(u * 3)); return dict(cam=(V(c[0]), V(c[1]), c[2]), a=dict(**a, hz=HZ(c)))
    return dict(cam=CD, n=n, anim=an, a={})

# ---------------- 4) 조종석 ----------------
CP = ((3.05, 2.65, 2.0), (.10, .10, 1.40), 47)
def s_p(n=30):
    bx("fl", T3(.2, 0, .02), (1.6, .62, .03), "seam"); bx("se", T3(-.42, 0, .34), (.30, .30, .10), "web", .04); bx("sb", T3(-.70, 0, .92) @ E(0, -12, 0), (.09, .29, .60), "web", .04); bx("sh", T3(-.84, 0, 1.52) @ E(0, -12, 0), (.10, .20, .16), "gun", .04); [bx("sr", T3(-.80, s_ * .33, .90) @ E(0, -12, 0), (.05, .03, .74), "steel", .01) for s_ in (-1, 1)]; [bx("sy", T3(-.62, s_ * .20, 1.40) @ E(0, -12, 0), (.03, .05, .06), "mustard", .01) for s_ in (-1, 1)]
    bx("ip", T3(1.02, 0, .78) @ E(0, 14, 0), (.07, .52, .34), "gun", .03); bx("ic", T3(1.10, 0, 1.16), (.24, .50, .05), "seam", .03)
    for y in (-.33, 0, .33): bx("ms", T3(.945, y, .84) @ E(0, 14, 0), (.012, .13, .13), "screen", .01); [bx("mk", T3(.93, y - .12 + .06 * k, .67) @ E(0, 14, 0), (.012, .018, .014), "wall", 0) for k in range(5)]
    for s_ in (-1, 1): bx("co", T3(.12, s_ * .50, .58), (.82, .13, .10), "steel", .02); [bx("cb", T3(-.45 + .16 * k, s_ * .50 + e, .69), (.025, .022, .016), c, 0) for k, c in enumerate(("red", "wall", "wall", "mustard", "wall")) for e in (-.06, .05)]; bx("si", T3(.12, s_ * .69, .72), (1.45, .055, .16), "xgr", .03); bx("sk", T3(.12, s_ * .70, .10), (1.75, .05, .50), "xgr", .02); [bx("sj", T3(-1.2 + .62 * k, s_ * .752, .10), (.010, .006, .50), "seam", 0) for k in range(5)]; bx("sj", T3(.12, s_ * .752, .54), (1.7, .006, .010), "seam", 0); bx("sj", T3(.12, s_ * .752, .06), (1.7, .006, .010), "seam", 0); [bx("sb_", T3(-1.4 + .105 * k, s_ * .754, z_), (.012, .006, .012), "steel", 0) for k in range(29) for z_ in (.49, .11)]; bx("sp_", T3(.42, s_ * .752, .29), (.20, .010, .11), "steel", .02); bx("sq_", T3(-.55, s_ * .752, .30), (.13, .010, .035), "xor", .01); prod(f"sr{s_}", (-1.3, s_ * .69, .90), (1.55, s_ * .69, .90), .035, "steel"); [bx("sv", T3(-1.1 + .22 * k, s_ * .69, .905), (.016, .02, .04), "seam", 0) for k in range(12)]
    [mesh(f"hoop{x}", [(x + dx + .16 * (z - .9), (.70 + dr) * math.cos(t), .90 + (.98 + dr) * math.sin(t)) for dx in (-.045, .045) for dr in (0, .06) for t in np.linspace(0, math.pi, 25) for z in (.9,)], [(a * 25 + k, a * 25 + k + 1, b * 25 + k + 1, b * 25 + k) for a, b in ((0, 1), (1, 3), (3, 2), (2, 0)) for k in range(24)], "xgr") for x in (-1.05,)]
    [prod(f"hd{s_}", (1.24, s_ * .20, 1.20), (1.18, s_ * .16, 1.62), .022, "steel") for s_ in (-1, 1)]; prod("hdt", (1.18, -.16, 1.62), (1.18, .16, 1.62), .022, "steel"); prod("stk", (.42, 0, .1), (.46, 0, .66), .03, "gun"); bx("slt", T3(.26, .50, .69), (.32, .022, .012), "rub", 0)
    st = unit("tl", .026, "steel"); st["keep_"] = 1
    with Grp() as g: bx("tk", T3(0, 0, -.035), (.050, .10, .050), "xor", .02)
    for o, _ in g.o: o["keep_"] = 1
    import assets_px_doll as DL
    def build(p, i):
        u = ease((i - 6) / 9); x = -.02 + .52 * u + .006 * math.sin(i * 2.5); M = T3(-.38, 0, 0); h = V((x + .02, .47, .98)); sh = .008 * math.sin(i * 2.9)
        ps = DL.reach(pose(pel=(0, 0, .52), hip=(0, 0, 0), chest=(6 * u, 0, 0), head=(-6 + 4 * u, 0, 14 - 12 * u), fl=(.62, .13, .12), fr=(.62, -.13, .12), el=(-.6, 1, -.6), er=(-.3, -1, -.8), gl=(1, 0, .2), gr=(1, 0, .4)), M, hl=h, hr=V((.46, 0, .80)))
        q = person("s", ps, dict(top="uni", bot="uni", boot="boot", hat="helm", hatc="wall", hand="glove", anchor="pel", cargo=False), ("harness",), M=M @ T3(0, 0, sh)); g.set(Matrix.Translation(q["hl"])); stretch(st, V((.16, .50, .60)), q["hl"]); return dict(a=dict(hand=q["hl"], head=q["head"]))
    return loop(n, build, CP, pow=2.3, a=dict(hz=HZ(CP), l0=V((-.02, .5, .72)), l1=V((.50, .5, .72))))

# ---------------- 5) 갈고리 확대 ----------------
def s_e(n=54):
    deck(-60, 60, mode="land", dots=(-30, 40, -9, 11), seed=6); w = Wires((22,), .06); [crew(f"c{k}", (x, -13.5, 0), 90, c) for k, (x, c) in enumerate(((20, "teal"), (31, "mustard"), (38, "red")))]; j = Jet()
    def an(i):
        u = i / 12; x = 13.2 + 5.05 * u; hit = 22.0; j.hook(6 + (DOWN - 6 - .8 * abs(math.sin(i * 1.7)) * (i > 17)) * ease((i - 3) / 13)); xs = x if i <= 0 else x
        a = j.put(x, 0, 0, .1 * math.sin(i)); t = j.tip; on = t.x > hit; w.set(0 if on else None, (t.x + .10, 0, max(.16, t.z + .10)) if on else None); c = ((x - 15.2 - .3 * u, 5.6 - .3 * u, 1.55), (x - 7.6, 0, 1.75), 33)
        return dict(cam=(V(c[0]), V(c[1]), c[2]), a=dict(**a, hz=HZ(c), wire=V((max(hit, t.x if on else hit), 0, .2)), w1=V((22, 3, .2))))
    return dict(cam=((-15, 5.6, 1.5), (0, 0, 1.4), 33), n=n, anim=an, a={})

# ---------------- 6) 줄 네 개 ----------------
CF = ((-19, 0, 17.5), (9.8, 0, 0), 29)
def s_f(n=48):
    deck(-60, 120, mode="land", dots=(-14, 60, -14, 15)); X = (0, 5.6, 11.2, 16.8); w = Wires(X, .12, "steel"); j = Jet(); j.hook(DOWN)
    def an(i):
        u = i / 12; x = 4.2 + 4.0 * u if u < 2.7 else 15.0 + 4.0 * (1 - math.exp(-(u - 2.7) * 1.0)); a = j.put(x, 0, 0, .15 * math.sin(i * 1.9)); t = j.tip; k = 1 if t.x > X[1] else None; w.set(k, (t.x + .1, 0, .2) if k else None); return dict(a=dict(**a))
    return dict(cam=CF, n=n, anim=an, a=dict(hz=HZ(CF), **{f"w{k}": V((X[k], WY - 1, .2)) for k in range(4)}, **{f"m{k}": V((X[k], 0, .2)) for k in range(4)}))

# ---------------- 7) V자로 늘어나며 멈춤 ----------------
def s_g(n=48):
    ZK[0] = 4.0; deck(-60, 110, mode="land", dots=(0, 60, -10, 12)); island(-26, -27); w = Wires((0, 9, -9), .14, "steel"); j = Jet(); j.hook(DOWN - 1); crew("y", (47, -9.6, 0), 165, "mustard", hl=(.25, .5, 1.5), hr=(.25, -.5, 1.5)); crew("g", (38, -12, 0), 160, "teal"); ZK[0] = 1.0
    def an(i):
        u = min(1, i / 42); x = 14 + 26 * (1 - (1 - u) ** 2); a = j.put(x, 0, -.05 * math.sin(3.1 * u), 1.1 * (1 - u)); t = j.tip; w.set(0, (t.x + .1, 0, .28)); c = ((x + 19 - 1.5 * i / n, 7.5, 16.5), (x - 3.4, .5, 1.9), 22); return dict(cam=(V(c[0]), V(c[1]), c[2]), a=dict(**a, hz=HZ(c), wl=V((t.x - 9, WY * 9 / max(t.x, 9.1), .25))))
    return dict(cam=((40, 12, 8), (14, 0, 2), 30), n=n, anim=an, a={})

# ---------------- 8) 줄을 놓치고 다시 뜸 ----------------
def s_h(n=54):
    X = (0, 7, 14, 21); deck(-60, 62, mode="land", dots=(-14, 60, 4, 16)); edge(-60, 62); w = Wires(X, .10, "steel"); j = Jet(); j.hook(DOWN)
    def an(i):
        u = i / 12; x = 4 + 13.5 * u + 1.1 * u * u; up = max(0, x - 46); z = .10 * up ** 1.25; off = ease((x - 40) / 16); a = j.put(x, 0, z, -9 * off, 2.5 * off); t = j.tip; c = ((x - 27 - 1.2 * u, 24 - 1.0 * u, 7.0 + z * .5), (x - 1.6, 0, 3.0 + z * .7), 40); return dict(cam=(V(c[0]), V(c[1]), c[2]), a=dict(**a, hz=HZ(c), w3=V((21, 0, .2)), bow=V((62, 0, 0))))
    return dict(cam=((-20, 24, 7), (0, 0, 2), 32), n=n, anim=an, a={})
SHOTS = dict(z=s_z, a=s_a, b=s_b, c=s_c, d=s_d, p=s_p, e=s_e, f=s_f, g=s_g, h=s_h)
if __name__ == "__main__": main(SHOTS)
