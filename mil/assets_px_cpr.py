"""MD151 심폐소생술 3D: 쓰러진 사람(등을 대고 누움, 머리 = -X, 가슴 누르는 자리 = 원점)과 무릎 꿇고 누르는 사람, 옆에서 자른 몸속(개략), 자동심장충격기, 승강장.
자세 기준: 가슴 한가운데(가슴뼈 아래쪽 절반), 두 손 포갬, 팔꿈치 곧게, 어깨가 손 바로 위, 힘은 끝까지 풀되 손은 붙임. 충격 때는 모두 손을 뗀다
샷: a(걷다 쓰러짐 40) xa(몸속: 심장이 멎음 36) b(반응→119→숨 68) c(누르기 바깥 30) xc(누르기 몸속 8장 되풀이) d(눌렀다 끝까지 풀기 30) e(심장이 다시 참 30) f(2분 교대 60) g(충격 뒤 바로 누르기 68) h(승강장 60)
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_cpr.py 샷,샷 out/MD151/px3 [장번호]"""
from assets_px_names import *
from assets_px_people import vn, cone, ell, rbox, smin
def loop(n, build, cam, _l=loop, **k):                                    # build가 돌려준 점을 장마다 앵커로
    return _l(n, lambda p, i: dict(a=build(p, i) or {}), cam, **k)
def keepall():
    upd()
    for o in bpy.data.objects: o["keep_"] = 1
U = 1.34; CYC = 8; DEEP = .088                                            # 15장/초 ÷ 8장 = 1분에 112번. 깊이 .088 = 몸 비율로 약 5cm
RES = dict(top="uni", bot="uni2", hat="cap", hatc="uni2"); RES2 = dict(top="uni", bot="uni2", hat="helm", hatc="helm"); PAT = dict(top="gblue", bot="gdark", hat="hair", boot="xwh", face="none", cargo=False)
FW = lambda q, *v: q["Mh"] @ (V(v) * U * .92)
press = lambda f: .5 - .5 * math.cos(6.28318 * f)
SG = lambda t, a, d=.35: ease((t - a) / d)

def patient(nm="pt", w=None, bare=False, x0=0.0, y0=0.0, arms=.34):
    """등을 대고 누운 사람. 원점(x0,y0)이 가슴뼈 아래쪽 절반의 한가운데"""
    w = {**PAT, "size": .92, **(w or {})}; w["top"] = "skind" if bare else w["top"]; o0 = set(bpy.data.objects)
    q = person(nm, pose(hl=(.02, arms, .92), hr=(.02, -arms, .92), el=(-.4, 1, 0), er=(-.4, -1, 0), chest=(0, 0, 0), head=(0, 0, 0), fl=(0, .13, .09), fr=(0, -.13, .09), tl=(38, 14), tr=(38, 14)), w, (), M=T3(0, y0, .215) @ E(0, -90, 0))
    for o in [o for o in bpy.data.objects if o not in o0 and any(s in o.name for s in ("_pk", "_plk") + (("_cf", "_col") if bare else ()))]: bpy.data.objects.remove(o)
    dx = x0 - q["chest"].x + .022; new = [o for o in bpy.data.objects if o not in o0]
    for o in new: o.matrix_world = T3(dx, 0, 0) @ o.matrix_world
    q = {k: (T3(dx, 0, 0) @ v if isinstance(v, (Matrix, V)) else v) for k, v in q.items()}
    for s in (1, -1): tube(f"{nm}cl{s}", [FW(q, .226 - .012 * abs(a), s * .084 + .036 * a, -.060 + .016 * a * a) for a in (-1, -.5, 0, .5, 1)], .0085, "eye")
    upd(); q["obj"] = [o for o in bpy.data.objects if o not in o0]; q["x0"], q["y0"] = x0, y0; return q
def denter(q):
    """가슴만 눌리게: go(깊이)"""
    keep = []
    for o in q["obj"]:
        if o.type != "MESH" or not any(s in o.name for s in ("_top", "_leg", "_plk", "pad")): continue
        W = np.array(o.matrix_world); n = len(o.data.vertices); c = np.empty(n * 3); o.data.vertices.foreach_get("co", c); c = c.reshape(-1, 3); P = c @ W[:3, :3].T + W[:3, 3]; g = np.exp(-((P[:, 0] - q["x0"]) / .15) ** 2 - ((P[:, 1] - q["y0"]) / .15) ** 2) * np.clip((P[:, 2] - .12) / .27, 0, 1.05); keep.append((o, P, g, np.linalg.inv(W)))
    def go(d):
        for o, P, g, I in keep: Q = P.copy(); Q[:, 2] -= d * g; o.data.vertices.foreach_set("co", (Q @ I[:3, :3].T + I[:3, 3]).ravel()); o.data.update()
    return go
