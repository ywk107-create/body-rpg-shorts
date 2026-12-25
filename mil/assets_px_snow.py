"""MD116 제설제 3D: 눈 오는 새벽 막사 앞에서 뿌리는 병사(cast)·눈 결정과 알갱이(flake)·얼음 격자(lat)·염화칼슘 알갱이(grain)·온도계(therm)·미리 뿌린 길(pre)·녹스는 쇠(rust)·넉가래(push). 막사는 특정 부대가 아닌 개략.
사용: MIL_GPU=OPTIX <bpy python> mil/assets_px_snow.py <샷> out/px3_md116 [장 번호,…]"""
from assets_px_land import *
from assets_px_doll import reach
WINTER = dict(top="uni", bot="uni2", hat="beanie", hatc="uni2", hand="glove", hem=.12)
def gs(x, y, cut=True):
    x, y = np.asarray(x, float), np.asarray(y, float); z = (fb(x * .6, y * .6, 4) - .5) * .28 + (fb(x * 3, y * 3, 7, 2) - .5) * .06; e = np.clip((np.abs(y - .1) - 1.35) / .7, 0, 1); return z * (.25 + .75 * e) + .20 * e
def window(x, y, z, lit, w=.62, h=.85, n=""):
    bx(f"wf{x}{z}{n}", T3(x, y, z), (w + .07, .05, h + .07), "cream"); bx(f"wg{x}{z}{n}", T3(x, y - .045, z), (w, .02, h), "winl" if lit else "glass", 0); bx(f"wm{x}{z}{n}", T3(x, y - .07, z), (.025, .02, h), "cream", 0); bx(f"wn{x}{z}{n}", T3(x, y - .07, z + .1), (w, .02, .025), "cream", 0); bx(f"ws{x}{z}{n}", T3(x, y - .12, z - h - .10), (w + .12, .13, .045), "cream"); nets(f"wsn{x}{z}{n}", lambda p: rbox(p, T3(x, y - .13, z - h - .03), (w + .11, .11, .06), .04) - .03 * vn(p / .15), (x - w - .2, y - .3, z - h - .15), (x + w + .2, y + .05, z - h + .10), "snow", .03)
def barracks(y=8.5, x0=-8.0, x1=6.5):
    c = (x0 + x1) / 2; hw = (x1 - x0) / 2; bx("wall", T3(c, y + 2, 2.5), (hw, 2, 2.6), "brickw"); bx("base", T3(c, y + 1.95, .25), (hw + .05, 2, .45), "wall"); bx("band", T3(c, y + 1.97, 2.62), (hw + .03, 2, .09), "cream")
    for i in range(6):
        x = x0 + 1.3 + i * 2.4
        for j, z in enumerate((1.55, 3.85)):
            if not (i == 3 and j == 0): window(x, y, z, (i * 3 + j * 2) % 5 in (0, 1, 3))
    xd = x0 + 1.3 + 7.2; bx("door", T3(xd, y - .02, 1.05), (.62, .05, 1.1), "wood"); bx("dg", T3(xd, y - .08, 1.45), (.40, .02, .42), "winl", 0); bx("can", T3(xd, y - .6, 2.38), (1.0, .65, .06), "steel"); nets("cans", lambda p: rbox(p, T3(xd, y - .6, 2.50), (1.0, .66, .10), .08) - .05 * vn(p / .25), (xd - 1.2, y - 1.4, 2.35), (xd + 1.2, y + .2, 2.72), "snow", .04)
    bx("roof", T3(c, y + 1.9, 5.2), (hw + .25, 2.3, .10), "asph"); nets("roofs", lambda p: rbox(p, T3(c, y + 1.9, 5.42), (hw + .30, 2.35, .20), .14) - .14 * vn(p / np.array([.7, .5, .4])), (x0 - .6, y - .8, 5.1), (x1 + .6, y + 4.5, 5.9), "snow", .09)
    rn = random.Random(3); [rod(f"ic{k}", (x0 + rn.uniform(0, 2 * hw), y - .38, 5.14), (0, 0, 0), .03, "ice") for k in ()]
    for k in range(34): x = x0 + rn.uniform(0, 2 * hw); rod(f"ic{k}", (x, y - .40, 5.14), (x, y - .40, 5.14 - rn.uniform(.10, .38)), .030, "ice", .004, 5)
