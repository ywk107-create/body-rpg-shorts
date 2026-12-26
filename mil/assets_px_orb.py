"""MD159 인공위성은 떨어지는 중: 지구(동아시아 = 실제 해안선 데이터, 데이터 밖 땅은 구름으로 덮음), 흔한 네모 위성, 우주정거장(태양전지판 8장), 선실, 저울, 뉴턴의 산.
크기·높이·거리는 알아보기 쉽게 과장. 특정 위성의 모양·궤도를 나타내지 않는다.
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_orb.py a,b px3/MD159 [장 번호,…]"""
from assets_px_people import *
import assets_px_map as MP, px_orb_mat
S.M.update({k: c for k, (c, _) in px_orb_mat.NM.items()})
from assets_px_template import HZ, Grp
F = 15; MS = lambda k, x=0, y=0, z=0: T3(x, y, z) @ Matrix.Scale(k, 4)
n2 = lambda x, y, s: S.noise2(np.asarray(x) + 200, np.asarray(y) + 200, s)
fbn = lambda x, y, s, o=4: sum(n2(x * 2 ** i, y * 2 ** i, s + i) / 2 ** (i + 1) for i in range(o)) / (1 - .5 ** o)
sm = lambda x: (lambda q: q * q * (3 - 2 * q))(np.clip(x, 0, 1))
def grid(name, P, mi, mats, keep=None, smooth=True):
    nx, ny = P.shape[:2]; i = np.arange(nx * ny).reshape(nx, ny); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); c = np.asarray(mi).reshape(-1)
    if keep is not None: k = keep.reshape(-1); q, c = q[k], c[k]
    n = len(q); me = bpy.data.meshes.new(name); me.vertices.add(nx * ny); me.vertices.foreach_set("co", P.reshape(-1).astype(np.float32)); me.loops.add(n * 4); me.loops.foreach_set("vertex_index", q.ravel().astype(np.int32)); me.polygons.add(n); me.polygons.foreach_set("loop_start", np.arange(0, n * 4, 4, dtype=np.int32)); me.polygons.foreach_set("loop_total", np.full(n, 4, np.int32)); me.polygons.foreach_set("use_smooth", np.full(n, smooth)); o = add(name, me, *mats); me.polygons.foreach_set("material_index", c.astype(np.int32)); me.update(calc_edges=True); return o
def earth(Rk, lon=(-52, 308), lat=(-90, 90), st=.5, L0=150., tilt=26., cs=1.0, roll=0., up=1.005):
    """→ (땅 Grp, 구름 Grp). L0 경도가 -Y(카메라 쪽)를 보고, tilt 위도가 정면에 온다"""
    lo = np.arange(lon[0], lon[1] + st / 2, st); la = np.arange(lat[0], lat[1] + st / 2, st); LO, LA = np.meshgrid(lo, la, indexing="ij"); X0, Y0, X1, Y1 = 112., 26., 145., 50.; nx, ny = int(33 / st * 2), int(24 / st * 2); M = MP.raster(X0, Y0, X1, Y1, nx, ny); sh = MP.blur(M, max(1, .5 / st)); lx = (LO + 360) % 360
    ins = (lx > X0) & (lx < X1) & (LA > Y0) & (LA < Y1); ix, iy = np.clip(((lx - X0) / 33 * nx).astype(int), 0, nx - 1), np.clip(((LA - Y0) / 24 * ny).astype(int), 0, ny - 1); land = ins & M[iy, ix]; near = np.where(ins, sh[iy, ix], 0); rl = np.where(land, MP.relief(np.where(ins, lx, 128), np.where(ins, LA, 37)), 0)
    rn = np.where(land, .0030 + .010 * rl * (.5 + fbn(lx * 1.2, LA * 1.2, 4)), 0); n = fbn(lx / 9, LA / 5, 11); c = np.where(land, np.where(rl + .5 * (fbn(lx * .9, LA * .9, 6) - .5) > .42, 4, 3), np.where(near > .10, 2, np.where(n > .52, 1, 0))); a, b = np.radians(LO - L0), np.radians(LA); U = np.stack([np.cos(b) * np.sin(a), -np.cos(b) * np.cos(a), np.sin(b)], -1); T_ = E(0, roll, 0) @ E(tilt, 0, 0)
    with Grp() as g: grid("earth", U * (Rk * (1 + rn))[..., None], c[:-1, :-1], ("oc1", "oc2", "oc3", "ld1", "ld2")).matrix_world = T_
    # 구름: 데이터 밖 땅이 있는 쪽은 두껍게
    w = lambda v, s=2.5: sm(v / s); o3 = lambda q, n=4: sum(vn(q * 2 ** k + 5 * k) / 2 ** (k + 1) for k in range(n)) / (1 - .5 ** n); j1, j2 = 9 * (o3(U * 5 + 3) - .5), 9 * (o3(U * 6 + 11) - .5); jx, jy = lx + j1, LA + j2
    cov = np.maximum.reduce([w(119 - jx, 4) * (lx < 200), w(jy - 44.5, 4) * w(166 - jx, 5), w(jy - 51, 4), w(jy - 41, 4) * w(jx - 146, 3) * w(158 - jx, 4), w(27 - jy, 4) * w(124 - jx, 4), w(9 - jy, 7) * w(168 - jx, 8), w(-16 - jy, 8), w(jx - 232, 6), w(60 - jx, 5)])
    W_ = U * np.array([1, 1, 1.9]) + .16 * np.stack([o3(U * 4 + 20), o3(U * 4 + 27), o3(U * 4 + 33)], -1); d = o3(W_ * 7.5 * cs + 40, 5); d2 = o3(W_ * 21 * cs + 60, 4); v = .66 * d + .34 * d2; core = np.exp(-((lx - 131) / 9) ** 2 - ((LA - 36.5) / 7) ** 2); den = v - .555 - .12 * core + .40 * cov; k = den > 0
    q = v + .04 * (d2 - .5); tn = np.where((q > .505) | (cov < .35), 0, np.where(q > .435, 1, 2))
    with Grp() as gc: grid("cloud", U * (Rk * (up + .042 * np.clip(v - .38, 0, .35) * (.6 + .8 * d2)))[..., None], tn[:-1, :-1], ("clo", "cl2", "cl3"), k[:-1, :-1]).matrix_world = T_
    return g, gc
