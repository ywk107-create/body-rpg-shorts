"""MD149 무기 이름 유래 3D: 엽서가 쏟아지는 공모함, 검은 표범, 하늘 숲, 활, 독수리. 장비(K2·K9·천무·수리온)는 기존 부품을 v3 색으로 다시 칠해 쓴다(공개 사진 기준 개략, 표식 없음).
샷: a(공모함 문이 터지며 엽서가 와르르 60) b(어둠 속 두 눈 → 검은 표범 → K2 60) c(로켓 줄기가 숲이 됨 68) d(활시위 당겼다 놓기 26) m(화살이 빛이 되어 날아감 34) s(하늘을 겨누는 두 활 60)
    f(K9 발사에 산이 울림 60) g(금빛 엽서를 뒤집으려다 52) h(독수리 + 100 → 헬기 68) i(헬기 바람에 엽서가 공모함으로 60)
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_names.py 샷,샷 out/MD149/px3 [장번호]"""
from assets_px_gen import *
from assets_px_lib import Proto, prism
from assets_px_k9 import cone, smin, nets, paint
import assets_px_tank3 as TK, assets_px_gen as GEN
GEN.SEG[0] = "abcdef"; from px_names_mat import NM; S.M.update({k: c for k, (c, _) in NM.items()})
out3 = lambda u: 1 - (1 - clamp01(u)) ** 3
def back(u, s=1.9): u = clamp01(u) - 1; return 1 + (s + 1) * u ** 3 + s * u ** 2
upd = lambda: bpy.context.view_layer.update()

# ---------------- 옛 모형을 v3 색으로 ----------------
def recolor(mod, body):
    """옛 장비 모듈의 mat·camo를 v3 재질 이름으로 바꾼다"""
    def mt_(c, *a, **k):
        r, g, b = c[:3]
        if r > .9: return m("lampo")
        if r > .55 and b > .5: return m("xwh")
        if r > .5: return m("gyel")
        if (r, g, b) in ((.10, .12, .085),): return m(body)
        if (r, g, b) in ((.085, .10, .07),): return m("helm")
        if b > g * 1.2 and b > .06: return m("glass")
        if r > .28: return m("steel")
        return m("rub" if r < .05 else "gun")
    mod.mat = mt_; mod.camo = lambda *a, **k: m(body)
def k9gun():
    import assets_bpy as AB; o = (AB.mat, AB.camo); recolor(AB, "k2"); k = AB.build_k9(); AB.mat, AB.camo = o; return k
def chunmoo():
    import assets_ground as AG; recolor(AG, "k2"); return AG.build_chunmoo()
def surion():
    import assets_air as AA; recolor(AA, "k2"); return AA.build_surion()
def stick(r):
    for o in [r] + list(r.children_recursive): o["keep_"] = 1
    return r

# ---------------- 마당 ----------------
def lawn(hw=60, y0=-20, y1=70, hill=True, seed=5, n=1500, ch=.30, path=None, trees=30, cx=0, cy=0):
    nz = lambda x, y, k, s: S.noise2(np.asarray(x) * k + 50, np.asarray(y) * k + 50, s) - .5
    def h(x, y): q = np.clip((np.asarray(y) - 16) / 34, 0, 1); return nz(x, y, .5, 6) * .16 + (q * q * (6 + 12 * (nz(x, y, .06, 9) + .5)) if hill else 0)
    def fn(x, y): g = nz(x, y, .45, 12); p = np.abs(x - path(y)) < 1.5 + nz(x, y, 1.3, 3) if path else np.zeros(np.shape(x), bool); return np.where(p, np.where(nz(x, y, 1.6, 4) > .12, 3, 2), np.where(g > .06, 1, 0))
    LD.ground(h, (-hw, hw), (y0, y1), (fn, ["lawn", "lawn2", "khaki", "dirt"]), 460, 420, cx=cx, cy=cy, px_=1.5); rn = random.Random(seed); P_ = [(rn.uniform(-14, 14), rn.uniform(max(y0, -9), 16)) for _ in range(n)]; P_ = [(x, y, float(h(x, y))) for x, y in P_ if not path or abs(x - path(y)) > 1.9]; LD.tufts("tf", P_, ch, "lawn2", 6, seed); LD.tufts("tg", P_[::7], ch * .8, "gyel", 2, seed + 1)
    for k in range(trees): x, y = rn.uniform(-26, 26), rn.uniform(20, 46); LD.pine(x, y, float(h(x, y)) - .1, rn.uniform(3.6, 6.5), 300 + k, c="leafb" if k % 3 else "lawn")
    return h

# ---------------- 엽서 ----------------
def cardmesh(front, w=.62, h=.44, par=None):
    """엽서 한 장(원점 가운데, 앞면 = -Y): 테두리·우표·글줄"""
    b = set(bpy.data.objects); th = .02
    box("cd", (0, 0, 0), (w, th, h), front, par, bevel=0); box("cs", (w * .33, -.013, h * .26), (w * .20, .008, h * .30), "gred" if front != "gred" else "gyel", par, bevel=0); [box("cl", (-w * .16, -.013, h * (.18 - .2 * k)), (w * (.46 - .08 * k), .008, h * .07), "seam", par, bevel=0) for k in range(3)]; box("ce", (0, -.012, -h * .44), (w * .98, .006, h * .08), "gblue", par, bevel=0)
    return [o for o in bpy.data.objects if o not in b]
class Cards:
    """엽서 n장: 종류 4가지 메시를 함께 쓴다. put(k, 행렬)"""
    def __init__(s, n, cols=("cream", "xwh", "ice", "paper"), w=.62, h=.44):
        s.o = []; P_ = []
        for c in cols:
            q = cardmesh(c, w, h); upd(); bpy.ops.object.select_all(action="DESELECT")
            for o in q: o.select_set(True)
            bpy.context.view_layer.objects.active = q[0]; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bpy.ops.object.join(); q[0].location = (0, 0, -9000); q[0]["keep_"] = 1; P_.append(q[0].data)
        for i in range(n): o = bpy.data.objects.new("cdi", P_[i % len(cols)]); o["keep_"] = 1; bpy.context.collection.objects.link(o); s.o.append(o)
    def put(s, k, M): s.o[k].matrix_world = M
def eul(a, b, c): return Euler((a, b, c)).to_matrix().to_4x4()
class Gold:
    """금빛 엽서"""
    def __init__(s, k=1.0):
        r = empty("gd", (0, 0, 0)); w, h = 1.0 * k, .72 * k; box("gf", (0, 0, 0), (w, .05 * k, h), "onl", r, bevel=.012); box("gi", (0, -.03 * k, 0), (w * .86, .012, h * .80), "lampo", r, bevel=0); box("gs", (w * .29, -.04 * k, h * .20), (w * .18, .012, h * .28), "gred", r, bevel=0); [box("gl", (-w * .14, -.04 * k, h * (.16 - .18 * q)), (w * (.44 - .1 * q), .01, h * .06), "gyel", r, bevel=0) for q in range(3)]; box("gb", (0, .03 * k, 0), (w * .86, .012, h * .80), "gyel", r, bevel=0); s.j = J(r)
