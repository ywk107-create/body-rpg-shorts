"""MD96 핫팩 3D: 눈 오는 밤 초소의 병사(hold)·속 재료 네 무더기(mix)·쇳가루가 녹스는 확대(rust)·덩어리 대 고운 가루(fine)·겉비닐 단면(film)·팔에 댄 핫팩(burn)·흐르는 물(cool). 초소는 특정 부대가 아닌 개략.
사용: MIL_GPU=OPTIX <bpy python> mil/assets_px_hotpack.py <샷> out/px3_md96 [장 번호,…]"""
from assets_px_land import *
GUARD = dict(top="uni", bot="uni2", hat="helm", hatc="helm", hand="skin", hem=.12)
def pack(nm, M, w=.060, h=.082, th=.016, c="cream", seed=0.0, sag=0.0, res=.0032):
    """부직포 핫팩: 속 가루로 울퉁불퉁한 주머니 + 눌러 붙인 테두리(이빨 자국)"""
    def f(p):
        q = loc(p, M); x, y, z = q[..., 0], q[..., 1] + sag * (q[..., 0] / w) ** 2, q[..., 2]; e = np.maximum(np.abs(x) - w, np.abs(z) - h); b = np.clip(1 - np.maximum(np.abs(x) / w, np.abs(z) / h) ** 3, 0, 1)
        t = .0022 + th * b ** .55 * (.80 + .40 * vn(q / .022 + seed)) + .0016 * vn(q / .006 + seed) * (b > .1); return np.maximum(e, np.abs(y) - t) * .7
    r = max(w, h) * 1.45; c0 = M.translation; nets(nm, f, c0 - V((r, r, r)), c0 + V((r, r, r)), c, res)
    for s in (-1, 1):                                                                     # 눌린 테두리 줄
        for k in range(11): bx(f"{nm}s{s}{k}", M @ T3(-w * .9 + k * w * .18, -.0030 + 0 * s - sag * ((-.9 + k * .18) ** 2), s * h * .95), (w * .045, .0020, h * .028), "paper", 0)
def hut():
    """나무 판자 초소: 창구멍·처마·눈 쌓인 지붕·등"""
    y = 2.3
    for k in range(11): x = -2.75 + k * .235; bx(f"hp{k}", T3(x, y + .02 * (k % 2), 1.25), (.112, .03, 1.35), "wood")
    bx("hpost", T3(-.28, y - .02, 1.3), (.07, .07, 1.4), "wood"); bx("hside", T3(-.28, y + .7, 1.3), (.03, .7, 1.35), "wood")
    bx("hw", T3(-1.22, y - .06, 1.62), (.62, .04, .40), "cream"); bx("hg", T3(-1.22, y - .09, 1.62), (.54, .02, .33), "winl", 0); bx("hm", T3(-1.22, y - .12, 1.62), (.02, .02, .33), "cream", 0); bx("hs", T3(-1.22, y - .18, 1.18), (.72, .14, .035), "wood")
    nets("hsn", lambda p: rbox(p, T3(-1.22, y - .18, 1.25), (.70, .13, .05), .04) - .03 * vn(p / .15), (-2.1, y - .45, 1.15), (-.4, y + .05, 1.42), "snow", .025)
    bx("hr", T3(-1.6, y + .3, 2.66), (1.6, .85, .06), "asph"); nets("hrs", lambda p: rbox(p, T3(-1.6, y + .3, 2.84), (1.62, .88, .15), .1) - .12 * vn(p / np.array([.6, .5, .4])), (-3.4, y - .8, 2.6), (.25, y + 1.4, 3.2), "snow", .06)
    rn = random.Random(5)
    for k in range(20): x = -3.1 + rn.uniform(0, 3.0); rod(f"ic{k}", (x, y - .56, 2.62), (x, y - .56, 2.62 - rn.uniform(.06, .26)), .020, "ice", .003, 5)
    rod("lp", (.62, 2.0, 0), (.62, 2.0, 2.45), .045, "asph", .03); rod("la", (.62, 2.0, 2.40), (.26, 2.0, 2.50), .022, "asph"); rod("lc", (.24, 2.0, 2.34), (.24, 2.0, 2.52), .16, "helm", .04, 18); rod("lb", (.24, 2.0, 2.28), (.24, 2.0, 2.36), .075, "winl", verts=12)
