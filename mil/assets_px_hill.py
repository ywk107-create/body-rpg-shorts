"""MD114 행군 근육통 3D: 해 뜨는 산길을 내려가는 병사(trail)·오르는 병사(ridge)·앉아 쉬는 병사(sit)·늘어나는 허벅지 근육(leg)·근섬유 다발(fib)·근섬유 손상과 회복(tear). 근육은 설명용 개략.
사용: MIL_GPU=OPTIX <bpy python> mil/assets_px_hill.py <샷> out/px3_md114 [장 번호,…]"""
from assets_px_land import *
SL = -.24; CYC = 11; ST = .33; STEP = 2 * ST * .482 / .6 / CYC   # .482 = 캐릭터의 짧은 다리 보폭(발이 미끄러지지 않게)
def gz(x, y, sl=SL):
    x, y = np.asarray(x, float), np.asarray(y, float); e = np.abs(y); b = (fb(x * .8, y * .8, 3) - .5) * np.clip((e - .7) / 1.2, 0, 1) * .9 + (fb(x * 4, y * 4, 8, 2) - .5) * .05
    return sl * x + b + np.where(y > 0, -np.clip(y - 1.3, 0, 40) ** 1.25 * .55, np.clip(-y - 1.6, 0, 6) * -.18)
def trail(x0, x1, sl=SL, seed=1, steps_=True):
    rn = random.Random(seed); g = lambda x, y: float(gz(x, y, sl)); ground(lambda X, Y: gz(X, Y, sl), (x0 - 25, x1 + 25), (-9, 30), nx=420, ny=170, cx=(x0 + x1) / 2)
    x = x0 - 3
    while x < x1 + 5 and steps_:
        log((x, -.78, g(x, 0) + .015), (x + .05, .80, g(x, 0) + .015), .055, int(x * 100) % 9999)
        for s in (-.55, .55): rod(f"pk{x:.2f}{s}", (x + .075, s, g(x, 0) - .1), (x + .075, s, g(x, 0) + .10), .018, "wood")
        x += .92
    ps = []
    for i in range(int((x1 - x0 + 14) / 1.9)):
        X = x0 - 6 + i * 1.9; z = g(X, 1.15); log((X, 1.15, z - .2), (X, 1.17, z + .92), .042, 7000 + i); ps.append((X, 1.16, z + .84))
    rope("rp", ps, .016); rope("rq", [(a, b, c - .38) for a, b, c in ps], .016)
    for k in range(4): tufts(f"tf{k}", [(X, Y, g(X, Y)) for X, Y in ((rn.uniform(x0 - 7, x1 + 6), rn.choice((rn.uniform(.95, 2.4), rn.uniform(-3.2, -.95)))) for _ in range(75))], (.16, .24, .20, .30)[k], ("grass", "uni", "uni2", "khaki")[k], 9, k)
    for i in range(16): X, Y = rn.uniform(x0 - 5, x1 + 5), rn.choice((rn.uniform(1.4, 3), rn.uniform(-2.8, -1.1))); stone(X, Y, g(X, Y) + .02, rn.uniform(.07, .24), i)
    for i in range(int((x1 - x0) / 2.2) + 5): X = x0 - 8 + i * 2.4 + rn.uniform(-.8, .8); Y = rn.uniform(4.0, 9); pine(X, Y, g(X, Y), rn.uniform(3.2, 5.0), 200 + i)
def squad(i, sl, who, load=.75, cyc=CYC):
    for j, (dx, y, ph, w) in enumerate(who):
        f = (i + ph) % cyc; x = i * STEP + dx; q = cached((j, f), T3(x, y, sl * x), lambda: person(f"s{j}", walk(f / cyc, ST, .13, 3, sl, .16, load, True), w, ("pack", "belt"), res=.012 if j else .0105))
        if j == 0: o = q
    return o
WHO = [(0, 0, 0, dict(hat="cap", hatc="uni2")), (-1.75, .10, 4, dict(hat="helm", hatc="helm")), (-3.4, -.1, 8, dict(hat="cap", hatc="uni"))]
def s_trail():
    n = 64; trail(-4, n * STEP + 2)
    def b(f, i): q = squad(i, SL, WHO); x = i * STEP; u = i / n; return dict(cam=((x + 2.75 - .3 * u, -4.6, SL * x + 1.05), (x - .28, 0, SL * x + .98), 42), a=dict(thigh=q["hipR"].lerp(q["kneR"], .5), head=q["head"], hz=V((x - .28, 90000, SL * x + 1.05))))
    return loop(n, b, ((2.75, -4.6, 1.05), (-.28, 0, .98), 42))
