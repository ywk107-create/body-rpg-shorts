"""MD152 세운 항공모함·N서울타워·남산 3D. 1단위 = 10m. 배 333m(33.285)·탑 236.7m(23.67)·꼭대기 해발 479.7m(산 24.3 + 탑 23.67)를 같은 눈금으로 만든다. z=0 = 바다 높이.
모양은 공개 사진 기준 개략(함명·번호·깃발·부대 표식 없음). 산은 숲이 있는 언덕으로 단순하게.
샷: a(배가 일어섬 53) b(줄자로 배 재기 60) c(타워 재기 60) d(나란히 60) e(꼭대기 비교 60) f(타워 발밑 60, 물 없음) g(남산이 솟음 68) h(눕고 축구장 60) i(산 위의 배 33) j(다시 바다로 27)
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_stand.py 샷,샷 out/MD152/px3 [장 번호]"""
from assets_px_people import *
import assets_px_land as LD
from px_stand_mat import NM
import px_gen_mat as GMT
S.M.update({k: c for k, (c, _) in {**GMT.GM, **NM}.items()})
HZ = lambda cam: (lambda a, b: V((a.x + (b.x - a.x) * 9000, a.y + (b.y - a.y) * 9000, 0)))(V(cam[0]), V(cam[1]))
class Grp:
    def __enter__(s): s.b = set(bpy.data.objects); return s
    def __exit__(s, *e):
        bpy.context.view_layer.update(); s.o = [(o, o.matrix_world.copy()) for o in bpy.data.objects if o not in s.b]
        for o, _ in s.o: o["keep_"] = 1
    def set(s, M):
        for o, w in s.o: o.matrix_world = M @ w
    def show(s, on=True):
        for o, _ in s.o: o.hide_render = not on
def clip(near=6.0): bpy.context.scene.camera.data.clip_start = near
L_ = 33.285; F = 15
def back(u, s=1.7): u = max(0, min(1, u)) - 1; return u * u * ((s + 1) * u + s) + 1
def seg(t, a, b): return max(0, min(1, (t - a) / (b - a)))
def sea(): mesh("water", [(-3000, -400, 0), (3000, -400, 0), (3000, 6000, 0), (-3000, 6000, 0)], [(0, 1, 2, 3)], "water")

# ---------------- 배 ----------------
def stem(z): return 31.7 + .72 * max(0, z) ** .8 + (.35 * max(0, -z - .55) if z < -.55 else 0)                 # 뱃머리 앞선(위로 갈수록 앞으로)
def hb(x, z):
    """선체 반폭"""
    e = stem(z); u = seg(z, -1.13, 2.0); ln = 12.5 - 2.5 * u; q = seg(x, e - ln, e); b = 2.05 * (.72 if z < -1.1 else .93 if z < -.9 else 1.0) * (1 - q ** (1.55 + 1.5 * u)); r = seg(x, 1.0, 9.0); return b * ((.80 if z >= 0 else .42 + .3 * seg(z, -1.13, 0)) * (1 - r) + r) if r < 1 else b
def strip(nm, zs, c, x0=1.0, n=44, off=0.0):
    for s in (-1, 1):
        vs = []
        for z in zs:
            e = stem(z); a = x0 - .45 * max(0, z) * .5
            for i in range(n + 1): u = i / n; x = a + (e - a) * (1 - (1 - u) ** 1.35); vs.append((x, s * (hb(x, z) + (off if i < n else 0)), z))
        m_ = n + 1; fs = [(j * m_ + i, j * m_ + i + 1, (j + 1) * m_ + i + 1, (j + 1) * m_ + i) for j in range(len(zs) - 1) for i in range(n)]; mesh(f"{nm}{s}", vs, fs if s < 0 else [f[::-1] for f in fs], c, True)
OUT = [(33.285, -1.15), (32.5, -1.72), (28.2, -2.15), (26.6, -2.9), (25.6, -3.45), (8.6, -3.66), (6.4, -3.3), (3.6, -2.45), (.15, -2.25), (.15, 2.25), (4.0, 2.7), (7.8, 3.5), (12.0, 4.0), (21.4, 4.0), (22.6, 3.3), (24.6, 2.5), (28.0, 2.0), (32.5, 1.72), (33.285, 1.15)]
DZ = 2.0
def flat(nm, Q, z, c): return mesh(nm, [(x, y, z) for q in Q for x, y in q], [tuple(range(4 * i, 4 * i + 4)) for i in range(len(Q))], c)
def line(a, b, w):
    a, b = V((*a, 0)), V((*b, 0)); d = (b - a).normalized(); n = V((-d.y, d.x, 0)) * w / 2; return [((a - n).x, (a - n).y), ((b - n).x, (b - n).y), ((b + n).x, (b + n).y), ((a + n).x, (a + n).y)]
def dash(a, b, w, on, off):
    a_, b_ = V((*a, 0)), V((*b, 0)); D = (b_ - a_).length; d = (b_ - a_) / D; r = []; k = 0.0
    while k + on < D: r.append(line(tuple((a_ + d * k)[:2]), tuple((a_ + d * (k + on))[:2]), w)); k += on + off
    return r
def jet(i, x, y, yaw, k=1.0):
    M = T3(x, y, DZ + .2) @ E(0, 0, yaw) @ Matrix.Scale(k, 4); W = lambda *v: M @ V(v)
    rod(f"jf{i}", W(-.75, 0, .08), W(.35, 0, .08), .13 * k, "jet"); rod(f"jn{i}", W(.35, 0, .08), W(1.0, 0, .05), .13 * k, "jet", .01); rod(f"jc{i}", W(.1, 0, .2), W(.45, 0, .16), .07 * k, "glass", .03 * k)
    P_ = [(.25, .1), (-.35, .68), (-.6, .68), (-.55, .1)]
    for s in (-1, 1): q = [W(a, s * b, .08) for a, b in P_] + [W(a, s * b, .14) for a, b in P_]; mesh(f"jw{i}{s}", q, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 2, 1, 0)], "jet"); q = [W(-.45, s * .14, .14), W(-.8, s * .14, .14), W(-.95, s * .26, .55), (W(-.72, s * .26, .55))]; mesh(f"jt{i}{s}", q + [p + (M.to_3x3() @ V((0, s * .05, 0))) for p in q], [(0, 1, 2, 3), (4, 7, 6, 5), (0, 3, 7, 4), (1, 5, 6, 2)], "hgr")