def gh(x, y): x, y = np.asarray(x, float), np.asarray(y, float); return (fb(x * .6, y * .6, 4) - .5) * .35 + (fb(x * 3, y * 3, 7, 2) - .5) * .06 - .05
def s_hold():
    """0~23 흔들기 반복 / 24~55 두 손으로 감싸 쥐고 숨쉬기 반복"""
    ground(gh, (-24, 24), (-4, 60), "snow", 260, 240); hut()
    for i, (x, y, h) in enumerate(((3.4, 5.5, 4.4), (5.2, 8, 5.2), (2.6, 9.5, 4.8), (7.6, 9, 6), (-5.4, 7.5, 6), (4.0, 14, 6), (1.0, 15, 6))): pine(x, y, 0, h, 700 + i, "grass", True)
    for i in range(12): stone(-1 + i * .62, 3.6 + .3 * (i % 3), 0, .30 + .1 * (i % 2), 30 + i, "snow", (1.6, 1, .8))
    def b(f, i):
        sh = i < 24
        if sh: s = math.sin(2 * math.pi * i / 6); z, x, rz = 1.19 + .055 * s, .33, 12 * math.cos(2 * math.pi * i / 6); br = 0
        else: j = (i - 24) / 32; br = math.sin(2 * math.pi * j); z, x, rz = 1.205 + .006 * br, .30, 0
        hd = (9 + (2 * math.sin(2 * math.pi * i / 12)) if sh else 16 + 2 * br)
        k = pose(pel=(0, 0, .93), chest=(4 + .8 * br, 0, 0), head=(hd, 0, 0), hl=(x - .015, .100, z - .075), hr=(x - .015, -.100, z - .075), el=(-.4, .9, -1), er=(-.4, -.9, -1), gl=(.22, -.42, 1), gr=(.22, .42, 1), pl=(-.35, 1, 0), pr=(-.35, -1, 0), grip=.34)
        q = person("s", k, GUARD, ("scarf", "belt"), M=T3(0, 0, 0) @ E(0, 0, -68), res=.0095, puff=.12); M = T3(0, 0, 0) @ E(0, 0, -68) @ T3(x + .035, 0, z + .035) @ E(0, 6, 0) @ E(0, 0, 90) @ E(0, rz * .5, 0); pack("pk", M, sag=.012)
        return dict(a=dict(pack=M.translation, mouth=E(0, 0, -68) @ V((.17, 0, 1.52)), lamp=V((.24, 2, 2.30)), hz=V((0, 90000, 1.30))))
    return loop(56, b, ((.42, -2.05, 1.54), (.07, 0, 1.525), 47), amb=.15)

def s_shake():
    """손·핫팩만 크게: 얼굴은 화면 위 바깥(24장 반복)"""
    ground(gh, (-24, 24), (-4, 60), "snow", 260, 240); hut()
    for i, (x, y, h) in enumerate(((3.4, 5.5, 4.4), (5.2, 8, 5.2), (2.6, 9.5, 4.8))): pine(x, y, 0, h, 700 + i, "grass", True)
    def b(f, i):
        s, c = math.sin(2 * math.pi * i / 6), math.cos(2 * math.pi * i / 6); z, x, rz = 1.128 + .032 * s, .33, 14 * c
        k = pose(pel=(0, 0, .93), chest=(4, 0, 0), head=(9, 0, 0), hl=(x - .015, .100, z - .075), hr=(x - .015, -.100, z - .075), el=(-.4, .9, -1), er=(-.4, -.9, -1), gl=(.22, -.42, 1), gr=(.22, .42, 1), pl=(-.35, 1, 0), pr=(-.35, -1, 0), grip=.34)
        person("s", k, GUARD, ("scarf", "belt"), M=T3(0, 0, 0) @ E(0, 0, -68), res=.0065, puff=.12); M = T3(0, 0, 0) @ E(0, 0, -68) @ T3(x + .035, 0, z + .035) @ E(0, 6, 0) @ E(0, 0, 90) @ E(0, rz * .5, 0); pack("pk", M, sag=.012)
        return dict(a=dict(pack=M.translation, hz=V((0, 90000, 1.30))))
    return loop(24, b, ((.36, -1.68, 1.27), (.137, -.34, 1.18), 88), amb=.15)

