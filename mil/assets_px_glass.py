"""MD121 방탄유리 3D: 야외 시험장의 유리판(깨진 정도는 편에서 금으로 그림)·보통 유리 깨짐 12단계·겹 분해 10단계·총알 맞는 단면 34단계·두께 비교·초소 창.
특정 제품이 아닌 개략 그림. 사용: MIL_GPU=OPTIX <bpy python> mil/assets_px_glass.py <샷,…> out/MD121/px3"""
from assets_px_lib import *
import types

def bullet(tip, s=1.0, mush=0.0, par=None, d=-1):
    """총알(개략): 코가 -X. mush=눌려 퍼진 정도"""
    r = empty("bl", (0, 0, 0)); L_ = 2.3 * (1 - .52 * mush); R_ = .36 * (1 + .75 * mush); pf = [(0, .03 + .30 * mush), (.10, .14 + .34 * mush), (.35 * (1 - .4 * mush), .26 + .32 * mush), (.75 * (1 - .4 * mush), .34 + .20 * mush), (1.1 * (1 - .45 * mush), .36 + .08 * mush), (L_ - .05, .36), (L_, .32)]
    lathe("bj", pf[:5], "copper", r, n=22); lathe("bb", pf[4:], "expl", r, n=22); lathe("bg", [(L_ * .72, .372), (L_ * .76, .372)], "dark", r, n=22)
    r.location = tip; r.scale = (s,) * 3; r.parent = par; upd(); return r
def berm():
    """흙둑·나무 말뚝·모래주머니가 있는 야외 시험장"""
    SC.terrain(flat=3.2, seed=6); q = 90; xs = np.linspace(-16, 16, q); v = []; rn = np.random.default_rng(3)
    for x in xs:
        for u in np.linspace(0, 1, 14): h = 2.6 + .5 * math.sin(x * .7) + .3 * math.sin(x * 1.9); v.append((x, 6.5 + u * 4.5 + rn.uniform(-.07, .07), h * math.sin(min(1, u * 1.25) * math.pi / 2) + rn.uniform(-.09, .09) * (u > .05) - .1))
    mesh("berm", v, [(i * 14 + j, i * 14 + j + 1, i * 14 + 15 + j, i * 14 + 14 + j) for i in range(q - 1) for j in range(13)], m("bag"))
    for i in range(9): x = -8 + i * 2; box(f"wp{i}", (x, 6.2, .8), (.22, .22, 1.8), m("bag"), bevel=.02); (i < 8) and [box(f"wr{i}{z}", (x + 1, 6.1, z), (2, .08, .26), m("bag"), bevel=.01) for z in (.35, .75, 1.15)]
    for i in range(8): SC.rock(-6 + i * 1.7, 3.0 + (i * 5 % 3) * .8, .16 + .05 * (i % 3), i)
    for i in range(10): SC.grass(-7 + i * 1.5, 2.2 + (i * 7 % 5) * .7, .34, i, 8)
CAMR = ((3.1, -3.9, 1.65), (.12, 0, 1.16), 41)
T_ = .115
def stand(thick=T_):
    M_ = m("steel")
    for s in (-1, 1): box(f"po{s}", (0, s * .84, .92), (.12, .10, 1.84), M_, bevel=.01); box(f"ft{s}", (0, s * .84, .04), (1.0, .14, .08), m("dark"), bevel=.01); rod(f"br{s}", (.42, s * .84, .08), (.04, s * .84, .95), .028, "dark"); [cyl(f"bt{s}{z}", (.07, s * .84, z), .028, .03, m("sec"), "X", verts=8) for z in (.55, 1.1, 1.65)]
    box("bm", (0, 0, .48), (.16, 1.62, .08), m("dark"), bevel=.01); box("tm", (0, 0, 1.78), (.12, 1.62, .07), m("dark"), bevel=.01)
