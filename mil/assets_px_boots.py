"""MD138 전투화 3D: 군화 부품(1816 좌우 같은 신·1차 대전 징 박은 신·정글화·새 정글화·우리 군 검은 전투화)과 장면.
비율은 planning/visual_refs.md 12번(길이 1 기준 높이 .70~.83, 폭 .35). 상표·크기 도장은 비워 둔다. 사용: MIL_GPU=OPTIX <bpy python> mil/assets_px_boots.py <샷,…> out/px3_md138 [장 번호,…]
다른 편에서 쓸 부품: boot(name, M, STYLE, lr, cut=…)  길이 1이 기준이니 행렬로 키운다. 앞 +X, 바닥 z=0, lr=1 왼발·-1 오른발·0 좌우 같음"""
from assets_px_people import *
from assets_px_salute import arm, palm, HID, wear, bodyf, skirt, surf, merged, blocks, tufts, tree, lerp, stand, DOWN, KS
B0 = dict(up="wood", sole="boot", lace="khaki", top=.50, rows=5, toe=None, facing=None, shaft=None, lug=0.0, th=.045, heel=.055, nails=0, stitch="khaki", eye="mustard", puff=1.0, strap=None, collar=None, counter=None, drain=0)
S1816 = dict(B0, up="wood", lace="khaki", top=.52, rows=5, th=.035, heel=.045, facing="boot", counter=None, stitch="paper")
WW1 = dict(B0, up="wood", lace="mustard", top=.68, rows=7, th=.05, heel=.06, facing="wood", counter="boot", stitch="paper", sole="boot", nails=1)
JUNG = dict(B0, up="gun", sole="asph", lace="gun", top=.84, rows=9, th=.075, heel=.03, lug=1, shaft="uni", strap="uni2", facing="gun", toe=None, counter="gun", stitch="steel", eye="steel", collar="uni2", drain=1)
NEW = dict(JUNG, up="khaki", sole="wood", lace="wood", shaft="paper", strap="khaki", facing="khaki", counter="khaki", stitch="wood", eye="wood", collar="khaki", drain=1)
KOR = dict(B0, up="gun", sole="asph", lace="web", top=.80, rows=8, th=.07, heel=.03, lug=1, facing="gun", counter="gun", toe="gun", stitch="steel", eye="steel", collar="web")
arr = lambda *v: np.array(v, float)
def cy(x, lr): return -lr * .050 * np.clip((np.asarray(x) + .05) / .45, 0, 1) ** 1.3 + lr * .018 * np.exp(-((np.asarray(x) - .02) / .16) ** 2)     # 발 안쪽으로 휜 정도
def upper(p, st, lr=0, g=0.0):
    """신 겉모습(속이 찬 덩이). g=부풀림"""
    x, y, z = p[..., 0], p[..., 1] - cy(p[..., 0], lr), p[..., 2]; q = np.stack([x, y, z], -1); T_ = st["top"]; k = st["puff"]; e = lambda c, r: ell(q, T3(*c), tuple(v + g for v in r))
    d = smin(e((-.315, 0, .17), (.175, .142, .19)), e((.16, 0, .115), (.28, .172, .135)), .06); d = np.minimum(d, e((-.12, 0, .118), (.21, .112, .108))); d = smin(d, e((.315, 0, .110), (.185, .150 * k, .120)), .05); d = smin(d, cone(q, arr(.10, 0, .155), arr(-.13, 0, .335), .118 + g, .142 + g), .06)
    sh = cone(q * arr(1, 1.10, 1), arr(-.170, 0, .33), arr(-.205, 0, T_ + .10), .160 + g, .182 + g); d = smin(d, sh, .05); cr = .010 * np.sin((x - .06 + .25 * (z - .2)) / .0125) * np.exp(-((x - .10) / .055) ** 2 - ((z - .235) / .06) ** 2)
    return np.maximum(d + cr - .003 * vn(q / .035), .012 - z)
def rim(p, st): return p[..., 2] - st["top"] - .10 * (p[..., 0] + .20) * (p[..., 0] > -.20) + .05 * np.exp(-((p[..., 0] + .36) / .06) ** 2)
def outl(x, y, lr=0, g=0.0):
    y = y - cy(x, lr); q = np.stack([x, y, 0 * x], -1); d = smin(cone(q, arr(-.345, 0, 0), arr(-.30, 0, 0), .150 + g, .150 + g), cone(q, arr(-.30, 0, 0), arr(.04, 0, 0), .118 + g, .128 + g), .04); return smin(d, cone(q, arr(.13, 0, 0), arr(.335, 0, 0), .176 + g, .152 + g), .05)
def solef(p, st, lr=0, z0=0.0):
    """밑창: 두께 th + 굽. lug면 옆이 톱니"""
    x, y, z = p[..., 0], p[..., 1], p[..., 2]; d = outl(x, y, lr, .018); lo = -st["th"] - np.where(x < -.165, st["heel"], 0) * 1.0; f = np.maximum(d, np.maximum(z - .022, lo - z))
    if st["lug"]:
        s = np.arctan2(y - cy(x, lr), x + .02); t = np.where(np.abs(x) < .40, x, x); saw = np.sin(t / .0165 + 1.1 * np.sign(y)); f = np.maximum(f, -np.maximum(np.maximum(-.034 - d, z + .030), .018 * (0 - saw) - .004)); inn = np.maximum(np.maximum(d + .055, z + st["th"] * .55), .02 * (np.abs(np.sin((x + np.abs(y) * .9) / .034)) - .42)); f = np.maximum(f, -np.where(x < -.165, 1, inn)); hh = np.maximum(np.maximum(d + .055, z + st["th"] * .55 + st["heel"]), .02 * (np.abs(np.sin(x / .030)) - .40)); f = np.maximum(f, -np.where(x < -.165, hh, 1))
    return f
def ray(f, a, d, n=260, L=.6):
    """속 점 a에서 d쪽으로 나가다 겉면과 만나는 자리·바깥 방향"""
    a, d = arr(*a), arr(*d); d = d / np.linalg.norm(d); t = np.linspace(0, L, n); F = f(a + t[:, None] * d); i = int(np.argmax(F > 0)); p = a + t[i] * d; e = .004; G = np.array([float(f(p + e * u) - f(p - e * u)) for u in np.eye(3)]); return p, G / max(1e-9, np.linalg.norm(G))
class Lo:
    """길이 1 좌표에서 계산하고 행렬 M으로 옮기는 부품 상자"""
    def __init__(s, M): s.M = M; s.k = M.to_3x3().col[0].length; s.i = np.linalg.inv(np.array(M))
    def l(s, p): return p @ s.i[:3, :3].T + s.i[:3, 3]
    def nets(s, name, f, lo, hi, c, res=.0105):
        P = np.array([tuple(s.M @ V((x, y, z))) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]); return nets(name, lambda p: f(s.l(p)) * s.k, P.min(0), P.max(0), c, res * s.k)
    def rod(s, name, a, b, r, c, r2=None, verts=8): return rod(name, s.M @ V(tuple(a)), s.M @ V(tuple(b)), r * s.k, c, None if r2 is None else r2 * s.k, verts)
    def dash(s, name, P, c, r=.0045, on=.55, close=False):
        """점들을 따라 바느질 땀"""
        for i in range(len(P) - 1 + close): a, b = arr(*P[i]), arr(*P[(i + 1) % len(P)]); s.rod(f"{name}{i}", a + (b - a) * .15, a + (b - a) * (.15 + on), r, c, verts=5)
LOB, HIB = (-.56, -.27, -.16), (.56, .27, 1.0)
def eyelets(st, lr, f):
    """앞 여밈 줄: 발등(아래)에서 목 위까지. 줄마다 (왼쪽 점, 오른쪽 점, 법선)"""
    n = st["rows"]; R_ = []; T_ = st["top"]
    for i in range(n):
        u = i / (n - 1); nl = min(1, u * (1.15 if st["top"] < .6 else 2.0)); a = (-.02 - .15 * nl, 0, .16 + .13 * nl) if nl < 1 else (-.18, 0, .30 + (T_ - .335) * (u - .5) * 2); ang = math.radians(58 - 34 * nl) if nl < 1 else math.radians(12); wy = .30 if nl < 1 else .36; r = []
        for s_ in (1, -1): p, nn = ray(f, (a[0], float(cy(a[0], lr)), a[2]), (math.cos(ang), s_ * wy, math.sin(ang))); r.append((p, nn))
        R_.append(r)
    return R_
