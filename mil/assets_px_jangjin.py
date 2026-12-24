"""MD102 장진호(1950 겨울) 3D: 눈보라 치는 고원의 긴 행렬, 끊긴 고갯길 다리와 조립교. 특정 부대 표시·실제 위치 없음, 지형·장비는 개략. 공용 부품은 assets_px_1950.
march(산허리 길의 긴 행렬, 연속)·gap(끊긴 다리)·plane(쌍동체 수송기)·load(낙하산에 매달린 조립교 조각)·asm(조립교를 놓는 공병)·cross(차량이 건너는 다리, 연속)·down(평지로 내려온 행렬, 연속)·sea(항구 앞 바다)·look(고원에 선 병사들)
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_jangjin.py <샷,…> out/px3_md102"""
from assets_px_1950 import *
PK = dict(top="blanket", bot="uni2", boot="boot", hat="helm", hatc="helm", hand="glove", hem=.16); PK2 = dict(top="uni2", bot="uni", boot="boot", hat="helm", hatc="helm", hand="glove", hem=.16); PK3 = dict(top="khaki", bot="uni2", boot="boot", hat="beanie", hatc="uni2", hand="glove", hem=.16); GEAR = (("pack", "belt", "scarf"), ("belt", "scarf"), ("pack", "scarf"))
def truck(cover=True):
    """2.5톤 트럭(개략): 뒤가 -X"""
    r = empty(nm("tk"), (0, 0, 0)); c, d = "uni", "uni2"; fbox(nm("fr"), (0, 0, .80), (6.2, 1.0, .22), "gun", r, bevel=.01); fbox(nm("bd"), (-1.15, 0, 1.20), (3.7, 2.15, .16), c, r, bevel=.01)
    for s in (-1, 1): fbox(nm("sd"), (-1.15, s * 1.05, 1.52), (3.7, .07, .5), c, r, bevel=.01); [fbox(nm("sp"), (-2.8 + i * .82, s * 1.09, 1.52), (.09, .05, .52), d, r, bevel=0) for i in range(5)]
    if cover:
        n = 11; q = [(1.05 * math.cos(math.pi * i / (n - 1)) * (1 if 0 < i < n - 1 else 1), 1.75 + .95 * math.sin(math.pi * i / (n - 1)) ** .7) for i in range(n)]; F.link(nm("cv"), [(x, y, z) for x in (-2.98, -2.1, -1.2, -.3, .66) for y, z in ((y, z - (.05 if x in (-2.1, -.3) else 0)) for y, z in q)], [(a * n + i, a * n + i + 1, a * n + n + i + 1, a * n + n + i) for a in range(4) for i in range(n - 1)] + [tuple(range(4 * n, 5 * n)), tuple(range(n))[::-1]], "blanket", par=r); F.link(nm("cs"), [(x, y * .93, z + .05) for x in (-2.9, -1.1, .6) for y, z in q[2:-2]], [(a * 7 + i, a * 7 + i + 1, a * 7 + 8 + i, a * 7 + 7 + i) for a in range(2) for i in range(6)], "snow", par=r)
    fbox(nm("cb"), (1.30, 0, 1.62), (1.05, 1.95, 1.05), c, r, bevel=.08); fbox(nm("ct"), (1.25, 0, 2.20), (1.0, 1.8, .16), "snow", r, bevel=.05); fbox(nm("ws"), (1.84, 0, 1.88), (.05, 1.6, .46), "glass", r, bevel=0); [fbox(nm("wd"), (1.32, s * .99, 1.86), (.62, .04, .42), "glass", r, bevel=0) for s in (-1, 1)]; fbox(nm("hd"), (2.45, 0, 1.38), (1.25, 1.15, .72), c, r, bevel=.10); [fbox(nm("gl"), (3.09, -.42 + i * .14, 1.36), (.05, .05, .6), "gun", r, bevel=0) for i in range(7)]; fbox(nm("bm"), (3.25, 0, .82), (.16, 2.1, .24), d, r)
    for s in (-1, 1):
        fbox(nm("fd"), (2.45, s * .88, 1.16), (1.3, .5, .09), c, r, bevel=.02); fcyl(nm("li"), (3.02, s * .80, 1.36), .13, .12, "lamp", "X", r, 14)
        for x in (2.45, -1.05, -2.15): fcyl(nm("wh"), (x, s * .92, .50), .50, .30, "gun", "Y", r, 22); fcyl(nm("hb"), (x, s * 1.09, .50), .20, .05, c, "Y", r, 12)
    return r
