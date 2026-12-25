"""MD137 경례의 유래 3D: 캐릭터형 1745년 영국군(삼각모·붉은 코트)·장교·기사와 말·로마인·우리 군 병사, 벽돌 병영/성벽/열주/연병장, 게시된 명령서.
옷·건물은 공개 그림 수준의 개략(특정 부대 표지·문장 없음). 사용: MIL_GPU=OPTIX <bpy python> mil/assets_px_salute.py <샷,…> out/px3_md137 [장 번호,…]
다른 편에서 쓸 만한 부품: arm(어깨에서 뻗는 긴 팔+편 손)·palm(손바닥)·tricorn(삼각모, crush=구겨짐)·redcoat·helmet(면갑 각도)·knight·horse·toga·blocks(벽돌·돌벽)·post(명령서 게시대)"""
from assets_px_people import *
RY = lambda a: E(0, a, 0)

# ---------------- 몸에 붙는 부품(캐릭터 좌표: Mc 기준, 단위 U) ----------------
def lc(p, q): return loc(p, q["Mc"]) / q["U"]
def bodyf(l, g=0.0):
    a = cone(l, (0, .045, .01), (0, -.045, .01), .150 + g, .150 + g); b = cone(l, (0, .06, .175), (0, -.06, .175), .122 + g, .122 + g); return smin(a, b, .08)
def wear(name, q, f, c, res=.012, lo=(-.34, -.34, -.34), hi=(.34, .34, .42)):
    P = np.array([tuple(q["Mc"] @ (V((x, y, z)) * q["U"])) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]); return nets(name, lambda p: f(lc(p, q)) * q["U"], P.min(0), P.max(0), c, res)
def skirt(name, q, c, z0=-.035, z1=-.21, fl=.40, r0=.150, gap=.05, th=.012, hem=None):
    """허리 아래로 퍼지는 코트 자락. gap=앞 트임 반폭"""
    f = lambda l, a=0.0: np.maximum(np.maximum(np.abs(np.hypot(l[..., 0], l[..., 1] * .90) - (r0 + (z0 - l[..., 2]) * fl) - .006 * np.sin(np.arctan2(l[..., 1], l[..., 0]) * 9) * np.clip((z0 - l[..., 2]) * 9, 0, 1)) - th - a, np.maximum(l[..., 2] - z0, z1 - l[..., 2])), np.where(l[..., 0] > 0, gap + (z0 - l[..., 2]) * .25 - np.abs(l[..., 1]), -1))
    wear(name, q, f, c)
    if hem: wear(name + "h", q, lambda l: np.maximum(f(l, .006), l[..., 2] - z1 - .022), hem)
def arm(name, q, s, elb, hand, dirv, nrm, c, cuff=None, skin="skind", spread=0.0, r=.076, res=.010, thumb=1.0):
    """긴 팔 + 편 손. elb·hand=몸통 좌표(단위 U), dirv=손가락 방향, nrm=손바닥이 보는 쪽. s=1 왼팔, -1 오른팔. spread=손가락 벌림(0=붙임)"""
    U = q["U"]; W = lambda v: q["Mc"] @ (V(v) * U); sh = V((0, s * .125, .185)); e, h = V(elb), V(hand); fo = (h - e).normalized(); g = lambda v: np.array(tuple(v)); ns = q["Mc"].to_3x3()
    B = lambda ps, m_: (np.array([tuple(W(v)) for v in ps]).min(0) - m_, np.array([tuple(W(v)) for v in ps]).max(0) + m_); L_ = lambda p: lc(p, q)
    nets(name + "s", lambda p: (smin(cone(L_(p), g(sh), g(e), r + .008, r - .002), cone(L_(p), g(e), g(h - fo * .045), r - .002, r - .006), .025) - .005 * vn(L_(p) / .045)) * U, *B([sh, e, h], .16), c, res)
    c0 = h - fo * .050; w_ = .034 if cuff else .014
    nets(name + "c", lambda p: np.maximum(np.linalg.norm((L_(p) - g(c0)) - ((L_(p) - g(c0)) @ g(fo))[..., None] * g(fo), axis=-1) - (r + (.012 if cuff else .004)), np.abs((L_(p) - g(c0)) @ g(fo)) - w_) * U, *B([c0], .18), cuff or c, .009)
    z = V(dirv).normalized(); x = V(nrm); x = (x - z * x.dot(z)).normalized(); y = z.cross(x); Mw = Matrix((x, y, z)).transposed().to_4x4(); Mw.translation = h
    palm(name + "h", q["Mc"] @ Matrix.Scale(U, 4) @ Mw, U, s, skin, spread, thumb); return W(h + z * .10)
def palm(name, M, U=1.0, s=-1, c="skind", spread=0.0, thumb=1.0, res=.0065):
    """통통한 장갑손을 편 모습. M: +Z=손가락 끝, +X=손바닥이 보는 쪽(크기 포함 행렬). s=-1 오른손"""
    g = lambda *v: np.array(v, float)
    k = M.to_3x3().col[0].length; r = .20 * k; o = np.array(tuple(M @ V((0, 0, .03))))
    M_1 = np.linalg.inv(np.array(M)); 
    def fw(p): l = p @ M_1[:3, :3].T + M_1[:3, 3]; return f_l(l) * k
    def f_l(l):
        d = ell(l, Matrix.Identity(4), (.036, .062, .058)); d = smin(d, cone(l, g(0, 0, -.05), g(0, 0, 0), .050, .044), .02)
        for j in range(4): yy = (j - 1.5) * .029; d = np.minimum(d, cone(l, g(0, yy * .9, .030), g(-.002, yy * (1 + spread), (.100, .118, .122, .108)[j if s < 0 else 3 - j]), .0190, .0170)) if j else smin(d, cone(l, g(0, yy * .9, .030), g(-.002, yy * (1 + spread), .100 if s < 0 else .108), .0190, .0170), .004)
        a = s; return smin(d, cone(l, g(.012, a * .040, .0), g(.024, a * (.062 + .030 * thumb), .052 - .012 * thumb), .021, .018), .010)
    return nets(name, fw, o - r, o + r, c, res * k)

# ---------------- 삼각모 ----------------
def tricorn(name, M, k=1.0, lace="cream", c="gun", crush=0.0, seed=2, inside=False):
    """M=머리 중심 행렬(+X 앞), k=크기(U). crush 0~1=챙이 처지고 레이스가 풀린다"""
    M = M @ Matrix.Scale(k, 4); n = 96; rn = random.Random(seed); ph = [rn.uniform(0, 6.28) for _ in range(4)]; TT = []
    def brim(a, t):
        q_ = (1 + math.cos(3 * a)) / 2; w = crush * (.5 * math.sin(2 * a + ph[0]) + .35 * math.sin(5 * a + ph[1]) + .25 * math.sin(9 * a + ph[2])); ro = .292 + .175 * q_ ** 1.6 + .035 * w; zo = .262 - .125 * q_ ** 1.2 - .13 * crush * max(0, math.sin(a + 1.0)) - .05 * w; r0, z0 = .246, .088 - .02 * crush * math.sin(2 * a)
        u = t; r_ = r0 + (ro - r0) * (u ** .75); z_ = z0 + (zo - z0) * (u ** 1.35); return V((r_ * math.cos(a) * (1.0), r_ * math.sin(a), z_))
    m_ = 7; vs, fs = [], []
    for sgn in (0, 1):
        for i in range(n):
            a = 2 * math.pi * i / n
            for j in range(m_): p = brim(a, j / (m_ - 1)); vs.append(M @ (p + V((-.012 * math.cos(a) * sgn, -.012 * math.sin(a) * sgn, .010 * sgn))))
    ix = lambda s_, i, j: s_ * n * m_ + (i % n) * m_ + j
    for i in range(n):
        for j in range(m_ - 1): fs.append((ix(0, i, j), ix(0, i, j + 1), ix(0, i + 1, j + 1), ix(0, i + 1, j))); fs.append((ix(1, i, j), ix(1, i + 1, j), ix(1, i + 1, j + 1), ix(1, i, j + 1)))
        fs.append((ix(0, i, m_ - 1), ix(1, i, m_ - 1), ix(1, i + 1, m_ - 1), ix(0, i + 1, m_ - 1)))
    mesh(name + "b", vs, fs, c, True)
    dent = lambda p: .05 * crush * np.exp(-(((p[..., 0] - .12) / .10) ** 2 + ((p[..., 1] - .08) / .10) ** 2)); Mi = np.linalg.inv(np.array(M)); L_ = lambda p: p @ Mi[:3, :3].T + Mi[:3, 3]; o = np.array(tuple(M @ V((0, 0, .16))))
    nets(name + "c", lambda p: np.maximum(ell(L_(p), T3(-.004, 0, .045), (.258, .262, .235)) + dent(L_(p)) - .004 * vn(L_(p) / .05), .075 - L_(p)[..., 2]) * k, o - .42 * k, o + .42 * k, c, .012)
    # 레이스(가장자리 띠): 구겨지면 군데군데 끊겨 늘어진다
    vs, fs = [], []; tn = 8; gaps = [(ph[0] % 6.28, .30 * crush), (ph[1] % 6.28, .22 * crush)]
    for i in range(n):
        a = 2 * math.pi * i / n; p, q_ = brim(a, 1.0), brim(a, .74); out = V((math.cos(a), math.sin(a), 0)); up = (p - q_).normalized(); nn = up.cross(V((-math.sin(a), math.cos(a), 0))).normalized()
        for b_, d in ((p + up * .008, nn * .009), (p + up * .008, -nn * .019), (q_, -nn * .019), (q_, nn * .009)): vs.append(M @ (b_ + d))
    cut = lambda i: any(abs((2 * math.pi * i / n - g0 + math.pi) % (2 * math.pi) - math.pi) < w for g0, w in gaps)
    for i in range(n):
        if cut(i): continue
        for j in range(4): fs.append((i * 4 + j, ((i + 1) % n) * 4 + j, ((i + 1) % n) * 4 + (j + 1) % 4, i * 4 + (j + 1) % 4))
    mesh(name + "l", vs, fs, lace)
    if crush > .15:
        for g0, w in gaps:
            for e_ in (-1, 1):
                a = g0 + e_ * w; p = brim(a, 1.0); pts = [M @ (p + V((math.cos(a), math.sin(a), 0)) * (.02 + .03 * math.sin(j * .9)) + V((0, .012 * math.sin(j * 1.7 + a), -.035 * j * crush))) for j in range(5)]
                for j in range(4): rod(f"{name}t{g0:.1f}{e_}{j}", pts[j], pts[j + 1], .011 * k, lace)
    a = 1.02; p = brim(a, .66); d = V((math.cos(a), math.sin(a), 0)); o_ = p + d * .024; rod(name + "k", M @ o_, M @ (o_ + d * .012), .036 * k, "blanket" if c == "gun" else "gun", verts=12); rod(name + "k2", M @ (o_ + d * .012), M @ (o_ + d * .022), .012 * k, "mustard", verts=8)
    return M