def boot(name, M, st, lr=0, cut=None, lace=1.0, sole=True, dz=0.0, detail=True, bow=True, res=.0105, up=True, hollow=False, inside="paper"):
    """cut="y": 가운데를 세로로 잘라 -Y쪽(보는 쪽)을 떼어 낸다. dz=밑창이 떨어져 있는 거리. up=False면 밑창만"""
    B = Lo(M); f = lambda p, g=0.0: upper(p, st, lr, g); keep = (lambda p: -(p[..., 1] - cy(p[..., 0], lr))) if cut else (lambda p: -9 + 0 * p[..., 0]); inn = lambda p: np.maximum(f(p, -.024), .055 - p[..., 2]); A_ = {}
    if up:
        cav = lambda p: inn(p) if (cut or hollow) else np.maximum(inn(p), st["top"] - .16 - p[..., 2]); R_ = eyelets(st, lr, f)
        gap = lambda p: np.maximum(np.maximum(np.abs(p[..., 1] - cy(p[..., 0], lr)) - .030, R_[0][0][0][2] - .012 - p[..., 2]), -.12 - p[..., 0] + .0 * p[..., 0])          # 끈 사이 틈(혀가 보인다)
        shell = lambda p, g=0.0: np.maximum(np.maximum(np.maximum(f(p, g), -cav(p)), rim(p, st)), keep(p)); base = lambda p: np.maximum(shell(p), -np.maximum(gap(p), f(p, -.030) * -1 - .0)); col = st["shaft"] or st["up"]
        vamp = lambda p: np.maximum(p[..., 2] - .215 - .26 * np.clip(p[..., 0] + .02, 0, .3) * 0 - .02 * np.sin(p[..., 0] * 9), -9)                                                     # 천/가죽 경계 높이
        if st["shaft"]:
            B.nets(name + "u", lambda p: np.maximum(base(p), -np.maximum(p[..., 2] - .10, -9) if 0 else base(p)), LOB, HIB, st["shaft"], res)
            B.nets(name + "v", lambda p: np.maximum(np.maximum(shell(p, .010), -np.maximum(gap(p), f(p, -.030) * -1)), p[..., 2] - np.where(p[..., 0] > .03, .60, np.where(p[..., 0] < -.24, .235, .150 + .10 * np.abs(p[..., 0] + .10)))), LOB, HIB, st["up"], res)
        else: B.nets(name + "u", base, LOB, HIB, st["up"], res)
        B.nets(name + "t", lambda p: np.maximum(np.maximum(np.maximum(f(p, -.012), -f(p, -.026)), np.maximum(np.abs(p[..., 1] - cy(p[..., 0], lr)) - .085, R_[0][0][0][2] - .05 - p[..., 2])), np.maximum(np.maximum(rim(p, st) - .055, -.13 - p[..., 0]), keep(p))), LOB, HIB, st["shaft"] or ("boot" if st["up"] == "wood" else "web"), res)
        if st["toe"]: B.nets(name + "c", lambda p: np.maximum(np.maximum(shell(p, .009), .215 - .9 * (p[..., 1] - cy(p[..., 0], lr)) ** 2 * 3 - p[..., 0]), -9), LOB, HIB, st["toe"], res)
        if st["counter"]: B.nets(name + "k", lambda p: np.maximum(shell(p, .010), np.maximum(p[..., 0] + .255 - .25 * (p[..., 2] - .1), p[..., 2] - .27 - .25 * np.clip(-.33 - p[..., 0], 0, 1))), LOB, HIB, st["counter"], res)
        if st["facing"]: B.nets(name + "f", lambda p: np.maximum(np.maximum(shell(p, .011), -np.maximum(gap(p), -9)), np.maximum(np.maximum(np.abs(p[..., 1] - cy(p[..., 0], lr)) - .098, R_[0][0][0][2] - .035 - p[..., 2]), -.125 - p[..., 0])), LOB, HIB, st["facing"], res)
        if st["collar"]: B.nets(name + "o", lambda p: np.maximum(np.maximum(shell(p, .013), -.045 - rim(p, st)), -np.maximum(gap(p), -9)), LOB, HIB, st["collar"], res)
        if st["strap"]:
            B.nets(name + "s", lambda p: np.maximum(shell(p, .014), np.maximum(np.abs(p[..., 2] - .40 - .35 * (p[..., 0] + .2)) - .030, p[..., 0] + .055)), LOB, HIB, st["strap"], res)
            B.nets(name + "w", lambda p: np.maximum(shell(p, .012), np.maximum(np.abs(p[..., 0] + .215 + .08 * (p[..., 2] - .4)) - .030, .20 - p[..., 2])), LOB, HIB, st["strap"], res)
        if cut:                                                                                        # 단면 띠: 밝은 속 색
            B.nets(name + "x", lambda p: np.maximum(np.maximum(np.maximum(f(p, .004), -inn(p)), rim(p, st)), np.abs(p[..., 1] - cy(p[..., 0], lr) - .004) - .006), LOB, HIB, inside, res)
        if detail:
            sides = (1,) if cut else (1, -1)
            for i, r in enumerate(R_):
                for s_, (p, nn) in zip((1, -1), r):
                    if cut and s_ < 0: continue
                    B.rod(f"{name}e{i}{s_}", p + nn * .008, p + nn * .017, .0145, st["eye"], verts=10); B.rod(f"{name}h{i}{s_}", p + nn * .0165, p + nn * .0185, .0070, "gun", verts=8)
            m_ = int(round((len(R_) - 1) * lace)); off = .022
            for i in range(m_ if not cut else 0):
                for a, b in ((0, 1), (1, 0)): p, q = R_[i][a], R_[i + 1][b]; mid = (p[0] + q[0]) / 2 + (p[1] + q[1]) / 2 * (off + .014 + .010 * a); B.rod(f"{name}l{i}{a}", p[0] + p[1] * off, mid, .0105, st["lace"]); B.rod(f"{name}m{i}{a}", mid, q[0] + q[1] * off, .0105, st["lace"])
            if not cut: B.rod(name + "l0", R_[0][0][0] + R_[0][0][1] * off, R_[0][1][0] + R_[0][1][1] * off, .0105, st["lace"])
            if bow and not cut and m_ == len(R_) - 1:
                c = (R_[-1][0][0] + R_[-1][1][0]) / 2 + (R_[-1][0][1] + R_[-1][1][1]) / 2 * .045
                for s_ in (1, -1):
                    P = [c, c + arr(.03, s_ * .055, .045), c + arr(.045, s_ * .125, .035), c + arr(.050, s_ * .135, -.005), c + arr(.04, s_ * .07, -.015), c]; [B.rod(f"{name}b{s_}{j}", P[j], P[j + 1], .0105, st["lace"]) for j in range(5)]; Q_ = [c, c + arr(.05, s_ * .035, -.06), c + arr(.045, s_ * .06, -.14)]; [B.rod(f"{name}d{s_}{j}", Q_[j], Q_[j + 1], .0100, st["lace"]) for j in range(2)]
                B.nets(name + "bn", lambda p: np.linalg.norm(p - c, axis=-1) - .022, c - .03, c + .03, st["lace"], .006)
            for s_ in sides:                                                                              # 바느질: 끈 덧댐 가장자리·뒤축·앞코
                P = [ray(lambda q: f(q, .011), (-.02 - .15 * min(1, u * 1.6), float(cy(-.05, lr)), .16 + .13 * min(1, u * 1.6) + max(0, u - .62) * 1.05 * (st["top"] - .32) / .4), (math.cos(math.radians(56 - 46 * min(1, u * 1.6))), s_ * (.52 + .10 * u), math.sin(math.radians(56 - 46 * min(1, u * 1.6)))))[0] for u in np.linspace(.03, .97, 20)]; B.dash(f"{name}sf{s_}", [q for q in P if q[2] < st["top"] - .02], st["stitch"])
                if st["counter"]: P = [ray(lambda q: f(q, .010), (-.29 + .22 * (z_ - .1), 0, z_), (.12, s_, 0))[0] for z_ in np.linspace(.06, .24, 9)]; B.dash(f"{name}sk{s_}", P, st["stitch"])
                if st["toe"]: P = [ray(lambda q: f(q, .010), (.225 - 2.7 * y_ * y_ * 1, float(cy(.22, lr)), .06), (0, y_ * 6, 1 - abs(y_) * 4.2 if abs(y_) < .2 else .12))[0] for y_ in np.linspace(0, s_ * .21, 10)]; B.dash(f"{name}st{s_}", P, st["stitch"])
    if sole:
        S_ = Lo(M @ T3(0, 0, -dz)); S_.nets(name + "S", lambda p: np.maximum(solef(p, st, lr), keep(p)), LOB, HIB, st["sole"], res)
        welt = lambda p: np.maximum(np.maximum(outl(p[..., 0], p[..., 1], lr, .030), np.abs(p[..., 2] - .018) - .013), keep(p)); S_.nets(name + "W", welt, LOB, HIB, st["sole"] if st["lug"] else "khaki", res)
        if detail and not st["lug"]:
            P = []
            for a in np.linspace(0, 2 * math.pi, 73)[:-1]:
                t = np.linspace(.05, .62, 200); xs, ys = -.0 + t * math.cos(a), t * math.sin(a); F = outl(xs, ys, lr, .020); i = int(np.argmax(F > 0)); P.append((xs[i], ys[i], .034))
            P = [p for p in P if not cut or p[1] - cy(p[0], lr) > 0]; S_.dash(name + "ws", P, st["stitch"], .0048, .6, not cut)
        if st["nails"]: [nail(S_, f"{name}n{i}", x, y, st) for i, (x, y) in enumerate(nails(lr))]
    A_["drain"] = [M @ V(tuple(p)) for p in drains(f, lr)]
    if st["drain"] and up and not cut:
        for i, p in enumerate(drains(f, lr)): nn = arr(0, -1, .12); q = arr(*p); B.rod(f"{name}g{i}", q + nn * .002, q + nn * .020, .026, "steel", verts=16); B.rod(f"{name}gh{i}", q + nn * .0195, q + nn * .022, .0150, "gun" if st["up"] != "gun" else "lens", verts=12)
    return A_
