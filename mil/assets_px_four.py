"""MD147 접경지역 네 고장 3D(모두 개략 풍경, 군 시설·부대 표시 없음): 자작나무 숲, 용암대지와 협곡(육각 돌기둥), 그릇 모양 분지, 돼지와 뱀 전설, 언 강 낚시, 나무 심기. 지도는 assets_px_map.
샷: fw(숲을 뚫고 달리다 솟구침 52) ch(용암 → 식음 → 협곡 60) yp(분지가 그릇이 됨 52) pg(튜브 낀 여행자와 돼지 52) ic(언 강 52) ij(병든 소나무 → 심기 → 자람 → 하늘로 106)
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_four.py 샷,샷 out/MD147/px3 [장번호]"""
from assets_px_gen import *
from mathutils import Vector, Matrix
import assets_px_fish as FI
S.M.update(pigp=(.94, .46, .44), pigd=(.80, .30, .32), snk=(.22, .50, .10))
FPS = 15; P_ = Vector

# ---------------- 자작나무 ----------------
def leaves(name, blobs, n, c, seed, sz=.34):
    """잎 뭉치: 타원체 안에 잎 조각을 흩뿌린다"""
    rn = random.Random(seed); vs, fs = [], []
    for k in range(n):
        x, y, z_, r, q = blobs[k % len(blobs)]; a, b, u = rn.uniform(0, 6.283), math.acos(rn.uniform(-1, 1)), rn.random() ** .45; p = P_((x + r * u * math.sin(b) * math.cos(a), y + r * u * math.sin(b) * math.sin(a), z_ + q * u * math.cos(b))); w = sz * rn.uniform(.6, 1.25); t1 = P_((rn.uniform(-1, 1), rn.uniform(-1, 1), rn.uniform(-.7, .7))).normalized(); t2 = t1.cross(P_((rn.uniform(-1, 1), rn.uniform(-1, 1), rn.uniform(-1, 1)))).normalized(); i = len(vs); vs += [p - t1 * w, p + t2 * w * .55, p + t1 * w, p - t2 * w * .55]; fs.append((i, i + 1, i + 2, i + 3))
    return mesh(name, vs, fs, c)
class Tree:
    """한 그루를 만들어 메시를 나눠 쓰며 여러 자리에 심는다"""
    def __init__(s, seed, h=11.0, r=.155):
        rn = random.Random(seed); b = set(bpy.data.objects); s.h = h; k1 = [(0, 0, 0)] + [(rn.uniform(-.14, .14), rn.uniform(-.14, .14), h * q) for q in (.25, .5, .75)] + [(rn.uniform(-.2, .2), 0, h)]; V_, F__ = [], []; n = 10
        for j in range(33):
            u = j / 32; q = u * 4; i = min(3, int(q)); f = q - i; cx, cy = k1[i][0] + (k1[i + 1][0] - k1[i][0]) * f, k1[i][1] + (k1[i + 1][1] - k1[i][1]) * f; rr = r * (1 - .82 * u) * (1.35 if j == 0 else 1.08 if j == 1 else 1); V_ += [(cx + rr * math.cos(6.283 * a / n), cy + rr * math.sin(6.283 * a / n), h * u) for a in range(n)]
        F__ = [(j * n + a, j * n + (a + 1) % n, (j + 1) * n + (a + 1) % n, (j + 1) * n + a) for j in range(32) for a in range(n)]; mesh("bt", V_, F__, "birch", True); vs, fs = [], []
        for _ in range(46):                                                                         # 껍질의 검은 가로 흉터
            u = rn.random() ** 1.2 * .8; q = u * 4; i = min(3, int(q)); f = q - i; cx, cy = k1[i][0] + (k1[i + 1][0] - k1[i][0]) * f, k1[i][1] + (k1[i + 1][1] - k1[i][1]) * f; rr = r * (1 - .82 * u) * 1.05; a0 = rn.uniform(0, 6.283); w = rn.uniform(.35, 1.1); hh = rn.uniform(.018, .06)
            for s_ in range(4): a, a2 = a0 + w * s_ / 4, a0 + w * (s_ + 1) / 4; hs = hh * (1 - abs(s_ - 1.5) / 3); m0 = len(vs); vs += [(cx + rr * math.cos(a), cy + rr * math.sin(a), h * u - hs), (cx + rr * math.cos(a2), cy + rr * math.sin(a2), h * u - hs), (cx + rr * math.cos(a2), cy + rr * math.sin(a2), h * u + hs), (cx + rr * math.cos(a), cy + rr * math.sin(a), h * u + hs)]; fs.append((m0, m0 + 1, m0 + 2, m0 + 3))
        mesh("bs", vs, fs, "bscar"); B = []
        for k in range(7): a = k * 2.4 + rn.random(); z0 = h * (.50 + .065 * k); L_ = h * .15 * (1 - k / 11); e = (L_ * math.cos(a), L_ * math.sin(a), z0 + L_ * .9); prod("bb", (0, 0, z0), e, r * .28, "birch", r * .10, 5); B.append((e[0] * .9, e[1] * .9, e[2], h * .105 * (1.15 - k / 14), h * .085))
        B.append((0, 0, h * 1.0, h * .08, h * .11)); leaves("l1", B, 300, "leafa", seed, h * .036); leaves("l2", [(x + .1, y, z_ - h * .03, q * .92, w * .9) for x, y, z_, q, w in B], 190, "leafb", seed + 1, h * .036)
        s.o = [o for o in bpy.data.objects if o not in b]; bpy.context.view_layer.update()
        for o in s.o: o.hide_render = True; o["keep_"] = 1
        s.sh = True
    def at(s, x, y, z_, rot=0.0, k=1.0):
        r = []; M = T3(x, y, z_) @ E(0, 0, rot) @ Matrix.Scale(k, 4)
        for o in s.o: c = bpy.data.objects.new(o.name, o.data); bpy.context.collection.objects.link(c); c.matrix_world = M; c["keep_"] = 1; c.visible_shadow = s.sh or not o.name.startswith("l"); r.append(c)
        return r