def quad(): return dict(q0=Vector((T_ / 2, -.78, 1.74)), q1=Vector((T_ / 2, .78, 1.74)), q2=Vector((T_ / 2, .78, .52)), q3=Vector((T_ / 2, -.78, .52)), hit=Vector((T_ / 2, 0, 1.15)), sky=Vector((3.1 - 9000 * .62, -3.9 + 9000 * .78, 1.65)), edge=Vector((0, -.79, 1.0)))
def s_range():
    berm(); stand(); box("tg", (-2.6, .9, 1.0), (.05, 1.0, 1.5), m("white"), bevel=0); box("tgp", (-2.6, .9, .3), (.06, .10, .9), m("bag"), bevel=0); torus("tr", (-2.56, .9, 1.15), .30, .02, "red", rot=(0, R(90), 0)); torus("tr2", (-2.56, .9, 1.15), .12, .02, "red", rot=(0, R(90), 0)); return dict(cam=CAMR, a=quad())
def s_pane():
    """유리판만(반투명으로 겹칠 층)"""
    for i, (x, w, c) in enumerate(((.040, .035, "glass"), (.018, .008, "expl"), (-.004, .034, "teal"), (-.026, .008, "expl"), (-.045, .026, "white"))): box(f"pl{i}", (x, 0, 1.13), (w, 1.56, 1.22), m(c), bevel=0)
    return dict(cam=CAMR, a=quad())
def s_brk(i, n=14):
    """보통 유리 한 장: 맞은 자리에서 조각나 뒤(-X)로 흩어짐"""
    u = i / (n - 1) * 1.0; rn = random.Random(4); rs = [0, .07, .17, .32, .55, 1.3]; N = 13; cz = 1.15
    clip = lambda y, z: (max(-.78, min(.78, y)), max(.52, min(1.74, z)))
    for a in range(N):
        for k in range(5):
            jt = lambda aa, kk: (aa * 6.2832 / N + .16 * math.sin(aa * 2.3 + kk * 1.7), rs[kk] * (1 + .16 * math.sin(aa * 3.1 + kk)))
            P = [jt(a, k), jt(a, k + 1), jt(a + 1, k + 1), jt(a + 1, k)]
            if a == N - 1: P[2] = (jt(0, k + 1)[0] + 6.2832, jt(0, k + 1)[1]); P[3] = (jt(0, k)[0] + 6.2832, jt(0, k)[1])
            Q_ = [clip(q[1] * math.cos(q[0]), cz + q[1] * math.sin(q[0])) for q in (P if k else P[1:3] + [(0, 0)])]; c = Vector((0, sum(q[0] for q in Q_) / len(Q_), sum(q[1] for q in Q_) / len(Q_)))
            if len(set((round(q[0], 3), round(q[1], 3)) for q in Q_)) < 3: continue
            o = prism(f"g{a}_{k}", [(0, q[0] - c.y, q[1] - c.z) for q in Q_], (.02, 0, 0), "glass" if (a + k) % 3 else "snow"); d = max(0, u - k * .055); v = (3.2, 2.2, 1.5, .9, .45)[k] * rn.uniform(.7, 1.3); dr = Vector((-v, (c.y) * v * .9 + rn.uniform(-.2, .2), (c.z - cz) * v * .8 + rn.uniform(-.1, .5)))
            o.location = c + dr * d - Vector((0, 0, 2.6 * d * d)); o.location.z = max(.05, o.location.z); o.rotation_euler = (rn.uniform(-6, 6) * d, rn.uniform(-7, 7) * d, rn.uniform(-6, 6) * d)
    return dict(cam=CAMR, a=quad())
def s_bul():
    """날아오는 총알(크게, 시험장 구도)"""
    bullet((0, 0, 1.15), .13); return dict(cam=CAMR, a=dict(tip=Vector((0, 0, 1.15)), far=Vector((1, 0, 1.15)), tail=Vector((.3, 0, 1.15))))

