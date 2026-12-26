"""MD154 SR-71 정찰기 3D(공개 제원 길이 32.7m·폭 16.9m·사진 기준 개략, 부대 표지·번호 없음). 앞 = +X, 단위 m, 땅 z = GZ.
겉모습 핵심: 코끝부터 이어진 납작한 옆날(차인), 앞뒤 두 자리 덮개, 엔진 앞 뾰족한 원뿔, 안쪽으로 기운 수직꼬리 2개, 노즐보다 뒤로 나온 꼬리 끝.
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_sr71.py 샷,샷 out/MD154/px3 [장번호]"""
from assets_px_gen import *
from assets_px_kslv import dots
from px_sr_mat import NM as SRM
import px_stand_mat as GMS
S.M.update({k: c for k, (c, _) in {**GMS.NM, **SRM}.items()})
GZ = -2.45
def seg(t, a, b): return max(0.0, min(1.0, (t - a) / (b - a)))
def back(u, s=1.7): u = max(0, min(1, u)) - 1; return u * u * ((s + 1) * u + s) + 1

# ---------------- 비행기 ----------------
ENY = 4.45
def bird(c="srb", c2="srp", ds="srs", gearon=True, flame=False, pitot=True):
    """→ dict(부품 이름: J). root가 전체를 움직인다"""
    root = empty("sr", (0, 0, 0)); G_ = {}
    def part(n, fn):
        b = set(bpy.data.objects); e = empty(n, (0, 0, 0)); fn(e)
        e.parent = root; G_[n] = e
    e2 = lambda P, p: [(*q, p) for q in P]
    def fore(e):
        sec("fu", e2([(15.7, .10, .10, .0), (14.4, .32, .32, .03), (12.6, .58, .60, .08), (10.4, .76, .82, .14), (7.0, .84, .88, .15), (4.0, .86, .88, .14)], 2), c, e, 30)
        sec("ch", e2([(16.2, .04, .03, 0), (15.6, .30, .11, 0), (14.4, .72, .20, 0), (12.6, 1.12, .30, 0), (10.0, 1.42, .38, 0), (7.0, 1.56, .42, 0), (4.0, 1.70, .46, 0)], 1.25), c, e, 32)
        if pitot: rod("pt", (16.1, 0, 0), (17.5, 0, .02), .045, "tib", e, .02, 8)
        for x, h in ((11.35, .84), (9.45, .96)):
            ball("can", (x, 0, h - .14), 1.0, "glass", e, (.92, .46, .46), seg=26); [torus("cf", (x + q, 0, h - .16), r_, .05, ds, e, (0, R(90), 0), (1.05, 1, 1)) for q, r_ in ((.62, .36), (-.05, .47), (-.72, .32))]; ball("hl", (x, 0, h + .02), .20, "xor", e, seg=12)
        sec("sp", e2([(8.7, .34, .24, .92), (6.5, .30, .20, .93), (4.0, .28, .18, .92)], 2), c, e, 16)
        for s in (-1, 1):
            rod("cl", (14.6, s * .40, .14), (4.0, s * 1.02, .32), .022, ds, e, verts=4); rod("cm", (14.4, s * .36, -.14), (4.0, s * 1.0, -.32), .022, ds, e, verts=4)
            for x, w in ((13.4, .84), (11.6, 1.18), (9.8, 1.36), (8.0, 1.46), (6.2, 1.54), (4.6, 1.60)): rod("cx", (x, s * .62, .32), (x, s * w, .03), .02, ds, e, verts=4); rod("cy", (x, s * .55, -.46), (x, s * w, -.03), .02, ds, e, verts=4)
            [box("wp", (x, s * (.98 - .0 * k), -.235), (1.2, .52, .03), c2, e, (R(s * 21), 0, 0), 0) for k, x in enumerate((10.7, 8.9, 7.1, 5.3))]
        for x, r_ in ((13.6, .50), (12.1, .665), (6.4, .875), (4.8, .885)): torus("rg", (x, 0, .08 if x > 11 else .15), 1.0, .013, ds, e, (0, R(90), 0), (r_ * 1.02, r_ * .985, 1))
    def mid(e):
        sec("fu", e2([(4.0, .86, .88, .14), (0, .88, .88, .14), (-5, .84, .80, .13), (-9, .72, .64, .12), (-12.2, .46, .40, .12), (-15.9, .07, .07, .12)], 2), c, e, 30)
        sec("ch", e2([(4.0, 1.70, .46, 0), (1.0, 2.10, .48, 0), (-2.0, 2.5, .48, 0), (-7.0, 2.5, .42, 0), (-10.6, 1.9, .24, .02), (-11.6, 1.2, .16, .05)], 1.25), c, e, 32)
        for x in (2.4, .6, -1.2, -3.0, -4.8, -6.6): torus("rg", (x, 0, .14), 1.0, .013, ds, e, (0, R(90), 0), ((.89 if x > -4 else .83), (.88 if x > -4 else .84), 1))
        for s in (-1, 1):
            [box("wp", (x, s * 1.12, -.255), (1.3, .60, .03), c2, e, (R(s * 18), 0, 0), 0) for x in (3.0, 1.2, -5.8, -7.6)]; rod("cl", (4.0, s * 1.02, .32), (-10.0, s * 1.2, .26), .022, ds, e, verts=4); rod("cm", (4.0, s * 1.0, -.32), (-10.0, s * 1.2, -.24), .022, ds, e, verts=4)
        sec("sp", e2([(4.0, .28, .18, .92), (0, .24, .16, .92), (-6, .16, .12, .80)], 2), c, e, 16); rod("dm", (-15.6, 0, .12), (-16.3, 0, .12), .04, "tib", e, .01, 6)
    def wingp(s):
        def f(e):
            wing("wi", [(3.4, s * 1.5, 0), (-.55, s * 3.8, 0), (-10.4, s * 3.8, 0), (-10.8, s * 1.5, 0)], .34, c, e)
            wing("wo", [(-2.3, s * 5.2, 0), (-7.4, s * 8.05, -.02), (-8.5, s * 8.45, -.03), (-9.7, s * 8.45, -.03), (-10.3, s * 5.2, 0)], .22, c, e)
            for y0, y1 in ((1.9, 3.7), (5.3, 8.2)): rod("hg", (-8.9, s * y0, .15 if y0 < 3 else .11), (-8.8, s * y1, .15 if y0 < 3 else .05), .024, ds, e, verts=4); rod("hh", (-8.9, s * y0, -.17), (-8.8, s * y1, -.12), .024, ds, e, verts=4)
            for x in (-1.2, -2.8, -4.4, -6.0, -7.6):
                [rod("co", (x, s * 2.0, z), (x, s * 3.7, z), .018, ds, e, verts=4) for z in (.175, -.175)]
                if x < -4: [rod("cp", (x, s * 5.3, z), (x, s * min(8.0, 5.2 + (-2.3 - x) * .56), z * .5), .018, ds, e, verts=4) for z in (.12, -.12)]
            [box("wq", (x, s * 2.75, -.175), (1.35, 1.1, .02), c2, e, bevel=0) for x in (-2.0, -5.2)]; [box("wr", (x, s * 6.0, -.11), (1.35, .9, .02), c2, e, bevel=0) for x in (-5.4, -7.6)]
        return f
    def nac(s):
        def f(e):
            o = sec("na", e2([(1.3, .80, .80, 0), (.2, .92, .92, 0), (-2.5, 1.0, 1.0, 0), (-6.0, .98, .98, 0), (-9.4, .86, .86, 0)], 2), c, e, 30); o.location.y = s * ENY
            torus("li", (1.32, s * ENY, 0), .77, .05, "tib", e, (0, R(90), 0)); cyl("ik", (1.22, s * ENY, 0), .78, .03, "rub", "X", e, 26)
            q = empty("sk", (0, s * ENY, 0)); q.parent = e; lathe("spk", [(3.35, .015), (2.1, .28), (1.3, .46), (.9, .50)], c2, q, 24); lathe("spr", [(2.28, .245), (2.20, .262)], "tib", q, 24)
            n_ = empty("nz", (0, s * ENY, 0)); n_.parent = e; lathe("ng", [(-9.3, .87), (-10.1, .82), (-10.9, .74)], "steel", n_, 24); [rod("np", (-9.4, .875 * math.cos(R(a)), .875 * math.sin(R(a))), (-10.85, .75 * math.cos(R(a)), .75 * math.sin(R(a))), .025, "rub", n_, verts=4) for a in range(0, 360, 24)]; cyl("nh", (-10.92, 0, 0), .66, .02, "hot" if flame else "rub", "X", n_, 24)
            for x in (-.6, -3.2, -5.2, -7.6): torus("nr", (x, s * ENY, 0), .985 if x < -2 and x > -7 else .93, .016, ds, e, (0, R(90), 0))
            [box("nb", (x, s * ENY, -.99 + .03 * (k == 2)), (1.0, .5, .03), c2, e, bevel=0) for k, x in enumerate((-2.0, -4.2, -6.3))]
            y = s * ENY; vfin("vt", [(-5.0, .78), (-7.9, 3.55), (-9.6, 3.55), (-10.1, .70)], y, .20, c, e, s * 15); vfin("vr", [(-7.42, .98), (-7.50, .98), (-8.42, 3.52), (-8.34, 3.52)], y, .23, ds, e, s * 15); vfin("vb", [(-5.0, .86), (-5.2, 1.16), (-10.0, 1.16), (-10.05, .86)], y, .30, c2, e, s * 15)
        return f
    def gears(e):
        rod("g0", (8.0, 0, -.6), (8.0, 0, GZ + .33), .09, "tia", e); rod("g1", (8.0, 0, -1.2), (9.3, 0, -.5), .055, "tia", e)
        for y in (-.22, .22): cyl("w0", (8.0, y, GZ + .33), .33, .20, "rub", "Y", e, 20); cyl("h0", (8.0, y, GZ + .33), .17, .23, "tia", "Y", e, 12)
        [box("d0", (7.0, s * .34, -1.0), (1.9, .04, .62), c2, e, (R(s * 12), 0, 0), 0) for s in (-1, 1)]
        for s in (-1, 1):
            y = s * 2.55; rod("g2", (-2.8, y, -.2), (-2.8, y, GZ + .38), .13, "tia", e); rod("g3", (-2.8, y, -1.4), (-1.3, y, -.2), .06, "tia", e); rod("g4", (-2.8, y, -1.5), (-2.8, y - s * 1.1, -.4), .06, "tia", e); box("d1", (-2.8, y + s * .75, -1.0), (2.2, .05, 1.3), c2, e, (R(s * -10), 0, 0), 0)
            for q in (-.34, 0, .34): cyl("w1", (-2.8, y + q, GZ + .38), .38, .24, "tia", "Y", e, 20); torus("t1", (-2.8, y + q, GZ + .38), .28, .115, "rub", e, (R(90), 0, 0))
    part("fore", fore); part("mid", mid)
    for s, n in ((-1, "R"), (1, "L")): part("w" + n, wingp(s)); part("n" + n, nac(s))
    if gearon: part("gear", gears)
    bpy.context.view_layer.update(); return dict(root=J(root), **{k: J(v) for k, v in G_.items()})