# ---------------- 확대: 가루 ----------------
def grain(nm, c, r, seed, mt, res=None):
    c = np.array(c, float)
    if mt == "salt":                                                                      # 소금 = 네모난 결정
        M = T3(*c) @ E(seed * 37 % 70 - 30, seed * 53 % 60 - 30, seed * 71 % 90); return bx(nm, M, (r * .72, r * .72, r * .72), "salt", r * .08)
    if mt == "khaki":                                                                     # 질석 = 겹겹이 벌어진 판
        M = T3(*c) @ E(seed * 37 % 50 - 25, seed * 53 % 50 - 25, seed * 71 % 90)
        for k in range(6): bx(f"{nm}_{k}", M @ T3(0, 0, (k - 2.5) * r * .24) @ E(0, (k % 3 - 1) * 5, k * 4), (r * .86, r * .66, r * .085), "khaki" if k % 2 else "mustard", r * .02)
        return
    pit = .30 if mt == "gun" else .10
    return nets(nm, lambda p: np.linalg.norm((p - c) / np.array([1.08, 1, .92]), axis=-1) - r * (.62 + .52 * vn((p - c) / (r * .75) + seed * 3.3) + .16 * vn((p - c) / (r * .26) + seed)) + r * pit * np.clip(vn((p - c) / (r * .17) + seed * 5) - .62, 0, 1) * 1.6, [v - r * 1.35 for v in c], [v + r * 1.35 for v in c], mt, res or max(.014, r / 17))
def painter(o, seed=0):
    """면마다 녹 번지는 순서값을 매겨 두고, 매 장 재질 번호만 바꾼다(빠름)"""
    me = o.data; me.materials.append(m("rust")); me.materials.append(m("red")); c = np.array([tuple(p.center) for p in me.polygons]); n = vn(c / .17 + seed) * .55 + vn(c / .055 + seed) * .30 + vn(c / .025 + seed) * .15
    def go(u, hot=0.0): t = 1.0 - 1.15 * u; k = (n > t).astype(int); k[(n > t) & (n < t + .045 * hot)] = 2; me.polygons.foreach_set("material_index", k); me.update()
    return go
_mo = {}
def ball_(nm, c, r, mt):
    if mt not in _mo:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=9, radius=1); s0 = bpy.context.object; bpy.ops.object.shade_smooth(); me = s0.data.copy(); me.materials.clear(); me.materials.append(m(mt)); me.use_fake_user = True; _mo[mt] = me; clear([s0])
    o = bpy.data.objects.new(nm, _mo[mt]); bpy.context.collection.objects.link(o); o.location = c; o.scale = (r,) * 3; return o
def oxy(nm, c, a, r=.075):
    u = V((math.cos(a), .35 * math.sin(a * 1.7), math.sin(a))) * r * .72; ball_(nm + "a", V(c) + u, r, "water"); ball_(nm + "b", V(c) - u, r, "water")