# ---------------- 1745년 영국군 ----------------
IN = lambda s: (0, s * .185, 1.395)
BR = dict(top="red", bot="cream", boot="gun", hat="hair", hatc="gun", hair="wood", cargo=False, sole="gun", nape=-.17)
OF = dict(BR, hair="cream")
def redcoat(name, k, M=None, w=BR, off=False, hatM="on", hide=(), lace=None, **t):
    """hide=(1,)이면 왼팔, (-1,)이면 오른팔을 숨긴다 → arm()으로 따로 단다. hatM: "on"=머리에 / None=없음 / 행렬=그 자리"""
    k = dict(k); cut = []
    for s in hide: k["hl" if s > 0 else "hr"] = tuple(HID(k, s)); k["el" if s > 0 else "er"] = (0, -s, 0); cut.append(f"hand{0 if s > 0 else 1}")
    q = person(name, k, w, ("harness_",), M, cut=tuple(cut)); lace = lace or ("mustard" if off else "cream"); fr = lambda l: .02 - l[..., 0]
    wear(name + "wc", q, lambda l: np.maximum(bodyf(l, .010), np.maximum(np.maximum(np.abs(l[..., 1]) - .046 - .05 * np.clip(.02 - l[..., 2], 0, 1), fr(l)), np.maximum(-.13 - l[..., 2], l[..., 2] - .27))), "cream")
    for s in (1, -1): wear(f"{name}lp{s}", q, lambda l, s=s: np.maximum(bodyf(l, .018), np.maximum(np.maximum(np.abs(l[..., 1] * s - .070) - .022, fr(l)), np.maximum(.0 - l[..., 2], l[..., 2] - .25))), "blue", .010)
    for j, z in enumerate((.205, .145, .085, .025)):
        for s in (1, -1): p = surf(q, s * .070, z, .020); rod(f"{name}bt{j}{s}", q["Mc"] @ (V(p) * q["U"]), q["Mc"] @ (V((p[0] + .010, p[1], p[2])) * q["U"]), .0105 * q["U"], "mustard", verts=8)
    skirt(name + "sk", q, "red", hem=lace if off else None)
    if off: wear(name + "ss", q, lambda l: np.maximum(bodyf(l, .024), np.abs(l[..., 2] + .040) - .030), "khaki" if 0 else "mustard")
    else:
        wear(name + "xb", q, lambda l: np.maximum(bodyf(l, .026), np.abs((l[..., 1] * .62 + (l[..., 2] - .10) * .78)) - .021), "paper"); wear(name + "wb", q, lambda l: np.maximum(bodyf(l, .024), np.abs(l[..., 2] + .040) - .018), "paper")
        p = surf(q, 0, -.040, .026); bx(name + "bk", q["Mc"] @ T3(*(V(p) * q["U"])), (.012, .030, .026), "mustard")
    for i, s in ((0, 1), (1, -1)):
        if s in hide: continue
        e, h = q["elbL" if s > 0 else "elbR"], q["hl" if s > 0 else "hr"]; d = (h - e).normalized(); c0 = h - d * .115 * q["U"]
        nets(f"{name}cu{s}", lambda p, c0=c0, d=d: np.maximum(np.linalg.norm((p - np.array(c0)) - ((p - np.array(c0)) @ np.array(d))[..., None] * np.array(d), axis=-1) - .088 * q["U"], np.abs((p - np.array(c0)) @ np.array(d)) - .036 * q["U"]), np.array(c0) - .2, np.array(c0) + .2, "blue", .010)
    if not off:                                                                                        # 뒤로 묶은 머리
        H = q["Mh"] @ Matrix.Scale(q["U"], 4); rod(name + "qu", H @ V((-.235, 0, -.13)), H @ V((-.27, 0, -.30)), .034 * q["U"], w["hair"], .018 * q["U"]); rod(name + "qb", H @ V((-.235, 0, -.13)), H @ V((-.243, 0, -.16)), .042 * q["U"], "gun")
    else:
        H = q["Mh"] @ Matrix.Scale(q["U"], 4)
        for s in (1, -1):
            for j in range(2): rod(f"{name}cl{s}{j}", H @ V((-.05, s * .245, -.03 - j * .075)), H @ V((.045, s * .240, -.035 - j * .075)), .036 * q["U"], "cream", verts=12)
        rod(name + "qu", H @ V((-.235, 0, -.13)), H @ V((-.27, 0, -.30)), .034 * q["U"], "cream", .018 * q["U"])
    if hatM == "on": tricorn(name + "ht", q["Mh"] @ T3(0, 0, .008) @ RY(t.get("tilt", -4)), q["U"], lace, crush=t.get("crush", 0))
    elif hatM is not None: tricorn(name + "ht", hatM, q["U"], lace, crush=t.get("crush", 0))
    q["M1"] = q["Mh"] @ T3(0, 0, .008); return q
def HID(k, s):
    """팔을 몸통 속에 숨기는 손 자리 = 사람 치수 어깨"""
    Ph = T3(*k["pel"]) @ E(k["hip"][1], k["hip"][0], k["hip"][2]); Ch = Ph @ T3(0, 0, .13) @ E(k["chest"][1], k["chest"][0], k["chest"][2]); return Ch @ V((0, s * .150, .30))
def surf(q, y, z, g=0.0):
    """몸통 앞면(y, z)의 x 자리"""
    xs = np.linspace(.0, .32, 161); l = np.stack([xs, xs * 0 + y, xs * 0 + z], -1); f = bodyf(l, g); return (float(xs[np.argmax(f > 0)]), y, z)