def litter(h, x, y, cx=0, cy=0, nx=360, ny=420):
    fn = lambda X, Y: np.where((q := S.noise2(X * .55 + 40, Y * .55 + 40, 9) + (S.noise2(X * 2.6 + 40, Y * 2.6 + 40, 5) - .5) * .5) > .66, 2, np.where(q > .40, 1, 0)); return LD.ground(h, x, y, (fn, ["leafb", "lawn2", "leafa"]), nx, ny, cx=cx, cy=cy)

def s_tr():
    q = Tree(3, 11, .40); [setattr(o, "hide_render", False) for o in q.o]; return dict(cam=((0, -30, 6), (0, 0, 6), 46), a={}, amb=.4)

# ---------------- 숲 달리기 ----------------
def s_fw():
    h = lambda x, y: (S.noise2(x * .10 + 40, y * .10 + 40, 3) - .5) * 1.5 + (S.noise2(x * .7 + 40, y * .7 + 40, 4) - .5) * .22
    litter(h, (-70, 70), (-12, 230), 0, 20); T_ = [Tree(k, 11 + k * .5) for k in range(5)]; [setattr(q, "sh", False) for q in T_]; rn = random.Random(3); pth = lambda y: 1.5 * math.sin(y * .085); n = 0; Y = -6.0
    while Y < 210:
        w = 10 + Y * .30; st = 1.75 + Y * .016
        for X in np.arange(-w, w, 2.5 + Y * .012):
            x, y = X + rn.uniform(-.9, .9), Y + rn.uniform(-.8, .8)
            if abs(x - pth(y)) > .95 or y > 62: T_[n % 5].at(x, y, float(h(np.array(x), np.array(y))) - .1, rn.uniform(0, 360), rn.uniform(.85, 1.15)); n += 1
        Y += st
    print("그루", n); LD.tufts("tf", [(x, y, float(h(np.array(x), np.array(y)))) for x, y in ((rn.uniform(-9, 9), rn.uniform(-6, 60)) for _ in range(900)) if abs(x - pth(y)) > .5], .42, "lawn", 7, 4)
    def an(i):
        t = i / FPS; y = -9 + 15.5 * t if t < 2.2 else -9 + 34.1 + 11 * (t - 2.2); u = ease((t - 1.95) / 1.45); z_ = 1.9 + 17.5 * u; x = pth(y) * (1 - u); c = (V((x, y, z_)), V((pth(y + 9) * (1 - u) * .9, y + 12, z_ + .75 * (1 - u) - 5.2 * u)), 22 + 4 * u); return dict(cam=c, a=dict(hz=HZ(c)))
    return dict(cam=((0, -9, 1.9), (0, 3, 2), 22), a={}, n=52, anim=an, amb=.36, sun=(.75, -.45, .8))

