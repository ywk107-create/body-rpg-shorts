"""MD81 군견 후각 3D: 털 결이 살아 있는 개(특정 부대·견종 아님, 표식 없음) + 코 안 단면(개략).
머리 자리표: 앞=+X, 왼쪽=+Y, 두개골 중심이 원점. 털은 표면에서 뽑은 납작한 털끝 수천 개(fur)
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_k9.py 샷,샷 out/MD81/px3 [장번호]"""
from assets_px_subair import *
from px_k9_mat import KM
from px_gen_mat import GM
S.M.update({k: c for k, (c, _) in GM.items()})
S.M.update({k: c for k, (c, _) in KM.items()})
sm = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1)

# ---------------- 털 ----------------
def paint(o, fn, cols):
    """면마다 재질: fn(중심 (N,3)) → cols 번호"""
    me = o.data; n = len(me.polygons); c = np.zeros(n * 3); me.polygons.foreach_get("center", c); me.materials.clear(); [me.materials.append(m(q)) for q in cols]; me.polygons.foreach_set("material_index", fn(c.reshape(-1, 3)).astype(int)); me.update()
def fur(nm, o, n, ln, wd, flow_, fn, cols, seed=1, lift=.35, keep=None):
    """물체 o의 겉면에 털끝 n개. ln=길이(점→배열 함수도 됨), flow_(점)=눕는 방향, fn(점)=색 번호, keep(점)=남길 자리"""
    me = o.data; k = len(me.polygons); c, nn, ar = np.zeros(k * 3), np.zeros(k * 3), np.zeros(k); me.polygons.foreach_get("center", c); me.polygons.foreach_get("normal", nn); me.polygons.foreach_get("area", ar); c, nn = c.reshape(-1, 3), nn.reshape(-1, 3)
    if keep is not None: ar = ar * keep(c)
    rn = np.random.default_rng(seed); q = rn.choice(k, n, p=ar / ar.sum()); p, N = c[q], nn[q]; F = np.asarray(flow_(p), float) + rn.normal(0, .22, (n, 3)); F -= N * (F * N).sum(1)[:, None]; F /= np.linalg.norm(F, axis=1)[:, None] + 1e-9; W = np.cross(N, F); L_ = (ln(p) if callable(ln) else ln) * rn.uniform(.65, 1.35, n); w = wd * rn.uniform(.7, 1.3, n); up = lift * rn.uniform(.5, 1.5, n)
    A = lambda v: v[:, None]; b0, b1 = p - W * A(w) - N * .004, p + W * A(w) - N * .004; md = p + F * A(L_ * .5) + N * A(L_ * up * .75); tp = p + F * A(L_) + N * A(L_ * up * .55); ro = p + N * A(w * .9)
    vs = np.stack([b0, b1, ro, md, tp], 1).reshape(-1, 3); fs = []; col = fn(p).astype(int); alt = np.array([3, 0, 5 if len(cols) > 5 else 2, 2]); z_ = rn.random(n) < .24; col = np.where(z_, alt[col], col)      # 넷에 하나는 한 단계 짙은 가닥(그늘에서도 결이 보이게)
    j = np.arange(n) * 5
    for a, b, d in ((0, 2, 3), (2, 1, 3), (0, 3, 4), (3, 1, 4)): fs.append(np.stack([j + a, j + b, j + d], 1))
    f = np.concatenate(fs); cc = np.tile(col, 4); out = []
    for i, cn in enumerate(cols):
        g = f[cc == i]
        if len(g): u, iv = np.unique(g, return_inverse=True); out.append(mesh(f"{nm}{i}", vs[u].tolist(), iv.reshape(-1, 3).tolist(), cn))
    return out

# ---------------- 개 머리 ----------------
FUR = ("furt", "furl", "furk", "furd", "furt", "hairx")
MZ = [1.0]                                                                                         # 주둥이 두께 배수(단면 장면은 길이 보이게 두껍게)
def headsdf(p, jaw=0.0):
    d = ell(p, T3(0, 0, .02), (.262, .245, .225)); d = smin(d, ell(p, T3(-.12, 0, -.02), (.24, .235, .23)), .08)
    d = smin(d, cone(p, (.15, 0, -.050), (.53, 0, -.070), .158 * (1 + .30 * (MZ[0] - 1)), .100 * MZ[0]), .07)                                   # 주둥이
    for s in (1, -1): d = smin(d, ell(p, T3(.03, s * .150, -.10), (.15, .10, .13)), .05); d = smin(d, ell(p, T3(.185, s * .085, .135), (.055, .055, .030)), .035); d = smin(d, ell(p, T3(.47, s * .055, -.105), (.10, .062, .062)), .03)      # 볼·눈두덩·윗입술
    for s in (1, -1): d = np.maximum(d, -ell(p, T3(.232, s * .118, .068), (.040, .050, .046)))              # 눈 자리
    return d
def zone(p):
    """털 색: 0 황갈 1 밝은 크림 2 검은 얼굴 3 짙은 갈색"""
    x, y, z = p[:, 0], np.abs(p[:, 1]), p[:, 2]; n = vn(p / .045) - .5; o = np.zeros(len(p)); o[(z > .13 + .10 * n) & (x < .12)] = 3; o[(z < -.055 + .07 * n) & (x < .33)] = 1; o[(y > .165 + .05 * n) & (z < .04) & (x > -.10)] = 1
    o[(x > .285 + .10 * n) & (z > -.13 + .04 * n)] = 3; o[(x > .33 + .08 * n) & (z < -.095 + .05 * n)] = 2; o[(x > .50 + .05 * n)] = 2; o[((x - .232) ** 2 + (y - .118) ** 2 * .8 + (z - .068) ** 2 < .062 ** 2)] = 2; o[((x - .19) ** 2 + (y - .085) ** 2 + (z - .165) ** 2 < .040 ** 2)] = 1; return o
NK = T3(.575, 0, -.035) @ Matrix.Scale(1.16, 4) @ T3(-.575, 0, .035)                                   # 코는 만화처럼 조금 크게
def nose(nm, fl=(0., 0.), res=.0062, wet=True, M=None):
    """코끝: 오돌토돌한 가죽 + 콤마 모양 콧구멍 + 가운데 골. fl=(왼, 오른) 콧구멍 벌어짐 0~1"""
    c = T3(.600, 0, -.030)
    def f(p):
        d = smin(ell(p, c, (.070, .108, .070)), ell(p, T3(.575, 0, -.078), (.060, .062, .052)), .03)
        for i, s in enumerate((1, -1)): d = smin(d, ell(p, T3(.590, s * (.072 + .014 * fl[i]), -.036), (.058, .046 + .010 * fl[i], .050 + .010 * fl[i])), .018)
        cell = np.abs(np.sin(p[..., 1] / .0066 + 2.4 * vn(p / .022)) * np.sin(p[..., 2] / .0062 + p[..., 0] / .010 + 2.4 * vn(p / .024 + 5))); d = d - .0062 * cell
        for i, s in enumerate((1, -1)):
            k = 1 + .55 * fl[i]; a = np.array((.672, s * .045, -.028)); b = np.array((.640, s * (.098 + .010 * fl[i]), -.052)); q = cone(p, a, b, .0225 * k, .0100 * k); q = np.minimum(q, cone(p, a, (.55, s * .04, -.02), .020 * k, .014)); d = np.maximum(d, -q)
        return np.maximum(d, -(np.abs(p[..., 1]) - .0045 + 9 * np.maximum(0, .612 - p[..., 0]) + 6 * np.maximum(0, p[..., 2] + .022)))
    o = nets(nm, f, (.50, -.17, -.15), (.70, .17, .07), "nosel", res); hol = lambda p: np.min([cone(p, (.672, s * .045, -.028), (.640, s * (.098 + .010 * fl[i]), -.052), .0225 * (1 + .55 * fl[i]) + .0035, .0135 * (1 + .55 * fl[i])) for i, s in enumerate((1, -1))], 0); paint(o, lambda c: ((hol(c) < 0) & (c[:, 0] < .668)) | (np.abs(c[:, 1]) < .0045) & (c[:, 0] > .61) & (c[:, 2] < -.02), ("nosel", "nosein")); I_ = ell; [nets(f"{nm}i{s}", lambda p, s=s: I_(p, T3(.605, s * .058, -.034), (.030, .036, .024)), (.56, s * .058 - .05, -.075), (.65, s * .058 + .05, .01), "nosein", .010) for s in (1, -1)]
    if wet:
        for s, y in ((1, .040), (-1, -.066)): nets(f"{nm}w{s}", lambda p, y=y: ell(p, T3(.632, y, .020) @ E(0, 48, 0), (.016, .021, .010)), (.60, y - .03, -.01), (.67, y + .03, .05), "xwh", .005); dots(f"{nm}v{s}", [(.660, y + .022, .004)], .006, "xwh", 6, 4)
    G = (M or Matrix.Identity(4)) @ NK
    for q in bpy.data.objects:
        if q.name.startswith(nm): q.matrix_world = G @ q.matrix_world
    return o
