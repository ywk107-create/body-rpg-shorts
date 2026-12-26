"""MD156 위장크림 3D: 캐릭터 머리(코·광대·턱이 살짝 나온 전용 얼굴, 칠한 자리를 면마다 바꾼다), 양쪽 색이 다른 스틱, 덤불, 세면장 거울.
칠하는 자리(미군 교육 자료): 이마·코·광대·턱 = 진한 색 / 눈 주위·턱 밑 = 연한 색. 스틱 크기·얼굴 비율은 개략, 상표·부대 표지 없음.
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_cream.py 샷,샷 out/MD156/px3 [장번호]"""
from assets_px_people import *
import assets_px_land as LD, assets_px_doll as DD
from px_cream_mat import NM
S.M.update({k: c for k, (c, _) in NM.items()})
HZ = lambda cam: (lambda a, b: V((a.x + (b.x - a.x) * 9000, a.y + (b.y - a.y) * 9000, a.z)))(V(cam[0]), V(cam[1]))
U = DD.U0; F = 15
class Grp:
    def __enter__(s): s.b = set(bpy.data.objects); return s
    def __exit__(s, *e):
        bpy.context.view_layer.update(); s.o = [(o, o.matrix_world.copy()) for o in bpy.data.objects if o not in s.b]
        for o, _ in s.o: o["keep_"] = 1
    def set(s, M):
        for o, w in s.o: o.matrix_world = M @ w
    def show(s, on=True):
        for o, _ in s.o: o.hide_render = not on
sg = lambda t, a, b: max(0., min(1., (t - a) / (b - a)))

# ---------------- 얼굴 ----------------
I4 = Matrix.Identity(4)
def _hd(p):
    e = lambda c, r: ell(p, T3(*c), r); d = smin(e((0, 0, .02), (.232, .238, .215)), e((.012, 0, -.065), (.208, .214, .155)), .06)
    d = smin(d, e((.176, 0, .052), (.052, .135, .034)), .05)                                   # 이마
    for s in (1, -1): d = smin(d, e((.150, s * .134, -.112), (.056, .054, .038)), .035)          # 광대
    d = smin(d, e((.176, 0, -.176), (.050, .060, .032)), .035)                                 # 턱
    for s in (1, -1): d = -smin(-d, e((.246, s * .084, -.044), (.046, .056, .044)), .022)        # 눈 자리는 들어간다
    return d
