"""MD90 전차포탄 3종 비교 3D(모두 개략, 실제 치수·성능 아님): 날개안정분리철갑탄(가는 막대+받침 3조각) / 성형작약탄(구리 고깔+폭약) / 점착유탄(무른 머리+폭약).
샷: rack(작업대 위 3발) cutr(3발 반으로 자른 모습) sab(받침이 벗겨지는 비행 36) ap(막대가 철판에 40) heat(고깔→금속 줄기 48) hesh(납작→충격→안쪽 조각 54) trio(철판 3장 결과) use(표적 3가지) k2f(K2 발사 24)
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_rounds.py 샷,샷 out/MD90/px3 [장번호,…]"""
import assets_px_tank3 as TK3
from assets_px_tank3 import *
from px_rnd_mat import RM
S.M.update({k: c for k, (c, _) in RM.items()})
import assets_px_balloon as BL
sm = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(max(0., min(1., (x - a) / (b - a))))
lerp = lambda a, b, u: a + (b - a) * u
def half(name, P, c, par=None, cut="cutm", n=28, a0=0.0):
    """단면 다각형 P[(x, r)]를 X축으로 반만 돌린 덩어리(+y 쪽만 남김) + 잘린 면(위·아래)에 단면색. a0>0이면 잘린 면이 카메라 쪽으로 벌어지지 않고 덜 잘림"""
    k = len(P); v = []; f = []
    for j in range(n + 1): a = math.pi * j / n; v += [(x, r * math.sin(a), r * math.cos(a)) for x, r in P]
    for j in range(n): f += [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for i in range(k)]
    o = link(name, v, f, c, par=par, smooth=False); o.data.materials.append(m(cut)); me = o.data
    for s in (0, n): pass
    q = link(name + "c", [(x, -.004, s * (r if r > .002 else -.006)) for s in (1, -1) for x, r in P], [tuple(range(k)), tuple(range(k, 2 * k))[::-1]], cut, par=par); return o, q
def apfs(par, sabot=True, L_=2.9, z=0.0, cut=False):
    """가는 막대 + 꼬리날개 + (받침 3조각 → 반환)"""
    lathe("rod", [(-L_ / 2, .062), (L_ / 2 - .34, .062), (L_ / 2 - .30, .056), (L_ / 2, .004)], "tung", par, 16); [cyl("grv", (-.62 + i * .11, 0, 0), .070, .035, "rub", "X", par, 14) for i in range(12)]; cyl("tr", (-L_ / 2 - .03, 0, 0), .05, .08, "hot", "X", par, 12)
    for q in range(6): a = q * math.pi / 3 + .3; e = empty("fe", (-L_ / 2 + .02, 0, 0)); e.parent = par; e.rotation_euler[0] = a; prof("fin", [(-.02, .05), (.02, .24), (.16, .24), (.48, .06)], 0, .022, "steel", e)
    pt = []
    if sabot:
        P = [(-.62, .07), (-.58, .13), (-.20, .20), (-.02, .40), (.10, .40), (.14, .24), (.46, .16), (.66, .34), (.76, .34), (.74, .13), (.72, .07)]
        for q in range(3): e = empty("sb", (0, 0, 0)); e.parent = par; lathe("sbs", P, "alum", e, 24, a0=q * 120 + 2, a1=q * 120 + 118); lathe("sbo", [(-.005, .405), (.085, .405)], "nyl", e, 24, a0=q * 120 + 2, a1=q * 120 + 118); pt.append(e); [link("sbf", [(x, r * math.cos(R(b)), r * math.sin(R(b))) for x, r in P], [tuple(range(len(P)))], "alum", par=e) for b in (q * 120 + 2, q * 120 + 118)]
    return pt
def case(par, x0, c="brass", r=.40, L_=1.7):
    lathe("cas", [(x0, r * 1.06), (x0 + .06, r * 1.06), (x0 + .07, r * .98), (x0 + .12, r * .98), (x0 + .13, r), (x0 + L_, r * .97)], c, par, 30); cyl("prm", (x0 - .005, 0, 0), .09, .02, "steel", "X", par, 14); [cyl("bd", (x0 + q, 0, 0), r * 1.012, .05, "rub", "X", par, 30) for q in (.45, L_ - .2)]
