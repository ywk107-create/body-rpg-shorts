"""MD142 뽀글이 3D(상표 없는 가상의 봉지·개략 설비·원리 설명용 단면): 그릇에 떨어지는 면, 생활관 책상과 봉지, 찜통 컨베이어, 기름 튀김, 면 속 단면(구멍·물), 변형되는 봉지, 냄비.
샷: a(면 덩어리가 물에 풍덩 46) b(생활관 책상에 봉지 46) c(찜통 컨베이어 48) d(기름에 담김 24) e(면 속: 물이 빠져 구멍 30) f(면 속: 물이 스며 통통 54) g(주전자가 다가오다 멈춤 38) h(봉지가 휘고 넘어져 물이 번짐 54) i(냄비에 풍덩 50) j(한 젓가락 → 냄비 속으로 58)
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_ramen.py 샷,샷 out/MD142/px3 [장번호]"""
from assets_px_people import *
import assets_px_room as RM, assets_px_land as LD
from px_tank_mat import TM
S.M.update({k: c for k, (c, _) in TM.items()})
SUNR = V((.55, -.62, .62)).normalized(); I4 = Matrix.Identity(4); sin, cos, pi = np.sin, np.cos, math.pi
class Grp:
    def __enter__(s): s.b = set(bpy.data.objects); return s
    def __exit__(s, *e):
        bpy.context.view_layer.update(); s.o = [(o, o.matrix_world.copy()) for o in bpy.data.objects if o not in s.b]
        for o, _ in s.o: o["keep_"] = 1
    def set(s, M):
        for o, w in s.o: o.matrix_world = M @ w
    def show(s, on=True):
        for o, _ in s.o: o.hide_render = not on

# ---------------- 부품 ----------------
def tube(name, P, r, c, k=6):
    """점들을 잇는 둥근 관(면 가닥·손잡이). r은 숫자나 점마다의 배열"""
    P = np.asarray(P, float); n = len(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; up = np.where(np.abs(T[:, 2:3]) > .85, [[1., 0, 0]], [[0, 0, 1.]]); U = np.cross(T, up); U /= np.linalg.norm(U, axis=1)[:, None] + 1e-9; W = np.cross(T, U); a = np.arange(k) * 2 * pi / k; r = np.broadcast_to(np.asarray(r, float), (n,))
    vs = (P[:, None] + (U[:, None] * cos(a)[None, :, None] + W[:, None] * sin(a)[None, :, None]) * r[:, None, None]).reshape(-1, 3); fs = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k)] + [tuple(range(k))[::-1], tuple(range((n - 1) * k, n * k))]
    return mesh(name, vs.tolist(), fs, c, True)
def lathe(name, M, prof, c, n=44):
    vs = [M @ V((r * math.cos(2 * pi * j / n), r * math.sin(2 * pi * j / n), z)) for r, z in prof for j in range(n)]; return mesh(name, vs, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(prof) - 1) for j in range(n)], c, True)
def pond(name, x, y, R_, h, c, nr=16, na=56):
    """둥근 물낯: h(dx,dy)=높이"""
    vs = [(x, y, float(h(0., 0.)))]; fs = []
    for i in range(1, nr + 1):
        for j in range(na): r = R_ * i / nr; a = 2 * pi * j / na; dx, dy = r * math.cos(a), r * math.sin(a); vs.append((x + dx, y + dy, float(h(dx, dy))))
    fs += [(0, 1 + j, 1 + (j + 1) % na) for j in range(na)]; fs += [(1 + i * na + j, 1 + (i + 1) * na + j, 1 + (i + 1) * na + (j + 1) % na, 1 + i * na + (j + 1) % na) for i in range(nr - 1) for j in range(na)]; return mesh(name, vs, fs, c, True)
def ball(name, p, r, c, n=10, m_=6):
    vs = [(p[0] + r * math.sin(pi * i / m_) * math.cos(2 * pi * j / n), p[1] + r * math.sin(pi * i / m_) * math.sin(2 * pi * j / n), p[2] + r * math.cos(pi * i / m_)) for i in range(m_ + 1) for j in range(n)]; return mesh(name, vs, [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(m_) for j in range(n)], c, True)

ROWS, LAY = 11, 3
def strand(k, l, n=46, w=.30, h=.105):
    """네모난 면 덩어리의 가닥(가운데 원점). 구불구불한 줄이 겹겹이"""
    s = np.linspace(-1, 1, n); x0 = (k - (ROWS - 1) / 2) / ((ROWS - 1) / 2) * (w / 2 - .012); rn = np.random.default_rng(k * 7 + l); ph = rn.uniform(0, 6.3); e = 1 - .10 * abs(x0 / (w / 2)) ** 4
    return np.stack([x0 + .0145 * sin(s * 25 + ph), s * (w / 2) * e + .005 * sin(s * 50 + ph), (l - 1) * h * .38 + .011 * sin(s * 25 + ph + 1.6) + .004 * rn.normal()], -1)
def loose(k, l, R_, wl, t, n=46):
    """물에 풀린 가닥: 그릇 안에서 느슨하게 감긴 고리"""
    rn = np.random.default_rng(k * 13 + l * 5 + 2); s = np.linspace(0, 1, n); r0 = R_ * math.sqrt(rn.uniform(.03, .72)); a0 = rn.uniform(0, 6.3); cx, cy = R_ * .30 * rn.normal(size=2).clip(-1, 1); a = a0 + s * rn.uniform(3.2, 5.4) * rn.choice((-1, 1)); r = r0 * (1 + .22 * sin(s * 9 + a0)) ; x, y = cx + r * cos(a), cy + r * sin(a); q = np.hypot(x, y); f = np.minimum(1, (R_ * .92) / np.maximum(q, 1e-6)); x, y = x * f, y * f
    x += .010 * sin(s * 34 + a0); y += .010 * cos(s * 31 + a0); return np.stack([x, y, wl + (l - 1) * .013 + .012 + .017 * sin(s * 8 + a0 + t * 1.5)], -1)
def noodles(nm, M, u, R_, wl, t, dry="hay", wet="winl", r=.0088):
    """u=0 딱딱한 덩어리 → 1 풀린 면. M=덩어리 자리, 풀린 면은 (M의 x,y)를 가운데로"""
    c = M.translation; A_ = np.array(M)
    for k in range(ROWS):
        for l in range(LAY):
            v = ease(u * 1.7 - .7 * (((k * 5 + l * 3) % 11) / 11)); a = strand(k, l) @ A_[:3, :3].T + A_[:3, 3]; b = loose(k, l, R_, wl, t) + np.array([c.x, c.y, 0]); tube(f"{nm}{k}_{l}", a * (1 - v) + b * v, r * (1 + .30 * v), wet if v > .45 else dry)