# ---------------- 철원: 용암 → 돌기둥 협곡 ----------------
CC = ((-1.0, -20.5, 15.5), (.4, 1.0, -1.7), 31)
def s_ch():
    r = .62; dx, dy = r * 1.5, r * 3 ** .5; C = np.array([(i * dx - 22, j * dy + (dy / 2 if i % 2 else 0) - 13) for i in range(int(44 / dx)) for j in range(int(62 / dy))]); X, Y = C.T; N = len(C); A6 = np.arange(6) * math.pi / 3; ox, oy = r * .97 * np.cos(A6), r * .97 * np.sin(A6)
    n1 = S.noise2(X * .22 + 40, Y * .22 + 40, 3); n2 = S.noise2(X * 1.9 + 40, Y * 1.9 + 40, 4); n3 = S.noise2(X * .5 + 40, Y * .5 + 40, 6); riv = np.abs(X - (2.6 * np.sin(Y * .19) + .4)); cv = np.clip((3.3 + .9 * n3 - riv) / .5, 0, 1); wall = np.clip((4.9 + 1.6 * n1 - riv) / .5, 0, 1); fs = []
    for k in range(N): b = k * 12; fs.append(tuple(range(b + 6, b + 12))); fs += [(b + a, b + (a + 1) % 6, b + 6 + (a + 1) % 6, b + 6 + a) for a in range(6)]
    names = ["lawn", "lawn2", "lava", "lavac", "basalt", "hot", "rice"]; bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 30, -6.0)); wt = bpy.context.object; wt.data.materials.append(m("river")); wt["keep_"] = 1; far = LD.ground(lambda x, y: np.clip((y - 40) / 30, 0, 1) * (6 + 9 * S.noise2(x * .06 + 40, y * .06 + 40, 3)) - .4, (-90, 90), (40, 130), "leafb", 120, 60, "far", cy=60)
    pn = []; rn = random.Random(4)
    for k in range(34):
        j = rn.randrange(N)
        if 5.6 < riv[j] < 15 and Y[j] > -6: b = set(bpy.data.objects); LD.pine(0, 0, 0, rn.uniform(2.0, 3.4), 500 + k, c="leafb", lay=5); g = [o for o in bpy.data.objects if o not in b]; [o.__setitem__("keep_", 1) for o in g]; pn.append((j, g, rn.uniform(0, .3)))
    st = [None]
    def an(i):
        t = i / FPS; fr_ = 9 - 27 * clamp01(t / 1.0) ** .9; on = np.clip((Y - fr_ + (n1 - .5) * 9) / 1.4, 0, 1); cool = np.clip((t - 1.15 - n2 * .45 - np.clip((Y + 13) / 60, 0, 1) * -.25) / .3, 0, 1); cut = ease((t - 1.85) / 1.0) if t < 2.85 else 1.0
        z0 = -1.5 + .35 * n1; z1 = .15 * n2 + .55 * n1; Z = z0 + (z1 - z0) * on; sag = cut * (cv * 8.2 + (wall - cv).clip(0) * (1.0 + 3.6 * n2)); Z = Z - sag + (.10 * np.sin(t * 7 + X * .8 + Y * .5) * on * (1 - cool)); B = np.full(N, -10.0); gr = np.clip((t - 2.55 - n3 * .5 - riv * .015) / .1, 0, 1)
        top = np.where(on < .5, np.where(n3 > .5, 1, 0), np.where(cool < .5, np.where(n2 + .25 * math.sin(t * 5) > .72, 5, 2), np.where((gr > .5) & (wall < .5), np.where(riv > 9.5 + 3 * n1, 6, np.where(n3 > .5, 1, 0)), 3))); side = np.where(on < .5, 3, np.where(cool < .5, 2, 4)); mi = np.repeat(side, 7).reshape(N, 7); mi[:, 0] = np.where(sag > .8, np.where(cool > .5, 3, top), top)
        V_ = np.zeros((N, 12, 3)); V_[:, :6, 0] = V_[:, 6:, 0] = X[:, None] + ox; V_[:, :6, 1] = V_[:, 6:, 1] = Y[:, None] + oy; V_[:, :6, 2] = B[:, None]; V_[:, 6:, 2] = Z[:, None]; me = bpy.data.meshes.new("hx"); me.from_pydata(V_.reshape(-1, 3).tolist(), [], fs); [me.materials.append(m(c)) for c in names]; me.polygons.foreach_set("material_index", mi.reshape(-1).astype(np.int32)); me.update(); o = bpy.data.objects.new("hx", me); bpy.context.collection.objects.link(o)
        if st[0]: bpy.data.objects.remove(st[0], do_unlink=True)
        st[0] = o
        for j, g, d in pn:
            k = clamp01((t - 2.75 - d) / .4); k = 1 + 2.2 * (k - 1) ** 3 + 1.2 * (k - 1) ** 2 if k > 0 else 0
            for o in g: o.matrix_world = T3(X[j], Y[j], Z[j]) @ Matrix.Scale(max(.001, k), 4); o.hide_render = k < .02
        q = 3.2 * t; return dict(cam=(V(CC[0]) + V((0, q * .35, -q * .10)), V(CC[1]), CC[2]), a=dict(riv=V((2.6 * math.sin(.19 * 1) + .4, 1, -5.9)), wall=V((5.4, 9, -2.6)), lava=V((-3, 3, .3)), pl=V((-8, 4, .4)), front=V((0, float(fr_), .2))))
    return dict(cam=CC, a=dict(hz=HZ(CC)), n=60, anim=an, amb=.32, sun=(.8, -.35, .75))

