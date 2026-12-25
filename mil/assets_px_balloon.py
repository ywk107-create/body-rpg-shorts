"""MD136 풍선 전차 3D: 바람으로 부푼 고무 전차(이음선·주름·끈·바람 넣는 관)와 쇠로 된 진짜 전차(1940년대 중형, 개략), 안개 낀 들판, 저울, 불도저, 스피커 차, 강가, 요즘 풍선 전차.
부대 표시·국가 상징 없음. 풍선은 부피(SDF)를 메시로 만든 뒤 꼭짓점을 움직여 부풀고(infl) 출렁인다(wob).
샷: lift(들어 올림 48장) alone(혼자 서 있음 24) scl(저울 30) inf(부풀기 44) airA·airB(하늘에서, 자국 없음·있음) doz(불도저 40) spk(스피커 차 12) ear(먼 보초 24) riv(강가 30) mod(요즘 풍선 12)
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_balloon.py 샷,샷 out/px3_md136 [장번호,…]"""
import assets_px_tank3 as TK3
from assets_px_tank3 import *
from px_bal_mat import BM
S.M.update({k: c for k, (c, _) in BM.items()})
sm = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
G = lambda s, w: np.exp(-(s / w) ** 2)
def bxd(p, c, h, r): q = np.abs(p - np.array(c)) - (np.array(h) - r); return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r
def eld(p, c, r): q = (p - np.array(c)) / np.array(r); k = np.linalg.norm(q, axis=-1); return (k - 1) * min(r)
WX = (-1.92, -.96, 0, .96, 1.92)
def parts(modern=False):
    """풍선을 이루는 부피들: 이름 → (함수, 범위, 이음선까지 거리 함수). 부품마다 물체가 달라 겹치는 자리에 외곽선이 생긴다"""
    gx, gz, gl = (1.05, 1.98, 2.35) if not modern else (1.0, 1.86, 3.6)
    def trk(s):
        def seam(p):
            x, z = p[..., 0], p[..., 2]; c = np.min([np.abs(np.hypot(x - w, z - .47) - .335) for w in WX], 0); out = (p[..., 1] * s > 1.22); return np.where(out, np.minimum(c, np.abs(np.abs(np.hypot(np.maximum(np.abs(x) - 2.1, 0), z - .47)) - .405) if 0 else c), 9.)
        def f(p):
            x, y, z = p[..., 0], p[..., 1], p[..., 2]; d = bxd(p, (0, s * 1.12, .49), (2.62, .33, .49), .30)
            for w in WX: q = np.hypot(x - w, z - .47); d = d + (.052 * G(q - .335, .05) - .05 * sm(.33, .05, q)) * (y * s > 1.1)
            belt = sm(.30, .42, np.abs(z - .47)) + sm(2.25, 2.42, np.abs(x)); a = np.where(np.abs(x) > 2.35, z, x); return d + .020 * np.sin(a * 2 * math.pi / .24) * np.clip(belt, 0, 1) + .012 * np.sin(x * 33 + z * 20) * G(np.min([np.abs(np.hypot(x - w, z - .47) - .42) for w in WX], 0), .07)
        return f, (-2.8, min(s * .72, s * 1.55), -.05), (2.8, max(s * .72, s * 1.55), 1.08), seam
    def hseam(p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]; return np.min([np.min([np.abs(x - c) for c in (-1.55, -.35, .85)], 0), np.abs(z - 1.24) + 9 * (np.abs(y) < .8), np.abs(np.abs(y) - .42) + 9 * (x < 1.25)], 0)
    def hull(p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]; d = bxd(p, (-.10, 0, 1.12), (2.55, 1.24, .53), .27); n = ((x - 1.70) * .74 + (z - 1.62) * .67) if not modern else ((x - 1.35) * .42 + (z - 1.60) * .907); d = smin(-n, -d, .16) * -1
        for c in (-1.55, -.35, .85): q = x - c; d = d + .060 * G(q, .055) + .017 * np.sin((y * 1.0 + z * 1.3) * 25 + c * 9) * G(q, .20)
        d = d + .045 * G(z - 1.24, .045) * (np.abs(y) > .9) + .013 * np.sin(x * 27 + z * 5) * G(z - 1.24, .16) * (np.abs(y) > .9); fr = sm(1.2, 1.7, x); return d + fr * (.055 * G(np.abs(y) - .42, .05) + .020 * np.sin(z * 24 + y * 5) * G(np.abs(y) - .42, .20)) - .03 * sm(.9, 0, np.abs(y))
    def tseam(p): x, y, z = p[..., 0] - .10, p[..., 1], p[..., 2]; return np.minimum(np.abs(y) if not modern else 9 + y * 0, np.abs(z - 1.99))
    def tur(p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        if modern: d = bxd(p, (-.25, 0, 1.86), (1.45, 1.12, .33), .24); d = -smin(-d, -((x - .95) * .8 + np.abs(y) * .45 - .18 + (z - 1.9) * .2), .12)
        else: d = smin(eld(p, (.10, 0, 1.96), (1.12, .98, .50)), bxd(p, (-.88, 0, 2.02), (.52, .62, .24), .17), .16)
        a = np.arctan2(y, x - .1); d = d + .050 * G(z - 1.99, .045) + .016 * np.sin(a * 22) * G(z - 1.99, .17); return d + (.04 * G(y, .045) + .013 * np.sin(x * 26) * G(y, .15) if not modern else .045 * G(np.abs(x + .35), .05) + .014 * np.sin(y * 24 + z * 9) * G(x + .35, .16))
    def gseam(p): x = p[..., 0]; return np.abs((x - gx) % .47 - .235)
    def gn(p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]; q = np.hypot(y, z - gz); r = .175 - .03 * (x - gx) / gl; d = np.maximum(q - r, np.maximum(gx - .35 - x, x - (gx + gl))) ; d = np.where(x > gx + gl - .12, np.sqrt(np.maximum(0, x - gx - gl + .12) ** 2 + np.maximum(0, q - r + .06) ** 2) - .10, d); return d + .042 * G(np.abs((x - gx) % .47 - .235), .045) + .008 * np.sin(np.arctan2(y, z - gz) * 9) * G(np.abs((x - gx) % .47 - .235), .13)
    def mant(p): return bxd(p, (gx + .02, 0, gz - .02), (.20, .40, .27), .17) + .012 * np.sin(p[..., 1] * 26)
    far = lambda p: 9 + 0 * p[..., 0]
    P_ = dict(trL=trk(1), trR=trk(-1), hul=(hull, (-2.8, -1.4, .5), (2.7, 1.4, 1.85), hseam), tur=(tur, (-1.9, -1.3, 1.35), (1.45, 1.3, 2.62), tseam), man=(mant, (gx - .3, -.5, gz - .4), (gx + .3, .5, gz + .3), far), gun=(gn, (gx - .4, -.25, gz - .25), (gx + gl + .1, .25, gz + .25), gseam))
    if not modern: P_["cup"] = (lambda p: bxd(p, (-.25, -.34, 2.44), (.33, .33, .14), .12) + .02 * G(p[..., 2] - 2.44, .03), (-.7, -.8, 2.2), (.2, .1, 2.7), lambda p: np.abs(p[..., 2] - 2.44)); P_["ht"] = (lambda p: bxd(p, (1.05, .62, 1.66), (.30, .28, .10), .09), (.6, .2, 1.5), (1.5, 1.0, 1.85), far)
    else: P_["cup"] = (lambda p: bxd(p, (-.45, -.45, 2.24), (.36, .33, .14), .12), (-.95, -.95, 2.0), (.05, .05, 2.5), far); P_["bxm"] = (lambda p: bxd(p, (-2.0, 0, 1.86), (.33, .92, .24), .16) + .03 * G(np.abs(p[..., 1]) - .35, .04), (-2.5, -1.1, 1.5), (-1.55, 1.1, 2.2), far)
    return P_
class Balloon:
    def __init__(s, modern=False, res=.026, par=None):
        s.root = empty("bal", (0, 0, 0)); s.o = {}; s.modern = modern; s.piv = 1.05
        for n, (f, lo, hi, seam) in parts(modern).items():
            o = nets("bl" + n, f, lo, hi, "bal", res)
            for c in ("tape", "bald"): o.data.materials.append(m(c))
            k = len(o.data.vertices); v = np.zeros(k * 3); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); F_ = np.array([tuple(p.vertices) for p in o.data.polygons]); c = v[F_].mean(1); sd = seam(c); mi = np.where(sd < .024, 1, 0)
            if n[:2] == "tr": x, y, z = c.T; sg = 1 if n == "trL" else -1; rim = np.min([np.hypot(x - w, z - .47) for w in WX], 0); mi = np.where((rim > .36) & ((np.abs(z - .47) > .40) | (np.abs(x) > 2.36) | (y * sg < 1.0)), 2, mi); mi = np.where((rim < .10) & (y * sg > 1.1), 2, mi)
            if n == "gun": mi = np.where(c[:, 0] > c[:, 0].max() - .035, 2, mi)
            o.data.polygons.foreach_set("material_index", mi.astype(int)); o.parent = s.root; s.o[n] = (o, v)
        s.set()
    def set(s, u=1.0, wob=0.0, sag=0.0, ph=0.0):
        """u=바람 양 0~1, wob=출렁임(-1~1), sag=포신 처짐, ph=천 떨림"""
        kb, kt, kg = .055 + .945 * float(sm(.05, .66, u)) ** .9, .05 + .95 * float(sm(.36, .86, u)), float(sm(.66, 1.0, u)); lim = 1.5; gone = 1 - float(sm(.25, .95, u))
        for n, (o, v) in s.o.items():
            x, y, z = v[:, 0].copy(), v[:, 1].copy(), v[:, 2].copy(); f1 = fold2(x * 1.7 + 3, y * 1.7) ; f2 = fold2(x * 3.9 + 1, y * 3.9 + 7)
            zz = kb * np.minimum(z, lim) + kt * np.maximum(0, z - lim)
            if n in ("gun", "man"):
                zg = kb * lim + kt * (z - lim); q = np.maximum(0, x - s.piv); dr = (1 - kg) * .95 + sag * .10 * q; nz = zg - q * np.sin(np.minimum(dr, 1.2)) * .9 - (.10 * q * q) * (1 - kg); x = x - q * (1 - np.cos(np.minimum(dr, 1.2))) * .5
                top = np.where(x < 1.75, kb * 1.58, np.where(x < 2.7, kb * (1.58 - (x - 1.75) * .95), .03)); zz = np.maximum(nz, top + .02 + (z - (z.min())) * (.12 + .88 * kt)) if kg < 1 else nz
            zz = zz + gone * (.13 * f1 + .07 * f2) * np.clip(z / .5, 0, 1); sp = 1 + .07 * gone; x, y = x * sp + gone * .10 * (f2 - .5) * np.sin(y * 5), y * sp + gone * .12 * (f1 - .5) * np.sin(x * 4)
            h = np.maximum(0, z - .4); x = x + wob * .055 * h ** 1.4; y = y + wob * .03 * h * np.sin(x * 1.1 + ph); zz = zz + wob * .035 * np.sin(x * 1.5 + ph) * np.clip(z, 0, 1)
            if n in ("gun",): q = np.maximum(0, x - s.piv); zz = zz + wob * .075 * q ** 1.5
            if ph: zz = zz + .010 * np.sin(x * 7 + ph * 2) * np.sin(y * 5 + ph)
            o.data.vertices.foreach_set("co", np.stack([x, y, zz], -1).reshape(-1)); o.data.update()