TOP = .402                                                                # 누운 가슴 높이
def kneel(nm, M, lean=8, pel=(0, .60), hl=(.2, .16, .62), hr=(.2, -.16, .62), head=(4, 0, 0), w=None, gear=("belt",), el=(-.3, 1, -.4), er=(-.3, -1, -.4), hip=(0, 0), kx=.10):
    """무릎 꿇은 사람(+x를 봄). 손 = M 안의 실제 자리"""
    w = {**RES, **(w or {}), "anchor": "pel", "reach": 1}; q = person(nm, pose(pel=(pel[0], 0, pel[1] - .0675), hip=(lean, *hip), chest=(0, 0, 0), head=head, hl=hl, hr=hr, el=el, er=er), w, gear, M=M, cut=("legs", "boot0", "boot1"))
    n3 = lambda v: np.array(tuple(v)); R3 = M.to_3x3(); hp = [q["hipL"], q["hipR"]]; kn = [M @ V((pel[0] + kx, s * .135, .125)) for s in (1, -1)]; an = [M @ V((pel[0] - .30, s * .125, .115)) for s in (1, -1)]; c = (hp[0] + hp[1]) / 2
    def f(p):
        d = cone(p, n3(hp[0]), n3(hp[1]), .175, .175)
        for i in (0, 1): d = smin(d, smin(cone(p, n3(hp[i]), n3(kn[i]), .142, .118), cone(p, n3(kn[i]), n3(an[i]), .112, .098), .02), .05)
        return d - .005 * vn(p / .07)
    pts = np.array([n3(x) for x in hp + kn + an]); nets(nm + "_leg", f, pts.min(0) - .22, pts.max(0) + .22, w["bot"], .014)
    for i in (0, 1): a = an[i]; t = M @ V((pel[0] - .44, (1, -1)[i] * .125, .075)); nets(f"{nm}_bt{i}", lambda p, a=a, t=t: np.maximum(smin(cone(p, n3(a), n3(t), .112, .092), cone(p, n3(t), n3(t + R3 @ V((.03, 0, -.03))), .088, .080), .03), -p[..., 2] + .004), np.minimum(n3(a), n3(t)) - .16, np.maximum(n3(a), n3(t)) + .16, "boot", .012)
    return q
def presser(nm, M, d, y=0.0, w=None, look=0, L_=.475, top=TOP):
    """가슴 누르기: M = 환자 옆(+x가 환자 쪽), y = 환자 가운데까지 거리. 팔은 곧게, 어깨는 손 바로 위"""
    hz = top - d + .105; zs = hz + .035 + math.sqrt(L_ ** 2 - .161 ** 2); pz_ = .70 - .5 * d; ln = math.acos(max(-1, min(1, (zs - pz_) / .342))); px_ = y - .342 * math.sin(ln)
    q = kneel(nm, M, math.degrees(ln), (px_, pz_), (y, .020, hz + .062), (y, -.020, hz), (2 + look, 0, 0), w, el=(-.15, 1, 0), er=(-.15, -1, 0)); return q
FROMY = lambda x, y=.78: T3(x, y, 0) @ E(0, 0, -90)                       # 환자의 왼쪽(+y)에서 -y를 봄
TOY = lambda x, y=.78: T3(x, -y, 0) @ E(0, 0, 90)

def track(yl=1.75, trees=26):
    nz = lambda x, y, k, s: S.noise2(np.asarray(x) * k + 60, np.asarray(y) * k + 60, s) - .5
    def h(x, y): q = np.clip((np.asarray(y) - 12) / 34, 0, 1); return q * q * (6 + 12 * (nz(x, y, .06, 9) + .5))
    fn = lambda x, y: np.where(np.asarray(y) < yl, np.where((np.abs((np.asarray(y) + 1.35) % 3.05) < .045), 2, np.where(nz(x, y, 1.1, 4) > .13, 1, 0)), np.where(nz(x, y, .45, 12) > .05, 4, 3))
    LD.ground(h, (-34, 34), (-9, 56), (fn, ["roofr", "rust", "xwh", "lawn", "lawn2"]), 620, 560, px_=1.3); box("kerb", (0, yl, .03), (68, .12, .08), "xwh", None, bevel=0); rn = random.Random(4)
    LD.tufts("tf", [(x, y, float(h(x, y))) for x, y in ((rn.uniform(-15, 15), rn.uniform(yl + .3, 17)) for _ in range(1500))], .28, "lawn2", 6, 4); LD.tufts("tg", [(rn.uniform(-9, 9), rn.uniform(yl + .4, 11), 0) for _ in range(160)], .26, "gyel", 2, 5)
    for k in range(trees): x, y = rn.uniform(-24, 24), rn.uniform(17, 40); LD.pine(x, y, float(h(x, y)) - .1, rn.uniform(3.4, 6.2), 300 + k, c="leafb" if k % 3 else "lawn")
    for x in (-3.4, 2.6): rod("gp", (x, 9.5, 0), (x, 9.5, 2.5), .07, "xwh")
    rod("gb", (-3.4, 9.5, 2.5), (2.6, 9.5, 2.5), .07, "xwh"); [rod("gn", (-3.4 + .5 * k, 9.6, 0), (-3.4 + .5 * k, 9.6, 2.5), .012, "xwh", verts=5) for k in range(1, 12)]; [rod("gm", (-3.4, 9.6, .42 * k), (2.6, 9.6, .42 * k), .012, "xwh", verts=5) for k in range(1, 6)]
    box("bn", (3.6, 3.2, .46), (1.7, .42, .07), "wood"); [box("bl", (3.6 + s * .65, 3.2, .22), (.08, .36, .44), "steel") for s in (-1, 1)]; cyl("btl", (3.2, 3.2, .62), .06, .24, "gblue", "Z", None, 12); box("tow", (3.9, 3.2, .52), (.46, .44, .05), "xwh")