def heatr(par):
    """성형작약탄 겉모습: 앞으로 긴 심지 달린 원통 + 꼬리날개"""
    lathe("bdy", [(-.62, .20), (-.45, .34), (-.40, .36), (.45, .36), (.52, .33), (.60, .16), (1.12, .13), (1.14, .09), (1.24, .07)], "olv", par, 28); [cyl("bn", (q, 0, 0), .367, .05, "xor", "X", par, 28) for q in (-.24, .30)]; cyl("bn2", (.02, 0, 0), .366, .09, "cream", "X", par, 28)
def heshr(par): lathe("bdy", [(-.62, .30), (-.56, .36), (.30, .36), (.55, .345), (.76, .29), (.90, .20), (.97, .08), (.98, .01)], "olv", par, 28); cyl("bn", (-.42, 0, 0), .372, .10, "brass", "X", par, 28); cyl("bn2", (.16, 0, 0), .366, .07, "cream", "X", par, 28); cyl("bn3", (.05, 0, 0), .366, .05, "boxr", "X", par, 28)

# ---------------- 포탄 3발 ----------------
def cradle(x, y, z, r): box("cr", (x, y, z - r - .05), (.10, r * 2.0, .12), "wood", None, bevel=.01); [prof("crs", [(x - .05, z - r - .06), (x + .05, z - r - .06), (x + .05, z - r * .45), (x - .05, z - r * .45)], y + s * r * .93, .10, "wood") for s in (-1, 1)]
def s_rack(cut=False):
    def f():
        workshop(); box("tp", (0, .3, .60), (5.6, 2.9, .14), "wood", None, bevel=.02); [box("lg", (x, y, .27), (.16, .16, .54), "steel") for x in (-2.5, 2.5) for y in (-.95, 1.55)]; [box("tpg", (0, -1.0 + i * .36, .674), (5.5, .012, .004), "dirt2", None, bevel=0) for i in range(8)]
        a = {}; rows = ((1.22, 3.00), (.30, 2.08), (-.62, 1.16))                                       # 앞에서 뒤로 갈수록 높은 선반 3단
        for i, (y, z) in enumerate(rows[:2]): box("sh", (0, y + .02, z - .52), (5.3, .86, .10), "leo", None, bevel=.01); [box("shl", (x, y + .02, (z - .57 + .67) / 2), (.10, .8, z - .57 - .67), "steel", None, bevel=0) for x in (-2.45, 2.45)]
        for n, (y, z), fn in zip("abc", rows, (None, heatr, heshr)):
            e = empty("rd" + n, (.60, y, z)); case(e, -2.75, "brass", .40, 2.0)
            if n == "a": g = empty("ap", (.15, 0, 0)); g.parent = e; apfs(g)
            else: fn(e)
            [cradle(x, y, z, .40) for x in (-1.75, -.55)]; a[n] = V((1.0, y - .35, z)); a[n + "t"] = V((1.75, y, z)); a[n + "l"] = V((-1.4, y - .4, z))
        drums(3.0, 3.6, 3, 3); crate(-1.9, -2.6, 0, 1.3, .8, .62, "wood", R(16)); crate(1.9, -2.9, 0, .9, .7, .5, "olv", R(-12)); return shot(((1.15, -8.9, 3.25), (.10, .2, 2.02), 31), a, sun=(.75, -1.0, .75), amb=.24)
    return f

# ---------------- 야외 시험장(노을) ----------------
def rangebg(cx=0.0, y0=-7.4, z=0.0):
    BL.meadow((-26, 26), (-14, 220), tufts=700, keep=lambda x, y: abs(x) < 3.4 and abs(y) < 2.4, near=(y0, cx, 8.0, 1.25)); BL.forest(34, 60)