# ---------------- 배경 ----------------
def merged(name, boxes, c):
    """상자 [(x, y, z, hx, hy, hz)]를 한 덩이로"""
    vs, fs = [], []
    for x, y, z, a, b, h in boxes:
        k = len(vs); vs += [(x + sx * a, y + sy * b, z + sz * h) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]; fs += [tuple(k + i for i in f) for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    return mesh(name, vs, fs, c)
def blocks(name, x, y0, y1, z0, z1, bw, bh, cs, seed=1, holes=(), gap=.012, back="wall", dep=.12):
    """+X를 보는 벽: 어긋나게 쌓은 벽돌·돌. holes=[(y0,y1,z0,z1)] 빈 자리"""
    rn = random.Random(seed); G_ = {c: [] for c in cs}; z = z0; r = 0
    while z < z1 - .01:
        y = y0 - (bw / 2 if r % 2 else 0)
        while y < y1:
            w = bw * rn.uniform(.86, 1.12) if bw > .4 else bw; a, b = max(y, y0), min(y + w, y1); cz = z + bh / 2
            if b - a > .05:
                segs = [(a, b)]
                for h in holes:
                    if h[2] < cz < h[3]: segs = [s_ for a_, b_ in segs for s_ in ((a_, min(b_, h[0])), (max(a_, h[1]), b_)) if s_[1] - s_[0] > .03]
                for a_, b_ in segs: G_[rn.choice(cs)].append((x + rn.uniform(-.018, .018), (a_ + b_) / 2, cz, dep, (b_ - a_) / 2 - gap, bh / 2 - gap))
            y += w
        z += bh; r += 1
    for c, B in G_.items(): B and merged(f"{name}{c}", B, c)
    bz = [(y0, y1, z0, z1)]
    for h in holes: bz = [s_ for a, b, c_, d in bz for s_ in ((a, min(b, h[0]), c_, d), (max(a, h[1]), b, c_, d), (max(a, h[0]), min(b, h[1]), c_, min(d, h[2])), (max(a, h[0]), min(b, h[1]), max(c_, h[3]), d)) if s_[1] - s_[0] > .01 and s_[3] - s_[2] > .01]
    merged(name + "bk", [(x - .04, (a + b) / 2, (c_ + d) / 2, dep * .8, (b - a) / 2, (d - c_) / 2) for a, b, c_, d in bz], back)
def tufts(n, rx, ry, seed=5, h=(.08, .18), c="uni"):
    rn = random.Random(seed)
    for i in range(n):
        x, y, q_ = rn.uniform(*rx), rn.uniform(*ry), rn.uniform(*h)
        for k in range(6): rod(f"tf{seed}{i}{k}", (x + rn.uniform(-.08, .08), y + rn.uniform(-.08, .08), 0), (x + rn.uniform(-.13, .13), y + rn.uniform(-.13, .13), q_ * rn.uniform(.6, 1)), .012, c, .002, 4)
def tree(x, y, h, i=0, c=("uni", "uni2")):
    rod(f"tt{i}", (x, y, 0), (x, y, h * .5), .06 * h, "wood", .04 * h); rn = random.Random(i)
    for j in range(6): a = rn.uniform(0, 6.28); r = h * rn.uniform(.20, .27); o = np.array((x + math.cos(a) * h * .16, y + math.sin(a) * h * .16, h * rn.uniform(.55, .86))); nets(f"tl{i}{j}", lambda p, o=o, r=r: np.linalg.norm(p - o, axis=-1) - r - .10 * h * (vn(p / (.09 * h)) - .5), o - r * 1.4, o + r * 1.4, c[j % 2], .035 * h ** .5)
def barracks(x=-7.0):
    """붉은 벽돌 건물(개략): 흰 창틀·문·지붕"""
    win = [(y - .55, y + .55, z, z + 1.7) for y in (-6.4, -3.6, 3.6, 6.4) for z in (1.0, 4.0)] + [(-.55, .55, 4.0, 5.7), (-.95, .95, 0, 2.7)]
    blocks("br", x, -9.5, 9.5, 0, 6.6, .56, .235, ("brickw", "brickw", "rust"), 3, win, back="wall")
    for i, (a, b, c_, d) in enumerate(win):
        door = c_ == 0; bx(f"wi{i}", T3(x - .10, (a + b) / 2, (c_ + d) / 2), (.05, (b - a) / 2, (d - c_) / 2), "wood" if door else "glass", 0)
        for y in (a, b): bx(f"wf{i}{y}", T3(x + .10, y, (c_ + d) / 2), (.09, .075, (d - c_) / 2 + .07), "cream")
        bx(f"wt{i}", T3(x + .13, (a + b) / 2, d + .10), (.12, (b - a) / 2 + .18, .12), "cream"); door or bx(f"ws{i}", T3(x + .14, (a + b) / 2, c_ - .06), (.14, (b - a) / 2 + .16, .07), "cream")
        if not door:
            bx(f"wm{i}", T3(x, (a + b) / 2, (c_ + d) / 2), (.04, .035, (d - c_) / 2), "cream", 0)
            for j in (1, 2, 3): bx(f"wh{i}{j}", T3(x, (a + b) / 2, c_ + (d - c_) * j / 4), (.04, (b - a) / 2, .03), "cream", 0)
        else:
            for y in (-.48, .48):
                for z in (.65, 1.85): bx(f"dp{y}{z}", T3(x - .02, y, z), (.05, .34, .42), "wood", .03)
    bx("bnd", T3(x + .10, 0, 3.35), (.13, 9.6, .10), "cream"); bx("cor", T3(x + .2, 0, 6.75), (.36, 9.8, .20), "cream", .04); mesh("rf", [(x + .6, -10, 6.95), (x + .6, 10, 6.95), (x - 3.4, 8.4, 9.6), (x - 3.4, -8.4, 9.6)], [(0, 1, 2, 3)], "denim")
    for y in (-5, 5): bx(f"chm{y}", T3(x - 2.4, y, 9.4), (.5, .7, 1.5), "brickw", .05); bx(f"chc{y}", T3(x - 2.4, y, 10.9), (.6, .82, .14), "cream", .03)
def yard(seed=21): S.terrain(flat=26, seed=seed); tufts(70, (-6.4, 2.4), (-5.5, 5.5), 7)
def castle(x=-7.0):
    """성벽(개략): 큰 돌·둥근 탑·총안·문"""
    gate = [(-1.5, 1.5, 0, 3.0)]; blocks("cs", x, -9.5, 9.5, 0, 6.0, .95, .46, ("rock", "wall", "rock"), 5, gate, gap=.016, back="gun", dep=.16)
    merged("cr", [(x - .1, -9 + i * 1.3, 6.35, .30, .42, .42) for i in range(15)], "rock"); bx("cc", T3(x, 0, 6.02), (.34, 9.6, .10), "wall")
    bx("gt", T3(x - .3, 0, 1.6), (.08, 1.5, 1.6), "wood"); [bx(f"gb{i}", T3(x - .2, -1.2 + i * .48, 1.6), (.04, .03, 1.55), "gun", 0) for i in range(6)]; [bx(f"gc{i}", T3(x - .19, 0, .5 + i * .55), (.04, 1.5, .03), "gun", 0) for i in range(5)]
    for i in range(7): bx(f"ga{i}", T3(x + .10, -1.62 + i * .54, 3.24 + (.06 if i == 3 else 0)) @ E((3 - i) * -5, 0, 0), (.20, .245, .30 + (.06 if i == 3 else 0)), "wall", .04)
    for s in (-1, 1): [bx(f"gq{s}{i}", T3(x + .10, s * 1.62, .30 + i * .60), (.20, .25 if i % 2 else .32, .285), "wall", .04) for i in range(5)]
    for s in (-1, 1):
        G_ = {"rock": [], "wall": []}; rn = random.Random(9 + s); R_ = 1.9
        for r_ in range(17):
            for j in range(14): a = 2 * math.pi * (j + (r_ % 2) / 2) / 14; G_[rn.choice(("rock", "rock", "wall"))].append((a, .23 + r_ * .46))
        for c_, L_ in G_.items():
            vs, fs = [], []
            for a, z in L_:
                k = len(vs); da = math.pi / 14 - .012
                for rr in (R_ - .3, R_ + rn.uniform(-.02, .03)):
                    for q_ in (-1, 0, 1):
                        for zz in (-.214, .214): vs.append((x - .4 + rr * math.cos(a + q_ * da), s * 5.6 + rr * math.sin(a + q_ * da), z + zz))
                fs += [tuple(k + i for i in f) for f in ((6, 8, 9, 7), (8, 10, 11, 9), (1, 7, 9, 3), (3, 9, 11, 5), (0, 2, 8, 6), (2, 4, 10, 8), (0, 6, 7, 1), (4, 5, 11, 10))]
            mesh(f"tw{s}{c_}", vs, fs, c_)
        rod(f"twi{s}", (x - .4, s * 5.6, 0), (x - .4, s * 5.6, 7.7), R_ - .05, "denim", verts=28); merged(f"twc{s}", [(x - .4 + 1.9 * math.cos(a), s * 5.6 + 1.9 * math.sin(a), 8.15, .25, .25, .40) for a in [2 * math.pi * i / 11 for i in range(11)]], "rock")
        bx(f"sl{s}", T3(x + 1.52, s * 5.6, 4.6), (.02, .09, .55), "gun", 0); rod(f"fp{s}", (x - .4, s * 5.6, 8), (x - .4, s * 5.6, 11.2), .05, "wood")
        mesh(f"fl{s}", [(x - .4, s * 5.6, 11.1), (x - .3, s * 5.6 + 1.0, 10.95), (x - .5, s * 5.6 + 2.0, 10.6), (x - .3, s * 5.6 + 1.0, 10.35), (x - .4, s * 5.6, 10.1)], [(0, 1, 3, 4), (1, 2, 3)], "red" if s < 0 else "blue")

# ---------------- 명령서 게시대 ----------------
def post(M, u=1.0, st=0.0, s=1.0):
    """나무 게시대 + 두루마리 명령서(u=펼쳐진 정도). 그림: 위=모자 벗기(st 뒤 빨간 X), 아래=손만 모자에(동그라미). +X를 본다"""
    A_ = lambda *v: M @ T3(*(c * s for c in v)); h = lambda *v: tuple(c * s for c in v)
    for y in (-.50, .50): bx(f"po{y}", A_(-.06, y, .82), h(.045, .050, .82), "wood", .012); bx(f"pk{y}", A_(-.06, y, 1.67), h(.06, .065, .03), "wood", .012)
    for i in range(5): bx(f"pb{i}", A_(0, 0, .52 + i * .235), h(.022, .56, .112), "wood", .01)
    bx("prf", A_(.03, 0, 1.70) @ RY(18), h(.13, .66, .022), "wood", .008); T, Bz = 1.56, .50; z1 = T - (T - Bz) * u; n = 14; vs, fs = [], []
    for i in range(n + 1):
        z = T + (z1 - T) * i / n; b = .035 + .012 * math.sin(i * .9) * u
        for y in (-.40, .40): vs.append(A_(b, y + .006 * math.sin(i * 2.1), z).translation)
    fs = [(i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2) for i in range(n)]; mesh("pap", vs, fs, "paper", True)
    rod("ro0", A_(.055, -.44, T + .01).translation, A_(.055, .44, T + .01).translation, .032 * s, "paper", verts=14); r1 = (.030 + .055 * (1 - u)) * s; rod("ro1", A_(.055, -.43, z1).translation, A_(.055, .43, z1).translation, r1, "paper", verts=16)
    for z, r in ((T + .01, .014), (z1, .014)):
        for y in (-.47, .47): rod(f"kn{z:.2f}{y}", A_(.055, y - .03, z).translation, A_(.055, y + .03, z).translation, .022 * s, "red", verts=10)
    ok = lambda z: z > z1 + .05
    def hat(z, y=0.0, k=1.0):                                                                          # 삼각모 그림(납작한 판)
        if not ok(z - .06): return
        P = [(-.17, -.02), (-.10, -.055), (0, -.065), (.10, -.055), (.17, -.02), (.12, .035), (.075, .045), (.055, .11), (0, .13), (-.055, .11), (-.075, .045), (-.12, .035)]; mesh(f"hp{z}", [A_(.062, y + a * k, z + b * k).translation for a, b in P], [tuple(range(12))], "gun")
        L_ = [(-.17, -.02), (-.10, -.055), (0, -.065), (.10, -.055), (.17, -.02)]; [rod(f"hl{z}{i}", A_(.066, y + L_[i][0] * k, z + L_[i][1] * k).translation, A_(.066, y + L_[i + 1][0] * k, z + L_[i + 1][1] * k).translation, .010 * s, "mustard", verts=6) for i in range(4)]
    def line(z, y0, y1): ok(z) and bx(f"tl{z:.3f}{y0}", A_(.058, (y0 + y1) / 2, z), h(.003, abs(y1 - y0) / 2, .007), "wood", 0)
    def face(z, y):
        if ok(z - .1): c_ = A_(.060, y, z).translation; rod(f"fc{z}", c_, A_(.064, y, z).translation, .098 * s, "skind", verts=20); [rod(f"fe{z}{e}", A_(.065, y + e * .035, z - .01).translation, A_(.068, y + e * .035, z - .01).translation, .011 * s, "gun", verts=8) for e in (-1, 1)]
    line(1.47, -.22, .22); line(1.435, -.30, .30)
    face(1.235, -.0); hat(1.385 if 1 else 0)
    for z, a, b in ((1.075, -.31, .31), (1.04, -.31, .20), (.70, -.0, 0), (.60, -.31, .31), (.565, -.31, .12)): a != b and line(z, a, b)
    face(.815, 0); hat(.905)
    if ok(.80): rod("hdp", A_(.070, -.27, .73).translation, A_(.070, -.115, .885).translation, .026 * s, "red", verts=10); rod("hdq", A_(.074, -.135, .865).translation, A_(.074, -.075, .925).translation, .028 * s, "skind", .022 * s, verts=10)
    if ok(1.2): [rod(f"ar{e}", A_(.068, e * .24, 1.30).translation, A_(.068, e * .24, 1.42).translation, .014 * s, "red", verts=6) or rod(f"ah{e}", A_(.068, e * .24, 1.41).translation, A_(.068, e * .24, 1.475).translation, .038 * s, "red", .001, 8) for e in (-1, 1)]
    if st > 0:
        k = 1 + .8 * (1 - min(1, st)) ; [rod(f"xx{e}", A_(.085, -e * .23 * k, 1.31 - .15 * k).translation, A_(.085, e * .23 * k, 1.31 + .15 * k).translation, .024 * s * k, "red", verts=8) for e in (-1, 1)]
    if u > .97: o = A_(.07, .30, .575).translation; rod("sl", o, A_(.088, .30, .575).translation, .060 * s, "red", verts=16); rod("sl2", A_(.088, .30, .575).translation, A_(.094, .30, .575).translation, .038 * s, "red", verts=12)

HZ = lambda cam, z=None: (lambda a, b: V((a.x + (b.x - a.x) * 9000, a.y + (b.y - a.y) * 9000, a.z)))(V(cam[0]), V(cam[1]))
stand = lambda **k: pose(**{**dict(hl=(.02, .30, .86), hr=(.02, -.30, .86), fl=(0, .10, .09), fr=(0, -.10, .09), tl=(0, 22), tr=(0, 22)), **k})
lerp = lambda a, b, u: tuple(x + (y - x) * u for x, y in zip(a, b))
# 오른손 거수: 손끝이 모자챙 오른쪽 끝, 팔꿈치는 옆으로, 손바닥은 아래·살짝 앞
SAL = dict(elb=(.035, -.350, .235), hand=(.150, -.305, .455), dirv=(.10, .62, .62), nrm=(.75, .30, -.60))
DOWN = dict(elb=(-.03, -.215, .02), hand=(.03, -.235, -.135), dirv=(.05, .02, -1), nrm=(0, 1, 0))
def salute(name, q, u, c, cuff=None, A0=DOWN, A1=SAL, **k):
    """차렷(u=0) → 거수(u=1). 손은 몸 앞쪽으로 둥글게 올라간다"""
    b = 4 * u * (1 - u); e = V(lerp(A0["elb"], A1["elb"], u)) + V((.05 * b, -.02 * b, 0)); h = V(lerp(A0["hand"], A1["hand"], u)) + V((.13 * b, .03 * b, 0)); d = V(lerp(A0["dirv"], A1["dirv"], u)) + V((.6 * b, 0, 0)); n = V(lerp(A0["nrm"], A1["nrm"], u))
    return arm(name, q, -1, e, h, d, n, c, cuff, thumb=.25, **k)


# ---------------- 말·기사 ----------------
def horse(name, M, cloth="red", c="khaki", nod=0.0, mane="wood"):
    """통통한 말 + 바닥 가까이 내려오는 말 옷(무늬 없음). +X가 머리"""
    mi = np.linalg.inv(np.array(M)); L_ = lambda p: p @ mi[:3, :3].T + mi[:3, 3]; W = lambda *v: M @ V(v); o = np.array(tuple(W(.2, 0, .95))); B = (o - 1.45, o + 1.45); g = lambda *v: np.array(v, float)
    nk, hd, ms = g(.66, 0, 1.52 + nod * .4), g(.76, 0, 1.66 + nod), g(1.08, 0, 1.42 + nod * 1.3)
    nets(name + "b", lambda p: (lambda l: smin(smin(cone(l, g(-.42, 0, .98), g(.40, 0, 1.0), .33, .33), cone(l, g(.40, 0, 1.08), nk, .25, .19), .12), smin(cone(l, hd, ms, .205, .150), cone(l, hd, nk, .19, .18), .08), .08))(L_(p)), *B, c, .022)
    nets(name + "mz", lambda p: (lambda l: np.maximum(cone(l, hd, ms, .209, .156), 1.0 - l[..., 0]))(L_(p)), *B, "cream", .018)
    for s in (1, -1):
        e = W(.87, s * .172, 1.67 + nod * 1.05); f = W(.88, s * .195, 1.67 + nod * 1.05); rod(f"{name}e{s}", e, f, .040, "gun", .034, 12); g_ = W(.895, s * .196, 1.69 + nod * 1.05); rod(f"{name}g{s}", g_, W(.90, s * .203, 1.69 + nod * 1.05), .012, "cream", verts=8)
        rod(f"{name}n{s}", W(1.19, s * .075, 1.42 + nod * 1.3), W(1.225, s * .080, 1.42 + nod * 1.3), .020, "wood"); rod(f"{name}ear{s}", W(.66, s * .10, 1.82 + nod), W(.68, s * .125, 2.02 + nod), .062, c, .008, 10)
        rod(f"{name}rn{s}", W(1.02, s * .165, 1.46 + nod * 1.2), W(.18, s * .13, 1.52), .014, "wood"); rod(f"{name}br{s}", W(1.0, s * .168, 1.36 + nod * 1.2), W(.80, s * .185, 1.86 + nod), .016, "wood")
        for x in (.36, -.44): rod(f"{name}l{s}{x}", W(x, s * .18, .75), W(x, s * .18, .08), .115, c, .095, 14); rod(f"{name}h{s}{x}", W(x + .015, s * .18, .13), W(x + .015, s * .18, 0), .105, "gun", .125, 14)
    nets(name + "mn", lambda p: (lambda l: smin(cone(l, g(.30, 0, 1.44), g(.56, 0, 1.78 + nod * .8), .085, .085), cone(l, g(.56, 0, 1.78 + nod * .8), g(.80, 0, 1.90 + nod), .085, .055), .05) - .035 * vn(l / .06))(L_(p)), *B, mane, .018)
    nets(name + "tl", lambda p: (lambda l: smin(cone(l, g(-.72, 0, 1.12), g(-.92, 0, .85), .07, .10), cone(l, g(-.92, 0, .85), g(-.95, 0, .45), .10, .03), .05) - .03 * vn(l / .06))(L_(p)), o - 1.6, o + 1.2, mane, .018)
    def cl(l, a=0.):                                                                                    # 말 옷: 몸통을 덮고 아래로 퍼짐
        dn = np.clip(1.0 - l[..., 2], 0, 1); bodyd = np.abs(cone(l * np.array([1, 1, 1.]), g(-.42, 0, .98), g(.40, 0, 1.0), .365, .365)); xx = np.clip(l[..., 0], -.42, .40); hx = np.hypot(l[..., 0] - xx, l[..., 1]) - (.365 + .16 * dn + .022 * dn * np.sin(l[..., 0] * 17 + np.sign(l[..., 1])) + .02 * dn * np.sin(np.arctan2(l[..., 1], l[..., 0] - xx) * 7)); d = np.where(l[..., 2] > .98, bodyd, np.abs(hx)) - .018 - a
        return np.maximum(np.maximum(d, .34 - l[..., 2]), l[..., 0] - .46)
    nets(name + "cl", lambda p: cl(L_(p)), *B, cloth, .020); nets(name + "ch", lambda p: np.maximum(cl(L_(p), .010), L_(p)[..., 2] - .43), *B, "mustard", .020)
    nets(name + "cn", lambda p: (lambda l: np.maximum(np.abs(cone(l, g(.40, 0, 1.08), nk, .285, .215)) - .016, np.maximum(l[..., 0] - .78 + (l[..., 2] - 1.2) * .4, -(l[..., 0] - .22))))(L_(p)), *B, cloth, .020)
    nets(name + "sd", lambda p: (lambda l: smin(rbox(l, T3(-.06, 0, 1.36), (.22, .20, .04), .035), rbox(l, T3(-.28, 0, 1.45), (.04, .19, .13), .03), .04))(L_(p)), *B, "wood", .018)
def helmet(name, H, U, op=0.0, plume="red"):
    """투구. H=머리 행렬, op 0=닫힘 1=올림. 면갑은 귀 옆 축으로 돈다"""
    M = H @ Matrix.Scale(U, 4); mi = np.linalg.inv(np.array(M)); L_ = lambda p: p @ mi[:3, :3].T + mi[:3, 3]; o = np.array(tuple(M.translation)); B = (o - .46 * U, o + .46 * U)
    sh = lambda l, g_: ell(l, T3(-.006, 0, .012), (.272 + g_, .276 + g_, .268 + g_)); ang = R(-(4 + 74 * op)); ca, sa = math.cos(ang), math.sin(ang)
    front = lambda l: np.minimum(np.minimum(l[..., 0] - .055, .052 - l[..., 2]), np.minimum(.200 - np.abs(l[..., 1]), l[..., 2] + .205))
    nets(name + "s", lambda p: (lambda l: np.maximum(np.maximum(np.maximum(sh(l, 0), -sh(l, -.022)), front(l)), -.215 - l[..., 2]))(L_(p)) * U, *B, "steel", .010)
    nets(name + "r", lambda p: (lambda l: np.maximum(sh(l, .014), np.maximum(np.abs(front(l)) - .014, -.21 - l[..., 2])))(L_(p)) * U, *B, "mustard", .009)
    nets(name + "k", lambda p: (lambda l: np.maximum(np.maximum(sh(l, .012), front(l)), np.abs(l[..., 1]) - .012))(L_(p)) * U, *B, "steel", .009)
    nets(name + "g", lambda p: (lambda l: np.maximum(np.abs(np.hypot(l[..., 0] + .0, l[..., 1]) - (.215 + (-.17 - l[..., 2]) * .9)) - .012, np.maximum(l[..., 2] + .17, -.262 - l[..., 2])))(L_(p)) * U, *B, "steel", .009)
    def vis(l):
        x, z = l[..., 0] * ca - l[..., 2] * sa, l[..., 0] * sa + l[..., 2] * ca; q = np.stack([x, l[..., 1], z], -1); e1 = ell(q, T3(0, 0, -.02), (.352, .298, .270)); e2 = ell(q, T3(0, 0, -.02), (.330, .284, .254)); d = np.maximum(np.maximum(e1, -e2), np.maximum(.045 - x, np.maximum(z - .085, -.215 - z)))
        slit = np.maximum(np.abs(z + .012) - .014, np.maximum(np.abs(np.abs(l[..., 1]) - .105) - .080, .1 - x)); hol = np.minimum.reduce([np.hypot(l[..., 1] - y, z - zz) - .012 for y in (-.13, -.08, .08, .13) for zz in (-.085, -.125, -.165)]); return np.maximum(np.maximum(d, -slit), -hol)
    nets(name + "v", lambda p: vis(L_(p)) * U, *B, "steel", .008)
    for s in (1, -1): rod(f"{name}p{s}", M @ V((.0, s * .27, -.01)), M @ V((0, s * .315, -.01)), .042 * U, "mustard", verts=14)
    P_ = [M @ V((-.03 - .075 * j - .012 * j * j, 0, .285 + .10 * math.sin(j * .75) - .012 * j)) for j in range(7)]; A_ = [np.array(tuple(p)) for p in P_]
    nets(name + "pl", lambda p: np.minimum.reduce([cone(p, A_[j], A_[j + 1], (.05, .075, .085, .08, .065, .045, .02)[j] * U, (.075, .085, .08, .065, .045, .02, .01)[j] * U) for j in range(6)]) - .022 * vn(p / .035), np.minimum.reduce(A_) - .2, np.maximum.reduce(A_) + .2, plume, .012); rod(name + "pb", M @ V((-.02, 0, .26)), M @ V((-.03, 0, .32)), .04 * U, "mustard")
KN = dict(top="steel", bot="steel", boot="steel", hand="steel", hat="hair", hatc="hair", cargo=False, sole="gun")
def knight(name, k, M, c="red", op=0.0, w=None, hide=(), plume=None, seat=False):
    k = dict(k); cut = []
    for s in hide: k["hl" if s > 0 else "hr"] = tuple(HID(k, s)); k["el" if s > 0 else "er"] = (0, -s, 0); cut.append(f"hand{0 if s > 0 else 1}")
    q = person(name, k, {**KN, **(w or {})}, (), M, cut=tuple(cut)); helmet(name + "hm", q["Mh"], q["U"], op, plume or c)
    wear(name + "sc", q, lambda l: np.maximum(bodyf(l, .020) - .004 * vn(l / .05), np.maximum(np.abs(l[..., 1]) - .118, np.maximum(-.07 - l[..., 2], l[..., 2] - .30))), c); skirt(name + "sk", q, c, z0=-.03, z1=-.17 if seat else -.21, fl=.35, gap=.02, hem="mustard"); wear(name + "bl", q, lambda l: np.maximum(bodyf(l, .030), np.abs(l[..., 2] + .025) - .018), "wood"); p = surf(q, 0, -.025, .03); bx(name + "bk", q["Mc"] @ T3(*(V(p) * q["U"])), (.012, .030, .026), "mustard")
    for s in (1, -1):
        o = np.array(tuple(q["shoL" if s > 0 else "shoR"])); [nets(f"{name}pd{s}{j}", lambda p, j=j: np.maximum(np.linalg.norm((p - o) / np.array([1, 1, .92]), axis=-1) - (.150 - .010 * j), np.abs(p[..., 2] - o[2] - .05 + .055 * j) - .040), o - .2, o + .2, "steel", .010) for j in range(2)]
        if s not in hide: e = q["elbL" if s > 0 else "elbR"]; rod(f"{name}ec{s}", e - V((0, 0, .0)) + V((0, -s * .05, 0)), e + V((0, s * .07, 0)), .085, "mustard", .04, 14)
        kn = q["kneL" if s > 0 else "kneR"]; ell_ = np.array(tuple(kn + V((.05, 0, 0)))); nets(f"{name}kn{s}", lambda p: np.linalg.norm((p - ell_) / np.array([1, 1, 1.0]), axis=-1) - .105, ell_ - .15, ell_ + .15, "mustard", .012)
    return q
def rider(name, M, c="red", op=0.0, hide=(), nod=0.0, hc="khaki", lance=True, face=0.0):
    horse(name + "h", M, c, hc, nod); k = pose(pel=(0, 0, .5), chest=(2, 0, 0), head=(2, 0, face), fl=(.34, .74, -.34), fr=(.34, -.74, -.34), hl=(.44, .20, .84), hr=(.44, -.20, .84), kl=(1, .6, .3), kr=(1, -.6, .3), tl=(0, 6), tr=(0, 6))
    q = knight(name, k, M @ T3(-.06, 0, .90), c, op, dict(anchor="pel"), hide, seat=True)
    if lance: a = q["hl"]; rod(name + "ln", a + V((0, 0, -.7)), a + V((0, 0, 1.9)), .026, "wood", .018); rod(name + "lt", a + V((0, 0, 1.9)), a + V((0, 0, 2.14)), .042, "steel", .002); o = a + V((0, 0, 1.75)); mesh(name + "pn", [o, o + V((-.34, .10, -.08)), o + V((-.62, .0, -.17)), o + V((-.34, .10, -.28)), o + V((0, 0, -.34))], [(0, 1, 3, 4), (1, 2, 3)], c)
    return q
def knightarm(name, q, u):
    """오른손으로 면갑을 밀어 올린다"""
    A0 = dict(elb=(.10, -.300, .06), hand=(.30, -.150, .395), d=(-.1, .45, .8)); A1 = dict(elb=(.08, -.350, .23), hand=(.215, -.190, .640), d=(-.25, .40, .7)); f = lambda k: lerp(A0[k], A1[k], u)
    arm(name, q, -1, f("elb"), f("hand"), f("d"), (-1, .1, .1), "steel", "steel", "steel", thumb=.6)

# ---------------- 로마 ----------------
RM = dict(top="paper", bot="skind", boot="wood", hat="hair", hair="hair", cargo=False, sole="wood")
def toga(name, k, M, c="red", hide=(), hair="hair", w=None):
    k = dict(k); cut = []
    for s in hide: k["hl" if s > 0 else "hr"] = tuple(HID(k, s)); k["el" if s > 0 else "er"] = (0, -s, 0); cut.append(f"hand{0 if s > 0 else 1}")
    q = person(name, k, {**RM, "hair": hair, **(w or {})}, ("harness_",), M, cut=tuple(cut)); skirt(name + "sk", q, "paper", z0=-.03, z1=-.225, fl=.30, gap=-1.0, hem=c); wear(name + "bl", q, lambda l: np.maximum(bodyf(l, .018), np.abs(l[..., 2] + .025) - .014), "wood")
    fold_ = lambda l: .007 * np.sin((l[..., 1] * .72 - l[..., 2] * .70) / .011)
    wear(name + "tg", q, lambda l: np.maximum(bodyf(l, .034) - fold_(l), np.abs(l[..., 1] * .72 - (l[..., 2] - .06) * .60) - .072), c); wear(name + "th", q, lambda l: np.maximum(bodyf(l, .042), np.abs(np.abs(l[..., 1] * .72 - (l[..., 2] - .06) * .60) - .072) - .009), "mustard")
    skirt(name + "tb", q, c, z0=.10, z1=-.23, fl=.16, r0=.185, gap=9.0); return q
def column(x, y, z0, h, r=.42):
    n = 80; vs, fs = [], []; zs = [z0 + .30 + (h - .85) * i / 6 for i in range(7)]
    for i, z in enumerate(zs):
        rr = r * (1 - .16 * i / 6)
        for j in range(n): a = 2 * math.pi * j / n; q_ = rr - .035 * abs(math.sin(a * 10)) ** .5; vs.append((x + q_ * math.cos(a), y + q_ * math.sin(a), z))
    for i in range(6):
        for j in range(n): fs.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
    mesh(f"co{x}{y}", vs, fs, "cream", False)
    for k_, (z, rr, hh) in enumerate(((z0 + .07, r * 1.35, .07), (z0 + .20, r * 1.18, .07), (z0 + h - .50, r * .98, .05), (z0 + h - .36, r * 1.18, .10))): rod(f"cb{x}{y}{k_}", (x, y, z - hh), (x, y, z + hh), rr, "cream", rr * (1.12 if k_ == 3 else 1), 28)
    bx(f"ca{x}{y}", T3(x, y, z0 + h - .16), (r * 1.3, r * 1.3, .10), "cream", .02)
def temple(x=-7.0):
    for i in range(4): bx(f"st{i}", T3(x - 1.5 + 0, 0, .14 + i * .28), (3.4 - i * .42, 9.0, .14), "wall" if i % 2 else "cream", .02)
    for y in (-6.3, -3.8, -1.3, 1.3, 3.8, 6.3): column(x + .3, y, 1.12, 5.2)
    bx("en", T3(x + .1, 0, 6.62), (.85, 7.6, .30), "cream", .03); bx("en2", T3(x + .15, 0, 7.05), (.98, 7.8, .12), "wall", .03); [bx(f"tr{i}", T3(x + .98, -7.2 + i * .9, 6.62), (.04, .16, .24), "wall") for i in range(17)]; mesh("pe", [(x + .9, -7.8, 7.17), (x + .9, 7.8, 7.17), (x + .9, 0, 9.4), (x - 4, -7.8, 7.17), (x - 4, 7.8, 7.17), (x - 4, 0, 9.4)], [(0, 1, 2), (0, 2, 5, 3), (1, 4, 5, 2)], "cream")
    blocks("tw", x - 3.2, -7, 7, 1.12, 6.4, 1.1, .5, ("paper", "paper", "wall"), 8, gap=.012); bx("td", T3(x - 3.05, 0, 2.7), (.1, .95, 1.6), "wood"); [bx(f"tdp{y}{z}", T3(x - 2.94, y, z), (.04, .36, .42), "khaki", .03) for y in (-.45, .45) for z in (1.75, 2.75, 3.75)]; [bx(f"tdf{y}", T3(x - 2.93, y, 2.8), (.12, .12, 1.75), "cream", .02) for y in (-1.05, 1.05)]; bx("tdt", T3(x - 2.93, 0, 4.5), (.16, 1.3, .14), "cream", .02)
def cypress(x, y, h, i=0): o = np.array((x, y, h * .53)); nets(f"cy{i}", lambda p: ell(p, T3(*o), (h * .13, h * .13, h * .48)) - .12 * vn(p / .22), o - h * .6, o + h * .6, "uni2" if i % 2 else "uni", .05); rod(f"cyt{i}", (x, y, 0), (x, y, .4), .09, "wood")
def paving(x0=-5, x1=4.5, y=2.6):
    rn = random.Random(4); G_ = {"wall": [], "paper": []}; X = x0
    while X < x1:
        w = rn.uniform(.5, .8); Y = -y + rn.uniform(-.2, .2)
        while Y < y: l = rn.uniform(.5, 1.0); G_[rn.choice(("wall", "wall", "paper"))].append((X + w / 2, Y + l / 2, .095 + rn.uniform(-.006, .006), w / 2 - .018, l / 2 - .018, .03)); Y += l
        X += w
    for c, B in G_.items(): merged("pv" + c, B, c)

# ---------------- 우리 군·연병장 ----------------
def modern(x=-9.0):
    """개략 연병장: 3층 생활관·나무·흰 선(특정 부대 아님)"""
    win = [(y - .8, y + .8, z, z + 1.15) for y in (-7.5, -5, -2.5, 2.5, 5, 7.5) for z in (.9, 3.4, 5.9)] + [(-.8, .8, z, z + 1.15) for z in (3.4, 5.9)] + [(-1.2, 1.2, 0, 2.5)]
    blocks("mb", x, -10, 10, 0, 7.8, 2.4, .65, ("cream",), 6, win, gap=.008, back="wall")
    for i, (a, b, c_, d) in enumerate(win):
        bx(f"mw{i}", T3(x - .10, (a + b) / 2, (c_ + d) / 2), (.05, (b - a) / 2, (d - c_) / 2), "glass", 0); bx(f"mm{i}", T3(x - .02, (a + b) / 2, (c_ + d) / 2), (.05, .04, (d - c_) / 2), "wall", 0); bx(f"ms{i}", T3(x + .16, (a + b) / 2, c_ - .05), (.14, (b - a) / 2 + .1, .05), "wall")
        for s in (a, b): bx(f"mj{i}{s}", T3(x + .06, s, (c_ + d) / 2), (.10, .05, (d - c_) / 2 + .03), "wall")
    for z in (2.85, 5.35): bx(f"mbn{z}", T3(x + .12, 0, z), (.10, 10.1, .16), "uni")
    bx("mrf", T3(x - .5, 0, 8.0), (1.1, 10.3, .22), "wall", .04); bx("mcp", T3(x + 1.0, 0, 2.75), (1.1, 1.9, .14), "uni", .03); [rod(f"mcq{s}", (x + 1.9, s * 1.6, 0), (x + 1.9, s * 1.6, 2.7), .09, "wall") for s in (1, -1)]
    for i, (yy, h) in enumerate(((-8.6, 4.2), (-6.2, 3.4), (6.0, 3.6), (8.8, 4.4))): tree(x + 2.6, yy, h, i)
    for y in (-3.4, 3.4): bx(f"ln{y}", T3(-1, y, .004), (7, .05, .012), "cream", 0)
KS = dict(top="uni", bot="uni2", boot="boot", hat="cap", hatc="uni2", nape=-.17)
def kor(name, k, M=None, hide=(-1,)):
    k = dict(k); cut = []
    for s in hide: k["hl" if s > 0 else "hr"] = tuple(HID(k, s)); k["el" if s > 0 else "er"] = (0, -s, 0); cut.append(f"hand{0 if s > 0 else 1}")
    return person(name, k, KS, ("belt",), M, cut=tuple(cut))
KSAL = dict(elb=(.030, -.355, .225), hand=(.140, -.300, .440), dirv=(.12, .60, .66), nrm=(.62, .34, -.70))

# ================= 장면 =================
CA = ((8.0, -.05, 1.62), (0, .12, 1.30), 64)
def hatup(q, h): return q["Mh"] @ T3(.05 * h, 0, .008 + .23 * h) @ RY(-4 - 12 * h)
def a_people(h, u, st=0.0, un=1.0):
    q = redcoat("a", stand(head=(1, 0, 10 * u)), T3(0, -.46, 0) @ E(0, 0, 10), hide=(-1,), hatM=None); tricorn("aht", hatup(q, h), q["U"])
    A1 = dict(SAL, hand=(.165, -.300, .470 + .17 * h), elb=(.045, -.345, .235 + .05 * h)); salute("aa", q, 1.0, "red", "blue", A1=A1); post(T3(-.35, .72, 0) @ E(0, 0, -14), max(.02, un), st, .98)
def s_a(n=24):
    yard(); barracks(-6.0)
    def an(p, i): h = ease(min(1, i / 9)) if i < 12 else 1 - ease((i - 12) / 6); un = ease((i - 10) / 7); a_people(.12 + .88 * h if i < 12 else h, ease((i - 12) / 8), 0, un)
    return loop(n, an, CA, a=dict(hz=HZ(CA), paper=V((-.3, .72, 1.1))))
CB = ((8.0, -.6, 1.70), (0, .05, 1.26), 65)
def s_b(n=48):
    """장교가 지나가고 병사가 두 손으로 모자를 벗어 고개를 숙인다"""
    yard(); barracks(-6.0)
    def an(p, i):
        u = ease((i - 8) / 14); bow = ease((i - 16) / 12); y = 2.05 - 1.55 * i / 47
        k = walk(i / 16 % 1, .30, .10, 2, arm=.22); q = redcoat("o", k, T3(-1.15, y, 0) @ E(0, 0, -62), OF, True)
        s = redcoat("s", stand(hip=(6 * bow, 0, 0), chest=(3 + 10 * bow, 0, 0), head=(2 + 11 * bow, 0, 0)), T3(.25, -.42, 0) @ E(0, 0, 42), hide=(1, -1), hatM=None)
        pts = ((.0, .515), (.10, .74), (.32, .60), (.37, .26), (.32, .03)); w = u * 4; j = min(3, int(w)); f = w - j; hx, hz = lerp(pts[j], pts[j + 1], f); H0 = s["M1"]; Hm = s["Mc"] @ T3(hx * s["U"], 0, hz * s["U"]) @ RY(-4 + 22 * u); mix = min(1, u * 6); Hq = Matrix.Translation(H0.translation.lerp(Hm.translation, mix)) @ H0.to_quaternion().slerp(Hm.to_quaternion(), mix).to_matrix().to_4x4(); tricorn("sh", Hq, s["U"])
        for sd in (1, -1):
            c_ = s["Mc"].inverted() @ (Hq @ V((.05 * s["U"], sd * .30 * s["U"], .16 * s["U"]))); c_ = c_ / s["U"]; r = ease((i - 2) / 6); h0 = V((.03, sd * .235, -.135)); hnd = h0.lerp(c_, r); b = r * (1 - r) * 4; hnd += V((.12 * b, sd * .02 * b, 0)); el = V((-.03, sd * .215, .02)).lerp(V((.12, sd * .34, (hnd.z + .185) / 2 - .03)), r); arm(f"sa{sd}", s, sd, el, hnd, V((.05, .02, -1)).lerp(V((.05, -sd * .45, .55)), r), V((0, -sd, 0)).lerp(V((-.1, -sd, 0)), r), "red", "blue", thumb=.5)
    return loop(n, an, CB, a=dict(hz=HZ(CB)))
CC = ((6.4, .25, 1.75), (0, .0, 1.34), 66)
def s_c(n=44):
    """벗을 때마다 모자가 찌그러지고 레이스가 풀린다"""
    yard(); barracks(-6.0)
    def an(p, i):
        cy = min(2.999, i / 10); j = int(cy); f = cy - j; up = .5 + .5 * math.cos(2 * math.pi * f) if i < 30 else 0; up = 1 - ease((f - .02) / .36) if f < .5 else ease((f - .62) / .34); up = up if i < 27 else (1 - ease((f - .02) / .36) if i < 24 else 0); cr = min(1, .15 + (j + (f > .45)) * .30); late = max(0, i - 27)
        s = redcoat("s", stand(head=(5 * (1 - up) + 2, 0, 7 * math.sin(late * .75) * (late > 0)), chest=(3, 0, 0)), T3(0, 0, 0) @ E(0, 0, 4), hide=(1, -1), hatM=None)
        bz = lambda a, b, c_, u_: (1 - u_) ** 2 * a + 2 * u_ * (1 - u_) * b + u_ * u_ * c_; x_, z_ = bz(.0, .62, .36, 1 - up), bz(.515, .62, .015, 1 - up); Hq = s["Mc"] @ T3(x_ * s["U"], 0, z_ * s["U"]) @ RY(-4 + 20 * (1 - up)); tricorn("sh", Hq, s["U"], crush=cr)
        for sd in (1, -1): c_ = (s["Mc"].inverted() @ (Hq @ V((.05 * s["U"], sd * .315 * s["U"], .15 * s["U"])))) / s["U"]; arm(f"sa{sd}", s, sd, V((.13, sd * .345, (c_.z + .185) / 2 - .06)), c_, (.05, -sd * .45, .55), (-.1, -sd, 0), "red", "blue", thumb=.5)
    return loop(n, an, CC, a=dict(hz=HZ(CC), sweat=V((.2, .30, 1.75))))
CD = ((8.2, -.2, 1.70), (0, .06, 1.28), 66)
def s_d(n=30):
    yard(); barracks(-6.0)
    def an(p, i):
        u = ease((i - 1) / 7); bow = ease((i - 6) / 6) * (1 - .45 * ease((i - 20) / 8)); nod = math.sin(math.pi * max(0, min(1, (i - 14) / 12))) ; s = redcoat("s", stand(chest=(3 + 8 * bow, 0, 0), head=(2 + 10 * bow, 0, 0)), T3(0, -.55, 0) @ E(0, 0, 26), hide=(-1,)); salute("sa", s, u, "red", "blue")
        redcoat("o", stand(head=(1 + 17 * nod, 0, -4), hl=(.02, .30, .86), hr=(.10, -.28, .92)), T3(-.35, .72, 0) @ E(0, 0, -32), OF, True)
    return loop(n, an, CD, a=dict(hz=HZ(CD)))
CN = ((4.4, .62, 1.18), (-.35, .72, 1.14), 74)
def s_n(n=10):
    """명령서 가까이: 모자 벗기 그림에 빨간 X가 찍힌다"""
    yard(); barracks(-6.0)
    def an(p, i): post(T3(-.35, .72, 0) @ E(0, 0, -14), 1.0, max(0, (i - 1) / 4) if i > 1 else 0, .98 if i != 5 else .995)
    return loop(n, an, CN, a=dict(hz=HZ(CN), x=T3(-.35, .72, 0) @ E(0, 0, -14) @ V((.08, 0, 1.31 * .98)), h2=T3(-.35, .72, 0) @ E(0, 0, -14) @ V((.08, 0, .86 * .98))))
CE = ((7.4, -.1, 1.60), (0, .16, 1.32), 66)
def e_(bg):
    yard(); bg(-6.0); q = redcoat("a", stand(), T3(0, -.22, 0) @ E(0, 0, 10), hide=(-1,)); salute("aa", q, 1.0, "red", "blue"); return dict(cam=CE, a=dict(hz=HZ(CE)))
def cat(P, t):
    """점들을 지나는 매끈한 곡선"""
    i = int(t); f = t - i; g = lambda k: np.array(P[max(0, min(len(P) - 1, k))], float); a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); return tuple(.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3))