KEY = dict(nose=(16.2, 0, 0), tail=(-15.9, 0, .1), spL=(3.35, ENY, 0), spR=(3.35, -ENY, 0), eL=(-10.95, ENY, 0), eR=(-10.95, -ENY, 0), wL=(-9, 8.4, 0), wR=(-9, -8.4, 0), can=(10.4, 0, .8), bel=(6.0, 0, -.72), mid=(0, 0, 0), fL=(-8.8, ENY - .8, 3.4), fR=(-8.8, -ENY + .8, 3.4))
def keys(M): return {k: M @ V(v) for k, v in KEY.items()}
def apron(x0=-90, x1=70, y0=-60, y1=90):
    """이음새 있는 콘크리트 주기장"""
    LD.ground(lambda x, y: np.zeros(np.shape(x)) + GZ, (x0, x1), (y0, y1), (lambda x, y: np.where((np.abs(np.asarray(x) % 4.5) < .06) | (np.abs(np.asarray(y) % 4.5) < .06), 1, np.where(S.noise2(np.asarray(x) * .5 + 90, np.asarray(y) * .5 + 90, 9) > .64, 1, 0)), ["apr", "aprd"]), 460, 420, px_=1.3, cx=8, cy=0)
def hangar(x, y, yaw, w=26, h=9, d=22):
    r = empty("hg", (x, y, GZ)); r.rotation_euler[2] = R(yaw); box("hb", (0, d / 2, h * .36), (w, d, h * .72), "wallm", r, bevel=0)
    n = 18; P = [(w / 2 * math.cos(math.pi * k / n), h * .72 + h * .42 * math.sin(math.pi * k / n)) for k in range(n + 1)]; v = [(a, 0, b) for a, b in P] + [(a, d, b) for a, b in P]; m_ = n + 1
    link("hr", v, [(k, k + 1, k + 1 + m_, k + m_) for k in range(n)] + [tuple(range(m_)), tuple(range(m_, 2 * m_))[::-1]], "gdark", par=r); [box("hd", (-w * .34 + w * .17 * k, -.12, h * .34), (w * .165, .2, h * .66), "offl" if k % 2 else "wallm", r, bevel=0) for k in range(5)]; [box("hl", (-w * .3 + w * .15 * k, -.25, h * .74), (w * .08, .1, h * .05), "winl", r, bevel=0) for k in range(5)]