ZD = dict(fore=((0, .088), (.172, .054)), chL=((.146, -.116), (.062, .040)), chR=((-.146, -.116), (.062, .040)), chin=((0, -.178), (.078, .030)), nose=((0, -.098), (.050, .040)))
ZL = dict(eyL=((.086, -.040), (.078, .060)), eyR=((-.086, -.040), (.078, .060)))
class Face:
    def __init__(s, name="hd", hair="hair"):
        B = ((-.30, -.30, -.27), (.32, .30, .28)); s.k = 0
        with Grp() as s.g:
            s.o = nets(name + "f", _hd, *B, "fsk", .0042); s.o.data.materials.append(m("crd")); s.o.data.materials.append(m("crl"))
            s.n = nets(name + "n", lambda p: ell(p, T3(.232, 0, -.096), (.038, .040, .032)), (.17, -.06, -.15), (.29, .06, -.04), "fsk", .0045)
            s.e = [nets(f"{name}e{y}", lambda p, y=y: ell(p, T3(-.01, y * .235, -.03), (.036, .024, .046)), (-.07, y * .235 - .05, -.10), (.05, y * .235 + .05, .04), "fsk", .006) for y in (1, -1)]
            for o in (s.n, *s.e): o.data.materials.append(m("crd")); o.data.materials.append(m("crl"))
            nets(name + "h", lambda p: np.maximum(np.maximum(_hd(p) - .016 - .012 * vn(p / np.array([.040, .022, .040])), -_hd(p) - .02), np.where(p[..., 0] > .03, .128 + .016 * np.sin(p[..., 1] / .020) - .9 * np.clip(np.abs(p[..., 1]) - .15, 0, 1) * 2.2, .02 - .19 * np.clip((.03 - p[..., 0]) / .14, 0, 1)) - p[..., 2]), *B, hair, .007)
        s.eye = []
        for y in (.084, -.084):
            with Grp() as g:
                nets(f"{name}y{y}", lambda p, y=y: np.maximum(_hd(p) - .008, np.sqrt(((p[..., 1] - y) / .024) ** 2 + ((p[..., 2] + .044) / .037) ** 2) * .02 - .02 + 9 * (p[..., 0] < 0)), (.12, y - .05, -.10), (.27, y + .05, .02), "eye", .0045)
                nets(f"{name}g{y}", lambda p, y=y: np.maximum(_hd(p) - .013, np.sqrt(((p[..., 1] - y - .008) / .0095) ** 2 + ((p[..., 2] + .029) / .011) ** 2) * .02 - .02 + 9 * (p[..., 0] < 0)), (.12, y - .03, -.06), (.27, y + .04, .0), "cream", .0035)
            s.eye.append(g)
        me = s.o.data; c = np.zeros(len(me.polygons) * 3); me.polygons.foreach_get("center", c); s.c = c.reshape(-1, 3); s.nz = vn(s.c / .020) - .5; s.nz2 = vn(s.c / .009 + 7) - .5; s.fr = s.c[:, 0] > .02
    def at(s, y, z):
        """얼굴 겉면의 (y, z) 자리"""
        d = (s.c[:, 1] - y) ** 2 + (s.c[:, 2] - z) ** 2 + 9 * (s.c[:, 0] < 0); return V(s.c[int(d.argmin())])
    def paint(s, st, wipe=None):
        """st: 자리별 0~1(fore·nose·chL·chR·chin·eyL·eyR·under·rest·all). wipe=e: 옆으로 쓸어 가며 다 칠한 얼굴로(y > e인 쪽)"""
        y, z = s.c[:, 1], s.c[:, 2]; ix = np.zeros(len(y), int); al = st.get("all", 0)
        def zone(c, r, u): d = np.sqrt(((y - c[0]) / r[0]) ** 2 + ((z - c[1]) / r[1]) ** 2) + s.nz * .42 + s.nz2 * .18; a = ((y - c[0]) / r[0] + 1) / 2 * .80 + .20 * (((z - c[1]) / r[1] + 1) * 1.5 % 1); return s.fr & (d < 1) & (a <= u * 1.02)
        g = lambda k: max(al, st.get(k, 0))
        if g("rest") > 0: d = np.minimum(np.hypot(np.abs(y) - .084, z + .044), np.abs(z + .24)); ix[(d + s.nz * .05 < g("rest") * .60) & ((z < .16) | ~s.fr)] = 2
        ix[(z < -.186 + .012 * s.nz) & (s.c[:, 0] > -.12) & (((y / .2) + 1) / 2 <= g("under") * 1.02)] = 2
        for k, (c, r) in ZL.items(): ix[zone(c, r, g(k))] = 2
        for k, (c, r) in ZD.items(): ix[zone(c, r, g(k))] = 1
        nn, ee = (1 if g("nose") > .45 else 0), (1 if g("rest") > .6 else 0)
        if wipe is not None: f = y < wipe; full = s.full(); ix = np.where(f, ix, full); q = np.zeros(len(s.n.data.polygons) * 3); s.n.data.polygons.foreach_get("center", q); nn = (q.reshape(-1, 3)[:, 1] >= wipe).astype(int)
        me = s.o.data; me.polygons.foreach_set("material_index", ix.astype(int)); me.update()
        s.n.data.polygons.foreach_set("material_index", np.broadcast_to(nn, len(s.n.data.polygons)).astype(int)); s.n.data.update()
        for j, o in enumerate(s.e): v = ee if wipe is None else int((1, -1)[j] * .235 >= wipe); o.data.polygons.foreach_set("material_index", [v] * len(o.data.polygons)); o.data.update()
    def full(s):
        if not hasattr(s, "_f"): s.paint(dict(all=1)); q = np.zeros(len(s.c), int); s.o.data.polygons.foreach_get("material_index", q); s._f = q
        return s._f
    def put(s, Mh, blink=0.0):
        M = Mh @ Matrix.Scale(U, 4); s.g.set(M)
        for j, e in enumerate(s.eye): B = T3(0, 0, -.044 * 1) @ Matrix.Diagonal((1, 1, max(.10, 1 - blink), 1)) @ T3(0, 0, .044); e.set(M @ B)
    def show(s, on): s.g.show(on); [e.show(on) for e in s.eye]
CUT = ("head", "legs", "boot0", "boot1")
def mh(ps, w, M): return DD.doll("q_", ps, w, (), M, cut=("head", "legs", "boot0", "boot1", "top", "hand0", "hand1"))["Mh"]

# ---------------- 스틱 ----------------
SL = .150                                                                                # 반 길이(만화 크기)
def crayon(name, s, c): nets(name, lambda p: np.maximum(cone(p, (s * (SL - .06), 0, 0), (s * (SL - .012), 0, 0), .0205, .0205), (p @ np.array([s * .85, 0, .52])) - SL * .86), *((-SL - .02, -.03, -.03), (0, .03, .03)) if s < 0 else ((0, -.03, -.03), (SL + .02, .03, .03)), c, .0035)
def stick(name="sk", k=1.0):
    """양 끝 색이 다른 원통. +X 끝 = 연한 색, -X 끝 = 진한 색"""
    with Grp() as g:
        rod(name + "b", (-.088, 0, 0), (.088, 0, 0), .0275, "tub", None, 22); rod(name + "m", (-.012, 0, 0), (.012, 0, 0), .0300, "tubb", None, 22)
        for s in (1, -1): rod(f"{name}r{s}", (s * .080, 0, 0), (s * .092, 0, 0), .0300, "steel", None, 22); rod(f"{name}i{s}", (s * .090, 0, 0), (s * .104, 0, 0), .0235, "steel", None, 20)
        crayon(name + "l", 1, "crl"); crayon(name + "d", -1, "crd")
    return g