def lamp(x, y):
    rod("lp", (x, y, 0), (x, y, 3.3), .05, "asph", .035); rod("la", (x, y, 3.25), (x - .55, y, 3.45), .03, "asph"); bx("lh", T3(x - .62, y, 3.42) @ E(0, -8), (.20, .10, .05), "asph"); bx("lg", T3(x - .62, y, 3.36) @ E(0, -8), (.15, .08, .02), "winl", 0); nets("lsn", lambda p: rbox(p, T3(x - .62, y, 3.50) @ E(0, -8), (.21, .11, .05), .04) - .02 * vn(p / .1), (x - .9, y - .2, 3.38), (x - .35, y + .2, 3.6), "snow", .02)
def yard(road="snow", seed=2, bank=True):
    rn = random.Random(seed); ground(gs, (-24, 24), (-6, 40), "snow", 360, 240); barracks(); lamp(2.7, 3.0)
    for i, (x, y, h) in enumerate(((-6.4, 5.6, 4.6), (5.2, 6.0, 5.2), (8.4, 5.0, 4.2), (-9.8, 7.5, 5.4), (11, 9, 6), (-13, 12, 6))): pine(x, y, .1, h, 400 + i, "grass", True)
    for i in range(9 if bank else 0): x = -7 + i * 1.7; stone(x, 1.95 + rn.uniform(-.1, .2), .12, rn.uniform(.30, .48), 40 + i, "snow", (1.6, 1, .75))
    for i in range(24): x, y = rn.uniform(-6, 7), rn.choice((rn.uniform(-2.6, -1.4), rn.uniform(1.4, 2.6))); stone(x, y, float(gs(x, y)), rn.uniform(.03, .09), 80 + i, "snow")
    log((-2.7, 2.6, 0), (-2.7, 2.6, 1.05), .05, 71); log((-4.6, 2.6, 0), (-4.6, 2.6, 1.05), .05, 72); bx("bd", T3(-3.65, 2.56, .82), (1.02, .03, .30), "wood"); nets("bds", lambda p: rbox(p, T3(-3.65, 2.56, 1.16), (1.05, .07, .05), .04) - .03 * vn(p / .12), (-4.9, 2.4, 1.05), (-2.5, 2.75, 1.3), "snow", .025)
def bucket(M, nm="bk"):
    n = 20; vs, fs = [], []
    for z, r in ((0, .125), (.27, .165), (.27, .150), (.05, .118)): vs += [M @ V((r * math.cos(6.2832 * i / n), r * math.sin(6.2832 * i / n), z)) for i in range(n)]
    for a in range(3): fs += [(a * n + i, a * n + (i + 1) % n, a * n + n + (i + 1) % n, a * n + n + i) for i in range(n)]
    mesh(nm, vs, fs, "red", True); nets(nm + "s", lambda p: np.maximum(np.hypot(loc(p, M)[..., 0], loc(p, M)[..., 1]) - .15, np.abs(loc(p, M)[..., 2] - .19 - .05 * vn(p / .05)) - .04), M.translation - V((.2, .2, .1)), M.translation + V((.2, .2, .4)), "salt", .014)
    p = [M @ V((.165 * math.cos(a), 0, .26 + .19 * math.sin(a))) for a in np.linspace(0, 3.1416, 9)]; [rod(f"{nm}h{i}", a, b, .008, "steel", verts=5) for i, (a, b) in enumerate(zip(p, p[1:]))]; return M @ V((0, 0, .45))
def s_cast():
    """한 바퀴 30장: 양동이에서 떠서(0~9) 옆으로 크게 뿌린다(12~19)"""
    yard(); K_ = [(0, (.32, .32, 1.20), 0), (7, (.30, .32, 1.10), 4), (12, (-.24, -.58, 1.20), -24), (16, (.60, -.34, 1.30), 8), (19, (.58, .00, 1.42), 26), (24, (.46, .14, 1.26), 14), (30, (.32, .32, 1.20), 0)]
    def b(f, i):
        ts = [k[0] for k in K_]; hr = tuple(float(np.interp(i, ts, [k[1][j] for k in K_])) for j in range(3)); tw = float(np.interp(i, ts, [k[2] for k in K_])); s = math.sin(6.2832 * f)
        q = person("s", pose(pel=(.02, .01 * s, .91), hip=(5, 0, tw * .25), chest=(8, 0, tw * .75), head=(8, 0, -tw * .5), hl=(.30, .44, 1.18), hr=hr, el=(-.6, 1, -.3), er=(-.7, -1, -.4), fl=(.17, .13, .09), fr=(-.16, -.14, .09), tl=(0, 12), tr=(8, 14), gl=(.2, .1, -1), gr=(.6, .1, -.6), grip=(.9, .35)), WINTER, ("belt", "scarf"), M=T3(-.62, .1, .02) @ E(0, 0, -10), res=.0105, puff=.10); bucket(T3(*(q["hl"] - V((.02, 0, .50)))) @ E(4 * s, 0, 20)); return dict(a=dict(hand=q["hr"], lamp=V((2.08, 3.0, 3.36)), spot=V((.95, -.45, .05)), hz=V((0, 90000, 1.05))))
    return loop(30, b, ((1.45, -4.5, 1.22), (-.05, 0, 1.08), 45))
