"""MD144 고체·액체 로켓 3D(우주 로켓만, 개략 모양·원리 설명용 단면, 실제 내부 구조 아님). 비율·색은 planning/visual_refs.md 3번(누리호 3.5m 하양·초록 탑·노즐 4개 / 나로호 2단·파란 기립 장치).
샷: a(누리호 점화·상승 30) b(탱크 속 액체산소 22) c(두 액체가 엔진에서 만남 48) d(로켓 단면이 열림 48) e(두 가루를 섞는 통 22) f(통 속에 부어 굳힘 30) g(밸브로 끄고 켜기 54) h(고체 덩어리가 타 없어짐 50) i(나로호 그림자: 두 칸이 번갈아 42) j(1단 분리 → 2단 고체 점화 54) k(하늘에서 다음 발사대로 48)
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_kslv.py 샷,샷 out/MD144/px3 [장번호]"""
from assets_px_people import *
import assets_px_land as LD
from assets_px_ramen import tube, lathe, pond, Grp
from px_sci_mat import SM
S.M.update({k: c for k, (c, _) in SM.items()})
S.M.update(conc=(.42, .40, .36)); sin, cos, pi = np.sin, np.cos, math.pi; I4 = Matrix.Identity(4)
HZ = lambda cam: (lambda a, b: V((a.x + (b.x - a.x) * 9000, a.y + (b.y - a.y) * 9000, a.z)))(V(cam[0]), V(cam[1]))
mix = lambda a, b, u: tuple(x + (y - x) * u for x, y in zip(a, b))
seg = lambda t, a, b: max(0., min(1., (t - a) / (b - a)))

# ---------------- 만들기 도구 ----------------
def shell(nm, M, po, pi_, c, ci="intr", cs="sec", a0=-14, a1=194, n=44):
    """두께 있는 돌림 껍질. po·pi_=바깥·안쪽 [(r, z)] 같은 개수. a0~a1도만 남는다(기본: 카메라 쪽 앞이 잘려 속이 보임). 잘린 면 색 cs"""
    A_ = [R(a0 + (a1 - a0) * j / n) for j in range(n + 1)]; P_ = lambda r, z, a: M @ V((r * math.cos(a), r * math.sin(a), z)); k = n + 1; m_ = len(po)
    for tag, prof, col in (("o", po, c), ("i", pi_, ci)): mesh(nm + tag, [P_(r, z, a) for r, z in prof for a in A_], [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(m_ - 1) for j in range(n)], col, True)
    if a1 - a0 < 359:
        for e, a in enumerate((A_[0], A_[-1])): mesh(f"{nm}c{e}", [P_(r, z, a) for r, z in po] + [P_(r, z, a) for r, z in pi_], [(i, i + 1, m_ + i + 1, m_ + i) for i in range(m_ - 1)], cs)
    for e in (0, m_ - 1): mesh(f"{nm}r{e}", [P_(*po[e], a) for a in A_] + [P_(*pi_[e], a) for a in A_], [(j, j + 1, k + j + 1, k + j) for j in range(n)], cs)
def dots(nm, P_, r, c, n=8, m_=5):
    """많은 알갱이를 한 메시로. P_=(N,3), r=수 또는 (N,)"""
    P_ = np.asarray(P_, float).reshape(-1, 3)
    if not len(P_): return
    r = np.broadcast_to(np.asarray(r, float), (len(P_),)); u = np.array([(math.sin(pi * i / m_) * math.cos(2 * pi * j / n), math.sin(pi * i / m_) * math.sin(2 * pi * j / n), math.cos(pi * i / m_)) for i in range(m_ + 1) for j in range(n)]); f = np.array([(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(m_) for j in range(n)])
    vs = (P_[:, None] + u[None] * r[:, None, None]).reshape(-1, 3); fs = (f[None] + (np.arange(len(P_)) * len(u))[:, None, None]).reshape(-1, 4); return mesh(nm, vs.tolist(), fs.tolist(), c, True)
def liquid(nm, x, y, Rz, zb, h, c, nq=12, na=60):
    """통 속 액체: 옆면(바닥 모양을 따라감) + 출렁이는 윗면. Rz(z)=그 높이의 반지름, h(dx, dy)=윗면 높이"""
    vs = []; e = [(math.cos(2 * pi * j / na), math.sin(2 * pi * j / na)) for j in range(na)]; Rt = Rz(h(0, 0)); H_ = [h(Rt * a, Rt * b) for a, b in e]
    for i in range(nq + 1):
        q = (i / nq) ** 1.35
        for j, (a, b) in enumerate(e): z = zb + (H_[j] - zb) * q; r = max(.002, Rz(z)); vs.append((x + r * a, y + r * b, z))
    mesh(nm + "s", vs, [(i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j) for i in range(nq) for j in range(na)], c, True)
    vs = [(x, y, h(0, 0))]; nr = 12
    for i in range(1, nr + 1):
        for j, (a, b) in enumerate(e): q = i / nr; z = h(Rt * a * q, Rt * b * q); r = Rz(z) * q; vs.append((x + r * a, y + r * b, z))
    return mesh(nm + "t", vs, [(0, 1 + j, 1 + (j + 1) % na) for j in range(na)] + [(1 + i * na + j, 1 + (i + 1) * na + j, 1 + (i + 1) * na + (j + 1) % na, 1 + i * na + (j + 1) % na) for i in range(nr - 1) for j in range(na)], c, True)
def slosh(z0, t, amp=.12, f=4.6, R_=1.0, rip=.025):
    """좌우로 기울며 출렁이는 물낯 + 잔물결"""
    return lambda dx, dy: z0 + amp * math.sin(f * t) * dx / R_ + amp * .35 * math.sin(f * 1.9 * t + 1) * math.cos(pi * dx / R_) + rip * math.sin(dx / R_ * 9 + t * 7) * math.cos(dy / R_ * 7 - t * 5)
def gutter(nm, P, r, c="steel", ci="intr", cs="sec", w=.82, k=10, open_=100):
    """앞이 갈라져 속이 보이는 관(점 P를 따라감, 앞=-Y)"""
    P = np.asarray(P, float); T_ = np.gradient(P, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None] + 1e-9; Y = np.array([0, 1., 0]); N = np.cross(T_, Y); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9; n = len(P); a = np.radians(np.linspace(-90 + open_ / 2, 270 - open_ / 2, k + 1))
    ring = lambda q: (P[:, None] + (N[:, None] * np.cos(a)[None, :, None] + Y[None, None] * np.sin(a)[None, :, None]) * q).reshape(-1, 3).tolist(); g = [(i * (k + 1) + j, i * (k + 1) + j + 1, (i + 1) * (k + 1) + j + 1, (i + 1) * (k + 1) + j) for i in range(n - 1) for j in range(k)]
    o, q = ring(r), ring(r * w); mesh(nm + "o", o, g, c, True); mesh(nm + "i", q, g, ci, True)
    for e in (0, k): mesh(f"{nm}c{e}", [o[i * (k + 1) + e] for i in range(n)] + [q[i * (k + 1) + e] for i in range(n)], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], cs)
