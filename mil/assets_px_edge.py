"""MD71 동서남북 끝 3D: 한 장의 큰 한반도 판 위를 나는 카메라(fly: 전체→제주→독도 쪽→비단섬→온성→전체) + 실제 해안선으로 만든 마라도(mara)·독도(dok) 둘레 돌기.
섬 자료 = mil/data/isles.json(해안선·건물·길 OpenStreetMap, 마라도 표고 SRTM, 독도는 해안선+봉우리 공개 높이로 만든 개략 지형). 경비 시설·깃발은 그리지 않는다.
사용: MIL_GPU=OPTIX <bpy python> mil/assets_px_edge.py <fly|mara|dok> out/px3_md71 [장 번호,…]     편에서: import assets_px_edge as G → G.Shot(폴더, "dok", i)"""
import sys, os, json, math
from functools import lru_cache
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import assets_px_map as MP
ROOT = MP.ROOT; W, H = 360, 640
ISL = lru_cache(None)(lambda: json.load(open(f"{ROOT}/mil/data/isles.json", encoding="utf-8")))
E_ = lambda u: u * u * (3 - 2 * u)
# ---------------- 지도 비행 길 (30fps). 각 구간 = (장수, 시작 카메라, 끝 카메라, 위로 솟는 폭)  카메라 = (경도, 위도, span, el)
ALL, JEJU, DOK, BID, ONS = (128.4, 38.95, 16.2, 60), (126.36, 33.30, 2.3, 50), (131.45, 37.32, 2.6, 50), (124.42, 39.86, 2.4, 50), (129.95, 42.72, 3.0, 50)
LEGS = dict(a=(36, ALL, JEJU, 0), b=(44, JEJU, DOK, 4.0), c=(44, DOK, BID, 4.5), d=(40, BID, ONS, 3.5), e=(40, ONS, ALL, 0))
def leg(k, i):
    n, p, q, up = LEGS[k]; u = E_(i / (n - 1)); s = math.exp(math.log(p[2]) * (1 - u) + math.log(q[2]) * u) + up * math.sin(math.pi * u); v = u if up or p[2] == q[2] else (p[2] - s) / (p[2] - q[2])   # 넓이가 바뀌는 만큼만 옮겨 가면 목표가 화면에서 곧게 다가온다
    return dict(at=(p[0] + (q[0] - p[0]) * v, p[1] + (q[1] - p[1]) * v), span=s, el=p[3] + (q[3] - p[3]) * u, yaw=0, lens=50)
FLY = [(k, i) for k in LEGS for i in range(LEGS[k][0])]
OFF = {k: sum(LEGS[q][0] for q in list(LEGS)[:j]) for j, k in enumerate(LEGS)}
# ---------------- 섬 둘레: 카메라 = 섬 중심, 화면 너비(도), 내려다보는 각, 도는 각
NM, ND = 132, 138
def orbit(k, i):
    if k == "mara": u = i / (NM - 1); q = E_(min(1, u * 1.5)); return dict(at=(126.2676 + .0002 * q, 33.1178 - .0022 * q), span=.0135 * (.0066 / .0135) ** q, el=48 - 34 * q, yaw=6 - 40 * u, lens=50)
    u = i / (ND - 1); q = E_(min(1, u * 1.35)); return dict(at=(131.8672 + .0024 * q, 37.2410 - .0008 * q), span=.0135 * (.0062 / .0135) ** q, el=27 - 18.5 * q, yaw=-6 - 44 * u, lens=50)

def dist(Mk, st):
    """땅 칸에서 물까지 거리(칸): 두 번 훑는 근사 거리 변환"""
    d = np.where(Mk, 1e6, 0.0)
    for _ in range(60):
        o = d.copy()
        for dy, dx, c in ((1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)): d = np.minimum(d, np.roll(d, (dy, dx), (0, 1)) + c)
        if np.array_equal(o, d): break
    return d * st
def polyset(k): return [np.array(p, float) for p in ISL()[{"mara": "marado", "dok": "dokdo"}[k]]["polys"]]
def with_polys(P, fn):
    old = list(MP._P); MP._P[:] = P
    try: return fn()
    finally: MP._P[:] = old

