"""MD160 공기부양정: 미국 LCAC 모양(제조사 안내서·미 국방부 사진을 보고 단순화) + 부푸는 고무 치마 + 부양 팬 단면 + 해안 모형 10칸 + 수송함 뒤 문. 국기·함번·글자 없음. 1칸 = 1m, 뱃머리 = +X, 왼쪽 = +Y
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_lcac.py a,b px3/MD160 [장 번호,…]"""
from assets_px_people import *
import assets_px_land as LD, px_ac_mat
from assets_px_template import HZ, Grp
S.M.update({k: c for k, (c, _) in px_ac_mat.NM.items()})
LIFT = 2.03; F = 15; I4 = Matrix.Identity(4)
lerp = lambda a, b, u: a + (b - a) * u
def prism(name, P, d, c): n = len(P); d = V(d); v = [V(p) for p in P]; return mesh(name, [tuple(p) for p in v] + [tuple(p + d) for p in v], [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], c)
def side(name, P, y, w, c): return prism(name, [(x, y - w / 2, z) for x, z in P], (0, w, 0), c)
def B(name, x0, x1, y0, y1, z0, z1, c, bev=.03): return bx(name, T3((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (abs(x1 - x0) / 2, abs(y1 - y0) / 2, abs(z1 - z0) / 2), c, bev)
def ring(name, c, r0, r1, x0, x1, mt, n=40):
    """X축 둥근 덮개(속이 빈 통)"""
    v, f = [], []
    for x, r in ((x0, r0), (x0, r1), ((x0 + x1) / 2, r1 * 1.015), (x1, r1 * .985), (x1, r0), ((x0 + x1) / 2, r0 * .97)):
        for k in range(n): a = 6.28319 * k / n; v.append((x, c[0] + r * math.cos(a), c[1] + r * math.sin(a)))
    for j in range(6):
        for k in range(n): q = (j + 1) % 6; f.append((j * n + k, j * n + (k + 1) % n, q * n + (k + 1) % n, q * n + k))
    return mesh(name, v, f, mt, True)
def torus(name, c, r, w, mt, ax="x", n=20):
    v, f = [], []
    for k in range(n):
        a = 6.28319 * k / n
        for j in range(6): b = 6.28319 * j / 6; q = r + w * math.cos(b); p = (w * math.sin(b), q * math.cos(a), q * math.sin(a)); p = p if ax == "x" else (p[1], p[0], p[2]); v.append(tuple(V(c) + V(p)))
    for k in range(n):
        for j in range(6): f.append((k * 6 + j, k * 6 + (j + 1) % 6, ((k + 1) % n) * 6 + (j + 1) % 6, ((k + 1) % n) * 6 + j))
    return mesh(name, v, f, mt, True)

# ---------------- 바깥 테두리와 고무 치마 ----------------
def rim(n=300, x0=-12.45, x1=12.45, hw=7.05, rf=3.4, rr=1.5):
    """위에서 본 선체 테두리: 점과 바깥 방향"""
    P = []
    for cx, cy, r, a0 in ((x1 - rf, hw - rf, rf, 0), (x0 + rr, hw - rr, rr, 90), (x0 + rr, -hw + rr, rr, 180), (x1 - rf, -hw + rf, rf, 270)):
        for k in range(25): a = R(a0 + 90 * k / 24); P.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    P.append(P[0]); P = np.array(P); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; s = np.linspace(0, d[-1], n, endpoint=False); Q = np.stack([np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])], 1); t = np.roll(Q, -1, 0) - np.roll(Q, 1, 0); t /= np.linalg.norm(t, axis=1, keepdims=True); return Q, np.stack([t[:, 1], -t[:, 0]], 1), s
NV = 22
UP = (np.array([0, .45, .92, 1.0, .90, .74, .60, .42]), np.array([0, .16, -.30, -.98, -1.58, -1.98, -2.55, -3.12])); DN = (np.array([0, .16, .40, .52, .42, .50, .46, .34]), np.array([0, .02, -.18, -.42, -.62, -.80, -.98, -1.12]))
def prof(u):
    """치마 단면(바깥쪽 거리, 높이). u=0 납작, 1 빵빵"""
    q = np.linspace(0, 1, 8); v = np.linspace(0, 1, NV); g = lambda a: np.interp(v, q, a) * .4 + (np.interp(v - .05, q, a) + np.interp(v + .05, q, a)) * .3; return v, g(lerp(DN[0], UP[0], u)), g(lerp(DN[1], UP[1], u))
class Skirt:
    def __init__(s, name="sk", half=False):
        s.Q, s.N, s.s = rim(); n = len(s.Q); f = [(j * NV + k, ((j + 1) % n) * NV + k, ((j + 1) % n) * NV + k + 1, j * NV + k + 1) for j in range(n) for k in range(NV - 1)]; s.o = mesh(name, [(0, 0, 0)] * (n * NV), f, "rb", True); s.o["keep_"] = 1; s.o.data.materials.append(m("rb2")); s.o.data.polygons.foreach_set("material_index", [1 if (int(j / 5) % 2 == 0 and k > 13) else 0 for j in range(n) for k in range(NV - 1)])
    def set(s, M, u, t=0.0):
        """u=부푼 정도, t=바람에 떠는 결"""
        v, pn, pz = prof(max(0, u)); u1 = min(1, max(0, u)); fx = s.N[:, 0]; b = .62 + 1.15 * np.clip(fx, 0, 1) ** 1.3 + .45 * np.clip(-fx, 0, 1); b = lerp(np.full_like(b, 1.0), b, u1); ze = 1.12 + LIFT * u; sc = s.s[:, None]
        w = np.sin(sc * 2.1 + v * 9) * .5 + np.sin(sc * 4.7 - v * 13 + 1) * .35 + np.sin(sc * .9 + 2) * .4; cr = (1 - u1) * .20 * w * np.sin(np.pi * v) + u1 * (.10 * np.abs(np.sin(sc * 1.26)) * np.clip((v - .55) * 4, 0, 1) - .03 * np.abs(np.sin(sc * .63)) ** 8) + .05 * u1 * np.sin(sc * 1.1 + t * 21) * np.clip((v - .5) * 2, 0, 1)
        n = pn * b[:, None] + cr; z = np.maximum(.03, ze + pz + (1 - u1) * .07 * w * np.sin(np.pi * v)); P = np.stack([s.Q[:, :1] + s.N[:, :1] * n, s.Q[:, 1:] + s.N[:, 1:] * n, z], -1); s.o.data.vertices.foreach_set("co", P.reshape(-1).astype(np.float32)); s.o.data.update(); s.o.matrix_world = M