def flake(name, M, r, seed, c="ice", th=.05):
    """육각 눈 결정: 가지마다 잔가지"""
    rn = random.Random(seed); a1, a2, l1, l2 = rn.uniform(.30, .45), rn.uniform(.60, .75), rn.uniform(.30, .42), rn.uniform(.16, .26); vs, fs = [], []
    def bar(p, q, w):
        d = (q - p).normalized(); s = V((-d.y, d.x, 0)) * w; i = len(vs); vs.extend([M @ (v + V((0, 0, z))) for z in (-th * r, th * r) for v in (p - s, p + s, q + s * .7, q - s * .7)]); fs.extend([(i, i + 1, i + 2, i + 3), (i + 7, i + 6, i + 5, i + 4), (i, i + 4, i + 5, i + 1), (i + 1, i + 5, i + 6, i + 2), (i + 2, i + 6, i + 7, i + 3), (i + 3, i + 7, i + 4, i)])
    for k in range(6):
        a = k * math.pi / 3; u = V((math.cos(a), math.sin(a), 0)); bar(u * 0, u * r, .055 * r)
        for t, l in ((a1, l1), (a2, l2)):
            for s in (-1, 1): v = V((math.cos(a + s * 1.047), math.sin(a + s * 1.047), 0)); bar(u * r * t, u * r * t + v * r * l, .040 * r)
        v0, v1 = u * r * .24, V((math.cos(a + 1.047), math.sin(a + 1.047), 0)) * r * .24; bar(v0, v1, .035 * r)
    return mesh(name, vs, fs, c)
def grit(name, c, r, seed, melt=0.0, mt="salt"): nets(name, lambda p: np.linalg.norm((p - np.array(c)) / np.array([1.15, 1, .85]), axis=-1) * .9 - r * (1 - melt) * (.78 + .36 * vn((p - np.array(c)) / (r * .75) + seed * 3.3) + .10 * vn(p / (r * .2) + seed)), [v - r * 1.35 for v in c], [v + r * 1.35 for v in c], mt, max(.012, r / 16))
def s_flake():
    """눈 결정이 쌓인 바닥에 하얀 알갱이가 떨어지고, 닿은 자리부터 녹아 물이 번진다(66장)"""
    rn = random.Random(6); FL = [(rn.uniform(-2.0, 2.0), rn.uniform(-1.3, 2.6), rn.uniform(.24, .46), k) for k in range(46)]; G_ = [(.05, -.15, .24, 4), (-.85, .45, .18, 9), (.80, .70, .20, 13), (-.35, 1.35, .17, 17), (1.25, -.45, .16, 20)]
    ground(lambda X, Y: (fb(X * 1.3, Y * 1.3, 5) - .5) * .5 + (fb(X * 7, Y * 7, 6, 2) - .5) * .12 - .25, (-60, 60), (-4, 120), "snow", 260, 260, px_=2.6); base = dict((k, (rn.uniform(-28, 28), rn.uniform(-28, 28), rn.uniform(0, 60), rn.uniform(-.06, .22))) for *_, k in FL)
    def b(f, i):
        for x, y, r, k in FL:
            m_ = max([ease((i - t0 - 8 - 26 * math.hypot(x - gx, y - gy)) / 16) for gx, gy, _, t0 in G_]); rx, ry, rz, z = base[k]
            if m_ < .92: flake(f"fl{k}", T3(x, y, z - .16 * m_) @ E(rx * (1 - m_), ry * (1 - m_), rz), r * (1 - .55 * m_), k)
        for j, (x, y, r, t0) in enumerate(G_):
            fall = max(0, (t0 - i) / 6); w = ease((i - t0 - 3) / 40); grit(f"gr{j}", (x, y, .20 + fall * 1.3), r, j, .55 * w)
            if w > .03: R_ = r * (1.1 + 1.9 * w); nets(f"wt{j}", lambda p, x=x, y=y, R_=R_: np.linalg.norm((p - np.array([x, y, .02])) / np.array([1.25, 1, .16]), axis=-1) * .16 - R_ * .16 * (.86 + .28 * vn(p / .35 + j)), (x - R_ * 1.5, y - R_ * 1.3, -.14), (x + R_ * 1.5, y + R_ * 1.3, .24), "water", .022)
        a = i / 66; return dict(cam=((.5 - .4 * a, -3.5 + .3 * a, 2.3), (.05, .35, .05), 42), a=dict(g=V((.05, -.15, .3)), hz=V((0, 90000, 2.3))))
    return loop(66, b, ((.5, -3.5, 2.3), (.05, .35, .05), 42))
