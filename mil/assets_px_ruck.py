"""MD141 행군 배낭 3D(부대 표시 없음, 몸·뼈·압력계는 원리 설명용 개략): 틀 없는 배낭·틀과 넓은 허리벨트가 있는 배낭을 멘 캐릭터, 어깨 압력계, 무게 화살표, 골반뼈.
샷: a(배낭이 떨어져 어깨에 얹힘 48) b(틀 없는 배낭이 처짐 48) c(틀이 펴지고 벨트가 감김 48) d(행군하며 화살표가 갈 곳을 찾음 44) e(무게가 골반→다리→땅 54) x(e와 같은 자리 뼈·화살표) f(어깨와 골반을 같은 힘으로 누름 48) g(벨트가 흘러내렸다 골반뼈 위에 걸림 70) y(g의 골반뼈) i(끈을 당겼다가 벨트를 풂 66)
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_ruck.py 샷,샷 out/MD141/px3 [장번호]"""
from assets_px_people import *
import assets_px_land as LD
from px_tank_mat import TM
S.M.update({k: c for k, (c, _) in TM.items()})
HZ = lambda cam: (lambda a, b: V((a.x + (b.x - a.x) * 9000, a.y + (b.y - a.y) * 9000, a.z)))(V(cam[0]), V(cam[1]))
class Grp:
    def __enter__(s): s.b = set(bpy.data.objects); return s
    def __exit__(s, *e): bpy.context.view_layer.update(); s.o = [(o, o.matrix_world.copy()) for o in bpy.data.objects if o not in s.b]
    def set(s, M):
        for o, w in s.o: o.matrix_world = M @ w
    def show(s, on=True):
        for o, _ in s.o: o.hide_render = not on
class Var:
    """값(0~1)을 n단계로 나눠 한 번만 만들고 골라 보이는 부품"""
    def __init__(s, build, n=10): s.f, s.n, s.g = build, n, {}
    def at(s, v, M=Matrix.Identity(4)):
        k = round(max(0, min(1, v)) * s.n)
        if k not in s.g:
            with Grp() as g: s.f(k / s.n)
            s.g[k] = g
        for q, g in s.g.items(): g.show(q == k)
        s.g[k].set(M)
def tent(x, y, s=1.0, c="canopy"):
    P = [(x, y - 1.1 * s, 0), (x, y + 1.1 * s, 0), (x, y, 1.7 * s)]; Q_ = [(a - 2.4 * s, b, z) for a, b, z in P]; mesh(f"te{x}{y}", P + Q_, [(0, 1, 2), (0, 2, 5, 3), (1, 4, 5, 2), (3, 5, 4)], c); mesh(f"td{x}{y}", [(x + .02, y - .34 * s, 0), (x + .02, y + .34 * s, 0), (x + .02, y, 1.35 * s)], [(0, 1, 2)], "boot")
    rod(f"tp{x}{y}", (x + .03, y, 0), (x + .03, y, 1.86 * s), .035, "wood"); [rod(f"tr{x}{y}{e}", (x, y + e * 1.1 * s, .02), (x + .5, y + e * 1.5 * s, 0), .012, "khaki") for e in (-1, 1)]; [rod(f"ts{x}{y}{k}", (x - .6 * k, y, 1.7 * s + .01), (x - .6 * k, y + 1.1 * s, .02), .012, "canopy2") for k in range(1, 4)]
def camp(seed=4, side=0):
    """행군 출발 전 야영지: 천막·울타리·소나무·이정표. side=1이면 옆에서 볼 때(+Y 쪽이 배경)"""
    S.terrain(flat=26, seed=seed); rn = random.Random(seed); W = (lambda a, b: (b, -a)) if side else (lambda a, b: (a, b))
    LD.tufts("tf", [(*W(x, y), .02) for x, y in ((rn.uniform(-9, 2.6), rn.uniform(-4.5, 4.5)) for _ in range(170)) if abs(y) > 1.25 or x < -1.3], .17, "uni", 8, seed); LD.tufts("tg", [(*W(rn.uniform(-9, -1.5), rn.uniform(-5, 5)), .02) for _ in range(60)], .24, "khaki", 8, seed + 1)
    for i, (x, y, h) in enumerate(((-12, -5.5, 6), (-13.5, -2.6, 7), (-12.5, 2.4, 6.4), (-11, 5.6, 5.6), (-14, 0, 7.5), (-9.5, -4.2, 4.2))): LD.pine(*W(x, y), 0, h, 20 + i, "canopy2")
    for i in range(11): rod(f"fp{i}", (*W(-4.6, -5 + i), -.1), (*W(-4.6, -5 + i), .85), .055, "wood"); [rod(f"fr{i}{z}", (*W(-4.6, -5 + i), z), (*W(-4.6, -4 + i), z + .02), .035, "wood") for z in (.38, .70)]
    [S.rock(*W(rn.uniform(-3, .8), rn.choice((-1, 1)) * rn.uniform(1.4, 2.6)), rn.uniform(.08, .18), 60 + i) for i in range(8)]
    if not side: tent(-6.4, -1.9, 1.15); tent(-6.9, 1.9, 1.15, "paper")
    else:
        with Grp() as g: tent(-6.4, -1.9, 1.15); tent(-6.9, 1.9, 1.15, "paper")
        g.set(E(0, 0, -90))