def s_ridge():
    n = 56; sl = .26; trail(-4, n * STEP + 2, sl, 5)
    def b(f, i): q = squad(i, sl, WHO, .8); x = i * STEP; return dict(cam=((x + .5, -5.6, sl * x + .55), (x - .55, 0, sl * x + 1.02), 41), a=dict(thigh=q["hipR"].lerp(q["kneR"], .5), hz=V((x, 90000, sl * x + .55))))
    return loop(n, b, ((.5, -5.6, .55), (-.55, 0, 1.02), 41))
def s_sit():
    trail(-4, 4, -.10, 9, False); stone(-.26, .06, -.02, .42, 77, "rock", (1.15, 1.1, .62))
    pk = person("k", pose(), None, ("pack",), M=T3(-1.05, .15, -1.02) @ E(0, 0, 25)); clear([o for o in pk["obj"] if not o.name.startswith(("k_pk", "k_mat", "k_ms"))])
    def b(f, i):
        s = math.sin(6.2832 * f); r = .035 * math.sin(6.2832 * f * 2)
        q = person("s", pose(pel=(0, 0, .37), hip=(12, 0, 0), chest=(10 + 1.2 * s, 0, -6), head=(-22 + 3 * s, 0, -10), fl=(.44, .15, .06), fr=(.40, -.15, .06), kl=(1, .2, 1), kr=(1, -.2, 1), hl=(.33, .13, .56), hr=(.20 + r, -.13, .565), el=(-.6, 1, -.2), er=(-.6, -1, .1), gl=(1, -.2, -.25), gr=(1, .2, -.25), pl=(0, 0, 1), pr=(0, 0, 1), grip=.35, tl=(0, 10), tr=(0, 10)), None, ("belt",), M=E(0, 0, -20), res=.0095); return dict(a=dict(thigh=q["hipR"].lerp(q["kneR"], .55), hz=V((0, 90000, .9))))
    return loop(16, b, ((2.2, -3.4, .95), (-.15, 0, 1.03), 37))
def muscle(q, side="R"):
    """허벅지 앞 근육(개략 4갈래 + 힘줄): 무릎이 굽을수록 길고 가늘어진다"""
    h, k = q["hip" + side], q["kne" + side]; an = q["ank" + side]; Ln = (k - h).length; d = (k - h).normalized(); sh = (an - k).normalized(); f = V((1, 0, 0)); f = (f - d * f.dot(d)).normalized(); s = d.cross(f); s = s if s.y * (-1 if side == "R" else 1) > 0 else -s; bnd = math.degrees(d.angle(sh)); L_ = 1 + bnd / 300; th = .052 / math.sqrt(L_)
    for j, (a, w) in enumerate(((-.30, 1.0), (.22, 1.15), (.74, 1.15), (1.26, 1.0))):
        p = [h + d * Ln * (.15 + .80 * u) + (f * math.cos(a) + s * math.sin(a)) * (.146 + .014 * math.sin(3.14 * u)) for u in np.linspace(0, 1, 9)]
        rr = [th * w * (math.sin(math.pi * min(1, max(0, .10 + .82 * u))) ** .7 + .10) for u in np.linspace(0, 1, 9)]
        def g(P, p=p, rr=rr):
            o = 9.
            for a_, b_, r0, r1 in zip(p, p[1:], rr, rr[1:]): o = np.minimum(o, cone(P, a_, b_, r0, r1))
            return o - .003 * np.sin(np.arctan2((P - np.array(h)) @ np.array(s), (P - np.array(h)) @ np.array(f)) * 62)
        nets(f"mus{j}", g, [min(v[i] for v in p) - .06 for i in range(3)], [max(v[i] for v in p) + .06 for i in range(3)], "muscle" if j % 2 else "muscle2", .006)
    kc = k + (f - sh * .3).normalized() * .128; nets("ten", lambda P: np.minimum(cone(P, h + d * Ln * .95 + f * .136, kc, .030, .036), cone(P, kc, k + sh * .11 + f * .110, .034, .018)), [min(h[i], k[i], an[i]) - .15 for i in range(3)], [max(h[i], k[i], an[i]) + .15 for i in range(3)], "bone", .007); return bnd
def s_leg():
    n = 36; trail(-3, 4, SL, 1)
    def b(f, i):
        p = walk((i / 22 + .92) % 1, ST, .13, 3, SL, .16, .75); x = i * STEP * CYC / 22; p.update(hl=(.30, .16, 1.42), hr=(.30, -.16, 1.42), el=(-.2, 1, -1), er=(-.2, -1, -1)); q = person("s", p, None, ("belt",), M=T3(x, 0, SL * x), res=.009); muscle(q); return dict(cam=((x + .75, -2.55, SL * x + .50), (x + .06, 0, SL * x + .30), 76), a=dict(thigh=q["hipR"].lerp(q["kneR"], .5) + V((.10, -.12, .03)), knee=q["kneR"], hz=V((x, 90000, SL * x + .50))))
    return loop(n, b, ((.75, -2.55, .50), (.06, 0, .30), 76))
