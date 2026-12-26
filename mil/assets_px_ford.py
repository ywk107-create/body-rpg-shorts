"""MD155 전차 잠수도하 3D: K2(assets_px_lineage.k2) + 굵은 스노클 통, 강둑·강바닥, 물에 뜨는 장갑차(개략), 수룡(공개 사진 기준 개략), 잘라 본 차내. 앞 = +X, 단위 m, 수면 z = 0, 강바닥 z = -4.1.
스노클·차내·공기 길은 공개 사진과 제조사 설명(엔진에 공기를 공급)으로 그린 개략도. 부대 표지·번호 없음.
샷: a(강둑→풍덩 53) j(다음 전차가 내려옴 24) b(강바닥을 달림 60) c(뜨는 장갑차 밑으로 60) d(포탑까지 잠김 60) f(수면 위 통 60) g(단면: 공기 길 68, 앞이 왼쪽 → 2D에서 좌우를 뒤집는다) h(포구와 물고기 60) i(물에 뜨는 다리 장비에 실림 36) k(숨 참는 승무원 60, g처럼 뒤집는다)
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_ford.py 샷,샷 out/MD155/px3 [장번호]"""
from assets_px_lineage import *
from assets_px_gen import J, mv, grp
from assets_px_kslv import dots
from assets_px_sr71 import loop, seg, back
import px_fd_mat as FMT, px_stand_mat as GMS
S.M.update({k: c for k, (c, _) in {**GMS.NM, **FMT.NM}.items()})
WD = -4.1; F_ = 15

# ---------------- 전차 + 굵은 통 ----------------
TX, TY, TZ = -1.05, -.66, .97; TH = 2.95; TR = .40
def snorkel(par, x=TX, y=TY, z=TZ, h=TH, r=TR, cut=False):
    """사람이 들어갈 만큼 굵은 통: 세 토막 이음 고리 + 사다리 + 위쪽 테두리. cut=앞쪽 반을 떼어 속이 보임"""
    e = empty("snk", (x, y, z)); e.parent = par; n = 28
    def tb(nm, P, c):
        k = n // 2 + 1 if cut else n; a = lambda j: math.pi + math.pi * j / (n // 2) if cut else 6.28318 * j / n; v = [(q * math.cos(a(j)), q * math.sin(a(j)), zz) for zz, q in P for j in range(k)]
        return link(nm, v, [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(P) - 1) for j in range(k - 1 if cut else k)], c, par=e, smooth=True)
    tb("so", [(0, r * 1.30), (.10, r * 1.30), (.16, r * 1.02), (h, r)], "tub"); tb("si", [(h + .02, r * .86), (h * .5, r * .86), (0, r * .86)], "tubi" if not cut else "tubd")
    for q in (.36, .70): tb("rg", [(h * q - .07, r * .98), (h * q - .06, r * 1.16), (h * q + .06, r * 1.16), (h * q + .07, r * .98)], "tubd")
    tb("rt", [(h - .10, r * .98), (h - .08, r * 1.18), (h + .04, r * 1.18), (h + .04, r * .86)], "tubd")
    if not cut:
        for q in (.36, .70): [box("bt", (r * 1.17 * math.cos(a), r * 1.17 * math.sin(a), h * q), (.06, .06, .16), "steel", e, (0, 0, a), 0) for a in np.arange(10) * .628]
        for s in (-1, 1): rod("ld", (s * .15, -r * 1.22, .25), (s * .15, -r * 1.22, h - .05), .022, "rub", e, verts=6)
        [rod("ls", (-.15, -r * 1.22, .35 + .27 * k), (.15, -r * 1.22, .35 + .27 * k), .020, "rub", e, verts=6) for k in range(int((h - .4) / .27))]
    top = empty("top", (0, 0, h)); top.parent = e; return e, top
def ford():
    T = k2(); [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects) if o.name.split("~")[0].startswith("ant") and not o.name.startswith("antb")]
    T["snk"], T["top"] = snorkel(T["tur"]); return T
def bank(x): u = np.clip((np.asarray(x, float) + 9) / 16, 0, 1); return 1.3 - 5.4 * u * u * (3 - 2 * u)
def ride(T, x, y=0.0, lift=0.0, h=bank):
    a, b = float(h(x + 2.4)), float(h(x - 2.4)); put(T, x, y, 0, (a + b) / 2 + lift, math.degrees(math.atan2(b - a, 4.8)), x)
PT = lambda T: dict(top=W0(T["top"]), tur=W0(T["tur"]) + V((0, 0, .5)), muz=P0(T), nose=T["body"].matrix_world @ V((3.7, 0, .8)), rear=T["body"].matrix_world @ V((-3.8, 0, 1.0)), sb=W0(T["snk"]), wn=(q := T["body"].matrix_world @ V((3.7, 0, .8))) and V((q.x, q.y, 0)), wt=V((W0(T["snk"]).x, W0(T["snk"]).y, 0)))
def water(): link("water", [(-3000, -400, 0), (3000, -400, 0), (3000, 6000, 0), (-3000, 6000, 0)], [(0, 1, 2, 3)], "water")