# ---------------- 사람 + 배낭 ----------------
UU = 1.34
class Man:
    """서 있는 캐릭터와 갈아 끼우는 배낭·끈·벨트·붉은 자국. at(…)으로 한 장의 상태를 정한다"""
    def __init__(s, M=None, name="m", framed=True, hat="cap", top="uni", hc="uni2", ps=None, packc=None, pn=8):
        s.M, s.nm, s.fr = M or Matrix.Identity(4), name, framed; s.w = dict(hat=hat, hatc=hc, top=top, bot=top); s.ps = ps or (lambda v: pose()); s.q = None; s.c = packc or ("teal" if framed else "rust")
        def mk(v): q = person(s.nm, s.ps(v), s.w, (), M=s.M); s.q = s.q or q; s.qs[round(v * s.pv.n)] = q
        s.qs = {}; s.pv = Var(mk, pn if ps else 1); s.pv.at(0); s.A = s.q["Mc"] @ Matrix.Scale(UU, 4); s.pack = Var(s._pack, 12); s.str = {}; s.belt = {}; s.red = Var(s._red, 12); s.hot = Var(s._hot, 10)
    def L(s, p): return loc(p, s.A)
    def body(s, p, g=0.): return s.bl(s.L(p), g)
    def bl(s, q, g=0.): I = Matrix.Identity(4); c = lambda a, b, r: cone(q, np.array(a, float), np.array(b, float), r, r); return smin(c((0, .045, .01), (0, -.045, .01), .150 + g), c((0, .06, .175), (0, -.06, .175), .122 + g), .08)
    def W(s, *v): return s.A @ V(v)
    def B(s, *ps, r=.1): a = np.array([tuple(s.W(*p)) for p in ps]); return a.min(0) - r * UU, a.max(0) + r * UU
    def n(s, nm, f, box_, c, res=.0115): return nets(s.nm + nm, lambda p: f(p) * UU, *box_, c, res)
    def _pack(s, v):
        q = s.L
        if s.fr:                                                                                     # v=틀이 펴진 정도: 등에 붙어 곧게 선다
            T = T3(-.235, 0, .115 + .02 * v) @ E(0, 5 * (1 - v), 0); sq = 1 - v; h = (.080 + .012 * sq, .148 + .012 * sq, .135 + .055 * v)
            s.n("_pk", lambda p: smin(rbox(q(p), T, h, .045), rbox(q(p), T @ T3(-.085, 0, -.055), (.035, .10, .075), .03), .010) - (.004 + .006 * sq) * vn(q(p) / .06), s.B((-.27, 0, .12), r=.29), s.c)
            s.n("_lid", lambda p: rbox(q(p), T @ T3(-.005, 0, h[2] + .012), (.092, .158, .030), .026) - .004 * vn(q(p) / .04), s.B((-.24, 0, .30), r=.24), "uni2"); s.n("_rl", lambda p: cone(q(p), np.array((-.235, .17, -.095)), np.array((-.235, -.17, -.095)), .050, .050) - .004 * np.sin(q(p)[..., 1] / .010), s.B((-.235, .17, -.095), (-.235, -.17, -.095), r=.09), "khaki")
            for y in (-.075, .075): s.n(f"_sp{y}", lambda p, y=y: np.maximum(rbox(q(p), T, (h[0] + .012, h[1] + .02, h[2] + .02), .05), np.abs(q(p)[..., 1] - y) - .011), s.B((-.27, 0, .12), r=.29), "web"); bx(f"{s.nm}_bk{y}", s.A @ T @ T3(-h[0] - .016, y, .09), (.008, .020, .016), "steel")
            for y in (-.17, .17):                                                                    # 옆 주머니 + 바깥 틀
                s.n(f"_sk{y}", lambda p, y=y: rbox(q(p), T @ T3(0, y, -.06), (.05, .030, .065), .025) - .004 * vn(q(p) / .04), s.B((-.24, y, .06), r=.12), "uni2")
            if v > .05:
                z0, z1 = -.115, -.115 + .52 * v; P = lambda x, y, z: s.A @ T3(-.146, 0, 0) @ V((x, y, z))
                for y in (-.135, .135): rod(f"{s.nm}_f{y}", P(0, y, z0), P(-.004, y * .96, z1), .0135 * UU, "xwh", None, 10); rod(f"{s.nm}_fk{y}", P(-.004, y * .96, z1), P(-.05, y * .70, z1 + .035), .0135 * UU, "xwh", None, 10)
                rod(f"{s.nm}_ft", P(-.05, .0945, z1 + .035), P(-.05, -.0945, z1 + .035), .0135 * UU, "xwh", None, 10); [rod(f"{s.nm}_fc{k}", P(0, .135, z0 + (z1 - z0) * k), P(0, -.135, z0 + (z1 - z0) * k), .010 * UU, "steel", None, 8) for k in (.04, .5, .92)]
        else:                                                                                        # v=처진 정도: 아래로 흘러내리며 뒤로 벌어진다
            T = T3(-.240 - .050 * v, 0, .125 - .120 * v) @ E(0, -15 * v, 0); d_ = .030 * v
            s.n("_pk", lambda p: smin(rbox(q(p), T, (.085, .150, .140), .055), ell(q(p), T @ T3(-.030, 0, -.085 - d_), (.110 + .03 * v, .170 + .015 * v, .085 + d_)), .05) - .009 * vn(q(p) / .07) - .004 * vn(q(p) / .028), s.B((-.30, 0, .05), r=.34), s.c)
            s.n("_lid", lambda p: smin(rbox(q(p), T @ T3(-.010, 0, .150), (.100, .162, .030), .028), rbox(q(p), T @ T3(-.100, 0, .100), (.014, .120, .055), .012), .02) - .007 * vn(q(p) / .05), s.B((-.30, 0, .20), r=.28), "khaki")
            s.n("_po", lambda p: rbox(q(p), T @ T3(-.120, 0, -.085 - d_ * .6) @ E(0, 8, 0), (.032, .085, .052), .026) - .005 * vn(q(p) / .04), s.B((-.40, 0, .0), r=.17), "khaki"); s.n("_ps", lambda p: np.minimum(rbox(q(p), T @ T3(-.02, .165, -.075 - d_), (.045, .026, .055), .022), rbox(q(p), T @ T3(-.02, -.165, -.075 - d_), (.045, .026, .055), .022)) - .005 * vn(q(p) / .04), s.B((-.30, 0, .0), r=.27), "khaki")
            for y in (-.07, .07): s.n(f"_fl{y}", lambda p, y=y: np.maximum(smin(rbox(q(p), T, (.099, .164, .19), .055), ell(q(p), T @ T3(-.030, 0, -.085 - d_), (.124 + .03 * v, .184, .099 + d_)), .05), np.abs(q(p)[..., 1] - y) - .012), s.B((-.30, 0, .05), r=.34), "web"); bx(f"{s.nm}_bk{y}", s.A @ T @ T3(-.122, y, .062), (.008, .021, .017), "steel")
    def path(s, e, v, slack=0.0):
        """어깨끈이 지나는 길(몸 좌표): 배낭 윗부분 → 어깨 위 → 가슴 앞 → 겨드랑이 밑 → 배낭 아랫부분. 몸에 닿는 점은 옷 겉면에 붙인다"""
        T = T3(-.235, 0, .125) if s.fr else T3(-.240 - .050 * v, 0, .125 - .120 * v) @ E(0, -15 * v, 0); up, dn = (T @ V(((.055, e * .100, .115)))), (T @ V((.045, e * .135, -.105)))
        C = [up, (-.105, e * .108, .262), (-.02, e * .108, .305), (.065, e * .104, .280), (.130, e * .092, .190), (.145, e * .092, .090), (.120, e * .140, .010), (.0, e * .200, -.030), (-.105, e * .175, -.050), dn]; C = [np.array(tuple(c), float) for c in C]; P = []
        for j in range(len(C) - 1):
            a, b, c, d = C[max(0, j - 1)], C[j], C[j + 1], C[min(len(C) - 1, j + 2)]
            for t in (0, .33, .67): P.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
        P.append(C[-1]); P = np.array(P); h = 1e-3; k = slice(3, 25)
        for _ in range(4): q = P[k]; f = s.bl(q); g = np.stack([(s.bl(q + h * np.eye(3)[i]) - f) / h for i in range(3)], -1); g /= np.linalg.norm(g, axis=-1, keepdims=True) + 1e-9; P[k] = q - g * f[..., None]
        if slack > 0: P[k] += g * (.060 * slack * np.exp(-((np.arange(22) - 9) / 5.0) ** 2))[:, None]                    # 느슨하면 가슴 앞에서 뜬다
        return P
    @staticmethod
    def near(q, P):
        """길까지의 거리"""
        d = np.full(q.shape[:-1], 9.0)
        for a, b in zip(P[:-1], P[1:]): ab = b - a; t = np.clip(((q - a) @ ab) / (ab @ ab + 1e-12), 0, 1); d = np.minimum(d, np.linalg.norm(q - a - t[..., None] * ab, axis=-1))
        return d
    def _str(s, v, slack=0.0):
        """어깨끈. 틀 없는 배낭: 좁고 밝은 띠가 파고들고 양옆 옷이 부푼다. 틀 있는 배낭: 넓고 폭신한 끈이 얹힌다. slack=느슨해 뜬 정도"""
        wd, th = (.036, .034) if s.fr else (.023, .032); dig = (.35 if s.fr else 1) * v; c, c2 = ("teal", "cream") if s.fr else ("cream", "boot")
        for e in (1, -1):
            P = s.path(e, v, slack); box_ = s.B(*[tuple(x) for x in P[::3]], tuple(P[-1]), r=.06)
            def f(p, w=wd, t=th, P=P):
                q = s.L(p); d = s.near(q, P)
                if slack > .05: return d - min(w, .024)
                on = np.maximum(d - w, np.maximum(s.bl(q) - t + .004 * dig, -s.bl(q) - .01)); return np.minimum(on, s.near(q, np.vstack((P[:5],))) - min(w, .020) if True else 9) if t == th else on
            s.n(f"_st{e}", lambda p, f=f, P=P: np.minimum(f(p), s.near(s.L(p), P[23:]) - .015), box_, c, .009)
            if slack <= .05: s.n(f"_sl{e}", lambda p, f=f: f(p, .011 if s.fr else .006, th + .006), box_, c2, .008)                       # 가운데 박음질 띠
            if dig > .15:                                                                                              # 끈 양옆으로 밀려 부푼 옷
                s.n(f"_sw{e}", lambda p, P=P: (lambda q: (lambda d: np.maximum(s.bl(q) - .024 * dig * np.exp(-((d - wd - .017) / .014) ** 2) + .002, np.maximum(d - wd - .046, .17 - q[..., 2])))(s.near(q, P)))(s.L(p)), s.B((0, e * .11, .24), r=.17), s.w["top"], .009)
            b = P[15]; bx(f"{s.nm}_sb{e}", s.A @ Matrix.Translation(V(tuple(b))) @ T3(.030, 0, 0) @ E(0, 12, e * 14), (.012, wd + .010, .020), "steel", .006); bx(f"{s.nm}_sc{e}", s.A @ Matrix.Translation(V(tuple(b))) @ T3(.043, 0, 0) @ E(0, 12, e * 14), (.004, wd - .006, .009), "gun", .003)
    def _belt(s, v, dz, tilt):
        """허리벨트: 뒤에서 앞으로 v만큼 감김. dz=높이, tilt=느슨해 기운 정도"""
        def f(p): q = s.L(p); a = np.abs(np.arctan2(q[..., 1], -q[..., 0])); return np.maximum(np.maximum(s.body(p, .034 + .02 * tilt), -s.body(p, .0)), np.maximum(np.abs(q[..., 2] - dz + tilt * .25 * q[..., 0]) - .042 + .012 * (a > 2.5), (a - math.pi * v) * .15))
        s.n("_bl", f, s.B((0, 0, dz), r=.27), "mustard", .009)
        s.n("_be", lambda p: np.maximum(np.maximum(s.body(p, .040 + .02 * tilt), -s.body(p, .0)), np.maximum(np.abs(np.abs(s.L(p)[..., 2] - dz + tilt * .25 * s.L(p)[..., 0]) - .026) - .005, (np.abs(np.arctan2(s.L(p)[..., 1], -s.L(p)[..., 0])) - math.pi * v * .92) * .15)), s.B((0, 0, dz), r=.27), "rust", .008)
        if v > .97: x = .196 + .02 * tilt; bx(s.nm + "_bu", s.A @ T3(x, 0, dz - tilt * .05), (.016, .048, .036), "gun", .012); bx(s.nm + "_bv", s.A @ T3(x + .014, 0, dz - tilt * .05), (.006, .026, .018), "steel", .005)
    def _red(s, v):
        """어깨가 눌린 자국: 가운데 붉음 + 둘레 주황"""
        if v <= .02: return
        if not getattr(s, "one", 0):                                                                                   # 끈 바로 밑 어깨 꼭대기에만
            wd = .036 if s.fr else .023
            for e in (1, -1):
                P = s.path(e, .5 if s.fr else 1)
                for k, (c, g, w, R_) in enumerate((("xor", .004, .036, .085), ("red", .007, .022, .068))): s.n(f"_rd{e}{k}", lambda p, P=P, g=g, w=w, R_=R_: (lambda q: (lambda d: np.maximum(s.bl(q) - g - (.35 if s.fr else 1) * .024 * v * np.exp(-((d - wd - .017) / .014) ** 2), np.maximum(d - wd - w * (.4 + .6 * v), np.linalg.norm((q - np.array((.045, e * .106, .290))) / np.array((1.25, 1.2, 1.0)), axis=-1) - R_ * (.5 + .5 * v))))(s.near(q, P)))(s.L(p)), s.B((.04, e * .11, .27), r=.16), c, .008)
            return
        for e in (-1,):
            for k, (c, g, r) in enumerate((("xor", .013, .050 + .085 * v), ("red", .0165, .010 + .080 * v))): s.n(f"_rd{e}{k}", lambda p, e=e, g=g, r=r: np.maximum(s.body(p, g), np.linalg.norm((s.L(p) - np.array((.045, e * .102, .275))) / np.array((1.5, .9, 1.0)), axis=-1) - r), s.B((.04, e * .1, .26), r=.22), c, .009)
    def _hot(s, v):
        """골반이 눌린 자국(옅음)"""
        if v <= .02: return
        for e in (1,) if getattr(s, "one", 0) else (1, -1): s.n(f"_hh{e}", lambda p, e=e: np.maximum(s.body(p, .013), np.linalg.norm((s.L(p) - np.array((.075, e * .150, -.005))), axis=-1) - .02 - .085 * v), s.B((.07, e * .15, 0), r=.17), "mustard", .009)
    def strap(s, v, slack, X):
        if s.str is None: return
        k = (round(v * 6) / 6, round(slack * 6) / 6)
        for g in s.str.values(): g.show(False)
        if k not in s.str:
            with Grp() as g: s._str(*k)
            s.str[k] = g
        s.str[k].show(True); s.str[k].set(X); s.sk = k
    def fold(s, drop):
        """떨어지는 동안 끈은 배낭 앞면에 접혀 있다가 메는 순간 어깨로 펴진다"""
        k = 1 - .82 * min(1, max(0, drop) / .22); return s.M @ T3(-.17, 0, 0) @ Matrix.Diagonal((k, 1, 1, 1)) @ T3(.17, 0, 0) @ s.M.inverted()
    def at(s, i, pack=0, strap=.5, belt=None, dz=-.02, tilt=0.0, red=0, hot=0, pv=0, sw=1.0, ph=0.0, drop=0.0, sq=0.0, mv=0.0, slack=0.0):
        """drop=배낭이 떠 있는 높이, sq=눌려 납작해진 정도, mv=앞으로 걸어간 거리"""
        a = 6.2832 * (i / 24 + ph); s.X = X = T3(mv, 0, 0) @ s.M @ Matrix.Diagonal((1 + .5 * sq, 1 + .5 * sq, 1 - sq, 1)) @ T3(0, 0, .004 * math.sin(a * 2) * sw) @ E(1.3 * math.sin(a) * sw, .8 * math.cos(a) * sw, 0) @ s.M.inverted()
        s.pv.at(pv, X); s.q = s.qs[round(pv * s.pv.n)]; s.pack.at(pack, T3(0, 0, drop) @ X); s.strap(strap, slack, T3(0, 0, drop) @ X @ s.fold(drop)); s.red.at(red, X); s.hot.at(hot, X)
        k = None if belt is None else (round(belt * 14) / 14, round(dz * 200) / 200, round(tilt * 6) / 6)
        for g in s.belt.values(): g.show(False)
        if k:
            if k not in s.belt:
                with Grp() as g: s._belt(*k)
                s.belt[k] = g
            s.belt[k].show(True); s.belt[k].set(X)
        P = lambda *v: X @ s.W(*v); return dict(shL=P(.02, .10, .30), shR=P(.02, -.10, .30), hpL=P(.03, .18, 0), hpR=P(.03, -.18, 0), pk=P(-.30, 0, .12), bl=P(.20, 0, dz), stR=P(*s.path(-1, strap, slack)[12]) + V((0, -.02, .01)), head=X @ s.q["head"], chest=P(.15, 0, .1))