def xaxis(o, d, roll=0):
    """+X축이 d를 보게 o에 놓는 행렬"""
    M = V(d).to_track_quat("X", "Z").to_matrix().to_4x4(); M.translation = V(o); return M @ E(roll, 0, 0)

# ---------------- 배경 ----------------
def leaves(name, c, r, seed, n=900, cols=("lfa", "lfb", "lfc"), size=.075, face=None):
    """잎을 하나하나 붙인 덤불"""
    rn = random.Random(seed)
    for j, col in enumerate(cols):
        vs, fs = [], []
        for _ in range(n // len(cols)):
            a, b = rn.uniform(0, 6.283), math.asin(rn.uniform(-.35, 1)); d = V((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))); k = rn.uniform(.72, 1.06) - .10 * (j == 2); p = V((c[0] + d.x * r[0] * k, c[1] + d.y * r[1] * k, c[2] + d.z * r[2] * k)); s_ = size * rn.uniform(.6, 1.25)
            u = (d.cross(V((rn.uniform(-1, 1), rn.uniform(-1, 1), rn.uniform(-1, 1))))).normalized(); w = d.cross(u); t = (u + d * rn.uniform(-.1, .7)).normalized(); i = len(vs); vs += [p, p + t * s_ * .5 + w * s_ * .30, p + t * s_ * 1.1, p + t * s_ * .5 - w * s_ * .30]; fs.append((i, i + 1, i + 2, i + 3))
        mesh(f"{name}{j}", vs, fs, col)
def tent(x, y, r=0, k=1.0):
    M = T3(x, y, 0) @ E(0, 0, r) @ Matrix.Scale(k, 4); w = lambda *v: M @ V(v)
    mesh(f"tn{x}", [w(-1.6, -1.5, 0), w(1.6, -1.5, 0), w(1.6, 0, 2.0), w(-1.6, 0, 2.0), w(1.6, 1.5, 0), w(-1.6, 1.5, 0)], [(0, 1, 2, 3), (3, 2, 4, 5)], "canopy"); mesh(f"tf{x}", [w(1.58, -1.45, 0), w(1.58, 1.45, 0), w(1.58, 0, 1.96)], [(0, 1, 2)], "canopy2"); mesh(f"td{x}", [w(1.62, -.45, 0), w(1.62, .45, 0), w(1.62, 0, 1.45)], [(0, 1, 2)], "gun")
    for s in (1, -1): rod(f"tr{x}{s}", w(1.6, 0, 2.0), w(2.6, s * 1.4, 0), .02, "cream")
def yard(seed=4, near=-1.2):
    rn = random.Random(seed); LD.ground(lambda X, Y: .10 * S.noise2(X * .6 + 9, Y * .6 + 9, seed), (-60, 8), (-40, 40), "lfb"); LD.tufts("tf", [(rn.uniform(-9, near), rn.uniform(-4, 4), .03) for _ in range(170)], .20, "lfa", 8, seed)
    tent(-6.5, 2.7, 12); tent(-8.6, -2.6, -14)
    for i, (x, y, h) in enumerate(((-12, -5.5, 6), (-14, -1.4, 7.4), (-13, 1.2, 6.6), (-12, 5.4, 6.2), (-16, 3.4, 8))): LD.pine(x, y, 0, h, 20 + i, "lfa")
    for i in range(7): rod(f"fp{i}", (-4.4, -3 + i, -.1), (-4.4, -3 + i, .95), .05, "wood"); [rod(f"fr{i}{z}", (-4.4, -3 + i, z), (-4.4, -2 + i, z + .02), .032, "wood") for z in (.45, .80)]

# ---------------- 칠하는 병사(장면 1·3·4) ----------------
AX = V((.72, -.60, -.38)).normalized()                                                   # 얼굴 → 스틱 꼬리 쪽(머리 기준)
def sweep(f, c, r, u):
    """칠하는 자리 위를 왔다 갔다 하는 스틱 끝"""
    y = c[0] - r[0] * .8 + r[0] * 1.6 * u; z = c[1] + r[1] * .45 * math.sin(u * 9); return f.at(y, z)