# ---------------- 배 ----------------
def modul(s, y0=4.25, y1=6.85):
    """양옆 길쭉한 건물 한 줄. s=+1 왼쪽, -1 오른쪽(조종실)"""
    a, b = s * y0, s * y1; o = s * (y1 + .04); n = f"{s}"
    B("m3" + n, -9.0, -.6, a, b, 1.15, 3.95, "hl"); B("m3t" + n, -8.8, -.8, a + s * .15, b - s * .15, 3.95, 4.12, "hd")
    [B(f"rv{n}{k}", -8.7 + k * 1.02, -8.56 + k * 1.02, o, o + s * .10, 1.4, 3.7, "hd", 0) for k in range(8)]; B("dr" + n, -4.0, -2.9, o, o + s * .06, 1.35, 3.2, "blk", 0); [B(f"gr{n}{k}", -7.9, -5.6, a - s * .05, a - s * .1, 1.8 + k * .5, 2.05 + k * .5, "blk", 0) for k in range(4)]
    for k, x in enumerate((-7.2, -5.2)): B(f"ex{n}{k}", x, x + 1.4, a + s * .5, b - s * .5, 4.12, 4.85, "exh"); [B(f"el{n}{k}{q}", x + .15 + q * .42, x + .33 + q * .42, a + s * .6, b - s * .6, 4.85, 4.90, "blk", 0) for q in range(3)]
    B("m2" + n, -.2, 5.0, a, b, 1.15, 3.1, "hl"); [B(f"op{n}{k}", x, x + 1.0, o, o + s * .05, 1.45, 2.8, "blk", 0) for k, x in enumerate((.2, 3.5))]; [B(f"om{n}{k}", 1.5 + k * .62, 1.92 + k * .62, o, o + s * .08, 1.4, 2.85, "hd", 0) for k in range(3)]
    side("sl" + n, [(-.2, 3.1), (5.0, 3.1), (4.2, 4.15), (.4, 4.15)], s * 5.55, 2.2, "hl"); [side(f"sr{n}{k}", [(.1 + k * .78, 3.12), (.32 + k * .78, 3.12), (.55 + k * .66, 4.2), (.35 + k * .66, 4.2)], s * 5.55, 2.34, "hd") for k in range(6)]
    c = (2.9, s * 5.5); rod("du" + n, (*c, 4.0), (*c, 5.0), .82, "hl", None, 20); nets("de" + n, lambda p: smin(np.linalg.norm(p - np.array([*c, 4.95]), axis=-1) - .80, cone(p, (*c, 4.95), (c[0] - 1.0, c[1] + s * .35, 5.12), .74, .76), .1), (c[0] - 2.1, c[1] - 1.3, 4.0), (c[0] + 1.1, c[1] + 1.3, 6.0), "hl", .11); d = V((-1.0, s * .35, .17)).normalized(); q = V((*c, 4.95)) + d * 1.55; rod("dm" + n, q, q + d * .28, .84, "hd", None, 20); rod("dk" + n, q + d * .27, q + d * .31, .68, "blk", None, 20)
    if s < 0:
        side("cb", [(5.5, 1.15), (9.7, 1.15), (9.6, 2.95), (8.75, 4.62), (5.5, 4.62)], s * 5.55, 2.6, "hl"); side("cr", [(5.3, 4.62), (8.95, 4.62), (8.85, 4.80), (5.3, 4.80)], s * 5.55, 2.8, "hd")
        for k in range(3): y = s * 5.55 + (k - 1) * .82; prism(f"wf{k}", [(9.60, y - .34, 3.10), (9.60, y + .34, 3.10), (8.88, y + .34, 4.48), (8.88, y - .34, 4.48)], (.05, 0, .03), "gls")
        [B(f"ws{k}", 5.9 + k * .92, 6.62 + k * .92, o - s * .14, o - s * .05, 3.3, 4.35, "gls", 0) for k in range(3)]; B("wd", 6.0, 6.9, o - s * .14, o - s * .06, 1.35, 2.95, "hd", 0); [B(f"cv{k}", 7.3 + k * .75, 7.45 + k * .75, o - s * .14, o - s * .04, 1.3, 2.95, "hd", 0) for k in range(3)]
        torus("lb0", (9.74, s * 5.0, 2.3), .42, .13, "org"); rod("rdp", (6.6, s * 5.5, 4.8), (6.6, s * 5.5, 5.35), .09, "hd"); B("rdb", 6.45, 6.75, s * 5.5 - .95, s * 5.5 + .95, 5.35, 5.55, "snow", .02); rod("an0", (5.7, s * 6.2, 4.8), (5.5, s * 6.3, 5.8), .05, "blk"); [rod(f"rl{k}", (5.6 + k * .8, s * 6.75, 4.8), (5.6 + k * .8, s * 6.75, 5.2), .04, "hd", None, 6) for k in range(5)]; rod("rlt", (5.6, s * 6.75, 5.2), (8.8, s * 6.75, 5.2), .045, "hd", None, 6)
    else:
        B("pb", 6.3, 9.4, a, b, 1.15, 3.0, "hl"); [B(f"pv{k}", 6.6 + k * .7, 6.75 + k * .7, o, o + s * .06, 1.3, 2.8, "hd", 0) for k in range(4)]; torus("lb1", (9.46, s * 5.2, 2.2), .42, .13, "org"); rod("rf", (6.6, s * 5.9, 3.32), (8.2, s * 5.9, 3.32), .34, "snow", None, 14)
        for k in range(3): g = 2.094 * k; rod(f"tp{k}", (8.4 + .7 * math.cos(g), s * 5.2 + .7 * math.sin(g), 3.0), (8.4, s * 5.2, 5.2), .055, "hd", None, 6)
        rod("mt", (8.4, s * 5.2, 5.0), (8.4, s * 5.2, 5.72), .07, "hd", None, 6); rod("mh", (8.4, s * 5.2, 5.68), (8.4, s * 5.2, 5.8), .16, "rdd", None, 8); rod("mb", (8.4, s * 4.6, 5.2), (8.4, s * 5.8, 5.2), .05, "hd", None, 6)
    # 뒤 프로펠러 덮개
    y = s * 5.0; ring("sh" + n, (y, 3.72), 1.90, 2.10, -11.6, -10.3, "hl"); ring("st" + n, (y, 3.72), 2.09, 2.15, -11.15, -10.85, "rdd"); B("sb" + n, -11.7, -10.2, y - 1.1, y + 1.1, 1.15, 1.9, "hd"); rod("sf" + n, (-8.9, y, 3.72), (-10.4, y, 3.72), .20, "hd", None, 12); rod("sg" + n, (-9.0, y, 3.72), (-8.6, y, 3.72), .46, "hd", None, 14)
    for k in range(6): g = 1.0472 * k + .5; rod(f"sp{n}{k}", (-10.35, y + .2 * math.cos(g), 3.72 + .2 * math.sin(g)), (-10.35, y + 1.95 * math.cos(g), 3.72 + 1.95 * math.sin(g)), .05, "hd", None, 6)
    [B(f"ru{n}{k}", -12.45, -11.75, y + e - .05, y + e + .05, 2.0, 5.4, "hd", 0) for k, e in enumerate((-.85, .85))]