IR = [(0, 0, 0, .56), (-.98, .10, .50, .46), (.95, .15, -.45, .50), (-.62, .20, -.86, .48), (.62, .25, .92, .44), (-.45, .35, 1.32, .40), (.10, .30, -1.45, .46), (1.42, .5, .50, .42), (-1.45, .45, -.35, .42), (-1.25, .5, 1.25, .40), (1.25, .5, -1.38, .42), (-1.2, .5, -1.62, .42), (1.05, .6, 1.72, .40), (-.10, .55, 2.10, .40), (.55, .6, -2.15, .42), (-.55, .6, -2.35, .40), (-1.6, .7, 2.1, .4), (1.65, .7, -2.3, .4)]
def s_rust():
    """0~83 산소가 달라붙으며 녹이 번진다(소금·숯 알갱이 사이) / 84~119 다 녹슬고 산소가 그냥 지나간다"""
    go = [painter(grain(f"g{k}", (x, y, z), r, k, "steel"), k) for k, (x, y, z, r) in enumerate(IR)]
    for k, (x, y, z, r) in enumerate(((.52, -.42, .42, .20), (-.52, -.35, -.38, .18), (-.30, -.25, .74, .17), (1.35, -.1, .02, .18), (-1.42, 0, .85, .17), (.35, -.1, -.92, .18), (1.0, .1, -1.0, .15), (.15, .0, 1.62, .17), (-.95, .1, -1.35, .17))): grain(f"s{k}", (x, y, z), r, k + 2, "salt")
    for k, (x, y, z, r) in enumerate(((-.44, -.40, .22, .21), (.56, -.40, -.52, .22), (1.05, -.05, .42, .22), (-1.05, .0, -.25, .20), (-.05, -.05, -.80, .19), (-.80, .05, 1.02, .22), (.25, -.05, .95, .18), (-1.62, .1, -1.05, .2), (.05, .1, -2.0, .2))): grain(f"c{k}", (x, y, z), r, k + 9, "gun")
    for k, (x, y, z, r) in enumerate(((1.62, .2, 1.15, .30), (-1.62, .3, .35, .28), (-.2, .3, -1.95, .26))): grain(f"v{k}", (x, y, z), r, k + 3, "khaki")
    for k in range(60): rn = random.Random(k); grain(f"b{k}", (rn.uniform(-3, 3), rn.uniform(1.4, 2.6), rn.uniform(-4, 4)), rn.uniform(.35, .55), 60 + k, ("steel", "gun", "steel", "rust")[k % 4], .05)
    rn = random.Random(4); ox = []
    for k in range(34):
        g = IR[(k * 5) % 9]; a = rn.uniform(0, 6.28); e = V((g[0] + g[3] * .8 * math.cos(a), g[1] - g[3] * .75, g[2] + g[3] * .8 * math.sin(a))); ox.append((V((e.x + rn.uniform(-1.4, 1.4), -2.2, e.z + rn.uniform(-1.6, 1.6))), e, rn.uniform(0, 76), rn.uniform(0, 6)))
    def b(f, i):
        u = .78 * ease(i / 84) if i < 84 else .78 + .32 * ease((i - 84) / 26); hot = 1 if i < 90 else max(0, 1 - (i - 90) / 14)
        for k, g in enumerate(go): g(max(0, min(1.1, u * (1.12 if k < 6 else .95) - (k % 4) * .03)), hot)
        for k, (s, e, t0, a) in enumerate(ox):
            q = (i - t0) / 16
            if 0 <= q < 1.18 and i < 88: c = s.lerp(e, min(1, q) ** .8); oxy(f"o{k}", c, a + i * .10 * (1 - min(1, q)), .075 * (1 if q < 1 else 1 - (q - 1) / .2))
        if i >= 84:
            for k in range(7): t = ((i - 84) * .035 + k * .143) % 1; oxy(f"p{k}", V((-1.7 + 3.4 * t, -1.0 - .1 * (k % 3), -1.1 + .40 * k + .3 * math.sin(t * 5 + k))), i * .06 + k)
        a = i / 120; return dict(cam=((.9 - 1.5 * a, -5.4 + .5 * a, .5 - .3 * a), (0, 0, .05), 46), a=dict(iron=V((.05, -.5, .1)), salt=V((.52, -.55, .42)), carb=V((-.44, -.6, .22)), hot=V((0, -.4, 0))))
    return dict(cam=((.9, -5.4, .5), (0, 0, .05), 46), n=120, anim=_wrap(b, 120), amb=.13)
def _wrap(b, n):
    st = [[]]
    def an(i): clear(st[0]); o0 = set(bpy.data.objects); r = b(i / n, i); st[0] = [o for o in bpy.data.objects if o not in o0]; return r
    return an
def board(y0=-3.3, y1=2.6, w=3.4):
    """눈 덮인 초소 창턱(나무판)"""
    for k in range(7): nets(f"bd{k}", lambda p, k=k: rbox(p, T3(0, y0 + .42 + k * .84, -.10), (w, .405, .09), .03) + .012 * np.sin(p[..., 1] * 26 + 3 * vn(p / np.array([.9, .2, .3]) + k)) * (p[..., 2] > -.05), (-w - .1, y0 - .05 + k * .84, -.25), (w + .1, y0 + .9 + k * .84, .06), "wood", .034)
    ground(lambda X, Y: gh(X * .5, Y * .5) - 1.6, (-40, 40), (-3, 120), "snow", 160, 200, "sg")
    for i in range(11): stone(-3.4 + i * .68, y1 + .1, .02, .30 + .06 * (i % 3), 130 + i, "snow", (1.4, .8, .7))
    for i, (x, y, h) in enumerate(((-3.2, 9, 5.4), (3.5, 10, 6), (6, 15, 8), (-6.5, 14, 8), (0.4, 17, 7))): pine(x, y, -1.6, h, 740 + i, "grass", True)