def lamps(P):
    for x, y, h in P: rod("lp", (x, y, GZ), (x, y, GZ + h), .12, "steel", verts=8); box("lh", (x, y, GZ + h), (1.6, .3, .5), "winl", None, bevel=0); box("lb", (x, y + .2, GZ + h), (1.8, .3, .7), "rub", None, bevel=0)

# ---------------- 기름방울 ----------------
GR = 7.0
def drop(nm, x, y, z, r, st=1.25, c="fuel"):
    """물방울: 아래 둥글고 위 뾰족(돌림체)"""
    P = [(0, -1.0), (.42, -.92), (.78, -.62), (.98, -.18), (.96, .22), (.72, .68), (.40, 1.10), (.16, 1.52), (.02, 1.85)]; n = 16
    v = [(x + r * a * math.cos(6.28318 * j / n), y + r * a * math.sin(6.28318 * j / n), z + r * b * (st if b > 0 else 1)) for a, b in P for j in range(n)]; return mesh(nm, v, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(P) - 1) for j in range(n)], c, True)
def crown(nm, x, y, z, u, k=1.0, seed=3, c="fuel"):
    """떨어진 자리에서 왕관처럼 솟았다 무너지는 물보라. u=0~1"""
    if not 0 < u < 1: return
    rn = np.random.default_rng(seed); q = 1 - (1 - u) ** 2; R0, h = k * (.12 + .62 * q), k * .62 * math.sin(math.pi * min(1, u * 1.18)) ** .8 * (1 - .25 * u); n = 40
    if u < .85 and h > .02:
        a = np.arange(n) * 6.28318 / n; sp = 1 + .55 * np.maximum(0, np.cos(a * 8 + seed)) ** 2; v = []
        for f, rr, hh in ((0, 1.0, 0), (1, 1.10, .45), (2, 1.30, 1.0), (3, 1.20, 1.0), (4, .98, .45), (5, .84, 0)): v += [(x + R0 * rr * math.cos(t), y + R0 * rr * math.sin(t), z + h * hh * (s_ if hh == 1 else 1)) for t, s_ in zip(a, sp)]
        mesh(nm, v, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(5) for j in range(n)], c, True)
    G = rn.random((22, 4)); P_, r_ = [], []
    for g in G:
        a = g[0] * 6.28318; v0 = k * (.9 + 1.5 * g[1]); up = k * (1.3 + 1.9 * g[2]); s_ = u * .62; zz = up * s_ * 1.9 - 4.6 * s_ * s_ * (.8 + .4 * g[3]) * k ** .5
        if zz > 0: P_.append((x + v0 * s_ * math.cos(a), y + v0 * s_ * math.sin(a), z + zz)); r_.append(k * (.035 + .055 * g[3]) * (1 - .4 * u))
    if P_: dots(nm + "d", P_, np.array(r_), c, 9, 6)
def puddle(nm, x, y, z, R_, hits, t, seed=1, sx=1.0, c="fuel"):
    """울퉁불퉁한 웅덩이: 맞은 자리마다 둥근 물결이 퍼진다. hits=[(시각, 세기)]"""
    na, nr = 72, 26; v = []
    for i in range(nr + 1):
        for j in range(na):
            a = 6.28318 * j / na; rr = R_ * (1 + .11 * math.sin(3 * a + seed) + .07 * math.sin(5 * a + seed * 2.1) + .03 * math.sin(9 * a)) * i / nr; d = rr; h = 0
            for t0, k in hits:
                w = t - t0
                if 0 < w < 1.6: f = d - 1.5 * w; h += k * .075 * math.cos(f * 15) * math.exp(-(f * 3.2) ** 2) * (1 - w / 1.6)
            v.append((x + sx * rr * math.cos(a), y + rr * math.sin(a), z + .035 * (1 - (i / nr) ** 6) + h * (1 - (i / nr) ** 4)))
    return mesh(nm, v, [(i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j) for i in range(nr) for j in range(na)], c, True)
def leak(nm, x, y, zt, zb, rel, t, r=.13, k=1.0, grow=.55):
    """rel=떨어지기 시작하는 시각들. → 웅덩이에 닿는 (시각, 세기) 목록"""
    tf = math.sqrt(2 * (zt - r - zb) / GR); hits = []
    for q, t0 in enumerate(rel):
        u = t - t0; hits.append((t0 + tf, k))
        if -grow < u < 0: g = ease((u + grow) / grow); drop(f"{nm}g{q}", x, y, zt - r * (1.05 * g + .15 * g ** 6 - .45), r * (.25 + .75 * g), 1.05 + .5 * g ** 5)
        elif 0 <= u < tf: drop(f"{nm}f{q}", x, y, zt - r * .75 - GR * u * u / 2, r, 1.15 + .9 * min(1, u * 2.2))
        elif tf <= u < tf + .72: crown(f"{nm}c{q}", x, y, zb + .02, (u - tf) / .72, k, 3 + q)
    return hits
TF = lambda zt, r=.13: math.sqrt(2 * (zt - r - GZ) / GR)

# ---------------- a·j: 배 밑에서 떨어지는 기름 ----------------
CA = ((14.9, -4.6, -1.62), (7.4, .72, -.78), 27); L1 = (9.9, -.42, -.52)
def under(ts):
    def f():
        apron(); bird(); hangar(-52, 34, -62); hangar(-36, 62, -40); lamps(((-30, 26, 9), (-14, 40, 9))); [cyl("dr", (x, y, GZ + .45), .30, .9, c, "Z", None, 18) for x, y, c in ((1.5, 6.4, "gred"), (2.1, 7.2, "gyel"))]; box("chk", (8.7, 0, GZ + .10), (.22, .9, .2), "gyel", None, bevel=.03)
        def build(p, i):
            t = ts[i]; h = leak("a", *L1, GZ, [-3.05 + .92 * k for k in range(9)] , t, .20, 1.25, .62); puddle("pa", L1[0], L1[1], GZ + .01, 1.42, h, t, 1)
            h2 = leak("b", 6.0, -.5, -.68, GZ, [-2.6 + 1.10 * k for k in range(7)], t, .15, .9); puddle("pb", 6.0, -.5, GZ + .01, .95, h2, t, 4); h3 = leak("c", 2.0, .5, -.72, GZ, [-2.9 + .98 * k for k in range(8)], t, .15, .9); puddle("pc", 2.0, .5, GZ + .01, .9, h3, t, 6); return dict(a=dict(top=L1, pud=(L1[0], L1[1], GZ), p2=(6, -.5, GZ)))
        return loop(len(ts), build, CA, a=dict(hz=HZ(CA)), amb=.34)
    return f