def ear(s, tilt=0.0):
    M = T3(-.055, s * .148, .175) @ E(-s * (12 + tilt), -6, s * 24)
    def f(p, g=0.):
        q = loc(p, M); h = np.clip(q[..., 2] / .37, -.3, 1); w = .118 * np.sqrt(np.clip(1 - np.maximum(h, 0) ** 1.6, 0, 1)) + .002; return np.maximum(np.maximum(np.abs(q[..., 1]) - w - g, np.abs(q[..., 0] - 3.2 * q[..., 1] ** 2 + .02) - .017 - g), np.maximum(q[..., 2] - .37, -.10 - q[..., 2]))
    lo, hi = np.array((-.28, s * .20 - .24, .05)), np.array((.16, s * .20 + .24, .62)); o = nets(f"ear{s}", f, lo, hi, "furd", .011); nets(f"eari{s}", lambda p: np.maximum(np.abs(loc(p, M)[..., 1]) - .080 * np.sqrt(np.clip(1 - np.maximum(loc(p, M)[..., 2] / .30, 0) ** 1.5, 0, 1)), np.maximum(np.abs(loc(p, M)[..., 0] - 3.2 * loc(p, M)[..., 1] ** 2 - .004) - .008, np.maximum(loc(p, M)[..., 2] - .30, .0 - loc(p, M)[..., 2]))), lo, hi, "earp", .011)
    up = np.array(tuple(M.to_3x3() @ V((0, 0, 1)))); fr_ = np.array(tuple(M.to_3x3() @ V((1, 0, 0)))); fur(f"earf{s}", o, 900, .055, .008, lambda p: np.tile(up, (len(p), 1)), lambda p: np.where(vn(p / .04) > .62, 2, 3), FUR, 5 + s, .20, lambda c: 1.0 * ((loc(c, M)[..., 0] - 3.2 * loc(c, M)[..., 1] ** 2 < -.01) | (np.abs(loc(c, M)[..., 1]) > .075 * (1 - .6 * np.clip(loc(c, M)[..., 2] / .37, 0, 1)))))
def mouth(open_=0.0, tongue=False):
    J = T3(.12, 0, -.155) @ E(0, 3 + 22 * open_, 0); o = nets("jaw", lambda p: smin(cone(p, np.array(J @ V((0, 0, 0))), np.array(J @ V((.34, 0, .0))), .090, .056), cone(p, np.array(J @ V((-.05, .08, .03))), np.array(J @ V((-.05, -.08, .03))), .08, .08), .05), (-.05, -.2, -.42), (.56, .2, -.02), "furd", .012); paint(o, lambda c: np.where(c[:, 0] > .24, 0, 1), ("furk", "furl"))
    fur("jawf", o, 1500, .05, .0075, lambda p: np.tile((-1., 0, -.35), (len(p), 1)), lambda p: np.where(p[:, 0] > .25, 2, 1), FUR, 9, .25)
    if tongue: nets("tng", lambda p: rbox(p, J @ T3(.23, 0, .068), (.155, .046, .012), .012) + .004 * np.exp(-(loc(p, J)[..., 1] / .006) ** 2), (.1, -.09, -.34), (.56, .09, .02), "tongue", .010)
def flowdir(p):
    x, y, z = p.T; k = sm(x, .2, .45)[:, None]; a = np.stack([-np.ones(len(p)), np.sign(y) * (.35 + .6 * (z < 0)), .25 - .9 * (np.abs(y) > .12)], 1); b = np.stack([-np.ones(len(p)), np.sign(y) * .25, .05 - .5 * (z < -.08)], 1); return a * (1 - k) + b * k