_F = np.random.default_rng(8).random((64, 64))
def fold2(x, y):
    """접힌 천 골: 잔잔한 노이즈를 접어 만든 능선 0~1"""
    i, j = np.floor(x).astype(int), np.floor(y).astype(int); a, b = x - i, y - j; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b); g = lambda p, q: _F[p & 63, q & 63]; n = (g(i, j) * (1 - a) + g(i + 1, j) * a) * (1 - b) + (g(i, j + 1) * (1 - a) + g(i + 1, j + 1) * a) * b; return 1 - np.abs(2 * n - 1) ** .7

# ---------------- 쇠로 된 진짜 전차(1940년대 중형, 개략) ----------------
def sherman():
    root = empty("sh", (0, 0, 0)); c = "m41"; roll = track("sh", root, 5.7, 1.12, 6, .25, body=c); body = empty("body", (0, 0, 0)); body.parent = root
    prof("hul", [(2.1, .42), (2.62, .62), (2.66, .95), (1.62, 1.78), (-1.55, 1.78), (-2.62, 1.55), (-2.60, .55), (-2.3, .42)], 0, 1.72, c, body); prof("spn", [(2.12, 1.10), (2.42, 1.16), (1.62, 1.79), (-1.55, 1.79), (-2.62, 1.56), (-2.62, 1.10)], 0, 2.62, c, body); f = empty("fe", (2.42, 0, .74)); f.parent = body; f.rotation_euler[2] = R(90); lathe("fin", [(-.86, .30), (.86, .30)], c, f, 18); bolts([(2.60, -.8 + i * .2, .98) for i in range(9)], body, .055)
    for s in (-1, 1):
        for j in range(3): x = -1.72 + j * 1.72; box("bog", (x, s * 1.46, .64), (.36, .13, .50), c, body, bevel=.04); cyl("bg2", (x, s * 1.48, .90), .10, .14, "steel", "Y", body, 10); [rod("arm", (x, s * 1.48, .62), (x + q * .40, s * 1.48, .38), .06, c, body) for q in (-1, 1)]
        for i in range(10): box("riv", (-2.4 + i * .48, s * 1.32, 1.24), (.055, .04, .055), "steel", body, bevel=0)
        box("lpb", (1.98, s * .98, 1.62), (.10, .16, .06), "steel", body, bevel=0); ball("lp", (2.06, s * .98, 1.70), .10, "lampo", body); cyl("hp", (1.22, s * .60, 1.82), .27, .08, c, "Z", body, 18); box("hpp", (1.42, s * .60, 1.90), (.10, .24, .10), "rub", body, bevel=0); torus("tow", (2.72, s * .55, .72), .09, .03, "steel", body, (R(90), 0, 0))
        box("fdr", (-.2, s * 1.42, 1.08), (5.1, .22, .035), c, body, bevel=0)
    box("mgb", (2.02, -.62, 1.36), (.2, .24, .2), c, body, (0, R(-39), 0), .06); rod("mgg", (2.05, -.62, 1.40), (2.55, -.62, 1.44), .028, "rub", body)
    box("eng", (-1.95, 0, 1.76), (1.0, 1.7, .06), "rub", body, (0, R(-6), 0), 0); [box("egl", (-2.35 + i * .13, 0, 1.75 + i * .012), (.04, 1.6, .05), c, body, bevel=0) for i in range(7)]; box("tlb", (-1.0, -.95, 1.90), (.8, .42, .2), "bag", body, bevel=.03); tube("cbl", [(1.3, -1.33, 1.5), (.2, -1.35, 1.40), (-.9, -1.33, 1.5)], .03, "steel", body); rod("shv", (-1.9, -1.34, 1.42), (-1.0, -1.34, 1.42), .025, "wood", body)
    tur = empty("tur", (.12, 0, 1.80)); tur.parent = body; cyl("trg", (0, 0, .03), .95, .10, "rub", "Z", tur, 28); ball("tb", (0, 0, .30), .96, c, tur, (1.06, .98, .48), seg=28); box("bst", (-.92, 0, .34), (.70, 1.15, .40), c, tur, bevel=.12); cyl("cup", (-.25, -.36, .78), .33, .16, c, "Z", tur, 18); cyl("cul", (-.25, -.36, .88), .27, .05, "steel", "Z", tur, 18); cyl("cu2", (-.30, .38, .76), .26, .08, c, "Z", tur, 18); mg((-.30, .30, 1.02), tur, R(6)); torus("lif", (.45, .6, .62), .06, .02, "steel", tur, (R(90), 0, 0)); rod("ant", (-.8, .4, .6), (-1.0, .45, 2.2), .014, "rub", tur, .008, 6)
    g = empty("gun", (.82, 0, .30)); g.parent = tur; box("mnp", (.12, 0, 0), (.22, .86, .52), c, g, bevel=.07); lathe("mnt", [(.1, .24), (.36, .21), (.46, .14)], c, g, 18); lathe("brl", [(.3, .10), (1.2, .085), (2.18, .070), (2.19, .078), (2.30, .078)], c, g, 16); cyl("brh", (2.305, 0, 0), .045, .01, "rub", "X", g, 12); bolts([(.24, y, z) for y in (-.36, .36) for z in (-.18, .18)], g, .05)
    muz = empty("muz", (2.35, 0, 0)); muz.parent = g; return dict(root=root, body=body, tur=tur, gun=g, roll=roll, muz=muz)