def HZ(c): c_, l_ = V(c[0]), V(c[1]); d = (l_ - c_).normalized(); d.z = 0; return c_ + d.normalized() * 4000
A3 = lambda q: dict(hd=q["head"], ch=V((q["x0"], q["y0"], TOP)), ft=q["ankL"])

# ---------------- 1 걷다 쓰러짐 ----------------
CA_ = ((2.5, -3.3, 1.65), (.08, .1, .74), 40)
def s_a():
    track(); keepall()
    def build(p, i):
        t = i / FPS; f = clamp01((t - .42) / .62); fa = f * f; k = math.sin(math.pi * f); stag = clamp01((t - .15) / .3)
        P_ = walk(.10 + t * 1.15, st=.30 * (1 - .8 * stag)); q0 = pose(hl=(.02 + .2 * k, .34, .92 + .1 * k), hr=(.02 + .24 * k, -.34, .92 + .16 * k), el=(-.4, 1, 0), er=(-.4, -1, 0), chest=(0, 0, 0), head=(0, 0, 0), fl=(.02, .13, .09), fr=(.02, -.13, .09), tl=(38, 14), tr=(38, 14)); m = ease((t - .30) / .4)
        g_ = pose(); P2 = {}
        for n in P_:
            a, b = P_[n], q0[n]; P2[n] = tuple(u + (v - u) * m for u, v in zip(a, b)) if isinstance(a, (tuple, list, V)) else a
        if stag and f < 1: P2["hr"] = tuple(u + (v - u) * (stag * (1 - f)) for u, v in zip(P2["hr"], (.20, .02, 1.18)))
        if f > 0 and f < 1: P2["pel"] = (P2["pel"][0], 0, .93 - .16 * k)
        bn = .05 * math.exp(-(t - 1.04) * 7) * abs(math.sin((t - 1.04) * 14)) if t > 1.04 else 0; xf = .70
        q = person("pt", P2, {**PAT, "size": .92, "face": "none" if f > .5 else "dot", "anchor": "feet"}, (), M=T3(xf - .62 + .62 * min(1, t / .42), 0, .215 * ease(f) + bn) @ E(0, -90 * fa, 0) @ E(0, 0, 0))
        [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if "pt_pk" in o.name or "pt_plk" in o.name]
        if f > .5: [tube(f"cl{s}", [FW(q, .226 - .012 * abs(a), s * .084 + .036 * a, -.060 + .016 * a * a) for a in (-1, -.5, 0, .5, 1)], .0085, "eye") for s in (1, -1)]
        z = ease((t - .62) / 1.5); c0, l0, c1, l1 = V(CA_[0]), V(CA_[1]), V((-.05, -3.2, .72)), V((-.13, 0, .42)); cam = (tuple(c0.lerp(c1, z)), tuple(l0.lerp(l1, z)), 38 + 6 * z); return dict(hd=q["head"], ch=q["chest"], hz=HZ(cam), cam_=cam)
    l_ = loop(40, build, CA_, amb=.34); an0 = l_["anim"]
    def an(i): a = an0(i); a = a.get("a", a); cam = a.pop("cam_"); return dict(a=a, cam=cam)
    l_["anim"] = an; return l_

# ---------------- 몸속(옆에서 자름, 개략) ----------------
CX_ = ((-.16, -4.6, 1.02), (-.16, 0, .72), 46)
HB = V((-.045, -.03, .225))
ART = [(-.075, .285), (-.10, .345), (-.17, .335), (-.27, .262), (-.40, .232), (-.52, .235), (-.60, .285), (-.67, .345)]; VEN = [(.92, .125), (.60, .130), (.30, .135), (.12, .150), (.02, .200)]
def dentz(x, z, d): return d * np.exp(-(x / .16) ** 2) * np.clip((z - .10) / .28, 0, 1.0)
def bodyf(p, d=0.0, legs=True):
    p = p.copy(); p[..., 2] = p[..., 2] + dentz(p[..., 0], p[..., 2], d) * 1.0; P = lambda *v: np.array(v)
    q = smin(cone(p, P(-.20, .05, .222), P(.20, .05, .215), .182, .178), cone(p, P(.20, .05, .215), P(.42, .05, .20), .178, .172), .05); q = smin(q, cone(p, P(-.22, .02, .21), P(-.46, .02, .235), .118, .115), .05)
    hd_ = smin(ell(p, T3(-.70, 0, .305), (.268, .272, .276)), ell(p, T3(-.60, 0, .315), (.19, .25, .245)), .05); q = smin(q, hd_, .035)
    if legs: q = smin(q, cone(p, P(.44, .10, .185), P(1.25, .12, .15), .135, .10), .05)
    return q