def s_q(n=16, far=6.0):
    """금색 물음표가 도는 층"""
    cam = ((far, 0, 0), (0, 0, 0), 60)
    def an(p, i):
        a = 32 * math.sin(2 * math.pi * p); M = E(0, 0, a); P = [(-.27, .30), (-.22, .47), (-.06, .57), (.12, .55), (.26, .42), (.27, .24), (.16, .08), (.03, -.04), (.0, -.20)]
        A_ = [np.array(tuple(M @ V((0, a_, b_)))) for t_ in np.linspace(0, 7.999, 41) for a_, b_ in [cat(P, t_)]]; nets("qb", lambda p: np.minimum.reduce([cone(p, A_[j], A_[j + 1], .098, .098) for j in range(40)]), np.minimum.reduce(A_) - .12, np.maximum.reduce(A_) + .12, "mustard", .013)
        o = np.array((0, 0, -.45)); nets("qd", lambda p: np.linalg.norm(p - o, axis=-1) - .125, o - .15, o + .15, "mustard", .014)
    return loop(n, an, cam, a=dict(c=V((0, 0, 0))), sun=(.55, .55, .65))
CF = ((13.8, 0, 2.3), (0, 0, 1.75), 62)
def s_f(n=24):
    yard(22); castle(-7.5)
    def an(p, i):
        op = ease((i - 8) / 10); nb = .03 * math.sin(2 * math.pi * p * 2); rider("r", T3(0, 1.34, 0) @ E(0, 0, -60), "blue", 0, (), -nb, "wood"); q = rider("k", T3(0, -1.34, 0) @ E(0, 0, 60), "red", op, (-1,), nb, "khaki"); knightarm("ka", q, op) 
    return loop(n, an, CF, a=dict(hz=HZ(CF)))