# ---------------- 들판 ----------------
def gh(x, y): x, y = np.asarray(x, float), np.asarray(y, float); return (pn(x, y, 6) - .5) * .28 * sm(3.2, 7, np.hypot(x * .8, y)) + (pn(x, y, 30, 1) - .5) * .10 + (pn(x, y, 80, 2) - .5) * .05
PER = 24.0
_T2 = np.random.default_rng(12).random((256, 256))
def pn(x, y, c, seed=0): u, v = np.asarray(x) / PER * c + seed * 3.1, np.asarray(y) / PER * c + seed * 17.3; i, j = np.floor(u).astype(int), np.floor(v).astype(int); a, b = u - i, v - j; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b); g = lambda p, q: _T2[p & 255, q & 255]; return (g(i, j) * (1 - a) + g(i + 1, j) * a) * (1 - b) + (g(i, j + 1) * (1 - a) + g(i + 1, j + 1) * a) * b
def meadow(x=(-26, 26), y=(-14, 60), h=gh, tufts=420, seed=5, bare=.0, nx=900, ny=520, keep=None, tall=1.0, near=None):
    """풀밭: 밝은 풀·짙은 풀·흙 얼룩 + 풀포기·들꽃·돌. keep(x, y)=True인 자리엔 풀포기를 심지 않음"""
    X, t = np.meshgrid(np.linspace(*x, nx), np.linspace(0, 1, ny), indexing="ij"); Y = np.where(t < .6, y[0] + (12 - y[0]) * t / .6, 12 + (y[1] - 12) * np.maximum(0, (t - .6) / .4) ** 1.8); 
    if near: y0, c0, w0, sp_ = near; ny = 800; t = np.linspace(0, 1, ny)[None].repeat(nx, 0); Y = y0 + (y[1] - y0) * (np.exp(t * 4.6) - 1) / (math.exp(4.6) - 1); X = c0 * np.exp(-(Y - y0) / 12) + np.linspace(-1, 1, nx)[:, None] * (w0 + (Y - y0) * sp_)   # 카메라 앞은 촘촘하게, 멀수록 넓게
    Z = h(X, Y); i = np.arange(nx * ny).reshape(nx, ny); me = bpy.data.meshes.new("mdw"); me.from_pydata(np.stack([X, Y, Z], -1).reshape(-1, 3).tolist(), [], np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4).tolist())
    for c in ("mead", "mead2", "dirt2"): me.materials.append(TK3._mat(c))
    xm, ym = X[:-1, :-1], Y[:-1, :-1]; q = pn(xm, ym, 14, 3) * .40 + pn(xm, ym, 60, 4) * .26 + pn(xm * .6, ym * 2.2, 170, 5) * .34 + (np.random.default_rng(2).random(xm.shape) - .5) * .16; k = np.where(q < .42, 1, 0); k = np.where(q > .70 - bare, 2, k); me.polygons.foreach_set("material_index", k.reshape(-1).astype(int)); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); o = bpy.data.objects.new("mdw", me); bpy.context.collection.objects.link(o)
    rn = random.Random(seed); B = {"mead2": ([], []), "mead": ([], []), "hay": ([], [])}
    for _ in range(tufts):
        ya = near[0] if near else y[0]; yy = ya + (min(y[1], 60) * .45 - ya) * rn.random() ** 1.5; xx = rn.uniform(x[0], x[1]) if not near else near[1] * math.exp(-(yy - ya) / 12) + rn.uniform(-1, 1) * (near[2] + (yy - ya) * .85)
        if keep and keep(xx, yy): continue
        hh = rn.uniform(.14, .42) * tall; zz = float(h(xx, yy)); tv, tf = B[rn.choice(("mead2", "mead2", "mead", "hay"))]
        for b in range(10): a = rn.uniform(0, 6.28); q = rn.uniform(.02, .17); l = rn.uniform(-.14, .20); bx_, by = xx + q * math.cos(a), yy + q * math.sin(a); n = len(tv); tv += [(bx_ - .018, by, zz - .04), (bx_ + .018, by, zz - .04), (bx_ + l, by + rn.uniform(-.07, .07), zz + hh * rn.uniform(.55, 1.1))]; tf.append((n, n + 1, n + 2))
    for c, (tv, tf) in B.items(): tv and link("tft" + c, tv, tf, c)
    for j in range(26):
        xx, yy, rr = rn.uniform(*x), rn.uniform(y[0], 18), rn.uniform(.06, .2)
        if not (keep and keep(xx, yy)): ball("stn", (xx, yy, float(h(xx, yy)) + rr * .2), rr, "rock", None, (1.3, 1, .65), (0, 0, j), 7)
    return o
def forest(y=34, n=46, x=(-40, 40), seed=9, hs=(3.2, 6.4), h=gh):
    rn = random.Random(seed)
    for j in range(n):
        xx, yy, hh = rn.uniform(*x), rn.uniform(y, y + 14), rn.uniform(*hs); z = float(h(xx, yy))
        rod("trk", (xx, yy, z), (xx, yy, z + hh * .4), .13, "wood")
        if rn.random() < .6: [cyl("con", (xx, yy, z + hh * (.32 + .19 * q)), hh * (.24 - .042 * q), hh * .30, "grass", "Z", None, 9, .02) for q in range(4)]
        else: [ball("lf", (xx + rn.uniform(-.6, .6), yy + rn.uniform(-.4, .4), z + hh * rn.uniform(.45, .75)), hh * rn.uniform(.18, .27), "grass" if q % 2 else "mead2", None, (1, 1, .85), seg=10) for q in range(5)]
GI = dict(top="khaki", bot="uni2", boot="boot", hat="helm", hatc="helm", hand="glove")
def ropes(k=1.0):
    """땅에 박은 말뚝과 끈(풍선이 날아가지 않게)"""
    for s in (-1, 1):
        for x, dx in ((2.2, .75), (-2.2, -.75)): p = (x + dx, s * 2.05, .02); rod("peg", (p[0] + dx * .06, p[1] + s * .03, -.08), (p[0], p[1], .20), .028, "wood"); rod("rp", (p[0], p[1], .15), (x, s * 1.42, .80), .015, "hempr", None, verts=6)

