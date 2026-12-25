"""MD84 오두산통일전망대 3D: 실제 지형(mil/data/odusan.npz = 공개 표고 + OpenStreetMap 강) 위를 나는 카메라(air) · 전망 마당에서 강 건너를 보는 캐릭터 가족(terr) · 망원경을 들여다보는 아이(tel)
· 망원경 속 강 건너 들판과 마을(vill)·멀리 송악산(song) · 전망대 앞마당(plaza). 건물·마을은 개략(실제 배치 아님), 군 시설·경계 시설·깃발·표식은 그리지 않는다.
사용: MIL_GPU=OPTIX <bpy python> mil/assets_px_odu.py <샷> out/px3_md84 [장 번호,…]     편에서: import assets_px_odu as G → G.Air(폴더, i).world(t)"""
import sys, os, json, math
from functools import lru_cache
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import assets_px_map as MP
W, H = 360, 640; O = (126.677, 37.7731); MX, MY = 88000, 111000                             # 전망대 자리와 1도당 거리(m)
E_ = lambda u: u * u * (3 - 2 * u)
@lru_cache(None)
def data():
    q = np.load(f"{MP.ROOT}/mil/data/odusan.npz"); s = q["wshape"]; return q["box"], q["z"].astype(np.float32), np.unpackbits(q["water"])[:s[0] * s[1]].reshape(s).astype(bool)
def height(X, Y):
    """미터 좌표(전망대 원점) → 표고(m)"""
    b, z, _ = data(); u = np.clip(((X / MX + O[0]) - b[0]) / (b[2] - b[0]) * z.shape[1] - .5, 0, z.shape[1] - 1.01); v = np.clip(((Y / MY + O[1]) - b[1]) / (b[3] - b[1]) * z.shape[0] - .5, 0, z.shape[0] - 1.01); i, j = u.astype(int), v.astype(int); u, v = u - i, v - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    return (z[j, i] * (1 - u) + z[j, i + 1] * u) * (1 - v) + (z[j + 1, i] * (1 - u) + z[j + 1, i + 1] * u) * v
def wet(X, Y):
    b, _, w = data(); i = ((X / MX + O[0]) - b[0]) / (b[2] - b[0]) * w.shape[1]; j = ((Y / MY + O[1]) - b[1]) / (b[3] - b[1]) * w.shape[0]; ok = (i >= 0) & (i < w.shape[1]) & (j >= 0) & (j < w.shape[0]); return ok & w[np.clip(j, 0, w.shape[0] - 1).astype(int), np.clip(i, 0, w.shape[1] - 1).astype(int)]
NA, NV, NS = 252, 54, 50
def air(i):
    """높이서 두 강이 만나는 곳 → 오두산으로 내려와 전망대를 돈다(30fps 번호)"""
    if i < 130: u = i / 129; return dict(at=(126.655 + .004 * u, 37.790 - .004 * u), span=.126 - .016 * u, el=50 - 3 * u, yaw=-6 + 8 * u, lens=50)
    u = (i - 130) / (NA - 131); q = E_(min(1, u * 2.2)); SP = .0034; r = (SP / .110) ** q; w = (1 - r) / (1 - SP / .110); yaw = 2 + 40 * q + 22 * u; c = MP.Cam(at=O, span=.1, el=30, yaw=yaw, lens=50).pos; f = np.array([-c[0], -c[1]]) / math.hypot(c[0], c[1]) * 235 * w      # 바라보는 점을 전망대 뒤로: 언덕 위 건물이 화면 가운데 위에 오게
    return dict(at=(126.659 + (O[0] - 126.659) * w + f[0] / MX, 37.786 + (O[1] - 37.786) * w + f[1] / MY), span=.110 * r, el=47 - 25 * q, yaw=yaw, lens=50)