def panel(name, M, w, h, nu, nv):
    """태양전지판: 짙은 남색 칸 + 밝은 격자 + 테두리"""
    bx(name + "b", M, (w / 2, .012, h / 2), "pn1", .004)
    for s in (-1, 1): bx(f"{name}e{s}", M @ T3(0, 0, s * h / 2), (w / 2 + .02, .025, .018), "wht", .004); bx(f"{name}s{s}", M @ T3(s * w / 2, 0, 0), (.018, .025, h / 2 + .02), "wht", .004)
    for i in range(1, nu): bx(f"{name}u{i}", M @ T3(-w / 2 + w * i / nu, 0, 0), (.008, .018, h / 2), "pn2", .002)
    for i in range(1, nv): bx(f"{name}v{i}", M @ T3(0, 0, -h / 2 + h * i / nv), (w / 2, .018, .008), "pn2", .002)
def sat():
    """흔한 위성: 금색 네모 몸통 + 양옆 날개 두 장(4.6칸 너비)"""
    I = Matrix.Identity(4); nets("sb", lambda p: rbox(p, I, (.46, .46, .58), .05) - .016 * vn(p / .13) - .008 * vn(p / .05 + 7), (-.55, -.55, -.68), (.55, .55, .68), "foil", .022); bx("st", T3(0, 0, .60), (.40, .40, .05), "wht", .02); bx("sp", T3(0, -.48, .10), (.24, .03, .22), "gry", .02); bx("sp2", T3(-.02, -.50, -.34), (.30, .02, .07), "foil2", .01); rod("se", (.26, -.46, -.10), (.26, -.62, -.10), .075, "gry", None, 16); rod("se2", (.26, -.61, -.10), (.26, -.63, -.10), .055, "pn1", None, 16)
    N = 28; vs, fs = [(0, 0, -.86)], []
    for r in range(1, 7): vs += [(.40 * r / 6 * math.cos(6.2832 * i / N), .40 * r / 6 * math.sin(6.2832 * i / N), -.86 - .17 * (r / 6) ** 2) for i in range(N)]
    fs = [(0, 1 + i, 1 + (i + 1) % N) for i in range(N)] + [(1 + (r - 1) * N + i, 1 + (r - 1) * N + (i + 1) % N, 1 + r * N + (i + 1) % N, 1 + r * N + i) for r in range(1, 6) for i in range(N)]; mesh("dish", vs, fs, "wht", True); rod("ds", (0, 0, -.55), (0, 0, -.88), .05, "gry"); [rod(f"dr{i}", (.36 * math.cos(2.094 * i), .36 * math.sin(2.094 * i), -1.01), (0, 0, -1.24), .012, "gry") for i in range(3)]; rod("dh", (0, 0, -1.20), (0, 0, -1.28), .04, "foil2")
    for s in (-1, 1):
        rod(f"yk{s}", (s * .46, 0, 0), (s * .78, 0, 0), .035, "wht")
        for j in range(3): panel(f"w{s}{j}", T3(s * (1.02 + .54 * j), 0, 0), .50, .92, 3, 5)
        [rod(f"yk{s}{q}", (s * .74, 0, 0), (s * .78, 0, q * .40), .022, "wht") for q in (-1, 1)]