def drains(f, lr): return [ray(f, (x, 0, .105), (0, -1, .05))[0] for x in (.005, .085)]
def nails(lr=0):
    P = [(x + .0, y + float(cy(x, lr))) for x, w in ((.37, 2), (.30, 3), (.23, 4), (.16, 3), (.09, 4), (.02, 3)) for y in np.linspace(-.105, .105, w) * (1 if w > 2 else .6)]; return P + [(-.30 + .125 * math.cos(a), .108 * math.sin(a)) for a in np.linspace(-2.6, 2.6, 7)] + [(-.30, 0)]
def nail(B, name, x, y, st, u=1.0):
    """징 하나(u<1이면 아직 덜 박힘)"""
    z = -st["th"] - (st["heel"] if x < -.165 else 0) - .10 * (1 - u); B.rod(name + "a", (x, y, z), (x, y, z - .012), .0185, "steel", .0150, 10); B.rod(name + "b", (x, y, z - .012), (x, y, z - .018), .0150, "steel", .006, 10)
    if u < 1: B.rod(name + "c", (x, y, z), (x, y, z + .09), .006, "steel")
HZ = lambda cam: (lambda a, b: V((a.x + (b.x - a.x) * 9000, a.y + (b.y - a.y) * 9000, a.z)))(V(cam[0]), V(cam[1]))
def s_t0():
    """시험: 다섯 켤레"""
    S.terrain(flat=20, seed=21)
    for i, (st, lr) in enumerate(((S1816, 0), (WW1, 1), (JUNG, 1), (NEW, 1), (KOR, 1))): x, y = (0, 0) if i == 0 else ((i - 1) % 2 * 1.3 - .65, 0); z = {0: 2.55, 1: 1.45, 2: 1.45, 3: .15, 4: .15}[i]; bx(f"b{i}", T3(x, 0, z - .16), (.60, .5, .05), "wood"); boot(f"t{i}", T3(x, 0, z), st, lr)
    cam = ((1.9, -9, 2.6), (0, 0, 1.75), 72); return dict(cam=cam, a=dict(hz=HZ(cam)))

loop0 = loop
def loop(n, build, cam, **k): return loop0(n, lambda p, i: dict(a=build(p, i) or {}), cam, **k)                       # build가 돌려준 점을 장마다 앵커로
class Grp:
    """한 번 만들어 두고 장마다 옮기기만 하는 덩이: with Grp() as g: …만들기…  →  g.set(행렬) / g.show(False)"""
    def __enter__(s): s.b = set(bpy.data.objects); return s
    def __exit__(s, *e):
        bpy.context.view_layer.update(); s.o = [(o, o.matrix_world.copy()) for o in bpy.data.objects if o not in s.b]
        for o, _ in s.o: o["keep_"] = 1
    def set(s, M):
        for o, w in s.o: o.matrix_world = M @ w
        return s
    def show(s, on=True):
        for o, _ in s.o: o.hide_render = not on
        return s
SC_ = lambda k: Matrix.Scale(k, 4)
I4 = Matrix.Identity(4)
def grpboot(name, st, lr=0, **k):
    with Grp() as g: g.a = boot(name, I4, st, lr, **k)
    return g
def tent(x, y, s=1.0, c="paper"):
    P = [(x, y - 1.1 * s, 0), (x, y + 1.1 * s, 0), (x, y, 1.7 * s)]; Q_ = [(a - 2.4 * s, b, z) for a, b, z in P]; o = mesh(f"te{x}{y}", P + Q_, [(0, 1, 2), (0, 2, 5, 3), (1, 4, 5, 2), (3, 5, 4)], c); mesh(f"td{x}{y}", [(x + .02, y - .34 * s, 0), (x + .02, y + .34 * s, 0), (x + .02, y, 1.35 * s)], [(0, 1, 2)], "boot")
    rod(f"tp{x}{y}", (x + .03, y, 0), (x + .03, y, 1.86 * s), .035, "wood"); [rod(f"tr{x}{y}{e}", (x, y + e * 1.1 * s, .02), (x + .5, y + e * 1.5 * s, 0), .012, "khaki") for e in (-1, 1)]
def shako(M, U):
    W = lambda *v: M @ (V(v) * U); rod("shk", W(-.01, 0, .13), W(-.03, 0, .50), .232 * U, "gun", .262 * U, 32); rod("sht", W(-.03, 0, .495), W(-.03, 0, .525), .270 * U, "gun", .262 * U, 32); rod("shb", W(-.01, 0, .12), W(-.012, 0, .165), .243 * U, "paper", .243 * U, 32); bx("shp", M @ T3(.255 * U, 0, .31 * U), (.012 * U, .055 * U, .07 * U), "mustard", .01)
    q = 12; vs = [W(.17 * 0 + r * math.cos(a), r * math.sin(a) * .95, z) for z in (.112, .135) for r, a in [(r, -1.05 + 2.1 * i / q) for r in (.225, .345) for i in range(q + 1)]]; n = q + 1; mesh("shv", vs, [f for i in range(q) for f in ((i, i + 1, n + i + 1, n + i), (2 * n + i, 3 * n + i, 3 * n + i + 1, 2 * n + i + 1), (n + i, n + i + 1, 3 * n + i + 1, 3 * n + i))], "gun")
    o = np.array(tuple(W(.21, 0, .56))); nets("shf", lambda p: ell(p, Matrix.Translation(V(tuple(o))) @ M.to_3x3().to_4x4(), (.045 * U, .045 * U, .13 * U)) - .02 * vn(p / .03), o - .2, o + .2, "cream", .012)