CA_ = ((.4, -13.5, 4.4), (.15, 1.0, 2.7), 40); BW, BH = 1.45, 3.5
class Box:
    """공모함: 파란 몸통 + 빨간 지붕 + 봉투 그림. 문 두 짝이 앞으로 열린다"""
    def __init__(s):
        y0, y1 = .35, 2.2; c = "gblue"; box("bk", (0, y1, BH / 2), (2 * BW + .3, .14, BH), c, None, bevel=.03); [box("sd", (k * (BW + .08), (y0 + y1) / 2, BH / 2), (.16, y1 - y0, BH), c, None, bevel=.03) for k in (-1, 1)]; box("in", (0, y1 - .1, BH / 2), (2 * BW, .05, BH), "rub", None, bevel=0)
        box("bt", (0, 1.25, .12), (2 * BW + .5, 2.3, .24), "steel", None, bevel=.04); box("rf", (0, 1.2, BH + .12), (2 * BW + .7, 2.5, .26), "gred", None, bevel=.08); box("rg", (0, 1.25, BH + .36), (2 * BW + .1, 1.9, .28), "gred", None, bevel=.10); box("rl", (0, -.02, BH + .12), (2 * BW + .5, .06, .08), "xwh", None, bevel=0)
        s.d = []
        for k in (-1, 1):
            e = empty("dr", (k * BW, y0 - .06, 0)); w = BW - .02; box("dp", (-k * w / 2, 0, BH / 2 + .10), (w, .12, BH - .30), c, e, bevel=.03); box("dq", (-k * w / 2, -.07, .80), (w * .78, .04, .95), "xbl", e, bevel=.02); box("dv", (-k * w * .5, -.08, 2.45), (w * .98, .05, 1.15), "xwh", e, bevel=.0); rod("de", (-k * w * .04, -.115, 3.0), (-k * w * .98, -.115, 2.35), .035, "seam", e, verts=6); rod("df", (-k * w * .04, -.115, 1.92), (-k * w * .60, -.115, 2.58), .022, "seam", e, verts=6); torus("dh", (-k * w * .90, -.13, 1.55), .10, .028, "onl", e, (R(90), 0, 0)); [box("hg", (0, -.05, z), (.14, .10, .26), "steel", e, bevel=0) for z in (.6, 1.8, 3.0)]; s.d.append((J(e), k, Matrix.Translation((k * BW, y0 - .06, 0))))
    def open(s, a, sh=0.0):
        """a = 열린 각도, sh = 불룩거림"""
        for j, k, M in s.d: j.set(M @ E(0, 0, -k * a) @ T3(0, -sh, 0))
PCX, PCY = .1, -1.35
def pileh(x, y, k=1.0): return 1.75 * k * np.exp(-(((x - PCX) / 2.15) ** 2 + ((y - PCY) / 1.45) ** 2)) + .02
N_C, N_F, N_S = 640, 74, 210
def plan_cards(seed=4):
    """엽서마다: 문 안쪽 출발점, 떨어지는 시각, 내려앉을 자리와 기울기"""
    rn = np.random.default_rng(seed); tl = np.sort(.62 + 1.75 * rn.random(N_C) ** 1.25); q = np.linspace(0, 1, N_C); k = .15 + .85 * q; r = np.sqrt(-2 * np.log(1 - rn.random(N_C) * .985)); a = rn.uniform(0, 2 * np.pi, N_C); x = PCX + 1.06 * r * np.cos(a); y = np.minimum(PCY + .80 * r * np.sin(a), .15); y = np.where(y > .1, y - rn.random(N_C) * .8, y); z = pileh(x, y, k) + .03 + .10 * rn.random(N_C); s = np.stack([rn.uniform(-1.2, 1.2, N_C), rn.uniform(.1, .8, N_C), rn.uniform(.3, 3.2, N_C)], 1)
    gx = -(x - PCX) / 2.15 ** 2 * 2 * z; gy = -(y - PCY) / 1.45 ** 2 * 2 * z; rot = np.stack([-np.pi / 2 + np.arctan(gy) * .8 + rn.normal(0, .24, N_C), -np.arctan(gx) * .8 + rn.normal(0, .24, N_C), rn.uniform(-3.1, 3.1, N_C)], 1); return tl, s, np.stack([x, y, z], 1), rot, rn.uniform(-9, 9, (N_C, 3)), rn.uniform(.42, .72, N_C)