# ---- 겹 단면 ----
LAY = [("glass", 1.05), ("expl", .16), ("teal", .85), ("expl", .16), ("snow", .62)]                    # 앞(+X)부터: 유리·접착 막·유리·접착 막·플라스틱
HH, DD = 2.75, 2.6
def plate(name, fx, bx, c, cut, z=HH, d=DD, ny=22, nz=72):
    """앞면 fx(y,z)·뒷면 bx(y,z) 사이를 채운 휜 판. y=0이 잘린 면(색 cut)"""
    ys, zs = np.linspace(0, d, ny), np.linspace(-z, z, nz); Y, Z = np.meshgrid(ys, zs, indexing="ij"); F, B = fx(Y, Z), bx(Y, Z); B = np.minimum(B, F - .01); v = np.concatenate([np.stack([F, Y, Z], -1).reshape(-1, 3), np.stack([B, Y, Z], -1).reshape(-1, 3)]); i = np.arange(ny * nz).reshape(ny, nz); o = ny * nz
    q = lambda a: np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]], -1).reshape(-1, 4).tolist(); f = q(i) + [r[::-1] for r in q(i + o)]; n0 = len(f); f += [(int(i[0, k]), int(i[0, k + 1]), int(i[0, k + 1] + o), int(i[0, k] + o)) for k in range(nz - 1)]; n1 = len(f)
    f += [(int(i[k, e]), int(i[k + 1, e]), int(i[k + 1, e] + o), int(i[k, e] + o)) for e in (0, -1) for k in range(ny - 1)]; ob = mesh(name, v.tolist(), f, m(c)); ob.data.materials.append(m(cut)); [setattr(p, "material_index", 1) for p in ob.data.polygons[n0:n1]]; ob.data.update(); return ob
XF = 1.42
def s_cut(u):
    """u 0~1: 총알이 앞 유리를 부수며 눌리고, 겹이 휘어 뒤 플라스틱이 볼록해진다"""
    x = XF; g = lambda Y, Z, w: np.exp(-(Y * Y + Z * Z) / (w * w)); amp = (.10, .22, .30, .40, .52); wd = (.9, 1.2, 1.5, 1.9, 2.3); pen = min(1.55, u * 2.4) if u < .5 else 1.2 + .35 * (1 - (1 - (u - .5) * 2) ** 2); pen = min(1.5, 1.5 * (1 - (1 - min(1, u * 1.35)) ** 2.2)); fr = np.random.default_rng(2)
    b = min(1, max(0, (u - .12) / .75)); b = b * b * (3 - 2 * b)
    for k, (c, w) in enumerate(LAY):
        x1 = x - w; a0, a1 = amp[k - 1] if k else 0, amp[k]; w0, w1 = wd[k - 1] if k else .9, wd[k]; hole = max(0, pen - (XF - x)) if k < 3 else 0
        def fx(Y, Z, x=x, a0=a0, w0=w0, hole=hole, k=k):
            r = np.sqrt(Y * Y + Z * Z); cr = hole * np.clip(1.25 - r / (.62 if k == 0 else .5), 0, 1) ** .6 + (.10 * hole * np.clip(1 - r / 1.6, 0, 1) if k == 0 else 0); return x - a0 * b * g(Y, Z, w0) - np.minimum(cr, 9)
        def bx(Y, Z, x1=x1, a1=a1, w1=w1): return x1 - a1 * b * g(Y, Z, w1)
        plate(f"L{k}", fx, bx, c, c); x = x1 - (.0)
    mu = min(1, max(0, (u - .03) / .62)); bullet((XF - pen + .02 if u else XF + .6, 0.02, 0), 1.0, mu ** .8)
    rn = random.Random(5)
    for i in range(46 if u > .03 else 0):
        a = rn.uniform(-1.3, 1.3); sp = rn.uniform(.6, 3.2); p = Vector((XF + math.cos(a) * sp * u * 1.2 + .05, rn.uniform(-.5, .8), math.sin(a) * sp * u * 1.5 + rn.uniform(-.3, .3))); SC.shard(p, rn.uniform(.03, .10) * (1.1 - .3 * u), i, rn.choice(("glass", "snow", "white")))
    return dict(cam=((3.4, -11.5, 1.6), (.42, 0, 0), 37), a=dict(tip=Vector((XF - pen, 0, 0)), hit=Vector((XF, 0, 0)), l0=Vector((XF - .5, 0, 1.5)), l1=Vector((XF - 1.13, 0, 1.5)), l2=Vector((XF - 1.6, 0, 1.5)), l3=Vector((XF - 2.14, 0, 1.5)), l4=Vector((XF - 2.55, 0, 1.5)), back=Vector((XF - 2.84 - .52 * b, 0, 0)), top=Vector((0, 0, HH))))