def insides(d=0.0, fill=1.0, sq=0.0, glow=0.0, first=True):
    """자른 몸: 겉 + 빈 속 + 뼈 + 뇌 + 심장(fill = 피가 찬 정도 0~1)"""
    lo, hi = (-1.02, 0, -.04), (1.30, .34, .62); half = lambda p: np.maximum(bodyf(p, d), -p[..., 1])
    o = nets("xb", half, lo, hi, "skind", .012); o = bpy.data.objects.get("xb") if o is None else o; hairf = lambda c: np.where((c[:, 0] < -.62) & (c[:, 0] + .72 * (c[:, 2] - .30) < -.735), 1, np.where(c[:, 0] > .36, 3, np.where((c[:, 0] > -.335), 2, 0)))
    paint(o, lambda c: hairf(c), ("skind", "hair", "gblue", "gdark"))
    nets("xc", lambda p: np.maximum(np.maximum(bodyf(p, d, True) + .030, np.abs(p[..., 1] + .004) - .010), p[..., 0] - 1.2), (-1.0, -.03, 0), (1.25, .02, .6), "lavac", .010)
    dz = lambda x, z: z - float(dentz(np.array(x), np.array(z), d))
    nets("xsk", lambda p: np.maximum(np.abs(ell(p, T3(-.715, 0, .325), (.218, .3, .222)) + .004) - .013, np.abs(p[..., 1] + .018) - .016), (-.96, -.05, .06), (-.46, .02, .58), "bone", .008)
    nets("xbr", lambda p: ell(p, T3(-.722, -.02, .345), (.176, .085, .165)) - .013 * np.sin(p[..., 0] * 62 + 2.2 * np.sin(p[..., 2] * 44)) * np.cos(p[..., 2] * 50 + 1.6 * np.sin(p[..., 0] * 38)), (-.95, -.14, .14), (-.50, .03, .55), "pigp" if glow > .5 else "pigd", .007); nets("xbs", lambda p: smin(cone(p, np.array((-.64, -.02, .24)), np.array((-.55, -.02, .165)), .045, .030), ell(p, T3(-.735, -.03, .185), (.075, .06, .055)), .02), (-.86, -.12, .08), (-.48, .05, .32), "rice", .008)
    for k in range(17): x = -.50 + .10 * k; z = .128 - .045 * math.cos((x + .1) * 3.6) * (x < .5) - (x >= .5) * .0; box("sp", (x, -.012, max(.075, z)), (.070, .05, .058), "bone", None, bevel=.012)
    N = 9; [box("st", (x, -.018, dz(x, .372) - .012), (.036, .05, .030), "bone", None, (0, math.atan2(dz(x + .02, .372) - dz(x - .02, .372), .04) * -1, 0), bevel=.008) for x in np.linspace(-.24, .055, N)]
    # 심장: 두꺼운 벽 + 두 칸 + 피. 눌리면 납작, 풀리면 부푼다
    hc = V((HB.x, HB.y, HB.z - .42 * d)); a_, b_ = .122 * (1 + .16 * sq), .098 * (1 - .46 * sq); hs = lambda p, g=0.0: smin(ell(p, Matrix.Translation(hc) @ E(0, 24, 0), (a_ + g, .075, b_ + g)), ell(p, Matrix.Translation(hc + V((-.045, 0, .030 * (1 - .5 * sq)))) @ E(0, 24, 0), (.070 + g, .07, .068 * (1 - .4 * sq) + g)), .03)
    nets("hw", lambda p: np.maximum(hs(p), -p[..., 1] - .055), (-.24, -.10, .02), (.14, .05, .40), "gred", .007)
    cav = lambda p: np.maximum(np.maximum(hs(p) + .026, .0085 - np.abs((p[..., 0] - hc.x) * .42 + (p[..., 2] - hc.z) * .9 + .004)), np.abs(p[..., 1] + .058) - .010)
    nets("hv", cav, (-.24, -.08, .02), (.14, -.03, .40), "lavac", .006); lv = hc.z - b_ + (.012 + 2 * b_ * 1.05) * fill
    if fill > .04: nets("hb", lambda p: np.maximum(np.maximum(cav(p) - .001, np.abs(p[..., 1] + .068) - .014), p[..., 2] - lv - .006 * np.sin(p[..., 0] * 70)), (-.24, -.10, .02), (.14, -.03, .40), "lava" if glow > 1 else "comb", .006)
    W = lambda P, y=-.03: [V((x, y, dz(x, z) if x > -.3 else z)) for x, z in P]; sm = lambda P: [P[0]] + [V((a + b) / 2) if q else V(b) for a, b in zip(P, P[1:]) for q in (1, 0)]
    tube("ar", sm(W(ART)), .021, "red"); tube("ar2", sm(W([(-.60, .285), (-.72, .275), (-.82, .32)])), .014, "red"); tube("ve", sm(W(VEN, -.045)), .021, "gblue")
    upd(); return {**{f"a{k}": q for k, q in enumerate(W(ART, -.06))}, **{f"v{k}": q for k, q in enumerate(W(VEN, -.075))}, "br": V((-.72, -.1, .345)), "ht": hc + V((0, -.08, 0)), "top": V((0, -.02, .402 - d)), "top0": V((0, -.02, .402))}
