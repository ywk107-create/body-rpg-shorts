"""MD108 나침반 편각 3D: 산꼭대기 바위 위 지도와 나침반(comp)·자석 바늘과 자기장(field)·지구 자기장(pole: 지구 전체 → 북극 위로)·자기장 지구본(wmm)·9도 어긋난 길을 걷는 병사(off)·지도 여백 편각 그림(marg)·8도→9도(yr). 지도 등고선은 가상의 산.
사용: MIL_GPU=OPTIX <bpy python> mil/assets_px_compass.py <샷> out/px3_md108 [장 번호,…]"""
from assets_px_room import *
def tube(nm, pts, r, c, v=6):
    """이어진 관 하나(메시 1개)"""
    P = [V(p) for p in pts]; vs, fs = [], []
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); u = d.cross(V((0, 0, 1)) if abs(d.z) < .9 else V((1, 0, 0))).normalized(); w = d.cross(u); vs += [p + (u * math.cos(6.2832 * k / v) + w * math.sin(6.2832 * k / v)) * r for k in range(v)]
    for i in range(len(P) - 1): fs += [(i * v + k, i * v + (k + 1) % v, (i + 1) * v + (k + 1) % v, (i + 1) * v + k) for k in range(v)]
    return mesh(nm, vs, fs + [tuple(range(v))[::-1], tuple(range((len(P) - 1) * v, len(P) * v))], c, True)
def ringm(nm, M, r0, r1, z0, z1, c, n=64):
    """납작한 고리(통)"""
    vs = [M @ V((r * math.cos(6.2832 * i / n), r * math.sin(6.2832 * i / n), z)) for r, z in ((r0, z0), (r1, z0), (r1, z1), (r0, z1)) for i in range(n)]; return mesh(nm, vs, [(a * n + i, a * n + (i + 1) % n, ((a + 1) % 4) * n + (i + 1) % n, ((a + 1) % 4) * n + i) for a in range(4) for i in range(n)], c)
def flat(s, M, size, c, nm): return txt(s, M @ E(-90, 0, 0), size, c, .003, nm)          # 바닥에 눕힌 글자(위 = +Y)
def needle(M, a, nm="nd", s=1.0, pale=False):
    """바늘(a=북에서 서쪽으로 돈 각°). 북쪽 끝 붉은색"""
    Q_ = M @ E(0, 0, a)
    for q, c in ((1, "blanket" if pale else "red"), (-1, "steel" if pale else "paper")):
        vs = [Q_ @ V(p) for p in ((-.062 * s, 0, 0), (.062 * s, 0, 0), (0, q * .60 * s, 0), (0, 0, .034 * s), (-.062 * s, 0, -.012), (.062 * s, 0, -.012), (0, q * .60 * s, -.012))]; f = [(0, 3, 2), (3, 1, 2), (4, 6, 5), (0, 2, 6, 4), (1, 5, 6, 2)]; mesh(f"{nm}{q}", vs, f if q < 0 else [t[::-1] for t in f], c)
    if not pale: rod(nm + "p", M @ V((0, 0, -.02)), M @ V((0, 0, .06 * s)), .052 * s, "mustard", .035 * s, 20)
    return Q_ @ V((0, .60 * s, .02))
def compass(M, bez=0.0, nm="cp"):
    """손바닥 나침반(반지름 1): 놋쇠 통 + 눈금 고리 + 문자판. 북(N) = M의 +Y"""
    rod(nm + "b", M @ V((0, 0, 0)), M @ V((0, 0, .20)), 1.0, "mustard", 1.0, 64); ringm(nm + "r", M, .84, 1.03, .16, .34, "mustard"); ringm(nm + "k", M, .80, .845, .20, .30, "gun"); rod(nm + "f", M @ V((0, 0, .2)), M @ V((0, 0, .212)), .82, "paper", verts=64); B_ = M @ E(0, 0, bez)
    for k in range(72): a = 6.2832 * k / 72; l = .10 if k % 9 == 0 else .07 if k % 3 == 0 else .04; bx(f"{nm}t{k}", M @ E(0, 0, math.degrees(a)) @ T3(0, .80 - l / 2, .214), (.010 if k % 9 == 0 else .005, l / 2, .003), "red" if k == 0 else "gun", 0)
    for k in range(36): bx(f"{nm}g{k}", B_ @ E(0, 0, k * 10) @ T3(0, 1.03, .25), (.030, .022, .085), "wood", .008)
    bx(nm + "ix", B_ @ T3(0, .93, .345), (.022, .085, .008), "red", 0); [bx(f"{nm}iy{k}", B_ @ E(0, 0, k * 30) @ T3(0, .93, .343), (.010, .055, .005), "gun", 0) for k in range(1, 12)]
    for s, a in (("N", 0), ("E", -90), ("S", 180), ("W", 90)): flat(s, M @ T3(-.57 * math.sin(R(a)), .57 * math.cos(R(a)), .218), .20, "red" if s == "N" else "gun", nm + s)
    for s in (-1, 1): bx(f"{nm}h{s}", M @ T3(s * .13, -1.09, .12), (.05, .10, .06), "mustard", .015)
    tube(nm + "lp", [M @ V((.16 * math.cos(a), -1.30 + .20 * math.sin(a), .12)) for a in np.linspace(0, 6.2832, 25)], .030, "steel"); return M @ T3(0, 0, .27)