class Gauge:
    """둥근 압력계: 쇠테·눈금·초록→노랑→빨강 띠·빨간 바늘"""
    def __init__(s, M, k=1.0, nm="g"):
        W = lambda *v: M @ (V(v) * k); s.M, s.k = M, k; rod(nm + "r", W(-.05, 0, 0), W(.02, 0, 0), .235 * k, "steel", .245 * k, 40); rod(nm + "q", W(.015, 0, 0), W(.034, 0, 0), .245 * k, "xwh", .222 * k, 40); rod(nm + "f", W(.02, 0, 0), W(.037, 0, 0), .205 * k, "paper", None, 40)
        an = lambda u: R(220 - 260 * u); pt = lambda u, r, x: W(x, r * math.cos(an(u)), r * math.sin(an(u)))
        for j, (a, b, c) in enumerate(((0, .4, "teal"), (.4, .7, "mustard"), (.7, 1, "red"))): q = [a + (b - a) * t / 14 for t in range(15)]; mesh(f"{nm}b{j}", [pt(u, r, .039) for r in (.150, .188) for u in q], [(t, t + 1, 16 + t, 15 + t) for t in range(14)], c)
        for t in range(11): rod(f"{nm}t{t}", pt(t / 10, .118 if t % 5 else .095, .040), pt(t / 10, .142, .040), .0065 * k, "gun", None, 4)
        [rod(f"{nm}s{j}", W(.02, .215 * math.cos(R(a)), .215 * math.sin(R(a))), W(.042, .215 * math.cos(R(a)), .215 * math.sin(R(a))), .013 * k, "gun", None, 6) for j, a in enumerate((45, 135, 225, 315))]; rod(nm + "p", W(0, 0, -.23), W(0, 0, -.30), .035 * k, "copper", None, 12)
        with Grp() as s.n: rod(nm + "n", (.052 * k, -.045 * k, 0), (.052 * k, .150 * k, 0), .017 * k, "red", .004 * k, 6); rod(nm + "h", (.03 * k, 0, 0), (.066 * k, 0, 0), .028 * k, "gun", None, 14)
    def at(s, u): s.n.set(s.M @ Matrix.Rotation(R(220 - 260 * u), 4, "X")); return s.M @ V((.05, 0, 0))