def s_sab():
    """막대가 날고 받침 3조각이 벗겨진다. 배경은 2D에서 빠르게 흐른다"""
    e = empty("rd", (0, 0, 0)); pt = apfs(e); e.rotation_euler = (0, 0, 0)
    def an(i):
        a = i / 12; u = max(0, a - .35); e.rotation_euler = (a * .5 + .5, R(-3) + .01 * math.sin(a * 9), R(-14)); e.location = (.10 * math.sin(a * 3), 0, .02 * math.sin(a * 8))
        for q, p in enumerate(pt): b = R(q * 120 + 60); o = 1.05 * u ** 1.5; p.location = (-1.25 * u ** 1.8, o * math.cos(b), o * math.sin(b)); w = min(1.1, .95 * u); p.rotation_euler = (0, 0, 0); p.rotation_mode = "AXIS_ANGLE"; p.rotation_axis_angle = (w, 0, -math.sin(b) * 1.0, math.cos(b) * 1.0)
        bpy.context.view_layer.update(); return dict(a=dict(tip=e.matrix_world @ V((1.45, 0, 0)), rod=e.matrix_world @ V((-.75, 0, 0)), sb=pt[0].matrix_world @ V((.1, .15, .3)), tl=e.matrix_world @ V((-1.5, 0, 0)), sb2=pt[1].matrix_world @ V((.1, -.2, .2))))
    return dict(cam=((.9, -6.6, 1.2), (0, 0, .10), 37), a=dict(hz=V((900, 9000, -40))), n=36, anim=an, sun=(.9, -.55, .75))
TH, RP = .62, 1.97                                                                         # 단면 철판 두께·반지름(화면 밖까지)
def lab():
    """단면 장면의 받침: 바닥·철 받침대·뒤쪽 흙둑"""
    rangebg(0.4, -7.0); box("bs", (.30, 1.6, -.06), (2.6, 3.4, .16), "steel", None, bevel=.02); [prof("gs", [(.72, 0), (1.55, 0), (1.45, .14), (.72, .80)], y, .10, "arm") for y in (.55, 2.4)]; rod("gsr", (.72, .4, 3.6), (1.9, 2.6, .05), .06, "arm"); bolts([(1.9, .05, .06), (-.6, .05, .06), (1.5, .05, .06)], None, .09, "brass")
CZ = 1.95
def plate(P, st, scab=None):
    """축(z=CZ) 둘레로 구멍이 뚫린 두꺼운 철판. P=단면 다각형(x, r)"""
    e = empty("pe", (0, 0, CZ)); half("pl", P, "arm", e, "acut", n=40); return e
def noisy(r, k, s=0): return .5 + .5 * math.sin(r * 37 + k * 5.1 + s) * math.cos(r * 71 + k * 2.3)
CAM_ = ((-2.05, -8.2, 2.95), (-.42, .1, CZ - .12), 33)
def cutshot(n, an, **k): return dict(cam=CAM_, a=dict(hz=HZ(CAM_)), n=n, anim=an, sun=(.75, -1.0, .62), amb=.22, **k)
def swap(st, fn):
    clear(st[0]); o0 = set(bpy.data.objects); r = fn(); st[0] = [o for o in bpy.data.objects if o not in o0]; bpy.context.view_layer.update(); return r
def bits(n, x, spread, d, seed, c=("steel", "arm", "burnt"), size=(.03, .09), cone_=.5):
    """안쪽으로 튀는 조각: d=날아간 거리"""
    rn = random.Random(seed)
    for i in range(n): a, b, q = rn.uniform(0, math.pi), rn.random() ** .6 * cone_, rn.uniform(.35, 1.0) * d; r0 = rn.random() * spread; TK3_shard((x + q * math.cos(b), (r0 + q * math.sin(b)) * math.sin(a) + .02, CZ + (r0 + q * math.sin(b)) * math.cos(a) - .10 * q * q), rn.uniform(*size), seed * 50 + i, rn.choice(c))