BR = .315
def bowl(x, y, z, k=1.0, c="xwh", c2="xbl"):
    M = T3(x, y, z) @ Matrix.Scale(k, 4); lathe("bw", M, [(.02, .03), (.15, .035), (.25, .10), (.30, .19), (BR, .262), (BR + .016, .268), (BR + .018, .255), (.312, .18), (.255, .075), (.165, .02), (.16, 0), (.02, 0)], c); lathe("bws", M, [(BR + .0175, .252), (BR + .0165, .222), (BR + .0095, .222), (BR + .010, .252)], c2); lathe("bws2", M, [(.303, .148), (.297, .138), (.292, .139), (.299, .149)], c2)
def pot(x, y, z, k=1.0):
    """노란 양은냄비: 테두리·고리 홈·양쪽 손잡이"""
    M = T3(x, y, z) @ Matrix.Scale(k, 4); lathe("pt", M, [(.01, .015), (.24, .02), (.285, .05), (.30, .22), (.325, .228), (.325, .24), (.305, .238), (.292, .225), (.292, .10)][::1], "brass"); lathe("pt2", M, [(.29, .06), (.297, .066), (.299, .074), (.292, .08)], "brass"); lathe("pt3", M, [(.297, .17), (.304, .176), (.305, .184), (.299, .19)], "brass")
    for s in (-1, 1): tube(f"ph{s}", [M @ V((s * .30, -.075, .185)), M @ V((s * .37, -.07, .20)), M @ V((s * .405, -.035, .205)), M @ V((s * .41, 0, .205)), M @ V((s * .405, .035, .205)), M @ V((s * .37, .07, .20)), M @ V((s * .30, .075, .185))], .013 * k, "gun", 8); [rod(f"pr{s}{q}", M @ V((s * .292, q, .185)), M @ V((s * .310, q, .187)), .015 * k, "steel", None, 10) for q in (-.075, .075)]
DZ = .74; DY = -1.05
def desk(w=.86, props=True):
    for i in range(5): bx(f"dk{i}", T3(0, DY + (i - 2) * .152, DZ - .02), (w, .0745, .02), "wood", .004)
    bx("dkf", T3(0, DY - .385, DZ - .075), (w - .05, .012, .035), "wood"); [bx(f"dp{i}", T3(0, DY - .37, DZ - .19 - i * .148), (w - .09, .010, .0715), "khaki", .004) for i in range(4)]; [rod(f"dl{x}{y}", (x * (w - .07), DY + y * .32, 0), (x * (w - .07), DY + y * .32, DZ - .04), .030, "steel", None, 10) for x in (-1, 1) for y in (-1, 1)]
    if props:
        M = T3(-.60, DY - .10, DZ); lathe("mg", M, [(.02, .01), (.055, .01), (.058, .14), (.064, .142), (.064, .0), (.02, 0)], "blue", 24); tube("mgh", [M @ V((-.06, 0, .115)), M @ V((-.10, 0, .11)), M @ V((-.105, 0, .07)), M @ V((-.06, 0, .035))], .009, "blue")
        for k in (0, 1): rod(f"cs{k}", (.43 + .035 * k, DY - .36, DZ + .010), (.63 + .02 * k, DY + .16, DZ + .012), .0095, "rust", .0065, 8)
def room(wins=(-1.55, 1.35), beds=True):
    RM.shell(wins)
    if beds: [RM.bed(x, 1.35, i, True, ("blanket", "uni")[i % 2]) for i, x in enumerate((-2.6, -.75, 1.1, 2.9))]
    bx("gr", T3(0, 14, -.3), (22, 11, .05), "uni", 0); [LD.pine(x, y, -.3, h, 30 + i, "canopy2") for i, (x, y, h) in enumerate(((-3.6, 8, 4.4), (-1.9, 9.5, 5.2), (2.3, 8.6, 4.2), (3.6, 11, 5.4)))]
    RM.locker(-2.55, .35, 0, 60); RM.locker(2.65, .30, 1, -60)
def seat(M=None, **k):
    d = dict(pel=(0, 0, .74), hip=(2, 0, 0), chest=(4, 0, 0), fl=(.36, .13, .10), fr=(.36, -.13, .10), kl=(1, .15, 1), kr=(1, -.15, 1), hl=(.30, .30, .86), hr=(.30, -.30, .86), el=(-.4, 1, -.5), er=(-.4, -1, -.5)); d.update(k); return pose(**d)
MP = T3(0, -.34, .20) @ E(0, 0, -90)
def man(ps, size=.88, hat="hair", top="uni", M=None): return person("s", ps, dict(hat=hat, top=top, bot="uni", size=size, anchor="feet"), (), M=M or MP)
HZR = V((0, 90000, .4))

# ---------------- 봉지(상표 없는 민무늬 + 물결무늬) ----------------
def warp(q, u, tip):
    """열에 휜 봉지: 위로 갈수록 옆으로 휘고 배가 불러 처진다. q=봉지 좌표, 돌려주는 값=처음 모양 좌표"""
    x, y, z = q[..., 0], q[..., 1], q[..., 2]; z1 = z / (1 - .30 * u); x1 = x - (.62 * u * np.clip(z1, 0, .5) ** 1.55); k = 1 + .30 * u * np.exp(-((z1 - .08) / .10) ** 2); return np.stack([x1 / k, y / k + .02 * u * sin(z1 * 26), z1], -1)