def fibre(name, y, z, r, x0, x1, c="muscle", seg=.10, k=1.0, cut=None, seed=0, res=.012):
    """근섬유 한 가닥: 마디 띠가 있는 굵은 실. k=늘어난 정도, cut=[(x, 각도, 깊이)] 뜯긴 자리"""
    def g(p):
        a = np.arctan2(p[..., 2] - z, p[..., 1] - y); d = np.hypot(p[..., 1] - y, p[..., 2] - z); R0 = r / math.sqrt(k) * (1 + .035 * np.sign(np.sin(p[..., 0] / (seg * k) * 6.2832)) + .05 * (vn(p / .11 + seed * 5) - .5) + .02 * np.sin(a * 14 + seed)); o = d - R0
        for cx, ca, dp in cut or (): da = np.abs((a - ca + math.pi) % 6.2832 - math.pi); w = .030 + .055 * dp; q = np.hypot((p[..., 0] - cx + .05 * np.sin(a * 6 + seed) * dp) / w, da / (.55 + .5 * dp)); o = np.maximum(o, np.where(q < 1.4, np.minimum((1 - q) * w, d - R0 * (1 - .66 * dp)), -9.))
        return np.maximum(o, np.maximum(x0 - p[..., 0], p[..., 0] - x1))
    return nets(name, g, (x0, y - r * 1.2, z - r * 1.2), (x1, y + r * 1.2, z + r * 1.2), c, res)
def bundle(R0=.62):
    p = [(0, 0)]
    for ring, n in ((1, 6), (2, 12)): p += [(ring * .27 * math.cos(6.2832 * j / n + ring * .3), ring * .27 * math.sin(6.2832 * j / n + ring * .3)) for j in range(n)]
    return p
def s_fib():
    """허벅지 속: 잘린 근섬유 다발이 비스듬히 뻗고 사이로 가는 혈관이 지난다"""
    rn = random.Random(2)
    for j, (y, z) in enumerate(bundle()): fibre(f"f{j}", y, z, .128, -2.2, .55 + .10 * rn.random(), "muscle" if (j * 5) % 3 else "muscle2", .085, 1, None, j, .013)
    for j, (y, z) in enumerate(bundle()): nets(f"fc{j}", lambda p, y=y, z=z: np.maximum(np.hypot(p[..., 1] - y, p[..., 2] - z) - .108 - .01 * vn(p / .03 + j), np.abs(p[..., 0] - .665) - .012), (.6, y - .13, z - .13), (.72, y + .13, z + .13), "bone", .012)
    nets("sh", lambda p: np.maximum(np.maximum(np.abs(np.hypot(p[..., 1], p[..., 2]) - .735 - .03 * vn(p / .2)) - .030, p[..., 0] - .40), -(p[..., 0] + 2.2)), (-2.2, -.85, -.85), (.45, .85, .85), "bone", .022).name = "sheath"
    o = bpy.data.objects["sheath"]; o.data.polygons  # 앞쪽 껍질은 벗겨 속이 보이게
    bm = o.data; keep_ = [p.index for p in bm.polygons if not (bm.vertices[p.vertices[0]].co.y < .25 and bm.vertices[p.vertices[0]].co.x > -1.25)]; vs = [tuple(v.co) for v in bm.vertices]; fs = [tuple(bm.polygons[i].vertices) for i in keep_]; clear([o]); mesh("sheath2", vs, fs, "bone", True)
    pts = [V((-2.1, -.62, .30)), V((-1.4, -.66, .22)), V((-.8, -.64, .05)), V((-.2, -.68, -.08)), V((.5, -.66, -.22))]; nets("ves", lambda p: np.min([cone(p, a, b, .040, .036) for a, b in zip(pts, pts[1:])], axis=0), (-2.2, -.8, -.4), (.6, -.5, .4), "red", .014)
    def b(f, i): a = 6.2832 * f; return dict(cam=((2.5 + .10 * math.sin(a), -3.3, 1.05 + .06 * math.cos(a)), (.06, 0, .10), 42), a=dict(face=V((.68, 0, 0)), ves=pts[4], fib=V((-.4, -.6, .2))))
    return loop(32, b, ((2.5, -3.3, 1.05), (.06, 0, .10), 42))
