"""MD150 전차 계보 3D: M48A3K·M48A5K(둥근 포탑), K1·K1A1(각진 낮은 포탑), K2(assets_px_tank3). 공개 치수·사진 기준 개략, 표식 없음.
샷: a(정면 세 대가 차례로 사격 60) b(배 앞문에서 M48이 내려옴 60) c(정비 공장: 90mm와 105mm 68) d(K1 앞마당 68) dp(K1을 부탁하고 그리는 두 사람 68) e(88이 쿵 60) f(1988 경기장 60) g(105 빼고 120 끼우기 60) h(K2 조립 60) i(다섯 대 앞을 지나감 60)
사용: MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_lineage.py 샷,샷 out/MD150/px3 [장번호]"""
from assets_px_names import *
import bmesh
from assets_px_people import vn
SOLD = dict(top="uni", bot="uni2", hat="helm", hatc="helm")

# ---------------- 전차 ----------------
def camo(o, cols, seed, size=.95, cut=.17):
    """큰 판을 잘게 나눠 위장 얼룩을 칠한다(면마다 재질)"""
    me = o.data; bm = bmesh.new(); bm.from_mesh(me)
    for _ in range(6):
        e = [q for q in bm.edges if q.calc_length() > cut]
        if not e or len(bm.faces) > 9000: break
        bmesh.ops.subdivide_edges(bm, edges=e, cuts=1, use_grid_fill=True)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(me); bm.free(); W = np.array(o.matrix_world); 
    def fn(c):
        p = c @ W[:3, :3].T + W[:3, 3]; a = vn(p / size + seed * 7.3) + .35 * (vn(p / (size * .35) + seed) - .5); b = vn(p / (size * .8) + 31 + seed * 3.1) + .3 * (vn(p / (size * .3) + seed + 9) - .5); z = np.zeros(len(p)); z[a > .53] = 1; z[(b > .70)] = 2; return z
    paint(o, fn, cols)
def camoall(r, cols, seed, names):
    upd()
    for o in r.children_recursive:
        if o.type == "MESH" and o.name.split("~")[0].rstrip("-0123456789") in names: camo(o, cols, seed)
C48A, C48B, CK1, CKA = ("m41", "khaki", "bscar"), ("leo", "dirt", "bscar"), ("k2", "dirt2", "bscar"), ("k2", "dirt", "bscar")
def barrel(par, L_, r, c, evac=.5, el=.5, er=1.55, tip="plain", nm="br"):
    """포신: 원점 = 포방패 앞, +X"""
    TK.lathe(nm, [(-.5, r * 1.55), (.25, r * 1.5), (.28, r * 1.22), (L_ * .55, r * 1.10), (L_ - .02, r), (L_, r)], c, par, 22)
    if evac: x = L_ * evac; TK.lathe(nm + "e", [(x, r * 1.1), (x + .10, r * er), (x + el - .10, r * er), (x + el, r * 1.1)], c, par, 22); [cyl(nm + "k", (q, 0, 0), r * er * 1.05, .04, "rub", "X", par, 22) for q in (x + .10, x + el - .10)]
    cyl(nm + "h", (L_ + .003, 0, 0), r * .60, .012, "rub", "X", par, 18)
    if tip == "ring": cyl(nm + "t", (L_ - .10, 0, 0), r * 1.75, .20, "steel", "X", par, 20); cyl(nm + "h2", (L_ + .004, 0, 0), r * .75, .012, "rub", "X", par, 18)
    if tip == "box": box(nm + "m", (L_ - .16, 0, r * 1.5), (.18, .11, .08), "steel", par, bevel=.01)
def m48(kind="a3"):
    """M48: 뱃머리처럼 둥근 차체, 달걀을 엎은 포탑, 오른쪽 위 지휘관 탑. a3 = 치마 없음·90mm, a5 = 철판 치마·105mm"""
    a5 = kind == "a5"; c = "m41"; root = empty("m48", (0, 0, 0)); yc, wr = 1.46, .335; roll = TK.track("m48", root, 6.75, yc, 6, wr, body=c); body = empty("body", (0, 0, 0)); body.parent = root; top = 1.52
    P_ = [(3.40, .74, .16, 1.10, 2.2), (3.28, .92, .34, 1.07, 2.5), (2.9, 1.06, .50, 1.02, 3.0), (2.2, 1.10, .58, 1.0, 3.6), (1.0, 1.10, .60, .98, 4), (-1.5, 1.10, .60, .98, 4), (-3.0, 1.10, .58, 1.02, 4), (-3.35, 1.08, .46, 1.08, 4)]
    sec("hull", P_, c, body, 40); box("deck", (-1.9, 0, 1.55), (2.9, 2.5, .16), c, body, bevel=.03); [box("dg", (-3.1 + .26 * i, 0, 1.64), (.10, 2.2, .05), "rub", body, bevel=0) for i in range(8)]
    for s in (-1, 1):
        box("fend", (-.1, s * yc, 1.17), (6.4, .74, .06), c, body, bevel=.01); box("fenf", (3.22, s * yc, 1.08), (.62, .74, .05), c, body, (0, R(24), 0), .01); box("flp", (3.50, s * yc, .82), (.05, .66, .34), "rub", body, bevel=0)
        for j, (x, w) in enumerate(((1.45, 1.0), (.1, 1.3), (-1.5, 1.2))): box("stw", (x, s * (yc + .02), 1.36), (w, .56, .32), c, body, bevel=.03); [box("sts", (x + q * w * .3, s * (yc + .31), 1.38), (.06, .03, .26), "steel", body, bevel=0) for q in (-1, 1)]
        rod("exh", (-3.1, s * yc, 1.38), (-2.35, s * yc, 1.38), .15, "steel", body, verts=14)
        [cyl("rol", (x, s * (yc - .05), 1.00 - .10), .12, .44, c, "Y", body, 14) for x in (-2.1, -1.1, -.1, .9, 1.9)]
        box("lbr", (3.02, s * .92, 1.50), (.10, .46, .22), "steel", body, bevel=.01); [cyl("lmp", (3.10, s * (.80 + .22 * q), 1.52), .085, .06, "lampo", "X", body, 14) for q in (0, 1)]; torus("hk", (3.42, s * .60, .86), .10, .032, "steel", body, (R(90), 0, 0))
        if a5:
            for i in range(6): x = -2.75 + i * 1.02; box("skt", (x, s * 1.845, .98), (.98, .05, .46), c, body, bevel=.01); [box("bol", (x + q * .36, s * 1.875, 1.12), (.06, .03, .06), "steel", body, bevel=0) for q in (-1, 1)]
    cyl("drv", (2.35, 0, 1.56), .36, .10, c, "Z", body, 22); [box("per", (2.72, q * .26, 1.60), (.10, .18, .12), "glass", body, (0, 0, R(q * -24)), 0) for q in (-1, 0, 1)]
    tur = empty("tur", (.25, 0, 1.55)); tur.parent = body; cyl("trg", (0, 0, .02), 1.16, .10, "rub", "Z", tur, 30)
    sec("tb", [(1.62, .42, .26, .42, 2.0), (1.48, .66, .36, .42, 2.0), (1.1, .98, .46, .43, 2.1), (.5, 1.24, .53, .45, 2.1), (-.2, 1.32, .55, .46, 2.1), (-.9, 1.18, .50, .46, 2.1), (-1.5, .88, .40, .46, 2.1), (-1.95, .52, .28, .46, 2.0), (-2.08, .30, .18, .46, 2.0)], c, tur, 44)
    cyl("cpb", (-.15, -.55, .98), .50, .16, c, "Z", tur, 24)
    if a5: cyl("cp2", (-.15, -.55, 1.10), .42, .12, c, "Z", tur, 24); TK.mg((.10, -.55, 1.36), tur)
    else: cyl("cup", (-.15, -.55, 1.22), .46, .34, c, "Z", tur, 24, .40); ball("cpt", (-.15, -.55, 1.38), .40, c, tur, (1, 1, .34), seg=20); [box("cpv", (-.15 + .45 * math.cos(q * .785), -.55 + .45 * math.sin(q * .785), 1.24), (.06, .16, .10), "glass", tur, (0, 0, q * .785), 0) for q in range(8)]; rod("cmg", (.25, -.55, 1.24), (1.25, -.55, 1.26), .035, "rub", tur, verts=8)
    cyl("lht", (-.35, .55, .97), .34, .08, c, "Z", tur, 22); [ball("rfd", (.35, s * 1.13, .60), .16, c, tur, (1, .8, 1), seg=14) for s in (-1, 1)]
    torus("rl1", (-.9, 0, .60), 1.34, .025, "steel", tur, scale=(1.0, .96, 1)); [box("bag", (-1.98, y, .56), (.34, .52, .34), ("bag", "leo", "wood")[k], tur, bevel=.06) for k, y in enumerate((-.62, 0, .62))]
    [rod("ant", (-1.1, s * .75, .85), (-1.35, s * .82, 2.7), .014, "rub", tur, .008, 6) for s in (-1, 1)]
    g = empty("gun", (1.35, 0, .42)); g.parent = tur; ball("mnt", (.18, 0, 0), .40, c, g, (.75, 1.25, .85), seg=24); br = empty("brl", (.42, 0, 0)); br.parent = g; L_ = 4.35 if a5 else 3.55
    if a5: box("srl", (.35, 0, .52), (.34, .62, .48), "steel", g, bevel=.04); box("srg", (.53, 0, .52), (.03, .50, .36), "lampo", g, bevel=0); barrel(br, L_, .078, c, .60, .55, 1.6, "plain")
    else: barrel(br, L_, .078, c, .74, .42, 1.7, "ring")
    camoall(root, C48B if a5 else C48A, 5 if a5 else 2, ("hull", "deck", "fend", "stw", "tb", "mnt", "cpt", "cup", "cpb", "skt", "br"))
    muz = empty("muz", (L_, 0, 0)); muz.parent = br; return dict(root=root, body=body, tur=tur, gun=g, bar=br, roll=roll, muz=muz, L=L_)