def prop(s):
    """날개 4장짜리 프로펠러(축 = 원점의 X)"""
    rod(f"hb{s}", (-.45, 0, 0), (.25, 0, 0), .32, "yel", .20, 14)
    for k in range(4):
        g = math.pi / 2 * k; e, n_ = V((0, math.cos(g), math.sin(g))), V((0, -math.sin(g), math.cos(g))); v = []
        for r, w, tw in ((.25, .20, 62), (.7, .34, 48), (1.2, .36, 34), (1.6, .32, 26), (1.79, .20, 22)):
            for q in (-1, 1): v.append(tuple(e * r + n_ * (q * w * math.cos(R(tw))) + V((q * w * math.sin(R(tw)), 0, 0))))
        o = mesh(f"bl{s}{k}", v, [(j * 2, j * 2 + 1, j * 2 + 3, j * 2 + 2) for j in range(4)], "blk"); d = o.modifiers.new("s", "SOLIDIFY"); d.thickness = .07; d.offset = 0; e2 = [tuple(V(q) * 1.0 + V((-.05, 0, 0))) for q in v[6:]]; mesh(f"bt{s}{k}", e2, [(0, 1, 3, 2)], "yel")
def cargo():
    """구호물자 상자와 덮개 트럭"""
    rn = random.Random(3)
    for k, (x, y, c) in enumerate(((7.6, -1.9, "khaki"), (7.6, 1.2, "cream"), (5.0, -1.6, "teal"), (5.2, 1.6, "khaki"), (-7.2, -1.8, "cream"), (-7.0, 1.6, "teal"))): B(f"cg{k}", x - 1.05, x + 1.05, y - 1.15, y + 1.15, 1.35, 1.35 + (h := 1.25 + .5 * rn.random()), c, .06); [B(f"cs{k}{q}", x - 1.09, x + 1.09, y - .62 + q * 1.1, y - .48 + q * 1.1, 1.34, 1.39 + h, "wood", 0) for q in range(2)]; B(f"cp{k}", x - 1.15, x + 1.15, y - 1.2, y + 1.2, 1.18, 1.35, "wood", 0)
    for j, y in enumerate((-1.9, 1.9)):
        B(f"tk{j}", -4.6, 2.4, y - 1.1, y + 1.1, 1.75, 2.1, "uni2"); B(f"tc{j}", .9, 2.5, y - 1.1, y + 1.1, 2.0, 3.35, "uni"); B(f"tw{j}", 2.45, 2.56, y - .9, y + .9, 2.65, 3.2, "gls", 0); nets(f"tt{j}", lambda p: rbox(p, T3(-2.0, y, 2.9), (2.6, 1.12, .95), .4) + .07 * np.abs(np.sin(p[..., 0] * 3.4)), (-4.9, y - 1.5, 1.8), (.9, y + 1.5, 4.1), "khaki", .11)
        [rod(f"wh{j}{k}{q}", (x, y + q * .85, 1.62), (x, y + q * 1.12, 1.62), .46, "blk", None, 14) for k, x in enumerate((1.5, -2.4, -3.6)) for q in (-1, 1)]
class Craft:
    def __init__(s, load=True, skirt=True):
        with Grp() as s.h:
            Q, _, _ = rim(120); n = len(Q); v = [(x, y, z) for z in (.36, 1.15) for x, y in Q * (1, 1)]; mesh("hu", v, [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], "hd"); Q2 = Q * .995; mesh("dk", [(x, y, 1.18) for x, y in Q2], [tuple(range(n))], "dkk")
            Q3, N3, _ = rim(160); k = len(Q3); v = [(p[0] + q[0] * o, p[1] + q[1] * o, z) for o, z in ((0, .92), (.20, .98), (.20, 1.22), (0, 1.28), (-.12, 1.22)) for p, q in zip(Q3, N3)]; mesh("fd", v, [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(4) for i in range(k)], "hl")
            [B(f"dl{e}", -10.5, 11.2, e * 3.5 - .08, e * 3.5 + .08, 1.18, 1.20, "yel", 0) for e in (-1, 1)]; B("dm", -10.5, 11.2, -.06, .06, 1.18, 1.20, "yel", 0); [B(f"dj{k}", -10 + k * 2.4, -9.92 + k * 2.4, -4.2, 4.2, 1.18, 1.195, "hd", 0) for k in range(9)]
            for nm, x, d, w in (("bw", 11.35, .45, 4.0), ("sn", -11.9, -.25, 3.0)): prism(nm, [(x, -w, 1.2), (x, w, 1.2), (x + d, w, 2.55), (x + d, -w, 2.55)], (.14, 0, 0), "hl"); [prism(f"{nm}r{k}", [(x + .14, y0 := -w + .25 + k * (2 * w - .5) / 11 - .07, 1.25), (x + .14, y0 + .14, 1.25), (x + .14 + d, y0 + .14, 2.5), (x + .14 + d, y0, 2.5)], (.09, 0, 0), "hd") for k in range(12)]
            for e in (-1, 1):
                pts = [(11.4, e * 4.3), (11.3, e * 5.2), (10.7, e * 6.1), (9.9, e * 6.7)]; [rod(f"rp{e}{k}", (*p, 1.2), (*p, 2.25), .05, "hl", None, 6) for k, p in enumerate(pts)]; [rod(f"rq{e}{k}{z}", (*p, z), (*q, z), .05, "hl", None, 6) for z in (1.75, 2.25) for k, (p, q) in enumerate(zip(pts, pts[1:]))]; modul(e)
            if load: cargo()
        s.p = []
        for e in (-1, 1):
            with Grp() as g: prop(e)
            s.p.append((e, g))
        s.sk = Skirt() if skirt else None
    def set(s, M=I4, u=1.0, rot=0.0, t=0.0):
        """M=자리(땅 위), u=부푼 정도, rot=프로펠러 바퀴 수, t=치마 떨림"""
        H = M @ T3(0, 0, LIFT * u); s.h.set(H); [g.set(H @ T3(-10.85, e * 5.0, 3.72) @ E(-e * rot * 360, 0, 0)) for e, g in s.p]; s.sk and s.sk.set(M, u, t); return H
def marks(M, u=1.0):
    """물안개가 나올 자리: 오른쪽 r0~r7 · 왼쪽 l0~l7(뒤→앞), 앞 f0~f6, 뒤 b0~b4"""
    a = {}; W_ = lambda x, y, z=.1: M @ V((x, y, z))
    for k in range(8): x = -11.5 + k * 3.05; a[f"r{k}"] = W_(x, -7.5); a[f"l{k}"] = W_(x, 7.5)
    for k in range(7): g = R(-78 + 26 * k); a[f"f{k}"] = W_(10.2 + 3.4 * math.cos(g), 7.3 * math.sin(g))
    for k in range(5): a[f"b{k}"] = W_(-13.4, -6 + 3 * k)
    a.update(c=W_(0, 0, 3), top=W_(0, 0, 8), sk=W_(6.5, -7.7, 1.9), skf=W_(13.6, -1.5, 1.9), pr=W_(-10.8, -5, 5.7), pl=W_(-10.8, 5, 5.7), cab=W_(8, -6.8, 5.8)); return a
def trail(P, i, n=9, dt=2):
    """지나온 자리(뒤·양옆): t0~ = 최근부터"""
    a = {}
    for k in range(n): M = P(i - k * dt); a[f"tr{k}"] = M @ V((-12.5, -6.5, .2)); a[f"tl{k}"] = M @ V((-12.5, 6.5, .2)); a[f"tm{k}"] = M @ V((-13, 0, .2))
    return a