# ---------------- b: 이륙 ----------------
def flames(root, t, L_=7.0, k=1.0):
    """두 엔진 불꽃: 겉불·속불·다이아 무늬"""
    for s in (-1, 1):
        l = L_ * (1 + .10 * math.sin(t * 41 + s) + .06 * math.sin(t * 67)); q = empty("fl", (-10.9, s * ENY, 0)); q.parent = root; lathe("f0", [(0, .66), (-l * .25, .72 * k), (-l * .6, .46 * k), (-l, .02)], "xor", q, 18); lathe("f1", [(-.02, .5), (-l * .3, .5 * k), (-l * .62, .22 * k), (-l * .86, .02)], "gyel", q, 14)
        for j in range(4): d = l * (.12 + .17 * j); lathe("f2", [(-d + .42, .02), (-d, .74 * k * (1 - .17 * j)), (-d - .42, .02)], "lampo", q, 14)
def s_b():
    n = 60; link("gr", [(-200, -300, GZ), (900, -300, GZ), (900, 700, GZ), (-200, 700, GZ)], [(0, 1, 2, 3)], "aprd"); link("rw", [(-200, -19, GZ + .02), (900, -19, GZ + .02), (900, 19, GZ + .02), (-200, 19, GZ + .02)], [(0, 1, 2, 3)], "apr"); [box("ds", (x, 0, GZ + .04), (9, .8, .03), "xwh", None, bevel=0) for x in range(-180, 700, 18)]; [box("ed", (300, s * 17.6, GZ + .04), (1100, .5, .03), "xwh", None, bevel=0) for s in (-1, 1)]
    for x in range(-180, 700, 12):
        for s in (-1, 1): cyl("rl", (x, s * 20.5, GZ + .25), .22, .5, "winl" if x % 24 else "gyel", "Z", None, 10)
    rn = random.Random(3); [link("st", [(x, y, GZ + .01), (x + rn.uniform(6, 26), y + .5, GZ + .01), (x + rn.uniform(6, 22), y + rn.uniform(1.4, 4), GZ + .01), (x - 2, y + 1.6, GZ + .01)], [(0, 1, 2, 3)], "bscar") for x, y in ((rn.uniform(-100, 700), rn.uniform(-15, 12)) for _ in range(90))]
    [hangar(x, 62 + 8 * (x % 3), 0, 30, 10) for x in range(-60, 640, 58)]; lamps([(x, 44, 12) for x in range(-40, 640, 41)]); B = bird(); [o.__setitem__("keep_", 1) for o in bpy.data.objects]
    def build(p, i):
        t = i / 15; x = 34 * t + 9 * t * t; up = max(0, t - 1.0); z = 2.7 * up ** 2; pit = -8.5 * ease(seg(t, .75, 1.5)); B["root"].set(mv(x, 0, z, 0, pit, 2.0 * math.sin(t * 2.2) * min(1, up))); flames(B["root"].r, t, 5.0 + 3.5 * min(1, up)); B["gear"].show(True); bpy.context.view_layer.update()
        w = ease(seg(t, 1.8, 3.6)); a, b = V((31, -14.5, .1)), V((22.5, -13.0, -1.0)); c = a.lerp(b, w) + V((x, 0, z * .80)); c.z = max(c.z, GZ + .9); l = V((3.2, 0, .9)).lerp(V((5.4, -1.8, .5)), w) + V((x, 0, z)); M = B["root"].r.matrix_world; cam = (tuple(c), tuple(l), 28 + 5 * w); return dict(a=dict(keys(M), hz=HZ(cam)), cam=cam)
    return loop(n, build, ((27, -17, 0), (0, 0, 0), 24), a={}, amb=.32)

# ---------------- c 순항 · e 달궈짐 · h 8만 피트 ----------------
def airshot(n, cam, fn, fl=9.0, amb=.34, **k):
    def f():
        B = bird(gearon=False)
        def build(p, i):
            t = i / 15; M, cm = fn(t); B["root"].set(M); flames(B["root"].r, t, fl, .8); bpy.context.view_layer.update(); return dict(a=keys(M), cam=cm or cam)
        return loop(n, build, cam, a={}, amb=amb, **k)
    return f
CC = ((20, -27, 8.5), (2.6, 0, 1.2), 20.5); CE = ((25, -17, 15), (3.0, .5, .6), 24.5); CH = ((13, -33, 3.0), (1.6, 0, 1.0), 20.5)
fc = lambda t: (mv(-5.5 * (1 - ease(t / .7)) + .3 * math.sin(t * 2), 0, .35 * math.sin(t * 2.6), 0, -2 + 1.2 * math.sin(t * 1.9), 7 * math.sin(t * 1.5)), None)
fe = lambda t: (mv(0, 0, .25 * math.sin(t * 2.4), 3 * math.sin(t * 1.1), 1 + math.sin(t * 1.7), -8 + 7 * math.sin(t * 1.3)), None)
fh = lambda t: (mv(0, 0, .3 * math.sin(t * 2.2), 0, -13 * (1 - ease(t / 1.6)) - 1, -58 * ease(seg(t, .9, 2.0)) - 3 * math.sin(t * 1.8)), None)
def s_th():
    """온도계: 빨간 기둥이 차오른다(따로 렌더해 얹음)"""
    lathe("g", [(0, 0)], "xwh", None) if False else None; rod("bk", (0, .10, -.2), (0, .10, 6.2), .62, "xwh", verts=26); ball("bb", (0, .1, -.7), 1.05, "xwh", seg=28); rod("in", (0, -.25, 0), (0, -.25, 5.9), .36, "seam", verts=20); ball("rb", (0, -.35, -.7), .80, "gred", seg=26); [box("tk", (.78 + .10 * (k % 2 == 0), -.1, .5 + .55 * k), (.34 + .2 * (k % 2 == 0), .12, .09), "gyel" if k == 9 else "xwh", None, bevel=0) for k in range(10)]
    ball("tp", (0, .10, 6.2), .62, "xwh", seg=24)
    def build(p, i): h = .3 + 5.2 * ease(seg(i / 15, .3, 2.5)) + .07 * math.sin(i * 1.1); rod("rd", (0, -.36, -.5), (0, -.36, h), .27, "gred", verts=18); ball("rt", (0, -.36, h), .27, "gred", seg=16); return dict(a=dict(top=(0, -.4, h)))
    return loop(60, build, ((0, -20, 2.7), (0, 0, 2.7), 50), a={}, ortho=16.0, amb=.35)