def us16(name, k, M, hide=(1, -1)):
    """1816년 무렵 미군 병사(개략): 파란 웃옷·흰 가슴띠·검은 통모자"""
    k = dict(k); cut = []
    for s in hide: k["hl" if s > 0 else "hr"] = tuple(HID(k, s)); k["el" if s > 0 else "er"] = (0, -s, 0); cut.append(f"hand{0 if s > 0 else 1}")
    q = person(name, k, dict(top="blue", bot="paper", boot="gun", sole="gun", hat="hair", hair="wood", cargo=False, nape=-.17), ("harness_",), M, cut=tuple(cut))
    for s in (1, -1): wear(f"{name}xb{s}", q, lambda l, s=s: np.maximum(bodyf(l, .020 if s > 0 else .024), np.abs(s * l[..., 1] * .62 + (l[..., 2] - .10) * .78) - .020), "paper")
    p = surf(q, 0, .10, .03); bx(name + "pl", q["Mc"] @ T3(*(V(p) * q["U"])), (.012, .040, .032), "mustard"); wear(name + "wb", q, lambda l: np.maximum(bodyf(l, .018), np.abs(l[..., 2] + .045) - .016), "paper"); shako(q["Mh"], q["U"]); return q
# ================= 장면 =================
CA = ((7.2, -.1, 1.65), (0, 0, 1.30), 66)
def s_a(n=44):
    """똑같이 생긴 군화 두 짝을 들고 이쪽저쪽 바꿔 본다"""
    S.terrain(flat=26, seed=21); tufts(80, (-6, 2.4), (-4, 4), 7)
    for x, y, s in ((-6, -3.0, 1.2), (-6.6, 0.2, 1.2), (-6, 3.4, 1.2), (-10, -5.5, 1.2), (-10, 5.4, 1.2)): tent(x, y, s)
    [tree(-14, y, h, i) for i, (y, h) in enumerate(((-7, 5.5), (-3.2, 4.6), (2.6, 5.0), (7, 5.8)))]
    for i in range(9): rod(f"fp{i}", (-3.6, -4 + i, 0), (-3.6, -4 + i, .75), .05, "wood"); i < 8 and [rod(f"fr{i}{z}", (-3.6, -4 + i, z), (-3.6, -3 + i, z + .02), .035, "wood") for z in (.32, .62)]
    b = [grpboot(f"b{i}", S1816, 0) for i in (0, 1)]
    def build(p, i):
        u = ease((i - 8) / 10) - ease((i - 24) / 10); w = u * math.pi; tilt = 11 * math.sin(max(0, min(1, (i - 33) / 11)) * math.pi); q = us16("s", stand(head=(4, 0 + tilt, 8 * math.sin(i / 44 * 6.28))), T3(0, 0, 0)); U = q["U"]
        for j, s in enumerate((1, -1)):
            y = s * .27 * math.cos(w); x = .30 + s * .10 * math.sin(w); z = .115 + s * .13 * math.sin(w) + .012 * math.sin(i * .5 + j); h = V((x, y, z)); arm(f"a{j}", q, s, V((.12, s * .33 * (.55 + .45 * math.cos(w)), .02 + .3 * (z - .11))), h + V((-.02, 0, .03)), (.45, -s * .15, .35), (.2, 0, -1), "blue", "paper", thumb=.6)
            c = q["Mc"] @ (h * U); b[j].set(Matrix.Translation(c + V((.10, 0, -.315))) @ E(0, 14, 34 + 6 * math.sin(w)) @ SC_(.56) @ T3(.16, 0, .06))
    return loop(n, build, CA, a=dict(hz=HZ(CA)))
CH = ((6.0, 0, 1.05), (0, 0, .98), 72)
def shop(x=-.8):
    [bx(f"wl{i}", T3(x, -2.4 + i * .40, 1.6), (.05, .193, 2.6), "wood", .012) for i in range(13)]; bx("wbk", T3(x - .08, 0, 1.6), (.03, 4, 2.6), "boot", 0)
    for z in (2.05, -.18): bx(f"sf{z}", T3(x + .28, 0, z), (.30, 3, .045), "khaki", .01); [bx(f"sb{z}{y}", T3(x + .16, y, z - .13), (.10, .03, .10), "wood", .01) for y in (-.7, .7)]
def s_h(n=36):
    """밑창에 쇠 징이 줄줄이 박힌다"""
    shop(); M = T3(.0, 0, .93) @ E(0, 0, 8) @ E(0, -90, 0) @ SC_(1.5) @ T3(-.02, 0, .10); boot("w", M, {**WW1, "nails": 0}, 1, bow=False, detail=True); N = sorted(nails(1), key=lambda q: -q[0]); rows = [N[i:i + 3] for i in range(0, len(N), 3)]; G_ = []
    for j, r in enumerate(rows):
        with Grp() as g: [nail(Lo(M), f"n{j}{k}", x, y, WW1) for k, (x, y) in enumerate(r)]
        G_.append(g)
    with Grp() as hm:
        rod("hh", (.34, 0, 0), (.34, .30, -1.05), .042, "khaki", .050, 14); rod("h1", (.10, 0, 0), (.46, 0, 0), .085, "steel", .075, 18); rod("h2", (.02, 0, 0), (.10, 0, 0), .115, "steel", .105, 20); rod("h3", (.46, 0, 0), (.60, 0, 0), .075, "steel", .030, 14)
        palm("hg", T3(.36, .23, -.80) @ E(-16, 0, 0) @ E(0, 0, 160) @ SC_(1.5), 1, -1, "skind", 0, .2); W0, W1 = arr(.40, .27, -.90), arr(.95, .75, -1.95); nets("hs", lambda p: cone(p, W0, W1, .115, .21) - .03 * vn(p / .10 + 2) - .008 * np.sin(p[..., 2] / .03 + 3 * vn(p / .2)), np.minimum(W0, W1) - .35, np.maximum(W0, W1) + .35, "khaki", .02)
    def an(i):
        j = i / 3.4; k = int(j); f = j - k; tip = lambda r: M @ V((sum(x for x, _ in r) / len(r), sum(y for _, y in r) / len(r), -WW1["th"] - (WW1["heel"] if r[0][0] < -.165 else 0) - .02))
        for q, g in enumerate(G_):
            g.show(q <= k); out = 0 if q < k or f > .55 else .16; g.set(T3(out, 0, 0))
        r = rows[min(k, len(rows) - 1)]; c = tip(r); away = .10 + .42 * (1 - f / .55) if f < .55 else .02 + .30 * (f - .55) / .45; hm.set(T3(c.x + away, c.y, c.z) @ E(0, 24 * (away - .02) * 1.6, 0) if k < len(rows) else T3(9, 0, 0)); return dict(a=dict(hit=c))
    return dict(cam=CH, n=n, anim=an, sun=(.55, .62, .50), a={})
