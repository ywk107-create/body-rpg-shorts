"""MD83 사격장 귀마개 3D: 귀 단면(개략)·소리 탑·달팽이관 속·위에서 본 사수·시계·폼 귀마개. 부대·표식 없음, 총은 특정 모델 아님.
색 약속: 소리 = 주황(hot) / 귀마개 = 연두(wax) / 다친 곳 = 회보라(hairx)
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_ear.py 샷,샷 out/MD83/px3 [장번호]"""
from assets_px_k9 import *
import assets_px_doll as DL
SD = "hot"
def tub(nm, P_, r, c, up, k=8):
    """꼬이지 않는 관: up = 관이 놓인 면에 수직인 방향"""
    P_ = np.asarray(P_, float); n = len(P_); T_ = np.gradient(P_, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None] + 1e-9; U_ = np.tile(np.array(up, float), (n, 1)); U_ -= T_ * (U_ * T_).sum(1)[:, None]; U_ /= np.linalg.norm(U_, axis=1)[:, None] + 1e-9; W_ = np.cross(T_, U_); a = np.arange(k) * 2 * pi / k; r = np.broadcast_to(np.asarray(r, float), (n,))
    vs = (P_[:, None] + (U_[:, None] * np.cos(a)[None, :, None] + W_[:, None] * np.sin(a)[None, :, None]) * r[:, None, None]).reshape(-1, 3); return mesh(nm, vs.tolist(), [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k)] + [tuple(range(k))[::-1], tuple(range((n - 1) * k, n * k))], c, True)
def ringx(nm, c, r, w, col=SD, sq=1.0, n=40, a0=0, a1=360, ry=0.0):
    """X축을 도는 고리(소리 마디). r=반지름, w=굵기, ry=기울기"""
    A_ = [R(a0 + (a1 - a0) * j / n) for j in range(n + 1)]; return tub(nm, [(c[0] + ry * r * math.sin(a), c[1] + r * sq * math.cos(a), c[2] + r * math.sin(a)) for a in A_], w, col, (1, 0, 0))
# ---------------- 귀 단면 ----------------
DRX = 1.22; CO = np.array((2.02, .05, -.12))
def canal(w=0.0): return curve([(-.30, 0, .0), (.10, 0, .0), (.42, 0, .17 * (1 - w)), (.78, 0, .13 * (1 - w)), (1.05, 0, .02), (DRX, 0, .0)], 30)
def cline(x, w=0.0): P_ = canal(w); return float(np.interp(x, [q[0] for q in P_], [q[2] for q in P_]))
CR = (.26, .20, .175, .165, .16, .16)
def pinna(w=0.0, res=.022):
    """귓바퀴 뒤쪽 절반. w=위·뒤로 당긴 정도"""
    M = T3(-.02 * w, .10 * w, .17 * w); T_ = [(-.20 - .10 * math.sin(R(a)) ** 2 - .05, .56 * math.cos(R(a)), .06 + (.86 if math.sin(R(a)) > 0 else .70) * math.sin(R(a)) * (1 + .10 * w)) for a in range(-62, 243, 12)]
    def f(p):
        q = loc(p, M); d = ell(q, T3(-.10, 0, .06), (.085, .58, .84)); d = smin(d, np.min([cone(q, T_[k], T_[k + 1], .085, .085) for k in range(len(T_) - 1)], 0), .05)
        T2_ = [(-.21, .34 * math.cos(R(a)), .10 + .56 * math.sin(R(a))) for a in range(-20, 150, 17)]; d = smin(d, np.min([cone(q, T2_[k], T2_[k + 1], .062, .062) for k in range(len(T2_) - 1)], 0), .04); d = smin(d, ell(q, T3(-.17, .05, -.62), (.11, .22, .22)), .05)
        d = np.maximum(d, -ell(q, T3(-.30, 0, -.02), (.26, .27, .30))); d = np.maximum(d, -cone(q, (-.5, 0, 0), (.2, 0, 0), .20, .19)); d = smin(d, ell(q, T3(-.17, -.30, -.06), (.07, .10, .14)), .05); return np.maximum(d, p[..., 0] - .06 - 9 * np.maximum(0, p[..., 1]) - 9 * np.maximum(0, -.02 - p[..., 0]))
    o = nets("pin", f, (-.50, -.85, -1.0), (.12, .85, 1.35), "skind", res); paint(o, lambda c: np.where(np.maximum(ell(c - np.array(tuple(M.translation)), T3(-.30, 0, -.02), (.29, .30, .33)), -c[:, 0] - .30) < 0, 1, 0), ("skind", "earp"))
