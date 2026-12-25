"""공용 입체 지도판(화풍 v3): 실제 해안선(mil/data/korea_land_wide.json, 112~145E·26~50N)으로 만든 두께·산줄기 있는 3D 땅. 산은 실제 산맥 위치의 개략(높이 과장).
1) 3D 렌더: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_map.py <이름> out/MDNNN/px3 --at 127.6,36 --span 9 [--el 58] [--yaw 0] [--lens 50] [--relief 1] [--grid 1100]
   (--at 화면 가운데 경위도, --span 가운데 줄의 화면 너비=경도 몇 도, --el 내려다보는 각(90=바로 위), --yaw 도는 각, --relief 산 높이 배율)
2) 편에서: import assets_px_map as MP; v = MP.View("out/MDNNN/px3", "이름"); im = v.frame(t) → 물결치는 바다+땅 그림(360x640) / v.px(경도, 위도, 높이=0) → 화면 좌표(높이 1 = 화면 너비의 1/10)
   v.lon·v.lat = 칸마다 경위도 배열(구역 칠하기용, 하늘은 nan), v.land = 땅 마스크. 데이터에 없는 작은 섬(마라도·이어도 등)은 점 수를 지어내지 말고 v.px 자리에 표시로 찍는다."""
import sys, os, json, math
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W, H = 360, 640
_P = []
def polys():
    if not _P: _P.extend(np.array(p, float) for p in json.load(open(f"{ROOT}/mil/data/korea_land_wide.json"))["polys"] if len(p) > 2)
    return _P
def raster(x0, y0, x1, y1, nx, ny):
    """실제 해안선 → 땅 칸(ny, nx), 아래 줄이 남쪽"""
    M = np.zeros((ny, nx), bool); sx, sy = nx / (x1 - x0), ny / (y1 - y0)
    for p in polys():
        if p[:, 0].max() < x0 or p[:, 0].min() > x1 or p[:, 1].max() < y0 or p[:, 1].min() > y1: continue
        X, Y = (p[:, 0] - x0) * sx, (p[:, 1] - y0) * sy; r0, r1 = max(0, int(Y.min())), min(ny, int(Y.max()) + 1)
        if r1 <= r0: continue
        T = np.zeros((r1 - r0, nx + 1), np.int32)
        for i in range(len(X)):
            a, b, c, d = X[i - 1], Y[i - 1], X[i], Y[i]
            if b == d: continue
            if b > d: a, b, c, d = c, d, a, b
            q = np.arange(max(r0, math.ceil(b - .5)), min(r1, math.ceil(d - .5)))
            if len(q): np.add.at(T, (q - r0, np.clip(np.ceil(a + (q + .5 - b) * (c - a) / (d - b) - .5).astype(int), 0, nx)), 1)
        M[r0:r1] |= (np.cumsum(T, 1)[:, :nx] % 2).astype(bool)
    return M
def blur(a, r):
    """상자 흐림 3번(거리 비슷한 값)"""
    a = a.astype(np.float32); r = max(1, int(r))
    for _ in range(3):
        for ax in (0, 1): p = np.pad(a, [(r + 1, r) if k == ax else (0, 0) for k in (0, 1)], mode="edge"); c = np.cumsum(p, ax, dtype=np.float64); n = a.shape[ax]; a = ((np.take(c, np.arange(n) + 2 * r + 1, ax) - np.take(c, np.arange(n), ax)) / (2 * r + 1)).astype(np.float32)
    return a

class Cam:
    """경위도 ↔ 평면(가로 10칸 = span도) ↔ 화면. 3D 렌더와 같은 식"""
    def __init__(s, at, span, el=58, yaw=0, lens=50, **k):
        s.at, s.span, s.el, s.yaw, s.lens = tuple(at), span, el, yaw, lens; s.k = 10 / (span * math.cos(math.radians(at[1]))); s.f = lens / 36 * H; s.d = s.f * 10 / W
        e, y = math.radians(el), math.radians(yaw); s.fw = np.array([math.sin(y) * math.cos(e), math.cos(y) * math.cos(e), -math.sin(e)]); s.rt = np.array([math.cos(y), -math.sin(y), 0]); s.up = np.cross(s.rt, s.fw); s.pos = -s.fw * s.d
    def xy(s, lon, lat): return (lon - s.at[0]) * math.cos(math.radians(s.at[1])) * s.k, (lat - s.at[1]) * s.k
    def px(s, lon, lat, h=0.0):
        x, y = s.xy(lon, lat); v = np.array([x, y, h]) - s.pos; z = v @ s.fw; return W / 2 + s.f * (v @ s.rt) / z, H / 2 - s.f * (v @ s.up) / z
    def ground(s):
        """칸마다 z=0 평면 좌표(X, Y)"""
        Y, X = np.mgrid[0:H, 0:W] + .5; r = s.fw + ((X - W / 2) / s.f)[..., None] * s.rt + ((H / 2 - Y) / s.f)[..., None] * s.up; q = np.where(r[..., 2] < -1e-3, -s.pos[2] / np.minimum(r[..., 2], -1e-3), np.nan); return s.pos[0] + r[..., 0] * q, s.pos[1] + r[..., 1] * q
    def ll(s): X, Y = s.ground(); return X / (math.cos(math.radians(s.at[1])) * s.k) + s.at[0], Y / s.k + s.at[1]