def TK3_shard(p, r, seed, c):
    rn = random.Random(seed); vs = [V((rn.uniform(-1, 1), rn.uniform(-1, 1), rn.uniform(-1, 1))).normalized() * r * rn.uniform(.7, 1.5) for _ in range(4)]; link("shd", [tuple(v) for v in vs], [(0, 1, 2), (0, 2, 3), (0, 3, 1), (1, 3, 2)], c, p)
def s_ap():
    lab(); st = [[]]
    def an(i):
        a = i / 12
        def f():
            d = -3.4 + a * 6.0 if a < .45 else -.70 + 1.75 * min(1, (a - .45) / 1.75) ** .85; d = min(d, 1.6); x = d; L_ = 2.9 - .9 * sm(.45, 2.2, a); r = .115; de = max(0, min(TH, x)); w = .04 * sm(0, .2, x)
            if x <= 0: P = [(0, .001), (0, RP), (TH, RP), (TH, .001)]
            elif x < TH - .06: P = [(-.11 * sm(0, .3, x), r + .10), (0, r + .30), (0, RP), (TH, RP), (TH + .10 * sm(.2, .55, x), .16), (TH + .12 * sm(.2, .55, x), .001), (de, .001), (de - .10, r), (.02, r)]
            else: u = sm(TH - .06, TH + .5, x); P = [(-.11, r + .10), (0, r + .30), (0, RP), (TH, RP), (TH, r + .28), (TH + .12 + .16 * u, r + .12 + .10 * u), (TH + .05, r + .02), (.02, r)]
            plate(P, st); e = empty("rd", (x - L_ / 2, 0, CZ)); q = empty("rq", (0, 0, 0)); q.parent = e; lathe("rod", [(-L_ / 2, .075), (L_ / 2 - .30, .075), (L_ / 2 - .05 if x > 0 else L_ / 2, .07 if x > 0 else .004)], "tung", e, 18)
            if x > 0: ball("mush", (L_ / 2 - .05, 0, 0), .10, "hot" if a < 1.6 else "tung", e, (.7, 1, 1), seg=12)
            for j in range(6): g = empty("fe", (-L_ / 2 + .02, 0, 0)); g.parent = e; g.rotation_euler[0] = j * math.pi / 3 + .3; prof("fin", [(-.02, .05), (.02, .27), (.17, .27), (.52, .06)], 0, .025, "steel", g)
            if x > TH - .02: bits(26, TH + .1, .14, (x - TH) * 1.7 + .1, 3, cone_=.55)
            return dict(a=dict(tip=V((x, 0, CZ)), hit=V((0, 0, CZ)), rod=V((x - 1.2, -.07, CZ)), out=V((TH + .25, 0, CZ)), top=V((.3, 0, CZ + 1.3))))
        return swap(st, f)
    return cutshot(40, an)