# ---------------- 땅 ----------------
nz = lambda x, y, k, s: S.noise2(np.asarray(x) * k + 300, np.asarray(y) * k + 300, s) - .5
def shore(ny1=70, trees=True, seed=3):
    """내려가는 강둑(왼쪽) + 궤도 자국 길 + 갈대 + 뒤 언덕과 솔숲"""
    h = lambda x, y: bank(x) + .22 * nz(x, y, .5, 3) * (np.abs(np.asarray(y)) > 2.6) + np.clip((-10 - np.asarray(x) - .0) / 26, 0, 1) ** 1.3 * 9 * (np.clip((np.abs(np.asarray(y) - 2) - 5) / 12, 0, 1)) * (.7 + nz(x, y, .08, 6))
    c = lambda x, y: np.where((bank(x) < .30) | ((np.abs(np.asarray(y)) < 2.7) & (np.asarray(x) < -3)), np.where((np.abs(np.abs(np.asarray(y)) - 1.45) < .42) | (nz(x, y, .8, 9) > .10), 1, 0), np.where(nz(x, y, .5, 12) > .04, 3, 2))
    LD.ground(h, (-70, 40), (-45, ny1), (c, ["bed", "bedd", "bnk", "bnk2"]), 420, 420, px_=1.7, cx=-6); rn = random.Random(seed)
    P = [(x, y, float(h(x, y))) for x, y in ((rn.uniform(-14, -5.2), rn.uniform(3.2, 30) * rn.choice((1, 1, -1))) for _ in range(900))]; LD.tufts("rd", P, .75, "bnk", 6, seed, w=.02); LD.tufts("rd2", [(x, y, float(h(x, y))) for x, y in ((rn.uniform(-26, -9), rn.uniform(-26, 40)) for _ in range(900)) if abs(y) > 3], .45, "bnk2", 6, 5)
    [LD.stone(x, y, float(h(x, y)), r, 40 + k) for k, (x, y, r) in enumerate(((-5.2, 3.6, .55), (-6.0, -3.7, .45), (-4.6, 5.6, .7), (-7.5, 4.2, .35), (-4.8, -5.4, .6)))]
    if trees: [LD.pine(x, y, float(h(x, y)) - .1, rn.uniform(5, 9), 300 + k % 9, c="leafb" if k % 3 else "bnk2") for k, (x, y) in enumerate((rn.uniform(-46, -15), rn.uniform(-34, 60)) for _ in range(64)) if abs(y - 1) > 5]
    return h
def farbank(y0=34, x0=-90, x1=90, seed=8):
    h = lambda x, y: -1 + np.clip((np.asarray(y) - y0) / 5, 0, 1) * 2 + np.clip((np.asarray(y) - y0 - 4) / 34, 0, 1) ** 1.2 * 12 * (.8 + nz(x, y, .05, 4)); LD.ground(h, (x0, x1), (y0, y0 + 50), (lambda x, y: np.where(np.asarray(y) < y0 + 4.5, 0, np.where(nz(x, y, .3, 12) > .05, 2, 1)), ["bed", "bnk", "bnk2"]), 260, 120, name="fbk")
    rn = random.Random(seed); [LD.pine(x, y, float(h(x, y)) - .1, rn.uniform(4, 7), 300 + k % 9, c="leafb" if k % 3 else "bnk2") for k, (x, y) in enumerate((rn.uniform(x0, x1), rn.uniform(y0 + 6, y0 + 34)) for _ in range(90))]