def s_xa():
    track(); keepall()
    def build(p, i):
        t = i / FPS; b = math.exp(-((t - .25) / .10) ** 2) + .55 * math.exp(-((t - .95) / .10) ** 2) + .22 * math.exp(-((t - 1.55) / .09) ** 2) ; return {**insides(0, .62 - .12 * b, .55 * b, 1 if t < 1.35 else 0), "hz": HZ(CX_)}
    return loop(36, build, CX_, amb=.36)
def s_xc():
    track(); keepall()
    def build(p, i):
        u = press(i / CYC); d = DEEP * u; a = insides(d, .92 - .60 * u, .9 * u, 1); q = presser("rs", FROMY(0), d, .755); return {**a, "hz": HZ(CX_), "hd": q["head"]}
    return loop(CYC, build, CX_, amb=.36)

# ---------------- 2 반응 → 119 → 숨 ----------------
CB_ = ((1.5, -4.2, 1.8), (.04, .40, .84), 38)
def phone(q, side="hr"): R_ = q["Mh"].to_3x3().to_4x4(); R_.translation = q["head"] + q["Mh"].to_3x3() @ V((.03, -.375 if side == "hr" else .375, -.05)); bx("ph", R_, (.045, .016, .085), "gun", .01); bx("phs", R_ @ T3(0, .018 if side == "hr" else -.018, 0), (.036, .004, .070), "screen", 0)
def s_b():
    track(); patient(); keepall()
    def build(p, i):
        t = i / FPS; tap = .035 * abs(math.sin(t * 9)) * (t < 1.35); u = SG(t, 1.35, .4); v = SG(t, 2.7, .45); hd = (26 - 8 * u + 14 * v, 0, -22 * v + 14 * u * (1 - v))
        a = kneel("rs", FROMY(-.19, .80), 40 - 24 * u + 20 * v, (.06, .60), tuple(V((.62, .15, .47 + tap)).lerp(V((.30, .20, .50)), u)), tuple(V((.62, -.15, .47 + tap)).lerp(V((.30, -.20, .50)), u)), hd)
        c = SG(t, 1.25, .35); b = person("cl", pose(hl=tuple(V((.10, .28, .86)).lerp(V((.34, .20, 1.10)), c * (.6 + .4 * abs(math.sin(t * 5))))), hr=tuple(V((.10, -.28, .86)).lerp(V((.10, -.36, 1.62)), c)), el=(-.3, 1, -.4), er=(-.2, -1, -.3), head=(6, 3 * math.sin(t * 5) * c, 0), chest=(5 + 2 * math.sin(t * 5) * c, 0, 0)), {**RES, "hat": "helm", "hatc": "helm"}, ("belt",), M=T3(.62 - .06 * c, 1.02, 0) @ E(0, 0, -112))
        if c > .55: phone(b)
        return dict(hz=HZ(CB_), hd=V((-.7, 0, .5)), rs=a["head"], cl=b["hr"], sh=V((-.28, .1, .45)), ch=V((0, 0, .42)))
    return loop(68, build, CB_, amb=.34)

# ---------------- 3 누르기(바깥) → 몸속 ----------------
def s_c():
    track(); q0 = patient(); go = denter(q0); keepall(); c0, l0 = V((2.65, -3.2, 1.95)), V((-.02, .22, .76)); c1, l1 = V(CX_[0]), V(CX_[1])
    def build(p, i): u = press(i / CYC); go(DEEP * u); q = presser("rs", FROMY(0), DEEP * u, .755); z = ease((i - 12) / 17); return dict(hd=q["head"], ch=V((0, 0, TOP - DEEP * u)), cam_=(tuple(c0.lerp(c1, z)), tuple(l0.lerp(l1, z)), 45 + 1 * z))
    return camd(loop(30, build, CX_, amb=.34))
def camd(l_):
    an0 = l_["anim"]
    def an(i): a = an0(i); a = a.get("a", a); cam = a.pop("cam_"); a["hz"] = HZ(cam); return dict(a=a, cam=cam)
    l_["anim"] = an; return l_

# ---------------- 4 눌렀다 끝까지 풀기 (느리게, 낮은 옆 모습) ----------------
SLOW = lambda i: (lambda f: ease(f / .30) if f < .30 else 1 if f < .38 else 1 - ease((f - .38) / .34) if f < .72 else 0)(i / 30)
CD_ = ((1.6, -3.7, 1.2), (-.04, .06, .76), 44)
def s_d():
    track(); q0 = patient(); go = denter(q0); keepall()
    def build(p, i): u = SLOW(i); go(DEEP * u); q = presser("rs", FROMY(0), DEEP * u, .755); return dict(hz=HZ(CD_), hd=q["head"], top=V((0, -.10, TOP - DEEP * u)), top0=V((0, -.10, TOP)), l0=V((-.17, -.19, TOP)), l1=V((.36, -.19, TOP)), hn=q["hr"])
    return loop(30, build, CD_, amb=.34)