CG = ((5.8, .1, 1.62), (0, .02, 1.30), 70)
def s_g(n=26):
    """가까이: 면갑이 올라가고 얼굴이 보인다"""
    yard(22); castle(-6.5)
    def an(p, i): op = ease((i - 3) / 13) + .05 * math.sin(max(0, min(1, (i - 16) / 6)) * math.pi); q = knight("k", stand(head=(1, 0, 6)), T3(0, 0, 0) @ E(0, 0, 14), "red", op, None, (-1,)); knightarm("ka", q, op)
    return loop(n, an, CG, a=dict(hz=HZ(CG)))
CR = ((8.0, -.25, 1.72), (0, .02, 1.28), 66)
def s_r(n=40):
    """로마 사람이 걸어와 빈 오른손을 펴 보인다(팔꿈치를 굽혀 어깨 옆으로, 팔을 앞으로 뻗지 않는다)"""
    S.terrain(flat=26, seed=8); temple(-7.5); paving(); [cypress(-4.8, y, h, i) for i, (y, h) in enumerate(((-4.4, 5.4), (4.6, 5.0), (-7, 4.6), (7.2, 5.6)))]
    def an(p, i):
        w = min(1, i / 20); u = ease((i - 18) / 9); x = -2.6 + 2.6 * w; k = walk(i / 14 % 1, .28 , .09, 2, arm=.2) if i < 20 else stand(); q = toga("r", k, T3(x, .22, 0) @ E(0, 0, -6), "red", (-1,)); wv = .05 * math.sin(max(0, i - 27) * .8)
        A0 = dict(DOWN, elb=(-.02, -.215, .02)); A1 = dict(elb=(.05, -.330, .055), hand=(.13, -.375 + wv, .315), dirv=(.04, -.04 + wv * 3, 1), nrm=(1, .12, 0)); b = 4 * u * (1 - u); f = lambda a: lerp(A0[a], A1[a], u); arm("ra", q, -1, V(f("elb")), V(f("hand")) + V((.12 * b, 0, 0)), V(f("dirv")) + V((.7 * b, 0, 0)), f("nrm"), "paper", None, thumb=.3 + .7 * u, spread=.42 * u)
        toga("g", stand(hl=(.05, .30, .90), hr=(.05, -.30, .90)), T3(1.9, -.86, 0) @ E(0, 0, 160), "blue", (), "wood", dict(nape=-.19))
    return loop(n, an, CR, a=dict(hz=HZ(CR), palm=V((.18, -.33, 1.35))))