def ship():
    with Grp() as g:
        strip("hb", (-1.13, -1.0, -.75, -.4, 0), "afr"); strip("bt", (0, .14), "gun", off=.004); strip("hu", (.14, .5, .9, 1.3, 1.6), "hgr"); strip("hs", (.93, .98), "steel", off=.012, n=30)
        mesh("bot", [(x, s * hb(x, -1.13), -1.13) for x in np.linspace(1, 31.6, 30) for s in (-1, 1)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(29)], "afr")
        zs = (-1.13, -.75, 0, .5, 1.0, 1.6); q = [(1.0 - .225 * max(0, z), s * hb(1, z), z) for s in (-1, 1) for z in (zs if s < 0 else zs[::-1])]; mesh("tr", q, [tuple(range(len(q)))], "hgr"); bx("trd", T3(.72, 0, 1.15), (.06, 1.1, .28), "gun", 0); [bx(f"trw{k}", T3(.70, -.9 + .45 * k, 1.15), (.07, .03, .28), "hgr", 0) for k in range(5)]
        for s in (-1, 1):                                                                              # 방향타·프로펠러
            bx(f"rd{s}", T3(1.2, s * .75, -.95), (.32, .05, .42), "afr", .02)
            for k, y in enumerate((.75, 1.45)): rod(f"ps{s}{k}", (1.75, s * y, -.98), (5, s * y * .9, -.9), .06, "steel"); rod(f"pp{s}{k}", (1.60, s * y, -.98), (1.72, s * y, -.98), .30, "copper", None, 5)
        n = len(OUT); top = [(x, y, DZ) for x, y in OUT]; low = [(x, y, DZ - .16) for x, y in OUT]; inn = [(min(x, 32.1) if x > 32 else max(x, .85), math.copysign(min(abs(y), hb(min(max(x, 1.0), 31.9), 1.25)), y), 1.22) for x, y in OUT]
        mesh("dk", top, [tuple(range(n))[::-1]], "dkg"); sd = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]; mesh("de", top + low, sd, "jet"); mesh("sp", low + inn, sd, "hgr")
        A0, A1 = (.7, -.9), (22.2, 2.35); B_ = lambda o: (lambda d: [(a[0] + d.x * o, a[1] + d.y * o) for a in (A0, A1)])(V((-(A1[1] - A0[1]), A1[0] - A0[0], 0)).normalized())
        z = DZ + .035; flat("ln", [line(*B_(o), .10) for o in (-1.28, 1.28)] + [line((.9, -2.0), (.9, 1.95), .10)], z, "mkw"); flat("lc", dash(A0, A1, .13, .9, .55), z, "mky"); flat("lx", [line(*[tuple(p) for p in ((3.2 + .55 * k, -1.72 + .085 * k), (3.2 + .55 * k - .3, 1.05 + .085 * k))], .035) for k in range(4)], z + .01, "gun")
        flat("ct", [line((21.8, -1.05), (32.7, -.72), .16), line((22.6, .95), (32.7, .70), .16)], z, "steel"); flat("cs", [line((21.8, -1.05), (32.7, -.72), .045), line((22.6, .95), (32.7, .70), .045)], z + .02, "gun"); flat("cy", dash((22.0, -.05), (32.8, 0), .07, .5, .4), z, "mkw")
        flat("bw", [line((32.55, -1.25), (32.55, 1.25), .10)], z, "mkw"); flat("fl", dash((23.0, -1.95), (6.2, -2.32), .08, .4, .4), z, "mrd")
        for k, (x, s) in enumerate(((22.6, -1), (18.4, -1), (7.6, -1), (6.6, 1))): y = (3.42 if x > 8 else 3.35) if s < 0 else 2.85; y0, y1 = s * (y - 1.35), s * y; flat(f"el{k}", [line((x - 1.05, y0), (x + 1.05, y0), .05), line((x - 1.05, y1), (x + 1.05, y1), .05), line((x - 1.05, y0), (x - 1.05, y1), .05), line((x + 1.05, y0), (x + 1.05, y1), .05)], z, "jet"); bx(f"ed{k}", T3(x, s * (hb(x, 1) + .03), 1.05), (1.0, .05, .34), "gun", 0)
        rn = random.Random(4); flat("st", [line((x, y), (x + rn.uniform(.5, 2.2), y + .12 * rn.uniform(-1, 1)), rn.uniform(.05, .16)) for _ in range(46) for x, y in ((rn.uniform(1.5, 29), rn.uniform(-1.6, 1.6)),)], DZ + .02, "asph")
        B = lambda nm, a, b, z0, z1, w, c="hgr", y=-2.95: bx("is" + nm, T3((a + b) / 2, y, DZ + (z0 + z1) / 2), ((b - a) / 2, w / 2, (z1 - z0) / 2), c, .03 if w > .2 else 0)
        B("0", 11.0, 14.6, 0, .75, .95); B("1", 11.3, 14.4, .75, 1.15, 1.15, "jet"); B("2", 11.9, 14.3, 1.15, 1.6, 1.25); B("3", 12.3, 14.1, 1.6, 1.95, 1.1, "jet"); B("g2", 11.86, 14.36, 1.33, 1.5, 1.30, "glass"); B("g3", 12.26, 14.16, 1.72, 1.86, 1.15, "glass"); B("r1", 11.2, 14.5, 1.13, 1.18, 1.3, "mkw"); B("r2", 11.8, 14.45, 1.58, 1.63, 1.4, "mkw"); [B(f"d{k}", 11.3 + .7 * k, 11.5 + .7 * k, .04, .34, .99, "gun") for k in range(5)]
        rod("ma", (12.9, -2.95, DZ + 1.9), (12.9, -2.95, DZ + 4.2), .13, "jet", .05); [rod(f"my{k}", (12.9, -2.95 - w, DZ + h), (12.9, -2.95 + w, DZ + h), .045, "steel") for k, (h, w) in enumerate(((2.7, .62), (3.2, .8), (3.7, .42)))]; bx("mr", T3(12.6, -2.95, DZ + 2.95), (.06, .5, .24), "pod", 0); bx("mr2", T3(13.7, -2.95, DZ + 2.3), (.10, .48, .30), "gun", 0); rod("rd", (11.9, -2.95, DZ + 1.6), (11.9, -2.95, DZ + 2.0), .26, "mkw", .16, 12); B("4", 9.4, 10.2, 0, .5, .7); rod("m2", (9.8, -2.95, DZ + .5), (9.8, -2.95, DZ + 2.1), .10, "steel", .05); bx("mr3", T3(9.8, -2.95, DZ + 2.1), (.08, .42, .22), "pod", 0)
        for i, (x, y, a) in enumerate(((27.6, -1.35, 62), (25.6, -2.05, 62), (20.6, -2.6, 118), (16.4, -2.7, 118), (6.0, -2.3, 130), (4.4, -1.95, 130), (10.0, 3.1, -62), (30.0, -1.1, 62))): jet(i, x, y, a, .92)
        [bx(f"tk{k}", T3(x, y, DZ + .09), (.17, .10, .08), "mky", .02) for k, (x, y) in enumerate(((18.0, -2.0), (24.2, -1.3), (8.6, -2.6)))]
        for s in (-1, 1): [bx(f"cw{s}{k}", T3(x, s * (hb(x, 1.3) + .10), 1.42), (.75, .16, .05), "steel", 0) for k, x in enumerate(np.arange(4, 29, 2.6))]; rod(f"an{s}", (30.6, s * 1.0, 1.0), (30.9, s * .72, .55), .10, "gun", .14)
    return g