def sea(z=0.0, s=9000): bx("water", T3(0, 0, z - 5), (s, s, 5), "water", 0)
def cam_(c, t, l): return (tuple(c), tuple(t), l)
# ---------------- 땅 ----------------
def beach(X, Y): n = LD.fb(X * .03, Y * .03, 5); s = X + 5 * np.sin(Y * .045 + 1) + 5 * (n - .5); return np.clip(s * .055, -2.6, 1.5) + np.clip(s - 34, 0, 60) * .10 * (LD.fb(X * .05, Y * .05, 8) * 1.4) + (LD.fb(X * .25, Y * .25, 9) - .5) * .28 * np.clip(s / 10, 0, 1)
def beachmat(X, Y): n = LD.fb(X * .03, Y * .03, 5); s = X + 5 * np.sin(Y * .045 + 1) + 5 * (n - .5); return np.where(s < 6 + 2 * np.sin(Y * .3), 1, 0)
def hb(x, y): return float(beach(np.array([[float(x)]]), np.array([[float(y)]]))[0, 0])
def dress(rn, X0, X1, Y0, Y1, n=26, keep=10):
    """해변 소품: 풀·돌·떠밀려온 나무"""
    P = [(rn.uniform(X0, X1), rn.uniform(Y0, Y1)) for _ in range(n * 3)]; P = [(x, y) for x, y in P if abs(y) > keep][:n]; LD.tufts("tf", [(x + rn.uniform(-1.4, 1.4), y + rn.uniform(-1.4, 1.4), hb(x, y)) for x, y in P for _ in range(5)], 1.1, "grn", 7, 3, w=.05)
    for k in range(9): x, y = rn.uniform(X0 - 24, X1), rn.choice((-1, 1)) * rn.uniform(keep, 34); S.rock(x, y, rn.uniform(.4, 1.1), 60 + k, hb(x, y), "rkk")
def s_a(n=54):
    """바다에서 모래밭으로 미끄러져 올라온다. 카메라가 따라간다"""
    LD.ground(beach, (-60, 420), (-300, 300), (beachmat, ["sd", "sw"]), 340, 300, px_=2.1, cx=16, cy=-6); sea(); rn = random.Random(5); dress(rn, 30, 90, -46, 60); [LD.pine(x, y, hb(x, y), h, 30 + k) for k, (x, y, h) in enumerate(((96, 30, 13), (108, 44, 15), (92, 56, 12), (120, 20, 14), (112, 66, 16), (128, 52, 15), (100, 74, 13), (134, 34, 16)))]
    cr = Craft()
    def P(i): u = i / F; x = -20 + 16.5 * u - 1.6 * u * abs(u); h = lambda q: max(.0, hb(q, 0)); return T3(x, 0, h(x) * .5 + h(x + 9) * .5 + .05 * math.sin(u * 7)) @ E(1.2 * math.sin(u * 5), -math.degrees(math.atan2(h(x + 11) - h(x - 11), 22)) - 1.0 * math.sin(u * 4), 2.0 * math.sin(u * 1.3))
    def an(i): u = i / F; M = P(i); x = M.translation.x; cr.set(M, 1 + .02 * math.sin(u * 11), i * .13, u); C = cam_((x + 86 - 4 * u, -66 + 2.5 * u, 16.0 - 1.0 * u), (x + 1.2, .8, 7.6), 66); return dict(cam=C, a={**marks(M), **trail(P, i), "hz": HZ(C), "sh": V((-2, 0, 0))})
    return dict(cam=an(0)["cam"], n=n, anim=an, amb=.24)
def s_b(n=68):
    """바다 위: 낮은 앞모습에서 옆모습으로 돌아가며 치마를 보여 준다"""
    sea(); cr = Craft()
    def P(i): return T3(0, 0, .08 * math.sin(i * .5)) @ E(1.0 * math.sin(i * .21), -.8 + .8 * math.sin(i * .17), 0)
    def an(i): v = ease(i / (n - 1)); g = R(-20 - 48 * v); d = 92 + 14 * v; cr.set(P(i), 1.0, i * .13, i / F); C = cam_((d * math.cos(g), d * math.sin(g), 8.0 + 3.5 * v), (0, 0, 7.6), 64); return dict(cam=C, a={**marks(P(i)), "hz": HZ(C)})
    return dict(cam=an(0)["cam"], n=n, anim=an, amb=.24)
def dune(X, Y): q = X - 22 + 2.5 * np.sin(Y * .10); r = 1.5 * np.exp(-(q / np.where(q > 0, 3.4, 8.0)) ** 2); return r + (LD.fb(X * .22, Y * .22, 9) - .5) * .30 + np.clip(np.abs(Y) - 26, 0, 60) * .05 * LD.fb(X * .04, Y * .04, 4) + np.clip(-X - 60, 0, 80) * .03
def s_c(n=60):
    """모래 언덕을 타고 넘는다(낮은 앞모습): 바퀴가 없다"""
    LD.ground(dune, (-420, 120), (-260, 260), "sd", 340, 300, px_=2.1, cx=24, cy=0); hd = lambda x: float(dune(np.array([[x]]), np.array([[0.]]))[0, 0]); rn = random.Random(8); LD.tufts("tf", [(x + rn.uniform(-.8, .8), y + rn.uniform(-.8, .8), float(dune(np.array([[x]]), np.array([[y]]))[0, 0])) for x, y in [(rn.uniform(-40, 44), rn.choice((-1, 1)) * rn.uniform(11, 30)) for _ in range(34)] for _ in range(5)], 1.0, "grn", 7, 4, w=.05)
    [S.rock(rn.uniform(-10, 40), rn.choice((-1, 1)) * rn.uniform(10, 18), rn.uniform(.3, .8), 80 + k, .1, "rkk") for k in range(9)]; [LD.pine(-110 - 12 * (k % 3), -60 + k * 13, 1.5, 12 + k % 4, 50 + k) for k in range(10)]; cr = Craft()
    def P(i): x = -12 + 30 * i / (n - 1); a, b = hd(x + 8), hd(x - 8); return T3(x, 0, max(hd(x), (a + b) / 2) * .9) @ E(1.4 * math.sin(i * .3), -math.degrees(math.atan2(hd(x + 12) * 1.3 - b, 20)), 0)
    def an(i): cr.set(P(i), 1 + .02 * math.sin(i), i * .13, i / F); C = cam_((84, -24, 4.6), (4, .9 + 1.7 * i / n, 8.4), 62); return dict(cam=C, a={**marks(P(i)), **trail(P, i), "hz": HZ(C), "du": V((25, -6, 1.2))})
    return dict(cam=an(0)["cam"], n=n, anim=an, amb=.24)