# ---------------- d: 양동이 든 정비사 ----------------
CD = ((20.2, -.8, -1.02), (8.0, .62, -.88), 46); BY = [(0, -.9), (.9, -.9), (1.35, .15), (1.95, .15), (2.4, 1.05), (4.2, 1.05)]
def bucket(M, lvl=.4):
    lathe2 = lambda nm, P, c, n=22: mesh(nm, [M @ V((r * math.cos(6.28318 * j / n), r * math.sin(6.28318 * j / n), z)) for r, z in P for j in range(n)], [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(P) - 1) for j in range(n)] + [tuple(range(n))[::-1]], c, True)
    lathe2("bk", [(.17, 0), (.25, .36), (.27, .37), (.27, .40), (.24, .40), (.165, .02)], "tia"); lathe2("bf", [(.001, .36 * lvl + .02), (.17 + .07 * lvl, .36 * lvl + .02)], "fuel"); lathe2("bb", [(.195, .10), (.205, .10), (.215, .16), (.20, .16)], "gred")
def s_d():
    apron(); bird(pitot=False); hangar(-60, -26, 90, 30, 11); hangar(-60, 18, 90, 30, 11); lamps(((-30, -14, 10), (-26, 13, 10))); X = 10.8; zt = {-.9: -.36, .15: -.62, 1.05: -.33}
    ly = [-.9, .15, 1.05]; rel = {-.9: [-.55, .02, 2.05, 2.95], .15: [-.2, .92, 2.55], 1.05: [.35, 1.9, 3.3]}
    def build(p, i):
        t = i / 15; y = next((a[1] + (b[1] - a[1]) * ease((t - a[0]) / (b[0] - a[0])) for a, b in zip(BY, BY[1:]) if a[0] <= t < b[0]), 1.05); mv_ = any(a[0] <= t < b[0] and a[1] != b[1] for a, b in zip(BY, BY[1:])); w = 0 if t < 2.6 else ease(seg(t, 2.6, 3.0)); ph = t * 3.6
        k = walk(ph % 1, .22, .16, 2, hands=True) if mv_ else pose(); hop = .05 * abs(math.sin(ph * 6.28)) if mv_ else 0
        k.update(hl=(.42, .20, 1.16), hr=(.42, -.20, 1.16), el=(-.2, 1, -.5), er=(-.2, -1, -.5), gl=(1, 0, .2), gr=(1, 0, .2), head=(-16 + 5 * math.sin(t * 5), 20 * w * math.sin(t * 5.2) + 4, (0 if w < .5 else 10 * math.sin(t * 3))))
        M = T3(X - .42, y, GZ + hop) @ E(0, 0, 0 if not mv_ else 0); q = person("mc", k, dict(top="mustard", bot="denim", hat="cap", hatc="gred", size=1.08), ("belt",), M=M, res=.013); hb = (q["hl"] + q["hr"]) / 2; bucket(T3(hb.x + .16, hb.y, hb.z - .22) @ E(4 * math.sin(t * 9), 0, 0), .35 + .12 * t)
        zb = hb.z + .02; H = {}
        for yy in ly:
            for j, t0 in enumerate(rel[yy]):
                near_ = abs(yy - y) < .3 and t0 + .45 > 0; tf = math.sqrt(2 * (zt[yy] - .1 - (zb if near_ else GZ)) / GR); u = t - t0; r = .115
                if -.45 < u < 0: g = ease((u + .45) / .45); drop(f"g{yy}{j}", X, yy, zt[yy] - r * (1.0 * g - .4), r * (.3 + .7 * g), 1.1 + .4 * g)
                elif 0 <= u < tf: drop(f"f{yy}{j}", X, yy, zt[yy] - r * .7 - GR * u * u / 2, r, 1.5)
                elif u < tf + .6: crown(f"c{yy}{j}", X, yy, (zb + .05) if near_ else GZ + .04, (u - tf) / .6, .42 if near_ else .75, 2 + j)
                H.setdefault(yy, []).append((t0 + math.sqrt(2 * (zt[yy] - .1 - GZ) / GR), .8))
            puddle(f"p{yy}", X, yy, GZ + .01, .36 + .10 * min(3, max(0, t)), H[yy], t, 3 + int(yy * 3))
        return dict(a=dict(head=q["head"], hat=q["top"], bk=hb))
    return loop(60, build, CD, a=dict(hz=HZ(CD)), amb=.36)

# ---------------- f: 티타늄 판 조립 ----------------
CF = ((30, -25, 15.5), (3.4, .9, 1.2), 34)
ASM = (("fore", .10, (22, 0, 5), (0, -20, 0)), ("wR", .55, (0, -17, 7), (40, 0, 0)), ("wL", .95, (0, 20, 8), (-40, 0, 0)), ("nR", 1.35, (6, -8, 14), (0, 25, 20)), ("nL", 1.75, (6, 8, 16), (0, 25, -20)))
def s_f():
    apron(-60, 60, -40, 26); box("wl", (0, 25, 9), (140, .5, 26), "wallm", None, bevel=0); [box("wr", (x, 24.6, 9), (.4, .5, 26), "offl", None, bevel=0) for x in range(-60, 61, 6)]; [box("wn", (x + 3, 24.6, 9.5), (4.2, .3, 3.4), "winl", None, bevel=0) for x in range(-60, 60, 12)]; box("wb", (0, 24.5, GZ + 1), (140, .5, 2), "gyel", None, bevel=0); [box("wbs", (x, 24.2, GZ + 1), (1.2, .1, 2), "rub", None, (0, R(30), 0), 0) for x in range(-60, 61, 3)]
    B = bird("tia", "tib", "srs"); [box("td", (x, y, GZ + .7), (1.8, 1.2, .9), c, None, bevel=.05) for x, y, c in ((13, 7.4, "gred"), (-15, -10, "gyel"), (15.8, 7.0, "teal"))]; [rod("lad", (6.5 + .5 * q, -4.4, GZ), (6.5 + .5 * q, -3.2, GZ + 2.0), .05, "gyel") for q in (0, 1)]; [rod("lr", (6.5, -4.4 + .24 * q, GZ + .4 * q), (7.0, -4.4 + .24 * q, GZ + .4 * q), .04, "gyel") for q in range(1, 5)]
    def build(p, i):
        t = i / 15; A_ = {}
        for n_, t0, d, r_ in ASM: u = seg(t, t0, t0 + .42); k = (1 - u) ** 2 * (1 if u < 1 else 0); B[n_].set(Matrix.Translation(V(d) * k) @ E(r_[0] * k, r_[1] * k, r_[2] * k)); B[n_].show(t >= t0 - .02)
        s_ = math.sin(t * 8); j = .22 * abs(math.sin(t * 7)) * (t > 2.2)
        for nm, x, y, rz, c in (("m1", 14.6, -5.6, -20, "mustard"), ("m2", 3.6, -9.8, -45, "denim")): person(nm, pose(hl=(.18, .40, 1.62 + .14 * s_), hr=(.24, -.36, 1.05 if t < 2.2 else 1.62 - .14 * s_), el=(0, 1, -.2), er=(0, -1, -.2), gl=(0, 0, 1), gr=(0, 0, 1), head=(-6, 5 * s_, 0)), dict(top=c, bot="denim", hat="cap", hatc="gred", size=1.35), ("belt",), M=T3(x, y, GZ + j) @ E(0, 0, rz), res=.02)
        return dict(a=keys(Matrix.Identity(4)))
    return loop(60, build, CF, a=dict(hz=HZ(CF)), amb=.42)