def s_lat():
    """얼음 격자(육각으로 묶인 물) → 30장부터 소금기 알갱이가 끼어들며 줄이 끊기고 흩어짐(78장)"""
    P, B_ = [], []; a = .52
    for l in range(3):
        for q in range(-4, 5):
            for r in range(-4, 5):
                for s in (0, 1):
                    x = a * 1.732 * (q + r / 2) + (a * .866 if s else 0); z = a * 1.5 * r + (a * .5 if s else 0)
                    if abs(x) < 1.75 and abs(z) < 1.9: P.append((x, (l - 1) * .62 + (.09 if s else -.09), z))
    P = np.array(P); D_ = np.linalg.norm(P[:, None] - P[None], axis=-1); pr = [(i, j) for i in range(len(P)) for j in range(i) if D_[i, j] < a * 1.14 or (abs(P[i][1] - P[j][1]) > .3 and D_[i, j] < .70 and (i + j) % 3 == 0)]
    ion = [(-.62, -.2, .55, 0), (.55, .1, -.35, 4), (.10, -.3, 1.15, 8), (-.35, .2, -1.05, 12), (1.05, -.1, .75, 15)]; rn = np.random.RandomState(3); ph = rn.uniform(0, 6.3, (len(P), 3))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=1); s0 = bpy.context.object; bpy.ops.object.shade_smooth(); mo = {}
    for c in ("water", "salt", "expl"): me = s0.data.copy(); me.materials.clear(); me.materials.append(m(c)); me.use_fake_user = True; mo[c] = me
    clear([s0])
    def sph(n, c, r, mt): o = bpy.data.objects.new(n, mo[mt]); bpy.context.collection.objects.link(o); o.location = c; o.scale = (r,) * 3; o["dup"] = 1
    def b(f, i):
        t = max(0, i - 26); Q_ = P + .018 * np.sin(i * .55 + ph)
        for x, y, z, d in ion:
            c = np.array([x, y, z]); e = ease((t - d) / 22); v = P - c; L_ = np.linalg.norm(v, axis=1, keepdims=True); Q_ = Q_ + v / L_ * np.exp(-(L_ / .75) ** 2) * .42 * e + .16 * e * np.exp(-(L_ / .9) ** 2) * np.sin(ph * 3 + i * .11)
        for j, p in enumerate(Q_): sph(f"o{j}", p, .150, "water"); u = np.array([math.cos(ph[j, 0] + i * .02 * min(1, t / 20)), -.35, math.sin(ph[j, 0] + i * .02 * min(1, t / 20))]); w = np.array([math.cos(ph[j, 0] + 1.82), -.35, math.sin(ph[j, 0] + 1.82)]); sph(f"h{j}", p + u * .135, .072, "salt"); sph(f"k{j}", p + w * .135, .072, "salt")
        for j, (p, q) in enumerate(pr):
            if np.linalg.norm(Q_[p] - Q_[q]) < D_[p, q] * 1.20 + .02: rod(f"b{j}", Q_[p], Q_[q], .022, "ice", verts=6)
        for j, (x, y, z, d) in enumerate(ion):
            e = ease((t - d) / 12)
            if t > d: s_ = 1 - e; sph(f"i{j}", (x + (1.9 if x > 0 else -1.9) * s_, y - 1.0 * s_, z + 1.2 * s_), .235, "expl")
        a_ = i / 78; return dict(cam=((1.2 - 1.6 * a_, -5.0, .75), (0, 0, -.05), 47), a=dict(ion=V((-.62, -.2, .55)), w=V((.52, -.3, .2))))
    return loop(78, b, ((1.2, -5.0, .75), (0, 0, -.05), 47))