def s_d(n=68):
    """뒤에서: 큰 프로펠러 두 개가 돌아 배를 민다"""
    sea(); cr = Craft()
    rot = [0.0]
    for i in range(1, n): rot.append(rot[-1] + .125 * ease(i / 24) + .004)
    def an(i): v = i / F; x = 7.0 * ease((v - 1.3) / 3.2); M = T3(x, 0, .08 * math.sin(i * .5)) @ E(.8 * math.sin(i * .2), 0, 0); cr.set(M, 1, rot[i], v); C = cam_((-70, -21 + 4 * i / n, 11.5), (-6, -.9, 7.6), 62); return dict(cam=C, a={**marks(M), "hz": HZ(C), "p0": M @ V((-11.6, -5, 5.75)), "p1": M @ V((-11.6, 5, 5.75)), "e0": M @ V((-11.6, -5, 7.8)), "e1": M @ V((-11.6, 5, 7.8))})
    return dict(cam=an(0)["cam"], n=n, anim=an, amb=.26)
# ---------------- 부양 팬 단면(개략) ----------------
def fan(name, r=.82, nb=12):
    """바람을 바깥으로 뿌리는 둥근 팬(축 = 원점의 X)"""
    ring(name + "a", (0, 0), r * .90, r, -.55, -.40, "brs", 36); ring(name + "b", (0, 0), r * .52, r * .60, .28, .36, "brs", 30); rod(name + "h", (-.5, 0, 0), (.42, 0, 0), .20, "hd", None, 16); rod(name + "c", (.42, 0, 0), (.50, 0, 0), .11, "org", None, 10); rod(name + "d", (-.56, 0, 0), (-.50, 0, 0), r * .98, "hd", None, 36)
    for k in range(nb):
        v = []
        for q in range(6): g = 6.28319 * k / nb + .62 * (q / 5) ** 1.2; rr = lerp(.24, r * .97, q / 5); v += [(-.50, rr * math.cos(g), rr * math.sin(g)), (.30, rr * math.cos(g), rr * math.sin(g))]
        o = mesh(f"{name}v{k}", v, [(j * 2, j * 2 + 1, j * 2 + 3, j * 2 + 2) for j in range(5)], "yel" if k % 3 == 0 else "brs", True); d = o.modifiers.new("s", "SOLIDIFY"); d.thickness = .05; d.offset = 0
FY, FZ = 5.55, 2.72
def section(s):
    """x=0에서 자른 선체 한쪽(s=±1). 자른 면 = ct"""
    Y = lambda y0, y1: (s * y0, s * y1); D = -4.0; n = f"q{s}"
    B(n + "bk", D, D + .1, *Y(4.0, 7.0), 1.1, 4.5, "cav", 0); [B(f"{n}bp{k}", D + .1, D + .25, *Y(4.4 + k * .62, 4.5 + k * .62), 1.2, 4.3, "hd", 0) for k in range(4)]
    for nm, y0, y1, z0, z1 in (("wi", 4.22, 4.38, 1.12, 4.42), ("wo", 6.72, 6.88, 1.12, 4.42), ("t0", 4.22, 4.85, 4.26, 4.42), ("t1", 6.25, 6.88, 4.26, 4.42)): B(n + nm, D, 0, *Y(y0, y1), z0, z1, "hl", 0); B(n + nm + "c", 0, .06, *Y(y0, y1), z0, z1, "ct", 0)
    [B(f"{n}lv{k}", D, .02, *Y(4.93 + k * .28, 5.0 + k * .28), 4.28, 4.44, "hd", 0) for k in range(5)]
    # 팬 집: 둥근 껍데기가 아래 통로로 이어진다
    P = [(1.02 * math.cos(g), 1.02 * math.sin(g)) for g in np.linspace(R(-28), R(205), 26)]; I_ = P + [(-1.0, -1.1), (-.72, -1.5)]; J = [(.82, -1.1), (.72, -1.5)]
    def shell(pp, nm, th=.12):
        for k, (p, q) in enumerate(zip(pp, pp[1:])):
            t = V((0, q[0] - p[0], q[1] - p[1])); e = V((0, t.z, -t.y)).normalized() * th; a, b = V((0, s * (FY + p[0]), FZ + p[1])), V((0, s * (FY + q[0]), FZ + q[1])); e = V((0, e.y * s, e.z)); c0 = V((0, s * FY, FZ)); e = e if (a + e - c0).length > (a - c0).length else -e; prism(f"{nm}{k}", [a, b, b + e, a + e], (-1.5, 0, 0), "hl"); prism(f"{nm}f{k}", [a + V((.03, 0, 0)), b + V((.03, 0, 0)), b + e + V((.03, 0, 0)), a + e + V((.03, 0, 0))], (.05, 0, 0), "ct")
    shell(I_, n + "s"); shell([P[0]] + J, n + "j"); B(n + "sbk", -1.55, -1.45, *Y(4.4, 6.7), 1.2, 4.0, "hd", 0)
    # 선체 바닥(속 빈 칸)과 아래로 뚫린 통로
    for nm, y0, y1 in (("r0", 0, FY - .74), ("r1", FY + .74, 7.05)): B(n + nm + "b", D - 6, 0, *Y(y0, y1), .36, .50, "hl", 0); B(n + nm + "t", D - 6, 0, *Y(y0, y1), 1.02, 1.16, "hl", 0); B(n + nm + "bc", 0, .06, *Y(y0, y1), .36, .50, "ct", 0); B(n + nm + "tc", 0, .06, *Y(y0, y1), 1.02, 1.16, "ct", 0); B(n + nm + "k", -.5, -.42, *Y(y0, y1), .5, 1.02, "blk", 0)
    for k, y in enumerate((.02, 1.2, 2.4, 3.6, FY - .80, FY + .74, 6.98)): B(f"{n}v{k}", -.42, .06, *Y(y, y + .10), .36, 1.16, "ct", 0)
    for e in (-1, 1): B(f"{n}dw{e}", -1.5, 0, *Y(FY + e * .74 - .04, FY + e * .74 + .04), .36, 1.25, "hl", 0)
    rod(n + "sf", (-3.9, s * FY, FZ), (-.6, s * FY, FZ), .16, "steel", None, 12); [rod(f"{n}bt{k}", (.06, s * (FY + 1.09 * math.cos(g)), FZ + 1.09 * math.sin(g)), (.11, s * (FY + 1.09 * math.cos(g)), FZ + 1.09 * math.sin(g)), .035, "blk", None, 6) for k, g in enumerate(np.linspace(R(-10), R(190), 9))]