def alp(x, y):
    """산허리를 깎은 길: 왼쪽(-x)은 비탈 위, 오른쪽은 골짜기. 길은 y축을 따라 굽는다"""
    x, y = np.asarray(x, float), np.asarray(y, float); c = 7 * np.sin(y * .055) + y * .10; e = x - c; up = np.clip(-e - 2.3, 0, 200); dn = np.clip(e - 2.3, 0, 200); z = .012 * y; r = z + up * .85 * (.72 + .55 * fb(x * .06, y * .06, 5, 4)) - np.minimum(dn * .95, 34 + 0 * dn) * (.75 + .5 * fb(x * .05, y * .05, 6, 4)); far = sm(60, 210, dn) * (24 + 95 * fb(x * .012, y * .012, 21, 5) ** 1.1) + sm(140, 700, y) * 120 * fb(x * .006, y * .006, 33, 4); return r + far + (fb(x * .8, y * .8, 9, 3) - .5) * .28 * (1 - .5 * np.exp(-(e / 1.8) ** 2))
def apath(s, o=0.): y = -9 + s; x = 7 * math.sin(y * .055) + y * .10 + o * .8; return x, y, float(alp(x, y)), 90 - math.degrees(math.atan(7 * .055 * math.cos(y * .055) + .10))
def s_march(n=8):
    """눈보라 속 산길: 카메라 쪽에서 멀리까지 이어지는 행렬"""
    terrain(alp, (-220, 420), (-16, 900), 480, 480, snow=True, px_=2.3); scatter("f", alp, spots(900, (-90, 330), (22, 520), lambda X, Y: (np.abs(X - 7 * np.sin(Y * .055) - Y * .1) > 9) & (fb(X * .03, Y * .03, 3, 2) > .46), 5), 8.5, "web", True)
    T = [truck() for _ in range(2)]
    def an(i):
        hide_cached(); march("m", apath, 46, 1.55, 8, .30, (PK, PK2, PK3), GEAR, .017, .8, i, .55)
        for k, r in enumerate(T): x, y, z, a = apath(33 + k * 26 + .125 * i); r.location = (x, y, z + .02); r.rotation_euler = (0, 0, R(a))
        bpy.context.view_layer.update(); return {}
    return dict(cam=((3.4, -13.5, 4.3), (1.2, 12, 1.5), 36), a=dict(hz=V((1200, 5200, 4.3))), n=n, anim=an)
GW = 7.4
def gz(x, y):
    """다리 놓인 골짜기: 틈은 x=±GW/2"""
    x, y = np.asarray(x, float), np.asarray(y, float); x = x + (fb(x * .0 + y * .35, y * .35 + 3 * np.sign(x), 13, 3) - .5) * 2.2; e = np.abs(x) - GW / 2; road = -np.clip(np.abs(y) - 2.6, 0, 8) * .0; up = np.clip(y - 3.0, 0, 9) * .16 + sm(12, 105, y) * (5 + 26 * fb(x * .035, y * .035, 5, 5) ** 1.2) + sm(10, 40, y) * (fb(x * .14, y * .14, 8, 4) - .5) * 5; dn = -np.clip(-y - 3.0, 0, 60) * 1.2 * (.7 + .5 * fb(x * .08, y * .08, 7, 4)); g = np.where(e < 0, (-16.0 + 1.2 * fb(x * .5, y * .5, 4, 3)) * (1 - sm(5, 8.5, y)), 0); return g + road + up + np.where(e < 0, 0, dn) + (fb(x * .9, y * .9, 9, 3) - .5) * .22
def chasm(full=False):
    terrain(gz, (-90, 90), (-22, 120), 520, 360, snow=True, px_=1.9, bare=9); [stone((1 if i % 2 else -1) * (GW / 2 + .35 + .3 * math.sin(i * 2)), -2.9 + i * .42, -.35 - .5 * abs(math.sin(i * 1.7)), .55, 300 + i) for i in range(15)]
    fbox("ph", (-1.0, 6.4, .2), (GW + 9, 4.2, 7.5), "wall", bevel=.05); fbox("ph2", (-1.0, 6.3, 4.1), (GW + 9.6, 4.8, .4), "snow", bevel=.08)                                              # 수문 건물(개략)
    [(fbox(nm("pw"), (-5 + i * 2.6, 4.27, 2.3), (1.1, .06, 1.3), "dark", bevel=0), fbox(nm("pf"), (-5 + i * 2.6, 4.23, 2.3), (.07, .06, 1.3), "wall", bevel=0)) for i in range(5)]
    scatter("f", gz, spots(170, (-70, 60), (16, 105), lambda X, Y: fb(X * .06, Y * .06, 3, 2) > .47, 5), 4.2, "web", True)
    [fcyl(nm("pi"), (-1.6 + i * 1.55, 3.1, -9), .62, 18, "steel", "Z", None, 20) for i in range(3)]; [ftorus(nm("pr"), (-1.6 + i * 1.55, 3.1, -1.5 - k * 2.6), .66, .08, "dark") for i in range(3) for k in range(5)]
