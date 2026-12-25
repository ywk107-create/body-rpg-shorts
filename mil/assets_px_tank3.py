"""MD97 전차 3종 3D(공개 사진 수준 개략): K2(각진 쐐기 포탑·긴 포신) / 에이브럼스(넓고 뒤가 긴 포탑·뒤쪽 배기 격자·바퀴 7) / 레오파르트2(화살촉 덧장갑·바퀴 7).
샷: line(노을 격납고 앞 3대, 24장) hk·ha·hl(한 대씩 달려옴) front(정면 3대, 포 올림) cuta·cutk(잘라 본 차내) load(장전수 26장) auto(자동장전 26장) guns(포신 비교) rear(뒤쪽 배기) eng(디젤·가스터빈 24장 반복)
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_tank3.py 샷,샷 out/px3_md97 [장번호,…]   (px_md91도 tank()·yard 부품을 돌려씀)"""
from assets_px_people import *
import assets_px_lib as LB, assets_px_fast as F
from px_tank_mat import TM
S.M.update(LB.SC.M); S.M.update({k: c for k, (c, _) in TM.items()}); m = S.m
prod = rod                                                              # 사람 부품의 rod 보관
_mt, _lk, _C, _N = F.mt, F.link, {}, [0]
def _mat(c):                                                            # 재질·이름을 새로 만들지 않게(부품 수천 개일 때 빌드가 몇 배 빨라짐)
    if not isinstance(c, str): return _mt(c)
    try: _C[c].name
    except (KeyError, ReferenceError): _C[c] = _mt(c)
    return _C[c]
def _link(name, *a, **k): _N[0] += 1; return _lk(f"{name}~{_N[0]}", *a, **k)
F.mt, F.link = _mat, _link; F.use(globals()); link = F.link; tube = LB.tube
def empty(name, loc, parent=None):
    o = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(o); o.location = loc; o.parent = parent; return o
def lathe(name, P, c, par=None, n=20, a0=0.0, a1=360.0, caps=True):
    """X축 돌림체(부모 기준 좌표). a0~a1만 남기면 잘린 통"""
    full = a1 - a0 >= 360; k = n if full else n + 1; v = [(x, q * math.cos(R(a0 + (a1 - a0) * j / n)), q * math.sin(R(a0 + (a1 - a0) * j / n))) for x, q in P for j in range(k)]; f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(P) - 1) for j in range(n)]
    if full and caps: f += [tuple(range(k))[::-1], tuple(range((len(P) - 1) * k, len(P) * k))]
    return link(name, v, f, c, par=par, smooth="side")
def turned(fn, *a, **k):
    """만든 것 전체를 반대쪽(-Y)으로 돌려 놓기"""
    b = set(bpy.data.objects); fn(*a, **k); bpy.context.view_layer.update(); Z = Matrix.Rotation(math.pi, 4, "Z"); new = [o for o in bpy.data.objects if o not in b]
    for o in new:
        if o.parent is None: o.matrix_world = Z @ o.matrix_world

def loft(name, lo, z0, hi, z1, c, par=None, z0s=None):
    """아래 다각형 lo[(x,y)]와 위 다각형 hi를 잇는 덩어리(기운 벽)"""
    n = len(lo); v = [(x, y, z0) for x, y in lo] + [(x, y, z1) for x, y in hi]; return link(name, v, [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], c, par=par)
def prof(name, P, y, th, c, par=None):
    """옆모습 다각형 P[(x,z)]를 폭 th로"""
    n = len(P); v = [(x, y - th / 2, z) for x, z in P] + [(x, y + th / 2, z) for x, z in P]; return link(name, v, [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], c, par=par)
def sym(P): return P + [(x, -y) for x, y in P[::-1]]
def bolts(pts, par, s=.045, c="steel"):
    for i, p in enumerate(pts): box(f"bolt{i}", p, (s, s, s), c, par, bevel=0)

SPEC = dict(k2=dict(c="k2", L=7.5, w=3.6, n=6, wr=.35, cal=55), ab=dict(c="ab", L=7.9, w=3.66, n=7, wr=.32, cal=44), leo=dict(c="leo", L=7.7, w=3.7, n=7, wr=.33, cal=55))
def track(name, par, L, yc, n, wr, sides=(-1, 1), body=None):
    """궤도 2줄: 바닥·앞뒤 경사·위로 감기는 띠 + 판마다 돌기 + 보기륜(테·구멍·축). 반환 dict(links, wheels)"""
    zt = 2 * wr + .30; a, b = L / 2 - .15, L / 2 - 1.05; path = [(-b, .05), (b, .05), (a, .52), (a - .12, zt - .06), (a - .5, zt), (-a + .5, zt), (-a + .1, zt - .10), (-a, .55)]
    P = [V((x, 0, z)) for x, z in path]; seg_ = [(P[i], P[(i + 1) % len(P)]) for i in range(len(P))]; tot = sum((q - p).length for p, q in seg_); N = int(tot / .19); wh = []; lk = []
    def at(s):
        s %= tot
        for p, q in seg_:
            l = (q - p).length
            if s <= l: d = (q - p) / l; return p + d * s, math.atan2(-d.z, d.x)
            s -= l
        return P[0], 0
    for sd in sides:
        for i in range(N): o = box(f"{name}lk{sd}{i}", (0, 0, 0), (.165, .60, .07), "trk", par, bevel=0); g = box(f"{name}pd{sd}{i}", (0, 0, -.045), (.09, .50, .04), "rub", o, bevel=0); lk.append((o, i * tot / N, sd * yc))
        for i in range(n):
            x = -b - .05 + i * (2 * b + .1) / (n - 1); w = empty(f"{name}w{sd}{i}", (x, sd * yc, wr + .09)); w.parent = par; wh.append(w)
            for yy in (-.17, .17): cyl("tire", (0, yy, 0), wr, .15, "rub", "Y", w, 20); cyl("rim", (0, yy + sd * .02, 0), wr * .74, .15, body, "Y", w, 16)
            cyl("hub", (0, sd * .27, 0), wr * .30, .10, "steel", "Y", w, 8); [cyl("nut", (math.cos(q * 1.047) * wr * .52, sd * .262, math.sin(q * 1.047) * wr * .52), .032, .04, "rub", "Y", w, 6) for q in range(6)]
        for x, r, z in ((a - .30, wr * .80, .62), (-a + .32, wr * .86, .60)):
            w = empty(f"{name}s{sd}{x:.0f}", (x, sd * yc, z)); w.parent = par; wh.append(w); cyl("spr", (0, sd * .10, 0), r, .34, body, "Y", w, 14); cyl("spr2", (0, sd * .29, 0), r * .55, .05, "steel", "Y", w, 10); [box("tooth", (math.cos(q * .7854) * r, sd * .22, math.sin(q * .7854) * r), (.09, .10, .09), "steel", w, bevel=0) for q in range(8)]
    wz = [w.location.z for w in wh]
    def roll(d, h=None, pit=0.0, hv=0.0):
        """d=굴러간 거리. h(x)=땅 높이(바퀴·바닥 궤도가 따라감), pit·hv=차체 기울기·높이(위쪽 궤도·앞뒤 바퀴가 따라감)"""
        up = lambda x: hv - math.sin(pit) * x
        for o, s0, y in lk: p, an = at(s0 - d); k = max(0, min(1, (p.z - .05) / .5)); o.location = (p.x, y, p.z + ((h(p.x) * (1 - k) + up(p.x) * k) if h else 0)); o.rotation_euler[1] = an
        for w, z0 in zip(wh, wz): w.rotation_euler[1] = d / wr; w.location.z = z0 + ((h(w.location.x) if z0 < .5 else up(w.location.x)) if h else 0)
    roll(0); return roll
def gun(name, par, L, c, x0=0.0, thin=.105, evac=.42, sleeve=5):
    """포신(열 덮개·배연기·포구 기준 센서). x0=포미 쪽 끝"""
    lathe(name + "t", [(x0, .15), (x0 + L * .32, .145), (x0 + L * .34, .128), (x0 + L * .62, .12), (x0 + L * .98, thin), (x0 + L * .98 + .001, .125), (x0 + L, .125)], c, par, 18); cyl(name + "h", (x0 + L + .002, 0, 0), .062, .012, "rub", "X", par, 14)
    if evac: lathe(name + "e", [(x0 + L * evac, .13), (x0 + L * evac + .10, .185), (x0 + L * evac + .72, .185), (x0 + L * evac + .84, .13)], c, par, 18)
    for i in range(sleeve): q = x0 + L * (.26 + .70 * i / (sleeve - 1)); cyl(name + f"r{i}", (q, 0, 0), .142 - .02 * i / sleeve, .055, "rub", "X", par, 18)
    box(name + "mrs", (x0 + L - .16, 0, .15), (.16, .10, .07), "steel", par, bevel=0)