def bag(M, u=0.0, res=.0068, seed=0.0, nd=True, k=1.0, c="teal"):
    """선 봉지. M=바닥 가운데(정면 = -Y). u=0 멀쩡 → 1 휘고 찌그러짐"""
    H_ = .375; w = lambda z: .150 + .012 * sin(z * 9); d = lambda z: .082 * np.sqrt(np.clip(1 - .55 * z / H_, .1, 1)) * (1 - .25 * np.exp(-(z / .03) ** 2)); c0 = np.array(tuple(M.translation)); r = .34
    def L_(p): return warp(loc(p, M), u, 0)
    def body(q, g): x, y, z = q[..., 0], q[..., 1], q[..., 2]; W_, D_ = w(z) - g, d(z) - g; cr = (.0075 + .010 * u) * (np.abs(vn(np.stack([x / .05, y / .09, z / .034], -1) + seed + 3) - .5) * 2) + .0035 * vn(np.stack([x / .018, y / .03, z / .018], -1) + seed); return ((np.abs(x) / W_) ** 3.2 + (np.abs(y) / D_) ** 2.2) ** (1 / 2.6) * D_ - D_ + cr
    top = lambda q: q[..., 2] - (H_ - .010 * np.abs(((q[..., 0] / .018) % 2) - 1)); fo = lambda p: (lambda q: np.maximum(np.maximum(np.maximum(body(q, 0), -body(q, .009)), top(q)), -q[..., 2]))(L_(p)); fi = lambda p: (lambda q: np.maximum(np.maximum(np.maximum(body(q, .007), -body(q, .016)), top(q) + .004), -q[..., 2] + .004))(L_(p))
    lo, hi = c0 - np.array((r, .17, .02)), c0 + np.array((r + .10 * u, .17, .42)); nets("bgi", fi, lo, hi, "sec", res); nets("bg", fo, lo, hi, c, res)
    P_ = lambda x, z, off=.004: (lambda y0: (x, y0, z))(-(d(z) * max(.02, 1 - (abs(x) / w(z)) ** 3.2) ** (1 / 2.2)) - off)
    def fwd(p):                                                                             # 처음 모양 → 휜 모양
        x, y, z1 = p; kk = 1 + .30 * u * math.exp(-((z1 - .08) / .10) ** 2); return M @ V((x * kk + .62 * u * max(0, z1) ** 1.55, (y - .02 * u * math.sin(z1 * 26)) * kk, z1 * (1 - .30 * u)))
    for j in range(4): tube(f"bw{j}", [fwd(P_(x, .125 + j * .034 + .011 * math.sin(x * 62 + j * 1.2), -.002)) for x in np.linspace(-.098, .098, 30)], .0075, "winl")
    for j, z_ in enumerate((.055, .068, .285, .298, .311)): tube(f"bs{j}", [fwd(P_(x, z_, -.003)) for x in np.linspace(-.128, .128, 18)], .0032, "cream", 5)
    if nd:
        for k_ in range(9):
            for l in (0, 1, 2): P = strand(k_ + 1, l, 34, .25, .10); tube(f"bn{k_}{l}", [fwd((y, z * .72, H_ - .055 + x + .02 * math.sin(y * 20))) for x, y, z in P if H_ - .055 + x > .20], .0085, "hay")
    return dict(mouth=fwd((0, 0, H_)), body=fwd((-.05, -.08, .20)), foot=fwd((.0, 0, .02)), side=fwd((.13, -.03, .24)))
def kettle(M):
    """양은 주전자"""
    M = M @ T3(0, 0, .335 * .14) @ Matrix.Scale(.86, 4); lathe("kt", M, [(.01, 0), (.125, .005), (.150, .05), (.148, .11), (.115, .165), (.075, .185), (.075, .195), (.01, .195)], "steel", 36); lathe("ktl", M, [(.080, .188), (.082, .200), (.045, .222), (.01, .226)], "steel", 30); ball("ktk", M @ V((0, 0, .240)), .017, "gun"); tube("kts", [M @ V(q) for q in ((.115, 0, .055), (.185, 0, .085), (.225, 0, .145), (.262, 0, .185))], [.036, .029, .021, .017], "steel", 12); tube("kth", [M @ V((-.125 * math.cos(a), 0, .15 + .185 * math.sin(a))) for a in np.linspace(.05, pi - .05, 16)], .013, "gun", 8)
    return M @ V((0, 0, .335)), M @ V((.268, 0, .19))
def puddle(name, x, y, z, R_, u, seed=1, c="water", sq=.55, hh=.016):
    """책상에 번지는 물: 들쭉날쭉한 가장자리"""
    if u <= .01: return
    rn = np.random.default_rng(seed); ph = rn.uniform(0, 6.3, 4); na = 60; vs = [(x, y, z + hh)]; e = lambda a: 1 + .16 * math.sin(3 * a + ph[0]) + .10 * math.sin(5 * a + ph[1]) + .06 * math.sin(9 * a + ph[2])
    for i, (q, h) in enumerate(((.4, hh), (.75, hh * .92), (.93, hh * .75), (1.0, .001))):
        for j in range(na): a = 2 * pi * j / na; r = R_ * u * q * e(a); vs.append((x + r * math.cos(a), y + r * math.sin(a) * sq, z + h + .003 * math.sin(7 * a + i * 2 + u * 9) * (i < 3)))
    mesh(name, vs, [(0, 1 + j, 1 + (j + 1) % na) for j in range(na)] + [(1 + i * na + j, 1 + (i + 1) * na + j, 1 + (i + 1) * na + (j + 1) % na, 1 + i * na + (j + 1) % na) for i in range(3) for j in range(na)], c, True)

# ---------------- 물 튀김 ----------------
def splash(x, y, z, tau, k=1.0, c="water", seed=3, n=44, T_=1.05, R0=.16, R1=.31, H_=.28):
    """왕관 모양 물기둥 + 물방울. tau=부딪힌 뒤 흐른 초(느린 재생)"""
    if tau <= 0: return
    s = tau / T_; rn = np.random.default_rng(seed)
    if s < 1:
        na = 72; ph = rn.uniform(0, 6.3, 3); rr = (R0 + (R1 - R0) * math.sqrt(s)) * k; hh = H_ * k * 4 * s * (1 - s) * (.55 + .45 * min(1, s * 3)); vs = []
        for i, q in enumerate((0, .35, .7, 1.0)):
            for j in range(na): a = 2 * pi * j / na; pk = .55 + .45 * abs(math.sin(4.5 * a + ph[0])) ** 1.6 + .12 * math.sin(13 * a + ph[1]); r = rr * (.92 + .20 * q * q); vs.append((x + r * math.cos(a), y + r * math.sin(a), z + hh * q * (1 + (pk - 1) * q)))
        o = mesh("cr", vs, [(i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j) for i in range(3) for j in range(na)], c, True)
    for j in range(n):
        a = rn.uniform(0, 2 * pi); v = rn.uniform(.18, .62) * k; vz = rn.uniform(.75, 1.75) * k; r = rn.uniform(.007, .022) * k; q = tau; px_, py, pz = x + (R0 * k * .8 + v * q) * math.cos(a), y + (R0 * k * .8 + v * q) * math.sin(a), z + vz * q - 1.55 * q * q * k
        if pz > z - .02 or (q < 1.4 and pz > DZ and math.hypot(px_ - x, py - y) > .34 * k): ball(f"dr{j}", (px_, py, pz), r, c, 8, 5)