HEAP = (("steel", -1.05, -.72, .030, 0), ("salt", -.05, -1.0, .034, 7), ("gun", .95, -.72, .036, 14), ("khaki", .52, -.02, .060, 21))
def s_mix():
    """핫팩 귀퉁이를 잘라 속 가루가 네 무더기로 갈라져 쌓인다(48장)"""
    board(); M = T3(-.30, .75, .42) @ E(-52, 0, 0) @ E(0, 0, 0); S_ = 9.2; rn = random.Random(3); G = []
    pack("pk", M, .060 * S_, .078 * S_, .017 * S_, "cream", 0, 0, .030)
    for h, (mt, x, y, r, t0) in enumerate(HEAP):
        n = 170 if mt != "khaki" else 60; R_ = .40
        for k in range(n):
            u = k / n; a = k * 2.4; q = R_ * math.sqrt(rn.random()) * (.45 + .55 * min(1, u * 1.6)); z = max(0, (.30 * (1 - q / R_) * u * 1.15)) + r * .5; pr = _proto(mt, r * rn.uniform(.8, 1.35), k % 5); G.append((pr, V((x + q * math.cos(a), y + q * math.sin(a) * .85, z)), t0 + 20 * u, (rn.uniform(0, 6), rn.uniform(0, 6), rn.uniform(0, 6)), rn.uniform(.8, 1.35)))
    def b(f, i):
        for k, (me, p, t0, r, sc) in enumerate(G):
            v = (i + 3 - t0) / 5
            if v <= 0: continue
            o = bpy.data.objects.new(f"q{k}", me); bpy.context.collection.objects.link(o); w = max(0, 1 - v); o.location = p + V((0, 0, 1.5 * w)); o.rotation_euler = (r[0] + w * 3, r[1], r[2]); o.scale = (sc,) * 3
        a = i / 48; return dict(cam=((.35 - .35 * a, -4.0 + .15 * a, 2.75), (-.02, -.05, .34), 29.5), a=dict(iron=V((-1.05, -.72, .28)), salt=V((-.05, -1.0, .28)), carb=V((.95, -.72, .28)), verm=V((.52, -.02, .30)), hz=V((0, 90000, 2.75))))
    return dict(cam=((.35, -4.0, 2.75), (-.02, -.05, .34), 29.5), n=48, anim=_wrap(b, 48))
_pr = {}
def _proto(mt, r, k):
    if (mt, k) not in _pr:
        r = dict((h[0], h[3]) for h in HEAP).get(mt, .045); o0 = set(bpy.data.objects); grain("z", (0, 0, 0), r, k + 1, mt, r / 4); new = [o for o in bpy.data.objects if o not in o0]
        bpy.context.view_layer.update()
        for o in new: o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4);
        if len(new) > 1:
            bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in new]; bpy.context.view_layer.objects.active = new[0]; bpy.ops.object.join(); new = [new[0]]
        me = new[0].data; me.use_fake_user = True; bpy.data.objects.remove(new[0]); _pr[(mt, k)] = me
    return _pr[(mt, k)]
def s_fine():
    """같은 양의 쇠: 왼쪽 한 덩어리 / 오른쪽 고운 가루 더미. 공기 알갱이가 닿은 곳부터 녹슨다(44장)"""
    board(); lump = painter(grain("L", (-.82, 0, .50), .56, 5, "steel", .022), 5); rn = random.Random(9); G = []; HP = []
    for k in range(560):
        u = k / 560; a = k * 2.4; q = .74 * math.sqrt(rn.random()) * (1 - .35 * u); z = max(0, .62 * (1 - q / .76) * u) + .03; me = _proto("steel", .05, k % 5); o = bpy.data.objects.new(f"q{k}", me); bpy.context.collection.objects.link(o); o.location = (.82 + q * math.cos(a), q * math.sin(a) * .85, z); o.rotation_euler = (rn.uniform(0, 6), rn.uniform(0, 6), rn.uniform(0, 6)); s = rn.uniform(1.5, 2.2); o.scale = (s,) * 3; HP.append((o, rn.random() + .25 * (1 - z)))
    rst = {k: _proto("rust", .05, k) for k in range(5)}; ox = [(rn.uniform(-.75, .75), rn.uniform(-.65, .3), rn.uniform(0, 34), rn.uniform(0, 6)) for _ in range(46)]
    def b(f, i):
        u = ease((i - 4) / 38); lump(.30 * u)
        for k, (o, h) in enumerate(HP): o.data = rst[k % 5] if h < 1.2 * u else _proto("steel", .05, k % 5)
        for k, (x, y, t0, a) in enumerate(ox):
            q = (i - t0) / 12
            if 0 <= q < 1: s = 1 if k % 4 else -1; r = math.hypot(x, y); z = (.62 * max(0, 1 - r / .76) + .10) if s > 0 else .55 + .52 * math.sqrt(max(0, 1 - (r / .6) ** 2)) * (r < .6); oxy(f"o{k}", V((.82 * s + x, y - .1, z + 1.3 * (1 - q) ** 1.3)), a + i * .12, .040)
        a = i / 44; return dict(cam=((.4 - .5 * a, -4.3 + .2 * a, 1.75), (0, 0, .52), 33), a=dict(l=V((-.82, -.3, .95)), r=V((.82, -.2, .66)), hz=V((0, 90000, 1.75))))
    return dict(cam=((.4, -4.3, 1.75), (0, 0, .52), 33), n=44, anim=_wrap(b, 44))