def k1(kind="k1"):
    """K1: 낮고 각진 포탑, 볼이 비스듬함. k1 = 가는 105mm, a1 = 굵은 120mm + 큰 조준경"""
    a1 = kind == "a1"; o = dict(TK.SPEC["leo"]); TK.SPEC["leo"].update(c="k2", L=7.48, w=3.59, n=6, wr=.335); T = TK.tank("leo"); TK.SPEC["leo"].update(o); tur, g, c = T["tur"], T["gun"], "k2"
    for q in [q for q in tur.children_recursive if q is not g]: bpy.data.objects.remove(q, do_unlink=True)
    cyl("ring", (-.2, 0, .02), 1.2, .12, "rub", "Z", tur, 28)
    TK.loft("tb", TK.sym([(1.62, .46), (1.02, 1.52), (-1.6, 1.58), (-2.2, 1.36)]), .06, TK.sym([(.92, .42), (.42, 1.20), (-1.6, 1.30), (-2.2, 1.12)]), .74, c, tur); g.location = (1.10, 0, .38)
    for s in (-1, 1):
        TK.loft("sbx", [(.10, s * 1.40), (-1.75, s * 1.44), (-1.75, s * 1.76), (.10, s * 1.70)][::s], .16, [(.02, s * 1.26), (-1.75, s * 1.30), (-1.75, s * 1.60), (.02, s * 1.54)][::s], .62, c, tur); [box("sj", (-.45 - .55 * i, s * 1.68, .40), (.03, .06, .44), "rub", tur, (s * R(-16), 0, 0), 0) for i in range(3)]
        TK.smokes(tur, .42, s * 1.48, .60, s, 4); box("ckl", (1.12, s * .96, .40), (.05, .05, .78), "rub", tur, (0, R(-44), s * R(-28)), 0); TK.bolts([(1.30 - .16 * i, s * (.66 + .24 * i), .24) for i in range(4)], tur, .05)
        [box("rbl", (.05 - .5 * i, s * .75, .76), (.03, .9, .02), "rub", tur, bevel=0) for i in range(3)]; TK.rod("ant", (-1.8, s * .95, .72), (-2.05, s * 1.02, 2.6), .015, "rub", tur, .008, 6)
    TK.basket(tur, -2.55, 2.6, .08, .66, .7); k = 1.25 if a1 else 1.0
    box("gps", (.18, -.66, .74 + .17 * k), (.62 * k, .46 * k, .34 * k), c, tur, bevel=.04); box("gpg", (.18 + .315 * k, -.66, .75 + .17 * k), (.03, .34 * k, .22 * k), "glass", tur, bevel=0); cyl("cps", (-.10, -.16, .90), .17, .34, "rub", "Z", tur, 16); box("cph", (-.10, -.16, 1.14), (.34, .34, .30), c, tur, bevel=.05); box("cpg", (.08, -.16, 1.16), (.03, .24, .18), "glass", tur, bevel=0)
    TK.hatch((-.85, -.62, .76), .36, tur, c); TK.hatch((-.85, .62, .76), .36, tur, c); TK.mg((-.45, -.62, 1.08), tur); TK.mg((-.50, .66, 1.02), tur, R(8))
    box("mnt", (.42, 0, 0), (.80, .84, .50), c, g, bevel=.07); br = empty("brl", (.78, 0, 0)); br.parent = g; L_ = 4.02; barrel(br, L_, .105 if a1 else .076, c, .44, .80 if a1 else .5, 1.6 if a1 else 1.45, "box")
    camoall(T["root"], CKA if a1 else CK1, 8 if a1 else 3, ("hull", "spon", "tb", "sbx", "skt", "mnt", "br", "bre", "gps"))
    bpy.data.objects.remove(T["muz"], do_unlink=True) if False else None; muz = empty("mzz", (L_, 0, 0)); muz.parent = br; T.update(bar=br, muz=muz, L=L_); return T