HC = ((6.3, -8.4, 1.75), (.35, 0, 1.55), 27)
NEAR = (-8.4, 2.6, 8.5, 1.25)
def keepz(x, y): return abs(x) < 3.6 and abs(y) < 2.6
def s_lift(only=None):
    meadow((-26, 26), (-14, 220), tufts=900, keep=keepz, near=NEAR); forest(); B = Balloon(); st = [[]]; who = [(1.55, -1), (-1.35, -1), (1.3, 1), (-1.6, 1)]; tv = -.0
    def an(i):
        clear(st[0]); hide_cached(); o0 = set(bpy.data.objects); a = i / 12
        lift = .72 * float(sm(1.25, 1.85, a)) * (1 + .10 * math.sin((a - 1.85) * 9) * math.exp(-max(0, a - 1.85) * 2.2) * (a > 1.85)); go = max(0, a - 2.3); dx = .42 * go * float(sm(0, .5, go)); bob = .035 * math.sin(go * 11) * float(sm(0, .3, go)); z0 = lift + bob
        wb = (1.5 * math.sin((a - 1.25) * 13) * math.exp(-max(0, a - 1.3) * 1.1) * float(sm(1.2, 1.4, a))) + .35 * math.sin(a * 2 * math.pi / 2) * (1 - float(sm(1.0, 1.3, a))) + .5 * math.sin(go * 11 + 1) * float(sm(0, .3, go)); B.root.location = (dx, 0, z0); B.root.rotation_euler = (.03 * math.sin(a * 6) * float(sm(1.3, 1.8, a)), -.045 * float(sm(1.3, 1.7, a)) + .02 * math.sin(a * 7) * float(sm(1.3, 1.7, a)), 0); B.set(1, wb, .25 + .5 * max(0, wb), a * 3)
        for j, (x, s) in enumerate(who):
            arr = float(sm(0, 1.0, a - .04 * j)); far = 3.0 * (1 - arr); yaw = 90 * (-s); px_ = x + dx - (4.3 if s < 0 else 1.6) * (1 - arr); py = s * (2.02 + (2.9 if s < 0 else 3.0) * (1 - arr)); sq = float(sm(.92, 1.15, a)) * (1 - float(sm(1.3, 1.75, a))); wk = arr < .995
            if wk or go > .02:
                k = walk((a * 1.55 + j * .23) % 1, st=.30 if wk else .16, lift=.12, lean=5); y2 = (yaw - 54 * float(sm(.05, .4, 1 - arr)) * (s < 0)) if wk else yaw + (0 if wk else 38 * s * float(sm(0, .5, go)))
            else: k = pose(pel=(-.05 - .10 * sq, 0, .90 - .16 * sq), chest=(6 + 34 * sq, 0, 0), head=(-12 * sq - 4 * lift, 0, 0), fl=(.02, .15, .09), fr=(-.05, -.15, .09)); y2 = yaw
            M_ = T3(px_, py, float(gh(px_, py))) @ E(0, 0, y2); w = dict(GI); hold = float(sm(.95, 1.12, a))
            if hold > 0:
                I = M_.inverted(); hz = .34 + z0 + .02
                for side, key in ((1, "hl"), (-1, "hr")): tgt = I @ V((px_ + side * (.24 if s < 0 else -.24), s * 1.50, hz + (.012 * math.sin(a * 9 + j)))); q = V((.18, side * .24, .70)); k[key] = tuple(q.lerp(tgt, hold)); k["e" + key[1]] = (-.4, side * .9, -.6); k["g" + key[1]] = (1, 0, .5)
                w["reach"] = 1
            person(f"p{j}", k, w, ("belt",), M_, res=.013)
        st[0] = [o for o in bpy.data.objects if o not in o0 and not o.get("keep_")]; return dict(a=dict(bot=V((dx + .5, -1.45, z0)), c=V((dx, 0, 1.4 + z0)), mz=V((3.4 + dx, 0, 2 + z0)), sm=V((.85 + dx, -1.25, 1.35 + z0))))
    return shot(HC, {}, n=48, anim=an, sun=SUNF)
def s_alone():
    meadow((-26, 26), (-14, 220), tufts=900, keep=keepz, near=NEAR); forest(); B = Balloon()
    def an(i): w = 6.2832 * i / 24; B.set(1, .55 * math.sin(w) + .25 * math.sin(2 * w + 1), .25 + .15 * math.sin(w + 1), w); return dict(a=dict(c=V((0, 0, 1.4)), mz=V((3.4, 0, 2))))
    return shot(HC, {}, n=24, anim=an, sun=SUNF)
def s_real():
    meadow((-26, 26), (-14, 220), tufts=900, keep=keepz, near=NEAR); forest(); sherman(); return shot(HC, dict(c=(0, 0, 1.4)), sun=SUNF)

# ---------------- 저울: 쇠 전차는 쿵 내려가고 풍선은 들린다 ----------------
def scale(L_=2.55, H=6.3):
    """큰 천칭. 반환 (기울이는 함수, 접시 2개)"""
    for q in (-1, 1): [rod("leg", (q * .85, s * .9, 0), (0, s * .10, H), .10, "wood", None, .08) for s in (-1, 1)]; box("ft", (q * .85, 0, .06), (.42, 2.3, .14), "steel", None)
    box("cr", (0, 0, 2.2), (1.25, 1.2, .10), "wood", None, bevel=.02); cyl("axl", (0, 0, H), .24, .60, "brass", "Y", None, 24); cyl("axl2", (0, -.32, H), .11, .08, "steel", "Y", None, 12)
    bm = empty("bm", (0, 0, H)); prof("bmp", [(-L_ - .12, -.07), (-L_ - .12, .07), (-.5, .20), (.5, .20), (L_ + .12, .07), (L_ + .12, -.07), (.5, -.17), (-.5, -.17)], 0, .24, "boxr", bm); bolts([(x, -.13, 0) for x in (-2.1, -1.4, -.7, .7, 1.4, 2.1)], bm, .08, "brass"); pans = []
    for s in (-1, 1): p = empty("pan", (s * L_, 0, 2.0)); box("pl", (0, 0, 0), (2.42, 3.7, .13), "wood", p, bevel=.03); [box("pe", (0, y, 0), (2.5, .10, .18), "steel", p, bevel=.01) for y in (-1.85, 1.85)]; [box("pe2", (x, 0, 0), (.10, 3.7, .18), "steel", p, bevel=.01) for x in (-1.22, 1.22)]; pans.append(p)
    ch = [[rod("chn", (0, 0, 0), (0, 0, 1), .032, "steel", None, verts=6) for _ in range(4)] for _ in pans]
    def tilt(a):
        """a>0 = 왼쪽(진짜)이 내려감(도)"""
        bm.rotation_euler[1] = -R(a)
        for s, p, c in zip((-1, 1), pans, ch):
            e = V((s * L_ * math.cos(R(a)), 0, H + s * L_ * math.sin(R(a)))); p.location = (e.x, 0, e.z - 4.25)
            for o, (x, y) in zip(c, ((-1.18, -1.8), (1.18, -1.8), (-1.18, 1.8), (1.18, 1.8))): q = V((e.x + x, y, e.z - 4.2)); d = e - q; o.location = (q + e) / 2; o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); o.scale = (1, 1, d.length)
    return tilt, pans
def s_scl():
    meadow((-26, 26), (-16, 220), tufts=900, keep=lambda x, y: abs(x) < 4.4 and abs(y) < 2.6, near=(-13.5, 0, 5.0, .9)); forest(26, 60); tilt, pans = scale(); k = sherman(); B = Balloon()
    for q, p in ((k["root"], pans[0]), (B.root, pans[1])): q.parent = p; q.location = (0, 0, .07); q.rotation_euler = (0, 0, R(-64)); q.scale = (.74,) * 3
    def an(i):
        a = i / 12; u = max(0, a - .45); th = 25.5 * (1 - math.exp(-u * 5.0) * math.cos(u * 6.5)) if a > .45 else 1.2 * math.sin(a * 7); th = min(th, 26.0 + .5 * math.sin(a * 5) * math.exp(-u)); hit = max(0, a - .72); tilt(th - 1.1 * math.exp(-hit * 4) * abs(math.sin(hit * 13)) * (hit > 0)); B.set(1, (1.8 * math.sin(hit * 11) * math.exp(-hit * 1.0) if hit else 0) + .45 * math.sin(a * 5), .3, a * 4); bpy.context.view_layer.update(); W = lambda p, v: p.matrix_world @ V(v); return dict(a=dict(pl=W(pans[0], (0, -1.9, 0)), pr=W(pans[1], (0, -1.9, 0)), real=W(k["root"], (1.2, -1.3, 1.4)), bal=W(B.root, (.85, -1.22, 1.3)), trk=W(k["root"], (-.5, -1.5, .4)), top=W(pans[1], (0, 0, 2.3))))
    return shot(((.9, -17.0, 3.7), (-.05, 0, 3.55), 33.5), {}, n=48, anim=an, sun=SUNF)