def s_film():
    """겉비닐 봉투(앞을 잘라 속 핫팩이 보임). 산소가 부딪혀 튕겨 나간다(44장)"""
    board(); S_ = 8.6; M = T3(0, .15, .98) @ E(-14, 0, 0) @ E(0, 0, 0); w, h = .072 * S_, .112 * S_
    def f(p):
        q = loc(p, M); x, y, z = q[..., 0], q[..., 1], q[..., 2]; b = np.clip(1 - np.maximum((np.abs(x) / w) ** 6, (np.abs(z) / (h * .92)) ** 6), 0, 1); t = .018 + .20 * b ** .6 + .035 * b * (vn(np.stack([x / .34 + z * .8, z / .10, y * 0], -1)) - .5) + .02 * b * (vn(q / .07) - .5); sh = np.abs(np.abs(y) - t) - .016; e = np.maximum(np.abs(x) - w, np.abs(z) - h - .022 * np.sign(np.sin(x * 48))); d = np.maximum(sh, e)
        cut = np.maximum(np.sqrt((x + .02) ** 2 / .20 + (z + .10) ** 2 / .32) - 1 + .10 * (vn(np.stack([np.arctan2(x, z + .1) * 3, 0 * x, 0 * x], -1) + 5) - .5), y); return np.maximum(d, -cut * .4) * .7
    nets("fm", f, (-w - .1, -.45, -.15), (w + .1, .75, 2.12), "teal", .020); pack("pk", M @ T3(0, .0, -.02), .067 * S_, .098 * S_, .015 * S_, "cream", 2, 0, .026)
    for s in (-1, 1):
        for k in range(15): bx(f"cr{s}{k}", M @ T3(-w * .93 + k * w * .133, -.030, s * h * .94), (.012, .010, h * .045), "glass", 0)
    rn = random.Random(7); ox = [(rn.uniform(0, 6.28), rn.uniform(0, 44), rn.uniform(0, 6)) for _ in range(20)]
    def b(f, i):
        for k, (a, t0, r) in enumerate(ox):
            q = ((i - t0) % 44) / 22
            if q < 1: d = abs(1 - 2 * q); e = V((w * 1.12 * math.cos(a), -.25 - .20 * abs(math.sin(a * 3)), .98 + h * 1.02 * math.sin(a))); far = V((1.35 * math.cos(a), -1.0, 1.0 * math.sin(a))) ; oxy(f"o{k}", e + far * d ** 1.1 * .8, r + i * .12, .062)
        a = i / 44; return dict(cam=((.75 - .5 * a, -5.0 + .25 * a, 1.65), (0, .1, .90), 43), a=dict(film=V((.50, -.12, 1.62)), pack=V((-.05, -.1, .85)), hz=V((0, 90000, 1.65))))
    return dict(cam=((.75, -5.0, 1.65), (0, .1, .90), 43), n=44, anim=_wrap(b, 44))