def hose(nm, a, b, sag=.12, c="gun"): P = [V(a).lerp(V(b), t / 12) + V((.02, 0, -sag * math.sin(math.pi * t / 12))) for t in range(13)]; [rod(f"{nm}{t}", P[t], P[t + 1], .014, c, None, 6) for t in range(12)]
class Arrow:
    """무게 화살표(두툼한 3D). at(머리 끝, 방향, 길이, 굵기)"""
    def __init__(s, nm, c="xor"):
        with Grp() as s.g:
            n = 4; w, h, t = .5, 1.0, .16; P = [(0, 0), (-w, .52), (-.24, .52), (-.24, 1), (.24, 1), (.24, .52), (w, .52)]; mesh(nm, [(x, y, z) for x in (-t, t) for y, z in P], [tuple(range(7)), tuple(range(7, 14))[::-1]] + [(i, i + 7, (i + 1) % 7 + 7, (i + 1) % 7) for i in range(7)], c)
            P2 = [(y * .52, .12 + z * .80) for y, z in P]; mesh(nm + "i", [(x, y, z) for x in (-t - .02, t + .02) for y, z in P2], [tuple(range(7)), tuple(range(7, 14))[::-1]], "lampo")
    def at(s, tip, d=(0, 0, -1), ln=.4, w=.3, face=(1, 0, 0)):
        s.g.show(ln > .02)
        if ln <= .02: return
        z = -V(d).normalized(); x = V(face); x = (x - z * x.dot(z)).normalized(); y = z.cross(x); s.g.set(Matrix.Translation(V(tip)) @ Matrix(((x.x * w, y.x * w, z.x * ln, 0), (x.y * w, y.y * w, z.y * ln, 0), (x.z * w, y.z * w, z.z * ln, 0), (0, 0, 0, 1))))