# ---------------- 편에서 쓰는 2D 쪽 ----------------
class Shot(MP.View):
    """fly는 한반도 해안선, mara·dok은 섬 해안선으로 바다색을 칠한다"""
    def __init__(s, D, k, i):
        if k == "fly": MP.View.__init__(s, D, f"fly{i:03d}"); s.u, s.v = s.u + (s.at[0] - 121) * 1.5, s.v + (s.at[1] - 30) * 1.9; return       # 물결·구름이 지도와 함께 흐르게
        import px_look as L; from PIL import Image
        MP.Cam.__init__(s, **json.load(open(f"{D}/{k}{i:03d}_map.json"))); s.L = L; s.rgba, cls, lit = L.toon3(D, f"{k}{i:03d}", bands=(.40, .74), grime=.05); a = np.array(s.rgba); sea = cls == "dark"; s.land = (a[..., 3] > 0) & ~sea; s.lon, s.lat = s.ll(); X, Y = s.ground()
        rd = np.asarray(Image.open(f"{D}/{k}{i:03d}_lit.png").convert("L")).astype(float) / 255; s.shade = sea & (rd < .42); a[sea, 3] = 0; s.rgba = Image.fromarray(a); s.air = np.isnan(X)
        x0, y0, w, M1, M2, M3 = shallow(k); q = np.nan_to_num((s.lon - x0) / w * 1000, nan=-1), np.nan_to_num((s.lat - y0) / w * 1000, nan=-1); ok = (q[0] >= 0) & (q[0] < 999) & (q[1] >= 0) & (q[1] < 999); ix, iy = np.clip(q[0], 0, 999).astype(int), np.clip(q[1], 0, 999).astype(int); g = lambda M: np.where(ok, M[iy, ix], 0)
        s.near = np.clip(g(M2) * 1.4, 0, 1) * .75 + np.clip(g(M3) * 1.4, 0, 1) * .3; s.rim = (g(M1) > .10) & ~s.land; s.u, s.v = np.nan_to_num(s.lon - x0) * 9000, np.nan_to_num(s.lat - y0) * 17000
        s.far = np.clip(np.hypot(np.nan_to_num(X, nan=900.) - s.pos[0], np.nan_to_num(Y, nan=900.) - s.pos[1]) / 120, 0, 1)
    def world(s, t):
        """섬: 섬 자리에 붙은 물결 + 얕은 물빛 + 흰 파도 테두리 + 수평선 위 맑은 하늘. 먼 물결은 잔잔하게(점 떨림 막기)"""
        from PIL import Image
        L = s.L; sa = MP._sea_at; k = np.clip(1.1 - s.far * 2.2, .22, 1); a = sa(s.u * .55 + t * .5 + 400, s.v * .8 + t * .8 + 300, 31) - .5; b = sa(s.u * 1.7 - t * 1.1 + 700, s.v * 2.2 + t * 1.4 + 200, 44) - .5; w = sa(s.u * .10 + t * .1 + 90, s.v * .14 + 60, 52) - .5
        v = .40 + .55 * s.near + .10 * s.far + (a * 1.15 + b * .9) * k + w * .5; c = L.steps(np.clip(v, 0, 1), (L.Q[0], L.Q[1], L.Q[1], L.Q[2], L.Q[2], L.Q[3]), .6); g = (a + b) * k > .52 - .10 * np.clip((L.XS - 180) / 180, 0, 1); c[g] = L.Q[3]; g = (a + b) * k > .62; c[g] = L.CREAM[2]
        r = s.rim & (b + .5 + .25 * np.sin(t * 2.2 + s.u * .7 + s.v * .5) > .36); c[r] = L.CREAM[2]; r = s.rim & ~r; c[r] = L.Q[3]; c[s.shade & ~s.rim & (L.BT < .75)] = L.Q[0]; im = Image.fromarray(c)
        if s.air.any(): hz = int(s.air.all(1).sum()); sk = np.asarray(L.sky(max(60, hz + 1), 5, drift=t * 5)); o = np.array(im); o[s.air] = sk[s.air]; im = Image.fromarray(o)
        im.paste(s.rgba, (0, 0), s.rgba); return im