# ---------------- 저온화상 ----------------
def arm(M, soap=0):
    """걷은 소매 + 맨 팔뚝 + 손(손바닥 위). M: +X=손끝 쪽. 반환 painter(붉은 자리)"""
    Me = M; k = pose(hl=(.50, .185, 1.44), gl=(1, 0, -.02), pl=(0, .05, -1), el=(0, 0, -1), grip=.22, chest=(0, 0, 0)); T0 = M @ T3(-.50, -.185, -1.44)
    person("h", k, dict(top="uni", bot="uni2", hand="skin"), (), M=T0, res=.007, cut=("top", "legs", "head", "boot0", "boot1", "hand1")); cy = lambda a: Me @ V(a); G = lambda p: loc(p, Me)
    o = nets("fa", lambda p: smin(np.hypot(G(p)[..., 1], G(p)[..., 2] * 1.12) - (.030 + .020 * np.clip((-G(p)[..., 0]) / .20, 0, 1) - .004 * np.sin(np.clip(-G(p)[..., 0] / .30, 0, 1) * 3.14)), np.abs(G(p)[..., 0] + .15) - .17, -.01) if 0 else np.maximum(np.hypot(G(p)[..., 1], G(p)[..., 2] * 1.12) - (.030 + .019 * np.clip(-G(p)[..., 0] / .20, 0, 1)), np.abs(G(p)[..., 0] + .15) - .172), *_bb(Me, (-.34, -.08, -.08), (.04, .08, .08)), "skin", .0042)
    for j, (x, r) in enumerate(((-.285, .066), (-.335, .070), (-.42, .072))): nets(f"sl{j}", lambda p, x=x, r=r: np.maximum(np.abs(np.hypot(G(p)[..., 1], G(p)[..., 2]) - r + .012 * vn(p / .035 + j)) - .009, np.abs(G(p)[..., 0] - x) - (.030 if j < 2 else .075)), *_bb(Me, (x - .09, -.10, -.10), (x + .09, .10, .10)), "uni" if j else "uni2", .0065)
    me = o.data; me.materials.append(m("red")); c = np.array([tuple(Me.inverted() @ p.center) for p in me.polygons]); d = np.hypot((c[:, 0] + .135) / 1.5, c[:, 1]) + 9 * (c[:, 2] < 0); n = vn(c / .012 + 3)
    def go(u): t = u * .062 - d; me.polygons.foreach_set("material_index", ((t > -.004) & (n < .30 + np.clip(t / .035, 0, 1) * .75)).astype(int)); me.update()
    return go
def _bb(M, a, b): q = np.array([tuple(M @ V((x, y, z))) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])]); return q.min(0), q.max(0)
def s_burn():
    """탁자 위 팔뚝: 핫팩을 대고 있다(0~19) → 들어 올리니 붉은 자국이 번져 있다(44장)"""
    for k in range(6): nets(f"tb{k}", lambda p, k=k: rbox(p, T3(0, -.40 + k * .19, -.08), (1.4, .092, .02), .006) + .003 * np.sin(p[..., 1] * 130 + 3 * vn(p / np.array([.25, .05, .1]) + k)) * (p[..., 2] > -.07), (-.75, -.50 + k * .19, -.11), (.75, -.30 + k * .19, -.05), "wood", .010)
    bx("wall", T3(0, 1.05, .6), (3, .05, 1.4), "wall"); bx("wr", T3(0, .99, .16), (3, .02, .02), "wood"); rod("cup", (.34, .42, -.06), (.34, .42, .08), .050, "blue", .054, 22); rod("cupi", (.34, .42, .079), (.34, .42, .082), .046, "gun", verts=22); torus_ = [rod(f"cu{k}", (.39 + .032 * math.sin(k * .5236), .42, .01 - .030 * math.cos(k * .5236)), (.39 + .032 * math.sin((k + 1) * .5236), .42, .01 - .030 * math.cos((k + 1) * .5236)), .007, "blue") for k in range(6)]
    nets("hl", lambda p: np.maximum(np.abs(np.linalg.norm((p - np.array([-.34, .50, -.06])) / np.array([1.15, 1, 1]), axis=-1) - .15) - .007, .0 - p[..., 2] - .06), (-.55, .32, -.07), (-.13, .70, .13), "helm", .010)
    M = T3(.12, 0, 0) @ E(0, 0, 14); go = arm(M)
    def b(f, i):
        u = ease(i / 40); go(.25 + .75 * u); l = ease((i - 14) / 16); pack("pk", M @ T3(-.135 + .02 * l, .015 + .05 * l, .062 + .13 * l) @ E(90 + 30 * l, 0, 8), .052, .070, .013, "cream", 1, -.016 * (1 - l), .0036)
        a = i / 44; return dict(cam=((.13 - .06 * a, -.90 + .05 * a, .54), (.03, .03, .035), 42), a=dict(red=M @ V((-.135, 0, .045)), pack=M @ V((-.12, .06, .19)), hz=V((0, 90000, .54))))
    return dict(cam=((.13, -.90, .54), (.03, .03, .035), 42), n=44, anim=_wrap(b, 44))