def riverbed(x0=-40, x1=60, y0=-2.9, y1=17, prof_=None, seed=4, big=True):
    """잘라 본 강바닥: 앞은 흙 단면, 위는 모래·자갈·물풀"""
    b = prof_ or (lambda x: np.zeros(np.shape(x)) + WD); h = lambda x, y: b(x) + .16 * nz(x, y, .7, 3) * (np.abs(np.asarray(y)) > 2.4) + np.clip((np.asarray(y) - 6) / 11, 0, 1) ** 1.5 * (1.4 + 1.6 * nz(x, y, .16, 7))
    LD.ground(h, (x0, x1), (y0, y1), (lambda x, y: np.where((np.abs(np.abs(np.asarray(y)) - 1.45) < .34) | (nz(x, y, .8, 9) > .08), 1, 0), ["bed", "bedd"]), 420, 130, px_=1.0, name="rb"); xs = np.linspace(x0, x1, 420)
    zz = np.asarray(h(xs, xs * 0 + y0)); n = len(xs); mesh("cutf", [(x, y0, z) for x, z in zip(xs, zz)] + [(x, y0, z - 14) for x, z in zip(xs, zz)], [(i, i + n, i + n + 1, i + 1) for i in range(n - 1)], "soilc"); rn = random.Random(seed)
    [LD.stone(x, y0 - .02, float(b(x)) - d, r, 60 + k % 7) for k, (x, d, r) in enumerate((rn.uniform(x0, x1), rn.uniform(.5, 5), rn.uniform(.12, .34)) for _ in range(int((x1 - x0) * 1.1)))]
    for k in range(int((x1 - x0) * .55)): x, y = rn.uniform(x0, x1), rn.uniform(3.0, 13); LD.stone(x, y, float(h(x, y)), rn.uniform(.2, .8 if big else .4), 80 + k % 9)
    LD.tufts("wd", [(x, y, float(h(x, y))) for x, y in ((rn.uniform(x0, x1), rn.uniform(2.9, 9)) for _ in range(int((x1 - x0) * 4)))], .95, "weed", 5, 3, w=.035, lean=(.5, 0)); LD.tufts("wd2", [(x, y0 + .15, float(h(x, y0 + .15))) for x in (rn.uniform(x0, x1) for _ in range(int((x1 - x0) * 1.3)))], .42, "weed", 5, 4, w=.03, lean=(.5, 0)); return h
def ell(nm, M, s, c, n=14, m_=9): u = [(math.sin(math.pi * i / m_) * math.cos(6.28318 * j / n), math.sin(math.pi * i / m_) * math.sin(6.28318 * j / n), math.cos(math.pi * i / m_)) for i in range(m_ + 1) for j in range(n)]; return mesh(nm, [M @ V((a * s[0], b * s[1], c_ * s[2])) for a, b, c_ in u], [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(m_) for j in range(n)], c, True)
def fish(p, yaw, t, k=1.0, c="fsh", pit=0.0):
    """동글동글한 물고기: 몸·꼬리·지느러미·점 눈"""
    M = T3(*p) @ E(0, 0, yaw) @ E(0, pit, 0) @ Matrix.Scale(k, 4); w = .16 * math.sin(t * 11); ell("fb", M, (.34, .13, .20), c); ell("fw", M @ T3(.10, 0, -.05), (.20, .135, .13), "xwh")
    for z in (-1, 1): mesh("ft", [M @ V(q) for q in ((-.28, 0, 0), (-.52, w, .20 * z), (-.44, w * .7, 0), (-.28, .03, 0), (-.52, w + .03, .20 * z), (-.44, w * .7 + .03, 0))], [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2)], c)
    mesh("fd", [M @ V(q) for q in ((.10, 0, .17), (-.14, 0, .32), (-.18, 0, .15), (.10, .03, .17), (-.14, .03, .32), (-.18, .03, .15))], [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2)], c)
    for s in (-1, 1): ell("fe", M @ T3(.21, s * .095, .05), (.052, .035, .052), "xwh", 10, 6); ell("fp", M @ T3(.225, s * .122, .05), (.030, .02, .032), "rub", 8, 5)

# ---------------- a·j: 강둑을 달려 내려와 풍덩 ----------------
CA = ((15.5, -10.2, 3.6), (-1.2, -.4, 1.0), 33)
def ax(t): return -7.4 + 6.6 * t - (max(0, t - 1.0) ** 2) * 1.15
def plunge(ts):
    def f():
        shore(); farbank(46, -50, 70); water(); T = ford(); keepall()
        def build(p, i):
            t = ts[i]; x = ax(t); ride(T, x); aim(T, 0, 2.0 + 1.2 * math.sin(t * 5)); upd(); w = ease(seg(t, -.6, 2.6)); w2 = ease(seg(t, .9, 3.4)); cam = ((15.5, -10.2, 3.6 - .5 * w), (-3.4 + 5.4 * w + 4.6 * w2, -.6 + .2 * w, 2.5 - .5 * w), 34); return dict(a=dict(PT(T), hz=HZ(cam)), cam=cam)
        return loop(len(ts), build, CA, a={}, amb=.36)
    return f