def s_heat():
    lab(); st = [[]]; X0 = -1.05                                                               # 고깔 입구 자리(철판 앞에 띄움)
    def an(i):
        a = i / 12; u = sm(.55, 1.5, a); j = max(0, a - .85)
        def f():
            e = empty("rd", (X0, 0, CZ)); w = max(0, (a - .62)) ; gone = sm(1.0, 1.55, a); rr = .66
            if gone < 1:
                b = 1 + .10 * sm(.75, 1.2, a); half("bdy", [(-1.30, .001), (-1.30, .30), (-.98, rr), (.06, rr), (.10, rr - .03), (.62, .22), (.62, .15), (.10, rr - .10), (.0, rr - .08), (-.94, rr - .08), (-1.20, .26), (-1.20, .001)] if 0 else [(-1.30, .001), (-1.30, .30 * b), (-.98, rr * b), (.04, rr), (.04, rr - .08), (-.94, (rr - .08) * b), (-1.20, .26 * b), (-1.20, .001)], "olv", e)
                ap = -.86; xw = -1.2 + 1.4 * sm(.60, 1.35, a)                                      # 터지는 앞쪽 면(폭약이 뒤에서부터 사라짐)
                ex = [(x, r) for x, r in ((-1.19, .001), (-1.19, .25), (-.93, rr - .09), (.0, rr - .09), (.0, rr - .16), (ap - .05, .001))]
                if a < .62: half("exp", ex, "expl2", e, cut="expl2")
                else: xs = [max(xw, x) for x, _ in ex]; xw < -.02 and half("exp", [(max(x, xw), r) for x, r in ((-1.19, .001), (-1.0, rr - .16), (-.93, rr - .09), (.0, rr - .09), (.0, rr - .16), (ap - .05, .001))], "expl2", e, cut="expl2")
                cyl("fz", (-1.30, 0, 0), .14, .16, "steel", "X", e, 16)
            # 고깔: 꼭짓점부터 뒤집히며 앞으로 줄기가 된다
            k = sm(.66, 1.35, a); tip = lerp(-.86, .0, 0); n = 9; O_, I_ = [], []
            for q in range(n + 1): s = q / n; x = lerp(-.86, 0, s); r = lerp(.0, rr - .16, s); c = sm(s * .75, s * .75 + .32, k); r2 = lerp(r, .035 + .05 * s, c); x2 = x + .12 * c; O_.append((x2, max(.001, r2))); I_.append((x2 + .06 * (1 - c) + .02, max(.001, r2 - .045 * (1 - .4 * c))))
            if k < 1: half("lin", O_ + I_[::-1], "copr", e, cut="copr")
            jt = -.80 + 6.0 * max(0, a - .88) ** 1.25 if a > .88 else None; hole = 0
            if jt is not None:
                x1 = X0 + jt; slow = 1.05 + (a - 1.18) * .52 if a > 1.18 else 9; x1 = min(x1, max(0.0, -1.05 + slow) if a > 1.18 else 9.); x1 = min(x1, 1.75); tail = X0 - .35 + 1.0 * max(0, a - 2.4) * .55; hole = x1
                N = 26; P = [(tail, .001)]
                for q in range(N + 1): s = q / N; x = lerp(tail, x1, s); r = (.105 * (1 - s) + .042) * (1 + .20 * math.sin(s * 30 - a * 16)) * (1 if s < .97 else .6); P.append((x, r))
                P.append((x1 + .05, .001)); lathe("jet", P, "copr", empty("je", (0, 0, CZ)), 16); lathe("jeth", [(x1 - .30, .055), (x1 - .02, .062), (x1 + .07, .002)], "hot", empty("jh", (0, 0, CZ)), 14)
                ball("slug", (tail + .06, 0, CZ), .13, "copr", None, (1.6, 1, 1), seg=14)
            x = hole
            if x <= 0: P = [(0, .001), (0, RP), (TH, RP), (TH, .001)]
            elif x < TH: P = [(-.08, .22), (0, .36), (0, RP), (TH, RP), (TH, .001), (x, .001), (x - .06, .075), (.10, .10), (0, .16)]
            else: P = [(-.08, .22), (0, .36), (0, RP), (TH, RP), (TH, .22), (TH + .09, .15), (TH, .085), (.10, .10), (0, .16)]
            plate(P, st); x > TH and bits(16, TH + .1, .06, (x - TH) * 1.3 + .1, 4, ("steel", "copr", "hot"), (.02, .055), .38)
            return dict(a=dict(cone=V((X0 - .40, 0, CZ + .28)), exp=V((X0 - .8, 0, CZ + .45)), jet=V((min(hole, 1.2) - .25, 0, CZ + .05)), hit=V((0, 0, CZ)), out=V((TH + .2, 0, CZ)), c=V((X0 - .5, 0, CZ)), tip=V((x, 0, CZ)), bk=V((X0 - 1.2 + 1.4 * sm(.60, 1.35, a), 0, CZ))))
        return swap(st, f)
    return cutshot(48, an)