# ---------------- g: 이음매 단면 ----------------
CG = ((1.6, -14.0, 1.5), (.62, 0, .30), 54); GAP0 = .60
def gapw(t): return GAP0 * (1 - ease(seg(t, 1.35, 2.75))) + .0
def s_g():
    """두 겉판이 맞물린 이음매(개략). 위 = 연료, 아래 = 바깥 공기"""
    W_, D0, D1 = 5.2, -1.0, 1.6; zc = 0.0; F_ = dict(L=lambda g: [(-W_, .62), (-.02, .62), (-.02, -g * .30), (1.05, -g * .30), (1.05, -.62), (-W_, -.62)], R=lambda g: [(W_, .62), (0, .62), (0, g * .30), (1.07, g * .30), (1.07, -.62), (W_, -.62)])
    def plate(nm, P, dx, k, c1, c2):
        P = [(x + dx if abs(x) < W_ else x, z * k) for x, z in P]; n = len(P); v = [(x, D0, z) for x, z in P] + [(x, D1, z) for x, z in P]; mesh(nm, v, [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], c1); q = .07; c = np.array(P); mesh(nm + "s", [(x, D0 - .012, z) for x, z in P], [tuple(range(n))], c2)
    rn = random.Random(5); BB = [(rn.uniform(-3, 3), rn.uniform(-.9, 1.2), rn.uniform(0, 1), rn.uniform(.05, .13), rn.uniform(.5, 1.0)) for _ in range(14)]
    def build(p, i):
        t = i / 15; g = gapw(t); k = 1 + .05 * ease(seg(t, .9, 2.6)); plate("L", F_["L"](g), -g / 2, k, "tia", "joint"); plate("R", F_["R"](g), g / 2, k, "tib", "joint2")
        for x in (-2.9, -1.7, 2.3, 3.4): [cyl("bt", (x, D0 - .04, z), .13, .10, "steel", "Y", None, 12) for z in (.27, -.27)]
        m_ = 60; xs = np.linspace(-W_, W_, m_); top = [2.62 + .10 * math.sin(x * 2.1 + t * 5.0) + .06 * math.sin(x * 4.3 - t * 7) for x in xs]; v = [(x, D0 + .02, .62 * k) for x in xs] + [(x, D0 + .02, z) for x, z in zip(xs, top)] + [(x, D1, z + .06 * math.sin(x * 3 + t * 6)) for x, z in zip(xs, top)]
        mesh("fuL", v, [(i, i + 1, m_ + i + 1, m_ + i) for i in range(m_ - 1)], "fueld"); mesh("fuT", v, [(m_ + i, m_ + i + 1, 2 * m_ + i + 1, 2 * m_ + i) for i in range(m_ - 1)], "fuel", True)
        box("bw", (0, D1 + .1, 2.4), (2 * W_, .1, 4.2), "silv", None, bevel=0); [box("bv", (x, D1 - .02, 2.4), (.14, .2, 4.2), "offl", None, bevel=0) for x in (-2.6, 0, 2.6)]
        dots("bb", [(x, D0 - .02, .75 + (1.75 * ((u + t * .32 * s_) % 1))) for x, _, u, r, s_ in BB], np.array([r for *_, r, s_ in BB]), "fuel", 10, 6)
        if g > .03:                                                        # 틈을 채우며 내려오는 기름
            w = g * .97; d_ = D0 + .06; box("s1", (-.01, d_ + .3, .31 * k + g * .02), (w, .6, .66 * k), "fuel", None, bevel=0); box("s2", (.52, d_ + .3, 0), (1.06 + g, .6, max(.02, g * .57)), "fuel", None, bevel=0); box("s3", (1.06, d_ + .3, -.31 * k - g * .02), (w, .6, .62 * k), "fuel", None, bevel=0)
        rel = [-.9, -.45, 0, .42, .84, 1.26, 1.70, 2.20]; r = .27
        for j, t0 in enumerate(rel):
            u = t - t0; q = max(.35, min(1, gapw(t0) / GAP0 * 1.15)); a = r * q
            if -.42 < u < 0: e_ = ease((u + .42) / .42); drop(f"g{j}", 1.06, D0 + .3, -.62 * k - a * (e_ - .45), a * (.3 + .7 * e_), 1.1 + .5 * e_)
            elif 0 <= u < 1.4: drop(f"f{j}", 1.06, D0 + .3, -.62 * k - a * .8 - 4.6 * u * u, a, 1.5)
        if t > 2.62:                                                       # 마지막 방울은 떨어지지 못하고 눌려 사라진다
            u = seg(t, 2.62, 2.95); a = .15 * (1 - u); a > .02 and drop("last", 1.06, D0 + .3, -.62 * k - a * .5, a, 1.0)
        return dict(a=dict(gt=(0, D0, .3), gb=(1.06, D0, -.62), pl=(-2.3, D0, .0), fu=(-2.0, D0, 1.8), dr=(1.06, D0, -1.4), pr=(2.8, D0, 0), s0=(-W_, D0, 0), s1=(W_, D0, 0)))
    return loop(68, build, CG, a=dict(hz=(0, 9000, -900)), amb=.40)