def k2(): T = TK.tank("k2"); camoall(T["root"], ("k2", "dirt2", "bscar"), 12, ("hull", "spon", "tb", "wd-", "wd", "sd-", "sd", "bus", "busp", "skt", "mant", "gps", "bart")); return T
def keepall():
    upd()
    for o in bpy.data.objects: o["keep_"] = 1
def put(T, x, y, yaw, z=0.0, pit=0.0, d=None):
    r = T["root"]; r.location = (x, y, z); r.rotation_euler = (0, R(pit), R(yaw)); d is not None and T["roll"](d)
def aim(T, yaw=0.0, el=0.0, rec=0.0):
    T["tur"].rotation_euler[2] = R(yaw); T["gun"].rotation_euler[1] = -R(el)
    if "bar" in T: T["bar"].location.x = T.setdefault("x0", T["bar"].location.x) - rec
    else: T["gun"].location.x = T.setdefault("x0", T["gun"].location.x) - rec
P0 = lambda T: W0(T["muz"])
def yard2(x0=-60, x1=60, y0=-30, y1=60, seed=3):
    """콘크리트 앞마당 + 풀밭 + 소나무"""
    LD.ground(lambda x, y: np.zeros(np.shape(x)), (x0, x1), (y0, 14), (lambda x, y: np.where((np.abs(np.asarray(x) % 5) < .05) | (np.abs(np.asarray(y) % 5) < .05), 1, np.where(S.noise2(np.asarray(x) * .4 + 80, np.asarray(y) * .4 + 80, 9) > .66, 1, 0)), ["ramp", "rampd"]), 520, 300, px_=1.2)
    nz = lambda x, y, k, s: S.noise2(np.asarray(x) * k + 80, np.asarray(y) * k + 80, s) - .5; h = lambda x, y: np.clip((np.asarray(y) - 14) / 30, 0, 1) ** 2 * (5 + 10 * (nz(x, y, .06, 9) + .5)) + .02
    LD.ground(h, (x0, x1), (14, y1), (lambda x, y: np.where(nz(x, y, .4, 12) > .05, 1, 0), ["lawn", "lawn2"]), 300, 200, name="gn2"); rn = random.Random(seed); LD.tufts("tf", [(x, y, float(h(x, y))) for x, y in ((rn.uniform(-26, 26), rn.uniform(14, 24)) for _ in range(1100))], .45, "lawn2", 6, seed); [LD.pine(x, y, float(h(x, y)) - .1, rn.uniform(4.5, 7.5), 300 + k % 9, c="leafb" if k % 3 else "lawn") for k, (x, y) in enumerate((rn.uniform(-34, 34), rn.uniform(22, 44)) for _ in range(34))]

# ---------------- 1 세 포구 ----------------
CA_ = ((0, -17.0, 4.1), (0, 0, 2.95), 34); TF = (.10, .70, 1.30)
def s_a():
    LD.ground(lambda x, y: (S.noise2(np.asarray(x) * .5 + 50, np.asarray(y) * .5 + 50, 4) - .5) * .12 + 1.15 * np.clip((np.asarray(y) - .4) / 1.5, 0, 1) * (np.abs(np.asarray(x)) > -1), (-40, 40), (-16, 50), (lambda x, y: np.where(S.noise2(np.asarray(x) * .7 + 50, np.asarray(y) * .7 + 50, 6) > .55, 1, 0), ["dirt", "dirt2"]), 380, 300); rn = random.Random(4); LD.tufts("tf", [(rn.uniform(-9, 9), rn.uniform(-9, 12), .02) for _ in range(420)], .3, "lawn", 6, 2); [LD.pine(rn.uniform(-26, 26), rn.uniform(18, 34), 1.1, rn.uniform(5, 9), 300 + k % 9, c="leafb") for k in range(26)]
    T = [m48("a3"), k1("k1"), k2()]; X_ = (-2.75, 0, 2.75); Y_ = (4.4, -1.6, 4.4); Z_ = (1.1, 0, 1.1); yw = (-90 - 3, -90, -90 + 3)
    def an(i):
        t = i / FPS; A_ = {}
        for j, k in enumerate(T):
            r = 0
            for t0 in (TF[j], 2.85 + .08 * j):
                f = t - t0
                if f >= 0: r = max(r, .62 * (f / .05 if f < .05 else math.exp(-(f - .05) * 5)))
            q = r * 2.6; put(k, X_[j], Y_[j] + .35 * r, yw[j], Z_[j], -1.2 * r, -q); aim(k, 3 * math.sin(t * 1.6 + j * 2), 2 + 1.6 * math.sin(t * 2 + j), r)
        upd()
        for j, k in enumerate(T): A_[f"m{j}"] = P0(k); A_[f"t{j}"] = W0(k["tur"]) + V((0, 0, 1.7)); A_[f"g{j}"] = V((X_[j], Y_[j] - 3.6, Z_[j]))
        return dict(a=A_)
    return dict(cam=CA_, a=dict(hz=HZ(CA_)), n=60, anim=an, amb=.30)