def treadway(x0=-GW / 2 - 1.3, x1=GW / 2 + 1.3, n=4, upto=4, dz=0.):
    """두 줄 강철 디딤판 조립교"""
    L_ = (x1 - x0) / n
    for s in (-1, 1):
        for i in range(upto): fbox(nm("td"), (x0 + (i + .5) * L_, s * 1.0, .28 + dz), (L_ * .985, 1.0, .16), "steel", bevel=.01); [fbox(nm("tb"), (x0 + (i + .5) * L_, s * 1.0 + q * .5, .22 + dz), (L_ * .985, .08, .42), "steel", bevel=0) for q in (-1, 1)]; [fbox(nm("tc"), (x0 + i * L_ + (k + .5) * L_ / 9, s * 1.0, .375 + dz), (.07, .92, .04), "dark", bevel=0) for k in range(9)]
    if upto == n: [fbox(nm("pl"), (x0 + (i + .5) * .42, 0, .33 + dz), (.36, .95, .10), "wood", bevel=.01) for i in range(int((x1 - x0) / .42))]
def s_gap():
    chasm(); [fbox(nm("sb"), (s * (GW / 2 + .2 - k * .45), -1.6 + k * 1.1, -.12 - .1 * k), (1.6 + .5 * math.sin(k * 2), 1.0, .35), "wall", rot=(.05 * k, s * .22, .1 * k), bevel=.03) for s in (-1, 1) for k in range(4)]; [frod(nm("rb"), (s * (GW / 2 - .5), -1.6 + k * .55, -.1), (s * (GW / 2 - 1.3 - .3 * math.sin(k * 3)), -1.7 + k * .6, -.35 - .3 * abs(math.sin(k))), .035, "rust", verts=6) for s in (-1, 1) for k in range(7)]
    st = pose(hl=(.22, .20, 1.02), hr=(.14, -.22, .96), head=(16, 0, 0)); [person(nm("s"), st, (PK, PK2, PK3)[i % 3], GEAR[i % 3], M=T3(x, y, float(gz(x, y))) @ E(0, 0, a), res=.017) for i, (x, y, a) in enumerate(((-5.3, -1.2, -8), (-6.5, -.1, 6), (-7.6, -1.6, 0), (-5.9, 1.3, -20)))]
    return dict(cam=((6.2, -17.5, 5.4), (-.6, 1.0, .9), 35), a=dict(hz=V((-1500, 5200, 5.4)), l=V((-GW / 2, -1.4, 0)), r=V((GW / 2, -1.4, 0)), c=V((0, -1, -3)), p=V((1.5, 3, -5))))
def s_asm():
    """조립교를 잇는 공병들"""
    chasm(); treadway(upto=4); wk = (pose(pel=(0, 0, .50), hip=(20, 0, 0), chest=(22, 0, 0), fl=(.32, .14, .06), fr=(-.34, -.12, .06), kl=(1, .1, .6), kr=(1, -.1, -.5), hl=(.52, .12, .42), hr=(.50, -.14, .46), head=(6, 0, 0)), pose(hip=(26, 0, 0), chest=(26, 0, 0), hl=(.52, .16, .70), hr=(.50, -.16, .70), head=(-8, 0, 0), fl=(.16, .13, .06), fr=(-.22, -.13, .06)), pose(hl=(.30, .20, 1.30), hr=(.62, -.20, 1.36), er=(-.2, -1, -.2)))
    for i, (x, y, z, a, k) in enumerate(((-2.6, -1.75, .38, 85, 0), (.4, -.1, .40, 175, 0), (1.9, 1.2, .38, -70, 1), (4.7, -1.4, 0, 170, 2), (-5.4, .9, 0, -15, 1), (-6.4, -1.2, 0, 5, 2), (5.8, .7, 0, 185, 0))): person(nm("w"), wk[k], (PK, PK2, PK3)[i % 3], GEAR[1], M=T3(x, y, z if z else float(gz(x, y))) @ E(0, 0, a), res=.016)
    crate(6.6, -1.6, float(gz(6.6, -1.6)), 20); return dict(cam=((5.2, -13.2, 4.4), (-.2, 0, 1.15), 38), a=dict(hz=V((-1500, 5200, 4.4)), t=V((0, -1.6, .3))))