def bones(m, legs=True):
    """골반뼈(날개·엉치·두덩)·허리뼈·다리뼈"""
    q = m.L; Lh = lambda v: np.array(tuple(m.A.inverted() @ v)); hip = [Lh(m.q["hipL"]), Lh(m.q["hipR"])]; kn = [Lh(m.q["kneL"]), Lh(m.q["kneR"])]; an = [Lh(m.q["ankL"]), Lh(m.q["ankR"])]
    def pel(p):
        """앞에서 본 골반: 양쪽으로 벌어진 얇은 날개(위 가장자리가 두툼), 가운데 엉치뼈, 아래 두덩·궁둥 고리"""
        P = q(p); y = np.abs(P[..., 1]); zt = .088 - 7.0 * (y - .088) ** 2 - .9 * np.clip(y - .115, 0, 1); zb = -.030 + 1.5 * np.clip(y - .082, 0, 1) + .9 * np.clip(.050 - y, 0, 1); xs = -.050 + 5.2 * np.clip(y - .025, 0, .13) ** 2 + .25 * P[..., 2]
        th = .010 + .009 * np.exp(-((zt - P[..., 2]) / .012) ** 2); d = np.maximum(np.maximum(np.abs(P[..., 0] - xs) - th, np.maximum(P[..., 2] - zt, zb - P[..., 2])), np.maximum(.026 - y, y - .134)); d = smin(d, np.maximum(ell(P, T3(-.045, 0, .005), (.026, .036, .060)), P[..., 2] - .050), .010)
        for s_ in (1, -1):
            h = hip[0 if s_ > 0 else 1]; pu, isc = np.array((.060, s_ * .012, -.050)), np.array((.020, s_ * .052, -.105)); d = smin(d, ell(P, T3(h[0], h[1], h[2] + .010), (.034, .030, .032)), .018)
            for a, b, w in ((h + (.01, -s_ * .01, .02), pu, .0125), (h + (0, 0, -.02), isc, .0135), (isc, pu + (0, 0, -.018), .010), (pu, pu * (1, -1, 1), .013)): d = smin(d, cone(P, np.array(a), np.array(b), w, w), .008)
        return d - .0015 * vn(P / .03)
    m.n("_pel", pel, m.B((0, 0, 0), r=.21), "bone", .008); [m.n(f"_vt{k}", lambda p, z=.075 + .048 * k: smin(rbox(q(p), T3(-.050, 0, z), (.024, .034, .017), .010), cone(q(p), np.array((-.05, .055, z)), np.array((-.05, -.055, z)), .009, .009), .012), m.B((-.05, 0, .075 + .048 * k), r=.08), "bone", .008) for k in range(3)]
    if legs:
        for i in (0, 1): s_ = (1, -1)[i]; m.n(f"_fe{i}", lambda p, i=i: smin(smin(ell(q(p), Matrix.Translation(V(hip[i] + (.0, 0, -.004))), (.028, .028, .028)), cone(q(p), hip[i] + (0, 0, -.02), kn[i] + (0, 0, .02), .018, .017), .02), ell(q(p), Matrix.Translation(V(kn[i] + (0, 0, .012))), (.030, .036, .024)), .02), m.B(tuple(hip[i]), tuple(kn[i]), r=.07), "bone", .008); m.n(f"_ti{i}", lambda p, i=i: smin(ell(q(p), Matrix.Translation(V(kn[i] + (0, 0, -.026))), (.028, .034, .018)), cone(q(p), kn[i] + (0, 0, -.03), an[i], .017, .013), .02), m.B(tuple(kn[i]), tuple(an[i]), r=.07), "bone", .008); m.n(f"_pa{i}", lambda p, i=i: ell(q(p), Matrix.Translation(V(kn[i] + (.036, 0, -.004))), (.012, .017, .018)), m.B(tuple(kn[i]), r=.07), "bone", .007); m.n(f"_ft{i}", lambda p, i=i: cone(q(p), an[i], an[i] + (.09, 0, -.045), .020, .014), m.B(tuple(an[i]), r=.13), "bone", .008)