def doghead(n=6500, open_=0.0, tongue=False, eyes=True, ln=1.0):
    """머리 전체(코끝 빼고). 털 길이는 주둥이로 갈수록 짧다"""
    o = nets("hd", headsdf, (-.42, -.32, -.30), (.68, .32, .30), "furt", .012); paint(o, lambda c: zone(c), FUR); fur("hf", o, n, lambda p: ln * (.085 - .055 * sm(p[:, 0], .05, .42) + .03 * ((np.abs(p[:, 1]) > .16) & (p[:, 2] < 0))), .0085, flowdir, zone, FUR, 2, .22, lambda c: 1.0 * (((c[:, 0] - .232) ** 2 + (np.abs(c[:, 1]) - .118) ** 2 + (c[:, 2] - .068) ** 2 > .040 ** 2) & (c[:, 0] < .575)))
    mouth(open_, tongue)
    for s in (1, -1):
        ear(s)
        if eyes: nets(f"ey{s}", lambda p, s=s: ell(p, T3(.212, s * .112, .068), (.038, .042, .042)), (.16, s * .112 - .06, .01), (.27, s * .112 + .06, .13), "eye", .007); nets(f"eg{s}", lambda p, s=s: ell(p, T3(.247, s * .112 - .014, .084), (.012, .012, .013)), (.225, s * .112 - .035, .06), (.27, s * .112 + .01, .11), "xwh", .004)
    for s in (1, -1): dots(f"wd{s}", [(.44 + .03 * (k % 3), s * (.098 - .004 * (k % 3)), -.075 - .022 * (k // 3)) for k in range(9)], .006, "gun", 5, 3); [tube(f"wk{s}{k}", curve([(.44 + .03 * (k % 3), s * .10, -.075 - .022 * (k // 3)), (.42 + .03 * (k % 3), s * .20, -.075 - .03 * (k // 3)), (.36 + .03 * (k % 3), s * .27, -.10 - .05 * (k // 3))], 10), .0028, "cream", 4) for k in range(0, 9, 2)]
def neck(n=5200, collar=True):
    """목·가슴 털 + 목줄(표식 없음)"""
    f = lambda p: smin(cone(p, (-.20, 0, -.08), (-.42, 0, -.62), .235, .30), ell(p, T3(-.40, 0, -.95), (.38, .36, .48)), .12); o = nets("nk", f, (-.95, -.50, -1.45), (.10, .50, .12), "furl", .025); zn = lambda p: np.where((np.abs(p[:, 1]) > .20 + .10 * (vn(p / .06) - .5)) | (p[:, 0] < -.40), 0, 1); paint(o, zn, FUR); fur("nkf", o, n, .13, .013, lambda p: np.tile((-.1, 0, -1.), (len(p), 1)) + np.stack([0 * p[:, 0], .3 * np.sign(p[:, 1]), 0 * p[:, 0]], 1), zn, FUR, 12, .22)
    if collar:
        C = Matrix.Translation((-.285, 0, -.315)) @ E(0, 24, 0); lathe("cl", C, [(.262, -.032), (.292, -.030), (.292, .030), (.262, .032)], "red", 48); lathe("cr", C @ T3(.285, 0, -.05) @ E(0, 90, 0), [(.030, -.008), (.046, -.008), (.046, .008), (.030, .008)], "steel", 20); bx("cb", C @ T3(.288, -.075, 0), (.012, .030, .040), "brass", .006)
def sniff(t, f=3.4): return max(0, math.sin(2 * pi * f * t)) ** .7                                            # 킁킁 한 번 = 0→1→0
def seq_(P, n, t, sp, seed, r, spread, on=1.0):
    """끝으로 갈수록 모이는 흐름(콧구멍으로 빨려 듦)"""
    P = np.asarray(P, float); G = np.random.default_rng(seed).random((n, 6)); o, q = [], []; s = np.linspace(0, 1, len(P))
    for g in G:
        u = ((g[0] + t * sp) % 1) ** 1.6
        if u > on: continue
        k = spread * (1 - u) ** 1.2 + .004; o.append([np.interp(u, s, P[:, j]) + (g[1 + j] - .5) * 2 * k for j in range(3)]); q.append(r * (.6 + .8 * g[4]) * (1 - .55 * u) * min(1, u * 14 + .15))
    return o, q

# ---------------- a: 킁킁 거대한 코 ----------------
CA = ((1.72, -.30, .03), (.22, .065, .075), 40); SUNR = (.75, -.72, .62)
SUNF = lambda cam: tuple(sunof(cam, 1.0, .75, .62))
def s_a(n=44):
    yard(-1.45, 3)
    with Grp() as g: doghead(9500); neck()
    def b(p, i):
        t = i / 12; s = sniff(t); M = T3(.035 * s + .02 * math.sin(t * 2), .012 * math.sin(t * 3.1), .012 * s) @ E(1.5 * math.sin(t * 2.3), -2.5 * s, 2.0 * math.sin(t * 1.7)); g.set(M); nose("ns", (s, s), M=M); S_ = []
        for k, (y, z, x) in enumerate(((-.50, -.24, .95), (-.52, .0, .90), (-.42, -.42, .90), (-.14, -.46, 1.0), (.14, -.46, .95), (.40, -.36, .90), (.48, -.10, .85), (.44, .12, .85))):
            sd = 1 if y > -.2 else -1; e = M @ V((.690, sd * .062, -.030)); a = V((x, y, z)); S_.append(seq_([a, a.lerp(e, .55) + V((.10, 0, -.04)), e], 15, t, 1.15, 30 + k, .0145, .11))
        merge("sc", "scent", *S_); return dict(a=dict(nose=M @ V((.66, 0, -.03)), nr=M @ V((.65, -.06, -.04)), gr=V((1.0, -.45, -.25)), eye=M @ V((.23, -.11, .07)), hz=HZ(CA)))
    return loop(n, b, CA, a={}, sun=SUNF(CA), amb=.30)

# ---------------- 배경·몸 ----------------
def yard(z=0.0, seed=4, x0=-9., far=True, near=2.4):
    """훈련장 풀밭: 두 가지 풀 + 울타리 + 소나무. 개가 +X를 볼 때는 카메라가 +X, 아니면 yardy"""
    turf(26, seed, z - .02); rn = random.Random(seed); P_ = [(rn.uniform(x0, near), rn.uniform(-4.5, 4.5), z) for _ in range(520)]; LD.tufts("tf", P_[:300], .17, "lawn", 8, seed); LD.tufts("tg", P_[300:], .14, "lawn2", 8, seed + 1)
    for i, (x, y, h) in enumerate(((-13, -6.5, 6), (-15, -2.6, 7), (-14, 2.4, 6.4), (-12.5, 6.2, 5.6))): LD.pine(x, y, z, h, 20 + i)
    for i in range(11): rod(f"fp{i}", (-6, -5 + i, z - .1), (-6, -5 + i, z + .85), .055, "wood"); [rod(f"fr{i}{q}", (-6, -5 + i, z + q), (-6, -4 + i, z + q + .02), .035, "wood") for q in (.38, .70)]
def yardy(seed=4, near=-2.2, w=6.5, step_=0.0, y1=3.4):
    """카메라가 -Y에 있을 때의 풀밭"""
    turf(26, seed, -.02); rn = random.Random(seed); P_ = [(rn.uniform(-w, w), rn.uniform(near, 8), 0) for _ in range(int(105 * w))]; LD.tufts("tf", P_[::2], .15, "lawn", 8, seed); LD.tufts("tg", P_[1::2], .13, "lawn2", 8, seed + 1)
    for i in range(int(w * 1.6)): LD.pine(-w * 1.6 + i * 2.05 + rn.uniform(-.5, .5), 12 + rn.uniform(-1, 2.5), 0, rn.uniform(4.6, 6.6), 20 + i)
    for i in range(int(2 * w) + 3): x = -w - 1 + i; rod(f"fp{i}", (x, y1, -.1), (x, y1, .85), .055, "wood"); [rod(f"fr{i}{q}", (x, y1, q), (x + 1, y1, q + .02), .035, "wood") for q in (.38, .70)]
def dogbody(M, sit=False, ph=0.0, H=None, tail=0.0, n=5200, vest="teal", seed=20):
    """몸통·다리·꼬리(머리 단위 자, 앞=+X, 땅 z=0). H=목이 닿을 머리 행렬. 옷은 무늬 없는 작업 조끼"""
    hd = np.array(tuple((H or T3(.95, 0, 1.75)) @ V((-.16, 0, -.10))))
    if sit: A_, B_, ra, rb = (.30, 0, 1.02), (-.42, 0, .44), .33, .36
    else: b_ = .025 * math.cos(4 * pi * ph); A_, B_, ra, rb = (.50, 0, 1.12 + b_), (-.68, 0, 1.10 + b_), .33, .275
    A_, B_ = np.array(A_), np.array(B_); G = []                                                          # 다리: (어깨, 무릎, 발목, 발, 굵기)
    for k, (fx, s) in enumerate(((1, 1), (1, -1), (0, 1), (0, -1))):
        if sit:
            if fx: G.append(((.34, s * .20, .95), (.38, s * .19, .50), (.42, s * .18, .10), (.52, s * .18, .055), (.135, .090, .070, .078)))
            else: G.append(((-.38, s * .24, .40), (.02, s * .33, .46), (-.22, s * .33, .10), (.08, s * .34, .055), (.24, .15, .075, .080)))
        else:
            u = (ph + (0 if (fx > 0) == (s > 0) else .5)) % 1; st = .34
            if u < .55: q = u / .55; dx, dz = st * (1 - 2 * q), 0
            else: q = (u - .55) / .45; dx, dz = st * (-1 + 2 * ease(q)), .20 * math.sin(pi * q)
            if fx: S_ = (.46, s * .19, 1.0); F_ = (.50 + dx, s * .17, .09 + dz); kn = tuple(bend(S_, F_, .50, .50, (-.5, 0, .1))[0])
            else: S_ = (-.62, s * .18, 1.0); F_ = (-.70 + dx, s * .17, .09 + dz); kn = tuple(bend(S_, F_, .50, .54, (1, 0, .1))[0]); 
            G.append((S_, kn, F_, (F_[0] + .10, F_[1], F_[2] - .035), (.17, .095, .066, .076) if fx else (.215, .115, .066, .076)))
    def f(p):
        d = cone(p, A_, B_, ra, rb); d = smin(d, cone(p, A_ + (.02, 0, .10), hd, .27, .215), .12)
        for S_, kn, F_, T_, w in G: d = smin(d, smin(cone(p, S_, kn, w[0], w[1]), cone(p, kn, F_, w[1], w[2]), .04), .06); d = smin(d, cone(p, F_, T_, w[2], w[3]), .03)
        return np.maximum(d, .004 - p[..., 2])
    o = nets("bd", f, (-1.25, -.62, 0), (1.35, .62, max(1.75, hd[2] + .25)), "furt", .030); ax = (A_ - B_) / np.linalg.norm(A_ - B_); up = np.array((-ax[2], 0, ax[0]))
    def zn(p):
        q = p - (A_ + B_) / 2; h = q @ up + .10 * (vn(p / .10) - .5); x = q @ ax; o_ = np.zeros(len(p)); o_[(h > .10) & (np.abs(x) < .72) & (p[:, 2] > .55)] = 2; o_[(h < -.16) & (p[:, 2] > .55)] = 1; o_[(p[:, 0] > hd[0] - .75) & (p[:, 2] > A_[2] + .12) & (h > .0)] = 3; o_[(p[:, 0] > A_[0] + .12) & (p[:, 2] > .8)] = 1; return o_
    paint(o, zn, FUR); fur("bf", o, n, .13, .013, lambda p: np.stack([-np.ones(len(p)) * np.where(p[:, 2] > .7, 1, .2), .15 * np.sign(p[:, 1]), np.where(p[:, 2] > .7, -.55, -1)], 1), zn, FUR, seed, .20, lambda c: 1.0 * (c[:, 2] > .16))
    r_ = B_ + np.array((-.22, 0, .10 if not sit else -.05)); sw = .35 * math.sin(tail); T_ = [(r_[0] - .13 * k, r_[1] + sw * (k / 6) ** 1.2, max(.10, r_[2] + (.02 * k if not sit else -.06 * k) + (.022 * k * k if not sit else .012 * k * k))) for k in range(7)]
    t_ = nets("tl", lambda p: np.min([cone(p, T_[k], T_[k + 1], .085 - .006 * k, .079 - .006 * k) for k in range(6)], 0), np.min(T_, 0) - .12, np.max(T_, 0) + .12, "furt", .028); fur("tlf", t_, 900, .15, .014, lambda p: np.tile((-1., 0, -.15), (len(p), 1)), lambda p: np.where(p[:, 2] > np.interp(-p[:, 0], [-q[0] for q in T_], [q[2] for q in T_]), 2, 0), FUR, seed + 3, .3)
    if vest:
        C_ = (A_ + B_) / 2; g = lambda p, a, b, t: np.maximum(np.maximum(cone(p, A_, B_, ra + t, rb + t), a - (p - C_) @ ax), (p - C_) @ ax - b)
        nets("vs", lambda p: g(p, -.16, .36, .055), (-.6, -.5, .3), (.9, .5, 1.75), vest, .028); nets("vt", lambda p: np.minimum(g(p, -.17, -.11, .068), g(p, .31, .37, .068)), (-.6, -.5, .3), (.9, .5, 1.75), "gun", .024); X_ = Matrix.Translation(tuple(C_ + ax * .10 + up * (ra + .055))); rod("vh", X_ @ V(tuple(ax * -.12)), X_ @ V(tuple(ax * .12)), .024, "gun", None, 8)
    [setattr(q, "matrix_world", M @ q.matrix_world) for q in bpy.data.objects if q.name.split(".")[0].rstrip("0123456789") in ("bd", "bf", "tl", "tlf", "vs", "vt", "vh")]

# ---------------- b: 구슬 하나 = 500만 개 ----------------
CB = ((.13, -7.0, 1.24), (.09, 0, .95), 50); DK = .72
def heap():
    r = .088; P_ = []
    for l, (nx, ny) in enumerate(((7, 4), (6, 3), (5, 2), (4, 1))): P_ += [(.50 + (i - (nx - 1) / 2) * 2 * r + .02 * math.sin(i * 9 + j * 5 + l), -.92 + (j - (ny - 1) / 2) * 2 * r, r + l * r * 1.52) for j in range(ny) for i in range(nx)]
    return P_, r
def s_b(n=48):
    """병사는 구슬 1개, 개 앞에는 25개 → 60개까지 우르르"""
    yardy(); M0 = T3(.52, .22, 0) @ E(0, 0, -70) @ Matrix.Scale(DK, 4); H0 = T3(.52, 0, 1.78)
    with Grp() as g: doghead(5200, .55, True); nose("ns")
    with Grp() as gb: dogbody(Matrix.Identity(4), True, H=H0)
    gb.set(M0); HP, r0 = heap(); rn = np.random.default_rng(5).random((60, 4)); od = list(range(60))
    def b(p, i):
        t = i / 12; u = seg(t, .1, .55); q = crew("s", T3(-.76, .02, 0) @ FACE @ E(0, 0, 10), pose(head=(4 - 10 * seg(t, 1.0, 1.4), 3, -8 - 16 * ease(seg(t, .9, 1.4))), hl=(.10, .29, .86), hr=(.34, -.20, .98 + .14 * u + .02 * math.sin(t * 6)), er=(-.4, -1, -.4), gr=(1, 0, .2)), "cap", "uni"); hh = q["hr"] + V((0, -.03, .16)); dots("m1", [hh], r0 * 1.1, "olf", 18, 12)
        dots("m1g", [hh + V((.03, -.075, .045))], .016, "xwh", 6, 4); look = -14 * ease(seg(t, .5, 1.0)) + 6 * math.sin(t * 2.2); g.set(M0 @ H0 @ E(4 * math.sin(t * 2.6), 14 + 4 * math.sin(t * 5), look)); P_, R_, W_ = [], [], []
        for k in od:
            t0 = (.35 + 1.15 * k / 25) if k < 25 else (2.0 + 1.35 * (k - 25) / 35); v = t - t0
            if v < 0: continue
            x, y, z = HP[k]; h = max(0, 2.3 - 8.5 * v * v) if v < .52 else max(0, .20 * math.sin(pi * min(1, (v - .52) / .22))) * (1 if v < .74 else 0); P_.append((x, y, z + h)); R_.append(r0); W_.append((x + .028, y - .070, z + h + .042))
        if P_: dots("mm", P_, np.array(R_), "olf", 16, 10); dots("mg", W_, .013, "xwh", 6, 4)
        return dict(a=dict(one=hh, heap=V((.62, -1.1, .45)), top=V((.62, -.9, .7)), hz=HZ(CB)))
    return loop(n, b, CB, a={}, amb=.27, sun=SUNR)

# ---------------- c·e: 코 안 단면(개략) ----------------
CC = ((.27, -3.65, .02), (.27, 0, .035), 62)
UP = curve([(.70, 0, -.022), (.60, 0, .000), (.48, 0, .046), (.34, 0, .084), (.20, 0, .098), (.12, 0, .100)], 40); LO = curve([(.70, 0, -.030), (.60, 0, -.050), (.46, 0, -.078), (.28, 0, -.092), (.08, 0, -.100), (-.10, 0, -.150), (-.20, 0, -.30), (-.28, 0, -.56), (-.34, 0, -1.0)], 60)
def path(p, P_, r):
    """꺾은 길까지의 거리 - 반지름(길이를 따라 바뀜)"""
    P_ = np.asarray(P_)[::3]; rr = np.interp(np.linspace(0, 1, len(P_)), np.linspace(0, 1, len(r)), r); return np.min([cone(p, P_[k], P_[k + 1], rr[k], rr[k + 1]) for k in range(len(P_) - 1)], 0)
upc = lambda p: np.minimum(path(p, UP, (.030, .035, .042, .052, .070, .080)), ell(p, T3(.185, 0, .100), (.165, .12, .082)))
loc_ = lambda p: path(p, LO, (.030, .036, .041, .044, .047, .050, .054, .060))
def low(z=-1.3, seed=6, w=5.0):
    yardy(seed, -.4, w, y1=3.0); [setattr(q, "matrix_world", T3(0, 0, z) @ q.matrix_world) for q in bpy.data.objects if q.type == "MESH"]
def half():
    """반으로 자른 머리: 자른 면은 살, 두 길은 파인 홈, 뒤에 뇌. 카메라는 -Y"""
    MZ[0] = 1.62; brain = lambda p: ell(p, T3(-.185, 0, .085), (.165, .12, .118)); mo = lambda p: smin(cone(p, (.60, 0, -.215), (.30, 0, -.205), .010, .024), cone(p, (.30, 0, -.205), (.02, 0, -.195), .024, .012), .02)
    whole = lambda p: np.minimum(np.minimum(np.maximum(headsdf(p), p[..., 0] - .604 + 2.6 * (p[..., 2] + .060) ** 2), smin(cone(p, (.12, 0, -.255), (.52, 0, -.262), .095, .045), cone(p, (-.05, 0, -.20), (.12, 0, -.25), .12, .09), .06)), smin(cone(p, (-.20, 0, -.08), (-.42, 0, -.62), .235, .30), ell(p, T3(-.40, 0, -.95), (.38, .36, .48)), .12)); cav = lambda p: np.min([upc(p), loc_(p), brain(p), mo(p)], 0)
    o = nets("hw", lambda p: np.maximum(np.maximum(whole(p), -p[..., 1]), -cav(p)), (-.95, 0, -1.3), (.68, .42, .32), "flesh", .0095)
    def zn(c):
        cut = c[:, 1] < .008; k = cav(c); ins = (k < .016) & (whole(c) < -.012) & ~cut; skin = cut & (whole(c) > -.020); z_ = np.where(cut, 4, zone(c)); z_ = np.where(skin, 1, z_); return np.where(ins, 5, z_)
    paint(o, zn, ("furt", "furl", "furk", "furd", "flesh", "fleshd", "fleshl")); fur("hwf", o, 6000, lambda p: np.where(p[:, 2] < -.35, .12, .060 - .025 * sm(p[:, 0], .05, .42)), .009, flowdir, lambda c: np.where(c[:, 2] < -.36, 1, zone(c)), FUR, 2, .25, lambda c: 1.0 * ((whole(c) > -.012) & (c[:, 1] > .012) & (c[:, 0] < .56)))
    nets("br", lambda p: np.maximum(ell(p, T3(-.185, .004, .085), (.142, .11, .095)) - .026 * np.abs(np.sin(p[..., 0] / .020 + 3 * vn(p / .05)) * np.sin(p[..., 2] / .018 + 3 * vn(p / .05 + 3))), .012 - p[..., 1]), (-.38, 0, -.06), (-.01, .15, .24), "brn", .0065); BR = bpy.data.objects["br"]; paint(BR, lambda c: np.abs(np.sin(c[:, 0] / .020 + 3 * vn(c / .05)) * np.sin(c[:, 2] / .018 + 3 * vn(c / .05 + 3))) < .20, ("brn", "fleshl"))
    for k in range(3): z0 = .050 + .050 * k; tube(f"tb{k}", [(.075 + .20 * u - .02 * k * u, .035, z0 + .010 * math.sin(u * 7 + k) - .02 * u * u + .012) for u in np.linspace(0, 1, 18)], [.0105 * (1 - .5 * u) for u in np.linspace(0, 1, 18)], "fleshl", 8)       # 주름진 얇은 뼈
    tube("tg", [(.10 + .40 * u, .03, -.222 + .016 * math.sin(u * 3.1)) for u in np.linspace(0, 1, 16)], [.030 * (1 - .45 * u ** 3) for u in np.linspace(0, 1, 16)], "tongue", 12); ear(1); nose("ns", res=.0075)
    for q in list(bpy.data.objects):
        if q.name.startswith("ns"):
            bm = q.data; vs = [q.matrix_world @ v.co for v in bm.vertices]; fs = [tuple(f.vertices) for f in bm.polygons if sum(vs[j].y for j in f.vertices) / len(f.vertices) > .004]; mt = [m_.name for m_ in bm.materials]; mi = [f.material_index for f in bm.polygons if sum(vs[j].y for j in f.vertices) / len(f.vertices) > .004]; bpy.data.objects.remove(q, do_unlink=True)
            if fs: o2 = mesh("nh", vs, fs, "nosel", True); o2.data.materials.clear(); [o2.data.materials.append(bpy.data.materials[x]) for x in mt]; o2.data.polygons.foreach_set("material_index", mi)
    nets("nhc", lambda p: np.maximum(np.maximum(smin(ell(p, T3(.610, 0, -.030), (.084, .12, .094)), ell(p, T3(.592, 0, -.095), (.055, .12, .070)), .03), -(np.minimum(upc(p), loc_(p)))), np.abs(p[..., 1] - .008) - .006), (.52, -.01, -.19), (.71, .03, .09), "furk", .0065)
    P_ = [(x, .085 - .02 * abs(j - 2) / 2, z) for j, z in enumerate(np.linspace(.036, .164, 7)) for x in np.linspace(.060, .315, 13) if upc(np.array([[x, .03, z]]))[0] < -.012]; dots("ol", P_, .0098, "olf", 9, 6); dots("ol2", [(x + .001, y - .009, z + .002) for x, y, z in P_], .0034, "olfl", 6, 4); return P_
AIRY = lambda P_, dy: [(x, y + dy, z) for x, y, z in P_]
def inflow(t, on, k=1.0): return seq2([(1.02, -.02, -.10), (.86, -.02, -.05)] + AIRY(UP, .018), int(34 * k), t, .62, 5, .0105, .020, on), seq2([(1.02, -.02, -.02), (.86, -.02, -.03)] + AIRY(LO, .018), int(60 * k), t, .50, 6, .0100, .024, on)
def seq2(P, n, t, sp, seed, r, spread, on=1.0, off=0.0):
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; s = d / d[-1]; G = np.random.default_rng(seed).random((n, 6)); o, q = [], []
    for g in G:
        u = (g[0] + t * sp) % 1
        if off <= u <= on: o.append([np.interp(u, s, P[:, j]) + (g[1 + j] - .5) * 2 * spread * (1 if j != 1 else .5) for j in range(3)]); q.append(r * (.7 + .7 * g[4]) * min(1, u * 12 + .2, (1 - u) * 12 + .1))
    return o, q
def stuck(P_, k, t, seed=3):
    """냄새 세포에 붙어 쌓인 냄새 알갱이. k=0~1"""
    G = np.random.default_rng(seed).random((150, 5)); o, q = [], []
    for j, g in enumerate(G):
        v = k * 150 - j
        if v <= 0: continue
        x, y, z = P_[int(g[0] * len(P_)) % len(P_)]; o.append((x + (g[1] - .5) * .022 + .0012 * math.sin(t * 5 + j), .045 - .035 * g[2], z + (g[3] - .5) * .022 + .0012 * math.cos(t * 4 + j))); q.append((.0072 + .0050 * g[4]) * min(1, v / 5))
    return o, q
def s_c(n=56):
    """들이쉰 공기가 두 갈래로: 위 길(냄새 세포) · 아래 길(폐)"""
    low(-1.15); P_ = half()
    def b(p, i):
        t = i / 12; on = ease(seg(t, .75, 2.1)); a, l = inflow(t, max(.12, on)); merge("sc", "scent", a, (l[0][::3], l[1][::3])); merge("ai", "airb", ([q for j, q in enumerate(l[0]) if j % 3], [q for j, q in enumerate(l[1]) if j % 3])); k = .22 * seg(t, 2.0, 4.6); st_ = stuck(P_, k, t); merge("st", "scent", st_)
        u = ease(seg(t, 0, .9)); c = (mix((.42, -2.9, -.01), CC[0], u), mix((.42, 0, -.005), CC[1], u), CC[2]); return dict(cam=c, a=dict(up=V((.42, 0, .066)), lo=V((.20, 0, -.096)), cell=V((.17, .03, .11)), br=V((-.16, 0, .09)), nose=V((.66, 0, -.03)), thr=V((-.21, 0, -.33)), hz=HZ(CC)))
    return loop(n, b, CC, a={}, amb=.32, sun=(.55, -1.1, .62))
def s_cf(n=14):
    """같은 자리의 안 자른 머리(잘리기 전)"""
    low(-1.15); MZ[0] = 1.62; doghead(7500); neck(4200); nose("ns")
    def b(p, i):
        t = i / 12; a, l = inflow(t, .12); merge("sc", "scent", a, l); u = ease(seg(t, 0, .9)); return dict(cam=(mix((.42, -2.9, -.01), CC[0], u), mix((.42, 0, -.005), CC[1], u), CC[2]), a=dict(nose=V((.66, 0, -.03)), hz=HZ(CC)))
    return loop(n, b, CC, a={}, amb=.32, sun=(.55, -1.1, .62))
CE = ((.42, -3.05, .015), (.42, 0, .02), 62)
def s_e(n=54):
    """내쉬는 숨(하늘색)은 아래 길로만, 냄새(노랑)는 위에 남고 다음 숨에 더 쌓인다"""
    low(-1.15); P_ = half(); OUT = AIRY(LO, .016)[::-1] + [(.80, -.02, -.055), (.98, -.03, -.12), (1.2, -.04, -.22)]
    def b(p, i):
        t = i / 12; S_ = []; k = .30
        for t0 in (0., 1.75, 3.5):                                                          # 내쉬기 → 들이쉬기 되풀이
            v = t - t0
            if v < 0: continue
            if v < 1.35: S_.append(seq2(OUT, 100, t, .80, 9, .0108, .026, seg(v, 0, .50), seg(v, .85, 1.35)))
        merge("ai", "airb", *S_); Q = []
        for t0 in (1.0, 2.75):
            v = t - t0
            if 0 < v < .95: Q.append(seq2([(1.05, -.02, -.10), (.86, -.02, -.05)] + AIRY(UP, .018), 46, t, 1.1, 5, .0105, .021, seg(v, 0, .40), seg(v, .55, .95)))
            k += .35 * seg(v, .3, 1.1)
        merge("sc", "scent", *Q, stuck(P_, min(1, k), t)); return dict(a=dict(up=V((.42, 0, .066)), lo=V((.20, 0, -.096)), cell=V((.17, .03, .115)), out=V((.86, 0, -.07)), nose=V((.66, 0, -.03)), hz=HZ(CC)))
    return loop(n, b, CE, a={}, amb=.32, sun=(.55, -1.1, .62))

# ---------------- d: 냄새 세포 숲 ----------------
CD = ((0, -5.2, 1.75), (0, 0, 1.55), 40)
def s_d(n=48):
    """코 안 위쪽 방(개략): 보라 세포의 가느다란 털에 노란 알갱이가 하나씩 걸린다"""
    rn = random.Random(8); hf = lambda x, y: .16 * np.sin(x * 1.5 + 1) + .12 * np.cos(y * 1.9 + x * .7) + .05 * y
    for nm, sg, z0 in (("fl", 1, -.15), ("ce", -1, 4.05)):
        X = np.linspace(-4, 4, 90); Y = np.linspace(-2.2, 5, 70); vs = [(x, y, z0 + sg * (hf(x, y) + .035 * vn(np.array([[x / .16, y / .16, 3 + sg]]))[0])) for y in Y for x in X]; mesh(nm, vs, [(j * 90 + i, j * 90 + i + 1, j * 90 + 91 + i, j * 90 + 90 + i) for j in range(69) for i in range(89)], "flesh", True)
    X = np.linspace(-4, 4, 80); Z_ = np.linspace(-.6, 4.6, 60); mesh("bk", [(x, 4.2 + .25 * math.sin(x * 2 + z) + .25 * vn(np.array([[x / .5, z / .3, 9.]]))[0], z) for z in Z_ for x in X], [(j * 80 + i, j * 80 + i + 1, j * 80 + 81 + i, j * 80 + 80 + i) for j in range(59) for i in range(79)], "fleshd", True); [nets(f"fo{k}", lambda p, k=k: smin(cone(p, (-4, 3.3, .9 + k * 1.05), (0, 3.6, 1.2 + k * 1.05), .20, .26), cone(p, (0, 3.6, 1.2 + k * 1.05), (4, 3.2, .8 + k * 1.05), .26, .18), .1) - .05 * vn(p / .2), (-4, 2.8, .4 + k * 1.05), (4, 4.1, 1.7 + k * 1.05), "flesh", .07) for k in range(3)]
    CL = [];
    for sg, z0 in ((1, -.15), (-1, 4.05)):
        for a in range(6):
            for c in range(9): x = -2.6 + c * .65 + (a % 2) * .32 + rn.uniform(-.08, .08); y = -.9 + a * .62 + rn.uniform(-.08, .08); CL.append((x, y, z0 + sg * float(hf(x, y)), sg, rn.uniform(.50, .74), rn.random() * 6))
    TP = [(x, y, z + sg * h, sg) for x, y, z, sg, h, f in CL]; G = np.random.default_rng(14).random((90, 6)); lowc = [j for j, q in enumerate(TP) if q[1] < 1.3]
    def b(p, i):
        t = i / 12; ST = []; B1, B2 = [], []; HR = []
        for j, (x, y, z, sg, h, f) in enumerate(CL):
            sw = .05 * math.sin(t * 2.4 + f + x); T_ = np.array((x + sw, y, z + sg * h)); ST.append([(x, y, z), (x + sw * .3, y, z + sg * h * .5), T_]); B1.append(T_); B2.append(T_ + (.045, -.10, .06))
            for q in range(7): an = q * 2 * pi / 7 + f; w = .055 * math.sin(t * 3.1 + f + q); e = T_ + np.array((math.cos(an) * .17 + w, math.sin(an) * .15, sg * .27)); HR.append((T_ + (0, 0, sg * .08), (T_ + e) / 2 + np.array((math.cos(an) * .05, 0, sg * .05)), e))
        for j, s_ in enumerate(ST): tube(f"s{j}", s_, [.075, .050, .060], "olf", 8)
        dots("b1", B1, .125, "olf", 14, 9); dots("b2", B2, .030, "olfl", 7, 5); V_, F_ = [], []
        for a, c, e in HR:
            for q0, q1, r in ((a, c, .017), (c, e, .013)): k = len(V_); d_ = np.array((r, 0, 0)); d2 = np.array((0, 0, r)); V_ += [tuple(q0 - d_), tuple(q0 + d_), tuple(q1 + d_ * .8), tuple(q1 - d_ * .8), tuple(q0 - d2), tuple(q0 + d2), tuple(q1 + d2 * .8), tuple(q1 - d2 * .8)]; F_ += [(k, k + 1, k + 2, k + 3), (k + 4, k + 5, k + 6, k + 7)]
        mesh("hr", V_, F_, "olfl"); P_, R_ = [], []
        for j, g in enumerate(G):
            t0 = -.6 + 3.7 * g[0]; v = t - t0
            if v <= 0: continue
            c = TP[lowc[int(g[1] * len(lowc))]]; e = np.array((c[0] + (g[2] - .5) * .24, c[1] - .10, c[2] + c[3] * (.20 + .10 * g[3]))); a = np.array((3.1, e[1] - .2, 1.9 + (g[4] - .5) * 1.3)); u = 1 - (1 - min(1, v / 1.25)) ** 2; q = a + (e - a) * u; q[2] += .30 * math.sin(pi * u) * math.sin(j) + .03 * math.sin(t * 7 + j) * (1 - u * .7); P_.append(q); R_.append((.062 + .030 * g[5]) * min(1, v * 6))
        dots("g", P_, np.array(R_), "scent", 12, 8); u = ease(t / 4); return dict(cam=((.35 - .7 * u, -5.2 + .5 * u, 1.75), (.12 - .24 * u, 0, 1.55), 40), a=dict(cell=V(tuple(TP[4])), hair=V((TP[13][0], TP[13][1], TP[13][2] + .3)), mid=V((0, 0, 1.9))))
    return loop(n, b, CD, a={}, amb=.44, sun=(.5, -1.4, .35))

# ---------------- f: 한 번에 3~7번 ----------------
CF = ((.44, -4.4, .06), (.44, 0, .04), 62)
def bootobj(M):
    """낡은 군화 한 짝(냄새 나는 물건)"""
    L_ = lambda p: loc(p, M); f = lambda p: smin(ell(p, M @ T3(.10, 0, .085), (.215, .092, .085)), cone(p, np.array(M @ V((-.06, 0, .09))), np.array(M @ V((-.075, 0, .36))), .088, .098), .06) - .005 * vn(p / .04); c = np.array(tuple(M.translation)); k = M.to_3x3().col[0].length
    nets("bo", lambda p: np.maximum(np.maximum(f(p), -L_(p)[..., 2] * k), np.maximum(L_(p)[..., 2] - .36, -(np.hypot(L_(p)[..., 0] + .078, L_(p)[..., 1]) - .070 + 9 * np.maximum(0, .24 - L_(p)[..., 2]))) * k), c - (.42 * k, .35 * k, .05), c + (.42 * k, .35 * k, .5 * k), "hen2", .010 * k); nets("bs", lambda p: np.maximum(np.hypot((L_(p)[..., 0] - .045) / 2.55, L_(p)[..., 1]) - .105, np.abs(L_(p)[..., 2] - .012) - .022) * k, c - (.45 * k, .35 * k, .08), c + (.45 * k, .35 * k, .1 * k), "gun", .010 * k)
    for j in range(5): z = .14 + .045 * j; x = .045 - .055 * j / 4 + .035 * (4 - j) / 4; rod(f"lc{j}", M @ V((x, -.055, z)), M @ V((x, .055, z + .012)), .009 * k, "cream", None, 6); [dots(f"ly{j}{s}", [M @ V((x - .012, s * .066, z))], .010 * k, "brass", 6, 4) for s in (1, -1)]
def s_f(n=44):
    """옆모습: 군화에 코를 대고 킁킁킁킁킁킁킁"""
    low(); TX = .90
    for j in range(5): bx(f"cr{j}", T3(TX, -.32 + j * .16, -.47), (.42, .072, .022), "wood", .006); bx(f"cs{j}", T3(TX, -.40, -.58 - j * .155), (.42, .018, .068), "wood", .006)
    for sx in (-1, 1): bx(f"cv{sx}", T3(TX + sx * .37, -.43, -.90), (.045, .022, .45), "khaki", .005)
    bootobj(T3(TX - .06, -.02, -.448) @ E(0, 0, 172) @ Matrix.Scale(1.18, 4))
    with Grp() as g: doghead(7500); neck()
    def b(p, i):
        t = i / 12; s = max(0, math.sin(2 * pi * 2 * t)) ** .7 if t < 3.5 else 0; M = T3(-.10 + .028 * s, 0, .10 - .030 * s) @ E(0, 17 + 3.5 * s, 0); g.set(M); nose("ns", (s, s), M=M); e = M @ V((.66, -.07, -.05)); S_ = [seq_([(TX + x, -.12 - .1 * (k % 2), z), V((TX + x, -.12, z)).lerp(e, .5) + V((.04, 0, .06)), e], 13, t, 1.5, 40 + k, .0155, .055) for k, (x, z) in enumerate(((.02, -.02), (-.18, -.10), (-.30, -.30), (.12, -.14), (-.02, .10)))]; merge("sc", "scent", *S_); return dict(a=dict(nose=e, boot=V((TX - .1, -.1, -.25)), hz=HZ(CF)))
    return loop(n, b, CF, a={}, amb=.28, sun=(.7, -1, .8))

# ---------------- g: 오른쪽 콧구멍부터 ----------------
CG = ((2.45, 0, -.03), (.20, 0, -.02), 45)
def flower(M):
    c = lambda *v: M @ V(v); tube("fs", [c(0, 0, -.55), c(.01, .02, -.25), c(0, 0, 0)], .013, "lawn", 8); lathe("fc", M @ E(0, 35, 0), [(.002, .035), (.040, .028), (.045, 0), (.002, -.012)], "brass", 16)
    for k in range(8): a = k * 45; nets(f"fp{k}", lambda p, a=a: ell(p, M @ E(0, 35, 0) @ E(0, 0, a) @ T3(.085, 0, .0) @ E(0, -14, 0), (.062, .034, .011)), np.array(tuple(M.translation)) - .17, np.array(tuple(M.translation)) + .17, "xwh" if k % 2 else "pigp", .009)
    for s in (1, -1): nets(f"fl{s}", lambda p, s=s: ell(p, M @ T3(0, s * .07, -.28) @ E(s * 38, 0, 0), (.012, .075, .028)), np.array(tuple(M @ V((0, 0, -.28)))) - .17, np.array(tuple(M @ V((0, 0, -.28)))) + .17, "lawn2", .010)
def s_g(n=44):
    """정면: 처음 맡는 꽃 → 개의 오른쪽(화면 왼쪽) 콧구멍만 먼저 빨아들이고, 나중에 왼쪽도"""
    yard(-1.45, 7)
    with Grp() as g: doghead(9000); neck()
    with Grp() as gf:
        flower(Matrix.Identity(4)); nets("gh", lambda p: smin(ell(p, T3(0, 0, -.44), (.075, .082, .070)), cone(p, (.02, .06, -.42), (.045, -.03, -.37), .028, .026), .02), (-.12, -.13, -.55), (.12, .13, -.30), "skind", .009); nets("gs", lambda p: cone(p, (0, .02, -.52), (.10, .16, -1.4), .085, .13) - .010 * vn(p / .05), (-.2, -.2, -1.5), (.3, .36, -.42), "uni", .016)
    def b(p, i):
        t = i / 12; s = max(0, math.sin(2 * pi * 2.4 * t)) ** .7; w = seg(t, 2.35, 2.6); tilt = 7 * ease(seg(t, .3, .8)) * (1 - ease(seg(t, 2.3, 2.7))); M = T3(.02 * s, 0, 0) @ E(-tilt, 5 - 2 * s, -5 * (1 - w) * ease(seg(t, .3, .8))); g.set(M); nose("ns", (s * w, s), M=M); fx = V((.98, -.17 + .17 * ease(seg(t, 2.2, 2.7)), -.29 + .015 * math.sin(t * 3))); gf.set(Matrix.Translation(fx) @ E(4 * math.sin(t * 2.4), 0, 0)); S_ = []
        for sd, on in ((-1, 1), (1, w)):
            if on <= 0: continue
            e = M @ V((.690, sd * .070, -.030)); S_ += [seq_([fx + V((.04, .05 * k, .02)), (fx + V((.04, .05 * k, .02))).lerp(e, .5) + V((.10, sd * (.05 + .05 * abs(k)), .0)), e], 17, t, 1.35, 50 + k + 9 * sd, .0125, .035, on) for k in (-1, 0, 1)]
        merge("sc", "scent", *S_); return dict(a=dict(r=M @ V((.69, -.09, -.02)), l=M @ V((.69, .09, -.02)), f=fx, hz=HZ(CG)))
    return loop(n, b, CG, a={}, amb=.29, sun=SUNF(CG))

# ---------------- h: 뇌 100칸 ----------------
CH = ((.08, -7.4, 1.55), (.06, 0, 1.70), 53)
def vox(cx, k=.080):
    """100칸짜리 뇌 모양(한 겹이라 칸이 모두 보인다): 앞뒤로 긴 타원 + 아래 뇌줄기 두 칸"""
    st = [(1, -6), (2, -6)]; P_ = sorted(((x, z) for x in range(-7, 8) for z in range(-6, 8)), key=lambda q: (q[0] / 1.25) ** 2 + ((q[1] - .4 + .035 * q[0] ** 2 * (q[1] < 0)) / 1.0) ** 2)[:98]; return [(cx + x * k, .03 * math.cos(x / 4), 2.04 + z * k) for x, z in P_ + st]
def s_h(n=48):
    """사람 5칸, 개 33칸에 보랏빛이 켜진다"""
    yardy(9); k = .080; M0 = T3(.72, .10, 0) @ E(0, 0, -78) @ Matrix.Scale(DK, 4); H0 = T3(.52, 0, 1.78)
    with Grp() as g: doghead(5200, .35); nose("ns")
    with Grp() as gb: dogbody(Matrix.Identity(4), True, H=H0)
    gb.set(M0); BV = [sorted(vox(s * .72), key=lambda q, s=s: (q[0] - s * .72 + s * .52) ** 2 + 1.3 * (q[2] - 1.92) ** 2) for s in (-1, 1)]
    def b(p, i):
        t = i / 12; q = crew("s", T3(-.72, .05, 0) @ FACE @ E(0, 0, 8), pose(head=(-8 + 3 * math.sin(t * 2), 0, -4 - 14 * ease(seg(t, 2.0, 2.4))), hl=(.08, .28, .86 + .3 * ease(seg(t, 2.1, 2.5)) * 0), hr=(.08, -.28, .86)), "hair", "uni"); g.set(M0 @ H0 @ E(3 * math.sin(t * 2.6), 8 + 3 * math.sin(t * 5), 7 * math.sin(t * 1.6)))
        for j, (s, m_, t0, d) in enumerate(((-1, 5, .75, .5), (1, 33, 1.45, 1.3))):
            c = V((s * .72, 0, 2.04)); R_ = Matrix.Translation(c + V((0, 0, .025 * math.sin(t * 2.2 + j)))) @ E(0, 0, 9 * math.sin(t * 1.5 + j)) @ Matrix.Translation(-c); pop_ = seg(t, .05 + .15 * j, .45 + .15 * j)
            for i_, v in enumerate(BV[j]):
                w = seg(t, t0 + d * i_ / m_, t0 + d * i_ / m_ + .18) if i_ < m_ else 0; h = k * .47 * ease(pop_) * (1 + .28 * math.sin(pi * w)); bx(f"v{j}{i_}", R_ @ T3(*v), (h, h * 1.5, h), "olf" if w > .3 else "brn", .012) if h > .004 else None
        return dict(a=dict(hb=V((-.72, 0, 2.12)), db=V((.72, 0, 2.12)), hz=HZ(CH)))
    return loop(n, b, CH, a={}, amb=.28, sun=SUNR)

# ---------------- i: 냄새 자국을 따라 ----------------
CI = ((.0, -7.4, 1.35), (.0, 0, 1.05), 54)
def bagobj(M, c="blue"):
    nets("pk", lambda p: smin(rbox(p, M @ T3(0, 0, .24), (.17, .13, .24), .07), rbox(p, M @ T3(0, -.14, .15), (.12, .05, .11), .04), .02) - .010 * vn(p / .06), np.array(tuple(M.translation)) - (.4, .4, .1), np.array(tuple(M.translation)) + (.4, .4, .65), c, .014); [tube(f"ps{s}", curve([M @ V((s * .09, .12, .45)), M @ V((s * .12, .22, .32)), M @ V((s * .10, .13, .08))], 14), .018, "gun", 6) for s in (1, -1)]; rod("pz", M @ V((-.12, -.135, .36)), M @ V((.12, -.135, .36)), .010, "cream", None, 6); tube("ph", curve([M @ V((-.05, 0, .47)), M @ V((0, 0, .54)), M @ V((.05, 0, .47))], 8), .014, "gun", 6)
def s_i(n=54):
    """땅의 냄새를 따라 빠르게 걷다 배낭을 찾는다. 카메라가 함께 간다"""
    yardy(11, -2.4, 12.5); V0 = 1.35; TS = 2.9; X = lambda t: V0 * min(t, TS) + V0 * .18 * (1 - math.exp(-max(0, t - TS) / .18)) - 2.2; XE = X(9); bagobj(T3(XE + 1.52, -.05, 0) @ E(0, 0, -20))
    with Grp() as g: doghead(5200); nose("ns")
    G = np.random.default_rng(3).random((150, 5))
    def b(p, i):
        t = i / 12; x = X(t); st = ease(seg(t, TS, TS + .35)); ph = (V0 * min(t, TS)) / (.34 * 4 / 1.1 * DK) ; M0 = T3(x, 0, 0) @ E(0, 0, -5) @ Matrix.Scale(DK, 4); s = max(0, math.sin(2 * pi * 3 * t)) ** .7; dn = T3(1.12, 0, .74 + .03 * s) @ E(0, 24, 0); up_ = T3(1.02, 0, 1.70) @ E(0, 6, -40); u = ease(seg(t, TS + .45, TS + .9)); H = dn.lerp(up_, u); H = H if isinstance(H, Matrix) else Matrix(H); g.set(M0 @ H); dogbody(M0, False, (ph % 1) * (1 - st) + (0 if st else 0), H, t * (7 if t < TS else 16), 3400)
        q = person("s", walk((V0 * min(t, TS) / 1.44) % 1) if t < TS + .1 else pose(hr=(.25, -.25, .95)), dict(hat="cap", hatc="uni2", top="uni", bot="uni", boot="boot"), ("belt",), M=T3(x - 1.75, .45, 0) @ E(0, 0, -4)); nk = M0 @ V((.35, 0, 1.52)); h_ = q["hr"]; tube("ls", curve([h_, h_.lerp(nk, .5) + V((0, -.05, -.16)), nk], 16), .014, "red", 6); nz = M0 @ H @ V((.62, 0, -.10)); P_, R_ = [], []
        for g_ in G:
            px_ = -2.2 + (XE + 3.4) * g_[0] * 1.0; d = px_ - nz.x
            if d < -.02 or px_ > XE + 1.5: continue
            k = max(0, 1 - d / .35); v = V((px_, -.10 + (g_[1] - .5) * .30, .06 + .10 * g_[2] + .03 * math.sin(t * 3 + g_[3] * 9))).lerp(nz, k ** 2); P_.append(v); R_.append((.026 + .020 * g_[4]) * (1 - .6 * k))
        P_ += [V((XE + 1.52 + .34 * math.sin(j * 2.4 + t), -.22, .15 + ((j * .13 + t * .35) % 1) * .75)) for j in range(12)]; R_ += [.030] * 12; dots("sc", P_, np.array(R_), "scent", 10, 7)
        cx = x + .44; C0 = ((cx, -7.4, 1.35), (cx, 0, 1.05), 54); z_ = ease(seg(t, TS + .75, TS + 1.55)); hp = M0 @ H @ V((.35, 0, 0)); C1 = ((hp.x + .75, -2.6, hp.z + .1), (hp.x + .10, hp.y, hp.z - .02), 54); cam = (mix(C0[0], C1[0], z_), mix(C0[1], C1[1], z_), 54); return dict(cam=cam, a=dict(nose=nz, bag=V((XE + 1.52, 0, .3)), hz=(lambda a, c: V((a[0], 9000, a[2])))(cam[0], cam[1])))
    return loop(n, b, CI, a={}, amb=.27, sun=SUNR)
SHOTS = dict(a=s_a, b=s_b, c=s_c, cf=s_cf, d=s_d, e=s_e, f=s_f, g=s_g, h=s_h, i=s_i)
if __name__ == "__main__": main(SHOTS)