# ---------------- 양구: 분지가 그릇이 된다 ----------------
def s_yp():
    nr, na = 96, 190; R0 = 10.0; r_ = np.linspace(0, R0, nr)[:, None]; a_ = (np.arange(na) * 2 * math.pi / na)[None]; X, Y = r_ * np.cos(a_), r_ * np.sin(a_); rr = np.hypot(X * 1.12, Y * .92); N = S.noise2; ridge = 1 - np.abs(N(X * .55 + 40, Y * .55 + 40, 5) * 2 - 1)
    ring = np.exp(-((rr - 8.0) / 1.55) ** 2); Z = ring * (2.0 + 1.7 * ridge + .9 * (N(X * 1.4 + 40, Y * 1.4 + 40, 7) - .5)) + .55 * np.exp(-(np.hypot(X - 1.4, Y - 1.0) / .75) ** 2) + .45 * np.exp(-(np.hypot(X + 1.7, Y + 1.5) / .6) ** 2) + .05 * N(X * 3 + 40, Y * 3 + 40, 8); Z = np.where(r_ > R0 - .5, Z * (R0 - r_) / .5 + 1.0 * (1 - (R0 - r_) / .5), Z)
    i = np.arange(nr * na).reshape(nr, na); j = np.roll(i, -1, 1); F_ = np.stack([i[:-1], i[1:], j[1:], j[:-1]], -1).reshape(-1, 4); me = bpy.data.meshes.new("yg"); me.from_pydata(np.stack([X, Y, Z], -1).reshape(-1, 3).tolist(), [], F_.tolist()); names = ["rice", "rice2", "lawn2", "dirt", "lawn", "leafb", "basalt", "river"]; [me.materials.append(m(c)) for c in names]
    xm, ym, zm, rm = X[:-1], Y[:-1], Z[:-1], rr[:-1]; u, v = xm * .92 + ym * .39, ym * .92 - xm * .39; hh = (np.sin(np.floor(u / 1.05) * 12.9 + np.floor(v / .75) * 78.2) * 43758.5) % 1; k = np.where(hh < .28, 0, np.where(hh < .52, 1, np.where(hh < .76, 2, 3))); k = np.where((u / 1.05 % 1 < .07) | (v / .75 % 1 < .09), 4, k); nz = N(xm * 1.1 + 40, ym * 1.1 + 40, 11); k = np.where((rm > 5.7 + nz * .5) | (zm > .32), np.where(nz + zm * .05 > .62, 4, 5), k); k = np.where(zm > 3.1 + nz * .5, 6, k); k = np.where((np.abs(xm - .7 * np.sin(ym * .9)) < .11) & (rm < 6), 7, k)
    me.polygons.foreach_set("material_index", k.reshape(-1).astype(np.int32)); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); o = bpy.data.objects.new("yg", me); bpy.context.collection.objects.link(o)
    def rev(name, P, c, n=72): v = [(q * math.cos(6.2832 * a / n), q * math.sin(6.2832 * a / n), z_) for q, z_ in P for a in range(n)]; return mesh(name, v, [(e * n + a, e * n + (a + 1) % n, (e + 1) * n + (a + 1) % n, (e + 1) * n + a) for e in range(len(P) - 1) for a in range(n)], c, True)
    bowl_ = [(R0 - .05, .9), (R0 + .30, 1.05), (R0 + .42, .85), (R0 + .30, .55), (9.7, -.9), (8.6, -3.0), (6.8, -4.9), (4.6, -6.1), (3.4, -6.5), (3.3, -7.3), (4.0, -7.6), (4.0, -7.8), (.1, -7.8)]; rev("bw", bowl_, "xwh"); rev("b1", [(9.86, -.55), (9.74, -.95), (9.50, -1.45)], "gred"); rev("b2", [(8.95, -2.55), (8.60, -3.08)], "gblue")
    for a in range(0, 360, 30): q = R(a); ball("fl", (9.28 * math.cos(q), 9.28 * math.sin(q), -1.98), .42, "gyel" if a % 60 else "gred", None, (1, 1, .9), seg=12)
    rn = random.Random(6)
    for q in range(150):
        a = rn.uniform(0, 6.28); d = rn.uniform(6.4, 9.3); x, y = d * math.cos(a), d * math.sin(a); jx = int(d / R0 * (nr - 1)); jy = int(a / 6.2832 * na) % na
        if Z[jx, jy] < 3.0: LD.pine(x, y, float(Z[jx, jy]), rn.uniform(.55, .95), 700 + q, c="leafb" if q % 2 else "lawn", lay=3)
    for q in range(5):                                                                                 # 시래기 말리는 하우스(개략): 반원 지붕 + 안에 걸린 초록 줄
        x, y = -2.6 + 1.15 * q, -3.6 + .3 * math.sin(q); b = [(x + .38 * math.cos(R(a)), .05 + .52 * math.sin(R(a))) for a in range(0, 181, 20)]; link("gh", [(a, y, z_) for a, z_ in b] + [(a, y + 1.4, z_) for a, z_ in b], [(e, e + 1, e + 1 + len(b), e + len(b)) for e in range(len(b) - 1)] + [tuple(range(len(b), 2 * len(b)))], "xwh"); [box("gg", (x - .2 + .2 * e, y + .03, .20), (.13, .05, .26), "leafa", None, bevel=0) for e in range(3)]
    for q in range(14): a = rn.uniform(0, 6.28); d = rn.uniform(1.5, 4.8); x, y = d * math.cos(a), d * math.sin(a) + .5; box("hw", (x, y, .16), (.34, .26, .24), "xwh", None, bevel=0); link("hr", [(x - .21, y - .17, .28), (x + .21, y - .17, .28), (x + .21, y + .17, .28), (x - .21, y + .17, .28), (x - .21, y, .44), (x + .21, y, .44)], [(0, 1, 5, 4), (3, 4, 5, 2), (0, 4, 3), (1, 2, 5)], ("gred", "gblue", "xor")[q % 3])
    TB = [box("tb", (0, 0, -8.3), (500, 500, 1), "gmint", None, bevel=0)] + [box("tc", (x * 5.2, 0, -7.79), (1.9, 500, .02), "xwh", None, bevel=0) for x in range(-48, 49)]
    # 국자
    cyl("lh", (12.2, -4.6, -7.55), .9, .5, "steel", "Z", None, 22, 1.1); rod("lr", (12.9, -4.2, -7.4), (17, -1.5, -6.9), .2, "steel")
    def an(i):
        t = i / FPS; u = ease((t - .75) / 1.15); el = R(60 - 25 * u); az = R(-96 + 14 * t); d = 17 + 20 * u + .6 * t; tg = V((0, 0, .3 - 1.7 * u)); c = (tg + V((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))) * d, tg + V((0, 0, 1.2 + .4 * u)), 29 + 2 * u); return dict(cam=c, a=dict(hz=HZ(c), mt=V((-6.2, 4.6, 3.4)), fl=V((.4, -.6, .1)), gh=V((-1.4, -3.6, .5)), bw=V((-6.0, -7.4, -1.5))))
    return dict(cam=((0, -20, 20), (0, 0, 0), 30), a={}, n=52, anim=an, amb=.34)

# ---------------- 해안면 이름: 돼지와 뱀 ----------------
def pig(M, ph, nm):
    """캐릭터형 돼지. 앞=+X"""
    s = math.sin(6.2832 * ph); W = M @ T3(0, 0, .05 * abs(s)) @ E(0, 5 * s, 0); w = lambda *v: W @ V(v); k = M.to_3x3().col[0].length; c = np.array(tuple(w(.12, 0, .62))); e = 1.25 * k
    nets(nm, lambda p: smin(ell(p, W @ T3(0, 0, .58), (.62, .42, .42)), ell(p, W @ T3(.62, 0, .72), (.36, .35, .34)), .12) * k if False else smin(ell(p, W @ T3(0, 0, .58), (.62, .42, .42)), ell(p, W @ T3(.62, 0, .72), (.36, .35, .34)), .12 * k), c - e, c + e, "pigp", .034 * k)
    cyl_ = lambda n, a, b, r, cc: prod(n, a, b, r * k, cc, None, 16); cyl_(nm + "sn", w(.90, 0, .68), w(1.05, 0, .67), .155, "pigd"); [cyl_(nm + "nh", w(1.045, y, .69), w(1.06, y, .69), .035, "bscar") for y in (-.06, .06)]
    for y in (-1, 1):
        mesh(nm + "er", [w(.62, y * .12, 1.00), w(.60, y * .34, .92), w(.86, y * .30, 1.12), w(.56, y * .24, .98)], [(0, 1, 2), (0, 2, 3), (1, 3, 2), (0, 3, 1)], "pigd"); b = bpy.data.objects.new; o = ball(nm + "ey", tuple(w(.905, y * .19, .84)), .055 * k, "eye", None, seg=10); ball(nm + "ck", tuple(w(.85, y * .27, .68)), .06 * k, "pigd", None, seg=8)
        for x, q in ((.34, 0), (-.34, .5)): a = .20 * math.sin(6.2832 * (ph + q + (.25 if y > 0 else .75))); cyl_(nm + "lg", w(x, y * .20, .36), w(x + a, y * .20, .06 + .05 * max(0, math.cos(6.2832 * (ph + q)))), .10, "pigp"); cyl_(nm + "hf", w(x + a, y * .20, .09), w(x + a, y * .20, .0), .105, "bscar")
    T__ = [w(-.60 - .05 * j, .07 * math.cos(j * 1.3), .70 + .07 * math.sin(j * 1.3) + .012 * j) for j in range(8)]; [prod(nm + "tl", a, b, .028 * k, "pigd", None, 6) for a, b in zip(T__, T__[1:])]