# ---------------- b: 강바닥을 달린다 ----------------
def side(c, l, f): return ((c[0], c[1], c[2]), (l[0], l[1], l[2]), f)
def s_b():
    riverbed(-34, 40); T = ford(); keepall()
    for k in range(9): q = .4556 * k; rod("gp", (3.6, 3.4, WD + q), (3.6, 3.4, WD + q + .4556), .13, "boxr" if k % 2 else "xwh", verts=12)
    [box("gt", (3.6, 3.38, z), (.9, .2, .10), "gyel", None, bevel=0) for z in (WD + .02, 0)]; ball("gb", (3.6, 3.4, .22), .26, "gyel", seg=16); keepall()
    def build(p, i):
        t = i / F_; x = -12.5 + 11.7 * ease(seg(t, -.8, 3.6)); put(T, x, 0, 0, WD, .5 * math.sin(t * 9), x); upd(); w = ease(seg(t, .3, 3.2)); cam = side((-3.0 + 2.4 * w, -17.5 + 1.2 * w, -.9), (-2.8 + 2.4 * w, 0, -1.75), 25); [fish((9 - 2.6 * t + k * .9, 4.5 + k * .5, -1.6 - .5 * (k % 2) + .1 * math.sin(t * 3 + k)), 180, t + k, .9, "fsh" if k % 2 else "fshb") for k in range(4)]
        return dict(a=dict(PT(T), wl=V((x, 0, 0)), far=V((0, 9000, 0)), g0=V((3.6, 3.3, WD)), g1=V((3.6, 3.3, 0))), cam=cam)
    return loop(60, build, side((-2, -17, -1), (-2, 0, -1.7), 25), a={}, amb=.42)

# ---------------- c: 뜨는 장갑차 밑으로 ----------------
def apc():
    """물에 뜨는 궤도 장갑차(특정 기종 아님): 뱃머리처럼 들린 앞, 물막이 판, 작은 포탑"""
    r = empty("apc", (0, 0, 0)); c = "mustard"; TK.track("apc", r, 5.6, 1.12, 5, .30, body=c); prof("ah", [(3.0, .95), (3.2, 1.25), (2.2, 1.78), (-2.9, 1.86), (-3.05, .55), (2.2, .50)], 0, 1.75, c, r); prof("as", [(2.9, .98), (3.0, 1.25), (2.1, 1.76), (-2.9, 1.84), (-2.98, .92)], 0, 2.8, c, r); box("wv", (3.02, 0, 1.75), (.08, 2.3, .95), "rub", r, (0, R(18), 0), .02); cyl("at", (-.1, 0, 2.05), .75, .42, c, "Z", r, 22, .55); rod("ag", (.4, 0, 2.08), (2.5, 0, 2.18), .05, "rub", r)
    for s in (-1, 1): box("sk", (-.1, s * 1.42, .95), (5.4, .06, .36), c, r, bevel=.02); [box("sj", (-2 + k * .95, s * 1.46, .95), (.04, .03, .34), "rub", r, bevel=0) for k in range(5)]; cyl("al", (3.0, s * .95, 1.42), .10, .08, "lampo", "X", r, 12)
    return r
def s_c():
    riverbed(-34, 44); T = ford(); A_ = apc(); keepall()
    def build(p, i):
        t = i / F_; x = -9.5 + 9.8 * ease(seg(t, -.6, 3.7)); put(T, x, 0, 0, WD, .5 * math.sin(t * 9), x); ay = 5.3; axx = 4.6 - 4.4 * ease(seg(t, -.2, 3.8)); bob = .12 * math.sin(t * 3.4); A_.location = (axx, ay, -1.32 + bob); A_.rotation_euler = (R(1.6 * math.sin(t * 2.6)), R(-2.0 + 2.6 * math.sin(t * 3.1)), R(180)); upd(); w = ease(seg(t, 0, 3.6)); cam = side((-.6 + .6 * w, -17.2, -.55), (-.6 + .6 * w, 0, -1.55), 25)
        return dict(a=dict(PT(T), wl=V((0, 0, 0)), wa=V((axx, ay, 0)), apc=V((axx, ay, 1.0 + bob)), a0=V((axx - 3, ay, 0)), a1=V((axx + 3, ay, 0)), far=V((0, 9000, 0))), cam=cam)
    return loop(60, build, side((-2, -17, -1), (-2, 0, -1.7), 25), a={}, amb=.42)

# ---------------- d: 포탑까지 잠긴다 ----------------
def s_d():
    riverbed(-26, 40, prof_=bank, big=False); T = ford(); keepall()
    def build(p, i):
        t = i / F_; x = -3.4 + 10.2 * ease(seg(t, -.5, 3.5)); ride(T, x); aim(T, 0, 3 + 2 * ease(seg(t, 0, 2))); upd(); z = float(bank(x)); w = ease(seg(t, -.3, 3.4)); c = V((x + 7.2 - 1.6 * w, -10.6, -.45 - .25 * w)); l = V((x + .9, 0, -.25 - 1.15 * w)); cam = (tuple(c), tuple(l), 25); return dict(a=dict(PT(T), wl=V((x, -1.2, 0)), far=V((x - 2000, 9000, 0)), eng=T["body"].matrix_world @ V((-2.6, -1.0, 1.55))), cam=cam)
    return loop(60, build, side((-2, -17, -1), (-2, 0, -1.7), 25), a={}, amb=.42)