# ---------------- 5 심장이 다시 찬다 ----------------
CE_ = ((-.10, -3.2, .62), (-.10, 0, .47), 50)
def s_e():
    track(); keepall()
    def build(p, i): u = SLOW(i); d = DEEP * u; a = insides(d, .95 - .72 * u, .95 * u, 1); presser("rs", FROMY(0), d, .755); return {**a, "hz": HZ(CE_)}
    return loop(30, build, CE_, amb=.36)

# ---------------- 6 2분마다 교대 ----------------
CF_ = ((4.1, -.55, 2.2), (0, .02, .92), 32)
def s_f():
    track(); q0 = patient(); go = denter(q0); keepall(); T0 = 24
    def build(p, i):
        t = i / FPS; sw = i >= T0; k = i - T0 - 4; am = (1 - .55 * ease(t / 1.3)) if not sw else 1; u = press(i / CYC) * am if not sw else (press(k / CYC) if k >= 0 else 0); go(DEEP * u); out = SG(t, 1.6, .3); inn = SG(t, 1.52, .22)
        if not sw: a = presser("ra", FROMY(0), DEEP * u, .755, look=8 * ease(t))
        else: a = kneel("ra", FROMY(0, .755 + .22 * out), 22 - 12 * out, (0, .62), tuple(V((.60, .05, .62)).lerp(V((.26, .20, .50)), out)), tuple(V((.60, -.05, .60)).lerp(V((.26, -.20, .50)), out)), (12 + 5 * math.sin(t * 9), 0, 0))
        if k >= 0: b = presser("rb", TOY(0), DEEP * u, .755, RES2)
        else: b = kneel("rb", TOY(0, .755 + .24 * (1 - inn)), 10 + 12 * inn, (0, .63), tuple(V((.22, .19, .62)).lerp(V((.70, .03, .62)), inn)), tuple(V((.22, -.19, .62)).lerp(V((.70, -.03, .58)), inn)), (6, 0, 0), RES2)
        return dict(hz=HZ(CF_), ha=a["head"], hb=b["head"], ta=a["top"], tb=b["top"], ch=V((0, 0, TOP - DEEP * u)))
    return loop(60, build, CF_, amb=.34)

# ---------------- 7 자동심장충격기 → 바로 누르기 ----------------
def patch(nm, o, c, n, up, w, h, col, th=.012):
    """몸 겉에 붙은 판: 바깥에서 쏘아 닿은 자리를 따라 휜다"""
    c, n, up = V(c), V(n).normalized(), V(up); s = n.cross(up).normalized(); up = s.cross(n).normalized(); I = o.matrix_world.inverted(); vs, K_ = [], 8
    for a in range(K_ + 1):
        for b in range(K_ + 1):
            u, v = a / K_ * 2 - 1, b / K_ * 2 - 1; r = 1 - .10 * (abs(u) * abs(v)) ** 3; p = c + s * u * w * r + up * v * h * r + n * .5; ok, l_, _, _ = o.ray_cast(I @ p, (I.to_3x3() @ -n).normalized()); g = o.matrix_world @ l_ if ok else c + s * u * w + up * v * h; vs.append(g + n * th)
    N = len(vs); vs += [v - n * th * 1.6 for v in vs]; f = lambda a, b: a * (K_ + 1) + b; fs = [(f(a, b), f(a + 1, b), f(a + 1, b + 1), f(a, b + 1)) for a in range(K_) for b in range(K_)]; rim = [f(a, 0) for a in range(K_)] + [f(K_, b) for b in range(K_)] + [f(a, K_) for a in range(K_, 0, -1)] + [f(0, b) for b in range(K_, 0, -1)]; fs += [(rim[k], rim[(k + 1) % len(rim)], rim[(k + 1) % len(rim)] + N, rim[k] + N) for k in range(len(rim))]
    mesh(nm, vs, fs, col); return c + n * .02