def cardM(p, rot): return Matrix.Translation(p) @ eul(0, 0, rot[2]) @ eul(rot[0], rot[1], 0)
class Yard:
    def __init__(s, n=N_C):
        lawn(path=lambda y: .15 + 1.0 * np.sin(np.asarray(y) * .10), ch=.24, n=1300); s.b = Box(); s.c = Cards(n + N_F + N_S); s.p = plan_cards(); rn = random.Random(8); s.core = ball("core", (0, 0, 0), 1.0, "cream", None, seg=30); s.core["keep_"] = 1; s.fr = np.random.default_rng(9); s.fl = [(rn.uniform(-1.1, 1.1), rn.uniform(.6, 3.2), rn.uniform(-3.2, 3.2), rn.uniform(1.6, 6.2), rn.uniform(.24, 1.25), [rn.uniform(-3, 3) for _ in range(3)], [rn.uniform(-9, 9) for _ in range(3)]) for _ in range(N_F)]
        s.st = [Matrix.Translation((-1.22 + .62 * (k % 5) + rn.uniform(-.05, .05), rn.uniform(.62, .80), .30 + .078 * (k // 5))) @ eul(-1.45 + rn.uniform(-.12, .12), rn.uniform(-.1, .1), rn.uniform(-.2, .2)) for k in range(N_S)]
    def heap(s, k): s.core.matrix_world = Matrix.Translation((PCX, PCY, 0)) @ Matrix.Diagonal((2.05 * (.35 + .65 * k), 1.42 * (.35 + .65 * k), max(.01, 1.52 * k), 1)) if k > .12 else HIDE
    def stack(s, k, top=1.0):
        """함 안에 남은 엽서 더미. top=1 가득 → 0 바닥"""
        for q, M in enumerate(s.st): s.c.put(N_C + N_F + q, M if q < N_S * top else HIDE)
HIDE = Matrix.Translation((0, 0, -9000))
SOL = dict(top="uni", bot="uni2", hat="helm", hatc="helm")
def pop_out(u, ph):
    """더미에서 튀어나와 두리번"""
    a = math.sin(ph * 6.28); return pose(hl=(.10, .52, 1.55 + .14 * a), hr=(.10, -.52, 1.55 - .14 * a), el=(0, 1, -.3), er=(0, -1, -.3), gl=(0, .2, 1), gr=(0, -.2, 1), head=(-6, 5 * a, 16 * math.sin(ph * 3.1)))
def push(ph): a = .02 * math.sin(ph * 40); return pose(pel=(-.05, 0, .84), hip=(-14, 0, 0), chest=(-6, 0, 0), head=(4, 0, 5 * math.sin(ph * 9)), hl=(-.28, .42, 1.12 + a), hr=(-.28, -.42, 1.12 - a), el=(-.4, 1, 0), er=(-.4, -1, 0), gl=(-1, .3, .3), gr=(-1, -.3, .3), fl=(.36, .16, .09), fr=(.26, -.16, .09))
def s_a():
    Y = Yard(); g = Gold(.95); tl, st, ld, rot, spn, du = Y.p
    def build(p, i):
        t = i / FPS; o = 118 * back((t - .20) / .30, 1.2) if t > .20 else 0; Y.b.open(o if t > .20 else 3 + 3 * math.sin(i * 2.4), .10 * abs(math.sin(i * 2.1)) if t < .2 else 0); Y.heap(.10 + .90 * ease((t - .7) / 1.6) if t > .55 else 0); Y.stack(1, 1 - .93 * clamp01((t - .3) / 1.9))
        for k in range(N_C):
            u = (t - tl[k] + du[k]) / du[k]
            if u <= 0: Y.c.put(k, HIDE); continue
            v = min(1, u); q = st[k] * (1 - v) + ld[k] * v; q = q + np.array((0, 0, 4 * .55 * v * (1 - v))); w = (1 - v) * du[k]; Y.c.put(k, cardM(q, rot[k] + spn[k] * w))
        for k, (x, z, vx, vz, t0, r0, w) in enumerate(Y.fl):
            u = t - t0; Y.c.put(N_C + k, Matrix.Translation((x + vx * u, .2 - 10.5 * u, z + vz * u - 4.9 * u * u)) @ eul(*[a + b * u for a, b in zip(r0, w)]) if 0 <= u < 1.25 else HIDE)
        if t < 1.05: u = clamp01((t - .22) / .55); fl = u > 0; k = push(t) if not fl else pose(pel=(.1, 0, .84), hip=(26 * u, 0, 0), chest=(14, 0, 0), head=(-26, 0, 0), hl=(.55, .50, 1.55), hr=(.55, -.50, 1.50), el=(0, 1, 0), er=(0, -1, 0), gl=(1, .2, .5), gr=(1, -.2, .5), fl=(-.22, .14, .10 + .2 * u), fr=(.10, -.14, .09)); person("sd", k, SOL, ("belt",), M=T3(.1, -.16 - 1.35 * out3(u), .02 + .35 * math.sin(math.pi * u)) @ E(0, 0, -90), res=.013)
        elif t > 1.5: z = -1.5 + 2.35 * back((t - 1.55) / .42, 2.2); person("sd", pop_out(1, t * 1.3), SOL, ("belt",), M=T3(.1, -1.55, z) @ E(0, 0, -90), res=.013)
        u = clamp01((t - 2.15) / .75); tz = t - 2.9; z = 1.0 + 3.35 * back(u, 1.3) + .07 * math.sin(max(0, tz) * 4); yw = 360 * ease(u) + (0 if tz < 0 else 40 * math.sin(tz * 5.2)); M = T3(.95, -1.7, z) @ E(0, 0, yw) @ E(0, 7 * math.sin(t * 3), 0); g.j.set(M if t > 2.15 else HIDE); upd()
        return dict(a=dict(gold=M @ V((0, 0, 0)) if t > 2.15 else V((.95, -1.7, 1.2)), door=V((0, .3, 1.8)), pile=V((PCX, PCY, 1.4)), head=V((.1, -1.55, 2.6))))
    return loop(60, build, CA_, a=dict(hz=HZ(CA_)), amb=.34)

# ---------------- 2 흑표 ----------------
class Panther:
    """검은 표범: 낮게 깐 어깨, 긴 꼬리, 호박빛 눈. 걸음마다 몸을 새로 빚는다"""
    def __init__(s):
        C_ = ["pblk", "pspt", "offl"]; f = lambda p: self_head(p); o = nets("ph", f, (-.36, -.36, -.34), (.50, .36, .36), "pblk", .016); s.r = empty("phr", (0, 0, 0)); o.parent = s.r
        def zn(p): n = vn_(p / .06) - .5; z = np.zeros(len(p)); z[(p[:, 0] > .24 + .05 * n) & (p[:, 2] < .03)] = 2; z[(p[:, 2] > .13 + .10 * n) & (n > .05)] = 1; return z
        paint(o, zn, C_)
        for k in (-1, 1):
            ball("pe", (.255, k * .125, .085), .062, "onl", s.r, (.55, 1, .82), (0, 0, R(k * 24)), 14); ball("pp", (.292, k * .134, .085), .036, "rub", s.r, (.45, .42, 1.25), (0, 0, R(k * 24)), 10); e = lathe("pr", [(-.02, .118), (.15, .03)], "pblk", empty("pq", (0, 0, 0)), 12); e.parent.parent = s.r; e.parent.matrix_world = Matrix.Translation((-.03, k * .175, .205)) @ E(k * -24, -82, 0); ball("pi", (.012, k * .180, .262), .058, "pigd", s.r, (.35, .8, 1.2), (R(k * -20), 0, 0), 10); [rod("pw", (.395, k * .07, -.035 + .025 * q), (.40, k * .34, -.075 + .06 * q), .0065, "xwh", s.r, verts=5) for q in range(3)]
        ball("pn", (.452, 0, .012), .046, "pigd", s.r, (.7, 1.25, .75), seg=12); stick(s.r); s.j = J(s.r)
        s.eye = [ball("ey", (0, 0, 0), .085, "onl", None, (.5, 1, .82), seg=14) for _ in (0, 1)]; [o.__setitem__("keep_", 1) for o in s.eye]
    def body(s, M, ph, low=0.0):
        b = .025 * math.cos(4 * math.pi * ph); A_, B_ = np.array((.62, 0, 1.02 + b - low)), np.array((-.72, 0, 1.04 - b - low)); hd = np.array((1.14, 0, 1.20 + b * .6 - low * 1.2)); G = []
        for fx, k in ((1, 1), (1, -1), (0, 1), (0, -1)):
            u = (ph + (0 if (fx > 0) == (k > 0) else .5)) % 1; st = .42
            if u < .55: q = u / .55; dx, dz = st * (1 - 2 * q), 0
            else: q = (u - .55) / .45; dx, dz = st * (-1 + 2 * ease(q)), .22 * math.sin(math.pi * q)
            sw = .05 * math.sin(2 * math.pi * (ph + (0 if k > 0 else .5)))
            if fx: S_ = (.60, k * .19, .98 + b + sw - low); F_ = (.62 + dx, k * .15, .10 + dz); kn = tuple(bend(S_, F_, .52, .50, (-.6, 0, .1))[0])
            else: S_ = (-.66, k * .19, .98 - b - low); F_ = (-.74 + dx, k * .15, .10 + dz); kn = tuple(bend(S_, F_, .52, .56, (1, 0, .1))[0])
            G.append((S_, kn, F_, (F_[0] + .13, F_[1], F_[2] - .03), (.20, .115, .078, .098) if fx else (.24, .125, .078, .096)))
        tl = [(-.92 - .20 * q, .10 * math.sin(ph * 6.28 + q * .7) * q / 3, 1.05 - low - .16 * q + .020 * q * q * (1 + .1 * math.sin(ph * 6.28))) for q in range(9)]
        def f(p):
            d = cone(p, A_, B_, .30, .27); d = smin(d, cone(p, (A_ + B_) / 2 - (0, 0, .05), (A_ + B_) / 2 + (.2, 0, -.05), .26, .27), .08); d = smin(d, cone(p, A_ + (.02, 0, .06), hd - (.08, 0, .02), .25, .20), .12)
            for S_, kn, F_, T_, w in G: d = smin(d, smin(cone(p, S_, kn, w[0], w[1]), cone(p, kn, F_, w[1], w[2]), .05), .06); d = smin(d, cone(p, F_, T_, w[2], w[3]), .03)
            for q in range(8): d = smin(d, cone(p, tl[q], tl[q + 1], .075 - .003 * q, .072 - .003 * q), .02)
            return np.maximum(d, .004 - p[..., 2])
        o = nets("pb", f, (-2.7, -.62, 0), (1.45, .62, 1.62), "pblk", .034)
        def zn(p): n = vn_(p / .085); r = vn_(p / .16 + 7); z = np.zeros(len(p)); z[(n > .60) & (r > .35) & (p[:, 2] > .55)] = 1; z[(p[:, 2] < .12)] = 2; return z
        paint(o, zn, ["pblk", "pspt", "offl"]); o.matrix_world = M; H_ = M @ Matrix.Translation(tuple(hd)) @ E(0, 6 + 3 * math.sin(ph * 12.56), 4 * math.sin(ph * 6.28)) @ Matrix.Scale(1.12, 4); s.j.set(H_); return H_
def vn_(p): from assets_px_people import vn; return vn(p)
def self_head(p):
    d = cone(p, (-.05, 0, .05), (.06, 0, .05), .245, .225); d = smin(d, cone(p, (.20, 0, -.035), (.35, 0, -.045), .150, .115), .07); d = smin(d, cone(p, (.10, .12, -.05), (.16, .10, -.07), .12, .10), .05); d = smin(d, cone(p, (.10, -.12, -.05), (.16, -.10, -.07), .12, .10), .05); d = smin(d, cone(p, (.20, 0, .10), (.40, 0, .015), .075, .055), .05)
    for k in (-1, 1): d = np.maximum(d, -(np.linalg.norm(p - np.array((.275, k * .128, .085)), axis=-1) - .040))
    return d
CB_ = ((-3.0, -17.5, 3.0), (.15, 0, 2.55), 40)
def s_b9():
    # 격납고: 어두운 문 안, 밝은 앞마당
    ZW = 6.6; wd = 3.3; fy = .4; LD.ground(lambda x, y: np.zeros(np.shape(x)), (-40, 40), (-24, 30), (lambda x, y: np.where((np.abs(x % 4) < .06) | (np.abs(y % 4) < .06), 1, np.where(S.noise2(x * .5 + 40, y * .5 + 40, 9) > .64, 1, 0)), ["ramp", "rampd"]), 420, 420, px_=1.2)
    [box("wl", (k * (wd + 5), 1.0, ZW / 2), (10, 1.2, ZW), "gmint", None, bevel=.02) for k in (-1, 1)]; box("wt", (0, 1.0, ZW + 1.6), (26, 1.2, 4.0), "gmint", None, bevel=.02); [box("wr", (x, fy - .04, ZW / 2), (.10, .1, ZW), "teal", None, bevel=0) for x in list(np.arange(-12, -wd - .4, .9)) + list(np.arange(wd + .5, 12, .9))]; [box("fr", (k * wd, fy - .12, ZW / 2 - .5), (.42, .5, ZW - .7), "gyel", None, bevel=.03) for k in (-1, 1)]; box("ft", (0, fy - .12, ZW - .75), (2 * wd + .42, .5, .5), "gyel", None, bevel=.03)
    for k in (-1, 1): [box("st", (k * wd, fy - .39, .5 + 1.1 * q), (.44, .03, .42), "rub", None, (0, R(35), 0), 0) for q in range(5)]
    box("dk", (0, 12, 3), (14, .2, 9), "bscar", None, bevel=0); box("df", (0, 7, .012), (2 * wd - .1, 11.6, .02), "bscar", None, bevel=0); box("dc", (0, 6.5, ZW - .3), (14, 11, .2), "bscar", None, bevel=0); [box("ds", (k * (wd + .3), 7, 3), (.2, 11, 8), "bscar", None, bevel=0) for k in (-1, 1)]; ball("lm", (0, fy - .5, ZW - .30), .20, "lampo", None, seg=14); [cyl("dr", (wd + 1.0 + .75 * q, -1.0 - .25 * q, .55), .34, 1.1, c, "Z", None, 20) for q, c in enumerate(("gred", "gblue"))]; [torus("dt", (wd + 1.0 + .75 * q, -1.0 - .25 * q, z), .345, .03, "xwh", None) for q in (0, 1) for z in (.35, .75)]
    for q in range(3): x = -wd - 1.3 - .9 * (q % 2); lathe("cn", [(0, .30), (.08, .30), (.09, .20), (.72, .05)], "xor", (e := empty("ce", (x, -1.2 - 1.3 * q, 0))), 14); e.rotation_euler[1] = R(-90)
    tk = TK.tank("k2"); jt = J(tk["root"]); pn = Panther(); G0, G1 = V((.35, 3.6, 0)), V((-1.70, -5.0, 0)); K_ = 2.0
    def build(p, i):
        t = i / FPS; u = clamp01((t - .75) / 2.35); s_ = u + .0; q = G0.lerp(G1, s_ * (1.35 - .35 * s_)); d = (G1 - G0).length * s_ * (1.35 - .35 * s_); ph = (d / (1.52 * K_)) % 1; yw = math.degrees(math.atan2(G1.y - G0.y, G1.x - G0.x)) + 9 * ease((t - 2.4) / .7); M = Matrix.Translation(q) @ E(0, 0, yw) @ Matrix.Scale(K_, 4)
        if t < .62:
            H_ = M @ Matrix.Translation((1.14, 0, 1.2)); pn.j.set(HIDE); k = clamp01((t - .05) / .16) * (0 if .36 < t < .46 else 1)
            for e, w in zip(pn.eye, (-1, 1)): e.matrix_world = (H_ @ T3(.27, w * .15, .085) @ Matrix.Diagonal((.75, 1.5, 1.35 * max(.05, k), 1))) if k > 0 else HIDE
        else: [e.__setattr__("matrix_world", HIDE) for e in pn.eye]; H_ = pn.body(M, ph, .10 * (1 - ease((t - 2.6) / .5)))
        v = ease((t - 1.35) / 1.75); y = 15.0 - 13.6 * v; Mt = Matrix.Translation((1.35, y, .02 * math.sin(i * 1.9) * (v < 1))) @ E(0, 0, -90); jt.set(Mt); tk["tur"].rotation_euler[2] = R(-12 * ease((t - 2.7) / .8)); jt.show(t > 1.25); upd()
        return dict(a=dict(eye=H_ @ V((.27, 0, .1)), back=M @ V((-.2, 0, 1.3)), tank=V((1.35, y - 1.0, 2.9)), muz=W0(tk["muz"])))
    return loop(60, build, CB_, a=dict(hz=HZ(CB_)), amb=.30)

# ---------------- 3 천무 ----------------
CC_ = ((-1.5, -44, 5.6), (0, 0, 8.6), 40)
def s_c9():
    h = lawn(hw=70, y0=-34, y1=90, n=0, trees=46, seed=11); rn = random.Random(4); LD.tufts("tq", [(rn.uniform(-13, 13), rn.uniform(-34, 10), .05) for _ in range(3600)], .55, "lawn2", 6, 3); k = chunmoo(); r = k["root"]; r.location = (2.0, 0, .1); r.rotation_euler[2] = R(-14); r.scale = (1.12,) * 3; upd()
    cols = ("birch", "leafa", "leafb", "lawn"); MM = []
    for c in cols: o = ball("pf", (0, 0, -9000), 1.0, c, None, seg=16); o["keep_"] = 1; MM.append(o.data)
    pool = []
    for q in range(1500): o = bpy.data.objects.new("pfi", MM[0]); o["keep_"] = 1; bpy.context.collection.objects.link(o); pool.append(o)
    NR = 11; XT = [-7.8, 6.6, -2.8, 2.6, -5.4, 8.4, .2, -9.2, 4.6, -4.2, 1.4]; ZT = [11.8, 11.4, 14.2, 13.4, 9.6, 14.1, 11.0, 14.6, 10.0, 12.5, 15.4]; T_ = [.12 + .20 * q for q in range(NR)]; rk = []
    for q in range(NR): e = empty("rk", (0, 0, 0)); cyl("rb", (0, 0, 0), .20, 2.0, "xwh", "X", e, 14); lathe("rn", [(1.0, .20), (1.7, .02)], "gred", e, 14); [box("rf", (-.85, 0, 0), (.45, .03 if w else .8, .8 if w else .03), "steel", e, bevel=0) for w in (0, 1)]; rk.append(J(e))
    def an(i):
        t = i / FPS; k["elev"].rotation_euler[1] = R(58); upd(); mz = k["elev"].matrix_world @ V((-3.7, 0, 0)) if False else W0(k["root"]) + V((-2.5, 0, 6.0)); n = 0; A_ = {}; j_ = 0
        for q in range(NR):
            u = (t - T_[q]) / .62; tip = V((XT[q], 3 + 1.5 * (q % 3), ZT[q])); c1 = mz + V((-2.4, 0, 4.2)); P = lambda v: mz * (1 - v) ** 2 + c1 * 2 * v * (1 - v) + tip * v * v; Pd = lambda v: (P(min(1, v + .02)) - P(v - .02)).normalized()
            if u <= 0: rk[q].set(HIDE); continue
            v = out3(u) if u < 1 else 1; g = (t - T_[q] - .62)
            if u < 1.25: w = min(1, v + .001); d = Pd(w); rk[q].set(Matrix.Translation(P(w) + d * (1.2 + max(0, u - 1) * 30)) @ d.to_track_quat("X", "Z").to_matrix().to_4x4()); A_[f"r{q}"] = P(w)
            else: rk[q].set(HIDE)
            for s_ in range(26):                                                                    # 줄기: 연기 기둥
                w = s_ / 25
                if w > v: break
                o = pool[n]; n += 1; o.data = MM[0]; z_ = .30 + .26 * (1 - w) + .10 * math.sin(s_ * 2.1 + q); z_ *= back((v - w) * 4 + .2, 1.5); p = P(w); o.matrix_world = Matrix.Translation(p + V((.12 * math.sin(s_ * 1.9 + q), .1 * math.cos(s_ * 2.3), 0))) @ Matrix.Scale(max(.05, z_), 4)
            if g > 0:                                                                                # 우듬지: 뭉게뭉게 부풀다 잎빛으로
                gr = clamp01((t - 1.75 - .09 * q) / .5); rr = random.Random(q + 5)
                for s_ in range(24):
                    a = rr.uniform(0, 6.28); e_ = rr.uniform(-.5, 1.2); L_ = rr.uniform(.5, 1.9); o = pool[n]; n += 1; b = back((g - .015 * s_) / .42, 2.0); lf = gr > rr.random() * .9 + .05; o.data = MM[(1 + (s_ + q) % 3) if lf else 0]; sw = .10 * math.sin(t * 4 + s_); o.matrix_world = Matrix.Translation(tip + V((L_ * math.cos(a) * 1.15 + sw, L_ * math.sin(a) * .8, .75 * e_ + .3)) * max(0, b)) @ Matrix.Scale(max(.02, rr.uniform(.62, 1.05) * b), 4)
        for o in pool[n:]: o.matrix_world = HIDE
        upd(); A_ = {f"r{q}": A_.get(f"r{q}", V((0, 0, -500))) for q in range(NR)}; return dict(a=dict(A_, mz=mz, truck=W0(k["root"]) + V((1, -1.4, 2.6)), top=V((-2.6, 3, 14))))
    return dict(cam=CC_, a=dict(hz=HZ(CC_)), n=68, anim=an, amb=.34)

# ---------------- 4 활과 화살 ----------------
def bow(par, L_=2.0, c="wood", c2="gyel", grip="gred", pull=0.0, name="bw"):
    """활: 원점 = 손잡이, +X로 쏜다. pull=당긴 길이. 반환 시위 가운데(활 좌표)"""
    fl = .10 * L_ + pull * .30; H_ = L_ / 2 - pull * .13; P_ = []
    for q in range(-8, 9): u = q / 8; a = abs(u); P_.append((-fl * a ** 1.7 + .10 * L_ * max(0, a - .82) * 2.2 + .04 * L_ * math.sin(a * math.pi), 0, u * H_))
    for q in range(16): w = .050 * L_ * (1 - .55 * abs((q - 7.5) / 8)); rod(name, P_[q], P_[q + 1], w * .62, c if 2 < q < 13 else c2, par, verts=10)
    [ball(name + "t", P_[k], .030 * L_, c2, par, seg=10) for k in (0, -1)]; cyl(name + "g", (0, 0, 0), .040 * L_, .20 * L_, grip, "Z", par, 14); [torus(name + "r", (P_[q][0], 0, P_[q][2]), .034 * L_, .010 * L_, "onl", par, (0, 0, 0)) for q in (5, 11)]
    mid = V((P_[0][0] - pull, 0, 0)); [rod(name + "s", P_[k], mid, .0075 * L_, "xwh", par, verts=6) for k in (0, -1)]; return mid
def arrow_(par, L_=1.5, k=1.0, c="hay", tip="onl", fl="gred", x0=0.0):
    """화살: 뒤 끝 x0, +X가 앞"""
    r = .018 * k; rod("aw", (x0, 0, 0), (x0 + L_, 0, 0), r, c, par, verts=10); lathe("at", [(x0 + L_ - .02 * k, .062 * k), (x0 + L_ + .20 * k, .002)], tip, (e := empty("ae", (0, 0, 0))), 10); e.parent = par
    for a in range(3): link("af", [(x0 + .02, .012, 0), (x0 - .03 * k, .012, .11 * k), (x0 + .24 * k, .012, .10 * k), (x0 + .34 * k, .012, 0)], [(0, 1, 2, 3), (3, 2, 1, 0)], fl if a else "xwh", rot=(R(a * 120), 0, 0), par=par)
CD_ = ((.85, -8.6, 1.75), (.55, 0, 1.52), 45); EL = 26
def s_d9():
    lawn(n=0, ch=.2, trees=40, seed=21, y1=80); rn = random.Random(5); LD.tufts("tq", [(rn.uniform(-3.4, 4.6), rn.uniform(-3, 3), .02) for _ in range(900)], .20, "lawn2", 6, 3); LD.tufts("tw", [(rn.uniform(-3.4, 4.6), rn.uniform(-2, 3), .02) for _ in range(70)], .22, "gyel", 3, 4)
    def build(p, i):
        t = i / FPS; q = ease((t - .10) / .85); rel = t >= 1.13; pull = 0 if rel else .62 * q; vib = .06 * math.sin((t - 1.13) * 60) * math.exp(-(t - 1.13) * 6) if rel else .006 * math.sin(i * 2.7) * q
        Z_ = 1.35; M = Matrix.Scale(Z_, 4); G_ = V((.72, -.10, 1.62)); r = empty("br", (0, 0, 0)); md = bow(r, 2.15, pull=max(0, pull + vib)); Mb = Matrix.Translation(G_) @ E(0, -EL + (5 * math.sin((t - 1.13) * 14) * math.exp(-(t - 1.13) * 4) if rel else 0), 0); r.matrix_world = Mb; upd(); hr = Mb @ md if not rel else G_ + V((-.95 - .25 * ease((t - 1.13) / .3), -.15, .10))
        k = AT.reach(pose(pel=(0, 0, .90), hip=(-4, 0, 38), chest=(-4, 0, 14), head=(-14, 0, -46), fl=(.26, .14, .09), fr=(-.26, -.10, .09), el=(0, .3, -1), er=(-.6, -.4, .5), gl=(1, 0, 0), gr=(-1, 0, 0)), M, hl=G_, hr=hr); person("ac", k, SOL, ("belt", "vest"), M=M, res=.012)
        a = empty("ar", (0, 0, 0)); d = 0 if not rel else (t - 1.13) * 17; arrow_(a, 1.32, 1.35); a.matrix_world = Mb @ Matrix.Translation((md.x + d, 0, .02)); upd(); return dict(a=dict(tip=Mb @ V((md.x + d + 1.5, 0, 0)), grip=G_, tail=Mb @ V((md.x + d, 0, 0)), face=V((0, 0, 1.9))))
    return loop(26, build, CD_, a=dict(hz=HZ(CD_)), amb=.34)
CM_ = ((1.2, -9.5, 1.0), (0, 0, .25), 38)
def missile():
    """특정 기종이 아닌 유도무기: 흰 몸통, 접는 날개 넉 장"""
    r = empty("ms", (0, 0, 0)); sec("mb", [(1.35, .23, .23, 0, 2), (.9, .27, .27, 0, 2), (-1.5, .27, .27, 0, 2), (-1.72, .22, .22, 0, 2)], "xwh", r, 26); ball("mg", (1.42, 0, 0), .225, "glass", r, (1.1, 1, 1), seg=20); [torus("mr", (x, 0, 0), .275, w, c, r, (0, R(90), 0)) for x, w, c in ((1.05, .02, "seam"), (.35, .035, "gyel"), (-.55, .02, "seam"), (-1.25, .03, "gred"))]; cyl("mh", (-1.73, 0, 0), .17, .03, "hot", "X", r, 16)
    for a in range(45, 405, 90): e = empty("me", (0, 0, 0)); e.parent = r; e.rotation_euler[0] = R(a); prism("mw", [(.10, -.015, .25), (-.28, -.015, .78), (-.55, -.015, .78), (-.50, -.015, .25)], (0, .03, 0), "xgr", e); prism("mf", [(-1.15, -.015, .25), (-1.42, -.015, .60), (-1.68, -.015, .60), (-1.62, -.015, .25)], (0, .03, 0), "gred", e)
    return r
def s_m():
    jm = J(missile()); ea = empty("ar", (0, 0, 0)); arrow_(ea, 3.3, 3.4, "hay", "onl", "gred", -1.9); ja = J(ea)
    def an(i):
        t = i / FPS; u = 1 - (1 - clamp01(t / .30)) ** 3; f = t > .92; w = math.sin(t * 5); M = Matrix.Translation((-.25 - 4.5 * (1 - u) + .12 * w, 0, .3 - 1.6 * (1 - u) + .08 * math.sin(t * 7))) @ E(0, -20 - 2 * w, 0) @ E(i * (16 if not f else 7), 0, 0) @ Matrix.Scale(.92 * (1 if not f else .75 + .25 * back((t - .92) / .3, 2.5)), 4); (jm if f else ja).set(M); (ja if f else jm).set(HIDE); upd(); return dict(a=dict(c=M @ V((0, 0, 0)), nose=M @ V((1.6, 0, 0)), tail=M @ V((-1.8, 0, 0))))
    return dict(cam=CM_, a={}, n=34, anim=an, amb=.34)

# ---------------- 5 천궁·신궁 ----------------
CS_ = ((0, -19, 3.2), (0, 0, 3.6), 44)
def s_s():
    lawn(n=1300, ch=.30, trees=40, seed=31, y1=80, path=lambda y: 0 * np.asarray(y)); X_ = (-2.05, 1.95); ZB = 2.9
    for x in X_: cyl("bs", (x, 0, .14), 1.15, .28, "ramp", "Z", None, 40); cyl("bt", (x, 0, .32), .92, .10, "xwh", "Z", None, 40); rod("ps", (x, .35, .3), (x, .35, ZB), .13, "steel", None); box("pk", (x, .2, ZB), (.34, .5, .34), "steel", None, bevel=.03)
    def build(p, i):
        t = i / FPS; A_ = {}
        for q, x in enumerate(X_):
            t0 = (.05, 1.45)[q]; u = (t - t0) / .45; z0 = ZB
            if q == 0: k = back(u, 2.2); Mb = Matrix.Translation((x, -.12, z0)) @ E(0, -90, 0) @ Matrix.Scale(max(.02, k), 4)
            else: v = clamp01(u); b = math.exp(-max(0, t - t0 - .45) * 6) * abs(math.sin(max(0, t - t0 - .45) * 11)); Mb = Matrix.Translation((x, -.12, z0 + 9 * (1 - v * v) + .8 * b)) @ E(0, -90 + 300 * (1 - v), 0); k = 1 if u > 0 else 0
            pl = .80 * ease((t - 2.45 - .1 * q) / .65); rl = t > 3.28 + .10 * q; vib = .10 * math.sin((t - 3.28) * 55) * math.exp(-max(0, t - 3.28) * 5) if rl else 0; r = empty("br", (0, 0, 0)); md = bow(r, 3.5, *(("wood", "onl", "gred") if q == 0 else ("gmint", "xwh", "gblue")), pull=max(0, (0 if rl else pl) + vib))
            if q == 1 and t < 2.35:                                                                 # 새것: 빨간 리본
                f = clamp01((t - 1.95) / .4); e = empty("rb", (0, 0, 0)); e.parent = r; e.location = (-.05 + 1.2 * f, -.22, 0); e.rotation_euler = (0, R(90 + 200 * f), 0); [ball("rw", (s_ * .34, 0, .06), .30, "gred", e, (1.1, .35, .62), (0, R(s_ * -20), 0), 14) for s_ in (-1, 1)]; ball("rk", (0, -.05, 0), .14, "gred", e, seg=12); [rod("rt", (0, 0, 0), (s_ * .30, 0, -.55), .07, "gred", e, verts=8) for s_ in (-1, 1)]
            a = empty("ar", (0, 0, 0)); arrow_(a, 2.3, 2.6, "hay" if q == 0 else "xwh", "onl", "gred" if q == 0 else "gblue"); d = 0 if not rl else (t - 3.28 - .1 * q) * 26; r.matrix_world = Mb if k else HIDE; a.matrix_world = Mb @ Matrix.Translation((md.x + d, 0, 0)) if k else HIDE; upd(); A_[f"b{q}"] = V((x, -.1, z0 + .6)); A_[f"n{q}"] = Mb @ V((md.x + d + 2.5, 0, 0)); A_[f"s{q}"] = V((x, -.1, z0 - .4 - (0 if rl else pl)))
            hp = .28 * abs(math.sin((t - 3.4) * 7)) if t > 3.4 else 0; sx = (-.52, .52)[q]; M = T3(sx, -1.5, hp) @ E(0, 0, -90 + (-34 if q == 0 else 34)) @ Matrix.Scale(1.22, 4); up = 1 if t > t0 + .3 else 0; s_ = .06 * math.sin(t * 9 + q); person(f"p{q}", pose(hl=(.30, .30 if not up else .20, .95 + .62 * up + s_), hr=(.10, -.30, .92 if t < 3.3 else 1.55 - s_), el=(-.2, 1, -.2), er=(-.2, -1, -.2), gl=(.4, 0, 1), gr=(.2, 0, 1), head=(-22 * up, 0, 0)), dict(SOL, hat="cap" if q else "helm"), ("vest",), M=M, res=.013)
        return dict(a=A_)
    return loop(60, build, CS_, a=dict(hz=HZ(CS_)), amb=.34)

# ---------------- 6 K9 천둥 ----------------
CF_ = ((18.5, -17.5, 3.4), (2.75, .6, 4.15), 38); TS = 1.0
def s_f9():
    nz = lambda x, y, k, s: S.noise2(np.asarray(x) * k + 50, np.asarray(y) * k + 50, s) - .5; c0 = V(CF_[0]); fw = (V(CF_[1]) - c0); fw.z = 0; fw.normalize(); dep = lambda x, y: (np.asarray(x) - c0.x) * fw.x + (np.asarray(y) - c0.y) * fw.y
    def h(x, y): d = np.clip((dep(x, y) - 44) / 46, 0, 1); return d ** 1.3 * (3 + 11 * (nz(x, y, .045, 9) + .5)) + nz(x, y, .3, 6) * .5 * np.clip((np.hypot(x, y) - 7) / 8, 0, 1)
    LD.ground(h, (-110, 60), (-40, 130), (lambda x, y: np.where(np.hypot(np.asarray(x) - 1, y) < 8 + 5 * nz(x, y, .3, 4), np.where(nz(x, y, 1.1, 5) > .1, 3, 2), np.where(nz(x, y, .3, 12) > .05, 1, 0)), ["lawn", "leafb", "khaki", "dirt"]), 520, 520, cx=2, cy=0, px_=1.6); rn = random.Random(6); LD.tufts("tq", [(x, y, float(h(x, y))) for x, y in ((rn.uniform(-14, 17), rn.uniform(-15, 16)) for _ in range(2600)) if math.hypot(x - 1, y) > 7.5], .45, "lawn2", 6, 3)
    PN = []
    for q in range(70):
        x, y = rn.uniform(-75, 25), rn.uniform(-10, 95); d = float(dep(x, y))
        if d < 34 or math.hypot(x, y) < 14: continue
        b = set(bpy.data.objects); s_ = rn.uniform(5, 9); LD.pine(0, 0, 0, s_, 300 + q % 9, c="leafb" if q % 3 else "lawn"); e = empty("pn", (0, 0, 0)); [o.__setattr__("parent", e) for o in bpy.data.objects if o not in b and o is not e and o.parent is None]; e.location = (x, y, float(h(x, y)) - .2); PN.append((J(e), d, e.location.copy()))
    k = k9gun(); r = k["root"]; stick(r); r.location.z = .02; b0 = k["bar"].location.copy()
    def build(p, i):
        t = i / FPS; el = 6 + 27 * ease((t - .05) / .62); f = t - TS; rc = 0 if f < 0 else 1.05 * (f / .07 if f < .07 else math.exp(-(f - .07) * 3.2)); k["gun"].rotation_euler[1] = R(-el); k["bar"].location = b0 + V((-rc, 0, 0)); r.rotation_euler[1] = R(-1.9 * (0 if f < 0 else math.exp(-f * 3) * math.cos(f * 14) * min(1, f / .05))); r.location.x = -.22 * (0 if f < 0 else min(1, f / .06) * math.exp(-f * 1.6))
        for j, d, L_ in PN: a = f - (d - 20) / 62; sw = 24 * math.exp(-a * 1.9) * math.sin(a * 13) if a > 0 else 0; j.set(Matrix.Translation(L_) @ E(0, 0, 0) @ E(sw * .4, sw, 0))
        jp = .55 * math.sin(math.pi * clamp01(f / .34)) if f > 0 else 0; sh = 6 * math.sin(i * 2.9) * (math.exp(-f * 1.4) if f > 0 else .15); M = T3(5.4, -7.6, jp) @ E(0, 0, -38 + sh) @ Matrix.Scale(1.25, 4); cl = pose(pel=(0, 0, .82), hip=(10, 0, 0), chest=(12, 0, 0), head=(12, sh, 0), hl=(.06, .20, 1.72), hr=(.06, -.20, 1.72), el=(0, 1, .2), er=(0, -1, .2), gl=(0, -.6, 1), gr=(0, .6, 1), fl=(.10, .15, .09), fr=(-.08, -.15, .09)); person("gn", cl, SOL, ("vest",), M=M, res=.013); upd()
        return dict(a=dict(mz=W0(k["muzzle"]), mz2=k["muzzle"].matrix_world @ V((4, 0, 0)), tur=W0(k["tur"]) + V((0, 0, 1.6)), gr=V((3, -3, 0)), man=M @ V((0, 0, 1.7)), hl=V((-38, 40, 18))))
    return loop(60, build, CF_, a=dict(hz=HZ(CF_)), amb=.30)

# ---------------- 7 금빛 엽서 ----------------
CG_ = ((.25, -6.6, 1.75), (0, 0, 1.52), 38)
def s_g9():
    lawn(path=lambda y: .15 + 1.0 * np.sin(np.asarray(y) * .10), ch=.24, n=900, cy=0); b = set(bpy.data.objects); Bx = Box(); Bx.open(118); e = empty("bx", (0, 0, 0)); [o.__setattr__("parent", e) for o in bpy.data.objects if o not in b and o is not e and o.parent is None]; e.location = (-1.6, 8.5, 0); rn = random.Random(3); c = Cards(150); [c.put(q, Matrix.Translation((rn.gauss(-.6, 2.6), rn.uniform(1.0, 9), .06 + rn.uniform(0, .10))) @ eul(-1.57 + rn.gauss(0, .16), rn.gauss(0, .16), rn.uniform(0, 6))) for q in range(120)]; g = Gold(1.12); fl = [(rn.uniform(-2.6, 2.6), rn.uniform(.2, 3.0), rn.uniform(0, 3.4), [rn.uniform(-3, 3) for _ in range(3)], [rn.uniform(-6, 6) for _ in range(3)], rn.uniform(.9, 3)) for _ in range(30)]
    def build(p, i):
        t = i / FPS; tr = 74 * ease((t - .45) / .5) - 92 * ease((t - 1.05) / .22) + 18 * ease((t - 1.3) / .25) + 80 * ease((t - 1.75) / .45); aw = clamp01((t - 2.35) / 1.0); tug = .05 * math.sin(i * 2.6) * clamp01((t - 1.7) / .5); z = .84 + .05 * math.sin(t * 5) + tug + 3.6 * aw * aw; x = .02 + .06 * math.sin(t * 3) + 1.1 * aw * aw; Mg = T3(x, -.86 - .1 * aw, z) @ E(0, 10 * tug * 10 + 24 * aw * math.sin(t * 9), 0) @ E(0, 0, tr + 420 * aw * aw); g.j.set(Mg)
        hd = 14 * math.sin(clamp01((t - .5) / .5) * 3.14); M = T3(0, .0, 0) @ E(0, 0, -90) @ Matrix.Scale(1.06, 4); c_ = Mg.translation; w = .50 * abs(math.cos(R(tr))) + .06
        hl, hr = (c_ + V((w, .04, -.16)), c_ + V((-w, .04, -.16))) if aw <= 0 else (V((.55, -.5, 2.05 + .1 * math.sin(t * 16))), V((-.42, -.5, 2.0 - .1 * math.sin(t * 16)))); k = AT.reach(pose(pel=(.02 + .05 * aw, 0, .93), head=(2 - 20 * aw, hd, 12 * math.sin(t * 2.6)), chest=(4, hd * .5, 0), el=(0, 1, -.5), er=(0, -1, -.5), gl=(.6, 0, .6), gr=(.6, 0, .6)), M, hl=hl, hr=hr); person("gs", k, SOL, ("belt",), M=M, res=.011)
        for q, (x0, z0, ph, r0, w0, v) in enumerate(fl): u = ((t * v + ph) % 3.4) / 3.4; c.put(120 + q, Matrix.Translation((x0 * (1 - .3 * u) + .4 * math.sin(u * 9 + ph), 1.2 + 2.2 * (q % 5) / 4, z0 * .3 + 5.4 * u - .4)) @ eul(*[a + b_ * u * 2 for a, b_ in zip(r0, w0)]))
        upd(); return dict(a=dict(gold=Mg @ V((0, 0, 0)), edge=Mg @ V((.5, 0, .3)), face=M @ V((.2, 0, 1.4))))
    return loop(52, build, CG_, a=dict(hz=HZ(CG_)), amb=.34)

# ---------------- 8 독수리 + 100 ----------------
class Eagle:
    """독수리(개략): 마디가 둘인 날개, 손가락처럼 벌어진 첫째 깃. flap(각도)"""
    def __init__(s):
        r = empty("eg", (0, 0, 0)); s.r = r; sec("eb", [(1.9, .20, .22, .16, 2), (1.3, .36, .38, .08, 2), (.3, .52, .50, 0, 2), (-.9, .42, .38, .02, 2), (-1.9, .16, .14, .06, 2)], "hen2", r, 24); ball("eh", (2.05, 0, .24), .36, "hen", r, (1.15, .92, .95), seg=22); sec("ec", [(2.02, .30, .30, .20, 2), (1.35, .43, .43, .08, 2)], "hen", r, 20)
        sec("bk", [(2.36, .15, .17, .22, 2), (2.62, .12, .13, .19, 2), (2.86, .055, .07, .08, 2), (2.90, .02, .03, -.04, 2)], "gyel", r, 14); [(ball("ey", (2.26, k * .235, .36), .070, "onl", r, seg=12), ball("ep", (2.30, k * .265, .365), .038, "rub", r, seg=10), box("eb2", (2.26, k * .22, .45), (.30, .13, .05), "boot", r, (0, R(14), 0), .01), rod("lg", (-.3, k * .22, -.36), (-.75, k * .22, -.50), .09, "gyel", r, verts=8), [rod("cl", (-.75, k * .22, -.50), (-1.05, k * (.22 + .10 * z), -.58), .035, "rub", r, verts=6) for z in (-1, 0, 1)]) for k in (-1, 1)]
        for q in range(7): a = R(-26 + 8.7 * q); wing("tf", [(-1.5, .02, 0), (-1.5, -.10, 0), (-3.0 + .10 * abs(q - 3), -.20, 0), (-3.12 + .10 * abs(q - 3), 0, 0), (-3.0 + .10 * abs(q - 3), .20, 0)], .05, "boot" if q % 2 else "hen2", r, .02 * (q % 2)).rotation_euler[2] = a
        s.w = []
        for k in (-1, 1):
            a = empty("wa", (.35, k * .38, .16)); a.parent = r; q = lambda x, y, z=0: (x, k * y, z); wing("w1", [q(.95, 0), q(1.25, 2.1), q(-.55, 2.1), q(-1.05, 0)], .22, "hen2", a); [wing("wf", [q(-.55 - .02 * j, .12 + .40 * j, -.05), q(-1.95, .02 + .40 * j, -.07), q(-2.02, .24 + .40 * j, -.07), q(-.55, .52 + .40 * j, -.05)], .05, "boot", a) for j in range(5)]; [wing("wc", [q(.55, .1 + .5 * j, .12), q(-.35, .06 + .5 * j, .12), q(-.42, .32 + .5 * j, .12), q(.60, .56 + .5 * j, .12)], .06, "hen", a) for j in range(4)]
            b = empty("wb", (0, k * 2.1, 0)); b.parent = a; wing("w2", [q(1.25, 0), q(.95, 1.35), q(.25, 1.75), q(-.55, 0)], .16, "hen2", b)
            for j in range(8): d = R(8 + 11.5 * j); c0 = (.55 - .12 * j, 1.55 - .20 * j); L_ = 2.15 - .05 * abs(j - 1); vx, vy = -math.cos(d - .35) if j > 9 else -math.sin(R(20 + 9.5 * j)), math.cos(R(20 + 9.5 * j)); nx, ny = -vy, vx; wing("wp", [q(c0[0] + nx * .12, c0[1] + ny * .12), q(c0[0] + vx * L_ * .8 + nx * .15, c0[1] + vy * L_ * .8 + ny * .15), q(c0[0] + vx * L_, c0[1] + vy * L_), q(c0[0] + vx * L_ * .8 - nx * .13, c0[1] + vy * L_ * .8 - ny * .13), q(c0[0] - nx * .12, c0[1] - ny * .12)], .05, "boot", b, -.02 * (j % 2))
            s.w.append((a, b, k))
        s.j = J(r)
    def flap(s, a):
        for p, b, k in s.w: p.rotation_euler[0] = R(k * a); b.rotation_euler[0] = R(k * (-a * .55 + 6))
CH_ = ((-6.5, -21, 14.0), (.2, .6, 3.5), 38)
def s_h9():
    g0 = set(bpy.data.objects); nz = lambda x, y, k, s: S.noise2(np.asarray(x) * k + 50, np.asarray(y) * k + 50, s) - .5; W_ = 150
    rv = lambda x: 9 + 4 * np.sin(np.asarray(x) * .09); h = lambda x, y: np.where(np.abs(np.asarray(y) - rv(x)) < 2.4, -.5, nz(x, y, .2, 6) * .9); LD.ground(h, (-50, W_), (-26, 60), (lambda x, y: np.where(np.abs(np.asarray(y) - rv(x)) < 2.3, 4, np.where(np.abs(np.asarray(y) - rv(x)) < 3.3, 2, np.where(nz(x, y, .16, 12) > .08, 1, 0))), ["lawn", "lawn2", "khaki", "dirt", "river"]), 900, 420, cx=50, cy=8, px_=1.0); rn = random.Random(7); P_ = [(rn.uniform(-45, W_ - 5), rn.uniform(-18, 40)) for _ in range(520)]; LD.tufts("tq", [(rn.uniform(-30, 90), rn.uniform(-14, 22), .1) for _ in range(2600)], .5, "lawn2", 5, 3)
    zs = []
    for q in range(4):
        with Proto() as z: LD.pine(0, 0, 0, 5.2 + .5 * q, 300 + q, c="leafb" if q % 2 else "lawn")
        zs.append(z)
    for n_, (x, y) in enumerate(P_): y > float(rv(x)) + 5 and zs[n_ % 4].at((x, y, .1), rn.uniform(0, 6), rn.uniform(.75, 1.25))
    gd = empty("gd", (0, 0, 0)); [o.__setattr__("parent", gd) for o in bpy.data.objects if o not in g0 and o is not gd and o.parent is None]; stick(gd)
    eg = Eagle(); k = surion(); js = J(k["ac"]); D_ = []
    for n in (1, 0, 0): b = set(bpy.data.objects); r = digit(n, "onl", Matrix.Identity(4), h=2.0, w=1.15, th=.40, d=.55); D_.append(J(r))
    YW = -24
    def an(i):
        t = i / FPS; gd.location.x = -7.5 * t; f = t > 2.42; u = out3(t / .55); w = math.sin(t * 8.5); ps = V((.7 + .3 * math.sin(t * 1.7) - 10 * (1 - u), 0, 4.6 + .28 * w + 1.5 * (1 - u))); wh = 1 - ease((t - 2.05) / .37) if t > 2.05 else 1; sp = 540 * ease((t - 2.05) / .37)
        if not f: M = Matrix.Translation(ps) @ E(0, 0, YW + sp) @ E(0, -6, 0) @ E(8 * math.sin(t * 2.2), 0, 0) @ Matrix.Scale(1.16 * (.45 + .55 * wh), 4); eg.j.set(M); eg.flap(24 * w + 6); js.set(HIDE)
        else: a = back((t - 2.42) / .38, 2.2); M = Matrix.Translation(ps * 1.0 + V((-.2, 0, -.9))) @ E(0, 0, YW + 180 * (1 - out3((t - 2.42) / .4))) @ E(0, 5, 0) @ E(4 * math.sin(t * 2.2), 0, 0) @ Matrix.Scale(.64 * (.45 + .55 * a), 4); js.set(M @ T3(.8, 0, -1.7)); k["rotor"].rotation_euler[2] = i * 1.25; k["trotor"].rotation_euler[1] = i * 1.1; eg.j.set(HIDE)
        for q, j in enumerate(D_):                                                                  # 100이 날아와 부딪친다
            v = clamp01((t - 1.0 - .10 * q) / .42); hold = V((-.2 + 1.75 * q - 1.9, -5.2, 1.7)); p = V((11, -5.2, 5)).lerp(hold, back(v, 1.4)); s_ = ease((t - 1.98 - .03 * q) / .34); p = p.lerp(ps, s_); j.set(Matrix.Translation(p) @ E(0, 0, -14 + 260 * s_) @ E(-14, 0, 0) @ Matrix.Scale(1.0 - .75 * s_, 4) if v > 0 and s_ < 1 else HIDE)
        upd(); return dict(a=dict(c=M @ V((0, 0, 0)), head=M @ V((2, 0, .5)), d=V((-.4, -5.2, 2.8)), ps=ps, tail=M @ V((-3 if not f else -8, 0, .6)), top=M @ V((0, 0, 2.2))))
    return dict(cam=CH_, a={}, n=68, anim=an, amb=.34)

# ---------------- 9 수리온 바람 ----------------
def s_i9():
    Y = Yard(); tl, st, ld, rot, spn, du = Y.p; k = surion(); js = J(k["ac"]); rn = np.random.default_rng(12); t0 = .55 + 1.75 * (1 - np.arange(N_C) / N_C) + rn.uniform(-.12, .12, N_C); dr = rn.uniform(.75, 1.05, N_C); a0 = np.arctan2(ld[:, 1] - PCY, ld[:, 0] - PCX); r0 = np.hypot(ld[:, 1] - PCY, ld[:, 0] - PCX)
    def build(p, i):
        t = i / FPS; e = back(t / .5, 1.0); w = math.sin(t * 2.4); M = Matrix.Translation((-.55 + .25 * w, 6.4, 4.38 + 3.2 * (1 - e) + .14 * math.sin(t * 3.3) + 6 * ease((t - 3.2) / .8) ** 2)) @ E(0, 0, -36) @ E(0, 3, 0) @ E(3 * w, 0, 0) @ Matrix.Scale(.47, 4); js.set(M @ T3(.8, 0, -1.7)); k["rotor"].rotation_euler[2] = i * 1.25; k["trotor"].rotation_euler[1] = i * 1.1
        sh = clamp01((t - 3.12) / .26); Y.b.open(118 * (1 - sh * sh) if sh < 1 else 3 + 3 * math.sin(i * 2.4), .10 * abs(math.sin(i * 2.1)) if sh >= 1 else 0); Y.heap(1 - ease((t - .7) / 1.7) if t < 2.3 else 0); Y.stack(1, .07 + .93 * clamp01((t - 1.2) / 1.7))
        for q in range(N_C):
            u = (t - t0[q]) / dr[q]
            if u <= 0: fl = .05 * math.sin(t * 22 + q) * clamp01(t / .4); Y.c.put(q, cardM(ld[q] + np.array((0, 0, abs(fl))), rot[q] + np.array((fl * 3, fl * 2, 0))))
            elif u >= 1: Y.c.put(q, HIDE)
            else: v = u; a = a0[q] + 5.2 * v; r_ = r0[q] * (1 - v) + 1.35 * math.sin(math.pi * v); zt = 1.1 + 1.7 * (q % 7) / 6; z_ = ld[q][2] * (1 - v) + zt * v + 1.55 * math.sin(math.pi * v); y_ = PCY * (1 - v ** 3) + .9 * v ** 3; Y.c.put(q, Matrix.Translation((PCX + r_ * math.cos(a), min(y_ + r_ * .7 * math.sin(a), .9), z_)) @ eul(*(rot[q] + spn[q] * v)))
        for q in range(N_F): Y.c.put(N_C + q, HIDE)
        if t < 3.05: b = .06 * math.sin(i * 2.6); M2 = T3(1.75 - .15 * ease(t / 2), -1.75, 0) @ E(0, 0, -128); kk = pose(pel=(-.06, 0, .88), hip=(16, 0, 0), chest=(8, 0, 0), head=(-14, 0, 0), hl=(.10, .16, 1.80), hr=(.30, -.44, 1.30 + b), el=(0, 1, .2), er=(0, -1, -.2), gl=(0, -.6, 1), gr=(1, 0, .4), fl=(.24, .15, .09), fr=(-.24, -.15, .09))
        else: u = ease((t - 3.05) / .4); M2 = T3(1.6 - 1.5 * u, -1.75 + 1.59 * u, .02 + .25 * math.sin(math.pi * u)) @ E(0, 0, -128 + 38 * u); kk = push(t)
        person("sd", kk, SOL, ("belt",), M=M2, res=.013); upd(); return dict(a=dict(heli=M @ V((0, 0, 0)), nose=M @ V((4, 0, 0)), pile=V((PCX, PCY, 1.2)), door=V((0, .3, 1.8)), man=V((1.7, -1.75, 1.6))))
    return loop(60, build, CA_, a=dict(hz=HZ(CA_)), amb=.34)
SHOTS = dict(a=s_a, b=s_b9, c=s_c9, d=s_d9, m=s_m, s=s_s, f=s_f9, g=s_g9, h=s_h9, i=s_i9)
if __name__ == "__main__": main(SHOTS)