def iss():
    """우주정거장: 가로 뼈대 109m → 10.9칸. 큰 태양전지판 8장(양쪽 두 자리 × 위아래), 흰 방열판, 가운데 원통 방"""
    n = 26
    for i in range(n):
        x0, x1 = -4.95 + 9.9 * i / n, -4.95 + 9.9 * (i + 1) / n
        for y, z in ((-.16, -.16), (.16, -.16), (.16, .16), (-.16, .16)): rod(f"t{i}{y}{z}", (x0, y, z), (x1, y, z), .030, "wht", None, 6)
        rod(f"d{i}", (x0, -.16, -.16), (x1, -.16, .16), .020, "gry", None, 5); rod(f"e{i}", (x0, .16, .16), (x0, -.16, .16), .020, "gry", None, 5)
        if i % 3 == 1: bx(f"tb{i}", T3((x0 + x1) / 2, 0, 0), (.13, .13, .13), "wht" if i % 2 else "foil2", .02)
    for x in (-4.75, -3.25, 3.25, 4.75):
        for s in (-1, 1):
            rod(f"m{x}{s}", (x, 0, s * .16), (x, 0, s * 3.75), .035, "foil2", None, 6)
            for q in (-1, 1): panel(f"p{x}{s}{q}", T3(x + q * .32, 0, s * 2.12), .46, 3.2, 3, 14)
            bx(f"pt{x}{s}", T3(x, 0, s * 3.76), (.60, .05, .04), "wht", .01)
        bx(f"rd{x}", T3(x * .985, .75, -.10) @ E(8, 0, 0), (.16, .62, .02), "snw", .004)
    for s in (-1, 1):
        for j in range(3): bx(f"rr{s}{j}", T3(s * (1.25 + .42 * j), .95, -.12), (.18, .80, .022), "snw", .004); [bx(f"rl{s}{j}{q}", T3(s * (1.25 + .42 * j), .25 + .28 * q, -.10), (.18, .008, .026), "gry", .002) for q in range(6)]
    def mod(nm, a, b, r, c="wht"): rod(nm, a, b, r, c, None, 20); d = (V(b) - V(a)); [rod(f"{nm}r{q}", V(a) + d * u, V(a) + d * (u + .035), r * 1.07, "gry", None, 20) for q, u in enumerate((.04, .33, .64, .92))]
    mod("m1", (0, -1.9, -.42), (0, -.75, -.42), .25); mod("m2", (0, -.72, -.42), (0, .35, -.42), .23); mod("m3", (0, .38, -.42), (0, 1.7, -.42), .24); mod("m4", (0, 1.73, -.42), (0, 2.7, -.42), .19, "foil2"); mod("m5", (.27, -1.55, -.42), (1.25, -1.55, -.42), .24); mod("m6", (-.27, -1.55, -.42), (-1.0, -1.55, -.42), .23); mod("m7", (-.2, -.3, -.42), (-.85, -.3, -.42), .22); rod("cp", (-.62, -.3, -.60), (-.62, -.3, -.78), .16, "gry", .10, 12); rod("nd", (0, -1.9, -.42), (0, -2.12, -.42), .16, "gry", .12, 14); rod("so", (0, 1.1, -.62), (0, 1.1, -1.25), .13, "gry", .11, 14)
    rod("arm", (.5, -.2, .2), (.9, -.7, .85), .035, "wht"); rod("arm2", (.9, -.7, .85), (1.5, -1.2, .55), .035, "wht")
lerp = lambda a, b, u: a + (b - a) * u
def scr(cam, x, y, d):
    """화면 (x, y)에 보이는, 카메라 앞 d만큼 떨어진 점"""
    c, t, l = V(cam[0]), V(cam[1]), cam[2]; f = l / 36 * 640; w = (t - c).normalized(); r_ = w.cross(V((0, 0, 1))).normalized(); u = r_.cross(w); return c + (w + r_ * ((x - 180) / f) + u * ((320 - y) / f)) * d
def aimM(p, fw, up=(0, 0, 1)):
    """+X = fw, +Z ≈ up인 자리 행렬"""
    x = V(fw).normalized(); y = V(up).cross(x).normalized(); z = x.cross(y); return Matrix.Translation(V(p)) @ Matrix((x, y, z)).transposed().to_4x4()
RE = 10.0; LIMB = dict(lon=(80, 190), lat=(-10, 78), st=.17); GLB = dict(tilt=9, L0=158, roll=-16, up=1.013)
# ---------------- 1 떨어지다 빗나간다 ----------------
CA = ((0, -17.6, 1.0), (0, 0, 13.0), 46)
def bez(P, u): a, b, c, d = [V(p) for p in P]; w = 1 - u; return a * w ** 3 + b * 3 * w * w * u + c * 3 * w * u * u + d * u ** 3
PA = (scr(CA, 112, 268, 6.0), scr(CA, 116, 520, 7.2), scr(CA, 236, 372, 9.6), scr(CA, 306, 356, 15.5))
def s_a(n=53):
    g, gc = earth(RE, **LIMB, tilt=4, L0=134)
    with Grp() as s: sat()
    def an(i):
        t = i / F; u = lerp(0, .52, min(1, t / 1.15) ** 1.35) if t < 1.15 else lerp(.52, 1, ((t - 1.15) / 2.35) ** 1.25); p = bez(PA, u); q = bez(PA, min(1, u + .01)) - bez(PA, max(0, u - .01)); s.set(Matrix.Translation(p) @ E(18 + 30 * u, 26 - 64 * u + 7 * math.sin(t * 5), 24 - 40 * u) @ Matrix.Scale(.50, 4)); R_ = E(-1.7 * t, 0, 0); g.set(R_); gc.set(E(-2.0 * t, 0, .5 * t)); return dict(a=dict(s=p, v=p + q.normalized() * .8, e=(0, -6.6, 7.5), l=(0, -5.2, 8.55)))
    return dict(cam=CA, n=n, anim=an, a={}, sun=(1, -.55, .75), amb=.13)