# ---------------- 편에서 쓰는 2D 쪽 ----------------
_TX = {}
def _sea_at(u, v, seed):
    """px_look._sea_at과 같은 결을 가장 가까운 칸으로 읽는다(결을 4배로 미리 키워 두어 빠름)"""
    if seed not in _TX:
        import px_look as L; q = np.arange(2048) / 2; _TX[seed] = L._sea_at(*np.meshgrid(q, q[:1024]), seed).astype(np.float32)
    return _TX[seed][(v * 2).astype(np.int32) & 1023, (u * 2).astype(np.int32) & 2047]
class View(Cam):
    def __init__(s, D, name):
        import px_look as L; from PIL import Image
        super().__init__(**json.load(open(f"{D}/{name}_map.json"))); s.L = L; s.rgba, cls, lit = L.toon3(D, name, bands=(.40, .74), grime=.05); a = np.array(s.rgba); sea = cls == "dark"; s.land = (a[..., 3] > 0) & ~sea & ~(a[..., :3] == L.INK).all(-1); s.lon, s.lat = s.ll(); X, Y = s.ground()
        rd = np.asarray(Image.open(f"{D}/{name}_lit.png").convert("L")).astype(float) / 255; s.shade = sea & (rd < .42); a[sea | ~s.land, 3] = 0; s.rgba = Image.fromarray(a)
        b = np.nan_to_num([s.lon.min(), s.lat.min(), s.lon.max(), s.lat.max()]) if not np.isnan(s.lon).any() else (112, 26, 145, 50); n = 1000; M = raster(b[0], b[1], b[2], b[3], n, n)
        ix, iy = [np.clip(np.nan_to_num((v - lo) / (hi - lo) * n), 0, n - 1).astype(int) for v, lo, hi in ((s.lon, b[0], b[2]), (s.lat, b[1], b[3]))]; f = n / (b[2] - b[0]) * s.span / 100; s.near = np.clip(blur(M, f * 2.2)[iy, ix] * 1.5, 0, 1) * .6 + np.clip(blur(M, f * 9)[iy, ix] * 1.6, 0, 1) * .4; s.rim = (blur(M, f * .55)[iy, ix] > .10) & ~s.land; s.u, s.v = np.nan_to_num(X), np.nan_to_num(Y)
    def sea(s, t):
        """해안 가까이 밝은 물 + 지도 평면에 붙어 흐르는 잔물결"""
        L = s.L; a = _sea_at(s.u * 9 + t * 1.6 + 400, s.v * 26 + t * 2.2 + 300, 31); b = _sea_at(s.u * 22 - t * 2.4 + 700, s.v * 60 + t * 3 + 200, 44); w = _sea_at(s.u * 2 + t * .5 + 90, s.v * 3 + 60, 52); lx = np.clip((L.XS + (640 - L.YS) * .25) / 520, 0, 1); v = .13 + .62 * s.near + .22 * lx + (a - .5) * .50 + (b - .5) * .34 + (w - .5) * .45
        c = L.steps(np.clip(v, 0, 1), (L.Q[0], L.Q[1], L.Q[1], L.Q[2], L.Q[3]), .5); sun = np.clip((L.XS - 150) / 260, 0, 1) * .5 + .08; g = (b + a > 1.50 - sun * .35); c[g] = L.Q[2]; g2 = (b + a > 1.62 - sun * .35); c[g2] = L.K[5]; r = s.rim & ((b > .42) | (L.BT > .5)); c[r] = L.Q[3]; c[s.shade & (L.BT < .85)] = L.Q[0]; return c
    def frame(s, t, clouds=True):
        from PIL import Image
        im = Image.fromarray(s.sea(t)); im.paste(s.rgba, (0, 0), s.rgba)
        if clouds:                                                                                  # 땅 위로 천천히 흐르는 조각구름 + 왼쪽 아래 그림자(깊이·움직임). clouds=양(기본 1)
            L = s.L; wu, wv = s._w = getattr(s, '_w', None) or ((_sea_at(s.u * 5 + 30, s.v * 2.6 + 11, 91) - .5) * 1.5, (_sea_at(s.u * 5 + 77, s.v * 2.6 + 55, 92) - .5) * 1.1); q = lambda ox, oy: (lambda u, v: _sea_at(u * 1.7 + t * .30 + 200, v * 1.0 + 90, 63) * .60 + _sea_at(u * 6 + t * .42 + 50, v * 3.6 + 40, 71) * .28 + _sea_at(u * 19 + t * .6, v * 11, 77) * .18)(s.u + wu + (s.v + wv) * .5 + ox, s.v + wv - s.u * .3 + oy) - (.70 - .05 * float(clouds))
            a = np.array(im); sh = q(.28, .22) > .03; dk = s.land & sh & (L.BT < .55); a[dk] = L.O[0]; a[~s.land & sh & (L.BT < .4)] = L.Q[0]; c = q(0, 0); m = c > L.BT * .03; lit = np.clip((c - q(.10, .05)) * 7 + .55 + c * 1.2, 0, 1); a[m] = L.steps(lit, (L.K[2], L.S[1], L.CREAM[1], L.CREAM[2]), .5)[m]; im = Image.fromarray(a)
        return im