# ---------------- 2 배에서 내리는 M48 ----------------
CB_ = ((-8.2, -15.5, 4.4), (.1, 1.5, 3.15), 38)
def s_b():
    LD.ground(lambda x, y: np.zeros(np.shape(x)), (-40, 40), (-22, 2.0), (lambda x, y: np.where((np.abs(np.asarray(x) % 4) < .05) | (np.abs(np.asarray(y) % 4) < .05), 1, np.where(S.noise2(np.asarray(x) * .6 + 50, np.asarray(y) * .6 + 50, 9) > .62, 1, 0)), ["ramp", "rampd"]), 420, 240, px_=1.2)
    box("qw", (0, 2.0, -.9), (80, .5, 1.9), "steel", None, bevel=.02); link("sea", [(-300, 2.2, -1.2), (300, 2.2, -1.2), (300, 500, -1.2), (-300, 500, -1.2)], [(0, 1, 2, 3)], "water")
    [box("fdr", (x, 1.68, -.02), (1.6, .34, .22), "gyel" if k % 2 else "rub", None, bevel=.03) for k, x in enumerate(np.arange(-20, 21, 1.62))]; YB = 5.2; DZ = 1.25; w, wo = 2.5, 4.1; c = "xgr"
    # 뱃머리: 앞문 자리를 비운 벽, 위쪽 뱃전, 안쪽 어두운 칸
    for s in (-1, 1): TK.loft("side", [(s * w, YB), (s * wo, YB + 2.2), (s * (wo + .5), YB + 40), (s * w, YB + 40)][::s], -1.3, [(s * w, YB - .3), (s * (wo + .5), YB + 1.8), (s * (wo + 1.0), YB + 40), (s * w, YB + 40)][::s], 6.2, c); [rod("rl", (s * (wo + .3), YB + 2 + 2.4 * q, 8.9), (s * (wo + .3), YB + 2 + 2.4 * q, 9.9), .05, "xwh") for q in range(8)]; rod("rh", (s * (wo + .3), YB + 2, 9.8), (s * (wo + .3), YB + 21, 9.8), .05, "xwh")
    TK.loft("brow", [(-w - .6, YB + .3), (0, YB - 1.5), (w + .6, YB + .3), (wo + .8, YB + 3), (wo + .8, YB + 40), (-wo - .8, YB + 40), (-wo - .8, YB + 3)], 6.0, [(-w - 1.0, YB - .2), (0, YB - 2.4), (w + 1.0, YB - .2), (wo + 1.1, YB + 3), (wo + 1.1, YB + 40), (-wo - 1.1, YB + 40), (-wo - 1.1, YB + 3)], 9.0, c)
    [rod("bsm", (-w - .7 - .1 * q, YB + .12 - .11 * q, 6.55 + .62 * q), (0, YB - 1.72 - .24 * q, 6.55 + .62 * q), .035, "steel", verts=6) for q in range(4)]; [rod("bsn", (0, YB - 1.72 - .24 * q, 6.55 + .62 * q), (w + .7 + .1 * q, YB + .12 - .11 * q, 6.55 + .62 * q), .035, "steel", verts=6) for q in range(4)]; [rod("bsv", (x, YB + .3 - 1.8 * (1 - abs(x) / (w + .6)), 6.0), (x * 1.12, YB - .2 - 2.2 * (1 - abs(x) / (w + .6)), 9.0), .03, "steel", verts=6) for x in (-2.2, -1.1, 1.1, 2.2)]
    box("inb", (0, YB + 17, 3.5), (2 * w, .2, 6), "bscar", None, bevel=0); box("inf", (0, YB + 9, DZ - .1), (2 * w, 17.8, .2), "steel", None, bevel=0); [box("ins", (s * (w - .03), YB + 9, 3.6), (.06, 17, 5), "gdark", None, bevel=0) for s in (-1, 1)]; [ball("inl", (0, YB + 1.5 + 3 * q, 5.9), .16, "lampo", None, seg=10) for q in range(5)]
    for s in (-1, 1):
        e = empty("dor", (s * (w + .15), YB - .1, 0)); e.rotation_euler[2] = R(s * -28); box("dr", (s * 1.35, -.1, 2.7), (2.7, .28, 6.4), c, e, bevel=.10); [box("drb", (s * 1.35, .06 - .33, .4 + 1.5 * q), (2.5, .06, .12), "steel", e, bevel=0) for q in range(4)]; box("drr", (s * 1.35, -.27, -.1), (2.7, .06, .9), "gred", e, bevel=0); torus("anc", (s * (w + 1.15), YB + .1, 7.4), .34, .09, "rub", None, (R(90), 0, 0)); rod("ancs", (s * (w + 1.15), YB + .05, 7.4), (s * (w + 1.15), YB + .05, 6.5), .08, "rub")
    ry0, ry1 = .3, YB + .2; L_ = math.hypot(ry1 - ry0, DZ); an_ = math.atan2(DZ, ry1 - ry0); e = empty("rmp", (0, (ry0 + ry1) / 2, DZ / 2 - .08)); e.rotation_euler[0] = an_; box("rp", (0, 0, 0), (4.5, L_, .16), "steel", e, bevel=.02); [box("rt", (0, -L_ / 2 + .3 + .42 * q, .10), (4.2, .07, .05), "rub", e, bevel=0) for q in range(int(L_ / .42))]; [box("rs", (s * 2.25, 0, .12), (.10, L_, .20), "gyel", e, bevel=0) for s in (-1, 1)]; [rod("rc", (s * 2.4, ry0 + 1.4, .55), (s * 2.55, YB, 5.6), .05, "rub") for s in (-1, 1)]
    T = [m48("a3"), m48("a3")]; crate(-6.2, -.2, 0, 1.3, .9, .8); crate(-6.0, -.1, .8, .9, .7, .5, "uni", .2); TK.drums(5.6, -1.2, 4, 2); [rod("bol", (x, .9, 0), (x, .9, .55), .20, "gdark", None, .26, 14) for x in (-8.6, 7.6)]
    zf = lambda y: DZ if y > ry1 else 0 if y < ry0 else DZ * (y - ry0) / (ry1 - ry0)
    keepall()
    def build(p, i):
        t = i / FPS; y = 4.4 - 5.4 * (1 - (1 - clamp01(t / 3.1)) ** 1.6); A_ = {}
        for q, k in enumerate(T): yy = y + 10.2 * q * (1 - .12 * ease(t / 3)); a, b = zf(yy - 1.9), zf(yy + 1.9); put(k, .0, yy, -90, (a + b) / 2 + .02 * math.sin(i * 2.1), math.degrees(math.atan2(b - a, 3.8)), 4.4 - yy + 20); aim(k, 6 * math.sin(t * 1.3 + q), 3 + 3 * ease((t - 2.4) / .8))
        s_ = math.sin(t * 9); M = T3(-3.35, -3.9, .05 * abs(s_)) @ E(0, 0, 62) @ Matrix.Scale(1.12, 4); person("gd", pose(hl=(.22, .42, 1.72 + .16 * s_), hr=(.22, -.42, 1.72 + .16 * s_), el=(0, 1, -.2), er=(0, -1, -.2), gl=(-.2, 0, 1), gr=(-.2, 0, 1), head=(-6, 4 * s_, 0)), dict(SOLD), ("belt", "vest"), M=M, res=.013); upd(); return dict(a=dict(tur=W0(T[0]["tur"]) + V((0, 0, .9)), muz=P0(T[0]), ftr=W0(T[0]["root"]) + V((0, -3.4, .1)), ship=V((3.2, 5, 7.4))))
    return loop(60, build, CB_, a=dict(hz=HZ(CB_)), amb=.32)