@lru_cache(None)
def shallow(k):
    """섬 둘레 물가 거리 그림(고정 상자 1000칸)"""
    P = polyset(k); a = np.vstack(P); w = max(np.ptp(a[:, 0]), np.ptp(a[:, 1])) * 1.35; x0, y0 = (a[:, 0].min() + a[:, 0].max() - w) / 2, (a[:, 1].min() + a[:, 1].max() - w) / 2; M = with_polys(P, lambda: MP.raster(x0, y0, x0 + w, y0 + w, 1000, 1000)); return x0, y0, w, MP.blur(M, 2), MP.blur(M, 9), MP.blur(M, 34)

# ---------------- 3D ----------------
if __name__ == "__main__":
    from assets_px_people import *
    import assets_px_people as Q
    A.RW, A.RH = 360, 640
    SUNV = V((1, .25, .72)).normalized()
    def grid(name, X, Y, Z, mi, cs, keep):
        ny, nx = X.shape; i = np.arange(nx * ny).reshape(ny, nx); kq = keep[:-1, :-1] | keep[1:, :-1] | keep[1:, 1:] | keep[:-1, 1:]; F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1)[kq]; use = np.unique(F); new = np.zeros(nx * ny, np.int32); new[use] = np.arange(len(use)); F = new[F]; P = np.stack([X, Y, Z], -1).reshape(-1, 3)[use].astype(np.float32)
        me = bpy.data.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set("co", P.ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32)); me.polygons.foreach_set("loop_total", np.full(len(F), 4, np.int32))
        for c in cs: me.materials.append(m(c))
        me.polygons.foreach_set("material_index", mi[:-1, :-1][kq].astype(np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); me.update(calc_edges=True); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); print(name, len(P), "점", flush=True); return o
    def water(size=9000): bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, 0)); o = bpy.context.object; o.name = "sea"; o.data.materials.append(m("dark"))
    def camof(c): C = MP.Cam(**c); return (tuple(C.pos), (0, 0, 0), c["lens"])
    OUTD = os.path.abspath(sys.argv[2])
    def save(n, c): json.dump(c, open(f"{OUTD}/{n}_map.json", "w"))
    def s_fly():
        """판은 한 번만 만들고 장마다 판의 크기·자리만 바꾼다(=카메라가 난다)"""
        water(2400); IN = (121.0, 31.8, 134.6, 44.6)
        def plate(nm, x0, y0, x1, y1, st, hole=None):
            nx, ny = int((x1 - x0) / st), int((y1 - y0) / st); Mk = MP.raster(x0, y0, x1, y1, nx, ny); lon, lat = np.meshgrid(x0 + (np.arange(nx) + .5) * st, y0 + (np.arange(ny) + .5) * st)
            k = 10 / 9 / .8; gx, gy = (lon - 127.6) * .8 * k, (lat - 37) * k; q = st * k; b = lambda r: MP.blur(Mk, r / q); e = np.clip((b(.012) - .35) * 3.5, 0, 1); inn = np.clip(b(.12) * 1.7 - .75, 0, 1); n = lambda f, s: S.noise2(gx * f + 31, gy * f + 17, s)
            fold = np.abs(n(1.7, 3) - .5) * 1.5 + np.abs(n(3.9, 4) - .5) * .8 + np.abs(n(8.5, 5) - .5) * .35 + np.abs(n(19, 6) - .5) * .14; mt = MP.relief(lon, lat) * (1.25 - fold) * .62 + (.30 - fold * .22) * .30 + (n(2.3, 8) - .5) * .05; Z = e * .13 + inn * np.clip(mt, 0, 9) * .95; h = mt * inn; w = h + (n(9, 9) - .5) * .10; mi = np.where(e < .8, 1, np.where(w > .50, 2, np.where(w > .27, 1, 0))); kp = e > 0
            if hole: kp &= ~((lon > hole[0] + st * 1.5) & (lon < hole[2] - st * 1.5) & (lat > hole[1] + st * 1.5) & (lat < hole[3] - st * 1.5)); Z = Z - .004
            return grid(nm, lon - 127.6, lat - 37, Z - .02, mi, ("brick", "bag", "rock"), kp)
        os_ = [plate("land", *IN, .0092), plate("far", 112, 26, 145, 50, .034, IN)]
        def an(j):
            c = leg(*FLY[j]); at, sp = c["at"], c["span"]; kx, ky = 10 / sp, 10 / (sp * math.cos(math.radians(at[1]))); sc_ = (kx, ky, min(2.2, (9 / sp) ** .62)); [(setattr(o, "scale", sc_), setattr(o, "location", ((127.6 - at[0]) * kx, (37 - at[1]) * ky, 0))) for o in os_]; save(f"fly{j:03d}", c); [(setattr(q, "clip_start", .5), setattr(q, "clip_end", 1500)) for q in bpy.data.cameras]; return dict(cam=camof(c))
        return dict(cam=camof(leg("a", 0)), n=len(FLY), anim=an, sun=SUNV, amb=.17)
    def island(k, n_, build, box, cell):
        """섬 하나: 미터 좌표로 땅을 만들고(부모 빈 물체에 묶음) 장마다 크기·자리만 바꾼다"""
        water(); la = (box[1] + box[3]) / 2; lo = (box[0] + box[2]) / 2; mx, my = 111320 * math.cos(math.radians(la)), 111000; nx, ny = int((box[2] - box[0]) * mx / cell), int((box[3] - box[1]) * my / cell); Mk = with_polys(polyset(k), lambda: MP.raster(*box, nx, ny)); X, Y = np.meshgrid((np.arange(nx) + .5) * cell + (box[0] - lo) * mx, (np.arange(ny) + .5) * cell + (box[1] - la) * my)
        root = bpy.data.objects.new("root", None); bpy.context.collection.objects.link(root); o0 = set(bpy.data.objects); build(X, Y, Mk, cell, lambda a, b: ((a - lo) * mx, (b - la) * my)); bushes()
        for o in set(bpy.data.objects) - o0: o.parent = root
        def an(j):
            c = orbit(k, j); at, sp = c["at"], c["span"]; kx = 10 / (sp * mx); root.scale = (kx, 10 / (sp * math.cos(math.radians(at[1])) * my), kx * EXAG[k]); root.location = ((lo - at[0]) * mx * kx, (la - at[1]) * 10 / (sp * math.cos(math.radians(at[1]))), 0); save(f"{k}{j:03d}", c); return dict(cam=camof(c))
        return dict(cam=camof(orbit(k, 0)), n=n_, anim=an, sun=V((.80, .42, .50)).normalized() if k == "dok" else V((.95, -.30, .55)).normalized(), amb=.20)
    BS = {}
    def bush(c, vs): b = BS.setdefault(c, ([], [])); i = len(b[0]); b[0].extend(vs); b[1].extend((i, i + 1 + w, i + 1 + (w + 1) % 8) for w in range(8))
    def bushes(): [mesh("sh" + c, v, f, c) for c, (v, f) in BS.items()]; BS.clear()
    EXAG = dict(mara=1.7, dok=1.0)
    nz = lambda X, Y, f, s: S.noise2(X * f + 531, Y * f + 717, s)
    def b_mara(X, Y, Mk, cell, xy):
        D = ISL()["marado"]["dem"]; z = np.array(D["z"]); bx_ = D["box"]; a0, b0 = xy(bx_[0], bx_[1]); a1, b1 = xy(bx_[2], bx_[3]); u, v = np.clip((X - a0) / (a1 - a0) * 79, 0, 78.999), np.clip((Y - b0) / (b1 - b0) * 149, 0, 148.999); i, j = u.astype(int), v.astype(int); fu, fv = u - i, v - j; g = (z[j, i] * (1 - fu) + z[j, i + 1] * fu) * (1 - fv) + (z[j + 1, i] * (1 - fu) + z[j + 1, i + 1] * fu) * fv
        d = dist(Mk, cell); top = np.maximum(g * 1.05, 9) + 2.0; rag = (nz(X, Y, .055, 3) - .5) * 9 + (nz(X, Y, .16, 4) - .5) * 5; sh = np.clip((d + rag * .5 - 7) / 9, 0, 1); step_ = np.floor(sh * 4 + nz(X, Y, .12, 6)) / 4 * .6 + sh * .4; Z = np.where(Mk, 1.6 + np.clip(d / 6, 0, 1) * 1.6 + top * np.clip(step_, 0, 1) + (nz(X, Y, .05, 9) - .5) * 1.1 * sh, -4); hgt = lambda x, y: float(Z[int(np.clip((y - Y[0, 0]) / cell, 0, Y.shape[0] - 1)), int(np.clip((x - X[0, 0]) / cell, 0, X.shape[1] - 1))])
        gr = nz(X, Y, .035, 11) + (nz(X, Y, .14, 12) - .5) * .5; mi = np.where(sh < .93, np.where(nz(X, Y, .09, 14) > .64, 3, 1), np.where(gr > .66, 2, 0))
        Rd = np.zeros_like(Mk)
        for P in ISL()["marado"]["roads"]:
            Pm = [xy(*p) for p in P]
            for (xa, ya), (xb, yb) in zip(Pm, Pm[1:]):
                L_ = max(1, int(math.hypot(xb - xa, yb - ya) / cell * 1.5))
                for q in range(L_ + 1): x, y = xa + (xb - xa) * q / L_, ya + (yb - ya) * q / L_; r = 1.9 / cell; ix, iy = (x - X[0, 0]) / cell, (y - Y[0, 0]) / cell; Rd[max(0, int(iy - r)):int(iy + r) + 1, max(0, int(ix - r)):int(ix + r) + 1] = True
        mi = np.where(Rd & Mk & (sh > .6), 4, mi); grid("isle", X, Y, Z, mi, ("brick", "asph", "khaki", "wall", "paper"), Mk)
        rn = random.Random(5); lx, ly = xy(126.26922, 33.11656)
        for k_, P in enumerate(ISL()["marado"]["bld"]):
            p = [xy(*q) for q in P[:-1]]
            if len(p) < 3: continue
            cx, cy = sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p)
            if math.hypot(cx - lx, cy - ly) < 22: continue
            (ax, ay), (bx2, by2) = p[0], p[1]; an_ = math.atan2(by2 - ay, bx2 - ax); r_ = [((q[0] - cx) * math.cos(an_) + (q[1] - cy) * math.sin(an_), -(q[0] - cx) * math.sin(an_) + (q[1] - cy) * math.cos(an_)) for q in p]; hx, hy = max(3.2, (max(q[0] for q in r_) - min(q[0] for q in r_)) / 2), max(3.0, (max(q[1] for q in r_) - min(q[1] for q in r_)) / 2); z0 = hgt(cx, cy); hh = 3.4 + rn.random() * 1.6
            Mx = T3(cx, cy, z0) @ E(0, 0, math.degrees(an_)); bx(f"bw{k_}", Mx @ T3(0, 0, hh / 2 - .6), (hx, hy, hh / 2 + .6), rn.choice(("paper", "snow", "cream")), 0); c = rn.choice(("red", "teal", "blue", "mustard", "red")); e_ = .7; o = mesh(f"br{k_}", [(x, y, hh) for x, y in ((-hx - e_, -hy - e_), (hx + e_, -hy - e_), (hx + e_, hy + e_), (-hx - e_, hy + e_))] + [(-hx * .7, 0, hh + 2.3), (hx * .7, 0, hh + 2.3)], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (3, 2, 1, 0)], c); o.matrix_world = Mx
        z0 = hgt(lx, ly)                                                                       # 등대: 흰 8각 탑(높이 16m) + 난간 + 등롱 + 붙은 건물
        rod("lb", (lx, ly, z0 - 2), (lx, ly, z0 + 1.2), 5.4, "rock", 5.2, 8); rod("lt", (lx, ly, z0 + 1), (lx, ly, z0 + 12.5), 3.3, "snow", 2.5, 8); rod("lg", (lx, ly, z0 + 12.5), (lx, ly, z0 + 13.2), 3.9, "steel", verts=8); rod("ll", (lx, ly, z0 + 13.2), (lx, ly, z0 + 15.6), 1.9, "glass", verts=8); rod("lr", (lx, ly, z0 + 15.6), (lx, ly, z0 + 17.4), 2.5, "red", .3, 8); [rod(f"lw{q}", (lx + 3.7 * math.cos(q * .785), ly + 3.7 * math.sin(q * .785), z0 + 13.2), (lx + 3.7 * math.cos(q * .785), ly + 3.7 * math.sin(q * .785), z0 + 14.5), .16, "steel", verts=4) for q in range(8)]; [bx(f"lq{q}", T3(lx - 3.1 + q * .1, ly - .4, z0 + 4 + q * 3) , (.5, .6, .8), "gun", 0) for q in range(3)]; bx("lh", T3(lx - 9, ly + 1, z0 + 1.6), (5, 3.6, 2.6), "snow", 0); bx("lhr", T3(lx - 9, ly + 1, z0 + 4.5), (5.6, 4.2, .5), "blue", 0)
        for q in range(420):                                                                  # 억새·낮은 덤불 무리
            x, y = rn.uniform(X.min(), X.max()), rn.uniform(Y.min(), Y.max()); a, b = int((y - Y[0, 0]) / cell), int((x - X[0, 0]) / cell)
            if 0 <= a < Mk.shape[0] and 0 <= b < Mk.shape[1] and sh[a, b] > .98 and not Rd[a, b]: r = rn.uniform(1.2, 2.6); zz = Z[a, b]; bush(rn.choice(("grass", "khaki", "khaki", "uni")), [(x, y, zz + r * 1.1)] + [(x + r * (1 if w % 2 else .6) * math.cos(w * .7854), y + r * (1 if w % 2 else .6) * math.sin(w * .7854), zz - .2) for w in range(8)])
    def b_dok(X, Y, Mk, cell, xy):
        """해안선(실제) + 봉우리 높이(공개 자료) → 가파른 바위섬. 봉우리 사이 능선·골은 개략"""
        d = dist(Mk, cell); I = ISL()["dokdo"]; Z = np.zeros_like(X); pk = [(n, *xy(a, b), h) for n, a, b, h in I["peaks"]]
        big_ = [("대한봉", 1.0, 92), ("탕건봉", 1.0, 40), ("우산봉", 1.0, 78)]; env = np.zeros_like(X); hv = {n: (x, y, h) for n, x, y, h in pk}
        for n, k_, w in big_: x, y, h = hv[n]; r = np.hypot(X - x, Y - y) * (1 + (nz(X, Y, .012, 21) - .5) * .5); env = np.maximum(env, h * (1 - np.clip(r / (w * 2.1), 0, 1) ** 1.35 * .72))
        def rdg(P, w):
            f = np.zeros_like(X)
            for (a, b, h0), (c, e, h1) in zip(P, P[1:]): (xa, ya), (xb, yb) = xy(a, b), xy(c, e); dx, dy = xb - xa, yb - ya; u = np.clip(((X - xa) * dx + (Y - ya) * dy) / (dx * dx + dy * dy), 0, 1); r = np.hypot(X - xa - u * dx, Y - ya - u * dy); f = np.maximum(f, (h0 + (h1 - h0) * u) * (1 - np.clip(r / w, 0, 1) ** 1.3 * .75))
            return f
        env = np.maximum(env, rdg([(131.86535, 37.24127, 160), (131.8655, 37.2424, 112), (131.86557, 37.24358, 96)], 90)); env = np.maximum(env, rdg([(131.86962, 37.2408, 96), (131.8703, 37.2399, 84), (131.8697, 37.23935, 88), (131.8695, 37.2387, 62)], 80)); env = np.maximum(env, rdg([(131.8689, 37.2402, 74), (131.8689, 37.2395, 72)], 60))
        flute = np.abs(nz(X, Y, .055, 3) - .5) * 1.6 + np.abs(nz(X, Y, .13, 4) - .5) * .9 + np.abs(nz(X, Y, .30, 5) - .5) * .4; wall = np.clip((d - flute * 9) / 30, 0, 1) ** .62; Z = env * wall * (1.08 - flute * .30)
        x, y = xy(131.8692982, 37.2403161); r = np.hypot(X - x, Y - y); Z -= np.clip(1 - r / 24, 0, 1) ** .6 * 52 * (Z > 20)                                              # 천장굴(동도 가운데 움푹한 구멍)
        for n, x, y, h in pk:
            if n not in hv or n in ("대한봉", "우산봉", "탕건봉"): continue
            r = np.hypot(X - x, Y - y); small = r < 60; Z = np.where(small & (env < 25) | (r < 26), np.maximum(np.minimum(Z, 9e9), h * np.clip(1 - (r / max(16, h * .62)) ** 1.6, 0, 1) * (1.05 - flute * .25)), Z)
        Z = np.where(Mk, np.maximum(Z, 1.4 + np.minimum(d, 12) * .55 * (1.2 - flute * .5)), -4.0); x, y = xy(131.86897, 37.239497); r = np.hypot(X - x, Y - y); z_ = float(np.median(Z[r < 9])) if (r < 9).any() else 60
        Z = Z + (np.floor(Z / 7 + nz(X, Y, .03, 8) * 2) * 7 - Z) * .16 * (d > 2)                                                                                             # 층진 바위 결
        Z = Z - np.abs(nz(X, Y, .34, 31) - .5) * 9 * np.clip(d / 6, 0, 1) - np.abs(nz(X, Y, .19, 32) - .5) * 12 * np.clip(d / 9, 0, 1); gy, gx = np.gradient(MP.blur(Z, 2), cell); slope = np.hypot(gx, gy); green = (slope < 1.75 + (nz(X, Y, .05, 15) - .5) * 1.8) & (Z > 20) ; mi = np.where(green, np.where(nz(X, Y, .08, 16) > .60, 3, 0), np.where(nz(X, Y, .16, 14) * .6 + nz(X, Y, .05, 19) * .4 > .63, 2, 1)); hgt = lambda x, y: float(Z[int((y - Y[0, 0]) / cell), int((x - X[0, 0]) / cell)])
        grid("isle", X, Y, Z, mi, ("brick", "wall", "bag", "khaki"), Mk)
        lx, ly = xy(131.8697057, 37.2393552); z0 = hgt(lx, ly) - 1; rod("lt", (lx, ly, z0 - 3), (lx, ly, z0 + 11), 3.0, "snow", 2.4, 10); rod("lg", (lx, ly, z0 + 11), (lx, ly, z0 + 11.8), 3.5, "steel", verts=10); rod("ll", (lx, ly, z0 + 11.8), (lx, ly, z0 + 14), 1.7, "glass", verts=8); rod("lr", (lx, ly, z0 + 14), (lx, ly, z0 + 16), 2.2, "red", .3, 8); bx("lh", T3(lx - 7, ly + 1, z0 + 1), (4.6, 3.4, 4), "snow", 0)
        rn = random.Random(8)
        for q in range(700):
            a, b = rn.randrange(Mk.shape[0]), rn.randrange(Mk.shape[1])
            if green[a, b] and Mk[a, b]: r = rn.uniform(1.4, 3.0); x, y, zz = X[a, b], Y[a, b], Z[a, b]; bush(rn.choice(("grass", "uni", "khaki")), [(x, y, zz + r)] + [(x + r * (1 if w % 2 else .6) * math.cos(w * .7854), y + r * (1 if w % 2 else .6) * math.sin(w * .7854), zz - r * .7) for w in range(8)])
    SHOTS = dict(fly=s_fly, mara=lambda: island("mara", NM, b_mara, (126.2625, 33.1110, 126.2725, 33.1252), 1.5), dok=lambda: island("dok", ND, b_dok, (131.8605, 37.2368, 131.8740, 37.2485), 1.3))
    main(SHOTS)