# ---------------- 장면 ----------------
CA = ((8.0, 0, 1.75), (0, 0, 1.40), 65)
def needle(i, i0, u0, u1, k=5.0): t = max(0, i - i0) / 12; return u0 + (u1 - u0) * (1 - math.exp(-k * t) * math.cos(9 * t)) + .010 * math.sin(i * 1.9)
def s_a(n=48):
    camp(); a = Man(T3(0, -.55, 0) @ E(0, 0, 58), "p", False, "cap", "uni", "uni2"); b = Man(T3(0, .55, 0) @ E(0, 0, -58), "q", True, "cap", "uni", "uni2"); G = [Gauge(T3(-.10, y, 1.90) @ E(0, 0, 0), .90, f"g{k}") for k, y in enumerate((-.70, .70))]
    for k, (m, y, e) in enumerate(((a, -.70, 1), (b, .70, -1))): rod(f"gp{k}", (-.34, y, -.1), (-.34, y, 1.90), .045, "wood", None, 10); bx(f"gb{k}", T3(-.22, y, 1.90), (.10, .05, .05), "steel"); hose(f"ho{k}", (-.10, y, 1.63), tuple(m.W(-.06, -.12 * e, .27)), -.02)
    def an(i):
        """배낭 둘이 위에서 떨어져 .25초에 얹힌다: 왼쪽은 어깨가 푹 눌리고 오른쪽은 살짝만"""
        d = .80 * (1 - (min(i, 3) / 3) ** 2); q = max(0, i - 3) / 12; k = math.exp(-5 * q) * math.cos(15 * q) * (i >= 3); r = ease((i - 3) / 6)
        p = a.at(i, .10 + .90 * r, r, red=ease((i - 2) / 7), drop=d, sq=.15 * k, sw=.6); q2 = b.at(i, 1, .2, 1, red=.0, ph=.4, drop=d, sq=.05 * k, sw=.6); return dict(a=dict(g0=G[0].at(needle(i, 3, .02, .93)), g1=G[1].at(needle(i, 3, .02, .08)), st=p["stR"], s0=p["shR"], s1=q2["shL"], bl=q2["bl"]))
    return dict(cam=CA, n=n, anim=an, a=dict(hz=HZ(CA)), amb=.32)
CB = ((2.9, -5.85, 1.45), (.14, 0, 1.17), 74)
GB = lambda: Gauge(T3(.55, -.12, .72) @ E(0, 0, -63), .78)
def s_b(n=48):
    camp(7, 1); m = Man(None, "p", False); G = GB(); hose("ho", (.51, -.11, .92), tuple(m.W(.13, .02, .20)), .05)
    def an(i): u = ease((i - 3) / 12) + (.05 * math.sin(i * .9) if i > 15 else 0); p = m.at(i, u, u, red=.05 + .95 * ease((i - 8) / 20)); return dict(a=dict(**p, g=G.at(needle(i, 9, .12, .90, 2.2))))
    return dict(cam=CB, n=n, anim=an, a=dict(hz=HZ(CB)), amb=.32)
CC = ((2.1, -6.0, 1.62), (.10, 0, 1.17), 78)
def s_c(n=48):
    camp(9, 1); m = Man(None, "q", True, ps=lambda v: pose(head=(0, 0, -14))); G = Gauge(T3(.55, -.14, .72) @ E(0, 0, -68), .78); hose("ho", (.51, -.13, .92), tuple(m.W(.13, .02, .20)), .05)
    def an(i): p = m.at(i, ease((i - 4) / 13), 1 - .8 * ease((i - 24) / 8), .12 + .88 * ease((i - 15) / 11), red=1 - ease((i - 22) / 9)); return dict(a=dict(**p, g=G.at(needle(i, 23, .90, .08, 4)), fr=m.X @ m.W(-.146, -.13, .36), bs=m.X @ m.W(.13, -.13, -.02)))
    return dict(cam=CC, n=n, anim=an, a=dict(hz=HZ(CC)), amb=.32)