# ---------------- 3 정비 공장 ----------------
CC_ = ((-.5, -19.5, 11.8), (.02, 2.6, 2.35), 35); TC = 1.75
def shop(y1=9.5, w=16, bx_=0):
    LD.ground(lambda x, y: np.zeros(np.shape(x)), (-w, w), (-16, y1), (lambda x, y: np.where((np.abs(np.asarray(x) % 3) < .045) | (np.abs(np.asarray(y) % 3) < .045), 1, np.where(S.noise2(np.asarray(x) * .6 + 50, np.asarray(y) * .6 + 50, 9) > .64, 1, 0)), ["ramp", "rampd"]), 420, 320, px_=1.2)
    box("wl", (0, y1 + .2, 7), (2 * w, .4, 14), "gmint", None, bevel=0); [box("wr", (x, y1 - .05, 7), (.12, .12, 14), "teal", None, bevel=0) for x in np.arange(-w, w, .95)]; box("wb", (0, y1 - .12, .55), (2 * w, .12, 1.1), "gyel", None, bevel=0); [box("wd", (x, y1 - .14, 5.6), (2.5, .1, 2.2), "screen", None, bevel=0) for x in (-9, -5, -1, 3, 7, 11)]; [box("wm", (x + q * .83, y1 - .2, 5.6), (.10, .08, 2.3), "xwh", None, bevel=0) for x in (-9, -5, -1, 3, 7, 11) for q in (-1.5, -.5, .5, 1.5)]; [box("wn", (x, y1 - .2, 5.6 + q * 1.1), (2.6, .08, .10), "xwh", None, bevel=0) for x in (-9, -5, -1, 3, 7, 11) for q in (-1, 0, 1)]
    for x in (-7.2, 6.8): box("col", (x, y1 - .5, 6), (.5, .6, 12), "gred", None, bevel=.02)
    BX = bx_
    box("bnch", (BX - 4.0, y1 - .9, 1.0), (3.4, .9, .12), "wood"); [box("bl", (BX - 5.5 + 3 * q, y1 - .9, .5), (.12, .8, 1), "steel") for q in (0, 1)]; [cyl("cn", (BX - 5.2 + .5 * q, y1 - .9, 1.26), .14, .4, ("gred", "gblue", "gyel", "steel")[q % 4], "Z", None, 12) for q in range(6)]; box("tcb", (2.2, y1 - .8, .8), (1.8, .8, 1.6), "gred"); [box("tcd", (2.2, y1 - 1.22, .28 + .3 * q), (1.6, .05, .24), "gred", None, bevel=.01) for q in range(5)]; [box("tch", (2.2, y1 - 1.27, .33 + .3 * q), (.7, .04, .04), "steel", None, bevel=0) for q in range(5)]
def crane(y, x0=-9, x1=9, z=7.6):
    box("crb", (0, y, z), (x1 - x0, .42, .55), "gyel", None, bevel=.02); [box("crs", (x0 + .6 + 1.2 * q, y - .22, z), (.5, .02, .5), "rub", None, (0, R(30), 0), 0) for q in range(int((x1 - x0) / 1.2))]
def sling(p, h, L_=1.3):
    """매단 줄: p = 매달린 물건 가운데, h = 천장 높이"""
    e = V((p.x, p.y, min(h, p.z + 1.6))); [rod("sl", p + V((s * L_ * .5, 0, .05)), e, .03, "rub", None, verts=6) for s in (-1, 1)]; [torus("slr", p + V((s * L_ * .5, 0, 0)), .16, .03, "gyel", None, (0, R(90), 0)) for s in (-1, 1)]; torus("hk", e, .13, .05, "gred", None, (R(90), 0, 0)); rod("slc", e, (p.x, p.y, h), .035, "rub", None, verts=6)
def mech(nm, M, ph, up=0.0, tool=True, hat="cap"):
    s_ = math.sin(ph); q = person(nm, pose(hl=(.36, .20, 1.10 + .12 * s_ + .5 * up), hr=(.36, -.20, 1.12 - .12 * s_ + .5 * up), el=(-.2, 1, -.3), er=(-.2, -1, -.3), gl=(1, 0, .3), gr=(1, 0, .3), head=(-4 - 12 * up, 4 * s_, 0)), dict(top="denim", bot="denim", hat=hat, hatc="gyel"), ("belt",), M=M, res=.014)
    if tool: rod("wr", q["hr"], q["hr"] + M.to_3x3() @ V((.30, 0, .22)), .035, "steel", None, verts=8)
    return q
def s_c():
    shop(13.5, bx_=10.5); T5, T3_ = m48("a5"), m48("a3"); crane(-.6, -12, 12, 7.4); crate(4.7, -4.2, 0, 1.2, .8, .7, yaw=.2); TK.props(3.2, -5.6); old = empty("old", (0, 0, 0)); barrel(old, 3.55, .078, "m41", .74, .42, 1.7, "ring", "ob"); J_ = J(old); sp = random.Random(3); keepall(); YA, YB = -.9, 5.9
    def build(p, i):
        t = i / FPS; put(T5, 1.45, YA, 180, .015 * math.sin(i * 1.9)); put(T3_, 1.45, YB, 180); u = ease((t - 1.0) / (TC - 1.0)); ins = 5.2 * (1 - u); aim(T3_, 0, 1 + 5 * ease((t - 2.2) / .8) + 1.2 * math.sin(t * 2.4)); aim(T5, 0, 1 + 6 * ease((t - 2.5) / .9), 0); T5["bar"].location.x = T5["x0"] + (ins if t < TC else -.10 * math.exp(-(t - TC) * 9)); T5["bar"].location.z = .0 + (1.1 * (1 - ease((t - .55) / .6)) if t < TC else 0); upd()
        if t < 1.25: v = clamp01((t - .05) / .85); q = W0(T5["gun"]); M = Matrix.Translation(q + V((-.42 - 2.4 * out3(v), 0, 4.2 * ease((v - .35) / .65)))) @ E(0, 0, 180); J_.set(M); sling(M @ V((1.7, 0, 0)), 7.4)
        else: J_.set(HIDE)
        for k in T5["bar"].children_recursive: k.hide_render = t < .45
        if .45 <= t < TC + .35: sling(T5["bar"].matrix_world @ V((2.0, 0, 0)), 7.4)
        mech("m1", T3(-1.4, -4.9, 0) @ E(0, 0, 95) @ Matrix.Scale(1.15, 4), t * 7, 1 if t > TC + .1 else .2); mech("m2", T3(4.2, 10.4, 0) @ E(0, 0, 215) @ Matrix.Scale(1.12, 4), t * 8 + 2, .3, hat="helm"); upd()
        return dict(a=dict(m5=P0(T5), m3=P0(T3_), j=W0(T5["gun"]) + V((-.45, 0, 0)), t5=W0(T5["tur"]), t3=W0(T3_["tur"])))
    return loop(68, build, CC_, a=dict(hz=HZ(CC_)), amb=.34)

# ---------------- 4 K1을 부탁하고, 그리고 ----------------
CD_ = ((-6.6, -13.6, 3.7), (-.25, 0, 2.7), 39)
def s_d():
    yard2(); T = k1("k1"); TK.drums(4.6, 3.4, 4, 2); crate(-5.6, 4.6, 0, 1.4, .9, .8, yaw=.2)
    def an(i): t = i / FPS; u = ease((t - 2.3) / 1.4); put(T, .75 - .5 * u, 2.6 - 1.1 * u, -118, .015 * math.sin(i * 1.9), 0, .7 * u); aim(T, -10 + 26 * u, 2 + 6 * u); upd(); return dict(a=dict(tur=W0(T["tur"]) + V((0, 0, .8)), muz=P0(T), hul=W0(T["root"]) + V((0, -.8, 1.2))))
    return dict(cam=CD_, a=dict(hz=HZ(CD_)), n=68, anim=an, amb=.34)