def s_grain():
    """염화칼슘 알갱이: 물방울이 모여들어 젖고(0~38) → 녹아 웅덩이로 퍼진다(38~77)"""
    ground(lambda X, Y: (fb(X * 1.1, Y * 1.1, 5) - .5) * .30 + (fb(X * 9, Y * 9, 6, 2) - .5) * .07 - .10 - .10 * np.exp(-(X ** 2 + Y ** 2) / .9), (-60, 60), (-4, 120), "snow", 260, 260, px_=2.4); rn = np.random.RandomState(5); dr = [(rn.uniform(0, 6.28), rn.uniform(.05, 1.25), rn.uniform(1.7, 2.6), rn.uniform(.045, .085), rn.uniform(0, 34)) for _ in range(34)]
    for k in range(9): a = k * .7 + .3; stone(1.5 * math.cos(a) * 1.3, 1.5 * math.sin(a) + .6, -.05, .10 + .05 * (k % 3), 30 + k, "snow")
    def b(f, i):
        w = ease(i / 34); ml = ease((i - 36) / 44); grit("g", (0, 0, .50 - .26 * ml), .62, 3, .62 * ml)
        if ml < .5: [nets(f"gc{k}", lambda p, k=k: np.linalg.norm(p - np.array([(-.62, .60, .42, -.50)[k], -.25, .16]), axis=-1) - .13 * (.8 + .4 * vn(p / .06 + k)), ((-.8, .4, .2, -.7)[k], -.45, 0), ((-.4, .8, .65, -.3)[k], -.05, .33), "salt", .014) for k in range(4)]
        if w > .1: R_ = .55 + .30 * w + 1.05 * ml; nets("pud", lambda p: np.linalg.norm((p - np.array([0, 0, -.06])) / np.array([1.15, 1, .13]), axis=-1) * .13 - R_ * .13 * (.88 + .24 * vn(p / .4)), (-R_ * 1.4, -R_ * 1.3, -.32), (R_ * 1.4, R_ * 1.3, .20), "water", .022)
        for k, (a, h, r, s_, t0) in enumerate(dr):
            u = ((i - t0) / 26); 
            if 0 < u < 1: q = .62 + (r - .62) * (1 - u) ** 1.4; c = V((q * math.cos(a), q * math.sin(a) * .7 - .1, .45 + (h - .45 + .4) * (1 - u * .8))); nets(f"d{k}", lambda p, c=c, s_=s_: np.minimum(np.linalg.norm(p - np.array(c), axis=-1) - s_, cone(p, c, c + V((0, 0, s_ * 1.7)), s_ * .8, .006)), c - V((s_, s_, s_)), c + V((s_, s_, s_ * 2)), "water", .012)
            elif u >= 1 and ml < .6: aa, z = a, .22 + .55 * h / 1.25; rr = .63 * math.sqrt(max(.05, 1 - ((z - .5) / .62) ** 2)); c = V((rr * math.cos(aa), rr * math.sin(aa), z - .10 * ((i - t0 - 26) / 30))); nets(f"e{k}", lambda p, c=c, s_=s_: np.linalg.norm((p - np.array(c)) / np.array([1, 1, 1.25]), axis=-1) - s_ * .8, c - V((.12, .12, .13)), c + V((.12, .12, .13)), "water", .013)
        a_ = i / 78; return dict(cam=((.9 - .5 * a_, -5.0, 1.75), (0, 0, .52), 46), a=dict(top=V((0, 0, 1.05 - .6 * ml)), side=V((.55, -.3, .5)), hz=V((0, 90000, 1.75))))
    return loop(78, b, ((.9, -5.0, 1.75), (0, 0, .52), 46))