def s_hesh():
    lab(); st = [[]]; SH = [(-1.75, .60), (-1.62, .68), (-.45, .68), (-.20, .62), (.0, .46), (.10, .22), (.13, .001)]
    def an(i):
        a = i / 12
        def f():
            x = -2.2 + a * 5.2 if a < .42 else 0; sq = sm(.40, 1.20, a); bo = max(0, a - 1.50); q = {}
            if bo == 0:
                n = 14; P = []; B0 = SH
                for px_, r in B0: P.append((px_ + min(x, -.13), r))
                if sq > 0:                                                                       # 머리부터 납작하게 눌려 퍼진다
                    ln = 1.88 * (1 - .84 * sq); R_ = .68 + .62 * sq ** .8; P = [(-ln, .52 + .5 * sq * .4), (-ln - .02, .60 + .12 * sq), (-ln * .55, .70 + (R_ - .74) * .72), (-.16, R_ * .97), (-.05, R_), (-.005, R_ * .98), (-.005, .001)]
                    P = [(P[0][0], .001)] + P; sh_ = [(-ln - .06, .001), (-ln - .06, .40 + .06 * sq), (-ln + .02, .46), (-ln + .02, .001)]
                else: P = [(P[0][0], .001)] + P
                e = empty("he", (0, 0, CZ)); half("hx", P if sq > .12 else [(p[0] - (.05 if j > 2 else 0), max(.001, p[1] - .055)) for j, p in enumerate(P)], "expl2", e, cut="expl2"); xb = P[0][0]
                if sq <= .12: half("hsk", [(p[0], p[1] + .022) for p in P[1:-1]] + [(p[0] - (.05 if j > 1 else 0), max(.002, p[1] - .053)) for j, p in enumerate(P[1:-1])][::-1], "olv", e, cut="olv")
                else: [TK3_shard((-.15 - .3 * sq * abs(math.sin(j * 7)), (1.0 + .5 * sq) * math.sin(j * .42 + .05), CZ + (1.0 + .55 * sq) * math.cos(j * .42 + .05)), .06, 900 + j, "olv") for j in range(8)]
                cyl("fz", (xb - .07, 0, CZ), .24, .16, "steel", "X", None, 20); cyl("fz2", (xb - .17, 0, CZ), .10, .06, "brass", "X", None, 14); q["fz"] = V((xb - .1, 0, CZ))
            cr = sm(1.95, 2.25, a); fl = max(0, a - 2.2); d = .035 * cr + (1.05 * fl ** .85 if fl else 0); SR = .82; dp = .17; dent = .055 * sm(1.5, 1.6, a)
            rs = np.linspace(SR, .001, 9); edge = [(TH - dp * (1 - .55 * (r / SR) ** 4) + .022 * math.sin(r * 41), float(r)) for r in rs]
            if a < 1.95: P = [(dent, .001), (dent, .9), (0, 1.15), (0, RP), (TH, RP), (TH, .001)]
            else: P = [(dent, .001), (dent, .9), (0, 1.15), (0, RP), (TH, RP), (TH, SR + .04)] + edge
            plate(P, st)
            if a >= 1.95:                                                                      # 떨어져 나가는 안쪽 조각
                e = empty("sc", (d, 0, CZ - .12 * fl * fl)); e.rotation_euler = (0, .10 * fl + .0, 0); half("scb", edge + [(TH + .10 * cr, .001), (TH + .07 * cr, SR * .5), (TH, SR)], "arm", e, "acut"); fl and bits(30, TH + .05, .75, fl * 1.5, 6, ("steel", "arm", "sec"), (.03, .10), .6)
            return dict(a=dict(q, hit=V((0, 0, CZ)), ex=V((-.12, 0, CZ + .9)), sc=V((TH + d + .05, 0, CZ + .45)), inn=V((TH, 0, CZ + .8)), c=V((.3, 0, CZ)), tl=V((-1.4 + min(0, x), 0, CZ))))
        return swap(st, f)
    return cutshot(48, an)

