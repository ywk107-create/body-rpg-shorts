"""야외 3D 부품(산길·사격장·해변·눈밭 공용): 높이 함수로 만드는 땅, 풀·소나무·돌·통나무 계단·밧줄 난간. 사람은 assets_px_people."""
from assets_px_people import *
def fb(x, y, s, o=4): return sum(S.noise2(np.asarray(x) * 2 ** i + 50, np.asarray(y) * 2 ** i + 50, s + i) / 2 ** (i + 1) for i in range(o)) / (1 - .5 ** o)
def ground(h, x, y, c="soil", nx=300, ny=260, name="gnd", px_=1.6, cx=0.0, cy=0.0):
    """h(X, Y)=높이. x·y=(최소, 최대). (cx, cy) 근처가 촘촘. c=재질 이름 또는 fn(X, Y)→재질 번호와 이름 목록"""
    def ax(a, b, c0, n): s = np.linspace(-1, 1, n); s = np.sign(s) * np.abs(s) ** px_; return np.where(s < 0, c0 + s * (c0 - a), c0 + s * (b - c0))
    X, Y = np.meshgrid(ax(*x, cx, nx), ax(*y, cy, ny), indexing="ij"); Z = h(X, Y); vs = np.stack([X, Y, Z], -1).reshape(-1, 3); i = np.arange(nx * ny).reshape(nx, ny); fs = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new(name); me.from_pydata(vs.tolist(), [], fs.tolist()); me.polygons.foreach_set("use_smooth", [True] * len(fs))
    if isinstance(c, str): return add(name, me, c)
    fn, names = c; o = add(name, me, *names); xm, ym = (X[:-1, :-1] + X[1:, 1:]) / 2, (Y[:-1, :-1] + Y[1:, 1:]) / 2; me.polygons.foreach_set("material_index", fn(xm, ym).astype(int).reshape(-1)); me.update(); return o
def tufts(name, pts, h, c="grass", n=8, seed=1, lean=(.25, 0), w=.012, snow=False):
    """풀포기 여러 개를 한 메시로: pts=[(x, y, z)], 잎마다 휘고 끝이 뾰족"""
    rn = random.Random(seed); vs, fs = [], []
    for x, y, z in pts:
        k = rn.uniform(.6, 1.3)
        for _ in range(n):
            a = rn.uniform(0, 6.28); r = rn.uniform(0, .10) * h * 3; hh = h * k * rn.uniform(.5, 1.1); lx = lean[0] * hh * rn.uniform(.2, 1.4) + math.cos(a) * hh * .35; ly = lean[1] * hh + math.sin(a) * hh * .35; bx_, by = x + math.cos(a) * r, y + math.sin(a) * r; ww = w * (1 + h); i = len(vs); u, v = math.cos(a + 1.57) * ww, math.sin(a + 1.57) * ww
            vs += [(bx_ - u, by - v, z - .02), (bx_ + u, by + v, z - .02), (bx_ + lx * .4 + u * .7, by + ly * .4 + v * .7, z + hh * .6), (bx_ + lx * .4 - u * .7, by + ly * .4 - v * .7, z + hh * .6), (bx_ + lx, by + ly, z + hh)]; fs += [(i, i + 1, i + 2, i + 3), (i + 3, i + 2, i + 4)]
    return mesh(name, vs, fs, c) if vs else None
def pine(x, y, z, h, seed, c="grass", snow=False, lay=7):
    """소나무: 껍질 줄기 + 가지 끝이 삐죽삐죽한 층. snow=가지 위 눈"""
    rn = random.Random(seed); rod(f"pt{seed}", (x, y, z - .3), (x + h * .02, y, z + h * .9), h * .024, "boot", h * .006, 7)
    for i in range(lay):
        u = i / lay; z0 = z + h * (.22 + .74 * u); r = h * .21 * (1 - u) ** .8 + h * .03; n = 18
        for (nm, dz, rr, cc) in (("a", 0, 1, c),) + ((("s", h * .018, .80, "snow"),) if snow else ()):
            vs = [(x + h * .02 * u, y, z0 + h * .15 + dz)]; fs = []
            for k in range(n): a = 6.2832 * k / n + i; q = r * rr * (1.0 if k % 2 else .66) * rn.uniform(.8, 1.15); vs.append((x + q * math.cos(a), y + q * math.sin(a), z0 - q * .32 * (1 if k % 2 else .5) + dz))
            fs = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]; mesh(f"p{nm}{seed}_{i}", vs, fs, cc)
def stone(x, y, z, r, seed, c="rock", sc=(1.3, 1, .7)):
    nets(f"st{seed}", lambda p: (np.linalg.norm((p - np.array([x, y, z])) / np.array(sc), axis=-1) - r * (.72 + .55 * vn(p / (r * .8) + seed * 3.7) + .12 * vn(p / (r * .22) + seed))) * min(sc), (x - r * 1.7, y - r * 1.5, z - r * 1.1), (x + r * 1.7, y + r * 1.5, z + r * 1.2), c, max(.012, r / 14))
def log(a, b, r, seed, c="wood"):
    a, b = V(a), V(b); d = (b - a).normalized(); nets(f"lg{seed}", lambda p: cone(p, a, b, r, r) - r * .16 * vn(p @ np.array(d)[:, None] * np.array([[2., 2, 2]]) + (p - np.array(a)) / (r * .35) + seed), [min(a[i], b[i]) - r * 1.3 for i in range(3)], [max(a[i], b[i]) + r * 1.3 for i in range(3)], c, max(.010, r / 5))
def rope(name, pts, r, c="cream", sag=.10):
    for k, (a, b) in enumerate(zip(pts, pts[1:])):
        a, b = V(a), V(b); q = [a.lerp(b, i / 6) - V((0, 0, sag * 4 * (i / 6) * (1 - i / 6))) for i in range(7)]
        for i in range(6): rod(f"{name}{k}_{i}", q[i], q[i + 1], r, c, verts=6)