# ---------------- 샷 ----------------
CA = ((.10, -2.78, 1.98), (.01, -1.05, 1.10), 47)
def ripple(tau, amp=.016, wl=.92):
    def h(dx, dy): r = math.hypot(dx, dy); return wl + (amp * math.exp(-1.1 * tau) * math.sin(r * 46 - tau * 13) if tau > 0 else 0) + .0035 * math.sin(dx * 26 + tau * 4) * math.cos(dy * 22 + tau * 3)
    return h
def s_a(n=46):
    """면 덩어리가 뜨거운 물에 풍덩 → 왕관 물기둥 → 스르르 풀린다. 0번 장부터 공중"""
    room(); desk(); bowl(0, DY, DZ); wl = DZ + .185
    def b(p, i):
        tau = (i - 3) / 12; u = ease((tau - .75) / 2.2)
        if tau < 0: z = wl + .34 * (-tau / .25) + .03; M = T3(0, DY, z) @ E(14 + 8 * tau, -9, 24 + 40 * tau)
        else: z = wl + .035 - .085 * math.exp(-3.0 * tau) * math.cos(7 * tau) ; M = T3(0, DY, z) @ E(9 * math.exp(-2 * tau) * math.cos(6 * tau), -6 * math.exp(-2 * tau), 24 + 5 * min(1, tau))
        noodles("n", M, u, .285, wl, i / 12); pond("wa", 0, DY, .292, ripple(tau, .024, wl), "water"); splash(0, DY, wl - .01, tau); puddle("pd", -.33, DY - .27, DZ, .16, ease((tau - .7) / .6), 4); puddle("pd2", .37, DY - .20, DZ, .11, ease((tau - .8) / .6), 7)
        return dict(a=dict(n=M.translation + V((0, 0, .06)), wl=V((0, DY, wl)), rim=V((.31, DY, DZ + .26))))
    return loop(n, b, CA, a=dict(hz=HZR), sun=SUNR, amb=.22)
CB = ((.05, -3.45, 1.62), (.03, -.8, 1.20), 46)
def s_b(n=46):
    """생활관 책상에 봉지가 툭 서고, 병사가 몸을 기울여 들여다본다(손은 책상 끝, 봉지에 닿지 않음)"""
    room(); desk()
    with Grp() as g: bag(I4, 0)
    def b(p, i):
        t = i / 12; f = max(0, 1 - t / .25); sq = 1 - .10 * math.sin(pi * max(0, min(1, (t - .25) / .25))); g.set(T3(.0, DY - .06, DZ + .30 * f * f) @ E(0, 5 * math.exp(-5 * max(0, t - .25)) * math.sin(22 * max(0, t - .25)), 0) @ Matrix.Diagonal((2 - sq, 1, sq, 1)))
        u = ease((t - .7) / .7) ; w = math.sin(t * 3.4); up = ease((t - 2.2) / .4) * (1 - ease((t - 3.5) / .4)); q = man(seat(chest=(4 + 9 * u, 3 * w * u, 0), head=(-2 + 5 * u, 6 * w * u, 8 * math.sin(t * 1.9) * u), hl=(.30 + .02 * w, .42 + .06 * up, .92 + .34 * up), hr=(.30, -.42 - .06 * up, .92 + .34 * up)))
        return dict(a=dict(bag=V((-.10, DY - .13, DZ + .22)), mouth=V((0, DY - .06, DZ + .39)), head=q["head"]))
    return loop(n, b, CB, a=dict(hz=HZR), sun=SUNR, amb=.22)

def plant(y=1.5):
    """공장 안: 타일 벽·배관·창·바닥"""
    bx("wl", T3(0, y + .08, 1.6), (4.2, .08, 1.7), "intr", 0); bx("fl", T3(0, -1.2, -.04), (4.5, 3.2, .04), "wallm", 0)
    for i in range(15): bx(f"tv{i}", T3(-4.2 + i * .6, y - .003, 1.6), (.007, .006, 1.7), "wallm", 0)
    for z in (.4, .9, 1.4, 1.9, 2.4): bx(f"th{z}", T3(0, y - .003, z), (4.2, .006, .007), "wallm", 0)
    for z, r, c in ((2.42, .085, "steel"), (2.18, .055, "xor"), (2.66, .045, "blue")): rod(f"pp{z}", (-4, y - .22, z), (4, y - .22, z), r, c, None, 14); [rod(f"pf{z}{x}", (x, y - .22, z), (x + .06, y - .22, z), r * 1.35, "steel", None, 14) for x in (-1.5, -.2, .75, 1.7)]
    for x in (-1.15, 1.2): rod(f"pv{x}", (x, y - .22, 2.42), (x, y - .22, .0), .055, "steel", None, 14); rod(f"vw{x}", (x, y - .30, 1.55), (x, y - .33, 1.55), .13, "red", None, 18); rod(f"vs{x}", (x, y - .22, 1.55), (x, y - .33, 1.55), .02, "gun")