CG_ = ((3.6, -.30, 3.05), (-.08, .02, .82), 29)
def s_g():
    track(); q0 = patient(bare=True); upd(); o = bpy.data.objects["pt_top"]; o0 = set(bpy.data.objects)
    pr = patch("padr", o, (-.118, -.088, .40), (0, -.35, 1), (1, 0, 0), .052, .062, "xwh"); pl = patch("padl", o, (.045, .165, .26), (0, 1, .62), (1, 0, 0), .058, .075, "xwh"); patch("padr2", o, (-.118, -.088, .40), (0, -.35, 1), (1, 0, 0), .030, .036, "gred", .017); patch("padl2", o, (.045, .165, .26), (0, 1, .62), (1, 0, 0), .028, .036, "gred", .017)
    upd(); q0["obj"] += [x for x in bpy.data.objects if x not in o0]; go = denter(q0); bxp = V((-1.12, .42, 0))
    for s in (1, -1): nets(f"sh{s}", lambda p, s=s: rbox(p, T3(-.02, s * .285, .035) @ E(s * 9, 0, 0), (.24, .085, .026), .022) - .010 * vn(p / .06), (-.34, min(s * .16, s * .42), -.01), (.30, max(s * .16, s * .42), .12), "gblue", .010)
    box("aed", (bxp.x, bxp.y, .10), (.40, .34, .20), "gyel", None, bevel=.03); box("aep", (bxp.x, bxp.y, .205), (.33, .27, .02), "gun", None, bevel=.01); box("aes", (bxp.x - .05, bxp.y, .222), (.16, .20, .012), "screen", None, bevel=0); cyl("aeb", (bxp.x + .105, bxp.y, .225), .042, .03, "xor", "Z", None, 18); box("ael", (bxp.x - .24, bxp.y, .24), (.03, .34, .28), "gyel", None, (0, R(-14), 0), .02)
    tube("wr", [bxp + V((.18, -.10, .10)), V((-1.06, -.10, .02)), V((-.80, -.42, .02)), V((-.45, -.40, .02)), V((-.28, -.26, .20)), pr + V((-.05, -.01, .02))], .010, "gun"); tube("wl", [bxp + V((.18, .10, .10)), V((-.62, .46, .02)), V((-.30, .44, .02)), V((-.06, .36, .06)), V((-.0, .28, .20)), pl + V((-.05, 0, .02))], .010, "gun"); keepall(); T1 = 30
    def build(p, i):
        t = i / FPS; off = SG(t, .15, .35); k = i - T1 - 5; back_ = SG(t, 2.02, .28); jolt = .030 * math.exp(-(t - 1.6) * 10) * (t >= 1.6); u = press(k / CYC) if k >= 0 else 0; go(DEEP * u - jolt)
        HP = lambda s: tuple(V((.60, s * .05, .66)).lerp(V((.20, s * .44, 1.12)), off * (1 - back_)))
        if k >= 0: a = presser("ra", FROMY(0), DEEP * u, .755)
        else: g_ = off * (1 - back_); a = kneel("ra", FROMY(0, .755 + .19 * g_), 20 - 26 * g_, (0, .63), HP(1), HP(-1), (6 - 6 * g_, 0, 0))
        w_ = off; b = kneel("rb", T3(-.12, -.96 - .02 * w_, 0) @ E(0, 0, 92), 6 - 10 * w_, (0, .62), tuple(V((.34, .22, .62)).lerp(V((.20, .44, 1.12)), w_ * (1 - .75 * back_))), tuple(V((.34, -.22, .62)).lerp(V((.20, -.44, 1.12)), w_ * (1 - .75 * back_))), (4, 0, 0), RES2)
        return dict(hz=HZ(CG_), ha=a["head"], hb=b["head"], ch=V((0, 0, TOP)), pr=pr, pl=pl, aed=bxp + V((0, 0, .3)), h1=a["hl"], h2=a["hr"], h3=b["hl"], h4=b["hr"])
    return loop(68, build, CG_, amb=.34)

# ---------------- 8 승강장 ----------------
CH_ = ((4.2, -1.25, 2.1), (0, .10, .90), 30)
def station():
    LD.ground(lambda x, y: np.zeros(np.shape(x)), (-30, 9), (-9, 4.7), (lambda x, y: np.where((np.abs(np.asarray(y) - 3.75) < .20), np.where(((np.asarray(x) * 5) % 1 < .5) & ((np.asarray(y) * 5) % 1 < .5), 3, 2), np.where((np.abs(np.asarray(x) % 1.2) < .025) | (np.abs(np.asarray(y) % 1.2) < .025), 1, 0)), ["ramp", "rampd", "gyel", "mustard"]), 900, 420, px_=1.1)
    box("we", (-26, -2, 3), (.4, 16, 8), "wall", None, bevel=0); box("wp", (-25.7, -2, 2.2), (.1, 4.4, 2.0), "winl", None, bevel=0); box("wl", (-10, -7.6, 3), (44, .4, 8), "xwh", None, bevel=0); box("wt", (-10, -7.35, 1.1), (44, .1, .5), "gblue", None, bevel=0); [box("ad", (x, -7.35, 2.6), (2.2, .1, 1.3), c, None, bevel=.02) for x, c in ((-6, "gyel"), (-11, "gmint"), (-16, "gred"), (-21, "gyel"))]; box("tr", (0, 4.6, 1.75), (60, 1.4, 3.1), "silv", None, bevel=0); box("trs", (0, 3.86, 1.02), (60, .06, .28), "gblue", None, bevel=0); [box("trw", (x, 3.85, 1.95), (1.35, .05, .95), "glass", None, bevel=.02) for x in np.arange(-26, 9, 2.0)]; box("up", (0, 3.6, 3.3), (60, 1.4, .5), "wallm", None, bevel=0); box("ups", (0, 2.86, 3.2), (60, .06, .16), "gyel", None, bevel=0)
    for x in np.arange(-26, 9, 2.0): box("sdf", (x + 1.0, 3.0, 1.55), (.16, .16, 3.1), "steel", None, bevel=.01); box("sdb", (x, 3.0, .30), (1.86, .08, .60), "xgr", None, bevel=.01); box("sdk", (x, 2.95, .62), (1.86, .06, .05), "steel", None, bevel=0); [box("sdg", (x + s * .62, 3.0, 1.9), (.05, .06, 2.5), "steel", None, bevel=0) for s in (-1, 1)]
    for x in (-4.6, -10.6, -16.6): box("pl", (x, 1.7, 2.2), (.62, .62, 4.4), "xwh", None, bevel=.03); box("plb", (x, 1.7, .5), (.66, .66, 1.0), "teal", None, bevel=.03)
    box("bn", (-3.0, 2.0, .46), (1.5, .42, .07), "wood"); [box("bl", (-3.0 + s * .55, 2.0, .22), (.08, .36, .44), "steel") for s in (-1, 1)]; [(rod("lgr", (x, 0, 4.8), (x, 3, 4.8), .06, "steel"), box("lg", (x, 0, 4.75), (2.0, .4, .12), "winl", None, bevel=0)) for x in (-4, -9, -14, -19, -24)]
    for o in list(bpy.data.objects):
        if o.name.split(".")[0] in ("tr", "trs", "trw", "up", "ups", "sdf", "sdb", "sdk", "sdg", "bn", "bl", "pl", "plb"): o.location.y += 1.5