def snake(x, y, yaw, t, nm, L_=2.2):
    M = T3(x, y, .07) @ E(0, 0, yaw); P = [M @ V((-L_ * j / 26, .17 * math.sin(j * .62 + t * 13) * (1 - .3 * (j < 3)), .02 + (.16 * (1 - j / 3) ** 2 if j < 3 else 0))) for j in range(27)]; [prod(f"{nm}{j}", a, b, .085 * (1 - .75 * (j / 26) ** 2), "snk" if (j // 3) % 2 else "gyel", None, 8) for j, (a, b) in enumerate(zip(P, P[1:]))]; h = P[0]; q = M.to_3x3(); ball(nm + "h", tuple(h + q @ V((.08, 0, .02))), .13, "snk", None, (1.35, 1, .8), (0, 0, R(yaw)), 14); [ball(nm + "e", tuple(h + q @ V((.15, s * .075, .10))), .038, "xwh", None, seg=8) or ball(nm + "p", tuple(h + q @ V((.175, s * .085, .115))), .022, "eye", None, seg=6) for s in (-1, 1)]; prod(nm + "t", h + q @ V((.22, 0, .02)), h + q @ V((.38 + .05 * math.sin(t * 20), 0, .04)), .014, "gred")
CP = ((.35, -9.8, 3.0), (.62, .3, 1.38), 48)
def s_pg():
    h = lambda x, y: (S.noise2(x * .35 + 40, y * .35 + 40, 3) - .5) * .16 * np.clip(np.abs(y - .4) / 2, .3, 1) + np.clip((y - 16) / 26, 0, 1) ** 1.3 * (4 + 6 * S.noise2(x * .10 + 40, y * .10 + 40, 5)); fn = lambda X, Y: np.where(Y > 15, np.where(S.noise2(X * .5 + 40, Y * .5 + 40, 6) > .5, 5, 4), np.where((Y > 4.2), np.where((X * .8 + Y * .2) % 1.1 < .5, 2, 3), np.where(S.noise2(X * 1.1 + 40, Y * 1.1 + 40, 6) > .56, 1, 0))); LD.ground(h, (-34, 34), (-6, 60), (fn, ["lawn2", "lawn", "leafa", "dirt", "leafb", "lawn"]), 420, 420, cx=0, cy=1)
    rn = random.Random(5); LD.tufts("tf", [(x, y, 0) for x, y in ((rn.uniform(-7, 7), rn.uniform(-4, 4)) for _ in range(330)) if abs(y - .3) > .9 or abs(x) > 5], .26, "lawn", 7, 3); [LD.pine(rn.uniform(-24, 24), rn.uniform(13, 21), .2, rn.uniform(3, 5), 800 + k, c="leafb") for k in range(24)]
    for x in np.arange(-6.5, 7, 1.15): prod("fp", (x, 3.7, -.1), (x, 3.7, 1.0), .07, "wood"); [prod("fr", (x, 3.7, z_), (x + 1.15, 3.7, z_ + .02), .045, "wood") for z_ in (.42, .82)]
    for k, (x, y) in enumerate(((-4.6, 6.6), (4.4, 7.4))): box("hw", (x, y, .8), (2.6, 2.0, 1.6), "xwh", None, bevel=.04); link("hr", [(x - 1.6, y - 1.3, 1.6), (x + 1.6, y - 1.3, 1.6), (x + 1.6, y + 1.3, 1.6), (x - 1.6, y + 1.3, 1.6), (x - 1.6, y, 2.7), (x + 1.6, y, 2.7)], [(0, 1, 5, 4), (3, 4, 5, 2), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)], ("gred", "gblue")[k]); box("hd", (x + .4, y - 1.02, .6), (.6, .06, 1.1), "wood", None, bevel=0)
    def build(p, i):
        t = i / FPS; sh = 12 * math.sin(t * 5.2) * ease(t / .4) * (1 - ease((t - 1.5) / .4)); jp = max(0, math.sin(math.pi * clamp01((t - 1.25) / .45))) * .42; lk = ease((t - 1.35) / .3)
        q = person("tr", pose(hl=(.12, .52, 1.10 + .22 * jp), hr=(.42, -.16, 1.52) if lk < .5 else (.12, -.54, 1.12 + .22 * jp), el=(-.3, 1, -.3), er=(-.3, -1, -.3), gl=(.2, 1, .1), gr=(.1, .3, .9), head=(2 + 16 * lk, 0, sh)), dict(anchor="feet", top="gyel", bot="gblue", boot="xor", hat="bucket", hatc="xwh", cuff=.95, shaft=.18, cargo=False), (), M=T3(1.02, 1.15, jp) @ E(0, 0, -98) @ Matrix.Scale(1.18, 4), res=.014)
        c = q["pel"] + V((0, 0, .16))
        for a in range(12): a0, a1 = R(30 * a), R(30 * a + 30); mid = [(c + V((.50 * math.cos(a0 + (a1 - a0) * e / 3), .50 * math.sin(a0 + (a1 - a0) * e / 3), .03 * math.sin(t * 9)))) for e in range(4)]; [prod(f"rg{a}", u, v, .165, "gred" if a % 2 else "xwh", None, 12) for u, v in zip(mid, mid[1:])]
        for k, (x0, y, s, d) in enumerate(((-6.8, -.55, .92, 0), (-8.6, .35, .74, .3), (-10.2, -.95, .66, .55), (-12.6, .1, .80, .2))): x = x0 + 4.3 * max(0, t - .75); (-5.5 < x < 6) and pig(T3(x, y, 0) @ E(0, 0, 4 * math.sin(t * 3 + k)) @ Matrix.Scale(s, 4), (t * 2.6 + d) % 1, f"pg{k}")
        for k, (x0, y, d) in enumerate(((-1.6, -.9, .0), (-.2, -1.75, .15), (-2.8, .3, .1))): x = x0 + .25 * math.sin(t * 2 + k) + 5.6 * max(0, t - 1.05 - d) ** 1.25; x < 5.5 and snake(x, y, 0 if t > 1.0 else 20 * math.sin(t * 3 + k), t, f"sn{k}", 1.9)
        return dict(a=dict(head=q["head"], ring=c + V((.5, -.3, 0)), pig=V((-6.8 + 4.3 * max(0, t - .75) + .3, -.55, 1.1)), sn=V((-1.6 + 5.6 * max(0, t - 1.05) ** 1.25, -.9, .2))))
    return loop(52, build, CP, a=dict(hz=HZ(CP)), amb=.34)

# ---------------- 화천: 언 강 ----------------
CI = ((-.5, -10.6, 5.0), (.1, .9, 1.05), 45)
def s_ic():
    yb = lambda x: 7.6 + .8 * np.sin(np.asarray(x) * .3); h = lambda x, y: np.where(y > yb(x), .15 + .5 * np.clip((y - yb(x)) / 2, 0, 1) + .5 * S.noise2(x * .3 + 40, y * .3 + 40, 3) * np.clip((y - yb(x)) / 2, 0, 1) + np.clip((y - 18) / 24, 0, 1) * (8 + 10 * S.noise2(x * .08 + 40, y * .08 + 40, 5)), -1.2); LD.ground(h, (-40, 40), (5, 70), "xwh", 260, 260, cy=9)
    rn = random.Random(8); [LD.pine(x := rn.uniform(-22, 22), y := rn.uniform(11, 24), float(h(np.array(x), np.array(y))), rn.uniform(3, 5.2), 900 + k, c="leafb", snow=True, lay=5) for k in range(26)]
    for k, (x, c) in enumerate(((-5.2, "gred"), (-1.8, "gyel"), (1.8, "gblue"), (5.4, "gmint"))): y = 9.9; z_ = .55; link("tn", [(x - 1.25, y - 1, z_), (x + 1.25, y - 1, z_), (x + 1.25, y + 1, z_), (x - 1.25, y + 1, z_), (x, y, z_ + 2.4)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], c); link("td", [(x - .4, y - 1.0, z_), (x + .4, y - 1.0, z_), (x, y - .52, z_ + 1.25)], [(0, 1, 2)], "xwh")
    P = [(-7.5 + .75 * k, 7.2, 3.3 - .55 * math.sin(math.pi * ((k % 7) / 7))) for k in range(21)]; [prod("bl", a, b, .025, "wood") for a, b in zip(P, P[1:])]; [mesh("bf", [(a[0] - .18, 7.2, a[2]), (a[0] + .18, 7.2, a[2]), (a[0], 7.2, a[2] - .42)], [(0, 1, 2), (2, 1, 0)], ("gred", "gyel", "gblue", "gmint")[k % 4]) for k, a in enumerate(P)]; [prod("bp", (x, 7.2, -.2), (x, 7.2, 3.4), .07, "wood") for x in (-7.5, -2.25, 3.0, 7.5)]
    H0 = [(-.95, .45), (1.25, .95), (-.35, 3.7), (3.1, 4.2), (-3.0, 3.0)]; gx, gy = np.meshgrid(np.linspace(-15, 15, 200), np.linspace(-9, 9, 150), indexing="ij"); ii = np.arange(200 * 150).reshape(200, 150); FF = np.stack([ii[:-1, :-1], ii[1:, :-1], ii[1:, 1:], ii[:-1, 1:]], -1).reshape(-1, 4); xm, ym = gx[:-1, :-1].ravel(), gy[:-1, :-1].ravel(); nz = S.noise2(xm * .6 + 40, ym * .6 + 40, 3); n2 = S.noise2(xm * 2.1 + 40, ym * 2.1 + 40, 5); hol = np.min([np.hypot(xm - a, ym - b) for a, b in H0], 0); V0 = np.stack([gx, gy, gx * 0], -1).reshape(-1, 3).tolist(); st = [None]
    for a, b in H0:
        [LD.stone(a + .50 * math.cos(q), b + .50 * math.sin(q), .02, .085 + .03 * ((int(q * 10)) % 3), int(1000 + a * 90 + q * 37), "xwh") for q in np.arange(0, 6.2, .62)]
    who = [((-.95, .45), -40, 1.12, "gred", "beanie", "gyel", .0), ((1.25, .95), 215, .82, "gyel", "beanie", "gred", .35), ((-.35, 3.7), -90, 1.05, "gblue", "beanie", "xwh", .6), ((3.1, 4.2), -120, .85, "gmint", "beanie", "xor", .2), ((-3.0, 3.0), -60, 1.1, "xor", "beanie", "gblue", .8)]
    def build(p, i):
        t = i / FPS; e = -13 + 30 * clamp01(t / .7); fz = xm + 1.6 * (nz - .5) * 3 < e; k = np.where(fz, np.where(n2 > .70, 1, 2), 0); k = np.where((hol < .34) & fz, 3, k); k = np.where(fz & (np.abs(xm + 1.6 * (nz - .5) * 3 - e) < .5), 1, k); me = bpy.data.meshes.new("ic"); me.from_pydata(V0, [], FF.tolist()); [me.materials.append(m(c)) for c in ("river", "xwh", "ice", "water")]; me.polygons.foreach_set("material_index", k.astype(np.int32)); me.update(); o = bpy.data.objects.new("ic", me); bpy.context.collection.objects.link(o)
        a = {}; ct = clamp01((t - 1.75) / .55); up = (1 - (1 - ct) ** 2) if ct > 0 else 0
        for j, ((hx, hy), yaw, s, c, hat, hc, ph) in enumerate(who):
            dq = V((math.cos(R(yaw)), math.sin(R(yaw)), 0)); drop = clamp01((t - .45 - .09 * j) / .3); z0 = 7 * (1 - drop ** 1.6); M = T3(hx - dq.x * .98 * s, hy - dq.y * .98 * s, z0) @ E(0, 0, yaw) @ Matrix.Scale(s, 4); w = math.sin(t * 5 + ph * 6); hv = up if j == 0 else 0
            q = person(f"f{j}", pose(pel=(0, 0, .42), hip=(4 - 12 * hv, 0, 0), head=(16 - 26 * hv, 0, 5 * w), hr=(.46, -.12, .86 + .05 * w + .55 * hv), hl=(.42, .16, .82 + .03 * w + .50 * hv), fl=(.42, .16, .09), fr=(.42, -.16, .09), gl=(1, 0, 0), gr=(1, 0, 0)), dict(anchor="pel", top=c, bot="denim", boot="boot", hat=hat, hatc=hc, hand="glove"), ("scarf",) if j % 2 == 0 else (), M=M, res=.016 if j < 2 else .024); bx(f"st{j}", M @ T3(-.02, 0, .17), (.20, .24, .15), "wood", .02)
            tip = q["hr"] + dq * .52 * s + V((0, 0, .30 + .10 * w + .25 * hv)); prod(f"rd{j}", q["hr"], tip, .024, "wood", .012); hp = V((hx, hy, .02))
            if drop >= 1: prod(f"ln{j}", tip, hp + V((0, 0, 1.25 * hv)), .010, "xwh")
            if j == 0: a.update(head=q["head"], hole=hp)
            if hv > 0: fp = hp + V((0, 0, .05 + 1.02 * up)); FI.fishm(T3(*fp) @ E(8 * math.sin(t * 22), -82, 20 + 25 * math.sin(t * 17)), .36, None, t * 3 % 1 * 6.28, .3); a["fish"] = fp
        a.setdefault("fish", V((-.95, .45, .1))); return dict(a=a)
    return loop(52, build, CI, a=dict(hz=HZ(CI)), amb=.36)

# ---------------- 인제: 병든 소나무 → 심기 → 자라는 자작나무 ----------------
def s_ij():
    sl = .20; hz_ = lambda x, y: np.asarray(y) * sl * np.clip((np.asarray(y) + 4) / 8, 0, 1) + (S.noise2(np.asarray(x) * .25 + 40, np.asarray(y) * .25 + 40, 3) - .5) * .5 + (S.noise2(np.asarray(x) * 1.6 + 40, np.asarray(y) * 1.6 + 40, 4) - .5) * .12; H_ = lambda x, y: float(hz_(np.array(x, float), np.array(y, float)))
    fn = lambda X, Y: np.where((q := S.noise2(X * .5 + 40, Y * .5 + 40, 9) + (S.noise2(X * 2.4 + 40, Y * 2.4 + 40, 5) - .5) * .5) > .62, 1, np.where(q > .42, 0, 2)); LD.ground(hz_, (-60, 60), (-10, 150), (fn, ["lawn2", "leafa", "dirt"]), 380, 460, cx=0, cy=3); rn = random.Random(11); TT = [Tree(40 + k, 10.5 + .5 * k) for k in range(5)]
    old = []
    for k in range(17): x, y = -8 + (k % 6) * 3.2 + rn.uniform(-.8, .8), 2.5 + (k // 6) * 4.6 + rn.uniform(-1, 1); b = set(bpy.data.objects); LD.pine(0, 0, 0, rn.uniform(5.5, 7.5), 1300 + k, c="rust" if k % 3 else "hay", lay=6); g = [o for o in bpy.data.objects if o not in b]; [o.__setitem__("keep_", 1) for o in g]; old.append((x, y, H_(x, y), g, rn.uniform(0, .35), rn.choice((-1, 1)))); prod("sp", (x, y, H_(x, y) - .2), (x, y, H_(x, y) + .28), .17, "wood"); prod("sq", (x, y, H_(x, y) + .28), (x, y, H_(x, y) + .30), .15, "hay")
    new = []; Y = -.6; n = 0
    while Y < 120:
        w = 7 + Y * .42; s_ = 2.0 + Y * .035
        for X in np.arange(-w, w, 2.15 + Y * .03):
            x, y = X + rn.uniform(-.5, .5), Y + rn.uniform(-.5, .5)
            if y < 3.4 and abs(x + .2) < 2.35: continue
            new.append((x, y, H_(x, y), TT[n % 5].at(x, y, 0), rn.uniform(0, 360), rn.uniform(.85, 1.12), min(.7, max(0, y) * .012) + rn.uniform(0, .25))); n += 1
        Y += s_
    print("그루", n); SG = [(-.95, .55), (1.05, .75)]
    for q in range(12): LD.stone(rn.uniform(-5, 5), rn.uniform(-3.2, -.8), H_(0, -2), rn.uniform(.08, .2), 1500 + q)
    LD.tufts("tf", [(x, y, H_(x, y)) for x, y in ((rn.uniform(-8, 8), rn.uniform(-5, 12)) for _ in range(420))], .30, "lawn", 6, 9)
    def cam_(t):
        u = ease((t - 4.3) / 2.6); c = V((-.3 + .12 * t, -8.8, 3.4)).lerp(V((0, -11, 21.5)), u); g = V((.05, 1.4, 1.85 + .55 * ease((t - 2.4) / 1.4))).lerp(V((0, 13, 10.6)), u); return (c, g, 41 - 13 * u)
    def build(p, i):
        t = i / FPS; a = {}
        for x, y, z_, g, d, s in old:
            u = clamp01((t - .15 - d) / .55); M = T3(x, y, z_ + .28 - 2.2 * clamp01((t - 1.0 - d) / .3)) @ E(0, s * 88 * u ** 2.2, 0)
            for o in g: o.matrix_world = M; o.hide_render = t > 1.35 + d
        for x, y, z_, g, r, s, d in new:
            u = clamp01((t - 1.55 - d * .7) / .25); v = ease((t - 2.45 - d) / 1.35); k = s * (.11 * u + .89 * v); M = T3(x, y, z_ - .08) @ E(0, 0, r) @ Matrix.Diagonal((k ** .9 if k > 0 else .001, k ** .9 if k > 0 else .001, max(.001, k), 1))
            for o in g: o.matrix_world = M; o.hide_render = k < .01
        for j, (sx, sy) in enumerate(SG):                                                              # 심는 두 사람과 두 손 사이의 어린 나무
            s = 1 if j else -1; w = math.sin(t * 7 + j * 2); dg = 1 - ease((t - 1.9) / .4); st_ = ease((t - 4.0) / .5); y0 = sy - .35; M = T3(sx, y0, H_(sx, y0)) @ E(0, 0, -78 if j == 0 else -104) @ Matrix.Scale(1.12, 4)
            k = pose(hip=(26 * dg - 8 * st_, 0, 0), chest=(16 * dg + 4 * w * dg - 6 * st_, 0, 0), head=(6 * dg - 14 * (1 - dg), 0, 5 * w * (1 - dg)), hl=(.40, .16, .74 + .09 * w) if dg > .5 else (.02, .46, 1.60 + .04 * w) if j == 0 and st_ > .3 else (.12, .40, .98), hr=(.44, -.16, .70 + .09 * w) if dg > .5 else (-.20, -.30, .92) if j else (.02, -.46, 1.60 - .04 * w) if st_ > .3 else (.12, -.40, .98), el=(-.4, 1, -.2), er=(-.4, -1, -.2), gl=(.8, 0, -.6) if dg > .5 else (0, 0, 1), gr=(.8, 0, -.6) if dg > .5 else (0, 0, 1))
            q = person(f"w{j}", k, dict(anchor="feet", top="gblue" if j == 0 else "gred", bot="denim", boot="boot", hat="bucket" if j == 0 else "cap", hatc="hay" if j == 0 else "gyel", hand="glove"), (), M=M, res=.014)
            if dg > .5: a0, b0 = q["hl"], q["hr"]; d_ = V((0, -.35, -.75)).normalized(); prod(f"sh{j}", b0 - d_ * .45, b0 + d_ * .72, .030, "wood"); bx(f"sb{j}", Matrix.Translation(b0 + d_ * .84) @ d_.to_track_quat("X", "Z").to_matrix().to_4x4(), (.17, .13, .02), "steel", .01)
            a[f"w{j}"] = q["head"]
        a["sap"] = V((-3.0, 1.2, H_(-3, 1.2) + 1.0)); a["old"] = V((-1.6, 2.6, H_(-1.6, 2.6) + 3.2)); a["bir"] = V((2.7, 1.2, H_(2.7, 1.2) + 2.6)); c = cam_(t); return dict(cam=c, a=dict(hz=HZ(c), **a))
    return loop(106, build, ((-.3, -8.8, 3.4), (0, 1.4, 1.85), 41), a={}, amb=.36, sun=(.8, -.45, .75))
# ---------------- 지도: 넓은 곳 → 접경으로 이어지는 14단계(산 모양은 땅에 붙어 있음) ----------------
def zoom_maps(out, ks):
    import assets_px_map as MP, assets_px_scene as SC; n0 = SC.noise2; F = {3: 1.7, 4: 3.9, 5: 8.5, 8: 2.3, 9: 9.0}
    for k in ks:
        u = k / 13; sp = 5.4 * (2.35 / 5.4) ** u; w = (sp - 2.35) / (5.4 - 2.35); at = (127.80 - .10 * w, 38.10 - .45 * w); q = sp / 4; C = 10 / (4 * math.cos(R(38))); ox, oy = (at[0] - 127.7) * math.cos(R(38)) * C, (at[1] - 38) * C
        SC.noise2 = lambda x, y, s=0, q=q, ox=ox, oy=oy: n0((x - 31) * q + ox * F.get(s, 1) + 131, (y - 17) * q + oy * F.get(s, 1) + 117, s); MP.render(f"mz{k:02d}", os.path.abspath(out), at, sp, 60, 0, 50, 3.4 / sp, 800); SC.noise2 = n0
SHOTS = dict(tr=s_tr, fw=s_fw, ch=s_ch, yp=s_yp, pg=s_pg, ic=s_ic, ij=s_ij)
if __name__ == "__main__": zoom_maps(sys.argv[2], range(int(sys.argv[3]), 14, 2)) if sys.argv[1] == "map" else main(SHOTS)