def block(w=0.0, res=.026, far=True):
    """귀 옆머리 살과 뼈를 자른 면"""
    P_ = canal(w); cav = lambda p: np.min([path(p, P_, CR), ell(p, T3(1.46, 0, .04), (.235, .24, .33)), cone(p, (1.50, 0, -.2), (2.15, 0, -1.6), .10, .07)], 0); hole = lambda p: np.min([cav(p), ell(p, T3(CO[0], 0, CO[2]), (.56, .34, .55)), cone(p, (1.75, 0, .35), (2.10, 0, .75), .30, .22)], 0)
    o = nets("blk", lambda p: np.maximum(np.maximum(-p[..., 1], -(p[..., 0] - .02 - .035 * np.sin(p[..., 2] * 2.4))), -hole(p)), (-.05, 0, -4.2), (4.6, .55, 4.4), "flesh", res)
    def zn(c):
        cut = c[:, 1] < .014; h = hole(c); x = c[:, 0] + .10 * np.sin(c[:, 2] * 3); z_ = np.where(cut, 1, 0); z_ = np.where(cut & (x > .80), 2, z_); z_ = np.where(cut & (c[:, 0] < .11), 0, z_); z_ = np.where(cut & (c[:, 0] >= .11) & (c[:, 0] < .17), 4, z_); return np.where((h < .03) & ~cut, 3, np.where(cut & (h < .045), 4, z_))
    paint(o, zn, ("skind", "flesh", "bone", "fleshd", "fleshl")); rn = np.random.default_rng(4); Q_ = [(x, -.004, z) for x, z in zip(rn.uniform(.95, 4.4, 700), rn.uniform(-4., 4., 700)) if hole(np.array([[x, 0, z]]))[0] > .09]; dots("bn", Q_, rn.uniform(.008, .022, len(Q_)), "wood", 7, 4)                 # 뼈 구멍 결
def cochlea(t=0.0, hurt=0.0, k=1.0):
    """달팽이관(개략): 돌돌 말린 관 + 위쪽 고리 + 신경"""
    n = 90; th = np.linspace(0, 2 * pi * 2.6, n); r = .40 * (1 - .82 * th / th[-1]); ph = pi * 1.0; P_ = [(CO[0] + q * math.cos(ph - a), -.03 - .10 * a / th[-1], CO[2] + q * math.sin(ph - a)) for q, a in zip(r, th)]; W_ = [(.128 * (1 - .62 * a / th[-1])) * (1 + .07 * math.sin(a * 5 - t * 22) * k) for a in th]; tube("co", P_, W_, "airb", 14); tube("coi", [(x, y - .075 * (1 - .5 * j / n), z) for j, (x, y, z) in enumerate(P_)], [q * .52 for q in W_], "scent" if hurt < .5 else "hairx", 10)
    for j, (cx, cz, ra, rb, tl) in enumerate(((1.86, .44, .23, .27, 0), (2.06, .40, .25, .22, 40), (1.95, .33, .30, .14, -30))): tube(f"sc{j}", [(cx + ra * math.cos(a) * math.cos(R(tl)), -.02 + .06 * j - .06 * math.sin(a), cz + rb * math.sin(a) + ra * math.cos(a) * math.sin(R(tl)) * .4) for a in np.linspace(-.6, pi + .6, 24)], .046, "airb", 9)
    for j in range(4): tube(f"nv{j}", curve([(CO[0] + .05, .06, CO[2] + .02 * j), (2.5, .04, -.05 + .07 * j), (3.0, .02, .10 + .08 * j), (3.6, .0, .16 + .09 * j)], 16), .030, "mustard", 7)
def drum(t, amp):
    """고막 + 작은 뼈 셋. amp=떨림 크기"""
    b_ = amp * math.sin(t * 40); lathe("dr", T3(DRX, 0, 0) @ E(0, 90, 0), [(.175, 0), (.13, .03 + b_ * .5), (.07, .055 + b_ * .9), (.002, .065 + b_)], "earp", 30); s = V((b_ * .8, 0, 0))
    nets("o1", lambda p: smin(cone(p, (DRX + .06 + b_, -.02, -.02), (1.36 + b_ * .6, -.02, .24), .024, .040), ell(p, T3(1.38 + b_ * .6, -.02, .25), (.060, .055, .060)), .02), (1.2, -.1, -.1), (1.5, .08, .36), "cream", .012); nets("o2", lambda p: smin(ell(p, T3(1.49 + b_ * .5, -.02, .22), (.060, .055, .055)), cone(p, (1.50 + b_ * .5, -.02, .2), (1.55 + b_ * .5, -.02, .02), .032, .020), .02), (1.38, -.1, -.05), (1.65, .08, .32), "cream", .012)
    ringx("o3", (1.63 + b_ * .4, -.02, .0), .052, .016, "cream", 1, 20); rod("o4", (1.55 + b_ * .5, -.02, .02), (1.60 + b_ * .4, -.02, .0), .018, "cream", None, 8)
ZR = -30
CE1 = ((-2.35, -5.6, .85), (.90, 0, .06), 41)
HB = lambda: (low(-2.7, 6, 8.), [setattr(q, "matrix_world", E(0, 0, ZR) @ T3(0, 2.0, 0) @ q.matrix_world) for q in bpy.data.objects if q.type == "MESH"])
def waves(t, plug=False, w=0.0, sp=2.6, gap=.62, n=11):
    """총성의 소리 마디: 밖에서 큰 고리로 밀려와 귓길로 좁아 든다. plug면 귀마개 앞에서 튕긴다"""
    for k in range(n):
        x = -4.2 + ((k * gap + t * sp) % (n * gap)); lim = .02 if plug else DRX - .04
        if x > lim: continue
        q = sm(x, -1.9, .10); r = (1.75 * (1 - q) ** 1.35 + .145 * (1 if x < .1 else .92)); ringx(f"w{k}", (x, 0, cline(x, w) if x > -.3 else 0.), r, .030 + .045 * (1 - q), SD if k % 2 else "wax" if False else SD, 1, 44, ry=.10 * (1 - q))