def s_dp():
    def build(p, i):
        t = i / FPS; up = ease((t - .15) / .4) * (1 - ease((t - 1.7) / .4)); jo = ease((t - 2.5) / .4); s1, s2 = math.sin(t * 7), math.sin(t * 6 + 1); A_ = {}
        M = T3(-4.25, -4.4, .12 * abs(s1) * jo) @ E(0, 0, -78) @ Matrix.Scale(1.12, 4); q = person("ko", pose(hl=(.34, .24, 1.08 + .40 * up + .55 * jo), hr=(.36, -.26, 1.05 + .42 * up + .60 * jo + .03 * s1), el=(-.1, 1, -.3), er=(-.1, -1, -.3), gl=(1, 0, .4), gr=(1, 0, .4), head=(-4, 5 * s1, 8)), dict(top="blue", bot="denim", hat="helm", hatc="cream"), ("belt",), M=M, res=.012)
        c_ = (q["hl"] + q["hr"]) / 2; e = empty("lst", (0, 0, 0)); box("lsb", (0, 0, .30), (.80, .04, 1.02), "wood", e, bevel=.02); box("lsp", (0, -.03, .28), (.70, .02, .88), "cream", e, bevel=0); [(box("lc", (-.22, -.05, .56 - .22 * k), (.12, .02, .12), "gred", e, bevel=0), box("ll", (.09, -.05, .56 - .22 * k), (.36, .02, .06), "seam", e, bevel=0)) for k in range(4) if t > .25 + .28 * k]; e.matrix_world = Matrix.Translation(c_ + V((0, -.10, -.02))) @ E(8, 0, -4); A_["list"] = c_ + V((0, -.1, .5))
        wv = ease((t - 1.0) / .5); M = T3(-1.0, -5.5, .12 * abs(s2) * jo) @ E(0, 0, -104) @ Matrix.Scale(1.12, 4); q = person("us", pose(hl=(.38, .42, 1.06 + .1 * s2 * wv + .30 * jo), hr=(.38, -.42, 1.06 - .1 * s2 * wv + .30 * jo), el=(-.1, 1, -.3), er=(-.1, -1, -.3), gl=(1, 0, .3), gr=(1, 0, .3), head=(6 - 10 * jo, -4 * s2, -6)), dict(top="cream", bot="khaki", hat="helm", hatc="gyel"), ("belt",), M=M, res=.012)
        c_ = (q["hl"] + q["hr"]) / 2; r = (q["hl"] - q["hr"]).normalized(); e = empty("bp", (0, 0, 0)); ww = .30 + .62 * ease((t - .7) / .5); box("bpp", (0, 0, 0), (ww, .02, .62), "gblue", e, bevel=0); [cyl("bpr", (s * ww / 2, 0, 0), .05, .66, "xwh", "Z", e, 12) for s in (-1, 1)]
        if t > 1.15: [box("bpl", p_, s_, "xwh", e, bevel=0) for p_, s_ in (((0, -.02, -.10), (.62, .01, .025)), ((0, -.02, -.20), (.54, .01, .025)), ((.05, -.02, .06), (.34, .01, .025)), ((-.12, -.02, -.02), (.025, .01, .17)), ((.22, -.02, -.02), (.025, .01, .17)), ((-.28, -.02, .02), (.32, .01, .025)))]
        e.matrix_world = Matrix.Translation(c_ + V((0, -.12, .06))) @ E(-6, 0, math.degrees(math.atan2(r.y, r.x)))
        A_["bp"] = c_ + V((0, 0, .3)); A_["f0"] = V((-4.25, -4.4, 0)); A_["f1"] = V((-1.0, -5.5, 0)); upd(); return dict(a=A_)
    return loop(68, build, CD_, a={}, amb=.34)

# ---------------- 5 88 ----------------
CE_ = ((1.0, -17.5, 4.6), (-.05, 0, 2.9), 30)
def num(ds, col, h=2.5, w=1.35, th=.46, d=.75, gap=1.95):
    r = empty("nm", (0, 0, 0))
    for k, n in enumerate(ds): q = digit(n, col, Matrix.Identity(4), h=h, w=w, th=th, d=d); q.parent = r; q.location = ((k - (len(ds) - 1) / 2) * gap, 0, 0)
    return J(r)
GEN.SEG[8] = "abcdefg"; GEN.SEG[9] = "abcdfg"
def s_e():
    yard2(seed=7); T = k1("k1"); n8 = num((8, 8), "gred"); TK.drums(6.2, 4.5, 4, 1)
    def an(i):
        t = i / FPS; X1, Y1 = 1.35, -7.4; v = t - .32; r = 0 if v < 0 else math.exp(-v * 5) * math.sin(v * 20); u = clamp01((t - 1.35) / .75); w = clamp01((t - 2.12) / .62); mz0 = V((-5.05, -.35, 1.95))
        if t < .32: M = mv(X1, Y1, 9.5 * (1 - (t / .32) ** 2), 0, 0, 0, 1.0, 1.15)
        elif t < 1.35: M = mv(X1, Y1, 0, 3 * r, 0, 0, 1, 1 - .30 * r)
        elif u < 1: q = ease(u); p = V((X1, Y1, 0)).lerp(mz0 + V((.45, -1.5, -.6)), q); M = mv(p.x, p.y, p.z + 2.2 * math.sin(math.pi * q), 0, 0, 0, 1 - .56 * q)
        elif w < 1: q = w; p = (mz0 + V((.45, -1.5, -.6))).lerp(V((X1 - .2, Y1, 0)), q); M = mv(p.x, p.y, p.z + 3.6 * math.sin(math.pi * q), 0, 360 * ease(q), 0, .44 + .56 * q)
        else: r = math.exp(-(t - 2.74) * 4) * math.sin((t - 2.74) * 16); M = mv(X1 - .2, Y1, 0, 10 * math.sin((t - 2.74) * 3), 7 * r, 0, 1, 1 - .22 * r)
        n8.set(M); hit = math.exp(-abs(t - 2.12) * 8) if t >= 2.10 else 0; hp = -.10 * r if .32 <= t < 1.2 else 0; put(T, 1.35, .3, 180 + 6, hp * .6, 1.2 * (hp * 8)); aim(T, 0, 1.5 + 5 * hit * math.sin(t * 40) + .8 * math.sin(t * 2), .12 * hit); upd(); return dict(a=dict(n=M @ V((0, -.3, 1.4)), top=M @ V((0, 0, 3.1)), ft=V((X1, Y1, 0)), muz=P0(T), tur=W0(T["tur"]) + V((0, 0, .9))))
    return dict(cam=CE_, a=dict(hz=HZ(CE_)), n=60, anim=an, amb=.34)