# ---------------- i: 착륙해 식는다 ----------------
CI = ((31, -23, 9.5), (4.4, .3, -.2), 33)
def s_i():
    apron(); B = bird(); hangar(-34, 40, -20, 30, 10); hangar(4, 52, -6, 30, 10); lamps(((-18, 30, 11), (20, 34, 11))); [box("td", (x, y, GZ + .7), (1.8, 1.2, .9), c, None, bevel=.05) for x, y, c in ((16, 9, "gred"), (19, 10, "gyel"))]
    def build(p, i):
        t = i / 15; x = -9 * (1 - ease(seg(t, -.35, .75))); B["root"].set(mv(x, 0, 0)); y = -13 + 6.6 * ease(seg(t, .5, 1.9)); mv_ = .5 < t < 1.9; ph = t * 3.2; k = walk(ph % 1, .26, .18, 6, hands=True) if mv_ else pose(); k.update(hl=(.42, .20, 1.2), hr=(.42, -.20, 1.2), el=(-.2, 1, -.5), er=(-.2, -1, -.5), gl=(1, 0, .2), gr=(1, 0, .2), head=(-8, 4 * math.sin(t * 9), 0)); M = T3(11.5, y, GZ) @ E(0, 0, 90); q = person("mc", k, dict(top="mustard", bot="denim", hat="cap", hatc="gred", size=1.5), ("belt",), M=M, res=.02); hb = (q["hl"] + q["hr"]) / 2; bucket(T3(hb.x, hb.y + .22, hb.z - .3) @ Matrix.Scale(1.4, 4), .7); bpy.context.view_layer.update(); return dict(a=dict(keys(mv(x, 0, 0)), man=q["head"]))
    return loop(36, build, CI, a=dict(hz=HZ(CI)), amb=.36)
# ---------------- k: 설계도에 도장 쾅 ----------------
CK = ((.3, -12.0, .9), (.15, 0, .55), 31)
OUT = [(16.3, 0), (14.4, .75), (10, 1.45), (4, 1.75), (1.5, 2.6), (-1.0, 3.4), (-1.0, 5.5), (-3.5, 5.7), (-9.2, 8.5), (-11.4, 8.3), (-11.0, 5.6), (-12.2, 5.4), (-12.2, 3.5), (-10.6, 3.3), (-10.6, 1.2), (-16.2, 0)]
def s_k():
    apron(-60, 60, -30, 60); hangar(-22, 26, -12, 26, 10); hangar(14, 30, 6, 26, 10); lamps(((-9, 16, 9), (12, 17, 9))); k = .172; bz = GZ + 3.55; Y = .55
    box("bd", (0, Y, bz), (6.5, .16, 4.3), "gblue", None, bevel=.02); [box("bf", (0, Y - .02, bz + q * 2.2), (6.8, .26, .20), "joint", None, bevel=.03) for q in (-1, 1)]; [box("bg", (q * 3.32, Y - .02, bz), (.20, .26, 4.5), "joint", None, bevel=.03) for q in (-1, 1)]; [rod("lg", (q * 2.6, Y + .1, bz - 2.1), (q * 2.9, Y + .5, GZ), .09, "joint") for q in (-1, 1)]; yy = Y - .10
    [box("gr", (x, yy, bz), (.018, .02, 4.0), "xbl", None, bevel=0) for x in np.arange(-3, 3.1, .6)]; [box("gh", (0, yy, bz + z), (6.2, .02, .018), "xbl", None, bevel=0) for z in np.arange(-1.8, 1.9, .6)]
    for s_ in (-1, 1):
        P = [(x * k, yy - .03, bz + .15 + s_ * y * k) for x, y in OUT]; [rod("ol", a, b, .032, "xwh", verts=6) for a, b in zip(P, P[1:])]; [rod("en", ((-1.0) * k, yy - .03, bz + .15 + s_ * q * k), (-12.0 * k, yy - .03, bz + .15 + s_ * q * k), .022, "xwh", verts=6) for q in (3.6, 5.3)]; rod("ck1", (-1.0 * k, yy - .03, bz + .15 + s_ * 3.6 * k), (1.6 * k, yy - .03, bz + .15 + s_ * 4.45 * k), .022, "xwh", verts=6); rod("ck2", (-1.0 * k, yy - .03, bz + .15 + s_ * 5.3 * k), (1.6 * k, yy - .03, bz + .15 + s_ * 4.45 * k), .022, "xwh", verts=6)
    [rod("gp", (x * k, yy - .03, bz + .15 - 1.3 * k), (x * k, yy - .03, bz + .15 + 1.3 * k), .026, "gyel", verts=6) for x in (8, 5, 2, -1, -4, -7)]; [cyl("pin", (q * 3.05, yy - .04, bz + z), .08, .08, "gred", "Y", None, 12) for q in (-1, 1) for z in (-1.95, 1.95)]
    ST = grp(lambda: (box("sb", (0, 0, 0), (2.5, .42, 1.25), "joint", None, bevel=.08), box("sr", (0, .25, 0), (2.4, .12, 1.15), "gred", None, bevel=.03), cyl("sh", (0, -.55, 0), .24, .8, "joint", "Y", None, 18), ball("sk", (0, -1.05, 0), .40, "joint", seg=18))); [o.__setitem__("keep_", 1) for o in bpy.data.objects]
    def build(p, i):
        t = i / 15; d = seg(t, 1.15, 1.42) ** 2; u = ease(seg(t, 1.75, 2.25)); y = -5.5 + 5.55 * d - 5.6 * u; z = bz - .95 + 2.6 * (1 - d) + 3.4 * u; ST.set(T3(1.55 + 1.2 * u, y, z) @ E(0, -7 + 16 * (1 - d), 0)); ST.show(t > .55 and u < .98)
        q = ease(seg(t, .1, .9)); j = .20 * math.sin(math.pi * seg(t, 1.42, 1.80)); hp = .10 * abs(math.sin((t - 2.3) * 8)) * (t > 2.3); s_ = math.sin(t * 9); mv_ = t < .9; k_ = walk((t * 2.2) % 1, .22, .16, 2, hands=True) if mv_ else pose(); up_ = ease(seg(t, 2.2, 2.5))
        k_.update(hl=(.42, .20, 1.16), hr=(.42 - .2 * up_, -.20 - .1 * up_, 1.16 + .55 * up_ + .05 * s_ * up_), el=(-.2, 1, -.5), er=(-.2, -1, -.5), gl=(1, 0, .2), gr=(1, 0, .2), head=(-10, 4 * math.sin(t * 5), -20 + 30 * (t > 1.42)))
        M = T3(-3.4 + 1.55 * q, -2.6, GZ + j + hp) @ E(0, 0, -42); c = person("mc", k_, dict(top="mustard", bot="denim", hat="cap", hatc="gred", size=1.45), ("belt",), M=M, res=.018); hb = c["hl"]; bucket(T3(hb.x + .10, hb.y - .12, hb.z - .30) @ E(5 * math.sin(t * 9), 0, 0) @ Matrix.Scale(1.3, 4), .5); return dict(a=dict(st=(1.55, .3, bz - .95), man=c["head"], mid=(0, .4, bz + .15), gp=(5 * k, .4, bz + .4)))
    return loop(60, build, CK, a=dict(hz=HZ(CK)), amb=.40)