def s_a(n=42):
    """총성이 귓속으로 밀려들어 고막을 때린다"""
    HB(); pinna(); block(0., .019)
    def b(p, i):
        t = i / 12; waves(t + .85); drum(t, .055); cochlea(t, 0, 1.8 if t > .3 else .4); u = ease(seg(t, .25, 1.1)); return dict(cam=((mix((-3.7, -4.6, .7), CE1[0], u)), mix((-.02, 0, .10), CE1[1], u), 41 + 15 * (1 - u)), a=dict(hz=HZ(CE1), dr=V((DRX, -.1, 0)), co=V(tuple(CO + (0, -.2, 0))), op=V((-.2, 0, 0)), can=V((.5, 0, .2))))
    return loop(n, b, CE1, a={}, amb=.30, sun=(.35, -1.2, .75))
CJ = ((-3.0, -4.9, .75), (.22, 0, .08), 50)
def foam(x0, x1, r, w=0.0, nm="pl", seed=1):
    """폼 귀마개: 끝이 둥근 알약 모양 + 잔구멍"""
    P_ = [(x, 0, cline(x, w) if x > 0 else 0.) for x in np.linspace(x0, x1, 9)]; nets(nm, lambda p: np.min([cone(p, P_[k], P_[k + 1], r, r) for k in range(8)], 0) - .006 * vn(p / .03), (x0 - r * 1.1, -r * 1.2, -r * 1.2 - .02), (x1 + r * 1.1, r * 1.2, r * 1.2 + .2), "wax", .017 if r > .1 else .013)
    rn = np.random.default_rng(seed); G = rn.random((60, 3)); D_ = [];
    for g in G: a = pi * (1.0 + g[1]); x = x0 + (x1 - x0) * g[0]; z = np.interp(x, [q[0] for q in P_], [q[2] for q in P_]); D_.append((x, r * 1.0 * math.sin(a), z + r * 1.0 * math.cos(a)))
    dots(nm + "h", D_, .0052 + .006 * G[:, 2], "mustard", 6, 4)
def s_j(n=22):
    """귀마개가 막은 귀: 소리 고리가 앞에서 튕겨 흩어진다"""
    HB(); pinna(); block(0., .019)
    def b(p, i):
        t = i / 12; waves(t + .2, True); foam(-.16, .62, .172); drum(t, .004); cochlea(t, 0, .2); G = np.random.default_rng(8).random((34, 4)); P_, q = [], []
        for g in G: u = (g[0] + t * 1.7) % 1; a = g[1] * 2 * pi; P_.append((-.36 - 1.1 * u, -.1 + (.12 + .75 * u) * math.cos(a), (.12 + .85 * u) * math.sin(a))); q.append(.045 * (1 - u) * (.6 + g[2]))
        dots("bk", P_, np.array(q) + .001, SD, 8, 5); return dict(a=dict(hz=HZ(CJ), pl=V((.2, -.17, .1)), op=V((-.3, 0, 0))))
    return loop(n, b, CJ, a={}, amb=.30, sun=(.35, -1.2, .75))
CH8 = ((-2.6, -5.2, .95), (.34, 0, .24), 44)
def ghand(nm, M, k=1.0, c="uni"):
    """장갑손(주먹 + 엄지) + 소매. 손끝 = 원점, 팔은 -X로"""
    f = lambda p: smin(smin(cone(p, (-.30, 0, 0), (-.46, 0, 0), .165, .17), cone(p, (-.20, .02, .05), (-.02, 0, .035), .078, .062), .06), cone(p, (-.26, -.06, -.06), (-.05, -.03, -.055), .072, .055), .05); L_ = lambda q: loc(q, M); o = nets(nm, lambda p: f(L_(p)) * k, *bbx(M, (-.66, -.24, -.24), (.08, .24, .24)), "skind", .020 * k); nets(nm + "s", lambda p: (cone(L_(p), (-.58, 0, 0), (-1.9, 0, 0), .20, .27) - .012 * vn(L_(p) / .07)) * k, *bbx(M, (-2.0, -.3, -.3), (-.36, .3, .3)), c, .035 * k); nets(nm + "c", lambda p: np.maximum(np.abs(np.linalg.norm(L_(p)[..., 1:], axis=-1) - .20) - .035, np.abs(L_(p)[..., 0] + .60) - .05) * k, *bbx(M, (-.68, -.25, -.25), (-.52, .25, .25)), "uni2", .020 * k); return o
def bbx(M, lo, hi):
    P_ = np.array([tuple(M @ V((x, y, z))) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]); return P_.min(0), P_.max(0)