def chart(M, w=2.6, h=2.2, nm="mp", seed=5):
    """가상의 산 지도: 종이(접힌 자국) + 등고선·물길·격자"""
    n = 40; z = lambda x, y: .018 * abs(math.sin(x * 2.4)) + .012 * abs(math.sin(y * 2.9)) + .02 * max(0, abs(x) / w - .8) * 5; vs = [M @ V((-w + 2 * w * i / n, -h + 2 * h * j / n, z(-w + 2 * w * i / n, -h + 2 * h * j / n))) for j in range(n + 1) for i in range(n + 1)]; mesh(nm, vs, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], "paper")
    rn = random.Random(seed)
    for c, (cx, cy, r0) in enumerate(((-1.45, 1.05, .95), (1.55, .95, .85), (1.35, -1.25, .8), (-1.5, -1.2, .75))):
        ph = [rn.uniform(0, 6.3) for _ in range(3)]
        for k in range(5):
            r = r0 * (1 - k * .19); P = []
            for a in np.linspace(0, 6.2832, 61): q = r * (1 + .16 * math.sin(2 * a + ph[0]) + .09 * math.sin(3 * a + ph[1]) + .05 * math.sin(5 * a + ph[2])); x, y = max(-w + .1, min(w - .1, cx + q * math.cos(a))), max(-h + .1, min(h - .1, cy + q * .85 * math.sin(a))); P.append(M @ V((x, y, z(x, y) + .006)))
            tube(f"{nm}c{c}{k}", P, .011, "burnt" if k % 2 else "wood", 4)
    tube(nm + "rv", [M @ V((x, -.1 + .38 * math.sin(x * 1.3) + .1 * math.sin(x * 3.1), z(x, 0) + .008)) for x in np.linspace(-w + .1, w - .1, 60)], .026, "blue", 4)
    for k in range(-2, 3): tube(f"{nm}gx{k}", [M @ V((k * 1.0, y, z(k, y) + .004)) for y in np.linspace(-h + .1, h - .1, 24)], .006, "steel", 4); tube(f"{nm}gy{k}", [M @ V((x, k * .9, z(x, k * .9) + .004)) for x in np.linspace(-w + .1, w - .1, 24)], .006, "steel", 4)
def crag(seed=3):
    """산꼭대기 바위판(지도 자리) + 둘레 바위·풀·소나무"""
    nets("crag", lambda p: rbox(p, T3(0, .2, -.85), (3.3, 2.9, .78), .35) - .16 * (vn(p / np.array([.9, .9, .35]) + 3) - .4) - .05 * vn(p / .22), (-3.9, -3.2, -1.9), (3.9, 3.6, .35), "rock", .055); rn = random.Random(seed)
    for i in range(15): a = rn.uniform(0, 6.28); r = rn.uniform(2.9, 3.6); stone(r * math.cos(a) * 1.05, r * math.sin(a) * .85 + .2, -.05, rn.uniform(.12, .42), 50 + i, "rock")
    for k in range(3): tufts(f"tf{k}", [(r * math.cos(a), r * math.sin(a) * .85 + .2, -.12) for a, r in ((rn.uniform(0, 6.28), rn.uniform(2.75, 3.5)) for _ in range(60))], (.35, .5, .42)[k], ("grass", "khaki", "uni2")[k], 9, k)