def hatch(p, r, par, c, lid=True): cyl("hr", p, r * 1.16, .10, "rub", "Z", par, 20); cyl("hl", (p[0], p[1], p[2] + .06), r, .09, c, "Z", par, 20); box("hh", (p[0], p[1], p[2] + .13), (r * .9, .06, .05), "steel", par, bevel=0)
def smokes(par, x, y, z, s, n=4, tilt=0.0):
    box("smb", (x, y, z), (.52, .14, .16), "rub", par, (0, 0, s * R(18)))
    for i in range(n): lathe("smt", [(0, .062), (.34, .062)], "steel", (e := empty("sme", (x - .20 + i * .14, y + s * .08, z + .05))), 10); e.parent = par; e.rotation_euler = (0, R(-32), s * R(42))
def mg(p, par, yaw=0.0):
    e = empty("mg", p); e.parent = par; e.rotation_euler[2] = yaw; cyl("ped", (0, 0, -.12), .05, .30, "rub", "Z", e, 8); box("rec", (0, 0, .08), (.62, .11, .15), "rub", e, bevel=.01); cyl("brl", (.72, 0, .10), .026, .95, "rub", "X", e, 8); cyl("bj", (.45, 0, .10), .045, .42, "steel", "X", e, 8); box("am", (-.02, .17, .04), (.26, .20, .20), "k2", e, bevel=.01); return e