# ---------------- 결과 비교: 철판 3장 ----------------
def s_trio():
    rangebg(0, -9.2); a = {}
    for j, n in enumerate("abc"):
        z = 4.72 - j * 1.72; e = empty("tp", (0, 0, z)); R_ = .72
        if n == "a": P = [(-.11, .18), (0, .32), (0, R_), (TH, R_), (TH, .34), (TH + .16, .22), (TH + .04, .11), (.02, .10)]
        elif n == "b": P = [(-.08, .19), (0, .30), (0, R_), (TH, R_), (TH, .20), (TH + .08, .13), (TH, .06), (.12, .07), (0, .14)]
        else: rs = np.linspace(.56, .001, 9); P = [(.05, .001), (.05, .5), (0, .62), (0, R_), (TH, R_), (TH, .60)] + [(TH - .19 * (1 - .55 * (r / .56) ** 4) + .02 * math.sin(r * 41), float(r)) for r in rs]
        half("p" + n, P, "arm", e, "acut", n=36)
        if n == "a": g = empty("r", (-1.05, 0, z)); lathe("rod", [(-1.05, .055), (1.9, .055), (2.12, .004)], "tung", g, 16); [prof("fin", [(-1.05, .05), (-1.0, .22), (-.85, .22), (-.55, .06)], 0, .02, "steel", (lambda h: (setattr(h, "parent", g), h.rotation_euler.__setitem__(0, k * math.pi / 3 + .3), h)[2])(empty("h", (0, 0, 0)))) for k in range(6)]
        if n == "b": lathe("jet", [(-1.35, .001), (-1.3, .10), (-.6, .06), (.4, .045), (1.2, .035), (1.35, .001)], "copr", empty("j", (0, 0, z)), 14); ball("slg", (-1.35, 0, z), .13, "copr", None, (1.7, 1, 1), seg=12)
        if n == "c": g = empty("s", (.62, 0, z - .03)); g.rotation_euler = (0, .12, 0); half("scb", [(TH - .19 * (1 - .55 * (r / .56) ** 4) + .02 * math.sin(r * 41), float(r)) for r in np.linspace(.56, .001, 9)] + [(TH + .09, .001), (TH + .05, .3), (TH, .56)], "arm", g, "acut"); rn = random.Random(5); [TK3_shard((1.2 + rn.uniform(0, .9), rn.uniform(-.1, .4), z + rn.uniform(-.55, .5)), rn.uniform(.03, .08), 70 + q, rn.choice(("steel", "arm", "sec"))) for q in range(18)]
        box("sh", (.25, .75, z - .80), (3.9, 1.8, .10), "wood", None, bevel=.01); a[n] = V((.3, 0, z + .5)); a[n + "l"] = V((-1.3, 0, z)); a[n + "r"] = V((1.3, 0, z))
    for x in (-1.6, 2.1): box("pst", (x, 1.55, 2.9), (.14, .14, 5.8), "steel"); box("pst2", (x, .05, .22), (.14, .14, .44), "steel")
    return shot(((-1.6, -11.4, 4.0), (.22, 0, 3.0), 38), a, sun=(.75, -1.0, .62), amb=.22)