class Air(MP.Cam):
    def __init__(s, D, i):
        import px_look as L; from PIL import Image
        n = f"air{i:03d}"; super().__init__(**json.load(open(f"{D}/{n}_map.json"))); s.L = L; im, cls, lit = L.toon3(D, n, bands=(.38, .72), grime=.05); a = np.array(im); sea = cls == "dark"; X, Y = s.ground(); s.air = np.isnan(X); s.lon, s.lat = s.ll(); a[sea, 3] = 0; s.rgba = Image.fromarray(a)
        rd = np.asarray(Image.open(f"{D}/{n}_lit.png").convert("L")).astype(float) / 255; s.shade = sea & (rd < .42); b, _, w = data(); f = MP.blur(~w[::2, ::2], 5); X, Y = np.nan_to_num((s.lon - O[0]) * MX), np.nan_to_num((s.lat - O[1]) * MY); u = np.clip((np.nan_to_num(s.lon) - b[0]) / (b[2] - b[0]) * f.shape[1], 0, f.shape[1] - 1).astype(int); v = np.clip((np.nan_to_num(s.lat) - b[1]) / (b[3] - b[1]) * f.shape[0], 0, f.shape[0] - 1).astype(int); s.near = f[v, u]; k = 9 / (s.span * MX); s.k2 = k; s.wx, s.wy = X * k, Y * k; s.X, s.Y = X, Y
    def world(s, t, cloud=.0):
        from PIL import Image
        L = s.L; sa = MP._sea_at; a = sa(s.wx * 7 + t * .8 + 400, s.wy * 22 + t * 1.6 + 300, 31) - .5; b = sa(s.wx * 19 - t * 1.6 + 700, s.wy * 50 + t * 2.4 + 200, 44) - .5; w = sa(s.wx * 1.4 + 90, s.wy * 2.4 + t * .2 + 60, 52) - .5
        c = L.steps(np.clip(.40 + .75 * s.near + a * .75 + b * .55 + w * .5, 0, 1), (L.Q[0], L.Q[1], L.Q[1], L.Q[2], L.Q[3]), .5); g = a + b > .56; c[g] = L.CREAM[2]; c[s.shade & (L.BT < .7)] = L.Q[0]; im = Image.fromarray(c)
        if s.air.any(): hz = int(s.air.all(1).sum()); o = np.array(im); o[s.air] = np.asarray(L.sky(max(60, hz + 1), 5, drift=t * 5))[s.air]; im = Image.fromarray(o)
        im.paste(s.rgba, (0, 0), s.rgba); return im