# ---------------- 3D 렌더 ----------------
RIDGE = [  # (높이, 폭도, [(경도, 위도)…]) 산맥 개략
    (1.0, .34, [(127.4, 39.1), (128.2, 38.4), (128.5, 37.9), (128.9, 37.2), (129.05, 36.6), (129.2, 35.7)]), (.62, .26, [(128.9, 37.05), (128.2, 36.75), (127.9, 36.2), (127.7, 35.8), (127.7, 35.33), (127.2, 34.95)]), (.42, .2, [(128.2, 37.9), (127.6, 37.6), (127.3, 37.3)]), (.38, .2, [(127.9, 36.9), (127.1, 36.6), (126.7, 36.4)]),
    (1.25, .42, [(127.1, 41.4), (126.9, 40.4), (126.8, 39.5)]), (1.4, .45, [(129.7, 42.1), (129.1, 41.6), (128.3, 41.1), (127.7, 40.6)]), (1.5, .3, [(128.06, 42.0), (128.0, 41.8)]), (.7, .3, [(126.8, 40.4), (126.0, 40.6), (125.2, 40.5)]), (.45, .22, [(126.7, 39.0), (126.1, 38.5), (125.5, 38.2)]), (1.0, .13, [(126.53, 33.36), (126.56, 33.36)]), (.8, .2, [(127.73, 35.34), (127.6, 35.3)]),
    (1.0, .6, [(125, 41.5), (127.5, 42.6), (129.5, 43.8), (131.5, 45)]), (.8, .7, [(134.5, 44), (137, 47)]), (.7, .4, [(123, 40.6), (122, 39.9)]), (.6, .5, [(117, 36.2), (118.5, 36.2)]), (.45, .35, [(120.6, 37.1), (121.8, 37.1)]), (.8, .8, [(117, 27), (119, 28.8), (118.5, 30)]), (.9, .9, [(113, 38), (114, 40)]),
    (1.6, .5, [(137.7, 35.6), (137.8, 36.7), (138.8, 37)]), (.8, .4, [(140.8, 40.5), (140.6, 39), (139.9, 37.3)]), (.7, .35, [(135, 35.2), (133, 35.0), (131.5, 34.5)]), (.9, .3, [(133.2, 33.75), (134.1, 33.9)]), (.9, .3, [(131.1, 33.0), (131.2, 32.5), (130.8, 31.9)]), (.9, .4, [(135.8, 34.2), (136.1, 34.1)]), (1.0, .5, [(142.8, 43.5), (142.9, 42.6)])]