def s_lay(i, n=12):
    """겹이 하나씩 떨어져 보이는 분해 그림 → 붙음"""
    e = 1 - i / (n - 1); x = XF
    for k, (c, w) in enumerate(LAY): off = (2 - k) * .95 * e; plate(f"L{k}", lambda Y, Z, x=x, o=off: Y * 0 + x + o, lambda Y, Z, x=x, w=w, o=off: Y * 0 + x - w + o, c, c, z=2.3, d=3.2, ny=4, nz=6); x -= w
    return dict(cam=((5.6, -11.5, 4.2), (.05, 1.0, -.1), 33), a={f"l{k}": Vector((XF - sum(w for _, w in LAY[:k]) - LAY[k][1] / 2 + (2 - k) * .95 * e, 0, 2.3)) for k in range(5)})
def slabs(x0, y, h, w, ls, s=1.0):
    x = x0
    for k, (c, t) in enumerate(ls): t *= s; box(f"s{x0:.2f}{k}", (x - t / 2, y, h / 2), (t, w, h), m(c), bevel=0); x -= t
    return x
def s_cmp():
    """작업대 위 얇은 판·중간 판·두꺼운 판"""
    box("tbl", (0, .3, -.12), (14, 3.4, .24), m("bag"), bevel=.03); [box(f"tl{k}", (0, -1.2 + k * .62, .005), (14, .03, .02), m("dark"), bevel=0) for k in range(5)]; box("tf", (0, -1.42, -.36), (14, .1, .5), m("dark"), bevel=0); a = {}
    for i, (x, ls, s, h) in enumerate(((-1.75, LAY[:1], .32, 1.9), (-.35, LAY, .42, 2.2), (2.1, LAY[:4] + LAY[:4] + LAY[4:], .52, 2.5))): xe = slabs(x, .2, h, 1.9, ls, s); a[f"t{i}"] = Vector(((x + xe) / 2, -.75, h)); a[f"b{i}a"] = Vector((x, -.76, 0)); a[f"b{i}b"] = Vector((xe, -.76, 0)); box(f"cl{i}", ((x + xe) / 2, .2, .05), (x - xe + .3, 2.1, .1), m("steel"), bevel=.01)
    for i in range(3): bullet((-1.55 + i * 1.62, -1.02, .09), .24 + .09 * i)
    box("rul", (.2, -1.28, .02), (4.6, .16, .03), m("white"), bevel=0); [box(f"rk{k}", (-2.05 + k * .15, -1.32 if k % 5 else -1.30, .04), (.018, .06 if k % 5 else .12, .01), m("burnt"), bevel=0) for k in range(31)]
    return dict(cam=((1.5, -11.5, 3.2), (.05, 0, 1.0), 35), a=a)