SUNF = tuple(V((.80, -.62, .62)).normalized())

# ---------------- 바람 넣기 ----------------
def pump(x, y, yaw=0):
    """바람 넣는 기계(개략): 바퀴 달린 틀·통·압력계"""
    b = set(bpy.data.objects); e = empty("pmp", (x, y, 0)); box("fr", (0, 0, .30), (1.0, .56, .08), "steel", e); cyl("tk", (-.08, 0, .58), .23, .92, "boxr", "X", e, 20); [torus("bnd", (q, 0, .58), .235, .018, "steel", e, (0, R(90), 0)) for q in (-.35, .18)]; box("mt", (-.10, 0, .93), (.42, .30, .26), "leo", e, bevel=.03); [box("fin", (-.26 + i * .08, 0, 1.08), (.03, .28, .06), "steel", e, bevel=0) for i in range(5)]; cyl("gg", (.24, -.18, .92), .11, .05, "cream", "Y", e, 16); torus("gr", (.24, -.20, .92), .11, .018, "brass", e, (R(90), 0, 0)); nd = box("nd", (.24, -.215, .95), (.015, .01, .09), "boxr", e, bevel=0)
    for q in (-.34, .34):
        for s in (-1, 1): cyl("wh", (q, s * .32, .17), .17, .09, "rub", "Y", e, 16); cyl("wc", (q, s * .37, .17), .07, .03, "steel", "Y", e, 10)
    e.rotation_euler[2] = R(yaw); return e, nd
def s_inf():
    meadow((-26, 26), (-14, 220), tufts=900, keep=keepz, near=NEAR); forest(); B = Balloon(); st = [[]]; e, nd = pump(3.35, -2.75, 22); hose = [(2.95, -2.62, .62), (2.5, -2.35, .22), (2.05, -2.25, .08), (1.5, -2.10, .10), (1.05, -1.75, .22), (.9, -1.42, .42)]
    def an(i):
        clear(st[0]); hide_cached(); o0 = set(bpy.data.objects); a = i / 12; u = .02 + .98 * float(np.clip((a - .15) / 3.2, 0, 1)) ** .92; pul = .5 + .5 * math.sin(a * 14); puff = max(0, a - 3.35)
        B.set(u, (.5 * math.sin(a * 11) * (1 - u) * u * 2 + 1.1 * math.sin(puff * 12) * math.exp(-puff * 3) * (puff > 0)), .25, a * 6); nd.rotation_euler[1] = R(-60 + 120 * u + 6 * math.sin(a * 30)); e.location.z = .012 * math.sin(a * 60); h_ = [(x, y + .05 * math.sin(a * 8 + j), z + (.03 * math.sin(a * 14 - j * 1.4) if 0 < j < 5 else 0)) for j, (x, y, z) in enumerate(hose)]; h_[-1] = (.9, -1.38, .10 + .35 * u); LB.tube("hos", LB_smooth(h_), .045, "mustard", None)
        k = pose(pel=(-.06, 0, .86), chest=(20 + 3 * pul, 0, 0), head=(-10, 0, 24), hl=(.40, .16, .92), hr=(.40, -.16, .92), el=(-.3, .9, -.6), er=(-.3, -.9, -.6), gl=(1, 0, -.3), gr=(1, 0, -.3)); person("op", k, GI, ("belt",), T3(4.15, -3.35, float(gh(4.1, -3.3))) @ E(0, 0, 150), res=.013)
        up = float(sm(.45, .9, u)); k = pose(chest=(10 - 14 * up, 0, 0), head=(4 - 18 * up, 0, 0), hl=(.30, .24, .75 + .55 * up + .05 * math.sin(a * 9)), hr=(.30, -.24, .75 + .55 * up + .05 * math.sin(a * 9 + 2)), el=(-.4, .9, -.6), er=(-.4, -.9, -.6), gl=(1, 0, .4), gr=(1, 0, .4)); person("hp", k, GI, ("belt",), T3(-1.75, -2.45, float(gh(-1.7, -2.4))) @ E(0, 0, 74), res=.013)
        st[0] = [o for o in bpy.data.objects if o not in o0 and not o.get("keep_")]; return dict(a=dict(c=V((0, 0, 1.2 * u)), hose=V(h_[-1]), gg=V((3.4, -2.9, 1.0))))
    return shot(((5.2, -9.5, 3.3), (.5, 0, 1.15), 25), {}, n=48, anim=an, sun=SUNF)
def LB_smooth(P, n=5):
    P = [V(p) for p in P]; o = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for j in range(n): t = j / n; o.append(tuple(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return o + [tuple(P[-1])]

# ---------------- 하늘에서 본 들판(정찰 사진) ----------------
TKP = [((-3.0, 2.3), 62), ((3.0, -2.3), 74)]                                             # 풍선 전차 자리·방향
def trail(p, yaw, n=60, bend=.010, w=1.12, z=.03):
    """전차 뒤로 이어지는 궤도 자국 두 줄(판 자국까지)"""
    a = R(yaw + 180); x, y = p; x += 2.5 * math.cos(a); y += 2.5 * math.sin(a)
    for j in range(n):
        nx, ny = -math.sin(a), math.cos(a)
        for s in (-1, 1): box("tr", (x + nx * s * w, y + ny * s * w, z), (.30, .62, .05), "dirt2" if j % 2 else "dirt", None, (0, 0, a), 0)
        x += .30 * math.cos(a); y += .30 * math.sin(a); a += bend
def s_air(tr=False):
    def f():
        rn = random.Random(4); flat = lambda x, y: np.asarray(x) * 0 + (pn(x, y, 12) - .5) * .12; meadow((-26, 26), (-34, 40), flat, tufts=1500, nx=900, ny=900, seed=8, keep=lambda x, y: any(math.hypot(x - p[0], y - p[1]) < 3.4 for p, _ in TKP))
        for j in range(90): x = -8.3 + rn.uniform(-.8, .8) + .8 * math.sin(j * .09); y = -30 + j * .7; ball("lf", (x, y, .5 + rn.random() * .5), rn.uniform(.6, 1.25), rn.choice(("grass", "mead2")), None, (1, 1, .8), seg=10)
        for j in range(26): x, y = rn.choice(((rn.uniform(4.5, 11), rn.uniform(5.5, 15)), (rn.uniform(-7.5, -4.6), rn.uniform(-9, -6)), (rn.uniform(-3, 8), rn.uniform(-18, -13)))); q = rn.uniform(.9, 1.7); [ball("lf", (x + rn.uniform(-.7, .7) * q, y + rn.uniform(-.7, .7) * q, q * rn.uniform(.8, 1.7)), q * rn.uniform(.5, .8), "grass" if v % 2 else "mead2", None, (1, 1, .85), seg=10) for v in range(6)]
        P = [(x, -11.2 + 1.6 * math.sin(x * .13) + .1 * x) for x in np.linspace(-26, 26, 90)]; link("rd", [(x, y + s * .95, .10) for x, y in P for s in (-1, 1)], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(89)], "hay"); [link("rt", [(x, y + o + s * .16, .13) for x, y in P for s in (-1, 1)], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(89)], "dirt") for o in (-.5, .5)]
        for p, yaw in TKP: B = Balloon(res=.034); B.root.location = (*p, .02); B.root.rotation_euler[2] = R(yaw); B.set(1, .1, .2); tr and trail(p, yaw)
        q = lambda p, yaw, d: V((p[0] - d * math.cos(R(yaw)), p[1] - d * math.sin(R(yaw)), 0)); return shot(((1.5, -7.5, 42), (.6, .6, 0), 49), dict(t0=(*TKP[0][0], 1), t1=(*TKP[1][0], 1), b0=q(*TKP[0], 5.4), b1=q(*TKP[1], 5.4)), sun=tuple(V((.75, -.35, .52)).normalized()))
    return f