def s_h2(n=50):
    """귓바퀴를 위·뒤로 당기면 귓길이 펴지고, 가는 귀마개가 들어가 부푼다"""
    HB()
    def b(p, i):
        t = i / 12; w = ease(seg(t, .35, 1.0)); ins = ease(seg(t, 1.15, 1.85)); g = ease(seg(t, 2.1, 3.7)); pinna(w); block(w, .030); r = .080 + .098 * g; x1 = -1.25 + 1.90 * ins; foam(x1 - .80 + .10 * g, x1 - .02 * g, r, w); drum(t, .002); cochlea(t, 0, .1)
        T_ = V((-.22, -.02, .86 + .22 * w)); ghand("hu", Matrix.Translation(T_ + V((-.02, -.06, .03))) @ E(0, 0, 14) @ E(0, 118 - 8 * w, 0) @ E(180, 0, 0), .92); hx = x1 - .86 + .06 * g + .012 * math.sin(t * 9); ghand("hp", T3(hx - .06, -.02, -.01) @ E(0, 10, 0), .92); return dict(a=dict(hz=HZ(CH8), pull=T_, pl=V((x1 - .3, -.1, .1)), can=V((.62, 0, .0)), tip=V((x1, -.1, .05))))
    return loop(n, b, CH8, a={}, amb=.30, sun=(.35, -1.2, .75))

# ---------------- b: 소리 탑 ----------------
CB2 = ((.22, -8.2, 1.59), (.19, 0, 1.38), 61)
def muzzle(M): return M @ V((.70, 0, .055))
def shooter(M, t, shot, hat="cap", size=1.0, yaw=0.0, nm="s"):
    """선 자세로 겨눈 사수(개략). shot=반동 0~1"""
    ps = pose(hip=(2, 0, -26), chest=(4 - 5 * shot, 0, -8), head=(4, -8, 24 + yaw), hr=(.30 - .05 * shot, -.13, 1.27), hl=(.60 - .05 * shot, .04, 1.27), er=(-.3, -1, -.5), el=(-.2, 1, -.8), fl=(.14, .15, .09), fr=(-.16, -.15, .09)); q = person(nm, ps, dict(hat=hat, hatc="uni2", top="uni", bot="uni", boot="boot", size=size), ("vest", "belt"), M=M); return q
def arcs(nm, c, r, w, a0, a1, col=SD, n=36, ax="y"):
    """소리 물결: 옆에서 본(ax=y) 또는 위에서 본(ax=z) 활 모양"""
    A_ = np.linspace(R(a0), R(a1), n); tp = np.minimum(1, np.minimum(np.arange(n), n - 1 - np.arange(n)) / 5 + .25); return tub(nm, [(c[0] + r * math.cos(a), c[1] + (r * math.sin(a) if ax == "z" else 0), c[2] + (r * math.sin(a) if ax == "y" else 0)) for a in A_], w * tp, col, (0, 0, 1) if ax == "z" else (0, 1, 0))
def s_b2(n=48):
    """방아쇠를 당기자 소리 탑이 빨간 선(140)을 넘어 치솟는다"""
    yardy(12); TX = .78; NB = 14; H_ = .142; zb = .12
    bx("tb", T3(TX, .1, .05), (.42, .34, .06), "xgr", .02); [rod(f"tp{s}", (TX + s * .40, .1, .1), (TX + s * .40, .1, zb + NB * H_ + .12), .035, "steel", None, 10) for s in (-1, 1)]; bx("tt", T3(TX, .1, zb + NB * H_ + .14), (.46, .20, .04), "xgr", .015); z14 = zb + 7 * H_ ; bx("ln", T3(TX, -.12, z14), (.62, .035, .020), "red", .006); dots("lb", [(TX + s * .62, -.12, z14) for s in (-1, 1)], .055, "red", 12, 8)
    def b(p, i):
        t = i / 12; sh = max(0, math.exp(-((t - .28) % 1.25) * 7)) if t > .28 else 0; q = shooter(T3(-.78, .0, 0) @ E(0, 0, -4), t, sh); DL.arm(q, "aim", up=.03, k=1.12); A_ = (q["hl"] - q["hr"]).normalized(); mz = q["hr"] + A_ * .80 + V((0, 0, .09)); lv = 0
        for t0 in (.28, 1.53, 2.78): lv = max(lv, (seg(t, t0, t0 + .22) - .35 * seg(t, t0 + .5, t0 + 1.2)) if t > t0 else 0)
        nl = int(round(NB * lv)) if lv > 0 else 1
        for k in range(NB): on = k < nl; bx(f"b{k}", T3(TX, .1, zb + (k + .5) * H_), (.34, .16, H_ * .40), ("haird" if k < 4 else "scent" if k < 7 else "red" if k > 10 else "hot") if on else "xgr", .012)
        for t0 in (.28, 1.53, 2.78):
            v = t - t0
            if 0 <= v < .95:
                for k in range(3):
                    r = .16 + 2.5 * (v - k * .10)
                    if r > .16: arcs(f"ar{t0}{k}", mz, r, .050 * (1 - v * .75), -58, 58); arcs(f"as{t0}{k}", mz, r, .030 * (1 - v * .75), 130, 178)
        return dict(a=dict(mz=mz, l140=V((TX - .60, -.12, z14)), top=V((TX, -.05, zb + NB * H_)), head=q["head"], hz=HZ(CB2)))
    return loop(n, b, CB2, a={}, amb=.27, sun=SUNR)