def painter(n, t0, plan, cam, wear=None):
    """plan(t) → dict(head=(°,°,°), st=칠한 정도, tip=(머리 기준 점) 또는 None, end='l'|'d', hr=손 자리(머리 기준), blink, stick=행렬 또는 None)"""
    yard(); f = Face(); sk = stick(); w = dict(hat="hair", **(wear or {})); lens = {}
    def build(p, i):
        t = t0 + i / F; q = plan(t, f); ps = pose(head=q["head"], hl=(.05, .27, .84), chest=q.get("chest", (3, 0, 0))); H = mh(ps, w, I4); L_ = lambda v: H @ (V(v) * U)
        tip = q.get("tip"); ax = q.get("ax", AX); g = L_(tip) + (H.to_3x3() @ ax) * .155 * 1.25 if tip is not None else L_(q["hr"])
        r = person("s", DD.reach(ps, I4, hr=g), w, (), cut=CUT, res=.012); f.put(H, q.get("blink", 0)); f.paint(q["st"]); s_ = 1 if q.get("end", "l") == "l" else -1; h = r["hr"]
        if q.get("stick") is not None: sk.set(q["stick"](h, L_))
        elif tip is not None: P_ = L_(tip); sk.set(xaxis(P_ + (h - P_).normalized() * SL * 1.25, (P_ - h) * s_) @ Matrix.Scale(1.25, 4))
        else: sk.set(xaxis(h, H.to_3x3() @ V((.25, .35, 1)) * s_) @ Matrix.Scale(1.25, 4))
        a = {k: L_(f.at(*c)) for k, (c, _) in {**ZD, **ZL}.items()}; a.update(head=r["head"], hr=h, under=L_((.13, 0, -.215)), tip=L_(tip) if tip is not None else h); return dict(a=a)
    return loop(n, build, cam, a=dict(hz=HZ(cam)))
mix = lambda a, b, u: tuple(x + (y - x) * u for x, y in zip(a, b))
blk = lambda t, *ts: max([0] + [1 - abs(t - q) / .10 for q in ts if abs(t - q) < .10])
HC = 1.19                                                                                # 머리 가운데 높이(시험에서 확인)
C1 = ((3.35, .25, HC + .10), (0, .02, HC + .065), 72)
TC = .52                                                                                 # 스틱이 손에 잡히는 때
def p1(t, f):
    up = (.32, -.19, -.17); e1, e2 = ease(sg(t, 1.05, 1.60)), ease(sg(t, 1.95, 2.50)); st = dict(eyR=e1, eyL=e2); q = dict(st=st, end="l", blink=max(blk(t, -.5, 2.9), .75 * (1.0 < t < 1.7) * 0), head=(-6 + 6 * sg(t, .3, .7), 4 * math.sin(t * 2), -10 + 10 * sg(t, .2, .8)))
    if t < .85:
        g = up if t < TC else mix(up, (.33, -.20, -.10), ease(sg(t, TC, .85))); dz = -.05 * math.exp(-(t - TC) * 9) * math.cos((t - TC) * 26) if t > TC else 0; q["hr"] = (g[0], g[1], g[2] + dz)
        if t < TC:
            v = TC - t
            def fly(h, L_, v=v): return Matrix.Translation(h + V((.55 * v + .10 * v * v, 1.02 * v, .58 * v + .06 * v * v))) @ E(0, 0, 90) @ E(0, 760 * v, 0) @ E(0, -60, 0) @ Matrix.Scale(1.25, 4)
            q["stick"] = fly
        return q
    c1, c2 = ZL["eyR"], ZL["eyL"]
    A = sweep(f, c1[0], c1[1], e1) + V((0, 0, -.02)); B = sweep(f, c2[0], c2[1], e2) + V((0, 0, -.02)); off = AX * .12 * (1 - ease(sg(t, .85, 1.05))) + AX * .06 * math.sin(math.pi * sg(t, 1.60, 1.95)) + AX * .16 * ease(sg(t, 2.55, 2.9)); q["tip"] = A.lerp(B, ease(sg(t, 1.60, 1.95))) + off
    if t > 2.9: q["head"] = (q["head"][0], q["head"][1], 12 * math.sin((t - 2.9) * 6))
    return q
def s_a(): return painter(53, 0, p1, C1)
def s_j(): return painter(16, -16 / F, p1, C1)
C3 = ((3.05, -.35, HC + .16), (0, .0, HC + .055), 72)
SEQ = (("fore", .15, .85), ("nose", 1.05, 1.45), ("chR", 1.65, 2.05), ("chL", 2.20, 2.60), ("chin", 2.80, 3.30))
def p3(t, f):
    st = {k: ease(sg(t, a, b)) for k, a, b in SEQ}; pts = []
    for k, a, b in SEQ: c, r = ZD[k]; pts.append((a, b, sweep(f, c, r, st[k]) if k != "nose" else V((.268, 0, -.092 + .02 * math.sin(t * 20)))))
    j = max([0] + [i for i, q in enumerate(pts) if t >= q[0]]); tip = pts[j][2]
    if t > pts[j][1] and j + 1 < len(pts): u = ease(sg(t, pts[j][1], pts[j + 1][0])); tip = tip.lerp(pts[j + 1][2], u) + AX * .06 * math.sin(math.pi * u)
    if t > 3.3: tip = tip + AX * .15 * ease(sg(t, 3.3, 3.7))
    return dict(st=st, tip=tip, end="d", blink=blk(t, 1.25, 3.6), head=(2 - 8 * sg(t, .1, .6) + 6 * sg(t, .9, 1.3) - 10 * sg(t, 2.6, 3.0), 3 * math.sin(t * 2), 7 * math.sin(t * 1.7)))