# ---------------- 2 선실에 둥둥 ----------------
CB = ((0, -4.9, 1.92), (0, 0, 1.88), 42)
def s_b(n=68):
    for s in (-1, 1):                                                                                      # 양옆 벽: 장비 칸
        for i in range(5):
            for j in range(4): M = T3(s * 1.42, -2.3 + i * 1.05, .15 + j * .78); bx(f"wl{s}{i}{j}", M, (.10, .50, .36), "cab" if (i + j) % 2 else "cab2", .03); bx(f"wh{s}{i}{j}", M @ T3(-s * .12, 0, .22), (.03, .16, .025), "gry", .01); bx(f"wd{s}{i}{j}", M @ T3(-s * .11, -.2, -.12), (.02, .10, .09), ("teal", "foil", "pn1")[(i * 2 + j) % 3], .01); rod(f"wk{s}{i}{j}", M @ V((-s * .10, .25, -.12)), M @ V((-s * .16, .25, -.12)), .045, "arw" if (i + j) % 3 == 0 else "wht", None, 10)
        rod(f"rl{s}", (s * 1.06, -3, 2.62), (s * 1.06, 3, 2.62), .04, "arw" if 0 else "foil"); rod(f"rm{s}", (s * 1.06, -3, .06), (s * 1.06, 3, .06), .04, "foil")
    for i in range(6): bx(f"ce{i}", T3(0, -2.6 + i, 3.02), (1.6, .46, .06), "cab", .02); bx(f"li{i}", T3(0, -2.6 + i, 2.94), (.55, .16, .03), "dia", .01); bx(f"fl{i}", T3(0, -2.6 + i, -.32), (1.6, .46, .06), "cab2", .02)
    N = 48; ro, ri = 1.12, .92; vs = [(r * math.cos(6.2832 * k / N), y, 1.46 + r * math.sin(6.2832 * k / N)) for r, y in ((ro, 2.60), (ro, 2.44), (ri, 2.40), (ri, 2.62)) for k in range(N)]; mesh("wr", vs, [(a * N + k, a * N + (k + 1) % N, (a + 1) * N + (k + 1) % N, (a + 1) * N + k) for a in range(3) for k in range(N)], "wht", True)
    for k in range(16): a = 6.2832 * k / 16; rod(f"wb{k}", (1.02 * math.cos(a), 2.44, 1.46 + 1.02 * math.sin(a)), (1.02 * math.cos(a), 2.39, 1.46 + 1.02 * math.sin(a)), .035, "gry", None, 8)
    Q = 64; P = np.zeros((Q + 1, 2, 3))                                                                    # 창 둘레 뒷벽(가운데 구멍)
    for k in range(Q + 1): a = 6.2832 * k / Q; c, s = math.cos(a), math.sin(a); m_ = 1 / max(abs(c) / 1.75, abs(s) / 1.80); P[k, 0] = (ro * c, 2.6, 1.46 + ro * s); P[k, 1] = (m_ * c, 2.6, 1.35 + m_ * s)
    grid("bw", P, np.zeros((Q, 1), int), ("cab",), smooth=False)
    g, gc = earth(16, lon=(86, 176), lat=(2, 78), st=.18, tilt=-8, L0=132); base = T3(0, 26, -9.5)
    with Grp() as pen: rod("pe", (-.11, 0, 0), (.09, 0, 0), .016, "arw"); rod("pe2", (.09, 0, 0), (.13, 0, 0), .016, "foil", .002)
    with Grp() as wat: nets("wa", lambda p: np.linalg.norm(p, axis=-1) - .13 - .05 * vn(p / .12), (-.22, -.22, -.22), (.22, .22, .22), "wtr", .012)
    with Grp() as pk: nets("pk", lambda p: rbox(p, Matrix.Identity(4), (.12, .035, .15), .03) - .02 * vn(p / .06), (-.18, -.1, -.2), (.18, .1, .2), "snw", .010); bx("pkl", T3(0, -.05, 0), (.07, .012, .05), "bal", .005)
    def build(p, i):
        t = i / F; a = .5 * math.sin(t * 1.5); hd = 14 * math.sin(t * 2.1 - .3); M = T3(.02 + .10 * math.sin(t * .9), 0, .44 + .11 * math.sin(t * 1.35)) @ E(7 * math.sin(t * 1.1) + 4, 0, 0) @ E(0, 8 * math.sin(t * .8), 0) @ E(0, 0, -90)
        q = person("as", pose(pel=(0, 0, .93), head=(-4, 16 * math.sin(t * 1.7), hd), hl=(.26 + .05 * a, .50, 1.18 + .14 * math.sin(t * 1.9)), hr=(.24, -.50, 1.12 + .14 * math.sin(t * 1.6 + 1)), el=(-.3, 1, -.3), er=(-.3, -1, -.3), fl=(-.06 + .10 * math.sin(t * 1.3), .15, .20), fr=(-.12 - .10 * math.sin(t * 1.3), -.15, .26), tl=(30, 8), tr=(34, 8), gl=(.4, .6, .6), gr=(.4, -.6, .6)), dict(top="fsu", bot="fsu", boot="wht", hat="hair", hatc="hair", cargo=False, anchor="pel"), (), M=M)
        pen.set(T3(-.82, -.5, 1.62 + .10 * math.sin(t * 1.2)) @ E(40 * t, 70 * t, 20)); wat.set(T3(-.70, -.6, 2.30 + .08 * math.sin(t * 1.7 + 1)) @ E(30 * t, 50 * t, 0) @ Matrix.Diagonal((1 + .12 * math.sin(t * 5), 1, 1 - .12 * math.sin(t * 5), 1))); pk.set(T3(.74, -.6, .82 + .10 * math.sin(t * 1.0 + 2)) @ E(20 * math.sin(t), 30 * t, 25)); g.set(base @ E(-.9 * t, 0, 0)); gc.set(base @ E(-1.1 * t, 0, 0)); return dict(a=dict(head=q["head"], wat=(-.70, -.6, 2.30), hand=q["hl"]))
    return loop(n, build, CB, a={}, sun=(.40, -1, .50), amb=.42)