def beaker(x, ice, i, seed):
    n = 36; r = .36; vs, fs = [], []                                     # 뒤쪽 유리 벽만(앞은 비워 속이 보임)
    for z in (0, 1.0): vs += [(x + r * math.cos(math.pi * k / n), .0 + r * math.sin(math.pi * k / n), z) for k in range(n + 1)]
    mesh(f"bk{seed}", vs, [(k, k + 1, k + n + 2, k + n + 1) for k in range(n)], "glass", True); rod(f"bb{seed}", (x, 0, -.02), (x, 0, .03), r + .02, "glass", verts=36)
    for a in np.linspace(math.pi, 2 * math.pi, 14): rod(f"br{seed}{a:.2f}", (x + r * math.cos(a), r * math.sin(a), 1.0), (x + r * math.cos(a + .24), r * math.sin(a + .24), 1.0), .014, "ice", verts=6)
    for s in (-1, 1): rod(f"be{seed}{s}", (x + s * r, 0, 0), (x + s * r, 0, 1.0), .012, "ice", verts=6)
    if ice:
        nets(f"ic{seed}", lambda p: np.maximum(np.hypot(p[..., 0] - x, p[..., 1]) - r * .95, np.abs(p[..., 2] - .37) - .33 - .05 * vn(p / .10 + 3)), (x - r, -r, 0), (x + r, r, .82), "ice", .018); [flake(f"if{seed}{k}", T3(x + (-.14, .12, .0)[k], -r * .93, (.30, .52, .18)[k]) @ E(90, 0, 0), .13, k, "snow", .03) for k in range(3)]
    else: nets(f"wt{seed}", lambda p: np.maximum(np.hypot(p[..., 0] - x, p[..., 1]) - r * .95, np.abs(p[..., 2] - .37) - .34 - .022 * np.sin(p[..., 0] * 17 + i * .55) - .012 * np.sin(p[..., 1] * 23 - i * .8)), (x - r, -r, 0), (x + r, r, .80), "water", .018)
def s_therm():
    """온도계가 0도 → 영하 50도로. 왼쪽 물은 얼고, 오른쪽 진한 염화칼슘 물은 출렁인다(44장)"""
    ground(lambda X, Y: (fb(X * .8, Y * .8, 5) - .5) * .35 * np.clip((np.abs(Y) - .5), 0, 1) + (fb(X * 7, Y * 7, 6, 2) - .5) * .05 - .03, (-60, 60), (-4, 120), "snow", 240, 240, px_=2.2)
    for k, (x, y, h) in enumerate(((-3.4, 6, 3.2), (3.6, 7, 3.8), (5.5, 9, 4), (-5.5, 9, 4.2))): pine(x, y, 0, h, 500 + k, "grass", True)
    bx("tb", T3(0, .12, 1.02), (.20, .035, 1.02), "wood"); bx("tp", T3(0, .08, 1.02), (.155, .012, .95), "paper"); rod("tg", (0, .03, .20), (0, .03, 1.86), .036, "glass"); nets("ts", lambda p: rbox(p, T3(0, .12, 2.08), (.23, .08, .06), .05) - .03 * vn(p / .12), (-.35, -.05, 1.95), (.35, .3, 2.25), "snow", .02)
    for k in range(6): z = 1.70 - k * .25; bx(f"tk{k}", T3(.085, .062, z), (.040, .004, .008), "gun", 0); [bx(f"tl{k}{q}", T3(.070, .062, z - q * .05), (.018, .004, .004), "gun", 0) for q in range(1, 5) if k < 5]
    nets("bulb", lambda p: np.linalg.norm(p - np.array([0, .01, .20]), axis=-1) - .075, (-.1, -.1, .1), (.1, .1, .3), "red", .009)
    def b(f, i): u = ease((i - 4) / 26); z = 1.70 - 1.25 * u; rod("col", (0, -.012, .2), (0, -.012, z), .020, "red"); beaker(-.60, True, i, 1); beaker(.60, False, i, 2); return dict(a=dict(z=V((0, 0, z)), l=V((-.62, 0, 0)), r=V((.62, 0, 0)), z0=V((.12, 0, 1.70)), z5=V((.12, 0, .45)), hz=V((0, 90000, 1.0))))
    return loop(44, b, ((.35, -4.3, 1.0), (0, 0, 1.10), 41))