# ---------------- 불도저가 가짜 궤도 자국을 낸다 ----------------
def dozer():
    """1940년대 무한궤도 불도저(개략): 앞날·줄 달린 틀·긴 보닛·격자·배기관·열린 운전석. +X가 앞"""
    r = empty("dz", (0, 0, 0)); c = "mustard"; roll = track("dz", r, 3.3, .95, 4, .24, body=c)
    b = empty("dzb", (0, 0, 0)); b.parent = r; box("fr", (0, 0, .62), (2.7, 1.0, .30), "rub", b); prof("hd", [(-.10, .80), (-.10, 1.42), (1.35, 1.36), (1.42, 1.22), (1.42, .72)], 0, .86, c, b); box("gr", (1.45, 0, 1.0), (.06, .74, .62), "steel", b, bevel=.01); [box("gs", (1.49, 0, .76 + i * .10), (.03, .66, .035), "rub", b, bevel=0) for i in range(6)]; [box("hl", (.30 + i * .22, s * .44, 1.12), (.12, .03, .30), "rub", b, bevel=0) for i in range(4) for s in (-1, 1)]
    cyl("ex", (.75, .16, 1.72), .055, .62, "steel", "Z", b, 12); cyl("ex2", (.75, .16, 1.60), .10, .30, "rub", "Z", b, 14); cyl("cap", (1.10, 0, 1.44), .08, .08, "steel", "Z", b, 12); box("fl", (-.62, 0, .80), (1.05, 1.2, .08), "steel", b); box("st", (-.85, 0, 1.02), (.50, .80, .16), "boot", b, bevel=.04); box("stb", (-1.12, 0, 1.32), (.12, .80, .50), "boot", b, (0, R(-8), 0), .04); box("tk", (-1.42, 0, 1.12), (.36, 1.1, .62), c, b, bevel=.06); [box("fn", (-.45, s * .93, 1.16), (1.75, .50, .05), c, b, bevel=.01) for s in (-1, 1)]
    for y in (-.12, .12): rod("lv", (-.18, y, .85), (-.26, y, 1.32), .022, "steel", b); ball("lvb", (-.26, y, 1.34), .04, "rub", b)
    bl = empty("bl", (2.05, 0, .72)); bl.parent = b; P = [(.10 + .20 * math.cos(a) * -1 + .18, -.42 + i * .105) for i, a in enumerate(np.linspace(-1.1, 1.1, 9))]; prof("bld", P + [(x + .07, z) for x, z in P[::-1]], 0, 2.75, c, bl); box("edge", (.24, 0, -.44), (.10, 2.75, .10), "steel", bl, bevel=0); [box("rb", (.02, y, -.02), (.10, .09, .78), "steel", bl, bevel=0) for y in (-1.0, 0, 1.0)]
    for s in (-1, 1): rod("arm", (-.4, s * 1.36, .55), (2.05, s * 1.30, .42), .075, c, b); rod("bar", (.2, s * 1.36, .56), (2.0, s * 1.2, .98), .045, "steel", b); rod("mast", (1.55, s * .34, .7), (1.62, s * .26, 1.75), .045, "steel", b)
    rod("mt", (1.62, -.28, 1.75), (1.62, .28, 1.75), .06, "steel", b); rod("cb", (1.62, 0, 1.75), (2.05, 0, 1.05), .018, "rub", b); return dict(root=r, body=b, roll=roll, blade=bl)
def s_doz():
    F_ = lambda x, y: gh(x, y) * .35; meadow((-34, 22), (-16, 220), F_, tufts=900, nx=1000, keep=lambda x, y: abs(y) < 2.0 and x < 3.4 or keepz(x, y), near=(-8.4, -7.5, 11.0, 1.7)); forest(32, 80, (-34, 60)); B = Balloon(); B.root.location = (1.2, 0, 0); k = dozer(); k["root"].rotation_euler[2] = math.pi; k["blade"].location.z += .42
    dr = person("drv", pose(pel=(0, 0, .12), hip=(-4, 0, 0), chest=(6, 0, 0), head=(2, 0, -26), hl=(.42, .12, .40), hr=(.42, -.12, .40), el=(-.4, .8, -.8), er=(-.4, -.8, -.8), gl=(1, 0, .1), gr=(1, 0, .1), fl=(.50, .13, -.2), fr=(.50, -.13, -.2), kl=(.4, .1, 1), kr=(.4, -.1, 1)), dict(GI, anchor="pel", size=.95), ("belt",), T3(0, 0, 0), res=.013); par = empty("dvp", (-.80, 0, 1.06)); par.parent = k["body"]
    for o in dr["obj"]: q = o.matrix_world.copy(); o.parent = par; o.matrix_parent_inverse = Matrix.Identity(4); o.matrix_local = q
    pl = []; x = -1.7
    while x > -24: pl.append((x, [box("tm", (x, s * .95, float(F_(x, 0)) + .012), (.13, .62, .07), "dirt2", None, bevel=0) for s in (-1, 1)] + [box("tg", (x - .11, s * .95, float(F_(x, 0)) + .004), (.12, .66, .05), "dirt", None, bevel=0) for s in (-1, 1)] + [ball("cl", (x + .1 * math.sin(x * 40), s * (1.33 + .06 * math.sin(x * 23)), .02), .07 + .03 * math.sin(x * 31), "dirt2", None, (1.3, 1, .7), seg=6) for s in (-1, 1)])); x -= .24
    def an(i):
        a = i / 12; d = 1.35 * a; X = -3.6 - d; k["root"].location = (X, 0, .02); k["roll"](d); k["body"].rotation_euler[1] = R(.9) * math.sin(a * 13); k["body"].location.z = .018 * math.sin(a * 26); B.set(1, .35 * math.sin(a * 4) + .2 * math.sin(a * 26), .25, a * 3)
        for x, os_ in pl:
            for o in os_: o.hide_render = x < X + .9
        for o in bpy.context.scene.objects: pass
        return dict(a=dict(dz=V((X, 0, 1.4)), ex=V((X - .75, -.16, 2.05)), bk=V((X + 1.5, 0, .1)), tr=V((-3.4, -.95, .05)), bal=V((1.0, -1.2, 1.6))))
    return shot(((-11.2, -8.6, 5.0), (-3.7, -.2, .55), 26), {}, n=36, anim=an, sun=tuple(V((.62, -.62, .60)).normalized()))

# ---------------- 소리 차 ----------------
def horn(par, p, L_=1.0, r=.48, tilt=0):
    e = empty("hn", p); e.parent = par; e.rotation_euler = (0, R(tilt), math.pi); lathe("hnb", [(0, .13), (L_ * .30, .15), (L_ * .55, .22), (L_ * .80, .34), (L_, r)], "steel", e, 24, caps=False); lathe("hni", [(L_ * .25, .08), (L_ * .55, .19), (L_ * .80, .31), (L_ - .01, r - .03)], "rub", e, 24, caps=False); torus("hnr", (L_, 0, 0), r, .035, "brass", e, (0, R(90), 0)); cyl("drv", (-.12, 0, 0), .19, .28, "boxr", "X", e, 18); cyl("thr", (L_ * .30, 0, 0), .07, .05, "brass", "X", e, 12); return e