def skcut(name, s, u, t=0.0, L_=11.0, M=I4):
    """자른 치마 한쪽: 단면 띠 + 뒤로 이어진 고무"""
    v, pn, pz = prof(u); b = lerp(1.0, .85, min(1, u)); ze = 1.12 + LIFT * u; w = (1 - min(1, u)) * .12 * np.sin(v * 17) * np.sin(np.pi * v) + min(1, u) * .04 * np.sin(v * 12 - t * 16) * v; y = 7.02 + pn * b + w; z = np.maximum(.05, ze + pz); k = len(v); th = .14
    p = [(y[j], z[j]) for j in range(k)]; o = []
    for x, mt, nm in ((0, "rb", "r"),):
        vs = [(-L_ * q / 10 + 0, s * (a + .10 * u * abs(math.sin(q * 1.9)) * (1 if j > 13 else .2)), c) for q in range(11) for j, (a, c) in enumerate(p)]; o.append(mesh(name + nm, vs, [(q * k + j, (q + 1) * k + j, (q + 1) * k + j + 1, q * k + j + 1) for q in range(10) for j in range(k - 1)], mt, True))
    e = []
    for j in range(k): a = p[max(0, j - 1)]; c = p[min(k - 1, j + 1)]; d = np.array([c[1] - a[1], -(c[0] - a[0])]); d = d / max(1e-6, np.linalg.norm(d)) * th; e.append((p[j][0] + d[0], p[j][1] + d[1]))
    vs = [(.05, s * a, c) for a, c in p] + [(.05, s * a, c) for a, c in e]; o.append(mesh(name + "c", vs, [(j, j + 1, k + j + 1, k + j) for j in range(k - 1)], "ct")); return o
def s_e(n=68):
    """옆 건물 벽이 열리고 팬이 천천히 돌기 시작한다 → 바람을 따라 아래 어둠으로"""
    s = 1
    with Grp() as body: section(s); B("dkf", -9, 0, 1.0, 4.2, 1.16, 1.2, "dkk", 0); bx("cavb", T3(-6, 5.5, -4.4), (.1, 9, 5.55), "blk", 0)
    with Grp() as fg: fan("fn")
    with Grp() as lid:
        B("ld", .12, .22, 4.15, 6.95, 1.10, 4.5, "hl", 0); [B(f"lr{k}", .22, .32, 4.35 + k * .48, 4.47 + k * .48, 1.25, 4.35, "hd", 0) for k in range(6)]; [B(f"lq{k}", .22, .30, 4.2, 6.9, 1.2 + k * 3.05, 1.32 + k * 3.05, "hd", 0) for k in range(2)]; [rod(f"lb{k}{q}", (.22, 4.24 + q * 2.6, 1.5 + k * .55), (.36, 4.24 + q * 2.6, 1.5 + k * .55), .05, "blk", None, 6) for k in range(5) for q in (0, 1)]
    rn = random.Random(2); rot = [0.0]
    for i in range(1, n): rot.append(rot[-1] + lerp(.012, .075, ease((i - 12) / 34)))
    sk0 = []
    def an(i):
        v = i / F; body.set(I4); fg.set(T3(-.35, FY, FZ) @ E(-rot[i] * 360, 0, 0)); o = ease((v - .25) / .75); lid.set(T3(.5 * o, 4.6 * o, .25 * o) @ E(0, 0, -16 * o)); clear(sk0); sk0[:] = skcut("sc", 1, .02, v, 5); d = ease((v - 2.0) / 1.9); C = cam_((15.5, FY + .5, 3.6 - 1.3 * d), (0, FY - .02, 3.30 - 1.05 * d), lerp(64, 60, d))
        return dict(cam=C, a=dict(hz=V((0, 0, -40)), fn=V((0, FY, FZ)), fr=V((0, FY + .82, FZ)), inl=V((0, FY, 4.7)), i0=V((0, 4.85, 4.7)), i1=V((0, 6.25, 4.7)), ot=V((0, FY, 1.35)), o0=V((0, FY - .6, 1.2)), o1=V((0, FY + .6, 1.2)), dn=V((0, FY, .2)), dk=V((0, FY, -1.4))))
    return dict(cam=an(0)["cam"], n=n, anim=an, amb=.34, sun=V((1, .55, .75)))
def s_f(n=68):
    """땅 위: 납작한 치마가 빵처럼 부풀고 배가 솟는다. 옆에 자"""
    LD.ground(lambda X, Y: np.where(np.hypot(X * .8, Y) > 24, (LD.fb(X * .08, Y * .08, 9) - .3) * .10 * np.clip(np.hypot(X * .8, Y) - 24, 0, 40), 0), (-320, 60), (-240, 240), "sd", 300, 280, px_=2.0); rn = random.Random(6); LD.tufts("tf", [(x + rn.uniform(-1, 1), y + rn.uniform(-1, 1), .1) for x, y in [(rn.uniform(-70, 40), rn.choice((-1, 1)) * rn.uniform(16, 46)) for _ in range(44)] for _ in range(5)], 1.0, "grn", 7, 4, w=.05); [LD.pine(-70 - 9 * (k % 3), -48 + k * 11, 1.0, 11 + k % 4, 50 + k) for k in range(10)]; [S.rock(rn.uniform(-10, 22), rn.choice((-1, 1)) * rn.uniform(12, 18), rn.uniform(.25, .6), 80 + k, .05, "rkk") for k in range(8)]
    cr = Craft(); X0, Y0 = 8.4, 9.7
    for k in range(9): B(f"ru{k}", X0 - .22, X0 + .22, Y0 - .22, Y0 + .22, k, k + 1, "rdd" if k % 2 else "snow", 0); [B(f"rt{k}{q}", X0 + .20, X0 + .26, Y0 - .22, Y0 - (.02 if q else .22) + .2, k + q * .5 - .04, k + q * .5 + .04, "blk", 0) for q in (0, 1)]
    bx("rb_", T3(X0, Y0, .1), (.8, .8, .1), "hd", .03)
    with Grp() as mk: prism("mk", [(0, 0, 0), (0, -.9, .42), (0, -.9, -.42)], (.3, 0, 0), "org"); B("mk2", -.32, .34, -.34, .34, -.09, .09, "org", 0)
    def U(v): q = max(0, min(1, (v - .75) / 1.75)); w = q * q * (3 - 2 * q); return w + .045 * math.sin(max(0, v - 2.1) * 9) * math.exp(-max(0, v - 2.1) * 2.6) * (v > 2.1) + .006 * math.sin(v * 13) * (v > .5)
    def an(i): v = i / F; u = U(v); M = T3(0, 0, 0) @ E(.5 * math.sin(v * 9) * (0 < u < .98), 0, 0); cr.set(M, u, .02 * i + .11 * max(0, i - 30), v); mk.set(T3(X0, Y0 - .25, 5.8 + LIFT * u)); C = cam_((86, -26 + 3 * i / n, 9.0), (0, 3.1, 8.2), 62); return dict(cam=C, a={**marks(M), "hz": HZ(C), "mt": V((8.4, 5.2, 5.8 + LIFT * u)), "rl": V((X0, Y0 - .3, 5.8 + LIFT * u)), "r58": V((X0, Y0, 5.8)), "r79": V((X0, Y0, 7.83)), "g0": V((X0, Y0, 0)), "u": V((0, 0, 0))})
    return dict(cam=an(0)["cam"], n=n, anim=an, amb=.26)