def s_pre():
    """왼쪽은 안 뿌린 길(눈이 두껍게 쌓임), 오른쪽은 미리 뿌린 길(젖은 바닥)(44장)"""
    yard(bank=False); clear([o for o in bpy.data.objects if o.name == "gnd"]); sd = lambda x, w: np.clip((x + w) / .18, 0, 1)
    ground(lambda X, Y: gs(X, Y) * .3 - .055 - .06 * (np.abs(Y - .1) > 1.4), (-24, 24), (-6, 40), "asph", 200, 160, "gnd2"); rn = random.Random(8); gr = [(rn.uniform(.15, 3.2), rn.uniform(-1.3, 1.2), k) for k in range(70)]
    shovel(T3(-1.35, -.55, .10) @ E(0, 58, 0) @ E(0, 0, 90)); bx('rl', T3(-.22, -.95, .22), (.035, .012, .34), 'cream', .004); [bx(f'rt{k}', T3(-.235 + .004 * (k % 2), -.965, -.06 + k * .05), (.018 if k % 2 else .010, .003, .004), 'red', 0) for k in range(12)]
    def b(f, i):
        h = .012 + .20 * (i / 43); ground(lambda X, Y: gs(X, Y) - .075 + (np.where(np.abs(Y - .1) < 1.25, np.where(X < 0, h + .05 * (fb(X * 3, Y * 3, 9) - .5) * (h * 6), -.17), .10) * 1.0), (-24, 24), (-6, 40), "snow", 260, 200, "sn")
        ground(lambda X, Y: gs(X, Y) * .3 - .060 + .11 * (fb(X * 1.5, Y * 2.6, 12) - .52), (.15, 7), (-1.2, 1.35), "water", 90, 60, "wet"); [bx(f"g{k}", T3(x, y, -.035) @ E(k * 40, 0, k * 70), (.016, .014, .013), "salt", 0) for x, y, k in gr if k % 5 > i / 12]
        return dict(a=dict(l=V((-1.0, -.6, h)), r=V((1.0, -.6, 0)), hz=V((0, 90000, 1.55))))
    return loop(44, b, ((1.7, -4.3, 1.55), (.05, .3, .62), 41))
def s_rust():
    """다리 난간과 차 바퀴 둘레에 녹이 번진다(44장)"""
    ground(lambda X, Y: gs(X * .8, Y + 2.2) - .05, (-60, 60), (-4, 120), "snow", 240, 200, px_=2.2); [pine(x, y, 0, h, 600 + k, "grass", True) for k, (x, y, h) in enumerate(((-4, 9, 4), (4.6, 10, 4.6), (7, 12, 5), (-7.5, 13, 5)))]
    parts = []
    def pipe(n, a, b, r): parts.append((n, V(a), V(b), r))
    for z in (.42, .80, 1.18): pipe(f"r{z}", (-3.2, .75, z), (3.2, .75, z), .048 if z < 1 else .065)
    for x in (-2.0, -.7, .6, 1.9): pipe(f"p{x}", (x, .75, -.1), (x, .75, 1.18), .058)
    for k in range(4): x = (-2.0, -.7, .6, 1.9)[k]; [bx(f"bo{k}{z}", T3(x, .675, z), (.030, .02, .030), "steel") for z in (.42, .80)]; bx(f"bp{k}", T3(x, .75, .03), (.16, .14, .03), "steel")
    nets("tire", lambda p: np.maximum(np.hypot(np.hypot(p[..., 0] - .55, p[..., 2] - .43) - .34, p[..., 1] + .55) - .125 + .014 * (np.sin(np.arctan2(p[..., 2] - .43, p[..., 0] - .55) * 34) > .2) * (np.hypot(p[..., 0] - .55, p[..., 2] - .43) > .40), -9.), (.02, -.75, -.06), (1.08, -.35, .95), "gun", .011)
    def b(f, i):
        th = .92 - .66 * ease(i / 36)
        def paint(o, sd=0):
            me = o.data; me.materials.append(m("rust")); c = np.array([tuple(p.center) for p in me.polygons]); n = vn(c / .16 + sd) * .6 + vn(c / .05 + sd) * .4 - .10 * np.clip(c[:, 2] - .3, 0, 1); me.polygons.foreach_set("material_index", (n > th).astype(int)); me.update()
        for n, a, b_, r in parts: paint(nets("q" + n, lambda p: cone(p, a, b_, r, r) + .010 * np.clip(vn(p / .05) - .5, 0, 1), [min(a[k], b_[k]) - r * 1.2 for k in range(3)], [max(a[k], b_[k]) + r * 1.2 for k in range(3)], "steel", .017), a.x)
        paint(nets("rim", lambda p: np.minimum(np.maximum(np.hypot(p[..., 0] - .55, p[..., 2] - .43) - .245 + .05 * (np.sin(np.arctan2(p[..., 2] - .43, p[..., 0] - .55) * 5) > .55) * (np.hypot(p[..., 0] - .55, p[..., 2] - .43) > .11), np.abs(p[..., 1] + .63) - .035), np.maximum(np.hypot(p[..., 0] - .55, p[..., 2] - .43) - .07, np.abs(p[..., 1] + .67) - .05)), (.25, -.78, .13), (.85, -.55, .73), "steel", .010), 3)
        paint(nets("fend", lambda p: np.maximum(np.maximum(np.abs(np.hypot(p[..., 0] - .55, p[..., 2] - .43) - .80) - .28, .48 - np.hypot(p[..., 0] - .55, p[..., 2] - .43)), np.maximum(np.abs(p[..., 1] + .55) - .03 - .12 * np.sqrt(np.clip(1 - ((np.hypot(p[..., 0] - .55, p[..., 2] - .43) - .80) / .30) ** 2, 0, 1)), .18 - p[..., 2])), (-.6, -.75, .12), (1.72, -.36, 1.6), "uni", .018), 7)
        return dict(cam=((.55 - .3 * f, -3.7, 1.05), (.36, 0, .70), 40), a=dict(rail=V((-.9, .7, .80)), rim=V((.55, -.7, .43)), hz=V((0, 90000, 1.05))))
    return loop(44, b, ((.55, -3.7, 1.05), (.36, 0, .70), 40))