def s_cool():
    """수도꼭지에서 흐르는 물이 붉은 자리를 지나 세면대로(24장 반복)"""
    w = .62
    nets("bs", lambda p: np.maximum(np.maximum(rbox(p, T3(0, .10, -.22), (w, .42, .17), .06), -rbox(p, T3(0, .06, -.13), (w - .06, .33, .20), .05)), -9 + 0 * p[..., 0]), (-.72, -.42, -.42), (.72, .62, .0), "cream", .013); bx("fl", T3(0, .15, -.45), (3, 2, .03), "wall")
    for a in range(-6, 7):
        for c in range(-3, 6): bx(f"tl{a}{c}", T3(a * .20 + (.1 if c % 2 else 0), .64, .06 + c * .125), (.096, .018, .0585), "wall" if (a * 3 + c) % 7 else "glass", .004)
    rod("p0", (0, .62, .30), (0, .50, .30), .026, "steel"); pts = [V((0, .50, .30)), V((0, .40, .325)), V((0, .28, .335)), V((0, .17, .325)), V((0, .10, .29)), V((0, .085, .245))]; [rod(f"p{k+1}", a, b, .021, "steel") for k, (a, b) in enumerate(zip(pts, pts[1:]))]; [ball_(f"pj{k}", p, .0215, "steel") for k, p in enumerate(pts)]; rod("nz", (0, .084, .250), (0, .083, .215), .026, "steel")
    rod("vh", (0, .47, .32), (0, .47, .40), .012, "steel"); [rod(f"vv{k}", (0, .47, .395), (.065 * math.cos(k * 1.57 + .5), .47 + .065 * math.sin(k * 1.57 + .5), .395), .010, "red" if k % 2 else "steel") for k in range(4)]
    for k in range(3): nets(f"fg{k}", lambda p, k=k: rbox(p, T3(.46, .30, .035 + k * 0), (.075, .05, .018), .012), (.36, .22, .0), (.55, .38, .07), "salt", .008) if k == 0 else None
    M = T3(.135, .085, .015) @ E(-4, 0, 6); go = arm(M); go(1.0)
    def b(f, i):
        ph = i / 24 * 2 * math.pi
        nets("w1", lambda p: np.hypot(p[..., 0] - .002 * np.sin(p[..., 2] * 60 + ph * 2), p[..., 1] - .083) - (.0135 + .003 * np.sin(p[..., 2] * 70 + ph * 2) + .10 * np.clip(.075 - p[..., 2], 0, .03)), (-.03, .05, .045), (.03, .12, .22), "water", .0045)
        G = lambda p: loc(p, M)
        nets("w2", lambda p: np.maximum(np.hypot(G(p)[..., 1], G(p)[..., 2] * 1.12) - .0545 - .004 * np.sin(G(p)[..., 0] * 90 + ph) * np.cos(np.arctan2(G(p)[..., 1], G(p)[..., 2]) * 5 - ph), np.maximum(np.abs(G(p)[..., 0] + .135) - .026 - .016 * vn(np.stack([np.arctan2(G(p)[..., 1], G(p)[..., 2]) * 2.4 - f * 0, f * 0 + 0 * p[..., 0], 0 * p[..., 0]], -1)) - .010 * np.sin(np.arctan2(G(p)[..., 1], G(p)[..., 2]) * 4 - ph), -9)), (-.09, -.01, -.06), (.09, .17, .10), "water", .0055)
        for s in (-1, 1): nets(f"w3{s}", lambda p, s=s: np.hypot((p[..., 0] - .012 * s - .004 * np.sin(p[..., 2] * 40 + ph)) / 1.5, p[..., 1] - .085 - .030 * s) - (.0095 + .0035 * np.sin(p[..., 2] * 55 + ph * 2 + s)), (-.05, .02, -.30), (.06, .15, -.015), "water", .0055)
        nets("w4", lambda p: np.abs(p[..., 2] + .29) - .008 - .010 * np.sin(np.hypot(p[..., 0], p[..., 1] - .08) * 55 - ph * 2) * np.exp(-np.hypot(p[..., 0], p[..., 1] - .08) * 5), (-.55, -.26, -.33), (.55, .38, -.25), "water", .012); rn = random.Random(2)
        for k in range(16): t = (i / 24 + rn.random()) % 1; a = rn.uniform(0, 6.28); r = rn.uniform(.05, .13); ball_(f"d{k}", (r * t * 1.6 * math.cos(a), .083 + r * t * math.sin(a), .075 + .10 * t - .30 * t * t), .0055, "salt")
        s = math.sin(2 * math.pi * f); return dict(cam=((.10 + .02 * s, -.98, .50), (.035, .08, .035), 41), a=dict(red=M @ V((-.10, -.02, .05)), hz=V((0, 90000, .5))))
    return dict(cam=((.10, -.98, .50), (.035, .08, .035), 41), n=24, anim=_wrap(b, 24))
SHOTS = dict(hold=s_hold, shake=s_shake, rust=s_rust, mix=s_mix, fine=s_fine, film=s_film, burn=s_burn, cool=s_cool)
if __name__ == "__main__": main(SHOTS)