# ---------------- c: 달팽이관 속 ----------------
def s_c2(n=48):
    """소리 물결이 지나가자 가지런하던 털이 꺾여 쓰러진 채 남는다"""
    rn = random.Random(5); X = np.linspace(-5, 5, 130); Y = np.linspace(-3.6, 4.2, 60); gz = lambda x, y: .22 * math.sin(x * .8 + .6) + .10 * y + .10 * abs(y - .4)
    mesh("fl", [(x, y, gz(x, y) + .030 * vn(np.array([[x / .14, y / .14, 1.]]))[0]) for y in Y for x in X], [(j * 130 + i, j * 130 + i + 1, j * 130 + 131 + i, j * 130 + 130 + i) for j in range(59) for i in range(129)], "airb", True)
    for k in range(7): z0 = 1.0 + k * .62; nets(f"wl{k}", lambda p, z0=z0, k=k: np.min([cone(p, (-5 + j * 2., 3.9 + .22 * math.sin(j + k), z0 + .22 * math.sin(j * .9 + k * .3)), (-3 + j * 2., 3.9 + .22 * math.sin(j + 1 + k), z0 + .22 * math.sin(j * .9 + .9 + k * .3)), .40, .40) for j in range(5)], 0) - .05 * vn(p / .22), (-5, 3.2, z0 - .8), (5, 4.6, z0 + .8), ("olfl", "olf")[k % 2], .075)
    nets("roof", lambda p: cone(p, (-5, 1.6, 4.3), (5, 1.6, 4.4), .75, .8) - .07 * vn(p / .25), (-5, .6, 3.2), (5, 2.8, 5.4), "olfl", .08); CL = [(x + (r % 2) * .16, -1.0 + r * .72 + rn.uniform(-.03, .03), rn.random() * 6, rn.random()) for r in range(5) for x in np.arange(-3.4, 3.5, .40)]
    def b(p, i):
        t = i / 12; wx = -4.4 + 5.6 * max(0, t - .25); G_, B_, BD, X_ = ([], []), ([], []), [], []
        for x, y, f, h in CL:
            z = gz(x, y); d = wx - x; gone = h < .72; fall = ease(d / .8) if d > 0 else 0; sw = .10 * math.sin(t * 3 + f + x) if d < 0 else (.30 * math.sin(t * 26 + f) * math.exp(-max(0, d) * .9)); push = 1.0 * math.exp(-((d - .25) / .45) ** 2); a = (sw + push) if not gone else sw * (1 - fall) + push * .5 + fall * (1.75 + .30 * math.sin(f)); BD.append((x, y, z + .06)); V_, F_ = (B_ if gone and fall > .75 else G_)
            for q in range(5):
                hh = .70 - .06 * abs(q - 2); c0 = np.array((x + .02 * (q % 2), y + (q - 2) * .062, z + .08)); LQ = [c0]
                for m_ in range(5): an = a * (m_ + .6) / 4.2 + .05 * (q - 2); LQ.append(LQ[-1] + np.array((math.sin(an), 0, math.cos(an))) * hh / 5)
                for m_ in range(5):
                    q0, q1, r0, r1 = LQ[m_], LQ[m_ + 1], .046 - .0072 * m_, .046 - .0072 * (m_ + 1); k = len(V_); V_ += [tuple(q0 + (r0, 0, 0)), tuple(q0 + (0, -r0, 0)), tuple(q0 - (r0, 0, 0)), tuple(q0 + (0, r0, 0)), tuple(q1 + (r1, 0, 0)), tuple(q1 + (0, -r1, 0)), tuple(q1 - (r1, 0, 0)), tuple(q1 + (0, r1, 0))]; F_ += [(k + j, k + (j + 1) % 4, k + 4 + (j + 1) % 4, k + 4 + j) for j in range(4)]
        mesh("hg", *G_, "haird"); mesh("hb", *B_, "hairx") if B_[0] else None; dots("bd", BD, .135, "fleshl", 12, 7)
        for k in range(3):
            x = wx - .10 - k * .42
            if -4.6 < x < 4.6: tub(f"wv{k}", [(x + .20 * math.sin(a * 1.4 + t * 5), -1.7 + a * .62, gz(x, -1.7 + a * .62) + .62 + .72 * math.sin(a / 9 * pi) + .10 * math.sin(a * 2 + t * 14)) for a in np.linspace(0, 9, 26)], .105 - .022 * k, SD, (1, 0, 0))
        cx = -.35 + .7 * ease(t / 4); return dict(cam=((cx, -5.6, 2.15), (cx * .6, 0, 1.20), 42), a=dict(w=V((wx, -1, 1.2)), hair=V((-1.0, -1.0, .8)), dead=V((-.6, -1.0, .35))))
    return loop(n, b, ((0, -5.6, 2.15), (0, 0, 1.2), 42), a={}, amb=.34, sun=(.55, -1.2, .8))

# ---------------- d: 두 귀 ----------------
CD2 = ((5.2, 0, 1.50), (0, 0, 1.33), 82)
def s_d2(n=42):
    """정면 얼굴: 왼쪽·오른쪽 귀에서 소리 고리가 번갈아 커진다"""
    yard(0, 8, near=1.0)
    def b(p, i):
        t = i / 12; s = math.sin(2 * pi * t / 1.2); q = person("s", pose(head=(1, 5 * s, 16 * s), hl=(.17, .27, 1.02), hr=(.17, -.27, 1.02), el=(-.4, 1, 0), er=(-.4, -1, 0)), dict(hat="cap", hatc="uni2", top="uni", bot="uni", boot="boot", size=1.0), ("vest", "belt")); H = q["Mh"]; e = {sd: q["head"] + H.to_3x3() @ V((-.01, sd * .325, -.04)) for sd in (1, -1)}
        for sd in (1, -1):
            on = max(0, s * sd)
            for k in range(3):
                u = (t * 1.5 + k / 3) % 1; r = .10 + .34 * u; c = e[sd] + V((0, sd * (.05 + .30 * u), 0)); w = .026 * (1 - u) * (.35 + .65 * on)
                if w > .004: tub(f"r{sd}{k}", [(c.x + .25 * r * math.cos(a), c.y + .22 * r * abs(math.cos(a)) * sd * 0 + .30 * r * math.cos(a), c.z + r * math.sin(a)) for a in np.linspace(0, 2 * pi, 30)], w, SD, (.3, 1, 0))
        return dict(a=dict(l=e[1], r=e[-1], head=q["head"], hz=HZ(CD2)))
    return loop(n, b, CD2, a={}, amb=.29, sun=SUNF(CD2))