SW = lambda i, a1=9, n0=30: a1 + 74 * math.exp(-i / 9.0) * math.cos(i * .62) * (1 if i < n0 * 3 else 0)
def s_comp():
    """바늘이 크게 흔들리다 지도 북쪽(위)에서 서쪽(왼쪽)으로 9도 돌아 멈춘다(72장)"""
    crag(); chart(T3(0, .1, .02) @ E(0, 0, 0)); [stone(x, y, .02, r, 90 + k, "rock") for k, (x, y, r) in enumerate(((-2.4, 2.05, .30), (2.45, 2.0, .26)))]; C = compass(T3(0, -.05, .06)); bx("tn", T3(0, 1.62, .06), (.022, .50, .012), "blue", 0); mesh("tnh", [(-.10, 2.02, .075), (.10, 2.02, .075), (0, 2.30, .075)], [(0, 1, 2)], "blue"); rod("pn", (1.55, -1.55, .08), (2.25, -.75, .08), .045, "teal", .04, 12); rod("pt", (1.55, -1.55, .08), (1.44, -1.676, .08), .040, "wood", .008, 12)
    def b(f, i): tip = needle(C, SW(i)); a = .35 - .5 * f; return dict(cam=((a, -4.1, 5.1), (0, .22, .05), 48), a=dict(tip=tip, c=C.translation, tn=V((0, 1.9, .08)), n1=C @ V((0, .8, 0)), hz=V((0, 90000, 0))))
    return loop(72, b, ((.35, -4.1, 5.1), (0, .22, .05), 48))
def s_field():
    """유리를 걷은 나침반: 자기장 줄을 따라 바늘이 돌아선다(56장). 줄 위로 화살표가 흐른다"""
    crag(4); C = compass(T3(0, 0, .02)); L_ = []
    for k in range(-4, 5):
        x = k * .62; P = [(x + .16 * math.sin(y * .5) * (k / 4) - .158 * y, y, .95 + .10 * math.cos(y * .7) + .10 * abs(k) * .3) for y in np.linspace(-4.5, 7, 70)]; tube(f"fl{k}", P, .020, "teal"); L_.append(P)
    def b(f, i):
        a = 9 + 95 * math.exp(-max(0, i - 6) / 8) * math.cos(max(0, i - 6) * .42); N_ = C @ T3(0, 0, .66); tip = needle(N_, a, "nd", 1.25); rod("ps", C.translation, N_.translation, .022, "steel")
        for k, P in enumerate(L_):
            for q in range(5): u = ((q + (k % 3) / 3 + i / 24) / 5) % 1; j = int(u * 68); p, p2 = V(P[j]), V(P[j + 1]); d = (p2 - p).normalized(); rod(f"ar{k}{q}", p, p + d * .24, .075, "ice", .002, 8)
        return dict(cam=((1.5 - .5 * f, -4.6, 3.3), (0, .35, .55), 46), a=dict(tip=tip, line=V(L_[7][30]), c=N_.translation, hz=V((0, 90000, 0))))
    return loop(56, b, ((1.5, -4.6, 3.3), (0, .35, .55), 46))