def s_use():
    """표적 3가지: 두꺼운 철판 / 가벼운 차량 틀 / 콘크리트 벽(시험장 모형, 개략)"""
    rangebg(0, -8.6); a = {}
    t = empty("tg", (1.75, 9.0, 0)); t.rotation_euler = (R(-8), 0, R(-6)); box("ap", (0, 0, 1.9), (3.2, .8, 3.8), "arm", t, bevel=.06); [bolts([(x, -.42, z) for x in (-1.35, 1.35) for z in (.6, 1.9, 3.2)], t, .16)]; [torus("rg", (0, -.42, 2.0), q, .045, "cream" if q > .3 else "xor", t, (R(90), 0, 0)) for q in (.25, .62, 1.0)]; box("ed", (0, 0, 3.84), (3.25, .84, .06), "steel", t, bevel=0)
    k = empty("cw", (0, 0, 0)); k.location = (-1.95, 5.2, 0); k.rotation_euler[2] = R(-38); k.scale = (1.15,) * 3                       # 가벼운 표적 차(나무·천 틀)
    box("bd", (0, 0, .85), (3.0, 1.4, .55), "bag", k, bevel=.06); box("cb", (.35, 0, 1.42), (1.2, 1.3, .62), "bag", k, bevel=.08); box("wn", (.98, 0, 1.46), (.03, 1.1, .36), "rub", k, bevel=0); [box("wn2", (.35, s * .66, 1.46), (.8, .03, .34), "rub", k, bevel=0) for s in (-1, 1)]; [cyl("wh", (x, s * .74, .42), .42, .24, "rub", "Y", k, 20) for x in (-.95, .95) for s in (-1, 1)]; [cyl("wc", (x, s * .87, .42), .18, .03, "steel", "Y", k, 12) for x in (-.95, .95) for s in (-1, 1)]; [box("gr", (1.52, -.4 + i * .2, .9), (.03, .08, .3), "rub", k, bevel=0) for i in range(5)]
    e = empty("bw", (0, 0, 0)); e.location = (.55, .3, 0); e.rotation_euler[2] = R(12); box("w", (0, 0, .85), (2.9, .9, 1.7), "conc", e, bevel=.05); box("wt", (0, 0, 1.78), (3.2, 1.3, .24), "conc", e, bevel=.04); box("sl", (.2, -.44, 1.25), (1.5, .10, .30), "rub", e, bevel=0); [box("ln", (0, -.456, .35 + i * .42), (2.88, .012, .025), "seam", e, bevel=0) for i in range(3)]; [box("lv", (-1.0 + i * .72, -.456, .6), (.025, .012, 1.1), "seam", e, bevel=0) for i in range(4)]
    rn = random.Random(2); [BL.nets if 0 else TK3_shard((.6 + rn.uniform(-1.6, 1.6), -.7 + rn.uniform(-.5, .2), .06), rn.uniform(.05, .13), 300 + q, "conc") for q in range(12)]
    return shot(((-.6, -11.6, 5.6), (.05, 2.2, 1.35), 31), dict(a=V((1.75, 8.6, 2.0)), b=V((-1.95, 4.6, 1.3)), c=V((.6, -.2, .9))), sun=BL.SUNF)
def s_k2f():
    old = set(bpy.data.objects); BL.meadow((-26, 26), (-14, 220), h=lambda x, y: 0 * x + 0 * y, tufts=420, keep=lambda x, y: abs(x) < 5.0 and 6.5 < y < 16 or y < 4.5, near=(1.2, 0, 2.6, 1.0)); BL.forest(34, 60)      # 땅은 카메라 쪽을 보게 돌려 앞쪽 결을 촘촘하게
    g = empty("gnd", (10.6, -8.6, 0)); g.rotation_euler[2] = R(41.5); [setattr(o, "parent", g) for o in list(bpy.data.objects) if o not in old and o is not g and o.parent is None]; k = tank("k2"); k["gun"].rotation_euler[1] = -R(6); g0 = k["gun"].location.copy()
    def an(i): a = i / 12 - .25; q = 0 if a < 0 else (a / .07 if a < .07 else math.exp(-(a - .07) * 3.2)); k["gun"].location = g0 + V((-.42 * q, 0, 0)); k["body"].rotation_euler[1] = -R(2.4) * q * math.cos(max(0, a) * 7); k["body"].location.x = -.10 * q; bpy.context.view_layer.update(); return dict(a=dict(muz=W0(k["muz"]), tur=W0(k["tur"]) + V((0, 0, .6)), gun=k["gun"].matrix_world @ V((3.2, 0, 0))))
    return shot(((10.6, -8.6, 1.35), (3.0, 0, 2.05), 24), {}, n=24, anim=an, sun=BL.SUNF)
SHOTS = dict(rack=s_rack(), sab=s_sab, ap=s_ap, heat=s_heat, hesh=s_hesh, trio=s_trio, use=s_use, k2f=s_k2f)
if __name__ == "__main__": main(SHOTS)