def curve(pts, n=40):
    """꺾은 점들을 둥글게(캣멀롬)"""
    P = [V(p) for p in pts]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; o = []
    for i in range(1, len(P) - 2):
        for j in range(n // (len(P) - 3) + 1):
            u = j / (n // (len(P) - 3) + 1); a, b, c, d = P[i - 1:i + 3]; o.append(tuple(.5 * ((2 * b) + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)))
    return o + [tuple(P[-2])]
def flowtube(nm, P, r, c, u, t, k=10):
    """관 속을 흘러가는 액체: u=0~1 어디까지 왔나, 볼록한 마디가 흘러간다"""
    n = max(2, int(len(P) * u)); 
    if u <= .03: return
    P = P[:n]; s = np.arange(n); tube(nm, P, r * (1 + .10 * np.sin(s * .9 - t * 14)) * np.minimum(1, (n - s) / 3 + .35), c, k)
def ringbolts(nm, M, r, z, n, s=.03, c="steel"):
    dots(nm, [tuple(M @ V((r * math.cos(2 * pi * j / n), r * math.sin(2 * pi * j / n), z))) for j in range(n)], s, c, 6, 4)

def turf(flat, seed, z=0.0):
    o = S.terrain(flat=flat, seed=seed); o.data.materials.clear(); o.data.materials.append(m("rice2")); o.location.z = z; return o

# ---------------- 로켓 ----------------
def nozzle(nm, M, L_, r0, r1, c="steel"):
    """종 모양 노즐(아래로). 띠 3줄 + 속은 어둡게"""
    pr = [(r0 + (r1 - r0) * (q ** .62), -L_ * q) for q in np.linspace(0, 1, 12)]; lathe(nm, M, [(r0 * .4, .02 * L_)] + pr, c, 30); lathe(nm + "in", M, [(r * .93, z) for r, z in pr[2:]][::-1], "gun", 30)
    for q in (.28, .55, .97): r = r0 + (r1 - r0) * q ** .62; lathe(f"{nm}b{q}", M, [(r, -L_ * q - .03 * L_), (r * 1.06, -L_ * q - .012 * L_), (r * 1.06, -L_ * q + .012 * L_), (r, -L_ * q + .03 * L_)], "xgr", 30)
def nuri(M):
    """누리호(개략): z=0 노즐 끝. 1단 r1.75 → 어깨 → 2·3단 r1.3 → 뾰족한 앞끝"""
    for i, (x, y) in enumerate(((-.78, -.78), (.78, -.78), (-.78, .78), (.78, .78))): nozzle(f"nz{i}", M @ T3(x, y, 1.75), 1.75, .26, .60); rod(f"nzr{i}", M @ V((x, y, 1.7)), M @ V((x * .8, y * .8, 2.3)), .22, "gun", None, 12)
    lathe("nbt", M, [(.02, 1.95), (1.55, 1.95), (1.72, 1.80), (1.75, 1.86), (1.75, 2.0)], "xgr", 60); lathe("nb1", M, [(1.75, 2.0), (1.75, 23.0)], "xwh", 60); lathe("nb2", M, [(1.75, 23.0), (1.30, 25.0), (1.30, 38.0), (1.38, 38.6), (1.38, 41.5), (1.1, 43.8), (.62, 45.9), (.22, 47.0), (.02, 47.3)], "xwh", 60)
    for j in range(40): a = 2 * pi * j / 40; rod(f"nst{j}", M @ V((1.76 * math.cos(a), 1.76 * math.sin(a), 2.25)), M @ V((1.76 * math.cos(a), 1.76 * math.sin(a), 4.35)), .045, "xwh", None, 6)       # 세로 골이 진 아래 치마
    for z, c, h in ((2.12, "xgr", .10), (4.45, "xgr", .07), (4.75, "xbl", .16), (10.6, "xgr", .06), (12.9, "xgr", .06), (17.5, "xgr", .05), (22.9, "xgr", .10), (25.1, "xgr", .08)):
        r = 1.30 if z > 25 else 1.75; lathe(f"nr{z}", M, [(r, z - h), (r + .035, z - h * .8), (r + .035, z + h * .8), (r, z + h)], c, 60)
    for s, a in ((0, -62), (1, 118), (2, 200)): q = E(0, 0, a); bx(f"ndu{s}", M @ q @ T3(1.82, 0, 9.4), (.10, .16, 5.0), "xgr", .03); [bx(f"ndb{s}{k}", M @ q @ T3(1.88, 0, 5.2 + k * 1.4), (.07, .20, .05), "steel", .01) for k in range(7)]
    q = E(0, 0, -112); bx("nhc", M @ q @ T3(1.75, 0, 3.4), (.05, .36, .48), "xgr", .02); ringbolts("nhb", M, 1.79, 4.98, 48, .035); ringbolts("nhb2", M, 1.79, 10.75, 48, .03)
    ang = lambda z: 0; lathe("nfr", M, [(1.752, 11.2)] + [(1.775 + .012 * (i % 2), 11.3 + i * .24) for i in range(26)] + [(1.752, 17.4)], "frost", 60)                                       # 찬 탱크에 낀 하얀 서리
    return M
def lattice(nm, x, y, w, h, step=2.2, c="tgr", z0=0.0, floor=True):
    """철골 탑: 기둥 4 + 층마다 바닥판·난간·엇갈린 대"""
    for sx in (-1, 1):
        for sy in (-1, 1): bx(f"{nm}p{sx}{sy}", T3(x + sx * w, y + sy * w, z0 + h / 2), (.10, .10, h / 2), c, .02)
    n = int(h / step)
    for i in range(n + 1):
        z = z0 + i * step
        if floor and i: bx(f"{nm}f{i}", T3(x, y, z), (w * 1.12, w * 1.12, .07), c, .02); [rod(f"{nm}h{i}{s}", (x - w * 1.1, y + s * w * 1.1, z + .55), (x + w * 1.1, y + s * w * 1.1, z + .55), .035, "mustard", None, 6) for s in (-1,)]
        for s in (-1, 1):
            rod(f"{nm}x{i}{s}", (x + s * w, y - w, z), (x + s * w, y - w, z + .01), .03, c) if 0 else None
            if i < n: rod(f"{nm}d{i}{s}", (x - s * w * (1 if i % 2 else -1), y + s * w, z + .1), (x + s * w * (1 if i % 2 else -1), y + s * w, z + step - .1), .05, c, None, 6)
def mast(nm, x, y, h):
    """피뢰침 탑: 빨강·하양 줄무늬"""
    for k in range(int(h / 2)): rod(f"{nm}{k}", (x, y, k * 2), (x, y, k * 2 + 2), .16 - .10 * k * 2 / h, "red" if k % 2 else "xwh", .16 - .10 * (k * 2 + 2) / h, 8)
def pad(seed=4, trees=True):
    """콘크리트 발사대: 줄눈 있는 판 + 노란 안전선 + 화염 구덩이 + 배관·조명, 둘레 흙·소나무"""
    turf(60, seed); rn = random.Random(seed)
    for i in range(-5, 6):
        for j in range(-3, 7): bx(f"pd{i}{j}", T3(i * 2.6, j * 2.6 - .4, .02 + .012 * rn.random()), (1.285, 1.285, .06), "cnc", .02)
    lathe("pit", T3(0, 0, 0), [(3.1, .06), (3.1, .34), (2.55, .34), (2.45, .09), (.05, .085)], "xgr", 48); lathe("pit2", T3(0, 0, 0), [(2.44, .10), (.05, .10)], "gun", 48)
    for k in range(24): q = E(0, 0, k * 15); bx(f"ph{k}", q @ T3(2.83, 0, .345), (.24, .17, .012), "mustard" if k % 2 else "gun", 0)
    for s in (0, 90, 180, 270): q = E(0, 0, s + 45); bx(f"cl{s}", q @ T3(2.45, 0, 1.70), (.20, .22, 1.60), "red", .04); bx(f"cla{s}", q @ T3(2.12, 0, 3.32), (.36, .15, .14), "xgr", .03); rod(f"clr{s}", q @ V((3.05, 0, .3)), q @ V((2.35, 0, 2.7)), .08, "steel"); [bx(f"clb{s}{k}", q @ T3(2.45, 0, .5 + k * .62), (.215, .235, .045), "xwh", .01) for k in range(5)]
    for k, y in enumerate((-3.6, -3.95)): rod(f"pp{k}", (-14, y, .30), (14, y, .30), .10, ("steel", "blue")[k], None, 10); [bx(f"ps{k}{i}", T3(-12 + i * 2.4, y, .14), (.05, .13, .14), "xgr") for i in range(11)]
    if trees: [LD.pine(x, y, -.2, h, 40 + i, "canopy2") for i, (x, y, h) in enumerate(((-15, 30, 8), (-9, 34, 9), (9.5, 26, 8), (13, 30, 9.5), (17, 24, 8), (-20, 26, 9), (4, 38, 9), (-3, 40, 8)))]
    mast("ms1", 7.2, 15, 34); mast("ms2", -13, 20, 36)
def tower(c="tgr"):
    lattice("tw", -4.55, 1.6, 1.15, 48, 2.4, c)
    for z in (5.6, 12.8, 20.0, 29.6): bx(f"arm{z}", T3(-2.75, 1.0, z), (.95, .20, .16), "mustard", .03); tube(f"hs{z}", curve([(-3.4, .8, z + .2), (-2.6, .5, z - .5), (-1.85, .2, z + .1)], 14), .075, "gun", 7)

# ---------------- 샷 a·k: 누리호 발사대 ----------------
CA = ((1.3, -13.2, 1.75), (.10, 0, 2.95), 34)
def nz_a(z): return dict(n0=V((-.78, -.78, z)), n1=V((.78, -.78, z)), n2=V((-.78, .78, z)), n3=V((.78, .78, z)), nc=V((0, 0, z)), gnd=V((0, -1.6, .2)), gl=V((-1.75, 0, .2)), gr=V((1.75, 0, .2)), side=V((.4, -1.75, z + 5.0)), wl=V((-1.75, 0, z + 4)), wr=V((1.75, 0, z + 4)))
Z0 = 2.35
def lift(t): u = max(0, t - .20); return 1.35 * u * u
def s_a(n=30):
    """점화 → 서서히 솟아오름. 0번 장부터 불이 붙는다"""
    pad(); tower()
    with Grp() as g: nuri(I4)
    def f(i):
        t = i / 12; z = Z0 + lift(t); sh = .02 * math.sin(i * 2.4) * (t < 1.4); g.set(T3(sh, 0, z)); up = .62 * lift(t); return dict(cam=(CA[0], (CA[1][0], 0, CA[1][2] + up), CA[2]), a=nz_a(z))
    return dict(cam=CA, n=n, anim=f, a=dict(hz=HZ(CA)))
def s_k(n=48):
    """하늘에서 천천히 내려와 다음 누리호가 선 발사대(첫 장면과 같은 자리)에 멈춘다"""
    pad(); tower(); nuri(T3(0, 0, Z0))
    def f(i):
        u = ease(i / 12 / 2.6); tz = CA[1][2] + 60 * (1 - u) ** 1.7; return dict(cam=(CA[0], (CA[1][0], 0, tz), CA[2]), a={**nz_a(Z0), "f1": V((1.6, -1.2, 15)), "f2": V((-1.2, -1.3, 13)), "top": V((0, 0, 48))})
    return dict(cam=CA, n=n, anim=f, a=dict(hz=HZ(CA)))

# ---------------- 샷 b: 탱크 속 액체산소 ----------------
CB = ((.35, -6.3, 1.55), (0, 0, .30), 31)
def s_b(n=22):
    """바깥 벽이 뚫린 틈으로 본 탱크: 파란 액체가 크게 출렁인다"""
    M = I4; zs = np.linspace(-5.2, 5.2, 33); shell("tk", M, [(1.86, z) for z in zs], [(1.76, z) for z in zs], "xwh", "intr", "sec", 4, 176, 56)
    for z in np.arange(-4.8, 5.1, .8): shell(f"bf{z:.1f}", M, [(1.77, z - .05), (1.77, z + .05)], [(1.52, z - .05), (1.52, z + .05)], "xgr", "xgr", "sec", 6, 174, 56)                               # 출렁임을 막는 둥근 턱
    for a in range(12, 172, 16): q = E(0, 0, a); bx(f"rb{a}", q @ T3(1.72, 0, 0), (.05, .03, 5.2), "xgr", .01)
    for s in (-1, 1):                                                                                 # 바깥 하얀 벽: 양옆으로 잘려 나간 모서리
        for k in range(13): z = -4.8 + k * .8; bx(f"ow{s}{k}", T3(s * 2.32, -.55, z) @ E(0, 0, s * 24), (.46, .06, .385), "xwh", .02); bx(f"oe{s}{k}", T3(s * 1.905, -.70, z) @ E(0, 0, s * 24), (.05, .09, .385), "sec", .01); dots(f"ob{s}{k}", [(s * (2.05 + .2 * j), -.68 + .09 * j * 1, z + .30) for j in range(3)], .028, "steel", 6, 4)
        shell(f"fr{s}", M, [(1.90 + .02 * (i % 2), z) for i, z in enumerate(np.linspace(-5, 5, 56))], [(1.86, z) for z in np.linspace(-5, 5, 56)], "frost", "frost", "frost", -20 if s > 0 else 176, 4 if s > 0 else 200, 10)
    rn = np.random.default_rng(5); B = np.stack([rn.uniform(-1.3, 1.3, 60), rn.uniform(-1.72, -1.45, 60), rn.random(60), rn.uniform(.02, .07, 60)], 1)
    def b(p, i):
        t = i / 12 + .3; h = slosh(.42, t, .52, 4.0, 1.7, .05); liquid("lx", 0, 0, lambda z: 1.70, -5.0, h, "lox", 14, 72)
        P = []; r = []
        for x, y, q, s in B:
            z = -3.0 + ((q + t * .35) % 1) * (h(x, y) + 3.0); yy = -math.sqrt(max(.01, 1.72 ** 2 - x * x)); P.append((x, yy, z)); r.append(s)
        dots("bb", P, r, "frost", 9, 6); wx = 1.7 * (1 if math.sin(4 * t) > 0 else -1); k = abs(math.sin(4 * t))
        dots("dr", [(wx * (.98 - .75 * g[2] ** 1.6), -1.3 + 1.6 * g[0] * .5, .50 + .48 * k + 1.15 * k * (1 - g[2]) * abs(math.sin(g[1] * 5 + t * 3)) * (.3 + .7 * g[2])) for g in B[:34]], [.022 + .9 * g[3] * (1 - .6 * g[2]) for g in B[:34]], "lox", 9, 6)
        return dict(a=dict(top=V((0, -1.2, h(0, -1.2))), mid=V((.3, -1.7, -1.0)), wl=V((-1.6, -.6, h(-1.6, -.6)))))
    return loop(n, b, CB, a={}, amb=.24, sun=(.7, -.9, .8))

# ---------------- 샷 c: 두 액체가 만나는 엔진 ----------------
EB = [(.36, .62), (.36, .10), (.30, -.10), (.19, -.30), (.20, -.38), (.30, -.62), (.40, -.84), (.47, -1.02), (.51, -1.16)]
def engine_cut(M=I4, a0=-14, a1=194):
    th = .055; shell("eb", M, [(r + th, z) for r, z in EB], EB, "copper", "xgr", "sec", a0, a1, 44)
    for j, z in enumerate((.5, .3, .1, -.55, -.75, -.95, -1.13)): r = float(np.interp(-z, [-q for _, q in EB], [q for q, _ in EB])); shell(f"er{j}", M, [(r + th, z - .035), (r + th + .04, z - .02), (r + th + .04, z + .02), (r + th, z + .035)], [(r + th - .01, z - .035)] * 4, "steel", "steel", "sec", a0, a1, 44)
    shell("inj", M, [(.46, .62), (.46, .74)], [(.02, .62), (.02, .74)], "steel", "steel", "sec", a0, a1, 44); shell("inh", M, [(.44, .74), (.40, .98), (.20, 1.04)], [(.38, .74), (.33, .92), (.02, .96)], "xgr", "intr", "sec", a0, a1, 44); ringbolts("ib", M, .43, .76, 22, .025)
def bay():
    """로켓 꽁무니 속: 세로 골·둥근 테·배선이 있는 벽"""
    for i in range(-6, 7): bx(f"bw{i}", T3(i * .42, 1.55 + .012 * i * i * -1 + .3, 0), (.205, .04, 5.4), "hall", .02); bx(f"bs{i}", T3(i * .42 + .21, 1.72 - .012 * i * i, 0), (.03, .07, 5.4), "xgr", .01)
    for z in (-3.6, -2.4, -1.2, 0, 1.2, 2.4, 3.6): bx(f"bh{z}", T3(0, 1.55, z), (2.9, .10, .085), "steel", .02); dots(f"bd{z}", [(x, 1.44, z) for x in np.arange(-2.5, 2.6, .21)], .026, "gun", 6, 4)
    for k, (x, c) in enumerate(((-1.75, "red"), (-1.62, "gun"), (1.70, "gun"), (1.84, "blue"))): tube(f"wr{k}", curve([(x, 1.35, 4.5), (x + .1, 1.3, 1), (x - .08, 1.3, -1), (x + .05, 1.35, -4.5)], 30), .045, c, 7)
CC = ((.25, -6.6, .72), (0, 0, .45), 42)
PL = curve([(-2.3, 0, 2.05), (-1.75, 0, 1.92), (-1.30, 0, 1.62), (-.92, 0, 1.32), (-.50, 0, 1.17), (-.20, 0, 1.12), (-.12, 0, .98)], 44); PR = [(-x, y, z) for x, y, z in PL]
def feed(cl="steel"):
    for nm, P in (("pl", PL), ("pr", PR)):
        gutter(nm, P, .235, cl)
        for k in (12, 22):
            a_, b_ = V(P[k]), V(P[k + 1]); M = Matrix.Translation(a_) @ (b_ - a_).to_track_quat("Z", "Y").to_matrix().to_4x4(); q = M.inverted() @ (a_ + V((0, -1, 0))); f = math.degrees(math.atan2(q.y, q.x)); shell(f"{nm}f{k}", M, [(.33, -.05), (.33, .05)], [(.235, -.05), (.235, .05)], "xgr", "xgr", "sec", f + 52, f + 308, 26); dots(f"{nm}fb{k}", [tuple(M @ V((.285 * math.cos(R(f + g)), .285 * math.sin(R(f + g)), .058))) for g in range(65, 300, 32)], .022, "steel", 6, 4)
def spray(t, u):
    """분사판에서 쏟아져 가운데서 만나는 파랑·노랑 알갱이"""
    if u <= 0: return
    rn = np.random.default_rng(9); A_, B_ = [], []
    for j in range(80):
        q = (rn.random() + t * 1.7) % 1; x0 = rn.uniform(.06, .30); y = rn.uniform(-.24, .12); z = .60 - .62 * q * min(1, u * 1.3); (A_ if j % 2 else B_).append(((-1 if j % 2 else 1) * x0 * (1 - .85 * q) + .02 * math.sin(j), y, z))
    dots("sa", A_, .032, "lox"); dots("sb", B_, .032, "ker")
def s_c(n=48):
    """파란 액체와 노란 액체가 관을 타고 내려와 만나고, 불꽃이 뿜어 나온다"""
    bay(); engine_cut(); feed()
    for s in (-1, 1): rod(f"st{s}", (s * .45, .2, .85), (s * 1.9, .9, 1.9), .05, "steel"); rod(f"su{s}", (s * .45, .2, .3), (s * 1.9, .9, -.7), .05, "steel")
    def b(p, i):
        t = i / 12; u = seg(t, .05, .95); flowtube("fl", PL, .185, "lox", u, t); flowtube("fr", PR, .185, "ker", u, t); w = seg(t, .95, 1.25)
        if w: shell("fh1", I4, [(.36, .75), (.32, .90)], [(.02, .75), (.02, .90)], "lox", "lox", "lox", 96, 194, 14); shell("fh2", I4, [(.36, .75), (.32, .90)], [(.02, .75), (.02, .90)], "ker", "ker", "ker", -14, 84, 14); spray(t, w)
        return dict(a=dict(lx=V((-1.15, -.2, 1.45)), kr=V((1.15, -.2, 1.45)), mix=V((0, 0, .12)), thr=V((0, 0, -.35)), ex=V((0, 0, -1.16)), exl=V((-.51, 0, -1.16)), exr=V((.51, 0, -1.16)), cw=V((.36, 0, .3))))
    return loop(n, b, CC, a={}, amb=.22, sun=(.6, -1, .75))

# ---------------- 샷 d: 로켓 단면이 열린다 ----------------
CD = ((.35, -9.2, .0), (0, 0, -.33), 46)
def hall(wx=2.4):
    """조립동: 골판 벽·기둥·크레인 들보·층계 발판"""
    for i in range(-14, 15): bx(f"hw{i}", T3(i * .5, 4.6 + .05 * (i % 2), 0), (.25, .04, 6), "hall", .02)
    for x in (-3.3, 0, 3.3): bx(f"hc{x}", T3(x, 4.35, 0), (.16, .16, 6), "xgr", .03)
    bx("hb", T3(0, 4.1, 2.85), (7, .12, .26), "mustard", .03); [bx(f"hz{i}", T3(-3 + i * .75, 3.97, 2.85) @ E(0, 35), (.09, .012, .24), "gun", 0) for i in range(9)]
def deck_(nm, x0, x1, z, y=.6, d=1.3):
    """작업 발판: 격자 바닥 + 난간"""
    for i in range(int((x1 - x0) / .28)): bx(f"{nm}{i}", T3(x0 + .14 + i * .28, y, z), (.13, d, .035), "deck", .01)
    bx(nm + "e", T3((x0 + x1) / 2, y - d, z), ((x1 - x0) / 2, .04, .08), "mustard", .02)
    [rod(f"{nm}r{k}", (x0, y + d * .9, z + h), (x1, y + d * .9, z + h), .03, "mustard") for k, h in enumerate((.45, .85))]; [rod(f"{nm}p{x}", (x, y + d * .9, z), (x, y + d * .9, z + .88), .03, "mustard") for x in np.arange(x0 + .1, x1, .7)]
TANK = lambda zc, h, r=.90: [(r * math.sqrt(max(0, 1 - ((abs(q) - .55) / .45) ** 2)) if abs(q) > .55 else r, zc + q * h / 2) for q in np.linspace(-1, 1, 31)]
def worker(nm, M, look=0, up=0.0, c="mustard", **k): return person(nm, pose(head=(-6, 4 * math.sin(look), 10 * math.sin(look)), **k), dict(top="xbl", bot="xbl", boot="boot", hat="helm", hatc=c, size=.95), (), M=M)
def s_d(n=48):
    """앞벽 두 짝이 양옆으로 열리고, 파란 탱크·노란 탱크·가는 관·밸브가 드러난다"""
    hall(); deck_("dl", -3.6, -1.35, -2.0); deck_("dr", 1.35, 3.6, -2.0); deck_("ul", -3.6, -1.35, 1.0); deck_("ur", 1.35, 3.6, 1.0)
    zs = [-3.4, -2.35, -2.3, 2.7, 2.75, 5.0]; shell("bd", I4, [(1.14, z) for z in zs], [(1.06, z) for z in zs], "xwh", "intr", "sec", 0, 180, 50); [shell(f"br{z}", I4, [(1.05, z - .05), (1.05, z + .05)], [(.95, z - .05), (.95, z + .05)], "xgr", "xgr", "sec", 0, 180, 40) for z in (-2.25, -1.75, .05, 1.95, 2.6)]
    T1, T2 = TANK(.98, 1.72), TANK(-.95, 1.5)
    for nm, T_ in (("t1", T1), ("t2", T2)): shell(nm, I4, [(r + .035, z) for r, z in T_], T_, "steel", "intr", "sec", -6, 186, 44)
    P1 = curve([(.0, -.0, .14), (.0, 0, .04), (-.35, -.05, -.06), (-.92, -.25, -.22), (-.97, -.30, -.95), (-.93, -.25, -1.65), (-.45, -.1, -1.95), (-.32, 0, -2.45)], 60); P2 = curve([(0, 0, -1.68), (.08, 0, -1.80), (.36, 0, -1.92), (.34, 0, -2.45)], 24)
    tube("p1", P1, .085, "xbl", 10); tube("p2", P2, .085, "brass", 10)
    for x, z, c in ((-.44, -1.99, "red"), (.37, -1.99, "red")): lathe(f"vv{x}", T3(x, -.12, z), [(.01, -.13), (.15, -.12), (.17, 0), (.15, .12), (.01, .13)], "steel", 20); rod(f"vs{x}", (x, -.2, z), (x, -.44, z), .035, "gun"); lathe(f"vw{x}", T3(x, -.46, z) @ E(90, 0, 0), [(.15, -.02), (.18, -.02), (.18, .02), (.15, .02), (.15, -.02)], c, 20); [bx(f"vx{x}{a}", T3(x, -.46, z) @ E(0, a, 0), (.15, .015, .018), c) for a in (0, 90)]
    lathe("en", T3(0, 0, 0), [(.02, -2.40), (.44, -2.42), (.50, -2.50), (.50, -2.72), (.32, -2.9), (.38, -3.15), (.62, -3.7)], "copper", 36)
    D_ = []
    for s in (-1, 1):
        with Grp() as g:
            H0 = V((s * 1.10, 0, 0)); a = (270, 360) if s > 0 else (180, 270); shell(f"do{s}", T3(-H0.x, 0, 0), [(1.14, z) for z in zs], [(1.06, z) for z in zs], "xwh", "intr", "sec", *a, 26)
            for z in (-1.2, .05, 1.3): shell(f"dq{s}{z}", T3(-H0.x, 0, 0), [(1.055, z - .05), (1.055, z + .05)], [(.98, z - .05), (.98, z + .05)], "xgr", "xgr", "sec", a[0] + 3, a[1] - 3, 20)
            shell(f"db{s}", T3(-H0.x, 0, 0), [(1.145, -1.75), (1.16, -1.72), (1.16, -1.55), (1.145, -1.52)], [(1.14, -1.75)] * 4, "xbl", "xbl", "sec", *a, 26); ringb = [(1.155 * math.cos(R(a[0] + 3 + k * 7)) - H0.x, 1.155 * math.sin(R(a[0] + 3 + k * 7)), z) for k in range(13) for z in (-2.2, .15, 2.55)]; dots(f"dd{s}", ringb, .024, "steel", 6, 4)
        D_.append((s, H0, g))
    def rz(T_): z_ = [z for _, z in T_]; r_ = [r for r, _ in T_]; return lambda z: float(np.interp(z, z_, r_)) * .985
    def b(p, i):
        t = i / 12; o = 104 * ease(seg(t, .15, 1.05)) + 5 * math.sin(9 * max(0, t - 1.0)) * math.exp(-3 * max(0, t - 1.0))
        for s, H0, g in D_: g.set(T3(*H0) @ E(0, 0, s * o))
        liquid("l1", 0, 0, rz(T1), .125, slosh(.95, t, .14, 4.4, .9), "lox"); liquid("l2", 0, 0, rz(T2), -1.695, slosh(-.50, t + .35, .12, 4.9, .9), "ker")
        B = np.random.default_rng(3).random((26, 3)); dots("bb", [((q[0] - .5) * 1.3, -math.sqrt(max(.05, .80 - ((q[0] - .5) * 1.3) ** 2)) - .01, .32 + ((q[1] + t * .5) % 1) * .55) for q in B], .016 + .02 * B[:, 2], "frost", 7, 5)
        return dict(a=dict(ox=V((-.45, -.8, .55)), fu=V((.5, -.8, -1.0)), pipe=V((-.97, -.3, -.9)), vlv=V((.37, -.5, -1.99)), vl2=V((-.44, -.5, -1.99))))
    return loop(n, b, CD, a={}, amb=.26, sun=(.75, -1, .7))

# ---------------- 샷 e·f: 고체 추진제 ----------------
CE = ((.05, -4.0, 2.35), (0, 0, .78), 46)
def s_e(n=22):
    """두 가지 가루가 한 통에서 섞인다(원리 설명용 개략 그림)"""
    hall(); bx("tb", T3(0, .2, -.06), (2.6, 1.3, .06), "wood", .02); bx("tbf", T3(0, -1.08, -.30), (2.6, .04, .22), "wood", .02)
    lathe("bwl", I4, [(.02, .02), (.55, .03), (.98, .30), (1.12, .74), (1.17, .76), (1.18, .70), (1.05, .28), (.60, -.0), (.02, 0)], "steel", 60); lathe("bwr", I4, [(1.115, .50), (1.14, .52), (1.14, .58), (1.125, .60)], "xgr", 60)
    Cx = [(-.98, .12, 1.72), (.98, .12, 1.72)]
    def b(p, i):
        t = i / 12; na, nr = 84, 22; a0 = t * 3.4; lv = .40 + .16 * ease(t / 1.6); vs = [(0, 0, lv + .10)]; fx = []; idx = []; rn = np.random.default_rng(7); N = rn.random((nr, na)); md = ease(seg(t, .35, 1.7))
        for r_ in range(1, nr + 1):
            for j in range(na): r = 1.06 * r_ / nr; a = 2 * pi * j / na; vs.append((r * math.cos(a), r * math.sin(a), lv + .10 * math.exp(-(r / .4) ** 2) + .045 * math.sin(3 * a - a0 * 2.4 + r * 7) * (.4 + r) + .012 * N[r_ - 1, j]))
        for r_ in range(nr):
            for j in range(na):
                f = (0, 1 + j, 1 + (j + 1) % na) if r_ == 0 else (1 + (r_ - 1) * na + j, 1 + r_ * na + j, 1 + r_ * na + (j + 1) % na, 1 + (r_ - 1) * na + (j + 1) % na); fx.append(f); s = math.sin(2 * (2 * pi * j / na) + r_ * (.16 + .30 * md) - a0) ; idx.append(2 if N[r_, j] < md * .92 else (0 if s > 0 else 1))
        me = bpy.data.meshes.new("pw"); me.from_pydata(vs, [], fx); me.polygons.foreach_set("use_smooth", [True] * len(fx)); add("pw", me, "lox", "ker", "prop"); me.polygons.foreach_set("material_index", idx); me.update()
        for k in range(3): a = a0 + k * 2 * pi / 3; tube(f"pd{k}", [(.05 * math.cos(a), .05 * math.sin(a), .78), (.30 * math.cos(a), .30 * math.sin(a), .82), (.64 * math.cos(a), .64 * math.sin(a), .82), (.86 * math.cos(a), .86 * math.sin(a), .66), (.70 * math.cos(a + .3), .70 * math.sin(a + .3), .44)], .035, "xgr", 8)
        rod("sh", (0, 0, .4), (0, 0, .80), .07, "steel", None, 14); lathe("shc", T3(0, 0, .80), [(.02, -.07), (.11, -.06), (.12, 0), (.10, .05), (.02, .07)], "xgr", 20)
        q = worker("w", T3(0, 1.62, -.90) @ E(0, 0, -90) @ Matrix.Scale(1.62, 4), t * 2, c="xwh", hl=(.50, .52, 1.62 + .015 * math.sin(t * 9)), hr=(.50, -.52, 1.62 - .015 * math.sin(t * 9)), el=(-.3, 1, .1), er=(-.3, -1, .1), gl=(.5, -.4, -.2), gr=(.5, .4, -.2)); flow = 1 - seg(t, 1.35, 1.6)
        for s, hd_, c in ((-1, q["hr"], "lox"), (1, q["hl"], "ker")):
            M = Matrix.Translation(hd_) @ T3(-s * .10, -.10, .10) @ E(0, -s * (96 + 6 * math.sin(t * 8)), 0); lathe(f"cp{s}", M, [(.02, -.24), (.22, -.24), (.25, .22), (.27, .24), (.23, .22), (.20, -.20), (.02, -.21)], ("xwh"), 26); lathe(f"cpb{s}", M, [(.236, -.05), (.248, -.04), (.252, .06), (.240, .07)], c, 26); m_ = M @ V((s * -.12, 0, .20)); lathe(f"cpp{s}", M, [(.02, .02), (.20, .04)], c, 20)
            G = rn.random((110, 4)); e_ = V((s * .50, -.05, lv + .05)); P = []
            for g_ in G:
                v = (g_[0] + t * 1.5) % 1
                if v < flow + .02 or flow > .9: P.append((m_.x + (e_.x - m_.x) * (v ** .8) + (g_[1] - .5) * .16 * (1 + v), m_.y + (e_.y - m_.y) * v + (g_[2] - .5) * .15, m_.z + (e_.z - m_.z) * (v * v * .75 + v * .25)))
            dots(f"gr{s}", P, .020 + .022 * G[:len(P), 3], c, 6, 4)
        return dict(a=dict(a=V((-.70, -.3, .72)), b=V((.70, -.3, .72)), mid=V((0, -.4, lv + .05)), head=q["head"]))
    return loop(n, b, CE, a={}, amb=.26, sun=(.6, -.9, .85))
MR = 1.02; ZB, ZT = -1.55, 1.75
def motor(body="xwh", noz=True, top=True):
    """고체 로켓 통(앞쪽이 잘림) + 노즐"""
    po = [(.42, ZB - .22), (.80, ZB - .12), (1.12, ZB + .06), (1.16, ZB + .3), (1.16, ZT - .1)] + ([(1.05, ZT + .22), (.62, ZT + .42), (.02, ZT + .48)] if top else [(1.16, ZT + .3)] * 3); pi_ = [(.36, ZB - .16), (.76, ZB - .04), (1.02, ZB + .12), (1.06, ZB + .3), (1.06, ZT - .1)] + ([(.95, ZT + .16), (.56, ZT + .33), (.02, ZT + .38)] if top else [(1.06, ZT + .3)] * 3); shell("mt", I4, po, pi_, body, "xgr", "sec", -14, 194, 56)
    for z in (ZB + .32, ZT - .16): shell(f"mr{z}", I4, [(1.16, z - .06), (1.21, z - .04), (1.21, z + .04), (1.16, z + .06)], [(1.15, z - .06)] * 4, "xgr", "xgr", "sec", -14, 194, 50); dots(f"mb{z}", [(1.215 * math.cos(R(a)), 1.215 * math.sin(R(a)), z) for a in range(-12, 194, 8)], .026, "steel", 6, 4)
    if noz: q = [(.36, ZB - .16), (.22, ZB - .36), (.24, ZB - .44), (.42, ZB - .78), (.56, ZB - 1.15)]; shell("mn", I4, [(r + .07, z) for r, z in q], q, "gun", "xgr", "sec", -14, 194, 40)
def grain(ri, c="prop", zt=ZT - .16, cut=(-9, 189), wob=0.0, seed=3, speck=True):
    """꽉 찬 고체 추진제: 가운데 구멍 반지름 ri. 잘린 면에 파랑·노랑 알갱이가 박혀 있다"""
    if ri > 1.03: return
    zs = np.linspace(ZB + .13, zt, 16); w = lambda z: ri + wob * (.5 * math.sin(z * 9 + seed) + .5 * math.sin(z * 17 + seed * 2)); R_ = lambda z: 1.05 if z > ZB + .3 else 1.0
    shell("gr", I4, [(R_(z), z) for z in zs], [(min(R_(z) - .005, max(.02, w(z))), z) for z in zs], c, "hot" if wob else c, c, *cut, 44)
    if speck:
        rn = np.random.default_rng(11); P = [[], []]
        for k in range(230):
            r, z, s = rn.uniform(.06, 1.0), rn.uniform(ZB + .2, ZT - .22), rn.choice((-1, 1)); a = R(cut[0] if s > 0 else cut[1])
            if r > ri + .05 + wob and z < zt - .04: P[k % 2].append((r * math.cos(a), r * math.sin(a) - .004, z))
        dots("sp0", P[0], .026, "lox", 6, 4); dots("sp1", P[1], .026, "ker", 6, 4)
CF = ((.3, -8.4, .55), (0, 0, .30), 52)
def s_f(n=30):
    """섞은 반죽을 로켓 통에 부으면 차올라 굳어 한 덩어리가 된다"""
    hall(); motor(top=False); bx("fl", T3(0, .8, -3.05), (4, 2, .08), "cnc", .02); [rod(f"lg{s}{y}", (s * 1.25, y, -3), (s * 1.18, y, ZB + .3), .08, "mustard") for s in (-1, 1) for y in (-.1, 1.4)]; bx("lgb", T3(0, 1.45, ZB + .3), (1.4, .08, .09), "mustard", .02)
    bx("lgl", T3(-1.75, 1.2, .2), (.12, .12, 3.2), "mustard", .02); bx("lgr", T3(1.75, 1.2, .2), (.12, .12, 3.2), "mustard", .02)
    lathe("hop", T3(0, .25, 2.5), [(.16, -.35), (.20, -.30), (.75, .5), (.80, .5), (.80, .56), (.70, .52), (.15, -.25)], "steel", 40)
    def b(p, i):
        t = i / 12; u = seg(t, 0, 1.45); lv = ZB + .2 + (ZT - .16 - ZB - .2) * (1 - (1 - u) ** 1.4); rod("cr", (0, 0, ZB - .5), (0, 0, 2.2 + 3 * ease(seg(t, 1.75, 2.4))), .20, "steel", None, 24) if t < 2.3 else None; z = lambda dx, dy: 0
        grain(.21, zt=lv)
        if u < 1:                                                                             # 흘러내리는 반죽과 물결치는 윗면
            tube("pr", [(.02 * math.sin(k * .7 + t * 9), .25 - .10 * min(1, k / 5), 2.2 - (2.2 - lv) * k / 13) for k in range(14)], [.15 - .003 * k + .012 * math.sin(k * 1.3 - t * 16) for k in range(13)] + [.24], "prop", 12); pond("pt", 0, 0, 1.04, lambda dx, dy: lv + .015 + .05 * math.sin(math.hypot(dx, dy) * 11 - t * 14) * math.exp(-1.2 * math.hypot(dx, dy)), "prop"); rn = np.random.default_rng(i); G = np.random.default_rng(4).random((50, 3)); P = [((g[0] - .5) * .24, .16 + (g[1] - .5) * .2 - .10, lv + (2.2 - lv) * ((g[2] - t * 1.6) % 1)) for g in G]; dots("pa", P[::2], .026, "lox", 6, 4); dots("pb", P[1::2], .026, "ker", 6, 4)
        return dict(a=dict(mid=V((.62, -.15, .1)), top=V((0, 0, lv)), hole=V((0, 0, .4)), body=V((-1.16, -.2, .6))))
    return loop(n, b, CF, a={}, amb=.26, sun=(.75, -1, .7))

# ---------------- 샷 g: 밸브로 끄고 켜기 ----------------
CG = ((.6, -7.6, .60), (0, 0, .06), 38); VT = ((.0, .30), (1.35, 1.75), (2.75, 3.15))            # 열림 → 닫힘(1.35초) → 다시 열림(2.75초)
def gvalve(t): return 1 - ease(seg(t, *VT[1])) + ease(seg(t, *VT[2]))
def s_g(n=54):
    """손잡이가 돌아 밸브가 닫히면 불이 꺼지고, 열리면 다시 붙는다"""
    G0 = -5.2; turf(40, 6, G0); HZG = HZ(((CG[0][0], CG[0][1], CG[0][2]), CG[1])); [LD.pine(x, y, G0, h, 60 + i, "canopy2") for i, (x, y, h) in enumerate(((-6.5, 16, 8), (-3.6, 19, 9), (4.4, 17, 8.4), (7.4, 15, 7.6), (.2, 23, 9), (-10, 20, 9), (10, 20, 9)))]
    for s in (-1, 1): bx(f"co{s}", T3(s * 2.2, 1.1, -1.2), (.30, .30, 4.6), "cnc", .03); [bx(f"cb{s}{k}", T3(s * 2.2, .79, -4 + k * 1.1), (.31, .015, .03), "xgr", 0) for k in range(8)]
    for z in (.95, 2.05): bx(f"bm{z}", T3(0, 1.0, z), (2.4, .18, .16), "mustard", .03); dots(f"bmd{z}", [(x, .80, z + q) for x in np.arange(-1.8, 1.9, .3) for q in (-.09, .09)], .025, "gun", 6, 4)
    for k in (-1, 1): rod(f"dg{k}", (k * 2.1, 1.0, 2.5), (k * .4, .9, 1.1), .06, "mustard")
    for i in range(4): bx(f"tr{i}", T3(0, 2.2 + i * .6, G0 + .12), (2.2, .28, .1), "cnc", .02)
    M = I4; prof = [(.30, 1.10), (.42, 1.00), (.47, .82), (.45, .34), (.34, .16), (.23, .02), (.24, -.05), (.38, -.28), (.54, -.60), (.64, -.86), (.69, -1.06)]; lathe("en", M, prof, "copper", 48); lathe("eni", M, [(r * .94, z) for r, z in prof[6:]][::-1], "gun", 48)
    for j, z in enumerate((.86, .62, .38, -.25, -.46, -.68, -.88, -1.04)): r = float(np.interp(-z, [-q for _, q in prof], [q for q, _ in prof])); lathe(f"er{j}", M, [(r, z - .045), (r + .05, z - .03), (r + .05, z + .03), (r, z + .045)], "steel", 48)
    for j in range(30): a = 2 * pi * j / 30; tube(f"et{j}", [((r + .012) * math.cos(a), (r + .012) * math.sin(a), z) for r, z in prof[6:]], .020, "copper", 5)
    for s, c in ((-1, "xbl"), (1, "brass")):
        P = curve([(s * 1.12, 0, 4.0), (s * 1.12, 0, 2.0), (s * 1.12, 0, .8), (s * 1.12, 0, .22), (s * .98, 0, -.06), (s * .74, 0, -.02), (s * .58, 0, .30), (s * .38, 0, .56)], 30); tube(f"pp{s}", P, .17, c, 16)
        for z in (1.30, .20): lathe(f"pf{s}{z}", T3(s * 1.12, 0, z), [(.17, -.06), (.27, -.06), (.27, .06), (.17, .06)], "steel", 24); ringbolts(f"pfb{s}{z}", T3(s * 1.12, 0, z), .225, -.065, 10, .022, "gun")
        nets(f"vb{s}", lambda p, s=s: smin(np.linalg.norm(p - np.array([s * 1.12, 0, 0.75]), axis=-1) - .33, cone(p, (s * 1.12, 0, .28), (s * 1.12, 0, 1.23), .21, .21), .08), (s * 1.12 - .45, -.45, .15), (s * 1.12 + .45, .45, 1.35), "steel", .035); rod(f"vs{s}", (s * 1.12, -.25, 0.75), (s * 1.12, -.52, 0.75), .09, "gun", None, 14)
    H_ = []
    for s in (-1, 1):
        with Grp() as g: lathe(f"hub{s}", E(90, 0, 0), [(.01, -.05), (.13, -.05), (.13, .05), (.01, .05)], "gun", 18); bx(f"hd{s}", T3(0, 0, .26), (.065, .045, .30), "red", .03); nets(f"hk{s}", lambda p: cone(p, (0, 0, .42), (0, 0, .62), .085, .095), (-.12, -.12, .3), (.12, .12, .74), "red", .02); bx(f"hw{s}", T3(0, -.05, .22), (.018, .01, .16), "xwh", 0)
        H_.append((s, g))
    Lp = Grp()
    def b(p, i):
        t = i / 12; o = gvalve(t); k = -o * 0 + (1 - o)
        for s, g in H_: g.set(T3(s * 1.12, -.56, .75) @ E(0, -90 * k * s, 0))
        return dict(a=dict(vl=V((-1.12, -.5, .75)), vr=V((1.12, -.5, .75)), ex=V((0, 0, -1.06)), exl=V((-.69, 0, -1.06)), exr=V((.69, 0, -1.06)), gnd=V((0, .5, G0))))
    return loop(n, b, CG, a=dict(hz=HZG), amb=.18)

# ---------------- 샷 h: 고체는 끝까지 탄다 ----------------
def hburn(t): return min(1.0, seg(t, .25, 3.25))
def s_h(n=50):
    """가운데 구멍부터 타 들어가 덩어리가 얇아지고, 다 타면 불이 잦아든다"""
    G0 = -6.2; turf(40, 9, G0); [LD.pine(x, y, G0, h, 80 + i, "canopy2") for i, (x, y, h) in enumerate(((-7, 17, 8), (-4.4, 20, 9), (4.4, 18, 9), (7.4, 16, 8), (0, 24, 9)))]; motor("cream")
    for s in (-1, 1): bx(f"co{s}", T3(s * 2.0, 1.0, -1.4), (.22, .22, 4.8), "mustard", .03); [bx(f"cm{s}{z}", T3(s * 1.5, .55, z), (.42, .10, .10), "xgr", .02) for z in (-1.1, .1, 1.3)]; [rod(f"cx{s}{k}", (s * 2.2, 1.2, -4 + k * 1.2), (s * 1.8, .8, -2.8 + k * 1.2), .04, "mustard") for k in range(6)]
    bx("cbm", T3(0, 1.1, 2.55), (2.4, .2, .18), "mustard", .03)
    def b(p, i):
        t = i / 12; u = hburn(t); ri = .20 + .87 * u; grain(ri, wob=.030 if t > .2 and u < 1 else 0.0, seed=t * 5)
        if u > .97: dots("em", [(1.03 * math.cos(q), 1.03 * math.sin(q), z) for q, z in zip(np.random.default_rng(2).uniform(.1, 3.0, 40), np.random.default_rng(8).uniform(-1.3, 1.5, 40))], .02 + .03 * np.random.default_rng(6).random(40) * (1 - seg(t, 3.3, 4.1)), "hot", 6, 4)
        return dict(a=dict(core=V((0, -.1, .1)), top=V((0, -.1, 1.45)), bot=V((0, -.1, ZB - .1)), ex=V((0, 0, ZB - 1.15)), exl=V((-.56, 0, ZB - 1.15)), exr=V((.56, 0, ZB - 1.15)), face=V((.5 * (ri + 1.05), -.2, .3)), edge=V((ri, -.1, .3))))
    CH = ((.45, -8.6, .05), (0, 0, -.72), 42); return loop(n, b, CH, a=dict(hz=HZ(CH)), amb=.20)

# ---------------- 샷 i: 나로호는 어느 쪽? ----------------
def naro1(M, c="xwh", tag=""):
    """나로호 1단(개략): 큰 노즐 하나, r1.45, 25.8m"""
    g = c == "shade"; q = lambda k: "shade" if g else k; nozzle("n1z" + tag, M @ T3(0, 0, 1.9), 1.9, .5, 1.05, q("steel")); lathe("n1" + tag, M, [(.02, 1.9), (1.40, 1.9), (1.45, 2.0), (1.45, 23.6), (1.45, 24.6), (1.08, 25.8), (.02, 25.8)], c, 56)
    for z, k in ((2.3, "xgr"), (6.4, "xgr"), (12.5, "xgr"), (13.0, "xbl"), (19.0, "xgr"), (23.6, "xgr"), (24.5, "xbl")): lathe(f"n1r{z}{tag}", M, [(1.45, z - .12), (1.49, z - .10), (1.49, z + .10), (1.45, z + .12)], q(k), 56)
    for a in (-70, 20, 110, 200): bx(f"n1d{a}{tag}", M @ E(0, 0, a) @ T3(1.50, 0, 12), (.07, .13, 9.5), q("xgr"), .02); bx(f"n1f{a}{tag}", M @ E(0, 0, a + 45) @ T3(1.75, 0, 2.5), (.34, .06, .55), q("xgr"), .02)
    ringbolts("n1b" + tag, M, 1.47, 23.9, 40, .045, q("steel"))
def naro2(M, c="xwh", tag="", cut=False):
    """나로호 2단(개략): r1.0, 7.7m(뾰족한 앞끝 포함). M의 z=0이 1단과 만나는 곳"""
    g = c == "shade"; q = lambda k: "shade" if g else k
    lathe("n2" + tag, M, [(1.0, 0 if not cut else 2.6), (1.0, 3.6), (1.0, 5.0), (.86, 6.0), (.56, 7.0), (.24, 7.6), (.02, 7.75)], c, 48)
    for z, k in ((.15, "xgr"), (3.0, "xgr"), (3.4, "red"), (5.0, "xgr")):
        if not cut or z > 2.6: lathe(f"n2r{z}{tag}", M, [(1.0, z - .09), (1.035, z - .07), (1.035, z + .07), (1.0, z + .09)], q(k), 48)
    ringbolts("n2b" + tag, M, 1.02, 2.85, 34, .035, q("steel"))
CI = ((6.5, -12, 50), (-.4, 0, 26.9), 33)
def s_i(n=42):
    """높은 데서 내려다본 발사대의 나로호: 그림자 같은 몸에서 1단과 2단이 번갈아 밝아진다"""
    pad(7, False); [LD.pine(x, y, -.2, h, 90 + i, "canopy2") for i, (x, y, h) in enumerate(((-17, 12, 8), (-14, 20, 9), (15, 22, 9), (19, 16, 8), (4, 26, 9), (-6, 27, 9), (10, 28, 8), (22, 8, 8), (-20, 4, 8), (17, -5, 7), (-15, -6, 8)))]
    for x in range(3): bx(f"rb{x}", T3(11 + x * 3.2, 9, 1.1), (1.4, 1.8, 1.1), "cnc", .04); bx(f"rr{x}", T3(11 + x * 3.2, 9, 2.28), (1.5, 1.9, .10), ("roofb", "red", "roofb")[x], .03)
    lattice("er", -3.5, 1.2, .95, 30, 2.5, "xgr"); [tube(f"eh{k}", [(-2.5 + .16 * k, .15 - .1 * k, 1 + z) for z in np.linspace(0, 28, 30)], .085, "xbl", 7) for k in range(4)]; [bx(f"ea{z}", T3(-2.0, .4, z), (.75, .18, .16), "mustard", .03) for z in (8, 16, 24.6, 29.5)]
    M1, M2 = T3(0, 0, .6), T3(0, 0, 26.4); G = {}
    for nm, fn, M in (("1", naro1, M1), ("2", naro2, M2)):
        for c in ("xwh", "shade"):
            with Grp() as g: fn(M, c, c[0])
            G[nm, c] = g
    def f(i):
        t = i / 12; on = None if t < .55 else ("1", "2")[int((t - .55) / .48) % 2]
        for (nm, c), g in G.items(): g.show((c == "xwh") == (nm == on))
        a = -.10 + .20 * ease(t / 3.5); c = (CI[0][0] * math.cos(a) - CI[0][1] * math.sin(a), CI[0][0] * math.sin(a) + CI[0][1] * math.cos(a), CI[0][2] - 1.5 * t / 3.5); return dict(cam=(c, CI[1], CI[2]), a=dict(s1=V((1.4, -.6, 17)), s2=V((.9, -.5, 29.5)), s1b=V((0, 0, 8)), tip=V((0, 0, 34)), hz=HZ((c, CI[1]))))
    return dict(cam=CI, n=n, anim=f, a={})

# ---------------- 샷 j: 1단이 떨어지고 2단 고체에 불 ----------------
def s_j(n=54):
    """불을 뿜는 1단 꽁무니에서 몸통을 훑고 올라가 → 1단이 뒤로 떨어짐 → 다가가면 2단 속 고체 덩어리에 불이 붙는다"""
    q = [(.24, .62), (.15, .44), (.16, .38), (.34, .12), (.50, -.30)]
    with Grp() as g1: naro1(I4)
    with Grp() as g2:
        naro2(I4, cut=True); po = [(.38, .60), (.80, .70), (1.0, .95), (1.0, 2.6)]; shell("k", I4, po, [(.30, .66), (.74, .78), (.92, 1.0), (.92, 2.6)], "xwh", "xgr", "sec", -14, 194, 44); shell("kn", I4, [(r + .06, z) for r, z in q], q, "gun", "xgr", "sec", -14, 194, 36); shell("kr", I4, [(1.0, .98), (1.035, 1.0), (1.035, 1.12), (1.0, 1.14)], [(.99, .98)] * 4, "xgr", "xgr", "sec", -14, 194, 40)
    with Grp() as gs: shell("ks", I4, [(1.0, 0.0), (1.0, 2.62)], [(.94, 0.0), (.94, 2.62)], "xwh", "xgr", "sec", 0, 360, 44); [lathe(f"kq{z}", I4, [(1.0, z - .08), (1.035, z - .06), (1.035, z + .06), (1.0, z + .08)], "xgr", 44) for z in (.12, 1.4, 2.5)]     # 2단 아래 덮개(1단과 함께 떨어진다)
    TL = E(0, 16, 0)
    def b(p, i):
        t = i / 12; s = max(0, t - 1.25); d = 1.2 * s + 5.0 * s * s; sp = 1.0 * ease(seg(t, 1.9, 2.8)); g2.set(TL @ T3(.02 * math.sin(i * 2.1), 0, 0)); g1.set(TL @ T3(-.28 * s * s, 0, -25.8 - d) @ E(0, -7 * s * s, 0)); gs.set(TL @ T3(-.28 * s * s, 0, -d) @ E(0, -7 * s * s, 0)); g1.show(d < 60); gs.show(d < 60)
        ri = .16 + .16 * seg(t, 2.6, 4.5); zs = np.linspace(.86, 2.5, 10); shell("g", TL, [(.90 if z > 1.0 else .82, z) for z in zs], [(ri + (.018 * math.sin(z * 14 + t * 9) if t > 2.6 else 0), z) for z in zs], "prop", "hot" if t > 2.6 else "prop", "prop", -9, 189, 40); rn = np.random.default_rng(5); P = [[], []]
        for k in range(120):
            r, z, w = rn.uniform(.2, .86), rn.uniform(.95, 2.42), rn.choice((-1, 1)); a = R(-9 if w > 0 else 189)
            if r > ri + .05: P[k % 2].append(tuple(TL @ V((r * math.cos(a), r * math.sin(a) - .004, z))))
        dots("s0", P[0], .026, "lox", 6, 4); dots("s1", P[1], .026, "ker", 6, 4); u = ease(seg(t, 1.35, 2.55)); v = ease(seg(t, .62, 1.30)); W_ = lambda *v: TL @ V(v)
        cam = (mix(mix((-1.5, -29, -28.0), (6, -31, -2.0), v), (1.0, -10.4, 1.5), u), mix(mix(tuple(W_(.6, 0, -24.6)), (-.6, 0, 1.9), v), tuple(W_(-.02, 0, 1.55)), u), 40); M1 = TL @ T3(-.28 * s * s, 0, -25.8 - d) @ E(0, -7 * s * s, 0)
        return dict(cam=cam, a=dict(e1=M1 @ V((0, 0, 0)), e1u=M1 @ V((0, 0, 3)), s1=M1 @ V((1.3, -.6, 20)), sep=W_(0, 0, 0), ex=W_(0, 0, -.30), exu=W_(0, 0, 1), exl=W_(-.5, 0, -.3), exr=W_(.5, 0, -.3), core=W_(0, -.1, 1.6), blk=W_(.6, -.2, 1.7), nose=W_(0, 0, 7.6), hz=V((0, 90000, -30000))))
    return loop(n, b, ((6, -31, -6.5), (-2, 0, -4), 40), a={}, amb=.22, sun=(1, -.8, .55))
SHOTS = dict(a=s_a, b=s_b, c=s_c, d=s_d, e=s_e, f=s_f, g=s_g, h=s_h, i=s_i, j=s_j, k=s_k)
if __name__ == "__main__": main(SHOTS)