MP_PATH = ((81.0, -110), (82.6, -114), (84.8, -130), (86.3, 180), (86.5, 163), (86.2, 148), (85.8, 139))
from mathutils import Matrix
def planet(Rg=1.0, lines=True, tilt=10.0, spin=0.0):
    piv = bpy.data.objects.new("piv", None); bpy.context.collection.objects.link(piv); piv["keep_"] = 1; piv.rotation_mode = "ZYX"; ob0 = set(bpy.data.objects)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=Rg, segments=128, ring_count=64); o = bpy.context.object; o.name = "sea"; bpy.ops.object.shade_smooth(); o.data.materials.append(m("water")); asia(Rg, .025)
    for la in (0, 30, 60, 70, 80): tube(f"la{la}", [sph(q, la, Rg + .003) for q in np.linspace(0, 360, 97)], .0045 if la < 70 else .0028, "cream", 4)
    for lo in range(0, 360, 30): tube(f"lo{lo}", [sph(lo, la, Rg + .003) for la in np.linspace(-85, 88, 50)], .0032, "cream", 4)
    nets("ice", lambda p: np.maximum(np.abs(np.linalg.norm(p, axis=-1) - Rg - .004) - .006, -(p[..., 2] - Rg * (.972 + .016 * vn(p / .09) + .008 * vn(p / .03)))), (-.34, -.34, .90), (.34, .34, 1.03), "snow", .0065)
    rn = random.Random(4); spot = [(111 + rn.uniform(-3, 2), la) for la in np.linspace(24, 52, 13)] + [(lo, 51 + rn.uniform(-1.5, 2.5)) for lo in np.linspace(112, 146, 12)] + [(lo, 25 + rn.uniform(-2, 1)) for lo in np.linspace(112, 122, 5)]   # 해안선 자료가 끝나는 자리는 구름띠로 가린다
    for c_ in range(16): lo0, la0 = rn.uniform(150, 460), rn.uniform(-55, 58); spot += [(lo0 + q * 4.5, la0 + rn.uniform(-2, 2)) for q in range(rn.randint(3, 6))]
    for k, (lo, la) in enumerate(spot):
        n = sph(lo, la, 1.0); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1); o = bpy.context.object; o.name = f"cl{k}"; bpy.ops.object.shade_smooth(); o.data.materials.append(m("snow")); q = rn.uniform(.8, 1.3); o.matrix_world = Matrix.Translation(n * Rg * 1.03) @ V((0, 0, 1)).rotation_difference(n).to_matrix().to_4x4() @ Matrix.Diagonal((.044 * q, .034 * q, .016 * q, 1))
    if lines:
        A_ = E(0, 0, 0); d = sph(-72, 80, 1.0); Mt = V((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4()                  # 자기축(개략): 자전축에서 10도쯤 기움
        for k in range(12):
            ph = k * 30
            for j, LL in enumerate((1.55, 2.3)):
                t0 = math.asin(math.sqrt(1 / LL)); P = [Mt @ V((LL * math.sin(t) ** 3 * math.cos(R(ph)), LL * math.sin(t) ** 3 * math.sin(R(ph)), LL * math.sin(t) ** 2 * math.cos(t))) * Rg for t in np.linspace(t0, math.pi - t0, 48)]; tube(f"mf{k}{j}", P, .011, ("mustard", "teal")[j])
    for o in set(bpy.data.objects) - ob0: o.parent = piv
    return piv
def magpos(u):
    q = u * (len(MP_PATH) - 1); k = min(len(MP_PATH) - 2, int(q)); a, b = [sph(lo, la, 1.0) for la, lo in MP_PATH[k:k + 2]]; return (a + (b - a) * (q - k)).normalized()
def pins(piv, u, big_=1.0):
    M = piv.matrix_world; rod("ax", M @ V((0, 0, 1.0)), M @ V((0, 0, 1 + .30 * big_)), .010 * big_, "cream", verts=10); vs = [M @ V(p) for p in ((0, 0, 1 + .30 * big_), (.13 * big_, 0, 1 + .26 * big_), (0, 0, 1 + .21 * big_))]; mesh("fg", vs, [(0, 1, 2), (2, 1, 0)], "blue"); p = magpos(u); t = M @ (p * (1 + .24 * big_)); rod("mg", M @ p, t, .010 * big_, "gun", verts=10); nets("mb", lambda q: np.linalg.norm(q - np.array(t), axis=-1) - .040 * big_, t - V((.06,) * 3) * big_, t + V((.06,) * 3) * big_, "red", .008 * big_)
    if u > .02: tube("pth", [M @ (magpos(u * k / 24) * 1.006) for k in range(25)], .0075 * big_, "red", 6)
    return M @ V((0, 0, 1.0)), M @ p
def s_pole():
    """0~33장: 자기장에 싸인 지구 → 34~55장: 북극 위로 다가감 → 56~95장: 자북극이 캐나다 쪽에서 시베리아 쪽으로 이동"""
    piv = planet(); ln = [o for o in bpy.data.objects if o.name.startswith("mf")]
    def b(f, i):
        u = ease((i - 30) / 22); piv.rotation_euler = (R(24 + 40 * u), 0, R(-138 + 16 * min(1, i / 40))); bpy.context.view_layer.update(); mv = ease((i - 56) / 34); n, p = pins(piv, mv, 1.0 - .62 * u); M = piv.matrix_world
        for o in ln: o.hide_render = i >= 44 or (i > 34 and (int(o.name[2:-1]) * 3 + i) % 10 < i - 34)
        c = M @ V((0, 0, 1)); a, z = V((.0, -7.6, 1.2)), c + V((0, -2.0, .85)); ta, tz = V((0, 0, .72)), c + V((0, .02, .0)); return dict(cam=(tuple(a + (z - a) * u), tuple(ta + (tz - ta) * u), 48 + 22 * u), a=dict(np_=n, mp=p, ca=M @ sph(-100, 78, 1.0), sb=M @ sph(110, 76, 1.0), kr=M @ sph(127.6, 36.5, 1.03), hz=V((0, 90000, 1.2))))
    return loop(96, b, ((0, -7.6, 1.2), (0, 0, .72), 48), sun=V((.85, -.70, .60)).normalized())
def s_wmm():
    """자기장 줄에 싸여 도는 지구(40장)"""
    piv = planet()
    def b(f, i): piv.rotation_euler = (R(20), 0, R(-160 + 60 * f)); bpy.context.view_layer.update(); pins(piv, 1.0); return dict(a=dict(c=V((0, 0, 0)), hz=V((0, 90000, 1.2))))
    return loop(40, b, ((0, -7.6, 1.2), (0, 0, .72), 48), sun=V((.85, -.70, .60)).normalized())
def goff(x, y): x, y = np.asarray(x, float), np.asarray(y, float); return (fb(x * .5, y * .5, 4) - .5) * .5 * np.clip((np.abs(x + .08 * y) - 1.0) / 2, 0, 1) + (fb(x * 4, y * 4, 8, 2) - .5) * .045 + 1.5 * (fb(x * .09, y * .09, 11) - .45) * np.clip(np.abs(x) / 9 - .5, 0, 1)
def s_off():
    """뒤에서 본 걷는 병사: 곧은 길(깃발)과 9도 왼쪽으로 어긋난 길(64장)"""
    CYC, ST = 12, .33; STEP = 2 * ST * .482 / .6 / CYC; ground(goff, (-40, 40), (-6, 60), "grass", 360, 320, cx=0, cy=2, px_=1.8); g = lambda x, y: float(goff(x, y)); rn = random.Random(5); DS = 34.0; tg = math.tan(R(9))
    for k in range(4): tufts(f"tf{k}", [(X, Y, g(X, Y)) for X, Y in ((rn.uniform(-9, 9), rn.uniform(-2, 26)) for _ in range(260)) if abs(X + Y * tg / 2) > .9 + Y * .09], (.16, .24, .32, .2)[k], ("grass", "khaki", "uni2", "khaki")[k], 9, k)
    for i in range(26): Y = rn.uniform(8, 44); X = rn.choice((-1, 1)) * rn.uniform(4 + Y * .16, 22); pine(X, Y, g(X, Y) - .1, rn.uniform(2.8, 4.6), 300 + i)
    for i in range(16): X, Y = rn.uniform(-5, 5), rn.uniform(1, 14); abs(X) > 1.2 and stone(X, Y, g(X, Y), rn.uniform(.08, .28), i)
    def dash(nm, a, c, w): n = 36; [mesh(f"{nm}{k}", [(x - a * y + s * w, y, g(x - a * y, y) + .05) for y, s in ((y0, -1), (y0, 1), (y1, 1), (y1, -1)) for x in (0,)], [(0, 1, 2, 3)], c) for k in range(n) for y0, y1 in ((1.0 + (DS - 1) * k / n, 1.0 + (DS - 1) * (k + .62) / n),)]
    dash("dr", 0, "blue", .07); dash("dw", tg, "red", .07)
    for x, c in ((0, "blue"), (-DS * tg, "red")): z = g(x, DS); rod(f"fp{c}", (x, DS, z), (x, DS, z + 5.4), .09, "cream"); vs = [(x + i * .32, DS + .1 * math.sin(i), z + 5.3 - j * (1.7 - .08 * i)) for i in range(8) for j in (0, 1)]; mesh(f"fl{c}", vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(7)], c, True); mesh(f"fk{c}", vs, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(7)], c, True)
    def b(f, i):
        fr = i % CYC; d = i * STEP; x, y = -(d + 1.2) * tg, d + 1.2; M = T3(x, y, g(x, y) - .01) @ E(0, 0, 90 + 9); q = cached(("w", fr), M, lambda: person("w", walk(fr / CYC, ST, .11, 5, 0, .22, .4, True), dict(nape=-.19), ("pack", "belt"), res=.0105)); return dict(cam=((x + .75, y - 3.7, 1.95 + g(x, y)), (x + .28, y + 2.2, 1.15), 42), a=dict(tb=V((0, DS, g(0, DS) + 1.5)), tr=V((-DS * tg, DS, g(-DS * tg, DS) + 1.5)), hz=V((x, 90000, 1.95))))
    return loop(64, b, ((.75, -2.5, 1.95), (.28, 3.4, 1.15), 42), sun=V((.9, -.35, .55)).normalized())