# ---------------- e: 위에서 본 사수 ----------------
CE2 = ((4.0, .80, 4.05), (.12, .12, 1.42), 60)
def s_e2(n=54):
    """총구에서 퍼진 소리가 왼쪽 귀를 먼저 치고, 오른쪽 귀는 머리 그늘에 든다"""
    yard(0, 9, near=2.6); [bx(f"pl{j}", T3(-.30, -1.5 + j * .30, .075), (1.0, .142, .02), "wood", .006) for j in range(11)]
    for s in (-1, 1): nets(f"sb{s}", lambda p, s=s: np.min([rbox(p, T3(1.05 + .02 * (k % 2), s * (.72 + k * .42), .10) @ E(0, 0, 8 * (-1) ** k), (.16, .20, .10), .07) for k in range(3)], 0) - .012 * vn(p / .05), (.8, min(s * .4, s * 1.9), 0), (1.3, max(s * .4, s * 1.9), .24), "khaki", .026)
    def b(p, i):
        t = i / 12; T0 = (.25, 1.6, 2.95); sh = max([math.exp(-(t - q) * 7) if t >= q else 0 for q in T0]); q = shooter(T3(-.25, .10, .09), t, sh, "hair", yaw=-10); DL.arm(q, "aim", up=.03, k=1.35); mz = q["hr"] + (q["hl"] - q["hr"]).normalized() * .98 + V((0, 0, .09)); H = q["Mh"]; hd = q["head"]; e = {sd: hd + H.to_3x3() @ V((-.01, sd * .325, -.04)) for sd in (1, -1)}
        for t0 in T0:
            v = t - t0
            if not 0 <= v < 1.15: continue
            for k in range(3):
                r = .12 + 2.0 * (v - k * .11)
                if r <= .13: continue
                n_ = 72; A_ = np.linspace(R(-172), R(172), n_); L_ = []; dh = (hd - mz).to_2d().length; ah = math.atan2(hd.y - mz.y, hd.x - mz.x)
                for a in A_:
                    x, y = mz.x + r * math.cos(a), mz.y + r * math.sin(a); da = (a - ah + pi) % (2 * pi) - pi; block_ = r > dh - .30 and abs(da) < .34 and da * 1 > -.16        # 머리와 그 뒤 오른쪽 귀 쪽은 가려진다
                    ok = not block_ and abs(x) < 3
                    if ok: L_.append((x, y, 1.52))
                    if (not ok or a == A_[-1]) and L_:
                        if len(L_) > 3: tub(f"a{t0}{k}{len(bpy.data.objects)}", L_, .036 * (1 - v * .6), SD, (0, 0, 1))
                        L_ = []
        hit = max([math.exp(-(t - q - .42) * 3.2) if t >= q + .42 else 0 for q in T0]); c = e[1]
        for k in range(8): a = 2 * pi * k / 8 + .3; r0, r1 = .10, .10 + .20 * hit; hit > .15 and rod(f"ht{k}", c + V((r0 * math.cos(a), .05 + r0 * math.sin(a), .10)), c + V((r1 * math.cos(a), .05 + r1 * math.sin(a), .10)), .022, "red", .008, 7)
        return dict(a=dict(l=e[1] + V((0, .03, .05)), r=e[-1] + V((0, -.03, .05)), mz=mz, head=hd))
    return loop(n, b, CE2, a={}, amb=.30, sun=SUNF(CE2))