if __name__ == "__main__":
    from assets_px_people import *
    import assets_px_land as LD
    A.RW, A.RH = 360, 640; OUTD = os.path.abspath(sys.argv[2])
    FOOT = [(22, 46), (30, 42), (32, 39), (29, 34), (37, 27), (9, -21), (10, -25), (7, -33), (-2, -39), (-8, -50), (-17, -50), (-24, -51), (-30, -43), (-31, -39), (-26, -30), (-24, -18), (-21, -4), (-17, 2), (-11, 12), (-11, 20), (-4, 23), (9, 48)]
    nz = lambda X, Y, f, s: S.noise2(X * f + 5231, Y * f + 7717, s)
    def grid(name, X, Y, Z, mi, cs, keep=None, sm=True):
        ny, nx = X.shape; i = np.arange(nx * ny).reshape(ny, nx); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1); kq = np.ones(F.shape[:2], bool) if keep is None else keep[:-1, :-1] | keep[1:, 1:] | keep[1:, :-1] | keep[:-1, 1:]; F = F[kq]; use = np.unique(F); new = np.zeros(nx * ny, np.int32); new[use] = np.arange(len(use)); F = new[F]; P = np.stack([X, Y, Z], -1).reshape(-1, 3)[use].astype(np.float32)
        me = bpy.data.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set("co", P.ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32)); me.polygons.foreach_set("loop_total", np.full(len(F), 4, np.int32)); [me.materials.append(m(c)) for c in cs]; me.polygons.foreach_set("material_index", mi[:-1, :-1][kq].astype(np.int32)); me.polygons.foreach_set("use_smooth", np.full(len(F), sm)); me.update(calc_edges=True); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); print(name, len(P), flush=True); return o
    CS = ("brick", "grass", "khaki", "mustard", "rock", "uni")
    def land(name, x0, x1, y0, y1, st, water=True, ex=1.0, hole=None, rough=1.0, cell=(190, 110), mix=(2, 0, 3, 0, 2, 5, 0, 3, 0, 2, 0)):
        """실제 표고 → 땅. 낮고 평평하면 논밭 조각, 비탈은 숲, 높은 산은 바위. 물 자리는 물 아래로 내린다"""
        X, Y = np.meshgrid(np.arange(x0, x1, st), np.arange(y0, y1, st)); z = height(X, Y); w = wet(X, Y); gy, gx = np.gradient(z, st); sl = MP.blur(np.hypot(gx, gy), max(1, 50 / st)); hill = np.clip(sl * 7 - .35, 0, 1) * np.clip(z / 14 - .3, 0, 1)
        Z = 2.5 + z * ex + hill * ((nz(X, Y, 1 / 45, 3) - .5) * 14 + np.abs(nz(X, Y, 1 / 17, 4) - .5) * 9) * rough; Z = np.where(w, -9, Z)
        a = .5; U, V_ = X * math.cos(a) + Y * math.sin(a) + (nz(X, Y, 1 / 900, 5) - .5) * 700, -X * math.sin(a) + Y * math.cos(a) + (nz(X, Y, 1 / 900, 6) - .5) * 700; cid = (np.floor(U / cell[0]) * 7 + np.floor(V_ / cell[1]) * 13).astype(int) % 11; fld = np.array(mix)[cid]
        mi = np.where(hill > .10, np.where(nz(X, Y, 1 / 60, 9) > .56, 1, np.where(nz(X, Y, 1 / 130, 8) > .62, 5, 0)), fld); mi = np.where(z > 230 + (nz(X, Y, 1 / 220, 12) - .5) * 160, 4, mi)
        return grid(name, X, Y, Z, mi, CS, None if hole is None else ~((X > hole[0]) & (X < hole[1]) & (Y > hole[2]) & (Y < hole[3])))
    def water(z=0.0, size=120000): bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, z)); o = bpy.context.object; o.name = "sea"; o.data.materials.append(m("dark"))
    BS = {}
    def cone_(c, x, y, z, r, h, n=7):
        b = BS.setdefault(c, ([], [])); i = len(b[0]); rn_ = random.Random(int(x * 7 + y * 13)); b[0].extend([(x, y, z + h)] + [(x + r * (1 if w % 2 else .68) * math.cos(w * 6.2832 / n) * rn_.uniform(.8, 1.2), y + r * (1 if w % 2 else .68) * math.sin(w * 6.2832 / n) * rn_.uniform(.8, 1.2), z) for w in range(n)]); b[1].extend((i, i + 1 + w, i + 1 + (w + 1) % n) for w in range(n))
    def tree(x, y, z, h, rn): c = rn.choice(("grass", "grass", "brick", "uni", "uni2")); [cone_(c, x, y, z + h * (.10 + .27 * k), h * (.34 - .08 * k), h * (.46 - .03 * k)) for k in range(3)]
    def flush():
        for c, (v, f) in BS.items(): mesh("bs" + c, v, f, c)
        BS.clear()
    def inside(x, y, P): return sum(((a[1] > y) != (b[1] > y)) and x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0] for a, b in zip(P, P[1:] + P[:1])) % 2 == 1
    def ext(n, P, z0, z1, c, k=1.0, cen=(0, 0)):
        P = [(cen[0] + (x - cen[0]) * k, cen[1] + (y - cen[1]) * k) for x, y in P][::-1]; q = len(P); return mesh(n, [(x, y, z0) for x, y in P] + [(x, y, z1) for x, y in P], [(i, i + q, (i + 1) % q + q, (i + 1) % q) for i in range(q)] + [tuple(range(q, 2 * q))[::-1]], c)
    def tower(z):
        """전망대(개략): 실제 건물 터 모양의 돌 몸체 + 강 쪽 유리 전망층 + 둥근 처마 + 옥상 기둥 둘"""
        c = (0, 0); ext("b0", FOOT, z - 14, z + 7, "wall", 1, c); ext("b1", FOOT, z + 7, z + 8, "cream", 1.02, c); ext("b2", FOOT, z + 8, z + 12.5, "glass", .86, c); ext("b3", FOOT, z + 12.5, z + 14, "paper", .92, c); ext("b4", FOOT, z + 14, z + 18, "glass", .74, c); ext("b5", FOOT, z + 18, z + 19.6, "wall", .82, c); P = [(x * .86, y * .86) for x, y in FOOT]
        for i, (a, b) in enumerate(zip(P, P[1:] + P[:1])):
            for u in np.linspace(0, 1, max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 5))): rod(f"bm{i}{u:.2f}", (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, z + 8), (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, z + 12.6), .45, "cream", verts=4)
        for k in range(4): rod(f"cp{k}", (24, 4, z + 3 + k * 1.9), (24, 4, z + 4.7 + k * 1.9), 8 + k * 1.6, "wood", 8.7 + k * 1.6, 24)
        for y in (-5, 7): bx(f"rt{y}", T3(4, y, z + 23), (2.6, 2.6, 5), "wall", 0); bx(f"rc{y}", T3(4, y, z + 28), (3.1, 3.1, .7), "cream", 0)
    SUNV = V((.90, -.42, .52)).normalized()
    def s_air():
        water(0, 2400); land("far", -15400, 13300, -8400, 27000, 46, hole=(-1150, 1150, -1250, 1250), cell=(760, 480), mix=(0, 1, 0, 2, 0, 5, 0, 3, 1, 0, 2)); X, Y = np.meshgrid(np.arange(-1250, 1250, 6.0), np.arange(-1350, 1350, 6.0)); land("near", -1250, 1250, -1350, 1350, 7.0); z0 = float(height(np.array([0.]), np.array([0.]))[0]) + 3; rn = random.Random(5)
        ext("pad", [(-40, -60), (44, -50), (56, 10), (46, 60), (-10, 64), (-38, 20)], z0 - 30, z0 - .6, "wall"); ext("pad2", [(28, -46), (52, 8), (43, 56), (26, 48), (28, -26)], z0 - .6, z0 - .1, "rust"); tower(z0 - .8)
        n = 0
        while n < 9000:
            r = 70 + 1050 * rn.random() ** 1.5; a = rn.uniform(0, 6.2832); x, y = r * math.cos(a), r * math.sin(a); xa, ya = np.array([x]), np.array([y]); n += 1
            if wet(xa, ya)[0] or (abs(x) < 62 and abs(y) < 70): continue
            h = float(height(xa, ya)[0])
            if h > 9: tree(x, y, 2.5 + h - 2, rn.uniform(9, 17), rn)
        flush(); root = bpy.data.objects.new("root", None); bpy.context.collection.objects.link(root)
        for o in list(bpy.context.collection.objects):
            if o is not root and o.name != "sea": o.parent = root
        def an(j):
            for q in bpy.data.cameras: q.clip_start, q.clip_end = .5, 1500                       # 납작한 들판이 물에 묻히지 않게(깊이 정밀도)
            c = air(j); at, sp = c["at"], c["span"]; kx = 10 / (sp * math.cos(math.radians(at[1])) * 111320) ; ex = 1.0 + 1.5 * min(1, max(0, (sp - .012) / .08)); root.scale = (10 / (sp * MX), 10 / (sp * math.cos(math.radians(at[1])) * MY), kx * ex); root.location = ((O[0] - at[0]) * 10 / sp, (O[1] - at[1]) * 10 / (sp * math.cos(math.radians(at[1]))), 0); json.dump(c, open(f"{OUTD}/air{j:03d}_map.json", "w")); C = MP.Cam(**c); h = math.hypot(C.pos[0], C.pos[1]); fx, fy = -C.pos[0] / h, -C.pos[1] / h
            for l in bpy.data.objects:
                if l.type == "LIGHT": l.rotation_euler = V((fy * .85 - fx * .50, -fx * .85 - fy * .50, .58)).to_track_quat("Z", "Y").to_euler()      # 카메라가 돌아도 해는 늘 화면 오른쪽·조금 앞
            return dict(cam=(tuple(C.pos), (0, 0, 0), 50))
        C = MP.Cam(**air(0)); return dict(cam=(tuple(C.pos), (0, 0, 0), 50), n=NA, anim=an, sun=SUNV, amb=.20)
    # ---------------- 사람 눈높이: 땅 높이 0 = 전망 마당, 실제 지형은 그만큼 아래 ----------------
    EY = 128.0
    P_DAD = dict(nape=-.19, top="teal", bot="denim", boot="wood", hat="hair", cargo=False, cuff=.95); P_MOM = dict(nape=-.19, top="mustard", bot="denim", boot="boot", hat="bun", hatc="hair", cargo=False, cuff=.95); P_KID = dict(nape=-.19, top="red", bot="khaki", boot="teal", hat="cap", hatc="blue", cargo=False, size=.74); P_SIS = dict(nape=-.19, top="blue", bot="khaki", boot="red", hat="bucket", hatc="cream", cargo=False, size=.80)
    def scenery(step=30, az=(-8200, 5200, 200, 25500)):
        water(-EY); o = land("scn", az[0], az[1], az[2], az[3], step, ex=1.0); o.location = (0, 0, -EY)
    def scope(M, nm="sc"):
        """동전 망원경(쌍안): 기둥 + 받침 + 두 눈 상자. M 원점 = 눈 높이, +X가 보는 쪽 → 손잡이 두 자리"""
        rod(nm + "p", M @ V((0, 0, -1.25)), M @ V((0, 0, -.22)), .055, "steel", .045, 12); rod(nm + "b", M @ V((0, 0, -1.28)), M @ V((0, 0, -1.18)), .20, "gun", .16, 16); rod(nm + "n", M @ V((0, 0, -.26)), M @ V((0, 0, -.16)), .09, "gun", .09, 14); bx(nm + "h", M @ T3(.02, 0, 0), (.17, .15, .125), "teal", .04); bx(nm + "t", M @ T3(-.02, 0, .135), (.12, .11, .02), "steel", .01); bx(nm + "c", M @ T3(-.03, .152, -.02), (.05, .012, .06), "mustard", .006); bx(nm + "s", M @ T3(.0, -.152, .0), (.09, .01, .05), "steel", .006)
        for s in (-1, 1):
            rod(f"{nm}l{s}", M @ V((.12, s * .068, .01)), M @ V((.34, s * .068, .01)), .058, "gun", .066, 18); rod(f"{nm}r{s}", M @ V((.325, s * .068, .01)), M @ V((.352, s * .068, .01)), .074, "steel", .074, 18); rod(f"{nm}g{s}", M @ V((.353, s * .068, .01)), M @ V((.357, s * .068, .01)), .056, "glass", .056, 18); rod(f"{nm}e{s}", M @ V((-.22, s * .040, .01)), M @ V((-.14, s * .040, .01)), .036, "gun", .040, 12); rod(f"{nm}k{s}", M @ V((-.05, s * .15, -.05)), M @ V((-.12, s * .25, -.07)), .020, "gun", verts=8)
        return M @ V((-.12, .25, -.07)), M @ V((-.12, -.25, -.07))
    def yard(x0=-6, x1=6, yb=3.0, back=-9):
        """벽돌 마당 + 돌 난간 벽 + 쇠 난간(강 쪽 = +Y)"""
        rn = random.Random(3); vs = {}; 
        for i in range(int((x1 - x0) / .42)):
            for j in range(int((yb - back) / .21)):
                c = rn.choice(("brickw", "brickw", "rust", "wood")); b = vs.setdefault(c, ([], [])); q = len(b[0]); x, y = x0 + i * .42 + (.21 if j % 2 else 0), back + j * .21; z = rn.uniform(-.004, .004); b[0].extend([(x + .008, y + .008, z), (x + .412, y + .008, z), (x + .412, y + .202, z), (x + .008, y + .202, z)]); b[1].append((q, q + 1, q + 2, q + 3))
        for c, (v, f) in vs.items(): mesh("bk" + c, v, f, c)
        bx("bed", T3((x0 + x1) / 2, (yb + back) / 2, -.06), ((x1 - x0) / 2 + .4, (yb - back) / 2 + .2, .05), "wall", 0)
        for r in range(3):
            for i in range(int((x1 - x0) / .72) + 1): bx(f"pw{r}{i}", T3(x0 + i * .72 + (.36 if r % 2 else 0), yb + .16, .13 + r * .26), (.352, .15 + rn.uniform(0, .012), .122), rn.choice(("wall", "wall", "rock", "cream")), .022)
        bx("pcap", T3((x0 + x1) / 2, yb + .16, .82), ((x1 - x0) / 2 + .3, .21, .045), "cream", .015)
        for i in range(int((x1 - x0) / 1.5) + 1): rod(f"rp{i}", (x0 + i * 1.5, yb + .16, .84), (x0 + i * 1.5, yb + .16, 1.18), .024, "steel")
        for z in (1.0, 1.18): rod(f"rr{z}", (x0, yb + .16, z), (x1, yb + .16, z), .020, "steel")
    def slope_trees(seed=4, n=260, x=(-60, 60), y=(8, 130)):
        rn = random.Random(seed)
        for _ in range(n): a, b = rn.uniform(*x), rn.uniform(*y); tree(a, b, -7 - b * .42 + rn.uniform(-2, 1) - 6, rn.uniform(7, 11), rn)
        flush()
    def family(i, tele, M0):
        f = i / 24; s = math.sin(6.2832 * f); s2 = math.sin(6.2832 * f + 1.9); hl, hr = tele; k = "kid"; bx("step", M0 @ T3(-.42, 0, .11), (.30, .34, .11), "wood", .012)
        Mk = M0 @ T3(-.47, 0, .22); I = Mk.inverted(); person(k, pose(pel=(0, .006 * s, .93), chest=(9 + s, 0, 0), head=(-2 + 1.2 * s, 0, 0), hl=tuple(I @ hl), hr=tuple(I @ hr), el=(-.4, 1, -.4), er=(-.4, -1, -.4), gl=(1, 0, 0), gr=(1, 0, 0), grip=.9), dict(P_KID, reach=1), (), M=Mk, res=.0105)
        Md = M0 @ T3(-.62, -1.05, 0) @ E(0, 0, 8); person("dad", pose(pel=(0, .02 * s, .925), chest=(2, 0, 4 + 2 * s), head=(-3, 0, 12 + 5 * s), hl=(.08, .27, .86), hr=(.56, -.14, 1.40 + .02 * s2), er=(-.3, -1, -.5), gr=(1, .05, .1), fl=(.02, .13, .09), fr=(-.04, -.13, .09)), P_DAD, (), M=Md, res=.0105)
        Mm = M0 @ T3(-.70, .98, 0) @ E(0, 0, -7); person("mom", pose(pel=(0, -.018 * s2, .92), chest=(2, 0, -4), head=(-2 + 2 * s2, 0, -10 + 4 * s2), hl=(.30, .20, 1.20 + .015 * s), hr=(.26, -.16, .98), el=(-.2, 1, -.6), gl=(.8, -.2, .3), gr=(.6, .5, 0), fl=(.03, .11, .09), fr=(-.03, -.12, .09)), P_MOM, ("daypack",) , M=Mm, res=.0105)
    def s_terr():
        """가족 뒤에서 본 강 건너(북서쪽). 난간 너머가 실제 지형"""
        yard(); scenery(); az = 38; root = bpy.data.objects["scn"]; R_ = E(0, 0, -az); root.matrix_world = R_ @ T3(0, 0, -EY); slope_trees(n=150, x=(-46, 60), y=(16, 90)); M0 = T3(.25, 2.35, 1.42) @ E(0, 0, 90); t_ = scope(M0); F0 = T3(.25, 2.35, 0) @ E(0, 0, 90)
        def b(f, i): family(i, t_, F0); return dict(a=dict(hz=V((0, 90000, 1.9)), sc=M0.translation))
        return loop(24, b, ((-.55, -3.5, 2.30), (.18, 3.2, 1.38), 33), sun=V((.85, -.45, .62)).normalized(), amb=.24)
    def s_tel():
        """난간 밖에서 본 아이: 망원경 렌즈가 앞에 온다(16장)"""
        yard(-6, 6, 3.0, -14); M0 = T3(0, 2.35, 1.42) @ E(0, 0, 90); t_ = scope(M0); F0 = T3(0, 2.35, 0) @ E(0, 0, 90); front(-13.5)
        def b(f, i): family(i * 1.5, t_, F0); return dict(a=dict(lens=M0 @ V((.36, -.068, .01)), hz=V((0, -90000, 1.5))))
        return loop(16, b, ((-.62, 4.35, 1.62), (.06, 1.9, 1.36), 40), sun=V((-.75, .62, .62)).normalized(), amb=.24)
    def front(y, z=0.0):
        """전망대 앞면(개략): 돌 벽 + 층층이 벌어지는 둥근 처마 + 기둥 + 유리문 + 옥상 기둥. 글자·마크 없음"""
        rn = random.Random(9)
        for r in range(9):
            for i in range(-11, 12):
                x = i * 1.5 + (.75 if r % 2 else 0)
                if abs(x) < 3.9 and r < 6: continue
                if r in (3, 4) and i % 3 == 0: continue
                bx(f"fw{r}{i}", T3(x, y + rn.uniform(0, .03), z + .36 + r * .72), (.735, .3, .345), rn.choice(("wall", "wall", "wall", "rock", "cream")), .03)
        bx("fb", T3(0, y - .5, z + 3.2), (17.5, .4, 3.2), "gun", 0); bx("fc", T3(0, y, z + 6.7), (18, .5, .16), "cream", .03); bx("fu", T3(0, y - 2.5, z + 7.8), (11, 1.2, 1.1), "wall", 0); bx("fv", T3(0, y - 2.4, z + 9.0), (11.4, 1.4, .14), "cream", 0)
        for k in range(5): rod(f"fk{k}", (0, y + .2, z + 3.7 + k * .62), (0, y + .2, z + 4.22 + k * .62), 3.9 + k * .42, "wood", 4.2 + k * .42, 40); rod(f"fl{k}", (0, y + .2, z + 4.22 + k * .62), (0, y + .2, z + 4.32 + k * .62), 4.05 + k * .42, "boot", 4.05 + k * .42, 40)
        rod("ft", (0, y + .2, z + 6.8), (0, y + .2, z + 6.95), 6.0, "cream", verts=40)
        for x in (-3.1, -1.05, 1.05, 3.1): rod(f"fq{x}", (x, y + 3.1, z), (x, y + 3.1, z + 3.75), .26, "cream", .24, 14)
        for x in (-2.1, -.7, .7, 2.1): bx(f"fg{x}", T3(x, y + .6, z + 1.7), (.62, .04, 1.6), "glass", 0); bx(f"fh{x}", T3(x + .7, y + .64, z + 1.7), (.05, .05, 1.65), "steel", 0)
        for x in (-1.5, 1.5): bx(f"fp{x}", T3(x, y - 2.6, z + 11), (.9, .9, 2.1), "wall", .03); bx(f"fr{x}", T3(x, y - 2.6, z + 13.2), (1.1, 1.1, .16), "cream", 0)
    def s_plaza():
        """전망대 앞마당: 걸어가는 가족(24장 반복), 무지개 의자, 소나무"""
        yard(-14, 14, 40, -8); [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects) if o.name.startswith(("pw", "pcap", "rp", "rr"))]; front(13.0)
        bpy.context.view_layer.update()
        for o in [o for o in bpy.data.objects if o.name[0] == "f" and o.name[1] in "wbcuvkltqghpr"]: o.matrix_world = T3(0, 26, 0) @ E(0, 0, 180) @ o.matrix_world
        for k, c in enumerate(("red", "rust", "mustard", "uni", "blue", "denim", "muscle")):
            x = -2.4 + k * .8; y = 5.4; bx(f"cs{k}", T3(x, y, .42), (.27, .25, .035), c, .01); bx(f"cb{k}", T3(x, y + .24, .80), (.27, .03, .30), c, .01); [rod(f"cl{k}{a}{b_}", (x + a * .23, y + b_ * .21, 0), (x + a * .23, y + b_ * .21, .42), .03, c, verts=6) for a in (-1, 1) for b_ in (-1, 1)]
        for x, y, h, s_ in ((-7.2, 8.5, 6.2, 1), (7.6, 9.0, 6.8, 2), (-10.5, 11, 7.5, 3), (11, 12, 7.2, 5), (-5.6, 10.6, 4.2, 7)): LD.pine(x, y, 0, h, s_)
        for x in (-5.6, 5.8): bx(f"pl{x}", T3(x, 5.6, .22), (1.0, .55, .22), "wall", .03); LD.tufts(f"pt{x}", [(x + random.Random(k).uniform(-.85, .85), 5.6 + random.Random(k + 90).uniform(-.4, .4), .42) for k in range(46)], .22, "grass", 9, 4); LD.tufts(f"pu{x}", [(x + random.Random(k + 40).uniform(-.85, .85), 5.6 + random.Random(k + 140).uniform(-.4, .4), .48) for k in range(26)], .16, "red", 7, 5)
        def b(f, i):
            for j, (x, y, ph, w, g) in enumerate(((-1.15, .3, 0, P_DAD, ()), (.02, .1, .35, P_KID, ("daypack",)), (1.15, .45, .6, P_MOM, ("daypack",)))): cached((j, i), T3(x, y, 0) @ E(0, 0, 90), lambda: person(f"w{j}", walk((f + ph) % 1, .26 if j == 1 else .32, .10, 3, 0, .24, 0, True), w, g, res=.0105))
            return dict(a=dict(hz=V((0, 90000, 1.6))))
        return loop(24, b, ((-.9, -4.6, 1.75), (.12, 4.2, 2.35), 30), sun=V((.80, -.60, .60)).normalized(), amb=.24)
    def s_vill():
        """망원경 속: 강 건너 약 2~3km의 논밭과 마을(집 자리는 개략)"""
        scenery(14, (-6200, 200, 400, 9500)); rn = random.Random(12); cx, cy = -1700., 2150.; n = 0
        best = max(((x, y) for x in range(-2900, -900, 60) for y in range(1000, 3300, 60)), key=lambda q: -1e9 if wet(np.array([float(q[0])]), np.array([float(q[1])]))[0] else -abs(math.hypot(*q) - 2500) / 90 - abs(float(height(np.array([float(q[0])]), np.array([float(q[1])]))[0]) - 13) - 5 * float(np.ptp(height(q[0] + np.array([-90., 90, 0, 0, -160, 160]), q[1] + np.array([0., 0, -90, 90, 60, -60])))) / 8); cx, cy = best; print("마을 자리", best, math.hypot(*best), flush=True); d = math.hypot(cx, cy); fx, fy = cx / d, cy / d; rx, ry = fy, -fx; g = lambda x, y: float(height(np.array([x]), np.array([y]))[0]) + 2.5 - EY
        for r in range(4):
            for k in range(-6, 7):
                if rn.random() < .22: continue
                a, b_ = k * 21 + rn.uniform(-4, 4) + (10 if r % 2 else 0), r * 34 + rn.uniform(-5, 5); x, y = cx + rx * a + fx * b_, cy + ry * a + fy * b_
                if wet(np.array([x]), np.array([y]))[0]: continue
                z = g(x, y); w, dd, h = rn.uniform(5.2, 7), rn.uniform(3.2, 4), rn.uniform(3.4, 4.4); M = T3(x, y, z - 1) @ E(0, 0, math.degrees(math.atan2(ry, rx)) + rn.uniform(-9, 9)); bx(f"hw{r}{k}", M @ T3(0, 0, h / 2), (w, dd, h / 2 + 1), rn.choice(("snow", "paper", "cream", "wall")), 0); o = mesh(f"hr{r}{k}", [(-w - .9, -dd - 1, h), (w + .9, -dd - 1, h), (w + .9, dd + 1, h), (-w - .9, dd + 1, h), (-w * .75, 0, h + 3.2), (w * .75, 0, h + 3.2)], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)], rn.choice(("rust", "brickw", "wood", "red", "denim"))); o.matrix_world = M
                for q in (-.5, .15): bx(f"hv{r}{k}{q}", M @ T3(w * q, -dd - .05, 2.3), (.9, .08, .9), "gun", 0)
        for _ in range(900):
            a, b_ = rn.gauss(0, 260), rn.uniform(-260, 1200); x, y = cx + rx * a + fx * b_, cy + ry * a + fy * b_; h = float(height(np.array([x]), np.array([y]))[0])
            if not wet(np.array([x]), np.array([y]))[0] and (h > 26 or rn.random() < .16) and not (abs(a) < 150 and -14 < b_ < 120 and rn.random() < .8): tree(x, y, h - EY + 1, rn.uniform(6, 11), rn)
        flush(); z = g(cx, cy); return dict(cam=((0, 0, 3), (cx, cy, z + 26), 36 / (165 / d) * .9), a=dict(v=V((cx, cy, z))), n=NV, anim=lambda i: dict(cam=((0, 0, 3), (cx + rx * (-50 + 100 * i / (NV - 1)), cy + ry * (-50 + 100 * i / (NV - 1)), z + 21 + 6 * i / (NV - 1)), 36 / (165 / d) * (.86 + .16 * i / (NV - 1)))), sun=V((fy + .15, -fx - .2, .55)).normalized(), amb=.24)
    def s_song():
        """망원경 속: 북쪽 멀리 송악산(바위 산줄기)"""
        water(-EY); o = land("scn", -15400, 3000, 3000, 27000, 40, rough=2.2); o.location = (0, 0, -EY); X, Y = np.meshgrid(np.arange(-15000, -5000, 60.), np.arange(18000, 26500, 60.)); z = height(X, Y); i = np.unravel_index(z.argmax(), z.shape); cx, cy = float(X[i]), float(Y[i]); d = math.hypot(cx, cy); print("송악산", cx, cy, z.max(), d, flush=True); fx, fy = cx / d, cy / d; rx, ry = fy, -fx
        return dict(cam=((0, 0, 3), (cx, cy, 150), 36 / (6400 / d)), a=dict(top=V((cx, cy, z.max() - EY)), hz=V((cx * 9, cy * 9, 0))), n=NS, anim=lambda i: dict(cam=((0, 0, 3), (cx + rx * (-900 + 1500 * i / (NS - 1)), cy + ry * (-900 + 1500 * i / (NS - 1)), 150), 36 / (6400 / d))), sun=V((fy, -fx, .5)).normalized(), amb=.24)
    SHOTS = dict(air=s_air, terr=s_terr, tel=s_tel, plaza=s_plaza, vill=s_vill, song=s_song)
    def far(fn):
        def g():
            q = fn(); an = q["anim"]
            def a(i): [setattr(c, "clip_end", 90000) for c in bpy.data.cameras]; [setattr(c, "clip_start", .1) for c in bpy.data.cameras]; return an(i)
            q["anim"] = a; return q
        return g
    main({k: (far(f) if k != "air" else f) for k, f in SHOTS.items()})