CD_ = ((1.10, -6.4, 1.35), (-.16, 0, 1.12), 70); LEGS = ("fl", "fr", "tl", "tr", "kl", "kr", "hl", "hr", "el", "er", "gl", "gr")
def s_d(n=44):
    """행군: 옆에서 나란히 따라가며 어깨를 떠난 무게 화살표가 배낭 둘레를 헤맨다"""
    camp(5, 1); m = Man(None, "q", True, ps=lambda v: pose(head=(0, 0, -34 - 10 * math.sin(6.2832 * v)), **{k: walk(v, st=.22, lift=.10, arm=.12)[k] for k in LEGS}), pn=12); A1, A2 = Arrow("w1"), Arrow("w2"); f = (.2, -1, .05)
    def an(i):
        w = i / 12.0; mv = -1.15 + .66 * w; p = m.at(i, 1, .3, 1, red=.55 * (1 - ease((i - 4) / 14)), pv=w % 1, mv=mv, sw=.8); m_ = lambda *v: m.X @ m.W(*v); k = 1 - ease((i - 5) / 10); A1.at(p["shR"] + V((-.02, -.26, -.03 + .02 * math.sin(i))), (0, 0, -1), .36 * k, .30 * k + .02, f)
        u = ease((i - 10) / 30) * .98; P = [(-.10, .30), (-.33, .42), (-.41, .26), (-.41, .08), (-.33, -.09), (-.15, -.12)]; w = u * 5; j = min(4, int(w)); e = w - j; q = V((*P[j], 0)).lerp(V((*P[j + 1], 0)), e); q2 = V((*P[j + 1], 0)) - V((*P[j], 0)); g = ease((i - 8) / 5); d = E(0, 18 * math.sin(i * .8), 0) @ V((q2.x, 0, q2.y)); A2.at(m_(q.x, -.24, q.y), d, .34 * g, .26 * g, f)
        c = (V(CD_[0]) + V((mv, 0, 0)), V(CD_[1]) + V((mv, 0, 0)), CD_[2]); return dict(cam=c, a=dict(**p, hz=HZ(c), ar=m_(q.x, -.24, q.y), bs=m_(.10, -.17, -.02)))
    return dict(cam=CD_, n=n, anim=an, a={}, amb=.32)
CE = ((7.4, -2.3, 1.55), (0, 0, 1.17), 92)
def s_e(n=54, xr=False):
    m = Man(None, "q", True)
    if not xr: camp(4)
    else: bones(m); m.pv.g[0].show(False)
    if not xr: return dict(cam=CE, n=n, anim=lambda i: dict(a=dict(m.at(i, 1, .3, 1, sw=.35), hipc=m.q["hipL"].lerp(m.q["hipR"], .5), ft=V((.1, 0, .02)), kn=m.q["kneR"], pl=m.W(.03, -.13, .05))), a=dict(hz=HZ(CE)), amb=.32)
    AS = [Arrow(f"as{k}") for k in (0, 1)]; AH = [Arrow(f"ah{k}", "mustard") for k in (0, 1)]; AL = [[Arrow(f"al{k}{j}", "mustard") for j in range(3)] for k in (0, 1)]; f = (7.4, -2.3, .4)
    def an(i):
        u = ease((i - 8) / 10); p = m.at(i, 1, .3, 1, sw=.35)
        if xr:
            for v in (m.pv, m.pack, m.red, m.hot):
                for g in v.g.values(): g.show(False)
            for g in m.str.values(): g.show(False)
            for g in m.belt.values(): g.show(False)
        for k, e in enumerate((1, -1)):
            s_ = p["shL" if k == 0 else "shR"]; b = .02 * math.sin(i * .7); AS[k].at(s_ + V((.06, e * .13, -.07 + b)), (0, -e * .75, -1), .36 - .10 * u, .24 - .06 * u, f); h = m.q["hipL" if k == 0 else "hipR"]; a_ = m.q["ankL" if k == 0 else "ankR"]
            if xr:
                w = ease((i - 10) / 10); src = m.W(.16, e * .235, .17); dst = h + V((.12, e * .03, .04)); AH[k].at(src.lerp(dst, w * (.92 + .08 * math.sin(i * .8))), dst - src, .30 * w, .23 * w, f)
                for j in range(3): c = ((i - 22) / 17 + j / 3) % 1; on = i >= 22 + 0 and (i - 22) / 17 + j / 3 >= .34 * (2 - j) * 0 + (0 if i > 38 else j / 3); y = h.lerp(a_ + V((0, 0, -.06)), c); AL[k][j].at(y + V((.13, e * .02, .03)), (0, 0, -1), .17 * math.sin(math.pi * min(1, .12 + c)) * on * ease((i - 22) / 4), .17, f)
        return dict(a=dict(**p, hipc=m.q["hipL"].lerp(m.q["hipR"], .5), ft=V((.1, 0, .02)), kn=m.q["kneR"], pl=m.W(.03, -.13, .05)))
    return dict(cam=CE, n=n, anim=an, a=dict(hz=HZ(CE)), amb=.32)
CF_ = ((7.6, .9, 1.45), (0, .12, 1.17), 86)
def press(nm):
    """누르는 쇠막대: 고무판 + 용수철 + 통. 끝(고무판)이 원점, +Z로 뻗음"""
    with Grp() as g:
        rod(nm + "a", (0, 0, 0), (0, 0, .045), .115, "rub" if "rub" in S.M else "gun", .125, 24); rod(nm + "b", (0, 0, .045), (0, 0, .075), .125, "xwh", None, 24); rod(nm + "c", (0, 0, .07), (0, 0, .36), .036, "steel", None, 14); rod(nm + "d", (0, 0, .32), (0, 0, .95), .085, "xgr", None, 20); [rod(f"{nm}e{k}", (0, 0, .36 + .17 * k), (0, 0, .39 + .17 * k), .098, "xor", None, 20) for k in range(3)]
        P = [V((.068 * math.cos(t * .9), .068 * math.sin(t * .9), .085 + t * .0065)) for t in range(36)]; [rod(f"{nm}s{t}", P[t], P[t + 1], .012, "xwh", None, 5) for t in range(35)]
    return g