def s_spk():
    meadow((-30, 26), (-14, 220), tufts=900, keep=lambda x, y: abs(x) < 4 and abs(y) < 1.9, near=(-8.2, -3.5, 7.5, 1.4)); forest(26, 60); b = empty("tb", (0, 0, 0)); c = "m41"
    box("ch", (0, 0, .72), (5.6, .95, .18), "rub", b); prof("cab", [(1.05, .85), (1.05, 1.95), (1.25, 2.30), (1.95, 2.30), (2.20, 1.62), (2.20, .85)], 0, 1.72, c, b); prof("hood", [(2.18, .85), (2.18, 1.58), (3.18, 1.45), (3.24, 1.30), (3.24, .85)], 0, 1.18, c, b); [box("gs", (3.27, -.42 + i * .12, 1.10), (.04, .05, .48), "rub", b, bevel=0) for i in range(8)]; box("bmp", (3.46, 0, .68), (.12, 1.9, .16), "steel", b)
    for s in (-1, 1):
        box("win", (1.58, s * .87, 1.86), (.56, .03, .42), "glass", b, bevel=0); box("wfr", (1.58, s * .865, 1.62), (.70, .035, .05), "rub", b, bevel=0); box("dh", (1.25, s * .88, 1.42), (.14, .04, .05), "steel", b, bevel=0); prof("fnd", [(2.15, .80), (2.30, 1.16), (3.05, 1.18), (3.30, .86), (3.18, .82), (2.98, 1.05), (2.38, 1.04), (2.30, .80)], s * .82, .44, c, b); ball("lp", (3.22, s * .66, 1.28), .13, "lampo", b); box("stp", (1.5, s * .95, .62), (.9, .26, .06), "steel", b, bevel=0)
        for x in (2.68, -.95, -2.05):
            cyl("tir", (x, s * .86, .46), .46, .30, "rub", "Y", b, 24); cyl("rm", (x, s * 1.00, .46), .25, .06, c, "Y", b, 18); cyl("hb", (x, s * 1.04, .46), .09, .06, "steel", "Y", b, 8); [box("tg", (x + .455 * math.cos(q * .449), s * .86, .46 + .455 * math.sin(q * .449)), (.07, .30, .05), "rub", b, (0, -q * .449 + R(90), 0), 0) for q in range(14)]; [cyl("nt", (x + .16 * math.cos(q * 1.257), s * 1.035, .46 + .16 * math.sin(q * 1.257)), .025, .03, "steel", "Y", b, 6) for q in range(5)]
    box("wsh", (2.115, 0, 1.92), (.04, 1.45, .44), "glass", b, (0, R(-20), 0), 0); box("bed", (-1.0, 0, 1.02), (3.7, 1.9, .14), "wood", b); [box("sd", (-1.0, s * .95, 1.32), (3.7, .06, .12), "wood", b, bevel=.01) for s in (-1, 1)]; [box("sp", (-2.7 + i * .85, s * .97, 1.24), (.08, .08, .56), "steel", b, bevel=0) for i in range(5) for s in (-1, 1)]
    box("amp", (.35, 0, 1.50), (.62, 1.3, .84), "leo", b, bevel=.03); [cyl("kn", (.02, -.45 + i * .18, 1.72), .05, .05, "brass", "X", b, 10) for i in range(6)]; gn = box("gen", (-.45, .35, 1.36), (.62, .62, .5), "boxr", b, bevel=.04)
    fr = empty("fr", (-1.75, 0, 1.1)); fr.parent = b; [rod("ps", (x, y, 0), (x, y, 2.0), .05, "steel", fr) for x in (-.05,) for y in (-.88, .88)]; [rod("pc", (-.05, -.88, z), (-.05, .88, z), .045, "steel", fr) for z in (.10, 1.0, 1.95)]; hs = [horn(fr, (.18, y, z), 1.0, .43, 6) for y in (-.46, .46) for z in (.55, 1.48)]; tube("wr", [(.1, -.5, 1.9), (-.2, -.72, 1.75), (-1.0, -.75, 1.45), (-1.5, -.5, 2.0)], .03, "rub", b)
    person("sg", pose(chest=(4, 0, 0), head=(0, 0, 10), hl=(.30, .16, 1.15), hr=(.26, -.18, 1.10), el=(-.3, .9, -.6), er=(-.3, -.9, -.6), gl=(1, 0, .2), gr=(1, 0, .2)), dict(GI, hat="cap", hatc="uni2"), ("belt",), T3(-.35, -1.75, 0) @ E(0, 0, 70), res=.013); b.rotation_euler[2] = 0
    def an(i): w = 6.2832 * i / 12; b.location.z = .012 * math.sin(w * 2); [setattr(h, "scale", (1 + .05 * math.sin(w * 2 + j), 1 + .045 * math.sin(w * 2 + j), 1 + .045 * math.sin(w * 2 + j))) for j, h in enumerate(hs)]; bpy.context.view_layer.update(); return dict(a=dict(h=fr.matrix_world @ V((-.9, -.46, 1.02)), amp=V((.35, -.7, 1.6)), c=V((-.3, 0, 1.3))))
    return shot(((-6.6, -8.6, 2.1), (-.35, 0, 1.75), 27), {}, n=12, anim=an, sun=tuple(V((.72, -.62, .60)).normalized()))
def s_ear():
    H = lambda x, y: gh(x, y) + 1.5 * np.exp(-((np.asarray(x) - .4) / 4.2) ** 2 - ((np.asarray(y)) / 3.4) ** 2) - 5.5 * sm(3, 16, np.asarray(y)) + 7.5 * sm(26, 52, np.asarray(y)) * (.6 + .5 * np.sin(np.asarray(x) * .06 + 1))
    meadow((-60, 60), (-9, 260), H, tufts=700, tall=.8, keep=lambda x, y: math.hypot(x, y) < 1.1, near=(-4.2, -.9, 2.2, 1.1)); forest(18, 40, (-34, 34), 4, (2.6, 4.4), H); forest(46, 70, (-60, 60), 5, (3, 6), H); z = float(H(0, 0)); st = [[]]
    for i in range(5): x = -2.6 + i * 1.25; zz = float(H(x, 1.3)); rod("ps", (x, 1.3, zz - .1), (x + .05 * math.sin(i * 3), 1.32, zz + 1.02), .055, "wood")
    for q in (.42, .78): tube("wr", LB_smooth([(-2.6 + i * 1.25 / 2, 1.3, float(H(-2.6 + i * .625, 1.3)) + q + (0 if i % 2 == 0 else -.06)) for i in range(9)], 3), .016, "steel", None)
    COAT = dict(top="blanket", bot="blanket", boot="boot", hat="helm", hatc="wallm", hand="glove", hem=.10)
    def an(i):
        clear(st[0]); hide_cached(); o0 = set(bpy.data.objects); a = i / 12; q = float(sm(.55, .85, a)); lean = q * (1 + .12 * math.sin(max(0, a - .8) * 8) * math.exp(-max(0, a - .8) * 3)); up = float(sm(.95, 1.25, a)); br = .012 * math.sin(a * 4)
        k = pose(pel=(0, 0, .93 + br * .4), chest=(2 + 5 * lean, 0, 10 * lean), head=(2, 6 * lean, 62 * lean), hl=(.30 - .16 * up, .20 + .14 * up, 1.02 + .50 * up + br), hr=(.30, -.18, 1.00 + br), el=(-.3, .9, -.5), er=(-.3, -.9, -.5), gl=(1 - .7 * up, 0, .2 + .8 * up), gr=(1, 0, .1)); p = person("st", k, COAT, ("belt",), T3(0, 0, z) @ E(0, 0, -118), res=.010); h = p["hr"]; h = h.translation if isinstance(h, Matrix) else V(h); [cyl("bn", tuple(h + V((s * .055, -.05, .06))), .042, .20, "rub", "Y", None, 14) for s in (-1, 1)]; [cyl("bl", tuple(h + V((s * .055, -.155, .06))), .036, .02, "glass", "Y", None, 14) for s in (-1, 1)]; cyl("bb", tuple(h + V((0, -.03, .06))), .02, .10, "steel", "X", None, 8)
        st[0] = [o for o in bpy.data.objects if o not in o0 and not o.get("keep_")]; return dict(a=dict(hd=V((0, 0, z + 1.45)), src=V((60, 160, 3)), c=V((0, 0, z + .9))))
    return shot(((-1.0, -4.9, z + 1.35), (.0, 0, z + .98), 30), {}, n=24, anim=an, sun=tuple(V((.80, -.55, .55)).normalized()))

