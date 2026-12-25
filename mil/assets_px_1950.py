"""6·25 전쟁 기록 편(그룹 B) 공용 3D: 산·강·다리·초가마을 지형과 먼 병사 행렬. 특정 부대 표시·실제 배치 없음, 지형은 개략.
MD122 춘천: riv(새벽 소양강 다리)·ridge(강을 내려다보는 병사)·art(105mm 곡사포)·bank(강가 물기둥 배경)·col(물러나는 행렬)·pas(고갯길 막기)·val(분지 넓게)·mem(강가 추모돌)
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_1950.py <샷,…> out/px3_md122"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from assets_px_land import *
import assets_px_fast as F
from assets_px_doll import arm
from assets_px_fast import box as fbox, cyl as fcyl, ball as fball, torus as ftorus, rod as frod
NM = [0]
def nm(s): NM[0] += 1; return f"{s}{NM[0]}"
GI = dict(top="uni", bot="uni2", boot="boot", hat="helm", hatc="helm"); COAT = dict(top="blanket", bot="uni2", boot="boot", hat="helm", hatc="helm", hem=.12)
def sm(a, b, x): u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
def water(z=0.0, s=4000): mesh(nm("wat"), [(-s, -s, z), (s, -s, z), (s, s * 2, z), (-s, s * 2, z)], [(0, 1, 2, 3)], "soil")
def terrain(h, x, y, nx=420, ny=420, snow=False, name="ter", px_=1.8, cx=0., cy=0., bare=1.15):
    """경사·높이로 풀·흙·바위(눈이면 눈·바위)를 나눠 칠한 땅"""
    names = ("snow", "rock", "blanket", "snow") if snow else ("grass", "rock", "brick", "bag")
    def f(X, Y):
        e = .6; gx, gy = (h(X + e, Y) - h(X - e, Y)) / (2 * e), (h(X, Y + e) - h(X, Y - e)) / (2 * e); s = np.hypot(gx, gy); n = fb(X * .11, Y * .11, 5, 3); q = fb(X * .9, Y * .9, 15, 3); k = np.zeros(X.shape, int); k[n + (q - .5) * .8 > .52] = 2 if not snow else 0; k[(n < .40) & (q > .60) & (s < .3)] = 3; k[s + (n - .5) * .8 > (bare if not snow else .75 if bare < 2 else bare)] = 1; return k
    return ground(h, x, y, (f, names), nx, ny, name, px_, cx, cy)
def scatter(name, h, pts, size=5.0, c="web", snow=False, seed=1, kind=0):
    """먼 숲: 소나무를 뾰족한 두 겹 뿔로 한 메시에. pts=[(x, y)]"""
    rn = random.Random(seed); vs, fs, v2, f2 = [], [], [], []; P = np.array(pts); Z = h(P[:, 0], P[:, 1])
    for (x, y), z in zip(pts, Z):
        s = size * rn.uniform(.6, 1.25)
        for z0, r, t in ((.10, .30, .62), (.38, .21, .5)):
            i = len(vs); vs.append((x, y, z + s * (z0 + t))); n = 7; o = rn.uniform(0, 6)
            for k in range(n): a = o + 6.2832 * k / n; q = s * r * rn.uniform(.75, 1.2); vs.append((x + q * math.cos(a), y + q * math.sin(a), z + s * z0 + rn.uniform(-.04, .04) * s))
            fs += [(i, i + 1 + k, i + 1 + (k + 1) % n) for k in range(n)]
            if snow: j = len(v2); v2 += [(a_ * 1, b_, c_ + s * .03) if q_ == 0 else (x + (a_ - x) * .74, y + (b_ - y) * .74, vs[i][2] + (c_ - vs[i][2]) * .74 + s * .03) for q_, (a_, b_, c_) in enumerate(vs[i:])]; f2 += [(j, j + 1 + k, j + 1 + (k + 1) % n) for k in range(n)]
    mesh(name, vs, fs, c)
    if v2: mesh(name + "s", v2, f2, "snow")
def spots(n, x, y, ok, seed=1):
    r = np.random.default_rng(seed); X, Y = r.uniform(*x, n * 4), r.uniform(*y, n * 4); m = ok(X, Y); return list(zip(X[m][:n], Y[m][:n]))
def bridge(x0, x1, y, z, w=4.2, gap=(), th=.7, pier=9.0, rail=True, cut=None):
    """콘크리트 다리. cut=(a, b)는 끊긴 구간"""
    n = max(1, int((x1 - x0) / pier)); L_ = (x1 - x0) / n
    for i in range(n):
        a, b = x0 + i * L_, x0 + (i + 1) * L_
        if i not in gap:
            fbox(nm("bd"), ((a + b) / 2, y, z), (L_ * .995, w, th), "wall", bevel=.03); [fbox(nm("bg"), ((a + b) / 2, y + s * w * .36, z - th * .9), (L_ * .98, .35, th), "wall", bevel=0) for s in (-1, 1)]
            if rail:
                for s in (-1, 1): fbox(nm("br"), ((a + b) / 2, y + s * w * .48, z + th * .5 + .9), (L_ * .99, .14, .16), "wall", bevel=0); [fbox(nm("bp"), (a + L_ * (k + .5) / 5, y + s * w * .48, z + th * .5 + .45), (.18, .16, .9), "wall", bevel=0) for k in range(5)]
        if i: fbox(nm("pc"), (a, y, z - th * 1.6), (1.1, w * .95, .6), "wall", bevel=.03); [fcyl(nm("pr"), (a, y + s * w * .3, z / 2 - 1.2), .42, z + 1.2, "wall", verts=12) for s in (-1, 1)]
def hut(x, y, z, yaw=0, s=1.0, lit=False, snow=False, c="bag"):
    """초가집: 흙벽·둥근 이엉 지붕·문"""
    r = empty(nm("hu"), (0, 0, 0)); fbox(nm("hw"), (0, 0, 1.0), (6.2, 3.4, 2.0), "wall", r, bevel=.05); fbox(nm("hb"), (0, 0, .12), (7.0, 4.2, .35), "rock", r, bevel=.03)
    n, k = 18, 5; vs, fs = [], []
    for j in range(k + 1):
        u = j / k
        for i in range(n): a = 6.2832 * i / n; q = (abs(math.cos(a)) ** .6 * math.copysign(1, math.cos(a)), abs(math.sin(a)) ** .6 * math.copysign(1, math.sin(a))); w = math.cos(u * 1.45); vs.append((q[0] * (1.5 + 2.6 * w), q[1] * 2.75 * w, 1.75 + 1.75 * math.sin(u * 1.5) + (.04 if i % 2 else 0)))
    for j in range(k): fs += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    fs.append(tuple(range(k * n, k * n + n))); fs.append(tuple(range(n))[::-1]); F.link(nm("ht"), vs, fs, "snow" if snow else c, par=r, smooth=True)
    for q in (-1.9, 0, 1.9): fbox(nm("hd"), (q, -1.73, 1.0 if q else .85), (.9, .06, .95 if q else 1.6), "winl" if lit else "wood", r, bevel=0); fbox(nm("hf"), (q, -1.77, 1.0 if q else .85), (.06, .05, .95), "wood", r, bevel=0)
    for q in (-3.0, -1.0, 1.0, 3.0): frod(nm("hp"), (q, -1.95, .2), (q, -1.95, 1.9), .09, "wood", r)
    r.scale = (s, s, s); r.rotation_euler[2] = R(yaw); r.location = (x, y, z); return r
def howitzer(M, el=28, rec=0.0):
    """105mm 견인 곡사포(개략): 벌린 다리·방패·바퀴·주퇴기"""
    r = empty(nm("hz"), (0, 0, 0)); f = lambda *a, **k: F.link(*a, **k); o0 = "uni"
    for s in (-1, 1):
        fcyl(nm("wh"), (0, s * .82, .48), .48, .22, "gun", "Y", r, 26); fcyl(nm("hub"), (0, s * .95, .48), .20, .06, o0, "Y", r, 14); [fcyl(nm("bo"), (.12 * math.cos(q), s * .985, .48 + .12 * math.sin(q)), .025, .03, "gun", "Y", r, 6) for q in (0, 1.26, 2.51, 3.77, 5.03)]
        frod(nm("tr"), (-.1, s * .30, .46), (-2.7, s * 1.35, .16), .09, o0, r, .07, 8); fbox(nm("sp"), (-2.75, s * 1.38, .12), (.10, .42, .42), o0, r, rot=(0, .3, 0)); fbox(nm("sh"), (.22, s * .56, .82), (.05, .62, .80), o0, r, rot=(0, -.22, 0), bevel=.01); fbox(nm("sl"), (.10, s * .56, .33), (.05, .60, .30), o0, r, bevel=.01)
    fcyl(nm("ax"), (0, 0, .48), .09, 1.5, "uni2", "Y", r, 12); b = empty(nm("hb"), (0, 0, 0)); fbox(nm("cr"), (-.1, 0, -.12), (1.7, .28, .18), "uni2", b); q = empty(nm("hq"), (0, 0, 0)); frod(nm("bl"), (-.5, 0, .06), (1.75, 0, .06), .085, o0, q, .07, 16); frod(nm("mb"), (1.62, 0, .06), (1.80, 0, .06), .095, "uni2", q, None, 16); fbox(nm("bc"), (-.62, 0, .06), (.42, .30, .32), "uni2", q); frod(nm("rc"), (-.4, 0, .25), (.75, 0, .25), .075, "uni2", b, None, 12); q.location = (-rec, 0, 0); q.parent = b; b.rotation_euler = (0, -R(el), 0); b.location = (0, 0, .92); b.parent = r; r.matrix_world = M; bpy.context.view_layer.update(); return q.matrix_world @ V((1.85, 0, .06))
def crate(x, y, z, yaw=0): r = empty(nm("ct"), (0, 0, 0)); fbox(nm("cb"), (0, 0, .16), (.95, .34, .30), "wood", r, bevel=.01); [fbox(nm("cs"), (q, 0, .16), (.07, .37, .33), "rock", r, bevel=0) for q in (-.32, .32)]; r.rotation_euler[2] = R(yaw); r.location = (x, y, z); return r
def shell(x, y, z, yaw=0, up=False): r = empty(nm("se"), (0, 0, 0)); frod(nm("sc"), (0, 0, 0), (.37, 0, 0), .055, "copper", r, None, 12); frod(nm("sb"), (.37, 0, 0), (.62, 0, 0), .052, "uni2", r, .012, 12); r.rotation_euler = (0, -R(90) if up else 0, R(yaw)); r.location = (x, y, z); return r
def march(tag, path, n, gap, cyc=8, st=.33, wear=(GI, COAT), gear=(("pack", "belt"), ("belt",), ("pack",)), res=.02, load=.4, i=0, wob=.35, rif=True, ph0=0, rows=1):
    """path(s)→(x, y, z, 방향각) 를 따라 걷는 행렬. 자세 조각을 재사용해 빠르다. i=장 번호(cyc장이면 한 주기, 한 주기에 2·st/.6 전진)"""
    adv = 2 * st / .6 * i / cyc
    for q in range(n):
        for w in range(rows):
            j = q * rows + w; f = (i + j * 3 + ph0) % cyc; v = j % 3; s = q * gap + adv; x, y, z, a = path(s, (w - (rows - 1) / 2) * 1.3 + (math.sin(j * 2.4) * wob)); cached((tag, v, f, j // 12), T3(x, y, z) @ E(0, 0, a), lambda: person(nm(tag), walk(f / cyc, st, .10, 5, 0, .15, load, True), wear[v % len(wear)], gear[v], res=res))
def cross(t=1.0): return None
SM = Vector_ = None
def rivh(x, y):
    """소양강 골: 강(물 z=0)은 x축을 따라 흐르고 북쪽(+y) 멀리 산줄기"""
    x, y = np.asarray(x, float), np.asarray(y, float); c = 10 * np.sin(x * .012 + .6); d = np.abs(y - c - 20) - 23 - 4 * fb(x * .05, y * .05, 9, 2); plain = 1.6 + 1.2 * fb(x * .03, y * .03, 4, 3); m = sm(50, 260, y) * (12 + 60 * fb(x * .011, y * .011, 21, 4) ** 1.5) + sm(200, 900, y) * (30 + 170 * fb(x * .0035, y * .0035, 33, 4)); s = sm(-20, -70, y) * 14 * fb(x * .03, y * .03, 14, 3); return np.where(d < 0, -2.2, -2.2 + (plain + 2.2 + (fb(x * .5, y * .5, 3, 3) - .5) * .5) * sm(0, 5, d) + (m + s) * sm(6, 60, d))
def rivset(ny=430):
    water(0); terrain(rivh, (-700, 700), (-60, 1500), 460, ny, cy=30., px_=2.2); ok = lambda X, Y: (rivh(X, Y) > 3) & (Y > 60) & (fb(X * .03, Y * .03, 8, 2) > .44)
    scatter("fr", rivh, spots(1500, (-300, 300), (60, 330), ok, 3), 6.5, seed=2); scatter("fr2", rivh, spots(1500, (-600, 600), (300, 900), ok, 4), 11, seed=5)
    for i, (x, y, a) in enumerate(((44, 58, 10), (56, 62, -8), (66, 56, 25), (-62, 60, 4), (-74, 66, -20), (-50, 70, 12))): hut(x, y, float(rivh(x, y)) - .1, a, 1.0)
def s_riv(): rivset(); xbridge(18); rn = random.Random(6); tufts("tf", [(x, y, float(rivh(x, y))) for x, y in ((rn.uniform(-36, -6), rn.uniform(-46, -8)) for _ in range(2200)) if float(rivh(x, y)) > .3], .42, "grass", 6, 3); return dict(cam=((-34, -52, 13), (14, 40, 7.5), 34), a=dict(hz=V((900, 5200, 13)), br=V((18, 20, 5))))
def xbridge(x, gap=()):
    """강을 가로지르는(남북) 다리"""
    o0 = set(bpy.data.objects); bridge(-32, 32, 0, 4.6, 5.0, gap, .8, 8.0); r = empty(nm("xb"), (0, 0, 0))
    for o in [o for o in bpy.data.objects if o not in o0 and o != r]: o.parent = r
    r.rotation_euler[2] = R(90); r.location = (x, 20, 0); return r
def s_ridge():
    """강을 내려다보는 언덕 위 병사들 뒷모습"""
    rivset(); g = lambda x, y: 11.2 - .0 * np.asarray(x) - np.clip(np.asarray(y, float) + 40, 0, 60) * .55 + (fb(np.asarray(x) * .5, np.asarray(y) * .5, 3, 3) - .5) * .9; ground(lambda X, Y: np.where(np.abs(X) > 22, -8, g(X, Y)), (-24, 24), (-60, -24), (lambda X, Y: (fb(X * .7, Y * .7, 6, 3) > .52).astype(int) * 2, ("grass", "rock", "brick")), 260, 200, "hl", 1.0, 0, -42); rn = random.Random(4); tufts("tf", [(x, y, float(g(x, y))) for x, y in ((rn.uniform(-9, 9), rn.uniform(-47, -39)) for _ in range(1100))], .30, "grass", 7, 3)
    K_ = (pose(hl=(.38, .12, 1.42), hr=(.38, -.12, 1.42), el=(-.2, 1, -.6), er=(-.2, -1, -.6)), pose(pel=(0, 0, .50), hip=(8, 0, 0), chest=(8, 0, 0), fl=(.30, .14, .06), fr=(-.38, -.12, .06), kl=(1, .1, .6), kr=(1, -.1, -.5), hl=(.40, .14, .62), hr=(.22, -.20, .58)), pose(hl=(.22, .22, 1.02), hr=(.14, -.24, .96)))
    for i, (x, y, k, yaw) in enumerate(((-1.7, -42.2, 0, 78), (-.45, -42.6, 1, 92), (1.15, -42.0, 2, 104), (2.35, -42.9, 1, 96))): q = person(nm("r"), K_[k], GI, ("belt", "pack") if i % 2 else ("belt",), M=T3(x, y, float(g(x, y)) - .02) @ E(0, 0, yaw), res=.014); k != 0 and rifle(T3(x + .12, y + .25, float(g(x, y)) + (1.05 if k == 2 else .72)) @ E(0, -38 if k == 2 else -60, yaw + 30), nm("rf"))
    xbridge(18); return dict(cam=((.3, -48.4, 13.1), (.6, -30, 11.7), 34), a=dict(hz=V((300, 5200, 13.1)), br=V((18, 20, 5))))
def s_art(rec=0.0):
    """강 남쪽 밭둑의 곡사포와 포수들"""
    g = lambda x, y: (fb(np.asarray(x) * .5, np.asarray(y) * .5, 3, 3) - .5) * .34 + sm(9, 60, np.asarray(y, float)) * 9 * fb(np.asarray(x) * .05, np.asarray(y) * .05, 7, 3) + sm(60, 700, np.asarray(y, float)) * 210 * fb(np.asarray(x) * .005, np.asarray(y) * .005, 31, 4) ** 1.3; terrain(g, (-300, 300), (-9, 900), 380, 400, px_=2.4); scatter("f", g, spots(900, (-200, 200), (24, 330), lambda X, Y: fb(X * .05, Y * .05, 3, 2) > .47, 5), 6)
    rn = random.Random(2); tufts("tf", [(x, y, float(g(x, y))) for x, y in ((rn.uniform(-6, 7), rn.uniform(-4.6, 6)) for _ in range(1100))], .17, "grass", 7, 3); hu = howitzer(T3(.4, 0, .02) @ E(0, 0, 16), 30, rec); muz = howitzer(T3(6.6, 6.4, .05) @ E(0, 0, 16), 30, 0)
    for i in range(5): crate(-3.6 + (i % 3) * 1.05, -1.9 - .42 * (i // 3), .0 + .0 * i, 8)
    crate(-3.1, -1.95, .31, 5); [shell(-1.9 + i * .17, -2.6, .10, 84) for i in range(5)]; ps = (((-1.05, .62, 0), 0), ((-1.5, -.95, 24), 1), ((-2.6, .2, 10), 2), ((4.8, 5.2, 40), 1), ((5.0, 7.2, 0), 0))
    KK = (pose(pel=(0, 0, .52), hip=(6, 0, 0), chest=(8, 0, 0), fl=(.32, .14, .06), fr=(-.36, -.12, .06), kl=(1, .1, .6), kr=(1, -.1, -.5), hl=(.42, .10, .92), hr=(.36, -.14, .88), head=(4, 0, 0)), pose(hip=(12, 0, 0), chest=(14, 0, 6), hl=(.44, .16, 1.04), hr=(.32, -.16, 1.00), fl=(.24, .12, .06), fr=(-.24, -.12, .06), gl=(1, 0, 0), gr=(1, 0, 0)), pose(hl=(.10, .12, 1.52), hr=(.10, -.12, 1.52), el=(.2, 1, .1), er=(.2, -1, .1), head=(8, 0, 0)))
    for (x, y, a), k in ps: person(nm("g"), KK[k], GI, ("belt",), M=T3(x, y, float(g(x, y))) @ E(0, 0, 16 + a), res=.014)
    shell(-1.10, -.80, 1.04, 40); return dict(cam=((1.6, -9.4, 1.75), (.35, 0, 1.40), 40), a=dict(hz=V((-900, 5200, 1.75)), muz=hu, muz2=muz, brc=V((-.4, 0, 1.0))))
def s_bank():
    """강가에서 본 끊긴 물길: 건너편 비탈과 다리"""
    rivset(); xbridge(-14); g = lambda x, y: 2.6 - np.clip(np.asarray(y, float) + 9, 0, 40) * .42 + (fb(np.asarray(x) * .5, np.asarray(y) * .5, 3, 3) - .5) * .5; rn = random.Random(6); tufts("tf", [(x, y, float(rivh(x, y))) for x, y in ((rn.uniform(-2, 34), rn.uniform(-20, -2)) for _ in range(1500)) if float(rivh(x, y)) > .3], .30, "grass", 6, 3); return dict(cam=((22, -22, 6.2), (2, 30, 5.6), 33), a=dict(hz=V((-2200, 5200, 6.2)), w0=V((6, 12, 0)), w1=V((-2, 22, 0)), w2=V((14, 26, 0))))
def road(s, o=0.0): x = -13 + s; y = 6 * math.sin(x * .085) + o; return x, y, float(rh(x, y)), math.degrees(math.atan(.51 * math.cos(x * .085)))
def rh(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); c = 6 * np.sin(x * .085); e = np.abs(y - c); return (fb(x * .8, y * .8, 3, 3) - .5) * .18 + sm(2.2, 7, e) * (1.4 * fb(x * .3, y * .3, 5, 3)) + sm(9, 70, y) * 26 * fb(x * .03, y * .03, 8, 4) + sm(70, 600, y) * 190 * fb(x * .006, y * .006, 33, 4) ** 1.2
def s_col(n=8):
    terrain(rh, (-220, 220), (-18, 800), 420, 420, px_=2.4, cx=-2.); scatter("f", rh, spots(900, (-150, 150), (22, 260), lambda X, Y: fb(X * .05, Y * .05, 3, 2) > .46, 5), 6.5); ground(lambda X, Y: rh(X, 6 * np.sin(X * .085) + Y) + .03, (-26, 26), (-1.7, 1.7), "bag", 200, 24, "rd", 1.0) if False else None
    rn = random.Random(2); tufts("tf", [(x, y, float(rh(x, y))) for x, y in ((rn.uniform(-9, 9), rn.uniform(-9, 9)) for _ in range(1100)) if abs(y - 6 * math.sin(x * .085)) > 2.0], .30, "grass", 7, 3)
    def an(i): hide_cached(); march("c", road, 17, 1.62, 8, .33, i=i, res=.02, load=.5); return {}
    return dict(cam=((8.6, -10.2, 2.4), (-1.0, 2.2, 1.55), 46), a=dict(hz=V((-2600, 5200, 2.5))), n=n, anim=an)
def s_pas():
    """산허리를 깎은 고갯길: 돌담 뒤에서 길을 막은 병사들"""
    def h(x, y): x, y = np.asarray(x, float), np.asarray(y, float); c = 3 + 9 * np.sin(y * .05 - .4); w = np.abs(x - c); return (fb(x * .7, y * .7, 3, 3) - .5) * .25 + sm(3.0, 26, w) * (6 + 22 * fb(x * .05, y * .05, 8, 4)) - .02 * np.clip(y, 0, 200) + sm(90, 500, y) * 170 * fb(x * .007, y * .007, 35, 4) ** 1.2
    terrain(h, (-200, 200), (-8, 800), 420, 420, px_=2.4, cx=2., bare=1.9); scatter("f", h, spots(900, (-90, 90), (40, 230), lambda X, Y: h(X, Y) > 3.2 - .02 * Y, 5), 6)
    [pine(x, y, float(h(x, y)), z, 300 + i, "uni2") for i, (x, y, z) in enumerate(((-9, 12, 7), (-12.5, 17, 8), (-8.5, 22, 7), (-11, 30, 8), (13.5, 16, 7), (16, 24, 8), (19, 31, 8)))]; rn = random.Random(3); tufts("tf", [(x, y, float(h(x, y))) for x, y in ((rn.uniform(-8, 10), rn.uniform(-2.5, 14)) for _ in range(900)) if abs(x - 3 - 9 * math.sin(y * .05 - .4)) > 2.4], .22, "grass", 7, 3)
    for i in range(16): stone(-3.2 + i * .52 + .1 * math.sin(i * 3), 3.4 + .25 * math.sin(i * 1.9), .18 + (i % 2) * .05, .34, 40 + i)
    for i in range(12): stone(-2.9 + i * .56, 3.42 + .2 * math.sin(i * 2.7), .60, .28, 70 + i)
    lie = pose(pel=(-.1, 0, .50), hip=(20, 0, 0), chest=(16, 0, 0), head=(-14, 0, 0), fl=(.18, .14, .06), fr=(-.42, -.12, .06), kl=(1, .1, .6), kr=(1, -.1, -.5), hl=(.52, .08, .95), hr=(.24, -.12, .92), el=(0, 1, -1), er=(0, -1, -1))
    for i, (x, y) in enumerate(((-2.0, 2.45), (-.35, 2.5), (1.5, 2.45), (3.2, 2.6))): person(nm("b"), lie, GI, ("belt", "pack") if i % 2 else ("belt",), M=T3(x, y, float(h(x, y))) @ E(0, 0, 88 + 4 * math.sin(i * 2)), res=.014); rifle(T3(x + .12, y + .38, float(h(x, y)) + .98) @ E(0, 0, 90 + 4 * math.sin(i * 2)), nm("rf"))
    crate(-3.0, .7, .02, 20); crate(2.4, .5, .02, -10); return dict(sun=V((.42, -.85, .80)).normalized(), cam=((.5, -3.9, 2.35), (.6, 6, 1.75), 32), a=dict(hz=V((300, 5200, 2.35)), rd=V((3, 30, 0))))
def s_val():
    """분지를 멀리서: 날짜가 흐르는 배경"""
    def h(x, y): x, y = np.asarray(x, float), np.asarray(y, float); c = 60 * np.sin(y * .007 + .5) - 10; d = np.abs(x - c) - 26 - 9 * fb(x * .03, y * .03, 9, 2); b = np.abs(x - 6) / 170 + np.abs(y - 330) / 330; m = sm(.6, 1.9, b) * (14 + 120 * fb(x * .008, y * .008, 21, 5) ** 1.25) + sm(600, 1600, y) * 190 * fb(x * .003, y * .003, 31, 4); return np.where(d < 0, -4, -4 + (6.5 + 2 * fb(x * .03, y * .03, 4, 3)) * sm(0, 9, d) + m * sm(8, 90, d))
    water(0); terrain(h, (-800, 800), (-40, 2200), 520, 520, cy=200., px_=1.9, bare=4.0); ok = lambda X, Y: (h(X, Y) > 12) & (fb(X * .02, Y * .02, 8, 2) > .42)
    scatter("fr", h, spots(3600, (-380, 380), (0, 700), ok, 3), 13, seed=2)
    for i, (x, y) in enumerate(spots(46, (-110, 120), (190, 460), lambda X, Y: (h(X, Y) > 2.4) & (h(X, Y) < 8), 7)): hut(x, y, float(h(x, y)) - .2, (i * 37) % 60 - 30, 1.9)
    o0 = set(bpy.data.objects); bridge(-60, 60, 0, 7, 8, (), 1.2, 15); r = empty(nm("xb"), (0, 0, 0)); [setattr(o, "parent", r) for o in list(bpy.data.objects) if o not in o0 and o != r]; r.location = (float(60 * math.sin(300 * .007 + .5) - 10), 300, 0); return dict(cam=((10, -150, 118), (6, 330, 22), 36), a=dict(hz=V((900, 8000, 118)), riv=V((0, 330, 0))))
def s_mem():
    """강가 언덕의 추모돌과 국화, 묵념하는 사람들(표식·글씨 없음)"""
    rivset(); g = lambda x, y: 9.0 - np.clip(np.asarray(y, float) + 36, 0, 60) * .5 + (fb(np.asarray(x) * .5, np.asarray(y) * .5, 3, 3) - .5) * .12; ground(lambda X, Y: np.where(np.abs(X) > 20, -8, g(X, Y)), (-22, 22), (-56, -22), (lambda X, Y: (fb(X * .7, Y * .7, 6, 3) > .60).astype(int) * 2, ("grass", "rock", "brick")), 220, 180, "hl", 1.0, 0, -40); rn = random.Random(4); tufts("tf", [(x, y, float(g(x, y))) for x, y in ((rn.uniform(-8, 8), rn.uniform(-46, -36)) for _ in range(1200)) if not (-1.6 < x < 3.0 and y < -39.5)], .20, "grass", 7, 3)
    fbox("ms0", (1.25, -40.3, 9.06), (2.6, 1.5, .24), "rock", bevel=.03); fbox("ms1", (1.25, -40.3, 9.30), (1.9, 1.0, .26), "wall", bevel=.03); nets("ms2", lambda p: rbox(p, T3(1.25, -40.3, 10.45), (.62, .20, 1.06), .08) - .05 * vn(p * 3.2) - .02 * vn(p * 11), (.4, -40.8, 9.3), (2.1, -39.8, 11.8), "wall", .022); fbox("ms3", (1.25, -40.54, 10.5), (.72, .03, 1.1), "steel", bevel=0)
    for i in range(26): x, y = .30 + (i % 13) * .155 + .05 * math.sin(i * 2.3), -41.06 - .13 * (i // 13) + .03 * math.sin(i * 1.7); [fbox(nm("fs"), (x + .05 * q, y - .02, 9.20), (.02, .16, .03), "grass", rot=(0, 0, q * .7), bevel=0) for q in (-1, 1)]; fball(nm("fl"), (x, y - .03, 9.25), .078, "snow", None, (1, 1, .62), seg=8); fball(nm("fc"), (x, y - .06, 9.275), .03, "mustard", None, seg=6)
    ci = (dict(top="dark", bot="dark", boot="boot", hat="hair", hatc="hair"), dict(top="denim", bot="dark", boot="boot", hat="hair", hatc="hair"), dict(top="wall", bot="denim", boot="boot", hat="hair", hatc="hair"))
    bow = pose(hip=(3, 0, 0), chest=(6, 0, 0), head=(30, 0, 0), hl=(.20, .03, .92), hr=(.21, -.03, .94), el=(-.4, 1, -.3), er=(-.4, -1, -.3))
    for i, (x, y) in enumerate(((-1.55, -42.4), (-.62, -42.9), (-2.35, -42.8))): person(nm("v"), bow, ci[i], (), M=T3(x, y, float(g(x, y))) @ E(0, 0, 62 - 6 * i) @ Matrix.Scale((1, .95, .82)[i], 4), res=.013)
    xbridge(18); return dict(cam=((-.2, -48.6, 10.7), (.15, -30, 10.1), 38), a=dict(hz=V((300, 5200, 10.7)), st=V((1.25, -40.5, 10.5))))
SH = dict(riv=s_riv, ridge=s_ridge, art=s_art, bank=s_bank, col=s_col, pas=s_pas, val=s_val, mem=s_mem, art1=lambda: s_art(.38))
if __name__ == "__main__": 
    for k_, f_ in list(SH.items()): SH[k_] = (lambda f=f_: {"pow": 3.3, "amb": .22, **f()})
    main(SH, sun=V((1, -.50, .68)).normalized(), spp=40)