def s_marg():
    """지도 여백의 편각 그림: 곧은 선(진북)과 9도 왼쪽 선(자북). 옆의 나침반 고리를 9도 돌려 맞춘다(40장)"""
    crag(6); M = T3(0, .1, .02); vs = [(x, y, .03 + .01 * math.sin(x * 3)) for y in (-2.4, 2.5) for x in np.linspace(-2.7, 2.7, 20)]; mesh("pp", vs, [(i, i + 1, 21 + i, 20 + i) for i in range(19)], "paper"); [bx(f"fr{k}", T3(*c), h, "gun", 0) for k, (c, h) in enumerate((((0, 2.30, .05), (2.5, .015, .006)), ((0, .22, .05), (2.5, .012, .006)), ((-2.5, .1, .05), (.015, 2.2, .006)), ((2.5, .1, .05), (.015, 2.2, .006))))]
    for c, (cx, cy) in enumerate(((-1.3, 1.35), (1.2, 1.3))):
        for k in range(4): tube(f"ct{c}{k}", [(cx + (.85 - .2 * k) * (1 + .15 * math.sin(2 * a + c)) * math.cos(a), cy + (.80 - .19 * k) * math.sin(a) * (1 + .1 * math.sin(3 * a)), .055) for a in np.linspace(0, 6.2832, 49)], .012, "burnt" if k % 2 else "wood", 4)
    o = V((-1.02, -1.75, .055)); T_ = o + V((0, 1.75, 0)); Q_ = o + V((-math.sin(R(9)) * 1.75, math.cos(R(9)) * 1.75, 0)); bx("l1", T3(*(o + T_).lerp(o, 0) * .5), (.022, .875, .012), "blue", 0); tube("l2", [o, Q_], .026, "red"); mesh("h1", [T_ + V(p) for p in ((-.09, -.02, .01), (.09, -.02, .01), (0, .22, .01))], [(0, 1, 2)], "blue"); mesh("h2", [Q_ + V(p) for p in ((-.10, -.04, .02), (.06, 0, .02), (-.05, .21, .02))], [(0, 1, 2)], "red"); tube("arc", [o + V((-math.sin(R(a)) * 1.2, math.cos(R(a)) * 1.2, .01)) for a in np.linspace(0, 9, 8)], .018, "gun"); C0_ = T3(.66, -.95, .05) @ Matrix.Scale(.98, 4)
    def b(f, i): u = ease((i - 10) / 16); C = compass(C0_ @ E(0, 0, 0), 9 * u); tip = needle(C, 9 + .8 * math.sin(i * .5)); return dict(cam=((.30 - .3 * f, -6.2, 6.2), (0, -.35, .05), 47), a=dict(tn=T_, mn=Q_, tip=tip, bz=C0_ @ V((0, .95, .3)), hz=V((0, 90000, 0))))
    return loop(40, b, ((.30, -6.2, 6.2), (0, -.35, .05), 47))
def s_yr():
    """문자판 가까이: 2011년 자리(흐린 바늘 8도)에서 지금(9도)으로(40장)"""
    crag(3); chart(T3(0, .1, .02)); C = compass(T3(0, -.05, .06)); bx("tn", C @ T3(0, .40, -.045), (.010, .40, .004), "blue", 0)
    def b(f, i): u = ease((i - 14) / 14); needle(C @ T3(0, 0, -.03), 8, "np", 1.12, True); tip = needle(C, 8 + u + .35 * math.exp(-max(0, i - 28) / 6) * math.sin(i * .9) * (i > 24), "nd", 1.12); return dict(cam=((.2 - .2 * f, -1.9, 3.1), (-.04, .28, .22), 58), a=dict(tip=tip, old=C @ V((.60 * -math.sin(R(8)), .60, 0)), n1=C @ V((0, .8, 0)), hz=V((0, 90000, 0))))
    return loop(40, b, ((.2, -1.9, 3.1), (-.04, .28, .22), 58))
SHOTS = dict(comp=s_comp, field=s_field, pole=s_pole, wmm=s_wmm, off=s_off, marg=s_marg, yr=s_yr)
if __name__ == "__main__": main(SHOTS)