# ---------------- f: 수면 위에 남은 통 ----------------
def s_f():
    water(); farbank(30, -70, 90); T = grp(lambda: snorkel(None, 0, 0, -1.6, TH, TR)); B = grp(lambda: snorkel(None, 0, 0, -1.6, TH, TR)); keepall()
    def build(p, i):
        t = i / F_; x = 1.5 * t; T.set(T3(x, 0, .05 * math.sin(t * 4))); B.set(T3(x - 6.4, 4.6, .05 * math.sin(t * 4 + 1))); z = -1.6 + TH + .05 * math.sin(t * 4); u = back(seg(t, 2.15, 2.6)); w = ease(seg(t, 0, 3.4)); a = R(-62 + 16 * w); d = 6.4 - 1.5 * w; cam = ((x + d * math.cos(a), d * math.sin(a), 1.75 + .15 * w), (x - .05, 0, .80 + .55 * w), 31); A_ = dict(top=V((x, 0, z)), mid=V((x, -TR, z - .7)), wl=V((x, -TR, 0)), wb=V((x - 6.4, 4.6, 0)), topb=V((x - 6.4, 4.6, z)))
        if u > .02:
            s_ = math.sin(t * 9); q = person("cm", pose(hl=(.12, .34, 1.52 + .10 * s_), hr=(.20, -.20, 1.02), el=(0, 1, .2), er=(0, -1, -.4), gl=(0, .2, 1), gr=(1, 0, .2), head=(-4, 5 * s_, 0)), dict(SOLD, size=.86), ("vest",), M=T3(x, 0, z - 1.72 + .96 * u) @ E(0, 0, -58), res=.012); A_["head"] = q["head"]
        return dict(a=A_, cam=cam)
    return loop(60, build, ((3, -5, 1.7), (0, 0, .7), 31), a=dict(hz=V((0, 9000, 0))), amb=.38)

# ---------------- g: 단면 — 공기가 엔진까지 ----------------
CG = ((.02, 13.9, 2.65), (.02, 0, 2.45), 27); GX = -1.0; GH = 2.75
PA = [V(q) for q in ((GX, -.1, 5.4), (GX, -.1, 4.6), (GX, -.1, 3.2), (GX, .05, 2.35), (GX - .25, .45, 1.95), (-1.55, .75, 1.62), (-2.15, .85, 1.42), (-2.75, .95, 1.12))]
def along(P, u):
    D_ = [0]
    for a, b in zip(P, P[1:]): D_.append(D_[-1] + (b - a).length)
    s_ = u * D_[-1]
    for k in range(len(P) - 1):
        if s_ <= D_[k + 1] or k == len(P) - 2: f = (s_ - D_[k]) / (D_[k + 1] - D_[k]); return P[k].lerp(P[k + 1], f), (P[k + 1] - P[k]).normalized()
def arrow(p, d, k, c="airc"):
    q = d.to_track_quat("X", "Y").to_matrix().to_4x4(); M = Matrix.Translation(p) @ q @ Matrix.Scale(k, 4); n = 12; v = [M @ V((.20, 0, 0))] + [M @ V((-.04, .16 * math.cos(6.28318 * j / n), .16 * math.sin(6.28318 * j / n))) for j in range(n)] + [M @ V((x, .07 * math.cos(6.28318 * j / n), .07 * math.sin(6.28318 * j / n))) for x in (-.04, -.24) for j in range(n)]
    mesh("aw", v, [(0, 1 + j, 1 + (j + 1) % n) for j in range(n)] + [tuple(range(1, 1 + n))[::-1]] + [(1 + n + j, 1 + 2 * n + j, 1 + 2 * n + (j + 1) % n, 1 + n + (j + 1) % n) for j in range(n)] + [tuple(range(1 + 2 * n, 1 + 3 * n))], c)