# ---------------- 3 저울 두 개 ----------------
CC = ((0, -12.6, 1.72), (0, 0, 1.50), 56)
def scale_(nm, M):
    """바늘 저울: 둥근 눈금판 + 받침 + 위 접시. 바늘은 따로"""
    with Grp() as g:
        bx(nm + "b", T3(0, 0, .12), (.56, .36, .12), "arw", .05); bx(nm + "c", T3(0, .06, .62), (.50, .22, .46), "arw", .12); rod(nm + "f", (0, -.14, .66), (0, -.22, .66), .43, "wht", None, 40); rod(nm + "d", (0, -.20, .66), (0, -.235, .66), .375, "dia", None, 40)
        for k in range(21): a = R(225 - 270 * k / 20); l = .07 if k % 5 == 0 else .04; bx(f"{nm}k{k}", T3(.335 * math.cos(a), -.24, .66 + .335 * math.sin(a)) @ E(0, -math.degrees(a), 0), (l / 2, .006, .010 if k % 5 == 0 else .006), "gun", .001)
        rod(nm + "n", (0, 0, 1.06), (0, 0, 1.20), .07, "gry", None, 12); rod(nm + "p", (0, 0, 1.18), (0, 0, 1.24), .30, "wht", .60, 32); rod(nm + "p2", (0, 0, 1.24), (0, 0, 1.27), .62, "gry", None, 32)
    g.set(M); return g
def needle(nm):
    with Grp() as g: rod(nm, (0, -.26, 0), (.30, -.26, 0), .022, "gun", .008, 8); rod(nm + "h", (0, -.23, 0), (0, -.29, 0), .045, "gun", None, 14)
    return g
def weight(nm):
    with Grp() as g: rod(nm, (0, 0, 0), (0, 0, .38), .30, "gry", .27, 28); rod(nm + "2", (0, 0, .38), (0, 0, .43), .27, "gry", .20, 28); rod(nm + "k", (0, 0, .43), (0, 0, .52), .07, "gry"); rod(nm + "t", (0, 0, .52), (0, 0, .60), .13, "gry", .10, 18); rod(nm + "g", (0, 0, .13), (0, 0, .20), .305, "foil", .300, 28)
    return g