def s_c(): return painter(60, 0, p3, C3)
C4 = ((3.05, .75, HC - .18), (0, .01, HC + .055), 72)
def p4(t, f):
    d = {k: 1 for k in ZD}; a, b, c = ease(sg(t, .25, .85)), ease(sg(t, 1.05, 1.65)), ease(sg(t, 2.0, 2.7)); st = dict(d, eyR=a, eyL=b, under=c, rest=ease(sg(t, 2.9, 3.9)))
    A, B = [sweep(f, *ZL[k], u) + V((0, 0, -.015)) for k, u in (("eyR", a), ("eyL", b))]; Cc = V((.11 + .03 * math.sin(c * 9), -.12 + .24 * c, -.222)); tip = A.lerp(B, ease(sg(t, .85, 1.05))) + AX * .06 * math.sin(math.pi * sg(t, .85, 1.05)); ax = AX
    if t > 1.65: u = ease(sg(t, 1.65, 2.0)); tip = B.lerp(Cc, u) + AX * .10 * math.sin(math.pi * u) + AX * .18 * ease(sg(t, 2.75, 3.1)); ax = AX.lerp(V((.62, -.45, -.64)), u).normalized()
    up = ease(sg(t, 1.6, 2.0)) * (1 - ease(sg(t, 2.8, 3.2))); return dict(st=st, tip=tip, ax=ax, end="l", blink=blk(t, 1.85, 3.5), head=(2 - 26 * up, 9 * ease(sg(t, 3.1, 3.5)) * math.sin(t * 3), 5 * math.sin(t * 1.6)))
def s_d(): return painter(68, 0, p4, C4)

# ---------------- 스틱 확대(장면 2) ----------------
def bhand(name, s, sleeve=True):
    """장갑손 + 소매(화면 밖까지). s=+1 오른쪽에서 뻗은 손. 원점 = 쥔 자리, 팔은 +Y*s 쪽으로"""
    with Grp() as g:
        nets(name, lambda p: smin(smin(cone(p, (0, 0, -.005), (.0, s * .07, .01), .062, .056), cone(p, (.045, -s * .030, .030), (.052, s * .02, .050), .026, .028), .02), smin(cone(p, (.050, -s * .035, -.020), (.055, s * .02, -.02), .025, .026), cone(p, (.040, -s * .030, -.060), (.045, s * .02, -.055), .024, .026), .008), .016), (-.10, -.12, -.12), (.12, .16, .12), "skind", .0055)
        nets(name + "s", lambda p: cone(p, (0, s * .13, .015), (-.10, s * .75, -.02), .078, .105) - .012 * vn(p / .05), (-.25, min(s * .02, s * .9), -.16), (.12, max(s * .02, s * .9), .16), "uni", .011); nets(name + "c", lambda p: np.maximum(cone(p, (0, s * .10, .014), (-.01, s * .17, .012), .086, .088), np.abs(s * p[..., 1] - .135) - .020), (-.11, min(s * .05, s * .22), -.10), (.11, max(s * .05, s * .22), .12), "uni2", .008)
    return g