def stand(th, x=0, y=0, yaw=65, z=0.0, lean=0.0, k=1.0):
    """배꼬리를 축으로 th도 일으킨 자리(0=바다에 뜬 채, 90=선 채). 배 원점 = 꼬리"""
    q = seg(th, 0, 90); return T3(x, y, z) @ E(0, 0, yaw) @ E(0, -th - lean, 0) @ T3(-.8 * q, 0, .9 * q) @ Matrix.Scale(k, 4)

# ---------------- 타워·산 ----------------
def disc(nm, z0, z1, r0, r1, c, n=24): return rod(nm, (0, 0, z0), (0, 0, z1), r0, c, r1, n)
def tower(slab=True):
    """N서울타워(개략): 흰 기둥 → 아래쪽 고리 → 짙은 전망대 → 빨강·흰색 철탑. 꼭대기 23.67"""
    with Grp() as g:
        if slab: bx("sl", T3(0, 0, -.12), (3.6, 2.8, .16), "conc2", .04); [bx(f"sr{k}", T3(0, 0, -.40 - .22 * k), (3.3 - .25 * k, 2.5 - .25 * k, .12), "stn", .03) for k in range(2)]
        bx("b0", T3(.2, .1, .85), (2.35, 1.5, .85), "conc2", .04); bx("b1", T3(-.2, .2, 1.95), (1.6, 1.15, .28), "twh", .04); disc("bc", 1.7, 2.45, 1.25, 1.05, "gmint")
        for z in (.42, .95, 1.45): bx(f"bg{z}", T3(.2, .1, z), (2.38, 1.53, .13), "pod", 0)
        [bx(f"bm{k}", T3(-1.95 + .54 * k, .1, .92), (.045, 1.56, .72), "twh", 0) for k in range(9)]; [rod(f"bf{k}", (-2.0 + .55 * k, -1.40, 1.7), (-2.0 + .55 * k, -1.40, 2.05), .03, "steel") for k in range(9)]; rod("bfr", (-2.0, -1.4, 2.03), (2.4, -1.4, 2.03), .03, "steel")
        disc("sh", 2.3, 9.7, .60, .55, "twh"); [disc(f"sj{k}", 2.9 + 1.12 * k, 2.95 + 1.12 * k, .615, .615, "hgr") for k in range(6)]
        for k, (z, r) in enumerate(((3.55, .92), (3.95, .82), (4.4, .92))): disc(f"rg{k}", z, z + .12, r, r, "twh"); disc(f"rs{k}", z + .12, z + .26, r * .9, r * .9, "pod")
        for k, (z0, z1, r0, r1, c) in enumerate(((9.5, 10.1, .8, 1.36, "pod"), (10.1, 10.28, 1.46, 1.46, "jet"), (10.28, 10.75, 1.38, 1.38, "glass"), (10.75, 10.92, 1.50, 1.50, "jet"), (10.92, 11.4, 1.42, 1.42, "pod"), (11.4, 11.56, 1.52, 1.52, "jet"), (11.56, 11.95, 1.36, 1.30, "glass"), (11.95, 12.1, 1.34, 1.34, "jet"), (12.1, 12.75, 1.05, 1.0, "pod"), (12.75, 12.88, 1.10, 1.10, "jet"), (12.88, 13.5, .82, .72, "pod"), (13.5, 13.62, .85, .85, "twh"))): disc(f"pd{k}", z0, z1, r0, r1, c, 28)
        for k in range(20): a = 6.283 * k / 20; [rod(f"pm{k}{z}", (r * math.cos(a), r * math.sin(a), z), (r * math.cos(a), r * math.sin(a), z + h), .028, "jet", verts=4) for z, h, r in ((10.28, .47, 1.40), (11.56, .39, 1.36))]
        H0, H1 = 13.6, 21.2; n = 13; wd = lambda z: .46 - .33 * seg(z, H0, H1)
        for k in range(n):
            z0, z1 = H0 + (H1 - H0) * k / n, H0 + (H1 - H0) * (k + 1) / n; c = "mrd" if (k // 2) % 2 == 0 else "mkw"; w0, w1 = wd(z0), wd(z1); C0, C1 = [[(sx * w, sy * w, z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for w, z in ((w0, z0), (w1, z1))]
            for q in range(4): rod(f"tl{k}{q}", C0[q], C1[q], .06, c, verts=5); rod(f"tx{k}{q}", C0[q], C1[(q + 1) % 4], .036, c, verts=4); rod(f"th{k}{q}", C1[q], C1[(q + 1) % 4], .036, c, verts=4)
            rod(f"tc{k}", (0, 0, z0), (0, 0, z1), .085, c, verts=6)
        for k, z in enumerate((14.6, 16.2, 17.9)): disc(f"tp{k}", z, z + .07, wd(z) + .2, wd(z) + .2, "steel", 12); [rod(f"td{k}{q}", (math.cos(q * 1.57 + .4) * (wd(z) + .12), math.sin(q * 1.57 + .4) * (wd(z) + .12), z + .3), (math.cos(q * 1.57 + .4) * (wd(z) + .30), math.sin(q * 1.57 + .4) * (wd(z) + .30), z + .3), .20, "mkw", .16, 10) for q in range(4)]
        for k, (z0, z1, c) in enumerate(((21.2, 21.8, "mrd"), (21.8, 22.4, "mkw"), (22.4, 23.0, "mrd"), (23.0, 23.67, "mkw"))): disc(f"tt{k}", z0, z1, .11 - .018 * k, .10 - .02 * k, c, 8)
        if slab: trees("tr", [(x, y, .02, h) for x, y, h in ((-3.1, -1.9, .75), (-2.6, -2.2, .6), (2.9, -2.1, .8), (3.2, -1.4, .62), (-3.2, -.9, .66), (3.1, .4, .8), (-3.0, .6, .72), (1.9, -2.3, .55))], 3)
    return g
def trees(nm, P_, seed=1, nn=1):
    """뾰족·둥근 나무 여러 그루. P_=[(x, y, z, 높이)] → 두 색 묶음 nn개씩"""
    rn = random.Random(seed); G_ = [([], [], c) for c in ("tre", "tre2") for _ in range(nn)]
    for x, y, z, h in P_:
        vs, fs, _ = G_[rn.randrange(len(G_))]
        for r, a, b in ((.36, .10, .62), (.27, .42, 1.0)):
            i = len(vs); n = 7; o = rn.uniform(0, 6); vs += [(x + r * h * rn.uniform(.8, 1.15) * math.cos(o + 6.283 * k / n), y + r * h * rn.uniform(.8, 1.15) * math.sin(o + 6.283 * k / n), z + a * h) for k in range(n)] + [(x, y, z + b * h)]; fs += [(i + k, i + (k + 1) % n, i + n) for k in range(n)]
    for k, (vs, fs, c) in enumerate(G_): vs and mesh(f"{nm}{k}", vs, fs, c)
MH = 24.3
def mz(x, y):
    """산 높이(꼭대기 평평, 원점 = 타워 자리)"""
    x, y = np.asarray(x, float), np.asarray(y, float); r = np.hypot(np.where(x < 0, x * .98, x * .52), y * .62); q = np.clip((r - 3.2) / 18.5, 0, 1); f = (1 - q * q * (3 - 2 * q)); return MH * f + (LD.fb(x * .13, y * .13, 5) - .5) * 9.0 * np.clip(r / 6 - .6, 0, 1) * np.clip(f * 5, 0, 1) - 3.0 * (1 - np.clip(f * 9, 0, 1))
def mountain(n=2100):
    with Grp() as g:
        def pick(x, y): h = mz(x, y); sl = np.hypot(mz(x + .3, y) - h, mz(x, y + .3) - h) / .3; k = LD.fb(x * .5, y * .5, 9); return np.where((sl > 1.75) & (k > .5), 2, np.where(k > .56, 1, 0))
        LD.ground(mz, (-28, 48), (-40, 36), (pick, ["tre2", "sol", "stn"]), 300, 240, "mt", 1.0); rn = random.Random(8); P_ = []
        while len(P_) < n:
            x, y = rn.uniform(-24, 34), rn.uniform(-33, 12); h = float(mz(x, y))
            if h > .5 and not (abs(x) < 3.4 and abs(y) < 2.7): P_.append((x, y, h - .1, rn.uniform(.8, 1.45)))
        trees("mtr", P_, 2, 16)
        for k in range(26):
            a = k / 25; x, y = -14 + 11 * a, -9.5 + 6.5 * a - 1.2 * math.sin(a * 9); b = (k + 1) / 25; x2, y2 = -14 + 11 * b, -9.5 + 6.5 * b - 1.2 * math.sin(b * 9); rod(f"wl{k}", (x, y, float(mz(x, y)) + .35), (x2, y2, float(mz(x2, y2)) + .35), .28, "conc2", verts=6)      # 성곽 느낌의 밝은 줄
    return g

# ---------------- 소품 ----------------
def tug():
    with Grp() as g:
        P_ = [(-1.5, .55), (1.0, .55), (1.7, 0), (1.0, -.55), (-1.5, -.55)]; n = 5; mesh("th", [(x, y * .8, -.2) for x, y in P_] + [(x * 1.05, y, .42) for x, y in P_], [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], "mrd")
        bx("tb", T3(-.1, 0, .72), (.62, .36, .32), "mkw", .03); bx("tw", T3(0, 0, 1.18), (.38, .32, .18), "glass", .02); bx("tr", T3(0, 0, 1.40), (.46, .40, .05), "mky", .01); rod("tf", (-.75, 0, .5), (-.75, 0, 1.45), .17, "gun", .15, 10); rod("tm", (.05, 0, 1.4), (.05, 0, 2.1), .03, "steel"); [rod(f"ty{s}{k}", (-1.1 + .7 * k, s * .56, .28), (-1.1 + .7 * k, s * .66, .28), .15, "gun", None, 10) for s in (-1, 1) for k in range(4)]
    return g
def buoy():
    with Grp() as g: rod("yb", (0, 0, -.3), (0, 0, .5), 1.0, "mrd", .95, 16); rod("yc", (0, 0, .5), (0, 0, .62), 1.05, "mkw", .9, 16); [rod(f"yl{k}", (.7 * math.cos(k * 1.571), .7 * math.sin(k * 1.571), .6), (.25 * math.cos(k * 1.571), .25 * math.sin(k * 1.571), 2.3), .07, "mky") for k in range(4)]; [rod(f"yr{z}", (0, 0, z), (0, 0, z + .08), r_, "mky", None, 12) for z, r_ in ((1.2, .56), (1.8, .40), (2.3, .34))]; rod("yt", (0, 0, 2.35), (0, 0, 2.75), .2, "mrd", .14, 10)
    return g
def heli():
    with Grp() as g: nets("hb_", lambda p: smin(ell(p, T3(0, 0, 0), (.85, .48, .52)), cone(p, (-.4, 0, .1), (-2.2, 0, .28), .20, .07), .2), (-2.5, -.7, -.7), (1.1, .7, .7), "mky", .05); nets("hc", lambda p: ell(p, T3(.42, 0, .08), (.52, .42, .40)), (-.2, -.5, -.4), (1.1, .5, .6), "glass", .05); bx("ht", T3(-2.25, 0, .55), (.16, .03, .34), "mrd", 0); rod("hm", (0, 0, .4), (0, 0, .8), .06, "gun"); [rod(f"hs{s}", (-.6, s * .4, -.75), (.7, s * .4, -.75), .05, "gun") for s in (-1, 1)]; [rod(f"hl{s}{x}", (x, s * .3, -.3), (x, s * .4, -.75), .04, "gun") for s in (-1, 1) for x in (-.3, .4)]
    with Grp() as r: [bx(f"rb{k}", T3(0, 0, .82) @ E(0, 0, 90 * k) @ T3(1.0, 0, 0), (1.0, .09, .02), "steel", 0) for k in range(2)]; [bx(f"rc{k}", T3(0, 0, .82) @ E(0, 0, 90 * k) @ T3(-1.0, 0, 0), (1.0, .09, .02), "steel", 0) for k in range(2)]
    return g, r
class Tape:
    """노란 줄자: a에서 d 방향으로 w 폭(방향 u), 눈금 1단위마다. set(길이)로 늘어난다"""
    def __init__(s, nm, a, d, u, n, w=.55):
        s.a, s.d, s.g = V(a), V(d).normalized(), []; u = V(u).normalized() * w
        for k in range(int(math.ceil(n))):
            e = min(1.0, n - k)
            with Grp() as g:
                p0, p1 = s.a + s.d * k, s.a + s.d * (k + e); nr = s.d.cross(u).normalized() * .03; mesh(f"{nm}{k}", [p0, p1, p1 + u, p0 + u], [(0, 1, 2, 3)], "mky" if k % 10 < 5 else "mkw")
                for j in range(2): h = (.75 if (k % 5 == 0 and j == 0) else .45 if j == 0 else .25); q = p0 + s.d * (.5 * j); mesh(f"{nm}t{k}{j}", [q + o + u * (1 - h) * 1.0 + s.d * x for o in (nr, -nr) for x, uu in ((0, 0),)] + [q + nr + s.d * .12 + u * (1 - h), q + nr + s.d * .12 + u, q + nr + u, q + nr + u * (1 - h), q - nr + s.d * .12 + u * (1 - h), q - nr + s.d * .12 + u, q - nr + u, q - nr + u * (1 - h)], [(2, 3, 4, 5), (6, 7, 8, 9)], "gun")
            s.g.append(g)
    def set(s, L):
        for k, g in enumerate(s.g): g.show(L > k + .3)
        return s.a + s.d * L

# ---------------- 샷 ----------------
CA = ((0, -95, 10), (0, 0, 13.2), 72)
def rise(t):
    """처음 0초에 이미 들리는 중 → 1.05초에 쿵 → 조금 넘어갔다 돌아옴"""
    if t < 1.05: u = (t + .28) / 1.33; return 90 * (u * u * (2.2 - 1.2 * u))
    v = t - 1.05; return 90 + 5.5 * math.exp(-2.6 * v) * math.sin(v * 8.5)
AX, AY = -4.0, 0
def spts(M): return {**{f"s{k}": M @ V((1 + 4 * k, (-1) ** k * 2.6, 1.6)) for k in range(8)}, "bow": M @ V((33.2, 0, 2)), "mid": M @ V((17, 0, 2)), "isl": M @ V((13, -3, 4)), "st": M @ V((.8, 0, .5))}
def s_a():
    sea(); g = ship(); tg = tug(); tg2 = tug()
    def an(i):
        t = i / F; clip(20); u = ease(seg(t, 0, 1.0)); cam = ((0, -(64 + 24 * u), 11 - 1.5 * u), (.6 * (1 - u), 0, 7.6 + 4.6 * u), 72); M = stand(rise(t), AX + 1.5, AY, 65); g.set(M); w = math.exp(-1.2 * max(0, t - 1.0)) * (1 if t > .9 else .3); b = lambda p: 5 + 16 * w * math.sin(t * 7 + p)
        tg.set(T3(-9.6, -16 - 1.2 * seg(t, 1, 3.5), .15 + .7 * w * math.sin(t * 7)) @ E(0, 0, 200) @ E(0, b(0) - 5, 0) @ Matrix.Scale(1.25, 4)); tg2.set(T3(9.5 + .4 * t, 6, .1 + .5 * w * math.sin(t * 6 + 2)) @ E(0, 0, 20) @ E(0, b(2) - 5, 0) @ Matrix.Scale(1.2, 4)); return dict(cam=(V(cam[0]), V(cam[1]), 72), a={**spts(M), "hz": HZ(cam), "tg": V((-12.2, -16, 0)), "base": V((AX + 1.5, 0, 0)), **{f"w{k}": M @ V((1 + 4 * k, -2.0, 0)) for k in range(9)}})
    return dict(cam=CA, n=53, anim=an, a=dict(hz=HZ(CA)))
def isl(x, y, k, seed):
    LD.ground(lambda X, Y: k * np.clip(1 - np.hypot((X - x) / 3.4, Y - y) / (k * 3.2), 0, 1) ** 1.3 * (1.6 + 1.2 * LD.fb(X * .12, Y * .12, seed)) - .3, (x - 12 * k, x + 12 * k), (y - 3.5 * k, y + 3.5 * k), "tre2", 70, 30, f"il{seed}", 1.0, x, y); rn = random.Random(seed); hh = lambda X, Y: float(k * np.clip(1 - np.hypot((X - x) / 3.4, Y - y) / (k * 3.2), 0, 1) ** 1.3 * (1.6 + 1.2 * LD.fb(np.float64(X * .12), np.float64(Y * .12), seed)) - .3); trees(f"it{seed}", [(X, Y, hh(X, Y) - .3, rn.uniform(3.2, 5.5)) for X, Y in ((x + rn.uniform(-9, 9) * k, y - rn.uniform(0, 2.6) * k) for _ in range(150)) if hh(X, Y) > .8], seed, 4)
def s_b():
    sea(); g = ship(); tg = tug(); yaw = 42; bo = buoy(); o = V((-14.0, 0, 0)); M0 = T3(*o) @ E(0, 0, yaw); d = M0.to_3x3() @ V((1, 0, 0)); up = V((0, 0, 1)); a = M0 @ V((0, -5.2, 1.1)); tp = Tape("tp", a, d, up, L_, 1.15); isl(-150, 640, 13, 1); mesh("fl", [a + d * k_ - up * (1.0 if j else 0) + (M0.to_3x3() @ V((0, 0, 0))) for k_ in (0, .2) for j in (0, 1)], [(0, 1, 3, 2)], "mrd")
    [rod(f"bu{k}", a + d * (5.5 * k + .3) - up * 1.4, a + d * (5.5 * k + .3) - up * .05, .30, "mrd" if k % 2 else "mkw", .22, 10) for k in range(0)]; C0, C1 = ((9, -78, 33), (-.4, 10.5, 4.6), 58), ((-5, -82, 36), (-.4, 10.5, 4.6), 58)
    def an(i):
        t = i / F; clip(15); u = ease(seg(t, .25, 2.75)); L = L_ * u; e = tp.set(max(.4, L)); bo.set(T3(8.5, -24, .1 * math.sin(t * 3)) @ E(5 * math.sin(t * 2.2), 6 * math.sin(t * 1.7), 0) @ Matrix.Scale(1.5, 4)); M = M0 @ T3(0, 0, .06 * math.sin(t * 2.4)) @ E(.5 * math.sin(t * 1.9), .25 * math.sin(t * 1.5), 0); g.set(M); q = e + d * 1.9; tg.set(T3(q.x, q.y, .1 + .10 * math.sin(t * 5)) @ E(0, -4 * (1 - seg(t, 2.5, 3)), yaw) @ Matrix.Scale(1.25, 4)); c = seg(t, 0, 4); cam = tuple(tuple(x + (y - x) * c for x, y in zip(p, r)) if isinstance(p, tuple) else p for p, r in zip(C0, C1)); return dict(cam=(V(cam[0]), V(cam[1]), 58), a={**spts(M), "end": e + up * .6, "tail": a, "tug": q, "bo": V((8.5, -24, 0)), "hz": HZ(cam), **{f"w{k}": M0 @ V((1 + 4 * k, -2.0, 0)) for k in range(8)}})
    return dict(cam=C0, n=60, anim=an)
def s_c():
    sea(); g = tower(); g.set(T3(1.2, 0, 0)); tp = Tape("tp", (-2.9, -2.4, .05), (0, 0, 1), (-1, 0, 0), 23.67, 1.05); h, r = heli(); tg = tug(); [isl(x, y, k, s) for x, y, k, s in ((-170, 420, 13, 4), (120, 380, 11, 5), (10, 500, 9, 6))]
    def an(i):
        t = i / F; clip(15); u = ease(seg(t, .2, 2.7)); L = 23.67 * u; e = tp.set(max(.5, L)); q = e + V((-.5, 0, 2.1 + .15 * math.sin(t * 5))); M = T3(*q) @ E(0, 0, -28 + 10 * math.sin(t * 1.4)) @ E(4 * math.sin(t * 3), 0, 0) @ Matrix.Scale(1.15, 4); h.set(M); r.set(M @ E(0, 0, t * 1150)); tg.set(T3(9 - 1.1 * t, -14, .1 + .08 * math.sin(t * 5)) @ E(0, 0, 184) @ Matrix.Scale(1.1, 4)); cx = 9 - 5 * seg(t, 0, 4); cam = ((cx, -102, 5.5), (0, 0, 13.6), 70); return dict(cam=(V(cam[0]), V(cam[1]), 70), a=dict(hz=HZ(cam), end=e, top=V((1.2, 0, 23.67)), pod=V((2.7, 0, 11)), foot=V((-2.9, -2.4, 0)), heli=q, base=V((1.2, -2.8, 0)), tug=V((9 - 1.1 * t, -14, 0))))
    return dict(cam=((9, -102, 5.5), (0, 0, 13.6), 70), n=60, anim=an)
SX, TX = -8.2, 8.2                                      # 나란히 설 때 배·타워 자리
def s_d():
    """배는 왼쪽에 서 있고 타워가 오른쪽에서 물살을 가르며 들어와 나란히 멈춘다"""
    sea(); g = ship(); w = tower(); [isl(x, y, k, s) for x, y, k, s in ((-150, 520, 14, 7), (150, 560, 15, 8))]; C = ((0, -150, 13), (0, 0, 18.6), 72)
    def an(i):
        t = i / F; clip(40); v = max(0, t - 1.0); M = stand(90, SX, 0, 65 - 4 * math.sin(t * .9), lean=1.6 * math.exp(-1.5 * v) * math.sin(v * 9)); g.set(M); x = TX + 26 * (1 - back(seg(t, 0, 1.0), .8)); w.set(T3(x, 0, .12 * math.sin(t * 2.2)) @ E(0, (-5 * (1 - seg(t, .5, 1.0)) if t < 1 else 3.2 * math.exp(-2.2 * v) * math.sin(v * 8)), 0)); return dict(a={**spts(M), "tt": V((x, 0, 23.67)), "tb": V((x, -2.8, 0)), "sb": V((SX, 0, 0))})
    return dict(cam=C, n=60, anim=an, a=dict(hz=HZ(C)))
def s_e():
    """꼭대기만 가까이: 타워 끝에서 배로 뻗는 선, 그 위로 자라는 자 9.6단위"""
    g = ship(); w = tower(); sea(); C = ((0, -84, 21), (-.3, 0, 25.6), 72); X = 2.6; tp = Tape("tp", (X, -1.5, 23.67), (0, 0, 1), (1, 0, 0), 9.615, 1.0)
    with Grp() as ln: rod("lv", (0, 0, 0), (1, 0, 0), .09, "mrd")
    with Grp() as l2: rod("lw", (0, 0, 0), (1, 0, 0), .09, "mrd")
    def an(i):
        t = i / F; clip(30); M = stand(90, SX + 1.4, 0, 65 + 3 * math.sin(t * 1.3), lean=.2 * math.sin(t * 2.2)); g.set(M); w.set(T3(TX, 0, 0)); a = ease(seg(t, .55, 1.0)); ln.set(T3(TX, -1.5, 23.67) @ Matrix.Diagonal((-(TX + 3.4) * max(.001, a), 1, 1, 1))); u = ease(seg(t, 1.0, 2.0)); e = tp.set(9.615 * u); [q.show(u > 0 and 9.615 * u > k + .3) for k, q in enumerate(tp.g)]; b = ease(seg(t, 1.9, 2.2)); l2.set(T3(X + 1.2, -1.5, 33.285) @ Matrix.Diagonal((-(X + 1.2 + 6.4) * max(.001, b), 1, 1, 1))); return dict(a={**spts(M), "tt": V((TX, 0, 23.67)), "end": e, "lo": V((X, -1.5, 23.67)), "hi": V((X, -1.5, 33.285))})
    return dict(cam=C, n=60, anim=an, a=dict(hz=HZ(C)))
def s_f():
    """타워 발밑: 카메라가 물 밑으로 내려가며 잠긴 산이 드러난다(물 판 없음, 물빛은 2D)"""
    w = tower(); mt = mountain(); mt.set(T3(0, 0, -MH - .45))
    def an(i):
        t = i / F; clip(3); u = ease(seg(t, .5, 2.6)); sh = .05 * math.sin(t * 40) * seg(t, 2.6, 3.2); z = 6.5 - 10.6 * u; dist = 40 + 66 * u; cam = ((3 - 3 * u, -dist, z + 2.5 * (1 - u) + 4 * u), (0, 0, z), 72); up = .5 * seg(t, 3.1, 4.0) ** 2; w.set(T3(sh, 0, up)); mt.set(T3(sh, 0, -MH - .45 + up)); return dict(cam=(V(cam[0]), V(cam[1]), 72), a=dict(wl=V((0, -2.8, 0)), foot=V((-2.6, -2.5, -.5)), mtn=V((-7, -9, float(mz(-7, -9)) - MH)), far=V((0, 9000, 0)), base=V((0, -2.8, 0))))
    return dict(cam=((3, -40, 9), (0, 0, 6.5), 72), n=60, anim=an)
GX = 10.5; SG = -13.0
def grise(t): return ease(seg(t, .15, 1.75)) * .97 + .03 * back(seg(t, 1.6, 2.2), 6)
def s_g():
    sea(); g = ship(); w = tower(); mt = mountain(); C = lambda u: ((0, -(150 + 84 * u), 13 + 8 * u), (0, 0, 18.6 + 9.2 * u), 72)
    with Grp() as ln: rod("lv", (0, 0, 0), (1, 0, 0), .13, "mrd")
    def an(i):
        t = i / F; clip(40); r = grise(t); u = ease(seg(t, .1, 1.7)); c = C(u); sh = .10 * math.sin(t * 45) * (1 - seg(t, 1.5, 1.9)); mt.set(T3(GX + sh, 4, -MH - .45 + (MH + .45) * r)); z = (MH + .1) * r; w.set(T3(GX + sh, 4, z) @ E(0, 2.2 * math.exp(-2 * max(0, t - 1.75)) * math.sin(max(0, t - 1.75) * 9), 0)); M = stand(90, SG, 0, 65, lean=(1.6 * math.sin(t * 13) if t < 1.8 else 2.5 * math.exp(-1.6 * (t - 1.8)) * math.cos((t - 1.8) * 6)) * .8, z=-.2 + .3 * math.sin(t * 9) * (t < 1.8)); g.set(M); b = ease(seg(t, 2.1, 2.5)); ln.set(T3(GX - .2, 0, 47.97) @ Matrix.Diagonal((-20 * max(.001, b), 1, 1, 1)))
        return dict(cam=(V(c[0]), V(c[1]), 72), a={**spts(M), "hz": HZ(c), "tt": V((GX, 4, z + 23.67)), "tb": V((GX, 1, z)), "sb": V((SG, 0, 0)), "m0": V((GX - 18, -4, 0)), "m1": V((GX + 14, -4, 0)), **{f"f{k}": V((GX - 22 + 5.6 * k, -20 * math.sin(math.pi * (k + .5) / 8) * .9, 0)) for k in range(8)}, "lv": V((GX - 20, 0, 47.97)), "mm": V((GX - 7, -8, 10 * r))})
    return dict(cam=C(0), n=68, anim=an)
def pitch(half=False):
    """축구장 10.5 x 6.8(떠 있는 판). half=반쪽"""
    X = 5.25 if half else 10.5
    with Grp() as g:
        bx("pb", T3(X / 2, 0, .22), (X / 2 + .15, 3.55, .2), "mkw", .05); n = int(X / 1.05 + .5); [flat(f"pt{k}", [[(1.05 * k, -3.4), (1.05 * k + 1.05, -3.4), (1.05 * k + 1.05, 3.4), (1.05 * k, 3.4)]], .46, "turf" if k % 2 else "turf2") for k in range(n)]
        ln = [line((.1, -3.3), (X - .02, -3.3), .11), line((.1, 3.3), (X - .02, 3.3), .11), line((.1, -3.3), (.1, 3.3), .11), line((X - .1, -3.3), (X - .1, 3.3), .11), line((1.65, -2.0), (1.65, 2.0), .10), line((.1, -2.0), (1.65, -2.0), .10), line((.1, 2.0), (1.65, 2.0), .10)]
        if not half: ln += [line((5.25, -3.3), (5.25, 3.3), .11), line((X - 1.65, -2.0), (X - 1.65, 2.0), .10), line((X - .1, -2.0), (X - 1.65, -2.0), .10), line((X - .1, 2.0), (X - 1.65, 2.0), .10)]
        c = 5.25; ln += [line((c + .915 * math.cos(6.283 * k / 20), .915 * math.sin(6.283 * k / 20)), (c + .915 * math.cos(6.283 * (k + 1) / 20), .915 * math.sin(6.283 * (k + 1) / 20)), .10) for k in range(20) if not half or math.cos(6.283 * (k + .5) / 20) < 0]; flat("pl", ln, .49, "mkw")
        for x, s in ((.1, 1), (X - .1, -1))[:1 if half else 2]: [rod(f"go{x}{y}", (x, y, .45), (x, y, 1.0), .06, "mkw") for y in (-.55, .55)]; rod(f"gc{x}", (x, -.55, 1.0), (x, .55, 1.0), .06, "mkw")
    return g
def s_h():
    """배가 눕는다 → 갑판에 잔디가 쫙 → 같은 넓이의 축구장 두 개 반이 옆 바다에 차례로 내려앉는다"""
    sea(); g = ship(); C = ((0, -57, 97), (0, 0, 1.0), 72); P_ = [pitch(), pitch(), pitch(True)]; yaw = 60; o = V((-9.3, -15.6, 0)); G_ = []
    ov = lambda x: (min((y0 + (y1 - y0) * (x - x0) / (x1 - x0) for (x0, y0), (x1, y1) in zip(OUT, OUT[1:]) if y0 < 0 and y1 < 0 and min(x0, x1) <= x <= max(x0, x1) and x0 != x1), default=-2.2), max((y0 + (y1 - y0) * (x - x0) / (x1 - x0) for (x0, y0), (x1, y1) in zip(OUT, OUT[1:]) if y0 > 0 and y1 > 0 and min(x0, x1) <= x <= max(x0, x1) and x0 != x1), default=2.2))
    for k in range(32):
        with Grp() as q: x0, x1 = .2 + 1.034 * k, .2 + 1.034 * (k + 1); a, b = ov(x0 + .001), ov(min(33.28, x1 - .001)); mesh(f"tf{k}", [(x0, a[0] + .06, DZ + .07), (x1, b[0] + .06, DZ + .07), (x1, b[1] - .06, DZ + .07), (x0, a[1] - .06, DZ + .07)], [(0, 1, 2, 3)], "turf" if k % 2 else "turf2")
        G_.append(q)
    with Grp() as rl: rod("rl", (0, -3.4, .32), (0, 3.4, .32), .34, "turf", None, 14); rod("rc", (0, -3.5, .32), (0, 3.5, .32), .14, "wood")
    with Grp() as bl: nets("bl", lambda p: np.linalg.norm(p, axis=-1) - .62, (-.8,) * 3, (.8,) * 3, "mkw", .06); [rod(f"bs{k}", V(v).normalized() * .5, V(v).normalized() * .655, .20, "gun", None, 5) for k, v in enumerate(((1, 0, .3), (-1, .3, 0), (0, 1, .4), (.2, -1, 0), (.3, -.6, 1), (0, .2, -1), (-.6, -.6, .5), (.7, -.7, -.5)))]
    def an(i):
        t = i / F; clip(12); u = seg(t, 0, .75); th = 74 * (1 - u * u); v = max(0, t - .75); M = T3(*o) @ E(0, 0, yaw) @ E(0, -th, 0) @ T3(0, 0, -.35 * math.exp(-2.4 * v) * math.sin(v * 8) if v else 0); g.set(M); w = ease(seg(t, .9, 1.8)); xr = 33.1 * w; [(q.set(M), q.show(xr > .2 + 1.034 * (k + .6))) for k, q in enumerate(G_)]; rl.set(M @ T3(xr, 0, DZ + .05) @ Matrix.Diagonal((1, max(.4, (ov(max(.3, min(33, xr)))[1] - ov(max(.3, min(33, xr)))[0]) / 7.3), 1, 1)) @ E(0, xr * 60, 0)); rl.show(.02 < w < .98); R0 = T3(*o) @ E(0, 0, yaw); pt = {}
        for k, p in enumerate(P_):
            t0 = 1.75 + .32 * k; q = seg(t, t0, t0 + .38); vv = max(0, t - t0 - .38); z = 11 * (1 - q) ** 1.0 * (1 if q < 1 else 0) * (1 - q * .3) - (.22 * math.exp(-4 * vv) * math.sin(vv * 13) if vv else 0); Q_ = R0 @ T3(2.8 + 10.9 * k, -8.6, z); p.set(Q_); p.show(q > .02); pt[f"p{k}"] = Q_ @ V((2.6 if k == 2 else 5.25, 0, .3)); pt[f"e{k}"] = Q_ @ V((2.6 if k == 2 else 5.25, -3.6, 0))
        s = max(0, t - 2.75); bx_ = 4.5 + 24 * seg(s, 0, 1.25); bl.set(R0 @ T3(bx_, -8.6 + .8 * math.sin(s * 3), 1.1 + 2.6 * abs(math.sin(s * 5.03))) @ E(0, s * 400, 0)); bl.show(s > 0); return dict(a={**spts(M), **pt, "ball": R0 @ V((bx_, -8.6, 1)), **{f"w{k}": R0 @ V((1 + 4 * k, -2.0, 0)) for k in range(9)}})
    return dict(cam=C, n=60, anim=an, a=dict(hz=HZ(C)))
def s_i():
    """배가 펄쩍 뛰어 산 위, 타워 옆에 선다(꼭대기가 화면 위로 넘어간다)"""
    sea(); g = ship(); w = tower(); mt = mountain(); C = ((0, -234, 21), (0, 0, 27.8), 72); mt.set(T3(GX - 4, 4, 0)); x1 = 2.0; zt = float(mz(x1 - GX + 4, -4)) + .5
    with Grp() as pl: bx("pl", T3(x1, 0, zt - .75), (2.5, 2.4, .7), "conc2", .05)
    def an(i):
        t = i / F; clip(40); u = seg(t, .08, .75); v = max(0, t - .75); x = -17 + (x1 + 17) * u; z = zt * ease(u) + 13 * math.sin(math.pi * u) * (1 - .35 * u); M = stand(90, x, 0, 65 + 0 * u, z=z, lean=-9 * math.sin(math.pi * u) + (6.5 * math.exp(-1.5 * v) * math.sin(v * 7.5) if v else 0)); g.set(M); w.set(T3(GX - 4 + 8.0, 4, float(mz(8.0, 0)) + .4) @ E(0, 3.5 * math.exp(-2 * v) * math.sin(v * 9) if v else 0, 0)); return dict(a={**spts(M), "tt": V((GX + 4, 4, 47)), "ft": V((x, -2.5, zt)), **{f"f{k}": V((GX - 26 + 5.6 * k, -20 * math.sin(math.pi * (k + .5) / 8) * .9, 0)) for k in range(8)}})
    return dict(cam=C, n=33, anim=an, a=dict(hz=HZ(C)))
def s_j():
    """첫 장면과 같은 카메라: 선 배가 바다로 철썩 눕고, 출렁이다 뱃머리가 다시 들리기 시작(끝 = 첫 장)"""
    k = s_a(); g0 = k["anim"]; e0 = globals()["rise"]
    def an(i):
        t = i / F; T_ = 27 / F; f = 90 * (1 - seg(t, 0, .5) ** 2) if t < .5 else None; v = t - .5; r0 = e0(0)
        globals()["rise"] = lambda _t: f if f is not None else (r0 * ease(seg(t, T_ - .55, T_)) + 7 * math.exp(-3.2 * v) * abs(math.sin(v * 6)) * (1 - seg(t, T_ - .5, T_)))
        try: return g0(0)
        finally: globals()["rise"] = e0
    return {**k, "n": 27, "anim": an}
SHOTS = dict(a=s_a, b=s_b, c=s_c, d=s_d, e=s_e, f=s_f, g=s_g, h=s_h, i=s_i, j=s_j)
if __name__ == "__main__": main(SHOTS, spp=32)