TW = 1.20
def s_c(n=60):
    import assets_px_land as LD
    h = lambda x, y: .10 * (LD.fb(x * .8, y * .8, 3) - .5) - .012 * x * x; LD.ground(h, (-9, 9), (-11.5, 40), "grs", 260, 320, "gd"); rn = random.Random(2); LD.tufts("gt", [(rn.uniform(-3.4, 3.4), rn.uniform(-9.5, 4), 0) for _ in range(560)], .17, "grs", 7, 3); [LD.pine(x, y, 0, hh, 30 + k, "ld1") for k, (x, y, hh) in enumerate(((-3.4, 5, 2.6), (-2.4, 9, 2.9), (3.6, 6, 2.4), (.4, 11, 2.8), (4.4, 12, 3.2), (-5.2, 12, 3.0)))]
    A_, B_ = T3(-.88, 0, .02), T3(.88, 0, TW)
    for sx in (-1, 1):                                                                                     # 상상의 탑
        for sy in (-1, 1): rod(f"tw{sx}{sy}", (.88 + sx * .62, sy * .40, -.1), (.88 + sx * .50, sy * .34, TW - .10), .055, "wht", None, 8)
    for j in range(3):
        z0, z1 = j * (TW - .1) / 3, (j + 1) * (TW - .1) / 3
        for sy in (-1, 1): rod(f"tx{j}{sy}", (.88 - .60 + .02 * j, sy * .39, z0), (.88 + .58 - .02 * j, sy * .38, z1), .028, "gry", None, 6); rod(f"ty{j}{sy}", (.88 + .60 - .02 * j, sy * .39, z0), (.88 - .58 + .02 * j, sy * .38, z1), .028, "gry", None, 6); rod(f"tz{j}{sy}", (.88 - .60, sy * .39, z1), (.88 + .60, sy * .39, z1), .034, "wht", None, 6)
    bx("tt", T3(.88, 0, TW - .05), (.70, .50, .05), "foil", .02); scale_("s1", A_); scale_("s2", B_); n1, nn = needle("n1"), needle("n2"); w1, w2 = weight("w1"), weight("w2")
    def an(i):
        t = i / F; r = {}
        for g, nd, w, M, b, v in ((0, n1, w1, A_, .35, 1.0), (1, nn, w2, B_, 1.05, .90)):
            z = 1.27 + max(0, 1.5 * (1 - (max(0, t - b + .35) / .35) ** 2)) if t < b else 1.27; k = 0 if t < b else v * (1 - math.exp(-(t - b) * 5) * math.cos((t - b) * 13)); w.show(t > b - .35); w.set(M @ T3(0, 0, z)); nd.set(M @ T3(0, 0, .66) @ E(0, -(225 - 270 * min(1.04, k) * 1.0), 0)); r[f"d{g}"] = M @ V((0, -.24, .66)); r[f"w{g}"] = M @ V((0, 0, 1.5))
        return dict(a=r)
    return dict(cam=CC, n=n, anim=an, a=dict(hz=HZ(CC)))
# ---------------- 4 끌어당기는 화살표 ----------------
CD = ((0, -16.8, 6.0), (0, 0, 12.7), 50)
def s_d(n=68):
    g, gc = earth(RE, **LIMB, tilt=-15, L0=134)
    with Grp() as s: sat()
    with Grp() as ar: rod("ab", (0, 0, 0), (0, 0, -.62), .10, "arw", None, 18); rod("ah", (0, 0, -.60), (0, 0, -1.02), .26, "arw", .01, 22)
    def an(i):
        t = i / F; b = .75; jl = .10 * math.exp(-(t - b) * 5) * math.sin((t - b) * 30) if t > b else 0; p = scr(CD, 160 + 9 * math.sin(t * .9), 262 + 5 * math.sin(t * 1.6), 6.4) - V((0, 0, jl)); s.set(Matrix.Translation(p) @ E(14, 9 * math.sin(t * .8), 24 + 9 * t) @ Matrix.Scale(.50, 4)); k = min(1, max(.001, (t - .55) / .2)); k = k * (1 + .25 * math.exp(-max(0, t - b) * 6)); q = p + V((0, -.05, -.62)); pl = .06 * math.sin(t * 6); ar.show(t > .55); ar.set(Matrix.Translation(q + V((0, 0, pl))) @ E(-14, 0, 0) @ Matrix.Diagonal((.72 * k, .72 * k, .95 * k, 1)))
        g.set(E(0, 2.4 * t, 0)); gc.set(E(0, 2.9 * t, 0)); return dict(a=dict(s=p, ar=q + V((0, 0, -.5)), l=(0, -4.6, 8.87)))
    return dict(cam=CD, n=n, anim=an, a={}, sun=(1, -.55, .75), amb=.13)
# ---------------- 5~7·9 지구 전체 ----------------
RG = 5.5; R0 = 1.45 * RG; UP = V((0, 0, 1))
def flight(v, dt=.004, tmax=12):
    """산꼭대기에서 옆(+X)으로 v로 던진 공(지구 반지름 1, 중력상수 1). 땅에 닿거나 한 바퀴 돌 때까지"""
    x, z, a, b = 0., 1.45, v, 0.; P = [(x, z)]; th = 0
    for _ in range(int(tmax / dt)):
        r3 = (x * x + z * z) ** 1.5; a -= x / r3 * dt; b -= z / r3 * dt; x0, z0 = x, z; x += a * dt; z += b * dt; P.append((x, z)); th += math.atan2(x, z) - math.atan2(x0, z0) if abs(math.atan2(x, z) - math.atan2(x0, z0)) < 3 else 0
        if x * x + z * z < 1.0 or th > 2 * math.pi - .02: break
    return [(p[0] * RG, 0, p[1] * RG) for p in P]
def look(cx, cy, d, lens=64):
    """지구 가운데가 화면 (cx, cy)에 오는 카메라"""
    f = lens / 36 * 640; dx, dz = (180 - cx) / f * d, (cy - 320) / f * d; return ((dx, -d, dz), (dx, 0, dz), lens)