CU = ((-4.05, -5.75, 1.00), (.03, 0, .84), 62)
def slope(x): return np.asarray(x) * .12
def s_u(n=30):
    """한 걸음: 앞발이 내려와 땅을 딛고, 뒤로 떨어진 발은 뒤꿈치부터 들리며 밑창의 쇠 징을 보인다(두 발이 겹치지 않는 구간만)"""
    X, Y = np.linspace(-7, 7, 260), np.linspace(-6, 9, 240); gx, gy = np.meshgrid(X, Y, indexing="ij"); far = np.clip((np.abs(gy) - .45) / .6, .12, 1); Z = slope(gx) + ((S.noise2(gx * 1.3 + 30, gy * 1.3 + 30, 3) - .5) * .16 + (S.noise2(gx * 5 + 30, gy * 5 + 30, 5) - .5) * .06) * far + np.clip(gy - 1, 0, 9) * .10; i = np.arange(260 * 240).reshape(260, 240); f = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    mesh("gr", np.stack([gx, gy, Z], -1).reshape(-1, 3).tolist(), f.tolist(), "soil", True); rn = random.Random(3)
    for k in range(16): x, y = rn.uniform(-2.6, 3), rn.choice((rn.uniform(-1.6, -.9), rn.uniform(.9, 3.5))); S.rock(x, y, rn.uniform(.06, .17), 40 + k, float(slope(x)) + max(0, y - 1) * .1)
    for k in range(44):
        x, y = rn.uniform(-3, 4.4), rn.choice((rn.uniform(-1.9, -.8), rn.uniform(.8, 4))); z = float(slope(x)) + max(0, y - 1) * .1; [rod(f"g{k}{q}", (x + rn.uniform(-.04, .04), y, z), (x + rn.uniform(-.10, .10), y, z + rn.uniform(.10, .24)), .012, "uni", .002, 4) for q in range(5)]
    [rod(f"wp{k}", (-3 + k * 1.5, 3.6, -1), (-3 + k * 1.5, 3.6, 1.6 + .18 * k), .05, "wood") for k in range(8)]; [rod(f"wr{k}{z}", (-3 + k * 1.5, 3.6, .85 + .18 * k + z), (-1.5 + k * 1.5, 3.6, 1.03 + .18 * k + z), .014, "steel") for k in range(7) for z in (0, .32, .62)]
    sc = .80; sl = math.degrees(math.atan(.12)); L_ = []; dep = WW1["th"] + .018
    for j, lr in enumerate((1, -1)):
        with Grp() as g:
            boot(f"b{j}", I4, {**WW1, "nails": 0}, lr, detail=True); B = Lo(I4)
            for q, (x, y) in enumerate(nails(lr)): z = -WW1["th"] - (WW1["heel"] if x < -.165 else 0); B.rod(f"n{j}{q}", (x, y, z + .01), (x, y, z - .020), .027, "steel", .019, 10)      # 멀리서도 보이게 조금 큰 징
        L_.append(g)
    def foot(t, j):                                                                                      # → 발볼이 닿는 x, 들린 높이, 숙임(+ = 뒤꿈치 들림)
        if j == 0: e = ease(min(1, t / .5)); return .34 + .36 * e, .24 * (1 - e) ** 1.3, 4 - 24 * (1 - e)
        e = ease(max(0, min(1, (t - .10) / .90))); q = ease(max(0, min(1, (t - .80) / 1.0))); return -.52 + .06 * q, .30 * q, 4 + 56 * e + 22 * q
    def build(p, i):
        t = i / 16; hipx = -.02 + .20 * t / 1.8
        for j, y in enumerate((.20, -.20)):
            x, lf, pt = foot(t, j); M = Matrix.Translation(V((x, y, float(slope(x)) + lf + .004))) @ E(0, pt - sl, 0) @ Matrix.Translation(V((-.24 * sc, 0, dep * sc))) @ SC_(sc); L_[j].set(M); a = M @ V((-.19, 0, .56)); th = math.radians(8 + .62 * max(0, pt)); d = V((math.sin(th), 0, math.cos(th))) * .86
            for r in range(9): q0, q1 = a + d * (r / 9), a + d * ((r + 1.25) / 9); rod(f"pt{j}{r}", q0, q1, .138 + .010 * r, "khaki", .148 + .010 * r, 20)
            kp = a + d * 1.08; hp = V((hipx, y * .9, 2.75)); A_, B_ = np.array(tuple(kp - d * .10)), np.array(tuple(hp)); nets(f"th{j}", lambda p, A_=A_, B_=B_: cone(p, A_, B_, .25, .33) - .035 * vn(p / .16), np.minimum(A_, B_) - .45, np.maximum(A_, B_) + .45, "khaki", .035)
        g = lambda j: V((foot(t, j)[0], (.20, -.20)[j], float(slope(foot(t, j)[0])))); return dict(f0=g(0), f1=g(1))
    return loop(n, build, CU, a=dict(hz=HZ(CU)))
def dish(M, U, c="uni2"):
    """접시 모양 철모"""
    P = [(.0, .30), (.10, .292), (.18, .262), (.235, .205), (.262, .140), (.275, .105), (.40, .085), (.405, .072), (.27, .088)]; n = 40; vs = [M @ (V((r * math.cos(a), r * math.sin(a), z)) * U) for r, z in P for a in [2 * math.pi * j / n for j in range(n)]]; mesh("dsh", vs, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(P) - 1) for j in range(n)], c, True)
CT = ((7.15, -.2, 1.76), (0, 0, 1.12), 64)
def sbag(name, M, seed): return nets(name, lambda p: rbox(p, M, (.17, .33, .105), .085) - .020 * vn(p / .10 + seed) - .006 * vn(p / .022 + seed), M.translation - V((.5, .5, .3)), M.translation + V((.5, .5, .3)), "bag" if seed % 3 else "khaki", .022)
def s_tr(n=48):
    """물이 고인 참호에 앉아 젖은 군화를 감싸 쥔다(맨발은 보이지 않는다)"""
    rn = random.Random(2); [bx(f"p{i}", T3(-.75 + rn.uniform(-.02, .02), 0, .12 + i * .225) @ E(rn.uniform(-.8, .8), 0, 0), (.04, 3.2, .105), "wood", .012) for i in range(10)]; [bx(f"v{i}", T3(-.66, -2.4 + i * 1.6, 1.0), (.05, .07, 1.3), "wood", .012) for i in range(4)]; bx("bk", T3(-.9, 0, 1), (.06, 3.4, 1.3), "boot", 0)
    k = 0
    for r in range(3):
        for y in np.arange(-2.6, 2.7, .66): sbag(f"s{k}", T3(-.86 - .10 * r + rn.uniform(-.03, .03), y + (r % 2) * .33, 2.38 + r * .19) @ E(0, 0, 0 + rn.uniform(-4, 4)), k); k += 1
    bx("st", T3(-.30, 0, .22), (.38, 3, .24), "wood", .02); [bx(f"stp{i}", T3(-.28, -2.6 + i * .52, .475), (.40, .25, .022), "khaki", .008) for i in range(11)]; [bx(f"db{i}", T3(1.2, -2.6 + i * .30, -.06), (1.5, .13, .02), "wood", .008) for i in range(18)]
    rod("mug", (-.15, .78, .50), (-.15, .78, .64), .075, "steel", .078, 16); rod("shl", (-.55, -.95, .5), (-.62, -1.05, 1.7), .030, "khaki"); bx("shh", T3(-.625, -1.06, 1.86) @ E(6, -4, 0), (.022, .13, .19), "steel", .02)
    nx, ny = 110, 130; X, Y = np.linspace(.02, 4.6, nx), np.linspace(-3, 3, ny); gx, gy = np.meshgrid(X, Y, indexing="ij"); ix = np.arange(nx * ny).reshape(nx, ny); F_ = np.stack([ix[:-1, :-1], ix[1:, :-1], ix[1:, 1:], ix[:-1, 1:]], -1).reshape(-1, 4).tolist()
    b = [grpboot(f"b{i}", WW1, lr) for i, lr in enumerate((1, -1))]; WZ = (.265, .375)                    # 물 높이: 밑창 → 발목
    def build(p, i):
        z0 = WZ[0] + (WZ[1] - WZ[0]) * ease(min(1, i / 34)); ph = 2 * math.pi * p; Z = z0 + .012 * np.sin(gx * 7 + ph * 2 + 2 * S.noise2(gx * 1.5 + 20, gy * 1.5 + 20, 4)) + .010 * np.sin(gy * 9 - ph * 2 + gx * 3); mesh("wat", np.stack([gx, gy, Z], -1).reshape(-1, 3).tolist(), F_, "water", True); sh = 1.1 * math.sin(i * 2.1)
        q = person("s", pose(pel=(0, 0, .62), hip=(12, 0, 0), chest=(16, sh, 0), head=(6 + sh, 0, -6), fl=(.52, .20, .16), fr=(.52, -.20, .16), hl=(.52, .20, .60), hr=(.52, -.20, .60), kl=(.4, .5, 1), kr=(.4, -.5, 1)), dict(top="khaki", bot="khaki", boot="wood", hat="hair", hair="wood", cargo=False, anchor="pel"), ("belt",), T3(-.28, 0, .02), cut=("boot0", "boot1")); dish(q["Mh"] @ E(0, -5, 0), q["U"])
        for j, s in enumerate((1, -1)): a = q["ankL" if s > 0 else "ankR"]; b[j].set(Matrix.Translation(a + V((.10, 0, -.17))) @ E(0, -8, s * 10) @ SC_(.56))
        return dict(wl=V((.9, .8, z0)), ft=q["ankL"], dr=q["head"] + V((0, .3, .3)))
    return loop(n, build, CT, a=dict(hz=HZ(CT)))