def s_booth():
    """두꺼운 창이 달린 초소(밤이 되기 직전): 안에 등불"""
    SC.terrain(flat=5, seed=12); C_ = m("conc"); box("fl", (0, 0, .1), (4.4, 3.6, .2), m("rock"))
    box("lo", (0, 0, .75), (4, 3.2, 1.3), C_, bevel=.03); [box(f"co{x}{y}", (x * 1.88, y * 1.48, 2.05), (.26, .26, 1.5), C_, bevel=.02) for x in (-1, 1) for y in (-1, 1)]; box("rf", (0, 0, 2.95), (4.9, 4.1, .30), m("dark"), bevel=.04); box("rf2", (0, 0, 3.14), (4.5, 3.7, .12), m("steel"), bevel=.02); box("bw", (0, 1.4, 2.0), (3.7, .1, 1.5), m("bag"), bevel=0)
    for n, p, s in (("fw", (0, -1.52, 1.44), (3.6, .14, .12)), ("ft", (0, -1.52, 2.74), (3.6, .14, .12)), ("fm", (0, -1.52, 2.1), (.12, .14, 1.3)), ("rw", (1.92, 0, 1.44), (.14, 2.8, .12)), ("rt", (1.92, 0, 2.74), (.14, 2.8, .12))): box(n, p, s, m("dark"), bevel=.01)
    box("lp", (.2, .3, 2.66), (.9, .3, .1), m("lamp"), bevel=0); box("dk", (.2, .7, 1.5), (3.0, .7, .1), m("bag"), bevel=.01); box("mon", (-.7, .7, 1.8), (.7, .12, .46), m("dark"), bevel=.02); box("mos", (-.7, .63, 1.8), (.6, .02, .36), m("glass"), bevel=0); cyl("mug", (.5, .5, 1.62), .07, .16, m("white"), verts=12)
    for i in range(7): box(f"st{i}", (-1.7 + i * .56, -1.63, .55), (.28, .03, .5), m("expl" if i % 2 else "burnt"), rot=(0, 0, 0), bevel=0)
    rod("bar", (2.6, -2.0, 1.0), (7.0, -2.0, 1.0), .06, "white"); [rod(f"bs{k}", (3.0 + k * 1.1, -2.0, 1.0), (3.5 + k * 1.1, -2.0, 1.0), .066, "red") for k in range(4)]; box("bp", (2.6, -2.0, .55), (.35, .35, 1.1), m("dark"), bevel=.03)
    for i, (x, y, h) in enumerate(((-4.6, 5, 5.5), (-6.5, 7, 6), (5.2, 7, 6.2), (7.5, 9, 6.5), (1, 12, 6))): cyl(f"tk{i}", (x, y, .6), .16, 1.4, m("dark"), verts=6); [cyl(f"pi{i}{k}", (x, y, h * (.25 + k * .17)), h * .19 * (1 - k * .19), h * .27, m("grass" if k % 2 else "brick"), verts=9, r2=.02) for k in range(4)]
    for i in range(9): SC.grass(-4 + i * .9, -3.0 + (i * 3 % 4) * .3, .4, i, 9)
    return dict(cam=((4.4, -9.4, 2.2), (.35, 0, 2.2), 30), a=dict(w0=Vector((-1.75, -1.6, 2.68)), w1=Vector((-.06, -1.6, 2.68)), w2=Vector((-.06, -1.6, 1.5)), w3=Vector((-1.75, -1.6, 1.5)), v0=Vector((.06, -1.6, 2.68)), v1=Vector((1.75, -1.6, 2.68)), v2=Vector((1.75, -1.6, 1.5)), v3=Vector((.06, -1.6, 1.5)), hz=Vector((-3900, 9000, 2.2))), lights={"F": [(Vector((.2, .1, 2.5)), 120, .15)]})
def s_back(): berm(); return dict(cam=((2.0, -7.5, 1.3), (.3, 0, 1.75), 34), a=dict(hz=Vector((0, 9000, 1.3))))
N = 34
SHOTS = {"range": s_range, "pane": s_pane, "bul": s_bul, "back": s_back, "cmp": s_cmp, "booth": s_booth, **{f"brk{i:02d}": (lambda q=i: s_brk(q)) for i in range(14)}, **{f"lay{i:02d}": (lambda q=i: s_lay(q)) for i in range(12)}, **{f"cut{i:02d}": (lambda q=i: s_cut(q / (N - 1))) for i in range(N)}}
if __name__ == "__main__": main(SHOTS, 40)