def tank(kind, loc=(0, 0, 0), yaw=0.0):
    """→ dict(root, body, tur, gun, roll(d), muz)"""
    q = SPEC[kind]; c, L_, w, wr = q["c"], q["L"], q["w"], q["wr"]; root = empty(kind, (0, 0, 0)); yc = w / 2 - .33; zt = 2 * wr + .30; roll = track(kind, root, L_, yc, q["n"], wr, body=c)
    body = empty("body", (0, 0, 0)); body.parent = root; a = L_ / 2; zd = 1.42 if kind != "k2" else 1.36; hw = w / 2
    front = dict(k2=[(a - .55, .42), (a + .02, .82), (a - .02, .98), (a - 1.55, zd), (-a + .05, zd + .06), (-a + .02, .62), (-a + .4, .42)], ab=[(a - .75, .42), (a + .05, .92), (a - .02, 1.06), (a - 1.9, zd + .02), (-a + .02, zd + .10), (-a + .05, .60), (-a + .3, .42)], leo=[(a - .7, .42), (a + .02, .94), (a - .06, 1.10), (a - 1.75, zd + .03), (-a + .1, zd + .08), (-a, .62), (-a + .3, .42)])[kind]
    prof("hull", front, 0, w - 1.36, c, body); top = [p for p in front if p[1] > .9]
    prof("spon", [(a - .12, zt + .12), (a - .10, zt + .20)] + [p for p in front if p[1] >= zd - .05] + [(-a + .08, zt + .12)], 0, w, c, body)
    for s in (-1, 1):                                                       # 옆치마(판마다 이음새·볼트·손잡이)
        n = 6 if kind == "ab" else 7; x0, x1 = -a + .22, a - .30; pw = (x1 - x0) / n; heavy = {"leo": 3, "k2": 2, "ab": 2}[kind]
        for i in range(n):
            x = x0 + pw * (i + .5); hv = i >= n - heavy; th = .13 if hv else .05; zl = {"k2": .62, "ab": .66, "leo": .60}[kind] + (.0 if hv else .06); y = s * (hw + th / 2)
            box("skt", (x, y, (zl + zt + .22) / 2), (pw - .035, th, zt + .22 - zl), c, body, bevel=.02); bolts([(x + e * pw * .36, y + s * th * .55, zt + .10) for e in (-1, 1)] + [(x + e * pw * .36, y + s * th * .55, zl + .12) for e in (-1, 1)], body, .05)
            if not hv: box("skr", (x, y + s * .03, (zl + zt + .2) / 2), (.05, .03, zt - zl), "rub", body, bevel=0)
        box("fend", (a - .22, s * yc, zt + .16), (.62, .66, .05), c, body, (0, R(14), 0)); box("flap", (a + .02, s * yc, zt - .02), (.04, .60, .32), "rub", body, (0, R(-10), 0), 0)
        box("lampb", (a - .30, s * (hw - .52), zt + .34 if kind != "k2" else zt + .30), (.16, .36, .20), c, body, bevel=.02); cyl("lamp", (a - .21, s * (hw - .46), zt + .34 if kind != "k2" else zt + .30), .075, .04, "lampo", "X", body, 12); cyl("lamp2", (a - .21, s * (hw - .62), zt + .33 if kind != "k2" else zt + .30), .05, .04, "steel", "X", body, 10)
        torus("hook", (a + .02, s * .78, .80), .10, .032, "steel", body, (R(90), 0, 0)); tube("cable", [(-a + .3, s * (hw - .22), zd + .15), (-a + 1.6, s * (hw - .15), zd + .12), (-.4, s * (hw - .20), zd + .13)], .032, "steel", body)
        for i in range(3): box("tool", (-1.1 + i * .62, s * (hw - .30), zd + .12), (.5, .05 + .03 * i, .06), ("trk", "rub", "steel")[i], body, bevel=0)
        box("tb", (-2.55, s * (hw - .24), zd + .19), (.9, .42, .24), c, body); bolts([(-2.9 + i * .35, s * (hw - .03), zd + .22) for i in range(3)], body, .05)
    for i in range(4): box("wave", (a - .62 - .22 * i, 0, zd - .24 + .055 * i + .06), (.05, w - 1.7, .06), c, body, (0, R(15), 0), 0)
    for y in (-.5, 0, .5): box("peri", (a - 1.72, y * .5, zd + .09), (.13, .20, .10), "glass", body, bevel=0)
    cyl("dh", (a - 2.0, 0, zd + .05), .33, .07, c, "Z", body, 20)
    for i in range(9): box("deckg", (-a + .55 + i * .20, 0, zd + .115), (.09, w - 1.5, .05), "rub", body, bevel=0)
    rear(kind, body, a, w, zd)
    tz = zd + .10; tur = empty("tur", (0, 0, tz)); tur.parent = body; cyl("ring", (-.2, 0, .02), 1.22, .12, "rub", "Z", tur, 28)
    g = empty("gun", (0, 0, 0)); g.parent = tur; gl = .120 * q["cal"]
    if kind == "k2":                                                        # 각진 쐐기: 위에서 보면 화살촉, 옆은 수직에 가까운 모서리
        loft("tb", sym([(1.05, 1.42), (-1.9, 1.48)]), .08, sym([(.90, 1.22), (-1.95, 1.30)]), .92, c, tur); g.location = (1.35, 0, .46)
        for s in (-1, 1): loft(f"wd{s}", [(2.55, s * .36), (1.02, s * .36), (.55, s * 1.60), (1.10, s * 1.60)][::s], .10, [(2.02, s * .36), (1.0, s * .36), (.5, s * 1.36), (.84, s * 1.36)][::s], .88, c, tur); box("wl", (1.72, s * 1.02, .50), (.05, .05, .74), "rub", tur, (0, 0, 0), 0); bolts([(2.0 - i * .36, s * (.72 + i * .29), .30) for i in range(3)], tur, .06)
        for s in (-1, 1):
            loft(f"sd{s}", [(.45, s * 1.50), (-1.85, s * 1.50), (-1.85, s * 1.72), (.45, s * 1.68)][::s], .14, [(.42, s * 1.32), (-1.85, s * 1.32), (-1.85, s * 1.56), (.38, s * 1.52)][::s], .80, c, tur)
            for i in range(3): box("sdj", (-.18 - i * .58, s * 1.66, .47), (.03, .12, .62), "rub", tur, (s * R(-13), 0, 0), 0)
            smokes(tur, .10, s * 1.62, .86, s, 4); box("lws", (.62, s * 1.12, .99), (.16, .16, .14), "steel", tur)
        box("bus", (-2.55, 0, .50), (1.25, 2.66, .74), c, tur, bevel=.05)
        for i in range(3): box("busp", (-2.55 + (i - 1) * .40, 0, .885), (.34, 2.3, .04), c, tur, bevel=.01)
        basket(tur, -3.42, 2.5, .28, .72); box("gps", (.55, .62, 1.10), (.72, .50, .38), c, tur, bevel=.04); box("gpsg", (.92, .62, 1.12), (.03, .36, .24), "glass", tur, bevel=0); cyl("cpsb", (-.35, -.66, 1.05), .25, .26, "rub", "Z", tur, 16); box("cps", (-.35, -.66, 1.36), (.44, .42, .40), c, tur, bevel=.04); box("cpsg", (-.12, -.66, 1.38), (.03, .28, .24), "glass", tur, bevel=0)
        hatch((-.95, .62, .97), .36, tur, c); hatch((-1.05, -.66, .97), .36, tur, c); mg((-.75, .62, 1.28), tur); box("mant", (.42, 0, 0), (.95, .70, .52), c, g, bevel=.06); gun("bar", g, gl, c, -.95, evac=.40)
    elif kind == "ab":                                                      # 넓고 납작, 앞판이 비스듬히 뒤로 물러남 + 긴 뒤 선반
        loft("tb", sym([(1.95, .50), (1.35, 1.72), (-2.35, 1.72), (-2.75, 1.60)]), .04, sym([(1.05, .45), (.62, 1.44), (-2.35, 1.50), (-2.75, 1.42)]), .86, c, tur); g.location = (1.25, 0, .42)
        for s in (-1, 1):
            box("ck", (1.24, s * 1.03, .445), (.05, .05, .92), "rub", tur, (0, R(-46), s * R(-24)), 0)
            for i in range(5): box("sj", (.62 - i * .62, s * 1.625, .45), (.035, .03, .80), "rub", tur, (s * R(14), 0, 0), 0)
            bolts([(.3 - i * .62, s * 1.56, .74) for i in range(5)], tur, .055); smokes(tur, .55, s * 1.60, .72, s, 3); box("stow", (-1.35, s * 1.72, .52), (1.5, .26, .40), c, tur, bevel=.03); [box("stl", (-1.95 + i * .4, s * 1.86, .52), (.05, .03, .40), "rub", tur, bevel=0) for i in range(4)]
        for i in range(4): box("blow", (-1.85 + (i % 2) * .74 - .1, (-.55, .55)[i // 2], .885), (.62, .90, .04), c, tur, bevel=.01)
        basket(tur, -3.25, 3.1, .16, .82, .85); box("gps", (.30, -.86, 1.05), (.82, .62, .42), c, tur, bevel=.04); box("gpsg", (.72, -.86, 1.08), (.03, .44, .26), "glass", tur, bevel=0); cyl("citv", (.10, .82, 1.05), .24, .42, c, "Z", tur, 16); box("citvg", (.31, .82, 1.10), (.06, .26, .18), "glass", tur, bevel=0)
        hatch((-.75, -.80, .93), .42, tur, c); hatch((-.80, .82, .93), .40, tur, c); e = mg((-.50, -.80, 1.40), tur); box("crw", (-.05, .0, .30), (.30, .28, .24), "steel", e, bevel=.02); mg((-.55, .86, 1.10), tur, R(12)); [box("cup", (-.75 + .52 * math.cos(q * .785), -.80 + .52 * math.sin(q * .785), 1.03), (.16, .16, .13), "glass", tur, (0, 0, q * .785), 0) for q in range(8)]
        box("mant", (.50, 0, 0), (.80, .92, .60), c, g, bevel=.08); gun("bar", g, gl, c, -.55, evac=.48)
    else:                                                                   # 상자 포탑 + 앞뒤로 뾰족한 화살촉 덧장갑(옆에서 봐도 부리 모양)
        loft("tb", sym([(1.25, 1.42), (-2.35, 1.42)]), .05, sym([(1.05, 1.30), (-2.35, 1.34)]), .90, c, tur); g.location = (1.45, 0, .44)
        for s in (-1, 1):                                                   # 부리: 가운데 높이에서 가장 앞으로
            tip, k0, k1 = (2.75, s * .42, .42), (1.0, s * .42, .95), (1.05, s * .42, .06); T, B0, B1 = (1.05, s * 1.62, .44), (.55, s * 1.40, .93), (.62, s * 1.42, .06); link(f"bk{s}", [tip, k0, k1, T, B0, B1, (.2, s * 1.60, .44)], [(0, 1, 4, 3), (0, 3, 5, 2), (0, 2, 1), (1, 2, 5, 4), (3, 4, 6), (3, 6, 5), (4, 5, 6)], c, par=tur)
            box("bkl", (1.9, s * 1.0, .45), (2.05, .04, .04), "rub", tur, (0, 0, s * R(-35.5)), 0); bolts([(2.0 - i * .36, s * (.60 + i * .27), .62 - .0 * i) for i in range(4)], tur, .065)
            box("sdp", (-.85, s * 1.50, .48), (1.9, .16, .66), c, tur, bevel=.04); [box("sdj", (-.35 - i * .6, s * 1.59, .48), (.03, .03, .62), "rub", tur, bevel=0) for i in range(3)]; smokes(tur, -1.70, s * 1.62, .62, s, 4)
        basket(tur, -2.75, 2.7, .10, .84, .7); box("gps", (.62, -.62, 1.10), (.62, .56, .36), c, tur, bevel=.04); box("gpsg", (.94, -.62, 1.12), (.03, .40, .22), "glass", tur, bevel=0); cyl("perib", (-.45, .10, 1.12), .22, .40, c, "Z", tur, 16); box("perih", (-.45, .10, 1.46), (.40, .40, .34), c, tur, bevel=.05); box("perig", (-.24, .10, 1.48), (.03, .26, .20), "glass", tur, bevel=0)
        hatch((-.95, -.62, .95), .38, tur, c); hatch((-.95, .68, .95), .38, tur, c); mg((-.70, .68, 1.22), tur); box("mant", (.40, 0, 0), (.75, .78, .56), c, g, bevel=.06); gun("bar", g, gl, c, -.75, evac=.44)
    for s in (-1, 1): rod("ant", (-2.2, s * 1.05, .95), (-2.5, s * 1.12, 3.0), .016, "rub", tur, .008, 6); cyl("antb", (-2.2, s * 1.05, .98), .06, .16, "steel", "Z", tur, 8)
    muz = empty("muz", (gl - {"k2": .95, "ab": .55, "leo": .75}[kind], 0, 0)); muz.parent = g; root.location = loc; root.rotation_euler[2] = yaw; return dict(root=root, body=body, tur=tur, gun=g, roll=roll, muz=muz, kind=kind)
def basket(par, x, w, z0, z1, d=.5):
    for z in (z0, (z0 + z1) / 2, z1): [box("bs", (x - d / 2, y, z), (.03, w, .035), "rub", par, bevel=0) if 0 else None for y in ()]; tube("bk", [(x + d / 2, -w / 2, z), (x - d / 2, -w / 2, z), (x - d / 2, w / 2, z), (x + d / 2, w / 2, z)], .022, "rub", par)
    for i in range(9): y = -w / 2 + i * w / 8; rod("bv", (x - d / 2, y, z0), (x - d / 2, y, z1), .018, "rub", par, verts=6)
    for i, (y, c) in enumerate(((-.8, "bag"), (.05, "k2"), (.85, "bag"))): cyl("roll", (x - .02, y * w / 2.7, z0 + .26), .20, w * .27, c, "Y", par, 14)
def rear(kind, body, a, w, zd):
    x = -a - .02
    if kind == "ab":                                                        # 뒤쪽을 거의 채운 배기 격자(가스터빈)
        box("exf", (x, 0, 1.08), (.10, 2.30, .62), "ab", body, bevel=.02)
        for j in range(3):
            for i in range(7): box("exl", (x - .06, -.74 + j * .74, .84 + i * .08), (.06, .64, .035), "rub" if j != 1 else "hot", body, (0, R(35), 0), 0)
        for s in (-1, 1): box("tl", (x - .05, s * 1.45, 1.22), (.08, .30, .16), "boxr", body, bevel=.01)
    else:
        for s in (-1, 1):
            box("exf", (x, s * .92, 1.05), (.10, .66, .50), kind if kind != "leo" else "leo", body, bevel=.02); [box("exl", (x - .06, s * .92, .88 + i * .085), (.05, .56, .035), "rub", body, (0, R(35), 0), 0) for i in range(5)]; box("tl", (x - .05, s * 1.45, 1.20), (.08, .28, .15), "boxr", body, bevel=.01)
        box("tel", (x - .04, 0, 1.0), (.12, .50, .40), "steel", body, bevel=.02)
    for s in (-1, 1): torus("rh", (x - .10, s * .55, .62), .11, .035, "steel", body, (R(90), 0, 0))

# ---------------- 노을 정비장 ----------------
def yard(hangar=True, y0=24.0, xs=0.0):
    link("apron", [(-220, -40, 0), (220, -40, 0), (220, 300, 0), (-220, 300, 0)], [(0, 1, 2, 3)], "apron")
    for i in range(-14, 15): box("jx", (i * 5.0 + 1.3, -6, .004), (.07, 32, .01), "seam", None, bevel=0)
    for i in range(-5, 3): box("jy", (0, i * 5.0 - 1.8, .004), (160, .07, .01), "seam", None, bevel=0)
    if not hangar: return
    for k, x0 in enumerate((-17.5, 8.0)):                                   # 격납고 2동: 골판 아치 지붕 + 열린 문 + 안쪽 등
        x0 += xs; W_, D_, H1, H2 = 22.0, 26.0, 7.0, 10.6; P = [(0, 0), (0, H1)] + [(W_ / 2 - W_ / 2 * math.cos(q * math.pi / 14), H1 + (H2 - H1) * math.sin(q * math.pi / 14)) for q in range(1, 14)] + [(W_, H1), (W_, 0)]; n = len(P)
        v = [(x0 + x, y0, z) for x, z in P] + [(x0 + x, y0 + D_, z) for x, z in P]; link("hsh", v, [(i, i + 1, i + 1 + n, i + n) for i in range(n - 1)] + [tuple(range(n, 2 * n))], "wallm")
        for i in range(1, n - 2): p, q = P[i], P[i + 1]; [rod("rib", (x0 + p[0], y0 + .1 + j * 4.2, p[1] + .10), (x0 + q[0], y0 + .1 + j * 4.2, q[1] + .10), .14, "wallm", None, verts=6) for j in range(6)]
        dw = 7.6; link("fac", [(x0 + x, y0 - .05, z) for x, z in P[1:-1]], [tuple(range(n - 2))], "wallm")
        for s, xa in ((0, x0), (1, x0 + W_ - 3.4)): box("jamb", (xa + 1.7, y0 - .05, H1 / 2), (3.4, .3, H1), "wallm", None, bevel=0)
        for q in range(4): xd = x0 + 3.4 + (q % 2) * 1.6 if q < 2 else x0 + W_ - 3.4 - 1.6 * (q - 1); box("door", (xd + .8, y0 - .35 - (q % 2) * .18, 3.3), (1.75, .14, 6.6), "leo", None, bevel=.02); [box("dr", (xd + .1 + j * .36, y0 - .46 - (q % 2) * .18, 3.3), (.07, .06, 6.4), "wallm", None, bevel=0) for j in range(5)]; box("dw", (xd + .8, y0 - .46 - (q % 2) * .18, 5.0), (1.0, .05, .7), "lampo", None, bevel=0)
        box("rail", (x0 + W_ / 2, y0 - .5, 6.75), (W_ - 2, .5, .3), "steel", None, bevel=.02); [box("truss", (x0 + W_ / 2, y0 + 3 + 6 * j, H1 - .2), (W_, .25, .35), "steel", None, bevel=0) for j in range(4)]
        for i in range(4): box("hl", (x0 + 5.2 + i * 3.9, y0 + 5, 6.2), (2.0, .5, .22), "lampo", None, bevel=0); cyl("fl", (x0 + 2.0 + i * 6, y0 - .55, 7.45), .26, .3, "lampo", "Y", None, 12)
        [box("shelf", (x0 + 4 + i * 3.5, y0 + 17, 1.3), (2.6, 1, 2.6), ("bag", "boxr", "steel", "wood")[i], None) for i in range(4)]; box("sno", (x0 + W_ / 2, y0 - .15, 8.9), (3.2, .1, 1.1), "cream", None, bevel=.02)
    for x in (-24.5, 6.2, 31.0): rod("mast", (x + xs, y0 - 2, 0), (x + xs, y0 - 2, 13), .15, "steel", None, .09, 8); box("mh", (x + xs, y0 - 2.2, 13.2), (1.6, .35, .7), "rub"); [box("ml", (x + xs - .5 + .5 * i, y0 - 2.4, 13.2), (.36, .06, .5), "lampo", None, bevel=0) for i in range(3)]
def drums(x, y, n=3, seed=1):
    rn = random.Random(seed)
    for i in range(n): px_, py = x + (i % 3) * .66 + rn.uniform(-.05, .05), y + (i // 3) * .6; c = ("boxr", "leo", "k2")[(i + seed) % 3]; cyl("dm", (px_, py, .44), .29, .88, c, "Z", None, 18); [cyl("dr", (px_, py, z), .305, .04, c, "Z", None, 18) for z in (.03, .30, .58, .86)]; cyl("dc", (px_ + .1, py, .90), .05, .04, "steel", "Z", None, 8)
def crate(x, y, z, w, d, h, c="wood", yaw=0.0):
    e = empty("cr", (x, y, z)); e.rotation_euler[2] = yaw; box("cb", (0, 0, h / 2), (w, d, h), c, e, bevel=.02)
    for i in range(3): box("cs", (0, -d / 2 - .015, h * (.18 + .32 * i)), (w * 1.02, .03, h * .24), c, e, bevel=.01)
    for s in (-1, 1): box("cc", (s * w * .42, -d / 2 - .04, h / 2), (w * .09, .03, h), "trk", e, bevel=0); box("ch", (s * w * .515, 0, h * .7), (.03, d * .4, .05), "steel", e, bevel=0)
def chock(x, y): prof("chk", [(x, 0), (x + .34, 0), (x + .06, .26)], y, .30, "mustard")

HZ = lambda cam: V(cam[0]) + (lambda d: V((d.x, d.y, 0)).normalized() * 9000)(V(cam[1]) - V(cam[0]))
def shot(cam, a, **k): return dict(cam=cam, a=dict(a, hz=HZ(cam)), **k)
W0 = lambda o: o.matrix_world.translation.copy()
def s_line():
    yard(xs=-1.6, y0=22); P0 = ((-.2, -.6), (-4.7, 6.6), (4.4, 6.8)); YW = (R(-66), R(-54), R(-74)); T = [tank(n, (*P0[j], 0), YW[j]) for j, n in enumerate(("k2", "ab", "leo"))]; crate(4.4, .4, 0, 1.2, .8, .7, yaw=-.3); crate(4.5, .5, .7, .8, .5, .4, "k2", .1); drums(-5.6, .6, 4, 1); props(-3.4, -6.6)
    def an(i):
        u = i / 24
        for j, k in enumerate(T):
            d = (1.5, 1.0, 1.0)[j] * (-(1 - u) ** 2); f = YW[j]; k["root"].location = (P0[j][0] + d * math.cos(f), P0[j][1] + d * math.sin(f), 0); k["roll"](d); k["body"].rotation_euler[1] = R(.8) * math.sin(u * 9 + j) * (1 - u); k["gun"].rotation_euler[1] = -R(5 + 3 * math.sin(6.283 * u + j * 1.4)); k["tur"].rotation_euler[2] = R(4 + 3 * math.sin(6.283 * u + j))
        bpy.context.view_layer.update(); return dict(a={**{f"m{j}": W0(k["muz"]) for j, k in enumerate(T)}, **{f"t{j}": W0(k["tur"]) + V((0, 0, 1.2)) for j, k in enumerate(T)}, **{f"g{j}": W0(k["root"]) for j, k in enumerate(T)}})
    return shot(((.2, -14.2, 5.0), (.1, 0, 2.75), 26), {}, n=24, anim=an)
def props(x, y):
    """앞쪽 바닥: 공구 상자·호스·고깔·걸레(빈 바닥 막기)"""
    e = empty("pp", (x, y, 0)); e.rotation_euler[2] = .35; box("tb", (0, 0, .17), (.62, .34, .30), "boxr", e, bevel=.02); box("tl", (0, 0, .345), (.64, .36, .05), "boxr", e); tube("th", [(-.18, 0, .36), (-.18, 0, .47), (.18, 0, .47), (.18, 0, .36)], .018, "steel", e); [box("tc", (d * .2, -.175, .24), (.06, .02, .09), "steel", e, bevel=0) for d in (-1, 1)]
    tube("hs", [(x + 1.0 + .55 * math.cos(q * .5) * (1 + q * .012) + q * .035, y + .5 + .34 * math.sin(q * .5), .05 + .002 * q) for q in range(46)], .038, "rub", None)
    for i, (a, b) in enumerate(((x + 4.4, y + .9), (x + 5.4, y + 2.4))): cyl("cn", (a, b, .32), .17, .60, "boxr", "Z", None, 14, .035); cyl("cn2", (a, b, .36), .125, .12, "cream", "Z", None, 14, .10); box("cn3", (a, b, .03), (.42, .42, .05), "rub", None, bevel=.01)
    for i in range(3): rod("wr", (x + 2.7 + i * .18, y + .2 + i * .06, .03), (x + 3.1 + i * .2, y + .55, .03), .025, "steel")
def hero(kind, cam, seed):
    def f():
        yard(xs=(0, -8, 6)[seed], y0=22); k = tank(kind); drums(-3.5, 4.4, 4, seed + 1); crate(1.2, 5.0, 0, 1.4, .8, .8, yaw=.2); props(2.0 + .3 * seed, -4.4)
        def an(i):
            d = -1.3 + 1.5 * i / 15; k["root"].location.x = d; k["roll"](d); k["body"].rotation_euler[1] = R(.8) * math.sin(i * 1.1); k["tur"].rotation_euler[2] = R(-10 + 8 * i / 15); k["gun"].rotation_euler[1] = -R(1 + 5 * i / 15); bpy.context.view_layer.update(); return dict(a=dict(muz=W0(k["muz"]), tur=W0(k["tur"]) + V((0, 0, .5))))
        return shot(cam, {}, n=16, anim=an)
    return f
def s_front():
    yard(y0=17, xs=-2.3); props(-2.6, -9.2); T = [tank(n, (x, 0, 0), R(-90)) for n, x in (("k2", -4.4), ("ab", 0), ("leo", 4.4))]
    def an(i):
        for j, k in enumerate(T): k["gun"].rotation_euler[1] = -R(1 + 9 * ease(i / 11 - .2 * j)); k["body"].rotation_euler[1] = R(.4) * math.sin(i * 1.4 + j)
        bpy.context.view_layer.update(); return dict(a={**{f"m{j}": W0(k["muz"]) for j, k in enumerate(T)}, **{f"g{j}": W0(k["root"]) + V((0, -3.9, 0)) for j, k in enumerate(T)}})
    return shot(((0, -18.4, 3.8), (0, 0, 3.0), 23), {}, n=16, anim=an)
def s_rear():
    yard(xs=9, y0=20); props(-6.6, -4.6); k = tank("ab", (0, 0, 0)); drums(5, 6, 4, 2); crate(4.2, 4.6, 0, 1.3, .8, .7); k["gun"].rotation_euler[1] = -R(4)
    def an(i): d = .9 * i / 15; k["root"].location.x = d; k["roll"](d); bpy.context.view_layer.update(); return dict(a=dict(ex=V((-3.98 + d, 0, 1.1)), tur=W0(k["tur"])))
    return shot(((-9.4, -4.9, 2.3), (-2.2, .1, 2.0), 27), {}, n=16, anim=an)

# ---------------- 잘라 본 차내(왼쪽 벽을 떼고 봄, 앞이 화면 왼쪽) ----------------
def inset(P, d):
    n = len(P); ar = sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n)); s = 1 if ar > 0 else -1; o = []
    for i in range(n):
        a, b, c = (V((*P[j % n], 0)) for j in (i - 1, i, i + 1)); u, w = (b - a).normalized(), (c - b).normalized(); n1, n2 = V((-u.y, u.x, 0)) * s, V((-w.y, w.x, 0)) * s; k = (n1 + n2); k = k / max(.35, k.dot(n1)); o.append((b.x + k.x * d, b.y + k.y * d))
    return o
def shell(P, c, y0=-1.45, y1=1.15, th=.13):
    """단면 껍데기: 바깥은 차체색, 안벽은 밝은 실내색, 잘린 면은 단면색"""
    Q = inset(P, th); n = len(P); v = [(x, y, z) for y in (y1, y0) for x, z in P] + [(x, y, z) for y in (y1, y0) for x, z in Q]; j = lambda i: (i + 1) % n
    link("so", v, [(i, j(i), j(i) + n, i + n) for i in range(n)], c); link("si", v, [(2 * n + i, 2 * n + j(i), 3 * n + j(i), 3 * n + i) for i in range(n)], "intr"); link("sc", v, [(i, j(i), 2 * n + j(i), 2 * n + i) for i in range(n)], "cutm"); link("sb", [(x, y0 + .02, z) for x, z in P], [tuple(range(n))], "intr"); return Q
AB = [(-3.7, .45), (2.9, .45), (3.85, .98), (3.75, 1.12), (2.1, 1.48), (1.95, 1.52), (1.05, 2.50), (-2.35, 2.54), (-3.35, 2.50), (-3.35, 1.72), (-2.1, 1.60), (-3.95, 1.55), (-3.95, .9)]
KB = [(-3.55, .45), (2.8, .45), (3.72, .86), (3.70, 1.0), (2.35, 1.44), (2.75, 1.60), (2.1, 2.46), (-2.0, 2.50), (-3.20, 2.44), (-3.20, 1.66), (-2.0, 1.56), (-3.7, 1.50), (-3.72, .9)]
def round_(par=None, c="brass", name="rd"):
    """120mm 포탄(개략): 탄피 바닥 + 통 + 뾰족한 앞. +X가 앞, 길이 약 1m"""
    e = empty(name, (0, 0, 0)); e.parent = par; lathe(name + "b", [(-.52, .085), (-.42, .085), (-.42, .078)], "steel", e, 16); lathe(name + "c", [(-.42, .078), (.16, .078), (.20, .060)], c, e, 16); lathe(name + "t", [(.20, .058), (.30, .050), (.48, .008)], "boxr", e, 16); cyl(name + "r", (-.05, 0, 0), .081, .03, "rub", "X", e, 16); return e
def breech(par, x, z):
    """포미: 큰 쇳덩이 + 내려가는 폐쇄기 + 받침·후퇴 가드. 반환: 폐쇄기"""
    e = empty("br", (x, 0, z)); e.parent = par; lathe("bt", [(.32, .16), (2.4, .15)], "steel", e, 18)
    for y in (-.19, .19): box("bs", (.12, y, 0), (.46, .16, .52), "steel", e, bevel=.03)
    box("bu", (.12, 0, .21), (.46, .30, .12), "steel", e, bevel=.02); box("bd", (.16, 0, -.21), (.38, .30, .10), "steel", e, bevel=.02); cyl("bh", (-.115, 0, 0), .10, .02, "rub", "X", e, 16); w = box("wdg", (-.02, 0, 0), (.13, .24, .30), "sec", e, bevel=.02)
    for y in (-.33, .33): rod("gd", (-.55, y, -.10), (.4, y, -.10), .022, "rub", e); rod("gd2", (-.55, y, -.10), (-.55, y, .16), .022, "rub", e); cyl("rec", (.75, y * .8, .20), .075, 1.0, "k2", "X", e, 12)
    box("crd", (.9, 0, -.12), (.9, .5, .10), "k2", e, bevel=.02); return w
def seat(x, y, z, c="web"):
    box("sb", (x, y, z), (.40, .42, .10), c, None, bevel=.03); box("sk", (x - .24, y, z + .34), (.10, .40, .60), c, None, (0, R(-10), 0), .03); cyl("sp", (x, y, z / 2 + .28), .05, max(.05, z - .55), "steel", "Z", None, 10)
def crew(name, x, y, zs, back=6, reach=.42, hz=.42, look=0, size=.75, nod=2, **k):
    """앉은 승무원. zs=엉덩이 높이"""
    p = pose(pel=(0, 0, .10), hip=(-back * .5, 0, 0), chest=(4, 0, 0), head=(nod, 0, look), hl=(reach, .16, hz), hr=(reach, -.16, hz), el=(-.4, .8, -.8), er=(-.4, -.8, -.8), gl=(1, 0, .1), gr=(1, 0, .1), fl=(.50, .13, -.28), fr=(.50, -.13, -.28), kl=(.4, .1, 1), kr=(.4, -.1, 1), **k); return person(name, p, dict(hat="helm", hatc="helm", top="uni", bot="uni2", size=size), ("vest",), T3(x, y, zs), res=.013)
def panels(x0, x1, y, z, seed, f=1):
    rn = random.Random(seed); x = x0
    while x < x1 - .2: w = rn.uniform(.24, .46); h = rn.uniform(.22, .40); zz = z + rn.uniform(-.05, .08); box("pn", (x + w / 2, y, zz), (w, .16, h), rn.choice(("leo", "k2", "wallm")), None, bevel=.015); [cyl("kb", (x + .06 + j * .09, y + f * .09, zz + h * .22), .024, .03, rn.choice(("steel", "boxr", "lampo", "rub")), "Y", None, 8) for j in range(int((w - .06) / .09))]; box("sc", (x + w * .45, y + f * .085, zz - h * .16), (w * .6, .02, h * .34), rn.choice(("glass", "rub", "screen")), None, bevel=0); x += w + .04
def inside(P, kind, ground=True, grip=False):
    c = "ab" if kind == "ab" else "k2"; Q = shell(P, c); box("flr", (.1, -.2, .62), (5.2, 2.3, .05), "steel", None, bevel=0); [box("tread", (-2.4 + i * .30, -.2, .65), (.05, 2.2, .02), "rub", None, bevel=0) for i in range(18)]
    box("bh", (-2.05, -.15, 1.05), (.10, 2.5, 1.0), c, None, bevel=0); panels(-1.7, 1.6, -1.28, 2.10, 3); panels(-1.7, 1.0, -1.28, 1.62, 4); [tube("cb", [(-1.9 + j * .1, -1.2, 2.36), (-.6, -1.18, 2.28 + .03 * j), (.6, -1.2, 2.34 - .02 * j), (1.2, -1.18, 2.05)], .018, ("boxr", "rub", "lampo")[j], None) for j in range(3)]
    for x in (-1.3, .1): box("dl", (x, -.3, 2.36), (.34, .18, .06), "lampo", None, bevel=.01)
    roll = track("far", empty("tr", (0, 0, 0)), 7.4, 1.35, 7 if kind == "ab" else 6, .33, (-1,), c)      # 저쪽 궤도만(이쪽은 잘라 냄)
    for i in range(7 if kind == "ab" else 6): cyl("tw", (-2.75 + i * (5.5 / (6 if kind == "ab" else 5)), .55, .42), .33, .16, "rub", "Y", None, 20); cyl("tw2", (-2.75 + i * (5.5 / (6 if kind == "ab" else 5)), .62, .42), .23, .08, c, "Y", None, 16); cyl("tw3", (-2.75 + i * (5.5 / (6 if kind == "ab" else 5)), .68, .42), .09, .05, "steel", "Y", None, 8)
    for i in range(38): box("tl", (-3.3 + i * .18, .55, .045), (.15, .5, .06), "trk", None, bevel=0)
    box("eng", (-2.95, -.1, 1.02), (1.35, 1.9, .62), "steel", None, bevel=.05); [cyl("ec", (-3.45 + i * .25, .5, 1.38), .09, .16, "hot" if kind == "ab" else "k2", "Z", None, 10) for i in range(5)]; tube("ep", [(-3.5, .9, .9), (-3.0, .95, 1.0), (-2.5, .9, .85), (-2.2, .9, 1.1)], .045, "boxr", None)
    if ground: turned(yard, xs=-3.0, y0=17); turned(drums, -5.0, 4.2, 4, 2); turned(crate, 4.6, 4.0, 0, 1.3, .8, .8); turned(props, -1.4, -3.2)
    dr = crew("drv", 2.15, -.15, .82, back=40, reach=.46, hz=.36, size=.62, nod=-6 if grip else 2, look=50 if grip else 0); seat(2.12, -.15, .74); box("dv", (2.86, -.15, 1.14), (.10, .7, .34), "leo", None, (0, R(-24), 0)); box("dvs", (2.80, -.15, 1.16), (.03, .5, .2), "screen", None, (0, R(-24), 0), 0); w_ = (V(dr["hl"]) + V(dr["hr"])) / 2 if grip else V((2.62, -.15, 1.10)); torus("whl", tuple(w_), .16, .022, "rub", None, (0, R(66), 0)); grip and tube("whp", [tuple(w_), tuple(w_ + V((.20, 0, -.10))), (2.80, -.15, .98)], .022, "steel", None)   # grip=핸들을 새 캐릭터 손에 맞춘다
CUTCAM = ((-.1, 11.3, 2.5), (-.05, 0, 2.25), 25); CUTSUN = dict(sun=(-.62, 1.0, .30), amb=.34)
def ammo(x=-2.72):
    for i in range(5):
        for j in range(3): r = round_(None, "brass", f"rk{i}{j}"); r.location = (x, -1.05 + i * .42, 1.92 + j * .21)
    box("rk", (-2.22, -.2, 2.36), (.08, 2.4, .05), "steel", None, bevel=0); [box("rkv", (-2.22, -1.26 + i * .42, 2.10), (.05, .04, .62), "steel", None, bevel=0) for i in range(6)]
BZ = 1.98
def s_cuta(only=None):
    inside(AB, "ab"); breech(None, .55, BZ); gun("bar", (g := empty("g", (1.3, 0, BZ))), 5.28, "ab", -.4, evac=.48); box("mn", (1.55, 0, BZ), (.8, .9, .6), "ab"); ammo()
    a = crew("gn", .15, -.62, .98, hz=.62); seat(.10, -.62, .92); b = crew("cm", -.80, -.55, 1.18, hz=.60, look=14); seat(-.86, -.55, 1.12); r = round_(None); r.location = (-1.06, .30, 1.60); step_(); ld = loader(-1.45, 0, r.location + V((.12, .09, -.05)), r.location + V((-.16, .09, -.03)))
    dr = V((2.05, -.1, 1.62)); return shot(CUTCAM, dict(p0=dr, p1=a["top"], p2=b["top"], p3=ld["top"], c=V((-.4, 0, 1.7)), rk=V((-2.75, .6, 2.1))), **CUTSUN)
LS = .80
def step_(): box("stp", (-1.25, .60, .83), (1.9, .56, .38), "steel", None, bevel=.02); [box("stt", (-2.1 + j * .28, .60, 1.025), (.05, .50, .02), "rub", None, bevel=0) for j in range(7)]
def loader(x, pel, hl, hr):
    """장전수(캐릭터 몸): 발판 위에 서서 두 손을 세계 좌표 hl·hr로"""
    from assets_px_doll import reach
    M = T3(x, .60, 1.02); return person("ld", reach(ldpose(0, pel=pel), M, hl, hr, LS), dict(hat="helm", hatc="helm", hand="glove", size=LS), ("vest",), M, res=.013)
def ldpose(u, hx=.44, hz=.98, pel=0.0):
    return pose(pel=(pel, 0, .84), hip=(10, 0, -4), chest=(12, 0, -6), head=(-12, 0, 0), fl=(pel * .6 + .18, .12, .09), fr=(pel * .3 - .16, -.12, .09), kl=(1, .1, .1), kr=(1, -.1, .1), hl=(hx + .16, .12, hz), hr=(hx - .22, -.10, hz), el=(-.3, 1, -.8), er=(-.5, -1, -.7), gl=(.4, -.9, .1), gr=(.9, .2, .1), pl=(0, .3, -1), pr=(-.2, -.2, -1), grip=.35)
def s_load():
    inside(AB, "ab"); w = breech(None, .55, BZ); gun("bar", (g := empty("g", (1.3, 0, BZ))), 5.28, "ab", -.4, evac=.48); box("mn", (1.55, 0, BZ), (.8, .9, .6), "ab"); ammo()
    crew("gn", .15, -.72, .98, hz=.62); seat(.10, -.72, .92); crew("cm", -.80, -.70, 1.18, hz=.60, look=14); seat(-.86, -.70, 1.12); r = round_(None); st = [[]]; step_()
    def an(i):
        u = i / 25; a = ease(u / .42); b = ease((u - .42) / .30); c = ease((u - .74) / .22); clear(st[0]); o0 = set(bpy.data.objects)
        x, y, z = -1.75 + .92 * a, .30 - .30 * a, 1.50 + (BZ - 1.50) * a; r.location = (x + 1.42 * b, y, z); r.rotation_euler = (0, R(-10 * (1 - a)), R(-16 * (1 - a))); r.hide_render = False
        for ch in r.children: ch.hide_render = b > .985
        px_ = -.62 * (1 - a) + .72 * b - .45 * c; p = V((x + 1.42 * b, y, z)); g = ease(b * 4); hl, hr = p + V((.12 - .66 * g, .09, -.05)), p + V((-.16 - .40 * g, .09, -.03)); re_ = V((-1.28 + px_ + .36, .60, 1.52)); hl, hr = hl.lerp(re_ + V((0, .16, 0)), c), hr.lerp(re_ - V((0, .16, 0)), c)
        loader(-1.28, px_, hl, hr); st[0] = [o for o in bpy.data.objects if o not in o0]; w.location.z = -.30 * (1 - ease((u - .72) / .10)); return dict(a=dict(rd=r.location.copy(), br=V((.45, 0, BZ))))
    return shot(((-1.2, 6.2, 2.4), (-.72, 0, 1.98), 29), dict(rk=V((-2.7, .6, 2.1))), n=26, anim=an, **CUTSUN)
def autol():
    """포탑 뒤 탄 상자: 줄줄이 누운 포탄이 사슬로 돌아 가운데로 오고 밀대가 민다(개략)"""
    box("mg", (-2.62, -.1, 1.78), (1.05, 2.3, .06), "k2", None, bevel=0); C_ = empty("cells", (-2.62, 0, 0))
    for i in range(9): e = empty(f"cl{i}", (0, 0, 0)); e.parent = C_; r = round_(e, "brass", f"ar{i}"); r.rotation_euler = (0, 0, 0); [box("cw", (0, .11 * s, -.02), (.9, .02, .16), "steel", e, bevel=0) for s in (-1, 1)]
    for s in (-.16, .16): box("ty", (-1.02, s, BZ - .12), (2.2, .05, .08), "steel", None, bevel=.01)
    for i in range(9): cyl("tr", (-2.0 + i * .24, 0, BZ - .13), .035, .30, "rub", "Y", None, 10)
    box("dr", (-2.06, 0, BZ), (.06, .52, .52), "lampo", None, bevel=.01); box("drh", (-2.02, 0, BZ), (.08, .34, .34), "rub", None, bevel=0); ram = empty("ram", (0, 0, 0)); box("rh", (0, 0, 0), (.08, .20, .18), "boxr", ram, bevel=.02); [box("rl", (-.12 - j * .13, 0, 0), (.11, .07, .09), "steel", ram, bevel=.01) for j in range(9)]; return C_, ram
def cells(C_, u):
    for i in range(9): e = C_.children[i]; q = i + u - 1; e.location = (0, .55 - .30 * q if q <= 6 else -1.25, BZ) if q >= 0 else (0, .85, BZ + .30 * q)
def k2in():
    inside(KB, "k2"); w = breech(None, .72, BZ + .02); gun("bar", (g := empty("g", (2.0, 0, BZ + .02))), 6.6, "k2", -.6, evac=.40); box("mn", (2.2, 0, BZ), (.8, .8, .56), "k2"); a = crew("gn", -.10, .66, .70, hz=.52, reach=.40); seat(-.15, .66, .66); b = crew("cm", -.75, -.70, 1.0, hz=.55, look=10); seat(-.8, -.70, .94); return w, a, b
def s_cutk():
    w, a, b = k2in(); C_, ram = autol(); cells(C_, 1.0); ram.location = (-2.9, 0, BZ); return shot(CUTCAM, dict(p0=V((2.05, -.1, 1.62)), p1=a["top"], p2=b["top"], al=V((-2.6, .5, 2.1)), c=V((-1.1, 0, 1.9))), **CUTSUN)
def s_auto():
    w, a, b = k2in(); C_, ram = autol(); r = round_(None)
    def an(i):
        u = i / 25; q = ease(u / .26); b = ease((u - .28) / .42); c = ease((u - .72) / .18); cells(C_, q); e = C_.children[2]; x = -2.62 + (.72 + .28 + 2.62) * b; r.location = (x, 0, BZ); gone = b > .985
        for ch in r.children: ch.hide_render = gone or q < 1
        for ch in e.children_recursive: ch.hide_render = q >= 1 and ch.parent.name.startswith("ar")
        ram.location = (max(-3.1, (x - .58)) if c <= 0 else (.42 * (1 - c) - 3.1 * c), 0, BZ); w.location.z = -.30 * (1 - ease((u - .74) / .10)); return dict(a=dict(rd=r.location.copy(), rm=ram.location.copy(), br=V((.62, 0, BZ)), mgz=V((-2.6, .6, 2.05))))
    return shot(((-1.7, 6.2, 2.5), (-1.3, 0, 2.02), 28), {}, n=26, anim=an, **CUTSUN)

# ---------------- 포신 비교·엔진 ----------------
def trestle(x, y, z):
    for s in (-1, 1): rod("tl", (x, y + s * .42, 0), (x, y + s * .10, z - .22), .045, "mustard", None, verts=8); rod("tl2", (x - .28, y + s * .42, .03), (x + .28, y + s * .42, .03), .04, "mustard", None, verts=8)
    box("tb", (x, y, z - .20), (.16, .46, .10), "wood", None, bevel=.02); box("ty", (x, y, .42), (.06, .62, .06), "mustard", None, bevel=0)
def workshop():
    link("fl", [(-12, -8, 0), (12, -8, 0), (12, 7, 0), (-12, 7, 0)], [(0, 1, 2, 3)], "apron"); link("wl", [(-12, 7, 0), (12, 7, 0), (12, 7, 9), (-12, 7, 9)], [(0, 1, 2, 3)], "wallm"); [box("wr", (-11.5 + i * .5, 6.95, 4.5), (.10, .10, 9), "wallm", None, bevel=0) for i in range(47)]
    [box("jx", (i * 2.0, 0, .004), (.04, 16, .01), "seam", None, bevel=0) for i in range(-6, 7)]; [box("jy", (0, -8 + i * 2.0, .004), (24, .04, .01), "seam", None, bevel=0) for i in range(8)]
    for x in (-5.2, 5.2): box("col", (x, 6.6, 4.5), (.45, .5, 9), "steel", None, bevel=.02); [box("cf", (x, 6.3, .5 + 1.2 * i), (.5, .06, .10), "boxr", None, bevel=0) for i in range(7)]
    for x in (-3.0, 0, 3.0): box("win", (x, 6.88, 5.2), (1.9, .1, 1.7), "lampo", None, bevel=0); [box("wm", (x + (j - 1) * .62, 6.8, 5.2), (.07, .08, 1.8), "rub", None, bevel=0) for j in range(3)]; box("wm2", (x, 6.8, 5.2), (2.0, .08, .07), "rub", None, bevel=0)
    box("bench", (-3.6, 6.1, .95), (2.8, .9, .12), "wood"); [box("bl", (-4.8 + i * 2.4, 6.1, .45), (.12, .8, .9), "steel") for i in range(2)]; box("tc", (3.6, 6.0, .75), (1.7, .8, 1.5), "boxr"); [box("td", (3.6, 5.57, .25 + .28 * i), (1.55, .05, .22), "boxr", None, bevel=.01) for i in range(5)]; [box("th", (3.6, 5.52, .30 + .28 * i), (.7, .04, .04), "steel", None, bevel=0) for i in range(5)]; box("pb", (-3.6, 6.85, 2.4), (2.8, .08, 1.5), "wood"); [rod("tw", (-4.7 + i * .32, 6.75, 2.0), (-4.65 + i * .32, 6.75, 2.5 + .08 * (i % 4)), .035, ("steel", "boxr")[i % 2]) for i in range(8)]; [cyl("bt", (-4.3 + i * .5, 6.0, 1.18), .12 + .03 * (i % 2), .36, ("leo", "boxr", "k2", "steel")[i % 4], "Z", None, 12) for i in range(4)]
def s_guns():
    workshop(); a = {}
    for n, y, z, L_, c in (("k", -.6, 1.02, 6.6, "k2"), ("a", 1.55, 1.75, 5.28, "ab")):
        e = empty("ge", (-3.3, y, z)); gun("bar" + n, e, L_, c, 0, evac=.40 if n == "k" else .48); lathe("bb" + n, [(-.30, .20), (.18, .20), (.22, .16)], "steel", e, 18); box("bx" + n, (-.10, 0, 0), (.42, .52, .44), "steel", e, bevel=.04); [trestle(-3.3 + q, y, z + .02) for q in (.75, L_ * .55, L_ * .90)]
        a[n + "0"] = V((-3.3, y, z)); a[n + "1"] = V((-3.3 + L_, y, z))
    drums(2.6, 4.2, 3, 3); props(-2.4, -3.9); return shot(((.0, -10.6, 2.9), (.0, 0, 2.05), 27), a)
def s_eng():
    """앞: V형 12기통 디젤(옆을 잘라 피스톤이 보임) / 뒤: 가스터빈(통을 반 잘라 날개 바퀴가 보임). 모두 개략"""
    workshop(); D = empty("dz", (0, -.9, 1.15)); box("blk", (0, 0, -.25), (2.3, .62, .46), "leo", D, bevel=.05); box("pan", (0, 0, -.58), (2.0, .44, .22), "steel", D, bevel=.05); ps = []
    for s in (-1, 1):
        B = empty(f"bk{s}", (0, 0, -.12)); B.parent = D; B.rotation_euler[0] = -s * R(40); box("hd", (0, 0, .80), (2.24, .40, .14), "leo", B, bevel=.03); box("cv", (0, 0, .92), (2.2, .30, .14), "boxr", B, bevel=.05); [cyl("cvb", (-.9 + i * .36, 0, 1.0), .04, .04, "steel", "Z", B, 8) for i in range(6)]
        for i in range(6):
            x = -.93 + i * .372
            if s == -1: lathe(f"cyl{i}", [(.22, .165), (.74, .165)], "steel", (e := empty("ce", (x, 0, 0))), 20, a0=60, a1=300) if 0 else None
            if s > 0: cyl("cy", (x, 0, .48), .165, .56, "leo", "Z", B, 18); [cyl("cr", (x, 0, .28 + .12 * j), .178, .03, "leo", "Z", B, 18) for j in range(5)]
            else:
                for dy in (-1, 1): box("lw", (x + dy * .165, 0, .48), (.035, .30, .54), "cutm", B, bevel=0)
                box("lb", (x, .14, .48), (.30, .03, .54), "intr", B, bevel=0); p = empty("pst", (x, 0, .5)); p.parent = B; cyl("ph", (0, 0, 0), .135, .17, "sec", "Z", p, 18); [cyl("pr", (0, 0, .04 - .045 * j), .139, .014, "rub", "Z", p, 18) for j in range(2)]; box("pc", (0, -.02, -.24), (.07, .05, .34), "steel", p, bevel=.01); ps.append((p, i)); fl = ball("fi", (x, -.03, .70), .10, "hot", B, (1.1, .9, .5)); ps[-1] = (p, i, fl)
        tube("ex", [(-1.0, -s * .28, .62), (0, -s * .33, .66), (1.0, -s * .30, .60), (1.35, -s * .1, .55)], .07, "rust", B)
    fan = empty("fan", (1.30, 0, -.05)); fan.parent = D; cyl("fh", (0, 0, 0), .10, .12, "steel", "X", fan, 14); [box("fb", (0, math.cos(q * 1.047) * .24, math.sin(q * 1.047) * .24), (.05, .12, .34), "mustard", fan, (R(-90 + 60 * q) + R(90) + R(90), 0, 0), 0) for q in range(6)]; [torus("tb", (-1.05, s * .34, .48), .15, .09, "steel", D, (R(90), 0, 0)) for s in (-1, 1)]
    for x in (-.8, .8): [rod("ls", (x, s * .30, .62), (x + .1, s * .52, 0), .05, "mustard") if 0 else rod("ls", (x, -.9 + s * .25, .62), (x, -.9 + s * .52, .02), .05, "mustard") for s in (-1, 1)]; box("lb2", (x, -.9, .60), (.14, .8, .10), "mustard")
    G_ = empty("gt", (.05, 1.75, 2.62)); lathe("cs", [(-1.25, .50), (-.95, .46), (-.4, .34), (.15, .34), (.45, .46), (1.0, .50), (1.3, .44)], "steel", G_, 28, a0=-80, a1=140, caps=False); lathe("cs2", [(-1.25, .54), (-.95, .50), (-.4, .38), (.15, .38), (.45, .50), (1.0, .54), (1.3, .48)], "ab", G_, 28, a0=-80, a1=140, caps=False)
    for x, r in ((-1.25, .52), (-.4, .36), (.45, .48), (1.0, .52)): lathe("fl", [(x - .03, r + .06), (x + .03, r + .06), (x + .03, r - .02), (x - .03, r - .02)], "cutm", G_, 28, a0=-80, a1=140, caps=False)
    sh = empty("shf", (0, 0, 0)); sh.parent = G_; cyl("sf", (0, 0, 0), .06, 2.6, "steel", "X", sh, 12)
    for x, r, n, c in ((-1.08, .40, 14, "steel"), (-.86, .37, 14, "steel"), (-.64, .33, 14, "steel"), (-.44, .28, 12, "steel"), (.40, .37, 14, "hot"), (.66, .42, 14, "hot"), (.92, .44, 14, "brass")):
        cyl("dk", (x, 0, 0), r * .52, .09, c, "X", sh, 18)
        for q in range(n): an = q * 6.2832 / n; box("bl", (x, math.cos(an) * r * .74, math.sin(an) * r * .74), (.09, r * .50, .035), c, sh, (an, R(0), 0), 0).rotation_euler = Euler((an, 0, 0))
    lathe("nose", [(-1.45, .01), (-1.30, .12), (-1.16, .16)], "sec", sh, 16); [ball("comb", (-.12 + .02 * q, -.16 + .0 * q, -.12 + q * .12), .085, "hot", G_, (1.6, 1, .8)) for q in range(3)]
    for x in (-.8, .8): [rod("gs", (x + .05, 1.75 + s * .28, 2.20), (x + .05, 1.75 + s * .55, .02), .05, "mustard") for s in (-1, 1)]; box("gb", (x + .05, 1.75, 2.12), (.14, .9, .10), "mustard")
    drums(2.0, 4.2, 3, 1); props(-1.5, -3.4)
    def an(i):
        f = i / 24 * 6.2832
        for p, j, fl in ps: s = math.cos(2 * f + j * 2.094); p.location.z = .46 + .13 * s; fl.hide_render = not (s > .80 and math.sin(f + j * 1.047) > 0)
        sh.rotation_euler[0] = f / 14 * 5; fan.rotation_euler[0] = f / 6 * 4; return {}
    return shot(((-1.3, -6.0, 2.0), (.05, .2, 1.85), 29), dict(dz=V((-.2, -1.1, 2.0)), gt=V((-.1, 1.5, 2.85)), dzb=V((0, -1.2, .8)), pst=V((-.5, -1.4, 1.5)), bl=V((-.8, 1.3, 2.3))), n=24, anim=an)
SHOTS = dict(line=s_line, hk=hero("k2", ((9.4, -7.4, 1.9), (1.15, 0, 2.15), 27), 0), ha=hero("ab", ((9.0, -7.8, 2.5), (.9, 0, 2.1), 27), 1), hl=hero("leo", ((9.6, -7.0, 1.7), (1.1, 0, 2.15), 27), 2), front=s_front, rear=s_rear, cuta=s_cuta, cutk=s_cutk, load=s_load, auto=s_auto, guns=s_guns, eng=s_eng)
if __name__ == "__main__": main(SHOTS)