# ---------------- m: 뜨거운 판은 길어진다 ----------------
CM = ((1.5, -7.9, 5.0), (0, .1, .0), 40)
def s_m():
    box("rl", (0, 2.25, .30), (9, .34, .34), "gyel", None, bevel=.02); [box("rt", (x * .3, 2.06, .36), (.05, .06, .26 if x % 2 else .36), "rub", None, bevel=0) for x in range(-14, 15)]; [box("rb", (0, y, -.62), (9, .22, .34), "srp", None, bevel=.02) for y in (-1.2, 1.2)]; [o.__setitem__("keep_", 1) for o in bpy.data.objects]
    def build(p, i):
        t = i / 15; e = ease(seg(t, .5, 3.1)); g = .98 - .66 * e
        for s_, c in ((-1, "tia"), (1, "tib")):
            x0 = s_ * g / 2; x1 = s_ * 4.6; box("pl", ((x0 + x1) / 2, 0, 0), (abs(x1 - x0), 3.7, .55), c, None, bevel=.03)
            for y in (-1.45, -.5, .5, 1.45): [ball("rv", (x0 + s_ * (.24 + .62 * k * (1 + .06 * e)), y, .27), .085, "silv", None, (1, 1, .5), seg=10) for k in range(5)]
            box("ln", (x0 + s_ * 1.72 * (1 + .06 * e), 0, .28), (.05, 3.7, .02), "srp", None, bevel=0); mesh("fl", [(x0, 1.98, .30), (x0 + s_ * .02, 1.98, .85), (x0 + s_ * .52, 1.98, .70), (x0 + s_ * .02, 1.98, .55)], [(0, 1, 2, 3), (3, 2, 1, 0)], "gred")
        return dict(a=dict(eL=(-g / 2, -1.0, .28), eR=(g / 2, -1.0, .28), top=(0, 1.8, .3), fr=(0, -1.85, -.3), gp=(0, 0, .28)))
    return loop(60, build, CM, a={}, amb=.42)

# ---------------- r: 급유기 뒤에서 식는다 ----------------
def tanker():
    """네 발 급유기(특정 기종 아님, 표식 없음). 꼬리 밑에 급유 막대"""
    r = empty("tk", (0, 0, 0)); c = "wallm"; sec("tf", [(21, .10, .10, -.3, 2), (20, 1.0, .95, -.15, 2), (17, 1.75, 1.75, 0, 2), (10, 1.95, 2.0, 0, 2), (-8, 1.95, 2.0, 0, 2), (-15, 1.3, 1.35, .45, 2), (-21, .30, .35, 1.0, 2)], c, r, 30); box("tg", (18.6, 0, .95), (1.1, 1.9, .5), "glass", r, (0, R(28), 0), .05)
    for s_ in (-1, 1):
        wing("tw", [(5.5, s_ * 1.6, -.9), (-7.0, s_ * 19, .9), (-9.4, s_ * 19, .9), (-3.5, s_ * 1.6, -.9)], .6, c, r); wing("ts", [(-15, s_ * .8, .9), (-20, s_ * 6.6, 1.3), (-22, s_ * 6.6, 1.3), (-19.5, s_ * .8, .9)], .3, c, r)
        for x, y in ((3.2, 6.2), (-.8, 11.6)): e = empty("te", (x, s_ * y, -1.7)); e.parent = r; lathe("tn", [(2.4, .82), (2.0, 1.0), (-.6, .95), (-2.2, .62)], "offl", e, 20); cyl("ti", (2.38, 0, 0), .72, .04, "rub", "X", e, 18); box("tp", (-.6, 0, 1.0), (2.6, .22, 1.0), c, e, bevel=.02)
    vfin("tv", [(-13.5, 1.6), (-19.5, 7.6), (-22.4, 7.6), (-20.6, 1.2)], 0, .34, c, r); vfin("tv2", [(-18.3, 6.4), (-19.5, 7.6), (-22.4, 7.6), (-22.1, 6.4)], 0, .38, "gblue", r); return r
CR = ((24, -39, -1.5), (4.6, 0, 3.6), 25)
def s_r():
    B = bird(gearon=False); T_ = J(tanker()); [o.__setitem__("keep_", 1) for o in bpy.data.objects]
    def build(p, i):
        t = i / 15; k = ease(seg(t, -.2, 1.1)); M = mv(-7.5 * (1 - k) + .15 * math.sin(t * 2), 0, -2.2 - 1.4 * (1 - k) + .16 * math.sin(t * 2.3), 0, -1.5 + .6 * math.sin(t * 1.9), 1.5 * math.sin(t * 1.5)); B["root"].set(M); tz = 8.4 + .12 * math.sin(t * 1.6); T_.set(mv(28.5, 0, tz, 0, -1, 1.0 * math.sin(t * 1.3))); flames(B["root"].r, t, 2.2, .55); bpy.context.view_layer.update()
        a, b = V((11.2, 0, tz - .3)), M @ V((5.6, 0, 1.12)); e = a.lerp(b, .62 + .38 * ease(seg(t, .5, 1.25))); m_ = a.lerp(e, .62); rod("bm", tuple(a), tuple(m_), .26, "wallm", verts=12); rod("bn", tuple(m_), tuple(e), .14, "gyel", verts=10); [mesh("bw", [tuple(m_ + V((.5, 0, 0))), tuple(m_ + V((-.6, s_ * 1.7, .9))), tuple(m_ + V((-1.2, s_ * 1.7, .9))), tuple(m_ + V((-.7, 0, 0)))], [(0, 1, 2, 3), (3, 2, 1, 0)], "offl") for s_ in (-1, 1)]
        return dict(a=dict(keys(M), lk=M @ V((-2.0, -.3, -.7)), lk2=M @ V((4.5, -.2, -.8)), tk=V((14, -1, tz)), bt=e))
    return loop(60, build, CR, a={}, amb=.36)
SHOTS = dict(k=s_k, m=s_m, r=s_r, a=under([i / 15 for i in range(53)]), j=under([-1.6 + i / 15 for i in range(24)]), b=s_b, c=airshot(60, CC, fc), e=airshot(60, CE, fe, 5.0), h=airshot(60, CH, fh, 7.0), th=s_th, d=s_d, f=s_f, g=s_g, i=s_i)
if __name__ == "__main__": main(SHOTS)