# ---------------- f: 시계 ----------------
CF2 = ((.05, -7.6, 1.35), (.03, 0, 1.18), 45)
def s_f2(n=48):
    """잔디 깎는 병사 뒤의 큰 시계: 소리가 3dB 커질 때마다 남은 시간이 절반"""
    yardy(14); C = V((.12, 1.35, 1.42)); RR = .98; F_ = T3(*C) @ E(90, 0, 0); lathe("cf", F_, [(.01, -.06), (RR + .14, -.06), (RR + .16, .0), (RR + .12, .10), (RR + .02, .10), (RR + .0, .04), (.01, .04)], "xbl", 60); lathe("cg", F_, [(RR + .0, .045), (.005, .046)], "xwh", 60); [rod(f"ck{k}", C + V((.90 * math.sin(R(k * 30)), -.075, .90 * math.cos(R(k * 30)))), C + V(((.80 if k % 3 else .74) * math.sin(R(k * 30)), -.075, (.80 if k % 3 else .74) * math.cos(R(k * 30)))), .022 if k % 3 else .034, "gun", None, 8) for k in range(12)]
    for s in (-1, 1): rod(f"cl{s}", C + V((s * .55, .1, -.85)), C + V((s * .72, .1, -1.72)), .06, "xgr", None, 10)
    def wedge(nm, h, r, c, off, y): A_ = [R(h * 30 + 1.2 + 27.6 * j / 6) for j in range(7)]; o = V((off * math.sin(R(h * 30 + 15)), 0, off * math.cos(R(h * 30 + 15)))); P_ = [C + o + V((.03 * math.sin(R(h * 30 + 15)), y, .03 * math.cos(R(h * 30 + 15))))] + [C + o + V((r * math.sin(a), y, r * math.cos(a))) for a in A_]; Q_ = [q + V((0, .06, 0)) for q in P_]; m_ = len(P_); mesh(nm, P_ + Q_, [tuple(range(m_))] + [(j, (j + 1) % m_, m_ + (j + 1) % m_, m_ + j) for j in range(m_)], c)
    def b(p, i):
        t = i / 12; ST = (1.15, 2.0, 2.85); lf = (8, 4, 2, 1)
        for h in range(8):
            t0 = ST[0] if h >= 4 else ST[1] if h >= 2 else ST[2] if h >= 1 else 99; v = t - t0
            if v <= 0: gr = ease(seg(t, .05 + h * .05, .25 + h * .05)); gr > .02 and wedge(f"wd{h}", h, .70 * gr, ("haird", "haird", "scent", "hot")[sum(t > q for q in ST)], .02 * math.sin(t * 9 + h), -.13)
            elif v < .5: wedge(f"wd{h}", h, .70 * (1 - v / .5) + .02, "red", .55 * v, -.13 - .8 * v)
        ho = sum(ease(seg(t, q, q + .3)) * d for q, d in zip(ST, (4, 2, 1))); ha = R((8 - ho) * 30); rod("hh", C + V((0, -.20, 0)), C + V((.66 * math.sin(ha), -.20, .66 * math.cos(ha))), .034, "gun", .018, 8); lathe("hc", F_ @ T3(0, 0, .20), [(.075, -.03), (.075, .03), (.01, .04)], "red", 18)
        x = -1.42 + .33 * t; q = person("s", walk((t * .75) % 1, hands=False, lean=9), dict(hat="bucket", hatc="khaki", top="uni", bot="uni", boot="boot", size=.92), ("belt",), M=T3(x - .42, -.65, 0) ); M = T3(x + .40, -.65, 0); vb = .012 * math.sin(t * 50); nets("mw", lambda p: smin(rbox(p, M @ T3(0, 0, .22 + vb), (.27, .23, .09), .06), ell(p, M @ T3(.02, 0, .34 + vb), (.15, .14, .09)), .04), (x + .05, -1.0, .05), (x + .75, -.3, .5), "red", .020); bx("me", M @ T3(.02, 0, .44 + vb), (.09, .08, .03), "gun", .01)
        for sx in (-.20, .20): lathe(f"mh{sx}", M @ T3(sx, -.25, .12) @ E(90, 0, 0), [(.01, .03), (.05, .03), (.06, .02), (.115, .03), (.12, -.02), (.01, -.03)], "gun", 20)
        for s in (1, -1): h_ = q["hl"] if s > 0 else q["hr"]; tube(f"mb{s}", curve([M @ V((-.22, s * .12, .26)), M @ V((-.45, s * .12, .62)), V((h_.x + .02, -.65 + s * .16, .86))], 12), .018, "steel", 7)
        rod("mg", V((x - .10, -.83, .86)), V((x - .10, -.47, .86)), .022, "gun", None, 8); G = np.random.default_rng(3).random((60, 5)); P_, r_ = [], []
        for g in G: u = (g[0] + t * 1.8) % 1; P_.append((x + .10 - .75 * u * (.4 + g[1]), -.85 - .35 * g[2], .16 + (1.5 * u - 1.7 * u * u) * (.3 + .7 * g[3]))); r_.append(.014 + .014 * g[4])
        dots("gr", P_, np.array(r_), "lawn2", 5, 3); return dict(a=dict(c=C, mw=M @ V((0, -.2, .3)), hz=HZ(CF2)))
    return loop(n, b, CF2, a={}, amb=.28, sun=SUNR)