def s_g(n=60):
    """통째로 자른 앞모습: 공기가 아래에 갇혀 배를 물에서 띄운다"""
    with Grp() as body: [section(s) for s in (-1, 1)]; [B(f"dkg{k}", -9, 0, -4.2, 4.2, 1.16, 1.2, "dkk", 0) for k in (0,)]; [B(f"cgx{k}", -6.5, -4.2, y - 1.1, y + 1.1, 1.2, 1.2 + h, c, .05) for k, (y, h, c) in enumerate(((-2.4, 1.9, "khaki"), (.2, 1.5, "cream"), (2.6, 2.0, "teal")))]; [B(f"cgw{k}{q}", -4.21, -4.15, y - .7 + q * 1.3, y - .55 + q * 1.3, 1.2, 1.22 + h, "wood", 0) for k, (y, h) in enumerate(((-2.4, 1.9), (.2, 1.5), (2.6, 2.0))) for q in (0, 1)]; [ring(f"sg{s}", (s * 5.0, 3.72), 1.9, 2.1, -11.6, -10.3, "hl") for s in (-1, 1)]
    fs = []
    for s in (-1, 1):
        with Grp() as g: fan(f"f{s}")
        fs.append((s, g))
    # 물: 자른 앞면 + 수면
    bx("wt", T3(-150, 0, -6), (150, 400, 6), "water", 0); bx("wfc", T3(.02, 0, -20.02), (.04, 400, 20), "wf", 0); sk0 = []
    def U(v): q = max(0, min(1, (v - .55) / 1.7)); return q * q * (3 - 2 * q) + .02 * math.sin(v * 5) * (v > 2.2)
    def an(i):
        v = i / F; u = U(v); up = -.35 * (1 - u) + .16 * u + .05 * math.sin(v * 5); M = T3(0, 0, up); H = M @ T3(0, 0, LIFT * u); body.set(H); [g.set(H @ T3(-.35, s * FY, FZ) @ E(-s * (i * .07) * 360, 0, 0)) for s, g in fs]; clear(sk0); sk0[:] = skcut("sr", 1, u, v) + skcut("sl", -1, u, v) + [mesh("cvb", [(-1.6, -7.15, -.4), (-1.6, 7.15, -.4), (-1.6, 7.15, .40 + LIFT * u), (-1.6, -7.15, .40 + LIFT * u)], [(0, 1, 2, 3)], "air")]
        for o in sk0: o.matrix_world = M @ o.matrix_world
        zb = .36 + LIFT * u + up; C = cam_((62, .9, 6.6), (0, .9, 4.1), 62); return dict(cam=C, a={"hz": HZ(C), **{f"n{s}": V((0, s * FY, 4.7 + LIFT * u + up)) for s in (-1, 1)}, **{f"w{s}": V((0, s * FY, FZ + LIFT * u + up)) for s in (-1, 1)}, **{f"o{s}": V((0, s * FY, zb)) for s in (-1, 1)}, "cb": V((0, 0, zb)), "wl": V((0, 0, 0)), "e-1": V((0, -7.5, .1 + up)), "e1": V((0, 7.5, .1 + up)), "x-1": V((0, -7.0, zb)), "x1": V((0, 7.0, zb))})
    return dict(cam=an(0)["cam"], n=n, anim=an, amb=.32)
# ---------------- 해안 10칸 ----------------
TW, TD, GX, GY = 6.0, 3.7, 6.4, 4.2
def tile(k):
    """해안 모형 한 칸(가상): 앞 = 물(-Y), 뒤 = 뭍. 0~6은 완만한 땅, 7은 조금만, 8~9는 절벽"""
    c, r = k % 2, k // 2; x0, y0 = (c - .5) * GX, (2 - r) * GY; sd_ = 11 + k * 7; rn = random.Random(sd_); mt = ("sd", "peb", "sno", "grn", "mud", "sd", "icc", "rkk", "rkk", "rkk")[k]; n = 46; cl = k > 6
    def h(X, Y): s = Y + .45 * np.sin(X * 1.1 + k) + .5 * (LD.fb(X * .5 + k * 3, Y * .5, sd_) - .5) + .15; b = np.clip(s * .20, -.45, .62) + (LD.fb(X * 1.6, Y * 1.6, sd_ + 3) - .5) * (.12 if k != 1 else .22); return np.where(s > .05, np.clip((s - .05) * 6, 0, 1) * (1.25 + 1.0 * LD.fb(X * .9, Y * .9, sd_ + 5)), -.3) if cl else b
    xs, ys = np.linspace(-TW / 2, TW / 2, n), np.linspace(-TD / 2, TD / 2, 34); X, Y = np.meshgrid(xs, ys, indexing="ij"); Z = h(X, Y); i = np.arange(n * 34).reshape(n, 34); v = np.stack([X + x0, Y + y0, Z], -1).reshape(-1, 3).tolist(); f = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4).tolist()
    for ed in (i[:, 0], i[-1, :], i[::-1, -1], i[0, ::-1]):
        b0 = len(v); v += [[v[q][0], v[q][1], -.8] for q in ed]; f += [[ed[q], b0 + q, b0 + q + 1, ed[q + 1]] for q in range(len(ed) - 1)]
    mesh(f"tl{k}", v, f, mt, True); bx(f"tw{k}", T3(x0, y0, -.42), (TW / 2 - .02, TD / 2 - .02, .40), "water", 0); g = lambda x, y: float(h(np.array([[x]]), np.array([[y]]))[0, 0])
    if k in (0, 3, 5): LD.tufts(f"tt{k}", [(x0 + x, y0 + y, g(x, y)) for x, y in [(rn.uniform(-2.8, 2.8), rn.uniform(.9, 1.9)) for _ in range(26 if k != 3 else 60)]], .34, "grn" if k != 3 else "uni", 6, sd_, w=.03)
    if k in (1, 6): [S.rock(x0 + rn.uniform(-2.7, 2.7), y0 + (y := rn.uniform(-.1, 1.8)), rn.uniform(.10, .22), 300 + k * 20 + q, .1 + y * .15, "peb" if k == 1 else "sno") for q in range(14)]
    if k in (2, 5): [LD.pine(x0 + x, y0 + 1.5, .3, 1.3 + .3 * (q % 2), 400 + k * 10 + q, snow=k == 2) for q, x in enumerate((-2.4, -1.5, 1.2, 2.3))]
    if cl: [LD.pine(x0 + x, y0 + 1.4, 1.7, 1.0 + .3 * (q % 2), 500 + k * 10 + q) for q, x in enumerate((-2.2, -.6, 1.4))]
    if k == 4: [rod(f"md{q}", (x0 - 2.6 + q * .9, y0 + .3, .05), (x0 - 2.3 + q * .9, y0 + 1.9, .3), .05, "water", None, 6) for q in range(6)]