def leaf(name, o, yaw, L_, bendk, c, w=.16):
    """큰 잎(가운데 맥이 접힌 판)"""
    vs, fs = [], []; n = 9; M = T3(*o) @ E(0, 0, yaw)
    for i in range(n + 1): u = i / n; x = L_ * u * math.cos(bendk * u * .6); z = L_ * (.75 * u - bendk * .62 * u * u); ww = w * L_ * math.sin(math.pi * min(1, u * .96 + .03)) ** .7; vs += [M @ V((x, -ww, z + .22 * ww)), M @ V((x, 0, z)), M @ V((x, ww, z + .22 * ww))]
    for i in range(n): fs += [(i * 3, i * 3 + 1, i * 3 + 4, i * 3 + 3), (i * 3 + 1, i * 3 + 2, i * 3 + 5, i * 3 + 4)]
    mesh(name, vs, fs, c, False); rod(name + "r", M @ V((0, 0, 0)), M @ V((L_ * .55, 0, L_ * (.75 * .55 - bendk * .62 * .3))), .012, "uni2", .004, 5)
def jungle(front=True, seed=4):
    S.terrain(flat=20, seed=seed); rn = random.Random(seed); C_ = ("uni", "uni2", "canopy", "canopy2")
    for i in range(16): x, y = -4 + i * .52 + rn.uniform(-.2, .2), rn.uniform(2.0, 3.6); [leaf(f"l{i}{j}", (x, y, .0), rn.uniform(0, 360), rn.uniform(.9, 1.7), rn.uniform(.7, 1.3), C_[(i + j) % 4], .13) for j in range(6)]
    for i in range(9): x = -4.4 + i * 1.1 + rn.uniform(-.3, .3); y = rn.uniform(4.2, 7); r = rn.uniform(.16, .30); rod(f"tk{i}", (x, y, 0), (x + rn.uniform(-.3, .3), y, 9), r, "boot" if i % 2 else "wood", r * .8, 14); [rod(f"vn{i}{k}", (x + .5 + k * .1, y - .3, 8), (x + .3 + k * .2, y - .3, rn.uniform(1.6, 3)), .025, "uni2") for k in range(2)]
    for i in range(11): r = rn.uniform(1.0, 1.5); o = arr(-5 + i * 1.0 + rn.uniform(-.2, .2), rn.uniform(8, 9.5), (.9, 2.7, 4.5)[i % 3] + rn.uniform(-.3, .4)); nets(f"bs{i}", lambda p, o=o, r=r: np.linalg.norm((p - o) / (1, 1, 1.15), axis=-1) - r - .55 * (vn(p / .30 + i) - .5) - .22 * (vn(p / .11) - .5), o - r * 1.6, o + r * 1.6, C_[2 + i % 2], .085)
    for i in range(8): x, y = -4 + i * 1.1, 6.4 + (i % 2) * .5; [leaf(f"h{i}{j}", (x, y, rn.uniform(2.6, 5.2)), rn.uniform(200, 340), rn.uniform(1.0, 1.8), rn.uniform(1.4, 2.2), C_[(i + j) % 4], .14) for j in range(3)]
    if front: [leaf(f"f{i}{j}", (x, -1.35, -.05), a, .62, 1.0, C_[(i + j) % 4], .15) for i, x in enumerate((-1.25, 1.35)) for j, a in enumerate((20, 80, 140, 200, 260, 320))]
    for i in range(10): S.rock(rn.uniform(-2.6, 2.6), rn.uniform(.9, 1.8), rn.uniform(.06, .16), 60 + i)
CJ = ((.55, -7.0, 1.35), (.0, 0, .86), 70)
MJ = E(0, 0, 14) @ SC_(1.42)
def s_j():
    jungle(); M = T3(-.05, 0, .16) @ MJ; q = boot("j", M, JUNG, 1); return dict(cam=CJ, a=dict(hz=HZ(CJ), d0=q["drain"][0], d1=q["drain"][1], top=M @ V((-.2, 0, .8)), sole=M @ V((.3, -.18, -.05))))
def s_w(n=40):
    """물웅덩이에 빠졌다가 들어 올린 군화. 물줄기는 2D(앵커 d0·d1·wl)"""
    jungle(False); nx, ny = 150, 120; X, Y = np.linspace(-2.6, 2.6, nx), np.linspace(-2.2, 1.5, ny); gx, gy = np.meshgrid(X, Y, indexing="ij"); ix = np.arange(nx * ny).reshape(nx, ny); rad = np.hypot(gx / 2.4, (gy + .25) / 1.55) + .10 * (S.noise2(gx * 1.6 + 20, gy * 1.6 + 20, 6) - .5); F_ = np.stack([ix[:-1, :-1], ix[1:, :-1], ix[1:, 1:], ix[:-1, 1:]], -1).reshape(-1, 4); F_ = F_[(rad.reshape(-1)[F_] < .98).all(1)].tolist(); g = grpboot("j", JUNG, 1); R0 = np.hypot(gx + .05, gy)
    rn = random.Random(3); [S.rock(2.45 * math.cos(a) + rn.uniform(-.08, .08), -.25 + 1.6 * math.sin(a), rn.uniform(.07, .17), 90 + i) for i, a in enumerate(np.linspace(0, 6.1, 22))]
    def build(p, i):
        z = 1.15 * (1 - ease(i / 6)) if i < 8 else 1.02 * ease((i - 10) / 9); z += .012 * math.sin(i * .7) * (i > 19); tip = 0 if i < 10 else 9 * ease((i - 10) / 9); M = T3(-.05, 0, .02 + z) @ E(0, tip, 0) @ MJ @ SC_(.92); g.set(M); hitt = max(0, i - 5); A_ = (.09 * math.exp(-hitt / 9) if i >= 5 else 0) + (.035 if i > 14 else .0); Z = .10 + .008 * np.sin(gx * 6 + p * 12.6 + 3 * S.noise2(gx + 20, gy + 20, 3)) + A_ * np.sin(R0 * 13 - i * 1.25) * np.exp(-R0 * 1.1); mesh("wat", np.stack([gx, gy, Z], -1).reshape(-1, 3).tolist(), F_, "water", True)
        a, b_ = M @ V((-.19, 0, .74)), M @ V((-.10, 0, 1.9)); nets("leg", lambda q: cone(q, np.array(tuple(a)), np.array(tuple(b_)), .235, .33) - .05 * vn(q / .15 + 3) - .014 * np.sin((q[..., 2] - a.z) / .05 + 3 * vn(q / .3)), np.array(tuple(a)) - .5, np.array(tuple(b_)) + .6, "uni", .028)
        return {f"d{j}": M @ V(tuple(q)) for j, q in enumerate(drains(lambda q: upper(q, JUNG, 1), 1))} | dict(wl=V((.1, -.55, .10)), hit=V((0, -.2, .1)))
    return loop(n, build, CJ, a=dict(hz=HZ(CJ)))
CC = ((.10, -7.0, 1.00), (.0, 0, .84), 74)
CC2 = ((.10, -7.0, 1.24), (.0, 0, 1.06), 74)
CUT = {**JUNG, "th": .165, "heel": .02}
def bench(c="wood"):
    [bx(f"wl{i}", T3(-3 + i * .46, 2.2, 1.6), (.222, .05, 2.8), c, .012) for i in range(14)]; bx("wb", T3(0, 2.3, 1.6), (4, .03, 2.8), "boot", 0)
