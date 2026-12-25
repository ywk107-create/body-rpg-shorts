"""3D 사람 부품: 자세(관절 위치)·옷·장구를 인자로 받아 옷 주름까지 있는 몸을 만든다. 표식·계급·부대 마크 없음.
몸 = 부드럽게 이어 붙인 부피(SDF)를 numpy로 계산해 메시로 바꾼 것(surface nets). 옷 조각마다 물체가 달라 부품 외곽선이 산다.
  pose(...)    기본 서 있는 자세(앞 = +X, 왼쪽 = +Y, 키 1.75m)에서 바꿀 것만 적는다. 손·발은 목표 위치(팔꿈치·무릎은 자동 계산)
  walk(φ)      걷기 한 주기 φ 0~1(발 뒤꿈치 딛기→밀기→들기, 골반 흔들림, 팔 반대로)
  person(이름, pose, wear, gear, M)   M=놓을 자리 행렬.  반환: 손·머리 위치
  run(SHOTS, 샷들, 폴더)   샷 함수가 dict(cam, a, n=장수, anim=fn(i))를 돌려주면 연속 장면을 한 번에 렌더(_lit·_alb·_oid)
재질 색은 px_ppl.PM + px_look.MATC 이름"""
import sys, os, json, math, random, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Vector as V, Matrix, Euler
import px_bpy as P
import assets_bpy as A
import assets_px_scene as S
from assets_bpy import box, cyl, empty, mat
from px_ppl import PM
R = math.radians
S.M.update({k: c for k, (c, _) in PM.items()}); m = S.m
SUN = V((1.0, -.75, .55)).normalized()

# ---------------- 부피 계산 ----------------
_T = np.random.default_rng(3).random((32, 32, 32)).astype(np.float32)
_T3 = np.pad(_T, ((0, 1),) * 3, mode="wrap").ravel()
def vn(p):
    p = np.asarray(p); i = np.floor(p); f = (p - i).astype(np.float32); f = f * f * (3 - 2 * f); j = i.astype(np.int32) & 31; k = (j[..., 0] * 33 + j[..., 1]) * 33 + j[..., 2]; x, y, z = f[..., 0], f[..., 1], f[..., 2]; g = lambda o: _T3.take(k + o)
    def zl(o): a = g(o); return a + (g(o + 1) - a) * z
    def yl(o): a = zl(o); return a + (zl(o + 33) - a) * y
    a = yl(0); return a + (yl(1089) - a) * x
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def cone(p, a, b, r0, r1):
    a, b = np.array(a, float), np.array(b, float); ba = b - a; t = np.clip(((p - a) @ ba) / max(1e-9, ba @ ba), 0, 1); q = p - a - t[..., None] * ba; return np.sqrt(np.einsum('...i,...i->...', q, q)) - (r0 + (r1 - r0) * t)
def ell(p, M, r):
    q = loc(p, M) / np.array(r); k = np.linalg.norm(q, axis=-1); return (k - 1) * min(r)
def rbox(p, M, h, r): q = np.abs(loc(p, M)) - (np.array(h) - r); return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r
def loc(p, M): I = np.array(M.inverted()); return p @ I[:3, :3].T + I[:3, 3]
def fold(p, a, b, amp, at=1.0, wd=.10, seed=0.0, ph=0.0, base=.35):
    """뼈 a→b를 감싸는 옷 주름: 관절(at=0~1 자리) 근처에 몰리고 비스듬히 감긴다"""
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); d = d / L; u = np.cross(d, (0, 1, 0) if abs(d[1]) < .8 else (1, 0, 0)); u /= np.linalg.norm(u); w = np.cross(d, u); q = p - a; s = q @ d; x = q @ u; y = q @ w
    n = vn(np.stack([(s + .5 * x + .25 * y) / .040 + ph, x / .10 + 7 + seed, y / .10 + 3], -1)); r = (1 - np.abs(2 * n - 1)) ** 2; near = np.exp(-((s - at * L) / wd) ** 2)
    return amp * r * (base + near)

def nets(name, f, lo, hi, c, res=.011):
    """f(p)<0 인 부피를 메시로(surface nets)"""
    lo, hi = np.array(lo) - res * 2, np.array(hi) + res * 2; n = np.ceil((hi - lo) / res).astype(int) + 1; ax = [lo[i] + np.arange(n[i]) * res for i in range(3)]
    B = 5; c0 = [np.arange(0, n[i], B) for i in range(3)]; cc = np.stack(np.meshgrid(*[lo[i] + (c0[i] + (B - 1) / 2) * res for i in range(3)], indexing="ij"), -1).astype(np.float32); Fc = f(cc.reshape(-1, 3)).reshape(cc.shape[:3])
    F = np.repeat(np.repeat(np.repeat(np.where(Fc < 0, -1, 1).astype(np.float32), B, 0), B, 1), B, 2)[:n[0], :n[1], :n[2]]; near = np.repeat(np.repeat(np.repeat(np.abs(Fc) < B * res * .87 + .017, B, 0), B, 1), B, 2)[:n[0], :n[1], :n[2]]   # 표면 근처 칸만 촘촘히
    gi = np.nonzero(near)
    if not len(gi[0]): return None
    F[gi] = f(np.stack([ax[i][gi[i]] for i in range(3)], -1).astype(np.float32)); I = F < 0; C = [slice(None, -1), slice(1, None)]
    cnt = sum(I[C[a], C[b], C[c_]].astype(np.int8) for a in (0, 1) for b in (0, 1) for c_ in (0, 1)); act = (cnt > 0) & (cnt < 8)
    if not act.any(): return None
    ix = np.argwhere(act); idx = -np.ones(act.shape, int); idx[act] = np.arange(len(ix)); pos = np.zeros((len(ix), 3)); w = np.zeros(len(ix))
    for d in range(3):
        e = np.zeros(3, int); e[d] = 1; o1, o2 = [q for q in range(3) if q != d]
        for a in (0, 1):
            for b in (0, 1):
                q = ix.copy(); q[:, o1] += a; q[:, o2] += b; g0 = F[tuple(q.T)]; g1 = F[tuple((q + e).T)]; x = (g0 < 0) != (g1 < 0); t = np.where(x, g0 / np.where(x, g0 - g1, 1), 0); pt = q.astype(float); pt[:, d] += t; pos += pt * x[:, None]; w += x
    vs = lo + pos / w[:, None] * res; fs = []
    for d in range(3):
        o1, o2 = (d + 1) % 3, (d + 2) % 3; e = np.zeros(3, int); e[d] = 1; a = np.moveaxis(I, d, 0); x = a[:-1] != a[1:]; x = np.moveaxis(x, 0, d); q = np.argwhere(x); q = q[(q[:, o1] > 0) & (q[:, o2] > 0) & (q[:, o1] < n[o1] - 1) & (q[:, o2] < n[o2] - 1)]
        u, v = np.zeros(3, int), np.zeros(3, int); u[o1] = 1; v[o2] = 1; k = np.stack([idx[tuple((q - i * u - j * v).T)] for i, j in ((0, 0), (1, 0), (1, 1), (0, 1))], 1); s = I[tuple(q.T)]; k[~s] = k[~s][:, ::-1]; fs.append(k[:, ::1])
    fs = np.concatenate(fs); fs = fs[(fs >= 0).all(1)]; me = bpy.data.meshes.new(name); me.from_pydata(vs.tolist(), [], fs.tolist()); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); return add(name, me, c)