C2 = ((2.75, -.10, 1.92), (0, 0, .945), 68)
def s_b(n=68):
    yard(9, -1.0); bx("crt", T3(-.06, 0, .70), (.34, .62, .14), "wood", .02)
    for i in range(5): bx(f"cl{i}", T3(-.06 - .27 + .135 * i, 0, .848), (.060, .63, .010), "wood", .004)
    for y in (-.42, .42): bx(f"cb{y}", T3(.285, y, .70), (.012, .035, .145), "steel", .004)
    M0 = T3(-.24, .27, .92); nets("hlm", lambda p: np.maximum(ell(p, M0, (.17, .15, .13)), .88 - p[..., 2]) - .004 * vn(p / .03), (-.45, .05, .84), (.0, .50, 1.10), "helm", .009); [bx(f"nt{i}", T3(-.24, -.26, .872 + .022 * i) @ E(0, 0, 8 * i), (.10, .075, .010), ("paper", "teal")[i % 2], .003) for i in range(3)]
    nets("btl", lambda p: smin(cone(p, (.17, -.30, .90), (.17, -.30, .97), .050, .046), cone(p, (.17, -.30, .97), (.17, -.30, 1.03), .022, .020), .02), (.10, -.37, .84), (.24, -.23, 1.07), "uni2", .006) if 0 else None; bx("pap", T3(.17, 0, .862) @ E(0, 0, 4), (.080, .22, .004), "paper", .001); [bx(f"cf{j}{y}", T3(.284, y, .70 + .095 * j), (.008, .205, .042), "wood", .006) for j in (-1, 0, 1) for y in (-.42, 0, .42)]; [rod(f"cn{j}{y}", (.29, y, .70 + .095 * j), (.302, y, .70 + .095 * j), .008, "steel") for j in (-1, 0, 1) for y in (-.56, -.28, -.16, .16, .28, .56)]; rod("ch1", (.30, -.10, .75), (.345, -.08, .69), .012, "cream"); rod("ch2", (.345, -.08, .69), (.345, .08, .69), .012, "cream"); rod("ch3", (.345, .08, .69), (.30, .10, .75), .012, "cream")
    sw = []
    for y, c in ((-.105, "crd"), (.105, "crl")):
        with Grp() as g: nets(f"sw{c}", lambda p: np.maximum(np.maximum(np.abs(p[..., 0]) - .040 - .020 * vn(p[..., 1:2] * np.array([[40., 40, 40]]) + 3), np.abs(p[..., 1]) - .078 - .02 * vn(p[..., :1] * np.array([[60., 60, 60]]) + 9)), np.abs(p[..., 2]) - .006), (-.07, -.11, -.01), (.07, .11, .01), c, .004)
        sw.append(g)
    k = 1.75; sk = stick(); z0 = .858 + .030 * k
    caps = []
    for s, c in ((1, "crl"), (-1, "crd")):
        with Grp() as g: rod(f"cap{s}", (s * .088, 0, 0), (s * .168, 0, 0), .0315, "tub", None, 22); rod(f"cpe{s}", (s * .160, 0, 0), (s * .172, 0, 0), .0335, c, None, 22); [rod(f"cpg{s}{j}", (s * (.100 + .012 * j), 0, 0), (s * (.105 + .012 * j), 0, 0), .0335, "tub", None, 22) for j in range(3)]
        caps.append(g)
    hs = [bhand("hA", 1), bhand("hB", -1)]
    def an(i):
        t = i / F; w = .025 * math.sin(t * 26) * sg(t, .35, .5) * (1 - sg(t, .95, 1.05)); u = out_c(sg(t, 1.02, 1.42)); roll = 200 * ease(sg(t, 1.7, 4.4)); B = T3(.02, 0, z0 + .008 * math.sin(t * 2.2) * 0) @ E(0, 0, 90)
        [g.set(T3(.17, 0, .869) @ E(0, 0, 4) @ T3(0, y, 0) @ T3(0, -.09, 0) @ Matrix.Diagonal((1, max(.001, ease(sg(t, t0, t0 + .45))), 1, 1)) @ T3(0, .09, 0)) for g, y, t0 in zip(sw, (-.105, .105), (1.75, 2.45))]; [g.show(t > t0) for g, t0 in zip(sw, (1.75, 2.45))]; sk.set(B @ E(roll * .0 + 8 * math.sin(t * 2), 0, 0) @ Matrix.Scale(k, 4)); a = {}
        for j, s in enumerate((1, -1)):
            inn = .26 * (1 - ease(sg(t, -.3, .32))); d = s * (.175 * u + w); lift = .20 * u; C = T3(.02 + .05 * u, d, z0 + lift) @ E(-s * 22 * u, 0, 0) @ E(0, 0, 90); caps[j].set(C @ Matrix.Scale(k, 4)); hs[j].set(T3(.05 + .05 * u, s * (.150 * k * 1.02 + inn) + d, z0 + lift + .015) @ E(-s * 22 * u, 0, 0) @ Matrix.Scale(.86, 4)); a["l" if s > 0 else "d"] = V((.06, s * SL * k * .82, z0 + .03))
        cl = ease(sg(t, 1.5, 3.8)); c0 = V(C2[0]).lerp(V((2.35, .12, 1.70)), cl); return dict(cam=(tuple(c0), (0, 0, C2[1][2] - .015 * cl), C2[2]), a=a)
    return dict(cam=C2, n=n, anim=an, a=dict(hz=HZ(C2)))
out_c = lambda u: 1 - (1 - u) ** 3

# ---------------- 덤불(장면 5·8) ----------------
def wood(seed=6):
    rn = random.Random(seed); LD.ground(lambda X, Y: .12 * S.noise2(X * .6 + 9, Y * .6 + 9, seed), (-60, 8), (-40, 40), "lfa"); LD.tufts("tf", [(rn.uniform(-7, 1.0), rn.uniform(-3, 3), .03) for _ in range(150)], .22, "lfb", 8, seed)
    for i in range(13): x, y = rn.uniform(-9, -3.0), rn.uniform(-4, 4); rod(f"tk{i}", (x, y, -.2), (x + rn.uniform(-.2, .2), y + rn.uniform(-.2, .2), 7), rn.uniform(.10, .20), "wood", .08, 9)
    for i, (x, y, r) in enumerate(((-3.2, -2.0, .9), (-3.6, .4, 1.0), (-3.0, 2.3, .95), (-5.2, -1.0, 1.4), (-5.4, 2.0, 1.4))): leaves(f"bb{i}", (x, y, r * .35), (r, r * 1.15, r), 40 + i, 700, ("lfc", "lfa", "lfc"), .17)