def s_f(n=48):
    camp(4); m = Man(None, "q", True, ps=lambda v: pose(hl=(.10, .66, 1.52), el=(0, 1, -.4), head=(0, 3, 0))); m.one = True; m.pack.f = lambda v: None; m.pack.g.clear(); m.str = None; P1, P2 = press("pa"), press("pb")
    def an(i):
        u = ease((i - 3) / 10); b = .010 * math.sin(i * .9) * (u > .9); p = m.at(i, red=.95 * ease((i - 11) / 12), hot=.55 * ease((i - 11) / 12), sw=.25); a = m.W(.02, -.10, .30); h = m.W(.02, .178, -.005); P1.set(Matrix.Translation(a + V((.02, -.05, .34 * (1 - u) + b))) @ E(38, 0, 0)); P2.set(Matrix.Translation(h + V((0, .40 * (1 - u) + b + .0, 0))) @ E(-90, 0, 0)); return dict(a=dict(**p, p1=a, p2=h))
    return dict(cam=CF_, n=n, anim=an, a=dict(hz=HZ(CF_)), amb=.32)
CG = ((5.4, -3.5, .95), (0, 0, 1.02), 94)
def slip(i):
    """(벨트 높이, 느슨함, 어깨 자국)"""
    d, b = ease((i - 6) / 11), ease((i - 41) / 5); d -= .06 * math.sin(i * .8) * (17 < i < 41); return -.015 - .070 * d * (1 - b) + .035 * b, d * (1 - b), .9 * ease((i - 12) / 10) * (1 - ease((i - 43) / 8))
def s_g(n=70, xr=False):
    m = Man(None, "q", True)
    if not xr: camp(6)
    else: bones(m, True); m.pv.g[0].show(False)
    def an(i):
        dz, tl, rd = slip(i); p = m.at(i, 1 - .0 * tl, .2 + .8 * rd, 1, dz, tl, rd, sw=.3)
        if xr:
            for v in (m.pv, m.pack, m.red, m.hot):
                for g in v.g.values(): g.show(False)
            for g in m.str.values(): g.show(False)
            for g in m.belt.values(): g.show(False)
        return dict(a=dict(**p, pl=m.W(.03, -.14, .055)))
    return dict(cam=CG, n=n, anim=an, a=dict(hz=HZ(CG)), amb=.32)
CI = ((3.4, -5.6, 1.45), (.20, 0, 1.17), 74)
def s_i(n=66):
    """끈을 당기면 무게가 골반으로 → 벨트가 풀리면 다시 어깨로"""
    camp(7, 1); m = Man(None, "q", True, ps=lambda v: pose(head=(4 * v, 0, -16 * v), hl=(.05 + .50 * v, .27 - .06 * v, .84 + .16 * v), el=(-1, .5, -.9 * v - .2)), pn=8); G = Gauge(T3(.66, .02, .98) @ E(0, 0, -59), .84); hose("ho", (.62, .02, 1.19), tuple(m.W(.10, .06, .24)), .03); A1, A2 = Arrow("w1"), Arrow("w2", "mustard"); f = (3.4, -5.6, .3); tmp = []
    def an(i):
        v = ease((i - 1) / 5) * (1 - ease((i - 27) / 7)); tight = ease((i - 6) / 9); o = ease((i - 33) / 9); u = ease((i - 38) / 10); sh_ = max(1 - tight, u)
        p = m.at(i, 1, .85 - .65 * tight + .75 * u, 1 if i < 33 else .95 - .75 * o, -.02 - .02 * o, .35 * o, red=.60 * (1 - tight) + .95 * u, pv=v, slack=(1 - tight) * (i < 33), sq=.05 * math.exp(-max(0, i - 40) / 4) * math.cos(max(0, i - 40) * 1.2) * (i >= 40)); b = .015 * math.sin(i * 1.1)
        A1.at(p["shR"] + V((-.02, -.26, -.03 + b)), (0, 0, -1), .12 + .24 * sh_, .10 + .24 * sh_, f); A2.at(m.W(-.02, -.21, .035) + V((0, -.02, b)), (0, 0, -1), .10 + .32 * tight * (1 - u), (.08 + .24 * tight) * (1 - u) + .01, f)
        clear(tmp[:]); tmp.clear(); h = m.X @ m.q["hl"]; g = set(bpy.data.objects)
        b0 = m.X @ m.W(*(m.path(1, .5, m.sk[1])[15] + np.array((.045, -.01, -.01)))); tail = h + V((.03, 0, -.16)) if v > .3 else b0 + V((.02, -.01, -.17)); P_ = [b0.lerp(h if v > .3 else tail, t / 8) + V((.50, -.84, .30)) * ((.02 + .11 * min(1, t / 2.5) - .085 * max(0, t - 6) / 2) if v > .3 else .02) + V((0, 0, -.10 * (1 - tight) * math.sin(math.pi * t / 8))) for t in range(9)] + ([h.lerp(tail, .5) + V((.02, -.02, 0)), tail] if v > .3 else [])
        N_ = np.array([tuple(x) for x in P_]); nets("pull", lambda p: Man.near(p, N_) - .021, N_.min(0) - .04, N_.max(0) + .04, "cream", .010)
        tmp.extend(q for q in bpy.data.objects if q not in g); ga = needle(i, 5, .62, .10, 3) if i < 38 else needle(i, 38, .10, .93, 3); return dict(a=dict(**p, hand=h, mid=P_[4], g=G.at(ga)))
    return dict(cam=CI, n=n, anim=an, a=dict(hz=HZ(CI)), amb=.32)
SHOTS = dict(a=s_a, b=s_b, c=s_c, d=s_d, e=s_e, x=lambda: s_e(xr=True), f=s_f, g=s_g, y=lambda: s_g(xr=True), i=s_i)
if __name__ == "__main__": main(SHOTS)