def s_wc(n=26):
    """반으로 자른 군화: 안쪽 물이 구멍 높이까지 빠진다"""
    jungle(False, 6); M = T3(-.05, 0, .22) @ SC_(1.45); boot("c", M, CUT, -1, cut="y"); f = lambda p, g=0.: upper(p, CUT, -1, g); B = Lo(M); D_ = [ray(f, (x, .02, .125), (0, 1, .02))[0] for x in (-.02, .10)]
    for i, q in enumerate(D_): B.rod(f"g{i}", q - arr(0, .040, 0), q - arr(0, .022, 0), .034, "steel", verts=18); B.rod(f"h{i}", q - arr(0, .043, 0), q - arr(0, .038, 0), .021, "gun", verts=14)
    sock = None
    def build(p, i):
        lv = .60 - .455 * ease(i / 22); w = lambda q: np.maximum(np.maximum(f(q, -.028), .058 - q[..., 2]), np.maximum(q[..., 2] - lv - .010 * np.sin(q[..., 0] * 24 + i * 1.1) - .006 * np.sin(q[..., 0] * 41 - i * .9), -(q[..., 1] - cy(q[..., 0], -1)) - .0)); B.nets("wa", w, LOB, HIB, "water", .011); return {f"g{j}": M @ V(tuple(q)) for j, q in enumerate(D_)} | dict(lv=M @ V((-.2, 0, lv)))
    return loop(n, build, CC, a=dict(hz=HZ(CC)))
def plate(name, M, c="steel", dx=0.0, fab=False):
    B = Lo(M @ T3(dx, 0, 0)); f = lambda p: np.maximum(np.maximum(outl(p[..., 0], p[..., 1], -1, -.012), np.abs(p[..., 2] + .060) - (.021 if not fab else .023)), -(p[..., 1] - cy(p[..., 0], -1)) - .016)
    if not fab: B.nets(name, f, LOB, HIB, c, .0095); return
    for q, cc in ((0, "paper"), (1, "mustard")): B.nets(f"{name}{q}", lambda p, q=q: np.maximum(f(p), .010 * ((np.floor((p[..., 0] + (np.floor((p[..., 2] + .060) / .0153) % 2) * .024) / .024) % 2) != q) - .001), LOB, HIB, cc, .0085)
def foot(M):
    """양말 신은 발(단면 속, 자르지 않은 덩이)"""
    f = lambda p, g=0.: upper(p, CUT, -1, g); Lo(M).nets("sock", lambda p: np.maximum(np.maximum(f(p, -.040), .070 - p[..., 2]) - .004 * np.sin((p[..., 2] - .2 * p[..., 0]) / .008) * (p[..., 2] > .32), -9), LOB, HIB, "cream", .0105)
def stake(x, y, z0, h, i=0, lean=(0, 0), c="khaki"): a, b = V((x, y, z0)), V((x + lean[0], y + lean[1], z0 + h * .80)); d = b - a; rod(f"k{i}", a, b, .050, c, .044, 14); rod(f"kt{i}", b, a + d * 1.25, .044, "paper", .003, 14); [rod(f"kr{i}{q}", a + d * q, a + d * (q + .035), .054, "wood", .054, 14) for q in (.28, .66)]; return a + d * 1.25
def s_p(n=30):
    """밑창 단면: 말뚝을 밟아도 철판이 끝을 막는다"""
    jungle(False, 6)
    with Grp() as g: boot("c", SC_(1.45), CUT, -1, cut="y"); plate("pl", SC_(1.45)); foot(SC_(1.45))
    tipz = .50; tp = stake(.16, -.045, -.10, (tipz + .10) , 0); [stake(x, y, -.05, h, 3 + i, l) for i, (x, y, h, l) in enumerate(((-1.05, .55, .42, (-.05, 0)), (.95, .60, .46, (.06, 0)), (-.55, .8, .40, (0, 0)), (1.35, .25, .38, (.05, 0)), (-1.35, .2, .36, (-.06, 0))))]
    zc = tp.z + (.060 + .021) * 1.45 + .002
    def an(i): u = ease(i / 9); q = i - 9; z = zc + .62 * (1 - u) + (.040 * abs(math.sin(q * .55)) * math.exp(-q / 7) if q > 0 else 0); M = T3(-.05, 0, z) @ E(0, 7 * (1 - u) + (1.6 * math.sin(q * .55) * math.exp(-q / 7) if q > 0 else 0), 0); g.set(M); return dict(a=dict(tip=tp, pl=M @ V((-.45, -.05, -.060 * 1.45)), pr=M @ V((.42, -.1, -.060 * 1.45))))
    return dict(cam=CC2, n=n, anim=an, a=dict(hz=HZ(CC2)))
def s_fx(n=30):
    """철판이 빠지고 천 층이 들어간다"""
    bench("paper"); bx("tb", T3(0, .8, .02), (4, 1.6, .10), "blanket", .02); [bx(f"tf{i}", T3(-3 + i * .75, -.72, -1.1), (.365, .05, 1.0), "teal", .015) for i in range(9)]; M = T3(-.05, 0, .37) @ SC_(1.45); boot("c", M, {**CUT, **{k: NEW[k] for k in ("up", "sole", "lace", "shaft", "strap", "facing", "counter", "stitch", "eye", "collar")}}, -1, cut="y"); foot(M)
    with Grp() as a: plate("pl", M)
    with Grp() as b: plate("fb", M, fab=True)
    def an(i): u = ease((i - 3) / 9); v = ease((i - 13) / 10); a.set(T3(-2.6 * u, -.10 * min(1, u * 8), -.0)); b.set(T3(2.6 * (1 - v), -.10 * min(1, (1 - v) * 8), 0)); return dict(a=dict(pl=M @ V((-.36, -.05, -.060)), pr=M @ V((.40, -.05, -.060))))
    return dict(cam=CC2, n=n, anim=an, a={})
CP = ((2.6, -7.4, 2.45), (0, 0, .87), 74)
def pair(st, M=I4, k=1.0, lr=(1, -1)):
    for i, s in enumerate((1, -1)): boot(f"p{i}", M @ T3(.10 * (i == 1), s * .27 * k, .12 * k) @ E(0, 0, s * 5) @ SC_(k), st, lr[i])
def ground_wood():
    [bx(f"fl{i}", T3(-6 + i * .52, 0, -.03), (.25, 6, .03), "wood", .008) for i in range(24)]; bx("bw", T3(0, 4.6, 1.6), (7, .1, 2.4), "wall", 0); [bx(f"bp{i}", T3(-6 + i * 1.0, 4.45, 1.5), (.47, .06, 2.6), "paper", .02) for i in range(13)]; bx("bs", T3(0, 4.36, .22), (7, .06, .22), "wood", .02)