def s_rs():
    k = s_r(2); return k
CP = ((5.2, 0, 1.35), (0, 0, 1.33), 62)
def s_p():
    """게시판 위 액자 둘(그림은 2D에서 끼운다). 앵커 = 액자 안쪽 모서리"""
    bx("bk", T3(-.2, 0, 1.4), (.03, 4, 2.4), "boot", 0); vs = [(-3 + i * .46) for i in range(14)]; [bx(f"w{i}", T3(-.12, y, 1.4), (.05, .222, 2.2), "wood", .012) for i, y in enumerate(vs)]; a = {}
    for s, c in ((-1, "red"), (1, "blue")):
        y = s * .415; z = 1.28; hw, hh = .320, .50
        for d in (-1, 1): bx(f"fv{s}{d}", T3(.03, y + d * (hw + .035), z), (.05, .042, hh + .075), "mustard", .014); bx(f"fh{s}{d}", T3(.03, y, z + d * (hh + .035)), (.05, hw + .005, .042), "mustard", .014)
        bx(f"fp{s}", T3(-.05, y, z), (.012, hw, hh), "paper", 0); rod(f"nl{s}", (0, y, z + hh + .20), (.07, y, z + hh + .20), .026, "steel"); [rod(f"st{s}{d}", (.05, y, z + hh + .20), (.05, y + d * hw * .8, z + hh + .06), .008, "khaki") for d in (-1, 1)]
        for q_, (dy, dz) in dict(tl=(-1, 1), br=(1, -1)).items(): a[f"{'l' if s < 0 else 'r'}{q_}"] = V((-.038, y + dy * hw, z + dz * hh))
    bx("sh", T3(.05, 0, .50), (.20, 3, .045), "wood", .015)
    return dict(cam=CP, a=a, sun=(.75, .75, .75))