def s_g():
    a0 = TK.inside(TK.KB, "k2", ground=False); br_ = TK.breech(None, .72, TK.BZ + .02); TK.gun("bar", (g := empty("g", (2.0, 0, TK.BZ + .02))), 6.6, "k2", -.6, evac=.40); box("mn", (2.2, 0, TK.BZ), (.8, .8, .56), "k2")
    [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects) if o.name.split("~")[0].split(".")[0] in ("eng", "ec", "ep")]
    TK.crew("gn", .35, .30, .74, hz=.52, reach=.40, size=.62); TK.seat(.30, .30, .70); TK.crew("cm", -.55, -.60, 1.02, hz=.55, look=10, size=.62); TK.seat(-.60, -.60, .96)
    e, top = snorkel(None, GX, -.1, 2.42, GH, .46, cut=True); e.rotation_euler[2] = 0
    x, y = np.linspace(-26, 26, 200), None; LD.ground(lambda a, b: np.zeros(np.shape(a)) + .10 * nz(a, b, .7, 3) + np.clip((-np.asarray(b) - 3) / 10, 0, 1) ** 1.4 * 1.8, (-26, 26), (-16, 2.9), (lambda a, b: np.where(nz(a, b, .8, 9) > .08, 1, 0), ["bed", "bedd"]), 260, 120, px_=1.0, name="rb"); mesh("cutf", [(-26, 2.9, .02), (26, 2.9, .02), (26, 2.9, -14), (-26, 2.9, -14)], [(0, 1, 2, 3)], "soilc"); rn = random.Random(4); [LD.stone(rn.uniform(-9, 9), 2.92, -rn.uniform(.5, 5), rn.uniform(.12, .34), 60 + k % 7) for k in range(26)]; [LD.stone(rn.uniform(-9, 9), rn.uniform(-9, -3.5), .15, rn.uniform(.3, .8), 80 + k % 9) for k in range(9)]; LD.tufts("wd", [(rn.uniform(-10, 10), rn.uniform(-9, -3), .1) for _ in range(90)], .95, "weed", 5, 3, w=.035, lean=(.5, 0))
    def eng():
        box("eg", (0, 0, 0), (1.30, 1.5, .74), "engm", None, bevel=.05); [box("hd", (-.42 + .42 * k, .45, .43), (.32, .5, .16), "steel", None, bevel=.03) for k in range(3)]; [cyl("cyl", (-.42 + .42 * k, .60, .56), .07, .14, "rub", "Z", None, 10) for k in range(3)]; torus("fr", (.18, .78, .0), .30, .04, "steel", None, (R(90), 0, 0)); [box("fn", (-.42, .77, -.22 + .11 * k), (.40, .04, .05), "rub", None, bevel=0) for k in range(5)]
    G_ = grp(eng); fan = grp(lambda: ([box("bl", (.14 * math.cos(q), 0, .14 * math.sin(q)), (.24, .05, .11), "gyel", None, (R(20), -q, 0), 0) for q in np.arange(4) * 1.5708], cyl("hb", (0, .01, 0), .07, .08, "steel", "Y", None, 12))); keepall()
    def build(p, i):
        t = i / F_; k = ease(seg(t, 1.9, 2.5)); j = (.010 + .012 * k) * math.sin(t * 60); G_.set(T3(-2.92, .10, 1.10 + j)); fan.set(T3(-2.74, .90, 1.10 + j) @ E(0, 40 * t + 620 * max(0, t - 1.9) * k, 0)); L_ = 1.02 * ease(seg(t, .25, 2.2))
        for n in range(12):
            u = (n / 12 + t * .30) % 1
            if u < L_: q, d = along(PA, u); arrow(q + V((0, .35, 0)), d, 1.0 if u < .93 else (1 - u) / .07 + .05)
        for n in range(5):                                          # 승무원 쪽으로 갈라지는 바람
            u = (n / 5 + t * .42) % 1
            if t > 1.5: q, d = along([V((GX + .2, .4, 2.05)), V((-.35, .5, 1.95)), V((.45, .55, 1.80)), V((1.6, .55, 1.50))], u); arrow(q, d, .55 * min(1, 6 * (1 - u), 6 * u) + .02)
        A_ = {f"k{m_}": V((a, 1.15, b)) for m_, (a, b) in enumerate(TK.KB)}; A_.update(ti=V((GX - .46, 0, 2.42)), tj=V((GX + .46, 0, 2.42)), tk=V((GX + .46, 0, 2.42 + GH)), tl=V((GX - .46, 0, 2.42 + GH)), wl=V((0, 1.2, 4.35)), eng=V((-2.92, .9, 1.45)), top=V((GX, 0, 2.42 + GH)), crew=V((-.55, -.3, 1.95)), drv=V((2.1, 0, 1.6)), far=V((0, -9000, 0)), bed=V((0, 2.9, 0))); return dict(a=A_)
    return loop(68, build, CG, a={}, sun=(-.62, 1.0, .30), amb=.44)

# ---------------- h: 포구와 물고기 ----------------
def s_h():
    riverbed(-24, 44, y0=-7.5); T = ford(); keepall()
    def build(p, i):
        t = i / F_; x = .55 * t; put(T, x, 0, 0, WD, .3 * math.sin(t * 7), x); aim(T, 0, 1.5 + .8 * math.sin(t * 1.7)); upd(); m_ = P0(T); w = ease(seg(t, .1, 3.6)); cam = (tuple(m_ + V((3.0 - .7 * w, -5.3 + 1.2 * w, .75))), tuple(m_ + V((.10 + .10 * w, 0, -.05))), 30)
        q = ease(seg(t, .35, 1.6)); q2 = ease(seg(t, 2.5, 2.8)); fp = m_ + V((2.9 - 2.35 * q + .55 * q2, -.35 + .33 * q, .55 - .52 * q + .05 * math.sin(t * 5))); fish(tuple(fp), 176 + 10 * math.sin(t * 3), t * (1 + q2), 1.15, "fsh", 0)
        q = ease(seg(t, 1.0, 2.2)); fish(tuple(m_ + V((-3.4 + 2.3 * q, -.05, 1.8 - 1.36 * q + .04 * math.sin(t * 6)))), 8 + 8 * math.sin(t * 2), t + 1, .95, "fshb", 8 * (1 - q)); [fish(tuple(m_ + V((-2 + 1.3 * t + .7 * k, 3 + .5 * k, .9 + .35 * (k % 2)))), 0, t + k, 1.0, "fshb" if k % 2 else "fsh") for k in range(3)]
        return dict(a=dict(PT(T), fs=fp, bar=m_ + V((-1.8, 0, 0)), wl=V((x, 0, 0))), cam=cam)
    return loop(60, build, side((-2, -17, -1), (-2, 0, -1.7), 25), a={}, amb=.44)