def s_nw(): ground_wood(); pair(NEW, E(0, 0, -62), 1.62); return dict(cam=CP, a=dict(sole=V((0, 0, .1))))
KOR3 = ({**KOR, "top": .80}, {**KOR, "top": .74, "toe": None, "rows": 7, "stitch": "paper"}, {**KOR, "top": .84, "counter": "web", "facing": "web", "rows": 9})
CK = ((0, -8.6, 2.5), (0, 0, 1.18), 66)
def s_kr(n=34):
    """상자 셋이 열리고 새 전투화가 한 켤레씩 나온다"""
    ground_wood(); G_ = []; Pz = [(-.62, 0, .0), (.62, 0, .0), (0, .75, 1.02)]; bx("sh", T3(0, .95, .98), (1.5, .55, .05), "khaki", .02); [bx(f"sl{s}", T3(s * 1.35, .95, .48), (.06, .45, .48), "wood", .02) for s in (-1, 1)]
    for j, (x, y, z) in enumerate(Pz):
        bx(f"bf{j}", T3(x, y - .40, z + .20), (.50, .02, .20), "khaki", .006); bx(f"bb{j}", T3(x, y + .40, z + .20), (.50, .02, .20), "khaki", .006); [bx(f"bs{j}{s}", T3(x + s * .49, y, z + .20), (.02, .40, .20), "khaki", .006) for s in (-1, 1)]; bx(f"bl{j}", T3(x, y - .424, z + .20), (.13, .006, .07), "paper", .003); bx(f"bi{j}", T3(x, y, z + .02), (.48, .39, .015), "wood", 0)
        with Grp() as lid: bx(f"ld{j}", T3(0, -.42, .02), (.525, .43, .022), "khaki", .008); bx(f"le{j}", T3(0, -.85, -.03), (.525, .015, .065), "khaki", .006)
        with Grp() as pr: [boot(f"k{j}{s}", T3(s * .215, 0, .13) @ E(0, 0, -90 + s * 7) @ SC_(.70), KOR3[j], s, res=.012) for s in (1, -1)]
        G_.append((lid, pr))
    def an(i):
        for j, (x, y, z) in enumerate(Pz):
            t = i - j * 5; o = ease((t - 1) / 7); r = ease((t - 6) / 9); G_[j][0].set(T3(x, y + .42, z + .42) @ E(-112 * o, 0, 0)); G_[j][1].set(T3(x, y + .03, z - .62 + .86 * r + .05 * math.sin(math.pi * min(1, max(0, (t - 6) / 9))))); G_[j][1].show(t > 4)
        return {}
    return dict(cam=CK, n=n, anim=an, a={f"b{j}": V((x, y - .1, z + .9)) for j, (x, y, z) in enumerate(Pz)})
CL = ((1.6, -7.2, 2.3), (.0, 0, .92), 74)
def s_kt(n=22):
    """장갑손 둘이 끈을 당겨 묶는다"""
    ground_wood(); M = T3(-.12, 0, .16) @ E(0, 0, -34) @ SC_(1.45); boot("k", M, KOR, 1, bow=False); f = lambda p: upper(p, KOR, 1); R_ = eyelets(KOR, 1, f); T_ = [M @ V(tuple(p + nn * .03)) for p, nn in R_[-1]]; kn = (T_[0] + T_[1]) / 2 + (M.to_3x3() @ V((.05, 0, .01)))
    a, b_ = M @ V((-.19, 0, .72)), M @ V((-.26, 0, 1.9)); nets("leg", lambda q: cone(q, np.array(tuple(a)), np.array(tuple(b_)), .245, .33) - .05 * vn(q / .16 + 3) - .012 * np.sin((q[..., 2] - a.z) / .05 + 3 * vn(q / .3)), np.array(tuple(a)) - .5, np.array(tuple(b_)) + .5, "uni", .02)
    def build(p, i):
        u = .5 - .5 * math.cos(2 * math.pi * p); lp = .45 + .55 * u; nets("kn", lambda q: np.linalg.norm(q - np.array(tuple(kn)), axis=-1) - .038, np.array(tuple(kn)) - .06, np.array(tuple(kn)) + .06, "web", .010); [rod(f"kk{j}", T_[j], kn, .017, "web") for j in (0, 1)]
        for j, s in enumerate((1, -1)):
            side = M.to_3x3() @ V((.10, s * 1.0, 0)); side = side.normalized(); h = kn + side * (.20 + .24 * lp) + V((0, -.12, .02 + .04 * lp)); up = V((0, 0, 1)); P = [kn, kn + side * .10 * lp + up * .10, kn + side * (.12 + .16 * lp) + up * .11 + V((0, -.08, 0)), h]; [rod(f"lo{j}{q}", P[q], P[q + 1], .017, "web") for q in range(3)]; P2 = [h, h - up * .05 - side * .10 * lp, kn + side * .08 - up * .05, kn]; [rod(f"lp{j}{q}", P2[q], P2[q + 1], .017, "web") for q in range(3)]; [rod(f"tl{j}{q}", h + V((0, 0, -.09 * q)) + side * .02 * q, h + V((0, 0, -.09 * (q + 1))) + side * .02 * (q + 1), .017, "web") for q in range(3)]
            z = (-side + V((0, 0, -.35))).normalized(); x = V((0, 1, 0)); x = (x - z * x.dot(z)).normalized(); y = z.cross(x); Mh = Matrix((x, y, z)).transposed().to_4x4(); Mh.translation = h + side * .10 + V((0, -.03, .03)); palm(f"pm{j}", Mh @ SC_(1.75), 1, s, "skind", 0, 1.0, .0075); q0 = np.array(tuple(Mh @ V((0, 0, -.11)))); q1 = q0 + np.array(tuple(side)) * .95 + arr(0, -.1, .42); nets(f"sl{j}", lambda q, q0=q0, q1=q1: cone(q, q0, q1, .135, .20) - .035 * vn(q / .12), np.minimum(q0, q1) - .35, np.maximum(q0, q1) + .35, "uni", .022)
        return dict(kn=kn)
    return loop(n, build, CL, a={})
CG = ((.7, -7.2, 1.90), (.0, 0, .96), 74)
def s_gl(n=34):
    """바늘·실은 옆으로 치워지고, 밑창과 가죽이 접착제로 꾹 붙는다"""
    ground_wood(); M = T3(-.05, 0, .26) @ E(0, 0, 10) @ SC_(1.42); bx("tb", T3(0, .1, .03), (1.35, .75, .05), "khaki", .015)
    with Grp() as so: boot("s", M, KOR, 1, up=False)
    with Grp() as gl: Lo(M).nets("gu", lambda p: np.maximum(outl(p[..., 0], p[..., 1], 1, -.004 + .006 * 0) - .010 * np.sin(p[..., 0] * 40) * 0, np.abs(p[..., 2] - .030) - .012 - .005 * vn(p / .03)), LOB, HIB, "mustard", .0105)
    with Grp() as up_: boot("u", M, KOR, 1, sole=False)
    with Grp() as nd:
        rod("nd", (-.42, 0, 0), (.42, 0, .10), .020, "steel", .004, 10); rod("ne", (-.50, 0, -.01), (-.42, 0, 0), .020, "steel", .022, 10); P = [(-.47, 0, 0), (-.62, -.02, .12), (-.52, -.03, .30), (-.22, -.02, .34), (-.02, 0, .22), (.20, 0, .26), (.34, 0, .40), (.60, 0, .38)]; [rod(f"th{q}", P[q], P[q + 1], .012, "red") for q in range(len(P) - 1)]
        rod("sp", (-.08, .0, .52), (-.08, 0, .86), .10, "red", .10, 18); [rod(f"sq{z}", (-.08, 0, z), (-.08, 0, z + .045), .145, "wood", .145, 18) for z in (.48, .85)]; rod("ts", (-.02, -.10, .62), (.60, 0, .38), .010, "red")
    def an(i):
        a = ease(i / 9); d = 1 - ease((i - 14) / 8); q = i - 21; sq = .035 * math.exp(-q / 3) * math.cos(q * 1.3) if q > 0 else 0; nd.set(T3(.05 - 2.3 * a, -.75, .75 + .25 * math.sin(a * 3)) @ E(0, -30 * a, 0)); O = Matrix.Translation(V((0, 0, .26))); sqz = O @ Matrix.Diagonal((1 + sq * .5, 1 + sq * .5, 1 - sq, 1)) @ O.inverted(); so.set(sqz); gl.set(sqz); gl.show(i >= 9); up_.set(T3(0, 0, .52 * d + .03 * (d > 0)) @ sqz); return dict(a=dict(gl=M @ V((.30, -.16, .03)), nd=V((.05 - 2.3 * a, -.75, .9))))
    return dict(cam=CG, n=n, anim=an, a={})
def s_e(st, lr): ground_wood(); pair(st, E(0, 0, -62), 1.62, lr); return dict(cam=CP, a={})
SHOTS = dict(t0=s_t0, a=s_a, h=s_h, u=s_u, tr=s_tr, j=s_j, w=s_w, wc=s_wc, p=s_p, fx=s_fx, nw=s_nw, kr=s_kr, kt=s_kt, gl=s_gl, ek=lambda: s_e(KOR, (1, -1)), eo=lambda: s_e(S1816, (0, 0)))
if __name__ == "__main__": main(SHOTS)