C5 = ((4.3, -.10, HC + .06), (0, .06, HC + .035), 62)
def s_e(n=68):
    """맨얼굴이 덤불 위로 쏙, 이마·코끝이 번쩍. 뒤 전우는 눈이 부셔 손으로 가린다"""
    wood(); f = Face(); leaves("bf", (.55, 0, .52), (.42, .95, .42), 7, 1500, size=.12); leaves("bg", (.30, -.62, .62), (.4, .42, .40), 8, 700, size=.12); leaves("bh", (.36, .66, .58), (.4, .42, .42), 9, 700, size=.12); w = dict(hat="hair")
    def build(p, i):
        t = i / F; up = 1 - (1 - sg(t, .1, .5)) ** 3; o = .05 * math.sin(math.pi * sg(t, .3, .62)); M = T3(0, -.17, -.55 * (1 - up) + o); ps = pose(head=(-4 + 3 * math.sin(t * 2), 6 * math.sin(t * 1.4), 8 * math.sin(t * 1.9)), chest=(3, 0, 0)); H = mh(ps, w, M); person("s", ps, w, (), M=M, cut=CUT, res=.013); f.put(H, blk(t, .9, 2.6)); f.paint({}); L_ = lambda v: H @ (V(v) * U)
        k = ease(sg(t, 1.25, 1.55)); M2 = T3(-1.0, .56, .06) @ E(0, 0, -14 - 6 * k); q = person("b", pose(head=(4 * k, 0, 10 * k), hr=mix((.05, -.27, .84), (.36, -.05, 1.62), k), er=(-.2, -1, .2)), dict(hat="helm", hatc="helm"), ("vest",), M=M2, cut=("legs", "boot0", "boot1"), res=.014)
        return dict(a=dict(fore=L_(f.at(.03, .085)), nose=L_((.268, .008, -.085)), chL=L_(f.at(.15, -.11)), bud=q["head"], head=H.translation))
    return loop(n, build, C5, a=dict(hz=HZ(C5)))
C8 = ((5.1, .075, HC + .05), (0, .075, HC + .05), 62)
def s_h(n=53):
    """덤불 속 두 얼굴: 화면 왼쪽 맨얼굴, 오른쪽 칠한 얼굴(머리에 꽂은 잎까지 똑같이)"""
    wood(8); fs = [Face("ha"), Face("hb")]; fs[0].paint({}); fs[1].paint(dict(all=1)); w = dict(hat="hair")
    leaves("bf", (.62, 0, .56), (.40, 1.0, .40), 17, 1700, size=.12); leaves("bg", (.34, -.80, .74), (.36, .34, .44), 18, 700, size=.12); leaves("bh", (.34, .80, .74), (.36, .34, .44), 19, 700, size=.12); leaves("bm", (.16, 0, .90), (.22, .11, .34), 20, 420, size=.10); leaves("bk", (-.75, 0, 1.1), (.4, 1.5, 1.05), 21, 2300, size=.14)
    tw = []
    for j in (0, 1):
        with Grp() as g: leaves(f"tw{j}", (-.02, 0, .15), (.17, .20, .12), 31, 100, size=.085)
        tw.append(g)
    def build(p, i):
        t = i / F; a = {}
        for j, s in enumerate((-1, 1)):
            M = T3(0, s * .335, -.10 - .10 * (1 - ease(sg(t, 0, .4)))); ps = pose(head=(2 * math.sin(t * 2), 4 * math.sin(t * 1.5), 9 * math.sin(t * 1.8))); H = mh(ps, w, M); person("ab"[j], ps, w, (), M=M, cut=CUT, res=.014); fs[j].put(H, blk(t, 1.2, 2.7)); tw[j].set(H @ Matrix.Scale(U, 4)); L_ = lambda v: H @ (V(v) * U); a.update({f"f{j}": L_(fs[j].at(.03, .085)), f"n{j}": L_((.268, .008, -.085)), f"h{j}": H.translation.copy()})
        return dict(a=a)
    return loop(n, build, C8, a=dict(hz=HZ(C8)))

# ---------------- 빛과 뒤집기(장면 6·7) ----------------
C6 = ((3.0, -.62, HC + .02), (0, .0, HC + .055), 72)
def light(d):
    for o in bpy.context.scene.objects:
        if o.type == "LIGHT" and not o.name.startswith("keep"): o.rotation_euler = V(d).to_track_quat("Z", "Y").to_euler()