def s_h(n=54):
    """해안 모형 10칸 위로 작은 배가 차례로 올라선다"""
    [tile(k) for k in range(10)]; bx("bs", T3(0, 0, -.95), (GX + .35, 2.5 * GY + .35, .14), "hl", .05); LD.ground(lambda X, Y: X * 0 - 1.3, (-40, 40), (-40, 40), (lambda X, Y: ((np.abs((X + 80.1) % 3.2 - 1.6) < .06) | (np.abs((Y + 80.1) % 3.2 - 1.6) < .06)).astype(int), ["nv", "nv2"]), 700, 700, px_=1.0)
    with Grp() as fr_: [bx(f"xx{e}{q}", T3(0 if q else e * (TW / 2 + .10), e * (TD / 2 + .10) if q else 0, -.1), ((TW / 2 + .2) if q else .10, .10 if q else TD / 2 + .2, .12), "yel", 0) for e in (-1, 1) for q in (0, 1)]
    cr = Craft(load=False); K_ = Matrix.Scale(.105, 4); H0, DT = 2, 5.6
    def an(i):
        q = (i - H0) / DT; k = int(max(0, min(6, q))); f = max(0, min(1, q - k)) if q > 0 else 0; k1 = min(6, k); at = lambda j: V(((j % 2 - .5) * GX, (2 - j // 2) * GY - .45, .22)); p = at(k1); p0 = at(k1 - 1) if k1 else at(0) + V((0, -4, 0)); e = ease(min(1, f / .55)); w = p0.lerp(p, e); w.z += 1.0 * math.sin(math.pi * e); d = p - p0; yaw = math.degrees(math.atan2(d.y, d.x)); yaw = lerp(yaw if abs(yaw) < 170 else 180, 90, ease((f - .4) / .4)); M = T3(*w) @ E(0, 0, yaw) @ K_; cr.set(M, 1.0, i * .13, i / F); fr_.set(T3(*[(at(k1)).x, (2 - k1 // 2) * GY, 0])); v = i / (n - 1); C = cam_((2.2 - 2.0 * v, -56, 62), (.95, .05, 0), 79)
        return dict(cam=C, a={"hz": V((0, 9000, -9000)), "cr": w, **{f"k{j}{q_}": V(((j % 2 - .5) * GX + a * TW / 2, (2 - j // 2) * GY + b * TD / 2, 0)) for j in range(10) for q_, (a, b) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1), (0, 0)))}})
    return dict(cam=an(0)["cam"], n=n, anim=an, amb=.26, sun=V((.8, -.45, .8)))
# ---------------- 수송함 뒤 문 ----------------
def lph():
    """큰 수송함 뒤쪽(개략). 뒤 = +X, 문은 물 높이"""
    HX = 0; W2, OW, OH = 15.0, 8.8, 11.0
    for s in (-1, 1): B(f"hs{s}", -90, HX, s * OW, s * W2, -1, 21, "hl", .3); [B(f"hv{s}{k}", HX - .2, HX + .35, s * (OW + .9 + k * 1.7), s * (OW + 1.05 + k * 1.7), 1, 20.5, "hd", 0) for k in range(4)]; [B(f"hh{s}{k}", HX - .2, HX + .3, s * OW, s * W2, 5 + k * 5, 5.2 + k * 5, "hd", 0) for k in range(4)]; [B(f"wn{s}{k}", HX - .2, HX + .45, s * 11.2, s * 13.0, 13 + k * 3, 14.2 + k * 3, "blk", 0) for k in range(2)]; B(f"iw{s}", -45, -.2, s * (OW - .3), s * OW, 0, OH, "hd", 0); [B(f"il{s}{k}", -4 - k * 7, -2.6 - k * 7, s * (OW - .45), s * (OW - .3), 1, OH, "exh", 0) for k in range(5)]
    B("ht", -90, HX, -OW, OW, OH, 21, "hl", .2); B("hc", HX, HX + .12, -OW, OW, OH, OH + .6, "yel", 0); [B(f"hq{k}", HX - .2, HX + .3, -7.5 + k * 3.6, -5.6 + k * 3.6, 13.4, 16.2, "hd", 0) for k in range(5)]; B("ib", -46, -45.5, -OW, OW, 0, OH, "blk", 0); [B(f"lm{k}{s}", -5 - k * 7, -3 - k * 7, s * 4 - 1.6, s * 4 + 1.6, OH - .5, OH - .2, "snow", 0) for k in range(5) for s in (-1, 1)]
    B("dck", -92, HX + 1.6, -W2 - 1.5, W2 + 1.5, 21, 21.7, "dkk", 0); [rod(f"dr{k}", (HX + 1.4, -15.5 + k * 3.1, 21.7), (HX + 1.4, -15.5 + k * 3.1, 23), .09, "hl", None, 6) for k in range(11)]; [rod(f"ds{z}", (HX + 1.4, -15.5, z), (HX + 1.4, 15.5, z), .08, "hl", None, 6) for z in (22.3, 23)]
    B("sup", -66, -34, -14.5, -7.0, 21.7, 33, "hl", .3); B("su2", -58, -42, -13.5, -8, 33, 37, "hl", .3); [B(f"sw{k}", -33.95, -33.8, -14 + k * 1.5, -13 + k * 1.5, 29, 30.6, "gls", 0) for k in range(5)]; rod("ms", (-50, -10.7, 37), (-50, -10.7, 49), .7, "hd", .25); [rod(f"mc{k}", (-50, -14 + 0 * k, 41 + k * 3), (-50, -7.4, 41 + k * 3), .2, "hd", None, 6) for k in range(3)]; B("rdr", -51, -49, -12.6, -8.8, 44.6, 46.2, "hd", 0)
    prism("rmp", [(HX, -OW + .2, .7), (HX, OW - .2, .7), (HX + 7.5, OW - .5, -.35), (HX + 7.5, -OW + .5, -.35)], (0, 0, -.4), "hd"); [prism(f"rc{k}", [(HX + .5 + k * 1.1, -OW + .5, .66 - .14 * k), (HX + .5 + k * 1.1, OW - .5, .66 - .14 * k), (HX + .75 + k * 1.1, OW - .5, .63 - .14 * k), (HX + .75 + k * 1.1, -OW + .5, .63 - .14 * k)], (0, 0, .07), "yel" if k in (0, 5) else "blk") for k in range(6)]; [rod(f"ch{s}", (HX, s * (OW - .4), 8), (HX + 7, s * (OW - .8), .1), .10, "blk", None, 6) for s in (-1, 1)]
def s_i(n=45):
    """큰 수송함 뒤 문에서 솔개가 미끄러져 나와 이쪽으로 달려온다"""
    sea(); lph(); cr = Craft(load=False)
    def P(i): u = i / F; x = -9 + 9.0 * u + 2.7 * u * u; return T3(x, -.4 * u * u, np.interp(x, (-12, 2, 14, 20), (.8, .7, 0, 0)) + .05 * math.sin(u * 8)) @ E(.9 * math.sin(u * 5), np.interp(x, (-12, -2, 8, 20), (0, 3, 3, 0)) - .8, -3.2 * u)
    def an(i): u = i / F; M = P(i); cr.set(M, 1.0, i * .13, u); C = cam_((96 + 5 * u, -38 - 2 * u, 14 - 1.2 * u), (8 + 3.2 * u * u, 1.0 + .5 * u, 12.6 - 1.4 * u), 62); return dict(cam=C, a={**marks(M), **trail(P, i), "hz": HZ(C), "ship": V((0, 12, 20)), "dr": V((0, 0, 9))})
    return dict(cam=an(0)["cam"], n=n, anim=an, amb=.26)
SHOTS = dict(a=s_a, b=s_b, c=s_c, d=s_d, e=s_e, f=s_f, g=s_g, h=s_h, i=s_i)
if __name__ == "__main__": main(SHOTS)