def s_h():
    station(); q0 = patient(w=dict(top="xwh", bot="denim", boot="gun")); go = denter(q0); keepall(); EM = dict(top="xor", bot="gun", hat="cap", hatc="xor", cargo=False)
    def build(p, i):
        t = i / FPS; k = i - 17; stop = i >= 48; u = press(k / CYC) if 0 <= k and not stop else (press((i - 52) / CYC) if i >= 52 else 0); go(DEEP * u)
        if t < .80: f = t / .80; a = person("rs", walk(.1 + t * 2.9, st=.50, lift=.2, lean=12), RES, ("belt", "daypack"), M=T3(-4.2 * (1 - f), 1.05 - .25 * f, 0) @ E(0, 0, -4 - 60 * ease((f - .6) / .4)))
        elif k < 0: v = SG(t, .80, .30); a = kneel("rs", FROMY(0), 14, (0, .63 + .2 * (1 - v)), (.60, .05, .72), (.60, -.05, .70), (8, 0, 0), gear=("belt", "daypack"))
        elif not stop: a = presser("rs", FROMY(0), DEEP * u, .755)
        else: v = SG(t, 3.2, .3); a = kneel("rs", FROMY(0, .755 + .30 * v), 22 - 14 * v, (0, .62), tuple(V((.60, .05, .62)).lerp(V((.26, .20, .50)), v)), tuple(V((.60, -.05, .60)).lerp(V((.26, -.20, .50)), v)), (8, 0, 0))
        s_ = math.sin(t * 5); b = person("by", pose(hl=(.30, .22, 1.06 + .05 * s_), hr=(.10, -.36, 1.62), el=(-.3, 1, -.4), er=(-.2, -1, -.3), head=(10, 0, 0), chest=(5, 0, 0)), dict(top="gred", bot="gdark", hat="hair", cargo=False, boot="xwh"), (), M=T3(-1.05, 1.25, 0) @ E(0, 0, -38)); phone(b)
        e = clamp01((t - 1.9) / .95)
        if t > 1.85:
            if e < 1: c = person("em", walk(t * 2.2, st=.40, lift=.18, lean=10), EM, ("belt",), M=T3(3.4 - 3.4 * ease(e), -1.75 + .95 * e, 0) @ E(0, 0, 164 - 60 * ease((e - .6) / .4)))
            elif i < 52: v = SG(t, 2.85, .3); c = kneel("em", TOY(0, .80), 8 + 12 * v, (0, .64 + .15 * (1 - v)), (.30 + .36 * SG(t, 3.15, .25), .10, .66), (.30 + .36 * SG(t, 3.15, .25), -.10, .64), (6, 0, 0), EM)
            else: c = presser("em", TOY(0), DEEP * u, .755, EM)
            e2 = clamp01((t - 2.15) / 1.0); d = person("e2", walk(t * 2.0, st=.36 * (1 - e2) + .02, lift=.16 * (1 - e2) + .01, lean=8, hands=False), EM, ("belt",), M=T3(3.6 - 4.5 * ease(e2), -2.2 + .75 * ease(e2), 0) @ E(0, 0, 171 - 110 * ease((e2 - .75) / .25))); hb = d["hr"]; box("eb", (hb.x, hb.y + .02, hb.z - .17), (.36, .20, .26), "gred", None, bevel=.03); box("ebs", (hb.x, hb.y - .09, hb.z - .17), (.34, .02, .05), "xwh", None, bevel=0)
        return dict(hz=HZ(CH_), rs=a["top"], ch=V((0, 0, TOP)), by=b["top"])
    return loop(60, build, CH_, amb=.38)
SHOTS = dict(a=s_a, xa=s_xa, b=s_b, c=s_c, xc=s_xc, d=s_d, e=s_e, f=s_f, g=s_g, h=s_h)
if __name__ == "__main__": main(SHOTS)