SF, SU = (1.0, -.10, .22), (.36, .26, 1.15)                                                # 앞에서 비친 빛 → 위에서 비친 빛
def big(n, wipe, sun, cam=C6):
    wood(12); leaves("bk", (-1.5, 0, 1.0), (.5, 2.0, 1.2), 51, 1500, ("lfc", "lfa", "lfc"), .17); f = Face(); w = dict(hat="hair"); ps0 = lambda t: pose(head=(1.5 * math.sin(t * 1.6), 0, 5 * math.sin(t * 1.3)))
    def build(p, i):
        t, a = i / F, {}; light(sun(t)); tt = t if wipe is None else t + 68 / F; ps = ps0(tt); H = mh(ps, w, I4); person("s", ps, w, (), cut=CUT, res=.013); f.put(H, blk(t, 1.0, 3.3)); L_ = lambda v: H @ (V(v) * U); e = 1 if wipe is None else wipe(t); f.paint({}, e)
        a = {k: L_(f.at(*c)) for k, (c, _) in {**ZD, **ZL}.items()}; a.update(head=r_(H), under=L_((.13, 0, -.215)), e0=L_((.24, e, .10)), e1=L_((.24, e, -.2))); return dict(a=a)
    return dict(loop(n, build, cam, a=dict(hz=HZ(cam))), amb=.10, pow=4.2)
r_ = lambda H: H.translation.copy()
def s_f(): return big(68, None, lambda t: V(SF).lerp(V(SU), ease(sg(t, .5, 2.0))))
def wp(t): return .30 - .335 * ease(sg(t, .15, .80)) - .29 * ease(sg(t, 1.60, 2.10))
def s_g(): return big(60, wp, lambda t: V(SU))

# ---------------- 거울(장면 9) ----------------
C9 = ((3.3, .30, 1.60), (0, .06, 1.41), 60)
def s_i(n=32):
    """세면장 널벽 거울: 거울 속 얼굴(좌우가 뒤집힌 짝)이 고개를 돌려 본다. 앞에는 뒷머리"""
    yard(5, -3.0); x = 0; yw, z0, z1 = .40, .92, 1.72
    for j in range(17): y = -1.7 + .2125 * j; [bx(f"wl{j}{q}", T3(x, y, (a + b) / 2), (.03, .100, (b - a) / 2), "wood", .008) for q, (a, b) in enumerate(((0, z0), (z1, 2.9)) if abs(y) < yw + .08 else ((0, 2.9),))]
    for s in (1, -1): bx(f"fs{s}", T3(x + .04, s * (yw + .03), (z0 + z1) / 2), (.035, .040, (z1 - z0) / 2 + .07), "cream", .01); bx(f"ft{s}", T3(x + .04, 0, (z0 + z1) / 2 + s * ((z1 - z0) / 2 + .03)), (.035, yw + .07, .040), "cream", .01)
    bx("bak", T3(-1.35, 0, 1.3), (.02, 1.6, 1.4), "mir", 0); bx("slf", T3(.17, 0, .80), (.17, .62, .025), "wood", .008); rod("cup", (.20, .40, .825), (.20, .40, .97), .05, "steel", None, 16); rod("tb1", (.20, .39, .90), (.17, .47, 1.09), .009, "red"); rod("tb2", (.21, .41, .90), (.24, .34, 1.08), .009, "blue"); bx("sop", T3(.22, -.42, .85), (.05, .07, .022), "teal", .01); nets("twl", lambda p: rbox(p, T3(.07, -.86, 1.15), (.03, .16, .36), .02) - .012 * np.sin(p[..., 1] / .03), (-.02, -1.1, .7), (.16, -.62, 1.6), "red", .012); rod("twr", (.07, -1.08, 1.50), (.07, -.64, 1.50), .014, "steel")
    f = Face("ma"); f.paint(dict(all=1)); g = Face("mb"); g.paint(dict(all=1)); w = dict(hat="hair")
    def build(p, i):
        t = i / F; yaw = 22 * math.sin(t * 3.4) * (1 - sg(t, 1.6, 2.0)); tl = 6 * math.sin(t * 2.2); fw = T3(1.12, -.27, -.20); bk = T3(-.42, .06, .10)
        ps = pose(head=(-2, tl, yaw)); H = mh(ps, w, bk); person("s", ps, w, (), M=bk, cut=CUT, res=.014); f.put(H, blk(t, .9)); M2 = fw @ E(0, 0, 180); ps2 = pose(head=(-2, -tl, -yaw)); H2 = mh(ps2, w, M2); person("t", ps2, w, (), M=M2, cut=CUT, res=.014); g.put(H2)
        return dict(a=dict(mir=H.translation.copy(), back=H2.translation.copy()))
    return loop(n, build, C9, a=dict(hz=HZ(C9)))
SHOTS = dict(a=s_a, j=s_j, b=s_b, c=s_c, d=s_d, e=s_e, f=s_f, g=s_g, h=s_h, i=s_i)
if __name__ == "__main__": main(SHOTS)