CC = ((.30, -4.3, 1.75), (.04, 0, 1.17), 49)
def s_c(n=48):
    """찜통 컨베이어: 하얀 생면이 김 속을 지나 노랗게 익어 틀에 담긴다"""
    plant(); bx("bf", T3(0, 0, .70), (3.4, .36, .055), "steel", .01); bx("bt", T3(0, 0, .765), (3.4, .30, .012), "rub", 0); bx("bs", T3(0, -.365, .70), (3.4, .012, .035), "xor", 0)
    for x in np.arange(-3, 3.2, .62): rod(f"lg{x:.1f}", (x, -.30, 0), (x, -.30, .66), .035, "steel", None, 10); rod(f"rl{x:.1f}", (x + .3, -.40, .70), (x + .3, -.375, .70), .036, "gun", None, 14)
    X0, X1 = -.62, .34                                                                      # 찜통: 앞이 트인 터널
    bx("tr", T3((X0 + X1) / 2, 0, 1.46), ((X1 - X0) / 2, .46, .05), "xwh", .02); bx("tk", T3((X0 + X1) / 2, .42, 1.1), ((X1 - X0) / 2, .03, .34), "steel", .01); bx("tf", T3((X0 + X1) / 2, -.43, 1.345), ((X1 - X0) / 2, .03, .085), "xwh", .012)
    for x in (X0, X1): bx(f"tp{x}", T3(x, -.43, 1.08), (.045, .035, .34), "xwh", .01); [rod(f"tb{x}{z}", (x, -.47, z), (x, -.485, z), .018, "gun", None, 8) for z in (.82, 1.10, 1.36)]
    rod("ch", (-.14, .0, 1.5), (-.14, 0, 2.02), .13, "steel", None, 18); rod("ch2", (-.14, 0, 2.0), (-.14, 0, 2.06), .18, "steel", None, 18); rod("gg", (.16, -.47, 1.345), (.16, -.50, 1.345), .072, "cream", None, 22); rod("gg2", (.16, -.465, 1.345), (.16, -.485, 1.345), .086, "gun", None, 22)
    for x in np.arange(-.45, .3, .2): rod(f"nz{x:.2f}", (x, .1, 1.42), (x, .1, 1.33), .028, "copper", .012, 10)
    gs = []; sp = .50
    for j in range(9):
        with Grp() as a_: [tube(f"r{j}{k}{l}", strand(k, l, 34, .36, .09) + np.array([0, 0, .06]), .0105, "bone") for k in range(0, 11) for l in (1, 2)]
        with Grp() as b_: [tube(f"y{j}{k}{l}", strand(k, l, 34, .36, .11) + np.array([0, 0, .06]), .0115, "winl") for k in range(0, 11) for l in (1, 2)]
        with Grp() as c_: [bx(f"m{j}{s}{q}", T3(*((s * .205, 0, .06) if q else (0, s * .205, .06))), (.012, .215, .06) if q else (.215, .012, .06), "steel", .003) for s in (-1, 1) for q in (0, 1)]
        gs.append((a_, b_, c_))
    def b(p, i):
        t = i / 12; ps = {}
        for j, (a_, b_, c_) in enumerate(gs):
            x = -2.4 + (j * sp + t * .42) % (9 * sp); ck = x > -.10; M = T3(x, 0, .778 + (.012 * math.sin(t * 15 + j) if ck else 0)); a_.set(M); b_.set(M); c_.set(T3(x, 0, .778)); a_.show(not ck); b_.show(ck); c_.show(x > .42)
            if ck and .40 < x < .95: ps["out"] = V((x, -.1, .87))
            if -1.05 < x < -.55: ps["raw"] = V((x, -.1, .87))
        q = person("w", pose(chest=(6, 0, 0), head=(9, 3 * math.sin(t * 3), 12 * math.sin(t * 1.7)), hl=(.34, .16, 1.10 + .05 * math.sin(t * 4)), hr=(.34, -.14, 1.10), el=(-.4, 1, -.5), er=(-.4, -1, -.5)), dict(hat="beanie", hatc="xwh", top="xwh", bot="xwh", hand="blue"), (), M=T3(.72, .74, .10) @ E(0, 0, -96)); m_ = (q["hl"] + q["hr"]) / 2; bx("cb", Matrix.Translation(m_ + V((0, -.02, .10))) @ E(-25, 0, -18), (.13, .010, .17), "wood"); bx("cbp", Matrix.Translation(m_ + V((0, -.02, .10))) @ E(-25, 0, -18) @ T3(0, .014, -.01), (.11, .004, .145), "paper", 0)
        ps.setdefault("out", V((.6, -.1, .87))); ps.setdefault("raw", V((-.8, -.1, .87))); return dict(a={**ps, "head": q["head"], "st": V((-.14, -.1, 1.1)), "ch": V((-.14, 0, 2.08)), "ex": V((X1 + .05, -.2, 1.25))})
    return loop(n, b, CC, a={}, sun=V((.6, -.7, .75)).normalized(), amb=.25)
CD = ((.50, -2.30, 2.02), (.02, .02, 1.08), 50)
def s_d(n=24):
    """기름통에 면이 담긴 철망이 내려가고 거품이 끓는다"""
    plant(1.3)
    for s in (-1, 1): bx(f"vx{s}", T3(s * .52, 0, .66), (.03, .46, .30), "steel", .01); bx(f"vy{s}", T3(0, s * .44, .66), (.55, .03, .30), "steel", .01)
    bx("vb", T3(0, 0, .42), (.5, .42, .03), "steel"); [rod(f"vr{x}", (x, -.475, .90), (x, -.487, .90), .016, "gun", None, 8) for x in np.arange(-.45, .5, .15)]; bx("vst", T3(0, -.475, .70), (.53, .006, .035), "xor", 0)
    rn = np.random.default_rng(5); B = [(rn.uniform(-.27, .27), rn.uniform(-.27, .27), rn.uniform(.012, .034), rn.uniform(0, 1)) for _ in range(90)]
    def b(p, i):
        t = i / 12; z = .92 + .46 * (1 - ease((t - .05) / .55)); fr_ = z < 1.0; M = T3(0, 0, z) @ E(0, 0, 14); on = ease((t - .40) / .4); vs = []; N = 26; f = lambda x, y: .86 + (.004 + .014 * on) * math.sin(x * 34 + t * 11) * math.cos(y * 31 - t * 9)
        [tube(f"n{k}{l}", (strand(k, l, 40, .40, .12)) @ np.array(M)[:3, :3].T + np.array(M)[:3, 3], .0115 , "winl" if t < .9 else "hay") for k in range(ROWS) for l in range(3)]
        for s in (-1, 1): [tube(f"cg{s}{q}{r_}", [M @ V(v) for v in (((s * .225, -.225, q), (s * .225, .225, q)) if r_ else ((-.225, s * .225, q), (.225, s * .225, q)))], .008, "steel") for q in (-.08, 0, .085) for r_ in (0, 1)]; [rod(f"cv{s}{x}", M @ V((x, s * .225, -.08)), M @ V((x, s * .225, .085)), .006, "steel") for x in np.arange(-.225, .23, .075)]; [rod(f"cw{s}{x}", M @ V((s * .225, x, -.08)), M @ V((s * .225, x, .085)), .006, "steel") for x in np.arange(-.225, .23, .075)]
        [rod(f"hd{s}{r_}", M @ V((s * .225, r_ * .225, .08)), M @ V((s * .05, 0, .62)), .010, "steel") for s in (-1, 1) for r_ in (-1, 1)]; rod("hh", M @ V((0, 0, .60)), M @ V((0, 0, 1.4)), .028, "steel", None, 12)
        for a_ in range(N + 1):
            for c_ in range(N + 1): x, y = -.49 + .98 * a_ / N, -.41 + .82 * c_ / N; vs.append((x, y, f(x, y)))
        mesh("oil", vs, [(a_ * (N + 1) + c_, (a_ + 1) * (N + 1) + c_, (a_ + 1) * (N + 1) + c_ + 1, a_ * (N + 1) + c_ + 1) for a_ in range(N) for c_ in range(N)], "brass", True)
        if on > 0: [ball(f"b{j}", (x * 1.35, y * 1.25, .862 + .012 * math.sin(t * 12 + j)), r * on * (.35 + .65 * abs(math.sin(t * 5 + 6.28 * q))), "winl" if j % 3 else "cream", 9, 6) for j, (x, y, r, q) in enumerate(B)]
        splash(0, 0, .86, t - .42, .8, "brass", 9, 24, .7, .24, .36, .16); return dict(a=dict(n=M @ V((0, 0, .06)), oil=V((-.36, -.34, .87)), top=V((0, 0, .9))))
    return loop(n, b, CD, a={}, sun=V((.6, -.7, .75)).normalized(), amb=.25)