CM = ((8.4, 0, 1.70), (0, .04, 1.30), 66)
def s_m(): yard(); modern(-8.5); return dict(cam=CM, a=dict(hz=HZ(CM)))
def s_k(n=14):
    yard(); modern(-8.5)
    def an(p, i): q = kor("k", stand(), T3(0, -.50, 0) @ E(0, 0, 14)); salute("ka", q, ease(i / 9) * (1 + .0), "uni", None, A1=KSAL)
    return loop(n, an, CM, a=dict(hz=HZ(CM)))
def s_kk(n=14):
    yard(); modern(-8.5)
    def an(p, i):
        q = kor("k", stand(), T3(0, -.50, 0) @ E(0, 0, 14)); salute("ka", q, 1, "uni", None, A1=KSAL); s = redcoat("s", stand(), T3(-.05, .58, 0) @ E(0, 0, -6), hide=(-1,)); salute("sa", s, ease((i - 1) / 9), "red", "blue")
    return loop(n, an, CM, a=dict(hz=HZ(CM)))
SHOTS = dict(a=s_a, b=s_b, c=s_c, d=s_d, n=s_n, eb=lambda: e_(barracks), ec=lambda: e_(castle), q=s_q, qs=lambda: s_q(16, 9.6), f=s_f, g=s_g, r=s_r, p=s_p, m=s_m, k=s_k, kk=s_kk)
if __name__ == "__main__": main(SHOTS)