# ---------------- 6 1988 경기장 ----------------
CF_ = ((0, -21, 4.4), (0, 0, 4.0), 30)
def s_f():
    LD.ground(lambda x, y: np.zeros(np.shape(x)), (-60, 60), (-22, 60), (lambda x, y: np.where((np.abs(np.asarray(x) % 4) < .05) | (np.abs(np.asarray(y) % 4) < .05), 1, np.where(S.noise2(np.asarray(x) * .4 + 80, np.asarray(y) * .4 + 80, 9) > .64, 1, 0)), ["ramp", "rampd"]), 460, 300, px_=1.2)
    cx, cy, ra, rb = 0, 52, 33, 24; N_ = 44                                    # 경기장(특정 모양 아님): 바깥으로 휜 기둥과 지붕 고리
    P = lambda a, k=1.0: (cx + ra * k * math.cos(a), cy + rb * k * math.sin(a))
    for q in range(N_):
        a = math.pi * (1 + q / (N_ - 1)); x, y = P(a); x1, y1 = P(a, 1.10); x2, y2 = P(a, .80); rod("cl", (x, y, 0), (x1, y1, 7.5), .42, "birch", None, .36, 8); rod("cl2", (x1, y1, 7.5), (x2, y2, 11.6), .36, "birch", None, .22, 8)
        if q < N_ - 1: b = math.pi * (1 + (q + 1) / (N_ - 1)); A1, B1 = P(a, .99), P(b, .99); link("wal", [(*A1, 0), (*B1, 0), (*P(b, 1.05), 5.2), (*P(a, 1.05), 5.2)], [(0, 1, 2, 3)], "steel"); link("win", [(*P(a, 1.052), 5.2), (*P(b, 1.052), 5.2), (*P(b, 1.085), 6.8), (*P(a, 1.085), 6.8)], [(0, 1, 2, 3)], "lampo"); link("rf", [(*P(a, 1.13), 7.6), (*P(b, 1.13), 7.6), (*P(b, .78), 12.0), (*P(a, .78), 12.0)], [(0, 1, 2, 3)], "xwh" if q % 2 else "ice")
    for x in (-27, 27): rod("lt", (x, 38, 0), (x, 38, 19), .35, "steel"); box("lh", (x, 37.6, 20), (4.4, .5, 2.6), "gdark"); [ball("lb", (x - 1.6 + .8 * (k % 5), 37.2, 19.3 + 1.2 * (k // 5)), .30, "lampo", None, seg=10) for k in range(10)]
    [LD.pine(x, 25 + abs(x) * .1, 0, 4.2, 301 + k % 6, c="leafb") for k, x in enumerate((-22, -18, -14.5, 14, 18.5, 23))]
    T = k1("k1"); n8, n1 = num((8, 8), "gred", 2.7, 1.32, gap=2.0), num((1, 9), "gyel", 2.7, 1.32, gap=1.75); Y1, ZN = 2.0, 2.75; box("std", (0, Y1, ZN / 2 - .06), (8.6, 1.8, ZN), "xwh", None, bevel=.05); [box("stp", (0, Y1 - .92, z_), (8.6, .06, .30), c_, None, bevel=0) for z_, c_ in ((ZN - .3, "gblue"), (ZN - .75, "gyel"))]; [box("stv", (x, Y1 - .92, .9), (.12, .06, 1.8), "steel", None, bevel=0) for x in np.arange(-3.9, 4, 1.3)]; fl = [(random.Random(k).uniform(-6.5, 6.5), k) for k in range(26)]
    [rod("fp", (x, -.6 + (k % 2) * 7.8, 0), (x, -.6 + (k % 2) * 7.8, 1.0), .05, "steel") for k, x in enumerate(np.arange(-11, 11.1, 2.2))]
    keepall()
    def build(p, i):
        t = i / FPS; v = clamp01((t - .12) / .42); x1 = -2.05 - 12 * (1 - v) ** 2 * (1 if v < 1 else 0); r = math.exp(-(t - .54) * 5) * math.sin((t - .54) * 18) if t > .54 else 0; jp = .5 * abs(math.sin((t - 1.2) * 5)) * (t > 1.2)
        n1.set(mv(x1 + .1 * r, Y1, ZN + jp * .3, 0, 9 * (1 - v), 0, 1, 1 - .1 * r)); n8.set(mv(1.75 + .45 * r * .6 + .1, Y1, ZN + .15 * abs(math.sin((t - 1.05) * 5)) * (t > 1.05), 0, 7 * r, 0, 1, 1 - .15 * r)); X_ = -8.8 + 4.4 * t; put(T, X_, -3.0, 0, .02 * math.sin(i * 2.1), 0, X_); aim(T, 4 * math.sin(t * 2), 5 + 3 * math.sin(t * 1.7)); s_ = math.sin(t * 8)
        for q, x in enumerate((-3.9, 3.85)): person(f"p{q}", pose(hl=(.10, .46, 1.68 + .10 * s_), hr=(.10, -.46, 1.68 - .10 * s_), el=(0, 1, -.2), er=(0, -1, -.2), gl=(0, .2, 1), gr=(0, -.2, 1), head=(-10, 5 * s_, 0)), dict(top=("gmint", "gblue")[q], bot="denim", hat=("hair", "cap")[q], hatc="gyel"), M=T3(x * 1.02, -7.0, .22 * abs(math.sin(t * 6 + q))) @ E(0, 0, -90 + (18, -18)[q]) @ Matrix.Scale(1.05, 4), res=.014)
        upd(); return dict(a=dict(n=V((0, Y1, ZN + 3.0)), n1=V((0, Y1, ZN + 1.4)), k=W0(T["tur"]) + V((0, 0, 1.0)), st=V((0, 40, 12))))
    return loop(60, build, CF_, a=dict(hz=HZ(CF_)), amb=.34)

# ---------------- 7 105 → 120 ----------------
CG_ = ((-7.6, -12.6, 3.7), (-.95, -.6, 2.5), 34); TG = 1.5
def s_g():
    shop(8.5, 18); T, U = k1("a1"), empty("old", (0, 0, 0)); barrel(U, 4.02, .076, "k2", .44, .5, 1.45, "box", "ob"); camoall(U, CK1, 3, ("ob", "obe")); jo = J(U); crane(-.2, -13, 13, 7.0); TK.drums(4.6, 5.2, 3, 2); keepall(); G0 = V((1.9, .5, 0))
    def build(p, i):
        t = i / FPS; tw = 20 * ease((t - 2.1) / 1.1); put(T, G0.x, G0.y, 180, .012 * math.sin(i * 1.9)); u = ease((t - .78) / (TG - .78)); aim(T, tw, 1.0); b = T["bar"]; f = t - TG; b.location.x = T["x0"] + (6.4 * (1 - u) if f < 0 else -.16 * math.exp(-f * 7)); b.location.z = 0
        for k in b.children_recursive: k.hide_render = t < .72
        upd(); w, v = ease(t / .42), ease((t - .36) / .5); Mb = T["gun"].matrix_world @ Matrix.Translation((T["x0"], 0, 0)); Mo = Matrix.Translation((0, 0, (1.42 + .04 * math.sin(t * 3)) * v)) @ Mb @ Matrix.Translation((3.2 * w * (1 - v), 0, 0)); jo.set(Mo)
        if .72 <= t < TG + .3: sling(b.matrix_world @ V((1.9, 0, 0)), 7.0)
        sling(Mo @ V((1.9, 0, 0)), 7.0)
        mech("m1", T3(-3.4, -3.6, .15 * abs(math.sin(t * 7)) * (t > TG)) @ E(0, 0, 50) @ Matrix.Scale(1.1, 4), t * 7, 1 if t > TG else .3); upd(); return dict(a=dict(m1=P0(T), m0=Mo @ V((4.02, 0, 0)), b0=Mo @ V((2.2, 0, 0)), b1=b.matrix_world @ V((2.3, 0, 0)), j=W0(T["gun"]) + V((-.7, 0, 0))))
    return loop(60, build, CG_, a=dict(hz=HZ(CG_)), amb=.34)

# ---------------- 8 K2 조립 ----------------
CH_ = ((-5.6, -17.5, 4.2), (-.1, 0, 3.15), 43)
def s_h():
    shop(9.0, 20); T = k2(); crane(1.0, -13, 13, 9.4); TK.drums(-6.4, 3.2, 4, 1); TK.props(3.6, -4.6); bd, tu, gn = T["body"], T["tur"], T["gun"]; tz = tu.location.z; gx = gn.location.x; keepall()
    def build(p, i):
        t = i / FPS; f = lambda a, d=.34: 1 - (1 - clamp01((t - a) / d)) ** 0 if False else clamp01((t - a) / d); hb, ht, hg = [(1 - f(a) ** 2) for a in (.30, .82, 1.34)]; bn = lambda a: -.10 * math.exp(-(t - a - .34) * 7) * math.cos((t - a - .34) * 22) if t > a + .34 else 0
        bd.location.z = 1.75 * hb + bn(.30) * .6; tu.location.z = tz + 1.7 * ht + bn(.82) * .5; gn.location.x = gx + 3.0 * hg - .15 * (math.exp(-(t - 1.68) * 8) if t > 1.68 else 0); go = ease((t - 2.1) / 1.9); y = .9 - 3.4 * go; put(T, .55, y, -112, .02 * math.sin(i * 2.1) * (t > 2), -1.2 * math.sin(math.pi * clamp01((t - 2.05) / .5)), 3.6 * go); tu.rotation_euler[2] = R(-16 * ease((t - 2.2) / 1.2)); gn.rotation_euler[1] = -R(2 + 6 * ease((t - 2.3) / .9)); upd()
        s_ = math.sin(t * 8); hp = (t > 1.7) * 1.0; mech("m1", T3(-3.7, -2.6, .16 * abs(s_) * hp) @ E(0, 0, 30) @ Matrix.Scale(1.12, 4), t * 7, .3 + .7 * hp); mech("m2", T3(4.0, -.4, .16 * abs(math.sin(t * 8 + 1)) * hp) @ E(0, 0, 190) @ Matrix.Scale(1.12, 4), t * 8 + 1, .3 + .7 * hp, hat="helm")
        upd(); return dict(a=dict(muz=P0(T), tur=W0(tu) + V((0, 0, .8)), bod=W0(bd) + V((0, 0, 1.4)), ft=W0(T["root"]) + V((0, -2.4, 0)), g=W0(gn)))
    return loop(60, build, CH_, a=dict(hz=HZ(CH_)), amb=.34)

# ---------------- 9 다섯 대 앞을 지나 K2 포구로 ----------------
CI_ = ((-3.0, -13.2, 2.9), (0, 0, 2.55), 44); GAP = 6.6
def s_i():
    nz = lambda x, y, k, s: S.noise2(np.asarray(x) * k + 80, np.asarray(y) * k + 80, s) - .5; g0 = set(bpy.data.objects); X9 = GAP * 4; h = lambda x, y: np.clip((np.asarray(y) - 9) / 26, 0, 1) ** 2 * (4 + 9 * (nz(x, y, .06, 9) + .5))
    LD.ground(h, (-30, X9 + 40), (-15, 60), (lambda x, y: np.where(np.asarray(y) < 6.5, np.where((np.abs(np.asarray(x) % GAP - GAP / 2) < .07) | (np.abs(np.asarray(y) % 5) < .05), 1, np.where(nz(x, y, .5, 9) > .15, 1, 0)), np.where(nz(x, y, .4, 12) > .05, 3, 2)), ["ramp", "rampd", "lawn", "lawn2"]), 760, 420, cx=X9 / 2, px_=1.1); rn = random.Random(5); LD.tufts("tf", [(x, y, float(h(x, y))) for x, y in ((rn.uniform(-10, X9 + 14), rn.uniform(6.6, 15)) for _ in range(1500))], .4, "lawn2", 6, 4); [LD.pine(x, y, float(h(x, y)) - .1, rn.uniform(4.5, 7.5), 300 + k % 9, c="leafb" if k % 3 else "lawn") for k, (x, y) in enumerate((rn.uniform(-22, X9 + 26), rn.uniform(14, 34)) for _ in range(52))]
    T = [m48("a3"), m48("a5"), k1("k1"), k1("a1"), k2()]
    for q, k in enumerate(T): put(k, q * GAP, .8, -104); aim(k, 0, 3)
    r = empty("row", (0, 0, 0)); [o.__setattr__("parent", r) for o in bpy.data.objects if o not in g0 and o is not r and o.parent is None]
    def an(i):
        t = i / FPS; u = clamp01(t / 2.95); u = .5 * u + .5 * ease(u); z_ = ease((t - 2.85) / 1.1) ** 1.3; r.location = (-X9 * u, 0, 0)
        for q, k in enumerate(T): aim(k, 5 * math.sin(t * 1.4 + q) * (1 - (z_ > 0) * z_) , 3 + 2 * math.sin(t * 2 + q * 1.3) * (1 - z_))
        upd(); m_ = P0(T[4]); d = (T[4]["muz"].matrix_world.to_3x3() @ V((1, 0, 0))).normalized(); c0, l0 = V(CI_[0]), V(CI_[1]); c1, l1 = m_ + d * .22, m_; c_ = c0.lerp(c1, z_); l_ = l0.lerp(l1, min(1, z_ * 1.15)); o = dict(a={**{f"t{q}": W0(k["tur"]) + V((0, 0, 1.2)) for q, k in enumerate(T)}, **{f"m{q}": P0(k) for q, k in enumerate(T)}})
        if z_ > 0: o["cam"] = (tuple(c_), tuple(l_), 44); o["a"]["hz"] = HZ(o["cam"])
        return o
    return dict(cam=CI_, a=dict(hz=HZ(CI_)), n=60, anim=an, amb=.34)
SHOTS = dict(a=s_a, b=s_b, c=s_c, d=s_d, dp=s_dp, e=s_e, f=s_f, g=s_g, h=s_h, i=s_i)
if __name__ == "__main__": main(SHOTS)