# ---------------- 면 속 단면 ----------------
_h = np.random.default_rng(11); HOL = []
while len(HOL) < 60:                                                                        # 구멍 자리: 앞 단면 가까이에 많이
    q = np.array([_h.uniform(-1.0, 1.9), _h.uniform(-.30, .50), _h.uniform(-.62, .62)]); r = _h.uniform(.07, .20)
    if math.hypot(q[1], q[2]) < .78 - r * .7 and all(np.linalg.norm(q - a) > (r + b) * 1.06 for a, b in HOL): HOL.append((q, r))
LNK = [(a, min(range(len(HOL)), key=lambda j: np.linalg.norm(HOL[j][0] - HOL[a][0]) + (9 if j == a else 0))) for a in range(len(HOL))]
def holes(p, g, link=1.0, sw=1.0):
    q = p / np.array([1.0, sw, sw]); f = np.full(p.shape[:-1], 9., np.float32)
    for (c, r), gi in zip(HOL, g):
        if gi > .02: f = np.minimum(f, np.linalg.norm(q - c, axis=-1) - r * gi)
    if link > .02:
        for a, b_ in LNK: f = np.minimum(f, cone(q, HOL[a][0], HOL[b_][0], .032 * link, .032 * link))
    return f
def cutnoodle(g, link, sw, bend=0.0, fill=None, crust="hay", core="bone", res=.034):
    """앞을 잘라낸 면 한 가닥. g=구멍마다 크기 0~1, sw=굵기 배율, fill=물이 들어온 깊이(0~1)"""
    lo, hi = (-2.2, -.98 * sw, -.98 * sw), (2.2, .98 * sw, .98 * sw); B = lambda p: p - np.stack([p[..., 0] * 0, p[..., 0] * 0, bend * (np.cos(p[..., 0] * 1.1) - .6)], -1)
    R2 = lambda q: np.sqrt((q[..., 1] / 1.0) ** 2 + (q[..., 2]) ** 2) - .80 * sw - .025 * vn(q / .16) ; cut = lambda q: np.minimum(-(q[..., 1] + .20 * sw + .03 * vn(q / .10)), (q[..., 0] + .78 - .30 * q[..., 2] + .10 * vn(q / .14)) * .8); end = lambda q: np.abs(q[..., 0]) - 2.18; pit = lambda q: (.40 - .17 * (sw - 1) / .3 - vn(q / .105)) * .10 * min(1.0, max(0.0, float(np.mean(g)))) * (1.25 - .55 * (sw - 1) / .3)
    def fc(p): q = B(p); return np.maximum(np.maximum(np.maximum(R2(q) + .075, cut(q)), end(q)), np.maximum(pit(q), -holes(q, g, link, sw)))
    def fs(p): q = B(p); return np.maximum(np.maximum(np.maximum(R2(q), -(R2(q) + .075)), cut(q) + .012), end(q))
    nets("core", fc, lo, hi, core, res); nets("crust", fs, lo, hi, crust, res)
    if fill is not None and fill > .01:
        def fw(p): q = B(p); dp = -(R2(q)); return np.maximum(np.maximum(np.maximum(np.minimum(holes(q, np.asarray(g) * 1.02, link, sw) - .004, -pit(q)), cut(q) + .035), np.maximum(end(q), R2(q) + .05)), dp - (fill * 1.05 - .05 + .10 * vn(q / .22)) * .85 * sw)
        nets("wat", fw, lo, hi, "water", res)
CE = ((.55, -4.3, .75), (.10, 0, .22), 36); TI = E(0, -17, 0); SUNC = V((.55, -.60, .75)).normalized()
def tilt(b):
    """면 가닥을 비스듬히: 만든 물체를 모두 기울인다"""
    def f(p, i):
        o0 = set(bpy.data.objects); q = b(p, i)
        for o in bpy.data.objects:
            if o not in o0: o.matrix_world = TI @ o.matrix_world
        q["a"] = {k: TI @ v for k, v in q["a"].items()}; return q
    return f
def back(sw=1.0):
    """뒤쪽 다른 면 가닥들"""
    for j, (y, z, a) in enumerate(((2.3, 1.9, .5), (2.6, -1.8, -.4), (3.4, .4, .9))): x = np.linspace(-3.6, 3.6, 40); tube(f"bk{j}", np.stack([x, 0 * x + y, z + a * x * .5 + .22 * sin(x * 2.3 + j)], -1), .52 * sw, "hay" if sw == 1 else "winl", 16)
def s_e(n=30):
    """튀기는 동안: 물방울이 빠져나가고 그 자리에 구멍이 남는다"""
    rn = np.random.default_rng(4); dl = rn.uniform(0, .55, len(HOL))
    def b(p, i):
        u = i / (n - 1); g = [ease((u * 1.25 - d) / .42) for d in dl]; back(); cutnoodle(g, ease((u - .35) / .5), 1.0, .05 * math.sin(i * .4))
        for j, ((c, r), d) in enumerate(zip(HOL, dl)):                                       # 물방울: 구멍에서 나와 위로
            w = (u * 1.25 - d) / .42
            if 0 < w < 1.9 and c[1] < .12: q = max(0, w - .55); ball(f"w{j}", (c[0] + .05 * math.sin(j + q * 6), -.30 - .30 * min(1, q * 2), c[2] + 1.7 * q * q), r * (.55 + .25 * min(1, w)), "water", 14, 9)
        for j in range(26): h = (rn2[j][1] + u * rn2[j][3]) % 1; ball(f"b{j}", (rn2[j][0], rn2[j][2], -1.9 + 4.3 * h), rn2[j][4] * (.6 + .5 * h), "winl", 10, 6)
        return dict(a=dict(hole=V(HOL[HB][0]) + V((0, -.3, 0)), top=V((0, -.2, .9)), crust=V((1.1, 0, .82))))
    return loop(n, tilt(b), CE, a={}, sun=SUNC, amb=.24)