# ---------------- g: 말기 ----------------
CG2 = ((.10, -5.6, .55), (0, 0, .12), 52)
def s_g2(n=42):
    """두 손가락 사이에서 뚱뚱한 귀마개가 점점 가늘고 길어진다"""
    yardy(15, 1.5, 6.5, y1=4.2); [setattr(q, "matrix_world", T3(0, 0, -1.35) @ q.matrix_world) for q in bpy.data.objects if q.type == "MESH"]; bx("ta", T3(0, .5, -1.08), (2.4, .9, .06), "wood", .02); [bx(f"tl{k}", T3(-1.9 + k * .62, .5, -1.012), (.012, .9, .006), "secb", 0) for k in range(7)]
    lathe("cs", T3(-.92, .35, -1.0), [(.01, .0), (.26, .0), (.28, .05), (.28, .30), (.25, .32), (.25, .08), (.01, .07)], "teal", 36); [nets(f"cp{k}", lambda p, k=k: cone(p, (-1.0 + k * .15, .30, -.88), (-.98 + k * .14, .36, -.60), .075, .07) - .004 * vn(p / .03), (-1.2 + k * .15, .1, -1.0), (-.8 + k * .15, .55, -.45), "wax", .016) for k in range(2)]
    def b(p, i):
        t = i / 12; g = ease(seg(t, .75, 2.7)); ro = .16 * math.sin(t * 9) * seg(t, .5, .8); r = .235 - .155 * g; L_ = .30 + .34 * g; bump = .08 * max(0, math.sin(t * 13)) * (1 - seg(t, .3, .5)); zc = .22; M = T3(0, 0, zc) @ E(0, 0, 0); nets("pl", lambda p: np.maximum(cone(p, (-L_, 0, zc), (L_, 0, zc), r, r * .93), np.abs(p[..., 0]) - L_ - .10 + .5 * np.maximum(0, np.hypot(p[..., 1], p[..., 2] - zc) - r * .6)) - .010 * vn(p / .05 + ro * 3), (-L_ - .3, -r * 1.2, zc - r * 1.2), (L_ + .3, r * 1.2, zc + r * 1.2), "wax", .020)
        G = np.random.default_rng(2).random((110, 3)); D_ = [];
        for q in G: a = q[1] * 2 * pi + ro * 12; D_.append(((q[0] * 2 - 1) * L_, r * 1.01 * math.cos(a), zc + r * 1.01 * math.sin(a)))
        dots("ph", D_, .008 + .012 * G[:, 2], "mustard", 7, 4); f = .13
        for s in (1, -1):                                                                # 위 = 엄지, 아래 = 검지(두 손)
            x = s * .30
            for nm, zz, dx in (("t", zc + r + f * .72, ro), ("i", zc - r - f * .72, -ro)): nets(f"f{nm}{s}", lambda p, zz=zz, dx=dx, x=x, nm=nm: smin(cone(p, (x + dx * .5, -.06, zz), (x + s * .55 + dx * .3, .02, zz + (.10 if nm == "t" else -.10)), f, f * 1.12), ell(p, T3(x + s * .95 + dx * .2, .05, zc + (.10 if nm == "t" else -.12)), (.36, .26, .30)), .10), (min(x - .2, x + s * 1.45) , -.35, zc - .95), (max(x + .2, x + s * 1.45), .4, zc + .95), "skind", .026)
            nets(f"sv{s}", lambda p: cone(p, (s * 1.50, .06, zc - .05), (s * 2.7, .1, zc - .7), .27, .36) - .016 * vn(p / .08), (min(s * 1.15, s * 2.9), -.4, -1.2), (max(s * 1.15, s * 2.9), .55, .7), "uni", .036)
        return dict(a=dict(pl=V((0, -r, zc)), hz=HZ(CG2)))
    return loop(n, b, CG2, a={}, amb=.29, sun=SUNR)

# ---------------- i: 손으로 덮어 확인 ----------------
CI2 = ((5.4, 0, 1.52), (0, 0, 1.33), 80)
def s_i2(n=44):
    """귀마개 낀 얼굴: 두 손으로 귀를 덮었다 뗐다. 소리 물결이 밀려온다"""
    yard(0, 16, near=1.0)
    def b(p, i):
        t = i / 12; u = ease(seg(t, .55, .9)) * (1 - ease(seg(t, 1.75, 2.1))) + ease(seg(t, 2.55, 2.85)); M0 = Matrix.Identity(4); hz_ = 1.36
        k0 = pose(head=(1, 3 * math.sin(t * 2), 5 * math.sin(t * 1.6)), hl=(.17, .30, 1.05), hr=(.17, -.30, 1.05), el=(-.1, 1, -.3), er=(-.1, -1, -.3)); hd = V((.02, 0, 1.42)); tg = {s: V((.22, s * (.43 + .28 * (1 - u)), 1.02 - .38 * u)) for s in (1, -1)}
        q = person("s", DL.reach(k0, M0, hl=tg[1], hr=tg[-1]), dict(hat="hair", top="uni", bot="uni", boot="boot", reach=True), ("vest", "belt")); H = q["Mh"].to_3x3(); hd = q["head"]
        for s in (1, -1): e = hd + H @ V((.0, s * .335, -.035)); rod(f"pg{s}", e, e + H @ V((0, s * .085, 0)), .034, "wax", .030, 12)
        for s in (1, -1):
            for k in range(4):
                v = (t * 1.05 + k / 4) % 1; y = 1.75 - 1.22 * v; lim = .60 + .12 * u
                if y < lim: continue
                w = .028 * (1 - .5 * u); tub(f"wv{s}{k}", [(.05, s * (y - .16 * math.cos(a)), hd.z - .04 + (.20 + .30 * (1 - v)) * math.sin(a) * 1.5) for a in np.linspace(-1.0, 1.0, 20)], w, SD, (1, 0, 0))
        return dict(a=dict(l=hd + V((0, .36, -.04)), r=hd + V((0, -.36, -.04)), hz=HZ(CI2)))
    return loop(n, b, CI2, a={}, amb=.29, sun=SUNF(CI2))
SHOTS = dict(a=s_a, b=s_b2, c=s_c2, d=s_d2, e=s_e2, f=s_f2, g=s_g2, h=s_h2, i=s_i2, j=s_j)
if __name__ == "__main__": main(SHOTS)