def relief(lon, lat):
    h = np.zeros(lon.shape, np.float32)
    for a, w, pts in RIDGE:
        d = np.full(lon.shape, 1e9)
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]): k = math.cos(math.radians(y0)); X, Y, dx, dy = (lon - x0) * k, lat - y0, (x1 - x0) * k, y1 - y0; u = np.clip((X * dx + Y * dy) / (dx * dx + dy * dy), 0, 1); d = np.minimum(d, np.hypot(X - u * dx, Y - u * dy))
        h = np.maximum(h, a * np.exp(-(d / w) ** 2 / 1.4))
    return h
def render(name, out, at, span, el, yaw, lens, rl, grid):
    import bpy; sys.path.insert(0, os.path.join(ROOT, "mil")); import px_bpy, assets_bpy as A, assets_px_scene as SC; from mathutils import Vector
    C = Cam(at, span, el, yaw, lens); X, Y = C.ground(); X, Y = X[~np.isnan(X)], Y[~np.isnan(Y)]; lim = 40; x0, x1, y0, y1 = max(-lim, X.min()) - .6, min(lim, X.max()) + 2.5, max(-lim, Y.min()) - 1.5, min(lim, Y.max()) + .6
    k = math.cos(math.radians(at[1])) * C.k; b = (x0 / k + at[0], y0 / C.k + at[1], x1 / k + at[0], y1 / C.k + at[1]); st = max(x1 - x0, y1 - y0) / grid; nx, ny = int((x1 - x0) / st), int((y1 - y0) / st); M = raster(*b, nx, ny)
    gx, gy = np.meshgrid(x0 + (np.arange(nx) + .5) * st, y0 + (np.arange(ny) + .5) * st); lon, lat = gx / k + at[0], gy / C.k + at[1]; e = np.clip((blur(M, .012 / st) - .35) * 3.5, 0, 1); inn = np.clip(blur(M, .12 / st) * 1.7 - .75, 0, 1)
    n = lambda f, s: SC.noise2(gx * f + 31, gy * f + 17, s); zoom = min(1.0, 9 / span); fold = np.abs(n(1.7, 3) - .5) * 1.5 + np.abs(n(3.9, 4) - .5) * .8 + np.abs(n(8.5, 5) - .5) * .35; R_ = relief(lon, lat); mt = R_ * (1.25 - fold) * .62 + (.30 - fold * .22) * .30 + (n(2.3, 8) - .5) * .05
    Z = e * .13 + inn * np.clip(mt, 0, 9) * .95 * rl * (.55 + .45 * zoom); V = np.stack([gx, gy, Z - .02], -1).reshape(-1, 3).astype(np.float32); keep = (e > 0); kq = keep[:-1, :-1] | keep[1:, :-1] | keep[1:, 1:] | keep[:-1, 1:]; i = np.arange(nx * ny).reshape(ny, nx); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1)[kq]
    h = (mt * inn)[:-1, :-1][kq]; ed = e[:-1, :-1][kq]; w = h + (n(9, 9)[:-1, :-1][kq] - .5) * .10; mi = np.where(ed < .8, 1, np.where(w > .50, 2, np.where(w > .27, 1, 0))).astype(np.int32)
    sun = Vector((1, .25, .72)).normalized(); os.makedirs(out, exist_ok=True)
    def scene():
        me = bpy.data.meshes.new("land"); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32)); me.polygons.foreach_set("loop_total", np.full(len(F), 4, np.int32))
        for c in ("brick", "bag", "rock"): me.materials.append(SC.m(c))
        me.polygons.foreach_set("material_index", mi); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); me.update(calc_edges=True); o = bpy.data.objects.new("land", me); bpy.context.collection.objects.link(o)
        bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, 0)); bpy.context.object.data.materials.append(SC.m("dark")); return dict(cam=(tuple(C.pos), (0, 0, 0), lens), a={})
    SC.SHOTS[name] = scene; SC.SUN = sun; SC.render(name, out); json.dump(dict(at=at, span=span, el=el, yaw=yaw, lens=lens), open(f"{out}/{name}_map.json", "w"))

if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(); p.add_argument("name"); p.add_argument("out"); p.add_argument("--at", default="127.6,36"); [p.add_argument(f"--{k}", type=float, default=v) for k, v in (("span", 9), ("el", 58), ("yaw", 0), ("lens", 50), ("relief", 1), ("grid", 1100))]
    a = p.parse_args(); render(a.name, os.path.abspath(a.out), [float(x) for x in a.at.split(",")], a.span, a.el, a.yaw, a.lens, a.relief, int(a.grid))