rn2 = [(np.random.default_rng(90 + j).uniform(-1.9, 1.9), (j * .37) % 1, np.random.default_rng(40 + j).choice((-1.1, 1.3, 1.6)), 1 + j % 2, np.random.default_rng(70 + j).uniform(.04, .12)) for j in range(26)]
HB = max(range(len(HOL)), key=lambda j: HOL[j][1] - 1.2 * abs(HOL[j][0][0] + .45) * .1 - (HOL[j][0][1] > .0) * 1)
def s_f(n=54):
    """뜨거운 물이 구멍으로 스며들어 면이 통통해진다"""
    g = [1.0] * len(HOL)
    def b(p, i):
        u = i / (n - 1); f = ease((u - .06) / .60); s_ = ease((u - .48) / .30); w = max(0, u - .74) * (n / 12); sw = 1 + .30 * s_ + .05 * math.exp(-2.2 * w) * math.sin(w * 13) * (u > .74); back(sw); cutnoodle([1 - .55 * s_] * len(g), 1 - .6 * s_, sw, .05 * math.sin(i * .35), f, "hay" if u < .55 else "winl", "bone")
        for j in range(20):                                                                   # 사방에서 다가와 붙는 물방울
            a_ = rn2[j]; q = (a_[1] + u * 2.4) % 1; ang = j * 2.4; r = 1.95 - 1.05 * q
            if u < .70 or q > .3: ball(f"d{j}", (a_[0] * .85, -.45 + .25 * math.cos(ang), r * (1 if j % 2 else -1) * (.8 + .2 * abs(math.sin(ang)))), .055 + .5 * a_[4] * (1 - .5 * q), "water", 12, 8)
        c_ = ease((u - .52) / .36); q_ = lambda a, b: tuple(x + (y - x) * c_ for x, y in zip(a, b))      # 통통해지면 카메라가 물러나 가닥 전체를 보여 준다
        return dict(cam=(q_(CE[0], (.70, -6.3, 1.15)), q_(CE[1], (.05, 0, .30)), CE[2]), a=dict(hole=V(HOL[HB][0]) + V((0, -.3, 0)), top=V((-.5, -.2, .88 * sw)), bot=V((0, -.2, -.85 * sw)), crust=V((1.0, 0, .82 * sw))))
    return loop(n, tilt(b), CE, a={}, sun=SUNC, amb=.24)

CG = ((.05, -3.30, 1.60), (.02, -.85, 1.17), 45)
def s_g(n=38):
    """주전자를 든 병사가 봉지 위에서 멈칫한다(봉지에는 손을 대지 않는다)"""
    room(); desk()
    with Grp() as g: bag(T3(.12, DY - .08, DZ), 0)
    def b(p, i):
        t = i / 12; u = ease(t / .85); st = max(0, t - .9); w = math.exp(-3 * st) * math.sin(16 * st) if st > 0 else 0; tl = 16 * ease((t - .3) / .5) - 13 * ease((t - .95) / .35)
        q = man(seat(chest=(5, -3, 6 * (1 - u)), head=(2 - 4 * ease((t - 1.3) / .4), 9 * ease((t - 1.3) / .4) * (1 + .3 * math.sin(t * 5)), -14 * u + 14 * ease((t - 1.3) / .4)), hl=(.26, .40, .92 + .24 * ease((t - 1.3) / .4)), hr=(.40 + .02 * w, -.62 + .30 * u, 1.34 + .08 * u + .02 * w), er=(-.3, -1, -.4), gr=(.2, 0, -1)))
        h = q["hr"]; M = T3(h.x, h.y - .03, h.z - .335) ; M = T3(h.x, h.y - .03, h.z) @ E(0, tl + 3 * w, 0) @ T3(0, 0, -.335); _, sp = kettle(M); dp = (t * 1.1) % 1
        if t > 1.2: ball("dp", sp + V((.004, 0, -.012 - .030 * min(1, dp * 1.5) )), .011 * min(1, .4 + dp), "water")
        return dict(a=dict(k=M @ V((0, -.14, .10)), sp=sp, bag=V((.14, DY - .18, DZ + .2)), mouth=V((.14, DY - .08, DZ + .39)), head=q["head"]))
    return loop(n, b, CG, a=dict(hz=HZR), sun=SUNR, amb=.22)
CH = ((.12, -3.20, 1.72), (.10, -.9, 1.11), 45)
def s_h(n=54):
    """봉지가 열에 휘고 찌그러지다 쓰러져 뜨거운 물이 책상에 번진다. 병사는 두 손 들고 물러난다"""
    room(); desk()
    def b(p, i):
        t = i / 12; u = .16 * math.sin(t * 9) * math.exp(-t) * .5 + ease((t - .15) / 1.5); fall = ease((t - 1.75) / .45); bn = math.exp(-6 * max(0, t - 2.2)) * math.sin(20 * max(0, t - 2.2)) * 4; M = T3(-.12 + .10 * fall, DY - .06, DZ + .05 * fall) @ E(0, 82 * fall + bn, -8 * fall); a = bag(M, max(0, min(1, u)), .0076, k=1)
        r = ease((t - 1.7) / .5); w = math.sin(t * 9) * r
        q = man(seat(pel=(-.16 * r, 0, .74 - .04 * r), chest=(6 - 16 * r, 2 * w, 0), head=(2 - 8 * r, 3 * w, -6), hl=(.30 + .02 * w, .44, .92 + .52 * r), hr=(.30 - .02 * w, -.44, .92 + .52 * r), gl=(0, .2, 1) if r > .5 else (0, 0, -1), gr=(0, -.2, 1) if r > .5 else (0, 0, -1), grip=.45 - .35 * r)); tau = t - 2.05
        if tau > 0:
            m_ = a["mouth"]; puddle("pd", m_.x + .03, DY - .10, DZ, .50, ease(tau / 1.5), 5, sq=.62); splash(m_.x, m_.y - .03, DZ + .02, tau * 1.1, .72, seed=8, n=30, R0=.10, R1=.26, H_=.20)
            for j in range(5):                                                                # 책상 앞으로 흘러 떨어지는 물줄기
                l = ease((tau - .55 - j * .10) / .7); x = m_.x - .22 + j * .11
                if l > .02: tube(f"df{j}", [(x + .006 * math.sin(k * 1.7 + t * 9), DY - .392, DZ + .010 - l * (.26 + .10 * (j % 2)) * k / 9) for k in range(10)], [.015 - .0007 * k for k in range(9)] + [.017], "water", 8)
            for j in range(7): tube(f"sn{j}", [(m_.x + .02 + .30 * k / 13 * ease(tau / .5) + .02 * math.sin(k + j), m_.y - .06 + .030 * (j - 3) + .02 * math.sin(k * .9 + j * 2), DZ + .022 + .03 * math.exp(-k * .4)) for k in range(14)], .0095, "winl")
        return dict(a=dict(bag=a["body"], side=a["side"], mouth=a["mouth"], pd=V((a["mouth"].x + .06, DY - .25, DZ + .02)), head=q["head"], hl=q["hl"]))
    return loop(n, b, CH, a=dict(hz=HZR), sun=SUNR, amb=.22)