def s_cross(n=30):
    """차량과 병사가 새 다리를 건너는 연속 장면"""
    chasm(); treadway(); T = [truck() for _ in range(3)]
    def an(i):
        hide_cached()
        for k, r in enumerate(T): x = -4.0 - k * 9.6 + i * .30; r.location = (x, 0, .37 if abs(x) < GW / 2 + 1 else .14); r.rotation_euler = (R(.8 * math.sin(i * 1.7 + k)), R(.9 * math.sin(i * 1.1 + k)), 0)
        for k in range(5): x = 4.6 + k * 1.5 + i * .075 * 1.15; f = (i // 2 + k * 3) % 8; cached(("w", k % 3, f), T3(x, -2.0 + .3 * math.sin(k * 2), float(gz(x, -2.0))), lambda: person(nm("cw"), walk(f / 8, .30, .1, 5, 0, .15, .7, True), (PK, PK2, PK3)[k % 3], GEAR[k % 3], res=.02))
        bpy.context.view_layer.update(); return {}
    return dict(cam=((7.4, -15.8, 4.8), (.2, 0, 1.6), 37), a=dict(hz=V((-1500, 5200, 4.8)), t=V((0, -1.6, .3))), n=n, anim=an)
def s_plane():
    """쌍동체 수송기(개략, 표시 없음). 단독 층"""
    r = empty("pl", (0, 0, 0)); c = "steel"; nets("fu", lambda p: smin(cone(p, (-3.2, 0, 0), (3.0, 0, -.15), 1.25, 1.2), ell(p, T3(3.6, 0, -.1), (1.5, 1.15, 1.15)), .4), (-4.8, -1.6, -1.7), (5.4, 1.6, 1.6), c, .11); F.link("wg", [(x, y, z) for y, a, b, z in ((-16, -.6, 1.0, 1.55), (-5, -1.3, 1.7, 1.15), (5, -1.3, 1.7, 1.15), (16, -.6, 1.0, 1.55)) for x, z in ((b, z), ((a + b) / 2 + .3, z + .26), (a, z), ((a + b) / 2, z - .16))], [(k * 4 + i, k * 4 + (i + 1) % 4, k * 4 + 4 + (i + 1) % 4, k * 4 + 4 + i) for k in range(3) for i in range(4)] + [(0, 1, 2, 3), (15, 14, 13, 12)], c)
    for s in (-1, 1):
        frod(nm("bm"), (2.4, s * 4.3, 1.05), (-9.4, s * 4.3, 1.25), .74, c, None, .34, 18); fball(nm("ns"), (2.5, s * 4.3, 1.05), .72, c, None, (1.5, 1, 1)); fcyl(nm("cw"), (2.9, s * 4.3, 1.05), .78, .5, "dark", "X", None, 20); fball(nm("sp"), (3.75, s * 4.3, 1.05), .26, "gun", None, (1.5, 1, 1))
        for q in range(4): a = q * 1.571 + .5; fbox(nm("pb"), (3.72, s * 4.3 + .85 * math.cos(a), 1.05 + .85 * math.sin(a)), (.08, 1.5 if False else .22, 1.6), "gun", rot=(a - 1.571, 0, 0), bevel=0)
        F.link(nm("fn"), [(-8.0, s * 4.3, 1.4), (-10.0, s * 4.3, 1.4), (-10.2, s * 4.3, 4.2), (-9.0, s * 4.3, 4.2), (-8.0, s * 4.3 + .16, 1.4), (-10.0, s * 4.3 + .16, 1.4), (-10.2, s * 4.3 + .16, 4.2), (-9.0, s * 4.3 + .16, 4.2)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], c)
    fbox("st", (-9.4, 0, 1.6), (1.5, 8.6, .16), c, bevel=.02); [fbox(nm("wn"), (3.9 + .28 * abs(y), y * 1.0, .55), (.5, .30, .34), "glass", bevel=.02) for y in (-.55, -.18, .18, .55)]; [fcyl(nm("pw"), (-2 + i * 1.3, -1.22, .15), .16, .08, "dark", "Y", None, 12) for i in range(4)]
    return dict(cam=((26, -46, -7), (-1.5, 0, 1), 40), a=dict(tail=V((-4.5, 0, -.8))))
def s_load():
    """낙하산 두 개에 매달린 조립교 조각. 단독 층"""
    for s in (-1, 1):
        n, k = 24, 7; vs, fs = [(s * 3.0, 0, 13.2)], []
        for j in range(1, k + 1):
            u = j / k * 1.45
            for i in range(n): a = 6.2832 * i / n; g = 1 + .05 * (1 if i % 2 else -1) * u; vs.append((s * 3.0 + 3.6 * math.sin(u) * math.cos(a) * g, 3.6 * math.sin(u) * math.sin(a) * g, 10.4 + 2.8 * math.cos(u)))
        fs += [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]; F.link(nm("ca"), vs, fs, "cream", smooth=True); q = lambda j, i: 1 + (j - 1) * n + i % n
        for st in range(2): F.link(nm("cb"), vs, [(q(j, i), q(j + 1, i), q(j + 1, i + 1), q(j, i + 1)) for j in range(1, k) for i in range(n) if (i // 2) % 2 == st], ("cream", "wall")[st], smooth=True)
        for i in range(0, n, 2): a = 6.2832 * i / n; frod(nm("ln"), (s * 3.0 + 3.55 * math.cos(a), 3.55 * math.sin(a), 10.7), (s * 1.6, 0, 3.2), .022, "cream", verts=4)
        for a, b in ((-2.2, .9), (2.2, .9), (-2.2, -.9), (2.2, -.9)): frod(nm("sl"), (s * 1.6, 0, 3.2), (a, b, .5), .04, "dark", verts=5)
    for s in (-1, 1): fbox(nm("td"), (0, s * .75, .2), (5.6, .95, .16), "steel", bevel=.01); [fbox(nm("tb"), (0, s * .75 + q * .48, .16), (5.6, .08, .42), "steel", bevel=0) for q in (-1, 1)]; [fbox(nm("tc"), (-2.6 + k * .4, s * .75, .30), (.07, .9, .04), "dark", bevel=0) for k in range(14)]
    [fbox(nm("sp"), (x, 0, .42), (.18, 2.5, .10), "wood", bevel=.01) for x in (-1.8, 0, 1.8)]; return dict(cam=((9, -30, 3.0), (0, 0, 6.6), 46), a=dict(b=V((0, 0, 0))))
def s_down(n=8):
    """산을 내려와 넓은 들로 향하는 행렬"""
    def g(x, y): x, y = np.asarray(x, float), np.asarray(y, float); return (fb(x * .7, y * .7, 3, 3) - .5) * .2 + 1.4 * fb(x * .05, y * .05, 4, 3) - .012 * y + sm(3, 26, -x - 4) * 7 * fb(x * .05, y * .05, 6, 4) + sm(160, 700, y) * 100 * fb(x * .007, y * .007, 33, 4) ** 1.2
    terrain(g, (-300, 300), (-10, 1000), 460, 440, snow=True, px_=2.3); scatter("f", g, spots(500, (-200, 200), (40, 420), lambda X, Y: fb(X * .03, Y * .03, 3, 2) > .50, 5), 7.5, "web", True); rn = random.Random(3)
    for i in range(12): x, y = rn.uniform(10, 90), rn.uniform(110, 190); hut(x, y, float(g(x, y)), rn.uniform(-30, 30), 1.2, True, True)
    T = [truck() for _ in range(2)]; path = lambda s, o=0.: ((lambda y: (1.2 + 3.5 * math.sin(y * .05) + o, y, float(g(1.2 + 3.5 * math.sin(y * .05) + o, y)), 90 - math.degrees(math.atan(.175 * math.cos(y * .05)))))(-6.5 + s))
    def an(i):
        hide_cached(); march("d", path, 40, 1.6, 8, .30, (PK, PK2, PK3), GEAR, .017, .5, i, .5)
        for k, r in enumerate(T): x, y, z, a = path(27 + k * 22 + .125 * i, 2.6); r.location = (x, y, z); r.rotation_euler = (0, 0, R(a))
        bpy.context.view_layer.update(); return {}
    return dict(cam=((-1.8, -11.5, 4.6), (2.2, 14, 1.4), 36), a=dict(hz=V((900, 5200, 4.6))), n=n, anim=an)
def s_sea():
    """눈 덮인 바닷가 언덕에서 본 항구 앞 바다(배 없음, 부두만)"""
    def g(x, y): x, y = np.asarray(x, float), np.asarray(y, float); d = y - 34 - 6 * np.sin(x * .05); return np.where(d > 0, -3.0, (fb(x * .6, y * .6, 3, 3) - .5) * .3 + 5.5 - 5.9 * sm(-30, 0, d) ** 1.0) + sm(40, 160, np.abs(x)) * sm(-80, -10, -np.abs(d - 60)) * 0
    water(); terrain(g, (-160, 160), (-12, 70), 380, 320, snow=True, px_=1.8, cy=10.); bridge(-9, 9, 0, 0, 0) if False else None
    for i in range(16): y = 36 + i * 4.2; fbox(nm("pq"), (15, y, 1.7), (6, 4.1, .5), "wall", bevel=.02); [fcyl(nm("pp"), (15 + s * 2.4, y, .2), .28, 3.0, "wood", verts=10) for s in (-1, 1)]
    for i, (x, y) in enumerate(((-13, 21), (-5, 25), (-20, 26), (3, 24))): hut(x, y, float(g(x, y)) - .1, (i * 40) % 50 - 20, 1.0, True, True)
    st = pose(hl=(.22, .20, 1.02), hr=(.14, -.22, .96)); [person(nm("s"), (st, pose())[i % 2], (PK, PK2, PK3)[i % 3], GEAR[i % 3], M=T3(x, y, float(g(x, y))) @ E(0, 0, a), res=.014) for i, (x, y, a) in enumerate(((-1.5, -4.4, 84), (-.5, -4.0, 92), (.75, -4.5, 98)))]
    return dict(cam=((.2, -10.2, 7.9), (.6, 20, 5.2), 34), a=dict(hz=V((900, 9000, 7.9)), q=V((15, 60, 2))))
def s_look():
    """고원 능선에 선 병사들 뒷모습"""
    g = lambda x, y: (fb(np.asarray(x) * .7, np.asarray(y) * .7, 3, 3) - .5) * .25 - np.clip(np.asarray(y, float) - 1.5, 0, 50) * .55 + sm(80, 420, np.asarray(y, float)) * (30 + 120 * fb(np.asarray(x) * .009, np.asarray(y) * .009, 24, 5) ** 1.1); terrain(g, (-420, 420), (-9, 1200), 460, 440, snow=True, px_=2.4); scatter("f", g, spots(700, (-240, 240), (60, 420), lambda X, Y: fb(X * .03, Y * .03, 3, 2) > .47, 5), 8, "web", True)
    KK = (pose(hl=(.22, .20, 1.02), hr=(.14, -.22, .96)), pose(hl=(.05, .26, .86), hr=(.05, -.26, .86), head=(10, 0, 0)), pose(pel=(0, 0, .50), hip=(8, 0, 0), chest=(10, 0, 0), fl=(.30, .14, .06), fr=(-.38, -.12, .06), kl=(1, .1, .6), kr=(1, -.1, -.5), hl=(.40, .14, .62), hr=(.22, -.20, .58)))
    for i, (x, y, a, k) in enumerate(((-1.0, .2, 80, 0), (-.05, -.1, 92, 1), (1.05, .3, 102, 2))): person(nm("s"), KK[k], (PK, PK2, PK3)[i], GEAR[i], M=T3(x, y, float(g(x, y))) @ E(0, 0, a), res=.013); k != 1 and rifle(T3(x + .10, y + .28, float(g(x, y)) + (1.02 if k == 0 else .66)) @ E(0, -55, a + 20), nm("rf"))
    return dict(cam=((.1, -5.6, 1.9), (.1, 6, 1.45), 35), a=dict(hz=V((900, 5200, 1.9))))
SH = dict(march=s_march, gap=s_gap, asm=s_asm, cross=s_cross, plane=s_plane, load=s_load, down=s_down, sea=s_sea, look=s_look)
if __name__ == "__main__":
    for k_, f_ in list(SH.items()): SH[k_] = (lambda f=f_: {"pow": 2.6, "amb": .24, **f()})
    main(SH, sun=V((1, -.40, .55)).normalized(), spp=40)