# ---------------- 강가(개략): 왼쪽 가짜 행렬, 오른쪽에서 배가 건넌다 ----------------
def s_riv():
    yc = lambda x: 5.0 + 1.6 * np.sin(np.asarray(x) * .10 + .4); HW = 4.6
    def H(x, y): x, y = np.asarray(x, float), np.asarray(y, float); d = np.abs(y - yc(x)); return -1.0 + 1.0 * sm(HW - .3, HW + 1.0, d) + .25 * sm(HW + 1, HW + 6, d) + (pn(x, y, 12) - .5) * .35 * sm(HW, HW + 4, d) + 2.4 * np.exp(-((x + 5.6) / 3.0) ** 2 - ((y - 14.6) / 2.4) ** 2)
    meadow((-90, 90), (-22, 190), H, tufts=900, nx=1500, ny=800, tall=.8, keep=lambda x, y: abs(y - yc(x)) < HW + .4); rn = random.Random(3)
    for j in range(110):
        x, y = rn.uniform(-26, 26), rn.uniform(17.5, 50) if j % 5 else rn.uniform(-14, -9.5)
        if abs(x) < 10 and y < 0: continue
        q = rn.uniform(2.2, 3.8); z = float(H(x, y)); rod("tk", (x, y, z), (x, y, z + q * .5), .10, "wood"); [cyl("con", (x, y, z + q * (.36 + .22 * v)), q * (.27 - .05 * v), q * .34, "grass", "Z", None, 8, .02) for v in range(3)]
    nx, ny = 150, 50; gx, gy = np.meshgrid(np.linspace(-34, 34, nx), np.linspace(-6, 17, ny), indexing="ij"); wt = link("wat", np.stack([gx, gy, gx * 0 - .34], -1).reshape(-1, 3).tolist(), [(i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1) for i in range(nx - 1) for j in range(ny - 1)], "wat", smooth=True)
    B = Balloon(res=.05); B.set(1, 0, .2); src = [o for o, _ in B.o.values()]; roots = [B.root]; B.root.scale = (.62,) * 3
    spots_ = [(-5.0, -2.3), (-1.9, -2.7), (-5.1, -5.4), (-2.0, -5.8), (-5.2, -8.5), (-2.1, -8.9)]
    for j in range(5):
        r = empty("bc", (0, 0, 0)); r.scale = (.62,) * 3; roots.append(r)
        for o in src: q = bpy.data.objects.new(o.name + str(j), o.data); bpy.context.collection.objects.link(q); q.parent = r
    for r, (x, y) in zip(roots, spots_): r.location = (x, y, float(H(x, y)) - .02); r.rotation_euler[2] = R(76)
    z0 = float(H(-5.6, 14.2)); W_ = dict(top="blanket", bot="blanket", boot="boot", hat="helm", hatc="wallm", hand="glove", hem=.10, size=1.35); p = person("ob", pose(chest=(6, 0, 0), hl=(.30, .10, 1.42), hr=(.30, -.10, 1.42), el=(-.2, .9, -.4), er=(-.2, -.9, -.4), gl=(1, 0, .2), gr=(1, 0, .2)), W_, ("belt",), T3(-5.6, 14.0, z0) @ E(0, 0, -88), res=.014); hd = V((-5.6, 14.0, z0 + 1.95)); [cyl("bn", (hd.x + s * .10, hd.y - .42, hd.z - .05), .085, .42, "rub", "Y", None, 14) for s in (-1, 1)]; [cyl("bl", (hd.x + s * .10, hd.y - .64, hd.z - .05), .07, .02, "lampo", "Y", None, 14) for s in (-1, 1)]
    boats = []
    for j, (x, y0) in enumerate(((2.4, 1.5), (5.9, .7), (4.3, -1.6))):
        e = empty("bo", (0, 0, 0)); e.scale = (1.55,) * 3; lo = [(-1.35, -.52), (1.0, -.52), (1.75, 0), (1.0, .52), (-1.35, .52)]; loft("hl", [(a * .92, b * .72) for a, b in lo], -.18, lo, .34, "m41", e); loft("in", [(a * .84, b * .80) for a, b in lo], .345, [(a * .88, b * .84) for a, b in lo], .35, "rub", e); torus("fd", (0, 0, 0), .01, .001, "rub", e)
        for q, (a, s) in enumerate(((-.95, -.24), (-.95, .24), (-.25, -.24), (-.25, .24), (.45, 0))):
            k = pose(pel=(0, 0, .30), chest=(14, 0, 0), hl=(.36, .20, .72), hr=(.36, -.20, .72)); m2 = cached(("bs", 0), T3(200, 0, 0), lambda: person("bs", k, dict(GI, size=.62, anchor="pel"), ("vest",), None, res=.014))
            for o, M0 in PPC["bs"]: d = bpy.data.objects.new("c", o.data); bpy.context.collection.objects.link(d); d.parent = e; d.matrix_local = T3(a, s, .08) @ M0
        boats.append((e, x, y0, j))
    def an(i):
        a = i / 12; hide_cached(); v = np.stack([gx, gy, -.34 + .055 * np.sin(gx * 2.3 + a * 3.1 + np.sin(gy * 1.1)) + .05 * np.sin(gy * 3.1 - a * 4 + gx * .8) + .05 * np.sin(gx * 5.1 + gy * 1.7 - a * 5)], -1).reshape(-1); wt.data.vertices.foreach_set("co", v); wt.data.update(); q = {}
        for e, x, y0, j in boats: y = y0 + 1.75 * a; e.location = (x + .25 * math.sin(a + j), y, -.26 + .05 * math.sin(a * 5 + j) + max(0, float(H(x, y)) + .25)); e.rotation_euler = (.04 * math.sin(a * 4 + j), .05 * math.sin(a * 5 + j * 2), R(90) + .05 * math.sin(a * 2 + j)); q[f"bo{j}"] = V((x, y - 1.3, -.2))
        for j, r in enumerate(roots): r.rotation_euler[0] = .02 * math.sin(a * 5 + j)
        return dict(a=dict(q, ob=hd, d0=V((-6.6, -1.0, .8)), dm=V((-5.0, -4.6, 1.0)), c=V((0, 0, 0))))
    return shot(((.2, -21.5, 17.0), (-.3, 2.7, 0), 30), {}, n=48, anim=an, sun=tuple(V((.80, -.45, .62)).normalized()))
class _P(dict):
    def __getitem__(s, k): from assets_px_people import _PC; return _PC[(k, 0)][1]
PPC = _P()

# ---------------- 요즘 풍선 전차(특정 모델 아님) ----------------
def s_mod():
    meadow((-26, 26), (-14, 220), tufts=900, keep=keepz, near=NEAR); forest(); ropes(); B = Balloon(True)
    def an(i): w = 6.2832 * i / 24; B.set(1, .5 * math.sin(w) + .2 * math.sin(2 * w), .22, w); return dict(a=dict(eng=V((-2.0, -.9, 1.5)), eng2=V((-2.3, 0, 1.9)), whl=V((-.0, -1.45, .45)), gun=V((2.2, 0, 1.9)), top=V((-.2, 0, 2.2))))
    return shot(((6.6, -9.2, 2.3), (.55, 0, 1.45), 26), {}, n=24, anim=an, sun=SUNF)
SHOTS = dict(lift=s_lift, alone=s_alone, real=s_real, scl=s_scl, inf=s_inf, airA=s_air(False), airB=s_air(True), doz=s_doz, spk=s_spk, ear=s_ear, riv=s_riv, mod=s_mod)
if __name__ == "__main__": main(SHOTS)