def shovel(M, nm="sv"):
    """넉가래: 넓은 판 + 나무 자루. 원점 = 판 아래 가운데, +X = 미는 쪽"""
    n = 12; vs, fs = [], []
    for k in range(n + 1): a = -.2 + 1.35 * k / n; x, z = -.02 - .16 * (1 - math.cos(a)), .02 + .30 * k / n; vs += [M @ V((x, y, z)) for y in (-.40, .40)] + [M @ V((x - .015, y, z)) for y in (-.40, .40)]
    for k in range(n): i = 4 * k; fs += [(i, i + 1, i + 5, i + 4), (i + 2, i + 6, i + 7, i + 3), (i, i + 4, i + 6, i + 2), (i + 1, i + 3, i + 7, i + 5)]
    mesh(nm, vs, fs, "steel"); rod(nm + "h", M @ V((-.10, 0, .16)), M @ V((-1.28, 0, 1.02)), .019, "wood"); rod(nm + "g", M @ V((-1.28, -.10, 1.02)), M @ V((-1.28, .10, 1.02)), .019, "wood")
def s_push():
    yard(bank=False); CYC, ST = 12, .30; STEP = 2 * ST * .482 / .6 / CYC; W3 = [(0, 0, 0, WINTER, ("belt", "scarf")), (-1.75, .78, 4, {**WINTER, "hat": "cap"}, ("belt",)), (-3.4, .05, 8, WINTER, ("belt", "scarf"))]
    def b(f, i):
        for j, (dx, y, ph, w, g) in enumerate(W3):
            fr = (i + ph) % CYC; x = i * STEP + dx - 1.0
            def mk(): k = walk(fr / CYC, ST, .10, 12, 0, 0, .35, False); k.update(reach(k, None, V((.55, .03, .57)), V((.33, -.03, .73)))); k.update(el=(-.4, 1, -.5), er=(-.8, -1, -.3), gl=(.9, -.3, -.5), gr=(.9, .3, -.5), pl=(0, 0, 1), pr=(0, 0, 1), grip=.9); return person(f"p{j}", k, w, g, res=.0105 if j == 0 else .012, puff=.10)
            cached((j, fr), T3(x, y, .02), mk); shovel(T3(x + 1.25, y, .0) @ Matrix.Scale(.76, 4), f"sv{j}"); s_ = 1 + .10 * math.sin(i * .8 + j)
            nets(f"pile{j}", lambda p, x=x, y=y, s_=s_: np.linalg.norm((p - np.array([x + 1.42, y, .06])) / np.array([.30 * s_, .46, .24 * s_]), axis=-1) * .24 - .24 * (.70 + .55 * vn((p - np.array([i * STEP * .6, 0, i * .02])) / .11 + j)), (x + 1.0, y - .7, -.1), (x + 2.0, y + .7, .45), "snow", .020)
        x = i * STEP; return dict(cam=((x + 2.35, -4.5, 1.15), (x - .40, .1, 1.05), 40), a=dict(blade=V((x + .3, 0, .1)), lamp=V((2.08, 3.0, 3.36)), hz=V((x, 90000, 1.15))))
    return loop(64, b, ((2.35, -4.5, 1.15), (-.40, .1, 1.05), 40))
SHOTS = dict(cast=s_cast, flake=s_flake, lat=s_lat, grain=s_grain, therm=s_therm, pre=s_pre, rust=s_rust, push=s_push)
if __name__ == "__main__": main(SHOTS)