CI = ((.10, -3.05, 1.88), (.02, -.92, 1.17), 45); PZ = DZ + .165
def garnish(x, y, z, t, k=1.0):
    for j in range(16): a, r = j * 2.4, .25 * k * math.sqrt(((j * 7) % 16 + 1) / 17); c = V((x + r * math.cos(a), y + r * math.sin(a), z + .034 + .004 * math.sin(t * 5 + j))); rod(f"go{j}", c, c + V((.004, 0, .010)), .016, "rice2", .016, 10); rod(f"gi{j}", c + V((0, 0, .001)), c + V((.004, 0, .0115)), .008, "bone", .008, 8)
def s_i(n=50):
    """냄비가 쿵 놓이고 면이 풍덩, 국물이 보글보글"""
    room(); desk()
    bag(T3(-.60, DY + .06, DZ), .35, nd=False)
    with Grp() as g: pot(0, 0, 0)
    def b(p, i):
        t = i / 12; f = max(0, 1 - t / .25); by = 5 * math.exp(-6 * max(0, t - .25)) * math.sin(24 * max(0, t - .25)); M0 = T3(.05, DY - .02, DZ + .42 * f * f) @ E(0, by, 0); g.set(M0); tau = t - 1.10; wl = PZ + .42 * f * f; X, Y = .05, DY - .02
        pond("br", X, Y, .288, ripple(max(.0, tau), .020, wl), "xor")
        if t > .5:
            if tau < 0: M = T3(X, Y, wl + .03 + .9 * (-tau / .6) ** 1.0 * min(1, (1.10 - .5) / .6)) @ E(16 + 30 * tau, -8, 20 + 60 * tau); 
            else: M = T3(X, Y, wl + .03 - .07 * math.exp(-3 * tau) * math.cos(7 * tau)) @ E(6 * math.exp(-2 * tau), 0, 20)
            noodles("n", M, ease((tau - .4) / 1.5), .265, wl, t); splash(X, Y, wl, tau, .82, "xor", 6, 30, .8)
        if tau > 1.0: [ball(f"bb{j}", (X + .26 * math.cos(j * 2.4) * ((j * 5 % 9) / 9 + .1), Y + .26 * math.sin(j * 2.4) * ((j * 5 % 9) / 9 + .1), wl + .004), .024 * abs(math.sin(t * 5 + j * 1.3)), "xor", 9, 6) for j in range(16)]
        if tau > 1.5: garnish(X, Y, wl + .30 * max(0, 1 - (tau - 1.5) / .3) ** 2, t)
        u = ease((tau - .1) / .4); w = math.sin(t * 8) * u; q = man(seat(chest=(5 + 3 * u, 3 * w, 0), head=(-2, 5 * w, 4 * w), hl=(.26, .46, .92 + .50 * u + .03 * w), hr=(.26, -.46, .92 + .50 * u - .03 * w), gl=(0, .2, 1) if u > .5 else (0, 0, -1), gr=(0, -.2, 1) if u > .5 else (0, 0, -1)))
        return dict(a=dict(pot=V((X + .25, Y - .20, DZ + .12)), wl=V((X, Y, wl)), head=q["head"], bag=V((-.55, DY - .02, DZ + .18))))
    return loop(n, b, CI, a=dict(hz=HZR), sun=SUNR, amb=.22)
CJ = ((.10, -3.15, 1.86), (.02, -.88, 1.17), 45)
def s_j(n=58):
    """병사가 냄비에서 한 젓가락 든다 → 카메라가 냄비 속으로"""
    room(); desk(props=False); X, Y = .05, DY - .02; pot(X, Y, DZ); wl = PZ
    M_ = T3(-.60, DY - .10, DZ); lathe("mg", M_, [(.02, .01), (.055, .01), (.058, .14), (.064, .142), (.064, .0), (.02, 0)], "blue", 24)
    def b(p, i):
        t = i / 12; pond("br", X, Y, .288, ripple(1.2 + t * .3, .014, wl), "xor"); noodles("n", T3(X, Y, wl), 1.0, .265, wl, t); garnish(X, Y, wl, t); u = ease((t - .15) / .8); w = math.sin(t * 6); dn = ease((t - 3.0) / .7); u2 = u * (1 - dn)
        q = man(seat(chest=(7 + 3 * u2, 0, 4), head=(-1 + 3 * u2, 3 * w * u2, 5 * math.sin(t * 2.2)), hl=(.30, .44, .94 + .02 * w), hr=(.42, -.34, 1.10 + .22 * u2 + .012 * w), er=(-.3, -1, -.3), gr=(1, .3, -.2))); h = q["hr"]; tip = V((X - .02 + .01 * w, Y - .02, wl + .05 + .19 * u2 + .008 * w))
        for s in (-1, 1): rod(f"ck{s}", h + (h - tip).normalized() * .14 + V((0, .012 * s, .012 * s)), tip + V((.012, .007 * s, .007 * s)), .0095, "rust", .0065, 8)
        if u2 > .05:
            for k in range(13): x = (k - 6) * .0085; s_ = np.linspace(0, 1, 26); sw_ = .014 * w; tube(f"hn{k}", np.stack([tip.x + x * (1 + 2.6 * s_ ** 1.6) + .008 * sin(s_ * 22 + k * 1.9) + sw_ * s_, tip.y - .02 + .010 * cos(k * 2.3) + .045 * math.sin(k * 1.7) * s_ + .006 * cos(s_ * 20 + k), tip.z + .014 * (1 - (2 * abs(k - 6) / 13) ** 2) - (tip.z - wl + .01) * s_], -1), .0098, "winl")
        z_ = ease((t - 3.05) / 1.5); L_ = lambda a, c: tuple(x + (y - x) * z_ for x, y in zip(a, c)); return dict(cam=(L_(CJ[0], (.06, -2.45, 2.25)), L_(CJ[1], (.045, -1.07, 1.02)), 45 + 7 * z_), a=dict(tip=tip, wl=V((X, Y, wl)), nd=tip + V((.03, 0, -.12)), pot=V((X + .25, Y - .20, DZ + .12)), head=q["head"]))
    return loop(n, b, CJ, a=dict(hz=HZR), sun=SUNR, amb=.22)
SHOTS = dict(a=s_a, b=s_b, c=s_c, d=s_d, e=s_e, f=s_f, g=s_g, h=s_h, i=s_i, j=s_j)
if __name__ == "__main__": main(SHOTS)