# ---------------- k: 물속 차 안, 숨 참는 승무원 ----------------
CKK = ((-.16, 7.6, 2.0), (-.16, 0, 1.92), 43)
def s_k():
    TK.inside(TK.KB, "k2", ground=False); TK.breech(None, 1.05, TK.BZ + .02); TK.gun("bar", (g := empty("g", (2.0, 0, TK.BZ + .02))), 6.6, "k2", -.6, evac=.40); box("mn", (2.2, 0, TK.BZ), (.8, .8, .56), "k2"); snorkel(None, GX, -.1, 2.42, GH, .46); TK.seat(-.80, .20, .86); TK.seat(.42, .30, .80)
    LD.ground(lambda a, b: np.zeros(np.shape(a)) + .10 * nz(a, b, .7, 3) + np.clip((-np.asarray(b) - 3) / 10, 0, 1) ** 1.4 * 1.8, (-26, 26), (-16, 2.9), (lambda a, b: np.where(nz(a, b, .8, 9) > .08, 1, 0), ["bed", "bedd"]), 260, 120, px_=1.0, name="rb"); mesh("cutf", [(-26, 2.9, .02), (26, 2.9, .02), (26, 2.9, -14), (-26, 2.9, -14)], [(0, 1, 2, 3)], "soilc"); rn = random.Random(4); [LD.stone(rn.uniform(-5, 5), 2.92, -rn.uniform(.4, 3), rn.uniform(.10, .26), 60 + k % 7) for k in range(16)]; LD.tufts("wd", [(rn.uniform(-8, 8), rn.uniform(-9, -3), .1) for _ in range(90)], .95, "weed", 5, 3, w=.035, lean=(.5, 0)); keepall()
    def build(p, i):
        t = i / F_; A_ = {}
        for nm, x, y, z, ph, lk in (("cm", -.75, .25, .96, 0, 66), ("gn", .48, .38, .88, .9, 74)):
            pf = .5 + .5 * math.sin(t * 5.2 + ph); sh = .012 * math.sin(t * 34 + ph) * seg(t, 1.6, 3.4)
            q = TK.crew(nm, x + sh, y, z, hz=.40, reach=.34, look=lk + 8 * math.sin(t * 2.4 + ph), size=.98, nod=-4); hd = V(q["head"]); A_[nm] = hd + V((0, 0, .34)); a_ = R(90 - 4); f = V((math.cos(R(lk)), math.sin(R(lk)), 0)); sd = V((-f.y, f.x, 0))
            for s_ in (-1, 1): ell("ck", Matrix.Translation(hd + f * .150 + sd * (.135 * s_) + V((0, 0, -.075))), (.098 + .030 * pf,) * 3, "skind")
        A_.update({f"k{m_}": V((a, 1.15, b)) for m_, (a, b) in enumerate(TK.KB)}); A_.update(ti=V((GX - .5, 0, 2.42)), tj=V((GX + .5, 0, 2.42)), wl=V((0, 1.2, 4.35)), bed=V((0, 2.9, 0))); return dict(a=A_)
    return loop(60, build, CKK, a={}, sun=(-.62, 1.0, .30), amb=.46)