CE = look(92, 548, 25.5)
RS = 1.30 * RG
def s_e(n=68):
    """위성이 옆으로 가면서 떨어진다(각도 0 → 46도)"""
    g, gc = earth(RG, **{**GLB, 'L0': 146})
    with Grp() as s: sat()
    def th(t): return R(-6 + 46 * min(1, max(0, t - .1) / 4.3))
    def an(i):
        t = i / F; a = th(t); p = V((RS * math.sin(a), -.6, RS * math.cos(a))); s.set(Matrix.Translation(p) @ E(0, math.degrees(a), 0) @ E(16, 0, 34) @ Matrix.Scale(.66, 4)); g.set(E(0, 1.4 * t, 0)); gc.set(E(0, 1.9 * t, 0)); r = dict(s=p, c=(0, 0, 0), a0=(RS * math.sin(R(-6)), -.6, RS * math.cos(R(-6)))); r.update({f"q{k}": (RS * math.sin(R(-6 + 2 * k)), -.6, RS * math.cos(R(-6 + 2 * k))) for k in range(34)}); return dict(a=r)
    return dict(cam=CE, n=n, anim=an, a={}, sun=(.9, -1.25, .8), amb=.15)
def mountain():
    """뉴턴의 산(크게 과장): 지구 꼭대기에 선 바위산"""
    nu, nv = 150, 80; a = np.linspace(0, 2 * np.pi, nu + 1); u = np.linspace(0, 1, nv); A_, U_ = np.meshgrid(a, u, indexing="ij"); r = .30 + 2.05 * (1 - U_) ** 1.45; c = np.stack([np.cos(A_) * 2 + 5, np.sin(A_) * 2 + 5, U_ * 3], -1); w = (vn(c * 1.6) - .5) * .9 + (vn(c * 4) - .5) * .4; r = r * (1 + .42 * w * (1 - U_ * .75)); z = RG - .42 + U_ * (R0 - .78 - RG + .42) + .10 * w * (1 - U_); P = np.stack([r * np.cos(A_), r * np.sin(A_), z], -1); m_ = np.where((U_ + .16 * w)[:-1, :-1] > .58, 1, 0); grid("mt", P, m_, ("mtn", "snw")); zt = R0 - .78; nets("mtt", lambda p: ell(p, T3(0, 0, zt - .10), (.36, .36, .13)) - .02 * vn(p / .1), (-.5, -.5, zt - .3), (.5, .5, zt + .1), "snw", .03); return zt
MAN = dict(top="mustard", bot="denim", boot="boot", hat="cap", hatc="arw", cargo=False)
def thrower(t, tr, zt, turn=0.0, catch=0.0, duck=0.0):
    """던지는 사람. t-tr=던진 뒤 초. 오른쪽(+X)으로 던진다"""
    v = t - tr; k = ease((v + .45) / .30) - ease((v + .05) / .14); f = ease((v + .05) / .14) - ease((v - .25) / .4); hr = (.05 - .42 * k + .50 * f, -.24 + .02 * k, .90 + .62 * k + .40 * f)
    if catch > 0: hr = lerp(np.array(hr), np.array((-.52, -.10, 1.35)), catch)
    return person("mn", pose(chest=(3 + 10 * f - 8 * k, 0, 0), head=(-4, 0, turn), hr=tuple(hr), er=(-.6, -1, -.2), fl=(.16, .11, .09), fr=(-.16, -.11, .09)), MAN, (), M=T3(0, 0, zt) @ E(0, 0, -28) @ Matrix.Scale(.80, 4))
V3 = (.33, .53, .690); TH = (.50, 1.55, 2.75); DUR = (.62, .85, 1.25)
CF = look(112, 494, 38.0); CF2 = look(160, 346, 76.0)
def s_f(n=68):
    """세 번 던진다: 갈수록 멀리"""
    g, gc = earth(RG, **GLB); zt = mountain(); FL = [flight(v) for v in V3]
    with Grp() as b: nets("ba", lambda p: np.linalg.norm(p, axis=-1) - .27, (-.3, -.3, -.3), (.3, .3, .3), "bal", .03)
    def build(p, i):
        t = i / F; r = {}; k = max([j for j in range(3) if t >= TH[j] - .5] or [0]); q = thrower(t, TH[k], zt, 0); u = (t - TH[k]) / DUR[k]
        if u < 0: b.set(Matrix.Translation(q["hr"] + V((0, -.1, .30)))); b.show(u > -.8)
        else: P = FL[k]; pt = V(P[min(len(P) - 1, int(min(1, u) * (len(P) - 1)))]); b.set(Matrix.Translation(pt + pt.normalized() * (.15 + (.5 * abs(math.sin((u - 1) * 9)) * math.exp(-(u - 1) * 5) if u > 1 else 0)))); b.show(True)
        for j in range(3): P = FL[j]; r.update({f"p{j}_{m_}": P[int(m_ / 24 * (len(P) - 1))] for m_ in range(25)})
        r["mn"] = q["head"]; r["c"] = (0, 0, 0); return dict(a=r)
    return loop(n, build, CF, a={}, sun=(.9, -1.25, .8), amb=.15)