TW = 91
def cell(name, c, r, ph, seed):
    """고치는 세포(개략): 옆으로 늘어난 말랑한 몸 + 짧은 돌기 + 속에 이어진 세 덩이 핵(눈알처럼 보이지 않게 둥근 공·점 하나는 피한다)"""
    rn = random.Random(seed * 7 + 1); c = np.array(c, float); tilt = rn.uniform(0, 3.14); w = .10 * math.sin(ph + seed)
    ax = np.array([math.cos(tilt), 0, math.sin(tilt)]); up = np.array([-math.sin(tilt), 0, math.cos(tilt)]); L_ = []
    for a, b, q in ((-.62, .10, .60), (.05, -.14 + w, .74), (.66, .16 - w, .56), (.20, .52 + w, .46)): L_.append((c + ax * a * r + up * b * r, q * r))
    tip = []
    for k in range(9): a = 6.2832 * (k + .3 * rn.random()) / 9 + ph * .12; e = c + (ax * math.cos(a) * 1.30 + up * math.sin(a) * 1.02) * r * (1 + .10 * math.sin(ph * 1.7 + k * 2)) + np.array([0, -.22 * r * (k % 2), 0]); tip.append((c + (e - c) * .45, e))
    def body(p):
        d = np.stack([np.linalg.norm(p - m, axis=-1) - q for m, q in L_] + [cone(p, V(a_), V(b_), r * .24, r * .11) for a_, b_ in tip]); h = r * .16; return -h * np.log(np.exp(-d / h).sum(0)) + r * .07 * (vn((p - c) / (r * .30) + seed) - .5)
    lo, hi = [v - r * 1.8 for v in c], [v + r * 1.8 for v in c]; nets(name, body, lo, hi, "teal", .012)
    N = [c + ax * a * r + up * b * r + np.array([0, y * r, 0]) for a, b, y in ((-.46, .10, -.60), (.02, -.14, -.74), (.48, .14, -.58))]
    nets(name + "n", lambda p: np.minimum(np.min([np.linalg.norm(p - n, axis=-1) - r * q for n, q in zip(N, (.27, .24, .26))], axis=0), np.min([cone(p, V(a_), V(b_), r * .17, r * .17) for a_, b_ in zip(N, N[1:])], axis=0)), lo, hi, "canopy", .012)
def s_tear():
    """0~20장 늘어남 → 20~44장 작은 손상이 벌어짐 → 44~91장 고치는 세포가 모여들고 상처가 붉어짐"""
    F = [(-.0, .34, "muscle"), (-.06, -.02, "muscle2"), (.0, -.38, "muscle"), (.36, .16, "muscle2"), (.36, -.20, "muscle")]; C = {0: [(-.35, -2.75, .85)], 1: [(.18, 3.05, 1.0), (-.62, -2.9, .6)], 2: [(.05, 2.7, .8)]}
    def b(f, i):
        k = 1 + .34 * ease(i / 24) + .015 * math.sin(i * .5); t = ease((i - 18) / 26); heal = ease((i - 62) / 34) * .45
        for j, (y, z, c) in enumerate(F): fibre(f"f{j}", y, z, .185, -1.45, 1.45, c, .115, k, [(x * k, a, d * t * (1 - heal)) for x, a, d in C.get(j, ())] if t > .02 else None, j, .0135)
        if t > .15:
            for j, L_ in C.items():
                y, z, _ = F[j]
                for q, (x, a, d) in enumerate(L_):
                    for m_ in range(4): aa = a - .5 + m_ * .33; r0 = .185 / math.sqrt(k) * .92; g = .055 * d * t * (1 - heal) * (.6 + .5 * (m_ % 2)); yy, zz = y + r0 * math.cos(aa), z + r0 * math.sin(aa); [rod(f"fr{j}{q}{m_}{s}", (x * k + s * (.075 * d + .02), yy, zz), (x * k + s * (.075 * d - g * .6), yy - .02 * t, zz - .012), .011, "bone", .004, 5) for s in (-1, 1)]
        for q in range(9):
            u = ease((i - 44 - q * 2.2) / 20); j, (x, a, d) = [(jj, c) for jj, L_ in C.items() for c in L_][q % 4]; y, z, _ = F[j]; g = np.array([x * k + (-.13, .13, 0)[q // 4 % 3], y - .27 - .05 * (q // 4), z + (-.04, .05, .13)[q // 4 % 3]]); s0 = np.array([(-1.5, 1.5, -.9, 1.1, .2)[q % 5], -.55, (.95, -.95, -1.0, .9, 1.15)[q % 5]])
            if u > 0: c = s0 + (g - s0) * u + np.array([0, 0, .02 * math.sin(i * .6 + q)]); cell(f"c{q}", c, .100 + .012 * (q % 3), i * .05, q)
        a = i / TW; return dict(cam=((.55 - .5 * a, -3.7 + .35 * a, .35), (.0 + .05 * a, 0, -.02), 46), a=dict(cut=V((.18 * k, -.25, -.05)), cell=V((.18 * k, -.35, .02))))
    return loop(TW, b, ((.55, -3.7, .35), (0, 0, -.02), 46))

SHOTS = dict(trail=s_trail, ridge=s_ridge, sit=s_sit, leg=s_leg, fib=s_fib, tear=s_tear)
if __name__ == "__main__": main(SHOTS)