def add(name, me, *cs):
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    for c in cs: me.materials.append(m(c) if isinstance(c, str) else c)
    me.update(); return o
def mesh(name, vs, fs, c, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs], [], fs); me.polygons.foreach_set("use_smooth", [smooth] * len(me.polygons)); return add(name, me, c)
def rod(name, a, b, r, c, r2=None, verts=8):
    """a→b 막대(끝 굵기 r→r2). bpy.ops를 쓰면 부품마다 장면 전체를 다시 계산해 매우 느리므로 메시를 직접 만든다"""
    a, b = V(a), V(b); r2 = r if r2 is None else r2; d = b - a; d = d.normalized() if d.length > 1e-9 else V((0, 0, 1)); u = d.cross(V((0, 0, 1)) if abs(d.z) < .9 else V((1, 0, 0))).normalized(); w = d.cross(u); n = verts
    cs = [(math.cos(6.283185 * i / n), math.sin(6.283185 * i / n)) for i in range(n)]; vs = [p + (u * x + w * y) * q for p, q in ((a, r), (b, max(r2, 1e-5))) for x, y in cs]
    o = mesh(name, vs, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))], c); o.data.polygons.foreach_set("use_smooth", [True] * n + [False] * 2); return o
def bx(name, M, h, c, bevel=.006):
    """행렬 M 자리의 상자(h=반 크기, 모서리 깎기 bevel)"""
    e = min(bevel, min(h) * .45); hx, hy, hz = h
    if e <= 0:
        vs = [(x * hx, y * hy, z * hz) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]; o = mesh(name, vs, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], c)
    else:
        vs, ix = [], {}
        for x in (-1, 1):
            for y in (-1, 1):
                for z in (-1, 1):
                    for k in range(3): q = [x * (hx - e), y * (hy - e), z * (hz - e)]; q[k] = (x * hx, y * hy, z * hz)[k]; ix[x, y, z, k] = len(vs); vs.append(q)
        fs = []
        def quad(ps):                                                                    # 바깥을 보게 감는 방향을 맞춘다
            c_ = sum((V(vs[i]) for i in ps), V((0, 0, 0))) / len(ps); n_ = (V(vs[ps[1]]) - V(vs[ps[0]])).cross(V(vs[ps[2]]) - V(vs[ps[0]])); fs.append(tuple(ps) if n_.dot(c_) > 0 else tuple(ps[::-1]))
        for k in range(3):
            i, j = (k + 1) % 3, (k + 2) % 3
            def key(sk, si, sj, f): q = [0, 0, 0]; q[k], q[i], q[j] = sk, si, sj; return ix[q[0], q[1], q[2], f]
            for s_ in (-1, 1): quad([key(s_, *t, k) for t in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
            for si in (-1, 1):
                for sj in (-1, 1): quad([key(-1, si, sj, i), key(1, si, sj, i), key(1, si, sj, j), key(-1, si, sj, j)])
        for x in (-1, 1):
            for y in (-1, 1):
                for z in (-1, 1): quad([ix[x, y, z, k] for k in range(3)])
        o = mesh(name, vs, fs, c)
    o.matrix_world = M if isinstance(M, Matrix) else Matrix(M); return o

T3 = lambda *v: Matrix.Translation(V(v))
def E(rx=0, ry=0, rz=0): return Euler((R(rx), R(ry), R(rz))).to_matrix().to_4x4()
def pose(**k):
    """pel=골반 위치, hip=(앞으로 기울기°, 옆°, 비틀기°), chest=골반에 대한 상체, head=상체에 대한 머리(+ = 숙임). hl·hr=손, el·er=팔꿈치가 향할 쪽, fl·fr=발목, kl·kr=무릎이 향할 쪽, tl·tr=(발끝 내림°, 벌림°), gl·gr=손 방향, grip=주먹 0~1"""
    d = dict(pel=(0, 0, .93), hip=(0, 0, 0), chest=(3, 0, 0), head=(2, 0, 0), hl=(.05, .27, .84), hr=(.05, -.27, .84), el=(-1, .5, -.2), er=(-1, -.5, -.2), fl=(0, .11, .09), fr=(0, -.11, .09), kl=(1, .12, 0), kr=(1, -.12, 0), tl=(0, 8), tr=(0, 8), gl=(0, 0, -1), gr=(0, 0, -1), grip=.45); d.update(k); return d
def bend(a, b, l1, l2, pole):
    """두 마디 관절: a(어깨)→b(손) 사이의 팔꿈치 자리. 너무 멀면 b를 당긴다"""
    a, b = V(a), V(b); d = b - a; L = d.length; mx = (l1 + l2) * .996
    if L > mx: b = a + d * (mx / L); L = mx; d = b - a
    L = max(L, abs(l1 - l2) + .01); n = d.normalized(); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(0, l1 * l1 - x * x)); p = V(pole); p = (p - n * p.dot(n)); p = p.normalized() if p.length > 1e-6 else V((0, 0, 1)); return a + n * x + p * h, b
def walk(f, st=.36, lift=.13, lean=4, slope=0.0, arm=.30, load=0.0, hands=True):
    """걷기. st=반 보폭(m), slope=오르막 기울기(높이/거리), load=짐 무게감(0~1, 숙임)"""
    def foot(u):
        u %= 1
        if u < .60: q = u / .60; x = st * (1 - 2 * q); z = 0; tp = -20 * max(0, 1 - q / .18) + 38 * max(0, (q - .62) / .38) ** 1.4; z = .085 * max(0, (q - .62) / .38) ** 1.4
        else: q = (u - .60) / .40; e = q * q * (3 - 2 * q); x = st * (-1 + 2 * e); z = .085 * (1 - q) ** 2 + lift * math.sin(math.pi * min(1, q * 1.08)) ** 1.1 * (1 if q < .93 else .6); tp = 38 * (1 - q) ** 1.5 - 20 * q ** 2
        return (x, z + slope * x + .09, tp)
    a, b = foot(f), foot(f + .5); sw = math.cos(2 * math.pi * (f - .03)); bob = -.022 * math.cos(4 * math.pi * f) + (slope * .06); s2 = math.sin(2 * math.pi * f)
    k = dict(pel=(.015 + slope * .10, .018 * s2, .895 + bob), hip=(lean * .5 + load * 7, 3 * s2, -7 * sw), chest=(lean * .5 + load * 9 + slope * 14, -2 * s2, 13 * sw), head=(-lean - load * 11 - slope * 6, 0, -6 * sw), fl=(a[0], .095, a[1]), fr=(b[0], -.095, b[1]), tl=(a[2], 7), tr=(b[2], 7), kl=(1, .08, .2), kr=(1, -.08, .2))
    if hands: k.update(hl=(-arm * sw + .07, .27 - .03 * sw, .90 + .10 * max(0, -sw) + bob), hr=(arm * sw + .07, -.27 - .03 * sw, .90 + .10 * max(0, sw) + bob), el=(-1, .25, -.25), er=(-1, -.25, -.25), gl=(.35 - .3 * sw, 0, -1), gr=(.35 + .3 * sw, 0, -1))
    return pose(**k)

# ---------------- 몸 ----------------
SOLDIER = dict(top="uni", bot="uni2", boot="boot", hand="skin", hat="cap", hatc="uni2")
def person(name, k, w=None, gear=(), M=None, res=.011, wind=0.0, puff=0.0, cut=()):
    """w=옷 dict(top·bot·boot·hand·hat·hatc), hat: cap·helm·bucket·beanie·hair·jump(강하 헬멧). gear: belt·vest·pack(배낭)·daypack·harness(강하 멜빵)·goggle·scarf·chute(접힌 낙하산)·reserve. wind=주름 흐름(펄럭임), puff=두꺼운 옷"""
    if os.environ.get("MIL_DOLL", "1") != "0": import assets_px_doll; return assets_px_doll.doll(name, k, w, gear, M, res, puff, cut)   # 캐릭터형 사람(사용자 확정 2026-12-25)
    w = {**SOLDIER, **(w or {})}; M = M or Matrix.Identity(4); objs0 = set(bpy.data.objects); n_ = lambda *a: np.array(V(a[0] if len(a) == 1 else a))
    Mp = T3(*k["pel"]) @ E(k["hip"][1], k["hip"][0], k["hip"][2]); Mc = Mp @ T3(0, 0, .13) @ E(k["chest"][1], k["chest"][0], k["chest"][2]); Mh = Mc @ T3(.012, 0, .44) @ E(k["head"][1], k["head"][0], k["head"][2])
    hip = [Mp @ V((0, s * .088, -.015)) for s in (1, -1)]; sho = [Mc @ V((0, s * .185, .335)) for s in (1, -1)]
    kne, ank = zip(*[bend(hip[i], k["fl" if i == 0 else "fr"], .425, .425, k["kl" if i == 0 else "kr"]) for i in (0, 1)]); elb, wri = zip(*[bend(sho[i], k["hl" if i == 0 else "hr"], .285, .255, k["el" if i == 0 else "er"]) for i in (0, 1)])
    b = 1 + puff; pc = lambda *v: n_(Mc @ V(v)); pp = lambda *v: n_(Mp @ V(v))
    def torso(p, g=0.0):
        d = cone(p, pc(.012, .075, .20), pc(.012, -.075, .20), .118 * b + g, .118 * b + g); d = smin(d, cone(p, pc(.004, .058, .02), pc(.004, -.058, .02), .104 * b + g, .104 * b + g), .09); d = smin(d, cone(p, pc(-.008, .135, .335), pc(-.008, -.135, .335), .066 * b + g, .066 * b + g), .07); return smin(d, cone(p, pp(0, .062, .035), pp(0, -.062, .035), .116 * b + g, .116 * b + g), .07)
    def arms(p, g=0.0, sides=(0, 1)):
        d = 9.
        for i in sides:
            f = fold(p, sho[i], elb[i], .019 + .03 * puff, 1, .10, i * 3, wind) + fold(p, sho[i], elb[i], .011, 0, .08, i * 5 + 1, wind, 0); q = cone(p, n_(sho[i]), n_(elb[i]), .061 * b + g, .051 * b + g) - f; f2 = fold(p, elb[i], wri[i], .017, 0, .09, i * 2 + 9, wind) + fold(p, elb[i], wri[i], .011, 1, .06, i, wind, 0)
            d = np.minimum(d, smin(q, cone(p, n_(elb[i]), n_(elb[i].lerp(wri[i], .97)), .050 * b + g, .041 * b + g) - f2, .03))
        return d
    allp = [*hip, *sho, *kne, *ank, *elb, *wri, Mc @ V((0, 0, .5)), Mp @ V((0, 0, -.12)), Mc @ V((0, 0, .1))]
    def bb(ps, r): a = np.array([tuple(q) for q in ps]); return a.min(0) - r, a.max(0) + r
    # 바지
    def legs(p):
        d = smin(cone(p, pp(0, .055, -.01), pp(0, -.055, -.01), .122 * b, .122 * b), cone(p, pp(.0, 0, -.05), pp(0, 0, .05), .11, .11), .05)
        for i in (0, 1):
            f = fold(p, hip[i], kne[i], .020, 1, .13, i * 4 + 2, wind) + fold(p, hip[i], kne[i], .016, 0, .10, i * 4 + 5, wind, 0); f2 = fold(p, kne[i], ank[i], .019, .02, .10, i * 4 + 3, wind) + fold(p, kne[i], ank[i], .021, .78, .08, i + 6, wind, 0)
            q = smin(cone(p, n_(hip[i]), n_(kne[i]), .093, .068) - f, cone(p, n_(kne[i]), n_(kne[i].lerp(ank[i], w.get("cuff", .74))), .066, .067 if w.get("cuff", .74) < .8 else .058) - f2, .035); d = smin(d, q, .035)
        return d
    if "legs" not in cut: nets(name + "_leg", legs, *bb([*hip, *kne, *ank], .17), w["bot"], res)
    def jacket(p):
        d = torso(p); d = d - .012 * (1 - np.abs(2 * vn(loc(p, Mc) / np.array([.12, .10, .035]) + np.array([5, 5 + wind, 9])) - 1)) ** 2 * (np.clip((.16 - loc(p, Mc)[..., 2]) / .1, .15, 1)); q = loc(p, Mp); hem = cone(p, pp(0, .068, -.03), pp(0, -.068, -.03), .124 * b, .124 * b); d = smin(d, hem, .05); d = np.maximum(d, -(q[..., 2] + w.get("hem", .065)))
        d = smin(d, arms(p), .04); c = loc(p, Mc); nk = np.hypot(c[..., 0] - .004, c[..., 1]); col = np.maximum(np.abs(nk - .074) - .013, np.abs(c[..., 2] - .415 + .10 * c[..., 0]) - .036); return smin(d, col, .02)
    if "top" not in cut: nets(name + "_top", jacket, *bb([*sho, *elb, *wri, Mp @ V((0, 0, -.12)), Mc @ V((0, 0, .42))], .17), w["top"], res)
    # 앞섶·주머니·소매 끝
    if w.get("det", True) and "top" not in cut:
        for s in (1, -1):
            for z, nm in ((.235, "pk"),): 
                def pk(p, s=s, z=z): q = loc(p, Mc); return np.maximum(torso(p, .014), np.maximum(np.maximum(np.abs(q[..., 1] - s * .085) - .043, np.abs(q[..., 2] - z) - .048), .02 - q[..., 0]))
                nets(f"{name}_pk{s}", pk, *bb([Mc @ V((.1, s * .085, z))], .13), w["top"], .009)
            i = 0 if s > 0 else 1; tl = hip[i].lerp(kne[i], .56); d = (kne[i] - hip[i]).normalized(); fr = V((1, 0, 0)) if abs(d.x) < .8 else V((0, 0, 1)); side = V((0, s, 0)) @ Matrix.Identity(3); side = (side - d * side.dot(d)).normalized(); u = d.cross(side); Mx = Matrix((side, u, d)).transposed().to_4x4(); Mx.translation = tl + side * .072
            if "legs" not in cut and w.get("cargo", True): nets(f"{name}_cg{s}", lambda p, Mx=Mx: rbox(p, Mx, (.022, .062, .078), .014) - .004 * vn(p / .03), *bb([tl + side * .07], .12), w["bot"], .010)
        def plk(p): q = loc(p, Mc); return np.maximum(torso(p, .012), np.maximum(np.abs(q[..., 1]) - .012, .02 - q[..., 0]))
        nets(name + "_plk", plk, *bb([Mc @ V((.1, 0, .38)), Mp @ V((.1, 0, -.04))], .09), w["top"], .010)
    # 신발
    for i in (0, 1):
        tp, tn = k["tl" if i == 0 else "tr"]; s = 1 if i == 0 else -1; Ma = Matrix.Translation(ank[i]) @ E(0, 0, s * tn) @ E(0, tp, 0) @ T3(0, 0, -.09); g = lambda *v: n_(Ma @ V(v)); top = ank[i].lerp(kne[i], w.get("shaft", .36))
        def shoe(p): q = loc(p, Ma); d = cone(p, g(-.035, 0, .050), g(.125, s * .006, .040), .043, .040); d = smin(d, cone(p, g(-.01, 0, .07), g(.05, 0, .075), .044, .036), .03); d = smin(d, cone(p, n_(ank[i]), n_(top), .050, .058) - .004 * (np.sin(q[..., 2] / .011) > .3) * (q[..., 0] > .02), .03); return np.maximum(d, .018 - q[..., 2])
        if f"boot{i}" not in cut: nets(f"{name}_bt{i}", shoe, *bb([ank[i], top, Ma @ V((.13, 0, 0)), Ma @ V((-.05, 0, 0))], .08), w["boot"], .009); nets(f"{name}_sl{i}", lambda p: np.maximum(np.minimum(cone(p, g(-.035, 0, .012), g(-.034, 0, .012), .048, .048), smin(cone(p, g(-.035, 0, .012), g(.128, s * .006, .012), .044, .046), 9. + 0 * p[..., 0], .01)), np.abs(loc(p, Ma)[..., 2] - .010) - .012), *bb([Ma @ V((.13, 0, 0)), Ma @ V((-.05, 0, 0))], .07), w.get("sole", "gun"), .009)
    # 손
    out = {}
    for i in (0, 1):
        s = 1 if i == 0 else -1; f = V(k["gl" if i == 0 else "gr"]).normalized(); arm = (wri[i] - elb[i]).normalized(); z = f; y = V(k.get("pl" if i == 0 else "pr", (0, s, 0))); y = (y - z * y.dot(z)).normalized(); x = y.cross(z); Mw = Matrix((x, y, z)).transposed().to_4x4(); Mw.translation = wri[i] + arm * .008; g = lambda *v: n_(Mw @ V(v)); c = k["grip"] if not isinstance(k["grip"], tuple) else k["grip"][i]
        def hand(p):                                          # 손바닥은 -y 쪽, 손가락은 grip만큼 안으로 말림
            d = rbox(p, Mw @ T3(0, 0, .045), (.037, .015, .046), .014); d = smin(d, cone(p, g(0, 0, -.03), g(0, 0, .02), .026, .027), .02)
            for j in range(4):
                xx = -.029 + j * .0195; a0 = (xx, 0, .086); t1 = c * 1.25; a1 = (xx, -.034 * math.sin(t1), .086 + .034 * math.cos(t1)); t2 = c * 2.7; a2 = (xx, a1[1] - .034 * math.sin(t2), a1[2] + .034 * math.cos(t2)); d = np.minimum(d, np.minimum(cone(p, g(*a0), g(*a1), .0108, .0100), cone(p, g(*a1), g(*a2), .0100, .0085)))
            th = 1 if k.get("thumb", (1, 1))[i] else -1; return smin(d, np.minimum(cone(p, g(.030, -.004, .022), g(.056, -.018, .058), .014, .012), cone(p, g(.056, -.018, .058), g(.050 - .02 * c, -.030 - .01 * c, .088), .012, .009)), .012)
        if f"hand{i}" not in cut: nets(f"{name}_hd{i}", hand, *bb([wri[i], Mw @ V((0, 0, .1))], .075), w["hand"], .0055 if res < .012 else .008)
        out["hl" if i == 0 else "hr"] = M @ (Mw @ V((0, -.03, .075)))
    # 머리
    H = lambda *v: n_(Mh @ V(v)); hd = Mh @ T3(.012, 0, .165)
    def face(p):
        q = loc(p, hd); d = ell(p, hd @ T3(-.010, 0, .028), (.098, .077, .094)); d = smin(d, ell(p, hd @ T3(.020, 0, -.040), (.070, .056, .068)), .035); d = smin(d, cone(p, H(.076, 0, .105), H(.080, 0, .104), .022, .020), .02); d = smin(d, cone(p, H(.106, 0, .168), H(.122, 0, .143), .0085, .0125), .010); d = smin(d, cone(p, H(.096, .030, .186), H(.096, -.030, .186), .010, .010), .02)
        d = smin(d, cone(p, H(.088, .018, .118), H(.088, -.018, .118), .009, .009), .008); sy = np.abs(q[..., 1]); eye = np.sqrt((q[..., 0] - .092) ** 2 + (sy - .032) ** 2 + (q[..., 2] - .006) ** 2) - .013; d = np.maximum(d, -eye * .7); ear = np.sqrt(((q[..., 0] + .012) / .020) ** 2 + ((sy - .080) / .010) ** 2 + ((q[..., 2] + .002) / .030) ** 2) - 1; d = smin(d, ear * .010, .006); return smin(d, cone(p, H(-.012, 0, -.04), H(-.006, 0, .10), .056, .050), .03)
    if "head" not in cut:
        nets(name + "_face", face, *bb([hd.translation, Mh @ V((0, 0, -.04))], .15), "skin", .0075)
        if "goggle" not in gear:
            for s in (1, -1): bx(f"{name}_eye{s}", hd @ T3(.0835, s * .032, .004), (.006, .0085, .0065), "hair", 0); bx(f"{name}_brow{s}", hd @ T3(.093, s * .033, .026) @ E(s * 6), (.004, .015, .0035), "hair", 0)
        q_ = lambda p: loc(p, hd); hat = w["hat"]; hc = w["hatc"]; cr = lambda p, g: ell(p, hd @ T3(-.010, 0, .028), (.098 + g, .077 + g, .094 + g)); B = bb([hd.translation], .24)
        hair = lambda p: np.maximum(cr(p, .009) - .004 * vn(q_(p) / np.array([.05, .012, .02])), np.maximum(-(q_(p)[..., 2] - .012 + .55 * np.maximum(0, q_(p)[..., 0] - .0) * -1.6) , -9)) 
        if hat in ("hair", "cap", "beanie", "bucket", "bun"):
            lo_ = -.052 if hat != "hair" else -.055; nets(name + "_hair", lambda p: np.maximum(cr(p, .008) - .003 * vn(q_(p) / np.array([.05, .012, .02])), np.minimum(-(q_(p)[..., 2] - (.052 + 0 * q_(p)[..., 0])), 9) * (q_(p)[..., 0] > .035) + np.maximum(-(q_(p)[..., 2] - lo_), 0 * q_(p)[..., 0] - .01) * (q_(p)[..., 0] <= .035)), *B, "hair", .008)
        if hat == "bun": nets(name + "_bun", lambda p: smin(ell(p, hd @ T3(-.125, 0, .03), (.045, .042, .045)), cone(p, H(-.12, 0, .18), H(-.15, 0, .05), .03, .016), .03) - .004 * vn(p / .012), *bb([hd @ V((-.13, 0, 0))], .2), "hair", .008)
        if hat in ("cap", "bun"):                                                                                                             # 챙 모자
            nets(name + "_cap", lambda p: np.maximum(cr(p, .016) + .002 * (np.abs(q_(p)[..., 1]) < .003), .036 - q_(p)[..., 2]), *B, hc, .008); nets(name + "_bill", lambda p: np.maximum(np.maximum(np.hypot((q_(p)[..., 0] - .075) / 1.15, q_(p)[..., 1]) - .078, .07 - q_(p)[..., 0]), np.abs(q_(p)[..., 2] - .044 + 1.6 * q_(p)[..., 1] ** 2 + .22 * (q_(p)[..., 0] - .09)) - .005), *B, hc, .006)
        if hat == "bucket": nets(name + "_buck", lambda p: np.minimum(np.maximum(np.maximum(cr(p, .022) + .004 * vn(q_(p) / .030), .022 - q_(p)[..., 2]), q_(p)[..., 2] - .112), np.maximum(np.abs(np.hypot(q_(p)[..., 0] + .005, q_(p)[..., 1] * 1.10) - .128) - .044, np.abs(q_(p)[..., 2] - .034 + .80 * (np.hypot(q_(p)[..., 0], q_(p)[..., 1]) - .10) - .012 * np.sin(np.arctan2(q_(p)[..., 1], q_(p)[..., 0]) * 3 + .7)) - .006)), *B, hc, .008)
        if hat == "beanie": nets(name + "_bean", lambda p: np.minimum(np.maximum(cr(p, .020) - .004 * (np.sin(np.arctan2(q_(p)[..., 1], q_(p)[..., 0]) * 26) > 0), .040 - q_(p)[..., 2]), np.maximum(cr(p, .029), np.abs(q_(p)[..., 2] - .040) - .018)), *B, hc, .007); nets(name + "_pom", lambda p: ell(p, hd @ T3(-.012, 0, .160), (.030, .030, .028)) - .008 * vn(p / .012), *B, "cream", .008)
        if hat in ("helm", "jump"):
            def helm(p): q = q_(p); a = ell(p, hd @ T3(-.008, 0, .022), (.134, .116, .128)); lo = np.where(q[..., 0] > .03, .036, np.where(q[..., 0] > -.05, -.030, -.055)); return np.maximum(a, np.maximum(lo - q[..., 2], -(ell(p, hd @ T3(-.008, 0, .018), (.118, .100, .116)))))
            nets(name + "_helm", helm, *B, hc, .008); nets(name + "_hrim", lambda p: np.maximum(np.abs(ell(p, hd @ T3(-.008, 0, .022), (.134, .116, .128))) - .008, np.abs(q_(p)[..., 2] - np.where(q_(p)[..., 0] > .03, .040, np.where(q_(p)[..., 0] > -.05, -.026, -.051))) - .007), *B, "web", .008)
            for s in (1, -1): rod(f"{name}_ch{s}", hd @ V((.0, s * .082, -.02)), hd @ V((.062, s * .025, -.106)), .006, "web")
            bx(name + "_nv", hd @ T3(.122, 0, .075) @ E(0, -24), (.008, .022, .018), "gun")
        if "goggle" in gear:
            gz = .004 if hat != "gup" else .08; nets(name + "_gog", lambda p: np.maximum(np.maximum(cr(p, .026), .035 - q_(p)[..., 0]), np.maximum(np.abs(q_(p)[..., 2] - gz) - .030, np.abs(q_(p)[..., 1]) - .076)), *B, "gun", .007); nets(name + "_len", lambda p: np.maximum(np.maximum(cr(p, .031), .035 - q_(p)[..., 0]), np.maximum(np.abs(q_(p)[..., 2] - gz) - .021, np.abs(np.abs(q_(p)[..., 1]) - .034) - .029)), *B, "lens", .006)
            nets(name + "_gst", lambda p: np.maximum(np.abs(cr(p, .020)) - .006, np.maximum(np.abs(q_(p)[..., 2] - gz) - .012, q_(p)[..., 0] - .06)), *B, "web", .008)
        if "scarf" in gear: nets(name + "_scf", lambda p: np.maximum(np.abs(np.hypot(loc(p, Mh)[..., 0] + .005, loc(p, Mh)[..., 1]) - .082) - .024, np.abs(loc(p, Mh)[..., 2] - .035) - .036) - .010 * vn(loc(p, Mh) / np.array([.06, .06, .018])), *bb([Mh @ V((0, 0, .03))], .15), w.get("scarf", "cream"), .009)
    # 장구
    Bt = bb([Mp @ V((0, 0, -.05)), Mc @ V((0, 0, .42)), sho[0], sho[1]], .20)
    band = lambda nm, n, c0, hw, g, c, ext=lambda q: -1e3 + 0 * q[..., 0]: nets(name + nm, lambda p: np.maximum(np.maximum(torso(p, g), -torso(p, -.012)), np.maximum(np.abs((loc(p, Mc) - np.array(c0)) @ (np.array(n) / np.linalg.norm(n))) - hw, ext(loc(p, Mc)))), *Bt, c, .009)
    if "belt" in gear: band("_belt", (0, 0, 1), (0, 0, -.045), .024, .026, "web"); bx(name + "_buck", Mc @ T3(.135, 0, -.045), (.008, .022, .020), "steel")
    if "belt" in gear:
        for j, (y, x) in enumerate(((.10, .105), (-.10, .105), (.15, .02), (-.15, .02))): nets(f"{name}_pch{j}", lambda p, y=y, x=x: rbox(p, Mc @ T3(x, y, -.055) @ E(0, 0, math.degrees(math.atan2(y, x))), (.030, .040, .052), .012), *bb([Mc @ V((x, y, -.055))], .11), "web", .009)
    if "vest" in gear:
        nets(name + "_vst", lambda p: np.maximum(torso(p, .030) - .004 * (np.sin(loc(p, Mc)[..., 2] / .0075) > .2), np.maximum(np.maximum(loc(p, Mc)[..., 2] - .335 + .9 * np.maximum(0, .10 - np.abs(loc(p, Mc)[..., 1])) * (np.abs(loc(p, Mc)[..., 0]) > .0), .045 - loc(p, Mc)[..., 2]), np.abs(loc(p, Mc)[..., 1]) - .150)), *Bt, "web", .009)
        for j, y in enumerate((-.085, 0, .085)): nets(f"{name}_mag{j}", lambda p, y=y: rbox(p, Mc @ T3(.158, y, .115) @ E(0, 0, y * 260), (.024, .037, .062), .010), *bb([Mc @ V((.158, y, .115))], .12), "web", .009)
    if "harness" in gear:
        for s in (1, -1): band(f"_hs{s}", (0, 1, s * .10), (0, s * .105, .2), .020, .018, "khaki"); bx(f"{name}_hb{s}", Mc @ T3(.143, s * .100, .235), (.010, .026, .020), "steel")
        band("_hc", (0, 0, 1), (0, 0, .185), .018, .021, "khaki", lambda q: -q[..., 0]); band("_hw", (0, 0, 1), (0, 0, -.03), .022, .021, "khaki")
        for i in (0, 1):
            d = (kne[i] - hip[i]).normalized(); c = n_(hip[i].lerp(kne[i], .20)); nets(f"{name}_hl{i}", lambda p, i=i, c=c, d=d: np.maximum(np.maximum(cone(p, n_(hip[i]), n_(kne[i]), .118, .092), -cone(p, n_(hip[i]), n_(kne[i]), .08, .06)), np.abs((p - c) @ np.array(d)) - .020), *bb([hip[i].lerp(kne[i], .2)], .16), "khaki", .010)
    if "reserve" in gear: nets(name + "_rsv", lambda p: rbox(p, Mc @ T3(.185, 0, .045), (.060, .150, .078), .034) - .006 * vn(loc(p, Mc) / .035), *bb([Mc @ V((.18, 0, .04))], .24), "web", .011); bx(name + "_rh", Mc @ T3(.250, -.05, .045), (.006, .045, .012), "red"); bx(name + "_rs", Mc @ T3(.246, .06, .045), (.004, .012, .078), "khaki")
    if "chute" in gear:
        nets(name + "_cht", lambda p: rbox(p, Mc @ T3(-.185, 0, .16), (.075, .165, .225), .045) - .007 * vn(loc(p, Mc) / .05), *bb([Mc @ V((-.185, 0, .16))], .34), "web", .012); bx(name + "_cf", Mc @ T3(-.264, 0, .19), (.006, .10, .13), "helm", .02)
        for z in (.04, .19, .32): bx(f"{name}_cs{z}", Mc @ T3(-.266, 0, z), (.008, .155, .011), "khaki")
    if "pack" in gear or "daypack" in gear:
        big = "pack" in gear; c = w.get("pack", "uni2" if big else "blue"); h = (.115, .165, .255) if big else (.085, .140, .205); ct = (-.125 - h[0], 0, .20 if big else .17)
        nets(name + "_pk", lambda p: smin(rbox(p, Mc @ T3(*ct), h, .055), rbox(p, Mc @ T3(ct[0] + .01, 0, ct[2] + h[2] * .92), (h[0] * .95, h[1] * .92, .05), .04), .03) - .010 * (1 - np.abs(2 * vn(loc(p, Mc) / np.array([.07, .09, .05]) + 4) - 1)) ** 2, *bb([Mc @ V(ct)], .38), c, .012)
        nets(name + "_pkf", lambda p: rbox(p, Mc @ T3(ct[0] - h[0] - .02, 0, ct[2] - h[2] * .34), (.045, h[1] * .72, h[2] * .44), .035) - .006 * vn(loc(p, Mc) / .04), *bb([Mc @ V((ct[0] - .13, 0, ct[2] - .08))], .26), c, .011)
        for s in (1, -1): nets(f"{name}_pks{s}", lambda p, s=s: rbox(p, Mc @ T3(ct[0], s * (h[1] + .035), ct[2] - h[2] * .40), (.058, .045, h[2] * .42), .030) - .005 * vn(loc(p, Mc) / .04), *bb([Mc @ V((ct[0], s * h[1], ct[2] - .08))], .22), c, .011)
        for s in (1, -1): band(f"_ps{s}", (0, 1, s * .16), (0, s * .115, .25), .022, .020, "web" if big else w.get("strap", "gun"), lambda q: np.maximum(-q[..., 2] + .02, -9))
        if big: nets(name + "_mat", lambda p: cone(p, n_(Mc @ V((ct[0], .24, ct[2] + h[2] + .115))), n_(Mc @ V((ct[0], -.24, ct[2] + h[2] + .115))), .072, .072) - .005 * vn(loc(p, Mc) / np.array([.03, .2, .03])), *bb([Mc @ V((ct[0], .24, .5)), Mc @ V((ct[0], -.24, .6))], .13), "khaki", .011); [nets(f"{name}_ms{s}", lambda p, s=s: np.maximum(cone(p, n_(Mc @ V((ct[0], .24, ct[2] + h[2] + .115))), n_(Mc @ V((ct[0], -.24, ct[2] + h[2] + .115))), .083, .083), np.abs(loc(p, Mc)[..., 1] - s * .12) - .012), *bb([Mc @ V((ct[0], s * .12, ct[2] + h[2] + .115))], .11), "gun", .010) for s in (1, -1)]
    new = [o for o in bpy.data.objects if o not in objs0]
    for o in new: o.matrix_world = M @ o.matrix_world
    out.update(obj=new, head=M @ hd.translation, top=M @ (hd @ V((0, 0, .15))), chest=M @ (Mc @ V((0, 0, .2))), shoL=M @ sho[0], shoR=M @ sho[1], pel=M @ Mp.translation, kneL=M @ kne[0], kneR=M @ kne[1], hipL=M @ hip[0], hipR=M @ hip[1], Mc=M @ Mc, Mh=M @ hd, elbR=M @ elb[1], elbL=M @ elb[0], ankL=M @ ank[0], ankR=M @ ank[1]); return out

_PC = {}
def cached(key, M, build):
    """같은 자세를 다시 쓸 때 새로 만들지 않는다(걷기 반복용). build()=M 없이 만든 person 결과. loop가 매 장 숨기고 이번 장 것만 켠다"""
    if key not in _PC or not _PC[key][0]:
        q = build(); bpy.context.view_layer.update(); _PC[key] = (q, [(o, o.matrix_world.copy()) for o in q["obj"]])
        for o in q["obj"]: o["keep_"] = 1
    q, L_ = _PC[key]
    for o, B in L_: o.matrix_world = M @ B; o.hide_render = False
    return {k: (M @ v if isinstance(v, (V, Matrix)) else v) for k, v in q.items() if k != "obj"}
def hide_cached():
    for q, L_ in _PC.values():
        for o, _ in L_: o.hide_render = True

def rifle(M, name="rf"):
    """소총(개략, 특정 모델 아님): +X가 총구, 원점 = 권총손잡이 위, 어깨판은 -X 쪽 .32m"""
    o0 = set(bpy.data.objects); b = lambda n, x, y, z, hx, hy, hz, c="gun", ry=0, bv=.004: bx(name + n, T3(x, y, z) @ E(0, ry), (hx, hy, hz), c, bv)
    b("rcv", .03, 0, .035, .125, .020, .034); b("up", .05, 0, .075, .145, .016, .012); b("hg", .28, 0, .055, .125, .024, .027, "web"); b("gr", -.035, 0, -.045, .018, .016, .055, "gun", 18); b("mag", .085, 0, -.065, .028, .013, .075, "gun", -10); b("stk", -.215, 0, .030, .105, .017, .022, "web"); b("bt", -.315, 0, .005, .012, .018, .062, "gun"); b("tr", .015, 0, -.018, .025, .004, .004); b("rs", -.02, 0, .108, .022, .012, .022); b("fs", .43, 0, .098, .005, .006, .030); b("ej", .06, -.021, .045, .03, .003, .012, "steel", 0, 0)
    rod(name + "brl", (.40, 0, .055), (.66, 0, .055), .010, "gun"); rod(name + "fh", (.64, 0, .055), (.70, 0, .055), .016, "gun")
    for i in range(6): b(f"rib{i}", .18 + i * .038, 0, .055, .004, .027, .030, "gun", 0, 0)
    new = [o for o in bpy.data.objects if o not in o0]; bpy.context.view_layer.update()
    for o in new: o.matrix_world = M @ o.matrix_world
    return new

# ---------------- 연속 렌더 ----------------
def clear(objs):
    for o in list(objs):
        d = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if isinstance(d, bpy.types.Mesh) and not d.users: bpy.data.meshes.remove(d)
def sunof(cam, r=1.0, c=.45, u=.52):
    """화면 오른쪽 위·조금 앞에서 비추는 해 방향(카메라 기준)"""
    d = V(cam[1]) - V(cam[0]); f = V((d.x, d.y, 0)); f = f.normalized() if f.length > 1e-3 else V((0, 1, 0)); return (V((f.y, -f.x, 0)) * r - f * c + V((0, 0, u))).normalized()
def run(SHOTS, names, out, sun=None, only=None, spp=48):
    """SHOTS[이름]() → dict(cam=((위치),(바라볼 점),렌즈), a={앵커}, n=장수, anim=fn(i)→(a·cam 덮어쓸 dict), sun·amb·ortho 선택). 여러 장이면 <이름>000_lit.png …"""
    os.makedirs(out, exist_ok=True)
    for name in names.split(","):
        t0 = time.time(); _PC.clear(); A.ENGINE = "CYCLES"; sc = A.reset("day"); wc = bpy.data.collections.new("W"); sc.collection.children.link(wc); sc.view_layers[0].active_layer_collection = sc.view_layers[0].layer_collection.children["W"]; k = SHOTS[name](); tb = time.time() - t0; tm = dict(anim=0., lit=0., alb=0., oid=0.)
        for l in [o for o in sc.objects if o.type == "LIGHT" and not o.name.startswith("keep")]: bpy.data.objects.remove(l, do_unlink=True)
        w = sc.world; w.node_tree.links.clear(); bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (1, 1, 1, 1); bg.inputs["Strength"].default_value = k.get("amb", .17)
        bpy.ops.object.light_add(type="SUN"); s = bpy.context.object; s.rotation_euler = V(k.get("sun", sun) or sunof(k["cam"])).to_track_quat("Z", "Y").to_euler(); s.data.energy = k.get("pow", 3.0); s.data.angle = R(.6)
        sc.cycles.samples = spp; sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; sc.view_settings.exposure = 0; white = mat((.8, .8, .8), 1.0); cam, tgt = A.camera(*k["cam"]); cam.data.clip_end = 20000; cam.data.clip_start = .01
        if k.get("ortho"): cam.data.type = "ORTHO"; cam.data.ortho_scale = k["ortho"]
        s2 = bpy.data.scenes.new("flat"); s2.collection.children.link(wc); s2.camera = cam; r2 = s2.render; r2.engine = "BLENDER_WORKBENCH"; r2.resolution_x, r2.resolution_y = A.RW, A.RH; r2.film_transparent = True; s2.view_settings.view_transform = "Standard"; s2.view_settings.look = "None"; s2.display.render_aa = "OFF"   # 색·부품 층은 다른 씬으로(엔진을 바꿀 때마다 장면을 다시 올리지 않게)
        if os.environ.get("MIL_GPU") == "OPTIX":                                                          # 잡티 제거도 GPU로(CPU를 다른 대화와 나눠 씀)
            try: sc.cycles.denoiser = "OPTIX"
            except Exception: pass
        sh = s2.display.shading; sh.light = "FLAT"; sh.show_cavity = sh.show_shadows = sh.show_object_outline = False; sc.render.engine = "CYCLES"; sc.view_layers[0].material_override = white; n = k.get("n", 0)
        for i in (range(n) if n else [None]):
            if only is not None and i is not None and i not in only: continue
            nm = name if i is None else f"{name}{i:03d}"
            if os.environ.get("MIL_RESUME") and os.path.exists(f"{out}/{nm}_anchors.json"): continue       # 끊긴 렌더 이어 하기
            a = dict(k.get("a", {}))
            t1 = time.time()
            if i is not None:
                q = k["anim"](i) or {}; a.update(q.get("a", {}))
                if "cam" in q: cam.location, tgt.location, cam.data.lens = q["cam"]
            bpy.context.view_layer.update(); tm["anim"] += time.time() - t1
            for tag in ("lit", "alb", "oid"):
                t1 = time.time(); z = sc if tag == "lit" else s2; sh.color_type = "MATERIAL" if tag == "alb" else "RANDOM"; z.render.filepath = f"{out}/{nm}_{tag}.png"; bpy.ops.render.render(write_still=True, scene=z.name); tm[tag] += time.time() - t1
            json.dump({q: A.proj(sc, cam, V(v)) for q, v in a.items()}, open(f"{out}/{nm}_anchors.json", "w"))
        print("shot done", name, n, round(time.time() - t0, 1), "s | build", round(tb, 1), {q: round(v, 1) for q, v in tm.items()}, flush=True)
def main(SHOTS, **k):
    o = os.path.abspath(sys.argv[2]); only = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else None; run(SHOTS, sys.argv[1], o, only=only, **k)

ease = lambda x: (lambda q: q * q * (3 - 2 * q))(max(0, min(1, x)))
def loop(n, build, cam, **k):
    st = [[]]
    def an(i): clear(st[0]); hide_cached(); o0 = set(bpy.data.objects); a = build(i / n, i) or {}; st[0] = [o for o in bpy.data.objects if o not in o0 and not o.get("keep_")]; return a
    return dict(cam=cam, n=n, anim=an, **k)

# ---------------- 부품 시험 ----------------
def s_test():
    S.terrain(); person("a", walk(.02, load=.7), gear=("pack", "belt"), M=T3(0, .9, 0) @ E(0, 0, -60)); person("b", walk(.30), dict(top="red", bot="denim", boot="khaki", hat="bucket", hatc="cream", cuff=.95, shaft=.18, cargo=False), ("daypack",), M=T3(.0, -.05, 0) @ E(0, 0, -25)); person("c", pose(hl=(.30, .10, 1.12), hr=(.30, -.08, 1.12), el=(-.3, 1, -1), er=(-.3, -1, -1), gl=(1, 0, .3), gr=(1, 0, .3)), dict(hat="helm", hatc="helm", hand="glove"), ("vest", "belt"), M=T3(.1, -1.0, 0) @ E(0, 0, 10)); return dict(cam=((6.2, 0, 1.25), (0, 0, .95), 78))
if __name__ == "__main__": main(dict(test=s_test))