OB = .55; OD = 2.05                                      # 던지는 때, 한 바퀴 걸리는 초(화면용)
def s_g(n=60):
    """충분히 빠르게: 한 바퀴 돌아 등 뒤로 온다"""
    g, gc = earth(RG, **GLB); zt = mountain(); P = flight(.8305)
    with Grp() as b: nets("ba", lambda p: np.linalg.norm(p, axis=-1) - .36, (-.4, -.4, -.4), (.4, .4, .4), "bal", .035)
    def cam(t): u = ease((t - .25) / .7); return tuple(tuple(lerp(np.array(x), np.array(y), u)) if not np.isscalar(x) else lerp(x, y, u) for x, y in zip(CF, CF2))
    def build(p, i):
        t = i / F; u = (t - OB) / OD; c = ease((u - .84) / .14); q = thrower(t, OB, zt, 150 * ease((u - .55) / .25) * (1 - .0), c)
        if u < 0: pt = q["hr"] + V((0, -.1, .30))
        elif u < 1: pt = V(P[int(u * (len(P) - 1))]); pt = pt.lerp(q["hr"] + V((-.1, -.1, .30)), ease((u - .94) / .06))
        else: pt = q["hr"] + V((-.1, -.1, .30))
        b.set(Matrix.Translation(pt)); r = {f"o{m_}": P[int(m_ / 60 * (len(P) - 1))] for m_ in range(61)}; r.update(b=pt, c=(0, 0, 0), mn=q["head"]); g.set(E(0, 0, 0)); return dict(cam=cam(t), a=r)
    return loop(n, build, CF, a={}, sun=(.9, -1.25, .8), amb=.15)
# ---------------- 8 우주정거장 ----------------
CH = ((0, -16.6, 7.2), (0, 0, 13.0), 46)
def s_h(n=53):
    g, gc = earth(RE, **LIMB, tilt=-13, L0=134)
    with Grp() as s: iss()
    def an(i):
        t = i / F; u = t / 3.5; q = max(0, (u - .62) / .38); p = scr(CH, 96 + 74 * ease(u / .55) + 210 * q ** 2.0, 322 - 34 * ease(u / .6) - 60 * q ** 2, 7.4 - 3.1 * ease(u / .42) - .8 * q); s.set(Matrix.Translation(p) @ E(0, 0, -15 + 12 * u) @ E(-26 - 10 * u, 9 - 10 * u, 0) @ Matrix.Scale(.142, 4)); g.set(E(-4.4 * t, 0, 0)); gc.set(E(-5.0 * t, 0, 0)); return dict(a=dict(s=p, l=(0, -4.6, 8.87), tr=p + V((.6, 0, 0))))
    return dict(cam=CH, n=n, anim=an, a={}, sun=(1, -.65, .75), amb=.14)
# ---------------- 9 하루 16바퀴 ----------------
CI = look(180, 392, 45.0); LAP = 16; LD_ = 2.0; L0_ = .15
def s_i(n=45):
    """우주정거장을 따라가며 본 지구: 한 바퀴 돌 때마다 지구 둘레에 금색 길이 하나씩 늘어 16개"""
    g, gc = earth(RG, **{**GLB, "L0": 172}); RG_ = []; N = 96
    for k in range(LAP):
        with Grp() as q:
            M = E(0, 0, 360 / LAP * k) @ E(51.6, 0, 0); P = [M @ V((1.075 * RG * math.cos(6.28319 * j / N), 1.075 * RG * math.sin(6.28319 * j / N), 0)) for j in range(N)]; [rod(f"rg{k}_{j}", P[j], P[(j + 1) % N], .042, "foil", None, 5) for j in range(N)]
        RG_.append(q)
    with Grp() as s: iss()
    ax = E(0, -16, 0) @ E(9, 0, 0)
    def an(i):
        t = i / F; f = (t - L0_) / LD_ * LAP; p = scr(CI, 176 + 6 * math.sin(t * 1.7), 264 + 4 * math.sin(t * 2.3), 30.0); s.set(Matrix.Translation(p) @ E(0, 0, -10 + 7 * t) @ E(-34, 8 - 5 * t, 0) @ Matrix.Scale(.47, 4)); w = ax @ E(0, 0, 13 * t); [(q.show(f >= k), q.set(w)) for k, q in enumerate(RG_)]; g.set(ax @ E(0, 0, 13 * t) @ ax.inverted()); gc.set(ax @ E(0, 0, 15 * t) @ ax.inverted()); return dict(a=dict(s=p, c=(0, 0, 0)))
    return dict(cam=CI, n=n, anim=an, a={}, sun=(.9, -1.25, .8), amb=.15)
SHOTS = dict(a=s_a, b=s_b, c=s_c, d=s_d, e=s_e, f=s_f, g=s_g, h=s_h, i=s_i)
if __name__ == "__main__": main(SHOTS)