# ---------------- i: 물에 뜨는 다리 장비(수룡, 공개 사진 기준 개략) ----------------
CI = ((19.5, -19.0, 8.4), (0, -.2, .9), 31)
def rig(x, s):
    """도하 장비 한 대(길이 방향 Y): 가운데는 길, s쪽 끝에 유리창 큰 조종석, 반대쪽 끝은 갑판과 작은 크레인"""
    c = "leo"; w = 4.3; box("rd", (x, 0, .34), (w - .08, 4.9, .92), c, None, bevel=.05); [box("tr", (x + q, sy * 1.3, .815), (.10, 1.0, .05), "pontd", None, bevel=0) for q in np.arange(-1.8, 1.9, .45) for sy in (-1, 1)]; [box("cb", (x, sy * 2.35, .90), (w - .1, .12, .20), "gyel", None, bevel=0) for sy in (-1, 1)]
    for sy in (-1, 1):
        P = [(sy * 2.4, .72), (sy * 6.4, .72), (sy * 7.0, .25), (sy * 6.1, -.5), (sy * 2.4, -.5)]; n = 5; link("hu", [(x + e * 1.45, y, z) for e in (-1, 1) for y, z in P], [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i_, i_ + n, (i_ + 1) % n + n, (i_ + 1) % n) for i_ in range(n)], c); [cyl("wh", (x + e * 1.52, sy * 4.6, .02), .62, .30, "rub", "X", None, 20) for e in (-1, 1)]; [cyl("whh", (x + e * 1.66, sy * 4.6, .02), .28, .06, "steel", "X", None, 14) for e in (-1, 1)]
        [rod("rp", (x + e * 1.35, sy * q, .72), (x + e * 1.35, sy * q, 1.55), .035, "steel", verts=6) for e in ((-1,) if x < 0 else (1,) if x > 0 else ()) for q in (3.0, 4.6, 6.2)]; [rod("rr", (x + e * 1.35, sy * 3.0, z), (x + e * 1.35, sy * 6.2, z), .03, "steel", verts=6) for e in ((-1,) if x < 0 else (1,) if x > 0 else ()) for z in (1.55,)]
    box("cab", (x, s * 5.5, 1.32), (2.3, 1.5, 1.2), c, None, bevel=.10); box("cw", (x, s * 6.27, 1.45), (1.9, .06, .62), "glass", None, bevel=0); [box("cs", (x + e * 1.17, s * 5.55, 1.5), (.05, 1.0, .5), "glass", None, bevel=0) for e in (-1, 1)]; rod("cr", (x + .6, -s * 3.4, .75), (x + .6, -s * 3.4, 2.1), .10, "steel"); rod("cr2", (x + .6, -s * 3.4, 2.1), (x + .2, -s * 5.6, 2.7), .07, "gyel")
def s_i():
    shore(); farbank(46, -60, 90); water(); T = k2()
    def f():
        [rig(x, s_) for x, s_ in ((-4.4, 1), (0, -1), (4.4, 1))]
        for e in (-1, 1): link("rm", [(e * 6.5, y, z) for y in (-2.1, 2.1) for z in (.78, .40)] + [(e * 9.6, y, z) for y in (-2.1, 2.1) for z in (1.25, 1.08)], [(0, 2, 6, 4), (1, 5, 7, 3), (0, 4, 5, 1), (2, 3, 7, 6), (4, 6, 7, 5)], "leo"); [box("rt", (e * (6.9 + .5 * k), 0, .87 + .08 * k), (.08, 4.0, .05), "pontd", None, bevel=0) for k in range(5)]
    FR = grp(f); upd(); camoall(FR.r, ("leo", "k2", "gdark"), 9, ("hu", "cab", "rd", "rm")); keepall()
    def build(p, i):
        t = i / F_; x = 1.0 + 2.1 * t; z = .10 + .06 * math.sin(t * 3.1); M = T3(x, 0, z) @ E(1.0 * math.sin(t * 2.6), 0, 0) @ E(0, .8 * math.sin(t * 2.1), 0); FR.set(M); put(T, x - .4, 0, 0, z + .80, .8 * math.sin(t * 2.1), 0); A_ = {}
        for nm, px_, py_, yw in (("c0", -2.9, -3.6, -70), ("c1", 5.6, -3.6, -30)):
            s_ = math.sin(t * 7 + px_); q = person(nm, pose(hl=(.16, .36, 1.0), hr=(.26, -.30, 1.50 + .12 * s_), el=(0, 1, -.4), er=(0, -1, .2), gl=(1, 0, 0), gr=(0, 0, 1), head=(-4, 3 * s_, 0)), dict(SOLD, size=1.15), ("vest",), M=M @ T3(px_, py_, .72) @ E(0, 0, yw), res=.018)
        upd(); w = ease(seg(t, 0, 2.4)); cam = ((x + 18.0 - 1.4 * w, -18.4 + 1.0 * w, 7.6 - .5 * w), (x - .2, -.6, 1.3), 32); A_.update(tur=W0(T["tur"]) + V((0, 0, .8)), rg=M @ V((0, -6.9, .3)), hz=HZ(cam)); A_.update({f"w{k}": M @ V((-6.5 + 13 * k / 9, -7.0 if k % 3 else -7.1, -z)) for k in range(10)}); A_.update({f"b{k}": M @ V((6.9 + 0 * k, -6 + 1.5 * k, -z)) for k in range(9)}); return dict(a=A_, cam=cam)
    return loop(36, build, CI, a={}, amb=.38)
SHOTS = dict(k=s_k, a=plunge([i / 15 for i in range(53)]), j=plunge([-1.6 + i / 15 for i in range(24)]), b=s_b, c=s_c, d=s_d, f=s_f, g=s_g, h=s_h, i=s_i)
if __name__ == "__main__": main(SHOTS)
